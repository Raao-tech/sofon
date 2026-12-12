-- Entrada: repetición de teclas rápida para navegar código
hl.config({
    input = {
        kb_layout  = "latam",
        numlock_by_default = true,
        repeat_rate  = 40,
        repeat_delay = 280,
        follow_mouse = 1,
        sensitivity  = 0.0,
        touchpad = {
            natural_scroll = false,
            disable_while_typing = true,
            tap_to_click = true,
            scroll_factor = 0.6,
        },
    },
})

-- 3 dedos: cambiar de sector · 4 dedos arriba: consola flotante
hl.gesture({ fingers = 3, direction = "horizontal", action = "workspace" })
hl.gesture({ fingers = 4, direction = "up", action = "special", workspace_name = "consola" })
