import json
import os
import shutil
from pathlib import Path
import subprocess
import tempfile

LAYOUTS = ("scrolling", "dwindle")
DEFAULT_LAYOUT = "dwindle"
DEFAULT_GAPS_PRESET = 2
DEFAULT_BORDER_PRESET = 0
FALLBACK_BORDERS = (0, 1, 2, 4)
FALLBACK_GAPS = ({"inner": 0, "outer": 0}, {"inner": 2, "outer": 5}, {"inner": 4, "outer": 10}, {"inner": 8, "outer": 20})


def presets(root):
    with (root / "config/theme/presets.json").open(encoding="utf-8") as source:
        return json.load(source)


def values(config, definitions):
    shell = config.get("shell", {})
    opacity = shell.get("surfaceOpacity", 0.9)
    if isinstance(opacity, bool) or not isinstance(opacity, (int, float)):
        opacity = 0.9
    opacity_preset = min(definitions["surfaceOpacity"], key=lambda preset: abs(preset["shell"] - opacity))
    radius = shell.get("cornerRadiusPreset", 1)
    blur = shell.get("blurPreset", 2)
    if isinstance(radius, bool) or not isinstance(radius, int) or radius not in range(len(definitions["cornerRadius"])):
        radius = 1
    if isinstance(blur, bool) or not isinstance(blur, int) or blur not in range(len(definitions["blur"])):
        blur = 2
    gaps = definitions.get("gaps") or FALLBACK_GAPS
    borders = [entry["size"] for entry in definitions["borders"]] if definitions.get("borders") else list(FALLBACK_BORDERS)
    return {
        "borderSize": borders[border_preset(config, len(borders))],
        "gaps": gaps[gaps_preset(config, len(gaps))],
        "windowAnimations": window_animations(config),
        "rounding": definitions["cornerRadius"][radius]["window"],
        "inactiveOpacity": opacity_preset["inactiveWindow"],
        "terminalOpacity": opacity_preset["shell"],
        "blur": definitions["blur"][blur],
    }


def hyprland_section(config):
    section = config.get("hyprland")
    return section if isinstance(section, dict) else {}


def gaps_preset(config, levels=4):
    value = hyprland_section(config).get("gapsPreset", DEFAULT_GAPS_PRESET)
    if isinstance(value, bool) or not isinstance(value, int) or value not in range(levels):
        return DEFAULT_GAPS_PRESET
    return value


def border_preset(config, levels=4):
    value = hyprland_section(config).get("borderPreset", DEFAULT_BORDER_PRESET)
    if isinstance(value, bool) or not isinstance(value, int) or value not in range(levels):
        return DEFAULT_BORDER_PRESET
    return value


def window_animations(config):
    return hyprland_section(config).get("windowAnimations") is not False


def set_hyprland_value(config, key, value):
    section = config.get("hyprland")
    if not isinstance(section, dict):
        section = {}
        config["hyprland"] = section
    changed = section.get(key) != value
    section[key] = value
    return changed


def render(value):
    blur = value["blur"]
    return (
        "return {\n"
        f'    rounding = {value["rounding"]},\n'
        f'    inactive_opacity = {value["inactiveOpacity"]:.2f},\n'
        f'    gaps_in = {value["gaps"]["inner"]},\n'
        f'    gaps_out = {value["gaps"]["outer"]},\n'
        f'    border_size = {value["borderSize"]},\n'
        f'    animations = {str(value["windowAnimations"]).lower()},\n'
        "    blur = {\n"
        f'        enabled = {str(blur["enabled"]).lower()},\n'
        f'        size = {blur["size"]},\n'
        f'        passes = {blur["passes"]},\n'
        "    },\n"
        "}\n"
    )


def cache_dir():
    return Path(os.environ.get("HYPRISM_CACHE_DIR", Path(os.environ.get("XDG_CACHE_HOME", Path.home() / ".cache")) / "hyprism"))


def generated_path():
    return cache_dir() / "theme/appearance.lua"


def layout_path():
    return cache_dir() / "theme/layout.lua"


def power_path():
    return cache_dir() / "theme/power.lua"


def write_atomic(target, content):
    target.parent.mkdir(parents=True, exist_ok=True)
    descriptor, temporary_name = tempfile.mkstemp(prefix=f".{target.stem}.", dir=target.parent)
    temporary = Path(temporary_name)
    try:
        with os.fdopen(descriptor, "w", encoding="utf-8") as output:
            output.write(content)
            output.flush()
            os.fsync(output.fileno())
        os.replace(temporary, target)
    finally:
        temporary.unlink(missing_ok=True)


def persist(value):
    write_atomic(generated_path(), render(value))


def terminal_paths():
    return cache_dir() / "theme/kitty-opacity.conf", cache_dir() / "theme/foot-opacity.ini"


def persist_terminals(value):
    opacity = f'{value["terminalOpacity"]:.2f}'
    kitty, foot = terminal_paths()
    write_atomic(kitty, f"background_opacity {opacity}\n")
    write_atomic(foot, f"[colors-dark]\nalpha={opacity}\n")


def apply_terminals_runtime(value):
    kitten = shutil.which("kitten")
    runtime = Path(os.environ.get("XDG_RUNTIME_DIR", "/tmp"))
    if not kitten or not runtime.is_dir():
        return
    for socket in runtime.glob("kitty-*"):
        if not socket.is_socket():
            continue
        try:
            subprocess.run([kitten, "@", "--to", f"unix:{socket}", "set-background-opacity", "--all", f'{value["terminalOpacity"]:.2f}'], capture_output=True, timeout=3, check=False)
        except (OSError, subprocess.SubprocessError):
            pass


def evaluate(request, failure):
    result = subprocess.run(["hyprctl", "eval", request], capture_output=True, text=True, check=False)
    if result.returncode or result.stdout.strip() != "ok":
        raise SystemExit((result.stderr or result.stdout).strip() or failure)


def apply_runtime(value):
    if not os.environ.get("HYPRLAND_INSTANCE_SIGNATURE"):
        return
    blur = value["blur"]
    if power_path().is_file():
        blur = dict(blur, enabled=False)
    animations = value["windowAnimations"] and not power_path().is_file()
    request = (
        "hl.config({ "
        f'general = {{ gaps_in = {value["gaps"]["inner"]}, gaps_out = {value["gaps"]["outer"]}, border_size = {value["borderSize"]} }}, '
        f'animations = {{ enabled = {str(animations).lower()} }}, '
        "decoration = { "
        f'rounding = {value["rounding"]}, '
        f'inactive_opacity = {value["inactiveOpacity"]:.2f}, '
        "blur = { "
        f'enabled = {str(blur["enabled"]).lower()}, '
        f'size = {blur["size"]}, '
        f'passes = {blur["passes"]}'
        " } } })"
    )
    evaluate(request, "Hyprland theme update failed")


def layout(config):
    settings = config.get("hyprland")
    value = settings.get("layout") if isinstance(settings, dict) else None
    return value if value in LAYOUTS else DEFAULT_LAYOUT


def set_layout(config, value):
    if value not in LAYOUTS:
        raise SystemExit(f"Unknown layout: {value}")
    settings = config.get("hyprland")
    if not isinstance(settings, dict):
        settings = {}
        config["hyprland"] = settings
    changed = settings.get("layout") != value
    settings["layout"] = value
    return changed


def render_layout(value):
    return f'return {{\n    layout = "{value}",\n}}\n'


def apply_layout_runtime(value):
    if not os.environ.get("HYPRLAND_INSTANCE_SIGNATURE"):
        return
    evaluate(f'hl.config({{ general = {{ layout = "{value}" }} }})', "Hyprland layout update failed")


def sync_layout(config):
    value = layout(config)
    write_atomic(layout_path(), render_layout(value))
    apply_layout_runtime(value)
    return value


def sync(config, root):
    resolved = values(config, presets(root))
    persist(resolved)
    persist_terminals(resolved)
    apply_runtime(resolved)
    apply_terminals_runtime(resolved)
    sync_layout(config)
    return resolved
