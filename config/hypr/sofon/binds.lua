-- ════════════════ CONTROLES DE PUENTE (atajos) ════════════════
-- Chuleta en pantalla: SUPER + A  (se genera leyendo las descripciones de este archivo)
local S = os.getenv("HOME") .. "/.config/hypr/scripts/"
local M = "SUPER"
local function bind(keys, dsp, desc, opts)
    opts = opts or {}
    opts.description = desc
    hl.bind(keys, dsp, opts)
end
local exec = hl.dsp.exec_cmd

-- ── Lanzamiento ─────────────────────────────────────────────────
bind(M .. " + Return",  exec("kitty"),                      "Terminal")
bind(M .. " + Q",       exec("kitty"),                      "Terminal")
bind(M .. " + R",       exec(S .. "sofon-launcher"),        "Lanzador de aplicaciones")
bind(M .. " + space",   exec(S .. "sofon-launcher"),        "Lanzador de aplicaciones")
bind(M .. " + D",       exec(S .. "sofon-mando"),           "Centro de mando de desarrollo")
bind(M .. " + P",       exec(S .. "sofon-projects"),        "Abrir proyecto en VSCode")
bind(M .. " + SHIFT + P", exec(S .. "sofon-projects term"), "Abrir proyecto en terminal")
bind(M .. " + E",       exec("nautilus --new-window"),      "Archivos")
bind(M .. " + B",       exec("firefox"),                    "Navegador")
bind(M .. " + ALT + J", exec(S .. "sofon-jupyter"),         "Jupyter Lab (sector 3)")
bind(M .. " + ALT + D", exec(S .. "sofon-pg"),              "Consola PostgreSQL (sector 4)")

-- ── Ventanas ────────────────────────────────────────────────────
bind(M .. " + C",        hl.dsp.window.close(),                    "Cerrar ventana")
bind(M .. " + SHIFT + C", hl.dsp.window.kill(),                    "Forzar cierre")
bind(M .. " + V",        hl.dsp.window.float({ action = "toggle" }), "Alternar flotante")
bind(M .. " + F",        hl.dsp.window.fullscreen_state({ internal = 2, client = 2, action = "toggle" }), "Pantalla completa")
bind(M .. " + SHIFT + F", hl.dsp.window.fullscreen_state({ internal = 1, client = 0, action = "toggle" }), "Maximizar (con barra)")
bind(M .. " + T",        hl.dsp.layout("togglesplit"),             "Girar división (horiz/vert)")
bind(M .. " + Y",        hl.dsp.window.pin(),                      "Fijar ventana flotante en todos los sectores")
bind(M .. " + G",        hl.dsp.group.toggle(),                    "Agrupar en pestañas")
bind(M .. " + ALT + Tab", hl.dsp.group.next(),                     "Siguiente pestaña del grupo")
bind(M .. " + Tab",      hl.dsp.focus({ workspace = "previous" }), "Sector anterior")
bind(M .. " + U",        hl.dsp.focus({ urgent_or_last = true }),  "Ir a la ventana urgente/última")

local dirs = { left = "l", right = "r", up = "u", down = "d", H = "l", L = "r", K = "u", J = "d" }
local nudge = { l = { -60, 0 }, r = { 60, 0 }, u = { 0, -60 }, d = { 0, 60 } }
for key, d in pairs(dirs) do
    if key ~= "L" then  -- SUPER+L = tecla F10 del portátil (bloquear y suspender)
        bind(M .. " + " .. key,         hl.dsp.focus({ direction = d }),       "Foco " .. d)
    end
    bind(M .. " + SHIFT + " .. key,     hl.dsp.window.swap({ direction = d }), "Intercambiar " .. d)
    bind(M .. " + CTRL + " .. key,      hl.dsp.window.resize({ x = nudge[d][1], y = nudge[d][2], relative = true }),
        "Redimensionar " .. d, { repeating = true })
end

bind(M .. " + mouse:272", hl.dsp.window.drag(),   "Mover con ratón",          { mouse = true })
bind(M .. " + mouse:273", hl.dsp.window.resize(), "Redimensionar con ratón",  { mouse = true })

-- ── Sectores ────────────────────────────────────────────────────
for i = 1, 10 do
    local key = i % 10
    bind(M .. " + " .. key,         hl.dsp.focus({ workspace = i }),       "Ir a sector " .. i)
    bind(M .. " + SHIFT + " .. key, hl.dsp.window.move({ workspace = i }), "Enviar ventana a sector " .. i)
end
bind(M .. " + mouse_down", hl.dsp.focus({ workspace = "e+1" }), "Sector siguiente")
bind(M .. " + mouse_up",   hl.dsp.focus({ workspace = "e-1" }), "Sector anterior")
bind(M .. " + ALT + right", hl.dsp.focus({ workspace = "r+1" }), "Sector siguiente")
bind(M .. " + ALT + left",  hl.dsp.focus({ workspace = "r-1" }), "Sector anterior")

bind(M .. " + S",          hl.dsp.workspace.toggle_special("consola"),            "Consola flotante")
bind(M .. " + SHIFT + S",  hl.dsp.window.move({ workspace = "special:consola" }), "Enviar ventana a la consola")
bind(M .. " + SHIFT + T",  hl.dsp.workspace.toggle_special("telemetria"),         "Telemetría (btop)")

-- ── Utilidades ──────────────────────────────────────────────────
bind(M .. " + SHIFT + X",   exec(S .. "sofon-shot region"), "Captura de región → portapapeles")
bind(M .. " + ALT + X",     exec(S .. "sofon-shot screen"), "Captura de pantalla completa")
bind(M .. " + CTRL + X",    exec(S .. "sofon-shot edit"),   "Captura y anotar (satty)")
bind("Print",               exec(S .. "sofon-shot region"), "Captura de región (tecla Impr)")
bind(M .. " + SHIFT + V",   exec(S .. "sofon-clip"),        "Historial del portapapeles")
bind(M .. " + I",           exec("hyprpicker -a -f hex"),   "Cuentagotas de color → portapapeles")
bind(M .. " + O",           exec(S .. "sofon-focus go"),    "Órbita de enfoque: iniciar / abortar")
bind(M .. " + SHIFT + O",   exec(S .. "sofon-focus cycle"), "Órbita de enfoque: cambiar duración (50/25/5/otro)")
bind(M .. " + ALT + O",     exec(S .. "sofon-focus menu"),  "Órbita de enfoque: menú de duraciones")
bind(M .. " + CTRL + O",    exec("firefox --new-tab https://calendar.google.com/calendar/u/0/r"), "Abrir Google Calendar")
bind(M .. " + N",           exec("makoctl dismiss -a"),     "Descartar notificaciones")
bind(M .. " + SHIFT + N",   exec(S .. "sofon-dnd"),         "No molestar")
bind(M .. " + plus",       exec(S .. "sofon-scale up"),    "Ampliar pantalla (escala +)")
bind(M .. " + minus",      exec(S .. "sofon-scale down"),  "Reducir pantalla (escala −)")
bind(M .. " + CTRL + minus", exec(S .. "sofon-scale reset"), "Escala por defecto (150%)")
bind(M .. " + W",           exec(S .. "sofon-wall next"),   "Siguiente fondo planetario")
bind(M .. " + A",           exec(S .. "sofon-keys"),        "Esta chuleta de atajos")
bind(M .. " + ALT + S",     exec(S .. "sofon-sound toggle"), "Efectos de sonido: encender / apagar")
bind(M .. " + ALT + N",     exec(S .. "sofon-night"),       "Luz nocturna")
bind(M .. " + CTRL + R",    exec(S .. "sofon-reload"),      "Recargar Hyprland + barra")
bind(M .. " + Escape",      exec(S .. "sofon-sound play bloqueo; hyprlock"),               "Bloquear la nave")
bind(M .. " + SHIFT + Escape", exec(S .. "sofon-power"),    "Menú de energía")
local suspend = exec("loginctl lock-session && sleep 1 && systemctl suspend")
bind("F10",       suspend, "Bloquear y suspender (Fn+F10)")
bind(M .. " + L", suspend, "Bloquear y suspender (F10)")
bind(M .. " + M",           exec(S .. "sofon-power"),       "Menú de energía")

-- Modo ahorro (batería): sin animaciones, desenfoque ni brillo
local saving = false
bind(M .. " + ALT + B", function()
    saving = not saving
    if saving then
        hl.config({
            animations = { enabled = false },
            decoration = { blur = { enabled = false }, shadow = { enabled = false }, glow = { enabled = false }, inactive_opacity = 1.0 },
            general = { gaps_in = 0, gaps_out = 0 },
        })
    else
        hl.config(SOFON_LOOK)
    end
    hl.dispatch(exec("notify-send -a SOFON -i battery 'Modo ahorro " .. (saving and "ACTIVADO" or "desactivado") .. "' '" ..
        (saving and "Reactor al mínimo: sin animaciones ni efectos" or "Sistemas visuales restaurados") .. "'"))
end, "Modo ahorro de energía")

-- ── Teclas multimedia (con aviso visual en pantalla) ───────────
local L = { locked = true, repeating = true }
bind("XF86AudioRaiseVolume",  exec(S .. "sofon-osd vol-up"),     "Volumen +", L)
bind("XF86AudioLowerVolume",  exec(S .. "sofon-osd vol-down"),   "Volumen −", L)
bind("XF86AudioMute",         exec(S .. "sofon-osd mute"),       "Silenciar", { locked = true })
bind("XF86AudioMicMute",      exec(S .. "sofon-osd mic"),        "Silenciar micro", { locked = true })
bind("XF86MonBrightnessUp",   exec(S .. "sofon-osd bright-up"),  "Brillo +", L)
bind("XF86MonBrightnessDown", exec(S .. "sofon-osd bright-down"), "Brillo −", L)
bind("XF86AudioNext",  exec("playerctl next"),       "Siguiente pista", { locked = true })
bind("XF86AudioPause", exec("playerctl play-pause"), "Pausa",           { locked = true })
bind("XF86AudioPlay",  exec("playerctl play-pause"), "Reproducir",      { locked = true })
bind("XF86AudioPrev",  exec("playerctl previous"),   "Pista anterior",  { locked = true })
