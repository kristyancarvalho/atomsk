local paths = require("atomsk.programs")
local mod = paths.modifier
local scripts = paths.scripts
local exec = hl.dsp.exec_cmd

local function shell_quote(value)
    return "'" .. value:gsub("'", "'\\''") .. "'"
end

local cli = shell_quote(paths.cli)

local function script(relative)
    return shell_quote(scripts .. "/" .. relative)
end

local quickshell_ipc = script("system/shell-ipc") .. " shell "

local function with_description(description, options)
    local merged = {}
    for key, value in pairs(options or {}) do
        merged[key] = value
    end
    merged.description = description
    return merged
end

local function bind(keys, command, description, options)
    hl.bind(keys, exec(command), with_description(description, options))
end

local function dispatch(keys, dispatcher, description, options)
    hl.bind(keys, dispatcher, with_description(description, options))
end

bind(mod .. " + Return", paths.terminal, "Open the terminal")
bind(mod .. " + E", paths.file_manager, "Open the file manager")
bind(mod .. " + B", paths.browser, "Open the browser")
bind(mod .. " + R", quickshell_ipc .. "toggleLauncher", "Open the App Launcher")
bind(mod .. " + N", quickshell_ipc .. "toggleHub", "Open or close the Hub")
bind(mod .. " + comma", quickshell_ipc .. "openSettings", "Open Settings")
bind(mod .. " + F", quickshell_ipc .. "toggleBar", "Show or hide the bar")
bind(mod .. " + K", quickshell_ipc .. "toggleWallpaperPicker", "Choose a wallpaper")
bind(mod .. " + SHIFT + V", quickshell_ipc .. "toggleClipboard", "Open the Clipboard")
bind(mod .. " + SHIFT + N", quickshell_ipc .. "toggleNetwork", "Open the Network panel")
bind(mod .. " + SHIFT + B", quickshell_ipc .. "toggleBluetooth", "Open the Bluetooth panel")
bind(mod .. " + SHIFT + D", quickshell_ipc .. "toggleDoNotDisturb", "Toggle Do Not Disturb")
bind(mod .. " + SHIFT + I", quickshell_ipc .. "togglePowerSaver", "Toggle the power saver mode")
bind(mod .. " + SHIFT + E", cli .. " reload", "Reload the shell")
bind(mod .. " + SHIFT + space", cli .. " layout toggle", "Switch between the scrolling and dwindle layouts")
bind(mod .. " + SHIFT + L", quickshell_ipc .. "togglePowerMenu", "Open the power menu")
bind(mod .. " + M", script("system/logout"), "Log out")
bind(mod .. " + L", cli .. " lock", "Lock the screen")
bind("CTRL + period", quickshell_ipc .. "toggleEmojiPicker", "Open the Emoji Picker")

dispatch(mod .. " + W", hl.dsp.window.close(), "Close the focused window")
dispatch(mod .. " + V", hl.dsp.window.float({ action = "toggle" }), "Toggle floating for the focused window")
dispatch(mod .. " + P", hl.dsp.window.pseudo({ action = "toggle" }), "Toggle pseudotiling for the focused window")
dispatch(mod .. " + left", hl.dsp.focus({ direction = "left" }), "Focus the window on the left")
dispatch(mod .. " + right", hl.dsp.focus({ direction = "right" }), "Focus the window on the right")
dispatch(mod .. " + up", hl.dsp.focus({ direction = "up" }), "Focus the window above")
dispatch(mod .. " + down", hl.dsp.focus({ direction = "down" }), "Focus the window below")
bind(mod .. " + CTRL + left", script("system/move-or-scroll") .. " l", "Move the window left")
bind(mod .. " + CTRL + right", script("system/move-or-scroll") .. " r", "Move the window right")
dispatch(mod .. " + CTRL + up", hl.dsp.window.move({ direction = "up" }), "Move the window up")
dispatch(mod .. " + CTRL + down", hl.dsp.window.move({ direction = "down" }), "Move the window down")

dispatch(mod .. " + ALT + right", hl.dsp.window.resize({ x = 30, y = 0, relative = true }), "Grow the window to the right", { repeating = true })
dispatch(mod .. " + ALT + left", hl.dsp.window.resize({ x = -30, y = 0, relative = true }), "Shrink the window from the right", { repeating = true })
dispatch(mod .. " + ALT + up", hl.dsp.window.resize({ x = 0, y = -30, relative = true }), "Shrink the window from the bottom", { repeating = true })
dispatch(mod .. " + ALT + down", hl.dsp.window.resize({ x = 0, y = 30, relative = true }), "Grow the window downward", { repeating = true })
dispatch(mod .. " + equal", hl.dsp.layout("colresize +conf"), "Widen the column in the scrolling layout")
dispatch(mod .. " + minus", hl.dsp.layout("colresize -conf"), "Narrow the column in the scrolling layout")
dispatch(mod .. " + mouse:272", hl.dsp.window.drag(), "Drag the window with the mouse", { mouse = true })
dispatch(mod .. " + mouse:273", hl.dsp.window.resize(), "Resize the window with the mouse", { mouse = true })

bind(mod .. " + Tab", quickshell_ipc .. "switcherForward", "Switch to the next window")
bind(mod .. " + SHIFT + Tab", quickshell_ipc .. "switcherBackward", "Switch to the previous window")
bind("Super_L", quickshell_ipc .. "switcherCommit", "Confirm the window switcher", { release = true })
bind("Super_R", quickshell_ipc .. "switcherCommit", "Confirm the window switcher", { release = true })

bind(mod .. " + SHIFT + up", script("system/action") .. " volume-up", "Raise the volume")
bind(mod .. " + SHIFT + down", script("system/action") .. " volume-down", "Lower the volume")
bind(mod .. " + SHIFT + M", script("system/action") .. " volume-mute", "Mute the volume")
bind(mod .. " + ALT + M", script("system/action") .. " mic-mute", "Mute the microphone")
bind("XF86AudioRaiseVolume", script("system/action") .. " volume-up", "Raise the volume", { locked = true, repeating = true })
bind("XF86AudioLowerVolume", script("system/action") .. " volume-down", "Lower the volume", { locked = true, repeating = true })
bind("XF86AudioMute", script("system/action") .. " volume-mute", "Mute the volume", { locked = true, repeating = true })
bind("XF86AudioMicMute", script("system/action") .. " mic-mute", "Mute the microphone", { locked = true, repeating = true })
bind("XF86MonBrightnessUp", script("system/action") .. " brightness-up", "Raise the brightness", { locked = true, repeating = true })
bind("XF86MonBrightnessDown", script("system/action") .. " brightness-down", "Lower the brightness", { locked = true, repeating = true })
bind("XF86AudioNext", "playerctl next", "Next track", { locked = true })
bind("XF86AudioPause", "playerctl play-pause", "Play or pause", { locked = true })
bind("XF86AudioPlay", "playerctl play-pause", "Play or pause", { locked = true })
bind("XF86AudioPrev", "playerctl previous", "Previous track", { locked = true })

bind(mod .. " + ALT + K", cli .. " wallpaper random", "Pick a random wallpaper")
bind(mod .. " + SHIFT + S", cli .. " screenshot region", "Capture a region and edit it in Satty")
bind(mod .. " + SHIFT + F", cli .. " screenshot monitor", "Capture the focused monitor and edit it in Satty")
bind(mod .. " + CTRL + P", cli .. " color", "Pick a color from the screen")
bind(mod .. " + SHIFT + R", quickshell_ipc .. "toggleRecording", "Select or stop a screen recording")
bind(mod .. " + CTRL + S", cli .. " night-mode toggle", "Toggle night mode")
bind(mod .. " + CTRL + C", "chromium --app=https://chat.openai.com", "Open ChatGPT as an app")
bind(mod .. " + CTRL + G", "chromium --app=https://github.com", "Open GitHub as an app")
bind(mod .. " + CTRL + Y", "chromium --app=https://youtube.com", "Open YouTube as an app")
bind(mod .. " + CTRL + X", "chromium --app=https://x.com", "Open X as an app")
bind(mod .. " + CTRL + R", "chromium --app=https://reddit.com", "Open Reddit as an app")

local api = {
    mod = mod,
    cli = cli,
    scripts = scripts,
    exec = exec,
    bind = bind,
    dispatch = dispatch,
    unbind = hl.unbind,
    script = script,
    shell = function(name)
        return quickshell_ipc .. name
    end,
}
package.loaded["atomsk.keybindings"] = api

local config_home = os.getenv("XDG_CONFIG_HOME")
if not config_home or config_home == "" then
    config_home = paths.home .. "/.config"
end
local custom_path = config_home .. "/atomsk/keybindings.lua"
local custom_file = io.open(custom_path, "r")
if custom_file then
    custom_file:close()
    local chunk, failure = loadfile(custom_path)
    if chunk then
        local ok, run_failure = pcall(chunk, api)
        if not ok then
            failure = run_failure
        else
            failure = nil
        end
    end
    if failure then
        hl.notification.create({ text = "Atomsk keybindings: " .. tostring(failure), timeout = 10000 })
    end
end

return api
