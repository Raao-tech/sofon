# SOFON · consola de la nave (se carga desde ~/.bashrc vía ~/.bashrc.d)
[[ $- == *i* ]] || return

# ── Prompt: ruta · rama git · entorno conda · código de salida ─────────────
__sofon_git() {
    local b; b=$(git symbolic-ref --short HEAD 2>/dev/null || git rev-parse --short HEAD 2>/dev/null) || return
    local dirty=""; [[ -n $(git status --porcelain -uno 2>/dev/null | head -1) ]] && dirty="*"
    printf ' \001\e[38;2;124;92;255m\002 %s%s' "$b" "$dirty"
}
__sofon_prompt() {
    local rc=$?
    __sofon_autoenv
    local c_plasma='\[\e[38;2;62;232;255m\]' c_muted='\[\e[38;2;122;128;168m\]' c_gold='\[\e[38;2;255;200;87m\]'
    local c_ok='\[\e[38;2;94;255;168m\]' c_err='\[\e[38;2;255;92;122m\]' r='\[\e[0m\]'
    local env=""; [[ -n $CONDA_DEFAULT_ENV && $CONDA_DEFAULT_ENV != base ]] && env=" ${c_gold} ${CONDA_DEFAULT_ENV}"
    local mark; (( rc == 0 )) && mark="${c_ok}❯" || mark="${c_err}❯ ${c_err}[$rc]"
    PS1="\n${c_muted}󱓞 ${c_plasma}\w$(__sofon_git)${env}${r}\n${mark}${r} "
}
PROMPT_COMMAND="__sofon_prompt${PROMPT_COMMAND:+; $PROMPT_COMMAND}"
export CONDA_CHANGEPS1=false   # el prompt ya muestra el entorno conda

# ── Historial grande y compartido entre terminales ─────────────────────────
HISTSIZE=50000; HISTFILESIZE=100000; HISTCONTROL=ignoreboth:erasedups
shopt -s histappend cdspell autocd globstar 2>/dev/null

# ── Herramientas modernas si están instaladas ──────────────────────────────
command -v eza    >/dev/null && { alias ls='eza --group-directories-first --icons=auto'; alias ll='eza -lh --git --icons=auto --group-directories-first'; alias lt='eza --tree --level=2 --icons=auto'; }
command -v bat    >/dev/null && alias cat='bat --paging=never --style=plain'
command -v zoxide >/dev/null && eval "$(zoxide init bash)"          # z <parte del nombre> salta a carpetas
[[ -f /usr/share/fzf/shell/key-bindings.bash ]] && . /usr/share/fzf/shell/key-bindings.bash   # Ctrl+R historial difuso
export FZF_DEFAULT_OPTS="--color=bg+:#121833,fg:#d8dcff,hl:#3ee8ff,fg+:#ffffff,hl+:#3ee8ff,pointer:#7c5cff,prompt:#3ee8ff,info:#7a80a8 --border=rounded"
export MANPAGER="sh -c 'col -bx | bat -l man -p'" MANROFFOPT="-c"

# ── Atajos de desarrollo ───────────────────────────────────────────────────
alias mk='make -j$(nproc)'
alias mkc='make clean && make -j$(nproc)'
alias vg='valgrind --leak-check=full --show-leak-kinds=all --track-origins=yes'
alias gdbt='gdb -q -tui'
alias cw='gcc -Wall -Wextra -pedantic -g -std=c11'
alias pg='pgcli 2>/dev/null || psql'
alias jl='~/.config/hypr/scripts/sofon-jupyter "$PWD"'
alias gs='git status -sb'; alias gl='git log --oneline --graph --decorate -20'
alias lg='lazygit'

# c: abre VSCode aquí y salta al sector FORJA
c() { hyprctl dispatch 'hl.dsp.focus({ workspace = 2 })' >/dev/null 2>&1; code "${1:-.}"; }

# run archivo.c [args] → compila con avisos + depuración y ejecuta
run() {
    local src=$1; shift
    local out="/tmp/sofon-run-$(basename "${src%.*}")"
    gcc -Wall -Wextra -g -std=c11 "$src" -o "$out" -lm && "$out" "$@"
}

# Temporizadores clásicos → ahora usan la órbita de enfoque de la barra
temp-50m() { ~/.config/hypr/scripts/sofon-focus start 50; }
temp-30m() { ~/.config/hypr/scripts/sofon-focus start 30; }

# Activación automática de entornos conda por carpeta (~/.config/sofon/conda-map: Carpeta=entorno)
__sofon_autoenv() {
    [[ $PWD == "$__SOFON_LASTDIR" ]] && return; __SOFON_LASTDIR=$PWD
    local map=~/.config/sofon/conda-map line dir env
    [[ -f $map ]] || return
    while IFS='=' read -r dir env; do
        [[ -z $dir || $dir == \#* ]] && continue
        if [[ $PWD == *"/$dir"* ]]; then
            [[ $CONDA_DEFAULT_ENV == "$env" ]] || conda activate "$env" 2>/dev/null
            return
        fi
    done < "$map"
}

# Saludo de la nave en terminales nuevas (no en la consola flotante).
# Se adapta al tamaño: logo al lado de los datos → logo encima → solo logo → nada.
__sofon_saludo() {
    local w=${COLUMNS:-80} h=${LINES:-24}
    if   (( w >= 92 && h >= 18 )); then fastfetch 2>/dev/null
    elif (( w >= 68 && h >= 23 )); then fastfetch --logo-position top --logo-padding-right 0 2>/dev/null
    elif (( w >= 24 && h >= 8  )); then fastfetch --logo-padding-right 0 -s break 2>/dev/null
    fi
}
# Al redimensionar se redibuja, pero solo si aún no se ha ejecutado nada (para no borrar tu trabajo)
__sofon_redibuja() {
    (( __SOFON_LIMPIA )) || return
    printf '\e[H\e[2J\e[3J'
    __sofon_saludo
    printf '%s' "${PS1@P}" | tr -d '\001\002'
}
if [[ -z $SOFON_QUIET && $(command -v fastfetch) && $TERM == xterm-kitty && $SHLVL -le 2 ]]; then
    [[ -t 1 ]] && read -r LINES COLUMNS < <(stty size 2>/dev/null </dev/tty)
    __SOFON_LIMPIA=1
    PS0='${__SOFON_LIMPIA:$((__SOFON_LIMPIA=0)):0}'"$PS0"   # el primer comando desactiva el redibujado
    trap __sofon_redibuja WINCH
    __sofon_saludo
fi
