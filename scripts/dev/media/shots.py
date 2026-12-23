#!/usr/bin/env python3
import argparse
from pathlib import Path
import subprocess
import sys
import time

import capture as c

NOTIFICATIONS = (
    ("Calendar", "Design review in 15 minutes", "Room 4B, bring the new wallpapers."),
    ("Messages", "Maya", "The tour video looks great. Can we ship it today?"),
    ("Updates", "41 updates available", "Run the system update when you are ready."),
    ("Downloads", "Download finished", "atomsk-shell-0.5.0.tar.gz saved to Downloads."),
)
CLIPBOARD = (
    "atomsk-shell theme palette set gruvbox",
    "https://github.com/kristyancarvalho/atomsk",
    "#82b1d3",
    "def greet(name):\n    return f\"Hello, {name}!\"",
    "Meeting notes: reorder the bar, pick the Fluid animation pack, enable shadows.",
)


def desk_windows():
    c.terminal("demo-term", "fastfetch")
    c.wait_for_window("demo-term")
    c.terminal("demo-code", "bat --paging=never --style=numbers,grid src/main.py")
    c.wait_for_window("demo-code")
    c.focus_window("demo-term")
    c.settle(1.5)


def scene_desktop(pointer):
    c.cli("widgets", "disable", "--all")
    desk_windows()
    c.park(pointer)


def scene_island(pointer):
    c.cli("widgets", "enable", "--all")
    c.hover_bar(pointer, 1.4)


def scene_widgets(pointer):
    c.cli("widgets", "enable", "--all")
    c.park(pointer)
    c.settle(1.5)


def panel_scene(function, setup=None, wait=1.6, typed=None):
    def scene(pointer):
        c.cli("widgets", "enable", "--all")
        c.park(pointer)
        if setup:
            setup()
        c.open_panel(function, wait)
        if typed:
            c.type_text(typed)
            c.settle(1.0)
    return scene


def send_notifications(count=3):
    for application, summary, body in NOTIFICATIONS[:count]:
        c.notify(application, summary, body)
        time.sleep(0.4)


def scene_notifications(pointer):
    c.cli("widgets", "enable", "--all")
    c.park(pointer)
    send_notifications(4)
    c.settle(1.8)


def settings_scene(scroll):
    def scene(pointer):
        c.cli("widgets", "enable", "--all")
        c.park(pointer)
        c.open_panel("openSettings", 1.8)
        pointer.glide(960, 480, 0.5)
        if scroll:
            pointer.scroll(scroll)
            c.settle(1.4)
    return scene


def scene_vertical(pointer):
    c.cli("widgets", "enable", "--all")
    c.cli("bar", "edge", "set", "left")
    c.settle(2.4)
    pointer.glide(60, 540, 0.6)
    pointer.glide(28, 540, 0.4)
    c.settle(1.8)


def hooks_setup():
    c.cli("widgets", "disable", "--all")
    c.cli("gaps", "set", "0")
    c.cli("bar", "fill", "set", "on")
    c.cli("bar", "margin", "set", "0")
    c.cli("bar", "hooks", "set", "on")
    c.settle(2.4)


def scene_hooks(pointer):
    hooks_setup()
    desk_windows()
    c.park(pointer)


def scene_hooks_panel(pointer):
    hooks_setup()
    c.park(pointer)
    c.open_panel("openHub", 1.8)


def scene_switcher(pointer):
    c.cli("widgets", "disable", "--all")
    desk_windows()
    c.terminal("demo-files", "cd ~ && eza --tree --icons --level=2 .")
    c.wait_for_window("demo-files")
    c.park(pointer)
    c.ipc("switcherForward")
    c.settle(1.5)


SCENES = {
    "desktop": scene_desktop,
    "island-expanded": scene_island,
    "desktop-widgets": scene_widgets,
    "launcher": panel_scene("toggleLauncher", typed="te"),
    "control-center": panel_scene("openHub", lambda: send_notifications(2)),
    "notifications": scene_notifications,
    "network": panel_scene("toggleNetwork"),
    "bluetooth": panel_scene("toggleBluetooth"),
    "clipboard": panel_scene("toggleClipboard", lambda: c.fill_clipboard(CLIPBOARD)),
    "emoji-picker": panel_scene("toggleEmojiPicker", typed="smile"),
    "power-menu": panel_scene("togglePowerMenu"),
    "recording": panel_scene("toggleRecording"),
    "wallpaper-picker": panel_scene("toggleWallpaperPicker", wait=2.5),
    "theme-options": panel_scene("openSettings"),
    "settings-theme": settings_scene(0),
    "settings-style": settings_scene(6),
    "settings-shadows": settings_scene(14),
    "settings-bar": settings_scene(26),
    "bar-vertical": scene_vertical,
    "bar-hooks": scene_hooks,
    "bar-hooks-panel": scene_hooks_panel,
    "window-switcher": scene_switcher,
}

SINGLES = {
    "gruvbox-desktop": scene_widgets,
    "gruvbox-hub": panel_scene("openHub", lambda: send_notifications(2)),
    "gruvbox-launcher": panel_scene("toggleLauncher", typed="te"),
}


def capture_pair(name, pointer):
    for mode in ("dark", "light"):
        c.reset_state()
        c.set_mode(mode)
        SCENES[name](pointer)
        c.STAGING.mkdir(parents=True, exist_ok=True)
        c.grim(str(c.STAGING / f"{name}-{mode}.png"))
        c.ipc("close")
        c.close_windows()
    pair = c.STAGING / f"{name}.png"
    subprocess.run(["magick", str(c.STAGING / f"{name}-dark.png"), str(c.STAGING / f"{name}-light.png"), "+append", str(pair)], check=True)
    return pair


def capture_single(name, pointer):
    c.reset_state("ember", palette="gruvbox")
    SINGLES[name](pointer)
    c.STAGING.mkdir(parents=True, exist_ok=True)
    path = c.STAGING / f"{name}.png"
    c.grim(str(path))
    c.ipc("close")
    c.close_windows()
    return path


def capture_lock(pointer):
    c.reset_state("ember", palette="gruvbox")
    c.cli("widgets", "enable", "--all")
    c.park(pointer)
    c.lock()
    c.settle(6)
    c.STAGING.mkdir(parents=True, exist_ok=True)
    path = c.STAGING / "gruvbox-lockscreen.png"
    c.grim(str(path))
    pointer.close()
    c.restart_session()
    return path


def main():
    parser = argparse.ArgumentParser(description="Capture the dark and light screenshot pairs in the capture session.")
    parser.add_argument("names", nargs="*", help=", ".join([*SCENES, *SINGLES]))
    args = parser.parse_args()
    names = args.names or [*SCENES, *SINGLES, "gruvbox-lockscreen"]
    unknown = [name for name in names if name not in SCENES and name not in SINGLES and name != "gruvbox-lockscreen"]
    if unknown:
        parser.error("unknown screenshot: " + ", ".join(unknown))
    c.prepare_home()
    c.start_player()
    pointer = c.Pointer()
    try:
        for name in names:
            if name == "gruvbox-lockscreen":
                print(capture_lock(pointer))
                pointer = c.Pointer()
            else:
                print(capture_pair(name, pointer) if name in SCENES else capture_single(name, pointer))
    finally:
        pointer.close()
        c.stop_keyboard()
        c.stop_player()


if __name__ == "__main__":
    main()
