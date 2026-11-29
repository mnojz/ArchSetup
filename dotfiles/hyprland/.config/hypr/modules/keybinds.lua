-- ==============================================================================
-- keybinds.lua: Unified Keyboard & Mouse Shortcuts (Single Source of Truth)
-- ==============================================================================

---- MODULE IMPORTS ----
local hardware    = require("modules.hardware")
local power       = require("modules.power")

---- DEFINITIONS ----
local terminal    = "kitty"
local fileManager = "env GSK_RENDERER=gl nautilus"
local mainMod     = "SUPER"

---- CORE SYSTEM SHORTCUTS ----
hl.bind(mainMod .. " + RETURN", hl.dsp.exec_cmd(terminal))
hl.bind(mainMod .. " + SPACE",  hl.dsp.exec_cmd("ambxst run parcel"))
hl.bind(mainMod .. " + Q",      hl.dsp.window.close())
hl.bind(mainMod .. " + E",      hl.dsp.exec_cmd(fileManager))
hl.bind(mainMod .. " + F",      hl.dsp.window.float({ action = "toggle" }))
hl.bind(mainMod .. " + B",      hl.dsp.exec_cmd("xdg-open https://"))
hl.bind(mainMod .. " + TAB",    hl.dsp.focus({ workspace = "e+1" }))

---- AMBXST SHELL SHORTCUTS ----
hl.bind(mainMod .. " + SHIFT + C", hl.dsp.exec_cmd("ambxst colorpicker"))
hl.bind(mainMod .. " + SHIFT + R", hl.dsp.exec_cmd("ambxst run screenrecord"))
hl.bind(mainMod .. " + SHIFT + S", hl.dsp.exec_cmd("ambxst run screenshot"))
hl.bind(mainMod .. " + SHIFT + A", hl.dsp.exec_cmd("ambxst run lens"))
hl.bind(mainMod .. " + Super_L",   hl.dsp.exec_cmd("ambxst run dashboard"), { release = true })
hl.bind(mainMod .. " + ESCAPE",    hl.dsp.exec_cmd("ambxst run powermenu"))
hl.bind(mainMod .. " + PERIOD",    hl.dsp.exec_cmd("ambxst run emoji"))
hl.bind(mainMod .. " + COMMA",     hl.dsp.exec_cmd("ambxst run wallpapers"))
hl.bind(mainMod .. " + L",         hl.dsp.exec_cmd("ambxst run lockscreen"))
hl.bind(mainMod .. " + V",         hl.dsp.exec_cmd("ambxst run clipboard"))
hl.bind(mainMod .. " + A",         hl.dsp.exec_cmd("ambxst run assistant"))
hl.bind(mainMod .. " + S",         hl.dsp.exec_cmd("ambxst run tools"))
hl.bind(mainMod .. " + I",         hl.dsp.exec_cmd("ambxst run config"))
hl.bind(mainMod .. " + R",         hl.dsp.exec_cmd("hyprctl reload"))
hl.bind(mainMod .. " + P",         hl.dsp.exec_cmd("ambxst run displaymode"), { locked = true })

---- DESKTOP RIPPLE SHORTCUTS ----
local function toggle_ripple(setting, label)
    local current = hl.get_config("plugin.desktop_ripple." .. setting)
    if type(current) ~= "boolean" then
        return
    end

    local enabled = not current
    hl.config({ plugin = { desktop_ripple = { [setting] = enabled } } })
    hl.exec_cmd(string.format(
        "notify-send -a 'Desktop Ripple' -i preferences-desktop-effects -u low -t 1800 " ..
        "-h string:x-canonical-private-synchronous:desktop-ripple 'Desktop Ripple' '%s %s'",
        label, enabled and "enabled" or "disabled"
    ))
end

hl.bind(mainMod .. " + CTRL + M", function()
    toggle_ripple("motion", "Motion ripples")
end, { description = "Toggle motion ripples" })

hl.bind(mainMod .. " + CTRL + C", function()
    toggle_ripple("click", "Click ripples")
end, { description = "Toggle click ripples" })

---- ALT SHORTCUTS ----
hl.bind("ALT + SLASH", hl.dsp.exec_cmd("ambxst run wallpaper-random"))
hl.bind("ALT + SPACE", hl.dsp.exec_cmd("ambxst run launcher"))
hl.bind("ALT + TAB",   hl.dsp.exec_cmd("ambxst run overview"))
hl.bind("ALT + N",     hl.dsp.exec_cmd("ambxst run notes"))
hl.bind("ALT + X",     hl.dsp.exec_cmd(terminal))

---- WINDOW FOCUS (SUPER + Arrow Keys) ----
hl.bind(mainMod .. " + left",  hl.dsp.focus({ direction = "left" }))
hl.bind(mainMod .. " + right", hl.dsp.focus({ direction = "right" }))
hl.bind(mainMod .. " + up",    hl.dsp.focus({ direction = "up" }))
hl.bind(mainMod .. " + down",  hl.dsp.focus({ direction = "down" }))

---- MOVE WINDOWS (SUPER + SHIFT + Arrow Keys) ----
hl.bind(mainMod .. " + SHIFT + left",  hl.dsp.window.move({ direction = "left" }))
hl.bind(mainMod .. " + SHIFT + right", hl.dsp.window.move({ direction = "right" }))
hl.bind(mainMod .. " + SHIFT + up",    hl.dsp.window.move({ direction = "up" }))
hl.bind(mainMod .. " + SHIFT + down",  hl.dsp.window.move({ direction = "down" }))

---- WORKSPACE SWITCHING (SUPER + [0-9]) ----
for i = 1, 10 do
    local key = i % 10
    hl.bind(mainMod .. " + " .. key,         hl.dsp.focus({ workspace = i }))
    hl.bind(mainMod .. " + SHIFT + " .. key, hl.dsp.window.move({ workspace = i }))
end

---- SPECIAL WORKSPACE (SCRATCHPAD) ----
hl.bind(mainMod .. " + Z",         hl.dsp.workspace.toggle_special("magic"))
hl.bind(mainMod .. " + SHIFT + Z", hl.dsp.window.move({ workspace = "special:magic" }))

---- MOUSE WORKSPACE & WINDOW CONTROLS ----
hl.bind(mainMod .. " + mouse_down", hl.dsp.focus({ workspace = "e+1" }))
hl.bind(mainMod .. " + mouse_up",   hl.dsp.focus({ workspace = "e-1" }))
hl.bind(mainMod .. " + mouse:272",  hl.dsp.window.drag(),   { mouse = true })
hl.bind(mainMod .. " + mouse:273",  hl.dsp.window.resize(), { mouse = true })

---- MEDIA & HARDWARE KEYS ----
hl.bind("XF86AudioRaiseVolume", hl.dsp.exec_cmd("wpctl set-volume -l 1 @DEFAULT_AUDIO_SINK@ 5%+"),   { locked = true, repeating = true })
hl.bind("XF86AudioLowerVolume", hl.dsp.exec_cmd("wpctl set-volume @DEFAULT_AUDIO_SINK@ 5%-"),         { locked = true, repeating = true })
hl.bind("XF86AudioMute",        hl.dsp.exec_cmd("wpctl set-mute @DEFAULT_AUDIO_SINK@ toggle"),        { locked = true, repeating = true })
hl.bind("XF86AudioMicMute",     hl.dsp.exec_cmd("wpctl set-mute @DEFAULT_AUDIO_SOURCE@ toggle"),      { locked = true, repeating = true })
hl.bind("XF86MonBrightnessUp",   hl.dsp.exec_cmd("brightnessctl -e4 -n2 set 5%+"),                    { locked = true, repeating = true })
hl.bind("XF86MonBrightnessDown", hl.dsp.exec_cmd("brightnessctl -e4 -n2 set 5%-"),                    { locked = true, repeating = true })

-- Playerctl media controls
hl.bind("XF86AudioPause", hl.dsp.exec_cmd("playerctl play-pause"), { locked = true })
hl.bind("XF86AudioPlay",  hl.dsp.exec_cmd("playerctl play-pause"), { locked = true })
hl.bind("ALT + PERIOD",   hl.dsp.exec_cmd("playerctl next"),       { locked = true })
hl.bind("ALT + COMMA",    hl.dsp.exec_cmd("playerctl previous"),   { locked = true })
hl.bind("XF86AudioNext",  hl.dsp.exec_cmd("playerctl next"),       { locked = true })
hl.bind("XF86AudioPrev",  hl.dsp.exec_cmd("playerctl previous"),   { locked = true })

---- CUSTOM HARDWARE ACTIONS ----
-- Touchpad toggle
hl.bind(mainMod .. " + CTRL + F24", hardware.touchpad_toggle)

-- Camera is toggled by the laptop firmware; report the resulting hardware state.
hl.bind("XF86WebCam", hardware.camera_notify, { locked = true, release = true })

-- Selection drag to spawn terminal
hl.bind(mainMod .. " + ALT + mouse:272", hardware.dragStart)
-- The press binding consumes the click. Keep its release binding from being
-- shadowed so mouse-first release can finish before keyboard cancellation.
hl.bind(mainMod .. " + ALT + mouse:272", hardware.dragEnd, { release = true, transparent = true })

-- Display refresh rate toggle
hl.bind("XF86Tools", power.toggle)

-- Display rotation (centralized from monitors.lua)
hl.bind("CTRL + ALT + UP",    function() hardware.rotate(0) end)
hl.bind("CTRL + ALT + DOWN",  function() hardware.rotate(2) end)
hl.bind("CTRL + ALT + LEFT",  function() hardware.rotate(1) end)
hl.bind("CTRL + ALT + RIGHT", function() hardware.rotate(3) end)
