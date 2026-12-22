local home = assert(os.getenv("HOME"), "HOME is required")
local cache_home = os.getenv("XDG_CACHE_HOME") or home .. "/.cache"
local cache = os.getenv("ATOMSK_CACHE_DIR") or cache_home .. "/atomsk"
local loader = loadfile(cache .. "/theme/animations.lua")
if loader and pcall(loader) then
    return
end

hl.curve("atomsk", {
    type = "bezier",
    points = { { 0.2, 0.8 }, { 0.2, 1.0 } },
})

hl.curve("atomskWindow", {
    type = "spring",
    mass = 1,
    stiffness = 260,
    dampening = 23,
})

hl.curve("atomskWindowOut", {
    type = "bezier",
    points = { { 0.32, 0.0 }, { 0.67, 0.0 } },
})

hl.animation({ leaf = "windows", enabled = true, speed = 2.4, bezier = "atomsk" })
hl.animation({ leaf = "windowsIn", enabled = true, speed = 1.3, spring = "atomskWindow", style = "popin 93%" })
hl.animation({ leaf = "windowsOut", enabled = true, speed = 1.3, bezier = "atomskWindowOut", style = "popin 90%" })
hl.animation({ leaf = "windowsMove", enabled = true, speed = 2.2, bezier = "atomsk" })
hl.animation({ leaf = "fade", enabled = true, speed = 1.4, bezier = "atomsk" })
hl.animation({ leaf = "fadeIn", enabled = true, speed = 1.2, bezier = "atomsk" })
hl.animation({ leaf = "fadeOut", enabled = true, speed = 1.3, bezier = "atomskWindowOut" })
hl.animation({ leaf = "layers", enabled = true, speed = 1.8, bezier = "atomsk" })
hl.animation({ leaf = "layersIn", enabled = true, speed = 1.4, bezier = "atomsk", style = "fade" })
hl.animation({ leaf = "layersOut", enabled = true, speed = 1.1, bezier = "atomsk", style = "fade" })
hl.animation({ leaf = "workspaces", enabled = true, speed = 2.2, bezier = "atomsk", style = "slide" })
hl.animation({ leaf = "workspacesIn", enabled = true, speed = 1.8, bezier = "atomsk", style = "slide" })
hl.animation({ leaf = "workspacesOut", enabled = true, speed = 1.8, bezier = "atomsk", style = "slide" })
