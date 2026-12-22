---
title: Installation
description: "Install Atomsk Shell from the AUR or from a repository checkout, then initialize your desktop configuration."
category: Get started
order: 1
icon: package-check
---

# Installation

Install the latest stable release from the AUR, then initialize the user configuration in English:

```bash
paru -S atomsk-shell
atomsk-shell init
```

Use `atomsk-shell init --lang pt-BR` for a new Brazilian Portuguese configuration. The initializer preserves existing user settings and unmanaged configuration paths.

The development package follows every commit on `main` and is intended for users who explicitly want unreleased changes:

```bash
paru -S atomsk-shell-git
atomsk-shell init
```

`paru` is only an example AUR helper. Both packages can also be cloned from the AUR and installed with the standard `makepkg -si` workflow.

For a repository-managed installation instead, clone Atomsk Shell and run the installer directly:

```bash
git clone https://github.com/kristyancarvalho/atomsk-shell.git
cd atomsk
make install
```

Install the interface in Brazilian Portuguese explicitly:

```bash
make install-ptbr
```

The equivalent variable form is `make install LANG=pt-BR`. Reapply an existing installation while preserving its language and user configuration with:

```bash
make update
```

Useful maintenance targets are available through `make help`. Run `make check` to validate the repository, `make reload` to reload Quickshell, and `make uninstall` to remove Atomsk-managed paths.

> [!WARNING]
> Installation provisions packages and replaces user paths managed by Atomsk Shell. Conflicting paths are moved to `~/.local/state/atomsk/backups/` before links are created. Uninstallation archives the runtime and `user.json` under `~/.local/state/atomsk/uninstalled/`.

The AUR packages own immutable files under `/usr/share/atomsk` and `/usr/bin`. User preferences remain under `~/.config/atomsk` and are not removed with the package.

## Requirements and support

- Arch Linux with internet access during initial package provisioning.
- A regular user with package-installation privileges. The repository installer additionally uses `sudo` for packages, fonts, and SDDM configuration.
- Hardware and drivers suitable for a current Hyprland and Wayland session.
- A standard user `PATH` containing `~/.local/bin` after installation.

The installer and package lists target Arch Linux. Other distributions are not currently supported by the automated installation workflow. Atomsk Shell owns a broad set of linked configuration paths and is best evaluated as a complete, opinionated desktop environment rather than layered over an unrelated dotfiles setup.

## Packages

The AUR packages pull in the runtime the shell needs, including `hyprland`, `quickshell` 0.2.0 or newer, `awww`, `matugen`, `python-pillow`, `networkmanager`, `wireplumber`, `upower`, `power-profiles-daemon`, `wl-clipboard` with `cliphist`, `grim`, `slurp` and `satty`, and the Qt 6 SDDM stack (`sddm`, `qt6-declarative`, `qt6-svg`, and `qt6-virtualkeyboard`). The Kvantum, qt5ct, qt6ct, and Papirus theming stack is also installed. Optional extras such as `ddcutil` for external monitor brightness, `flatpak`, and `fastfetch` are listed as optional dependencies; `pacman -Qi atomsk-shell` shows them with their purpose. The repository installer reads `packages/pacman.txt` and `packages/aur.txt` instead.

Atomsk Shell installs its Qt 6 Pixie SDDM fork as `atomsk-pixie`. The login theme reads the same wallpaper, generated palette, and interface language as the desktop from `/var/lib/atomsk/sddm/theme.conf`. Session choices use bundled DE/WM logos where the projects publish artwork, with a neutral desktop mark for unknown sessions.

- **Language.** The `language=` value in `theme.conf` is written from `atomsk-shell language`. `atomsk-shell language set en` and `atomsk-shell language set pt-BR` update only that line, so the wallpaper and palette are untouched and the next login screen uses the new language. A missing or unknown value falls back to English. The greeter never reads `LANG`, `LC_ALL`, or the SDDM account's locale.
- **Clock font.** The clock uses Google Sans Flex, the same family as the lock screen. The theme bundles the Regular, Medium, and SemiBold files under `assets/fonts/` (SIL Open Font License 1.1, `licenses/OFL-1.1.txt`), so the greeter does not depend on fonts installed in a home directory.
- **Card and blur.** The login card is one item that owns the position, opacity, shake, and frosted-glass backdrop. The blur samples only the wallpaper behind the card, so text and icons stay sharp. It needs Qt Quick effects (`QtQuick.Effects`, part of `qt6-declarative`); without a working scene-graph shader backend the card falls back to a translucent surface.
- **Virtual keyboard.** The Qt Quick Virtual Keyboard follows the Atomsk Shell palette through a bundled style at `imports/QtQuick/VirtualKeyboard/Styles/atomsk`, and is sized to about a third of the screen height. Qt only finds custom styles on its import path, so `config/sddm/20-atomsk.conf` sets `GreeterEnvironment` to `QT_IM_MODULE=qtvirtualkeyboard`, `QT_VIRTUALKEYBOARD_STYLE=atomsk`, and `QML_IMPORT_PATH=/usr/share/sddm/themes/atomsk-pixie/imports`. Without that import path the greeter silently shows Qt's default black keyboard.
- **Power controls.** Suspend, restart, and shut down appear in the top-right corner only when SDDM reports `canSuspend`, `canReboot`, and `canPowerOff`. SDDM's test mode reports all of them as unavailable, so they are hidden there.

To preview the installed theme without leaving the desktop session, run SDDM's greeter test mode with the same environment the real greeter receives:

```bash
QT_IM_MODULE=qtvirtualkeyboard \
QT_VIRTUALKEYBOARD_STYLE=atomsk \
QML_IMPORT_PATH=/usr/share/sddm/themes/atomsk-pixie/imports \
sddm-greeter-qt6 --test-mode --theme /usr/share/sddm/themes/atomsk-pixie
```

This opens a separate greeter preview. Do not restart SDDM or log out to preview theme changes.

## First launch

After `atomsk-shell init`, choose **Hyprland** in your display manager, or start it from a TTY. The shell, wallpaper, and theme start automatically from Hyprland's autostart. Set your weather location with `atomsk-shell weather location "City"` and review the [configuration reference](configuration.md) for everything else.

## Troubleshooting

| Symptom | What to check |
| --- | --- |
| No bar or widgets after login | `~/.cache/atomsk/quickshell-startup.log`; run `atomsk-shell reload` |
| `atomsk-shell: command not found` after a repository install | `~/.local/bin` must be on `PATH` |
| Weather stays empty | Set a location with `atomsk-shell weather location`; the service needs network access to Open-Meteo |
| Lock request refused | `/etc/pam.d/atomsk-lock` must exist; reinstall the package or run `make update` |
| Colors did not follow a wallpaper change | The palette may be set to a preset; `atomsk-shell theme palette set wallpaper` |
| Paths you configured were replaced | Conflicting files are kept in `~/.local/state/atomsk/backups/` |
