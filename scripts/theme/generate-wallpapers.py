#!/usr/bin/env python3
import argparse
import re
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
WIDTH, HEIGHT = 1920, 1080
BADGE_DIAMETER = 116
BADGE_OPACITY = 0.5
BADGE_CENTER = (960, 1004)
MARK_CENTER = (256, 274)
MARK_RADIUS = 214

WALLPAPERS = {
    "abyss": {"base": "#0f2742", "light": ("#1b4a7a", 1480, 300, 520), "dark": ("#0a1a2e", 240, 920, 400)},
    "ember": {"base": "#3a1a10", "light": ("#a4491d", 470, 330, 540), "dark": ("#230e0a", 1640, 900, 420)},
    "orchid": {"base": "#2a1442", "light": ("#6c3c93", 1500, 700, 520), "dark": ("#1a0b2b", 300, 240, 380)},
    "verdant": {"base": "#0f2e25", "light": ("#23704f", 460, 680, 520), "dark": ("#09201a", 1620, 220, 400)},
    "coral": {"base": "#4a1820", "light": ("#d4584f", 1500, 840, 500), "dark": ("#2d0e14", 360, 260, 420)},
    "lagoon": {"base": "#0a3a3d", "light": ("#1f9a97", 430, 280, 520), "dark": ("#062629", 1560, 880, 460)},
    "amber": {"base": "#4a3510", "light": ("#d9a53a", 1380, 300, 500), "dark": ("#2c200a", 280, 880, 420)},
    "slate": {"base": "#1f242c", "light": ("#4c5867", 420, 720, 500), "dark": ("#14181d", 1580, 260, 420)},
    "indigo": {"base": "#1a1a52", "light": ("#4a4fc2", 1450, 380, 540), "dark": ("#0f0f33", 330, 860, 400)},
    "rose": {"base": "#43182f", "light": ("#c8508a", 520, 330, 500), "dark": ("#29101c", 1600, 840, 440)},
}


def badge():
    source = (ROOT / "assets/branding/logo-mark.svg").read_text(encoding="utf-8")
    body = source[source.index("<g transform"):source.rindex("</svg>")]
    body = re.sub(r'<g transform="translate\(30 58\) scale\(0\.86\)">', '<g transform="translate(30 58) scale(0.86)">', body, count=1)
    scale = BADGE_DIAMETER / (2 * MARK_RADIUS)
    cx, cy = MARK_CENTER
    x, y = BADGE_CENTER
    return (
        f'<g opacity="{BADGE_OPACITY}">'
        f'<g transform="translate({x} {y}) scale({scale:.5f}) translate({-cx} {-cy})">'
        f'<circle cx="{cx}" cy="{cy}" r="{MARK_RADIUS - 12}" fill="#f4f4f2"/>'
        f"{body}"
        "</g></g>"
    )


def render(name, spec):
    light, lx, ly, lr = spec["light"]
    dark, dx, dy, dr = spec["dark"]
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{WIDTH}" height="{HEIGHT}" viewBox="0 0 {WIDTH} {HEIGHT}">'
        f'<rect width="{WIDTH}" height="{HEIGHT}" fill="{spec["base"]}"/>'
        f'<circle cx="{lx}" cy="{ly}" r="{lr}" fill="{light}"/>'
        f'<circle cx="{dx}" cy="{dy}" r="{dr}" fill="{dark}"/>'
        f"{badge()}"
        "</svg>\n"
    )


def main():
    parser = argparse.ArgumentParser(description="Generate the bundled wallpapers as SVG sources and PNG files.")
    parser.add_argument("output", type=Path, nargs="?", default=ROOT / "wallpapers")
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    for name, spec in WALLPAPERS.items():
        svg = args.output / f"{name}.svg"
        svg.write_text(render(name, spec), encoding="utf-8")
        subprocess.run(["rsvg-convert", "-w", str(WIDTH), "-h", str(HEIGHT), "-o", str(args.output / f"{name}.png"), str(svg)], check=True)


if __name__ == "__main__":
    main()
