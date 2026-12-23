<p align="center">
  <img src="assets/branding/banner.svg" alt="Atomsk Shell — themes pop out of your wallpaper, please don&#39;t ask how" width="100%">
</p>

<h1 align="center">Atomsk Shell</h1>

<p align="center">
  <strong>A cohesive, wallpaper-driven Hyprland desktop built with Quickshell.</strong><br>
  <em>Themes pop out of your wallpaper. Please don&#39;t ask how.</em>
</p>

<p align="center">
  Atomsk Shell was called Hyprism until v0.4.0. See <a href="docs/installation.md#upgrading-from-hyprism">Upgrading from Hyprism</a>.
</p>

<p align="center">
  <a href="https://archlinux.org/"><img alt="Arch Linux" src="https://img.shields.io/badge/Arch_Linux-1793D1?style=flat-square&amp;logo=archlinux&amp;logoColor=white"></a>
  <a href="https://hypr.land/"><img alt="Hyprland on Wayland" src="https://img.shields.io/badge/Hyprland-Wayland-58E1FF?style=flat-square"></a>
  <a href="https://quickshell.org/"><img alt="Quickshell with QML" src="https://img.shields.io/badge/Quickshell-QML-41CD52?style=flat-square&amp;logo=qt&amp;logoColor=white"></a>
  <a href="https://github.com/InioX/matugen"><img alt="Matugen dynamic color" src="https://img.shields.io/badge/Matugen-dynamic_color-8B5CF6?style=flat-square"></a>
</p>

## Overview

Atomsk Shell is an automated dotfiles environment for a personalized Hyprland session. Quickshell provides the morphing island, panels, notifications, desktop widgets, and a native lock screen; Matugen turns the current wallpaper into one semantic palette shared throughout the desktop.

It is opinionated: it manages a complete session rather than acting as a component library, with language, weather, widget visibility, monitors, and appearance kept in one declarative configuration.

## Features

### Shell

- Compact and expanded island with workspaces, window context, status, battery, and media state.
- Hub with NetworkManager, Bluetooth, audio, brightness, power profiles, Do Not Disturb, notifications, media, and appearance controls.
- App Launcher, Clipboard, Emoji Picker, Wallpaper Picker, Power Menu, recording selector, OSD, notification popups, and history.
- Fast morphing transitions and focus-following keyboard navigation across interactive panels.

### Desktop

- Bento-style widgets for clock, weather, performance, network, storage, system information, sensors, services, tasks, processes, and media.
- Persistent per-widget controls through `atomsk-shell` and `user.json`.
- A configurable bar: top, bottom, left or right edge with start, center or end alignment, full width mode, size presets, and a choice of shown elements, plus a Settings panel for theme, bar and widget options.
- Hyprland configuration in Lua for monitors, workspaces, layouts, rules, gestures, keybindings, animations, and autostart.

### Theming

- Wallpaper-derived dark and light semantic palettes, or a fixed preset: Nord, Tokyo Night, Catppuccin, Gruvbox, Everforest, Rosé Pine, Solarized, Dracula, One, Kanagawa, Oxocarbon, Ayu, or Black & White.
- Seven light-palette temperature levels and optional scheduled light/dark switching.
- Coordinated output for Quickshell, Hyprland, Hyprlock, SDDM, GTK, Qt/Kvantum, Kitty, Foot, hyprtoolkit, Starship, tmux, Neovim, Fastfetch, and Zathura.
- Live palette updates for the running shell and supported terminal/toolkit applications.

### Utilities

- Native and Flatpak application indexing, Wayland portals, clipboard history, screenshots, monitor or region recording, color picking, session locking with a native Quickshell lock screen ([guide](docs/lockscreen.md)), and night mode.
- English and Brazilian Portuguese interfaces with live language switching.
- A stable user-facing CLI plus Makefile workflows for installation, updates, validation, reloads, and removal.

## Preview

[![Animated Atomsk Shell feature tour](assets/demo/atomsk-tour.webp)](assets/demo/atomsk-tour.mp4)

| Desktop and compact island | Desktop widgets |
| --- | --- |
| ![Dark and light Atomsk Shell desktop with the compact island](assets/screenshots/desktop.webp) | ![Dark and light desktop widget dashboard](assets/screenshots/desktop-widgets.webp) |
| **Hub** | **App Launcher** |
| ![Dark and light Atomsk Shell Hub with notifications](assets/screenshots/control-center.webp) | ![Dark and light App Launcher](assets/screenshots/launcher.webp) |
| **Style, windows and shadows** | **Bar and widget order** |
| ![Dark and light Settings panel with shadows and animation styles](assets/screenshots/settings-shadows.webp) | ![Dark and light Settings panel with the draggable bar item zones](assets/screenshots/settings-bar.webp) |
| **Corner hooks** | **Hooks on panels** |
| ![Dark and light bar with corner hooks hugging the windows](assets/screenshots/bar-hooks.webp) | ![Dark and light Hub panel joined to the screen edge by corner hooks](assets/screenshots/bar-hooks-panel.webp) |

More in the [gallery](docs/gallery.md).

## Installation

Install the latest stable release from the AUR and initialize the user configuration:

```bash
paru -S atomsk-shell
atomsk-shell init
```

Use `atomsk-shell init --lang pt-BR` for Brazilian Portuguese. `atomsk-shell-git` tracks `main` for unreleased changes, and a repository-managed install is available with `make install`. See the [installation guide](docs/installation.md) for requirements, the manual installer, and uninstalling.

## Documentation

| Topic | Guide |
| --- | --- |
| Install, update, requirements | [Installation](docs/installation.md) |
| `user.json` fields | [Configuration](docs/configuration.md) |
| Commands and shell actions | [CLI reference](docs/cli.md) |
| Clock, weather, system cards | [Desktop widgets](docs/desktop-widgets.md) |
| Native lock screen | [Lock screen](docs/lockscreen.md) |
| Palettes and presets | [Theming](docs/theming.md) |
| Shortcuts and your own bindings | [Keybindings](docs/keybindings.md) |
| English and PT-BR | [Localization](docs/localization.md) |
| Layout, contributing, credits | [Development](docs/development.md) |
| Screenshots and video | [Gallery](docs/gallery.md) |

Preview the Astro documentation website locally with Docker Compose using `make website` (default `http://localhost:4321`). See the [website development notes](docs/development.md#documentation-website) for authoring, alternate ports, and cleanup commands.

## Contributing

Use the [issue chooser](https://github.com/kristyancarvalho/atomsk/issues/new/choose) for bugs and requests, and run `make check` before proposing a change. Details are in the [development guide](docs/development.md).

## License

Atomsk Shell is available under the [MIT License](LICENSE). Credits and third-party licenses are listed in the [development guide](docs/development.md#credits-and-licenses).
