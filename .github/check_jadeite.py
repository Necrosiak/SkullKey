"""Weekly: opens an issue when Jadeite has a release newer than the one we checked.

It never changes the pinned version itself: jadeite.json is only edited by hand,
once the new file has been looked at."""
import hashlib
import json
import os
import re
import subprocess
import sys
import urllib.request

REPO = "https://codeberg.org/mkrsym1/jadeite"
API = "https://codeberg.org/api/v1/repos/mkrsym1/jadeite/releases/latest"
PIN = os.path.join(os.path.dirname(__file__), "..", "defaults", "scripts",
                   "Extensions", "MiHoYo", "jadeite.json")
MAX = 32 << 20


def version(tag):
    m = re.fullmatch(r"v(\d{1,4})\.(\d{1,4})\.(\d{1,4})", str(tag))
    return tuple(map(int, m.groups())) if m else None


def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": "SkullKey-CI"})
    with urllib.request.urlopen(req, timeout=30) as r:
        data = r.read(MAX + 1)
    if len(data) > MAX:
        raise RuntimeError("download larger than expected")
    return data


def main(get=get, run=subprocess.run):
    with open(PIN) as f:
        pinned = json.load(f)["tag"]
    tag = json.loads(get(API)).get("tag_name")
    if version(tag) is None:
        print(f"::error::unexpected Jadeite version name: {str(tag)[:40]!r}")
        return 1
    if version(tag) <= version(pinned):
        print(f"Jadeite {pinned} is still the latest.")
        return 0
    title = f"Jadeite {tag} is available"
    known = json.loads(run(["gh", "issue", "list", "--state", "all", "--limit", "500", "--json", "title"],
                           check=True, capture_output=True, text=True).stdout)
    if any(i["title"] == title for i in known):
        print(f"Already reported: {title}")
        return 0
    digest = hashlib.sha256(get(f"{REPO}/releases/download/{tag}/{tag}.zip")).hexdigest()
    body = (f"SkullKey uses Jadeite {pinned}. Upstream has released {tag}: {REPO}/releases/tag/{tag}\n\n"
            f"SHA-256 of `{tag}.zip` as downloaded by this check:\n\n```\n{digest}\n```\n\n"
            "Nothing changes for players until the new version has been checked and "
            "`defaults/scripts/Extensions/MiHoYo/jadeite.json` is updated on `main`.\n\n"
            "_Opened automatically by the weekly check._")
    run(["gh", "issue", "create", "--title", title, "--body", body, "--label", "enhancement"], check=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
