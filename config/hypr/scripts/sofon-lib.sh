# Funciones comunes de los scripts SOFON (se carga con: . sofon-lib.sh)
SOFON_STATE="${XDG_RUNTIME_DIR:-/tmp}/sofon"
SOFON_CACHE="$HOME/.cache/sofon"
SOFON_CONF="$HOME/.config/sofon"
SOFON_WALLS="$HOME/.config/hypr/wallpapers"
mkdir -p "$SOFON_STATE" "$SOFON_CACHE" "$SOFON_CONF"

# Menú rofi con el tema SOFON. Uso: sofon_menu "Prompt" [opciones rofi extra] < opciones
sofon_menu() {
    local prompt="$1"; shift
    sofon_sound menu
    rofi -dmenu -i -p "$prompt" -theme "$HOME/.config/rofi/sofon.rasi" "$@"
}

sofon_notify() { notify-send -a SOFON "$@"; }

# Efecto de sonido en segundo plano (ver sofon-sound)
sofon_sound() { setsid -f "$HOME/.config/hypr/scripts/sofon-sound" play "$1" >/dev/null 2>&1 </dev/null; }

# Ir a un sector (workspace) desde un script
sofon_goto() { hyprctl dispatch "hl.dsp.focus({ workspace = $1 })" >/dev/null; }

# Fecha estelar: año.fracción del año (p. ej. 26.944)
sofon_stardate() {
    local doy; doy=$(date +%-j)
    awk -v y="$(date +%y)" -v d="$doy" -v h="$(date +%-H)" 'BEGIN{ printf "%s.%03d", y, ((d-1)*24+h)/(365*24)*1000 }'
}
