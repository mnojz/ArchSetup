-- KDE Connect already draws the pointer on a transparent background. Cover the
-- monitor with a floating overlay without hiding or rearranging the slide deck.
hl.window_rule({
    name              = "kdeconnect-presentation-pointer",
    match             = { class = "^(org[.]kde[.]kdeconnect[.]daemon|kdeconnectd)$" },
    float             = true,
    pin               = true,
    fullscreen_state  = "0 2",
    suppress_event    = "fullscreen maximize activate activatefocus",
    size              = "monitor_w monitor_h",
    move              = "0 0",
    no_initial_focus  = true,
    no_focus          = true,
    no_follow_mouse   = true,
    no_blur           = true,
    no_shadow         = true,
    no_dim            = true,
    dim_around        = false,
    decorate          = false,
    border_size       = 0,
    rounding          = 0,
    no_anim           = true,
    no_wobble         = true,
})
