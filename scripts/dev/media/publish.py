#!/usr/bin/env python3
import argparse
from pathlib import Path
import shutil
import subprocess

import capture as c

PAIRS = (
    "desktop", "island-expanded", "desktop-widgets", "launcher", "control-center", "notifications", "network", "bluetooth",
    "clipboard", "emoji-picker", "power-menu", "recording", "wallpaper-picker", "theme-options",
    "settings-style", "settings-shadows", "settings-bar", "bar-vertical", "bar-hooks", "bar-hooks-panel", "window-switcher",
)
SINGLES = ("gruvbox-desktop", "gruvbox-hub", "gruvbox-launcher", "gruvbox-lockscreen")


def convert(source, target, quality):
    subprocess.run(["magick", str(source), "-quality", str(quality), "-define", "webp:method=6", str(target)], check=True)


def main():
    parser = argparse.ArgumentParser(description="Convert the staged screenshots to WebP files in assets/screenshots.")
    parser.add_argument("names", nargs="*", help="convert only these screenshots")
    parser.add_argument("--quality", type=int, default=82)
    parser.add_argument("--output", type=Path, default=c.ROOT / "assets/screenshots")
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    known = (*PAIRS, *SINGLES)
    unknown = [name for name in args.names if name not in known]
    if unknown:
        parser.error("unknown screenshot: " + ", ".join(unknown))
    for name in args.names or known:
        source = c.STAGING / f"{name}.png"
        if not source.is_file():
            raise SystemExit(f"missing screenshot: {source}")
        convert(source, args.output / f"{name}.webp", args.quality)
        print(args.output / f"{name}.webp")
    for name in () if args.names else ("atomsk-tour.mp4", "atomsk-tour.webp"):
        clip = c.CLIPS / name
        if clip.is_file():
            shutil.copyfile(clip, c.ROOT / "assets/demo" / name)
            print(c.ROOT / "assets/demo" / name)


if __name__ == "__main__":
    main()
