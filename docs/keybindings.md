---
title: Keybindings
description: "Reference the default Hyprland shortcuts provided by Atomsk Shell, list the active ones, and add or replace your own."
category: Guides
order: 7
icon: keyboard
---

# Keybindings

Atomsk Shell defines its shortcuts in `config/hypr/modules/keybindings.lua`. Every one has a description, so you can list what is active with `atomsk-shell keybindings` and add your own without editing the managed files.

## Panels

Every shell panel has a shortcut. The same panels open from a terminal with `atomsk-shell open hub|launcher|clipboard|wallpapers|network|bluetooth|power|settings|emoji|recording`.

| Keybinding | Action |
| --- | --- |
| `Super+R` | Open the App Launcher |
| `Super+N` | Open or close the Hub |
| `Super+,` | Open Settings |
| `Super+K` | Choose a wallpaper |
| `Super+Shift+V` | Open the Clipboard |
| `Super+Shift+N` | Open the Network panel |
| `Super+Shift+B` | Open the Bluetooth panel |
| `Ctrl+.` | Open the Emoji Picker |
| `Super+Shift+L` | Open the power menu |
| `Super+Shift+R` | Select or stop a screen recording |
| `Super+Tab` / `Super+Shift+Tab` | Switch to the next / previous window; releasing `Super` confirms |
| `Super+Shift+D` | Toggle Do Not Disturb |
| `Super+F` | Show or hide the bar |
| `Super+Shift+E` | Reload the shell |

## Applications

| Keybinding | Action |
| --- | --- |
| `Super+Return` | Open the terminal (Kitty) |
| `Super+E` | Open the file manager (Thunar) |
| `Super+B` | Open the browser (Zen Browser) |
| `Super+Ctrl+C` | Open ChatGPT as an app |
| `Super+Ctrl+G` | Open GitHub as an app |
| `Super+Ctrl+Y` | Open YouTube as an app |
| `Super+Ctrl+X` | Open X as an app |
| `Super+Ctrl+R` | Open Reddit as an app |

The web app shortcuts need Chromium.

## Windows and workspaces

| Keybinding | Action |
| --- | --- |
| `Super+W` | Close the focused window |
| `Super+V` | Toggle floating for the focused window |
| `Super+P` | Toggle pseudotiling for the focused window |
| `Super+Left`, `Super+Right`, `Super+Up`, `Super+Down` | Focus the window on that side |
| `Super+Ctrl+Left`, `Super+Ctrl+Right` | Move the window left / right (scrolls the column in the scrolling layout) |
| `Super+Ctrl+Up`, `Super+Ctrl+Down` | Move the window up / down |
| `Super+Alt+Right` | Grow the window to the right |
| `Super+Alt+Left` | Shrink the window from the right |
| `Super+Alt+Up` | Shrink the window from the bottom |
| `Super+Alt+Down` | Grow the window downward |
| `Super+=` / `Super+-` | Widen / narrow the column in the scrolling layout |
| `Super+Shift+Space` | Switch between the scrolling and dwindle layouts, with a brief on-screen indicator |
| `Super+1…0` | Go to workspaces 1 to 10 |
| `Super+Shift+1…0` | Move the window to workspaces 1 to 10 |
| `Super+S` | Show or hide the magic workspace |
| `Super+Shift+U` | Move the window to the magic workspace |
| `Super` + mouse wheel | Go to the next or previous workspace |
| `Super` + left mouse button | Drag the window |
| `Super` + right mouse button | Resize the window |

## Capture and tools

| Keybinding | Action |
| --- | --- |
| `Super+Shift+S` | Capture a region and edit it in Satty |
| `Super+Shift+F` | Capture the focused monitor and edit it in Satty |
| `Super+Ctrl+P` | Pick a color from the screen |
| `Super+Alt+K` | Pick a random wallpaper |
| `Super+Ctrl+S` | Toggle night mode |
| `Super+Shift+I` | Toggle the [power saver mode](configuration.md#power-saver) |
| `Super+L` | Lock the screen with the Quickshell lock screen |
| `Super+M` | Log out through `scripts/system/logout`, the same helper as the power menu |

## Audio, brightness and media

| Keybinding | Action |
| --- | --- |
| `Super+Shift+Up`, `Super+Shift+Down` | Raise / lower the volume |
| `Super+Shift+M` | Mute the volume |
| `Super+Alt+M` | Mute the microphone |
| `XF86AudioRaiseVolume`, `XF86AudioLowerVolume`, `XF86AudioMute`, `XF86AudioMicMute` | Volume and microphone keys |
| `XF86MonBrightnessUp`, `XF86MonBrightnessDown` | Brightness keys |
| `XF86AudioPlay`, `XF86AudioPause`, `XF86AudioNext`, `XF86AudioPrev` | Media keys, handled by `playerctl` |

The hardware keys work while the screen is locked.

## Listing the active shortcuts

```bash
atomsk-shell keybindings              # every active shortcut, described ones first
atomsk-shell keybindings bluetooth    # only those whose keys or description match
atomsk-shell keybindings --json       # structured output for scripts
```

The list comes from the running Hyprland, so it also includes your own shortcuts. A shortcut without a description shows its Hyprland action instead.

## Adding and replacing shortcuts

The files under `config/hypr` are managed by Atomsk Shell and replaced on update. Put your own shortcuts in `~/.config/atomsk/keybindings.lua` (under `$XDG_CONFIG_HOME` if you set it). It loads after the defaults, receives the helper table as its first argument, and the same table is available from `require("atomsk.keybindings")`.

```lua
local keys = ...

keys.unbind("SUPER + K")
keys.bind("SUPER + K", keys.cli .. " wallpaper random", "Pick a random wallpaper")

keys.bind(keys.mod .. " + SHIFT + T", "kitty --class scratch", "Open a scratch terminal")
keys.bind(keys.mod .. " + SHIFT + A", keys.shell("toggleLauncher"), "Toggle the App Launcher")
keys.dispatch(keys.mod .. " + Q", hl.dsp.window.close(), "Close the focused window")
```

| Helper | Use |
| --- | --- |
| `keys.bind(keys, command, description, options)` | Run a shell command; `options` accepts the Hyprland bind options such as `locked`, `repeating` and `release` |
| `keys.dispatch(keys, dispatcher, description, options)` | Bind a Hyprland dispatcher such as `hl.dsp.window.close()` |
| `keys.unbind(keys)` | Remove a default shortcut before binding the same keys again |
| `keys.mod` | The main modifier, `SUPER` |
| `keys.cli` | The quoted path of `atomsk-shell`, for commands such as `keys.cli .. " open hub"` |
| `keys.shell(name)` | A shell IPC call, such as `keys.shell("toggleHub")` |
| `keys.script(path)` | The quoted path of a script under `scripts/` |

Key names use the Hyprland format, `MODIFIERS + key`, for example `SUPER + SHIFT + T` or `CTRL + period`. Reload with `hyprctl reload` after editing. If the file has a syntax error or fails while loading, Hyprland shows a notification with the message and keeps the default shortcuts.
