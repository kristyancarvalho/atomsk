import isolation
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts/system/bluetooth.py"

RFKILL = """#!/bin/sh
echo "rfkill $*" >> "$FAKE_LOG"
echo unblocked > "$FAKE_STATE/radio"
"""

BLUETOOTHCTL = """#!/bin/sh
echo "bluetoothctl $*" >> "$FAKE_LOG"
if [ "$1" = power ] && [ "$2" = on ] && [ "$(cat "$FAKE_STATE/radio")" = blocked ]; then
    echo "Failed to set power on: org.bluez.Error.Blocked"
    exit 1
fi
if [ "$1" = power ] && [ -f "$FAKE_STATE/broken" ]; then
    exit 1
fi
echo "Changing power $2 succeeded"
"""


class BluetoothPowerTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        root = Path(self.temp.name)
        self.bin = root / "bin"
        self.state = root / "state"
        self.bin.mkdir()
        self.state.mkdir()
        self.log = root / "log"
        (self.state / "radio").write_text("blocked\n")
        for name, body in (("rfkill", RFKILL), ("bluetoothctl", BLUETOOTHCTL)):
            path = self.bin / name
            path.write_text(body)
            path.chmod(0o755)

    def run_script(self, *args):
        env = dict(os.environ)
        env.update(PATH=f"{self.bin}:{env['PATH']}", FAKE_LOG=str(self.log), FAKE_STATE=str(self.state))
        return subprocess.run([sys.executable, str(SCRIPT), *args], capture_output=True, text=True, env=env, timeout=30)

    def calls(self):
        return self.log.read_text().splitlines() if self.log.exists() else []

    def test_power_on_unblocks_the_radio_first(self):
        result = self.run_script("power", "on")
        self.assertEqual(result.returncode, 0, result.stderr)
        calls = self.calls()
        self.assertEqual(calls[0], "rfkill unblock bluetooth")
        self.assertIn("bluetoothctl power on", calls)

    def test_power_off_leaves_the_radio_alone(self):
        result = self.run_script("power", "off")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(self.calls(), ["bluetoothctl power off"])

    def test_failed_power_reports_an_error_status(self):
        (self.state / "broken").write_text("")
        self.assertNotEqual(self.run_script("power", "on").returncode, 0)
        self.assertNotEqual(self.run_script("power", "off").returncode, 0)

    def test_connect_forwards_the_address(self):
        self.assertEqual(self.run_script("connect", "AA:BB").returncode, 0)
        self.assertEqual(self.calls(), ["bluetoothctl connect AA:BB"])

    def test_missing_arguments_print_usage(self):
        result = self.run_script("power")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("usage", result.stderr)


if __name__ == "__main__":
    unittest.main()
