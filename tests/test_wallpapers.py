import isolation
import importlib.util
from pathlib import Path
import struct
import unittest

ROOT = Path(__file__).resolve().parents[1]


def load():
    specification = importlib.util.spec_from_file_location("atomsk_wallpapers", ROOT / "scripts/theme/generate-wallpapers.py")
    module = importlib.util.module_from_spec(specification)
    specification.loader.exec_module(module)
    return module


GENERATOR = load()


class WallpaperTests(unittest.TestCase):
    def test_sources_match_the_generator(self):
        for name, spec in GENERATOR.WALLPAPERS.items():
            with self.subTest(name=name):
                self.assertEqual((ROOT / f"wallpapers/{name}.svg").read_text(encoding="utf-8"), GENERATOR.render(name, spec))

    def test_pngs_are_full_hd(self):
        for name in GENERATOR.WALLPAPERS:
            with self.subTest(name=name):
                header = (ROOT / f"wallpapers/{name}.png").read_bytes()[:24]
                self.assertEqual(header[:8], b"\x89PNG\r\n\x1a\n")
                self.assertEqual(struct.unpack(">II", header[16:24]), (1920, 1080))

    def test_the_new_monogram_is_embedded(self):
        mark = (ROOT / "assets/branding/logo-mark.svg").read_text(encoding="utf-8")
        body = mark[mark.index("<g transform"):mark.rindex("</svg>")]
        for name in GENERATOR.WALLPAPERS:
            with self.subTest(name=name):
                self.assertIn(body, (ROOT / f"wallpapers/{name}.svg").read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
