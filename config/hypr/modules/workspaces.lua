local mod = require("atomsk.programs").modifier

hl.workspace_rule({ workspace = "special:magic", layout = "scrolling" })

for workspace = 1, 10 do
    local key = workspace % 10
    hl.bind(mod .. " + " .. key, hl.dsp.focus({ workspace = workspace }), { description = "Go to workspace " .. workspace })
    hl.bind(mod .. " + SHIFT + " .. key, hl.dsp.window.move({ workspace = workspace }), { description = "Move the window to workspace " .. workspace })
end

hl.bind(mod .. " + S", hl.dsp.workspace.toggle_special("magic"), { description = "Show or hide the magic workspace" })
hl.bind(mod .. " + SHIFT + U", hl.dsp.window.move({ workspace = "special:magic" }), { description = "Move the window to the magic workspace" })
hl.bind(mod .. " + mouse_down", hl.dsp.focus({ workspace = "e+1" }), { description = "Go to the next workspace" })
hl.bind(mod .. " + mouse_up", hl.dsp.focus({ workspace = "e-1" }), { description = "Go to the previous workspace" })
