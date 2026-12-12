-- Pantalla del portátil (1920x1200) + cualquier monitor externo a su derecha.
-- La escala la recuerda sofon-scale (SUPER + / SUPER -) en ~/.config/sofon/scale; por defecto 1.5
local scale = 1.5
local f = io.open(os.getenv("HOME") .. "/.config/sofon/scale", "r")
if f then scale = tonumber(f:read("l")) or scale; f:close() end
hl.monitor({ output = "eDP-1", mode = "preferred", position = "0x0", scale = scale })
hl.monitor({ output = "",      mode = "preferred", position = "auto", scale = "auto" })
