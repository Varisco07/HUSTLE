"""Arredo urbano, natura, veicoli, interni."""
import math as m, random
import numpy as np
from mathutils import Vector, noise
from kit import Mesh, rounded, arch, TAU

ALL = {}


def prop(f):
    ALL[f.__name__] = f
    return f


# ---------------------------------------------------------------- veicoli
def superellipse(hw, y0, y1, z, n=20, e=.42):
    out = []
    for i in range(n):
        a = i * TAU / n
        c, s = m.cos(a), m.sin(a)
        out.append((hw * m.copysign(abs(c) ** e, c), (y0 + y1) / 2 + (y1 - y0) / 2 * m.copysign(abs(s) ** e, s), z))
    return out


def spline(st, k=4):
    """Infittisce le sezioni con Catmull-Rom: profili continui, niente spigoli fra le stazioni."""
    out = []
    P = [np.array(q, float) for q in st]
    for i in range(len(P) - 1):
        a, b, c, d = P[max(i - 1, 0)], P[i], P[i + 1], P[min(i + 2, len(P) - 1)]
        for j in range(k):
            u = j / k
            q = .5 * (2 * b + (c - a) * u + (2 * a - 5 * b + 4 * c - d) * u * u + (3 * b - a - 3 * c + d) * u ** 3)
            q[0] = b[0] + (c[0] - b[0]) * u
            out.append(tuple(q))
    return out + [tuple(P[-1])]


def level(st, z):
    """(mezza larghezza, basso, alto) della sagoma alla quota z."""
    for a, b in zip(st, st[1:]):
        if min(a[0], b[0]) <= z <= max(a[0], b[0]):
            u = (z - a[0]) / ((b[0] - a[0]) or 1)
            return tuple(a[i] + (b[i] - a[i]) * u for i in (1, 2, 3))
    return st[-1][1:]


def car(name, paint, L, W, belt, roof, nose, cab, wheels, r=.35, trim='Black', bumper='Black', doors=2, tail=None, extra=None):
    """Auto compatta e bombata: scocca in tinta, vetri scuri a filo, fari chiari, paraurti e parafanghi pieni.

    L: (muso, coda); W: mezza larghezza; belt: quota della linea di cintura; nose: quota del cofano davanti;
    cab: (base parabrezza, tetto davanti, tetto dietro, base lunotto) in z.
    """
    M = Mesh(name)
    zf, zr = L
    fa, fb, rb, ra = cab
    lo = r * .62
    tail = tail or belt
    # scocca
    st = [(zf, W * .80, lo + .1, nose - .1), (zf - .05, W * .93, lo + .02, nose - .015), (zf - .22, W * .985, lo, nose + .02), (fa + .05, W, lo, belt - .035), (fa - .3, W, lo, belt), ((fa + ra) / 2, W, lo, belt), (ra, W, lo, tail), (zr + .2, W * .985, lo, tail - .01), (zr + .05, W * .94, lo + .02, tail - .05), (zr, W * .82, lo + .1, tail - .13)]
    M.loft([superellipse(b, c, d, a, 44, .26) for a, b, c, d in spline(st, 3)], paint)
    # abitacolo: rettangoli raccordati che salgono dalla cintura al tetto
    wb, wt = W * .93, W * .755
    y0, y1 = belt - .08, roof

    def rect(t, grow=0.):
        w = wb + (wt - wb) * t + grow
        a, b = fa + (fb - fa) * t + grow, ra + (rb - ra) * t - grow
        return w, a, b

    def lay(t, y, shrink=0.):
        w, a, b = rect(t, -shrink)
        c, h = (a + b) / 2, (a - b) / 2
        e = .2
        f = lambda q: m.copysign(abs(q) ** e, q)
        return [(w * f(m.cos(i * TAU / 48)), y, c + h * f(m.sin(i * TAU / 48))) for i in range(48)]
    rows = [lay(t, y0 + (y1 - y0) * t) for t in (0, .25, .5, .75, .9)] + [lay(1, y1 - .012, .015), lay(1, y1 + .028, .08), lay(1, y1 + .045, .22), lay(1, y1 + .05, .45)]
    M.loft(rows, paint)
    H = y1 - y0

    def side(s, pts, mat='Glass', off=.006):
        """Pannello sul fianco dell'abitacolo: punti (z, t)."""
        v = [(s * (rect(t)[0] + off), y0 + H * t, z) for z, t in pts]
        c = tuple(sum(p[i] for p in v) / len(v) for i in range(3))
        n = len(v)
        M.add(v + [c], [(i, (i + 1) % n, n) for i in range(n)] + [((i + 1) % n, i, n) for i in range(n)], mat, orient=False)

    def soft(p, k=.2):
        """Smussa i vertici di un poligono."""
        out = []
        for i in range(len(p)):
            a, b, c = np.array(p[i - 1], float), np.array(p[i], float), np.array(p[(i + 1) % len(p)], float)
            for q in (0, .33, .67, 1):
                u, v = b + (a - b) * k * .5, b + (c - b) * k * .5
                out.append(tuple((1 - q) ** 2 * u + 2 * q * (1 - q) * b + q * q * v))
        return out
    zed = lambda t, front: rect(t)[1 if front else 2]
    lo_, hi_ = .17, .87
    mid = zed(.5, True) - (.98 if doors else .0) - .12
    for s in (-1, 1):
        # finestrini: davanti e dietro, montante in tinta
        side(s, soft([(zed(lo_, True) - .13, lo_), (mid + .05, lo_), (mid + .05, hi_), (zed(hi_, True) - .09, hi_)], .16))
        if doors:
            end = zed(lo_, False) + .16, zed(hi_, False) + .12
            if doors == 4:
                q = (mid + end[0]) / 2 - .1
                side(s, soft([(mid - .05, lo_), (q, lo_), (q, hi_), (mid - .05, hi_)], .14)); side(s, soft([(q - .08, lo_), (end[0], lo_), (end[1], hi_), (q - .08, hi_)], .2))
            else:
                side(s, soft([(mid - .05, lo_), (end[0], lo_), (end[1], hi_), (mid - .05, hi_)], .16))
        # parabrezza e lunotto sono fogli unici
    for f, sg in ((True, 1), (False, -1)):
        pts = soft([(-.86, .12), (.86, .12), (.83, .9), (-.83, .9)], .12)
        v = [(x * rect(t)[0], y0 + H * t, zed(t, f) + sg * .008) for x, t in pts]
        c = (0, y0 + H * .5, zed(.5, f) + sg * .008)
        n = len(v)
        M.add(v + [c], [(i, (i + 1) % n, n) for i in range(n)] + [((i + 1) % n, i, n) for i in range(n)], 'Glass', orient=False)
    for q in (-1, 1):
        M.cyl((q * .08, belt + .03, zed(.1, True) + .03), (q * .08 + .4, y0 + H * .24, zed(.24, True) + .025), .012, 'Black', n=6)
    # ruote: vano scuro e parafango in rilievo
    flare = trim if trim != 'Black' else paint
    for s in (-1, 1):
        for z in wheels:
            M.cyl((s * (W - .3), r, z), (s * (W + .004), r, z), r * 1.17, 'Black', n=28)
            arc = [(s * (W - .02), r + r * 1.24 * m.sin(a), z + r * 1.24 * m.cos(a)) for a in np.linspace(-.12, m.pi + .12, 17)]
            M.tube(arc, .062, flare, 9)
        # minigonna, maniglie, fughe, specchi
        M.box((s * (W - .01), lo + .07, (wheels[0] + wheels[1]) / 2), (.09, .13, wheels[0] - wheels[1] - r * 2.5), trim if trim != 'Black' else bumper, .03)
        cuts = [zed(0, True) - .1, mid]
        if doors == 4:
            cuts.append((mid + zed(lo_, False)) / 2 - .16)
        for z in cuts:
            M.box((s * (W + .001), (lo + belt) / 2 + .06, z), (.008, belt - lo - .18, .014), 'Black')
        for z in cuts[1:]:
            M.box((s * (W + .012), belt - .13, z + .17), (.035, .045, .17), 'Black', .014)
        M.box((s * (W + .1), belt + .11, zed(.1, True) - .2), (.2, .15, .1), 'Black' if trim == 'Black' and bumper == 'Black' else paint, .045); M.cyl((s * (W - .06), belt + .03, zed(.1, True) - .2), (s * (W + .06), belt + .08, zed(.1, True) - .2), .025, 'Black', n=8)
        # fari avvolgenti, frecce, luci posteriori
        M.box((s * W * .73, nose - .115, zf - .035), (W * .44, .17, .13), 'HeadLamp', .045); M.box((s * (W * .955), nose - .115, zf - .14), (.06, .15, .16), 'HeadLamp', .025)
        M.box((s * (W * .945), tail - .2, zr + .06), (.12, .26, .16), 'TailLamp', .04)
        M.cyl((s * W * .7, lo + .12, zf - .02), (s * W * .7, lo + .12, zf + .035), .05, 'Cream', n=14)
    # mascherina, paraurti, presa d'aria
    M.box((0, nose - .12, zf - .005), (W * .98, .15, .06), 'Black', .03)
    for i in range(3):
        M.box((0, nose - .165 + i * .045, zf + .026), (W * .92, .014, .012), 'Iron', .004)
    M.ball((0, nose - .12, zf + .034), (.06, .032, .012), 'Chrome', 14, 7)
    M.box((0, lo + .13, zf - .06), (W * 1.93, .24, .24), bumper, .075); M.box((0, lo + .12, zf + .055), (W * .95, .1, .03), 'Black', .02)
    M.box((0, lo + .13, zr + .05), (W * 1.93, .24, .22), bumper, .075); M.box((0, lo + .3, zr - .012), (.5, .13, .03), 'White', .012); M.box((0, lo + .14, zf + .075), (.44, .1, .012), 'White', .006)
    M.box((0, lo, (zf + zr) / 2), (W * 1.7, .1, (zf - zr) * .9), 'Black')
    M.cyl((W * .55, lo + .02, zr + .1), (W * .55, lo + .02, zr - .07), .045, 'Chrome', n=14)
    M.box((0, belt - .09, zf - .5), (.004, .004, .004), paint) if False else None
    if extra:
        extra(M)
    return M


def sedan(name, paint, extra=None):
    return car(name, paint, (2.02, -2.08), .9, .93, 1.5, .8, (.98, .28, -.95, -1.55), (1.27, -1.27), .34, doors=4, tail=.95, extra=extra)


@prop
def CarSedan():
    return sedan('CarSedan', 'CarC')


@prop
def CarTaxi():
    def ex(M):
        M.box((0, 1.66, -.3), (.66, .2, .26), 'White', .05)
        M.text('TAXI', (0, 1.66, -.44), .16, 'Black', .02); M.text('TAXI', (0, 1.66, -.16), .16, 'Black', .02, yaw=180)
        for s in (-1, 1):
            for i in range(14):
                M.box((s * .906, .62 + (i % 2) * .07, -1.04 + i * .16), (.012, .07, .16), 'Black')
    return sedan('CarTaxi', 'CarB', ex)


@prop
def CarPolice():
    def ex(M):
        M.box((0, 1.6, -.3), (1.1, .07, .28), 'Black', .02)
        M.box((-.3, 1.67, -.3), (.46, .13, .24), 'Screen', .05); M.box((.3, 1.67, -.3), (.46, .13, .24), 'TailLamp', .05)
        for s in (-1, 1):
            M.box((s * .905, .6, -.0), (.014, .2, 1.66), 'Blue'); M.text('POLIZIA', (s * .916, .6, -.05), .21, 'White', .012, yaw=90 if s < 0 else -90)
    return sedan('CarPolice', 'CarD', ex)


@prop
def CarCity():
    return car('CarCity', 'CarA', (1.74, -1.72), .86, .94, 1.56, .82, (.92, .25, -1.22, -1.66), (1.08, -1.08), .33, bumper='CarA', doors=2, tail=.96)


@prop
def CarSport():
    """Berlinetta da rally: presa d'aria sul cofano e alettone alto."""
    def ex(M):
        M.box((0, .95, 1.22), (.62, .12, .4), 'CarG', .05); M.box((0, .955, 1.41), (.5, .07, .05), 'Black', .02)
        for s in (-1, 1):
            M.prism([(-1.86, 1.0), (-1.62, 1.0), (-1.84, 1.6), (-2.02, 1.6)], s * .62 - .03, s * .62 + .03, 'CarG', 'x'); M.box((s * .93, 1.64, -1.93), (.05, .2, .42), 'CarG', .02)
            M.cyl((s * .5, .27, -1.9), (s * .5, .27, -2.02), .075, 'Chrome', n=16)
        M.box((0, 1.64, -1.93), (1.86, .05, .38), 'CarG', .022, tilt=(-8, 0)); M.box((0, .2, 1.9), (1.7, .05, .3), 'Black', .02)
    return car('CarSport', 'CarG', (1.92, -1.9), .92, .92, 1.47, .78, (.95, .18, -1.05, -1.66), (1.2, -1.2), .36, trim='CarG', bumper='CarG', doors=4, tail=.96, extra=ex)


@prop
def CarClassic():
    """Fuoristrada verde: bull-bar, faretti sul tetto, parafanghi neri."""
    def ex(M):
        for s in (-1, 1):
            M.tube([(s * .34, .42, 1.9), (s * .36, .5, 2.08), (s * .36, .92, 2.1), (s * .3, 1.0, 2.05)], .05, 'Black', 9)
            M.box((s * .62, 1.89, -.35), (.05, .05, 1.7), 'Black', .015)
        for y in (.55, .86):
            M.tube([(-.72, y, 1.96), (-.6, y, 2.09), (.6, y, 2.09), (.72, y, 1.96)], .05, 'Black', 9)
        for i in range(5):
            M.box((0, 1.89, -1.1 + i * .38), (1.26, .04, .05), 'Black', .01)
        for x in (-.42, 0, .42):
            M.cyl((x, 1.98, .28), (x, 1.98, .43), .13, 'Black', n=20); M.cyl((x, 1.98, .43), (x, 1.98, .45), .115, 'HeadLamp', n=20)
        M.cyl((0, 1.02, -1.92), (0, 1.02, -2.12), .36, 'Rubber', n=30); M.cyl((0, 1.02, -2.12), (0, 1.02, -2.14), .2, 'Chrome', n=22)
    return car('CarClassic', 'CarF', (1.84, -1.86), .9, 1.12, 1.82, 1.03, (.82, .42, -1.62, -1.82), (1.16, -1.16), .42, trim='Iron', bumper='Black', doors=4, tail=1.14, extra=ex)


@prop
def Pickup():
    def ex(M):
        M.box((0, 1.0, -1.32), (1.52, .1, 1.5), 'Black', .02)
        for s in (-1, 1):
            M.box((s * .83, 1.1, -1.32), (.13, .22, 1.58), 'CarD', .05)
        M.box((0, 1.1, -2.07), (1.72, .22, .12), 'CarD', .05); M.box((0, 1.1, -.56), (1.72, .22, .1), 'CarD', .04)
    return car('Pickup', 'CarD', (2.02, -2.12), .9, 1.0, 1.66, .92, (.98, .42, -.42, -.56), (1.3, -1.32), .39, doors=0, tail=1.0, extra=ex)


@prop
def Van():
    """Furgone da trasloco: portelloni aperti dietro, vano di carico vero."""
    M = car('Van', 'CarB', (2.14, .55), .95, 1.12, 1.98, 1.0, (1.42, .92, .62, .55), (1.42, -1.5), .37, doors=0, tail=1.12)
    M.f, keep = list(M.f), None
    y0, y1, z0, z1, w = .4, 2.04, -2.3, .66, .95
    for s in (-1, 1):
        M.loft([[(s * (w + dx), y, z) for z, y in [(z0 + .02, y0), (z1, y0), (z1, y1 - .22), (z1 - .1, y1 - .06), (z1 - .3, y1), (z0 + .1, y1), (z0 + .02, y1 - .1)]] for dx in (-.07, 0)], 'CarB', smooth=False)
        M.box((s * (w + .006), 1.36, -.85), (.012, .9, 1.9), 'CarB', .004)
        M.box((s * (w + .01), .62, -.85), (.03, .09, 2.1), 'Black', .012); M.box((s * (w + .01), 1.16, .42), (.03, .05, .16), 'Black', .012)
        # portelloni aperti
        with M.at(s * w, 0, z0 + .04, s * -100 + (180 if s < 0 else 0) if False else 0):
            M.box((s * .03, 1.22, -.46), (.06, 1.6, .9), 'CarB', .02); M.box((s * .064, 1.6, -.46), (.012, .5, .6), 'Glass', .01)
        M.box((s * .85, .95, z0 - .0), (.12, .3, .08), 'TailLamp', .03)
        M.cyl((s * (w - .3), .37, -1.5), (s * (w + .012), .37, -1.5), .43, 'Black', n=28)
        M.tube([(s * (w - .01), .37 + .46 * m.sin(a), -1.5 + .46 * m.cos(a)) for a in np.linspace(-.1, m.pi + .1, 17)], .06, 'CarB', 9)
    M.box((0, y1 - .02, (z0 + z1) / 2 - .05), (w * 1.86, .1, z1 - z0 - .2), 'CarB', .045); M.box((0, .43, (z0 + z1) / 2), (w * 1.9, .08, z1 - z0), 'Iron')
    M.box((0, 1.2, .5), (w * 1.86, 1.55, .06), 'Steel'); M.box((0, .34, z0 - .02), (w * 1.92, .16, .2), 'Black', .05)
    return M


@prop
def Bus():
    st = [(4.6, 1, .5, 2.5), (4.5, 1.14, .36, 2.85), (4.2, 1.2, .3, 2.98), (0, 1.2, .3, 3), (-4.2, 1.2, .3, 2.98), (-4.5, 1.14, .36, 2.85), (-4.58, 1, .5, 2.6)]
    M = Mesh('Bus')
    M.loft([superellipse(b, c, d, a, 28, .28) for a, b, c, d in st], 'Red')
    M.loft([superellipse(b + .012, 1.34, 2.44, a, 28, .22) for a, b, c, d in st if abs(a) < 4.55], 'Glass')
    M.box((0, 1.02, 0), (2.44, .22, 8.7), 'Cream', .04)
    M.box((0, 3.02, 0), (1.6, .16, 6), 'Cream', .06)
    M.box((0, 1.85, 4.55), (1.9, 1.1, .1), 'Glass', .05)
    M.box((0, 2.66, 4.56), (1.5, .26, .1), 'Black', .04)
    M.text('7  CENTRO', (0, 2.66, 4.63), .2, 'NeonGold', .02, yaw=180)
    for s in (-1, 1):
        for i in range(8):
            M.box((s * 1.215, 1.89, -3.7 + i * 1.03), (.04, 1.1, .1), 'Red', .015)
        M.box((s * .85, .82, 4.62), (.3, .2, .08), 'HeadLamp', .04)
        M.box((s * .9, .85, -4.6), (.22, .3, .08), 'TailLamp', .04)
        for z in (2.9, -2.7):
            M.cyl((s * .9, .45, z), (s * 1.215, .45, z), .58, 'Black', n=24)
    for q in (4.6, -4.58):
        M.box((0, .5, q), (2.1, .22, .16), 'Black', .06)
    return M


@prop
def Scooter():
    M = Mesh('Scooter')
    for z in (.62, -.56):
        M.lathe((0, 0, 0), [(.001, 0), (.001, .001)], 'Black', 3)
        M.cyl((-.05, .22, z), (.05, .22, z), .22, 'Rubber', n=20)
        M.cyl((-.056, .22, z), (.056, .22, z), .12, 'Chrome', n=16)
    M.loft([superellipse(a, b, c, d, 16, .7) for a, b, c, d in ((.05, .4, .6, -.95), (.17, .34, .72, -.8), (.2, .3, .76, -.45), (.17, .3, .7, -.12), (.08, .3, .5, -.02))], 'CarF')
    M.loft([superellipse(a, b, c, d, 14, .8) for a, b, c, d in ((.08, .72, .8, -.82), (.15, .7, .85, -.55), (.13, .7, .83, -.15), (.05, .72, .78, -.02))], 'Leather')
    M.box((0, .27, .17), (.32, .07, .5), 'CarF', .03)
    M.prism([(.36, .26), (.42, .26), (.55, .85), (.47, .87)], -.17, .17, 'CarF', 'x')
    M.cyl((0, .24, .62), (0, 1.02, .42), .035, 'Chrome')
    M.cyl((-.3, 1.02, .4), (.3, 1.02, .4), .022, 'Chrome', n=8)
    for s in (-1, 1):
        M.cyl((s * .22, 1.02, .4), (s * .34, 1.02, .4), .03, 'Rubber', n=8)
        M.cyl((s * .2, 1.03, .42), (s * .27, 1.2, .4), .008, 'Chrome', n=5)
        M.ball((s * .28, 1.23, .39), (.06, .045, .015), 'Chrome', 10, 6)
    M.ball((0, .98, .5), (.08, .08, .07), 'HeadLamp')
    M.ball((0, .3, .62), (.08, .17, .3), 'CarF', 12, 8)
    return M


@prop
def Wheel():
    M = Mesh('Wheel')

    def ringx(x, r, n=36):
        return [(x, r * m.sin(i * TAU / n), r * m.cos(i * TAU / n)) for i in range(n)]
    M.loft([ringx(x, r) for x, r in ((-.07, .66), (-.1, .72), (-.105, .9), (-.075, 1), (.075, 1), (.105, .9), (.1, .72), (.07, .66), (-.07, .66))], 'Rubber', caps=False)
    for s in (-1, 1):
        M.loft([ringx(s * x, r) for x, r in ((.03, .3), (.045, .56), (.075, .66), (.095, .7), (.07, .71))], 'Chrome', caps=False)
        M.cyl((s * .02, 0, 0), (s * .035, 0, 0), .64, 'Iron', n=30)
        M.cyl((s * .03, 0, 0), (s * .1, 0, 0), .2, 'Chrome', .14, 20)
        for i in range(5):
            a = i * TAU / 5
            c, q = m.cos(a), m.sin(a)
            v = [(s * x, r * q + h * c, r * c - h * q) for x in (.045, .088) for r, h in ((.12, -.1), (.66, -.075), (.66, .075), (.12, .1))]
            M.add(v, [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)], 'Chrome')
    return M


# ---------------------------------------------------------------- natura
def tree(name, leaf, h, spread, seed, blobs=11):
    M = Mesh(name)
    r = random.Random(seed)
    pts = [(0, 0, 0)]
    for i in range(5):
        a = pts[-1]
        pts.append((a[0] + r.uniform(-.13, .13), a[1] + h * .13, a[2] + r.uniform(-.13, .13)))
    for i, (a, b) in enumerate(zip(pts, pts[1:])):
        M.cyl(a, b, .2 - i * .022, 'Bark', .2 - (i + 1) * .022, 9, i == 0)
    for i in range(5):
        a = i * TAU / 5
        M.cyl((.3 * m.cos(a), -.03, .3 * m.sin(a)), (0, .45, 0), .08, 'Bark', .1, 6)
    top = pts[-1]
    for i in range(blobs):
        a = i * 2.4
        q = (i / blobs) ** .7
        c = (top[0] + spread * .62 * m.cos(a) * m.sin(q * m.pi * .9 + .3), h * (.6 + .36 * q), top[2] + spread * .62 * m.sin(a) * m.sin(q * m.pi * .9 + .3))
        M.cyl(pts[3 if i % 2 else 4], c, .07, 'Bark', .03, 6, False)
        s = spread * r.uniform(.42, .6)
        M.ball(c, (s, s * .82, s), leaf if i % 3 else ('Leaf1' if leaf == 'Leaf0' else leaf), 16, 10, .2, seed + i)
    return M


@prop
def TreeA():
    return tree('TreeA', 'Leaf0', 6, 2.1, 1)


@prop
def TreeB():
    return tree('TreeB', 'Leaf2', 7.4, 2.3, 5, 13)


@prop
def TreeC():
    return tree('TreeC', 'Leaf3', 4.6, 1.7, 9, 9)


def pine(name, h, seed):
    M = Mesh(name)
    r = random.Random(seed)
    M.cyl((0, 0, 0), (0, h * .9, 0), .2, 'Bark', .05, 8)
    n = 7
    for j in range(n):
        t = j / n
        y = h * (.14 + .78 * t)
        rad = h * .24 * (1 - t) + .22
        k = 14
        ring = [(rad * (1 if i % 2 else .7) * r.uniform(.9, 1.1) * m.cos(i * TAU / k + j), y - (.3 if i % 2 else .1) * (1 - t * .5), rad * (1 if i % 2 else .7) * m.sin(i * TAU / k + j)) for i in range(k)]
        mid = [(p[0] * .5, y + h * .06, p[2] * .5) for p in ring]
        tip = [(p[0] * .06, y + h * .2, p[2] * .06) for p in ring]
        M.loft([ring, mid, tip], 'Pine', False)
    return M


@prop
def PineA():
    return pine('PineA', 7, 2)


@prop
def PineB():
    return pine('PineB', 10, 6)


@prop
def Cypress():
    M = Mesh('Cypress')
    M.cyl((0, 0, 0), (0, 1, 0), .14, 'Bark', n=8)
    M.ball((0, 3.3, 0), (.72, 2.8, .72), 'Leaf2', 14, 14, .16, 4)
    return M


@prop
def Bush():
    M = Mesh('Bush')
    for i in range(6):
        a = i * TAU / 5
        q = 0 if i == 5 else .42
        M.ball((q * m.cos(a), .33 + (.16 if i == 5 else 0), q * m.sin(a)), (.4, .36, .4), 'Leaf0' if i % 2 else 'Leaf2', 10, 7, .3, i)
    for i in range(9):
        a = i * 2.4
        M.ball((.5 * m.cos(a), .52 + .1 * m.sin(i * 3), .5 * m.sin(a)), .06, ['Pink', 'White', 'Yellow'][i % 3], 6, 4)
    return M


def rock(name, seed, s, mat='Rock'):
    M = Mesh(name)
    M.ball((0, s * .28, 0), (s, s * .7, s * .82), mat, 16, 11, .3, seed)
    M.ball((s * .75, s * .1, s * .3), (s * .5, s * .38, s * .45), mat, 13, 9, .28, seed + 4)
    return M


@prop
def RockA():
    return rock('RockA', 3, 1.3)


@prop
def RockB():
    return rock('RockB', 8, .7)


@prop
def Hedge():
    M = Mesh('Hedge')
    for i in range(7):
        M.ball((-1.5 + i * .5, .46, 0), (.42, .5, .34), 'Leaf2' if i % 2 else 'Leaf0', 10, 7, .22, i)
    return M


@prop
def Cloud():
    M = Mesh('Cloud')
    r = random.Random(3)
    for i in range(12):
        x = (i - 5.5) * 1.25
        s = 2.7 * m.exp(-(x / 6) ** 2) + r.uniform(.2, .8)
        M.ball((x, s * .42 + r.uniform(0, .5), r.uniform(-1.6, 1.6)), (s * 1.25, s * .8, s), 'Cloud', 14, 9, .2, i)
    return M


# ---------------------------------------------------------------- arredo urbano
@prop
def Lamp1():
    M = Mesh('Lamp1')
    M.lathe((0, 0, 0), [(.26, 0), (.26, .12), (.17, .2), (.13, .5), (.15, .56), (.075, .7), (.06, 3.3), (.09, 3.36), (.05, 3.45)], 'Iron', 14)
    for s in (-1, 1):
        M.tube([(0, 3.1, 0), (s * .2, 3.45, 0), (s * .5, 3.62, 0), (s * .78, 3.52, 0)], .03, 'Iron', 7)
        M.tube([(s * .08, 3, 0), (s * .3, 3.12, 0), (s * .36, 3.3, 0), (s * .26, 3.38, 0)], .018, 'Iron', 6)
        M.lathe((s * .78, 3.0, 0), [(.07, 0), (.17, .07), (.21, .34), (.19, .36)], 'Bulb', 12)
        M.lathe((s * .78, 3.36, 0), [(.26, 0), (.2, .07), (.07, .16), (.03, .24)], 'Iron', 12)
    M.solid((0, 1.5, 0), (.2, 3, .2))
    return M


@prop
def Lamp2():
    M = Mesh('Lamp2')
    M.lathe((0, 0, 0), [(.16, 0), (.14, .5), (.07, .62), (.055, 5.6)], 'Steel', 12)
    M.tube([(0, 5.5, 0), (0, 5.95, -.25), (0, 6.1, -.8), (0, 6.1, -1.5)], .045, 'Steel', 8)
    M.box((0, 6.08, -1.75), (.34, .12, .8), 'Steel', .05)
    M.box((0, 6.01, -1.75), (.24, .03, .6), 'Bulb', .01)
    M.solid((0, 1.5, 0), (.2, 3, .2))
    return M


@prop
def TrafficLight():
    M = Mesh('TrafficLight')
    M.lathe((0, 0, 0), [(.15, 0), (.13, .4), (.06, .5), (.055, 3.2)], 'Iron', 12)
    M.box((0, 3.1, -.1), (.4, 1.14, .24), 'Black', .07)
    for i, c in enumerate(('SignalGreen', 'SignalAmber', 'SignalRed')):
        y = 2.76 + i * .34
        M.ball((0, y, -.222), (.128, .128, .04), c, 22, 10)
        # visiera: solo la meta' alta, la lampada resta scoperta
        g = [[(r * m.cos(a), y + r * m.sin(a), z) for a in [m.radians(q) for q in range(5, 176, 17)]] for r, z in ((.145, -.2), (.15, -.36))]
        M.sheet(g, 'Black', True); M.sheet(g, 'Black', True, flip=True)
    return M


@prop
def ParkBench():
    M = Mesh('ParkBench')
    for s in (-1, 1):
        M.tube([(s * .7, 0, -.26), (s * .7, .42, -.24), (s * .7, .42, .18), (s * .7, .92, .33)], .03, 'Iron', 7)
        M.tube([(s * .7, .42, .16), (s * .7, 0, .3)], .03, 'Iron', 7)
        M.tube([(s * .7, .42, -.24), (s * .7, .64, -.25), (s * .7, .66, .22)], .024, 'Iron', 7)
    for i in range(4):
        M.box((0, .455, -.21 + i * .12), (1.6, .04, .1), 'Wood', .014)
    for i in range(3):
        M.box((0, .6 + i * .13, .24 + i * .038), (1.6, .1, .035), 'Wood', .014, tilt=(-16, 0))
    M.solid((0, .4, 0), (1.6, .8, .6))
    return M


@prop
def TrashCan():
    M = Mesh('TrashCan')
    M.lathe((0, 0, 0), [(.22, 0), (.27, .7), (.29, .74), (.27, .78), (.2, .8)], 'Green', 18)
    for i in range(12):
        a = i * TAU / 12
        M.cyl((.235 * m.cos(a), .04, .235 * m.sin(a)), (.28 * m.cos(a), .68, .28 * m.sin(a)), .014, 'Iron', n=5)
    M.lathe((0, .92, 0), [(.32, 0), (.27, .1), (.08, .16)], 'Iron', 18)
    for s in (-1, 1):
        M.cyl((s * .26, .76, 0), (s * .26, .93, 0), .014, 'Iron', n=6)
    return M


@prop
def Hydrant():
    M = Mesh('Hydrant')
    M.lathe((0, 0, 0), [(.18, 0), (.18, .06), (.12, .08), (.12, .5), (.16, .52), (.16, .58), (.12, .66), (.04, .74), (.04, .8)], 'Red', 16)
    for s in (-1, 1):
        M.cyl((s * .1, .4, 0), (s * .22, .4, 0), .06, 'Red', n=12)
        M.cyl((s * .2, .4, 0), (s * .24, .4, 0), .075, 'Yellow', n=8)
    return M


@prop
def Mailbox():
    M = Mesh('Mailbox')
    M.prism([(-.25, .28), (.25, .28), (.25, 1)] + [(.25 * m.cos(i * m.pi / 10), 1 + .25 * m.sin(i * m.pi / 10)) for i in range(1, 10)] + [(-.25, 1)], -.24, .24, 'Red', 'z')
    for a in (-1, 1):
        for b in (-1, 1):
            M.cyl((a * .2, 0, b * .19), (a * .2, .3, b * .19), .025, 'Iron', n=6)
    M.box((0, 1.0, -.25), (.32, .05, .03), 'Black', .01)
    M.text('POSTA', (0, .75, -.25), .12, 'White', .015)
    return M


@prop
def Kiosk():
    M = Mesh('Kiosk')
    M.prism(rounded(-1.5, -.9, 1.5, .9, .5, 5), 0, 1, 'FrameGreen')
    M.prism(rounded(-1.55, -.95, 1.55, .95, .5, 5), 1, 1.08, 'WoodPale')
    M.prism(rounded(-1.4, -.2, 1.4, .85, .3, 4), 1.05, 2.4, 'FrameGreen')
    M.box((0, 1.7, -.24), (2.5, 1.1, .05), 'Window')
    M.loft([[(p[0] * a, 2.4 + b, p[1] * a) for p in rounded(-1.8, -1.2, 1.8, 1.1, .6, 5)] for a, b in ((.95, 0), (1, .02), (1, .16), (.7, .5), (.3, .75), (.05, .8))], 'FrameGreen')
    M.ball((0, 3.3, 0), .1, 'Gold')
    M.text('EDICOLA', (0, 2.49, -1.21), .22, 'Gold', .04)
    for i in range(9):
        M.box((-1.2 + i * .3, 1.12, -.58), (.24, .03, .32), ['Red', 'Cream', 'Blue', 'Yellow', 'White', 'Pink'][i % 6], .005, tilt=(-14, 0))
        M.box((-1.2 + i * .3, .62, -.96), (.24, .32, .02), ['Yellow', 'Blue', 'White', 'Red', 'Teal', 'Cream'][i % 6])
    M.solid((0, 1.3, 0), (3, 2.6, 1.8))
    return M


@prop
def BusStop():
    M = Mesh('BusStop')
    for s in (-1, 1):
        for z in (-.55, .6):
            M.cyl((s * 1.7, 0, z), (s * 1.7, 2.35, z), .04, 'Iron', n=8)
        M.box((s * 1.7, 1.25, .02), (.03, 1.7, 1.05), 'Glass')
    M.box((0, 1.3, .62), (3.4, 1.7, .03), 'Glass')
    M.prism([(-1, 2.35), (.8, 2.4), (.8, 2.48), (.2, 2.56), (-.6, 2.52), (-1, 2.42)], -1.9, 1.9, 'Red', 'x')
    M.box((0, .46, .35), (2.4, .06, .38), 'Wood', .02)
    for s in (-1, 1):
        M.box((s * .9, .23, .35), (.07, .46, .3), 'Iron')
    M.box((1.25, 1.35, .55), (.8, 1.3, .06), 'Window', .02)
    M.text('ROYAL', (1.25, 1.5, .51), .2, 'Red', .01)
    M.cyl((-2.2, 0, -.5), (-2.2, 2.7, -.5), .035, 'Iron', n=8)
    M.cyl((-2.2, 2.6, -.53), (-2.2, 2.6, -.49), .26, 'Blue', n=20)
    M.text('7', (-2.2, 2.6, -.55), .34, 'White', .02)
    M.solid((0, 1.2, .62), (3.5, 2.4, .1))
    return M


@prop
def PhoneBox():
    M = Mesh('PhoneBox')
    M.box((0, .06, 0), (1, .12, 1), 'Red', .02)
    M.box((0, 2.42, 0), (1, .3, 1), 'Red', .06)
    M.loft([[(p[0] * a, 2.56 + b, p[1] * a) for p in rounded(-.45, -.45, .45, .45, .15, 4)] for a, b in ((1, 0), (.85, .1), (.4, .17))], 'Red')
    for a in (-1, 1):
        for b in (-1, 1):
            M.box((a * .44, 1.2, b * .44), (.1, 2.2, .1), 'Red', .02)
    for yaw in (0, 90, 180, 270):
        with M.at(yaw=yaw):
            M.box((0, 1.25, -.43), (.78, 2, .02), 'Glass')
            for i in range(6):
                M.box((0, .4 + i * .34, -.445), (.8, .03, .03), 'Red')
            for i in (-1, 1):
                M.box((i * .14, 1.25, -.445), (.03, 2, .03), 'Red')
            M.text('TELEFONO', (0, 2.44, -.51), .13, 'Cream', .015)
    M.solid((0, 1.3, 0), (1, 2.6, 1))
    return M


def crate(M, x, y, z, s=.5, yaw=0, fill=None):
    with M.at(x, y, z, yaw):
        for k in range(3):
            for q in (-1, 1):
                M.box((0, .07 + k * .13, q * s * .38), (s, .1, .022), 'WoodPale', .006)
                M.box((q * s * .49, .07 + k * .13, 0), (.022, .1, s * .76), 'WoodPale', .006)
        M.box((0, .02, 0), (s, .03, s * .76), 'WoodPale')
        if fill:
            r = random.Random(int(x * 100 + z * 10))
            for i in range(4):
                for j in range(3):
                    M.ball(((i - 1.5) * s * .22, .36, (j - 1) * s * .22), s * .125, fill, 9, 6, .1, i + j)


@prop
def Crates():
    M = Mesh('Crates')
    crate(M, 0, 0, 0, .6, 8)
    crate(M, .66, 0, .05, .6, -6, 'Orange')
    crate(M, .15, .42, .02, .55, 20, 'Red')
    M.solid((.3, .4, 0), (1.3, .8, .6))
    return M


@prop
def MarketStall():
    M = Mesh('MarketStall')
    for a in (-1, 1):
        for b in (-1, 1):
            M.cyl((a * 1.3, 0, b * .6), (a * 1.3, 2.3 if b < 0 else 2.6, b * .6), .035, 'WoodDark', n=8)
    M.box((0, .8, 0), (2.7, .06, 1.3), 'WoodPale', .015)
    M.box((0, .5, -.62), (2.7, .56, .04), 'FabricGreen', .01)
    for i, c in enumerate(('Orange', 'Red', 'Leaf1', 'Yellow', 'Purple')):
        crate(M, -1.05 + i * .52, .83, -.3, .5, 0, c)
        crate(M, -1.05 + i * .52, .83, .2, .5, 0, ('Yellow', 'Leaf0', 'Red', 'Orange', 'Leaf2')[i])
    n = 9
    for i in range(n):
        x = -1.5 + i * 3 / n
        M.prism([(-1.05, 2.12), (-.5, 2.36), (.1, 2.52), (.85, 2.6), (.85, 2.64), (.1, 2.57), (-.5, 2.41), (-1.05, 2.17)], x, x + 3 / n, 'FabricRed' if i % 2 else 'FabricCream', 'x')
    M.solid((0, .6, 0), (2.7, 1.2, 1.3))
    return M


@prop
def CafeSet():
    M = Mesh('CafeSet')
    M.lathe((0, 0, 0), [(.26, 0), (.25, .03), (.04, .06), (.035, .7), (.12, .72)], 'Iron', 14)
    M.cyl((0, .72, 0), (0, .75, 0), .38, 'Marble', n=26)
    for x, z in ((.12, .1), (-.14, -.05)):
        M.lathe((x, .75, z), [(.03, 0), (.045, .05), (.047, .06)], 'White', 12)
        M.cyl((x, .75, z), (x, .757, z), .07, 'White', n=14)
    for yaw in (90, 270):
        with M.at(yaw=yaw):
            z = .72
            M.cyl((0, .44, z), (0, .47, z), .21, 'WoodPale', n=18)
            for a, b in ((-1, -1), (1, -1), (-1, 1), (1, 1)):
                M.cyl((a * .15, .44, z + b * .14), (a * .19, 0, z + b * .19), .014, 'Iron', n=6)
            M.tube([(-.18, .45, z + .13), (-.17, .85, z + .2), (0, .95, z + .21), (.17, .85, z + .2), (.18, .45, z + .13)], .014, 'Iron', 6)
            M.box((0, .8, z + .2), (.3, .1, .02), 'WoodPale', .008)
    M.solid((0, .4, 0), (.7, .8, .7))
    return M


@prop
def Umbrella():
    M = Mesh('Umbrella')
    M.cyl((0, 0, 0), (0, 2.6, 0), .025, 'WoodPale', n=8)
    M.lathe((0, 0, 0), [(.28, 0), (.26, .07), (.06, .1)], 'StoneDark', 16)
    for i in range(12):
        a, b = i * TAU / 12, (i + 1) * TAU / 12
        c = 'FabricRed' if i % 2 else 'FabricCream'
        v = [(1.35 * m.cos(a), 2.12, 1.35 * m.sin(a)), (1.35 * m.cos(b), 2.12, 1.35 * m.sin(b)), (.7 * m.cos(b), 2.44, .7 * m.sin(b)), (.7 * m.cos(a), 2.44, .7 * m.sin(a)), (0, 2.6, 0)]
        w = [(x * .99, y - .03, z * .99) for x, y, z in v]
        d = [(1.35 * m.cos(a), 1.95, 1.35 * m.sin(a)), (1.35 * m.cos(b), 1.95, 1.35 * m.sin(b))]
        M.add(v + w, [(0, 1, 2, 3), (3, 2, 4), (8, 7, 6, 5), (9, 7, 8), (0, 5, 6, 1), (1, 6, 7, 2), (2, 7, 9, 4), (4, 9, 8, 3), (3, 8, 5, 0)], c)
        M.add([v[0], v[1], d[1], d[0]] + [(x * .98, y, z * .98) for x, y, z in (v[0], v[1], d[1], d[0])], [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)], c)
    return M


@prop
def Fountain():
    M = Mesh('Fountain')
    M.lathe((0, 0, 0), [(3.2, 0), (3.2, .14), (2.9, .2), (2.85, .55), (3.05, .62), (3.05, .72), (2.6, .72), (2.55, .3), (.1, .3)], 'Stone', 40)
    M.lathe((0, .3, 0), [(2.56, 0), (2.56, .24), (.05, .25)], 'Water', 40)
    M.lathe((0, .3, 0), [(.6, 0), (.5, .3), (.25, .5), (.22, 1.1), (.4, 1.25), (1.25, 1.5), (1.32, 1.6), (1.2, 1.6), (.2, 1.42), (.16, 2.1), (.3, 2.2), (.62, 2.4), (.66, 2.47), (.1, 2.42)], 'Marble', 32)
    M.lathe((0, 1.82, 0), [(1.18, 0), (1.18, .03), (.05, .04)], 'Water', 30)
    M.ball((0, 2.95, 0), (.18, .26, .18), 'Gold')
    for i in range(10):
        a = i * TAU / 10
        M.tube([(q * m.cos(a), y, q * m.sin(a)) for q, y in ((1.24, 1.86), (1.42, 1.8), (1.56, 1.4), (1.62, .56))], .02, 'Water', 5)
    M.solid((0, .4, 0), (5.2, .8, 5.2))
    return M


@prop
def Bollard():
    M = Mesh('Bollard')
    M.lathe((0, 0, 0), [(.1, 0), (.09, .06), (.07, .1), (.065, .72), (.09, .76), (.08, .84), (.03, .9)], 'Iron', 12)
    return M


@prop
def Planter():
    M = Mesh('Planter')
    M.lathe((0, 0, 0), [(.26, 0), (.3, .05), (.38, .5), (.43, .52), (.43, .6), (.36, .6), (.34, .5), (.05, .5)], 'RoofTile', 20)
    M.ball((0, .86, 0), (.42, .4, .42), 'Leaf2', 12, 8, .3, 2)
    for i in range(8):
        a = i * 2.4
        M.ball((.36 * m.cos(a), .95 + .08 * m.sin(i * 2), .36 * m.sin(a)), .06, ['Red', 'Pink', 'Yellow'][i % 3], 6, 4)
    M.solid((0, .4, 0), (.7, .8, .7))
    return M


@prop
def Can():
    M = Mesh('Can')
    M.lathe((0, 0, 0), [(.026, 0), (.033, .008), (.033, .108), (.027, .118)], 'Red', 14)
    M.cyl((0, .118, 0), (0, .12, 0), .026, 'Chrome', n=14)
    M.lathe((0, .045, 0), [(.0335, 0), (.0335, .03)], 'White', 14)
    return M


@prop
def Pole():
    M = Mesh('Pole')
    M.cyl((0, 0, 0), (0, 8, 0), .13, 'WoodDark', .09, 10)
    for y in (7.1, 7.6):
        M.box((0, y, 0), (1.9, .1, .1), 'WoodDark', .015)
        for x in (-.8, -.3, .3, .8):
            M.lathe((x, y + .05, 0), [(.03, 0), (.05, .06), (.03, .1), (.045, .14)], 'TilesTeal', 8)
    M.cyl((.25, 6.2, 0), (.25, 6.9, 0), .2, 'Steel', n=14)
    M.solid((0, 1.5, 0), (.25, 3, .25))
    return M


@prop
def GasStation():
    M = Mesh('GasStation')
    M.prism(rounded(-5.5, -3.2, 5.5, 3.2, 1.2, 6), 4, 4.5, 'White')
    M.prism(rounded(-5.55, -3.25, 5.55, 3.25, 1.2, 6), 4.12, 4.34, 'Red')
    M.text('STELLA', (0, 4.24, -3.3), .4, 'White', .06)
    for x in (-3, 3):
        M.lathe((x, 0, 0), [(.3, 0), (.26, .3), (.24, 3.5), (.5, 4)], 'White', 16)
        M.prism(rounded(x - 1.4, -.55, x + 1.4, .55, .5, 6), 0, .16, 'Curb')
        for q in (-.85, .85):
            M.box((x + q, .95, 0), (.62, 1.6, .5), 'Red', .08)
            M.box((x + q, 1.4, -.255), (.42, .3, .02), 'Screen', .01)
            M.box((x + q, 1.88, 0), (.66, .28, .54), 'White', .08)
            M.tube([(x + q + .32, 1.3, 0), (x + q + .45, .9, 0), (x + q + .42, .5, 0), (x + q + .34, .9, -.1)], .022, 'Rubber', 6)
        M.solid((x, 1, 0), (2.6, 2, .8))
        M.box((x, 3.97, 0), (1.6, .05, 1.6), 'Bulb', .02)
    return M


@prop
def Billboard():
    M = Mesh('Billboard')
    for s in (-1, 1):
        M.cyl((s * 2, 0, .2), (s * 2, 5, .2), .12, 'Iron')
    M.box((0, 5.2, 0), (6, 3, .2), 'Cream', .05)
    M.box((0, 5.2, -.09), (5.7, 2.7, .06), 'Red')
    M.text('ROYAL CASINO', (0, 5.9, -.14), .72, 'NeonGold', .05)
    M.text('il banco non perde mai', (0, 5.1, -.14), .38, 'White', .03)
    for i in range(3):
        M.cyl((-1.2 + i * 1.2, 4.35, -.12), (-1.2 + i * 1.2, 4.35, -.17), .32, ['White', 'Yellow', 'White'][i], n=24)
        M.cyl((-1.2 + i * 1.2, 4.35, -.16), (-1.2 + i * 1.2, 4.35, -.18), .2, 'Green', n=24)
    return M


@prop
def Basket():
    M = Mesh('Basket')
    M.cyl((0, 0, .5), (0, 3.1, .5), .1, 'Iron', n=16)
    M.tube([(0, 3.05, .5), (0, 3.4, .35), (0, 3.45, .06)], .07, 'Iron', 10)
    M.box((0, 3.5, 0), (1.8, 1.15, .07), 'White', .03)
    for a, b, w, h in ((0, 3.98, 1.7, .05), (0, 3.02, 1.7, .05), (-.83, 3.5, .05, 1), (.83, 3.5, .05, 1), (0, 3.56, .6, .045), (0, 3.2, .6, .045), (-.28, 3.38, .045, .4), (.28, 3.38, .045, .4)):
        M.box((a, b, -.04), (w, h, .012), 'Red')
    M.box((0, 3.1, -.08), (.16, .1, .14), 'Orange', .02)
    M.tube([(.24 * m.cos(i * TAU / 24), 3.1, -.38 + .24 * m.sin(i * TAU / 24)) for i in range(25)], .017, 'Orange', 7)
    for i in range(12):
        a = i * TAU / 12
        for q in (-.26, .26):
            M.cyl((.235 * m.cos(a), 3.1, -.38 + .235 * m.sin(a)), (.14 * m.cos(a + q), 2.66, -.38 + .14 * m.sin(a + q)), .007, 'White', n=4)
    M.solid((0, 1.6, .5), (.24, 3.2, .24))
    return M


@prop
def Door():
    """Anta con perno a x=0."""
    M = Mesh('Door')
    w = .73
    M.box((w / 2, 1.24, 0), (w, 2.44, .055), 'WoodDark', .012)
    M.box((w / 2, 1.5, 0), (w * .66, 1.5, .062), 'Glass', .01)
    for s in (-1, 1):
        M.cyl((w - .1, .95, s * .07), (w - .1, 1.3, s * .07), .016, 'Gold', n=8)
    return M


# ---------------------------------------------------------------- interni
@prop
def Washer():
    M = Mesh('Washer')
    M.box((0, .48, 0), (.74, .96, .72), 'White', .05, solid=True)
    M.box((0, 1.06, .22), (.74, .22, .26), 'Steel', .04)
    M.cyl((0, .47, -.355), (0, .47, -.4), .25, 'Chrome', n=28)
    M.ball((0, .47, -.385), (.2, .2, .07), 'Glass', 22, 10)
    M.box((-.18, 1.07, .085), (.2, .08, .02), 'Screen')
    for i in range(3):
        M.cyl((.08 + i * .11, 1.07, .1), (.08 + i * .11, 1.07, .06), .034, 'Black', n=12)
    M.box((.24, .83, -.365), (.14, .16, .03), 'Gold', .01)
    M.box((.24, .85, -.385), (.05, .012, .01), 'Black')
    return M


@prop
def LaundryBench():
    M = Mesh('LaundryBench')
    M.box((0, .45, 0), (1.8, .07, .42), 'Wood', .02)
    for s in (-1, 1):
        M.box((s * .75, .22, 0), (.07, .44, .36), 'Steel', .015)
    M.lathe((.55, .485, 0), [(.15, 0), (.21, .26), (.23, .28)], 'WoodPale', 16)
    for i in range(5):
        M.ball((.55 + .08 * m.cos(i * 2), .78, .08 * m.sin(i * 2)), (.12, .07, .1), ['FabricRed', 'FabricCream', 'FabricBlue'][i % 3], 9, 6, .3, i)
    M.solid((0, .3, 0), (1.8, .6, .42))
    return M


@prop
def Counter():
    M = Mesh('Counter')
    M.box((0, .5, 0), (2.4, 1, .6), 'WoodDark', .03, solid=True)
    for i in range(4):
        M.box((-.88 + i * .585, .5, -.31), (.48, .74, .04), 'Wood', .02)
    M.box((0, 1.03, 0), (2.55, .08, .74), 'MarbleDark', .025)
    M.box((.7, 1.2, .05), (.42, .24, .38), 'Steel', .04)
    M.box((.7, 1.4, .13), (.36, .24, .06), 'Screen', .02, tilt=(-14, 0))
    for i in range(3):
        for j in range(4):
            M.box((.58 + j * .08, 1.33 - i * .035, -.09 - i * .035), (.05, .025, .025), 'White', .006)
    return M


@prop
def Shelf():
    M = Mesh('Shelf')
    r = random.Random(4)
    M.box((0, .9, 0), (2, 1.8, .06), 'White')
    for s in (-1, 1):
        M.box((s * 1, .9, 0), (.05, 1.85, .7), 'Steel', .01)
    cols = ['Red', 'Yellow', 'Blue', 'Green', 'Orange', 'White', 'Pink', 'Teal', 'Purple', 'Cream']
    for k in range(4):
        y = .14 + k * .45
        M.box((0, y, 0), (2, .035, .7), 'Steel', .008)
        for q in (-1, 1):
            x = -.9
            while x < .88:
                w = r.uniform(.09, .2)
                h = r.uniform(.16, .33)
                c = r.choice(cols)
                if r.random() < .5:
                    M.lathe((x + w / 2, y + .02, q * .2), [(w * .42, 0), (w * .42, h * .7), (w * .2, h * .85), (w * .2, h)], c, 10)
                else:
                    M.box((x + w / 2, y + .02 + h / 2, q * .2), (w * .9, h, .2), c, .01)
                    M.box((x + w / 2, y + .02 + h / 2, q * .302), (w * .6, h * .4, .006), 'White')
                x += w + .02
    M.solid((0, .9, 0), (2, 1.8, .7))
    return M


@prop
def Fridge():
    M = Mesh('Fridge')
    M.box((0, 1, .02), (1.3, 2, .7), 'Red', .05, solid=True)
    M.box((0, .98, -.33), (1.16, 1.6, .06), 'Black')
    r = random.Random(8)
    for k in range(4):
        for i in range(9):
            M.lathe((-.5 + i * .125, .28 + k * .38, -.37), [(.045, 0), (.045, .17), (.018, .24), (.018, .28)], ['Green', 'Orange', 'Yellow', 'Blue', 'Red'][(i // 3 + k) % 5], 8)
        M.box((0, .27 + k * .38, -.37), (1.14, .02, .12), 'Chrome')
    M.box((0, 1.88, -.34), (1.2, .18, .04), 'Bulb', .01)
    for s in (-1, 1):
        M.box((s * .6, 1, -.45), (.05, 1.7, .04), 'Chrome', .01)
    return M


@prop
def ClothesRack():
    M = Mesh('ClothesRack')
    for s in (-1, 1):
        M.tube([(s * .8, 0, -.25), (s * .8, .05, 0), (s * .8, 1.5, 0)], .02, 'Gold', 7)
        M.cyl((s * .8, .03, -.25), (s * .8, .03, .25), .02, 'Gold', n=7)
    M.cyl((-.82, 1.5, 0), (.82, 1.5, 0), .02, 'Gold', n=8)
    cols = ['FabricRed', 'FabricBlue', 'FabricDark', 'FabricCream', 'FabricGreen', 'Leather']
    for i in range(10):
        x = -.68 + i * .15
        M.tube([(x, 1.52, 0), (x, 1.4, 0), (x, 1.33, .2)], .006, 'Chrome', 4)
        M.prism([(-.23, 1.3), (-.07, 1.4), (.07, 1.4), (.23, 1.3), (.27, .92), (.19, .9), (.18, .62), (-.18, .62), (-.19, .9), (-.27, .92)], x - .04, x + .04, cols[i % 6], 'x')
    M.solid((0, .8, 0), (1.7, 1.6, .5))
    return M


@prop
def Mannequin():
    M = Mesh('Mannequin')
    M.cyl((0, 0, 0), (0, .04, 0), .24, 'Gold', n=20)
    M.cyl((0, 0, 0), (0, .9, 0), .02, 'Gold', n=8)
    def ring(w, d, y):
        return [(w * m.cos(i * TAU / 18), y, d * m.sin(i * TAU / 18)) for i in range(18)]
    M.loft([ring(*q) for q in ((.17, .12, .72), (.2, .14, .9), (.16, .12, 1.08), (.21, .14, 1.3), (.22, .13, 1.42), (.08, .08, 1.5), (.06, .06, 1.58))], 'FabricDark')
    M.ball((0, 1.73, 0), (.1, .14, .115), 'Cream')
    for s in (-1, 1):
        M.tube([(s * .21, 1.4, 0), (s * .29, 1.12, .03), (s * .25, .86, -.08)], .055, 'FabricDark', 10)
        M.prism([(s * .015, 1.46), (s * .12, 1.4), (s * .02, 1.05)], -.155, -.13, 'FeltRed', 'z')
    M.box((0, 1.3, -.14), (.035, .3, .02), 'Gold', .005)
    return M


@prop
def Showcase():
    M = Mesh('Showcase')
    M.box((0, .45, 0), (1.6, .9, .6), 'WoodDark', .03, solid=True)
    M.box((0, .93, 0), (1.5, .05, .52), 'FabricBlue')
    r = random.Random(6)
    for i in range(6):
        x = -.6 + i * .24
        if i % 2:
            M.lathe((x, .955, 0), [(.045, 0), (.04, .1), (.02, .13)], 'White', 12)
            M.tube([(x + .055 * m.cos(a * TAU / 12), 1.04 + .03 * m.sin(a * TAU / 12), .055 * m.sin(a * TAU / 12)) for a in range(13)], .006, 'Gold', 5)
        else:
            M.box((x, .98, 0), (.09, .05, .09), 'FabricDark', .01)
            M.tube([(x + .02 * m.cos(a * TAU / 10), 1.025 + .02 * m.sin(a * TAU / 10), 0) for a in range(11)], .004, 'Gold', 5)
            M.ball((x, 1.055, 0), .013, 'NeonCyan', 6, 4)
    for a in (-1, 1):
        for b in (-1, 1):
            M.box((a * .78, 1.07, b * .28), (.02, .3, .02), 'Gold')
        M.box((0, 1.21, a * .28), (1.58, .02, .02), 'Gold')
        M.box((a * .78, 1.21, 0), (.02, .02, .56), 'Gold')
    return M


@prop
def SlotMachine():
    M = Mesh('SlotMachine')
    M.prism([(-.3, 0), (.3, 0), (.3, 1.75), (.1, 1.95), (-.12, 1.95), (-.2, 1.72), (-.14, 1.12), (-.34, .98), (-.34, .84), (-.28, .8)], -.36, .36, 'Red', 'x')
    for s in (-1, 1):
        M.prism([(-.31, 0), (.31, 0), (.31, 1.77), (.1, 1.98), (-.14, 1.98), (-.23, 1.72), (-.17, 1.12), (-.37, .98), (-.37, .82), (-.3, .78)], s * .36 - .025, s * .36 + .025, 'Gold', 'x')
    M.box((0, 1.4, -.17), (.6, .44, .06), 'Black', .02, tilt=(-7, 0))
    for i in range(3):
        M.box((-.19 + i * .19, 1.4, -.2), (.165, .34, .03), 'White', .01, tilt=(-7, 0))
        M.text('7', (-.19 + i * .19, 1.4, -.222), .2, 'NeonRed' if i != 1 else 'NeonGold', .01)
    M.box((0, 1.84, -.17), (.62, .2, .05), 'NeonGold', .02, tilt=(-10, 0))
    M.text('JACKPOT', (0, 1.84, -.215), .13, 'Red', .02)
    for i in range(5):
        M.cyl((-.2 + i * .1, .93, -.3), (-.2 + i * .1, .96, -.31), .03, ['NeonGreen', 'NeonCyan', 'NeonPink', 'NeonGold', 'NeonRed'][i], n=12)
    M.box((0, .5, -.31), (.5, .36, .03), 'NeonPink', .02)
    M.text('LUCKY', (0, .5, -.335), .16, 'White', .015)
    M.box((0, .2, -.36), (.4, .06, .16), 'Chrome', .02)
    M.cyl((.4, 1.15, -.05), (.44, 1.15, -.05), .06, 'Chrome', n=14)
    M.cyl((.44, 1.15, -.05), (.46, 1.55, -.12), .016, 'Chrome', n=8)
    M.ball((.46, 1.57, -.12), .05, 'Red')
    M.ball((0, 2.06, 0), (.1, .1, .1), 'NeonGold')
    M.solid((0, 1, 0), (.8, 2, .7))
    return M


def stool(M, x, z, mat='Leather'):
    M.lathe((x, 0, z), [(.2, 0), (.19, .03), (.03, .06), (.025, .66)], 'Gold', 14)
    M.lathe((x, .66, z), [(.17, 0), (.19, .03), (.18, .08), (.1, .1)], mat, 16)


def chips(M, x, y, z, seed=0):
    r = random.Random(seed)
    for i in range(4):
        n = r.randint(2, 7)
        c = ['Red', 'Blue', 'Green', 'Black', 'Purple'][r.randrange(5)]
        a, b = x + (i % 2) * .055, z + (i // 2) * .055
        M.cyl((a, y, b), (a, y + n * .009, b), .023, c, n=14)
        M.cyl((a, y + n * .009, b), (a, y + n * .009 + .001, b), .014, 'White', n=12)


def card(M, x, y, z, yaw=0, up=True):
    with M.at(x, y, z, yaw):
        M.box((0, .001, 0), (.063, .002, .09), 'White' if up else 'Red')
        if up:
            M.box((0, .0024, 0), (.018, .001, .024), 'Red')


def dtable(name, felt, title):
    M = Mesh(name)
    half = [(1.25 * m.cos(m.pi + i * m.pi / 20), -.0 + 1.05 * m.sin(m.pi + i * m.pi / 20)) for i in range(21)]
    M.prism([(a, b) for a, b in half] + [(1.25, .25), (-1.25, .25)], .86, .93, felt)
    M.tube([(a, .93, b) for a, b in [(-1.25, .25)] + half + [(1.25, .25)]], .06, 'Leather', 10)
    M.prism([(a * .93, b * .93) for a, b in half] + [(1.16, .2), (-1.16, .2)], .72, .87, 'WoodDark')
    for x, z in ((-.75, -.2), (.75, -.2), (0, -.6), (-.7, .15), (.7, .15)):
        M.lathe((x, 0, z), [(.09, 0), (.05, .12), (.05, .6), (.1, .74)], 'WoodDark', 12)
    M.box((0, .95, .12), (.75, .04, .13), 'Gold', .01)
    for i in range(8):
        M.cyl((-.32 + i * .09, .955, .12), (-.32 + i * .09, .985, .12), .032, ['Red', 'Blue', 'Green', 'Black'][i % 4], n=12)
    for i in range(5):
        a = m.pi + (i + .8) * m.pi / 5.6
        x, z = .82 * m.cos(a), .72 * m.sin(a)
        M.tube([(x + .08 * m.cos(q * TAU / 14), .932, z + .08 * m.sin(q * TAU / 14)) for q in range(15)], .003, 'Yellow', 4)
        chips(M, x, .931, z, i)
        card(M, x * .72, .931, z * .66, i * 9 - 18)
        card(M, x * .72 + .03, .934, z * .66 + .02, i * 9 - 12)
        stool(M, 1.62 * m.cos(a), 1.42 * m.sin(a))
    card(M, -.05, .931, -.12, 0, False)
    card(M, .05, .931, -.12)
    with M.at(0, .932, -.33):
        M.add(*flat_text(title, .095), 'Yellow')
    M.solid((0, .5, -.3), (2.5, 1, 1.4))
    return M


def flat_text(s, size):
    """Testo steso sul panno, leggibile da -z."""
    T = Mesh('t')
    T.text(s, (0, 0, 0), size, 'Yellow', .004)
    return [(x, -z, y) for x, y, z in T.v], T.f


@prop
def BlackjackTable():
    return dtable('BlackjackTable', 'Felt', 'BLACKJACK PAGA 3 A 2')


@prop
def BaccaratTable():
    return dtable('BaccaratTable', 'FeltRed', 'BANCO · PARI · PUNTO')


@prop
def RouletteTable():
    M = Mesh('RouletteTable')
    M.prism(rounded(-1.7, -.72, 1.7, .72, .3, 6), .84, .93, 'WoodDark')
    M.prism(rounded(-1.62, -.64, 1.62, .64, .24, 6), .925, .936, 'Felt')
    pts = rounded(-1.68, -.7, 1.68, .7, .3, 6)
    M.tube([(a, .95, b) for a, b in pts + pts[:1]], .05, 'Leather', 9)
    for x in (-1.2, 1.2):
        for z in (-.42, .42):
            M.lathe((x, 0, z), [(.12, 0), (.06, .14), (.055, .6), (.13, .84)], 'WoodDark', 14)
    cx = -1.0
    M.lathe((cx, .93, 0), [(.52, 0), (.56, .1), (.53, .14), (.47, .1), (.42, .07), (.05, .07)], 'Wood', 40)
    for i in range(38):
        a, b = i * TAU / 38, (i + 1) * TAU / 38
        M.add([(cx + r * m.cos(q), 1.003 + (.02 if r > .3 else 0) + h, r * m.sin(q)) for h in (0, .006) for r, q in ((.27, a), (.41, a), (.41, b), (.27, b))],
              [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)], 'Green' if i in (0, 19) else ['Red', 'Black'][i % 2])
    M.lathe((cx, 1, 0), [(.26, 0), (.1, .05), (.04, .07), (.03, .16), (.05, .18), (.01, .21)], 'Gold', 20)
    for i in range(4):
        a = i * TAU / 4
        M.cyl((cx, 1.13, 0), (cx + .13 * m.cos(a), 1.12, .13 * m.sin(a)), .009, 'Gold', n=6)
    M.ball((cx + .34, 1.04, .1), .014, 'White')
    for c in range(12):
        for q in range(3):
            n = c * 3 + q + 1
            red = n in (1, 3, 5, 7, 9, 12, 14, 16, 18, 19, 21, 23, 25, 27, 30, 32, 34, 36)
            M.box((-.2 + c * .14, .938, -.18 + q * .17), (.128, .004, .158), 'Red' if red else 'Black')
    for i in range(3):
        M.box((-.2 + .21 + i * .56, .938, -.36), (.54, .004, .13), 'Yellow')
    for i in range(6):
        chips(M, -.1 + i * .24, .94, -.1 + (i % 3) * .16, i)
        if i < 5:
            stool(M, -.5 + i * .5, -1.05)
    M.solid((0, .5, 0), (3.4, 1, 1.5))
    return M


@prop
def Bar():
    M = Mesh('Bar')
    M.prism([(-2, -.35), (2, -.35), (2, .35), (-2, .35)], 0, 1.02, 'WoodDark')
    for i in range(7):
        M.box((-1.7 + i * .567, .52, -.37), (.46, .8, .04), 'Wood', .02)
    M.box((0, 1.06, -.03), (4.2, .09, .86), 'Marble', .03)
    M.cyl((-2, .2, -.5), (2, .2, -.5), .025, 'Gold', n=8)
    M.box((0, 1.1, 1.5), (4, 2.2, .35), 'WoodDark', .02)
    r = random.Random(2)
    for k in range(3):
        M.box((0, 1.15 + k * .42, 1.25), (3.8, .04, .26), 'Wood', .01)
        for i in range(20):
            h = r.uniform(.2, .32)
            M.lathe((-1.8 + i * .19, 1.17 + k * .42, 1.22), [(.04, 0), (.042, h * .55), (.014, h * .75), (.014, h)], r.choice(['Green', 'Orange', 'Red', 'Glass', 'Yellow', 'Blue', 'Cream']), 8)
    M.box((0, 2.34, 1.2), (4.1, .1, .1), 'NeonGold', .02)
    M.box((-1.2, 1.28, .1), (.7, .38, .42), 'Steel', .06)
    for s in (-1, 1):
        M.cyl((-1.2 + s * .16, 1.2, -.14), (-1.2 + s * .16, 1.16, -.2), .035, 'Black', n=10)
    for i in range(3):
        M.lathe((.4 + i * .3, 1.105, -.15), [(.03, 0), (.045, .1), (.046, .11)], 'White', 12)
        stool(M, -1 + i * 1, -.8)
    M.solid((0, .6, 0), (4.1, 1.2, .8))
    M.solid((0, 1.1, 1.5), (4, 2.2, .4))
    return M


@prop
def Sofa():
    M = Mesh('Sofa')
    M.box((0, .24, 0), (2, .28, .8), 'FabricRed', .08)
    for s in (-1, 1):
        M.box((s * .47, .45, -.05), (.92, .2, .72), 'FabricRed', .08)
        M.box((s * 1.02, .42, 0), (.24, .6, .84), 'FabricRed', .1)
        for z in (-.3, .3):
            M.cyl((s * .85, 0, z), (s * .85, .12, z), .03, 'Gold', .045, 8)
        M.box((s * .47, .72, .3), (.92, .56, .24), 'FabricRed', .1, tilt=(-8, 0))
    M.solid((0, .4, 0), (2.2, .9, .85))
    return M


@prop
def Safe():
    M = Mesh('Safe')
    M.box((0, .55, 0), (.86, 1, .76), 'Iron', .06, solid=True)
    M.box((0, .55, -.385), (.72, .86, .05), 'Steel', .03)
    M.cyl((-.1, .62, -.4), (-.1, .62, -.45), .11, 'Chrome', n=24)
    for i in range(3):
        a = i * TAU / 3
        M.cyl((.2, .5, -.43), (.2 + .1 * m.cos(a), .5 + .1 * m.sin(a), -.45), .012, 'Gold', n=7)
    return M


@prop
def Mattress():
    M = Mesh('Mattress')
    M.box((0, .1, 0), (.95, .18, 2), 'FabricCream', .07)
    M.ball((0, .25, .75), (.33, .1, .2), 'White', 14, 8, .15, 2)
    M.box((.04, .2, -.35), (1, .06, 1.15), 'FabricGreen', .025)
    M.box((-.7, .1, .7), (.4, .18, .4), 'WoodPale', .02)
    M.lathe((-.7, .19, .7), [(.04, 0), (.04, .1), (.01, .12)], 'White', 10)
    M.ball((-.7, .34, .7), (.014, .03, .014), 'Bulb', 8, 6)
    return M


@prop
def Bed():
    M = Mesh('Bed')
    M.box((0, .28, 0), (1.5, .3, 2.1), 'Wood', .05, solid=True)
    M.box((0, .75, 1.04), (1.6, 1, .1), 'WoodDark', .08)
    M.box((0, .5, 0), (1.42, .22, 1.98), 'White', .08)
    M.box((0, .6, -.3), (1.54, .12, 1.4), 'FabricBlue', .05)
    for s in (-1, 1):
        M.ball((s * .36, .68, .72), (.32, .11, .2), 'FabricCream', 14, 8, .1, 1)
    return M


@prop
def Stove():
    M = Mesh('Stove')
    M.lathe((0, 0, 0), [(.3, .05), (.32, .8), (.3, .85)], 'Rust', 18)
    M.box((0, .4, -.31), (.3, .22, .05), 'NeonGold', .02)
    M.cyl((0, .8, 0), (0, 3.6, 0), .07, 'Iron', n=10)
    for i in range(3):
        a = i * TAU / 3
        M.cyl((.22 * m.cos(a), 0, .22 * m.sin(a)), (.22 * m.cos(a), .1, .22 * m.sin(a)), .03, 'Iron', n=6)
    M.solid((0, .5, 0), (.6, 1, .6))
    return M


@prop
def WorkDesk():
    M = Mesh('WorkDesk')
    M.box((0, .75, 0), (1.5, .06, .7), 'Wood', .015)
    for a in (-1, 1):
        for b in (-1, 1):
            M.box((a * .68, .36, b * .28), (.07, .72, .07), 'WoodDark', .01)
    M.box((-.4, .86, .1), (.44, .16, .3), 'Leather', .02)
    for i in range(6):
        M.box((.2 + (i % 3) * .12, .79 + (i // 3) * .03, -.05), (.1, .025, .18), 'Green', .004)
    M.lathe((.55, .78, .15), [(.09, 0), (.02, .03), (.015, .3)], 'Gold', 12)
    M.lathe((.55, 1.06, .15), [(.17, 0), (.08, .16)], 'Green', 16)
    M.ball((.55, 1.08, .15), .05, 'Bulb')
    M.solid((0, .4, 0), (1.5, .8, .7))
    return M


@prop
def Chandelier():
    M = Mesh('Chandelier')
    M.cyl((0, 0, 0), (0, -1, 0), .02, 'Gold')
    M.lathe((0, -1.35, 0), [(.03, 0), (.12, .1), (.05, .2), (.1, .3), (.03, .4)], 'Gold', 14)
    for k, r, y in ((8, .75, -1.15), (5, .4, -.85)):
        for i in range(k):
            a = i * TAU / k
            M.tube([(0, y - .05, 0), (r * .5 * m.cos(a), y - .18, r * .5 * m.sin(a)), (r * m.cos(a), y, r * m.sin(a))], .014, 'Gold', 5)
            M.lathe((r * m.cos(a), y, r * m.sin(a)), [(.05, 0), (.02, .02), (.018, .1)], 'White', 8)
            M.ball((r * m.cos(a), y + .14, r * m.sin(a)), (.025, .05, .025), 'Bulb', 8, 6)
            M.ball((r * m.cos(a), y - .08, r * m.sin(a)), (.02, .05, .02), 'Chrome', 6, 5)
    return M


@prop
def Coin():
    M = Mesh('Coin')
    M.cyl((-.0, -.008, 0), (0, .008, 0), .085, 'Gold', n=22)
    M.lathe((0, -.011, 0), [(.07, 0), (.088, 0), (.088, .022), (.07, .022)], 'Gold', 22)
    return M


@prop
def Bill():
    M = Mesh('Bill')
    g = [[(-.11 + i * .044, .012 * m.sin(i * 1.3), -.05 + j * .1) for i in range(6)] for j in range(2)]
    M.sheet(g, 'Green', True)
    M.sheet(g, 'Green', True, flip=True)
    return M


@prop
def Pigeon():
    """Piccione panciuto, collo cangiante, occhio tondo."""
    M = Mesh('Pigeon')
    rows = [(-.2, .012, .115, .008), (-.16, .034, .118, .02), (-.1, .062, .125, .05), (-.02, .078, .132, .07), (.05, .072, .145, .068), (.095, .05, .185, .052)]
    M.loft([[(w * m.cos(a), y + h * m.sin(a), z) for a in [i * TAU / 20 for i in range(20)]] for z, w, y, h in rows], 'Feather')
    M.loft([[(w * m.cos(a), y + .012 * m.sin(a), z + w * .95 * m.sin(a)) for a in [i * TAU / 18 for i in range(18)]] for y, w, z in ((.135, .058, .07), (.17, .05, .085), (.205, .038, .098), (.235, .034, .104))], 'FeatherNeck')
    M.ball((0, .256, .108), (.041, .04, .044), 'Feather', 20, 14)
    M.cyl((0, .25, .145), (0, .242, .186), .013, 'Orange', .003, 9); M.ball((0, .258, .15), (.012, .008, .01), 'White', 9, 6)
    M.prism([(-.03, -.17), (.03, -.17), (.062, -.3), (0, -.315), (-.062, -.3)], .105, .118, 'FeatherDark')
    for s in (-1, 1):
        M.ball((s * .034, .264, .124), (.008, .013, .013), 'Orange', 12, 8); M.ball((s * .04, .264, .126), (.004, .007, .007), 'Black', 9, 6)
        M.cyl((s * .028, .012, .012), (s * .028, .08, .0), .007, 'Orange', n=7)
        for a in (-35, 0, 35):
            M.cyl((s * .028, .008, .012), (s * .028 + .032 * m.sin(m.radians(a)), .004, .012 + .036 * m.cos(m.radians(a))), .005, 'Orange', .003, 5)
    return M


@prop
def PigeonWing():
    """Perno sul corpo, ala verso +x."""
    M = Mesh('PigeonWing')
    out = [(0, .07), (.09, .088), (.17, .06), (.25, -.01), (.23, -.06), (.15, -.1), (.06, -.12), (0, -.1)]
    M.prism(out, -.007, .007, 'Feather')
    for a, b in ((.05, .12), (.12, .19)):
        M.prism([(a, .06), (a + .035, .055), (b, -.09), (b - .035, -.1)], .007, .011, 'FeatherDark')
    M.prism([(.18, .045), (.25, -.01), (.23, -.06), (.17, -.03)], .007, .011, 'FeatherDark')
    return M


@prop
def Clothesline():
    M = Mesh('Clothesline')
    w = 10
    f = lambda x: -.5 * (1 - (2 * x / w) ** 2)
    M.tube([(-w / 2 + i * w / 16, f(-w / 2 + i * w / 16), 0) for i in range(17)], .008, 'White', 5)
    r = random.Random(4)
    for i in range(9):
        x = -3.7 + i * .92
        c = ['FabricRed', 'FabricCream', 'FabricBlue', 'White', 'FabricGreen', 'Yellow'][i % 6]
        y = f(x)
        k = r.uniform(.5, .8)
        if i % 3 == 0:
            M.prism([(x - .22, y), (x - .34, y - .16), (x - .24, y - .22), (x - .2, y - .16), (x - .2, y - k), (x + .2, y - k), (x + .2, y - .16), (x + .24, y - .22), (x + .34, y - .16), (x + .22, y)], -.012, .012, c, 'z')
        elif i % 3 == 1:
            M.prism([(x - .3, y), (x + .3, y), (x + .28, y - k), (x - .3, y - k - .05)], -.01, .01, c, 'z')
        else:
            for q in (-.1, .1):
                M.prism([(x + q - .05, y), (x + q + .05, y), (x + q + .05, y - .3), (x + q + .12, y - .38), (x + q - .04, y - .4)], -.01, .01, c, 'z')
    return M


@prop
def Ivy():
    """Rampicante da appoggiare a una parete rivolta a -z."""
    M = Mesh('Ivy')
    r = random.Random(9)
    for i in range(5):
        x = -1 + i * .5
        p = [(x + .12 * m.sin(j * 1.4 + i), j * .55, -.03) for j in range(3 + i % 3 + 2)]
        M.tube(p, .014, 'Bark', 5)
        for a in p:
            for k in range(6):
                M.ball((a[0] + r.uniform(-.24, .24), a[1] + r.uniform(-.28, .28), -.05 - r.random() * .05), (.085, .075, .03), ['Leaf0', 'Leaf2', 'Leaf1'][k % 3], 6, 4)
    return M


@prop
def Posters():
    M = Mesh('Posters')
    for i, (c, s, a) in enumerate((('Red', 'STASERA\nBOXE', 3), ('Cream', 'CIRCO\nORFEI', -4), ('Teal', 'GRAN\nBALLO', 2), ('Yellow', 'LOTTO\n$1000', -2))):
        with M.at(-1.05 + i * .7, .06 * (i % 2), 0):
            M.box((0, 0, 0), (.58, .84, .012), c, tilt=(0, a))
            M.text(s, (0, .12, -.012), .15, 'Black' if c in ('Cream', 'Yellow') else 'White', .006)
            M.cyl((0, -.24, -.004), (0, -.24, -.012), .11, 'White' if c == 'Red' else 'Red', n=20)
    return M


@prop
def Graffiti():
    M = Mesh('Graffiti')
    M.text('IL BANCO', (0, .3, 0), .78, 'NeonPink', .008)
    M.text('RIDE SEMPRE', (.1, -.36, 0), .5, 'Teal', .008)
    for i in range(5):
        M.cyl((-1.3 + i * .6, -.62, 0), (-1.3 + i * .6, -.85 - .1 * (i % 3), 0), .012, 'Teal', n=5)
    M.tube([(-1.75, .85, 0), (-1.45, 1.15, 0), (-1.2, .8, 0), (-.95, 1.15, 0), (-.65, .85, 0), (-1.75, .85, 0)], .03, 'Yellow', 5)
    return M


@prop
def Bicycle():
    M = Mesh('Bicycle')
    for z in (-.52, .52):
        M.tube([(0, .33 + .32 * m.sin(i * TAU / 24), z + .32 * m.cos(i * TAU / 24)) for i in range(25)], .018, 'Rubber', 7)
        for i in range(8):
            a = i * TAU / 8
            M.cyl((0, .33, z), (0, .33 + .31 * m.sin(a), z + .31 * m.cos(a)), .003, 'Chrome', n=4)
    for a, b in (((0, .33, -.52), (0, .36, -.05)), ((0, .33, -.52), (0, .78, -.18)), ((0, .36, -.05), (0, .8, -.2)), ((0, .36, -.05), (0, .74, .36)), ((0, .72, -.17), (0, .78, .35)), ((0, .33, .52), (0, .95, .33))):
        M.cyl(a, b, .018, 'Teal', n=8)
    M.ball((0, .86, -.22), (.07, .035, .13), 'Leather', 12, 7)
    M.tube([(-.26, .98, .22), (-.14, 1.0, .33), (.14, 1.0, .33), (.26, .98, .22)], .014, 'Chrome', 7)
    M.box((0, .86, .5), (.3, .2, .24), 'WoodPale', .02)
    return M


@prop
def Boat():
    """Barchetta di carta gigante: scultura del parco."""
    M = Mesh('Boat')
    M.loft([[(x * a, y, z * b) for x, z in ((1.6, 0), (.4, .5), (-.4, .5), (-1.6, 0), (-.4, -.5), (.4, -.5))] for y, a, b in ((0, .55, .5), (.75, 1, 1), (.78, .96, .92))], 'White', False)
    M.prism([(-.8, .7), (.8, .7), (0, 2.1)], -.06, .06, 'Cream', 'z')
    M.lathe((0, -.4, 0), [(1.1, 0), (1, .4)], 'StoneDark', 24)
    M.solid((0, .5, 0), (2.6, 1.4, 1))
    return M


@prop
def Beacon():
    """Segnale di missione: anello a terra e freccia sospesa."""
    M = Mesh('Beacon')
    M.lathe((0, .02, 0), [(.62, 0), (.74, 0), (.74, .05), (.62, .05), (.62, 0)], 'NeonGold', 36)
    return M


@prop
def Arrow():
    M = Mesh('Arrow')
    M.lathe((0, 0, 0), [(.01, 0), (.26, .36), (.1, .36), (.1, .74), (.01, .75)], 'NeonGold', 4)
    return M


@prop
def Beam():
    """Fascio dei proiettori, dal vertice verso +y."""
    M = Mesh('Beam')
    n = 20
    for a, b in ((0, 60),):
        ring = lambda y, r: [(r * m.cos(i * TAU / n), y, r * m.sin(i * TAU / n)) for i in range(n + 1)]
        M.sheet([ring(a, .35), ring(b, 5.2)], 'Beam', True)
        M.sheet([ring(a, .35), ring(b, 5.2)], 'Beam', True, flip=True)
    return M


@prop
def Parcel2():
    M = Mesh('Parcel2')
    M.box((0, .17, 0), (.5, .34, .38), 'WoodPale', .02)
    M.box((0, .17, 0), (.07, .35, .39), 'Red', .004)
    M.box((0, .17, 0), (.51, .35, .07), 'Red', .004)
    return M


@prop
def Jukebox():
    M = Mesh('Jukebox')
    M.prism(arch(0, 0, 1, 1.62, 16), -.32, .3, 'WoodDark', 'z')
    for r, c in ((.92, 'NeonPink'), (.8, 'NeonGold'), (.68, 'NeonCyan')):
        q = arch(0, .1, r, 1.42 - (.92 - r) * .5, 16)
        M.tube([(x, y, -.33) for x, y in q[1:-1]], .024, c, 7)
    M.prism(arch(0, .82, .52, .5, 12), -.36, -.3, 'Glass', 'z')
    M.cyl((0, 1.0, -.37), (0, 1.0, -.375), .17, 'Black', n=28)
    M.cyl((0, 1.0, -.376), (0, 1.0, -.38), .06, 'Red', n=20)
    for i in range(7):
        M.box((-.24 + i * .08, .56, -.33), (.045, .34, .03), 'Gold', .012)
    for i in range(8):
        M.box((-.23 + i * .066, .78, -.35), (.045, .03, .04), ['White', 'Red'][i % 2], .008)
    M.solid((0, .8, 0), (1, 1.6, .6))
    return M


@prop
def Statue():
    M = Mesh('Statue')
    M.lathe((0, 0, 0), [(.62, 0), (.62, .16), (.5, .24), (.46, .8), (.56, .9), (.56, 1)], 'MarbleDark', 28)
    for y, s, a in ((1.3, .56, 12), (1.83, .48, 40)):
        with M.at(0, y, 0, a):
            M.box((0, 0, 0), (s, s, s), 'Gold', .07)
            k = s / 2 + .004
            for yaw, n in ((0, 5), (90, 3), (180, 2), (270, 4)):
                with M.at(yaw=yaw):
                    for x, z in {5: ((-1, -1), (1, -1), (0, 0), (-1, 1), (1, 1)), 3: ((-1, -1), (0, 0), (1, 1)), 2: ((-1, -1), (1, 1)), 4: ((-1, -1), (1, -1), (-1, 1), (1, 1))}[n]:
                        M.ball((x * s * .24, z * s * .24, -k), (s * .075, s * .075, s * .025), 'Black', 12, 7)
    M.text('IL BANCO', (0, .56, -.49), .17, 'Gold', .03)
    M.solid((0, 1, 0), (1.1, 2, 1.1))
    return M


@prop
def Aquarium():
    M = Mesh('Aquarium')
    M.box((0, .4, 0), (2, .8, .6), 'WoodDark', .04, solid=True)
    M.box((0, 1.25, 0), (1.94, .86, .54), 'Screen', .02)
    M.box((0, .86, -.02), (1.96, .08, .58), 'Gold', .015)
    M.box((0, 1.72, 0), (2, .14, .6), 'WoodDark', .04)
    for i in range(7):
        x, y = -.8 + i * .26, 1.1 + .2 * m.sin(i * 2.3)
        c = ['Orange', 'Yellow', 'Pink'][i % 3]
        M.ball((x, y, -.28), (.07, .042, .012), c, 12, 7)
        M.prism([(x + .06, y), (x + .12, y + .045), (x + .12, y - .045)], -.288, -.272, c, 'z')
    for x in (-.7, .1, .66):
        for k in range(3):
            M.tube([(x + k * .05, .92, -.275), (x + k * .05 + .02, 1.1, -.275), (x + k * .05 - .015, 1.28 + k * .05, -.275)], .012, 'Leaf0', 5)
    return M


@prop
def Palm():
    M = Mesh('Palm')
    M.lathe((0, 0, 0), [(.2, 0), (.27, .4), (.24, .42), (.05, .38)], 'Gold', 16)
    M.cyl((0, .3, 0), (.04, 1.3, 0), .05, 'Bark', .035, 8)
    for i in range(9):
        a = i * 2.4
        pts = [(q * .8 * m.cos(a), 1.3 + .5 * m.sin(q * 2.4) - q * q * .35, q * .8 * m.sin(a)) for q in (0, .3, .6, 1)]
        for (p, q), w in zip(zip(pts, pts[1:]), (.05, .085, .05)):
            M.box(tuple((p[k] + q[k]) / 2 for k in range(3)), (.02, .02, .02), 'Leaf0')
            M.cyl(p, q, w, 'Leaf0', w * .7, 4)
    return M


@prop
def Barrel():
    M = Mesh('Barrel')
    M.lathe((0, 0, 0), [(.26, 0), (.32, .2), (.34, .45), (.32, .7), (.26, .9), (.24, .87), (.02, .87)], 'Wood', 20)
    for y, r in ((.15, .315), (.72, .32)):
        M.lathe((0, y, 0), [(r, 0), (r, .05)], 'Iron', 20)
    M.solid((0, .45, 0), (.6, .9, .6))
    return M


@prop
def Card():
    M = Mesh('Card')
    M.prism(rounded(-.036, -.052, .036, .052, .006, 3), -.0006, .0006, 'White')
    M.prism(rounded(-.032, -.048, .032, .048, .004, 3), -.0011, -.0005, 'Red')
    return M


def suit(name, face):
    M = Card()
    M.name = name
    if face == 'A':
        M.add([(x, .0008 + h, z) for h in (0, .0006) for x, z in ((0, .02), (.014, 0), (0, -.02), (-.014, 0))], [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)], 'Red')
    else:
        M.prism([(-.016, -.025), (.016, -.025), (.011, .004), (-.011, .004)], .0008, .0014, 'Purple')
        M.prism([(.009 * m.cos(i * TAU / 12), .012 + .01 * m.sin(i * TAU / 12)) for i in range(12)], .0008, .0014, 'Orange')
        M.prism([(-.01, .019), (.01, .019), (.012, .029), (.004, .024), (0, .031), (-.004, .024), (-.012, .029)], .0008, .0014, 'Yellow')
    for x, z, r in ((-.026, .039, 1), (.026, -.039, -1)):
        v, f = flat_text(face, .017)
        M.add([(x + a * r, .001 + b * .1, z + c * r) for a, b, c in v], f, 'Red')
    return M


@prop
def CardAce():
    return suit('CardAce', 'A')


@prop
def CardQueen():
    return suit('CardQueen', 'Q')


# ---------------------------------------------------------------- caverna e montagne
@prop
def Cave():
    """Covo: volta sfaccettata, imbocco a z=0 verso -z, fondo a z=13. Roccia a facce piane, niente trame rumorose."""
    M = Mesh('Cave')
    n, k = 18, 13

    def size(z):
        t = z / 13
        w = 2.15 + 2.1 * m.sin(min(1, t * 1.7) * m.pi / 2)
        h = 3.0 + 1.15 * m.sin(min(1, t * 1.5) * m.pi / 2)
        if t > .84:
            q = m.sqrt(max(.03, 1 - ((t - .84) / .162) ** 2))
            w, h = w * q, h * (.35 + .65 * q)
        return w, h

    def rings(grow, jit, seed):
        out = []
        for j in range(k + 1):
            z = 13 * j / k
            w, h = size(z)
            row = []
            for i in range(n + 1):
                a = m.pi * i / n
                q = 1 + jit * noise.noise(Vector((m.cos(a) * 1.6 + seed, m.sin(a) * 1.6, z * .4)))
                row.append((( w + grow) * m.copysign(abs(m.cos(a)) ** .7, m.cos(a)) * q, max(-.02, (h + grow) * m.sin(a) ** .72 * q) if 0 < i < n else -.02, z))
            out.append(row)
        return out
    g = rings(0, .16, 3)
    f = [[] for _ in range(2)]
    for j in range(k):
        for i in range(n):
            q = [g[j][i], g[j][i + 1], g[j + 1][i + 1], g[j + 1][i]]
            for tri in ((q[0], q[1], q[2]), (q[0], q[2], q[3])):
                M.add(list(tri), [(0, 1, 2)], 'CaveWall' if noise.noise(Vector((i * .7, j * .8, 2))) > -.12 else 'CaveDark', False, orient=False)
    end = g[-1]
    c = (0, 1.2, 13.05)
    for i in range(n):
        M.add([end[i], end[i + 1], c], [(0, 1, 2)], 'CaveWall', False, orient=False)
    M.sheet([[(-4.7 + i * .94, .07, -.45 + j * .7) for i in range(11)] for j in range(20)], 'CaveFloor', False)
    # guscio esterno e arco d'ingresso in blocchi
    o = rings(1.5, .3, 9)
    o[0] = [(x * .92, y * .95, .25) for x, y, z in o[0]]
    M.sheet(o, 'Rock', False, flip=True)
    w, h = size(0)
    for i in range(13):
        a = m.pi * i / 12
        c = ((w + .42) * m.cos(a), max(.28, (h + .38) * m.sin(a)), .05)
        with M.at(*c, 0):
            M.ball((0, 0, 0), (.62 + .1 * (i % 2), .56 + .08 * (i % 3), .55), 'RockDark' if i % 3 == 1 else 'Rock', 9, 6, .22, i)
    # travi di sostegno, tubo, lampadine
    for z in (1.6, 5.4, 9):
        w, h = size(z)
        for s in (-1, 1):
            M.box((s * (w - .42), 1.45, z), (.2, 2.9, .22), 'Wood', .03, tilt=(0, s * 3))
        M.box((0, min(3.05, h - .55), z), (w * 2 - .55, .22, .26), 'WoodDark', .03)
    pts = [(-2.0, 2.75, 1.6), (-2.7, 2.75, 5.4), (-2.9, 2.75, 9), (-2.2, 2.7, 11)]
    M.tube(pts, .085, 'Rust', 12)
    for p in pts[1:3]:
        M.cyl((p[0], p[1], p[2] - .14), (p[0], p[1], p[2] + .14), .13, 'Iron', n=14)
    M.cyl((-2.9, 2.7, 9), (-2.9, 2.35, 9), .05, 'Rust', n=10)
    wire = [(-1.55 + .1 * i * 1.55, 2.86 - .16 * m.sin(m.pi * (i % 10) / 10), 1.6 + i * .19) for i in range(41)]
    M.tube([(1.5 * m.sin(i * .5), 2.84 - .13 * abs(m.sin(i * .8)), 1.6 + i * .37) for i in range(21)], .012, 'Black', 5)
    for i in range(2, 21, 3):
        M.ball((1.5 * m.sin(i * .5), 2.72 - .13 * abs(m.sin(i * .8)), 1.6 + i * .37), .065, 'Bulb', 12, 8)
    for x, z, h in ((1.7, 3.4, .7), (-1.3, 7.2, .9), (.8, 10, .8), (2.4, 7.6, .6)):
        y = size(z)[1] * .86
        M.lathe((x, y - h, z), [(.02, 0), (.09, h * .5), (.2, h), (.24, h + .5)], 'CaveDark', 9)
    M.prism([(-1.75 + .75 * (1 + .18 * m.sin(3 * a)) * m.cos(a), 9.2 + .5 * m.sin(a)) for a in [i * TAU / 24 for i in range(24)]], .072, .085, 'Lake')
    for s in (-1, 1):
        M.solid((s * 3.5, 2, .3), (2.6, 4, 1)); M.solid((s * 4.45, 2, 7), (1.2, 4, 13))
    M.solid((0, 2, 13), (8, 4, 1)); M.solid((0, 4.8, 6.5), (9, 1, 13))
    return M


BOUND = (-66, -53, 264, 104)


def rim(d, n):
    """Punto e normale lungo un rettangolo raccordato, allontanato di d."""
    x0, z0, x1, z1 = BOUND
    r = 14
    segs = []
    for cx, cz, a in ((x1 - r, z1 - r, 0), (x0 + r, z1 - r, 90), (x0 + r, z0 + r, 180), (x1 - r, z0 + r, 270)):
        for i in range(9):
            t = m.radians(a + 90 * i / 8)
            segs.append((cx + r * m.cos(t), cz + r * m.sin(t), m.cos(t), m.sin(t)))
    out = []
    P = [np.array(s[:2]) for s in segs]
    L = [np.linalg.norm(P[(i + 1) % len(P)] - P[i]) for i in range(len(P))]
    tot = sum(L)
    for k in range(n):
        s = tot * k / n
        i = 0
        while s > L[i]:
            s -= L[i]
            i += 1
        a, b = segs[i], segs[(i + 1) % len(segs)]
        t = s / L[i]
        nx, nz = a[2] + (b[2] - a[2]) * t, a[3] + (b[3] - a[3]) * t
        q = m.hypot(nx, nz)
        out.append((a[0] + (b[0] - a[0]) * t + nx / q * d, a[1] + (b[1] - a[1]) * t + nz / q * d))
    return out


def ridge(x, z):
    h = 0
    a, f = 1, .018
    for i in range(4):
        h += a * (1 - abs(noise.noise(Vector((x * f + 40, z * f + 11, i * 7.3)))) * 2)
        a *= .42
        f *= 2.1
    return h / 1.75


def height(x, z, d):
    if d <= 0:
        return -.15
    r = max(0, ridge(x, z))
    # parete ripida subito fuori citta', poi creste alte
    return 5.5 * min(1, d / 5) * (.65 + .5 * r) + 82 * m.pow(min(1, d / 85), 1.35) * m.pow(r, 1.35) + 7 * min(1, d / 20)


@prop
def Mountains():
    M = Mesh('Mountains')
    ds = [-1, .6, 2.5, 5, 8, 12, 17, 23, 30, 38, 47, 57, 68, 80, 94, 110, 130]
    n = 560
    g = []
    for d in ds:
        row = []
        for i, (x, z) in enumerate(rim(d, n)):
            j = 0 if d < 3 else min(4, d * .1)
            x += j * noise.noise(Vector((x * .11, z * .11, d)))
            z += j * noise.noise(Vector((x * .11, z * .11, d + 50)))
            row.append((x, height(x, z, d), z))
        g.append(row)
    faces = {'Rock': [], 'Alpine': [], 'Snow': []}
    k = n
    v = [p for r in g for p in r]
    for j in range(len(ds) - 1):
        for i in range(n):
            q = (j * k + i, (j + 1) * k + i, (j + 1) * k + (i + 1) % k, j * k + (i + 1) % k)
            a, b, c, e = (np.array(v[t]) for t in q)
            nn = np.cross(c - a, e - b)
            up = abs(nn[1]) / (np.linalg.norm(nn) or 1)
            y = (a[1] + c[1]) / 2
            w = noise.noise(Vector((a[0] * .06, a[2] * .06, 3)))
            mt = 'Snow' if y > 50 + 12 * w and up > .3 else 'Alpine' if up > .62 + .12 * w and y < 40 else 'Rock'
            faces[mt].append(q)
    for mt, f in faces.items():
        used = sorted({i for q in f for i in q})
        ix = {i: t for t, i in enumerate(used)}
        M.add([v[i] for i in used], [tuple(ix[i] for i in q) for q in f], mt, True, orient=False)
    return M


def mountain_spots(count, seed=5):
    """Posizioni di pini e massi sui pendii."""
    r = random.Random(seed)
    out = []
    while len(out) < count:
        d = r.uniform(1.5, 42)
        ring = rim(d, 90)
        x, z = r.choice(ring)
        y = height(x, z, d)
        slope = abs(height(x, z, d + 1.5) - y)
        if y < 34 and slope < 3.2 and (abs(x) > 7 or z > 0):
            out.append((x, y, z, r))
    return out


@prop
def Forest():
    """Pini e massi dei pendii in un'unica mesh."""
    M = Mesh('Forest')
    kit = [ALL['PineA'](), ALL['PineB'](), ALL['RockA']()]
    for i, (x, y, z, r) in enumerate(mountain_spots(430)):
        q = kit[2 if i % 7 == 0 else i % 2]
        s = r.uniform(.75, 1.4) * (1.5 if i % 7 == 0 else 1)
        with M.at(x, y - .3, z, r.uniform(0, 360), s):
            for mt in q.slots:
                k = q.slots.index(mt)
                f = [(q.f[j], q.smooth[j]) for j in range(len(q.f)) if q.mat[j] == k]
                used = sorted({a for g, _ in f for a in g})
                ix = {a: b for b, a in enumerate(used)}
                M.add([q.v[a] for a in used], [tuple(ix[a] for a in g) for g, _ in f], mt, [e for _, e in f], orient=False)
    return M


# ---------------------------------------------------------------- 0.7: attivita', casse, campagna, porto, lungolago
def crateframe(M, w, h, d, mark, tone):
    M.box((0, h / 2, 0), (w, h, d), 'WoodPale', .02)
    for x in (-1, 1):
        for z in (-1, 1):
            M.box((x * w / 2, h / 2, z * d / 2), (.09, h + .02, .09), 'Wood', .012)
        for y in (.05, h - .05):
            M.box((x * w / 2, y, 0), (.09, .1, d), 'Wood', .012)
    for z in (-1, 1):
        for y in (.05, h - .05):
            M.box((0, y, z * d / 2), (w, .1, .09), 'Wood', .012)
    M.box((0, h * .55, -d / 2 - .02), (w * .62, h * .3, .03), tone, .01)
    M.text(mark, (0, h * .55, -d / 2 - .045), min(.2, w * .24), 'White', .012)


@prop
def SlotCrate():
    """Cassa da trasloco: ci sta una slot o un tavolo smontato."""
    M = Mesh('SlotCrate')
    crateframe(M, .78, 1.05, .78, 'SLOT', 'Red')
    return M


@prop
def Skateboard():
    M = Mesh('Skateboard')
    g = []
    for j in range(15):
        t = j / 14
        z = -.42 + .84 * t
        w = .105 * m.sqrt(max(.06, 1 - abs(2 * t - 1) ** 6))
        y = .115 + .06 * max(0, abs(2 * t - 1) - .68) / .32
        g.append([(x * w, y + .012 * abs(x), z) for x in (-1, -.5, 0, .5, 1)])
    M.sheet(g, 'Black')
    M.sheet([[(x, y - .014, z) for x, y, z in r] for r in g], 'Orange', True, flip=True)
    for z in (-.27, .27):
        M.box((0, .088, z), (.16, .025, .05), 'Steel', .008)
        for x in (-.09, .09):
            M.cyl((x - .02, .036, z), (x + .02, .036, z), .036, 'Cream', n=16)
    return M


@prop
def DiceTable():
    M = Mesh('DiceTable')
    out = rounded(-1.7, -.72, 1.7, .72, .5, 8)
    M.prism(out, .78, .9, 'WoodDark')
    M.prism(rounded(-1.58, -.6, 1.58, .6, .42, 8), .895, .912, 'FeltRed')
    for a, b in zip(out, out[1:] + out[:1]):
        L = m.hypot(b[0] - a[0], b[1] - a[1])
        if L > .02:
            M.box(((a[0] + b[0]) / 2, 1.0, (a[1] + b[1]) / 2), (L + .05, .24, .07) if abs(b[0] - a[0]) > abs(b[1] - a[1]) else (.07, .24, L + .05), 'WoodDark', .01)
    M.tube([(a, 1.13, b) for a, b in out + out[:1]], .055, 'Leather', 9)
    for x in (-1.15, 1.15):
        for z in (-.4, .4):
            M.lathe((x, 0, z), [(.12, 0), (.06, .14), (.055, .6), (.13, .8)], 'WoodDark', 14)
    for x in (-.95, .95):
        M.box((x, .915, 0), (.9, .005, .02), 'Yellow'); M.box((x, .915, -.3), (.9, .005, .02), 'Yellow'); M.box((x, .915, .3), (.9, .005, .02), 'Yellow')
        for i in range(5):
            M.box((x - .45 + i * .225, .915, 0), (.015, .005, .6), 'Yellow')
    for x, z, a in ((-.12, .05, 20), (.14, -.08, 50)):
        with M.at(x, .912, z, a):
            M.box((0, .045, 0), (.09, .09, .09), 'White', .014)
            M.ball((0, .091, 0), (.012, .003, .012), 'Black', 7, 4)
            for q in (-.024, .024):
                M.ball((q, .045 + q, -.046), (.011, .011, .003), 'Black', 7, 4)
    for i in range(5):
        chips(M, -1.1 + i * .55, .915, -.4 + .8 * (i % 2), i)
        stool(M, -1.3 + i * .65, -1.05)
    M.solid((0, .5, 0), (3.4, 1, 1.5))
    return M


@prop
def PokerTable():
    M = Mesh('PokerTable')
    oval = [(1.75 * m.copysign(abs(m.cos(i * TAU / 40)) ** .75, m.cos(i * TAU / 40)), .92 * m.copysign(abs(m.sin(i * TAU / 40)) ** .75, m.sin(i * TAU / 40))) for i in range(40)]
    M.prism(oval, .72, .84, 'WoodDark')
    M.prism([(a * .9, b * .84) for a, b in oval], .835, .85, 'Blue')
    M.tube([(a, .85, b) for a, b in oval + oval[:1]], .085, 'Leather', 11)
    M.tube([(a * .72, .852, b * .62) for a, b in oval + oval[:1]], .006, 'Yellow', 4)
    for x in (-.75, .75):
        M.lathe((x, 0, 0), [(.42, 0), (.4, .06), (.12, .16), (.1, .5), (.3, .72)], 'WoodDark', 20)
    for i in range(5):
        card(M, -.22 + i * .11, .852, 0, 0, i < 3)
    for i in range(6):
        a = m.pi * (1.02 + i * .19) if i < 6 else 0
        x, z = 1.2 * m.cos(a), .55 * m.sin(a)
        chips(M, x, .852, z, i)
        stool(M, 2.15 * m.cos(a), 1.42 * m.sin(a))
    for i in range(3):
        chips(M, .35 + i * .1, .852, .22, i + 7)
    M.solid((0, .45, 0), (3.5, .9, 1.8))
    return M


@prop
def FortuneWheel():
    """Ruota verticale con spicchi e lampadine."""
    M = Mesh('FortuneWheel')
    M.box((0, .16, .1), (1.7, .32, .9), 'WoodDark', .05)
    for x in (-.62, .62):
        M.cyl((x, .3, .12), (x * .2, 1.75, .12), .07, 'Gold', .06, 12)
    c = 1.85
    n = 16
    tone = ['Red', 'Cream', 'Blue', 'Gold', 'Green', 'Cream', 'Purple', 'Orange']
    M.cyl((0, c, .1), (0, c, -.02), 1.18, 'WoodDark', n=48)
    for i in range(n):
        a, b = i * TAU / n, (i + 1) * TAU / n
        M.prism([(0, c)] + [(1.06 * m.cos(a + (b - a) * k / 4), c + 1.06 * m.sin(a + (b - a) * k / 4)) for k in range(5)], -.05, -.015, tone[i % 8], 'z')
        M.ball((1.12 * m.cos(a), c + 1.12 * m.sin(a), -.05), .035, 'Bulb', 8, 6)
        M.cyl((1.02 * m.cos(a), c + 1.02 * m.sin(a), -.05), (1.02 * m.cos(a), c + 1.02 * m.sin(a), -.12), .014, 'Gold', n=6)
    M.lathe((0, 0, 0), [(.01, 0)], 'Gold', 4) if False else M.ball((0, c, -.06), (.16, .16, .07), 'Gold', 18, 10)
    M.prism([(-.09, c + 1.36), (.09, c + 1.36), (0, c + 1.1)], -.14, -.06, 'Red', 'z')
    M.text('FORTUNA', (0, .17, -.37), .22, 'Yellow', .02)
    M.solid((0, 1.4, .05), (1.8, 2.8, .9))
    return M


# --- arredi delle facciate
@prop
def CarLift():
    M = Mesh('CarLift')
    for x in (-1.45, 1.45):
        M.box((x, 1.5, 0), (.26, 3, .34), 'Blue', .03)
        M.box((x, .04, 0), (.6, .08, .9), 'Iron', .02)
        for z in (-.9, .9):
            M.cyl((x * .92, 1.28, 0), (x * .45, 1.28, z), .06, 'Yellow', n=8)
    M.box((0, 3.02, 0), (3.1, .14, .3), 'Blue', .03)
    for i in range(6):
        M.box((-1.45, .3 + i * .16, -.18), (.27, .08, .01), 'Yellow' if i % 2 else 'Black')
    for x in (-1.45, 1.45):
        M.solid((x, 1.5, 0), (.4, 3, .5))
    return M


@prop
def Tires():
    M = Mesh('Tires')
    for x, z, n in ((0, 0, 4), (.66, .1, 3), (.3, -.58, 2)):
        for i in range(n):
            M.lathe((x + .02 * (i % 2), i * .2, z), [(.17, 0), (.29, 0), (.33, .05), (.33, .15), (.29, .2), (.17, .2), (.15, .1), (.17, 0)], 'Rubber', 20)
    M.solid((.3, .4, -.1), (1.3, .8, 1.1))
    return M


@prop
def ToolBench():
    M = Mesh('ToolBench')
    M.box((0, .86, 0), (2.4, .08, .7), 'Wood', .015)
    M.box((0, .42, .05), (2.3, .8, .55), 'Red', .03)
    for i in range(4):
        for j in range(3):
            M.box((-.84 + i * .56, .2 + j * .24, -.24), (.5, .2, .02), 'Steel', .01)
            M.cyl((-.95 + i * .56, .22 + j * .24, -.265), (-.73 + i * .56, .22 + j * .24, -.265), .012, 'Chrome', n=6)
    M.box((0, 1.7, .33), (2.4, 1.1, .05), 'WoodPale', .01)
    for i in range(8):
        x = -1 + i * .28
        M.cyl((x, 1.4, .29), (x, 1.4 + .3 + .06 * (i % 3), .29), .018, ['Steel', 'Red', 'Yellow'][i % 3], n=7)
        M.ball((x, 1.74 + .06 * (i % 3), .29), (.045, .05, .02), 'Steel', 8, 6)
    M.box((.8, .98, -.05), (.3, .18, .2), 'Blue', .03)
    M.solid((0, .7, .05), (2.4, 1.4, .7))
    return M


@prop
def PizzaOven():
    M = Mesh('PizzaOven')
    M.box((0, .5, 0), (2, 1, 1.5), 'Brick', .03)
    M.box((0, 1.02, -.08), (2.1, .08, 1.7), 'StoneDark', .02)
    M.ball((0, 1.05, .1), (.98, .95, .72), 'Wall3', 30, 16)
    M.prism(arch(0, 1.06, .74, .52, 10), -.82, -.55, 'Brick', 'z')
    M.prism(arch(0, 1.07, .56, .42, 10), -.84, -.7, 'Black', 'z')
    M.ball((0, 1.16, -.8), (.2, .1, .05), 'Orange', 12, 8)
    M.ball((.08, 1.2, -.82), (.1, .12, .04), 'NeonGold', 10, 8)
    M.cyl((0, 1.9, .2), (0, 3.5, .2), .16, 'Iron', n=14)
    for i in range(4):
        M.cyl((-.7, .2 + .13 * i, -.77), (-.2, .2 + .13 * i, -.77), .06, 'Wood', n=8)
    M.solid((0, 1, 0), (2, 2, 1.5))
    return M


@prop
def PizzaTable():
    M = Mesh('PizzaTable')
    M.box((0, .74, 0), (1.1, .05, 1.1), 'Wood', .02)
    for i in range(5):
        for j in range(5):
            if (i + j) % 2 == 0:
                M.box((-.44 + i * .22, .772, -.44 + j * .22), (.22, .006, .22), 'Red')
            else:
                M.box((-.44 + i * .22, .772, -.44 + j * .22), (.22, .006, .22), 'White')
    M.lathe((0, 0, 0), [(.28, 0), (.05, .06), (.05, .72)], 'Iron', 14)
    M.cyl((0, .776, 0), (0, .79, 0), .24, 'Orange', n=24)
    M.cyl((0, .79, 0), (0, .796, 0), .2, 'Red', n=24)
    for i in range(6):
        M.ball((.12 * m.cos(i), .8, .12 * m.sin(i)), (.035, .008, .035), 'Cream', 8, 5)
    M.lathe((.36, .775, .3), [(.05, 0), (.05, .16), (.02, .22), (.02, .28)], 'Green', 10)
    for z in (-.85, .85):
        s = 1 if z > 0 else -1
        M.box((0, .45, z), (.44, .05, .42), 'WoodDark', .02)
        M.box((0, .74, z + s * .2), (.42, .5, .04), 'WoodDark', .02)
        for x in (-.18, .18):
            for q in (-.17, .17):
                M.cyl((x, 0, z + q), (x, .45, z + q), .02, 'WoodDark', n=6)
    M.solid((0, .5, 0), (1.1, 1, 1.9))
    return M


@prop
def BoxingRing():
    M = Mesh('BoxingRing')
    M.box((0, .28, 0), (4.6, .56, 4.6), 'FabricDark', .02)
    M.box((0, .58, 0), (4.6, .06, 4.6), 'Blue', .02)
    for i, (x, z) in enumerate(((-2.1, -2.1), (2.1, -2.1), (2.1, 2.1), (-2.1, 2.1))):
        M.cyl((x, .5, z), (x, 1.75, z), .06, 'Steel', n=12)
        M.cyl((x, .75, z), (x, 1.7, z), .13, ['Red', 'White', 'Blue', 'White'][i], n=12)
    for k, t in enumerate(('Red', 'White', 'Blue')):
        y = .92 + k * .3
        for a, b in (((-2.1, -2.1), (2.1, -2.1)), ((2.1, -2.1), (2.1, 2.1)), ((2.1, 2.1), (-2.1, 2.1)), ((-2.1, 2.1), (-2.1, -2.1))):
            M.cyl((a[0], y, a[1]), (b[0], y, b[1]), .025, t, n=8)
    M.solid((0, .9, 0), (4.6, 1.8, 4.6))
    return M


@prop
def PunchBag():
    M = Mesh('PunchBag')
    M.cyl((0, 3.3, 0), (0, 2.05, 0), .02, 'Iron', n=6)
    M.lathe((0, .8, 0), [(.02, 0), (.19, .04), (.21, .3), (.21, 1.05), (.17, 1.2), (.03, 1.26)], 'Red', 22)
    for y in (1.0, 1.75):
        M.lathe((0, y, 0), [(.215, 0), (.218, .05), (.215, .1)], 'Black', 22)
    M.solid((0, 1.4, 0), (.45, 1.3, .45))
    return M


@prop
def Dumbbells():
    M = Mesh('Dumbbells')
    for y in (.35, .8):
        M.box((0, y, 0), (2, .05, .4), 'Iron', .01, tilt=(-12, 0))
        for i in range(6):
            x = -.8 + i * .32
            M.cyl((x, y + .1, -.14), (x, y + .1, .14), .018, 'Chrome', n=8)
            for z in (-.13, .13):
                M.cyl((x, y + .1, z - .04), (x, y + .1, z + .04), .06 + .008 * i, 'Rubber', n=8)
    for x in (-.95, .95):
        M.box((x, .45, 0), (.06, .9, .4), 'Iron', .01)
    M.solid((0, .5, 0), (2, 1, .5))
    return M


@prop
def DanceFloor():
    M = Mesh('DanceFloor')
    M.box((0, .04, 0), (5.2, .08, 3.4), 'Black', .02)
    tone = ['NeonPink', 'NeonCyan', 'Purple', 'NeonGold']
    for i in range(6):
        for j in range(4):
            M.box((-2.12 + i * .85, .085, -1.27 + j * .85), (.78, .012, .78), tone[(i * 3 + j * 5 + i * j) % 4])
    return M


@prop
def DjBooth():
    M = Mesh('DjBooth')
    M.box((0, .55, 0), (2.4, 1.1, .7), 'Black', .04)
    for i in range(9):
        h = .2 + .5 * abs(m.sin(i * 1.7))
        M.box((-.96 + i * .24, .2 + h / 2, -.37), (.15, h, .02), 'NeonPink' if i % 2 else 'NeonCyan')
    for x in (-.65, .65):
        M.cyl((x, 1.1, 0), (x, 1.14, 0), .24, 'Steel', n=26)
        M.cyl((x, 1.14, 0), (x, 1.15, 0), .22, 'Rubber', n=26)
    M.box((0, 1.13, 0), (.4, .06, .4), 'Steel', .01)
    for x in (-1.75, 1.75):
        M.box((x, .95, .1), (.7, 1.9, .6), 'Black', .04)
        for y, r in ((.55, .24), (1.2, .24), (1.65, .1)):
            M.cyl((x, y, -.2), (x, y, -.23), r, 'Rubber', r * .8, 20)
    M.solid((0, .9, .05), (4.2, 1.8, .7))
    return M


# --- cartelli, campagna, porto, lago
def townsign(name, title, sub, tone):
    M = Mesh(name)
    for x in (-1.9, 1.9):
        M.cyl((x, 0, 0), (x, 2.75, 0), .07, 'Steel', n=10)
    M.box((0, 2.05, 0), (4.5, 1.35, .1), tone, .05)
    M.box((0, 2.05, -.04), (4.3, 1.15, .06), 'White', .04)
    M.box((0, 2.05, -.06), (4.18, 1.03, .05), tone, .03)
    M.text(title, (0, 2.2, -.1), min(.56, 5.6 / len(title)), 'White', .02)
    M.text(sub, (0, 1.72, -.1), .22, 'Yellow', .015)
    M.box((0, 2.05, .04), (4.3, 1.15, .06), 'White', .04); M.box((0, 2.05, .06), (4.18, 1.03, .05), tone, .03)
    M.text('ARRIVEDERCI', (0, 2.2, .1), .5, 'White', .02, yaw=180); M.text('e portate i soldi', (0, 1.72, .1), .22, 'Yellow', .015, yaw=180)
    M.solid((0, 1.4, 0), (4, 2.8, .2))
    return M


@prop
def SignBorgo():
    return townsign('SignBorgo', 'BORGO GROTTA', 'dove tutto comincia', 'Green')


@prop
def SignPorto():
    return townsign('SignPorto', 'PORTO RUGGINE', 'mani sporche, conti puliti', 'Blue')


@prop
def SignColle():
    return townsign('SignColle', 'COLLEFIORE', 'aria buona, lingue lunghe', 'Red')


@prop
def SignRiva():
    return townsign('SignRiva', 'RIVA D\'ORO', 'si prega di arrivare ricchi', 'Purple')


@prop
def HayBale():
    """Rotoballa: spirale di fieno sulle facce, spaghi attorno."""
    M = Mesh('HayBale')
    M.cyl((-.62, .72, 0), (.62, .72, 0), .72, 'Hay', n=36)
    for s in (-1, 1):
        M.tube([(s * .625, .72 + r * m.sin(a), r * m.cos(a)) for a, r in [(i * .42, .66 - i * .0125) for i in range(50)]], .022, 'HayDark', 5)
    for x in (-.35, 0, .35):
        M.tube([(x, .72 + .725 * m.sin(i * TAU / 30), .725 * m.cos(i * TAU / 30)) for i in range(31)], .012, 'HayDark', 5)
    M.solid((0, .7, 0), (1.3, 1.4, 1.3))
    return M


@prop
def VineRow():
    M = Mesh('VineRow')
    r = random.Random(4)
    for i in range(7):
        M.cyl((-6 + i * 2, 0, 0), (-6 + i * 2, 1.65, 0), .05, 'Wood', n=8)
    for y in (.8, 1.4):
        M.cyl((-6, y, 0), (6, y, 0), .012, 'Iron', n=5)
    for i in range(40):
        x = -5.85 + i * .3
        M.ball((x, 1.16 + r.uniform(-.14, .16), r.uniform(-.1, .1)), (r.uniform(.26, .36), r.uniform(.28, .4), r.uniform(.2, .28)), 'Vine' if i % 3 else 'VineDark', 10, 7, .25, i)
        if i % 4 == 0:
            for q in range(9):
                w = 2 - q // 4
                M.ball((x + .05 * ((q % 3) - 1), .82 - .045 * (q // 3), -.24 + .03 * (q % 2)), .036, 'Purple', 8, 6)
            M.cyl((x, 0, 0), (x + .1, .95, 0), .035, 'Bark', .025, 6)
    M.solid((0, .8, 0), (12, 1.6, .5))
    return M


@prop
def Fence():
    M = Mesh('Fence')
    for i in range(4):
        M.box((-4.5 + i * 3, .55, 0), (.14, 1.1, .14), 'Wood', .02)
    for y in (.45, .85):
        M.box((0, y, -.02), (12 - 3 + .4, .12, .05), 'WoodPale', .015)
    M.solid((0, .55, 0), (9.3, 1.1, .16))
    return M


@prop
def Barn():
    M = Mesh('Barn')
    M.box((0, 2.2, 4), (8, 4.4, 8), 'Red', .03)
    roof = [(-4.5, 4.2), (-3.4, 6.2), (0, 7.6), (3.4, 6.2), (4.5, 4.2), (4.2, 4.15), (0, 7.3), (-4.2, 4.15)]
    M.prism([(-4, 4.3), (-3.3, 6.05), (0, 7.4), (3.3, 6.05), (4, 4.3)], .02, 7.98, 'Red', 'z')
    for a, b in zip(roof[:4], roof[1:5]):
        M.prism([a, b, (b[0], b[1] + .16), (a[0], a[1] + .16)], -.4, 8.4, 'RoofSlate', 'z')
    M.box((0, 1.6, -.03), (3, 3.2, .1), 'WoodDark', .02)
    for s in (-1, 1):
        M.box((s * 1.55, 1.65, -.08), (.16, 3.4, .1), 'White')
    M.box((0, 3.35, -.08), (3.26, .16, .1), 'White')
    M.cyl((-1.4, .15, -.1), (1.4, 3.1, -.1), .07, 'White', n=4); M.cyl((1.4, .15, -.1), (-1.4, 3.1, -.1), .07, 'White', n=4)
    M.box((0, 5.6, -.03), (1.1, 1.1, .1), 'WoodDark', .02)
    M.solid((0, 3, 4), (8, 6, 8))
    return M


@prop
def Windmill():
    M = Mesh('Windmill')
    M.lathe((0, 0, 0), [(2.6, 0), (2.5, .5), (1.75, 7.5), (1.85, 7.8)], 'Wall9', 28)
    M.lathe((0, 7.8, 0), [(2.0, 0), (1.6, 1.0), (.7, 1.9), (.05, 2.1)], 'RoofTile', 28)
    M.prism(arch(0, 0, 1.2, 2.2, 8), -2.62, -2.3, 'WoodDark', 'z')
    for y in (3.4, 5.6):
        M.box((0, y, -2.2 + y * .06), (.7, .9, .5), 'FrameBlue', .04)
        M.box((0, y, -2.45 + y * .06), (.5, .7, .1), 'Window', .02)
    M.cyl((0, 7.9, -1.4), (0, 7.9, -2.5), .18, 'WoodDark', n=12)
    for i in range(4):
        a = m.radians(20 + i * 90)
        c, s = m.cos(a), m.sin(a)
        M.cyl((0, 7.9, -2.4), (4.6 * c, 7.9 + 4.6 * s, -2.4), .07, 'Wood', n=6)
        q = [(1 * c, 1 * s), (4.6 * c, 4.6 * s), (4.6 * c - 1 * s, 4.6 * s + 1 * c), (1 * c - 1 * s, 1 * s + 1 * c)]
        M.prism([(x, 7.9 + y) for x, y in q], -2.44, -2.4, 'Cream', 'z')
    M.solid((0, 3, 0), (4.4, 6, 4.4))
    return M


@prop
def Hill():
    """Collinetta erbosa da mettere lontano dalla strada."""
    M = Mesh('Hill')
    g = []
    for j in range(9):
        t = j / 8
        ring = []
        for i in range(37):
            a = i * TAU / 36
            r = 13 * (1 - t) * (1 + .12 * m.sin(3 * a + 1) + .07 * m.sin(5 * a))
            ring.append((r * m.cos(a), 5.2 * (1 - (1 - t) ** 2) ** 1.25 - .06, r * m.sin(a)))
        g.append(ring)
    M.sheet(g, 'Grass', True)
    M.solid((0, 1.8, 0), (13, 4, 13)); M.solid((0, 1, 0), (19, 2, 9)); M.solid((0, 1, 0), (9, 2, 19))
    return M


@prop
def Container():
    M = Mesh('Container')
    M.box((0, 1.3, 0), (2.4, 2.6, 6), 'CarC', .03)
    for i in range(19):
        z = -2.75 + i * .305
        for x in (-1.21, 1.21):
            M.box((x, 1.3, z), (.05, 2.3, .14), 'CarC')
    for x in (-.6, .6):
        M.cyl((x, .15, -3.04), (x, 2.45, -3.04), .03, 'Steel', n=6)
    M.box((0, 1.3, -3.01), (.03, 2.4, .04), 'Black')
    M.solid((0, 1.3, 0), (2.4, 2.6, 6))
    return M


@prop
def Crane():
    """Gru portuale."""
    M = Mesh('Crane')
    for x in (-2.4, 2.4):
        for z in (-2, 2):
            M.box((x, 4, z), (.45, 8, .45), 'Yellow', .04)
            M.box((x, .25, z), (.8, .5, .9), 'Iron', .05)
            M.solid((x, 4, z), (.6, 8, .6))
        M.box((x, 7.9, 0), (.45, .45, 4.4), 'Yellow', .04)
        M.cyl((x, 2, -2), (x, 7.6, 2), .1, 'Yellow', n=6)
    for z in (-2, 2):
        M.box((0, 7.9, z), (5.2, .45, .45), 'Yellow', .04)
    M.box((0, 9, 0), (2.6, 1.9, 2.8), 'Yellow', .08)
    M.box((0, 9.2, 1.45), (2, .9, .06), 'Window')
    for x in (-.5, .5):
        M.cyl((x, 9.6, 1), (x * .4, 17.5, 11), .13, 'Yellow', n=7)
    for i in range(9):
        t = (i + .5) / 9
        w = .5 * (1 - t) + .2 * t
        M.cyl((-w, 9.6 + 7.9 * t, 1 + 10 * t), (w, 9.6 + 7.9 * min(1, t + .05), 1 + 10 * min(1, t + .05)), .05, 'Yellow', n=5)
    M.cyl((0, 17.4, 11), (0, 6, 11), .03, 'Iron', n=5)
    M.box((0, 5.7, 11), (.5, .7, .3), 'Red', .06)
    return M


@prop
def Pier():
    """Dieci metri di pontile, da z=0 verso +z."""
    M = Mesh('Pier')
    for i in range(20):
        M.box((0, .1, .25 + i * .5), (3, .08, .46), 'WoodPale' if i % 3 else 'Wood', .01)
    for x in (-1.4, 1.4):
        M.box((x, 0, 5), (.16, .2, 10), 'WoodDark')
        for z in (.4, 3.4, 6.4, 9.4):
            M.cyl((x * 1.05, -1.2, z), (x * 1.05, .95, z), .1, 'WoodDark', n=9)
        M.tube([(x * 1.05, .85 - .14 * abs(m.sin(i * m.pi / 6)), .4 + i * .5) for i in range(19)], .02, 'Cream', 5)
        M.solid((x * 1.08, .6, 5), (.14, 1.4, 10))
    M.solid((0, 0, 5), (3, .28, 10))
    return M


@prop
def FishingBoat():
    M = Mesh('FishingBoat')
    g = []
    for j in range(13):
        t = j / 12
        z = -3.4 + 6.8 * t
        w = 1.35 * m.sqrt(max(.003, 1 - max(0, (t - .45) / .55) ** 2.2)) * (.85 + .15 * min(1, t * 5))
        up = .9 + .55 * max(0, t - .5) ** 1.5 * 2
        g.append([(-w, up, z), (-w * .96, .4, z), (-w * .6, -.25, z), (0, -.45, z), (w * .6, -.25, z), (w * .96, .4, z), (w, up, z)])
    M.sheet(g, 'Blue', True); M.sheet(g, 'Blue', True, flip=True)
    M.tube([r[0] for r in g], .06, 'White', 6); M.tube([r[-1] for r in g], .06, 'White', 6)
    M.box((0, .42, -.4), (2.1, .06, 5.2), 'WoodPale')
    M.box((0, 1.35, -1.2), (1.6, 1.8, 1.7), 'White', .08)
    M.box((0, 1.75, -.34), (1.3, .6, .06), 'Window'); M.box((0, 2.32, -1.2), (1.9, .12, 2), 'Red', .04)
    M.cyl((0, 2.3, -1.4), (0, 4.4, -1.4), .05, 'WoodDark', n=7)
    M.cyl((0, 4.2, -1.4), (0, 1.5, 3.1), .012, 'Black', n=4)
    for i in range(3):
        M.box((-.5 + i * .5, .62, 1.4), (.42, .34, .5), 'Orange', .03)
    M.box((0, .5, -3.35), (2.2, .9, .1), 'Blue', .02)
    return M


@prop
def Yacht():
    M = Mesh('Yacht')
    g = []
    for j in range(15):
        t = j / 14
        z = -6 + 12 * t
        w = 1.9 * m.sqrt(max(.003, 1 - max(0, (t - .4) / .6) ** 2))
        g.append([(-w, 1.5 + .5 * t, z), (-w * .9, .6, z), (-w * .5, -.3, z), (0, -.5, z), (w * .5, -.3, z), (w * .9, .6, z), (w, 1.5 + .5 * t, z)])
    M.sheet(g, 'White', True); M.sheet(g, 'White', True, flip=True)
    M.tube([r[0] for r in g], .06, 'Gold', 6); M.tube([r[-1] for r in g], .06, 'Gold', 6)
    M.box((0, 1.45, -1.2), (3.2, .1, 8.6), 'WoodPale')
    M.box((0, 2.2, -1.2), (2.6, 1.5, 5), 'White', .3); M.box((0, 2.35, -1.2), (2.66, .55, 4.4), 'Window', .1)
    M.box((0, 3.35, -1.8), (2.1, 1, 3), 'White', .25); M.box((0, 3.5, -1.8), (2.16, .4, 2.5), 'Window', .1)
    M.box((0, .7, -5.95), (3.3, 1.7, .1), 'White', .03); M.text('LA FORTUNA', (0, .95, -6.05), .32, 'Gold', .02)
    M.cyl((0, 3.8, -2.4), (0, 5.4, -2.9), .05, 'Steel', n=7)
    return M


@prop
def Lighthouse():
    M = Mesh('Lighthouse')
    M.ball((0, -.4, 0), (9, 1.6, 7), 'Rock', 26, 12, .14, 3)
    M.ball((0, .1, 0), (6.6, 1.3, 5), 'Grass', 24, 10, .08, 5)
    for i in range(5):
        y = 1 + i * 2.5
        a, b = 1.9 - i * .19, 1.9 - (i + 1) * .19
        M.cyl((0, y, 0), (0, y + 2.5, 0), a, 'White' if i % 2 else 'Red', b, 28)
    M.cyl((0, 13.5, 0), (0, 13.75, 0), 1.5, 'Iron', n=28)
    M.cyl((0, 13.7, 0), (0, 15.2, 0), .75, 'Bulb', n=18)
    for i in range(12):
        a = i * TAU / 12
        M.cyl((1.4 * m.cos(a), 13.7, 1.4 * m.sin(a)), (1.4 * m.cos(a), 14.6, 1.4 * m.sin(a)), .03, 'Iron', n=5)
    M.tube([(1.4 * m.cos(i * TAU / 24), 14.6, 1.4 * m.sin(i * TAU / 24)) for i in range(25)], .035, 'Iron', 5)
    M.lathe((0, 15.2, 0), [(1.0, 0), (.6, .6), (.08, 1.1), (.05, 1.6)], 'Red', 20)
    M.box((3.4, 1.9, .5), (2.4, 1.9, 2), 'Wall9', .03)
    M.prism([(-1.2, 0), (1.2, 0), (0, 1)], -.2, 2.4, 'RoofTile', 'z') if False else M.box((3.4, 2.95, .5), (2.8, .25, 2.4), 'RoofTile', .05)
    return M


@prop
def FerrisWheel():
    """Ruota panoramica sul lungolago: si vede da tutto il lago."""
    M = Mesh('FerrisWheel')
    c, R = 13, 11
    for z in (-1.3, 1.3):
        for i in range(48):
            a, b = i * TAU / 48, (i + 1) * TAU / 48
            for r in (R, R * .72):
                M.cyl((r * m.cos(a), c + r * m.sin(a), z), (r * m.cos(b), c + r * m.sin(b), z), .08, 'White', n=5, caps=False)
        for i in range(12):
            a = i * TAU / 12
            M.cyl((0, c, z), (R * m.cos(a), c + R * m.sin(a), z), .05, 'White', n=5)
            M.ball((R * m.cos(a), c + R * m.sin(a), z), .16, ['NeonPink', 'NeonCyan', 'NeonGold'][i % 3], 9, 6)
            M.ball((R * .72 * m.cos(a + .26), c + R * .72 * m.sin(a + .26), z), .12, 'Bulb', 8, 6)
        for s in (-1, 1):
            M.cyl((s * 5, 0, z * 2.2), (0, c, z * 1.2), .24, 'Blue', .16, 10)
            M.solid((s * 4.6, 1.2, z * 2.2), (1, 2.4, .8))
    M.cyl((0, c, -1.9), (0, c, 1.9), .45, 'Gold', n=18)
    for i in range(12):
        a = i * TAU / 12
        x, y = R * m.cos(a), c + R * m.sin(a)
        t = ['Red', 'Yellow', 'Teal', 'Purple', 'Orange', 'Green'][i % 6]
        M.lathe((x, y - 1.75, 0), [(.3, 0), (.72, .2), (.8, .7), (.76, .75)], t, 16)
        M.lathe((x, y - .35, 0), [(.95, 0), (.5, .28), (.05, .36)], t, 16)
        for q in (-.6, .6):
            M.cyl((x + q, y - 1.1, 0), (x + q, y - .3, 0), .03, 'White', n=5)
        M.cyl((x, y, -1.3), (x, y, 1.3), .05, 'Steel', n=6)
    M.box((0, .2, 0), (6, .4, 3.4), 'WoodPale', .04)
    M.solid((0, .2, 0), (6, .4, 3.4))
    return M


@prop
def Sunbed():
    M = Mesh('Sunbed')
    M.box((0, .32, .2), (.66, .07, 1.3), 'White', .03); M.box((0, .52, -.62), (.66, .07, .7), 'White', .03, tilt=(-38, 0))
    M.box((0, .37, .2), (.6, .05, 1.26), 'Teal', .03)
    for x in (-.28, .28):
        for z in (-.3, .7):
            M.cyl((x, 0, z), (x, .3, z), .025, 'Steel', n=6)
    M.cyl((.75, 0, -.4), (.75, 2.2, -.4), .03, 'White', n=8)
    M.lathe((.75, 1.95, -.4), [(1.15, 0), (.6, .28), (.03, .4)], 'FabricRed', 12)
    M.solid((0, .3, 0), (.7, .6, 1.8))
    return M


@prop
def BellTower():
    """Campanile di Collefiore."""
    M = Mesh('BellTower')
    M.box((0, 7, 0), (3.8, 14, 3.8), 'BrickPale', .04)
    for y in (4.5, 9.4, 13.9):
        M.box((0, y, 0), (4.2, .3, 4.2), 'Stone', .05)
    for x in (-1.6, 1.6):
        for z in (-1.6, 1.6):
            M.box((x, 15.6, z), (.6, 3.4, .6), 'BrickPale', .03)
    M.box((0, 17.4, 0), (4.3, .35, 4.3), 'Stone', .05)
    M.lathe((0, 15, 0), [(.75, 0), (.7, .15), (.5, .9), (.25, 1.2), (.05, 1.3)], 'Gold', 22)
    M.cyl((0, 16.3, 0), (0, 17.2, 0), .06, 'Iron', n=6)
    M.lathe((0, 17.5, 0), [(2.9, 0), (1.6, 2.2), (.1, 4.4)], 'RoofTile', 4)
    M.ball((0, 22.1, 0), .22, 'Gold')
    M.cyl((0, 11.6, -1.9), (0, 11.6, -2.0), 1.05, 'White', n=32)
    for a, L, r in ((60, .55, .05), (-30, .85, .035)):
        M.cyl((0, 11.6, -2.03), (L * m.sin(m.radians(a)), 11.6 + L * m.cos(m.radians(a)), -2.03), r, 'Black', n=6)
    M.prism(arch(0, 0, 1.3, 2.6, 8), -1.98, -1.8, 'WoodDark', 'z')
    M.solid((0, 7, 0), (3.8, 14, 3.8))
    return M


@prop
def Warehouse():
    """Magazzino all'ingrosso del porto: si ritirano le casse."""
    M = Mesh('Warehouse')
    M.box((0, 3, 5), (14, 6, 10), 'Steel', .03)
    for i in range(28):
        M.box((-6.8 + i * .504, 3, -.02), (.12, 5.8, .06), 'Teal')
    M.prism([(-7.3, 5.9), (0, 8.2), (7.3, 5.9), (7.3, 6.15), (0, 8.45), (-7.3, 6.15)], -.5, 10.4, 'Rust', 'z')
    M.prism([(-7, 6), (0, 8.2), (7, 6)], .02, 9.98, 'Teal', 'z')
    for x in (-3.4, 3.4):
        M.box((x, 1.9, -.08), (4.2, 3.8, .12), 'Iron', .02)
        for k in range(9):
            M.box((x, .3 + k * .42, -.16), (4, .05, .05), 'Steel')
    M.box((0, 4.9, -.2), (8.5, 1.1, .2), 'Black', .05)
    M.text('MAGAZZINO', (0, 4.88, -.36), .85, 'NeonGold', .06)
    M.solid((0, 3, 5), (14, 6, 10))
    return M


@prop
def NoteBuoy():
    M = Mesh('NoteBuoy')
    M.lathe((0, -.3, 0), [(.5, 0), (.6, .3), (.5, .55), (.12, 1.3), (.1, 1.5)], 'Red', 16)
    M.ball((0, 1.35, 0), .14, 'Bulb', 9, 7)
    return M


# ---------------------------------------------------------------- 0.8: ponte, galleria, interni
def hump(x):
    """Quota del ponte: stessa curva in City.cs."""
    return 2.4 * (.5 - .5 * m.cos(TAU * (x - 70) / 62)) if 70 < x < 132 else 0


@prop
def Bridge():
    """Ponte ad arco sul canale, coordinate del mondo: x 70-132, asse z=22."""
    M = Mesh('Bridge')
    n = 62
    xs = [70 + i for i in range(n + 1)]
    M.sheet([[(x, hump(x) + .004, 22 - 4.6) for x in xs], [(x, hump(x) + .004, 22 + 4.6) for x in xs]], 'Asphalt', True)
    M.sheet([[(x, hump(x) - .5, 22 - 6.1) for x in xs], [(x, hump(x) - .5, 22 + 6.1) for x in xs]], 'StoneDark', True, flip=True)
    for s in (-1, 1):
        a, b = sorted((22 + s * 4.5, 22 + s * 6.1))
        M.sheet([[(x, hump(x) + .14, a) for x in xs], [(x, hump(x) + .14, b) for x in xs]], 'Paving', True)
        for z, y0, y1, fl in ((22 + s * 4.5, 0, .14, s < 0), (22 + s * 6.1, -.5, .14, s > 0)):
            M.sheet([[(x, hump(x) + y0, z) for x in xs], [(x, hump(x) + y1, z) for x in xs]], 'Curb', True, flip=not fl); M.sheet([[(x, hump(x) + y0, z) for x in xs], [(x, hump(x) + y1, z) for x in xs]], 'Curb', True, flip=fl)
        z = 22 + s * 5.95
        for i in range(0, n + 1, 2):
            x = 70 + i
            M.box((x, hump(x) + .66, z), (.12, 1.05, .12), 'Stone', .02)
        for y, r in ((1.18, .07), (.75, .03), (.45, .03)):
            M.tube([(x, hump(x) + y, z) for x in xs[::2]], r, 'Iron' if r < .05 else 'Stone', 8)
        # arco d'acciaio sopra l'impalcato
        arc = [(76 + 50 * i / 24, hump(76 + 50 * i / 24) + 7.6 * m.sin(m.pi * i / 24), 22 + s * 6.35) for i in range(25)]
        M.tube(arc, .24, 'Red', 10)
        for i in range(2, 23, 2):
            x, y, zz = arc[i]
            M.cyl((x, hump(x), zz), (x, y, zz), .055, 'Red', n=7)
        for i in range(0, n, 4):
            x = 72 + i
            M.solid((x, hump(x) + .7, z), (4.05, 1.5, .3))
    for i in (5, 9, 12, 15, 19):
        x = 76 + 50 * i / 24
        y = hump(x) + 7.6 * m.sin(m.pi * i / 24)
        M.cyl((x, y, 15.65), (x, y, 28.35), .12, 'Red', n=9)
    for x in (87, 115):
        M.box((x, -1.2, 22), (2.6, 4.6, 11), 'Stone', .2); M.box((x, hump(x) - .75, 22), (3.2, .5, 12), 'StoneDark', .1)
    for i in range(31):
        M.box((71 + i * 2, hump(71 + i * 2) + .012, 22), (1.1, .008, .13), 'LineGold')
    for i in range(124):
        x = 70.25 + i * .5
        M.solid((x, hump(x) / 2 - .5, 22), (.52, hump(x) + 1, 12.2))
    for s in (-1, 1):
        for i in range(124):
            x = 70.25 + i * .5
            if i % 2 == 0:
                M.solid((x + .25, hump(x + .25) - .3 + .07, 22 + s * 5.3), (1.02, .88, 1.6))
    return M


@prop
def Tunnel():
    """Sperone roccioso con galleria lungo z=66, x 75-127."""
    M = Mesh('Tunnel')
    xs = [74.5, 77] + [77 + i * 3 for i in range(1, 16)] + [125, 127.5]
    zs = [47.5, 49, 52, 55.5, 59.2, 62.5, 66, 69.5, 72.8, 76, 80, 84, 88, 92, 97, 102, 108]

    def top(x, z):
        d = min(x - 74.5, 127.5 - x, z - 47.5)
        if d <= 0:
            return -1.8 if z <= 47.5 else -.1
        q = noise.noise(Vector((x * .07, z * .07, 4)))
        return max(8.4 if d >= 2.4 else 2, (11 + 9 * q) * min(1, d / 5) ** .5) + max(0, z - 74) * .75 * min(1, d / 9)
    for j in range(len(zs) - 1):
        for i in range(len(xs) - 1):
            if i in (0, len(xs) - 2) and zs[j] >= 59.2 and zs[j + 1] <= 72.8:
                continue
            q = [(x, top(x, z), z) for x, z in ((xs[i], zs[j]), (xs[i + 1], zs[j]), (xs[i + 1], zs[j + 1]), (xs[i], zs[j + 1]))]
            for tri in ((0, 1, 2), (0, 2, 3)):
                p = [np.array(q[t_]) for t_ in tri]
                nn = np.cross(p[1] - p[0], p[2] - p[0])
                up = abs(nn[1]) / (np.linalg.norm(nn) or 1)
                y = sum(v[1] for v in p) / 3
                M.add([q[t_] for t_ in tri], [(0, 1, 2)], 'Alpine' if up > .74 and y < 24 else 'Rock', False, orient=False)
    # portali in pietra, volta illuminata, carreggiata
    arch_ = [(66 + 5.9 * m.cos(a), 2.1 + 4.3 * m.sin(a)) for a in np.linspace(0, m.pi, 17)]
    face = [(59.0, -.1), (59.0, 9.6), (73.0, 9.6), (73.0, -.1), (71.9, -.1)] + arch_ + [(60.1, -.1)]
    for a, b in ((74.2, 77.4), (124.6, 127.8)):
        M.prism(face, a, b, 'Stone', 'x')
        M.prism([(58.6, 9.6), (73.4, 9.6), (72.6, 10.5), (59.4, 10.5)], a - .2, b + .2, 'StoneDark', 'x')
    for i in range(1, 16):
        z, y = arch_[i]
        for x in (74.05, 127.95):
            M.box((x, y + .2 * m.sin(m.pi * i / 16), z + .2 * m.cos(m.pi * i / 16)), (.34, .62, 1.16), 'StoneDark', .06)
    prof = [(71.9, 0)] + arch_ + [(60.1, 0)]
    M.sheet([[(x, y, z) for z, y in prof] for x in (77.2, 90, 101, 112, 124.8)], 'Wall9', True); M.sheet([[(x, y, z) for z, y in prof] for x in (77.2, 90, 101, 112, 124.8)], 'Wall9', True, flip=True)
    for i in range(12):
        x = 78.5 + i * 4.1
        M.box((x, 6.2, 66), (1.9, .1, .4), 'Bulb', .02)
        for s in (-1, 1):
            M.box((x, 1.1, 66 + s * 5.82), (.5, .16, .05), 'Orange')
    M.box((101, -.09, 66), (58.4, .18, 9), 'Asphalt')
    for s in (-1, 1):
        M.box((101, .06, 66 + s * 5.25), (52, .16, 1.4), 'Curb', .02)
        M.solid((101, .06, 66 + s * 5.25), (52, .16, 1.4))
        M.box((101, .004, 66 + s * 4.2), (58, .006, .12), 'Line')
    for i in range(14):
        M.box((74 + i * 4, .004, 66), (2, .006, .13), 'LineGold')
    M.text('GALLERIA DEL BANCO', (74.12, 8.2, 66), .8, 'NeonGold', .06, yaw=90); M.text('GALLERIA DEL BANCO', (127.88, 8.2, 66), .8, 'NeonGold', .06, yaw=-90)
    M.solid((101, 5, 53.8), (52.8, 12, 12.6)); M.solid((101, 6, 91), (52.8, 14, 38.2)); M.solid((101, 9.2, 66), (53.6, 5.6, 14))
    return M


def framed(name, tone, draw):
    M = Mesh(name)
    M.box((0, 0, -.02), (1.1, .82, .05), 'WoodDark', .02); M.box((0, 0, -.05), (.96, .68, .02), 'Cream')
    draw(M)
    return M


@prop
def PaintingA():
    def d(M):
        M.box((0, .1, -.064), (.92, .44, .008), 'Teal'); M.prism([(-.44, -.16), (-.2, .2), (0, -.02), (.18, .26), (.44, -.16)], -.074, -.066, 'StoneDark', 'z'); M.box((0, -.23, -.07), (.92, .16, .01), 'Green'); M.cyl((.28, .22, -.068), (.28, .22, -.078), .07, 'Yellow', n=20)
    return framed('PaintingA', 'Teal', d)


@prop
def PaintingB():
    def d(M):
        M.box((0, 0, -.064), (.92, .64, .008), 'FabricRed'); M.lathe((0, -.26, -.09), [(.1, 0), (.14, .05), (.12, .2), (.05, .26)], 'Gold', 16)
        for i in range(7):
            M.ball((-.2 + i * .066, .06 + .1 * m.sin(i * 1.3), -.09), (.055, .055, .02), ['Pink', 'Yellow', 'Cream'][i % 3], 12, 8)
    return framed('PaintingB', 'Red', d)


@prop
def Rug():
    M = Mesh('Rug')
    M.prism(rounded(-1.6, -1.1, 1.6, 1.1, .08, 3), 0, .014, 'FabricRed'); M.prism(rounded(-1.45, -.95, 1.45, .95, .06, 3), .012, .018, 'FabricCream'); M.prism(rounded(-1.32, -.82, 1.32, .82, .05, 3), .016, .022, 'FabricRed')
    M.prism([(-.7, 0), (0, -.55), (.7, 0), (0, .55)], .02, .026, 'FabricCream'); M.prism([(-.45, 0), (0, -.35), (.45, 0), (0, .35)], .024, .03, 'FabricBlue')
    for i in range(16):
        for s in (-1, 1):
            M.box((s * 1.66, .008, -1.0 + i * .133), (.12, .01, .04), 'FabricCream')
    return M


@prop
def WallShelf():
    M = Mesh('WallShelf')
    r = random.Random(6)
    for y in (0, .5, 1.0):
        M.box((0, y, -.16), (1.7, .05, .32), 'Wood', .012)
        for s in (-.7, .7):
            M.prism([(-.02, y - .02), (-.02, y - .2), (-.26, y - .02)], s - .02, s + .02, 'Iron', 'x')
        x = -.76
        while x < .7:
            w = r.uniform(.08, .17); h = r.uniform(.16, .34); c = r.choice(['Red', 'Blue', 'Teal', 'Yellow', 'Orange', 'Cream', 'Purple', 'Green'])
            if r.random() < .5:
                M.lathe((x + w / 2, y + .025, -.16), [(w * .42, 0), (w * .46, .02), (w * .44, h * .65), (w * .18, h * .8), (w * .18, h)], c, 14)
            else:
                M.box((x + w / 2, y + .025 + h / 2, -.16), (w, h, .2), c, .012); M.box((x + w / 2, y + .025 + h * .55, -.262), (w * .7, h * .35, .006), 'Cream')
            x += w + .035
    return M


@prop
def PlantPot():
    M = Mesh('PlantPot')
    M.lathe((0, 0, 0), [(.2, 0), (.28, .42), (.3, .46), (.27, .5), (.24, .46)], 'RoofTile', 24); M.cyl((0, .4, 0), (0, .46, 0), .25, 'Soil', n=20)
    for i in range(13):
        a, h, L = i * 2.4, .75 + .5 * ((i * 37) % 10) / 10, .32 + .03 * (i % 4)
        p = [(L * q ** 1.5 * m.cos(a), .45 + h * m.sin(q * 2.1) * .8, L * q ** 1.5 * m.sin(a)) for q in np.linspace(0, 1, 7)]
        w = [.02, .06, .085, .09, .075, .045, .006]; t_ = (-m.sin(a), 0, m.cos(a))
        g = [[tuple(c[k] + s * w[j] * t_[k] + (.02 if s == 0 and k == 1 else 0) for k in range(3)) for s in (-1, 0, 1)] for j, c in enumerate(p)]
        M.sheet(g, 'Vine' if i % 2 else 'VineDark', True); M.sheet(g, 'VineDark', True, flip=True)
    M.solid((0, .4, 0), (.5, .8, .5))
    return M


@prop
def CoatStand():
    M = Mesh('CoatStand')
    M.lathe((0, 0, 0), [(.28, 0), (.26, .05), (.04, .1), (.035, 1.75), (.06, 1.8), (.02, 1.86)], 'WoodDark', 18)
    for i in range(4):
        a = i * TAU / 4 + .4
        M.tube([(0, 1.6, 0), (.16 * m.cos(a), 1.66, .16 * m.sin(a)), (.22 * m.cos(a), 1.78, .22 * m.sin(a))], .018, 'WoodDark', 7)
    M.loft([[(.17 * w * m.cos(a) + .16, y, .12 * w * m.sin(a) + .06) for a in [i * TAU / 16 for i in range(16)]] for y, w in ((.75, 1.15), (1.1, 1.05), (1.45, .9), (1.6, .35))], 'FabricDark')
    M.loft([[(.2 * w * m.cos(a) - .16, y, .2 * w * m.sin(a) - .06) for a in [i * TAU / 18 for i in range(18)]] for y, w in ((1.72, 1.1), (1.73, .62), (1.84, .56), (1.86, .2))], 'FabricRed')
    M.solid((0, .9, 0), (.5, 1.8, .5))
    return M


@prop
def WineRack():
    M = Mesh('WineRack')
    M.box((0, 1.05, .16), (2, 2.1, .04), 'WoodDark')
    for x in (-1, -.33, .33, 1):
        M.box((x, 1.05, 0), (.06, 2.1, .36), 'WoodDark', .01)
    for j in range(7):
        M.box((0, .05 + j * .33, 0), (2, .045, .36), 'WoodDark', .01)
    for j in range(6):
        for i in range(9):
            x, y = -.88 + i * .22, .16 + j * .33
            if (i * 5 + j * 3) % 7:
                c = ['Green', 'FeltRed', 'Black'][(i + j) % 3]; M.cyl((x, y, .14), (x, y, -.12), .058, c, n=12); M.cyl((x, y, -.12), (x, y, -.24), .024, c, .02, 8); M.cyl((x, y, -.2), (x, y, -.25), .026, 'Gold', n=8)
    M.solid((0, 1, 0), (2.05, 2.1, .4))
    return M


@prop
def MirrorStand():
    M = Mesh('MirrorStand')
    M.box((0, 1.1, 0), (.95, 2.05, .07), 'Gold', .03); M.box((0, 1.1, -.04), (.8, 1.9, .02), 'Chrome'); M.box((0, .05, .1), (.9, .08, .5), 'Gold', .02)
    M.solid((0, 1, .05), (.95, 2, .4))
    return M


@prop
def DisplayTable():
    """Tavolo con maglie piegate, scarpe e cappelli."""
    M = Mesh('DisplayTable')
    M.box((0, .72, 0), (1.9, .07, 1), 'WoodPale', .02); M.box((0, .3, 0), (1.7, .05, .85), 'WoodPale', .015)
    for x in (-.85, .85):
        for z in (-.4, .4):
            M.box((x, .36, z), (.08, .72, .08), 'WoodPale', .012)
    for i in range(4):
        for k in range(3):
            M.box((-.68 + i * .4, .785 + k * .06, .2), (.34, .055, .36), ['FabricRed', 'FabricBlue', 'FabricCream', 'FabricGreen'][(i + k) % 4], .02)
    for i in range(3):
        for s in (-.075, .075):
            x = -.62 + i * .62 + s
            M.loft([[(x + .05 * w * m.cos(a), .757 + y * (1 if m.sin(a) > -9 else 0), -.25 + .13 * m.sin(a) * w - .02 * y) for a in [q * TAU / 14 for q in range(14)]] for y, w in ((0, 1), (.03, 1.03), (.075, .85), (.1, .5))], ['White', 'FeltRed', 'Black'][i])
    for i in range(3):
        M.ball((-.55 + i * .55, .4, 0), (.17, .1, .19), ['FabricDark', 'FabricBlue', 'Orange'][i], 18, 10)
    M.solid((0, .4, 0), (1.9, .8, 1))
    return M


@prop
def ShoeWall():
    M = Mesh('ShoeWall')
    M.box((0, 1.1, .02), (2.2, 2, .06), 'Cream', .02)
    for j in range(4):
        y = .35 + j * .45
        M.box((0, y, -.16), (2.1, .035, .3), 'WoodPale', .01)
        for i in range(6):
            for s in (-.06, .06):
                x = -.85 + i * .34 + s; c = ['White', 'Red', 'Black', 'Leather', 'Blue', 'Yellow'][(i + j) % 6]
                M.loft([[(x + .046 * w * m.cos(a), y + .018 + h, -.17 + .12 * w * m.sin(a)) for a in [q * TAU / 12 for q in range(12)]] for h, w in ((0, 1), (.025, 1.04), (.07, .82), (.09, .5))], c)
    M.solid((0, 1.1, -.08), (2.2, 2.1, .4))
    return M


@prop
def Vending():
    M = Mesh('Vending')
    M.box((0, .95, 0), (1, 1.9, .75), 'Red', .05); M.box((-.12, 1.1, -.38), (.66, 1.3, .03), 'Black', .02)
    for j in range(5):
        for i in range(5):
            M.cyl((-.37 + i * .125, .55 + j * .25, -.42), (-.37 + i * .125, .72 + j * .25, -.42), .042, ['Teal', 'Orange', 'Green', 'Yellow', 'Purple'][(i + j) % 5], n=12)
        M.box((-.12, .54 + j * .25, -.41), (.64, .02, .08), 'Steel')
    M.box((.35, 1.25, -.39), (.16, .3, .03), 'Screen', .01); M.box((-.12, .27, -.39), (.6, .2, .04), 'Black', .02); M.text('BIBITE', (0, 1.8, -.385), .16, 'White', .01)
    M.solid((0, .95, 0), (1, 1.9, .75))
    return M


@prop
def BoxStack():
    M = Mesh('BoxStack')
    for x, y, z, w, h, a in ((0, 0, 0, .62, .46, 6), (.66, 0, .08, .5, .38, -8), (.05, .46, .02, .5, .38, -14), (.62, .38, .05, .4, .32, 16)):
        with M.at(x, y, z, a):
            M.box((0, h / 2, 0), (w, h, w * .8), 'WoodPale', .012); M.box((0, h + .001, 0), (.07, .004, w * .8), 'Cream'); M.box((0, h * .5, -w * .4 - .002), (w * .4, h * .3, .004), 'Cream')
    M.solid((.33, .4, .04), (1.3, .8, .6))
    return M


@prop
def WallClock():
    M = Mesh('WallClock')
    M.cyl((0, 0, 0), (0, 0, -.06), .26, 'Black', n=32); M.cyl((0, 0, -.06), (0, 0, -.066), .22, 'White', n=32)
    for i in range(12):
        a = i * TAU / 12
        M.box((.18 * m.sin(a), .18 * m.cos(a), -.069), (.016, .016, .004), 'Black')
    M.cyl((0, 0, -.07), (.08, .08, -.07), .009, 'Black', n=6); M.cyl((0, 0, -.074), (-.03, .16, -.074), .006, 'Black', n=6)
    return M


@prop
def OpenSign():
    M = Mesh('OpenSign')
    M.box((0, 0, 0), (1.1, .42, .05), 'Black', .04); M.text('APERTO', (0, 0, -.035), .26, 'NeonGreen', .02); M.tube([(x, y, -.03) for x, y in ((-.5, -.16), (.5, -.16), (.5, .16), (-.5, .16), (-.5, -.16))], .012, 'NeonPink', 6)
    return M


@prop
def BarberChair():
    M = Mesh('BarberChair')
    M.lathe((0, 0, 0), [(.34, 0), (.3, .06), (.08, .1), (.07, .45)], 'Chrome', 24)
    M.box((0, .52, 0), (.62, .16, .58), 'FeltRed', .06); M.box((0, .98, .3), (.58, .86, .14), 'FeltRed', .06, tilt=(-8, 0)); M.box((0, 1.5, .36), (.32, .2, .1), 'FeltRed', .04)
    for s in (-1, 1):
        M.tube([(s * .36, .55, .22), (s * .36, .78, .18), (s * .36, .78, -.24)], .035, 'Chrome', 8); M.box((s * .36, .81, -.03), (.1, .05, .4), 'Black', .02)
    M.box((0, .16, -.48), (.5, .05, .28), 'Chrome', .02); M.tube([(0, .45, -.2), (0, .2, -.4)], .04, 'Chrome', 8)
    M.solid((0, .7, 0), (.8, 1.4, .9))
    return M


@prop
def BarberMirror():
    M = Mesh('BarberMirror')
    M.box((0, 1.55, 0), (1.5, 1.15, .06), 'WoodDark', .03); M.box((0, 1.55, -.035), (1.34, 1, .015), 'Chrome')
    for i in range(6):
        M.ball((-.62 + i * .248, 2.2, -.04), .05, 'Bulb', 12, 8)
    M.box((0, .86, -.18), (1.5, .07, .4), 'Marble', .02); M.box((0, .5, -.12), (1.4, .66, .3), 'WoodDark', .02)
    for i in range(7):
        M.lathe((-.6 + i * .19, .895, -.2), [(.035, 0), (.035, .12), (.014, .15), (.014, .2)], ['Teal', 'Blue', 'Yellow', 'Red', 'Purple', 'Green', 'Orange'][i], 12)
    M.solid((0, .5, -.15), (1.5, 1, .5))
    return M


@prop
def MedShelf():
    M = Mesh('MedShelf')
    M.box((0, 1.05, .13), (2.1, 2.1, .04), 'White'); r = random.Random(2)
    for x in (-1.03, 1.03):
        M.box((x, 1.05, 0), (.05, 2.1, .3), 'White', .01)
    for j in range(6):
        M.box((0, .06 + j * .37, 0), (2.06, .035, .3), 'White', .008); x = -.96
        while x < .9 and j < 5:
            w = r.uniform(.07, .16); h = r.uniform(.12, .26); M.box((x + w / 2, .08 + j * .37 + h / 2, -.02), (w, h, .14), r.choice(['White', 'Teal', 'Green', 'Blue', 'Pink', 'Cream', 'Orange']), .008); M.box((x + w / 2, .08 + j * .37 + h * .55, -.093), (w * .6, .022, .004), 'Red'); x += w + .02
    M.box((0, 2.2, 0), (.5, .16, .05), 'NeonGreen', .01); M.box((0, 2.2, 0), (.16, .5, .05), 'NeonGreen', .01)
    M.solid((0, 1.05, 0), (2.1, 2.1, .34))
    return M


@prop
def LottoWheel():
    M = Mesh('LottoWheel')
    M.box((0, .4, 0), (1.1, .8, .6), 'Yellow', .05); M.text('LOTTO', (0, .45, -.31), .26, 'Red', .015)
    for s in (-1, 1):
        M.box((s * .52, 1.15, 0), (.06, .75, .1), 'Gold', .02)
    M.ball((0, 1.3, 0), .43, 'Glass', 26, 16)
    for i in range(16):
        a = i * 2.4; q = .4 * (i / 16) ** .5
        M.ball((q * m.cos(a), 1.66 - .0 + .1 * (i % 3) - .0, q * m.sin(a) * .8), .05, ['Red', 'White', 'Blue', 'Green'][i % 4], 10, 7) if False else None
    for i in range(20):
        a = i * 2.4; M.ball((.445 * m.cos(a) * m.cos(i * .31), 1.3 + .445 * m.sin(i * .31) * (-1) ** i, .445 * m.sin(a) * m.cos(i * .31)), (.045, .045, .045), ['Red', 'White', 'Yellow', 'Green'][i % 4], 10, 7)
    M.solid((0, .8, 0), (1.1, 1.7, .7))
    return M


@prop
def OldStuff():
    """Catasta da robivecchi: radio, tv, grammofono, valigie."""
    M = Mesh('OldStuff')
    M.box((0, .28, 0), (.95, .56, .5), 'Leather', .05); M.box((0, .28, -.255), (.2, .05, .02), 'Gold'); M.box((.02, .7, 0), (.8, .28, .42), 'FabricBlue', .05)
    M.box((.9, .3, .05), (.7, .6, .55), 'WoodDark', .04); M.box((.84, .34, -.23), (.44, .38, .02), 'Glass', .02)
    for y in (.2, .32, .44):
        M.cyl((1.14, y, -.225), (1.14, y, -.25), .03, 'Gold', n=10)
    M.box((.9, .7, .05), (.5, .2, .4), 'WoodPale', .03); M.cyl((.9, .8, .05), (.9, .83, .05), .17, 'Black', n=24)
    M.loft([[(.9 + .12 + r * m.cos(a), .98 + h + r * .3 * m.sin(a), .1 + r * m.sin(a) * .9) for a in [i * TAU / 18 for i in range(18)]] for h, r in ((0, .03), (.12, .04), (.26, .1), (.36, .2), (.4, .28))], 'Gold', caps=False)
    M.loft([[(.9 + .12 + r * m.cos(a), .98 + h + r * .3 * m.sin(a), .1 + r * m.sin(a) * .9) for a in [-i * TAU / 18 for i in range(18)]] for h, r in ((0, .03), (.12, .04), (.26, .1), (.36, .2), (.4, .28))][::-1], 'Gold', caps=False)
    M.solid((.4, .5, .03), (1.8, 1, .6))
    return M


@prop
def DeliCase():
    M = Mesh('DeliCase')
    M.box((0, .4, 0), (2.4, .8, .8), 'Steel', .04); M.box((0, 1.36, .05), (2.4, .05, .7), 'Steel', .015); M.box((0, 1.08, -.36), (2.3, .52, .02), 'Pane')
    for x in (-1.17, 1.17):
        M.box((x, 1.08, .02), (.04, .55, .74), 'Steel', .01)
    for i in range(6):
        x = -.95 + i * .38
        if i % 3 == 0:
            M.cyl((x, .92, -.05), (x, 1.02, -.05), .15, 'Yellow', n=20)
        elif i % 3 == 1:
            for k in range(3):
                M.cyl((x - .1 + k * .1, .86, -.22), (x - .1 + k * .1, .86, .16), .045, 'FeltRed', n=10)
        else:
            for k in range(4):
                M.ball((x - .07 + .14 * (k % 2), .87, -.14 + .2 * (k // 2)), (.08, .06, .09), 'Orange', 12, 8)
    M.solid((0, .7, 0), (2.4, 1.4, .8))
    return M


@prop
def BreadShelf():
    M = Mesh('BreadShelf')
    for x in (-.9, .9):
        M.box((x, .95, 0), (.06, 1.9, .42), 'Wood', .012)
    for j in range(4):
        with M.at(0, .35 + j * .45, 0):
            M.box((0, 0, 0), (1.8, .04, .46), 'WoodPale', .01, tilt=(12, 0))
            for i in range(6):
                if j % 2:
                    M.ball((-.72 + i * .29, .11, -.0), (.12, .08, .14), 'Orange', 14, 9)
                else:
                    M.ball((-.72 + i * .29, .1, -.0), (.07, .06, .21), 'WoodPale' if i % 2 else 'Orange', 14, 9)
    M.solid((0, .95, 0), (1.86, 1.9, .5))
    return M


@prop
def GumStand():
    M = Mesh('GumStand')
    M.lathe((0, 0, 0), [(.18, 0), (.16, .05), (.04, .08), (.04, .75), (.15, .8), (.16, 1.0)], 'Red', 18); M.ball((0, 1.2, 0), .22, 'Glass', 20, 14); M.lathe((0, 1.38, 0), [(.16, 0), (.15, .06), (.04, .1)], 'Red', 18)
    for i in range(26):
        a = i * 2.4; y = -.8 + 1.5 * i / 26; q = m.sqrt(max(0, 1 - y * y)); M.ball((.2 * q * m.cos(a), 1.2 + .2 * y, .2 * q * m.sin(a)), .035, ['Yellow', 'Red', 'Blue', 'Green', 'White'][i % 5], 9, 6)
    M.solid((0, .7, 0), (.4, 1.4, .4))
    return M


@prop
def StringLights():
    M = Mesh('StringLights')
    p = [(-4 + i * .5, -.35 * abs(m.sin(i * m.pi / 4)), 0) for i in range(17)]
    M.tube(p, .012, 'Black', 5)
    for i, q in enumerate(p[1:-1]):
        M.ball((q[0], q[1] - .08, q[2]), .06, ['Bulb', 'NeonPink', 'Bulb', 'NeonCyan'][i % 4], 11, 8)
    return M


@prop
def ParkingLot():
    """Sei stalli lungo x."""
    M = Mesh('ParkingLot')
    M.prism(rounded(-9, -2.9, 9, 2.9, .3, 3), 0, .012, 'Asphalt')
    for i in range(7):
        M.box((-8.4 + i * 2.8, .016, 0), (.1, .006, 5), 'Line')
    for i in range(6):
        M.box((-7 + i * 2.8, .07, 2.35), (1.6, .12, .18), 'Stone', .03)
    return M
