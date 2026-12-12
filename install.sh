#!/usr/bin/env bash
# Instala SOFON enlazando este repositorio en ~/.config.
#   ./install.sh              solo enlaces (lo que hubiera antes se guarda en una copia)
#   ./install.sh --packages   además instala los paquetes (Fedora, pide sudo)
set -euo pipefail
REPO="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
BACKUP="$HOME/.config/sofon-backup-$(date +%Y%m%d-%H%M%S)"

if [[ ${1:-} == --packages ]]; then
    sudo dnf copr enable -y nett00n/hyprland
    mapfile -t pkgs < <(grep -vE '^\s*(#|$)' "$REPO/packages.txt")
    sudo dnf install -y --skip-unavailable "${pkgs[@]}"
fi

link() {   # link <origen en el repo> <destino>
    local src="$1" dst="$2"
    [[ "$(readlink -f "$dst")" == "$src" ]] && { echo "ya enlazado  $dst"; return; }
    mkdir -p "$(dirname "$dst")"
    if [[ -e $dst || -L $dst ]]; then
        mkdir -p "$BACKUP"; mv "$dst" "$BACKUP/"; echo "copia        $dst → $BACKUP/"
    fi
    ln -s "$src" "$dst"; echo "enlazado     $dst"
}

# hyprpaper.conf no está en el repo: se genera aquí la primera vez y luego lo mantiene sofon-wall
paper="$REPO/config/hypr/hyprpaper.conf"
[[ -f $paper ]] || cat > "$paper" <<EOF
splash = false
ipc = true
wallpaper {
    monitor =
    path = $HOME/.config/hypr/wallpapers/kepler.png
    fit_mode = cover
}
EOF

for d in "$REPO"/config/*/; do d="${d%/}"; link "$d" "$HOME/.config/$(basename "$d")"; done
link "$REPO/bashrc.d/sofon.sh" "$HOME/.bashrc.d/sofon.sh"

mkdir -p "$HOME/.config/sofon"
[[ -f $HOME/.config/sofon/conda-map ]] || cp "$REPO/examples/conda-map" "$HOME/.config/sofon/"

grep -q 'bashrc\.d' "$HOME/.bashrc" 2>/dev/null || echo "Aviso: tu ~/.bashrc no carga ~/.bashrc.d; añade:  . ~/.bashrc.d/sofon.sh"
echo "Listo. Cierra sesión y entra en Hyprland (o pulsa SUPER+CTRL+R si ya estás dentro)."
