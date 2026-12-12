-- ════════════════ SECTORES DE LA FLOTA (workspaces) ════════════════
--  1 NEXO          terminal / compilación (make, gcc, gdb)
--  2 FORJA         VSCode
--  3 OBSERVATORIO  Jupyter / análisis de datos
--  4 ARCHIVO       PostgreSQL (psql, pgcli, DBeaver)
--  5 RELÉ          navegador, Moodle, documentación
--  6 SILICIO       VHDL / FPGA (Quartus, ModelSim)
--  7 ASTILLERO     Docker, máquinas virtuales
--  8 BITÁCORA      notas (Joplin), ofimática
--  9 CANTINA       música y chat
-- 10 HOLO          juegos (Lutris, Steam, Minecraft)
--  especiales: consola (SUPER+S) · telemetría (SUPER+SHIFT+T)

SOFON_SECTORS = {
    "NEXO", "FORJA", "OBSERVATORIO", "ARCHIVO", "RELÉ",
    "SILICIO", "ASTILLERO", "BITÁCORA", "CANTINA", "HOLO",
}

for i, name in ipairs(SOFON_SECTORS) do
    hl.workspace_rule({ workspace = tostring(i), default_name = name, persistent = i <= 5 })
end

-- Sector 1: compilar a pantalla completa sin huecos cuando hay una sola terminal
hl.workspace_rule({ workspace = "w[tv1]", gaps_out = 0, gaps_in = 0 })
hl.workspace_rule({ workspace = "f[1]",   gaps_out = 0, gaps_in = 0 })
hl.window_rule({ name = "solo-sin-borde", match = { float = false, workspace = "w[tv1]" }, border_size = 0, rounding = 0 })
hl.window_rule({ name = "fs-sin-borde",   match = { float = false, workspace = "f[1]" },   border_size = 0, rounding = 0 })

-- Consolas flotantes (se crean solas al abrir el sector especial)
hl.workspace_rule({ workspace = "special:consola",    on_created_empty = "kitty --class sofon-console -o env=SOFON_QUIET=1", gaps_out = 50 })
hl.workspace_rule({ workspace = "special:telemetria", on_created_empty = "kitty --class sofon-telemetry -e btop", gaps_out = 50 })

-- ════════════════ ASIGNACIÓN DE NAVES A SECTORES ════════════════
local function send(name, class, ws)
    hl.window_rule({ name = name, match = { class = class }, workspace = ws })
end

send("forja-vscode",   "^(com\\.microsoft\\.VSCode|[Cc]ode|code-url-handler)$", 2)
send("archivo-db",     "^(DBeaver|dbeaver|pgadmin4|.*[Pp]gadmin.*)$", 4)
send("silicio-fpga",   "^(?i)(quartus.*|vsim|modelsim.*|ghdl.*|gtkwave)$", 6)
send("astillero",      "^(Docker Desktop|org\\.gnome\\.Boxes|virt-manager|\\.virt-manager-wrapped)$", 7)
send("bitacora",       "^(@joplin/app-desktop|Joplin|joplin|libreoffice.*|soffice)$", 8)
send("cantina",        "^(spotify|Spotify|discord|vesktop|org\\.telegram\\.desktop)$", 9)
send("holo",           "^(net\\.lutris\\.Lutris|lutris|steam|Minecraft.*|com\\.mojang.*)$", 10)

-- ════════════════ VENTANAS FLOTANTES ════════════════
local function floating(name, match, w, h)
    hl.window_rule({ name = name, match = match, float = true, center = true, size = w and (w .. " " .. h) or nil })
end

floating("pavucontrol",  { class = "^(org\\.pulseaudio\\.pavucontrol|pavucontrol)$" }, 900, 600)
floating("red",          { class = "^(nm-connection-editor|blueman-manager|\\.blueman-manager-wrapped)$" }, 800, 560)
floating("calculadora",  { class = "^(org\\.gnome\\.Calculator|qalculate-gtk)$" })
floating("polkit",       { class = "^(hyprpolkitagent|org\\.hyprland\\.hyprpolkitagent)$" })
floating("dialogos",     { title = "^(Abrir|Guardar|Open|Save|Select|Seleccionar).*" })
floating("satty",        { class = "^(com\\.gabm\\.satty)$" }, 1100, 700)
floating("sofon-float",  { class = "^(sofon-float)$" }, 1000, 620)
floating("consola",      { class = "^(sofon-console)$" }, 1150, 650)
floating("telemetria",   { class = "^(sofon-telemetry)$" }, 1150, 700)
floating("nautilus-dlg", { class = "^(org\\.gnome\\.Nautilus)$", title = "^(Propiedades|Properties).*" })

-- Imagen-en-imagen (vídeos de clase mientras programas): fija y en una esquina
hl.window_rule({
    name  = "pip",
    match = { title = "^(Picture-in-Picture|Imagen en imagen)$" },
    float = true, pin = true, size = "560 315", move = "monitor_w-580 monitor_h-340",
})

-- Terminales ligeramente translúcidas sobre la nebulosa; el editor siempre opaco
hl.window_rule({ name = "kitty-glass", match = { class = "^(kitty|sofon-.*)$" }, opacity = "0.93 0.88" })

-- No suspender la pantalla mientras hay algo a pantalla completa (vídeo, presentación)
hl.window_rule({ name = "idle-fs", match = { class = ".*" }, idle_inhibit = "fullscreen" })

-- Reglas heredadas de la config original
hl.window_rule({ name = "suppress-maximize-events", match = { class = ".*" }, suppress_event = "maximize" })
hl.window_rule({
    name  = "fix-xwayland-drags",
    match = { class = "^$", title = "^$", xwayland = true, float = true, fullscreen = false, pin = false },
    no_focus = true,
})

-- Capas: desenfoque detrás de la barra, el lanzador y las notificaciones
for _, ns in ipairs({ "waybar", "rofi", "notifications", "logout_dialog" }) do
    hl.layer_rule({ name = "blur-" .. ns, match = { namespace = ns }, blur = true, ignore_alpha = 0.2 })
end
