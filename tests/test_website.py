import isolation
from pathlib import Path
import json
import re
import unittest


ROOT = Path(__file__).resolve().parents[1]
SITE = ROOT / "website"
SRC = SITE / "src"
STYLES = SRC / "styles"
CSS_FILES = sorted(STYLES.glob("*.css"))
SOURCE_SUFFIXES = {".css", ".astro", ".ts", ".mjs"}


def source_files():
    return [path for path in SRC.rglob("*") if path.is_file() and path.suffix in SOURCE_SUFFIXES]


def expand(color):
    color = color.lstrip("#")
    if len(color) == 3:
        color = "".join(char * 2 for char in color)
    return tuple(int(color[index:index + 2], 16) for index in (0, 2, 4))


def luminance(color):
    def channel(value):
        value /= 255
        return value / 12.92 if value <= 0.03928 else ((value + 0.055) / 1.055) ** 2.4

    red, green, blue = (channel(value) for value in expand(color))
    return 0.2126 * red + 0.7152 * green + 0.0722 * blue


def contrast(first, second):
    high, low = sorted((luminance(first), luminance(second)), reverse=True)
    return (high + 0.05) / (low + 0.05)


def theme_blocks():
    text = (STYLES / "tokens.css").read_text(encoding="utf-8")
    blocks = {}
    for selector, body in re.findall(r"(:root(?:\[[^\]]+\])?)\s*\{([^}]*)\}", text):
        blocks[selector] = dict(re.findall(r"(--[\w-]+)\s*:\s*([^;]+);", body))
    return blocks


def color_tokens(block):
    return {name: value.strip() for name, value in block.items() if value.strip().startswith(("#", "rgb"))}


def rules(text):
    return re.findall(r"([^{}]+)\{([^{}]*)\}", text)


class WebsiteDesignSystemTests(unittest.TestCase):
    def test_tokens_define_both_themes_with_the_same_colors(self):
        blocks = theme_blocks()
        dark = color_tokens(blocks[":root"])
        light = color_tokens(blocks[":root[data-theme='light']"])
        self.assertEqual(set(dark), set(light))
        for name in ("--bg", "--surface-1", "--surface-2", "--surface-3", "--fg", "--fg-muted", "--fg-subtle", "--accent", "--on-accent"):
            self.assertIn(name, dark)

    def test_text_contrast_meets_wcag(self):
        blocks = theme_blocks()
        for selector, block in blocks.items():
            tokens = color_tokens(block)
            if selector == ":root[data-theme='light']":
                tokens = {**color_tokens(blocks[":root"]), **tokens}
            for surface in ("--bg", "--surface-1", "--surface-2", "--surface-3"):
                with self.subTest(theme=selector, surface=surface):
                    self.assertGreaterEqual(contrast(tokens["--fg"], tokens[surface]), 7)
                    self.assertGreaterEqual(contrast(tokens["--fg-muted"], tokens[surface]), 4.5)
            self.assertGreaterEqual(contrast(tokens["--fg-subtle"], tokens["--bg"]), 3)
            self.assertGreaterEqual(contrast(tokens["--on-accent"], tokens["--accent"]), 7)

    def test_every_color_in_the_site_is_neutral(self):
        for path in source_files():
            text = path.read_text(encoding="utf-8")
            for color in re.findall(r"#([0-9a-fA-F]{6}|[0-9a-fA-F]{3})\b", text):
                with self.subTest(path=path.name, color=color):
                    channels = expand(color)
                    self.assertLess(max(channels) - min(channels), 8)
            for match in re.findall(r"rgba?\(\s*(\d+)[\s,]+(\d+)[\s,]+(\d+)", text):
                with self.subTest(path=path.name, color=match):
                    channels = tuple(int(value) for value in match)
                    self.assertLess(max(channels) - min(channels), 8)

    def test_monospace_is_limited_to_code(self):
        for path in CSS_FILES:
            for selector, body in rules(path.read_text(encoding="utf-8")):
                if not re.search(r"font-code|monospace", body):
                    continue
                if path.name == "tokens.css":
                    continue
                with self.subTest(path=path.name, selector=selector.strip()):
                    self.assertTrue(re.search(r"\bpre\b|\bcode\b|\.ui-code", selector))

    def test_outlines_are_reserved_for_fields(self):
        allowed = re.compile(r"\.ui-field|input|:focus-visible")
        for path in CSS_FILES:
            for selector, body in rules(path.read_text(encoding="utf-8")):
                for property_name, value in re.findall(r"(border(?:-(?:top|right|bottom|left|block|inline))?)\s*:\s*([^;]+);", body):
                    if value.strip() in {"0", "none"}:
                        continue
                    with self.subTest(path=path.name, selector=selector.strip(), property=property_name):
                        self.assertRegex(selector, allowed)

    def test_headings_do_not_use_spaced_uppercase(self):
        for path in CSS_FILES:
            with self.subTest(path=path.name):
                self.assertNotIn("text-transform: uppercase", path.read_text(encoding="utf-8"))

    def test_one_typeface_and_no_legacy_fonts(self):
        package = json.loads((SITE / "package.json").read_text(encoding="utf-8"))
        self.assertIn("@fontsource-variable/google-sans-flex", package["dependencies"])
        fonts = [name for name in package["dependencies"] if name.startswith("@fontsource")]
        self.assertEqual(fonts, ["@fontsource-variable/google-sans-flex"])
        for path in source_files():
            text = path.read_text(encoding="utf-8")
            for legacy in ("Newsreader", "IBM Plex", "gruvbox-dark-medium", "gruvbox-light-medium"):
                with self.subTest(path=path.name, legacy=legacy):
                    self.assertNotIn(legacy, text)

    def test_notices_are_well_formed(self):
        notices = json.loads((SRC / "data/notices.json").read_text(encoding="utf-8"))
        self.assertTrue(notices)
        ids = [notice["id"] for notice in notices]
        self.assertEqual(len(ids), len(set(ids)))
        for notice in notices:
            with self.subTest(id=notice["id"]):
                self.assertRegex(notice["id"], r"^[a-z0-9-]+$")
                self.assertIn(notice["level"], {"info", "important", "urgent"})
                self.assertTrue(notice["message"].strip())
                self.assertRegex(notice["date"], r"^\d{4}-\d{2}-\d{2}$")
                if "expires" in notice:
                    self.assertRegex(notice["expires"], r"^\d{4}-\d{2}-\d{2}$")
                if "href" in notice:
                    self.assertRegex(notice["href"], r"^(/|https://)")

    def test_components_exist(self):
        for name in ("Button", "Chip", "IconTile", "Card", "Frame", "Callout", "Section", "Notices"):
            with self.subTest(name=name):
                self.assertTrue((SRC / "components" / f"{name}.astro").is_file())


if __name__ == "__main__":
    unittest.main()
