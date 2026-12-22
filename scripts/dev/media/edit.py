#!/usr/bin/env python3
import argparse
import json
from pathlib import Path
import subprocess

import capture as c

ORDER = ("desktop", "panels", "themes", "windows", "bar", "outro")
LOGO = c.ROOT / "assets/branding/logo-mark.png"
FADE = 0.6
INTRO = 4.0
SPEED = {"themes": 1.4, "windows": 1.2, "bar": 1.15}
TRIM = 1.2


def duration(path):
    result = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "json", str(path)], capture_output=True, text=True, check=True)
    return float(json.loads(result.stdout)["format"]["duration"])


def ffmpeg(*arguments):
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-stats", *arguments], check=True)


def intro_clip(first, target):
    ffmpeg(
        "-i", str(first), "-loop", "1", "-framerate", "30", "-t", str(INTRO), "-i", str(LOGO),
        "-filter_complex",
        f"[0:v]trim=start={TRIM}:duration=1,setpts=PTS-STARTPTS,select=eq(n\\,0),loop=loop=-1:size=1:start=0,fps=30,trim=duration={INTRO},setpts=PTS-STARTPTS,gblur=sigma=34,eq=brightness=-0.12:saturation=1.1[bg];"
        "[1:v]scale=300:-1,format=rgba,fade=t=in:st=0.5:d=1.2:alpha=1[logo];"
        "[bg][logo]overlay=(W-w)/2:(H-h)/2:format=auto,format=yuv420p",
        "-an", "-c:v", "libx264", "-preset", "veryfast", "-crf", "16", str(target),
    )


def trimmed(source, target, speed=1.0):
    ffmpeg("-ss", str(TRIM), "-i", str(source), "-an", "-vf", f"setpts=PTS/{speed},fps=30,format=yuv420p", "-c:v", "libx264", "-preset", "veryfast", "-crf", "16", str(target))


def join(clips, target):
    inputs = []
    for clip in clips:
        inputs += ["-i", str(clip)]
    lengths = [duration(clip) for clip in clips]
    chain = []
    label = "0:v"
    elapsed = lengths[0]
    for index in range(1, len(clips)):
        offset = elapsed - FADE
        out = f"v{index}"
        chain.append(f"[{label}][{index}:v]xfade=transition=fade:duration={FADE}:offset={offset:.3f}[{out}]")
        label = out
        elapsed += lengths[index] - FADE
    chain.append(f"[{label}]fade=t=out:st={elapsed - 1.2:.3f}:d=1.2[final]")
    ffmpeg(*inputs, "-filter_complex", ";".join(chain), "-map", "[final]", "-an", "-c:v", "libx264", "-preset", "slow", "-crf", "23", "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(target))
    return elapsed


def teaser(source, target, total):
    moments = [total * fraction for fraction in (0.06, 0.15, 0.27, 0.38, 0.5, 0.62, 0.74, 0.86)]
    parts = []
    for index, start in enumerate(moments):
        parts.append(f"[0:v]trim=start={start:.2f}:duration=1.6,setpts=PTS-STARTPTS[p{index}]")
    concat = "".join(f"[p{index}]" for index in range(len(moments)))
    graph = ";".join(parts) + f";{concat}concat=n={len(moments)}:v=1:a=0,fps=12,scale=640:-1:flags=lanczos"
    ffmpeg("-i", str(source), "-filter_complex", graph, "-an", "-c:v", "libwebp", "-loop", "0", "-quality", "68", "-compression_level", "6", str(target))


def main():
    parser = argparse.ArgumentParser(description="Assemble the recorded clips into the tour video and its teaser.")
    parser.add_argument("--output", type=Path, default=c.CLIPS / "atomsk-tour.mp4")
    parser.add_argument("--teaser", type=Path, default=c.CLIPS / "atomsk-tour.webp")
    args = parser.parse_args()
    work = c.CLIPS / "work"
    work.mkdir(parents=True, exist_ok=True)
    sources = [c.CLIPS / f"{name}.mkv" for name in ORDER]
    missing = [str(path) for path in sources if not path.is_file()]
    if missing:
        raise SystemExit("missing clips: " + ", ".join(missing))
    intro = work / "intro.mp4"
    intro_clip(sources[0], intro)
    prepared = [intro]
    for name, source in zip(ORDER, sources):
        target = work / f"{name}.mp4"
        trimmed(source, target, SPEED.get(name, 1.0))
        prepared.append(target)
    total = join(prepared, args.output)
    teaser(args.output, args.teaser, total)
    print(args.output, f"{total:.1f}s")


if __name__ == "__main__":
    main()
