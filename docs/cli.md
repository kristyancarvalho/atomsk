---
title: Command line
description: "Use atomsk-shell to manage widgets, themes, keyboard preferences, and desktop actions."
category: Guides
order: 6
icon: terminal
---

# atomsk-shell

`atomsk-shell` is Atomsk Shell's stable user-facing command interface. Query commands print plain values, mutations return a non-zero status for invalid input, and configuration changes are written atomically to `~/.config/atomsk/user.json`.

## Command index

| Command | Purpose |
| --- | --- |
| `init [--lang en\|pt-BR]` | Create or merge `user.json`, link configuration, and copy bundled wallpapers |
| `language [set en\|pt-BR]` | Show or change the interface language |
| `widgets list\|enable\|disable\|toggle NAME\|--all` | Desktop widget visibility |
| `widgets move NAME --column 1\|2 [--index N]` | Move a desktop widget to a column, at a position counted from 0 (the end of the column by default) |
| `widgets layout get\|reset` | Print the widgets of each column, or restore the default columns |
| `lockscreen lock\|status` | Lock the session or report the lock state |
| `lockscreen widgets list\|enable\|disable\|reset` | Lock screen widget visibility |
| `weather location [NAME]` | Show or resolve the weather location |
| `theme get\|set\|toggle` | Dark or light appearance |
| `theme palette get\|set NAME` | Wallpaper colors or a preset palette |
| `theme temperature get\|set 0-6` | Warmth of the light wallpaper theme, from neutral to amber in seven steps |
| `theme surface-opacity set 0-6` | Shell surface opacity: 1.0, 0.98, 0.96, 0.93, 0.9, 0.84, 0.78 |
| `theme radius set 0-6` | Corner radius of shell surfaces and windows, from square to pill |
| `theme blur set 0-6` | Compositor blur; `0` turns it off |
| `theme sync` | Apply the saved compositor appearance to the running Hyprland |
| `theme reset` | Restore every theme setting to its default |
| `theme schedule get\|set\|enable\|disable` | Automatic light and dark switching |
| `--version`, `-V`, `-v` | Print the installed Atomsk Shell version |
| `settings migrate` | Convert saved preset levels from the four level scale to the current one; runs by itself when needed |
| `settings reset` | Restore the theme, windows (layout, gaps, borders, shadows), animations, bar and desktop widget visibility to their defaults in one step; the Reset to defaults button in Settings runs it |
| `bar get\|reset` | Print or restore the bar configuration |
| `bar edge\|align\|fill\|length\|thickness get\|set VALUE` | Bar edge, alignment, full width and size presets; see [Bar](configuration.md#bar) |
| `bar margin get\|set 0-3` | Gap between the bar and the screen edge |
| `bar hooks get\|set on\|off` | Concave hooks where the bar and its panels meet the screen edge |
| `bar item list\|set NAME on\|off` | Show or hide a bar element |
| `bar item move NAME --zone start\|center\|end [--index N]` | Move a bar element to a zone, at a position counted from 0 (the end of the zone by default) |
| `bar layout get\|reset` | Print the elements of each zone, or restore the default order |
| `gaps get\|set 0-6` | Gaps between windows, from none to huge |
| `borders get\|set 0-6` | Window border size: none, 1, 2, 3, 4, 6 or 8 px |
| `shadows windows get\|set on\|off` | Hyprland window shadows |
| `shadows bar get\|set on\|off` | Shadow under the bar and the panels that open from it |
| `shadows spread get\|set 0-6` | How far every shadow spreads, from tight to huge; applies to windows, the bar and panels |
| `notifications align get\|set left\|center\|right` | Horizontal place of the notification popups |
| `notifications position get\|set top\|bottom` | Screen edge of the notification popups |
| `notifications size get\|set 0-4` | Popup size, from compact to huge |
| `notifications test [--title T] [--body B]` | Sends a test notification through the notification service |
| `animations speed get\|set 0-3` | Animation speed for the shell and Hyprland: off, fast, default, relaxed |
| `animations pack get\|list\|set NAME` | Animation pack: `atomsk`, `snappy`, `playful`, `fluid` or `minimal` |
| `animations windows get\|set on\|off` | Hyprland window animations |
| `layout get\|set\|toggle` | Workspace layout, `dwindle` or `scrolling` |
| `keyboard setup\|devices\|get\|set` | Keyboard layout overrides |
| `services list\|add\|remove` | Units watched by the Services widget |
| `wallpaper set\|random\|current\|list` | Wallpaper management |
| `screenshot region\|window\|monitor\|full` | Capture and open in Satty |
| `recording` | Open the recording selector, or stop a recording |
| `color` | Pick a color from the screen |
| `night-mode [on\|off\|toggle]` | Warm screen filter through hyprsunset |
| `power-saver [status\|on\|off\|toggle\|sync]` | [Power saver mode](configuration.md#power-saver); `sync` follows the power source |
| `keybindings [SEARCH] [--json]` | List the active Hyprland shortcuts with their descriptions; see [Keybindings](keybindings.md#listing-the-active-shortcuts) |
| `lock [--hyprlock]` | Lock with the Quickshell lock screen, or Hyprlock |
| `reload` | Reload the running shell |
| `open PANEL` | Open `hub`, `launcher`, `clipboard`, `wallpapers`, `network`, `bluetooth`, `power`, `settings`, `emoji` or `recording` |

Run `atomsk-shell COMMAND --help` for the exact arguments of any command.

## Configuration

Initialize a packaged installation once after installing either AUR package:

```bash
atomsk-shell init
atomsk-shell init --lang pt-BR
```

The command merges system defaults into `~/.config/atomsk/user.json`, keeps explicit user values such as disabled widgets, copies bundled wallpapers only when missing, and leaves unrelated existing paths untouched. It is safe to run again after an update.

```bash
atomsk-shell language
atomsk-shell language set en
atomsk-shell language set pt-BR

atomsk-shell keyboard setup
atomsk-shell keyboard devices
atomsk-shell keyboard devices --json
atomsk-shell keyboard devices --all
atomsk-shell keyboard get
atomsk-shell keyboard set built-in br-abnt2
atomsk-shell keyboard set external us-intl
atomsk-shell keyboard set default system

atomsk-shell services list
atomsk-shell services list --json
atomsk-shell services add bluetooth
atomsk-shell services add pipewire.service --user
atomsk-shell services remove bluetooth.service
atomsk-shell services remove pipewire.service --user

atomsk-shell widgets list
atomsk-shell widgets enable clock
atomsk-shell widgets disable weather
atomsk-shell widgets toggle system
atomsk-shell widgets enable --all
atomsk-shell widgets disable --all
atomsk-shell widgets toggle --all

atomsk-shell weather location
atomsk-shell weather location "São Paulo"

atomsk-shell theme get
atomsk-shell theme set light
atomsk-shell theme set dark
atomsk-shell theme toggle
atomsk-shell theme palette get
atomsk-shell theme palette set nord
atomsk-shell theme palette set wallpaper
atomsk-shell theme temperature get
atomsk-shell theme temperature set 0
atomsk-shell theme temperature set 1
atomsk-shell theme temperature set 2
atomsk-shell theme temperature set 6
atomsk-shell theme surface-opacity set 4
atomsk-shell theme radius set 3
atomsk-shell theme blur set 0
atomsk-shell theme sync
atomsk-shell theme reset
atomsk-shell theme schedule set 07:00 18:30
atomsk-shell theme schedule get
atomsk-shell theme schedule enable
atomsk-shell theme schedule disable

atomsk-shell layout get
atomsk-shell layout set scrolling
atomsk-shell layout set dwindle
atomsk-shell layout toggle
```

`keyboard setup` is an arrow-key interface for selecting a detected physical keyboard, previewing a layout live, and saving it only after confirmation. `Esc` restores the previous layout. Composite HID interfaces are grouped, and pointer receivers that expose auxiliary keyboard endpoints are omitted from the setup; `devices --all` includes them for diagnostics. Atomsk Shell preserves detected system behavior by default and does not infer a layout from whether a keyboard is built in or external. Overrides are stored per Hyprland device identifier. Common presets are `system`, `us`, `us-intl`, `br-abnt2`, `pt`, `es`, `de`, and `fr`; any installed layout is available as `xkb:LAYOUT`.

`services list` reports the scope, unit, and current state of everything observed by the Services desktop widget. `add` and `remove` use the system manager by default; pass `--user` for a user unit. A name without a suffix is normalized to `.service`, while explicit unit types such as `.timer` and `.socket` are preserved. Adding validates that the unit exists but does not require it to be active. These commands only configure monitoring and never start, stop, enable, or disable units. Removing every entry leaves an explicit empty list and hides the Services card.

Weather locations are resolved through Open-Meteo's geocoding service. Atomsk Shell stores the resolved display name, coordinates, and timezone, then refreshes the running weather service.

Desktop widget names are `clock`, `weather`, `media`, `system`, `network`, `storage`, `sensors`, `uptime`, `services`, `tasks`, and `processes`. All-widget operations affect only these desktop widgets.

Temperature levels range from neutral (`0`) to amber (`3`) and affect only light mode. The theme schedule treats the first boundary as the start of the light interval and the second as the start of the dark interval. Intervals may cross midnight. Scheduling is opt-in, is reconciled when Quickshell starts, and waits efficiently until the next boundary. A manual Hub toggle, `theme set`, or `theme toggle` disables scheduling and returns appearance control to manual mode.

`layout` selects the tiling layout of normal workspaces and is shared by `Super+Shift+Space` and the Layout selector in Settings. The choice is stored as `hyprland.layout` in `user.json`, applied to the running Hyprland session immediately, and restored on configuration reloads and new sessions. The `special:magic` workspace always uses scrolling regardless of this setting. A real layout change shows a brief on-screen indicator unless the Hub is open. In the scrolling layout, each column takes 95% of the usable workspace width so the neighboring column stays partly visible; a lone window still fills the workspace.

`theme palette` selects `wallpaper` (Matugen, the default) or one of the presets `nord`, `tokyo-night`, `catppuccin`, `gruvbox`, `everforest`, `rose-pine`, `solarized`, `dracula`, `one`, `kanagawa`, `oxocarbon`, `ayu`, and `monochrome`. The light or dark variant follows the appearance mode, and presets ignore wallpaper changes.

## Shell actions

```bash
atomsk-shell open hub
atomsk-shell open launcher
atomsk-shell open clipboard
atomsk-shell open wallpapers
atomsk-shell open network
atomsk-shell open bluetooth
atomsk-shell open power
atomsk-shell open settings
atomsk-shell open emoji
atomsk-shell open recording

atomsk-shell wallpaper set IMAGE
atomsk-shell wallpaper random
atomsk-shell wallpaper current
atomsk-shell wallpaper list

atomsk-shell screenshot region
atomsk-shell screenshot window
atomsk-shell screenshot monitor
atomsk-shell screenshot full
atomsk-shell recording
atomsk-shell color
atomsk-shell night-mode on
atomsk-shell night-mode off
atomsk-shell night-mode toggle
atomsk-shell lock
atomsk-shell lock --hyprlock
atomsk-shell lockscreen lock
atomsk-shell lockscreen status
atomsk-shell lockscreen widgets list
atomsk-shell lockscreen widgets enable system
atomsk-shell lockscreen widgets disable weather
atomsk-shell lockscreen widgets enable --all
atomsk-shell lockscreen widgets reset
atomsk-shell lockscreen widgets disable --all
atomsk-shell lockscreen widgets reset
atomsk-shell reload
```

The `open` and `recording` commands require a running Quickshell instance. Screenshot modes capture a selected region, active window, focused monitor, or complete desktop with Grim and open the result directly in a floating Satty window. Satty provides drawing, annotations, crop, undo, clipboard copy, direct save, and Save As. Direct save defaults to `paths.screenshots` from `~/.config/atomsk/user.json`; Save As selects a one-time destination, and the next editor starts from the configured default again. No unedited intermediate image is stored. Color-picker commands are interactive. `lock` locks the current session with the Quickshell lock screen (`--hyprlock` selects the legacy fallback), and `reload` reloads only Quickshell.

## Lock screen

`lockscreen widgets` manages the two optional lock screen widgets, `weather` and `media`; the clock, date and battery are fixed. `enable` and `disable` take one identifier or `--all`, and `reset` restores the defaults. It only edits `lockscreen.widgets` in `user.json` and never changes desktop widgets. There is deliberately no unlock command. See [the lock screen guide](lockscreen.md).
