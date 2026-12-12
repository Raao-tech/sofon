-- Variables de entorno
hl.env("XCURSOR_SIZE", "24")              -- antes estaba a 5000 (error)
hl.env("HYPRCURSOR_SIZE", "24")
hl.env("XCURSOR_THEME", "Adwaita")

-- Wayland nativo para apps Electron (VSCode, Joplin) y Qt/GTK: texto nítido a escala 1.5
hl.env("ELECTRON_OZONE_PLATFORM_HINT", "auto")
hl.env("QT_QPA_PLATFORM", "wayland;xcb")
hl.env("QT_QPA_PLATFORMTHEME", "qt6ct")
hl.env("QT_WAYLAND_DISABLE_WINDOWDECORATION", "1")
hl.env("GDK_BACKEND", "wayland,x11,*")
hl.env("SDL_VIDEODRIVER", "wayland,x11")
hl.env("MOZ_ENABLE_WAYLAND", "1")

-- Java (Quartus / ModelSim / Eclipse) en tiling: sin esto salen ventanas grises
hl.env("_JAVA_AWT_WM_NONREPARENTING", "1")

hl.env("XDG_CURRENT_DESKTOP", "Hyprland")
hl.env("XDG_SESSION_TYPE", "wayland")
hl.env("XDG_SESSION_DESKTOP", "Hyprland")
