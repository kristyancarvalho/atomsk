#!/usr/bin/env python3
import hashlib
import json
import os
from pathlib import Path
import sys

from PIL import Image

SIZE = (480, 480)


def cache_directory():
    base = os.environ.get("ATOMSK_CACHE_DIR")
    if not base:
        base = os.path.join(os.environ.get("XDG_CACHE_HOME") or os.path.expanduser("~/.cache"), "atomsk")
    return Path(base) / "thumbnails"


def thumbnail(source, directory):
    details = source.stat()
    identity = f"{source}\0{details.st_mtime_ns}\0{details.st_size}".encode("utf-8", "surrogateescape")
    target = directory / (hashlib.sha1(identity).hexdigest() + ".jpg")
    if target.is_file():
        return target
    candidate = target.with_suffix(f".{os.getpid()}.tmp")
    try:
        with Image.open(source) as image:
            image.draft("RGB", SIZE)
            image.thumbnail(SIZE)
            image.convert("RGB").save(candidate, "JPEG", quality=85)
        candidate.replace(target)
    finally:
        candidate.unlink(missing_ok=True)
    return target


def main(paths):
    directory = cache_directory()
    directory.mkdir(parents=True, exist_ok=True)
    kept = set()
    for path in paths:
        try:
            result = thumbnail(Path(path), directory)
            kept.add(result.name)
        except (OSError, ValueError, Image.DecompressionBombError) as error:
            print(f"thumbnails: {path}: {error}", file=sys.stderr)
            result = path
        print(json.dumps({"path": path, "thumbnail": str(result)}), flush=True)
    for stale in directory.glob("*.jpg"):
        if stale.name not in kept:
            stale.unlink(missing_ok=True)


if __name__ == "__main__":
    main(sys.argv[1:])
