#!/usr/bin/env python3
import argparse
import json
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageFilter

SCALE = 8
RADIUS = 12
BASE_EXTENT = 18
BASE_OFFSET = 3
BASE_SIGMA = 5.5
CORE = 4


def rounded_mask(size, box, radius):
    layer = Image.new("L", (size[0] * SCALE, size[1] * SCALE), 0)
    ImageDraw.Draw(layer).rounded_rectangle(
        [value * SCALE for value in (box[0], box[1], box[2] - 1, box[3] - 1)],
        radius=radius * SCALE,
        fill=255,
    )
    return layer.resize(size, Image.LANCZOS)


def build(extent, radius, offset, sigma, core):
    span = 2 * (extent + radius) + core
    size = (span, span)
    box = (extent, extent, span - extent, span - extent)
    shifted = (box[0], box[1] + offset, box[2], box[3] + offset)
    shadow = rounded_mask(size, shifted, radius).filter(ImageFilter.GaussianBlur(sigma))
    surface = rounded_mask(size, box, radius)
    alpha = ImageChops.multiply(shadow, ImageChops.invert(surface))
    image = Image.new("RGBA", size, (0, 0, 0, 0))
    image.putalpha(alpha)
    return image


def level_image(extent):
    ratio = extent / BASE_EXTENT
    return build(extent, RADIUS, max(1, round(BASE_OFFSET * ratio)), BASE_SIGMA * ratio, CORE)


def main():
    parser = argparse.ArgumentParser(description="Generate the nine-slice surface shadow images, one per spread level.")
    parser.add_argument("output", type=Path, help="directory that receives surface-shadow-<level>.png")
    parser.add_argument("--presets", type=Path, default=Path(__file__).resolve().parents[2] / "config/theme/presets.json")
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    levels = json.loads(args.presets.read_text(encoding="utf-8"))["shadows"]
    for level, entry in enumerate(levels):
        level_image(entry["extent"]).save(args.output / f"surface-shadow-{level}.png", optimize=True)


if __name__ == "__main__":
    main()
