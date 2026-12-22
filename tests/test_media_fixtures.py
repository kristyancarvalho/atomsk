import isolation
import json
import os
from pathlib import Path
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
FIXTURES = ROOT / "scripts/dev/media/fixtures"


def shim(name, *arguments):
    environment = dict(os.environ, PATH=f"{FIXTURES / 'bin'}:{os.environ['PATH']}")
    return subprocess.run([name, *arguments], env=environment, text=True, capture_output=True, check=True).stdout


class MediaFixtureTests(unittest.TestCase):
    def test_weather_fixture_replaces_the_network_request(self):
        with tempfile.TemporaryDirectory() as directory:
            environment = dict(os.environ, ATOMSK_WEATHER_FIXTURE=str(FIXTURES / "weather.json"), ATOMSK_CONFIG=str(Path(directory) / "user.json"), ATOMSK_CACHE_DIR=directory)
            result = subprocess.run([str(ROOT / "scripts/system/weather.py")], env=environment, text=True, capture_output=True, check=True)
        weather = json.loads(result.stdout)
        self.assertEqual(weather["city"], "Lisbon")
        self.assertIsInstance(weather["temperature"], float)
        self.assertGreater(weather["updatedAt"], 0)

    def test_network_shim_answers_every_query_the_daemon_makes(self):
        self.assertEqual(shim("nmcli", "-t", "-f", "TYPE,NAME,DEVICE", "connection", "show", "--active").split(":")[:2], ["wifi", "Atomsk Lab"])
        self.assertIn(":wifi", shim("nmcli", "-t", "-f", "DEVICE,TYPE", "device", "status"))
        self.assertEqual(shim("nmcli", "-t", "-f", "WIFI", "general").strip(), "enabled")
        self.assertTrue(shim("nmcli", "-t", "-f", "IN-USE,SIGNAL,SSID", "device", "wifi", "list").startswith("*:88:Atomsk Lab"))

    def test_network_panel_records_are_complete(self):
        listing = shim("nmcli", "--mode", "multiline", "--terse", "--escape", "no", "--fields", "IN-USE,SSID,SIGNAL,SECURITY", "device", "wifi", "list", "--rescan", "auto")
        self.assertEqual(listing.count("SSID:"), 5)
        profiles = shim("nmcli", "--mode", "multiline", "--terse", "--escape", "no", "--fields", "UUID,TYPE,TIMESTAMP", "connection", "show")
        uuid = profiles.splitlines()[0].split(":", 1)[1]
        self.assertEqual(shim("nmcli", "--get-values", "802-11-wireless.ssid", "connection", "show", "uuid", uuid).strip(), "Atomsk Lab")

    def test_bluetooth_shim_lists_neutral_devices(self):
        self.assertIn("Powered: yes", shim("bluetoothctl", "show"))
        self.assertEqual(shim("bluetoothctl", "devices", "Paired").count("Device "), 3)
        self.assertIn("Studio Headphones", shim("bluetoothctl", "devices", "Connected"))

    def test_audio_and_brightness_shims_match_the_expected_formats(self):
        self.assertEqual(shim("wpctl", "get-volume", "@DEFAULT_AUDIO_SINK@").split()[1], "0.62")
        self.assertEqual(shim("brightnessctl", "-m").split(",")[3], "70%")

    def test_battery_fixture_reports_a_discharging_battery(self):
        battery = FIXTURES / "power_supply/BAT0"
        self.assertEqual((battery / "type").read_text().strip(), "Battery")
        self.assertEqual(int((battery / "capacity").read_text()), 76)


if __name__ == "__main__":
    unittest.main()
