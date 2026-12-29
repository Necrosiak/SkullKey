"""#17: archives, updates, the local port, the logs and the dependencies."""
import ast
import asyncio
import hashlib
import importlib.util
import io
import json
import os
import re
import secrets
import shutil
import sys
import tarfile
import tempfile
import types
import unittest
import zipfile
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
TREE = ast.parse((ROOT / "main.py").read_text(encoding="utf-8"))


def from_main(*names, cls=None, **env):
    """The real code of main.py, without what it needs from Decky on import."""
    body = TREE.body if cls is None else next(n for n in TREE.body if getattr(n, "name", "") == cls).body
    keep = [n for n in body if getattr(n, "name", "") in names
            or (isinstance(n, ast.Assign) and getattr(n.targets[0], "id", "") in names)]
    if cls:
        keep = [ast.ClassDef(name=cls, bases=[], keywords=[], body=keep, decorator_list=[], type_params=[])]
    env = {"os": os, "re": re, "shutil": shutil, "json": json, "secrets": secrets, "asyncio": asyncio, **env}
    exec(compile(ast.fix_missing_locations(ast.Module(keep, [])), "main.py", "exec"), env)
    return env


class ProtonArchive(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.steam = Path(self.tmp.name) / "steam"
        self.dest = self.steam / "compatibilitytools.d"
        self.dest.mkdir(parents=True)
        self.extract = from_main("_extract_proton")["_extract_proton"]

    def archive(self, *members):
        path = Path(self.tmp.name) / "a.tar"
        with tarfile.open(path, "w") as tf:
            for name, kind, value in (("P/compatibilitytool.vdf", tarfile.REGTYPE, "x"), *members):
                info = tarfile.TarInfo(name)
                info.type = kind
                if kind == tarfile.REGTYPE:
                    info.size = len(value)
                    tf.addfile(info, io.BytesIO(value.encode()))
                else:
                    info.linkname = value
                    tf.addfile(info)
        return path

    def refused(self, *members):
        with self.assertRaises(Exception):
            self.extract(self.archive(*members), str(self.dest))
        self.assertEqual(os.listdir(self.dest), [])
        self.assertEqual(os.listdir(self.steam), ["compatibilitytools.d"])     # no staging left
        self.assertEqual(sorted(os.listdir(self.tmp.name)), ["a.tar", "steam"])  # nothing outside

    def test_a_link_cannot_carry_a_file_outside(self):
        self.refused(("P/out", tarfile.SYMTYPE, "../../.."), ("P/out/evil", tarfile.REGTYPE, "x"))
        self.refused(("P/out", tarfile.SYMTYPE, self.tmp.name), ("P/out/evil", tarfile.REGTYPE, "x"))

    def test_nothing_is_written_through_a_link_even_inside(self):
        self.refused(("P/in", tarfile.SYMTYPE, "."), ("P/in/evil", tarfile.REGTYPE, "x"))

    def test_hard_links_names_and_devices(self):
        self.refused(("P/h", tarfile.LNKTYPE, "../../a.tar"))
        self.refused(("../evil", tarfile.REGTYPE, "x"))
        self.refused(("/tmp/skullkey-evil", tarfile.REGTYPE, "x"))
        self.refused(("P/fifo", tarfile.FIFOTYPE, ""))

    def test_a_normal_build_replaces_the_old_one_and_keeps_its_links(self):
        (self.dest / "P").mkdir()
        (self.dest / "P/old").touch()
        self.extract(self.archive(("P/lib/a.so.1", tarfile.REGTYPE, "lib"), ("P/lib/a.so", tarfile.SYMTYPE, "a.so.1"),
                                  ("P/bin/a", tarfile.SYMTYPE, "../lib/a.so")), str(self.dest))
        self.assertEqual((self.dest / "P/bin/a").read_text(), "lib")
        self.assertTrue((self.dest / "P/bin/a").is_symlink())
        self.assertFalse((self.dest / "P/old").exists())
        self.assertEqual(os.listdir(self.steam), ["compatibilitytools.d"])


class Logs(unittest.TestCase):
    CODE = "SECRETcode0123"

    def test_a_sign_in_code_never_reaches_the_log(self):
        lines = []
        log = lambda m, *a: lines.append(str(m))
        logger = types.SimpleNamespace(info=log, error=log, warning=log)

        async def run(cmd, input_data="", **_):
            return {"stdout": json.dumps({"Type": "Success", "Content": {"code": self.CODE}})}
        env = from_main("_SECRET_WORD", "_SECRET_VALUE", "_redact", shlex=__import__("shlex"),
                        decky_plugin=types.SimpleNamespace(logger=logger))
        env.update(from_main("call_script", "execute_action", cls="Helper", **{k: v for k, v in env.items() if k != "__builtins__"}))
        helper = env["Helper"]
        helper.verbose, helper.pyexec_subprocess = True, staticmethod(run)
        helper.get_action = staticmethod(lambda *_: {"Command": "./scripts/skullkey.sh Epic login-code"})
        asyncio.run(helper.call_script("./scripts/skullkey.sh", "Epic", "login-code", self.CODE, input_data=self.CODE))
        asyncio.run(helper.execute_action("EpicLogin", "LoginWithCode", self.CODE, input_data=self.CODE))
        self.assertTrue(any("login-code" in l for l in lines))
        self.assertNotIn(self.CODE, "\n".join(lines))

    def test_values_are_hidden_and_the_rest_stays_readable(self):
        redact = from_main("_SECRET_WORD", "_SECRET_VALUE", "_redact")["_redact"]
        for text in ("x?code=" + self.CODE, '{"access_token": "%s"}' % self.CODE, "password: " + self.CODE):
            self.assertNotIn(self.CODE, redact(text))
        self.assertEqual(redact("./scripts/skullkey.sh Epic download Fortnite"), "./scripts/skullkey.sh Epic download Fortnite")


class LocalPort(unittest.TestCase):
    def test_only_steam_with_the_session_key_gets_in(self):
        class Socket:
            def __init__(self, **_): self.closed, self.code = False, None
            async def prepare(self, _): pass
            async def receive_str(self, timeout=None):
                if first is None:
                    raise asyncio.TimeoutError
                return first
            async def close(self, code=1000): self.closed, self.code = True, code
            def __aiter__(self): return self
            async def __anext__(self): raise StopAsyncIteration
        web = types.SimpleNamespace(WebSocketResponse=Socket, Response=lambda status: status)
        helper = from_main("ws_handler", "websocket_token", "WS_ORIGIN", cls="Helper", web=web,
                           decky_plugin=mock.MagicMock())["Helper"]
        steam, key = "https://steamloopback.host", helper.websocket_token

        def ask(origin, message):
            nonlocal first
            first = message
            request = types.SimpleNamespace(headers={"Origin": origin} if origin else {}, query={"token": key})
            return asyncio.run(helper.ws_handler(request))
        first = None
        good = json.dumps({"token": key})
        for origin in ("https://evil.example", None, "null"):
            self.assertEqual(ask(origin, good), 403)
        for message in (None, "", "[]", "{}", key, '{"token": "é"}', '{"token": null}', '{"action": "install_dependencies"}'):
            self.assertEqual(ask(steam, message).code, 1008, message)
        self.assertEqual(ask(steam, good).code, 1000)
        self.assertGreater(len(key), 30)

    def test_the_key_never_goes_in_an_address(self):
        for name in ("main.py", "src/About.tsx"):
            self.assertNotRegex((ROOT / name).read_text(encoding="utf-8"), r"[?&]token=")

    def test_it_listens_on_ipv4_loopback_only(self):
        self.assertIn('web.TCPSite(Helper.runner, "127.0.0.1", port)', (ROOT / "main.py").read_text())


class Updates(unittest.TestCase):
    def setUp(self):
        spec = importlib.util.spec_from_file_location("sk_updater17", ROOT / "updater.py")
        self.u = importlib.util.module_from_spec(spec)
        with mock.patch.dict(sys.modules, {"decky_plugin": None}):
            spec.loader.exec_module(self.u)
        self.dir = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.dir)

    def download(self, url, data=b"zip", digest=None):
        opener = mock.Mock()
        opener.open.return_value = io.BytesIO(data)
        digest = "sha256:" + hashlib.sha256(data).hexdigest() if digest is None else digest
        with mock.patch.object(self.u.urllib.request, "build_opener", return_value=opener):
            self.u._download(url, digest, self.dir / "z")

    def test_only_this_repository_and_only_the_published_file(self):
        good = "https://github.com/Necrosiak/SkullKey/releases/download/v9/SkullKey.zip"
        self.download(good)
        for bad in ("file:///etc/passwd", "http://github.com/Necrosiak/SkullKey/releases/download/v9/a.zip",
                    "https://github.com/other/SkullKey/releases/download/v9/a.zip", "https://evil.example/a.zip", ""):
            with self.assertRaises(RuntimeError):
                self.download(bad)
        for digest in ("", "sha256:" + "0" * 64):
            with self.assertRaises(RuntimeError):
                self.download(good, digest=digest)

    def test_redirects_stay_on_github(self):
        ok = self.u._allowed
        self.assertTrue(ok("https://release-assets.githubusercontent.com/x"))
        for bad in ("http://github.com/x", "https://github.com.evil.example/x", "https://evilgithubusercontent.com/x",
                    "https://github.com@evil.example/x", "https://github.com:8443/x", "file:///x"):
            self.assertFalse(ok(bad), bad)
        with self.assertRaises(RuntimeError):
            self.u._GitHubOnly().redirect_request(None, None, 302, "", {}, "https://evil.example/x")

    def test_the_interface_cannot_choose_the_address(self):
        self.assertEqual(self.u.apply.__code__.co_argcount, 0)

    def test_a_path_outside_the_archive_is_refused(self):
        with zipfile.ZipFile(self.dir / "z", "w") as z:
            z.writestr("../evil", "x")
        with self.assertRaises(RuntimeError):
            self.u._unpack(self.dir / "z", self.dir / "x")


class Dependencies(unittest.TestCase):
    def test_every_python_package_is_pinned_and_hashed(self):
        for store in ("Epic", "Amazon"):
            folder = ROOT / "defaults/scripts/Extensions" / store
            self.assertIn("--require-hashes", (folder / "install_deps.sh").read_text())
            text = re.sub(r"\\\n", " ", (folder / "requirements.txt").read_text())
            for line in filter(None, (l for l in text.splitlines() if not l.startswith("#"))):
                self.assertRegex(line, r"^[\w-]+==[\d.]+( ; python_version [<>=]+ \"3\.11\")? +--hash=sha256:[0-9a-f]{64}")

    def test_versions_agree(self):
        epic = ROOT / "defaults/scripts/Extensions/Epic"
        version = re.search(r'LEGENDARY_VERSION="([\d.]+)"', (epic / "install_deps.sh").read_text())[1]
        self.assertIn(f"legendary-gl=={version} ", (epic / "requirements.txt").read_text())
        self.assertRegex((ROOT / "defaults/scripts/Extensions/Amazon/install_deps.sh").read_text(), r'NILE_COMMIT="[0-9a-f]{40}"')


if __name__ == "__main__":
    unittest.main()
