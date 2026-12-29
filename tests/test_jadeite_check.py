"""The weekly check opens one issue per new Jadeite version, and never edits the pin."""
import contextlib
import hashlib
import importlib.util
import io
import json
import types
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("check_jadeite", ROOT / ".github/check_jadeite.py")
check = importlib.util.module_from_spec(spec)
spec.loader.exec_module(check)


class Check(unittest.TestCase):
    def go(self, tag, titles=()):
        calls = []

        def run(cmd, **_):
            calls.append(cmd)
            return types.SimpleNamespace(stdout=json.dumps([{"title": t} for t in titles]))

        def get(url):
            return json.dumps({"tag_name": tag}).encode() if url == check.API else b"zip"
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = check.main(get, run)
        return code, [c for c in calls if "create" in c]

    def test_nothing_new(self):
        pinned = json.loads(Path(check.PIN).read_text())["tag"]
        self.assertEqual(self.go(pinned), (0, []))
        self.assertEqual(self.go("v0.0.1"), (0, []))

    def test_a_new_version_is_reported_once_with_its_checksum(self):
        code, made = self.go("v99.0.0")
        self.assertEqual((code, len(made)), (0, 1))
        self.assertIn("Jadeite v99.0.0 is available", made[0])
        self.assertIn(hashlib.sha256(b"zip").hexdigest(), made[0][made[0].index("--body") + 1])
        self.assertEqual(self.go("v99.0.0", ["Jadeite v99.0.0 is available"]), (0, []))

    def test_a_strange_name_fails_without_an_issue(self):
        for tag in ("v1; rm", "../x", None, "v99.0.0\n@someone"):
            self.assertEqual(self.go(tag), (1, []))


if __name__ == "__main__":
    unittest.main()
