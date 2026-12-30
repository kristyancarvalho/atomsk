import isolation
import json
import os
from pathlib import Path
import subprocess
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]


class PackagingTests(unittest.TestCase):
    def test_colloid_uses_gtk_window_buttons(self):
        patch = (ROOT / "config/matugen/colloid-matugen.patch").read_text(encoding="utf-8")
        self.assertIn("+$window_button: 'normal';", patch)

    def test_installer_invalidates_colloid_when_source_patch_changes(self):
        installer = (ROOT / "install.sh").read_text(encoding="utf-8")
        self.assertIn('colloid_patch_hash=$(sha256sum "$runtime_root/config/matugen/colloid-matugen.patch"', installer)
        self.assertIn('$(cat "$colloid_theme/.atomsk-patch.sha256" 2>/dev/null || true) != "$colloid_patch_hash"', installer)

    def test_system_install_is_home_independent(self):
        with tempfile.TemporaryDirectory() as temporary:
            stage = Path(temporary)
            result = subprocess.run(
                ["make", "install-system", "PREFIX=/usr", f"DESTDIR={stage}"],
                cwd=ROOT,
                text=True,
                capture_output=True,
                check=False,
            )
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertTrue((stage / "usr/bin/atomsk-shell").is_file())
            self.assertEqual(os.readlink(stage / "usr/bin" / ("hypr" + "ism-shell")), "atomsk-shell")
            self.assertTrue(os.access(stage / "usr/bin/atomsk-shell", os.X_OK))
            self.assertTrue((stage / "usr/bin/atomsk-media-lock-indicator").is_file())
            self.assertTrue(os.access(stage / "usr/bin/atomsk-media-lock-indicator", os.X_OK))
            self.assertTrue((stage / "usr/share/atomsk/config/quickshell/shell.qml").is_file())
            self.assertTrue((stage / "usr/share/atomsk/scripts/system/keyboard_backend.py").is_file())
            self.assertTrue((stage / "usr/share/atomsk/scripts/system/media-lock-indicator.py").is_file())
            self.assertTrue((stage / "usr/share/applications/atomsk-keyboard-setup.desktop").is_file())
            self.assertTrue((stage / "usr/share/applications/atomsk-screenshot.desktop").is_file())
            self.assertTrue((stage / "usr/share/licenses/atomsk-shell/LICENSE").is_file())
            self.assertTrue((stage / "usr/share/atomsk/config/quickshell/lockscreen.qml").is_file())
            self.assertTrue((stage / "usr/share/atomsk/config/lockscreen/widgets.json").is_file())
            pixie = stage / "usr/share/atomsk/themes/atomsk-pixie"
            self.assertTrue((pixie / "Main.qml").is_file())
            self.assertTrue((pixie / "components/Clock.qml").is_file())
            self.assertTrue((pixie / "components/PowerBar.qml").is_file())
            self.assertTrue((pixie / "components/SessionLogo.qml").is_file())
            self.assertTrue((pixie / "assets/logos/hyprland.svg").is_file())
            self.assertTrue((pixie / "assets/logos/qtile.png").is_file())
            self.assertTrue((pixie / "ORIGIN.md").is_file())
            self.assertTrue(os.access(stage / "usr/share/atomsk/scripts/system/lockscreen", os.X_OK))
            pam = stage / "etc/pam.d/atomsk-lock"
            self.assertEqual(pam.stat().st_mode & 0o777, 0o644)
            self.assertIn("auth       include      system-auth", pam.read_text(encoding="utf-8"))
            self.assertEqual([path.name.split(".")[0] for path in stage.rglob("*.pyc")], ["atomsk_cli"])
            self.assertFalse((stage / "home").exists())

    def test_lock_pam_service_is_a_protected_backup_file_in_every_package(self):
        for recipe in ("packaging/aur/atomsk-shell/PKGBUILD.in", "packaging/aur/atomsk-shell-git/PKGBUILD"):
            text = (ROOT / recipe).read_text(encoding="utf-8")
            self.assertIn("backup=('etc/pam.d/atomsk-lock')", text, recipe)
            self.assertIn("'hyprlock'", text, recipe)
        installer = (ROOT / "install.sh").read_text(encoding="utf-8")
        self.assertIn('if [[ ! -e $lock_pam_service ]]; then', installer)

    def test_pixie_sddm_preserves_keyboard_authentication_and_logo_contracts(self):
        theme = ROOT / "themes/atomsk-pixie"
        main = (theme / "Main.qml").read_text(encoding="utf-8")
        self.assertIn("import QtQuick.VirtualKeyboard", main)
        self.assertIn("InputPanel {", main)
        self.assertIn("Qt.inputMethod.show()", main)
        self.assertIn("Qt.inputMethod.hide()", main)
        self.assertIn("if (authenticating || !username", main)
        self.assertIn("sddm.login(username.trim(), passwordField.text, sessionIndex)", main)
        self.assertIn("sessionCount", main)
        self.assertIn("power: sddm", main)
        self.assertIn("power.canSuspend", (theme / "components/PowerBar.qml").read_text(encoding="utf-8"))
        self.assertIn("power.canReboot", (theme / "components/PowerBar.qml").read_text(encoding="utf-8"))
        self.assertIn("power.canPowerOff", (theme / "components/PowerBar.qml").read_text(encoding="utf-8"))
        self.assertIn("height: 56", main)
        self.assertIn("height: parent.height", main)
        self.assertIn('["dwl",', main)
        self.assertIn('identities[i][0] === "dwl"', main)
        for identity in ("hyprland", "dwm", "kdeplasma", "gnome", "xfce", "sway", "i3", "qtile", "awesomewm", "bspwm", "cinnamon", "mate", "lxde", "lxqt", "desktop"):
            self.assertTrue(any((theme / "assets/logos" / f"{identity}.{suffix}").is_file() for suffix in ("svg", "png")), identity)

    def test_staged_cli_discovers_resources_and_initializes_user_config(self):
        with tempfile.TemporaryDirectory() as temporary:
            stage = Path(temporary) / "stage"
            home = Path(temporary) / "home"
            subprocess.run(
                ["make", "install-system", "PREFIX=/usr", f"DESTDIR={stage}"],
                cwd=ROOT,
                stdout=subprocess.DEVNULL,
                check=True,
            )
            environment = {
                **os.environ,
                "HOME": str(home),
                "XDG_CACHE_HOME": str(home / ".cache"),
                "XDG_CONFIG_HOME": str(home / ".config"),
                "XDG_DATA_HOME": str(home / ".local/share"),
                "XDG_STATE_HOME": str(home / ".local/state"),
                "ATOMSK_ROOT": str(stage / "usr/share/atomsk"),
                "ATOMSK_CONFIG": str(home / ".config/atomsk/user.json"),
                "ATOMSK_SKIP_SERVICE_ENABLE": "1",
            }
            cli = stage / "usr/bin/atomsk-shell"
            initialized = subprocess.run([cli, "init"], env=environment, text=True, capture_output=True, check=False)
            self.assertEqual(initialized.returncode, 0, initialized.stderr)
            config = json.loads((home / ".config/atomsk/user.json").read_text(encoding="utf-8"))
            self.assertEqual(config["language"], "en")
            keyboard_help = subprocess.run([cli, "keyboard", "--help"], env=environment, text=True, capture_output=True, check=False)
            services_help = subprocess.run([cli, "services", "--help"], env=environment, text=True, capture_output=True, check=False)
            self.assertEqual(keyboard_help.returncode, 0, keyboard_help.stderr)
            self.assertEqual(services_help.returncode, 0, services_help.stderr)
            self.assertIn("list", services_help.stdout)
            self.assertIn("add", services_help.stdout)
            self.assertIn("remove", services_help.stdout)
            self.assertTrue((home / ".config/hypr").is_symlink())
            self.assertTrue((home / ".local/share/applications/atomsk-keyboard-setup.desktop").is_symlink())
            self.assertTrue((home / ".local/share/applications/atomsk-screenshot.desktop").is_symlink())

    def test_aur_channels_share_runtime_dependencies(self):
        stable = (ROOT / "packaging/aur/atomsk-shell/PKGBUILD.in").read_text(encoding="utf-8")
        vcs = (ROOT / "packaging/aur/atomsk-shell-git/PKGBUILD").read_text(encoding="utf-8")
        stable_dependencies = stable[stable.index("depends=("):stable.index("\n)\n", stable.index("depends=("))]
        vcs_dependencies = vcs[vcs.index("depends=("):vcs.index("\n)\n", vcs.index("depends=("))]
        self.assertEqual(stable_dependencies, vcs_dependencies)
        self.assertIn("'satty'", stable_dependencies)
        self.assertIn("archive/refs/tags/v${pkgver}.tar.gz", stable)
        self.assertNotIn("'SKIP'", stable)
        self.assertIn("git+${url}.git#branch=main", vcs)
        self.assertIn("provides=(\"atomsk-shell=${pkgver}\")", vcs)
        former = "hypr" + "ism"
        self.assertIn(f"conflicts=('atomsk-shell' '{former}-shell' '{former}-shell-git')", vcs)
        self.assertIn(f"replaces=('{former}-shell-git')", vcs)
        self.assertIn(f"conflicts=('{former}-shell' '{former}-shell-git')", stable)
        self.assertIn(f"replaces=('{former}-shell')", stable)
        self.assertIn('source=("atomsk-shell-${pkgver}.tar.gz::', stable)
        self.assertIn('cd "atomsk-${pkgver}"', stable)
        self.assertIn("  cd atomsk\n", vcs)
        record = "printf '%s\\n' \"$pkgver\" >\"$pkgdir/usr/share/atomsk/VERSION\""
        self.assertIn(record, stable)
        self.assertIn(record, vcs)

    def test_aur_workflows_prepare_git_before_checkout(self):
        for workflow_name in ("aur-stable.yml", "aur-git.yml"):
            workflow = (ROOT / ".github/workflows" / workflow_name).read_text(encoding="utf-8")
            self.assertLess(workflow.index("pacman -Syu"), workflow.index("actions/checkout"))
            self.assertIn("fetch-depth: 0", workflow)
            self.assertIn("fetch-tags: true", workflow)
            self.assertLess(workflow.index("actions/checkout"), workflow.index("chown -R aurbuilder"))

    def test_focused_monitor_shortcut_does_not_capture_full_desktop(self):
        keybindings = (ROOT / "config/hypr/modules/keybindings.lua").read_text(encoding="utf-8")
        self.assertIn('bind(mod .. " + SHIFT + F", cli .. " screenshot monitor",', keybindings)
        self.assertNotIn('cli .. " screenshot full")', keybindings)


class InstalledCliTests(unittest.TestCase):
    def test_the_installed_cli_is_a_compiled_module_behind_a_launcher(self):
        with tempfile.TemporaryDirectory() as temporary:
            stage = Path(temporary) / "stage"
            subprocess.run(["make", "install-system", "PREFIX=/usr", f"DESTDIR={stage}"], cwd=ROOT, stdout=subprocess.DEVNULL, check=True)
            scripts = stage / "usr/share/atomsk/scripts"
            self.assertTrue(list((scripts / "__pycache__").glob("atomsk_cli.*.pyc")))
            for command in (stage / "usr/bin/atomsk-shell", scripts / "atomsk-shell"):
                with self.subTest(command=command.name):
                    result = subprocess.run(
                        [str(command), "--help"],
                        env={"PATH": "/usr/bin:/bin", "HOME": temporary, "PYTHONDONTWRITEBYTECODE": "1"},
                        text=True, capture_output=True, check=False,
                    )
                    self.assertEqual(result.returncode, 0, result.stderr)
                    self.assertIn("usage: atomsk-shell", result.stdout)


if __name__ == "__main__":
    unittest.main()
