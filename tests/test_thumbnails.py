import isolation
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts/system/thumbnails.py"


class ThumbnailTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.base = Path(temporary.name)
        self.environment = dict(os.environ, ATOMSK_CACHE_DIR=str(self.base / "cache"))

    def generate(self, *paths):
        result = subprocess.run([sys.executable, str(SCRIPT), *map(str, paths)], env=self.environment, text=True, capture_output=True, check=True)
        return [json.loads(line)["thumbnail"] for line in result.stdout.splitlines()]

    def test_large_wallpapers_get_small_cached_previews_and_stale_ones_are_removed(self):
        source = self.base / "wide wallpaper.png"
        Image.new("RGBA", (3840, 2160)).save(source)
        [first] = self.generate(source)
        with Image.open(first) as preview:
            self.assertEqual(preview.size, (480, 270))
        self.assertEqual(self.generate(source), [first])
        os.utime(source, ns=(1, 1))
        [second] = self.generate(source)
        self.assertNotEqual(first, second)
        self.assertFalse(Path(first).exists())

    def test_unreadable_images_fall_back_to_the_original(self):
        broken = self.base / "broken.jpg"
        broken.write_text("not an image")
        self.assertEqual(self.generate(broken), [str(broken)])


if __name__ == "__main__":
    unittest.main()
