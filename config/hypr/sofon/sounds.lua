-- Efectos de sonido al moverse por la nave (se apagan con SUPER + ALT + S)
local play = os.getenv("HOME") .. "/.config/hypr/scripts/sofon-sound play "

hl.on("workspace.active",         function() hl.exec_cmd(play .. "sector") end)
hl.on("workspace.special_active", function() hl.exec_cmd(play .. "consola") end)
