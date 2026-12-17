"""Contracts against author release metadata and real native launch wrappers."""
import json
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "defaults" / "scripts"))
import ports
import ports_i18n

FIXTURES = json.loads((Path(__file__).parent / "fixtures" / "ports_linux_dec2026.json").read_text())


class CuratedLinuxPortsTests(unittest.TestCase):
    def test_selects_observed_author_asset_and_excludes_other_platforms(self):
        for fixture in FIXTURES:
            with self.subTest(port=fixture["shortname"]):
                port = ports.APPS[fixture["shortname"]]
                self.assertEqual(port["repo"], fixture["repo"])
                self.assertEqual(port["kind"], fixture["kind"])
                self.assertEqual(port["exe"], fixture["exe"])
                pattern = re.compile(port["asset"], re.I)
                self.assertRegex(fixture["asset"], pattern)
                for release in fixture["releases"]:
                    for asset in release["assets"]:
                        name = asset["name"]
                        if re.search(r"windows|win64|win32|macos|android|aarch64|arm64|\.sha256$|\.sig$|\.manifest$", name, re.I):
                            self.assertIsNone(pattern.search(name), name)

    def test_every_language_has_complete_description_and_original_file_hint(self):
        for fixture in FIXTURES:
            name = fixture["shortname"]
            self.assertEqual(set(ports_i18n.DESCS[name]), set(ports_i18n.LANGS), name)
            for lang in ports_i18n.LANGS:
                with self.subTest(port=name, lang=lang), patch.object(ports_i18n, "machine_lang_code", return_value=lang):
                    self.assertTrue(ports_i18n.desc_for(name))
                    self.assertTrue(ports_i18n.needs_line(ports.APPS[name]))
                    self.assertNotIn("{technical}", ports_i18n.desc_for(name))

    def test_top_level_script_wins_over_internal_binary_with_similar_name(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "libexec").mkdir()
            (root / "libexec" / "Yakumo").write_bytes(b"\x7fELF" + b"x" * 1024)
            launcher = root / "yakumo"
            launcher.write_text("#!/bin/sh\n")
            with patch.object(ports, "port_dir", return_value=root):
                self.assertEqual(ports.find_exe(ports.APPS["yakumo"]), launcher)

    def test_native_script_runs_in_release_folder_and_preserves_arguments(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            bundle = root / "release folder's name"
            bundle.mkdir()
            exe = bundle / "game launcher"
            exe.write_text(f"#!{sys.executable}\nimport json,os,sys\nprint(json.dumps([os.getcwd(),sys.argv[1:]]))\n")
            exe.chmod(0o755)
            port = {"shortname": "fixture", "kind": "archive", "cwd": "exe"}
            with patch.object(ports, "port_dir", return_value=root), patch.object(ports, "SCRIPTS_DIR", root / "scripts"):
                script = ports.write_launch_script(port, exe)
                result = subprocess.run([str(script), "argument with spaces", "$literal"], check=True, capture_output=True, text=True)
                self.assertEqual(json.loads(result.stdout), [str(bundle), ["argument with spaces", "$literal"]])
                port.pop("cwd")
                script = ports.write_launch_script(port, exe)
                result = subprocess.run([str(script)], check=True, capture_output=True, text=True)
                self.assertEqual(json.loads(result.stdout)[0], str(root))

    def test_copy_hint_uses_installed_release_folder_without_changing_old_paths(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            exe = root / "nested" / "game"
            with patch.object(ports, "port_dir", return_value=root), patch.object(ports, "find_exe", return_value=exe):
                self.assertEqual(ports.game_data_dir({"data_at_exe": True, "data_subdir": "assets/recomplauncher"}), exe.parent / "assets/recomplauncher")
                self.assertEqual(ports.game_data_dir({}), root)
                self.assertEqual(ports.game_data_dir({"datadir": "/custom/game"}), Path("/custom/game"))
            with patch.object(ports, "port_dir", return_value=root), patch.object(ports, "find_exe", return_value=None):
                self.assertEqual(ports.game_data_dir({"data_at_exe": True, "data_subdir": "game"}), root / "game")


if __name__ == "__main__":
    unittest.main()
