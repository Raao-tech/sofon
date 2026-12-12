#!/usr/bin/env python3
"""SOFON - generador procedural de fondos de pantalla.

Uso: genwall.py <salida.png> [ancho] [alto] [semilla] [variante]
Variantes: kepler (mundo anillado), forja (gigante gaseoso + estación), lock (oscuro, para hyprlock)
"""
import sys
import numpy as np
from PIL import Image, ImageFilter

out = sys.argv[1]
W = int(sys.argv[2]) if len(sys.argv) > 2 else 1920
H = int(sys.argv[3]) if len(sys.argv) > 3 else 1200
seed = int(sys.argv[4]) if len(sys.argv) > 4 else 7
variant = sys.argv[5] if len(sys.argv) > 5 else "kepler"
rng = np.random.default_rng(seed)

yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)


def noise(octaves=6, base=3):
    """Ruido fractal por suma de octavas de ruido de valor interpolado."""
    acc = np.zeros((H, W), np.float32)
    amp, tot = 1.0, 0.0
    for o in range(octaves):
        n = base * 2 ** o
        g = rng.random((n + 1, int(n * W / H) + 2)).astype(np.float32)
        img = Image.fromarray((g * 255).astype(np.uint8)).resize((W, H), Image.BICUBIC)
        acc += amp * np.asarray(img, np.float32) / 255
        tot += amp
        amp *= 0.55
    return acc / tot


def col(h):
    h = h.lstrip("#")
    return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], np.float32) / 255


VOID, DEEP = col("070912"), col("0d1226")
VIOLET, CYAN, GOLD, ROSE = col("7c5cff"), col("3ee8ff"), col("ffc857"), col("ff5c9a")

# --- fondo: gradiente del vacío -----------------------------------------
t = (yy / H)[..., None]
img = VOID * (1 - t) + DEEP * t
img = np.broadcast_to(img, (H, W, 3)).copy()

# --- nebulosa ----------------------------------------------------------
n1, n2 = noise(7, 2), noise(6, 3)
neb = np.clip((n1 - 0.45) * 2.6, 0, 1) ** 1.8
neb2 = np.clip((n2 - 0.5) * 2.4, 0, 1) ** 2
band = np.exp(-(((yy / H) - 0.35 - 0.25 * (xx / W)) ** 2) / 0.05)  # banda diagonal tipo vía láctea
dim = 0.35 if variant == "lock" else 0.55
img += dim * (neb * band)[..., None] * VIOLET
img += dim * 0.7 * (neb2 * band)[..., None] * (CYAN * 0.6 + ROSE * 0.4)

# --- estrellas ---------------------------------------------------------
stars = np.zeros((H, W), np.float32)
count = int(W * H / 900)
sx, sy = rng.integers(0, W, count), rng.integers(0, H, count)
sb = rng.random(count) ** 6
stars[sy, sx] = 0.35 + 1.5 * sb
glow = np.asarray(Image.fromarray(np.clip(stars * 120, 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(2.2)), np.float32) / 255
tint = np.where(rng.random((H, W, 1)) > 0.8, GOLD, np.where(rng.random((H, W, 1)) > 0.6, CYAN, 1.0))
img += (stars[..., None] * 0.9 + glow[..., None] * 1.6) * tint


def planet(cx, cy, r, base, atm, light=(-0.7, -0.45), city=True, bands=False):
    global img
    dx, dy = (xx - cx) / r, (yy - cy) / r
    d2 = dx * dx + dy * dy
    inside = d2 <= 1
    dz = np.sqrt(np.clip(1 - d2, 0, 1))
    lx, ly = light
    lz = np.sqrt(max(0.0, 1 - lx * lx - ly * ly))
    lam = np.clip(dx * lx + dy * ly + dz * lz, 0, 1)
    surf = noise(5, 4)
    if bands:
        surf = 0.6 * surf + 0.4 * (0.5 + 0.5 * np.sin(dy * 14 + surf * 5))
    tex = base[None, None, :] * (0.55 + 0.6 * surf[..., None])
    shade = lam[..., None] ** 0.9
    p = tex * shade
    if city:  # luces de ciudades en el lado nocturno: civilización avanzada
        night = np.clip(0.25 - lam, 0, 0.25) / 0.25
        c = (rng.random((H, W)) > 0.985).astype(np.float32) * (surf > 0.5)
        grid = (np.abs(np.sin(dx * 60 + surf * 3)) < 0.04) | (np.abs(np.sin(dy * 60 + surf * 3)) < 0.04)
        c = np.maximum(c, grid * (surf > 0.58) * 0.6)
        cg = np.asarray(Image.fromarray((c * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.0)), np.float32) / 255
        p += (night * (c * 0.9 + cg * 1.4))[..., None] * GOLD
    img = np.where(inside[..., None], p, img)
    # atmósfera: halo en el limbo, más fuerte del lado iluminado
    d = np.sqrt(d2)
    rim = np.exp(-((d - 1.0) ** 2) / 0.0012) * (d > 0.96)
    halo = np.exp(-np.clip(d - 1, 0, None) / 0.045) * (d > 1)
    side = np.clip(0.35 + (dx * lx + dy * ly), 0, 1.4)
    img += ((rim * 0.9 + halo * 0.55) * side)[..., None] * atm
    return dx, dy, d


def ring(cx, cy, a, b, tilt, color, width=0.012, strength=1.0, front_of=None, segments=False):
    """Anillo elíptico (orbital artificial). front_of=(cx,cy,r) oculta la parte trasera."""
    global img
    ct, st = np.cos(tilt), np.sin(tilt)
    X, Y = xx - cx, yy - cy
    u = (X * ct + Y * st) / a
    v = (-X * st + Y * ct) / b
    e = np.sqrt(u * u + v * v)
    m = np.exp(-((e - 1) ** 2) / width ** 2)
    if segments:  # segmentos iluminados: hábitats en anillo
        ang = np.arctan2(v, u)
        m *= 0.35 + 0.65 * (np.sin(ang * 90) > 0.2)
    if front_of is not None:
        pcx, pcy, pr = front_of
        behind = (v < 0) & (((xx - pcx) ** 2 + (yy - pcy) ** 2) < pr * pr)
        m = np.where(behind, 0, m)
    g = np.asarray(Image.fromarray(np.clip(m * 255, 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(6)), np.float32) / 255
    img += (m * 0.9 + g * 0.8)[..., None] * color * strength


if variant == "kepler":
    cx, cy, r = W * 0.70, H * 0.66, H * 0.36
    planet(cx, cy, r, col("1d3b6b"), CYAN, light=(-0.75, -0.5))
    ring(cx, cy, r * 1.75, r * 0.34, -0.22, CYAN, 0.010, 0.9, front_of=(cx, cy, r), segments=True)
    ring(cx, cy, r * 2.05, r * 0.42, -0.22, VIOLET, 0.006, 0.6, front_of=(cx, cy, r))
    planet(W * 0.22, H * 0.24, H * 0.055, col("8a8fa8"), VIOLET, light=(-0.2, -0.3), city=False)
elif variant == "forja":
    cx, cy, r = W * 0.18, H * 0.78, H * 0.55
    planet(cx, cy, r, col("6b3a2a"), GOLD, light=(0.8, -0.45), city=False, bands=True)
    ring(cx, cy, r * 1.35, r * 0.30, 0.15, GOLD, 0.008, 0.7, front_of=(cx, cy, r))
    planet(W * 0.78, H * 0.30, H * 0.09, col("2a5a4a"), CYAN, light=(-0.8, -0.2))
    ring(W * 0.78, H * 0.30, H * 0.17, H * 0.045, 0.35, CYAN, 0.02, 0.8, front_of=(W * 0.78, H * 0.30, H * 0.09), segments=True)
elif variant == "lock":
    cx, cy, r = W * 0.5, H * 1.35, H * 0.75
    planet(cx, cy, r, col("1a2a55"), CYAN, light=(0.0, -1.0))
    ring(cx, cy, r * 1.6, r * 0.25, 0.0, VIOLET, 0.006, 0.5, front_of=(cx, cy, r))

# viñeta y grano para un acabado cinematográfico
vig = 1 - 0.45 * (((xx / W - 0.5) ** 2 + (yy / H - 0.5) ** 2) / 0.5)
img *= vig[..., None]
img += (rng.random((H, W, 1)) - 0.5) * 0.012
img = np.clip(img, 0, 1) ** (1 / 1.08)
Image.fromarray((img * 255).astype(np.uint8)).save(out, optimize=True)
print("ok", out)
