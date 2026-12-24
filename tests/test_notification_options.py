import isolation
import json
import os
from pathlib import Path
import subprocess
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]
CLI = ROOT / "scripts/atomsk-shell"
QUICKSHELL = ROOT / "config/quickshell"


class NotificationOptionTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.config = Path(temporary.name) / "user.json"
        self.cache = Path(temporary.name) / "cache"
        self.config.write_text((ROOT / "config/user.json").read_text(encoding="utf-8"), encoding="utf-8")
        self.environment = dict(os.environ, ATOMSK_ROOT=str(ROOT), ATOMSK_CONFIG=str(self.config), ATOMSK_CACHE_DIR=str(self.cache))

    def run_cli(self, *arguments):
        return subprocess.run([str(CLI), *arguments], env=self.environment, text=True, capture_output=True, check=False)

    def saved(self):
        return json.loads(self.config.read_text(encoding="utf-8"))["shell"]

    def read(self, relative):
        return (QUICKSHELL / relative).read_text(encoding="utf-8")

    def test_defaults_are_the_centered_top_popup_at_the_normal_size(self):
        self.assertEqual(self.run_cli("notifications", "align", "get").stdout, "center\n")
        self.assertEqual(self.run_cli("notifications", "position", "get").stdout, "top\n")
        self.assertEqual(self.run_cli("notifications", "size", "get").stdout, "2\n")

    def test_every_option_is_persisted_and_read_back(self):
        cases = (
            (("align", "set", "left"), "notificationAlign", "left"),
            (("align", "set", "right"), "notificationAlign", "right"),
            (("position", "set", "bottom"), "notificationPosition", "bottom"),
            (("size", "set", "0"), "notificationSize", 0),
            (("size", "set", "4"), "notificationSize", 4),
        )
        for arguments, key, expected in cases:
            with self.subTest(arguments=arguments):
                result = self.run_cli("notifications", *arguments)
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertEqual(self.saved()[key], expected)
                self.assertEqual(self.run_cli("notifications", arguments[0], "get").stdout, f"{expected}\n")

    def test_values_are_validated(self):
        for arguments in (("align", "set", "middle"), ("position", "set", "side"), ("size", "set", "5"), ("size", "set", "-1")):
            with self.subTest(arguments=arguments):
                self.assertNotEqual(self.run_cli("notifications", *arguments).returncode, 0)

    def test_invalid_stored_values_fall_back_to_the_defaults(self):
        value = json.loads(self.config.read_text(encoding="utf-8"))
        value["shell"].update(notificationAlign="sideways", notificationPosition=7, notificationSize=True)
        self.config.write_text(json.dumps(value), encoding="utf-8")
        self.assertEqual(self.run_cli("notifications", "align", "get").stdout, "center\n")
        self.assertEqual(self.run_cli("notifications", "position", "get").stdout, "top\n")
        self.assertEqual(self.run_cli("notifications", "size", "get").stdout, "2\n")

    def test_settings_reset_restores_the_options(self):
        for arguments in (("align", "set", "right"), ("position", "set", "bottom"), ("size", "set", "4")):
            self.assertEqual(self.run_cli("notifications", *arguments).returncode, 0)
        self.assertEqual(self.run_cli("settings", "reset").returncode, 0)
        saved = self.saved()
        self.assertEqual((saved["notificationAlign"], saved["notificationPosition"], saved["notificationSize"]), ("center", "top", 2))

    def test_the_size_table_has_five_increasing_scales_with_the_normal_size_at_one(self):
        scales = [entry["scale"] for entry in json.loads((ROOT / "config/theme/presets.json").read_text(encoding="utf-8"))["notificationSize"]]
        self.assertEqual(len(scales), 5)
        self.assertEqual(scales, sorted(scales))
        self.assertEqual(scales[2], 1)

    def test_the_popup_follows_the_options(self):
        popup = self.read("panels/NotificationPopup.qml")
        for token in (
            "anchors.top: !atBottom",
            "anchors.bottom: atBottom",
            'anchors.left: horizontalAlign === "left"',
            'anchors.right: horizontalAlign === "right"',
            "Design.notificationScale(controller.notificationSize)",
            "verticalLayoutDirection: popup.atBottom ? ListView.BottomToTop : ListView.TopToBottom",
            "transformOrigin: Item.TopLeft",
        ):
            self.assertIn(token, popup)

    def test_settings_expose_the_options(self):
        panel = self.read("panels/SettingsPanel.qml")
        for name in ("notificationAlign", "notificationPosition", "notificationSize"):
            self.assertIn(f"id: {name}\n", panel)
            self.assertIn(f"{name}.activeFocus", panel)
        start = panel.index("id: notificationSize\n")
        options = next(line for line in panel[start:panel.index("value:", start)].splitlines() if line.strip().startswith("options:"))
        self.assertEqual(options.count("I18n.tr("), 5)

    def test_settings_expose_the_test_button(self):
        panel = self.read("panels/SettingsPanel.qml")
        self.assertIn("id: notificationTest\n", panel)
        self.assertIn("notificationTest.activeFocus", panel)
        self.assertIn("onClicked: panel.controller.sendTestNotification()", panel)
        self.assertLess(panel.index("id: notificationTest\n"), panel.index("id: animationPack\n"))
        controller = self.read("ShellController.qml")
        self.assertIn('"notifications", "test"', controller)

    def test_the_test_notification_is_not_hidden_by_open_panels_or_do_not_disturb(self):
        controller = self.read("ShellController.qml")
        self.assertIn("readonly property bool popupsHidden: floatingSurfacesSuppressed && !notificationPreview", controller)
        self.assertIn("notificationPreview = true", controller)
        self.assertIn("id: notificationPreviewTimer", controller)
        shell = self.read("shell.qml")
        self.assertIn("notificationServer.doNotDisturb && !shellController.notificationPreview", shell)
        self.assertIn("if (shellController.popupsHidden) {", shell)
        self.assertIn("suppressed: shellController.popupsHidden ||", shell)
        self.assertNotIn("shellController.floatingSurfacesSuppressed)", shell.replace("floatingSurfacesSuppressed: shellController.floatingSurfacesSuppressed,", ""))

    def test_test_command_sends_the_given_text_through_the_notification_service(self):
        with tempfile.TemporaryDirectory() as temporary:
            log = Path(temporary) / "log"
            busctl = Path(temporary) / "busctl"
            busctl.write_text('#!/bin/sh\nprintf "%s\\n" "$*" >> "$FAKE_LOG"\n', encoding="utf-8")
            busctl.chmod(0o755)
            environment = dict(self.environment, PATH=f"{temporary}:{os.environ['PATH']}", FAKE_LOG=str(log))
            result = subprocess.run([str(CLI), "notifications", "test", "--title", "Hello", "--body", "World"], env=environment, text=True, capture_output=True, check=False)
            self.assertEqual(result.returncode, 0, result.stderr)
            call = log.read_text(encoding="utf-8")
            self.assertIn("org.freedesktop.Notifications", call)
            self.assertIn("Hello World", call)
            self.assertEqual(self.saved(), json.loads((ROOT / "config/user.json").read_text(encoding="utf-8"))["shell"])

    def test_test_command_reports_a_missing_service(self):
        with tempfile.TemporaryDirectory() as temporary:
            busctl = Path(temporary) / "busctl"
            busctl.write_text('#!/bin/sh\necho unreachable >&2\nexit 1\n', encoding="utf-8")
            busctl.chmod(0o755)
            environment = dict(self.environment, PATH=f"{temporary}:{os.environ['PATH']}")
            result = subprocess.run([str(CLI), "notifications", "test"], env=environment, text=True, capture_output=True, check=False)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("unreachable", result.stderr)


class BarHookTests(unittest.TestCase):
    def read(self, relative):
        return (QUICKSHELL / relative).read_text(encoding="utf-8")

    def test_the_hook_is_a_clipped_ring_with_no_shader(self):
        hook = self.read("components/SurfaceHook.qml")
        self.assertIn("clip: true", hook)
        self.assertIn("border.width: hook.radius", hook)
        for forbidden in ("ShaderEffect", "Canvas", "Shape"):
            self.assertNotIn(forbidden, hook)

    def test_the_overlay_draws_eight_candidate_hooks_from_the_surface_geometry(self):
        overlay = self.read("panels/MorphOverlay.qml")
        self.assertIn("readonly property int hookRadius: controller.barHooks ? Design.windowRadius : 0", overlay)
        self.assertIn("model: 8", overlay)
        self.assertEqual(overlay.count("shown: touches"), 8)
        self.assertIn("hookRoom * 2", overlay)
        self.assertIn("if (hookRadius > 0)", overlay)

    def test_the_radius_comes_from_the_window_rounding_presets(self):
        self.assertIn("Design.windowRadii = parsed.cornerRadius.map(preset => preset.window)", self.read("shell.qml"))
        self.assertIn("windowRadii[cornerRadiusPreset]", self.read("Design.qml"))

    def test_settings_expose_the_toggle(self):
        panel = self.read("panels/SettingsPanel.qml")
        self.assertIn("id: barHooks\n", panel)
        self.assertIn("panel.controller.setBarHooks(!panel.controller.barHooks)", panel)
        self.assertIn("barHooks.activeFocus", panel)


if __name__ == "__main__":
    unittest.main()
