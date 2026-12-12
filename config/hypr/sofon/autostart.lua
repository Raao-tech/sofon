-- Secuencia de arranque de la nave (solo al iniciar sesión, no al recargar)
local S = os.getenv("HOME") .. "/.config/hypr/scripts/"

hl.on("hyprland.start", function()
    -- Sistemas vitales
    hl.exec_cmd("dbus-update-activation-environment --systemd WAYLAND_DISPLAY XDG_CURRENT_DESKTOP HYPRLAND_INSTANCE_SIGNATURE")
    hl.exec_cmd("systemctl --user start hyprpolkitagent")
    hl.exec_cmd("hyprpaper")
    hl.exec_cmd("hypridle")
    hl.exec_cmd("mako")
    hl.exec_cmd("waybar")
    hl.exec_cmd("nm-applet --indicator")
    hl.exec_cmd("wl-paste --type text  --watch cliphist store")
    hl.exec_cmd("wl-paste --type image --watch cliphist store")

    -- Tripulación inicial: terminal en NEXO, navegador en RELÉ
    hl.exec_cmd("kitty", { workspace = "1 silent" })
    hl.exec_cmd("firefox", { workspace = "5 silent" })

    hl.exec_cmd(S .. "sofon-greet")
end)
