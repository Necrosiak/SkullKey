"""An automatic update must never stop the other plugins (a live, a call)."""
import ast
import asyncio
import pathlib
import unittest
from unittest import mock

ROOT = pathlib.Path(__file__).resolve().parent.parent
MAIN = (ROOT / "main.py").read_text(encoding="utf-8")


class FakeUpdater:
    def __init__(self, result, enabled=True, available=True):
        self.result, self.enabled, self.available = result, enabled, available
        self.applied = 0

    def is_autoupdate_enabled(self):
        return self.enabled

    async def check(self):
        return {"update_available": self.available, "latest": "v9.9.9",
                "current": "0.0.1", "url": "x"}

    async def apply(self, _url):
        self.applied += 1
        return self.result


def run(updater):
    """The real function, without what main.py needs from Decky on import."""
    tree = ast.parse(MAIN)
    fn = next(n for n in tree.body if getattr(n, "name", "") == "_auto_update_check")

    async def _recheck(u):
        return await u.check()

    class NoWait:
        @staticmethod
        async def sleep(_seconds):
            return None
    env = {"updater": updater, "_recheck": _recheck, "asyncio": NoWait,
           "decky_plugin": mock.MagicMock(), "_PENDING_UPDATE": None}
    exec(compile(ast.Module([fn], []), "main.py", "exec"), env)
    asyncio.run(env["_auto_update_check"]())
    return env["_PENDING_UPDATE"]


class AutoUpdate(unittest.TestCase):
    def test_installed_is_not_a_failure(self):
        self.assertEqual(run(FakeUpdater({"ok": True})),
                         {"version": "v9.9.9", "reload": True})

    def test_failure_is_reported(self):
        self.assertEqual(run(FakeUpdater({"ok": False, "error": "disk full"})), {"version": "v9.9.9", "error": "disk full"})

    def test_nothing_when_disabled_or_up_to_date(self):
        for u in (FakeUpdater({"ok": True}, enabled=False), FakeUpdater({"ok": True}, available=False)):
            self.assertIsNone(run(u))
            self.assertEqual(u.applied, 0)

    def test_the_loader_is_never_restarted(self):
        for name in ("main.py", "updater.py"):
            for node in ast.walk(ast.parse((ROOT / name).read_text(encoding="utf-8"))):
                if isinstance(node, (ast.List, ast.Tuple)):
                    words = [e.value for e in node.elts if isinstance(e, ast.Constant)]
                    self.assertFalse("systemctl" in words and any("plugin_loader" in str(w) for w in words), name)

    def test_the_frontend_tells_installed_from_failed(self):
        src = (ROOT / "src/index.tsx").read_text(encoding="utf-8")
        self.assertRegex(src, r"notice\.reload\s*\? `Update \$\{notice\.version\} installed")


if __name__ == "__main__":
    unittest.main()
