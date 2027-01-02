"""La gente di HUSTLE 0.17: stile "Tutto Cappotto". Pezzi intercambiabili montati da Outfit.cs sulle giunture di Puppet.cs.

Regola di casa: nessuno ha la bocca. La coprono bavero, sciarpa, pelliccia; parlano gli occhi pesanti e le mani grandi.
Busto e testa si disegnano in misure "da tavolo" (fronte -z, spalla 1.2) e si portano nel gioco girati e scalati a .95.
Braccia e gambe sono gia' in misure di gioco, centrate in x=0, lato destro.
"""
import math as m
import random
import numpy as np
from kit import Mesh, TAU
from people import organic

K = .95
FIXED = dict(Eye='F3EDE0', Ink='17120F', GoldTrim='D8A840', Steel1='8C9094', Lens='101216', Amber='7A4A1C', Leather='74502F', Black='1B181D', Ember='D8362A', Pale='E9DFC8', Reflex='E8ECE4', Hi='D2701E', Navy='26324A', Leaf1='3F6B45', Rouge='C97B86', Petal='9E2B25')
DYED = dict(Skin='D9A27C', Lid='B57F5E', Hair='241813', Cloth='B58A56', Collar='B58A56', Trim='5A3A26', Pants='26324A', Skirt='26324A', Shoe='1E1815', Under='E9DFC8', Hat='5A3A26', Band='5E1F2C', Apron='3F6B45', Palm='D9A27C')
UOVO = [(1.3, .1, .1), (1.4, .145, .14), (1.55, .15, .145), (1.66, .13, .13), (1.7, .09, .09)]
HEADS = [UOVO, [(1.3, .13, .12), (1.38, .18, .165), (1.47, .172, .16), (1.56, .152, .147), (1.66, .13, .13), (1.7, .09, .09)], [(1.3, .08, .08), (1.41, .11, .112), (1.5, .138, .134), (1.57, .151, .146), (1.66, .13, .13), (1.7, .09, .09)]]
TOP = 1.7


def hr(y, k=0, H=UOVO):
    return float(np.interp(y, [q[0] for q in H], [q[1 + k] for q in H]))


def C(y):
    ys = [.17, .55, .9, 1.15, 1.27, 1.36]
    return (float(np.interp(y, ys, [.3, .26, .235, .245, .2, .165])), float(np.interp(y, ys, [.255, .215, .185, .175, .15, .145])))


def fz(y, x=0):
    return -C(y)[1] * m.sqrt(max(.05, 1 - (x / C(y)[0]) ** 2))


def ring(x, y, z, rx, rz, n=22):
    return [(x + rx * m.cos(k * TAU / n), y, z + rz * m.sin(k * TAU / n)) for k in range(n + 1)]


def col(G, rows):
    a, b = rows[0], rows[-1]
    G.loft([ring(a[0], a[1], a[2], .001, .001)] + [ring(*q) for q in rows] + [ring(b[0], b[1], b[2], .001, .001)], 'x')


def limb(G, pts, r, n=6):
    for i in range(len(pts) - 1):
        for k in range(n + 1):
            t = k / n
            G.ball(tuple(pts[i][j] * (1 - t) + pts[i + 1][j] * t for j in range(3)), r[i] * (1 - t) + r[i + 1] * t, 'x', 14, 9)


def shell(G, y0, y1, gap, grow=.02, r=.02, dz=0., wob=0.):
    """Guscio attorno alla testa, aperto davanti: capelli, cappucci, foulard."""
    cap = y1 - TOP + .05   # la calotta si chiude davvero: anelli ad angolo costante fino in cima
    rows = [y0 + i * .02 for i in range(int((min(y1, TOP - .05) - y0) / .02) + 1)] + ([TOP - .05 + cap * m.sin(q * m.pi / 22) for q in range(12)] if cap > .03 else [])
    for y in rows:
        if y > TOP - .05 + cap * .9 and cap > .03:
            G.ball((0, y - .004, dz), (r * 1.6, r, r * 1.6), 'x', 9, 6)
        g = gap(y) if callable(gap) else gap
        k = m.sqrt(max(0, 1 - max(0, (y - TOP + .05) / max(.02, y1 - TOP + .055)) ** 2)) if y > TOP - .05 else 1
        q = max(1.44, min(y, TOP - .05))
        a, b = (hr(q) + grow) * k, (hr(q, 1) + grow) * k
        n = max(6, int(44 * max(a, .04) / .16))
        for j in range(n + 1):
            t = -m.pi / 2 + g + (TAU - 2 * g) * j / n
            e = 1 + wob * m.sin(y * 62 + 2 * m.sin(j * .9))
            G.ball((a * e * m.cos(t), y, b * e * m.sin(t) + dz), r, 'x', 7, 5)


def into(D, parts, f=lambda p: p):
    for M in parts:
        for s, name in enumerate(M.slots):
            pick = [i for i, q in enumerate(M.mat) if q == s]
            if not pick:
                continue
            used = sorted({v for i in pick for v in M.f[i]})
            ix = {v: k for k, v in enumerate(used)}
            D.add([f(M.v[v]) for v in used], [tuple(ix[v] for v in M.f[i]) for i in pick], name, [M.smooth[i] for i in pick], orient=False)
    return D


def table(p):
    return (-K * p[0], K * p[1], -K * p[2])


OUT = []


def torso(name, *builds, plain=None):
    """Pezzo di busto o testa: ogni build e' (materiale, funzione, triangoli[, voxel, soft])."""
    P = []
    for b in builds:
        mt, f, tris = b[:3]
        P.append(organic(name, f, tris, b[3] if len(b) > 3 else .011, b[4] if len(b) > 4 else 3, mt))
    if plain:
        q = Mesh('p'); plain(q); P.append(q)
    D = Mesh(name)
    into(D, P, table)
    OUT.append(D)
    return D


def member(name, *builds, plain=None):
    """Arto, gia' in misure di gioco."""
    P = [organic(name, f, tris, vox, 3, mt) for mt, f, tris, vox in builds]
    if plain:
        q = Mesh('p'); plain(q); P.append(q)
    D = Mesh(name)
    into(D, P)
    OUT.append(D)
    return D


def patch(M, grid, mt):
    M.sheet(grid, mt, True)
    M.sheet(grid if mt == 'Lid' else [[(x, y, z + .006) for x, y, z in r] for r in grid], mt, True, flip=True)


# ------------------------------------------------------------------ volto
NOSES = 7


def nose(G, k, H):
    z = -hr(1.52, 1, H)
    limb(G, *[([(0, 1.545, z + .005), (0, 1.5, z - .045), (0, 1.47, z - .05)], (.028, .044, .034)), ([(0, 1.52, z), (0, 1.505, z - .04)], (.045, .062)),
              ([(0, 1.6, z + .015), (0, 1.56, z - .045), (0, 1.49, z - .06), (0, 1.455, z - .045)], (.024, .036, .034, .02)), ([(0, 1.505, z), (0, 1.51, z - .02)], (.03, .031)),
              ([(0, 1.55, z + .01), (0, 1.52, z - .07), (0, 1.5, z - .125)], (.026, .032, .038)), ([(-.045, 1.495, z - .005), (0, 1.515, z - .03), (.045, 1.495, z - .005)], (.032, .042, .032)),
              ([(0, 1.53, z), (0, 1.5, z - .035), (0, 1.53, z - .08)], (.026, .034, .03))][k])


GAP, ER, EY = .06, .052, 1.575
EZ = -hr(EY, 1) * m.sqrt(1 - (GAP / hr(EY)) ** 2) + ER * .3
EF = EZ - ER * .85


def lid(M, x, low, bag=True):
    for lo, hi in ((1 - 2 * low, 1.0),) + (((-1.0, -.88),) if bag else ()):
        g = []
        for i in range(6 if hi == 1 else 3):
            h = lo + (hi - lo) * i / (5 if hi == 1 else 2)
            w = m.sqrt(max(0, 1 - h * h))
            tilt = (.1 if x < 0 else -.1) * ER * w * (1 - i / 5) * (0 if low > .9 else 1)
            g.append([(x + 1.09 * ER * w * m.cos(a), EY + 1.09 * ER * 1.1 * h + tilt * m.cos(a) * -1, EZ + 1.12 * .8 * ER * w * m.sin(a)) for a in [q * TAU / 16 for q in range(17)]])
        patch(M, g, 'Lid')
        M.tube(g[0 if hi == 1 else -1], ER * .075, 'Lid', 5)


def faces():
    for h, H in enumerate(HEADS):
        for k in range(NOSES):
            def head(G):
                col(G, [(0, y, 0, a, b) for y, a, b in H])
                nose(G, k, H)
                for s in (-1, 1):
                    G.ball((s * (hr(1.53, 0, H) + .012), 1.53, .01), (.024, .045, .032), 'x', 12, 8)

            def white(M):
                for s in (-1, 1):
                    M.ball((s * GAP, EY, EZ), (ER, ER * 1.1, ER * .8), 'Eye', 16, 10)
            torso(f'Head{h}{k}', ('Skin', head, 1150, .0095, 3), plain=white)
    # pupille: ruotano attorno a Puppet.Eyes
    torso('Pupils', plain=lambda M: [M.ball((s * GAP, EY - .002, EZ - ER * .7), (ER * .36, ER * .41, ER * .2), 'Ink', 12, 8) for s in (-1, 1)])
    for i, low in enumerate((.38, .1, .24, .3, .5)):
        torso(f'Lid{i}', plain=lambda M: lid(M, -GAP, low))
    torso('Blink', plain=lambda M: [lid(M, s * GAP, .93, False) for s in (-1, 1)])
    y = EY + ER * 1.25
    torso('Brow', plain=lambda M: M.tube([(-GAP - .05, y, EF + .03), (-GAP, y + .012, EF + .008), (-GAP + .045, y + .002, EF + .012)], .0105, 'Hair', 7))
    def ciglia(M):   # riga dell'occhio e tre ciglia all'angolo di fuori: stanno bene con ogni palpebra
        for s in (-1, 1):
            arc = [(s * GAP + 1.13 * ER * m.cos(a), EY + .2 * ER + 1.02 * ER * m.sin(a), EZ - .8 * ER * m.sqrt(max(.04, 1 - m.cos(a) ** 2)) - .006) for a in np.linspace(.12, m.pi - .12, 11)]; M.tube(arc, .0052, 'Ink', 5)
            for d, l in ((.25, .03), (.55, .034), (.9, .03)):
                c, k = m.cos(d), m.sin(d); p = (s * (GAP + 1.13 * ER * c), EY + .2 * ER + 1.02 * ER * k, EZ - .55 * ER * k - .01); M.tube([p, (p[0] + s * l * .75, p[1] + l * .55, p[2] - .008), (p[0] + s * l * 1.15, p[1] + l * 1.15, p[2] - .006)], .0042, 'Ink', 4)
    torso('Lashes', plain=ciglia)
    torso('Cheeks', plain=lambda M: [M.ball((s * (GAP + .035), 1.5, -hr(1.5, 1) * .8), (.026, .018, .02), 'Rouge', 10, 7) for s in (-1, 1)])
    z = -hr(1.46, 1) - .03
    torso('Moustache', ('Hair', lambda G: [limb(G, [(0, 1.474, z), (s * .05, 1.46, z + .006), (s * .1, 1.472, z + .025), (s * .135, 1.512, z + .035)], (.02, .024, .016, .006)) for s in (-1, 1)], 420, .008, 2))
    torso('Walrus', ('Hair', lambda G: [limb(G, [(0, 1.47, z), (s * .055, 1.452, z + .006), (s * .095, 1.41, z + .02)], (.03, .034, .02)) for s in (-1, 1)], 380, .008, 2))
    torso('Pencil', ('Hair', lambda G: limb(G, [(-.045, 1.474, z + .012), (0, 1.482, z + .006), (.045, 1.474, z + .012)], (.009, .011, .009)), 160, .005, 1))

    def beard(G):
        for y in np.arange(1.33, 1.5, .02):
            for a in np.linspace(-m.pi - .1, .1, 30):
                if y < 1.45 or abs(m.cos(a)) > .75:
                    G.ball(((hr(max(1.4, y)) + .014) * m.cos(a), y, (hr(max(1.4, y), 1) + .016) * m.sin(a)), .024, 'x', 7, 5)
    torso('Beard', ('Hair', beard, 800, .009, 2))
    # occhiali
    def specs(kind):
        R = ER * 1.28
        e = .5 if kind in ('neri', 'quadri') else 1
        rim = 'GoldTrim' if kind in ('tondi', 'goccia') else 'Black'

        def b(M):
            for s in (-1, 1):
                pts = [(s * GAP + R * m.copysign(abs(m.cos(a)) ** e, m.cos(a)) * (1 if kind == 'tondi' else 1.06), EY + R * m.copysign(abs(m.sin(a)) ** e, m.sin(a)) * (.82 if kind == 'neri' else 1), 0) for a in np.linspace(0, TAU, 25)]
                pts = [(x, yy, EF - .014 + abs(x) * .12) for x, yy, _ in pts]
                M.tube(pts, .0065, rim, 5)
                if kind in ('neri', 'goccia'):
                    M.box((s * GAP, EY, EF - .012 + GAP * .12), (R * 1.95, R * (1.45 if kind == 'neri' else 1.75), .018), 'Lens' if kind == 'neri' else 'Amber', .008)
                M.tube([(s * (GAP + R * 1.02), EY + .012, EF - .002), (s * (hr(EY) + .02), EY + .012, EF + .07), (s * (hr(EY) + .016), EY, .01)], .006, rim, 5)
            M.tube([(-.02, EY + .012, EF - .012), (0, EY + .02, EF - .018), (.02, EY + .012, EF - .012)], .0065, rim, 5)
        return b
    for n, k in (('Glasses', 'tondi'), ('Square', 'quadri'), ('Shades', 'neri'), ('Aviator', 'goccia')):
        torso(n, plain=specs(k))
    torso('Monocle', plain=lambda M: (M.cyl((GAP, EY, EF - .02), (GAP, EY, EF - .08), .036, 'Black', n=18, r2=.046), M.cyl((GAP, EY, EF - .08), (GAP, EY, EF - .083), .036, 'Steel1', n=16)))
    torso('Earrings', plain=lambda M: [M.ball((s * (hr(1.48) + .03), 1.462, .01), .022, 'GoldTrim', 10, 8) for s in (-1, 1)])
    torso('Cigar', plain=lambda M: (M.cyl((.05, 1.478, -hr(1.45, 1) + .02), (.11, 1.466, -hr(1.45, 1) - .16), .017, 'Leather', n=10), M.ball((.11, 1.466, -hr(1.45, 1) - .162), .016, 'Ember', 9, 7)))

    def phones(M):
        q = hr(1.55) + .03
        M.tube([(q * m.cos(a), 1.56 + (TOP - 1.51) * m.sin(a), 0) for a in np.linspace(0, m.pi, 19)], .016, 'Black', 6)
        for s in (-1, 1):
            M.cyl((s * (q - .02), 1.55, 0), (s * (q + .035), 1.55, 0), .058, 'Band', n=18)
    torso('Headset', plain=phones)


# ------------------------------------------------------------------ capelli e cappelli
def hair():
    line = TOP - .1
    short = lambda y: 1.72 - 1.0 * min(1, max(0, (y - line + .02) / .1))
    fringe = lambda y: .95 - .85 * min(1, max(0, (y - line - .005) / .03))

    def cut(G, y0=1.5):
        shell(G, y0, TOP + .045, short, .016, .021)

    def riga(G):
        cut(G); limb(G, [(-.09, TOP, -.09), (0, TOP + .03, -.1), (.1, TOP - .03, -.085)], (.03, .038, .026))

    def curls(R, q):
        def f(G):
            r = random.Random(7)
            for i in range(150):
                y = 1.5 + (TOP + .02 - 1.5) * (i / 150) ** .75; a = i * 2.4
                k = m.sqrt(max(.02, 1 - max(0, (y - TOP + .07) / .1) ** 2)); s = m.sin(a)
                if s < -.35 and y < line + .03:
                    continue
                yy = min(y, TOP - .05)
                G.ball(((hr(yy) + q) * k * m.cos(a), y + q * .6, (hr(yy, 1) + q) * k * s), R * r.uniform(.8, 1.15), 'x', 8, 6)
        return f

    def ponytail(G):
        cut(G); limb(G, [(0, TOP - .02, .15), (0, TOP - .02, .23), (.02, 1.45, .27), (0, 1.3, .24)], (.035, .055, .05, .018))

    def braid(G):
        cut(G)
        for i in range(8):
            G.ball((.03 * (i % 2 * 2 - 1) * .6, TOP - .1 - i * .06, .175 + .02 * m.sin(i * .5)), (.045 - i * .002, .042, .04), 'x', 10, 7)
        limb(G, [(0, 1.14, .19), (0, 1.07, .19)], (.022, .032))
    H = [('Crop', riga, 900), ('LongHair', lambda G: (shell(G, 1.36, TOP + .05, fringe, .03, .026), [limb(G, [(x, 1.42, .13), (x * 1.15, 1.18, .19)], (.055, .035)) for x in (-.12, -.06, 0, .06, .12)]), 1200),
         ('Bun', lambda G: (cut(G), G.ball((0, TOP + .085, .03), (.085, .075, .085), 'x', 18, 12)), 900), ('Curly', curls(.042, .03), 1300), ('Afro', curls(.075, .06), 1300),
         ('Mohawk', lambda G: [G.ball((0, TOP + .05 * m.sin(i / 11 * 3.1) - (0 if i < 8 else (i - 8) * .035), -.1 + i * .024), (.024, .075, .03), 'x', 10, 7) for i in range(12)], 420),
         ('Ponytail', ponytail, 1000), ('Thinning', lambda G: shell(G, 1.47, 1.58, 1.35, .014, .026), 600), ('Bob', lambda G: shell(G, 1.36, TOP + .05, fringe, .03, .026), 1100),
         ('Waves', lambda G: (shell(G, 1.32, TOP + .06, lambda y: 1.05 - .75 * min(1, max(0, (y - line - .01) / .05)), .036, .032, .01, .1), limb(G, [(-.12, TOP - .03, -.08), (-.02, TOP + .04, -.1), (.11, TOP - .01, -.09)], (.04, .05, .04))), 1300),
         ('Braid', braid, 1100), ('Quiff', lambda G: (cut(G), limb(G, [(-.09, TOP, -.08), (0, TOP + .06, -.1), (.09, TOP + .02, -.08)], (.045, .062, .045))), 900),
         ('Mullet', lambda G: (cut(G, 1.42), [limb(G, [(q, 1.42, .14), (q * 1.3, 1.24, .19)], (.05, .02)) for q in (-.09, -.03, .03, .09)]), 1000),
         ('Spikes', lambda G: [limb(G, [(.12 * m.cos(a) * q, TOP - .045 * q, .12 * m.sin(a) * q + .01), (.155 * m.cos(a) * q, TOP + .055, .15 * m.sin(a) * q + .035), (.2 * m.cos(a) * q + .02 * m.sin(a * 5), TOP + (.1 + .035 * m.sin(a * 3.7)) * (1.25 - q * .55), .19 * m.sin(a) * q + .07)], (.05, .034, .007)) for q, n in ((.4, 5), (1, 12)) for a in [k * TAU / n + q for k in range(n)]], 900)]
    for n, f, t in H:
        torso(n, ('Hair', f, t, .0095, 2))
    a_, b_, ty = hr(TOP - .08) + .012, hr(TOP - .08, 1) + .014, 1.634
    E = lambda G, rows: col(G, [(0, ty + y, 0, max(.01, a_ + g), max(.01, b_ + g)) for y, g in rows])
    L = lambda G, prof: G.lathe((0, ty, 0), prof, 'x', 34)
    low = lambda G: shell(G, 1.5, 1.625, 1.6, .012, .02)   # capelli corti che spuntano sotto

    def bandring(y=.038, g=.012, r=.016, mt='Band'):
        return lambda M: M.tube([((a_ + g) * m.cos(a), ty + y, (b_ + g) * m.sin(a)) for a in np.linspace(0, TAU, 31)], r, mt, 6)

    def peak(M, mt='Black'):
        v = [[(q * m.cos(a), ty + yy, q * m.sin(a)) for a in np.linspace(-2.55, -.6, 15)] for q, yy in ((b_ + .005, .012), (b_ + .1, -.03), (b_ + .096, -.04), (b_ + .004, -.006))]
        M.loft(v, mt)

    def hat(n, f, tris=800, under=True, plain=None, mt='Hat'):
        torso(n, (mt, f, tris, .0095, 2), *([('Hair', low, 420, .01, 2)] if under else []), plain=plain)
    hat('Fedora', lambda G: L(G, [(.001, 0), (a_ + .12, -.012), (a_ + .135, .004), (a_ + .12, .02), (a_ + .015, .022), (a_ + .012, .1), (a_ - .005, .17), (a_ - .05, .185), (.001, .15)]), 900, False, bandring())
    hat('Straw', lambda G: L(G, [(.001, 0), (a_ + .13, -.0), (a_ + .14, .008), (a_ + .13, .018), (a_ + .012, .02), (a_ + .012, .12), (a_ - .01, .13), (.001, .13)]), 800, True, bandring())
    hat('Bowler', lambda G: L(G, [(.001, 0), (a_ + .06, 0), (a_ + .075, .02), (a_ + .06, .025), (a_ + .012, .022), (a_ + .016, .1), (a_ - .012, .17), (a_ - .07, .215), (.001, .23)]), 800, True, bandring())
    hat('TopHat', lambda G: L(G, [(.001, 0), (a_ + .07, 0), (a_ + .085, .015), (a_ + .07, .024), (a_ + .008, .024), (a_, .2), (a_ + .02, .33), (.001, .335)]), 900, True, bandring())
    hat('FlatCap', lambda G: (G.ball((0, ty + .05, -.015), (a_ + .045, .062, b_ + .06), 'x', 26, 14), G.ball((0, ty + .012, -b_ - .035), (a_ * .8, .016, .065), 'x', 20, 9)), 700)
    hat('Beret', lambda G: (G.ball((.035, ty + .055, 0), (a_ + .06, .05, b_ + .055), 'x', 26, 14), G.ball((.035, ty + .11, 0), .016, 'x', 8, 6)), 600)
    hat('Beanie', lambda G: (E(G, [(-.03, .015), (.02, .018), (.03, .006), (.11, -.03), (.15, -.09)]), G.ball((0, ty + .175, .01), .036, 'x', 12, 8)), 700)
    hat('Cap', lambda G: (E(G, [(-.03, .012), (.05, .012), (.1, -.02), (.13, -.08)]), G.ball((0, ty + .0, -b_ - .05), (a_ * .84, .014, .085), 'x', 22, 9)), 700)
    hat('CookCap', lambda G: (E(G, [(-.01, .008), (.08, .008)]), [G.ball((.085 * m.cos(a), ty + .16, .085 * m.sin(a)), (.085, .09, .085), 'x', 14, 9) for a in np.linspace(0, TAU, 8)], G.ball((0, ty + .19, 0), (.12, .09, .12), 'x')), 900)
    hat('HardHat', lambda G: (E(G, [(0, .02), (.05, .024), (.11, -.01), (.16, -.08)]), L(G, [(.001, 0), (a_ + .05, -.006), (a_ + .055, .008), (.001, .02)]), limb(G, [(0, ty + .08, -b_ - .01), (0, ty + .165, 0), (0, ty + .08, b_ + .01)], (.02, .022, .02))), 900)
    hat('Bucket', lambda G: L(G, [(.001, -.02), (a_ + .085, -.045), (a_ + .09, -.03), (a_ + .015, .025), (a_ - .01, .13), (a_ - .04, .145), (.001, .145)]), 700)
    hat('Fez', lambda G: E(G, [(0, .006), (.1, 0)]), 500, True, lambda M: (bandring(.012, .008, .008, 'GoldTrim')(M), bandring(.09, .004, .008, 'GoldTrim')(M)))
    hat('Headband', lambda G: E(G, [(-.02, .02), (.03, .02)]), 500, False, None)
    into(OUT[-1], [organic('q', riga, 850, .0095, 2, 'Hair')], table)
    hat('PoliceCap', lambda G: col(G, [(0, ty, 0, a_ + .008, b_ + .008), (0, ty + .06, 0, a_ + .01, b_ + .01), (0, ty + .115, -.01, a_ + .07, b_ + .075), (0, ty + .15, 0, a_ + .055, b_ + .06), (0, ty + .165, .01, a_ - .03, b_ - .03)]), 900, True, lambda M: (bandring(.03, .012, .012)(M), peak(M), M.ball((0, ty + .085, -b_ - .055), (.032, .038, .014), 'GoldTrim', 12, 8)))
    torso('MaidCap', ('Hair', lambda G: (cut(G), G.ball((0, TOP + .085, .03), (.085, .075, .085), 'x', 18, 12)), 900, .0095, 2), ('Pale', lambda G: [G.ball((.12 * m.cos(a), ty + .085 + .03 * m.sin(a), -b_ * .6), (.03, .045, .02), 'x', 10, 7) for a in np.linspace(.15, m.pi - .15, 8)], 400, .0095, 2))
    # foulard annodato sotto il mento: la fronte resta scoperta, il collo e' pelle
    def scarfhead(G):
        shell(G, 1.36, TOP + .05, lambda y: 1.15 if y < TOP - .1 else 1.15 - .95 * min(1, (y - TOP + .1) / .08), .022, .02)
        w = .17
        for s in (-1, 1):
            limb(G, [(s * .13, 1.4, -.1), (s * .06, 1.33, -.17), (0, 1.315, -.185)], (.03, .026, .026))
            limb(G, [(0, 1.315, -.19), (s * .07, 1.26, -.2)], (.028, .018))
    torso('Kerchief', ('Collar', scarfhead, 1300, .0105, 2))
    w = .16

    def hood(G):
        col(G, [(0, 1.3, .01, w + .03, w + .02), (0, 1.45, 0, w + .012, w + .012)])
        shell(G, 1.36, TOP + .1, lambda y: .95 if y < TOP - .06 else .95 - .5 * min(1, (y - TOP + .06) / .12), .06, .026, .02)
    torso('HoodUp', ('Cloth', hood, 1500, .0105, 2))


# ------------------------------------------------------------------ colli: la firma
def necks():
    w = .16
    base = lambda G: col(G, [(0, 1.2, .012, .215, .155), (0, 1.27, .015, .198, .15), (0, 1.35, .015, .165, .146)])
    torso('Throat', ('Skin', lambda G: col(G, [(0, 1.18, .012, .13, .11), (0, 1.27, .008, .09, .086), (0, 1.37, 0, .088, .086)]), 260, .011, 2))

    def lapel(G):
        base(G)
        for k in range(84):
            a = -1.57 + .42 + k * (TAU - .84) / 83; h = .2 + .07 * m.cos(a - 1.57)
            for t in range(12):   # fitti: il bavero dietro e' piu' alto e non deve restare a fessure
                G.ball((.215 * (1 + .1 * t / 11) * m.cos(a), 1.3 + h * t / 11, .02 + .215 * .88 * (1 + .1 * t / 11) * m.sin(a)), .021, 'x', 7, 5)
    torso('NeckLapel', ('Collar', lapel, 1300, .0105, 2))

    def shirt(M):
        for s in (-1, 1):
            pts = [(s * .012, 1.235), (s * .1, 1.31), (s * .125, 1.245), (s * .07, 1.175)]
            M.prism(pts[::-s] if s < 0 else pts, -.172, -.15, 'Collar', 'z')
        M.loft([ring(0, y, .008, q, q * .95) for y, q in ((1.24, .125), (1.31, .11), (1.312, .1), (1.25, .1))], 'Collar', caps=False)
    torso('NeckShirt', plain=shirt)
    torso('NeckRoll', ('Collar', lambda G: (base(G), [col(G, [(0, y - .014, .01, w, w * .95), (0, y, .01, w + .018, w * .95 + .018), (0, y + .014, .01, w, w * .95)]) for y in np.arange(1.3, 1.47, .028)]), 1100, .0095, 2))
    torso('NeckBand', ('Collar', lambda G: (base(G), col(G, [(0, 1.3, .01, w + .02, w * .95 + .02), (0, 1.455, 0, w + .012, w * .95 + .014)])), 700, .0105, 2))

    def scarf(G):
        for k, (y, q) in enumerate(((1.31, .05), (1.375, .045), (1.43, .035))):
            limb(G, [((w + q) * m.cos(a), y + .018 * m.sin(a * 2 + k), .01 + (w + q) * .95 * m.sin(a)) for a in np.linspace(0, TAU, 20)], [.045] * 20)
        limb(G, [(.1, 1.33, fz(1.2) - .04), (.12, 1.15, fz(1.15) - .035), (.13, .88, fz(.88) - .035)], (.045, .05, .055))
    torso('Scarf', ('Collar', scarf, 1400, .0105, 2))

    def fur(G):
        r = random.Random(4)
        for k in range(120):
            a = k * 2.4; h = k / 120; q = w + .06 + .05 * m.sin(h * 3.1)
            G.ball((q * m.cos(a), 1.26 + h * .2, .01 + q * .95 * m.sin(a)), r.uniform(.035, .055), 'x', 8, 6)
    torso('Fur', ('Collar', fur, 1500, .0105, 1))

    def band(G):
        col(G, [(0, 1.31, .01, w + .02, w * .95 + .015), (0, 1.46, 0, w + .008, w * .95 + .012)])
        for q in (-.09, -.04, 0, .04, .09):
            limb(G, [(q, 1.36, -w - .01), (q * .3, 1.22, fz(1.22) - .025)], (.03, .012))
    torso('Bandana', ('Collar', band, 800, .0105, 2))

    def ruff(G):
        for k in range(26):
            a = k * TAU / 26; G.ball(((w + .06) * m.cos(a), 1.375 + .03 * (k % 2), .01 + (w + .06) * m.sin(a)), (.05, .035, .05), 'x', 10, 7)
        col(G, [(0, 1.29, .01, w + .05, w + .02), (0, 1.44, 0, w + .02, w + .015)])
    torso('Ruff', ('Collar', ruff, 1300, .0105, 1))

    def hoodd(G):   # cappuccio abbassato: bordo morbido e sacca dietro
        limb(G, [((.185 + .02 * m.sin(a)) * m.cos(a), 1.3 + .035 * m.sin(a), .02 + .185 * m.sin(a)) for a in np.linspace(-1.35, 4.49, 20)], [.045] * 20)
        G.ball((0, 1.27, .19), (.15, .1, .075), 'x', 20, 12)
    torso('HoodDown', ('Collar', hoodd, 1000, .0105, 3), plain=lambda M: [M.tube([(s * .05, 1.26, fz(1.25) - .01), (s * .055, 1.15, fz(1.15) - .005), (s * .052, 1.05, fz(1.05) - .004)], .008, 'Pale', 5) for s in (-1, 1)])


# ------------------------------------------------------------------ busto
def trunk():
    def body(lo):
        def f(G):
            ys = [lo, lo + .05] + [y for y in (.7, .85, 1.0, 1.15, 1.25) if y > lo + .08] + [1.285]
            col(G, [(0, y, 0 if y < .9 else .015, C(y)[0] * (.985 if y == lo else .8 if y == 1.285 else 1), C(y)[1] * (.985 if y == lo else .8 if y == 1.285 else 1)) for y in ys])
            for s in (-1, 1):
                G.ball((s * .2, 1.178, .008), (.106, .092, .092), 'x', 16, 10)
        return f
    torso('Torso', ('Cloth', body(.6), 1200, .012, 3))
    torso('TorsoCoat', ('Cloth', body(.7), 1200, .012, 3))
    front = lambda M, y0, y1, mt: M.tube([(0, y, fz(y) + (.012 if y > .9 else -.002)) for y in np.linspace(y0, y1, 9)], .007, mt, 5)
    dot = lambda M, x, y, mt, r=.02: M.ball((x, y, fz(y, x) + (.008 if y > .9 else 0)), (r, r, .013), mt, 11, 7)
    torso('CoatFront', plain=lambda M: (front(M, .72, 1.22, 'Trim'), [dot(M, s * .07, y, 'Trim', .022) for y in (.76, .95) for s in (-1, 1)]))
    torso('LongFront', plain=lambda M: (front(M, .72, 1.22, 'Trim'), [dot(M, .035, y, 'Trim', .018) for y in (.76, .9, 1.04, 1.17)]))
    torso('Zip', plain=lambda M: front(M, .62, 1.24, 'Steel1'))
    torso('Buttons', plain=lambda M: (front(M, .62, 1.22, 'Trim'), [dot(M, .032, y, 'Trim', .016) for y in (.68, .81, .94, 1.07, 1.18)]))
    torso('Livery', plain=lambda M: (front(M, .62, 1.22, 'GoldTrim'), [dot(M, s * .07, y, 'GoldTrim', .02) for y in (.7, .86, 1.02) for s in (-1, 1)], [M.ball((s * .235, 1.262, .02), (.068, .024, .062), 'GoldTrim', 14, 9) for s in (-1, 1)]))

    def lapels(M, under, trim, dots, hi):
        g = [[((-.085 + .17 * j / 6) * k, y, fz(y, (-.085 + .17 * j / 6) * k) - .012 + (.015 if y > .9 else 0)) for j in range(7)] for y, k in [(.86 + .4 * i / 8, .25 + .95 * i / 8) for i in range(9)]]
        patch(M, g, under)
        for s in (-1, 1):
            patch(M, [[(s * (.02 + .085 * t + q * (.035 + .045 * m.sin(t * 2.6))), .84 + .42 * t, fz(.84 + .42 * t, s * (.02 + .085 * t + q * .06)) - .018 + (.015 if .84 + .42 * t > .9 else 0)) for q in (0, .5, 1)] for t in np.linspace(0, 1, 9)], trim)
        for y in (.94, 1.02, 1.1):
            M.ball((0, y, fz(y) - .01), (.012, .012, .008), dots, 10, 7)
        for y in hi:
            M.ball((.04, y, fz(y)), (.016, .016, .01), 'GoldTrim', 10, 7)
    torso('Suit', plain=lambda M: (lapels(M, 'Under', 'Trim', 'Black', (.68, .78)), M.prism([(-.12 + .05 * a, 1.08 + .035 * b) for a, b in ((0, 0), (1, 0), (1, 1), (0, 1))], fz(1.1, .1) - .012, fz(1.1, .1) + .02, 'Under', 'z')))
    torso('Waistcoat', plain=lambda M: lapels(M, 'Under', 'Trim', 'GoldTrim', (.68, .77)))
    torso('Tie', plain=lambda M: M.prism([(-.02, 1.255), (.02, 1.255), (.04, .92), (0, .87), (-.04, .92)], fz(1.05) - .022, fz(1.05) - .002, 'Band', 'z'))
    zc = fz(1.27) - .02
    torso('BowTie', plain=lambda M: ([M.ball((s * .055, 1.27, zc), (.055, .036, .024), 'Band', 14, 9) for s in (-1, 1)], M.ball((0, 1.27, zc - .01), .021, 'Band', 10, 8)))

    def apron(M):
        for y0, y1, w0, w1 in ((.4, .82, .2, .19), (.82, 1.14, .12, .1)):
            patch(M, [[((w0 + (w1 - w0) * i / 8) * q, y0 + (y1 - y0) * i / 8, fz(y0 + (y1 - y0) * i / 8, (w0 + (w1 - w0) * i / 8) * q) - .02 + (.015 if y0 + (y1 - y0) * i / 8 > .9 else 0)) for q in np.linspace(-1, 1, 11)] for i in range(9)], 'Apron')
        M.tube([(C(.82)[0] * 1.035 * m.cos(a), .82, C(.82)[1] * 1.08 * m.sin(a)) for a in np.linspace(0, TAU, 37)], .012, 'Apron', 6)
        for s in (-1, 1):
            M.tube([(s * .1, 1.13, fz(1.13, .1) - .006), (s * .125, 1.22, fz(1.22, .12) - .004), (s * .14, 1.29, -.06), (s * .13, 1.31, .05)], .012, 'Apron', 6)
        M.box((0, .62, fz(.62) - .03), (.2, .13, .012), 'Apron', .006)
    torso('Apron', plain=apron)
    skirt = lambda G: col(G, [(0, .36, 0, .27, .235), (0, .4, 0, .275, .24), (0, .6, 0, .235, .195), (0, .68, 0, .2, .165)])
    torso('Skirt', ('Skirt', skirt, 600, .012, 3))
    torso('DressSkirt', ('Cloth', lambda G: col(G, [(0, .3, 0, .295, .26), (0, .34, 0, .3, .262), (0, .55, 0, .262, .218), (0, .66, 0, .22, .18)]), 700, .012, 3))

    def tail(G):
        col(G, [(0, .17, 0, .297, .252), (0, .22, 0, .302, .256), (0, .4, 0, C(.4)[0], C(.4)[1]), (0, .6, 0, C(.6)[0], C(.6)[1]), (0, .74, 0, C(.74)[0], C(.74)[1]), (0, .82, 0, .19, .15)])
    line = lambda M: M.tube([(0, y, -.004 + fz(y)) for y in np.linspace(.2, .72, 8)], .007, 'Trim', 5)
    torso('TailD', ('Cloth', tail, 1000, .012, 3), plain=lambda M: (line(M), [M.ball((s * .07, .56, fz(.56, .07)), (.022, .022, .013), 'Trim', 11, 7) for s in (-1, 1)]))
    torso('TailS', ('Cloth', tail, 1000, .012, 3), plain=lambda M: (line(M), [M.ball((.035, y, fz(y)), (.018, .018, .013), 'Trim', 11, 7) for y in (.62, .48, .34)]))
    torso('Pockets', plain=lambda M: [M.box((s * .13, .74, fz(.74, .13) - .004), (.12, .1, .02), 'Trim', .008) for s in (-1, 1)])
    torso('ChestPockets', plain=lambda M: [M.box((s * .11, 1.05, fz(1.05, .11) + .004), (.1, .09, .018), 'Trim', .006) for s in (-1, 1)])

    def puffer(G):
        for k in range(6):
            y = .66 + k * .102; a, b = C(y); G.loft([ring(0, y + .052 * m.sin(t), .008, (a + .012) + .02 * m.cos(t), (b + .012) + .02 * m.cos(t)) for t in np.linspace(-m.pi / 2, m.pi / 2, 7)], 'x')
    torso('Puffer', ('Cloth', puffer, 1500, .011, 2), plain=lambda M: M.tube([(0, y, fz(y) - .03) for y in np.linspace(.64, 1.22, 7)], .008, 'Steel1', 5))
    hoop = lambda M, y, h, mt, g=1.04: M.loft([[(C(q)[0] * g * m.cos(a), q, .006 + C(q)[1] * (g + .012) * m.sin(a)) for a in np.linspace(0, TAU, 39)] for q in (y - h, y + h)], mt, caps=False)

    def vest(G):
        for k in range(12):
            y = .66 + k * .05; a, b = C(y); col(G, [(0, y - .03, .008, a + .012, b + .012), (0, y + .03, .008, C(y + .03)[0] + .012, C(y + .03)[1] + .012)])
    torso('HiVis', ('Hi', vest, 900, .011, 2), plain=lambda M: (hoop(M, .78, .025, 'Reflex', 1.07), hoop(M, .98, .025, 'Reflex', 1.075), M.tube([(0, y, fz(y) - .014) for y in np.linspace(.64, 1.2, 7)], .008, 'Steel1', 5)))

    def belt(M, y=.76):
        hoop(M, y, .032, 'Black'); M.box((0, y, fz(y) - .014), (.08, .078, .018), 'GoldTrim', .008)

    def uniform(M):
        belt(M); M.tube([(0, y, fz(y) + (.012 if y > .9 else -.002)) for y in np.linspace(.62, 1.22, 9)], .007, 'Black', 5)
        for y in (.67, .88, 1.0, 1.12):
            M.ball((.035, y, fz(y) + .006), (.018, .018, .013), 'Black', 11, 7)
        M.prism([((.036 if i % 2 == 0 else .016) * m.cos(1.57 + i * TAU / 10) + .11, (.036 if i % 2 == 0 else .016) * m.sin(1.57 + i * TAU / 10) + 1.09) for i in range(10)], fz(1.09, .11) - .012, fz(1.09, .11) + .03, 'GoldTrim', 'z')
        for s in (-1, 1):
            M.ball((s * .235, 1.262, .02), (.068, .024, .062), 'GoldTrim', 14, 9)
        M.box((-.215, .7, -.03), (.05, .14, .1), 'Black', .015)
    torso('Uniform', plain=uniform)
    torso('Belt', plain=belt)

    def tact(M):
        belt(M, .72)
        M.box((0, 1.0, fz(1.0) - .012), (.3, .34, .06), 'Black', .025); M.box((0, 1.0, .175), (.3, .36, .06), 'Black', .025)
        for x in (-.09, 0, .09):
            M.box((x, .91, fz(.95) - .055), (.075, .11, .045), 'Navy', .012)
        M.box((0, 1.1, fz(1.05) - .047), (.2, .055, .008), 'Pale', .003)
        for s in (-1, 1):
            M.tube([(s * .12, 1.16, fz(1.1) - .01), (s * .14, 1.29, -.03), (s * .13, 1.17, .19)], .022, 'Black', 6)
    torso('Tactical', plain=tact)
    # accessori del busto
    torso('Chain', plain=lambda M: M.tube([(.13 * m.sin(a), 1.24 - .13 * m.cos(a), fz(1.14) - .022 + .06 * abs(m.sin(a)) ** 3) for a in np.linspace(-1.5, 1.5, 21)], .011, 'GoldTrim', 7))
    torso('Pearls', plain=lambda M: [M.ball((.15 * m.sin(a), 1.25 - .11 * m.cos(a), fz(1.17) - .02 + .07 * abs(m.sin(a)) ** 3), .019, 'Pale', 9, 7) for a in np.linspace(-1.4, 1.4, 15)])
    # la tracolla gira tutto attorno appoggiata al corpo: spalla sinistra in alto, fianco destro in basso
    def strap(a):
        y = 1.0 - .275 * m.cos(a); rx, rz = C(y); k = 1.075 + .05 * max(0, -m.cos(a)); return (rx * k * m.cos(a), y, rz * k * m.sin(a))
    torso('Bag', plain=lambda M: (M.tube([strap(a) for a in np.linspace(0, TAU, 41)], .013, 'Leather', 6), M.box((.13, .78, fz(.78, .13) - .045), (.2, .13, .08), 'Leather', .03), M.box((.13, .79, fz(.78, .13) - .088), (.12, .012, .01), 'GoldTrim', .003)))

    def pack(M):
        M.box((0, 1.0, .275), (.34, .44, .19), 'Band', .06); M.box((0, .9, .375), (.24, .2, .06), 'Band', .025)
        for s in (-1, 1):
            M.tube([(s * .15, 1.27, .08), (s * .16, 1.23, -.1), (s * .165, 1.05, fz(1.05, .165) - .01), (s * .2, .85, fz(.85, .2) - .01), (s * .25, .8, .06)], .02, 'Band', 7)
    torso('Backpack', plain=pack)
    torso('Tape', plain=lambda M: M.tube([(-.1, .84, fz(.84, .1) - .012), (-.11, 1.1, fz(1.1, .11) - .012), (-.15, 1.27, -.07), (0, 1.3, .17), (.15, 1.27, -.07), (.11, 1.1, fz(1.1, .11) - .012), (.1, .78, fz(.78, .1) - .012)], .011, 'GoldTrim', 6))
    torso('Towel', plain=lambda M: ([M.box((s * .13, 1.04, fz(1.04, .13) - .012), (.1, .36, .03), 'Pale', .012) for s in (-1, 1)], M.tube([(.17 * m.cos(a), 1.27 + .02 * m.sin(a), .01 + .16 * m.sin(a)) for a in np.linspace(-.9, m.pi + .9, 21)], .036, 'Pale', 8)))
    torso('NameTag', plain=lambda M: M.box((-.11, 1.08, fz(1.08, .11) + .002), (.085, .035, .014), 'GoldTrim', .004))
    torso('Cross', plain=lambda M: (M.box((.11, 1.07, fz(1.07, .11)), (.085, .028, .02), 'Leaf1', .004), M.box((.11, 1.07, fz(1.07, .11) - .002), (.028, .085, .02), 'Leaf1', .004)))
    torso('Flower', plain=lambda M: [M.ball((-.12 + .02 * m.cos(a), 1.12 + .02 * m.sin(a), fz(1.12, .12) - .004), (.017, .017, .013), 'Petal', 9, 6) for a in np.linspace(0, TAU, 6)])
    zf = fz(.98) - .045

    def camera(M):
        M.box((0, .98, zf), (.17, .11, .07), 'Black', .015); M.cyl((0, .98, zf - .03), (0, .98, zf - .09), .042, 'Black', n=18); M.cyl((0, .98, zf - .09), (0, .98, zf - .092), .032, 'Steel1', n=16)
        for s in (-1, 1):
            M.tube([(s * .085, 1.0, zf), (s * .12, 1.18, fz(1.18, .12) - .012), (s * .13, 1.28, -.05), (s * .1, 1.31, .08)], .01, 'Leather', 5)
    torso('Camera', plain=camera)
    torso('Stetho', plain=lambda M: (M.tube([(-.1, 1.0, fz(1.0, .1) - .012), (-.12, 1.18, fz(1.18, .12) - .01), (-.14, 1.28, -.02), (0, 1.3, .16), (.14, 1.28, -.02), (.12, 1.18, fz(1.18, .12) - .01), (.08, .92, fz(.92, .08) - .012)], .011, 'Black', 6), M.cyl((.08, .91, fz(.91, .08) - .005), (.08, .91, fz(.91, .08) - .028), .028, 'Steel1', n=16)))
    torso('Braces', plain=lambda M: [M.tube([(s * .1, .62, fz(.62, .1) - .006), (s * .115, .85, fz(.85, .115) - .006), (s * .125, 1.05, fz(1.05, .125) + .004), (s * .14, 1.2, fz(1.2, .14) + .004), (s * .14, 1.285, -.02)], .014, 'Trim', 5) for s in (-1, 1)])
    torso('Belly', ('Cloth', lambda G: G.ball((0, .8, -.07), (.2, .17, .19), 'x', 24, 15), 500, .012, 2))


# ------------------------------------------------------------------ arti, in misure di gioco (destra, fronte +z)
def hand(G, y=.665, s=1.28):
    """Mano grossa: palmo, tre dita e pollice in avanti; le dita chiudono verso il corpo (-x)."""
    for t in (0, .5, 1):
        for q in (-.6, 0, .6):
            G.ball((0, y - .075 * t * s, q * .045 * s), .033 * s, 'x', 12, 8)
    for q in (-1, 0, 1):
        a = (0, y - .09 * s, q * .042 * s); b = (-.004, y - .145 * s, q * .05 * s); e = (-.026 * s, y - .183 * s, q * .05 * s)
        limb(G, [a, b, e], (.0225 * s, .0215 * s, .0185 * s))
    a = (0, y - .005, .05 * s); b = (-.006, y - .035 * s, .092 * s); limb(G, [a, b, (-.012, y - .08 * s, .1 * s)], (.025 * s, .023 * s, .0195 * s))


def half(G, y=.665, s=1.28):
    """Mano che si sta chiudendo: dita a uncino."""
    for t in (0, .5, .9):
        for q in (-.6, 0, .6):
            G.ball((0, y - .072 * t * s, q * .044 * s), .034 * s, 'x', 12, 8)
    for q in (-1, 0, 1):
        limb(G, [(.004 * s, y - .08 * s, q * .042 * s), (-.006 * s, y - .128 * s, q * .045 * s), (-.05 * s, y - .138 * s, q * .044 * s), (-.066 * s, y - .104 * s, q * .042 * s)], (.0235 * s, .0235 * s, .021 * s, .0185 * s))
    limb(G, [(0, y - .008 * s, .05 * s), (-.018 * s, y - .042 * s, .086 * s), (-.05 * s, y - .078 * s, .07 * s)], (.025 * s, .023 * s, .0195 * s))


def fist(G, y=.665, s=1.28):
    """Pugno chiuso: dita arrotolate sul palmo e pollice di traverso."""
    for t in (0, .55):
        for q in (-.7, 0, .7):
            G.ball((-.006 * s, y - .068 * t * s, q * .042 * s), .036 * s, 'x', 12, 8)
    for q in (-1, 0, 1):
        limb(G, [(.012 * s, y - .06 * s, q * .041 * s), (.004 * s, y - .102 * s, q * .042 * s), (-.044 * s, y - .098 * s, q * .041 * s), (-.052 * s, y - .058 * s, q * .039 * s)], (.0245 * s, .0255 * s, .0235 * s, .02 * s))
    limb(G, [(.0, y - .012 * s, .05 * s), (-.034 * s, y - .046 * s, .071 * s), (-.074 * s, y - .066 * s, .03 * s)], (.025 * s, .023 * s, .02 * s))


def limbs():
    S, E_ = 1.13, .885
    up = lambda G: limb(G, [(0, S - .005, 0), (0, E_ - .005, 0)], (.081, .074), 8)
    for n, mt in (('Upper', 'Cloth'), ('UpperUnder', 'Under'), ('UpperSkin', None)):
        member(n, (mt or 'Skin', (lambda G: limb(G, [(0, S + .005, 0), (0, E_ - .005, 0)], (.099, .074), 8)) if n == 'UpperUnder' else up if mt else lambda G: limb(G, [(0, S - .01, 0), (0, E_, 0)], (.066, .054), 8), 330, .011))
    member('UpperShort', ('Skin', lambda G: limb(G, [(0, S - .06, 0), (0, E_, 0)], (.056, .054), 8), 300, .011), ('Cloth', lambda G: limb(G, [(0, S - .005, 0), (0, S - .12, 0)], (.082, .086), 6), 330, .011))
    fore = lambda G: limb(G, [(0, E_, 0), (0, .69, 0)], (.0745, .076), 8)
    cuff = lambda mt: (lambda M: (M.cyl((0, .715, 0), (0, .672, 0), .083, mt, .081, 22),))
    H = ('Palm', hand, 620, .0095)
    member('Fore', ('Cloth', fore, 330, .011), H)
    member('ForeCuff', ('Cloth', fore, 330, .011), H, plain=cuff('Trim'))
    member('ForeSuit', ('Cloth', fore, 330, .011), H, plain=cuff('Under'))
    member('ForeUnder', ('Under', fore, 330, .011), H, plain=cuff('Under'))
    member('ForeBare', ('Skin', lambda G: limb(G, [(0, E_, 0), (0, .67, 0)], (.054, .048), 8), 300, .011), H)
    member('Stripe', plain=lambda M: [M.tube([(.083, S - .02, z), (.077, E_ + .02, z)], .008, 'Pale', 5) for z in (-.02, .02)])
    # le stesse maniche col pugno chiuso: si montano solo quando si fa a botte
    for q, F in (('Semi', ('Palm', half, 620, .0095)), ('Fist', ('Palm', fist, 620, .0095))):
        member(q, ('Cloth', fore, 330, .011), F)
        member(q + 'Cuff', ('Cloth', fore, 330, .011), F, plain=cuff('Trim'))
        member(q + 'Suit', ('Cloth', fore, 330, .011), F, plain=cuff('Under'))
        member(q + 'Under', ('Under', fore, 330, .011), F, plain=cuff('Under'))
        member(q + 'Bare', ('Skin', lambda G: limb(G, [(0, E_, 0), (0, .67, 0)], (.054, .048), 8), 300, .011), F)
    member('ForeStripe', plain=lambda M: [M.tube([(.076, E_, z), (.0775, .72, z)], .008, 'Pale', 5) for z in (-.02, .02)])
    member('Patch', plain=lambda M: M.box((.08, 1.05, 0), (.02, .07, .06), 'GoldTrim', .01))
    # gambe: anca .66, ginocchio .37, caviglia .095
    for n, mt, a, b in (('Thigh', 'Pants', .098, .081), ('ThighSkin', 'Skin', .078, .06), ('ThighSlim', 'Pants', .078, .07)):
        member(n, (mt, lambda G: limb(G, [(0, .655, 0), (0, .37, 0)], (a, b), 8), 380, .011))
    for n, mt, a, b in (('Shin', 'Pants', .083, .08), ('ShinSkin', 'Skin', .06, .05)):
        member(n, (mt, lambda G: limb(G, [(0, .37, 0), (0, .13, 0)], (a, b), 8), 330, .011))

    def foot(G):
        for t in range(8):
            q = t / 7; G.ball((.012 + .03 * q, .05 * (1 - .25 * q), -.05 + q * .235), (.064 * (.82 + .3 * m.sin(q * 2.6)), .052 * (1.05 - .2 * q), .066), 'x', 14, 9)
        limb(G, [(0, .11, 0), (0, .06, -.01)], (.05, .055), 3)
    member('Foot', ('Shoe', foot, 420, .01))
    for n, mt in (('Lap', 'Cloth'), ('LapSkirt', 'Skirt')):   # falde del cappotto quando ci si siede
        member(n, (mt, lambda G: limb(G, [(0, .66, 0), (0, .5, 0), (0, .36, 0)], (.118, .116, .112), 6), 380, .012))
    # in mano (sinistra o destra), appese al palmo
    member('Case', plain=lambda M: (M.box((0, .39, .01), (.1, .25, .38), 'Leather', .025), M.tube([(0, .51, -.04), (0, .565, -.03), (0, .565, .05), (0, .51, .06)], .013, 'Black', 6), [M.box((0, .455, z), (.108, .035, .03), 'GoldTrim', .005) for z in (-.1, .12)]))
    member('Tote', plain=lambda M: (M.box((0, .37, .01), (.15, .27, .24), 'Collar', .012), M.tube([(0, .5, -.06), (0, .56, -.03), (0, .56, .05), (0, .5, .08)], .008, 'Leather', 5), M.ball((.02, .51, .06), .048, 'Petal', 12, 8), M.ball((-.01, .52, -.04), .052, 'Leaf1', 12, 8), M.tube([(0, .5, 0), (.01, .62, .02)], .016, 'Leaf1', 6)))
    member('Cane', plain=lambda M: (M.cyl((0, .575, .03), (0, -.03, .05), .013, 'Black', n=9), M.ball((0, .58, .03), .03, 'GoldTrim', 12, 9)))
    member('Paper', plain=lambda M: (M.box((-.01, .57, .02), (.045, .085, .34), 'Pale', .02), M.box((.014, .58, .02), (.004, .05, .26), 'Steel1', .001)))
    member('Toolbox', plain=lambda M: (M.box((0, .43, .01), (.12, .15, .3), 'Ember', .02), M.tube([(0, .5, -.06), (0, .565, -.04), (0, .565, .06), (0, .5, .08)], .012, 'Black', 6)))

    def flowers(M):
        r = random.Random(5)
        for i in range(14):
            a = i * 2.4; q = .085 * (i / 14) ** .5; p = (q * m.cos(a), .74 + r.uniform(-.03, .03) + 0, .19 + q * m.sin(a)); M.cyl((0, .55, .03), p, .006, 'Leaf1', n=5); M.ball(p, (.032, .028, .032), ('Petal', 'GoldTrim', 'Rouge', 'Pale')[i % 4], 9, 7)
        for f in (1, -1):
            M.loft([[(q * m.cos(a), .52 + t * .17, .02 + t * .13 + q * m.sin(a)) for a in np.linspace(0, TAU, 19)[::f]] for t, q in ((0, .025), (.5, .055), (1, .1))], 'Pale', caps=False)
    member('Flowers', plain=flowers)
    member('Bucket1', plain=lambda M: (M.lathe((0, .27, .01), [(.001, 0), (.085, 0), (.115, .2), (.108, .2), (.08, .02)], 'Steel1', 20), M.tube([(.11 * m.cos(a), .47 + .1 * m.sin(a), .01) for a in np.linspace(0, m.pi, 13)], .006, 'Black', 5)))


def extras(mats):
    OUT.clear()
    faces(); hair(); necks(); trunk(); limbs()
    names = [q.name for q in OUT]
    assert len(names) == len(set(names)), names
    return [q.build(mats) for q in OUT]
