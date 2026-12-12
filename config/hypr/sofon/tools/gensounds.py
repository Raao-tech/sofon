#!/usr/bin/env python3
"""SOFON - efectos de sonido de 8 bits (WAV mono, 8 bits, 22 kHz). Uso: gensounds.py <carpeta>"""
import sys
import wave
import numpy as np

SR = 22050
rng = np.random.default_rng(3)


def hz(n):                       # nota MIDI → frecuencia
    return 440 * 2 ** ((np.asarray(n, float) - 69) / 12)


def env(n, attack=.003, curve=2.0, steps=16):
    """Volumen en escalones, como los chips antiguos."""
    e = np.linspace(1, 0, n) ** curve
    e = np.ceil(e * steps) / steps
    a, r = min(n, int(attack * SR)), min(n, int(.004 * SR))
    e[:a] *= np.linspace(0, 1, a); e[-r:] *= np.linspace(1, 0, r)
    return e


def tone(f0, f1, dur, kind="pulse", duty=.25, vol=1.0, curve=2.0, vib=0):
    n = int(dur * SR)
    f = np.geomspace(f0, f1, n)
    if vib:
        f = f * (1 + vib * np.sign(np.sin(2 * np.pi * 14 * np.arange(n) / SR)))
    p = np.cumsum(f) / SR % 1
    if kind == "pulse":
        w = np.where(p < duty, 1.0, -1.0); w = w - w.mean()
    elif kind == "tri":
        w = np.round((4 * np.abs(p - .5) - 1) * 8) / 8
    else:                        # ruido: registro que cambia a la frecuencia f
        k = np.floor(np.cumsum(f) / SR).astype(int)
        w = rng.choice([-1.0, 1.0], k[-1] + 1)[k]
    return w * env(n, curve=curve) * vol


def seq(notes, step, **kw):
    return np.concatenate([tone(hz(a), hz(a), step, **kw) for a in notes])


def mix(*parts):                 # (retraso en s, onda)
    n = max(int(d * SR) + len(w) for d, w in parts)
    o = np.zeros(n)
    for d, w in parts:
        i = int(d * SR); o[i:i + len(w)] += w
    return o


def echo(w, delay=.09, gain=.35, times=3):
    return mix((0, w), *[(delay * k, w * gain ** k) for k in range(1, times + 1)])


S = {
    # nombre: (onda, nivel máximo)
    "inicio":      (echo(mix((0, seq([57, 64, 69, 71, 76], .085, curve=.8)), (0, tone(55, 110, .45, "tri", vol=.9)), (.43, tone(hz(81), hz(81), .45, vib=.006))), .12), .60),
    "apagado":     (mix((0, seq([76, 71, 69, 64], .085, curve=.8)), (.30, tone(220, 40, .38, "tri", vol=1.2))), .55),
    "sector":      (mix((0, tone(330, 620, .055, "tri")), (.02, tone(5000, 9000, .035, "noise", vol=.18))), .26),
    "consola":     (tone(180, 720, .11, "pulse", .125), .24),
    "menu":        (seq([76, 83], .042, duty=.125, curve=1), .26),
    "aviso":       (echo(seq([81, 88], .07, duty=.5), .10, .3, 2), .36),
    "alerta":      (np.concatenate([seq([84, 78], .10, duty=.5, curve=.6)] * 3), .50),
    "captura":     (mix((0, tone(9000, 3000, .05, "noise")), (.05, tone(1400, 2600, .07, duty=.125, vol=.7))), .36),
    "encender":    (seq([69, 76, 81], .05, duty=.25, curve=1), .34),
    "apagar":      (seq([81, 76, 69], .05, duty=.25, curve=1), .34),
    "tic":         (tone(1250, 1250, .022, duty=.5), .20),
    "foco-inicio": (mix((0, tone(70, 520, .60, "tri", curve=.7)), (0, tone(600, 7000, .60, "noise", vol=.28, curve=.8)), (.55, tone(hz(81), hz(81), .22, vol=.7))), .50),
    "foco-fin":    (echo(np.concatenate([seq([72, 76, 79], .09, duty=.5, curve=.8), tone(hz(84), hz(84), .16, duty=.5), seq([79], .09, duty=.5), tone(hz(84), hz(84), .45, duty=.5, vib=.006)]), .13, .3, 2), .62),
    "bloqueo":     (mix((0, tone(520, 90, .22, "tri")), (.20, tone(1800, 500, .05, "noise", vol=.6))), .42),
    "salto":       (mix((0, tone(140, 1500, .28, duty=.125, curve=.8)), (0, tone(800, 9000, .34, "noise", vol=.35))), .34),
    "error":       (mix((0, tone(150, 140, .12, duty=.5, curve=.5)), (.15, tone(110, 95, .22, duty=.5, curve=.8))), .45),
}

for name, (w, level) in S.items():
    w = w / np.abs(w).max() * level
    with wave.open(f"{sys.argv[1]}/{name}.wav", "wb") as f:
        f.setnchannels(1); f.setsampwidth(1); f.setframerate(SR)
        f.writeframes(np.clip(np.round(w * 127 + 128), 0, 255).astype(np.uint8).tobytes())
