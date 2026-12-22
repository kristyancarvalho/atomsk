#!/usr/bin/env python3
import argparse
import time

import capture as c

PALETTES = ("nord", "tokyo-night", "catppuccin", "gruvbox", "everforest", "rose-pine", "monochrome", "wallpaper")
WALLPAPER_ORDER = ("ember", "orchid", "verdant", "coral", "lagoon", "amber", "indigo", "rose", "slate", "abyss")
PACKS = ("snappy", "playful", "fluid", "minimal", "atomsk")
NOTIFICATIONS = (
    ("Calendar", "Design review in 15 minutes", "Room 4B, bring the new wallpapers."),
    ("Messages", "Maya", "The tour video looks great. Can we ship it today?"),
    ("Updates", "41 updates available", "Run the system update when you are ready."),
)


SEGMENT_WALLPAPER = {"windows": "amber", "panels": "abyss"}


def prepare(wallpaper="abyss"):
    c.prepare_home()
    c.start_player()
    c.reset_state(wallpaper)
    c.cli("widgets", "enable", "--all")
    c.settle(1.5)


def open_terminals():
    c.terminal("demo-term", "fastfetch")
    c.wait_for_window("demo-term")
    c.terminal("demo-code", "bat --paging=never --style=numbers,grid src/main.py")
    c.wait_for_window("demo-code")
    c.focus_window("demo-term")
    c.settle(1.5)


def wait(seconds):
    time.sleep(seconds)


def seg_desktop(p):
    wait(3)
    c.hover_bar(p, 4)
    p.glide(960, 260, 0.8)
    wait(2.5)
    p.glide(1180, 520, 0.9)
    wait(2.5)
    c.park(p)
    wait(1.5)


def seg_panels(p):
    c.ipc("toggleLauncher")
    wait(1.6)
    c.type_text("term")
    wait(1.2)
    c.press_key("Down")
    wait(0.8)
    c.ipc("close")
    wait(1)
    c.ipc("toggleEmojiPicker")
    wait(1.6)
    c.type_text("heart")
    wait(1.6)
    c.ipc("close")
    wait(1)
    c.fill_clipboard(("atomsk-shell theme palette set gruvbox", "https://github.com/kristyancarvalho/atomsk-shell", "#82b1d3"))
    c.ipc("toggleClipboard")
    wait(2.4)
    c.ipc("close")
    wait(1)
    open_terminals()
    c.ipc("switcherForward")
    wait(1.4)
    c.ipc("switcherForward")
    wait(1.4)
    c.ipc("switcherCommit")
    wait(1.6)
    for function, hold in (("toggleNetwork", 2.8), ("toggleBluetooth", 2.8), ("togglePowerMenu", 2.2), ("toggleRecording", 2.4)):
        c.ipc(function)
        wait(hold)
        c.ipc("close")
        wait(0.9)
    for application, summary, body in NOTIFICATIONS:
        c.notify(application, summary, body)
        wait(0.9)
    wait(3.5)
    c.ipc("openHub")
    wait(2.5)
    p.glide(1103, 254, 1.0)
    c.settle(0.4)
    p.click()
    wait(3.2)
    p.click()
    wait(3.2)
    p.glide(817, 254, 0.8)
    p.click()
    wait(2)
    p.click()
    wait(1.2)
    c.ipc("close")
    c.close_windows()
    c.park(p)
    wait(1)


def seg_themes(p):
    c.ipc("openSettings")
    wait(2.5)
    for palette in PALETTES:
        c.cli("theme", "palette", "set", palette)
        wait(2.6)
    c.cli("theme", "set", "light")
    wait(3.2)
    c.cli("theme", "set", "dark")
    wait(3)
    c.ipc("close")
    c.ipc("toggleWallpaperPicker")
    wait(2.6)
    for name in WALLPAPER_ORDER:
        c.cli("wallpaper", "set", str(c.WALLPAPERS / f"{name}.png"))
        wait(3.4)
    c.ipc("close")
    wait(1)
    c.ipc("openSettings")
    wait(2)
    for level in (0, 2, 4, 6, 4):
        c.cli("theme", "surface-opacity", "set", str(level))
        wait(1.6)
    for level in (0, 6, 3):
        c.cli("theme", "radius", "set", str(level))
        wait(1.8)
    for level in (0, 6, 4):
        c.cli("theme", "blur", "set", str(level))
        wait(1.8)
    c.ipc("close")
    wait(1)


def seg_windows(p):
    c.cli("widgets", "disable", "--all")
    open_terminals()
    wait(2)
    for level in (0, 6, 3):
        c.cli("gaps", "set", str(level))
        wait(1.8)
    for level in (0, 3, 6, 0):
        c.cli("borders", "set", str(level))
        wait(1.8)
    for level in (0, 6, 3):
        c.cli("shadows", "spread", "set", str(level))
        wait(1.8)
    c.cli("shadows", "windows", "set", "off")
    wait(2)
    c.cli("shadows", "windows", "set", "on")
    wait(1.5)
    c.cli("shadows", "bar", "set", "off")
    wait(2)
    c.cli("shadows", "bar", "set", "on")
    wait(1.5)
    wait(0.8)
    for pack in PACKS:
        c.cli("animations", "pack", "set", pack)
        for _ in range(2):
            c.ipc("toggleLauncher")
            wait(1.3)
            c.ipc("close")
            wait(1.0)
        wait(0.4)
    c.close_windows()
    wait(1)


def seg_bar(p):
    for edge in ("left", "right", "bottom", "top"):
        c.cli("bar", "edge", "set", edge)
        wait(2.6)
    c.cli("bar", "fill", "set", "on")
    wait(2.4)
    c.cli("bar", "fill", "set", "off")
    wait(1.6)
    for preset in (0, 3, 1):
        c.cli("bar", "thickness", "set", str(preset))
        wait(1.4)
    for preset in (0, 3, 1):
        c.cli("bar", "margin", "set", str(preset))
        wait(1.4)
    c.cli("bar", "item", "move", "weather", "--zone", "start", "--index", "1")
    wait(2.2)
    c.cli("bar", "item", "move", "clock", "--zone", "end", "--index", "0")
    wait(2.2)
    c.cli("bar", "layout", "reset")
    wait(2)
    c.cli("bar", "edge", "set", "left")
    wait(2.2)
    c.hover_vertical(p)
    c.cli("bar", "edge", "set", "top")
    wait(2)
    c.cli("widgets", "move", "media", "--column", "1", "--index", "0")
    wait(2.4)
    c.cli("widgets", "layout", "reset")
    wait(2)
    c.cli("language", "set", "pt-BR")
    wait(3)
    c.ipc("toggleLauncher")
    wait(2)
    c.ipc("close")
    c.cli("language", "set", "en")
    wait(2.5)


def seg_outro(p):
    c.cli("settings", "reset")
    wait(3)
    c.cli("theme", "palette", "set", "gruvbox")
    wait(3.5)
    c.lock()
    wait(6)


SEGMENTS = {"desktop": seg_desktop, "panels": seg_panels, "themes": seg_themes, "windows": seg_windows, "bar": seg_bar, "outro": seg_outro}


def main():
    parser = argparse.ArgumentParser(description="Record the tour in clips, one per segment.")
    parser.add_argument("segments", nargs="*", help=", ".join(SEGMENTS))
    args = parser.parse_args()
    names = args.segments or list(SEGMENTS)
    unknown = [name for name in names if name not in SEGMENTS]
    if unknown:
        parser.error("unknown segment: " + ", ".join(unknown))
    pointer = c.Pointer()
    try:
        for name in names:
            prepare(SEGMENT_WALLPAPER.get(name, "abyss"))
            with c.Recorder(name):
                SEGMENTS[name](pointer)
            print(c.CLIPS / f"{name}.mkv", flush=True)
    finally:
        pointer.close()
        c.stop_keyboard()
        c.stop_player()


if __name__ == "__main__":
    main()
