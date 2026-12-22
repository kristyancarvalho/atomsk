import isolation
from pathlib import Path
import subprocess
import unittest


ROOT = Path(__file__).resolve().parents[1]
FORMER = "hypr" + "ism"

CONTENT_ALLOWED = {
    "website/src/data/releases.json",
    "website/src/data/notices.json",
    "scripts/hyprism-shell",
    "scripts/system/migrate-legacy",
    "vercel.json",
    "Makefile",
    "README.md",
    "docs/installation.md",
    "docs/maintenance.md",
    "docs/website-design.md",
    "packaging/aur/atomsk-shell/PKGBUILD.in",
    "packaging/aur/atomsk-shell-git/PKGBUILD",
    "install.sh",
    "uninstall.sh",
    "tests/test_migration.py",
    "tests/test_rebrand.py",
}
NAME_ALLOWED = {"scripts/hyprism-shell"}


def tracked():
    out = subprocess.run(["git", "ls-files", "-z"], cwd=ROOT, capture_output=True, check=True).stdout.decode()
    return [path for path in out.split("\0") if path]


class RebrandTests(unittest.TestCase):
    def test_no_tracked_path_uses_the_former_name(self):
        offenders = [path for path in tracked() if FORMER in path.lower() and path not in NAME_ALLOWED]
        self.assertEqual(offenders, [])

    def test_no_tracked_text_uses_the_former_name(self):
        offenders = []
        for path in tracked():
            if path in CONTENT_ALLOWED:
                continue
            file = ROOT / path
            if file.is_symlink() or not file.is_file():
                continue
            try:
                text = file.read_text(encoding="utf-8")
            except UnicodeDecodeError:
                continue
            if FORMER in text.lower():
                offenders.append(path)
        self.assertEqual(offenders, [])

    def test_compat_wrapper_forwards_to_the_new_command(self):
        wrapper = ROOT / "scripts" / (FORMER + "-shell")
        self.assertTrue(wrapper.exists())
        result = subprocess.run([str(wrapper), "--version"], capture_output=True, text=True, env={"PATH": "/usr/bin:/bin", "ATOMSK_ROOT": str(ROOT)})
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertRegex(result.stdout.strip(), r"\d+\.\d+")


if __name__ == "__main__":
    unittest.main()
