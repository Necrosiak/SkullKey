"""Store engines reach existing installs, and dead ports leave the catalogue."""
import contextlib
import io
import json
import os
import stat
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

SCRIPTS = Path(__file__).resolve().parents[1] / "defaults" / "scripts"
EPIC = SCRIPTS / "Extensions" / "Epic"
sys.path.insert(0, str(SCRIPTS))
import ports  # noqa: E402


def write_exe(path, body):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("#!/bin/sh\n" + body + "\n", newline="\n")
    path.chmod(path.stat().st_mode | stat.S_IEXEC)


@unittest.skipIf(os.name == "nt", "shell scripts")
class LegendaryEngine(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.home = Path(self.tmp.name)
        self.venv = self.home / ".local/share/skullkey-legendary"
        # An old flatpak is installed, like on the first Bazzite setups.
        write_exe(self.home / "bin/flatpak", "exit 0")
        self.env = {"HOME": str(self.home), "PATH": f"{self.home}/bin:/usr/bin:/bin",
                    "DECKY_PLUGIN_DIR": str(self.home / "plugin"),
                    "DECKY_PLUGIN_RUNTIME_DIR": str(self.home / "run"),
                    "SK_ACCOUNT_DIR": str(self.home / "account")}

    def make_venv(self, python="exit 0"):
        write_exe(self.venv / "bin/legendary", "exit 0")
        write_exe(self.venv / "bin/python", python)

    def check(self):
        return subprocess.run(["bash", str(EPIC / "install_deps.sh"), "check"], env=self.env).returncode

    def engine(self):
        # Only the engine choice, at the top of settings.sh.
        head = (EPIC / "settings.sh").read_text(encoding="utf-8").split("# multi-comptes")[0]
        out = subprocess.run(["bash", "-c", head + '\necho "$LEGENDARY"'], env=self.env,
                             capture_output=True, text=True)
        return out.stdout.strip()

    def test_old_flatpak_alone_is_outdated(self):
        self.assertNotEqual(self.check(), 0)

    def test_venv_without_the_expected_version_is_updated_once(self):
        self.make_venv()
        self.assertNotEqual(self.check(), 0)
        script = (EPIC / "install_deps.sh").read_text(encoding="utf-8")
        version = script.split('LEGENDARY_VERSION="')[1].split('"')[0]
        (self.venv / "skullkey-version").write_text(version + "\n")
        self.assertEqual(self.check(), 0)

    def test_flatpak_serves_until_the_venv_works(self):
        self.assertIn("run com.github.derrod.legendary", self.engine())
        self.make_venv(python="exit 1")
        self.assertIn("run com.github.derrod.legendary", self.engine())
        self.make_venv()
        self.assertEqual(self.engine(), str(self.venv / "bin/legendary"))


class GonePorts(unittest.TestCase):
    def names(self, apps, installed="false"):
        out = io.StringIO()
        with mock.patch.object(ports, "load_state", return_value={"apps": apps}), \
                mock.patch.object(ports, "_cover_url", return_value=""), contextlib.redirect_stdout(out):
            ports.action_getgames(installed=installed)
        return {g["ShortName"] for g in json.loads(out.getvalue())["Content"]["Games"]}

    def test_gone_ports_are_hidden(self):
        self.assertFalse(self.names({}) & ports.GONE)
        self.assertEqual(len(self.names({})), len([p for p in ports.PORTS if p["shortname"] not in ports.GONE]))

    def test_an_installed_gone_port_stays(self):
        apps = {"ng2recomp": {"installed": True, "steamClientID": "42"}}
        self.assertIn("ng2recomp", self.names(apps))
        self.assertIn("ng2recomp", self.names(apps, installed="true"))


if __name__ == "__main__":
    unittest.main()
