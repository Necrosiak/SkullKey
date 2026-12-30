"""#17, second review: archive limits, links, pinned downloads, no free downloader."""
import contextlib
import hashlib
import importlib.util
import io
import json
import os
import re
import shutil
import sys
import tarfile
import tempfile
import unittest
import zipfile
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / "defaults" / "scripts"
sys.path.insert(0, str(SCRIPTS))
import archives  # noqa: E402


def zipped(**files):
    out = io.BytesIO()
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
        for name, data in files.items():
            z.writestr(name.replace("__", "."), data)
    return out.getvalue()


class Base(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.tmp = Path(tmp.name)
        self.dest = self.tmp / "dest"
        self.dest.mkdir()


class Limits(Base):
    def tar(self, *members):
        path = self.tmp / "a.tar.xz"
        with tarfile.open(path, "w:xz") as t:
            for name, kind, value in members:
                info = tarfile.TarInfo(name)
                info.type = kind
                if kind == tarfile.REGTYPE:
                    info.size = len(value)
                    t.addfile(info, io.BytesIO(value))
                else:
                    info.linkname = value
                    t.addfile(info)
        return path

    def test_zip_and_tar_over_the_limits_are_refused(self):
        bomb = self.tmp / "b.zip"
        bomb.write_bytes(zipped(a=b"0" * 5000, b=b"0"))
        tar = self.tar(("a", tarfile.REGTYPE, b"0" * 5000), ("b", tarfile.REGTYPE, b"0"))
        for limits in ({"max_bytes": 4999}, {"max_files": 1}):
            with self.assertRaises(archives.ArchiveError):
                archives.extract_zip(bomb, self.dest, **limits)
            with self.assertRaises(archives.ArchiveError):
                archives.extract_tar(tar, self.dest, **limits)
            shutil.rmtree(self.dest)
            self.dest.mkdir()
        archives.extract_zip(bomb, self.dest)
        archives.extract_tar(tar, self.dest)
        self.assertEqual((self.dest / "a").stat().st_size, 5000)

    def test_an_archive_bigger_than_the_free_space_is_refused(self):
        z = self.tmp / "b.zip"
        z.write_bytes(zipped(a=b"0" * 5000))
        with mock.patch.object(archives.shutil, "disk_usage", return_value=mock.Mock(free=100)):
            with self.assertRaises(archives.ArchiveError):
                archives.extract_zip(z, self.dest)
        self.assertEqual(list(self.dest.iterdir()), [])

    def test_links_that_lead_outside_are_refused(self):
        for kind, target in ((tarfile.SYMTYPE, "/etc/passwd"), (tarfile.SYMTYPE, "../../x"),
                             (tarfile.LNKTYPE, "/etc/passwd"), (tarfile.LNKTYPE, "../x")):
            with self.assertRaises(tarfile.FilterError):
                archives.extract_tar(self.tar(("link", kind, target)), self.dest)
            self.assertFalse(os.path.lexists(self.dest / "link"))
        archives.extract_tar(self.tar(("a", tarfile.REGTYPE, b"x"), ("ok", tarfile.SYMTYPE, "a")), self.dest)
        self.assertEqual((self.dest / "ok").read_bytes(), b"x")

    def test_every_tool_is_checked_before_unpacking(self):
        z = self.tmp / "b.7z"
        z.write_bytes(zipped(a=b"0" * 5000, b=b"0"))
        tools = [x for x in ("7z", "bsdtar", "unar") if shutil.which(x)]
        if not tools:
            self.skipTest("no archive tool is installed")
        for tool in tools:
            with self.subTest(tool):
                self.assertTrue(archives.check_listing(z, self.dest, tool, max_bytes=5001, max_files=2))
                for limits in ({"max_bytes": 5000}, {"max_files": 1}):
                    with self.assertRaises(archives.ArchiveError):
                        archives.check_listing(z, self.dest, tool, **limits)

    # What the tools print for a rar with a folder, a 5000-byte file and a 1-byte file.
    LISTINGS = {
        "unrar": "\nArchive: a.rar\nDetails: RAR 5\n\n        Name: d/a\n        Type: File\n        Size: 5000\n"
                 " Packed size: 20\n\n        Name: b\n        Type: File\n        Size: 1\n Packed size: 1\n\n"
                 "        Name: d\n        Type: Directory\n    Modified: 2026-12-30\n\n",
        "unar": json.dumps({"lsarContents": [
            {"XADFileName": "d/a", "XADFileSize": 5000}, {"XADFileName": "b", "XADFileSize": 1},
            {"XADFileName": "d", "XADIsDirectory": 1}]}),
        "bsdtar": "-rw-r--r--  0 0      0        5000 Dec 30 10:00 d/a\n-rw-r--r--  0 0      0           1 Dec 30 10:00 b\n"
                  "drwxr-xr-x  0 0      0           0 Dec 30 10:00 d\n",
    }
    # The same, with one size the tool does not know.
    UNKNOWN = {"unrar": ("Size: 1\n", "Size: ?\n"), "unar": ('"XADFileSize": 1}', '"x": 1}'),
               "bsdtar": ("0           1 Dec", "0           ? Dec")}

    def listed(self, tool, text, code=0, **limits):
        done = mock.Mock(returncode=code, stdout=text.encode())
        with mock.patch.object(archives.subprocess, "run", return_value=done), \
             mock.patch.object(archives.shutil, "which", return_value="/usr/bin/x"):
            return archives.check_listing("a.rar", self.dest, tool, **limits)

    def test_the_tools_for_rar_have_the_same_limits(self):
        for tool, text in self.LISTINGS.items():
            with self.subTest(tool):
                self.assertTrue(self.listed(tool, text, max_bytes=5001, max_files=3))
                for limits in ({"max_bytes": 5000}, {"max_files": 2}):
                    with self.assertRaises(archives.ArchiveError):
                        self.listed(tool, text, **limits)

    def test_what_cannot_be_counted_is_not_unpacked(self):
        for tool, text in self.LISTINGS.items():
            with self.subTest(tool):
                old, new = self.UNKNOWN[tool]
                self.assertIn(old, text)
                self.assertFalse(self.listed(tool, text.replace(old, new)))
                self.assertFalse(self.listed(tool, text, code=2))
                self.assertFalse(self.listed(tool, ""))
        import ports
        commands = []
        with mock.patch.object(ports.shutil, "which", return_value="/usr/bin/x"), \
             mock.patch.object(ports.archives, "check_listing", return_value=False), \
             mock.patch.object(ports.subprocess, "run", side_effect=lambda cmd, **k: commands.append(cmd)):
            with self.assertRaises(RuntimeError):
                ports._extract_external("a.rar", self.dest)
        self.assertEqual(commands, [])

    def test_a_link_left_by_an_outside_tool_is_refused(self):
        (self.dest / "in").write_text("x")
        (self.dest / "ok").symlink_to("in")
        archives.refuse_outside_links(self.dest)
        (self.dest / "bad").symlink_to("/etc")
        with self.assertRaises(archives.ArchiveError):
            archives.refuse_outside_links(self.dest)


class Pinned(Base):
    def setUp(self):
        super().setUp()
        spec = importlib.util.spec_from_file_location("mihoyo17", SCRIPTS / "Extensions/MiHoYo/mihoyo.py")
        self.m = importlib.util.module_from_spec(spec)
        with mock.patch.dict(os.environ, {"DECKY_PLUGIN_RUNTIME_DIR": str(self.tmp)}):
            spec.loader.exec_module(self.m)
        self.state = {"games": {}}
        self.good = zipped(jadeite__exe=b"new", game_payload__dll=b"new")
        jadeite = self.tmp / "jadeite"
        for name, value in (("RUNTIME_DIR", str(self.tmp)), ("JADEITE_DIR", str(jadeite)),
                            ("JADEITE_EXE", str(jadeite / "jadeite.exe")),
                            ("JADEITE_PIN", str(self.tmp / "pin" / "jadeite.json")),
                            ("load_state", lambda: dict(self.state)), ("save_state", self.state.update)):
            p = mock.patch.object(self.m, name, value)
            p.start()
            self.addCleanup(p.stop)
        (self.tmp / "pin").mkdir()
        (self.tmp / "pin" / "jadeite.json").write_text(self.pin("v5.0.1", self.good))
        self.online = OSError("offline")

    @staticmethod
    def pin(tag, data):
        return json.dumps({"tag": tag, "sha256": hashlib.sha256(data).hexdigest()})

    def run_with(self, data):
        """data answers for the archive, self.online for the pin on our main branch."""
        urls = []

        def get(url, limit=None):
            if url == self.m.JADEITE_PIN_URL:
                if isinstance(self.online, Exception):
                    raise self.online
                return self.online
            urls.append(url)
            return data
        with mock.patch.object(self.m, "_download_bytes", side_effect=get), \
                contextlib.redirect_stderr(io.StringIO()):
            return self.m.ensure_jadeite(), urls

    def test_the_known_file_is_installed_once(self):
        exe, _ = self.run_with(self.good)
        self.assertEqual(Path(exe).read_bytes(), b"new")
        self.assertEqual(self.state["jadeite_tag"], "v5.0.1")
        self.assertEqual(self.run_with(b"")[1], [])

    def test_another_file_is_refused_and_leaves_nothing(self):
        with self.assertRaises(RuntimeError):
            self.run_with(zipped(jadeite__exe=b"evil"))
        self.assertFalse((self.tmp / "jadeite").exists())
        self.assertNotIn("jadeite_tag", self.state)
        self.assertEqual(sorted(p.name for p in self.tmp.iterdir()), ["dest", "pin"])

    def test_an_older_copy_survives_a_failed_update_then_moves(self):
        old = self.tmp / "jadeite"
        old.mkdir()
        (old / "jadeite.exe").write_bytes(b"old")
        self.state["jadeite_tag"] = "v4"
        self.run_with(b"bad")
        self.assertEqual((old / "jadeite.exe").read_bytes(), b"old")
        self.assertEqual(self.state["jadeite_tag"], "v4")
        self.run_with(self.good)
        self.assertEqual((old / "jadeite.exe").read_bytes(), b"new")

    def test_a_newer_checked_version_arrives_without_a_new_plugin(self):
        self.run_with(self.good)
        newer = zipped(jadeite__exe=b"newer")
        self.online = self.pin("v5.0.10", newer).encode()
        exe, urls = self.run_with(newer)
        self.assertEqual(Path(exe).read_bytes(), b"newer")
        self.assertEqual(self.state["jadeite_tag"], "v5.0.10")
        self.assertEqual(urls, ["https://codeberg.org/mkrsym1/jadeite/releases/download/v5.0.10/v5.0.10.zip"])
        self.online = OSError("offline")  # the shipped, older pin must not undo it
        self.assertEqual(self.run_with(self.good)[1], [])
        self.assertEqual(Path(exe).read_bytes(), b"newer")

    def test_an_older_or_unreadable_answer_changes_nothing(self):
        evil = "../../evil/v9.9.9"
        for answer in (self.pin("v5.0.0", b"x"), self.pin(evil, b"x"), "{}", "[]", "<html>",
                       '{"tag": "v9.9.9", "sha256": "short"}', '{"tag": "v9.9.9", "sha256": null}'):
            self.online = answer.encode()
            with contextlib.redirect_stderr(io.StringIO()), \
                    mock.patch.object(self.m, "_download_bytes", return_value=self.online):
                self.assertEqual(self.m._jadeite_pin()[0], "v5.0.1", answer)

    def test_the_shipped_pin_is_readable(self):
        raw = (SCRIPTS / "Extensions/MiHoYo/jadeite.json").read_text()
        self.assertRegex(self.m._read_jadeite_pin(raw)[0], r"^v\d")

    def test_hpatchz_is_checked_too(self):
        with mock.patch.object(self.m, "HPATCHZ_DIR", str(self.tmp / "hp")), \
                mock.patch.object(self.m, "_download_bytes", return_value=b"evil"):
            self.assertIsNone(self.m.ensure_hpatchz())
        self.assertFalse((self.tmp / "hp").exists())
        for arch in ("linux64", "linux_arm64", "linux_arm32"):
            self.assertRegex(self.m.HDIFFPATCH_SHA256[arch], r"^[0-9a-f]{64}$")


class Sources(unittest.TestCase):
    def test_no_free_downloader_and_no_disabled_tls(self):
        for path in [ROOT / "main.py", ROOT / "updater.py", *SCRIPTS.rglob("*.py")]:
            code = path.read_text(encoding="utf-8")
            self.assertNotIn("download_custom_backend", code, path)
            self.assertIsNone(re.search(r"ssl\s*=\s*False|CERT_NONE|_create_unverified|filter=\"(tar|fully_trusted)\"", code), path)


if __name__ == "__main__":
    unittest.main()
