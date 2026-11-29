-- ~/.config/hypr/modules/plugins.lua
local source = debug.getinfo(1, "S").source
local config_dir = assert(source:match("^@(/.*)/modules/[^/]+$"))
hl.plugin.load(config_dir .. "/plugins/desktop-ripple.so")