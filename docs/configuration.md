---
title: Configuration
description: "Every user.json field with its default, how changes are applied, and the environment variables Atomsk Shell reads."
category: Guides
order: 5
icon: sliders-horizontal
---

Every personal preference lives in one JSON file, `~/.config/atomsk/user.json`. `atomsk-shell init` creates it from the defaults in `config/user.json` and later merges new defaults without replacing values you set. The repository installer does the same during `make install` and `make update`.

Your own Hyprland shortcuts live next to it in `~/.config/atomsk/keybindings.lua`; see [Keybindings](keybindings.md#adding-and-replacing-shortcuts).

## How changes are applied

`atomsk-shell` validates every change, preserves unrelated values, and replaces the file atomically. The running shell watches the file and applies new preferences without a restart. Commands that also affect Hyprland, such as `layout`, `theme radius`, and `theme blur`, apply the value to the running compositor too, and palette or appearance changes regenerate the theme files. Prefer the CLI for anything it exposes; edit the file by hand only for options it does not cover, such as storage mounts or widget limits.

## Reference

### General

| Field | Default | Meaning |
| --- | --- | --- |
| `language` | `"en"` | Interface language, `en` or `pt-BR`; see [Localization](localization.md) |
| `paths.wallpapers` | `~/Pictures/Wallpapers` | Folder listed by the wallpaper picker and `wallpaper random` |
| `paths.screenshots` | `~/Pictures/Screenshots` | Default save folder for screenshots; the installer localizes it from your XDG Pictures directory |
| `paths.recordings` | `~/Videos/Recordings` | Folder for screen recordings |
| `hyprland.layout` | `"dwindle"` | Layout of normal workspaces, `dwindle` or `scrolling` |
| `hyprland.gapsPreset` | `3` | Gaps between windows and to the screen, `0..6`: 0/0, 1/2, 2/5, 4/10, 6/14, 8/20, 12/30 px (inner/outer) |
| `hyprland.borderPreset` | `0` | Window border size, `0..6`: 0, 1, 2, 3, 4, 6 or 8 px; the colors follow the theme |
| `hyprland.windowShadows` | `true` | Hyprland window shadows; always off while the power saver is active |
| `hyprland.windowAnimations` | `true` | Hyprland window and workspace animations; always off while the power saver is active |
| `keyboard.default` | `null` | Layout override for all keyboards; `null` keeps the detected system layout |
| `keyboard.devices` | `{}` | Per-device layout overrides set by `atomsk-shell keyboard set` |

### Appearance

| Field | Default | Meaning |
| --- | --- | --- |
| `appearance.mode` | `"dark"` | `dark` or `light` |
| `appearance.palette` | `"wallpaper"` | `wallpaper` or a preset: `nord`, `tokyo-night`, `catppuccin`, `gruvbox`, `everforest`, `rose-pine`, `solarized`, `dracula`, `one`, `kanagawa`, `oxocarbon`, `ayu`, `monochrome` |
| `appearance.whiteTemperature` | `0` | Warmth of the light wallpaper theme, `0` (neutral) to `6` (amber), mixing 0 to 62% warm white in seven steps |
| `appearance.schedule.enabled` | `false` | Switch between light and dark automatically |
| `appearance.schedule.lightStart`, `darkStart` | `"07:00"`, `"18:00"` | Start of the light and dark intervals |
| `shell.surfaceOpacity` | `0.9` | Opacity of shell surfaces; `theme surface-opacity set 0..6` picks 1.0, 0.98, 0.96, 0.93, 0.9, 0.84, or 0.78 |
| `shell.cornerRadiusPreset` | `3` | Corner radius preset `0..6`, also applied to windows (0 to 30 px) |
| `shell.blurPreset` | `4` | Compositor blur preset `0..6`, from off to heavy; `0` disables blur |
| `shell.barShadow` | `true` | Shadow under the bar and the panels that open from it |
| `shell.notificationAlign` | `"center"` | Horizontal place of the notification popups: `left`, `center` or `right` |
| `shell.notificationPosition` | `"top"` | Screen edge of the popups: `top` or `bottom`; they stay clear of the bar |
| `shell.notificationSize` | `2` | Popup size, `0..4`, scaling the whole card by 0.8, 0.9, 1, 1.15 or 1.3 |
| `shell.shadowPreset` | `3` | How far every shadow spreads, `0..6`, from tight to huge; sets the Hyprland shadow range (6, 14, 22, 30, 40, 52, 66) and the size of the bar and panel shadows together |

See [Theming](theming.md) for how these values reach each application.

The opacity, corner radius, blur, white temperature, gap and border settings use seven levels, and `presetVersion` records which scale the file uses. Files saved with the earlier four level scale are converted by index the first time any `atomsk-shell` command, the shell start script or the installer reads them, so every setting keeps its value. The original is kept once as `user.json.presets-v1.bak` next to the file. The bar sizes and the animation speed keep four levels.

### Shell geometry

| Field | Default | Meaning |
| --- | --- | --- |
| `shell.primaryMonitor` | `""` | Fallback output for panels when Hyprland reports no focused monitor; panels otherwise open on the focused monitor |
| `shell.islandWidth` | `620` | Legacy bar length, used only to pick the nearest `shell.bar` size when `shell.bar` is missing |
| `shell.compactHeight` | `44` | Legacy bar thickness, used only to pick the nearest `shell.bar` size when `shell.bar` is missing |
| `shell.topMargin` | `8` | Legacy gap between the bar and the screen edge, used only to pick the nearest `shell.bar.marginPreset` when `shell.bar` is missing |
| `shell.animationPack` | `"atomsk"` | Animation style for the shell and Hyprland: `atomsk`, `snappy`, `playful`, `fluid` or `minimal`; see [Animation packs](#animation-packs) |
| `shell.animationPreset` | `2` | Animation speed, `0..3`: off, fast (0.6x), default, relaxed (1.6x); scales every shell and Hyprland animation, and off disables both |
| `shell.widgetLayout.position` | `"center"` | Desktop widget board position: `center`, `top-left`, `top-right`, `bottom-left`, `bottom-right` |
| `shell.widgetLayout.columns` | `[["clock", "weather", "system", "network", "storage"], ["uptime", "sensors", "services", "tasks", "processes", "media"]]` | Widgets of the first and second column, from top to bottom. Unknown or repeated names are ignored and missing ones return to their default column. A clock and a weather widget that are neighbors in a column share one row |

### Animation packs

A pack sets the character of every animation in one choice: the curves, the movement of windows, workspaces and layers in Hyprland, and the easing and overshoot of shell panels. The speed preset is independent and scales whichever pack is active.

| Pack | Character |
| --- | --- |
| `atomsk` | The default: smooth deceleration, a soft spring on new windows and a slight overshoot when panels open |
| `snappy` | Short and crisp, with no overshoot |
| `playful` | Springs and overshoot, windows that pop in with a bounce |
| `fluid` | Long, smooth movement with workspaces that slide and fade |
| `minimal` | Fades only: nothing scales, slides or grows |

The base durations of the shell animations belong to the pack, so the old `shell.animationFast` and `shell.animationNormal` keys are no longer read.

### Bar

The bar is configured in Settings → Bar or with `atomsk-shell bar`. All fields live under `shell.bar`:

| Field | Default | Meaning |
| --- | --- | --- |
| `shell.bar.edge` | `"top"` | Screen edge: `top`, `bottom`, `left`, `right` |
| `shell.bar.align` | `"center"` | Position along the edge: `start`, `center`, `end`; `start` and `end` place the bar in a corner |
| `shell.bar.fill` | `false` | Stretch the bar across the whole edge with no margin or rounded corners, like a traditional panel |
| `shell.bar.lengthPreset` | `1` | Size along the edge, `0..3`: 520, 620, 740, 860 px (ignored when `fill` is on) |
| `shell.bar.thicknessPreset` | `1` | Size across the edge, `0..3`: 36, 44, 52, 60 px |
| `shell.bar.marginPreset` | `2` | Gap between the bar and the screen edge, `0..3`: 0, 4, 8, 14 px (always 0 when `fill` is on). Windows keep the same distance from the bar: the space reserved for them is this gap minus the outer window gap, so the two add up to this value unless the outer window gap is larger |
| `shell.bar.hooks` | `false` | Concave hooks where the bar and the panels that open from it meet the screen edge, so the bar seems to hug the windows. Their radius is the window corner radius from `shell.cornerRadiusPreset`; they only appear where the surface touches an edge, which needs `marginPreset` `0`, and they match a window corner exactly when the outer window gap is 0 |
| `shell.bar.items.<name>` | `true` | Show `workspaces`, `media`, `clock`, `weather`, `network`, `bluetooth` or `battery` |
| `shell.bar.layout` | `{"start": ["workspaces", "media"], "center": ["clock", "weather"], "end": ["network", "bluetooth", "battery"]}` | Zone and order of each element, from the start of the bar to its end (top to bottom on a side bar). Unknown or repeated names are ignored, missing ones return to their default zone, and `media` cannot be in the center |

In Settings → Bar, drag a toggle to reorder it inside its zone or to move it to another zone; with a toggle focused, `Alt` with the arrow keys does the same. The bar draws each zone in the order of `shell.bar.layout`, and the expanded bar (shown when the pointer rests on it) follows the same zones. While music plays, the expanded bar shows the player card in the middle of the center zone, in place of the clock; recording replaces the clock the same way. On a side bar, `start`, `center` and `end` are the top, the middle and the bottom, and the player title is drawn next to the zone that holds `media`. A clock and a weather element that are neighbors in a zone share one row in the side bar's expanded view.

The Width and Height controls in Settings map to length and thickness depending on the edge: on a top or bottom bar, width is the length; on a left or right bar, width is the thickness. The preset sizes come from `config/theme/presets.json`.

In full width mode (full height on a side bar) the bar sits flush against the edge and its corners are square. Menus replace the bar while they are open, as they do for a floating bar, but they stay flush with the edge: the corners touching the edge are square and only the far corners are rounded. The expanded hover state spreads workspaces, time and status to both ends of the bar.

A left or right bar shows only icons. Hovering it widens it to show the network name, connected Bluetooth device, battery percentage, time, date and weather, and a media card with the cover, title, progress and controls while something is playing. Menus open from the bar's edge, and the power menu, window switcher and recording selector switch to a vertical layout. The battery indicator only appears on machines with a system battery; batteries of peripherals such as wireless mice are ignored. The lock screen password prompt uses the same edge, alignment, size and full width setting, because it morphs into the bar at unlock.

### Desktop widgets

Each widget has `shell.widgets.<name>.enabled`, which you can change from Settings → Widgets (one toggle per widget and one for all of them) or with `atomsk-shell widgets`. Some accept extra options:

| Widget | Option | Default | Meaning |
| --- | --- | --- | --- |
| `network` | `historySamples` | `60` | Points in the traffic graph, 15 to 180 |
| `network` | `interface` | `"auto"` | Interface to measure, or `auto` |
| `storage` | `mounts` | `["/", "/home"]` | Mount points to show |
| `services` | `items` | NetworkManager, Bluetooth, PipeWire | Units to monitor; manage with `atomsk-shell services` |
| `services` | `problemOnly` | `false` | Show the card only when a unit is unhealthy |
| `tasks` | `limit` | `3` | Number of tasks shown |
| `processes` | `limit` | `3` | Processes per list, 1 to 6 |

The [desktop widgets guide](desktop-widgets.md) describes each card.

### Lock screen

| Field | Default | Meaning |
| --- | --- | --- |
| `lockscreen.widgets.weather` | `true` | Show the weather widget on the lock screen |
| `lockscreen.widgets.media` | `true` | Show the media strip on the lock screen |

These are independent of the desktop widgets. See [Lock screen](lockscreen.md).

### Weather

| Field | Default | Meaning |
| --- | --- | --- |
| `weather.enabled` | `true` | Fetch weather at all |
| `weather.location` | `"São Paulo"` | Display name; set with `atomsk-shell weather location NAME` |
| `weather.latitude`, `weather.longitude`, `weather.timezone` | São Paulo | Resolved by the CLI through Open-Meteo geocoding |
| `weather.refreshMinutes` | `30` | Refresh interval |

### Power saver

| Field | Default | Meaning |
| --- | --- | --- |
| `powerSaver.autoOnBattery` | `true` | Turn the mode on when the charger is unplugged and off when it returns |
| `powerSaver.reduceEffects` | `true` | Disable compositor animations, blur and shadows, shorten shell animations, and poll the system less often |
| `powerSaver.onEnable` | `[]` | Commands run when the mode turns on |
| `powerSaver.onDisable` | `[]` | Commands run when the mode turns off |

Toggle it from the Hub, with `Super+Shift+I`, or with `atomsk-shell power-saver on|off|toggle`. A manual choice lasts until the power source changes. With `power-profiles-daemon` installed, the mode also selects the `power-saver` profile and restores the previous one afterwards.

Commands run in order through `sh -c` when the mode changes, so restarting the shell does not repeat them. When a new session starts with the mode already on, the `onEnable` commands run once more, because settings such as device power states do not survive a reboot. Each one has 30 seconds; a failure does not stop the next. Their output goes to `~/.cache/atomsk/state/power-saver.log`. They run as your user, so anything that needs root must be granted to your user beforehand.

```json
"powerSaver": {
  "onEnable": ["brightnessctl -c backlight set 40%", "rfkill block bluetooth"],
  "onDisable": ["brightnessctl -c backlight set 100%", "rfkill unblock bluetooth"]
}
```

## Environment variables

These variables are read by the scripts and the shell. They are mostly useful for development and testing.

| Variable | Effect |
| --- | --- |
| `ATOMSK_ROOT` | Runtime root for scripts, QML, and wallpapers; overrides `~/.local/share/atomsk` and `/usr/share/atomsk` |
| `ATOMSK_CONFIG` | Path of `user.json` used by the CLI and scripts |
| `ATOMSK_CACHE_DIR` | Cache folder for wallpaper state and generated theme files |
| `ATOMSK_WALLPAPER_DIR` | Wallpaper folder, overriding `paths.wallpapers` |
| `ATOMSK_QS_PATH` | Start Quickshell from this `shell.qml` instead of the named configuration |

The shell reads `user.json` from `$XDG_CONFIG_HOME/atomsk/`, so when `ATOMSK_CONFIG` points elsewhere, set `XDG_CONFIG_HOME` to match, as the development session does.
