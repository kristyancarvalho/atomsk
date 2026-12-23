import isolation
import json
from pathlib import Path
import re
import shutil
import subprocess
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]
MODULES = ROOT / "config/hypr/modules"
LUA = shutil.which("luajit") or shutil.which("lua")

HARNESS = r"""
local function stub(name)
    return setmetatable({}, {
        __index = function(_, key) return stub(name .. "." .. key) end,
        __call = function(_, ...) return name end,
    })
end

local recorded = { binds = {}, unbound = {}, notifications = {} }
hl = {
    dsp = stub("dsp"),
    bind = function(keys, dispatcher, options)
        table.insert(recorded.binds, { keys = keys, dispatcher = dispatcher, options = options or {} })
    end,
    unbind = function(keys) table.insert(recorded.unbound, keys) end,
    workspace_rule = function() end,
    notification = { create = function(options) table.insert(recorded.notifications, options.text) end },
}

package.loaded["atomsk.programs"] = {
    home = os.getenv("HOME"),
    scripts = "/usr/share/atomsk/scripts",
    cli = "/usr/share/atomsk/scripts/atomsk-shell",
    modifier = "SUPER",
    terminal = "kitty",
    file_manager = "thunar",
    browser = "zen-browser",
}

dofile(arg[1] .. "/workspaces.lua")
dofile(arg[1] .. "/keybindings.lua")

local function quote(value)
    return '"' .. tostring(value):gsub('\\', '\\\\'):gsub('"', '\\"') .. '"'
end
local parts = {}
for _, entry in ipairs(recorded.binds) do
    table.insert(parts, '{"keys":' .. quote(entry.keys) .. ',"description":' .. quote(entry.options.description or "") .. '}')
end
local unbound = {}
for _, keys in ipairs(recorded.unbound) do table.insert(unbound, quote(keys)) end
local notifications = {}
for _, text in ipairs(recorded.notifications) do table.insert(notifications, quote(text)) end
print('{"binds":[' .. table.concat(parts, ",") .. '],"unbound":[' .. table.concat(unbound, ",") .. '],"notifications":[' .. table.concat(notifications, ",") .. ']}')
"""


@unittest.skipUnless(LUA, "luajit or lua is not installed")
class KeybindingTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.home = Path(temporary.name)
        self.harness = self.home / "harness.lua"
        self.harness.write_text(HARNESS, encoding="utf-8")

    def load(self, custom=None):
        config = self.home / "config/atomsk"
        config.mkdir(parents=True, exist_ok=True)
        target = config / "keybindings.lua"
        target.unlink(missing_ok=True)
        if custom is not None:
            target.write_text(custom, encoding="utf-8")
        result = subprocess.run(
            [LUA, str(self.harness), str(MODULES)],
            env={"PATH": "/usr/bin:/bin", "HOME": str(self.home), "XDG_CONFIG_HOME": str(self.home / "config")},
            text=True,
            capture_output=True,
            check=False,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        return json.loads(result.stdout.strip().splitlines()[-1])

    def test_every_default_binding_has_a_description_and_a_unique_key(self):
        binds = self.load()["binds"]
        self.assertGreater(len(binds), 80)
        for entry in binds:
            with self.subTest(keys=entry["keys"]):
                self.assertTrue(entry["description"])
        keys = [entry["keys"] for entry in binds]
        duplicated = {name for name in keys if keys.count(name) > 1 and name not in ("XF86AudioPause", "XF86AudioPlay", "Super_L", "Super_R")}
        self.assertEqual(duplicated, set())

    def test_the_panels_have_shortcuts(self):
        wanted = {
            "SUPER + R": "App Launcher",
            "SUPER + N": "Hub",
            "SUPER + comma": "Settings",
            "SUPER + K": "wallpaper",
            "SUPER + SHIFT + V": "Clipboard",
            "SUPER + SHIFT + N": "Network",
            "SUPER + SHIFT + B": "Bluetooth",
            "SUPER + SHIFT + D": "Do Not Disturb",
            "SUPER + SHIFT + L": "power menu",
            "CTRL + period": "Emoji",
            "SUPER + SHIFT + R": "recording",
            "SUPER + Tab": "window",
        }
        described = {entry["keys"]: entry["description"] for entry in self.load()["binds"]}
        for keys, text in wanted.items():
            with self.subTest(keys=keys):
                self.assertIn(keys, described)
                self.assertIn(text.lower(), described[keys].lower())

    def test_the_user_file_can_add_and_remove_bindings(self):
        loaded = self.load(
            'local keys = ...\n'
            'keys.unbind("SUPER + K")\n'
            'keys.bind(keys.mod .. " + J", "notify-send hello", "Say hello")\n'
        )
        self.assertEqual(loaded["unbound"], ["SUPER + K"])
        self.assertEqual(loaded["notifications"], [])
        self.assertEqual(loaded["binds"][-1], {"keys": "SUPER + J", "description": "Say hello"})

    def test_the_user_file_can_require_the_module(self):
        loaded = self.load('local keys = require("atomsk.keybindings")\nkeys.bind("SUPER + J", "true", "From require")\n')
        self.assertEqual(loaded["binds"][-1]["description"], "From require")

    def test_a_broken_user_file_reports_the_error_and_keeps_the_defaults(self):
        default_count = len(self.load()["binds"])
        for broken in ("this is not lua", 'error("boom")'):
            with self.subTest(broken=broken):
                loaded = self.load(broken)
                self.assertEqual(len(loaded["binds"]), default_count)
                self.assertEqual(len(loaded["notifications"]), 1)
                self.assertIn("Atomsk keybindings", loaded["notifications"][0])

    def test_every_default_binding_is_documented(self):
        docs = (ROOT / "docs/keybindings.md").read_text(encoding="utf-8")
        names = {"left": "Left", "right": "Right", "up": "Up", "down": "Down", "space": "Space", "period": ".", "comma": ",", "equal": "=", "minus": "-"}
        for entry in self.load()["binds"]:
            keys = entry["keys"]
            if keys.startswith("XF86") or keys.startswith("Super_") or "mouse" in keys or re.fullmatch(r".*\+ [0-9]", keys):
                continue
            modifiers = [part.strip().capitalize() for part in keys.split(" + ")[:-1]]
            key = keys.split(" + ")[-1].strip()
            key = names.get(key, key.upper() if len(key) == 1 else key)
            token = "+".join([*modifiers, key])
            with self.subTest(keys=keys):
                self.assertIn(f"`{token}`", docs)

    def test_every_shell_function_a_binding_calls_exists(self):
        source = (MODULES / "keybindings.lua").read_text(encoding="utf-8")
        shell = (ROOT / "config/quickshell/shell.qml").read_text(encoding="utf-8")
        for name in re.findall(r'quickshell_ipc \.\. "([A-Za-z]+)"', source):
            with self.subTest(function=name):
                self.assertIn(f"function {name}(", shell)


CLI = ROOT / "scripts/atomsk-shell"
FAKE_BINDS = [
    {"modmask": 64, "key": "R", "description": "Open the App Launcher", "dispatcher": "HL.Dispatcher(exec_cmd)", "arg": "9"},
    {"modmask": 65, "key": "V", "description": "", "dispatcher": "HL.Dispatcher(window.float)", "arg": "toggle"},
    {"modmask": 68, "key": "Return", "description": "Open the terminal", "dispatcher": "HL.Dispatcher(exec_cmd)", "arg": "3", "locked": True},
    {"modmask": 0, "key": "XF86AudioMute", "description": "Mute the volume", "dispatcher": "HL.Dispatcher(exec_cmd)", "arg": "4"},
]


class KeybindingCommandTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.base = Path(temporary.name)
        (self.base / "bin").mkdir()
        fake = self.base / "bin/hyprctl"
        fake.write_text("#!/bin/sh\ncat <<'JSON'\n" + json.dumps(FAKE_BINDS) + "\nJSON\n", encoding="utf-8")
        fake.chmod(0o755)
        self.environment = {"PATH": f"{self.base / 'bin'}:/usr/bin:/bin", "HOME": str(self.base), "ATOMSK_ROOT": str(ROOT)}

    def run_cli(self, *arguments):
        return subprocess.run([str(CLI), "keybindings", *arguments], env=self.environment, text=True, capture_output=True, check=False)

    def test_lists_the_described_shortcuts_first_with_readable_modifiers(self):
        result = self.run_cli()
        self.assertEqual(result.returncode, 0, result.stderr)
        lines = [line.split("  ", 1) for line in result.stdout.splitlines()]
        keys = [line[0].strip() for line in lines]
        self.assertEqual(keys, ["XF86AudioMute", "Super+R", "Super+Ctrl+Return", "Super+Shift+V"])
        self.assertIn("Open the App Launcher", lines[1][1])
        self.assertIn("window.float toggle", lines[-1][1])

    def test_filters_by_keys_or_description(self):
        self.assertEqual([line.split()[0] for line in self.run_cli("terminal").stdout.splitlines()], ["Super+Ctrl+Return"])
        self.assertEqual([line.split()[0] for line in self.run_cli("shift+v").stdout.splitlines()], ["Super+Shift+V"])
        self.assertEqual(self.run_cli("nothing like this").stdout, "")

    def test_json_output_is_structured(self):
        result = self.run_cli("--json", "mute")
        self.assertEqual(result.returncode, 0, result.stderr)
        entries = json.loads(result.stdout)
        self.assertEqual([entry["keys"] for entry in entries], ["XF86AudioMute"])
        self.assertEqual(entries[0]["description"], "Mute the volume")
        self.assertEqual(entries[0]["dispatcher"], "exec_cmd")


if __name__ == "__main__":
    unittest.main()
