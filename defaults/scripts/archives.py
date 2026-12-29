"""Unpack downloaded archives inside limits (#17).

An archive says how much it holds before anything is written, so one that is far
bigger than it should be, or that points outside its folder, is refused before
it can fill the disk. The limits are wide: they stop an archive bomb, not a big game."""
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


def check_7z(archive, dest, tool, **limits):
    """7z and rar: read the listing first, Python cannot open them."""
    budget = Budget(dest, **limits)
    listing = subprocess.run([tool, "l", "-slt", "-ba", str(archive)],
                             capture_output=True, timeout=300)
    if listing.returncode != 0:
        return False                # this 7z cannot read it: another tool will try
    for size in re.findall(r"^Size = (\d*)", listing.stdout.decode("utf-8", "replace"), re.M):
        budget.add(int(size or 0))
    return True


def refuse_outside_links(root):
    """After an outside tool: no link may lead out of the folder."""
    base = os.path.realpath(root)
    for folder, dirs, files in os.walk(root):
        for name in dirs + files:
            path = os.path.join(folder, name)
            if os.path.islink(path) and os.path.commonpath([base, os.path.realpath(path)]) != base:
                raise ArchiveError(f"Unsafe link in this archive: {name}")
