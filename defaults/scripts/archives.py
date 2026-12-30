"""Unpack downloaded archives inside limits (#17).

An archive says how much it holds before anything is written, so one that is far
bigger than it should be, or that points outside its folder, is refused before
it can fill the disk. The limits are wide: they stop an archive bomb, not a big game."""
import json
import os
import re
import shutil
import subprocess
import tarfile
import zipfile

GIB = 1 << 30
MAX_FILES = 300_000
MAX_BYTES = 60 * GIB


class ArchiveError(RuntimeError):
    pass


class Budget:
    def __init__(self, dest, max_files=MAX_FILES, max_bytes=MAX_BYTES):
        self.files, self.bytes = 0, 0
        self.max_files = max_files
        self.max_bytes = min(max_bytes, shutil.disk_usage(dest).free)

    def add(self, size):
        self.files += 1
        self.bytes += max(0, size)
        if self.files > self.max_files or self.bytes > self.max_bytes:
            raise ArchiveError("This archive is too large, or the disk is full.")


def extract_zip(archive, dest, **limits):
    budget = Budget(dest, **limits)
    with zipfile.ZipFile(archive) as z:
        for info in z.infolist():
            budget.add(info.file_size)
        z.extractall(dest)          # drops "..", absolute paths and links by itself


def extract_tar(archive, dest, mode="r:*", **limits):
    """One pass: a member is counted and checked right before it is written."""
    budget = Budget(dest, **limits)

    def check(member, path):
        budget.add(member.size)
        return tarfile.data_filter(member, path)

    with tarfile.open(archive, mode) as t:
        t.extractall(dest, filter=check)


def _sizes_7z(tool, archive):
    out = _listing([tool, "l", "-slt", "-ba", str(archive)])
    return None if out is None else [n or "0" for n in re.findall(r"^Size = (.*?)\s*$", out, re.M)]


def _sizes_unrar(tool, archive):
    out = _listing([tool, "lt", "-p-", str(archive)])       # -p-: never ask for a password
    if out is None:
        return None
    # Only a folder may have no size.
    return [(re.search(r"^\s*Size: *(\S+)", block, re.M)
             or [0, "0" if re.search(r"^\s*Type: Directory", block, re.M) else "?"])[1]
            for block in re.split(r"^\s*Name: ", out, flags=re.M)[1:]]


def _sizes_unar(tool, archive):
    # unar comes with lsar, which lists the same archives.
    out = _listing(["lsar", "-j", str(archive)]) if shutil.which("lsar") else None
    try:
        return None if out is None else [
            "0" if e.get("XADIsDirectory") else str(e.get("XADFileSize"))
            for e in json.loads(out)["lsarContents"]]
    except (ValueError, KeyError, TypeError, AttributeError):
        return None


def _sizes_bsdtar(tool, archive):
    out = _listing([tool, "-tvf", str(archive)])
    if out is None:
        return None
    # Like "ls -l": rights, links, owner, group, size. A line read wrong is not a number.
    return [(re.match(r"\S{10,11}\s+\d+\s+\S+\s+\S+\s+(\d+)\s", line) or [0, "?"])[1]
            for line in out.splitlines() if line.strip()]


_SIZES = {"7z": _sizes_7z, "7za": _sizes_7z, "unrar": _sizes_unrar,
          "unar": _sizes_unar, "bsdtar": _sizes_bsdtar}


def _listing(cmd):
    r = subprocess.run(cmd, capture_output=True, timeout=300, stdin=subprocess.DEVNULL,
                       env={**os.environ, "LC_ALL": "C.UTF-8"})
    return r.stdout.decode("utf-8", "replace") if r.returncode == 0 else None


def check_listing(archive, dest, tool, **limits):
    """7z and rar: Python cannot open them, so the tool that will unpack one lists
    it first. False when it cannot say how much it holds: it must not unpack it."""
    budget = Budget(dest, **limits)
    sizes = _SIZES[tool](tool, archive)
    if not sizes or not all(re.fullmatch(r"[0-9]+", size) for size in sizes):
        return False
    for size in sizes:
        budget.add(int(size))
    return True


def refuse_outside_links(root):
    """After an outside tool: no link may lead out of the folder."""
    base = os.path.realpath(root)
    for folder, dirs, files in os.walk(root):
        for name in dirs + files:
            path = os.path.join(folder, name)
            if os.path.islink(path) and os.path.commonpath([base, os.path.realpath(path)]) != base:
                raise ArchiveError(f"Unsafe link in this archive: {name}")
