import isolation
import copy
import importlib.util
import json
import os
from pathlib import Path
import re
import subprocess
import tempfile
import unittest
from unittest import mock


ROOT = Path(__file__).resolve().parents[1]
CLI = ROOT / "scripts/atomsk-shell"


def load(name, relative):
    specification = importlib.util.spec_from_file_location(name, ROOT / relative)
    module = importlib.util.module_from_spec(specification)
    specification.loader.exec_module(module)
    return module


APPEARANCE = load("atomsk_presets_appearance", "scripts/theme/hyprland_appearance.py")
THEME = load("atomsk_presets_theme", "scripts/theme/generate-theme.py")
PRESETS = json.loads((ROOT / "config/theme/presets.json").read_text(encoding="utf-8"))

OLD = {
    "whiteTemperature": [0, 0.22, 0.42, 0.62],
    "surfaceOpacity": [{"shell": 1.0, "inactiveWindow": 1.0}, {"shell": 0.96, "inactiveWindow": 0.98}, {"shell": 0.9, "inactiveWindow": 0.94}, {"shell": 0.78, "inactiveWindow": 0.9}],
    "cornerRadius": [{"scale": 0.55, "window": 8}, {"scale": 1.0, "window": 14}, {"scale": 1.35, "window": 19}, {"scale": 1.7, "window": 24}],
    "blur": [{"enabled": False, "size": 3, "passes": 1}, {"enabled": True, "size": 3, "passes": 1}, {"enabled": True, "size": 5, "passes": 2}, {"enabled": True, "size": 8, "passes": 3}],
    "gaps": [{"inner": 0, "outer": 0}, {"inner": 2, "outer": 5}, {"inner": 4, "outer": 10}, {"inner": 8, "outer": 20}],
    "borders": [{"size": 0}, {"size": 1}, {"size": 2}, {"size": 4}],
}
OLD_DEFAULTS = {"surfaceOpacity": 2, "cornerRadius": 1, "blur": 2, "gaps": 2, "borders": 0}
FINE = ("whiteTemperature", "surfaceOpacity", "cornerRadius", "blur", "gaps", "borders")


def legacy_config():
    return {
        "appearance": {"mode": "light", "palette": "nord", "whiteTemperature": 3},
        "shell": {"surfaceOpacity": 0.78, "cornerRadiusPreset": 3, "blurPreset": 2},
        "hyprland": {"layout": "dwindle", "gapsPreset": 2, "borderPreset": 3},
    }


ANIMATIONS_MODULE = ROOT / "config/hypr/modules/animations.lua"
PACK_IDS = ["atomsk", "snappy", "playful", "fluid", "minimal"]


class AnimationPackTests(unittest.TestCase):
    def pack(self, name):
        return next(pack for pack in PRESETS["animationPacks"] if pack["id"] == name)

    def test_packs_are_valid_and_the_default_comes_first(self):
        APPEARANCE.validate_animation_packs(PRESETS)
        self.assertEqual([pack["id"] for pack in PRESETS["animationPacks"]], PACK_IDS)
        self.assertEqual(PRESETS["defaults"]["animationPack"], "atomsk")

    def test_validation_rejects_broken_packs(self):
        for mutate in (
            lambda pack: pack["leaves"].pop("fadeIn"),
            lambda pack: pack["leaves"]["fade"].update(curve="missing"),
            lambda pack: pack["leaves"]["fade"].update(speed=0),
            lambda pack: pack["shell"]["easing"].update(panel="Bounce"),
            lambda pack: pack["shell"]["durations"].update(fast=0),
            lambda pack: pack["shell"].update(morphStyle="spin"),
            lambda pack: pack["curves"].update(other={"type": "bezier", "points": [[0, 0], [1, 1]]}),
        ):
            broken = copy.deepcopy(PRESETS)
            mutate(broken["animationPacks"][1])
            with self.subTest(mutation=mutate):
                with self.assertRaises((ValueError, KeyError)):
                    APPEARANCE.validate_animation_packs(broken)

    def test_the_built_in_fallback_is_the_atomsk_pack(self):
        rendered = APPEARANCE.render_animations(self.pack("atomsk"), 1)
        module = ANIMATIONS_MODULE.read_text(encoding="utf-8")
        self.assertTrue(module.endswith(rendered))
        self.assertIn('loadfile(cache .. "/theme/animations.lua")', module)

    def test_speed_scales_every_leaf_and_disables_nothing_by_itself(self):
        pack = self.pack("atomsk")
        rendered = APPEARANCE.render_animations(pack, 1.6)
        self.assertIn('leaf = "windows", enabled = true, speed = 3.84, bezier = "atomsk"', rendered)
        self.assertIn('leaf = "windowsIn", enabled = true, speed = 2.08, spring = "atomskWindow", style = "popin 93%"', rendered)
        self.assertEqual(rendered.count("hl.animation("), 13)

    def test_minimal_keeps_windows_from_moving_and_only_fades(self):
        rendered = APPEARANCE.render_animations(self.pack("minimal"), 1)
        self.assertIn('leaf = "windowsMove", enabled = false', rendered)
        self.assertIn('style = "popin 100%"', rendered)
        self.assertNotIn("slide", rendered)

    def test_values_follow_the_chosen_pack_and_speed(self):
        config = {"shell": {"animationPack": "fluid", "animationPreset": 3}, "hyprland": {}}
        resolved = APPEARANCE.values(config, PRESETS)
        self.assertEqual(resolved["animationPack"]["id"], "fluid")
        self.assertEqual(resolved["animationScale"], 1.6)
        self.assertIs(resolved["animationsEnabled"], True)
        config["shell"]["animationPreset"] = 0
        self.assertIs(APPEARANCE.values(config, PRESETS)["animationsEnabled"], False)
        config["shell"]["animationPreset"] = 2
        config["hyprland"]["windowAnimations"] = False
        self.assertIs(APPEARANCE.values(config, PRESETS)["animationsEnabled"], False)

    def test_unknown_or_missing_packs_fall_back_to_the_default(self):
        for shell in ({}, {"animationPack": "bouncy"}, {"animationPack": 3}, {"animationPack": None}):
            with self.subTest(shell=shell):
                self.assertEqual(APPEARANCE.animation_pack({"shell": shell}, PRESETS)["id"], "atomsk")
        self.assertEqual(APPEARANCE.animation_pack({}, PRESETS)["id"], "atomsk")


class PresetTableTests(unittest.TestCase):
    def test_fine_presets_have_seven_levels_and_bar_presets_have_four(self):
        for name in FINE:
            with self.subTest(name=name):
                self.assertEqual(len(PRESETS[name]), 7)
        for name in ("barLength", "barThickness", "barMargin", "animationSpeed"):
            with self.subTest(name=name):
                self.assertEqual(len(PRESETS[name]), 4)

    def test_cli_level_count_matches_the_tables(self):
        match = re.search(r"(?m)^PRESET_LEVELS = (\d+)$", CLI.read_text(encoding="utf-8"))
        self.assertEqual(int(match.group(1)), len(PRESETS["surfaceOpacity"]))
        match = re.search(r"readonly property int fineLevels: (\d+)", (ROOT / "config/quickshell/Design.qml").read_text(encoding="utf-8"))
        if match:
            self.assertEqual(int(match.group(1)), len(PRESETS["surfaceOpacity"]))

    def test_every_old_level_survives_at_its_mapped_position(self):
        for name in FINE:
            with self.subTest(name=name):
                mapping = PRESETS["legacy"][name]
                self.assertEqual(len(mapping), 4)
                self.assertEqual(mapping, sorted(set(mapping)))
                for old_index, new_index in enumerate(mapping):
                    if name == "whiteTemperature":
                        self.assertEqual(PRESETS[name][new_index]["strength"], OLD[name][old_index])
                    else:
                        self.assertEqual(PRESETS[name][new_index], OLD[name][old_index])

    def test_defaults_keep_the_value_that_used_to_be_the_default(self):
        defaults = PRESETS["defaults"]
        for name, old_index in OLD_DEFAULTS.items():
            with self.subTest(name=name):
                self.assertEqual(PRESETS[name][defaults[name]], OLD[name][old_index])
        self.assertEqual(PRESETS["whiteTemperature"][defaults["appearance"]["whiteTemperature"]]["strength"], 0)

    def test_levels_grow_monotonically(self):
        self.assertEqual([entry["strength"] for entry in PRESETS["whiteTemperature"]], sorted(entry["strength"] for entry in PRESETS["whiteTemperature"]))
        self.assertEqual([entry["shell"] for entry in PRESETS["surfaceOpacity"]], sorted((entry["shell"] for entry in PRESETS["surfaceOpacity"]), reverse=True))
        self.assertEqual([entry["scale"] for entry in PRESETS["cornerRadius"]], sorted(entry["scale"] for entry in PRESETS["cornerRadius"]))
        self.assertEqual([entry["window"] for entry in PRESETS["cornerRadius"]], sorted(entry["window"] for entry in PRESETS["cornerRadius"]))
        self.assertEqual([entry["size"] for entry in PRESETS["blur"][1:]], sorted(entry["size"] for entry in PRESETS["blur"][1:]))
        self.assertEqual([entry["outer"] for entry in PRESETS["gaps"]], sorted(entry["outer"] for entry in PRESETS["gaps"]))
        self.assertEqual([entry["size"] for entry in PRESETS["borders"]], sorted(entry["size"] for entry in PRESETS["borders"]))

    def test_default_configuration_is_already_on_the_current_version(self):
        config = json.loads((ROOT / "config/user.json").read_text(encoding="utf-8"))
        self.assertEqual(config["presetVersion"], PRESETS["version"])
        self.assertEqual(config["shell"]["cornerRadiusPreset"], PRESETS["defaults"]["cornerRadius"])
        self.assertEqual(config["shell"]["blurPreset"], PRESETS["defaults"]["blur"])
        self.assertEqual(config["hyprland"]["gapsPreset"], PRESETS["defaults"]["gaps"])
        self.assertEqual(config["hyprland"]["borderPreset"], PRESETS["defaults"]["borders"])
        self.assertEqual(config["appearance"]["whiteTemperature"], PRESETS["defaults"]["appearance"]["whiteTemperature"])
        self.assertFalse(APPEARANCE.migrate_presets(copy.deepcopy(config), PRESETS))


class MigrationTests(unittest.TestCase):
    def test_every_saved_index_moves_to_the_level_with_the_same_value(self):
        config = legacy_config()
        self.assertTrue(APPEARANCE.migrate_presets(config, PRESETS))
        self.assertEqual(config["presetVersion"], 2)
        self.assertEqual(config["appearance"]["whiteTemperature"], 6)
        self.assertEqual(config["shell"]["cornerRadiusPreset"], 5)
        self.assertEqual(config["shell"]["blurPreset"], 4)
        self.assertEqual(config["hyprland"]["gapsPreset"], 3)
        self.assertEqual(config["hyprland"]["borderPreset"], 4)
        self.assertEqual(config["shell"]["surfaceOpacity"], 0.78)
        self.assertEqual(config["appearance"]["palette"], "nord")

    def test_migration_is_idempotent(self):
        config = legacy_config()
        APPEARANCE.migrate_presets(config, PRESETS)
        snapshot = copy.deepcopy(config)
        self.assertFalse(APPEARANCE.migrate_presets(config, PRESETS))
        self.assertEqual(config, snapshot)

    def test_missing_keys_stay_missing_and_invalid_ones_fall_back(self):
        config = {"appearance": {"whiteTemperature": 9}, "shell": {"cornerRadiusPreset": "x", "blurPreset": True}, "hyprland": {}}
        APPEARANCE.migrate_presets(config, PRESETS)
        self.assertEqual(config["appearance"]["whiteTemperature"], 0)
        self.assertEqual(config["shell"]["cornerRadiusPreset"], PRESETS["defaults"]["cornerRadius"])
        self.assertEqual(config["shell"]["blurPreset"], PRESETS["defaults"]["blur"])
        self.assertNotIn("gapsPreset", config["hyprland"])
        self.assertNotIn("borderPreset", config["hyprland"])

    def test_legacy_warm_white_becomes_the_matching_level(self):
        config = {"appearance": {"warmWhite": True}}
        APPEARANCE.migrate_presets(config, PRESETS)
        self.assertEqual(config["appearance"]["whiteTemperature"], 4)

    def test_newer_versions_are_left_alone(self):
        config = {"presetVersion": 3, "shell": {"cornerRadiusPreset": 6}}
        self.assertFalse(APPEARANCE.migrate_presets(config, PRESETS))
        self.assertEqual(config["shell"]["cornerRadiusPreset"], 6)


class MigrationCommandTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.base = Path(temporary.name)
        runtime = self.base / "runtime"
        (runtime / "config/theme").mkdir(parents=True)
        (runtime / "config/theme/presets.json").write_text((ROOT / "config/theme/presets.json").read_text(encoding="utf-8"), encoding="utf-8")
        (runtime / "config/user.json").write_text((ROOT / "config/user.json").read_text(encoding="utf-8"), encoding="utf-8")
        (runtime / "scripts").symlink_to(ROOT / "scripts")
        self.real = self.base / "stored.json"
        self.real.write_text(json.dumps(legacy_config()), encoding="utf-8")
        self.link = self.base / "user.json"
        self.link.symlink_to(self.real)
        self.environment = dict(os.environ, ATOMSK_ROOT=str(runtime), ATOMSK_CONFIG=str(self.link), ATOMSK_CACHE_DIR=str(self.base / "cache"))

    def run_cli(self, *arguments, environment=None):
        return subprocess.run([str(CLI), *arguments], env=environment or self.environment, text=True, capture_output=True, check=False)

    def test_settings_migrate_converts_once_and_keeps_one_backup(self):
        original = self.real.read_text(encoding="utf-8")
        first = self.run_cli("settings", "migrate")
        self.assertEqual((first.returncode, first.stdout), (0, "migrated\n"), first.stderr)
        migrated = json.loads(self.real.read_text(encoding="utf-8"))
        self.assertEqual(migrated["presetVersion"], 2)
        self.assertEqual(migrated["appearance"]["whiteTemperature"], 6)
        self.assertTrue(self.link.is_symlink())
        backup = self.base / "stored.json.presets-v1.bak"
        self.assertEqual(backup.read_text(encoding="utf-8"), original)
        second = self.run_cli("settings", "migrate")
        self.assertEqual(second.stdout, "current\n")
        self.assertEqual(backup.read_text(encoding="utf-8"), original)

    def test_any_command_migrates_before_it_changes_a_setting(self):
        self.assertEqual(self.run_cli("bar", "edge", "set", "left").returncode, 0)
        saved = json.loads(self.real.read_text(encoding="utf-8"))
        self.assertEqual(saved["presetVersion"], 2)
        self.assertEqual(saved["shell"]["cornerRadiusPreset"], 5)
        self.assertEqual(saved["shell"]["bar"]["edge"], "left")

    def test_installer_migration_converts_the_existing_file_before_merging_defaults(self):
        existing = self.base / "existing.json"
        existing.write_text(json.dumps(legacy_config()), encoding="utf-8")
        destination = self.base / "fresh.json"
        environment = dict(self.environment, ATOMSK_CONFIG=str(destination))
        result = self.run_cli("_migrate", "--language", "en", "--existing", str(existing), environment=environment)
        self.assertEqual(result.returncode, 0, result.stderr)
        saved = json.loads(destination.read_text(encoding="utf-8"))
        self.assertEqual(saved["presetVersion"], 2)
        self.assertEqual(saved["shell"]["cornerRadiusPreset"], 5)
        self.assertEqual(saved["hyprland"]["borderPreset"], 4)
        self.assertEqual(saved["appearance"]["whiteTemperature"], 6)

    def test_cli_accepts_every_level_and_rejects_the_next_one(self):
        for command in (("theme", "temperature"), ("theme", "surface-opacity"), ("theme", "radius"), ("theme", "blur"), ("gaps",), ("borders",)):
            with self.subTest(command=command):
                self.assertEqual(self.run_cli(*command, "set", "6").returncode, 0)
                self.assertNotEqual(self.run_cli(*command, "set", "7").returncode, 0)


class GeneratorTests(unittest.TestCase):
    def test_light_palette_warmth_matches_the_old_steps(self):
        raw = THEME.fallback_palette("light")
        for old_index, new_index in enumerate(PRESETS["legacy"]["whiteTemperature"]):
            with self.subTest(level=old_index):
                strength = OLD["whiteTemperature"][old_index]
                self.assertEqual(THEME.temperature_strengths()[new_index], strength)
                warmed = THEME.warm_light_palette(raw, new_index)
                for role in ("background", "surface_low"):
                    self.assertEqual(warmed[role], THEME.mix(raw[role], THEME.WARM_WHITE, strength) if strength else raw[role])

    def test_a_config_without_a_version_is_read_with_the_old_scale(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "user.json"
            path.write_text(json.dumps(legacy_config()), encoding="utf-8")
            with mock.patch.dict(os.environ, {"ATOMSK_CONFIG": str(path)}):
                mode, temperature, palette = THEME.appearance_settings()
            self.assertEqual((mode, temperature, palette), ("light", 6, "nord"))
            path.write_text(json.dumps(dict(legacy_config(), presetVersion=2)), encoding="utf-8")
            with mock.patch.dict(os.environ, {"ATOMSK_CONFIG": str(path)}):
                self.assertEqual(THEME.appearance_settings()[1], 3)


class ShellSourceTests(unittest.TestCase):
    def read(self, relative):
        return (ROOT / "config/quickshell" / relative).read_text(encoding="utf-8")

    def test_design_constants_match_the_preset_files(self):
        design = self.read("Design.qml")
        self.assertEqual(int(re.search(r"readonly property int presetVersion: (\d+)", design).group(1)), PRESETS["version"])
        self.assertEqual(int(re.search(r"readonly property int fineLevels: (\d+)", design).group(1)), 7)
        self.assertEqual(int(re.search(r"readonly property int barPresetLevels: (\d+)", design).group(1)), 4)

    def test_fine_settings_are_validated_with_the_seven_level_helper(self):
        shell = self.read("shell.qml")
        for field in ("whiteTemperature", "cornerRadiusPreset", "blurPreset", "gapsPreset", "borderPreset"):
            with self.subTest(field=field):
                self.assertRegex(shell, rf"{field}: Design\.finePreset\(")
        self.assertNotRegex(shell, r"<= 3 \?")
        self.assertIn('["surfaceOpacity", "cornerRadius", "blur", "gaps", "borders", "whiteTemperature", "shadows"].some(', shell)
        self.assertIn("parsed.version !== Design.presetVersion", shell)

    def test_shell_requests_the_migration_once_and_skips_legacy_files(self):
        shell = self.read("shell.qml")
        self.assertIn("parsed.presetVersion !== Design.presetVersion && !shellController.presetMigrationRequested", shell)
        controller = self.read("ShellController.qml")
        self.assertIn('"settings", "migrate"', controller)
        self.assertIn("if (presetMigrationRequested) return", controller)
        self.assertIn("if (parsed.presetVersion !== Design.presetVersion) return", self.read("lockscreen.qml"))
        self.assertIn("Design.finePreset(radius, defaults.cornerRadiusPreset)", self.read("lockscreen.qml"))

    def test_sliders_show_sparse_labels_and_window_options_are_sliders(self):
        pill = self.read("components/DiscreteLevelPill.qml")
        self.assertIn("property bool sparseLabels: options.length > 5", pill)
        panel = self.read("panels/SettingsPanel.qml")
        for identifier in ("windowBorders", "windowGaps"):
            block = panel[panel.index(f"id: {identifier}") - 40:panel.index(f"id: {identifier}")]
            self.assertIn("DiscreteLevelPill", block)
        for identifier in ("temperature", "opacity", "corners", "blur", "windowBorders", "windowGaps"):
            start = panel.index(f"id: {identifier}\n")
            block = panel[start:panel.index("value:", start)]
            options = next(line for line in block.splitlines() if line.strip().startswith("options:"))
            self.assertEqual(options.count("I18n.tr("), 7, identifier)


class ShadowTests(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        base = Path(self.directory.name)
        self.config = base / "user.json"
        self.config.write_text(json.dumps({"presetVersion": PRESETS["version"], "shell": {}, "hyprland": {}}), encoding="utf-8")
        self.cache = base / "cache"
        self.environment = dict(os.environ, ATOMSK_ROOT=str(ROOT), ATOMSK_CONFIG=str(self.config), ATOMSK_CACHE_DIR=str(self.cache))
        self.environment.pop("HYPRLAND_INSTANCE_SIGNATURE", None)

    def run_cli(self, *arguments):
        return subprocess.run([str(CLI), *arguments], env=self.environment, text=True, capture_output=True, check=False)

    def saved(self):
        return json.loads(self.config.read_text(encoding="utf-8"))

    def generated(self):
        return (self.cache / "theme/appearance.lua").read_text(encoding="utf-8")

    def test_levels_grow_and_the_default_is_the_old_shadow(self):
        shadows = PRESETS["shadows"]
        self.assertEqual(len(shadows), 7)
        for key in ("range", "extent"):
            self.assertEqual([entry[key] for entry in shadows], sorted(entry[key] for entry in shadows))
        self.assertEqual(shadows[PRESETS["defaults"]["shadowSpread"]], {"range": 30, "extent": 18})

    def test_every_level_has_an_image_sized_for_its_extent(self):
        from PIL import Image

        for level, entry in enumerate(PRESETS["shadows"]):
            with self.subTest(level=level):
                path = ROOT / f"config/quickshell/data/surface-shadow-{level}.png"
                with Image.open(path) as image:
                    self.assertEqual(image.size, (2 * (entry["extent"] + 12) + 4,) * 2)

    def test_design_defaults_match_the_presets(self):
        design = (ROOT / "config/quickshell/Design.qml").read_text(encoding="utf-8")
        extents = [int(value) for value in re.search(r"property var shadowExtents: \[([^\]]+)\]", design).group(1).split(",")]
        self.assertEqual(extents, [entry["extent"] for entry in PRESETS["shadows"]])
        self.assertEqual(int(re.search(r"property int shadowLevel: (\d+)", design).group(1)), PRESETS["defaults"]["shadowSpread"])

    def test_the_default_user_file_keeps_everything_on(self):
        values = APPEARANCE.values({}, PRESETS)
        self.assertEqual(values["shadow"], {"enabled": True, "range": 30})
        self.assertTrue(APPEARANCE.bar_shadow({}))

    def test_window_toggle_and_spread_reach_the_hyprland_cache(self):
        self.assertEqual(self.run_cli("shadows", "windows", "set", "off").returncode, 0)
        self.assertEqual(self.run_cli("shadows", "spread", "set", "6").returncode, 0)
        self.assertEqual(self.saved()["hyprland"]["windowShadows"], False)
        self.assertEqual(self.saved()["shell"]["shadowPreset"], 6)
        self.assertRegex(self.generated(), r"shadow = \{\s+enabled = false,\s+range = 66,")
        self.assertEqual(self.run_cli("shadows", "windows", "get").stdout, "off\n")
        self.assertEqual(self.run_cli("shadows", "spread", "get").stdout, "6\n")
        self.assertEqual(self.run_cli("shadows", "windows", "set", "on").returncode, 0)
        self.assertRegex(self.generated(), r"shadow = \{\s+enabled = true,")

    def test_bar_toggle_only_touches_the_shell(self):
        self.assertEqual(self.run_cli("shadows", "bar", "set", "off").returncode, 0)
        self.assertEqual(self.saved()["shell"]["barShadow"], False)
        self.assertNotIn("windowShadows", self.saved()["hyprland"])
        self.assertRegex(self.generated(), r"shadow = \{\s+enabled = true,")
        self.assertEqual(self.run_cli("shadows", "bar", "get").stdout, "off\n")

    def test_levels_are_validated(self):
        self.assertNotEqual(self.run_cli("shadows", "spread", "set", "7").returncode, 0)
        self.assertNotEqual(self.run_cli("shadows", "windows", "set", "maybe").returncode, 0)

    def test_settings_reset_restores_the_shadows(self):
        for arguments in (("windows", "set", "off"), ("bar", "set", "off"), ("spread", "set", "0")):
            self.assertEqual(self.run_cli("shadows", *arguments).returncode, 0)
        self.assertEqual(self.run_cli("settings", "reset").returncode, 0)
        saved = self.saved()
        self.assertEqual((saved["hyprland"]["windowShadows"], saved["shell"]["barShadow"], saved["shell"]["shadowPreset"]), (True, True, 3))

    def test_hyprland_module_reads_the_generated_shadow(self):
        module = (ROOT / "config/hypr/modules/appearance.lua").read_text(encoding="utf-8")
        self.assertIn("enabled = appearance.shadow.enabled", module)
        self.assertIn("range = appearance.shadow.range", module)

    def test_settings_and_overlays_follow_the_toggles(self):
        root = ROOT / "config/quickshell"
        self.assertIn("controller.barShadow", (root / "panels/BarShadow.qml").read_text(encoding="utf-8"))
        self.assertIn("overlay.controller.barShadow", (root / "panels/PanelShadow.qml").read_text(encoding="utf-8"))
        panel = (root / "panels/SettingsPanel.qml").read_text(encoding="utf-8")
        for name in ("windowShadows", "barShadow", "shadowSpread"):
            self.assertIn(f"id: {name}\n", panel)
        start = panel.index("id: shadowSpread\n")
        options = next(line for line in panel[start:panel.index("value:", start)].splitlines() if line.strip().startswith("options:"))
        self.assertEqual(options.count("I18n.tr("), 7)


if __name__ == "__main__":
    unittest.main()
