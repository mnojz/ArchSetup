local M = {}
local source = debug.getinfo(1, "S").source
local config_dir = assert(source:match("^@(/.*)/modules/[^/]+$"))
local ripple_path = config_dir .. "/plugins/desktop-ripple.so"

function M.load()
    for _, plugin in ipairs(hl.get_loaded_plugins()) do
        if plugin.name == "Desktop Ripple" then
            return
        end
    end

    local file = io.open(ripple_path, "rb")
    if not file then
        return
    end
    file:close()

    -- Run after compositor startup. Reapply ui.lua once the settings exist.
    local quoted_path = "'" .. ripple_path:gsub("'", "'\\''") .. "'"
    hl.exec_cmd("hyprctl plugin load " .. quoted_path .. " && hyprctl reload config-only")
end

return M
