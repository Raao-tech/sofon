-- Aspecto: casco de nave con brillo de plasma en la ventana activa
local c = require("palette")
local function rgba(hex, a) return "rgba(" .. hex .. (a or "ff") .. ")" end

SOFON_LOOK = {
    general = {
        gaps_in  = 4,
        gaps_out = 10,             -- márgenes contenidos: más espacio útil para código
        border_size = 2,
        col = {
            active_border   = { colors = { rgba(c.plasma, "ee"), rgba(c.nebula, "ee"), rgba(c.pulsar, "cc") }, angle = 45 },
            inactive_border = rgba(c.orbit, "aa"),
            nogroup_border_active = rgba(c.star, "ee"),
        },
        resize_on_border = true,
        extend_border_grab_area = 12,
        hover_icon_on_border = true,
        allow_tearing = false,
        layout = "dwindle",
        snap = { enabled = true, window_gap = 10, monitor_gap = 10 },
    },

    decoration = {
        rounding       = 10,
        rounding_power = 2.5,
        active_opacity   = 1.0,
        inactive_opacity = 0.96,
        fullscreen_opacity = 1.0,
        dim_special = 0.35,        -- oscurece el fondo al abrir la consola flotante

        shadow = {
            enabled = true,
            range = 14,
            render_power = 3,
            color = "rgba(05070fcc)",
            color_inactive = "rgba(05070f88)",
        },
        glow = {                   -- halo de plasma alrededor de la ventana con foco
            enabled = true,
            range = 8,
            render_power = 3,
            color = rgba(c.plasma, "33"),
            color_inactive = "rgba(00000000)",
        },
        blur = {
            enabled = true,
            size    = 6,
            passes  = 2,           -- 2 pasadas: buen equilibrio en la iGPU Intel
            vibrancy = 0.18,
        },
    },

    animations = { enabled = true },
}

hl.config(SOFON_LOOK)

-- Curvas: "salto warp" (rápido, sin rebote molesto para trabajar)
hl.curve("warp",     { type = "bezier", points = { {0.05, 0.9}, {0.1, 1.0} } })
hl.curve("drift",    { type = "bezier", points = { {0.23, 1},   {0.32, 1}  } })
hl.curve("linear",   { type = "bezier", points = { {0, 0},      {1, 1}     } })
hl.curve("thruster", { type = "spring", mass = 1, stiffness = 260, damping = 26 })

hl.animation({ leaf = "global",        enabled = true, speed = 8,   bezier = "default" })
hl.animation({ leaf = "border",        enabled = true, speed = 5,   bezier = "drift" })
hl.animation({ leaf = "borderangle",   enabled = true, speed = 60,  bezier = "linear", style = "once" })
hl.animation({ leaf = "windows",       enabled = true, speed = 4,   spring = "thruster" })
hl.animation({ leaf = "windowsIn",     enabled = true, speed = 3.5, spring = "thruster", style = "popin 88%" })
hl.animation({ leaf = "windowsOut",    enabled = true, speed = 1.6, bezier = "linear",   style = "popin 88%" })
hl.animation({ leaf = "fade",          enabled = true, speed = 3,   bezier = "drift" })
hl.animation({ leaf = "layersIn",      enabled = true, speed = 3,   bezier = "warp",   style = "slide" })
hl.animation({ leaf = "layersOut",     enabled = true, speed = 1.5, bezier = "linear", style = "fade" })
hl.animation({ leaf = "workspaces",    enabled = true, speed = 3.2, bezier = "warp",   style = "slidefade 15%" })
hl.animation({ leaf = "specialWorkspace", enabled = true, speed = 3, bezier = "warp", style = "slidefadevert -30%" })
hl.animation({ leaf = "zoomFactor",    enabled = true, speed = 7,   bezier = "drift" })

hl.config({
    dwindle = {
        preserve_split = true,
        smart_split = false,
        force_split = 2,          -- la nueva ventana va a la derecha/abajo (editor | terminal)
    },
    master = { new_status = "slave", mfact = 0.6 },
    misc = {
        force_default_wallpaper = 0,
        disable_hyprland_logo   = true,
        disable_splash_rendering = true,
        background_color = "rgb(" .. c.void .. ")",
        focus_on_activate = true,      -- "abrir en VSCode" desde la terminal salta a VSCode
        animate_manual_resizes = false,
        middle_click_paste = true,
        enable_anr_dialog = true,
        disable_scale_notification = true,
        font_family = "JetBrainsMono Nerd Font",
    },
    layers = { allow_new_top_layers_over_existing_fullscreen = true },
    cursor = {
        hide_on_key_press = true,      -- el puntero desaparece mientras escribes código
        inactive_timeout = 8,
    },
    render = { direct_scanout = 2 },   -- juegos/vídeo a pantalla completa sin coste extra
})
