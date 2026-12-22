import isolation
import json
import os
from pathlib import Path
import subprocess
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]
MIGRATE = ROOT / "scripts/system/migrate-legacy"
FORMER = "hypr" + "ism"
CONFIG = {"language": "pt-BR", "appearance": {"mode": "light"}}


def build_home(home):
    runtime = home / f".local/share/{FORMER}"
    (runtime / "config").mkdir(parents=True)
    (runtime / "scripts").mkdir()
    (runtime / "config/user.json").write_text(json.dumps(CONFIG), encoding="utf-8")
    (runtime / "config/shell").mkdir()
    (runtime / "config/shell/starship.zsh").write_text("# prompt\n", encoding="utf-8")
    config = home / f".config/{FORMER}"
    config.mkdir(parents=True)
    (config / "user.json").symlink_to(runtime / "config/user.json")
    (config / "starship.zsh").symlink_to(runtime / "config/shell/starship.zsh")
    cache = home / f".cache/{FORMER}"
    (cache / "state").mkdir(parents=True)
    (cache / "state/clipboard-event").write_text("1\n", encoding="utf-8")
    state = home / f".local/state/{FORMER}/backups/old"
    state.mkdir(parents=True)
    (state / "marker").write_text("x", encoding="utf-8")
    (home / ".local/bin").mkdir(parents=True)
    (home / f".local/bin/{FORMER}-shell").symlink_to(runtime / "scripts/atomsk-shell")
    (home / ".zshrc").write_text(f'export A=1\nsource "$HOME/.config/{FORMER}/starship.zsh"\nexport B=2\n', encoding="utf-8")


def migrate(home, *arguments):
    environment = {"PATH": os.environ["PATH"], "HOME": str(home)}
    return subprocess.run([str(MIGRATE), *arguments], env=environment, text=True, capture_output=True, check=False)


class MigrationTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.home = Path(self.temporary.name)
        build_home(self.home)

    def tearDown(self):
        self.temporary.cleanup()

    def test_directories_move_and_keep_a_compat_link(self):
        result = migrate(self.home)
        self.assertEqual(result.returncode, 0, result.stderr)
        for kind in (".local/share", ".config", ".cache"):
            new = self.home / kind / "atomsk"
            old = self.home / kind / FORMER
            self.assertTrue(new.is_dir() and not new.is_symlink(), kind)
            self.assertTrue(old.is_symlink(), kind)
            self.assertEqual(os.readlink(old), "atomsk")
        self.assertTrue((self.home / f".local/state/atomsk/backups/old/marker").is_file())
        self.assertFalse((self.home / f".local/state/{FORMER}").exists())

    def test_user_config_survives_byte_for_byte_through_both_paths(self):
        before = (self.home / f".local/share/{FORMER}/config/user.json").read_bytes()
        migrate(self.home)
        self.assertEqual((self.home / ".local/share/atomsk/config/user.json").read_bytes(), before)
        self.assertEqual((self.home / ".config/atomsk/user.json").read_bytes(), before)
        self.assertEqual((self.home / f".config/{FORMER}/user.json").read_bytes(), before)
        self.assertEqual((self.home / f".local/bin/{FORMER}-shell").is_symlink(), True)

    def test_second_run_changes_nothing(self):
        migrate(self.home)
        snapshot = sorted(str(path.relative_to(self.home)) for path in self.home.rglob("*"))
        result = migrate(self.home)
        self.assertEqual(result.returncode, 0)
        self.assertEqual(result.stdout, "")
        self.assertEqual(sorted(str(path.relative_to(self.home)) for path in self.home.rglob("*")), snapshot)

    def test_existing_destination_is_never_overwritten(self):
        target = self.home / ".config/atomsk"
        target.mkdir(parents=True)
        (target / "user.json").write_text('{"keep": true}', encoding="utf-8")
        result = migrate(self.home)
        self.assertEqual(result.returncode, 0)
        self.assertIn("kept untouched", result.stderr)
        self.assertEqual((target / "user.json").read_text(encoding="utf-8"), '{"keep": true}')
        self.assertTrue((self.home / f".config/{FORMER}/user.json").is_symlink())
        self.assertFalse((self.home / f".config/{FORMER}").is_symlink())
        self.assertTrue((target / "starship.zsh").is_symlink())

    def test_missing_entries_are_merged_into_an_existing_destination(self):
        target = self.home / ".cache/atomsk/state"
        target.mkdir(parents=True)
        (target / "config.lock").write_text("", encoding="utf-8")
        result = migrate(self.home)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertTrue((target / "clipboard-event").is_file())
        self.assertTrue((self.home / ".cache/atomsk/state/config.lock").is_file())
        self.assertTrue((self.home / f".cache/{FORMER}").is_symlink())

    def test_dry_run_does_not_touch_anything(self):
        before = sorted(str(path.relative_to(self.home)) for path in self.home.rglob("*"))
        result = migrate(self.home, "--dry-run")
        self.assertEqual(result.returncode, 0)
        self.assertIn("[dry-run]", result.stdout)
        self.assertEqual(sorted(str(path.relative_to(self.home)) for path in self.home.rglob("*")), before)

    def test_shell_startup_line_follows_the_new_path_with_a_backup(self):
        migrate(self.home)
        rc = (self.home / ".zshrc").read_text(encoding="utf-8")
        self.assertIn('source "$HOME/.config/atomsk/starship.zsh"', rc)
        self.assertNotIn(FORMER, rc)
        self.assertTrue((self.home / ".zshrc.pre-atomsk.bak").is_file())
        self.assertIn("export B=2\n", rc)

    def test_symlinked_shell_startup_file_stays_a_symlink(self):
        dotfiles = self.home / "dotfiles"
        dotfiles.mkdir()
        (dotfiles / "bashrc").write_text(f'source "$HOME/.config/{FORMER}/starship.bash"\n', encoding="utf-8")
        (self.home / ".bashrc").symlink_to(dotfiles / "bashrc")
        migrate(self.home)
        self.assertTrue((self.home / ".bashrc").is_symlink())
        self.assertIn("atomsk/starship.bash", (dotfiles / "bashrc").read_text(encoding="utf-8"))

    def test_fresh_home_is_left_alone(self):
        with tempfile.TemporaryDirectory() as empty:
            result = migrate(Path(empty))
            self.assertEqual(result.returncode, 0)
            self.assertEqual(list(Path(empty).iterdir()), [])


class PackagedUpgradeTests(unittest.TestCase):
    def test_init_moves_legacy_state_and_replaces_dangling_links(self):
        with tempfile.TemporaryDirectory() as temporary:
            stage = Path(temporary) / "stage"
            home = Path(temporary) / "home"
            subprocess.run(["make", "install-system", "PREFIX=/usr", f"DESTDIR={stage}"], cwd=ROOT, stdout=subprocess.DEVNULL, check=True)
            legacy = home / f".config/{FORMER}"
            legacy.mkdir(parents=True)
            (legacy / "user.json").write_text(json.dumps({"language": "pt-BR"}), encoding="utf-8")
            (home / ".config/hypr").symlink_to(f"/usr/share/{FORMER}/config/hypr")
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
            result = subprocess.run([stage / "usr/bin/atomsk-shell", "init"], env=environment, text=True, capture_output=True, check=False)
            self.assertEqual(result.returncode, 0, result.stderr)
            config = json.loads((home / ".config/atomsk/user.json").read_text(encoding="utf-8"))
            self.assertEqual(config["language"], "pt-BR")
            self.assertEqual(os.readlink(home / ".config/hypr"), str(stage / "usr/share/atomsk/config/hypr"))


class InstallerMigrationTests(unittest.TestCase):
    def setUp(self):
        self.installer = (ROOT / "install.sh").read_text(encoding="utf-8")
        self.uninstaller = (ROOT / "uninstall.sh").read_text(encoding="utf-8")

    def test_migration_runs_before_the_installed_configuration_is_read(self):
        self.assertLess(self.installer.index('"$migrate_legacy"'), self.installer.index("existing_user_config=\n"))

    def test_lock_service_exists_before_the_runtime_is_replaced(self):
        self.assertLess(self.installer.index('lock_pam_service="/etc/pam.d/atomsk-lock"'), self.installer.index('backup_path "$runtime_root"'))
        self.assertIn(f'install -m 0644 "$legacy_lock_pam_service" "$lock_pam_service"', self.installer)

    def test_legacy_login_theme_is_archived_only_after_the_new_one_is_active(self):
        active = self.installer.index('run mv -f "$sddm_dropin_stage" "$sddm_dropin"')
        self.assertLess(active, self.installer.index('"$sddm_legacy_dropin" "$sddm_backup_dir/20-'))
        self.assertLess(active, self.installer.index('"$sddm_legacy_pixie_dir" "$sddm_backup_dir/'))

    def test_legacy_links_are_retargeted_in_place(self):
        self.assertIn('run ln -sfn "$source" "$destination"', self.installer)

    def test_both_generations_are_uninstalled(self):
        self.assertIn("managed_links_for atomsk Atomsk; managed_links_for " + FORMER + " " + FORMER.capitalize(), self.uninstaller)

    def test_scripts_parse(self):
        for script in ("install.sh", "uninstall.sh", "scripts/system/migrate-legacy"):
            result = subprocess.run(["bash", "-n", script], cwd=ROOT, text=True, capture_output=True, check=False)
            self.assertEqual(result.returncode, 0, result.stderr)


if __name__ == "__main__":
    unittest.main()
