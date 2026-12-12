# SOFON

Mi escritorio de Hyprland sobre Fedora, con temática de exploración espacial y pensado para programar. Lo uso a diario en mi portátil para la universidad y mis proyectos: C, Python, Jupyter, PostgreSQL, Docker y VHDL.

Guardo aquí la configuración para tener un historial de los cambios y poder volver atrás cuando rompa algo. Al principio se llamaba ASTRA, así que puede que ese nombre aparezca en alguna captura o copia antigua.

![Fondo Kepler](config/hypr/wallpapers/kepler.png)

## Instalación

Está probado solo en mi equipo: Fedora 44, Hyprland 0.57 y una pantalla de 1920x1200.

```bash
git clone git@github.com:Raao-tech/sofon.git ~/Projects/sofon
cd ~/Projects/sofon
./install.sh --packages   # instala los paquetes y enlaza la configuración
./install.sh              # solo enlaza la configuración
```

El script crea enlaces desde `~/.config` hacia este repositorio. Si ya había una configuración, la guarda antes en `~/.config/sofon-backup-<fecha>`.

Con `--packages` se activa el repositorio COPR `nett00n/hyprland`, de donde saco Hyprland y sus herramientas. La fuente JetBrainsMono Nerd Font hay que instalarla aparte; sin ella no se ven los iconos.

## Primeros pasos

Con estos cuatro atajos se llega a todo lo demás:

| Atajo | Qué abre |
|---|---|
| `SUPER+A` | Chuleta con todos los atajos |
| `SUPER+D` | Centro de mando: proyectos, Jupyter, PostgreSQL, Docker, temporizador… |
| `SUPER+R` o `SUPER+Espacio` | Lanzador de aplicaciones |
| `SUPER+P` | Abrir un proyecto en VSCode (`SUPER+SHIFT+P` en una terminal) |

## Sectores

Cada espacio de trabajo tiene nombre y función. Muchas aplicaciones se abren directamente en el suyo. Con `SUPER+número` voy a un sector y con `SUPER+SHIFT+número` envío allí la ventana.

| Nº | Sector | Para qué |
|---|---|---|
| 1 | NEXO | Terminal y compilación |
| 2 | FORJA | VSCode |
| 3 | OBSERVATORIO | Jupyter y análisis de datos |
| 4 | ARCHIVO | PostgreSQL |
| 5 | RELÉ | Navegador, Moodle y documentación |
| 6 | SILICIO | VHDL y FPGA |
| 7 | ASTILLERO | Docker y máquinas virtuales |
| 8 | BITÁCORA | Notas y ofimática |
| 9 | CANTINA | Música y chat |
| 0 | HOLO | Juegos (sector 10) |

## Qué paquetes usa y para qué

### Escritorio

| Paquete | Para qué | Cómo se usa |
|---|---|---|
| hyprland | Gestor de ventanas, sectores y animaciones | `SUPER+1…0` |
| waybar | Barra superior | siempre visible |
| rofi | Lanzador y todos los menús | `SUPER+R`, `SUPER+D`, `SUPER+P`, `SUPER+A` |
| mako | Notificaciones y avisos de volumen y brillo | `SUPER+N` descarta, `SUPER+SHIFT+N` silencia |
| hyprpaper | Fondo de pantalla | `SUPER+W` |
| hyprlock | Pantalla de bloqueo | `SUPER+Escape` |
| hypridle | Reposo automático | ver abajo |
| hyprsunset | Luz nocturna | `SUPER+ALT+N` |
| hyprpolkitagent | Ventana que pide la contraseña de administrador | automático |
| xdg-desktop-portal-hyprland | Compartir pantalla | automático |
| hyprland-guiutils, hyprland-qt-support | Diálogos propios de Hyprland | automático |
| qt6ct | Tema de las aplicaciones Qt | `qt6ct` |

Si dejo el portátil quieto, la pantalla se atenúa a los 4 minutos, se bloquea a los 8 y se apaga a los 10. A los 30 se suspende, pero solo con batería, para no cortar compilaciones largas.

### Utilidades

| Paquete | Para qué | Cómo se usa |
|---|---|---|
| grim, slurp | Capturas de pantalla | `SUPER+SHIFT+X` región, `SUPER+ALT+X` completa |
| satty | Anotar capturas | `SUPER+CTRL+X` |
| cliphist, wl-clipboard | Historial del portapapeles | `SUPER+SHIFT+V` |
| hyprpicker | Cuentagotas de color | `SUPER+I` |
| brightnessctl, wpctl, playerctl | Brillo, volumen y música | teclas multimedia |
| pavucontrol, network-manager-applet | Ajustes de sonido y red | clic en la barra |

### Terminal y desarrollo

| Paquete | Para qué | Cómo se usa |
|---|---|---|
| kitty | Terminal | `SUPER+Return`, flotante con `SUPER+S` |
| fastfetch | Saludo con el logo | al abrir una terminal |
| btop | Monitor del sistema | `SUPER+SHIFT+T` |
| pgcli | Consola PostgreSQL con autocompletado | `pg` o `SUPER+ALT+D` |
| lazygit | Git visual | `lg` |
| eza, bat | `ls` y `cat` mejorados | `ls`, `ll`, `lt`, `cat` |
| zoxide | Saltar a carpetas | `z nombre` |
| fzf | Buscar en el historial | `Ctrl+R` |

También cuento con tener instalados VSCode, Firefox, Jupyter, Docker y gcc.

## Otras cosas útiles

- **Órbita de enfoque:** un temporizador en la barra. `SUPER+O` lo inicia o lo aborta y `SUPER+SHIFT+O` cambia la duración.
- **Escala de pantalla:** `SUPER` con `+` o `-`. La recuerda entre sesiones.
- **Modo ahorro:** `SUPER+ALT+B` quita animaciones y efectos para gastar menos batería.
- **Compilar C rápido:** `run archivo.c` compila con avisos y ejecuta.
- **Abrir VSCode:** `c` abre la carpeta actual y salta a FORJA.
- **Logo adaptable:** el saludo de la terminal cambia según el tamaño de la ventana: logo junto a los datos, logo encima, solo logo o nada. Se redibuja al redimensionar hasta que ejecuto el primer comando.
- **Prompt:** si aparece un número entre corchetes, como `[2]`, es el código de error del último comando.
- **Entornos conda:** se activan solos al entrar en las carpetas apuntadas en `~/.config/sofon/conda-map`.
- **Google Calendar:** `~/.config/hypr/scripts/sofon-cal setup` conecta el calendario con el reloj de la barra.

## Efectos de sonido

Sonidos cortos de 8 bits para acompañar a la nave: al arrancar, cambiar de sector, abrir menús, recibir notificaciones, hacer capturas, usar la órbita de enfoque, bloquear o apagar.

**`SUPER+ALT+S` los enciende o los apaga**, sin tocar el volumen del sistema ni la música. También con la nota musical de la barra o desde el centro de mando.

```bash
~/.config/hypr/scripts/sofon-sound vol 20   # volumen propio, de 0 a 100
~/.config/hypr/scripts/sofon-sound demo     # escucharlos todos
```

En modo no molestar, las notificaciones normales tampoco suenan. Los sonidos los genera `sofon/tools/gensounds.py` y están en `config/hypr/sounds`.

## Fondos de pantalla

`SUPER+W` pasa al siguiente. Además de los dos planetarios, *kepler* y *forja*, hay seis inspirados en la trilogía de *El problema de los tres cuerpos*, de donde viene el nombre SOFON:

| Fondo | Qué representa |
|---|---|
| tres-soles | Una era caótica en Trisolaris, con la pirámide y el péndulo |
| sofon | Un protón desplegado y grabado con circuitos |
| costa-roja | La antena de Costa Roja enviando su señal |
| bosque-oscuro | El bosque oscuro, con una luz que delata a alguien |
| gota | La gota atravesando la flota terrestre |
| bidimensional | El sistema solar aplastado en dos dimensiones |

Están generados por código. Para otra versión o resolución:

```bash
cd ~/Projects/sofon/config/hypr
python3 sofon/tools/gentrisolaris.py sofon wallpapers/sofon.png 2560 1600 7   # escena, salida, ancho, alto, semilla
```

## Cómo está organizado

```
config/hypr/hyprland.lua   punto de entrada de Hyprland
config/hypr/sofon/         módulos: atajos, sectores, aspecto, monitores, arranque…
config/hypr/scripts/       scripts sofon-*
config/                    waybar, rofi, mako, kitty, fastfetch y btop
bashrc.d/sofon.sh          prompt, alias y funciones de la terminal
packages.txt               lista de paquetes
install.sh                 instalador
```

Mis datos personales y el estado van en `~/.config/sofon`, fuera del repositorio. Ahí está también `gcal.urls`, con las direcciones privadas del calendario, que no debo subir nunca.

## Guardar un cambio

Como `~/.config` apunta a este repositorio, edito los ficheros donde siempre y luego guardo:

```bash
cd ~/Projects/sofon
git diff                          # ver qué he cambiado
git add -A
git commit -m "Describe el cambio"
git push
```

Para deshacer algo que todavía no he guardado: `git restore <fichero>`. Después recargo con `SUPER+CTRL+R`.
