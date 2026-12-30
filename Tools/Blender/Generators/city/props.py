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


def car(name, paint, st, cab, w=.86, r=.33, axles=(1.3, -1.28), glass_e=.45, extra=None):
    """st: (z, mezza larghezza, basso, alto) dal muso alla coda; cab: (z, mezza larghezza, base, tetto)."""
    M = Mesh(name)
    fine, dome = spline(st), spline(cab, 5)
    M.loft([superellipse(b, c, d, a, 40, .4) for a, b, c, d in fine], paint)
    M.loft([superellipse(b, c, d, a, 36, glass_e) for a, b, c, d in dome], 'Glass')
    # tetto e montanti in tinta
    top = [q for q in dome if q[3] > max(c[3] for c in dome) - .1]
    M.loft([superellipse(b * .95, d - .075, d + .028, a, 32, .62) for a, b, c, d in top], paint)
    for s in (-1, 1):
        ends = [cab[0], top[0]], [cab[-1], top[-1]]
        for (a, b) in ends:
            M.cyl((s * a[1] * .93, a[2] + .1, a[0]), (s * b[1] * .86, b[3] - .02, b[0]), .035, paint, n=8)
        mid = cab[len(cab) // 2]
        M.box((s * (mid[1] * .965), (mid[2] + mid[3]) / 2 + .02, mid[0]), (.05, mid[3] - mid[2] - .06, .09), paint, .02)
        for z in axles:
            # passaruota, parafango
            M.cyl((s * (w - .09), r + .01, z), (s * (w + .012), r + .01, z), r * 1.24, 'Black', n=24)
            pts = [(s * (w + .005), r + .01 + r * 1.3 * m.sin(t), z + r * 1.3 * m.cos(t)) for t in [i * m.pi / 10 for i in range(11)]]
            M.tube(pts, .035, paint, 7)
        z0 = st[0][0]
        lamp = st[1]
        M.ball((s * lamp[1] * .72, lamp[2] + (lamp[3] - lamp[2]) * .66, z0 - .03 if False else st[1][0] + .05), (.14, .1, .09), 'HeadLamp', 14, 8)
        M.cyl((s * lamp[1] * .72, lamp[2] + (lamp[3] - lamp[2]) * .66, st[1][0] + .01), (s * lamp[1] * .72, lamp[2] + (lamp[3] - lamp[2]) * .66, st[1][0] + .1), .118, 'Chrome', .125, 24)
        # fughe delle portiere, modanatura cromata, sottoporta
        for z in (cab[0][0] - .12, mid[0] - .02, cab[-1][0] + .38):
            wz, lo, hi = level(fine, z)
            seam = superellipse(wz + .003, lo, hi, z, 40, .4)
            M.tube([q for q in seam if q[0] * s > wz * .9 and lo + .12 < q[1] < hi - .03][:12], .0055, 'Black', 5)
        rail = [(s * (level(dome, z)[0] + .008), level(dome, z)[1] + .03, z) for z in np.linspace(cab[0][0] - .1, cab[-1][0] + .12, 9)]
        M.tube(rail, .011, 'Chrome', 6)
        for z in (st[0][0] - .52, st[0][0] - .52):
            wz = level(fine, z)[0]
            M.box((s * (wz - .005), level(fine, z)[1] + .34, z), (.03, .05, .12), 'Orange', .012)
        tail = st[-2]
        M.box((s * tail[1] * .74, tail[2] + (tail[3] - tail[2]) * .68, st[-1][0] - .012), (.26, .12, .07), 'TailLamp', .03)
        M.box((s * (w + .015), mid[2] - .13, mid[0] - .22), (.03, .035, .17), 'Chrome', .012)
        M.box((s * (w + .02), mid[2] - .13, mid[0] + .6), (.03, .035, .17), 'Chrome', .012)
        M.box((s * (w + .11), mid[2] + .09, cab[0][0] - .42), (.17, .12, .08), paint, .035)
        M.box((s * (w - .01), st[len(st) // 2][2] + .09, 0), (.06, .1, 1.7), 'Black', .03)
    for z, q in ((st[0][0], 1), (st[-1][0], -1)):
        a = st[1] if q > 0 else st[-2]
        M.box((0, a[2] + .11, z - q * .02), (a[1] * 1.86, .16, .18), 'Black' if name != 'CarClassic' else 'Chrome', .06)
        M.box((0, a[2] + .25, z + q * .035), (.46, .11, .03), 'White', .01)
    M.box((0, st[1][2] + (st[1][3] - st[1][2]) * .55, st[0][0] + .0), (st[1][1] * .8, .13, .05), 'Black', .02)
    for i in range(4):
        M.box((0, st[1][2] + (st[1][3] - st[1][2]) * (.44 + i * .08), st[0][0] + .022), (st[1][1] * .76, .014, .03), 'Chrome', .004)
    M.box((0, st[-2][2] + (st[-2][3] - st[-2][2]) * .68, st[-1][0] - .004), (st[-2][1] * .9, .05, .03), 'Chrome', .01)
    z = cab[0][0] - .06
    for s in (-1, 1):
        M.cyl((s * .1, level(fine, z)[2] + .02, z + .02), (s * .1 + .42, level(fine, z)[2] + .1, z - .1), .008, 'Black', n=5)
    M.cyl((-.42, st[-1][2] - .06, st[-1][0] + .1), (-.42, st[-1][2] - .06, st[-1][0] - .06), .035, 'Chrome', n=14)
    M.box((0, st[2][2] + .02, 0), (w * 1.6, .1, abs(st[0][0] - st[-1][0]) * .8), 'Black')
    if extra:
        extra(M)
    return M


SED = [(2.12, .6, .34, .6), (2.02, .78, .26, .7), (1.7, .85, .22, .78), (1, .87, .2, .86), (0, .88, .2, .9), (-1, .88, .2, .9), (-1.75, .85, .23, .88), (-2.06, .78, .28, .8), (-2.15, .6, .38, .68)]
SEDC = [(1.02, .7, .74, .86), (.42, .72, .74, 1.36), (.05, .73, .74, 1.45), (-.7, .73, .74, 1.45), (-1.15, .71, .74, 1.34), (-1.72, .66, .74, .88)]


@prop
def CarSedan():
    return car('CarSedan', 'CarC', SED, SEDC)


@prop
def CarTaxi():
    def ex(M):
        M.box((0, 1.56, -.25), (.62, .2, .24), 'White', .05)
        M.text('TAXI', (0, 1.56, -.38), .15, 'Black', .02)
        for s in (-1, 1):
            for i in range(14):
                M.box((s * .885, .66 + (i % 2) * .07, -1.1 + i * .16), (.012, .07, .16), 'Black')
    return car('CarTaxi', 'CarB', SED, SEDC, extra=ex)


@prop
def CarPolice():
    def ex(M):
        M.box((0, 1.52, -.2), (1.1, .07, .26), 'Black', .02)
        M.box((-.3, 1.59, -.2), (.44, .12, .22), 'Screen', .04)
        M.box((.3, 1.59, -.2), (.44, .12, .22), 'TailLamp', .04)
        for s in (-1, 1):
            M.box((s * .884, .62, -.1), (.012, .2, 3), 'Blue')
            M.text('POLIZIA', (s * .9, .62, -.1), .2, 'White', .015, yaw=90 if s < 0 else -90)
    return car('CarPolice', 'CarD', SED, SEDC, extra=ex)


@prop
def CarCity():
    st = [(1.66, .55, .36, .66), (1.55, .72, .26, .8), (1.2, .79, .22, .9), (.6, .81, .2, .95), (-.4, .81, .2, .96), (-1.2, .79, .22, .96), (-1.52, .73, .28, .92), (-1.62, .55, .4, .8)]
    cab = [(1.08, .66, .8, .93), (.62, .68, .8, 1.36), (.2, .69, .8, 1.5), (-.7, .69, .8, 1.5), (-1.2, .66, .8, 1.4), (-1.5, .6, .8, .98)]
    return car('CarCity', 'CarA', st, cab, .8, .29, (1.05, -1.05))


@prop
def CarClassic():
    st = [(2.3, .55, .4, .68), (2.18, .72, .32, .82), (1.7, .84, .28, .88), (.9, .87, .26, .88), (0, .88, .26, .88), (-1.1, .88, .26, .9), (-1.9, .82, .3, .9), (-2.3, .7, .4, .82), (-2.42, .5, .5, .72)]
    cab = [(.86, .68, .78, .88), (.42, .7, .78, 1.26), (.1, .71, .78, 1.34), (-.62, .71, .78, 1.34), (-1.1, .68, .78, 1.2), (-1.62, .62, .78, .9)]
    return car('CarClassic', 'CarF', st, cab, .86, .34, (1.42, -1.42))


@prop
def CarSport():
    st = [(2.2, .6, .24, .44), (2.08, .82, .17, .56), (1.6, .92, .14, .7), (.9, .93, .13, .76), (0, .93, .13, .78), (-.9, .95, .13, .84), (-1.6, .95, .15, .9), (-2.02, .88, .2, .86), (-2.12, .7, .32, .74)]
    cab = [(1.12, .66, .62, .74), (.4, .7, .62, 1.1), (.0, .7, .62, 1.18), (-.5, .69, .62, 1.17), (-1.1, .64, .62, 1.02), (-1.72, .55, .62, .87)]

    def ex(M):
        for s in (-1, 1):
            M.box((s * .6, .94, -1.95), (.05, .18, .14), 'Black', .02)
            M.cyl((s * .35, .3, -2.08), (s * .35, .3, -2.2), .06, 'Chrome', n=12)
        M.box((0, 1.03, -1.98), (1.6, .05, .32), 'CarE', .025, tilt=(-6, 0))
    return car('CarSport', 'CarG', st, cab, .92, .34, (1.35, -1.33), extra=ex)


@prop
def Van():
    st = [(2.5, .65, .4, .8), (2.4, .85, .3, 1.02), (2.0, .93, .26, 1.2), (1.7, .95, .25, 1.3), (1.3, .95, .25, 2.02), (.9, .95, .25, 2.12), (-1.9, .95, .25, 2.12), (-2.3, .94, .27, 2.1), (-2.36, .88, .32, 2.02)]
    cab = [(1.98, .84, 1.08, 1.2), (1.78, .87, 1.08, 1.56), (1.42, .9, 1.08, 1.98), (1.32, .962, 1.12, 1.84), (.6, .962, 1.12, 1.84)]

    def ex(M):
        M.text('PANE FRESCO', (-.966, 1.35, -.95), .3, 'Red', .015, yaw=90)
        M.text('PANE FRESCO', (.966, 1.35, -.95), .3, 'Red', .015, yaw=-90)
        M.box((0, 1.25, -2.37), (.03, 1.6, .03), 'Black')
    return car('Van', 'CarD', st, cab, .94, .36, (1.6, -1.45), extra=ex)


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
    M.box((0, 3.1, -.12), (.34, 1.02, .26), 'Black', .06)
    for i, c in enumerate(('SignalGreen', 'SignalAmber', 'SignalRed')):
        M.cyl((0, 2.78 + i * .31, -.25), (0, 2.78 + i * .31, -.27), .11, c, n=18)
        M.cyl((0, 2.86 + i * .31, -.25), (0, 2.86 + i * .31, -.4), .125, 'Black', n=12)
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
    M.cyl((0, 0, 0), (0, 3.4, 0), .08, 'Iron')
    M.cyl((0, 3.3, 0), (0, 3.3, -.7), .05, 'Iron')
    M.box((0, 3.4, -.72), (1.7, 1.1, .05), 'White', .02)
    M.tube([(.23 * m.cos(i * TAU / 16), 3.05, -1 + .23 * m.sin(i * TAU / 16)) for i in range(17)], .012, 'Orange', 5)
    for i in range(10):
        a = i * TAU / 10
        M.cyl((.23 * m.cos(a), 3.05, -1 + .23 * m.sin(a)), (.14 * m.cos(a + .4), 2.62, -1 + .14 * m.sin(a + .4)), .006, 'White', n=4)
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
    M = Mesh('Pigeon')
    M.ball((0, .13, 0), (.062, .065, .115), 'StoneDark', 14, 10)
    M.ball((0, .19, .085), (.036, .055, .036), 'Teal', 12, 8)
    M.ball((0, .245, .1), (.034, .034, .04), 'StoneDark', 12, 8)
    M.cyl((0, .242, .13), (0, .236, .165), .009, 'Paper', .002, 6)
    M.prism([(-.035, -.1), (.035, -.1), (.055, -.21), (-.055, -.21)], .125, .14, 'Iron')
    for s in (-1, 1):
        M.ball((s * .029, .25, .112), .007, 'Orange', 6, 4)
        M.cyl((s * .025, 0, .01), (s * .025, .08, 0), .006, 'Orange', n=5)
    return M


@prop
def PigeonWing():
    """Perno sul corpo, ala verso +x."""
    M = Mesh('PigeonWing')
    M.prism([(0, .06), (.12, .075), (.23, .02), (.2, -.05), (.1, -.09), (0, -.08)], -.006, .006, 'Stone')
    M.prism([(.12, .03), (.23, .015), (.2, -.05), (.11, -.085)], .006, .009, 'Iron')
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
    """Covo: cunicolo irregolare, imbocco a z=0 verso -z, fondo a z=13."""
    M = Mesh('Cave')
    n, k = 26, 22

    def tube(scale, jitter, seed):
        rings = []
        for j in range(k + 1):
            t = j / k
            z = t * 13
            w = 1.7 + 2.6 * m.sin(min(1, t * 1.6) * m.pi / 2)
            h = 2.7 + 1.5 * m.sin(min(1, t * 1.5) * m.pi / 2)
            if t > .86:
                w *= m.sqrt(max(.02, 1 - ((t - .86) / .15) ** 2))
                h *= m.sqrt(max(.05, 1 - ((t - .86) / .16) ** 2))
            ring = []
            for i in range(n + 1):
                a = m.pi * i / n
                q = 1 + jitter * noise.noise(Vector((m.cos(a) * 2.1 + seed, m.sin(a) * 2.1, z * .55)))
                ring.append((w * scale * m.copysign(abs(m.cos(a)) ** .7, m.cos(a)) * q, max(0, h * scale * max(0, m.sin(a)) ** .75 * q), z))
            rings.append(ring)
        return rings
    M.sheet(tube(1, .35, 3), 'CaveRock', flip=False)
    M.sheet([[(x, .07 + .05 * noise.noise(Vector((x, z, 0))), z) for x in [-5 + i * .7 for i in range(16)]] for z in [-.4 + j * .7 for j in range(21)]], 'Soil')
    # imbocco di massi
    for i in range(15):
        a = m.pi * i / 14
        M.ball((2.35 * m.cos(a), 3.1 * m.sin(a) - .1, -.1 + .3 * m.sin(i * 5)), (.75, .7, .8), 'Rock', 12, 8, .5, i)
    # guscio esterno
    out = []
    for j in range(15):
        t = j / 14
        ring = []
        for i in range(25):
            a = m.pi * i / 24
            q = 1 + .5 * noise.noise(Vector((m.cos(a) * 1.7 + 9, m.sin(a) * 1.7, t * 5)))
            r = 3 + 4.4 * m.sin(min(1, t * 2) * m.pi / 2)
            ring.append((r * m.cos(a) * q, max(-.1, (r * .9 + .8) * m.sin(a) * q), t * 14.5 - .1))
        out.append(ring)
    M.sheet(out, 'Rock', flip=True)
    # tubi che gocciolano
    for s, y in ((-1, 2.7), (1, 3.1)):
        pts = [(s * 2.1, y, .6), (s * 2.5, y, 3), (s * 3.1, y + .1, 6), (s * 2.9, y, 9), (s * 1.4, y + .3, 11.4)]
        M.tube(pts, .1, 'Rust', 10)
        for p in pts[1:]:
            M.lathe((p[0], p[1] - .16, p[2]), [(.16, 0), (.16, .32)], 'Iron', 10)
        M.cyl((pts[2][0], y, 6), (pts[2][0] - s * .3, y - .5, 6), .06, 'Rust', n=8)
    for i in range(9):
        a = i * 2.1
        M.lathe((2.6 * m.sin(a), 3.0, 2.5 + i * 1.05), [(.01, 0), (.05, .3), (.16, .9), (.3, 1.3)], 'CaveRock', 8)
    for x, z, w in ((-1.9, 4.6, .9), (1.6, 7.2, 1.2)):
        M.prism([(x + w * (1 + .2 * m.sin(3 * a)) * m.cos(a), z + w * .6 * m.sin(a)) for a in [i * TAU / 20 for i in range(20)]], .03, .084, 'Water')
    M.tube([(-1.8, 2.75, .3)] + [(-1.8 + i * .6, 2.6 - .12 * (i % 2), .4) for i in range(1, 6)] + [(1.8, 2.75, .3)], .012, 'Iron', 4)
    for i in range(1, 6):
        M.ball((-1.8 + i * .6, 2.46 - .12 * (i % 2), .4), .06, 'Bulb', 8, 6)
    for s in (-1, 1):
        M.solid((s * 3.4, 2, .3), (3.4, 4, 1))
        M.solid((s * 4.1, 2, 7), (1.2, 4, 13))
    M.solid((0, 2, 13), (8, 4, 1))
    M.solid((0, 4.6, 6.5), (9, 1, 13))
    return M


BOUND = (-66, -53, 66, 104)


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
    n = 320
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
        ring = rim(d, 400)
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
    for i, (x, y, z, r) in enumerate(mountain_spots(330)):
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
