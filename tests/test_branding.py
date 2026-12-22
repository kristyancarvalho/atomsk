import isolation
from pathlib import Path
import re
import struct
import unittest
import xml.etree.ElementTree as ET


BRANDING = Path(__file__).resolve().parents[1] / "assets/branding"
SVGS = ["banner.svg", "logo-dark.svg", "logo-light.svg", "logo-mark.svg", "logo-mono.svg"]
PNG_SIZES = {"banner.png": (1600, 400), "logo-mark.png": (512, 512), "favicon.png": (64, 64)}


def png_size(path):
    data = path.read_bytes()
    assert data[:8] == b"\x89PNG\r\n\x1a\n"
    return struct.unpack(">II", data[16:24])


class BrandingTests(unittest.TestCase):
    def test_svgs_are_valid_and_labeled(self):
        for name in SVGS:
            with self.subTest(name=name):
                root = ET.fromstring((BRANDING / name).read_text(encoding="utf-8"))
                self.assertTrue(root.tag.endswith("svg"))
                self.assertEqual(root.get("role"), "img")
                self.assertEqual(root.get("aria-label"), "Atomsk Shell")
                self.assertTrue(root.get("viewBox"))

    def test_svgs_do_not_depend_on_fonts_or_external_resources(self):
        for name in SVGS:
            with self.subTest(name=name):
                text = (BRANDING / name).read_text(encoding="utf-8")
                for forbidden in ("<text", "<image", "<script", "href=", "font-family", "url(http"):
                    self.assertNotIn(forbidden, text)

    def test_colors_are_neutral(self):
        for name in SVGS:
            with self.subTest(name=name):
                text = (BRANDING / name).read_text(encoding="utf-8")
                for color in re.findall(r"#([0-9a-fA-F]{6}|[0-9a-fA-F]{3})\b", text):
                    if len(color) == 3:
                        color = "".join(part * 2 for part in color)
                    channels = [int(color[index:index + 2], 16) for index in (0, 2, 4)]
                    self.assertLess(max(channels) - min(channels), 8, color)

    def test_mono_logo_follows_the_text_color(self):
        text = (BRANDING / "logo-mono.svg").read_text(encoding="utf-8")
        self.assertIn("currentColor", text)
        self.assertNotRegex(text, r"#[0-9a-fA-F]{3,6}\b")

    def test_png_dimensions(self):
        for name, size in PNG_SIZES.items():
            with self.subTest(name=name):
                self.assertEqual(png_size(BRANDING / name), size)

    def test_old_brand_is_gone(self):
        former = "hypr" + "ism"
        for path in BRANDING.iterdir():
            if path.suffix == ".svg":
                text = path.read_text(encoding="utf-8").lower()
                self.assertNotIn("refracted", text)
                self.assertNotIn(former, text)


if __name__ == "__main__":
    unittest.main()
