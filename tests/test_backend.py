import isolation
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]


class BackendLauncherTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.base = Path(temporary.name)
        self.scripts = self.base / "runtime/scripts/system"
        self.scripts.mkdir(parents=True)
        shutil.copy(ROOT / "scripts/system/backend", self.scripts / "backend")
        self.tools = self.base / "tools"
        self.fake(self.tools / "python3", "python")

    def fake(self, path, name):
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(f'#!/bin/sh\necho {name} "$@"\n')
        path.chmod(0o755)

    def launch(self, *arguments, **environment):
        result = subprocess.run(
            [str(self.scripts / "backend"), *arguments],
            env={"PATH": f"{self.tools}:/usr/bin:/bin", **environment},
            text=True, capture_output=True, check=False,
        )
        return result.stdout.strip().replace(str(self.scripts) + "/", "")

    def test_without_the_binary_the_python_provider_runs(self):
        self.assertEqual(self.launch("state", "auto", "--power-saver"), "python state-daemon.py auto --power-saver")
        self.assertEqual(self.launch("apps"), "python desktop-index.py watch")
        self.assertEqual(self.launch("clients"), "python desktop-index.py clients-watch")
        self.assertEqual(self.launch("monitoring", "{}"), "python monitoring-daemon.py {}")

    def test_the_binary_is_preferred_unless_python_is_requested(self):
        self.fake(self.base / "runtime/bin/atomskd", "atomskd")
        self.assertEqual(self.launch("state", "wlan0"), "atomskd state wlan0")
        self.assertEqual(self.launch("apps", ATOMSK_BACKEND="python"), "python desktop-index.py watch")


if __name__ == "__main__":
    unittest.main()
