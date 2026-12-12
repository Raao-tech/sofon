#!/usr/bin/env python3
"""SOFON - fondos inspirados en la trilogía de los tres cuerpos.

Uso: gentrisolaris.py <escena> <salida.png> [ancho] [alto] [semilla]
Escenas: tres-soles, sofon, costa-roja, bosque-oscuro, gota, bidimensional
Se dibuja al doble de resolución y se reduce, para que los bordes salgan limpios.
"""
import sys
import numpy as np
from PIL import Image, ImageDraw
from scipy.ndimage import gaussian_filter, map_coordinates, zoom

scene, out = sys.argv[1], sys.argv[2]
OW = int(sys.argv[3]) if len(sys.argv) > 3 else 1920
OH = int(sys.argv[4]) if len(sys.argv) > 4 else 1200
seed = int(sys.argv[5]) if len(sys.argv) > 5 else 3
W, H = OW * 2, OH * 2
rng = np.random.default_rng(seed)
A = W / H                                    # coordenadas: y 0..1, x 0..A
Y, X = (np.mgrid[0:H, 0:W].astype(np.float32) + 0.5) / H


def col(h):
    return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], np.float32) / 255


VOID, DEEP, VIOLET, CYAN = col("070912"), col("10163a"), col("7c5cff"), col("3ee8ff")
GOLD, ROSE, RED, WHITE = col("ffc857"), col("ff5c9a"), col("ff4a3d"), col("f4f6ff")


def step(a, b, v):
    t = np.clip((v - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def noise(octaves=6, fx=3, fy=3, gain=0.52):
    acc, amp, tot = np.zeros((H, W), np.float32), 1.0, 0.0
    for o in range(octaves):
        g = rng.random((int(fy * 2 ** o) + 2, int(fx * 2 ** o) + 2)).astype(np.float32)
        acc += amp * np.asarray(Image.fromarray(g).resize((W, H), Image.BICUBIC))
        tot += amp
        amp *= gain
    return acc / tot


def noise1(n, octaves=7, f=3, gain=0.5):
    """Perfil 1D (crestas de montañas y dunas), centrado en 0."""
    x, acc, amp = np.linspace(0, 1, n), np.zeros(n), 1.0
    for o in range(octaves):
        k = int(f * 2 ** o) + 2
        p = x * (k - 1)
        i = np.minimum(p.astype(int), k - 2)
        t = p - i
        t = t * t * (3 - 2 * t)
        g = rng.random(k) - 0.5
        acc += amp * (g[i] * (1 - t) + g[i + 1] * t)
        amp *= gain
    return acc.astype(np.float32)


def grad(stops):
    """Degradado vertical: [(y, color), ...]"""
    ys = [s[0] for s in stops]
    g = np.stack([np.interp(Y[:, 0], ys, [s[1][c] for s in stops]) for c in range(3)], -1)
    return np.repeat(g[:, None, :], W, 1).astype(np.float32)


def blur(m, s):
    """Desenfoque rápido; s en fracción de la altura."""
    k = max(1, int(s * H / 4))
    if m.ndim == 3:
        return np.stack([blur(m[..., c], s) for c in range(m.shape[2])], -1)
    small = np.asarray(Image.fromarray(m.astype(np.float32)).resize((W // k, H // k), Image.BOX))
    return np.asarray(Image.fromarray(gaussian_filter(small, s * H / k)).resize((W, H), Image.BICUBIC))


def stars(density=1.0, power=7):
    s = np.zeros((H, W, 3), np.float32)
    n = int(5200 * density)
    sx, sy, b = rng.integers(2, W - 3, n), rng.integers(2, H - 3, n), rng.random(n) ** power
    tint = np.array([WHITE, WHITE, CYAN, GOLD, ROSE])[rng.integers(0, 5, n)] * 0.5 + 0.5
    for dx in (0, 1):
        for dy in (0, 1):
            s[sy + dy, sx + dx] = (0.22 + 1.6 * b)[:, None] * tint
    return s + blur(s * (s > 0.9), 0.0018) * 5


def canvas():
    im = Image.new("L", (W, H), 0)
    return im, ImageDraw.Draw(im)


def arr(im):
    return np.asarray(im, np.float32) / 255


def over(img, mask, color):
    return img * (1 - mask[..., None]) + mask[..., None] * color


def sun(img, x, y, r, color, power=1.0, reach=0.35):
    d = np.hypot(X - x, Y - y)
    img += (np.exp(-np.clip(d - r, 0, None) / (reach * 0.22)) * 0.55 * power)[..., None] * color
    img += (np.exp(-np.clip(d - r, 0, None) / reach) * 0.28 * power)[..., None] * color
    core = 1 - step(r * 0.97, r * 1.02, d)
    limb = np.sqrt(np.clip(1 - (d / r) ** 2, 0, 1))[..., None]
    return over(img, core, color * (0.75 + 0.2 * limb) + limb * 0.45)


# ───────────────────────────── escenas ─────────────────────────────
def tres_soles():
    """Era caótica: tres soles sobre el desierto, una pirámide y el péndulo."""
    img = grad([(0, col("0a0820")), (.3, col("2a1248")), (.52, col("7a2350")), (.66, col("e0623f")), (.72, col("ffb35c")), (1, col("ffb35c"))])
    img += stars(0.8) * np.clip(1 - Y / 0.42, 0, 1)[..., None]
    c = np.clip((noise(6, 3, 16) - 0.5) * 3.2, 0, 1)
    img += (c * step(.1, .5, Y) * 0.28)[..., None] * (ROSE * .6 + GOLD * .4)
    suns = [(1.03, .50, .135, col("ffcf70"), 1.15), (.53, .27, .052, col("ff6a5c"), .75), (1.36, .16, .026, col("9fe9ff"), .8)]
    for x, y, r, k, p in suns:
        img = sun(img, x, y, r, k, p)
    # trayectoria imposible de los tres cuerpos
    im, d = canvas()
    t = np.linspace(0, 2 * np.pi, 1500)
    px, py = .95 + .50 * np.sin(t) + .10 * np.sin(2 * t + 1), .33 + .17 * np.sin(2 * t + .5) + .05 * np.cos(3 * t)
    d.line([(a * H, b * H) for a, b in zip(px, py)], fill=255, width=3)
    img += (arr(im) * 0.16)[..., None] * WHITE
    # pirámide con cara iluminada
    def poly(p, color, img):
        im, d = canvas(); d.polygon([(a * H, b * H) for a, b in p], fill=255)
        return over(img, arr(im), color)
    img = poly([(.10, .80), (.36, .535), (.45, .80)], col("3a1638"), img)
    img = poly([(.36, .535), (.45, .80), (.62, .80)], col("b04a40"), img)
    # péndulo monumental
    im, d = canvas()
    L = lambda p, w: d.line([(a * H, b * H) for a, b in p], fill=255, width=w)
    L([(.765, .80), (.80, .585), (.835, .80)], 9); L([(.80, .585), (.862, .70)], 4)
    d.ellipse([(.862 - .013) * H, (.704 - .013) * H, (.862 + .013) * H, (.704 + .013) * H], fill=255)
    img = over(img, arr(im), col("2a1030"))
    # dunas
    xs = X[0]
    for k, (base, amp, f, a, b) in enumerate([(.735, .035, 2, "a8443f", "5e2342"), (.80, .06, 2, "6b2743", "2c1233"), (.90, .09, 1, "2a1030", "0b0716")]):
        ridge = base + amp * noise1(W, 5, f, .38)
        depth = Y - ridge[None, :]
        m = step(0, .0012, depth)
        slope = np.gradient(gaussian_filter(ridge, 12)) * H
        light = np.clip(.5 + slope * np.sign(xs - 1.03) * -1.6, 0, 1.2)[None, :]
        g = np.exp(-np.clip(depth, 0, None) / .07)
        colr = col(b) + (col(a) - col(b)) * (g * (0.35 + light))[..., None]
        colr = colr + (np.exp(-np.abs(depth) / .0022) * light * np.exp(-np.abs(X - 1.03) / .5))[..., None] * col("ffb35c") * .75
        ripple = np.sin((Y - ridge[None, :]) * (420 - 90 * k) + noise(3, 5, 5) * 14) * np.exp(-depth / .12)
        img = over(img, m, colr * (1 + .07 * ripple[..., None]))
    return img


def circuit(w, h, n, seed2):
    """Textura de pistas de circuito (lon, lat) para grabar el protón."""
    r = np.random.default_rng(seed2)
    t, nod = Image.new("L", (w, h), 0), Image.new("L", (w, h), 0)
    d, e = ImageDraw.Draw(t), ImageDraw.Draw(nod)
    g = 16
    for _ in range(n):
        x, y = r.integers(0, w // g) * g, r.integers(h // g // 10, h // g * 9 // 10) * g
        p, dr = [(x, y)], r.integers(0, 4)
        for _ in range(r.integers(2, 7)):
            l = r.integers(1, 8) * g
            dx, dy = [(1, 0), (0, 1), (-1, 0), (0, -1)][dr]
            x, y = x + dx * l, y + dy * l
            p.append((x, y)); dr = (dr + r.choice([1, 3])) % 4
        d.line([(int(a), int(b)) for a, b in p], fill=int(r.integers(90, 255)), width=int(r.choice([2, 2, 3, 5])))
        for q in (p[0], p[-1]):
            s = int(r.choice([4, 5, 7])); e.ellipse([q[0] - s, q[1] - s, q[0] + s, q[1] + s], fill=255)
    return np.asarray(t, np.float32) / 255, np.asarray(nod, np.float32) / 255


def space(strength=.5):
    img = grad([(0, VOID), (1, col("0c1128"))])
    band = np.exp(-((Y - .75 + .42 * X) ** 2) / .06)
    n = np.clip((noise(7, 4, 3) - .42) * 2.8, 0, 1) ** 1.6
    n2 = np.clip((noise(6, 5, 4) - .5) * 2.6, 0, 1) ** 1.8
    img += (strength * n * band)[..., None] * VIOLET + (strength * .6 * n2 * band)[..., None] * (CYAN * .5 + ROSE * .5)
    return img + stars(1.1)


def sofon():
    """Un protón desplegado en dos dimensiones, grabado con circuitos, envolviendo un mundo."""
    img = space(.55)
    cx, cy, R = 1.02, .50, .37
    dx, dy = (X - cx) / R, (Y - cy) / R
    d = np.hypot(dx, dy)
    # halo
    img += (np.exp(-np.clip(d - 1, 0, None) / .10) * .42)[..., None] * CYAN + (np.exp(-np.clip(d - 1, 0, None) / .4) * .20)[..., None] * VIOLET
    inside = 1 - step(.998, 1.003, d)
    z = np.sqrt(np.clip(1 - d * d, 0, 1))
    tex, nod = circuit(4096, 2048, 1500, seed)
    glowt = gaussian_filter(tex, 7)
    def wrap(z, rot, tilt):
        ct, st = np.cos(tilt), np.sin(tilt)
        x1, y1 = dx * ct - dy * st, dx * st + dy * ct
        lon = (np.arctan2(x1, z) / (2 * np.pi) + rot) % 1
        lat = np.arcsin(np.clip(y1, -1, 1)) / np.pi + .5
        c = [lat * 2047, lon * 4095]
        return [map_coordinates(t, c, order=1, mode="wrap") for t in (tex, nod, glowt)]
    f, b = wrap(z, .1, .42), wrap(-z, .1, .42)
    fres = (1 - z) ** 2.2
    light = np.clip(-.55 * dx - .6 * dy + .58 * z, 0, 1)
    body = (col("060b1c")[None, None] + light[..., None] ** 1.5 * col("16306a") * .9 + fres[..., None] * (CYAN * .55 + VIOLET * .25))
    body += (b[0] * .10)[..., None] * VIOLET
    fade = (.25 + .95 * light) * np.clip(z * 2.5, 0, 1)
    body += (f[0] * .85 * fade)[..., None] * CYAN + (f[2] * 1.0 * fade)[..., None] * (CYAN * .5 + VIOLET * .5)
    body += (f[1] * fade * 1.1)[..., None] * GOLD
    # núcleo: la mirada del sofón
    core = np.exp(-(d / .085) ** 2) * 1.3 + np.exp(-d / .16) * .5
    iris = np.exp(-((d - .30) / .006) ** 2) + .6 * np.exp(-((d - .335) / .003) ** 2)
    body = body * (1 - .72 * np.exp(-(d / .29) ** 6))[..., None] + core[..., None] * GOLD + (iris * .9)[..., None] * CYAN
    img = over(img, inside, body)
    # dimensiones replegadas: elipses finas alrededor
    for k, (a, bb, ro, c, s) in enumerate([(1.45, .30, -.42, CYAN, .8), (1.62, .40, -.42, VIOLET, .7), (1.85, .52, -.42, VIOLET, .35)]):
        ct, st = np.cos(ro), np.sin(ro)
        u, v = (dx * ct + dy * st) / a, (-dx * st + dy * ct) / bb
        e = np.hypot(u, v)
        gr = np.hypot(*np.gradient(e)) + 1e-6
        line = np.clip(1.6 - np.abs(e - 1) / gr, 0, 1) * np.where((v < 0) & (d < 1), 0, 1)
        img += ((line + blur(line, .004) * 2.2) * s)[..., None] * c
    return img


def costa_roja():
    """La antena de Costa Roja llamando al cielo delante de un sol rojo."""
    img = grad([(0, col("0a0918")), (.35, col("2a0f2e")), (.62, col("7d1f33")), (.8, col("d9553f")), (1, col("f08a55"))])
    img += stars(.7) * np.clip(1 - Y / .45, 0, 1)[..., None]
    sx, sy = 1.10, .47
    img = sun(img, sx, sy, .25, col("ff5a42"), .75, .4)
    d = np.hypot(X - sx, Y - sy)
    bands = np.clip((noise(5, 2, 26) - .5) * 4, 0, 1) * step(-.08, .22, Y - sy)
    img = over(img, bands * (d < .7) * .42, col("7d1f33"))
    xs = X[0]
    peaks = [(.70, .16, 3, "a83a3f", .0), (.78, .20, 3, "6a2238", .0), (.86, .20, 2, "361428", .0)]
    for base, amp, f, c, _ in peaks:
        ridge = base + amp * noise1(W, 8, f, .48)
        dep = Y - ridge[None, :]
        fog = np.exp(-np.clip(.30 - dep, 0, None) / .10)
        img = over(img, step(0, .0012, dep), col(c) + fog[..., None] * col("f08a55") * .35)
        img += (np.exp(-np.abs(dep) / .05) * .05)[..., None] * RED
    # pico del radar
    n = noise1(W, 8, 5, .52)
    ridge = .64 + .9 * np.abs(xs - .62) ** 1.25 + .075 * n - .075 * np.interp(.62, xs, n)
    ridge = np.where(np.abs(xs - .62) < .035, np.minimum(ridge, .655), ridge)
    ridge = np.minimum(ridge, .97 + .03 * n)
    mtn = step(0, .0012, Y - ridge[None, :])
    img = over(img, mtn, col("0c0714") + np.clip((noise(6, 12, 9) - .52) * .25, 0, 1)[..., None] * col("7d1f33"))
    # antena parabólica: cuenco, trípode y torre
    im, dr = canvas()
    P = lambda pts: [(a * H, b * H) for a, b in pts]
    piv, th = np.array([.62, .50]), np.radians(-38)
    ax, up = np.array([np.cos(th), np.sin(th)]), np.array([-np.sin(th), np.cos(th)])
    s = np.linspace(-1, 1, 80)
    rim = .155
    back = [piv + up * rim * t + ax * (.062 * t * t - .02) for t in s]
    dr.polygon(P(back), fill=255)
    dr.line(P(back), fill=255, width=12)
    focus = piv + ax * .155
    for t in (-.96, 0.02, .96):
        dr.line(P([piv + up * rim * t + ax * (.062 * t * t - .02), focus]), fill=255, width=5)
    q = focus; dr.ellipse([(q[0] - .010) * H, (q[1] - .010) * H, (q[0] + .010) * H, (q[1] + .010) * H], fill=255)
    for a, b in (((.585, .67), (.608, .515)), ((.655, .67), (.625, .515)), ((.62, .67), (.615, .515)), ((.588, .645), (.648, .60)), ((.650, .645), (.595, .60))):
        dr.line(P([a, b]), fill=255, width=9)
    dr.polygon(P([(.568, .68), (.568, .648), (.672, .648), (.672, .68)]), fill=255)
    dr.rectangle([.70 * H, .675 * H, .745 * H, .73 * H], fill=255)
    img = over(img, arr(im), col("0c0714"))
    for wx in (.709, .722, .735):
        img += (np.exp(-(((X - wx) / .0035) ** 2 + ((Y - .692) / .0035) ** 2)) * 1.2 + np.exp(-np.hypot(X - wx, Y - .692) / .012) * .25)[..., None] * GOLD
    # señal
    rx, ry = X - focus[0], Y - focus[1]
    r, ang = np.hypot(rx, ry), np.arctan2(ry, rx) - th
    cone = np.exp(-(ang / .30) ** 4)
    wave = np.exp(-((((r / .062) % 1) - .5) / .035) ** 2) * cone * step(.02, .05, r) * np.exp(-r / .45)
    img += (wave * .75)[..., None] * (GOLD * .55 + WHITE * .45)
    img += (np.exp(-r / .012) * .9)[..., None] * GOLD
    return img


def tree(dr, x, base, h, w, r):
    """Árbol desnudo, recursivo."""
    def br(x, y, a, l, wd, dep):
        n = 5
        for _ in range(n):
            nx, ny = x + np.cos(a) * l / n, y + np.sin(a) * l / n
            dr.line([(x * H, y * H), (nx * H, ny * H)], fill=255, width=max(1, int(wd * H)))
            x, y, a, wd = nx, ny, a + r.normal(0, .06), wd * .93
            if dep and r.random() < .55:
                br(x, y, a + r.choice([-1, 1]) * r.uniform(.45, 1.0), l * r.uniform(.35, .6), wd * .5, dep - 1)
        if dep:
            for s in (-1, 1):
                br(x, y, a + s * r.uniform(.15, .5), l * r.uniform(.5, .7), wd * .68, dep - 1)
    y, a, wd = base, -np.pi / 2 + r.normal(0, .025), w
    for i in range(9):
        nx, ny = x + np.cos(a) * h * .075, y + np.sin(a) * h * .075
        dr.line([(x * H, y * H), (nx * H, ny * H)], fill=255, width=int(wd * H))
        rr = wd * H / 2
        dr.ellipse([nx * H - rr, ny * H - rr, nx * H + rr, ny * H + rr], fill=255)
        x, y, a, wd = nx, ny, a + r.normal(0, .02), wd * .94
        if i > 3:
            br(x, y, a + r.choice([-1, 1]) * r.uniform(.5, 1.05), h * r.uniform(.14, .26), wd * .42, 3)
    br(x, y, a, h * .25, wd * .8, 4)


def bosque_oscuro():
    """El universo es un bosque oscuro: cada civilización, un cazador en silencio."""
    img = grad([(0, col("050714")), (.5, col("0d1740")), (.8, col("1d3f78")), (1, col("122a50"))])
    band = np.exp(-((X - .86 - .30 * (Y - .4) + .08 * np.sin(Y * 5)) ** 2) / .030)
    n, n2, dust = noise(7, 5, 4), noise(6, 7, 5), noise(7, 6, 7)
    milky = band * (.30 + 1.1 * np.clip((n - .35) * 2, 0, 1)) * np.clip(1.25 - 1.9 * np.clip(dust - .48, 0, 1) * 4, .12, 1.2)
    up = np.clip(1.15 - Y, 0, 1)[..., None]
    img += milky[..., None] * up * (VIOLET * .55 + CYAN * .22 + ROSE * .16)
    img += (band ** 3 * np.clip(n2 - .35, 0, 1) * 1.1)[..., None] * up * (GOLD * .4 + ROSE * .4)
    dens = stars(2.6, 8)
    img += dens * up * (.45 + band[..., None] * .9)
    # capas de árboles, de lejos (niebla) a cerca (negro)
    layers = [(26, .80, .34, .006, "24508c", .86), (18, .86, .50, .010, "163463", .90), (11, .94, .72, .017, "0b1a38", .96)]
    for i, (cnt, base, h, w, c, gy) in enumerate(layers):
        im, d = canvas()
        for k in range(cnt):
            x = (k + .5 + rng.uniform(-.38, .38)) * A / cnt
            tree(d, x, base + .04, h * rng.uniform(.75, 1.15), w * rng.uniform(.8, 1.2), rng)
        ridge = gy - .035 + .03 * noise1(W, 6, 4)
        m = np.maximum(arr(im), step(0, .002, Y - ridge[None, :]))
        img = over(img, m, col(c))
        img += (np.exp(-((Y - gy) / .075) ** 2) * (.5 + noise(4, 4, 8)) * [.20, .13, .06][i])[..., None] * (CYAN * .55 + VIOLET * .45)
        if i == 1:   # el cazador: una única luz que no debería haberse encendido
            lx, ly = 1.135, .835
            q = np.hypot(X - lx, Y - ly)
            img = over(img, np.clip(np.exp(-q / .075) * .80, 0, 1), col("c9751f"))
            img = over(img, np.clip(np.exp(-q / .016) * 1.3, 0, 1), GOLD) + (np.exp(-(q / .005) ** 2))[..., None] * WHITE
    im, d = canvas()
    for x, h, w in ((.07, 1.25, .050), (.335, 1.05, .026), (1.40, 1.15, .036), (1.56, 1.3, .055)):
        tree(d, x, 1.05, h, w, rng)
    m = np.maximum(arr(im), step(0, .002, Y - (.965 + .03 * noise1(W, 7, 4))[None, :]))
    return over(img, m, col("03040b"))


def gota():
    """La gota: espejo perfecto atravesando la flota de la Tierra."""
    img = space(.45)
    # flota en formación: rejilla en perspectiva hacia un punto de fuga
    fl = np.zeros((H, W, 3), np.float32)
    vx, vy = .30, .36
    im, d = canvas(); gl, e = canvas()
    for row in range(26):
        for c in range(-30, 42):
            zf = 1 / (1 + row * .20)
            for lv in (0, 1):
                x, y = vx + (c * .085 + .02) * zf * 1.5, vy + (.30 + .20 * lv) * zf * 1.35
                if not (-.02 < x < A + .02 and y < 1.02): continue
                s = .0105 * zf
                d.polygon([((x - s * 1.3) * H, y * H), ((x + s * .9) * H, (y - s * .26) * H), ((x + s * 1.2) * H, y * H), ((x + s * .9) * H, (y + s * .26) * H)], fill=int(60 + 150 * zf))
                t = s * .25
                e.ellipse([(x + s * 1.25 - t) * H, (y - t) * H, (x + s * 1.25 + t) * H, (y + t) * H], fill=int(120 + 130 * zf))
    img += arr(im)[..., None] * col("8fa4d8") * .62
    g = arr(gl); img += (g + blur(g, .004) * 3)[..., None] * CYAN * .8
    # gota: sólido de revolución; eje inclinado
    cx, cy, L, th = 1.03, .50, .30, np.radians(-17)
    u = ((X - cx) * np.cos(th) + (Y - cy) * np.sin(th)) / L
    v = (-(X - cx) * np.sin(th) + (Y - cy) * np.cos(th)) / L
    s = np.linspace(-1.35, 1, 4000)                       # cola → cabeza redonda
    q = (s + 1.35) / 2.35
    prof = .50 * (q ** 1.75) * np.sqrt(np.clip(1 - q ** 5.5, 0, 1)) * 1.12
    # estela de destrucción: la trayectoria ya recorrida
    ue = np.clip(-u - 1.2, 0, None)
    trail = np.exp(-(v / (.010 + .012 * ue)) ** 2) * (u < -1.1) * np.exp(-ue / 2.4)
    img += (trail * .9)[..., None] * (CYAN * .5 + WHITE * .5) + (np.exp(-(v / .10) ** 2) * step(1.1, 1.9, -u) * np.exp(-ue / 1.7) * .16)[..., None] * CYAN
    for k in range(13):
        uu = -1.65 - k * .27 + rng.uniform(-.06, .06); vv = rng.normal(0, .035)
        ex, ey = cx + L * (uu * np.cos(th) - vv * np.sin(th)), cy + L * (uu * np.sin(th) + vv * np.cos(th))
        r = rng.uniform(.010, .022) * (1 + k * .05)
        dd = np.hypot(X - ex, Y - ey)
        puff = np.exp(-(dd / r) ** 2 * (1 + 1.6 * noise(4, 24, 16)))
        img += (puff * 1.2)[..., None] * GOLD + (np.exp(-dd / (r * 2.2)) * .42)[..., None] * RED + (np.exp(-(dd / (r * .45)) ** 2))[..., None] * WHITE
    R = np.interp(u, s, prof, left=0, right=0)
    dR = np.interp(u, s, np.gradient(prof, s), left=0, right=0)
    w = np.clip(v / np.maximum(R, 1e-5), -1, 1)
    nz = np.sqrt(1 - w * w)
    nn = np.sqrt(1 + dR ** 2)
    nu, nv, nzz = -dR / nn, w / nn, nz / nn
    nx, ny = nu * np.cos(th) - nv * np.sin(th), nu * np.sin(th) + nv * np.cos(th)
    rx, ry, rz = 2 * nzz * nx, 2 * nzz * ny, 2 * nzz * nzz - 1          # reflexión de la vista (0,0,1)
    # entorno reflejado: galaxia, horizonte de la flota y una estrella
    el = ry + .30 * rx
    env = np.zeros((H, W, 3), np.float32) + col("0a1130")
    env += (np.clip(-ry * .9 + .12, 0, 1) ** 1.7)[..., None] * (col("8f9cc8") * .62 + VIOLET * .12)
    env += (np.exp(-((el - .05) / .10) ** 2) * .85)[..., None] * (CYAN * .55 + WHITE * .45)
    env += (np.exp(-((el - .42) / .035) ** 2) * .40)[..., None] * CYAN
    env += (np.exp(-((el + .52) / .07) ** 2) * .55)[..., None] * (ROSE * .6 + VIOLET * .4)
    env += (np.clip(ry - .45, 0, 1) * .5)[..., None] * col("16306a")
    env += (np.exp(-((rx + .42) ** 2 + (ry + .62) ** 2) / .006) * 1.6)[..., None] * WHITE
    env += (np.exp(-np.clip(rx + .93, 0, None) / .05) * .5)[..., None] * GOLD
    # la Vía Láctea y las estrellas, deformadas por la curvatura del espejo
    sky = space(1.5)
    sky = np.stack([map_coordinates(sky[..., c], [(ry * .5 + .5) * (H - 1), (rx * .5 + .5) * (W - 1)], order=1, mode="nearest") for c in range(3)], -1)
    env += sky * 1.1
    fres = (1 - nzz) ** 3
    env = env * (.82 + .35 * fres[..., None]) + fres[..., None] * CYAN * .30
    dist = R - np.abs(v)
    m = step(0, .006, dist) * (u > -1.349) * (u < .9995)
    halo = blur(m, .022)
    img += (halo * .34)[..., None] * CYAN
    return over(img, m, env)


def bidimensional():
    """El fin de la muerte: el sistema solar cae en un plano y se vuelve pintura."""
    # campo de flujo: remolinos alrededor de cada astro
    bodies = [(.36, .60, .235, ["fff0b8", "ffc857", "ff8a3d", "e0473d", "7d1f4a"], 1), (.83, .27, .052, ["d8dcff", "9aa0c8", "5a608c"], -1), (.93, .70, .085, ["bff6ff", "3ee8ff", "2a6fd0", "1a2f7a"], 1),
              (1.24, .42, .135, ["ffe0b0", "d99a66", "a85a4a", "5e2a52"], -1), (1.46, .80, .072, ["ffe9a8", "c9a45c", "6b4a6b"], 1), (1.47, .13, .045, ["b8fff0", "5effa8", "1f7a8a"], -1), (.73, .90, .030, ["ff9a7a", "ff4a3d", "7a1f3a"], -1), (.62, .12, .022, ["ffffff", "a89cff", "4a3aa8"], 1)]
    gx, gy = np.ones((H, W), np.float32) * .55, .30 * np.sin(X * 4.2 + 1) + .18 * np.cos(Y * 7)
    for x, y, r, _, s in bodies:
        dx, dy = X - x, Y - y
        d = np.hypot(dx, dy) + 1e-4
        k = s * 2.6 * np.exp(-np.clip(d - r, 0, None) / (r * .85 + .02))
        gx += -dy / d * k; gy += dx / d * k
    mag = np.hypot(gx, gy) + 1e-5
    gx, gy = gx / mag, gy / mag
    # LIC: pinceladas que siguen el flujo
    tex = gaussian_filter(rng.random((H, W)).astype(np.float32), 2.2)
    tex = (tex - tex.mean()) / tex.std()
    hue = noise(5, 5, 3); hue2 = noise(4, 3, 3)
    acc, ah, yy, xx = tex.copy(), hue.copy(), Y * H - .5, X * H - .5
    for sg in (1, -1):
        py, px = yy.copy(), xx.copy()
        for _ in range(22):
            c = [py, px]
            vx = map_coordinates(gx, c, order=0, mode="nearest"); vyy = map_coordinates(gy, c, order=0, mode="nearest")
            px += sg * vx * 3.2; py += sg * vyy * 3.2
            acc += map_coordinates(tex, [py, px], order=1, mode="reflect"); ah += map_coordinates(hue, [py, px], order=1, mode="nearest")
    acc = (acc - acc.mean()) / acc.std(); ah /= 45
    t = np.clip((ah - .30) * 2.0 + acc * .11, 0, 1.25)
    ramp = [col(c) for c in ("070a1e", "101c4e", "1f3f9a", "3a5fd0", "5a4ad0", "58c8e8", "e8c98a")]
    pos = [0, .25, .45, .64, .82, 1.0, 1.25]
    img = np.stack([np.interp(t, pos, [c[i] for c in ramp]) for i in range(3)], -1).astype(np.float32)
    img *= (.62 + .13 * acc)[..., None]
    # cada astro: corte transversal con anillos, como un tronco
    wob = noise(5, 9, 6) - .5
    for x, y, r, cs, s in bodies:
        d = np.hypot(X - x, Y - y) * (1 + .10 * wob)
        q = d / r
        halo = np.exp(-np.clip(q - 1, 0, None) / .42)
        c0 = col(cs[1])
        img = img * (1 - .30 * halo[..., None]) + (halo * .42 * (.75 + .25 * acc))[..., None] * c0
        rings = .5 + .5 * np.sin(q * r * 520 + wob * 16)
        pal = np.stack([np.interp(q, np.linspace(0, 1, len(cs)), [col(c)[i] for c in cs]) for i in range(3)], -1)
        body = pal * (.80 + .22 * rings + .07 * acc)[..., None]
        for k in np.linspace(.25, .92, 5):
            body *= (1 - .42 * np.exp(-((q - k) / .012) ** 2))[..., None]
        m = 1 - step(.985, 1.0, q)
        img = over(img, m, body)
        edge = np.exp(-((q - 1) * r / .0022) ** 2)
        img += (edge * .65)[..., None] * (c0 * .6 + WHITE * .4)
    # anillos de Saturno, también planos
    x, y, r = bodies[4][:3]
    d = np.hypot(X - x, Y - y) / r
    for k, a in ((1.28, .55), (1.40, .75), (1.52, .5), (1.66, .3)):
        img += (np.exp(-((d - k) / .022) ** 2) * a * .6)[..., None] * col("ffe0a0")
    return img


img = {"tres-soles": tres_soles, "sofon": sofon, "costa-roja": costa_roja, "bosque-oscuro": bosque_oscuro, "gota": gota, "bidimensional": bidimensional}[scene]()
# resplandor, viñeta y grano
img = np.clip(img, 0, 4)
img += blur(np.clip(img - .85, 0, 1.5), .012) * .55
img *= (1 - .42 * (((X / A - .5) ** 2 + (Y - .5) ** 2) / .5))[..., None]
img = np.where(img > .8, .8 + .2 * np.tanh((img - .8) / .2), img)         # altas luces suaves
img = img.reshape(OH, 2, OW, 2, 3).mean((1, 3))
img += (rng.random((OH, OW, 1)) - .5) * .012
Image.fromarray((np.clip(img, 0, 1) * 255).astype(np.uint8)).save(out, optimize=True)
print("ok", out)
