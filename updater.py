"""Release-based auto-updater for the SkullKey Decky plugin.

Checks the latest GitHub Release, compares it to the installed version
(package.json), and — if newer — downloads the release ZIP and unpacks it over
the plugin directory. The new code loads when Decky reloads this plugin.

Network/disk work runs in a thread executor so the asyncio loop never blocks.
"""

import asyncio
import hashlib
import json
import os
import shutil
import ssl
import tempfile
import urllib.error
import urllib.parse
import urllib.request
import zipfile
from pathlib import Path


def _ssl_context():
    """plugin_loader's embedded Python (PyInstaller) has no CA bundle →
    urllib fails with CERTIFICATE_VERIFY_FAILED. Point to the system bundle."""
    for ca in ("/etc/pki/tls/certs/ca-bundle.crt", "/etc/ssl/certs/ca-certificates.crt", "/etc/ssl/cert.pem"):
        if os.path.exists(ca):
            try:
                return ssl.create_default_context(cafile=ca)
            except Exception:
                pass
    try:
        return ssl.create_default_context()
    except Exception:
        return None

try:
    import decky_plugin
    logger = decky_plugin.logger
except Exception:  # pragma: no cover - fallback if decky logger unavailable
    class _L:
        def info(self, m): print("[updater]", m)
        warning = error = debug = info
    logger = _L()

# --- per-plugin configuration -------------------------------------------------
GITHUB_REPO = "Necrosiak/SkullKey"
# -----------------------------------------------------------------------------

PLUGIN_DIR = Path(os.path.dirname(__file__))
RELEASES_API = f"https://api.github.com/repos/{GITHUB_REPO}/releases/latest"
SETTINGS_DIR = Path(os.environ.get("DECKY_PLUGIN_SETTINGS_DIR", str(PLUGIN_DIR)))
SETTINGS_FILE = SETTINGS_DIR / "updater.json"
_USER_AGENT = f"{GITHUB_REPO.split('/')[-1]}-updater"


def _parse_version(v: str) -> tuple:
    out = []
    for chunk in str(v).strip().lstrip("vV").split("."):
        digits = "".join(c for c in chunk if c.isdigit())
        out.append(int(digits) if digits else 0)
    return tuple(out) or (0,)


def get_current_version() -> str:
    try:
        data = json.loads((PLUGIN_DIR / "package.json").read_text())
        return str(data.get("version", "0.0.0"))
    except Exception as e:
        logger.warning(f"[updater] cannot read current version: {e}")
        return "0.0.0"


def is_autoupdate_enabled() -> bool:
    try:
        return bool(json.loads(SETTINGS_FILE.read_text()).get("autoupdate", True))
    except Exception:
        return True  # default ON


def set_autoupdate_enabled(enabled: bool) -> bool:
    try:
        SETTINGS_DIR.mkdir(parents=True, exist_ok=True)
        SETTINGS_FILE.write_text(json.dumps({"autoupdate": bool(enabled)}))
    except Exception as e:
        logger.warning(f"[updater] cannot persist autoupdate flag: {e}")
    return bool(enabled)


def _fetch_latest_blocking() -> dict:
    req = urllib.request.Request(
        RELEASES_API,
        headers={"User-Agent": _USER_AGENT, "Accept": "application/vnd.github+json"},
    )
    with urllib.request.urlopen(req, timeout=15, context=_ssl_context()) as resp:
        rel = json.loads(resp.read().decode("utf-8"))

    tag = rel.get("tag_name") or rel.get("name") or ""
    download_url = digest = ""
    for asset in rel.get("assets", []):
        name = (asset.get("name") or "").lower()
        if name.endswith(".zip"):
            download_url = asset.get("browser_download_url", "")
            digest = asset.get("digest") or ""
            break
    return {"tag": tag, "url": download_url, "digest": digest, "notes": rel.get("body", "") or ""}


# An update only ever comes from this repository's releases (#17).
_DOWNLOAD_PREFIX = f"https://github.com/{GITHUB_REPO}/releases/download/"
_MAX_DOWNLOAD = 64 * 2 ** 20        # a real one: 1 MB
_MAX_UNPACKED = 256 * 2 ** 20
_MAX_FILES = 5000


def _allowed(url: str) -> bool:
    """GitHub itself, or the storage it redirects its release files to."""
    try:
        parts = urllib.parse.urlsplit(url)
        host = parts.hostname or ""
        return (parts.scheme == "https" and parts.port in (None, 443) and not parts.username
                and (host == "github.com" or host.endswith(".githubusercontent.com")))
    except ValueError:
        return False


class _GitHubOnly(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        if not _allowed(newurl):
            raise RuntimeError("the download was redirected outside GitHub")
        return super().redirect_request(req, fp, code, msg, headers, newurl)


def _download(url: str, digest: str, dest: Path) -> None:
    """Fetch a release file and check it against the SHA-256 GitHub publishes."""
    if not url.startswith(_DOWNLOAD_PREFIX) or not _allowed(url):
        raise RuntimeError("this is not a release of this plugin")
    if not digest.startswith("sha256:"):
        raise RuntimeError("GitHub gave no checksum for this release")
    opener = urllib.request.build_opener(
        urllib.request.HTTPSHandler(context=_ssl_context()), _GitHubOnly())
    req = urllib.request.Request(url, headers={"User-Agent": _USER_AGENT})
    h, size = hashlib.sha256(), 0
    with opener.open(req, timeout=120) as resp, open(dest, "wb") as f:
        while chunk := resp.read(1 << 16):
            size += len(chunk)
            if size > _MAX_DOWNLOAD:
                raise RuntimeError("the download is too large")
            h.update(chunk)
            f.write(chunk)
    if h.hexdigest() != digest[len("sha256:"):].lower():
        raise RuntimeError("checksum mismatch, nothing was installed")


def _unpack(zip_path: Path, dest: Path) -> None:
    with zipfile.ZipFile(zip_path) as z:
        infos = z.infolist()
        if len(infos) > _MAX_FILES or sum(i.file_size for i in infos) > _MAX_UNPACKED:
            raise RuntimeError("the archive is too large")
        for i in infos:
            if i.filename.startswith("/") or ".." in i.filename.replace("\\", "/").split("/"):
                raise RuntimeError(f"unsafe path in archive: {i.filename}")
        z.extractall(dest)


async def check() -> dict:
    current = get_current_version()
    try:
        loop = asyncio.get_running_loop()
        latest = await loop.run_in_executor(None, _fetch_latest_blocking)
    except urllib.error.HTTPError as e:
        # 404 is expected while the repo is still private (GitHub hides private
        # repos from anonymous API calls) or before the first published release.
        # It's not an error worth alarming about — auto-update simply pauses
        # until the repo is public. Anything else is a real warning.
        if e.code == 404:
            logger.info("[updater] releases API 404 — repo is private or has no "
                        "published release yet; auto-update paused.")
        else:
            logger.warning(f"[updater] check failed: HTTP {e.code} {e.reason}")
        return {"current": current, "latest": None, "update_available": False,
                "url": "", "notes": "", "error": f"HTTP {e.code}"}
    except Exception as e:
        logger.warning(f"[updater] check failed: {e}")
        return {"current": current, "latest": None, "update_available": False,
                "url": "", "notes": "", "error": str(e)}

    available = (
        bool(latest["tag"])
        and bool(latest["url"])
        and _parse_version(latest["tag"]) > _parse_version(current)
    )
    return {
        "current": current,
        "latest": latest["tag"],
        "update_available": available,
        "url": latest["url"],
        "notes": latest["notes"],
    }


def _content_root(extracted: Path) -> Path:
    entries = [p for p in extracted.iterdir() if not p.name.startswith("__MACOSX")]
    if len(entries) == 1 and entries[0].is_dir():
        return entries[0]
    return extracted


# Files whose absence breaks nothing if we cannot write them: documentation, a
# licence, images, and plugin.json (which Decky keeps root-owned and which only
# ever changes the name, author or flags). Everything else is code, and skipping
# a code file means shipping a half-updated plugin, i.e. a broken one.
_SKIPPABLE_NAMES = {"LICENSE", "LICENSE.md", "NOTICE", "plugin.json"}
_SKIPPABLE_SUFFIXES = {".md", ".txt", ".png", ".jpg", ".jpeg", ".svg", ".webp"}


def _writable_as_us(dst: Path) -> bool:
    """Can we write `dst` without being root?

    Decky leaves the TOP-LEVEL directory and `plugin.json` owned by root and
    chowns everything else to the host user. So there are two cases and only one
    of them works: overwriting a file that already exists and is ours needs
    write permission on the FILE, and succeeds; creating a new entry needs write
    permission on the DIRECTORY, which we do not have. Measured on a real
    install on 2026-09-13.
    """
    if dst.exists():
        return os.access(dst, os.W_OK)
    parent = dst.parent
    while not parent.exists():
        parent = parent.parent
    return os.access(parent, os.W_OK)


def _survey(root: Path, plugin_dir: Path):
    """(blocking, skippable) — what this update will not be able to write."""
    hard, soft = [], []
    for src in root.rglob("*"):
        if src.is_dir():
            continue
        rel = src.relative_to(root)
        dst = plugin_dir / rel
        if _writable_as_us(dst):
            continue
        skippable = (dst.name in _SKIPPABLE_NAMES
                     or dst.suffix.lower() in _SKIPPABLE_SUFFIXES)
        (soft if skippable else hard).append(rel)
    return hard, soft


def _apply_blocking() -> None:
    latest = _fetch_latest_blocking()
    if _parse_version(latest["tag"]) <= _parse_version(get_current_version()):
        raise RuntimeError("no newer version")
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        zip_path = tmp / "update.zip"
        _download(latest["url"], latest["digest"], zip_path)

        extract_dir = tmp / "x"
        _unpack(zip_path, extract_dir)

        root = _content_root(extract_dir)

        # Survey BEFORE writing anything. The old loop wrote as it went and
        # raised on the first impossible file, leaving the plugin half updated —
        # part old code, part new — which is far worse than no update at all.
        hard, soft = _survey(root, PLUGIN_DIR)
        if hard:
            names = ", ".join(sorted(str(h) for h in hard)[:6])
            raise PermissionError(
                f"this version touches files the plugin cannot write itself "
                f"({names}) — a Decky install is required")
        if soft:
            logger.info("[updater] skipped (non-essential, not writable): "
                        + ", ".join(sorted(str(x) for x in soft)))

        skip = set(soft)
        for src in root.rglob("*"):
            rel = src.relative_to(root)
            dst = PLUGIN_DIR / rel
            if src.is_dir():
                if _writable_as_us(dst) or dst.exists():
                    dst.mkdir(parents=True, exist_ok=True)
            elif rel not in skip:
                dst.parent.mkdir(parents=True, exist_ok=True)
                _replace_file(src, dst)


def _replace_file(src: Path, dst: Path) -> None:
    """Copy src over dst via a same-directory tmp file + atomic os.replace.

    shutil.copy2 ends with a chmod on the destination, which a non-root
    process cannot do on root-owned files even when they are world-writable —
    so updates failed on root-owned installs. os.replace only needs write
    permission on the parent directory, and the replaced file then belongs to
    the current user, healing such installs one update at a time.

    But Decky only root-owns the plugin's top-level directory and plugin.json
    at install time (every other file gets chowned to the host user
    recursively) — so on a real install it's the *directory* that's
    unwritable, while dst itself, if it already exists, usually isn't.
    tmp+rename can't work there (creating the tmp file needs directory write
    too), but overwriting an existing file's content only needs write
    permission on the file itself — fall back to that.
    """
    tmp_dst = dst.parent / (dst.name + ".skullkey-new")
    try:
        shutil.copyfile(src, tmp_dst)
        shutil.copymode(src, tmp_dst)  # our own file: keeps +x on binaries
        if dst.suffix in (".sh", ".py"):
            # chmod on the tmp (ours) — chmod-ing a root-owned dst was the
            # same EPERM trap as copy2's copystat.
            os.chmod(tmp_dst, 0o755)
        os.replace(tmp_dst, dst)
        return
    except PermissionError:
        try:
            os.unlink(tmp_dst)
        except OSError:
            pass
        if not dst.exists() or not os.access(dst, os.W_OK):
            raise
    except OSError:
        try:
            os.unlink(tmp_dst)
        except OSError:
            pass
        raise

    # Non-atomic (a crash mid-write leaves dst truncated), but src was already
    # downloaded and extracted successfully before this ever runs, and the
    # alternative here is a guaranteed Permission denied.
    with open(src, "rb") as s, open(dst, "wb") as d:
        shutil.copyfileobj(s, d)
    shutil.copymode(src, dst)
    if dst.suffix in (".sh", ".py"):
        os.chmod(dst, 0o755)


async def apply() -> dict:
    """{"ok": True} ou {"ok": False, "error": "…"} — l'erreur remonte au QAM
    (avant, un échec — ex. Permission denied sur une install root-owned —
    laissait le bouton bloqué sur « installation » pour toujours)."""
    try:
        loop = asyncio.get_running_loop()
        await loop.run_in_executor(None, _apply_blocking)
        logger.info("[updater] update unpacked")
        return {"ok": True}
    except PermissionError as e:
        logger.error(f"[updater] apply failed: {e}")
        # Files are replaced via os.replace (only needs directory write
        # access), so reaching this means a *directory* is not writable.
        return {"ok": False,
                "error": f"Permission denied ({getattr(e, 'filename', '')}) — "
                         "run: sudo chown -R $(id -un) "
                         f"{PLUGIN_DIR} then retry"}
    except Exception as e:
        logger.error(f"[updater] apply failed: {e}")
        return {"ok": False, "error": str(e)}
