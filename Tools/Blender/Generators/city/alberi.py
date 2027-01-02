"""Alberi con foglie vere: nucleo pieno, sopra foglie singole che rompono la sagoma. Stesso nome e stesso posto di quelli che sostituiscono."""
import math as m, random
import numpy as np
from props import prop, Mesh, limb
from kit import TAU


def foglia(M, p, up, side, L, W, mat, fold=.25):
    """Una foglia a due facce: base, due spalle, punta; piegata lungo la nervatura."""
    p, up, side = (np.array(q, float) for q in (p, up, side)); n = np.cross(side, up); n /= np.linalg.norm(n) or 1
    b, t = p, p + up * L; c = p + up * L * .45; l, r = c - side * W + n * W * fold, c + side * W + n * W * fold
    v = [tuple(q) for q in (b, l, t, r)]; M.add(v + v, [(0, 1, 2), (0, 2, 3), (6, 5, 4), (7, 6, 4)], mat, False, orient=False)


def chioma(M, blobs, core, tones, n, L, W, seed, grow=.86, drop=.35):
    """blobs: (centro, raggi). Nucleo di palle scure, poi n foglie sparse fuori, chiare dove prendono luce."""
    r = random.Random(seed); B = [(np.array(c, float), np.array(s if hasattr(s, '__len__') else (s, s * .84, s), float)) for c, s in blobs]
    for i, (c, s) in enumerate(B):
        M.ball(tuple(c), tuple(s * grow), core, 12, 8, .14, seed + i * 3)
    y0, y1 = min(c[1] - s[1] for c, s in B), max(c[1] + s[1] for c, s in B); w = [float(s[0] * s[2]) for _, s in B]; made = guard = 0
    while made < n and guard < n * 30:
        guard += 1; c, s = r.choices(B, w)[0]; a, h = r.uniform(0, TAU), r.uniform(-.8, 1); q = m.sqrt(1 - h * h); d = np.array((q * m.cos(a), h, q * m.sin(a))); p = c + d * s * .9
        if any(np.sum(((p - c2) / (s2 * .84)) ** 2) < 1 for c2, s2 in B if c2 is not c):
            continue
        nrm = d / s; nrm /= np.linalg.norm(nrm); tan = np.cross(nrm, (0, 1, 0)); tan = tan / (np.linalg.norm(tan) or 1); k = r.uniform(-.9, .9); side = tan * m.cos(k) + np.cross(nrm, tan) * m.sin(k); up = np.cross(side, nrm); up = up if up[1] < 0 or r.random() < .35 else -up
        up = up * .75 + nrm * .62 + np.array((0, -drop, 0)); up /= np.linalg.norm(up); side = np.cross(up, nrm); side /= np.linalg.norm(side) or 1
        t = (p[1] - y0) / (y1 - y0) + r.uniform(-.22, .22); tone = tones[0] if t < .42 else tones[1] if t < .78 else tones[2]; e = r.uniform(.75, 1.25); foglia(M, p, up, side, L * e, W * e, tone); made += 1


def tronco(M, h, w, lean, seed, forks):
    r = random.Random(seed); limb(M, [(0, -.05, 0), (lean * .3, h * .35, .03), (lean * .7, h * .7, -.02), (lean, h, 0)], w, w * .55, n=11)
    for k in range(5):      # radici
        a = k * TAU / 5 + .4; M.tube([(w * .5 * m.cos(a), .32, w * .5 * m.sin(a)), (w * 1.1 * m.cos(a), .08, w * 1.1 * m.sin(a)), (w * 1.7 * m.cos(a), -.03, w * 1.7 * m.sin(a))], w * .3, 'Bark', 7)
    for i, (x, y, z) in enumerate(forks):
        limb(M, [(lean * .8, h * .8, 0), (lean + (x - lean) * .5, h + (y - h) * .4, z * .5), (x, y, z)], w * .42, w * .16, n=7)
    M.solid((0, 1, 0), (.42, 2, .42))


def latifoglia(name, h, spread, seed, tones, n=430, w=.2):
    """Albero da viale: tronco che si apre in rami, chioma a cinque-sei masse staccate."""
    M = Mesh(name); r = random.Random(seed); forks, blobs = [], []
    for i in range(5):
        a = i * TAU / 5 + seed; q = spread * r.uniform(.5, .62); y = h * r.uniform(.6, .72); forks.append((q * m.cos(a), y, q * m.sin(a))); s = spread * r.uniform(.46, .56); blobs.append(((q * m.cos(a), y + s * .2, q * m.sin(a)), (s, s * .8, s)))
    for i in range(3):
        a = i * TAU / 3 + seed + .6; s = spread * r.uniform(.42, .5); blobs.append(((spread * .3 * m.cos(a), h * .84 + s * .1 * i, spread * .3 * m.sin(a)), (s, s * .82, s)))
    blobs.append(((0, h * .7, 0), (spread * .6, spread * .5, spread * .6))); tronco(M, h * .46, w, r.uniform(-.15, .15), seed, forks); chioma(M, blobs, tones[0], tones, n, .34, .115, seed); return M


@prop
def TreeA(): return latifoglia('TreeA', 6, 2.15, 1, ('Leaf0', 'Leaf0', 'Leaf1'))


@prop
def TreeB(): return latifoglia('TreeB', 7.2, 2.3, 5, ('Leaf2', 'Leaf0', 'Leaf1'), 480, .23)


@prop
def TreeC(): return latifoglia('TreeC', 4.8, 1.75, 9, ('Leaf3', 'Leaf3', 'Leaf4'), 360, .17)


@prop
def TreeSalice():
    """Salice piangente: cupola ariosa e rami sottili che cadono, con le foglie strette a coppie."""
    r = random.Random(13); M = Mesh('TreeSalice'); limb(M, [(0, -.05, 0), (.14, 1.1, .05), (.04, 2.3, 0), (.18, 3.3, .1)], .34, .2, n=12)
    for k in range(5):
        a = k * TAU / 5; M.tube([(.17 * m.cos(a), .3, .17 * m.sin(a)), (.38 * m.cos(a), .07, .38 * m.sin(a)), (.58 * m.cos(a), -.03, .58 * m.sin(a))], .1, 'Bark', 7)
    for i in range(8):
        a = i * TAU / 8; limb(M, [(.12, 2.7, .05), (.9 * m.cos(a), 3.9, .9 * m.sin(a)), (1.7 * m.cos(a), 4.2, 1.7 * m.sin(a))], .1, .03, n=7)
    B = [((1.05 * m.cos(a), 4.2, 1.05 * m.sin(a)), (.85, .5, .85)) for a in [k * TAU / 6 for k in range(6)]] + [((0, 4.55, 0), (1.1, .6, 1.1))]; chioma(M, B, 'Leaf0', ('Leaf0', 'Birchleaf', 'Leaf1'), 190, .3, .075, 4, .95, .8)
    for i in range(62):
        a = i * 2.39996; q = 1.0 + 1.15 * ((i + .5) / 62) ** .5; top = 4.5 - .2 * q * q * .6; end = r.uniform(.75, 1.9); out = .34; n = 9
        P = [np.array(((q + out * m.sin(u * 1.5)) * m.cos(a + .05 * m.sin(u * 7)), top - (top - end) * u ** 1.1, (q + out * m.sin(u * 1.5)) * m.sin(a + .05 * m.sin(u * 7)))) for u in np.linspace(0, 1, n)]
        M.tube([tuple(p) for p in P[::2]], .012, 'Vine', 4); s0 = np.array((-m.sin(a), 0, m.cos(a))); tone = ('Leaf1', 'Birchleaf', 'Leaf0')[i % 3]
        for k in range(1, n):
            for s in (-1, 1):
                up = s0 * s * .55 + np.array((0, -.85, 0)) + np.array((m.cos(a), 0, m.sin(a))) * .15 * s; up /= np.linalg.norm(up); side = np.array((m.cos(a), 0, m.sin(a))); foglia(M, P[k], up, side * .5 + s0 * .8, .38 * (1.1 - .05 * k), .055, tone)
    M.solid((0, 1, 0), (.5, 2, .5)); return M


@prop
def Palm():
    """Palma in vaso: fusto ad anelli, fronde arcuate con le foglioline, vaso chiaro moderno."""
    M = Mesh('Palm'); M.lathe((0, 0, 0), [(.19, 0), (.27, .05), (.28, .36), (.265, .4), (.23, .4), (.22, .34)], 'Avorio', 28); M.lathe((0, .0, 0), [(.2, .0), (.285, .03), (.285, .07), (.2, .075)], 'Ottone', 28); M.cyl((0, .33, 0), (0, .35, 0), .225, 'Soil', n=22)
    for i in range(11):
        y = .34 + i * .088; x = .035 * m.sin(i * .22); M.lathe((x, y, 0), [(.058 - .0015 * i, 0), (.07 - .0018 * i, .05), (.054 - .0015 * i, .095)], 'Bark', 12)
    for i in range(10):
        a = i * 2.39996; rise, far = (.5, .62) if i < 4 else (.3, .8) if i < 8 else (.08, .78); o = np.array((.03, 1.3, 0)); d = np.array((m.cos(a), 0, m.sin(a))); s0 = np.array((-m.sin(a), 0, m.cos(a)))
        pt = lambda u: o + d * far * u + np.array((0, rise * m.sin(u * 2.2) - .62 * u * u, 0)); M.tube([tuple(pt(u)) for u in np.linspace(0, 1, 7)], .011, 'Vine', 5)
        for k in range(1, 12):
            u = k / 11.5; p = pt(u); t = pt(u + .03) - p; t /= np.linalg.norm(t); L = .3 * m.sin(m.pi * (.16 + .8 * u)) + .05
            for s in (-1, 1):
                up = s0 * s * .8 + t * .55 + np.array((0, -.28, 0)); up /= np.linalg.norm(up); foglia(M, p, up, t, L, .026, 'Leaf0' if (k + i) % 3 else 'Leaf1', .5)
    M.solid((0, .4, 0), (.5, .8, .5)); return M
