local home = assert(os.getenv("HOME"), "HOME is required")
local local_root = home .. "/.local/share/atomsk"
local root = os.getenv("ATOMSK_ROOT")
if not root then
    local marker = io.open(local_root .. "/config/user.json", "r")
    if marker then
        marker:close()
        root = local_root
    else
        root = "/usr/share/atomsk"
    end
end

local programs = {
    home = home,
    root = root,
    scripts = root .. "/scripts",
    cli = root .. "/scripts/atomsk-shell",
    quickshell = os.getenv("QS_CONFIG_NAME") or "default",
    modifier = "SUPER",
    terminal = os.getenv("TERMINAL") or "kitty",
    file_manager = "thunar",
    browser = "zen-browser",
}

package.loaded["atomsk.programs"] = programs
return programs
