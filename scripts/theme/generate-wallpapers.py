#!/usr/bin/env python3
import argparse
import re
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
WIDTH, HEIGHT = 1920, 1080
BADGE_DIAMETER = 116
BADGE_CENTER = (960, 1004)
MARK_CENTER = (256, 274)
MARK_RADIUS = 214

WALLPAPERS = {
    "abyss": {"stops": ("#08111f", "#14395f", "#070b18"), "glow": ("#4a9ccb", 0.5), "origin": (1450, 280, 560), "edge": "#04070f"},
    "ember": {"stops": ("#1f0d09", "#7a3a1c", "#1b0912"), "glow": ("#f6c15f", 0.46), "origin": (560, 300, 580), "edge": "#0e0407"},
    "orchid": {"stops": ("#170a29", "#5a2f7b", "#120a24"), "glow": ("#eaa0da", 0.44), "origin": (520, 380, 600), "edge": "#07030f"},
    "verdant": {"stops": ("#051915", "#1a5a41", "#0d1c17"), "glow": ("#aad07a", 0.42), "origin": (1350, 470, 620), "edge": "#030c09"},
}


def badge():
    source = (ROOT / "assets/branding/logo-mark.svg").read_text(encoding="utf-8")
    body = source[source.index("<g transform"):source.rindex("</svg>")]
    body = re.sub(r'<g transform="translate\(30 58\) scale\(0\.86\)">', '<g transform="translate(30 58) scale(0.86)">', body, count=1)
    scale = BADGE_DIAMETER / (2 * MARK_RADIUS)
    cx, cy = MARK_CENTER
    x, y = BADGE_CENTER
    return (
        '<g filter="url(#lift)">'
        f'<g transform="translate({x} {y}) scale({scale:.5f}) translate({-cx} {-cy})">'
        f'<circle cx="{cx}" cy="{cy}" r="{MARK_RADIUS - 12}" fill="#f4f4f2"/>'
        f"{body}"
        "</g></g>"
    )


def render(name, spec):
    first, middle, last = spec["stops"]
    glow, strength = spec["glow"]
    gx, gy, gr = spec["origin"]
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{WIDTH}" height="{HEIGHT}" viewBox="0 0 {WIDTH} {HEIGHT}">'
        "<defs>"
        f'<linearGradient id="base" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{first}"/><stop offset=".5" stop-color="{middle}"/><stop offset="1" stop-color="{last}"/></linearGradient>'
        f'<radialGradient id="glow" cx="{gx}" cy="{gy}" r="{gr}" gradientUnits="userSpaceOnUse"><stop offset="0" stop-color="{glow}" stop-opacity="{strength}"/><stop offset="1" stop-color="{glow}" stop-opacity="0"/></radialGradient>'
        f'<radialGradient id="vignette" cx="{WIDTH // 2}" cy="{HEIGHT // 2}" r="{int(WIDTH * 0.62)}" gradientUnits="userSpaceOnUse"><stop offset=".55" stop-color="{spec["edge"]}" stop-opacity="0"/><stop offset="1" stop-color="{spec["edge"]}" stop-opacity=".55"/></radialGradient>'
        '<filter id="lift" x="-30%" y="-30%" width="160%" height="160%"><feDropShadow dx="0" dy="6" stdDeviation="10" flood-color="#000" flood-opacity=".35"/></filter>'
        "</defs>"
        f'<rect width="{WIDTH}" height="{HEIGHT}" fill="url(#base)"/>'
        f'<rect width="{WIDTH}" height="{HEIGHT}" fill="url(#glow)"/>'
        f'<rect width="{WIDTH}" height="{HEIGHT}" fill="url(#vignette)"/>'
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
