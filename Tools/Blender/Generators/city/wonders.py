"""Luoghi da scoprire: ognuno esiste una volta sola. In fondo, le cose dei cortili, poche copie per tipo. Il davanti guarda -z."""
import math as m, random
import numpy as np
from props import prop, Mesh, superellipse, tree, ALL
from kit import TAU, rounded, arch


def ring_(r, y, n=40, rz=None, a0=0, arc=TAU):
    return [(r * m.cos(a0 + arc * k / n), y, (rz or r) * m.sin(a0 + arc * k / n)) for k in range(n + 1)]


def bulbs(M, a, b, n, sag=.5, r=.055):
    pts = [tuple(np.array(a) + (np.array(b) - np.array(a)) * i / n - np.array((0, sag * m.sin(m.pi * i / n), 0))) for i in range(n + 1)]
    M.tube(pts, .012, 'Black', 4)
    for q in pts[1:-1]:
        M.ball((q[0], q[1] - .07, q[2]), r, 'Bulb', 8, 6)


@prop
def CinemaStella():
    """Cinema all'aperto: schermo, platea di sedie spaiate, cabina di proiezione e tende."""
    M = Mesh('CinemaStella')
    for s in (-1, 1):
        M.cyl((s * 5.2, 0, 6.2), (s * 5.2, 7.2, 6.2), .16, 'Iron', n=12); M.tube([(s * 5.2, 5.6, 6.2), (s * 5.2, 0, 7.6)], .07, 'Iron', 8)
        M.loft([[(s * (5.35 + .16 * m.sin(k * 2.1)) + s * .5 * u, y, 5.95 + .13 * m.cos(k * 2.6)) for k, u in [(j, j / 9) for j in range(10)]] for y in (.3, 2, 4, 6.4)], 'FabricRed', True, caps=False)
        M.loft([[(s * (5.35 + .16 * m.sin(k * 2.1)) + s * .5 * u, y, 5.95 + .13 * m.cos(k * 2.6)) for k, u in [(j, j / 9) for j in range(9, -1, -1)]] for y in (.3, 2, 4, 6.4)], 'FabricRed', True, caps=False)
        M.solid((s * 5.3, 2, 6.2), (.8, 4, .8))
    M.box((0, 4.3, 6.2), (10.2, 5.2, .18), 'WoodDark', .05); M.box((0, 4.3, 6.09), (9.6, 4.6, .05), 'Cream')
    # fotogramma: luna, citta' e un signore col cappello
    M.prism([(-4.7, 2.1), (4.7, 2.1), (4.7, 6.5), (-4.7, 6.5)], 6.03, 6.06, 'FabricDark', 'z'); M.ball((2.4, 5.4, 6.03), (.75, .75, .03), 'Bulb', 24, 8)
    r = random.Random(5); x = -4.6
    while x < 4.4:
        w, h = r.uniform(.5, .95), r.uniform(.6, 1.9); M.box((x + w / 2, 2.1 + h / 2, 6.0), (w, h, .03), 'StoneDark'); x += w
    M.ball((-1.7, 4.0, 5.98), (.5, .62, .03), 'Cream', 18, 8); M.box((-1.7, 4.5, 5.965), (1.5, .1, .03), 'Black'); M.box((-1.7, 4.83, 5.965), (.86, .62, .03), 'Black'); M.prism([(-2.7, 2.1), (-.7, 2.1), (-1.05, 3.5), (-2.35, 3.5)], 5.95, 5.985, 'Black', 'z')
    M.text('LO ZIO CHE VISSE DUE VOLTE', (0, 2.35, 5.93), .34, 'NeonGold', .015)
    M.box((0, 7.35, 6.1), (6.6, .95, .3), 'Red', .08); M.text('CINEMA STELLA', (0, 7.35, 5.93), .62, 'NeonGold', .05)
    for i in range(16):
        M.ball((-3.15 + i * .42, 7.92, 5.98), .07, 'Bulb', 8, 6)
    # platea
    tone = ('Red', 'Teal', 'Orange', 'Wood', 'Cream', 'Green')
    for row in range(4):
        for i in range(9):
            if i == 4 or r.random() < .12:
                continue
            px, pz = (i - 4) * .82, 1.4 - row * 1.35; t = r.choice(tone)
            with M.at(px + r.uniform(-.06, .06), 0, pz + r.uniform(-.06, .06), r.uniform(-9, 9)):
                M.box((0, .45, 0), (.44, .05, .42), t, .02); M.box((0, .78, -.2), (.44, .42, .04), t, .02)
                for a in (-.19, .19):
                    M.cyl((a, 0, .18), (a, .44, .16), .016, 'Iron', n=6); M.cyl((a, 0, -.22), (a, .98, -.2), .016, 'Iron', n=6)
    for row in range(4):
        for s in (-1, 1):
            M.solid((s * 2.05, .5, 1.4 - row * 1.35), (3.2, 1, .5))
    # cabina e proiettore, col fascio di luce
    M.box((0, 1.3, -5.6), (2.6, 2.6, 1.8), 'BrickPale', .04); M.box((0, 2.68, -5.6), (3, .16, 2.2), 'RoofTile', .04); M.box((0, 1.95, -4.68), (.7, .5, .06), 'Black'); M.cyl((0, 1.95, -4.72), (0, 1.95, -4.42), .13, 'Steel', n=18); M.ball((0, 1.95, -4.42), (.1, .1, .03), 'HeadLamp', 14, 8)
    M.box((.8, .95, -6.53), (.8, 1.9, .06), 'WoodDark'); M.text('BIGLIETTI', (-.55, 2.1, -6.52), .2, 'Red', .02); M.solid((0, 1.3, -5.6), (2.6, 2.6, 1.8))
    for s in (-1, 1):
        bulbs(M, (s * 5.2, 7.1, 6.2), (s * 4.6, 3.2, -5.4), 16, .8); M.cyl((s * 4.6, 0, -5.4), (s * 4.6, 3.3, -5.4), .06, 'WoodDark', n=8); M.solid((s * 4.6, 1.5, -5.4), (.2, 3, .2))
    return M


@prop
def Insegne():
    """Il cimitero delle insegne: neon di casino' chiusi, appoggiati gli uni agli altri."""
    M = Mesh('Insegne')
    with M.at(-2.6, 0, 1.2, 14):
        M.box((0, 1.5, 0), (4.4, 2.6, .3), 'Black', .1, tilt=(0, 6)); M.text('FORTUNA', (0, 1.75, -.2), .8, 'NeonPink', .06); M.text('CHIUSO DAL 1974', (0, .9, -.2), .26, 'Cream', .03)
        for i in range(12):
            M.ball((-2 + i * .364, 2.75, -.12), .07, 'Bulb' if i % 3 else 'Black', 8, 6)
        M.solid((0, 1.4, 0), (4.4, 2.8, .7))
    with M.at(2.4, 0, 1.7, -20):   # freccia
        M.prism([(-1.7, .7), (.5, .7), (.5, .1), (2.1, 1.3), (.5, 2.5), (.5, 1.9), (-1.7, 1.9)], -.15, .15, 'Red', 'z'); M.text('QUI SI VINCE', (-.55, 1.3, -.18), .34, 'NeonGold', .04)
        for a, b in (((-1.6, .78), (.45, .78)), ((-1.6, 1.82), (.45, 1.82))):
            for i in range(9):
                M.ball((a[0] + (b[0] - a[0]) * i / 8, a[1], -.17), .05, 'Bulb', 7, 5)
        M.solid((0, 1.2, 0), (3.8, 2.4, .5))
    with M.at(.2, 0, -.9, 32):     # sette rosso caduto
        M.prism([(-.9, 2.3), (.9, 2.3), (.9, 1.85), (.05, 0), (-.5, 0), (.3, 1.8), (-.9, 1.8)], -.18, .18, 'Red', 'z'); M.tube([(-.8, 2.2, -.2), (.8, 2.2, -.2), (.8, 1.9, -.2), (-.02, .12, -.2)], .04, 'NeonGold', 6); M.solid((0, 1.1, 0), (1.8, 2.2, .5))
    with M.at(-3.4, 0, -1.7, -25):  # bicchiere da cocktail
        M.lathe((0, 0, 0), [(.55, 0), (.5, .1), (.07, .2), (.06, 1.1), (.9, 2.2), (.86, 2.22), (.03, 1.2)], 'Teal', 26); M.tube(ring_(.9, 2.22, 30), .04, 'NeonCyan', 6); M.ball((.3, 2.25, 0), .2, 'Green', 14, 10); M.tube([(-.6, 1.8, 0), (.75, 2.75, 0)], .025, 'Gold', 6); M.solid((0, 1.1, 0), (1.2, 2.2, 1.2))
    with M.at(3.9, 0, -1.2, 40):    # lettere sparse
        for i, (c, q, t) in enumerate((('R', 'NeonGold', 0), ('O', 'NeonPink', 12), ('Y', 'Cream', -8))):
            with M.at(i * .9 - .9, .55, i * .25, t):
                M.box((0, 0, .06), (.8, 1.05, .12), 'Black', .04); M.text(c, (0, 0, -.03), .85, q, .05)
        M.solid((0, .6, .2), (2.7, 1.2, .7))
    r = random.Random(8)
    for i in range(16):
        a, q = r.uniform(0, TAU), r.uniform(1.4, 4.6); M.ball((q * m.cos(a), .06, q * .55 * m.sin(a) - .3), .06, r.choice(('Bulb', 'Red', 'Teal')), 8, 6)
    for s in (-1, 1):
        M.cyl((s * 5.2, 0, -2.9), (s * 5.2, 2.6, -2.9), .06, 'Iron', n=8); M.solid((s * 5.2, 1.2, -2.9), (.2, 2.4, .2))
    M.box((0, 2.7, -2.9), (4.6, .62, .1), 'WoodDark', .03); M.cyl((-5.2, 2.5, -2.9), (5.2, 2.5, -2.9), .035, 'Iron', n=6); M.text('CIMITERO DELLE INSEGNE', (0, 2.7, -2.97), .28, 'NeonGold', .03)
    return M


@prop
def Bocciofila():
    M = Mesh('Bocciofila')
    M.box((0, .03, 0), (3.0, .06, 9.6), 'Sand'); r = random.Random(3)
    for s in (-1, 1):
        M.box((s * 1.58, .14, 0), (.12, .28, 9.8), 'WoodDark', .02); M.box((0, .14, s * 4.86), (3.2, .28, .12), 'WoodDark', .02); M.solid((s * 1.58, .14, 0), (.12, .28, 9.8))
    for x, z, t in ((.1, 2.2, 'White'), (-.35, 1.9, 'Red'), (.45, 2.6, 'Red'), (.25, 1.5, 'Blue'), (-.6, 2.9, 'Blue'), (-.1, -3.6, 'Red')):
        M.ball((x, .06 + (.035 if t == 'White' else .07), z), .04 if t == 'White' else .075, t, 16, 12)
    with M.at(3.3, 0, .6, -90):   # tettoia coi pensionati
        for x in (-2, 2):
            M.cyl((x, 0, -.7), (x, 2.5, -.7), .06, 'WoodDark', n=8); M.cyl((x, 0, .8), (x, 2.2, .8), .06, 'WoodDark', n=8); M.solid((x, 1.2, -.7), (.2, 2.4, .2))
        M.box((0, 2.42, .05), (4.8, .07, 2.1), 'RoofTile', .02, tilt=(8, 0)); M.box((0, .46, .55), (3.4, .06, .42), 'Wood', .02); M.box((0, .82, .77), (3.4, .4, .05), 'Wood', .02); M.solid((0, .5, .6), (3.4, 1, .5))
        for x in (-1.4, 1.4):
            M.box((x, .23, .55), (.08, .46, .4), 'Iron', .01)
        M.box((0, 2.05, -.76), (2.7, .4, .06), 'Green', .03); M.text('BOCCIOFILA', (0, 2.05, -.8), .27, 'Cream', .02)
    M.box((-2.1, .9, -2), (.08, 1.8, 1.3), 'Black', .02); M.text('NOI  21\nVOI  7', (-2.05, 1.2, -2), .3, 'Cream', .01, yaw=90); M.text('NOI  21\nVOI  7', (-2.15, 1.2, -2), .3, 'Cream', .01, yaw=-90); M.solid((-2.1, .9, -2), (.15, 1.8, 1.3))
    return M


@prop
def Serra():
    M = Mesh('Serra')
    w, d = 2.5, 3.8
    M.box((0, .3, 0), (2 * w, .6, 2 * d), 'BrickPale', .03); M.box((0, .32, 0), (2 * w - .3, .62, 2 * d - .3), 'Soil')
    prof = [(w, .6), (w, 2.0), (w * .92, 2.6), (w * .7, 3.1), (w * .36, 3.4), (0, 3.5)]; prof = prof + [(-x, y) for x, y in prof[-2::-1]]
    for i in range(7):
        z = -d + i * 2 * d / 6; M.tube([(x, y, z) for x, y in prof], .04, 'White', 7)
    for x, y in prof[1:-1]:
        M.cyl((x, y, -d), (x, y, d), .022, 'White', n=6)
    M.sheet([[(x * .99, y - .01, z) for z in np.linspace(-d, d, 5)] for x, y in prof], 'Pane', False); M.sheet([[(x * .99, y - .01, z) for z in np.linspace(-d, d, 5)] for x, y in prof], 'Pane', False, flip=True)
    M.ball((0, 3.62, 0), .13, 'Gold', 12, 9); r = random.Random(12)
    for i in range(34):
        x, z, h = r.uniform(-1.9, 1.9), r.uniform(-3.3, 3.3), r.uniform(.5, 1.6)
        for k in range(5):
            a = k * TAU / 5 + r.random(); M.tube([(x, .6, z), (x + .12 * m.cos(a), .6 + h * .7, z + .12 * m.sin(a)), (x + .42 * m.cos(a), .6 + h, z + .42 * m.sin(a))], .035, r.choice(('Greens', 'Vine', 'Leaf3')), 5)
        if i % 3 == 0:
            M.ball((x, .62 + h, z), r.uniform(.1, .17), r.choice(('Tulip', 'Rose', 'Lilac', 'Citrus')), 12, 8)
    M.box((0, 2.95, -d - .06), (1.9, .34, .06), 'WoodDark', .02); M.text('SERRA DI ADA', (0, 2.95, -d - .1), .2, 'Cream', .015); M.solid((0, 1.6, 0), (2 * w, 3.2, 2 * d))
    return M


@prop
def BarcaSecca():
    """Il peschereccio dello zio, tirato in secca e mai piu' ripartito."""
    M = Mesh('BarcaSecca')
    st = [(-6.6, .5, 2.2, 3.3), (-6, 1.5, 1.4, 3.1), (-4, 2.05, 1.0, 2.9), (0, 2.15, .95, 2.8), (3, 1.8, 1.0, 3.0), (5.2, 1.0, 1.3, 3.5), (6.8, .12, 2.6, 4.1)]
    def hull(k, top=0):
        return [[(w * k * m.sin(a) ** .7 * (1 if c > 0 else -1) if True else 0, y0 + (y1 - y0) * (1 - abs(m.cos(a))) , z) for c, a in [(1, .02 + 1.55 * i / 8) for i in range(9)][::-1] + [(-1, .02 + 1.55 * i / 8) for i in range(9)]] for z, w, y0, y1 in st]
    M.loft(hull(1), 'Blue', True, caps=False); M.loft([q[::-1] for q in hull(.95)], 'WoodPale', True, caps=False)
    for s in (-1, 1):
        M.tube([(s * w, y1 + .02, z) for z, w, y0, y1 in st], .07, 'WoodDark', 8); M.tube([(s * w * .9, y0 + (y1 - y0) * .42, z) for z, w, y0, y1 in st], .05, 'White', 6)
        for z in (-3.6, 0, 3.4):
            M.tube([(s * 2.7, 0, z), (s * 1.55, 1.9, z)], .1, 'WoodDark', 8); M.solid((s * 2.3, .8, z), (.6, 1.6, .3))
        M.text('ROSA', (s * 1.62, 2.72, 4.3), .42, 'Cream', .02, yaw=-90 * s + 13 * s)
    for z in (-4, -.5, 3):
        M.box((0, .45, z), (2.2, .9, .3), 'WoodDark', .03)
    M.box((0, 2.3, -.4), (3.5, .1, 9), 'Wood'); M.box((0, 3.4, -2.4), (2.2, 2.1, 2.6), 'White', .08); M.box((0, 4.52, -2.4), (2.6, .14, 3.1), 'Red', .04)
    for s in (-1, 1):
        M.box((s * 1.11, 3.75, -2.4), (.03, .7, 1.8), 'Glass', .01)
    M.box((0, 3.75, -1.08), (1.6, .7, .03), 'Glass', .01); M.cyl((0, 4.5, -2.6), (0, 8.2, -2.6), .07, 'WoodDark', n=10); M.tube([(0, 8, -2.6), (0, 4.2, 6.4)], .015, 'Iron', 4); M.tube([(0, 8, -2.6), (0, 3.2, -6.4)], .015, 'Iron', 4)
    M.prism([(-6.2, 6.9), (-2.7, 7.9), (-2.7, 7.0)], -.02, .02, 'FabricRed', 'x')
    r = random.Random(9)
    for i in range(14):
        M.tube([(r.uniform(-1.5, 1.5), 2.42, r.uniform(1, 4)) for _ in range(4)], .02, 'Hay', 4)
    M.tube([(1.9, 2.9, 2), (2.5, 1.4, 2.2), (2.6, .05, 2.6), (3.2, .05, 3.2)], .04, 'Rust', 6); M.solid((0, 1.9, 0), (3.6, 2.6, 11.4)); M.solid((0, 2.6, 5.9), (1.2, 2, 1.6))
    return M


@prop
def Skatepark():
    M = Mesh('Skatepark')
    M.box((0, .02, 0), (18, .04, 11), 'Asphalt')
    def quarter(x, z, w, h, yaw, mt):
        with M.at(x, 0, z, yaw):
            n = 12; P = [(-w / 2, 0)]; arc_ = [(h * 1.2 * m.sin(m.pi / 2 * i / n) - h * 1.2, h * (1 - m.cos(m.pi / 2 * i / n))) for i in range(n + 1)]
            poly = arc_ + [(.8, h), (.8, 0)]
            M.prism(poly, -w / 2, w / 2, mt, 'x'); M.cyl((-w / 2, h + .01, 0), (w / 2, h + .01, 0), .035, 'Steel', n=10)
            M.solid((0, h / 2, .35), (w, h, 1.0)); M.solid((0, h * .22, -h * .35), (w, h * .44, .3)); return poly
    quarter(0, 4.2, 9, 1.7, 0, 'WoodPale'); quarter(0, -4.2, 6, 1.2, 180, 'WoodPale'); quarter(-7.8, 0, 5, 1.4, -90, 'Orange')
    M.prism([(-2, 0), (-.8, .6), (.8, .6), (2, 0)], 2.2, 5.4, 'Teal', 'z') if False else None
    with M.at(3.4, 0, 0, 0):   # piramide bassa
        M.loft([[(-1.9, .04, -1.9), (1.9, .04, -1.9), (1.9, .04, 1.9), (-1.9, .04, 1.9)], [(-.7, .55, -.7), (.7, .55, -.7), (.7, .55, .7), (-.7, .55, .7)]], 'Teal', False); M.solid((0, .28, 0), (2.4, .5, 2.4))
    for z in (-1.2, 1.4):
        M.cyl((-4.6, .45, z), (-1.2, .45, z), .035, 'Steel', n=10)
        for x in (-4.4, -1.4):
            M.cyl((x, 0, z), (x, .45, z), .03, 'Steel', n=8)
        M.solid((-2.9, .25, z), (3.4, .45, .1))
    with M.at(7.6, 0, -1, 90):  # muro dipinto
        M.box((0, 1.3, 0), (7, 2.6, .25), 'BrickPale', .03); M.solid((0, 1.3, 0), (7, 2.6, .3))
        for s, q in ((-1, 0), (1, 180)):
            with M.at(0, 0, 0, q):
                M.ball((-2.1, 1.5, -.14), (.85, .85, .03), 'Orange', 24, 8); M.ball((-2.1, 1.5, -.16), (.55, .55, .03), 'Yellow', 24, 8); M.prism([(-1, .3), (3.2, .3), (3.2, 1.0), (-.4, 1.0)], -.15, -.13, 'Teal', 'z'); M.text('SALTA', (1.0, 1.6, -.14), 1.0, 'Purple', .02); M.text('O SPOSTATI', (1.2, .62, -.16), .42, 'Cream', .02)
    return M


@prop
def Mongolfiera():
    M = Mesh('Mongolfiera')
    n, prof = 24, [(.75, 3.2), (1.5, 4.1), (2.9, 6.0), (3.55, 7.9), (3.3, 9.6), (2.2, 10.9), (.7, 11.5), (.02, 11.6)]
    for k in range(n):
        a0, a1 = k * TAU / n, (k + 1) * TAU / n; mt = ('Red', 'Cream', 'Orange')[k % 3]
        g = [[(r * (1 + .03 * m.sin(m.pi * u)) * m.cos(a0 + (a1 - a0) * u), y, r * (1 + .03 * m.sin(m.pi * u)) * m.sin(a0 + (a1 - a0) * u)) for u in (0, .33, .66, 1)] for r, y in prof]
        M.sheet(g, mt, True); M.sheet(g, mt, True, flip=True)
    M.tube(ring_(.76, 3.2, 28), .04, 'WoodDark', 6); M.box((0, .62, 0), (1.5, 1.1, 1.5), 'Wicker', .12); M.box((0, 1.14, 0), (1.62, .1, 1.62), 'Leather', .04)
    for x in (-.66, .66):
        for z in (-.66, .66):
            M.tube([(x, 1.15, z), (x * .82, 3.2, z * .82)], .02, 'Rust', 5); M.ball((x * 1.25, .55, z * 1.25), (.13, .2, .13), 'Hay', 10, 8)
    M.cyl((0, 2.1, 0), (0, 2.5, 0), .12, 'Steel', n=14)
    for a in (.6, 2.7, 4.7):
        M.tube([(1.2 * m.cos(a), 3.9, 1.2 * m.sin(a)), (3.6 * m.cos(a), .05, 3.6 * m.sin(a))], .018, 'Hay', 4); M.cyl((3.6 * m.cos(a), 0, 3.6 * m.sin(a)), (3.6 * m.cos(a), .35, 3.6 * m.sin(a)), .05, 'Iron', n=8)
    M.solid((0, .7, 0), (1.7, 1.4, 1.7))
    return M


@prop
def Domino():
    """Pietre da domino alte come case basse, in cerchio. Nessuno sa chi le ha messe."""
    M = Mesh('Domino')
    pips = {1: [(0, 0)], 2: [(-1, -1), (1, 1)], 3: [(-1, -1), (0, 0), (1, 1)], 4: [(-1, -1), (1, 1), (-1, 1), (1, -1)], 5: [(-1, -1), (1, 1), (-1, 1), (1, -1), (0, 0)], 6: [(-1, -1), (1, 1), (-1, 1), (1, -1), (-1, 0), (1, 0)], 0: []}
    r = random.Random(21)
    for k in range(9):
        a = k * TAU / 9; fallen = k == 4
        with M.at(5.1 * m.cos(a), 0, 5.1 * m.sin(a), 90 - m.degrees(a) + r.uniform(-6, 6)):
            up, dn = r.randint(0, 6), r.randint(1, 6)
            if fallen:
                M.box((0, .26, -.9), (1.6, .5, 3.2), 'Cream', .12); M.solid((0, .26, -.9), (1.6, .5, 3.2)); continue
            M.box((0, 1.55, 0), (1.6, 3.3, .52), 'Cream', .13, tilt=(r.uniform(-4, 4), r.uniform(-3, 3))); M.solid((0, 1.5, 0), (1.6, 3, .6))
            for f in (-1, 1):
                M.box((0, 1.55, f * .27), (1.2, .05, .02), 'Black')
                for q, y in ((up, 2.38), (dn, .8)):
                    for px, py in pips[q]:
                        M.ball((px * .42, y + py * .42, f * .265), (.13, .13, .035), 'Black', 14, 6)
    M.lathe((0, 0, 0), [(1.5, 0), (1.5, .16), (1.35, .24), (.02, .26)], 'Stone', 30); M.box((0, .72, 0), (.95, .95, .95), 'Red', .16)
    for q in ((0, 1.2, 0), (-.25, 1.2, .25), (.25, 1.2, -.25), (0, .72, -.48), (.24, .95, .48), (-.24, .5, .48)):
        M.ball(q, .09, 'White', 12, 8)
    M.solid((0, .6, 0), (1.5, 1.2, 1.5))
    return M


@prop
def Tram():
    """Il vecchio tram della linea 5: adesso serve colazioni."""
    M = Mesh('Tram')
    M.loft([superellipse(b, .55, 3.05, z, 28, .3) for z, b in ((-5.4, .95), (-5.1, 1.18), (-4.6, 1.25), (4.6, 1.25), (5.1, 1.18), (5.4, .95))], 'Green')
    M.loft([superellipse(b + .012, 1.55, 3.06, z * 1.002, 28, .28) for z, b in ((-5.4, .95), (-5.1, 1.18), (-4.6, 1.25), (4.6, 1.25), (5.1, 1.18), (5.4, .95))], 'Cream'); M.box((0, 3.12, 0), (1.7, .2, 8.6), 'Green', .08)
    for s in (-1, 1):
        for i in range(8):
            M.box((s * 1.25, 2.12, -4.0 + i * 1.14), (.05, .85, .95), 'Window' if i % 3 else 'Glass', .025)
        M.tube([(s * 1.27, 1.5, z) for z in (-4.7, 0, 4.7)], .025, 'Gold', 6); M.text('LINEA 5   COLAZIONI A TUTTE LE ORE', (s * 1.275, 1.12, 0), .3, 'Gold', .015, yaw=-90 * s)
        for z in (-3.4, -2.2, 2.2, 3.4):
            M.cyl((s * .55, .42, z), (s * .8, .42, z), .42, 'Iron', n=22)
        M.box((s * .72, .06, 0), (.1, .12, 13), 'Rust', .02)
    for q in (-1, 1):
        M.box((0, 2.15, q * 5.41), (1.5, .8, .05), 'Glass', .02); M.ball((0, 1.05, q * 5.42), (.17, .17, .08), 'HeadLamp', 18, 10); M.box((0, 2.83, q * 5.36), (.9, .26, .1), 'Black', .02); M.text('5 BAR', (0, 2.83, q * 5.43), .19, 'NeonGold', .02, yaw=0 if q < 0 else 180)
    for i in range(7):
        M.box((0, .04, -6 + i * 2), (2.4, .08, .28), 'WoodDark', .02)
    M.tube([(0, 3.2, 0), (0, 3.9, -.8), (0, 4.6, .2)], .03, 'Iron', 6); M.cyl((-.7, 4.6, .2), (.7, 4.6, .2), .03, 'Iron', n=6)
    # tenda e tavolini sul fianco
    g = [[(x, y, z) for z in np.linspace(-3.4, 3.4, 13)] for x, y in ((1.28, 2.75), (2.1, 2.62), (3.2, 2.3))]
    for k in range(12):
        c = [[row[k], row[k + 1]] for row in g]; mt = 'FabricRed' if k % 2 else 'FabricCream'; M.sheet(c, mt); M.sheet(c, mt, flip=True)
    for z in (-3.3, 3.3):
        M.cyl((3.15, 0, z), (3.15, 2.32, z), .035, 'White', n=8)
    for z in (-2, 0, 2):
        with M.at(2.5, 0, z):
            M.cyl((0, 0, 0), (0, .74, 0), .035, 'Iron', n=8); M.cyl((0, .74, 0), (0, .78, 0), .38, 'Marble', n=26); M.solid((0, .4, 0), (.7, .8, .7)); M.lathe((.1, .78, .05), [(.03, 0), (.05, .02), (.055, .08)], 'White', 12)
            for s in (-1, 1):
                M.cyl((0, 0, s * .62), (0, .44, s * .62), .03, 'Iron', n=6); M.cyl((0, .44, s * .62), (0, .5, s * .62), .19, 'Red', n=18)
    M.solid((0, 1.7, 0), (2.5, 3.4, 10.8))
    return M


@prop
def Aereo():
    """Un biposto da acrobazie piantato nel prato dal 1968. Il pilota sta benissimo, dicono."""
    M = Mesh('Aereo')
    with M.at(0, 0, 0, 0):
        k = m.radians(17); R = lambda x, y, z: (x, y * m.cos(k) + z * m.sin(k) + 1.55, z * m.cos(k) - y * m.sin(k))
        st = [(4.2, .42, .45), (3.6, .72, .72), (2.4, .82, .85), (.5, .78, .95), (-2, .5, .62), (-4.6, .16, .26)]
        M.loft([[R(w * m.cos(a), h * m.sin(a), -z) for a in [q * TAU / 22 for q in range(22)]] for z, w, h in st], 'Yellow'); M.loft([[R(w * 1.02 * m.cos(a), h * 1.02 * m.sin(a), -z) for a in [q * TAU / 22 for q in range(22)]] for z, w, h in ((4.25, .4, .43), (3.55, .73, .73))], 'Red')
        def wing(y, z, w, c, t, mt):
            P = lambda s: [(s, y + t * m.sin(q) * (.5 + .5 * m.cos(q / 2)), z + c * m.cos(q)) for q in [i * TAU / 14 for i in range(14)]]
            M.loft([[R(*p) for p in P(s)] for s in np.linspace(-w, w, 7)], mt)
        wing(-.45, -1.7, 5.4, .8, .1, 'Red'); wing(1.35, -1.9, 5.8, .85, .1, 'Red'); wing(.1, 4.3, 1.7, .5, .06, 'Red')
        for s in (-1, 1):
            for x in (1.4, 4.4):
                M.tube([R(s * x, -.4, -1.7), R(s * x, 1.3, -1.9)], .04, 'WoodDark', 6)
            M.tube([R(s * 1.4, -.4, -1.7), R(s * 4.4, 1.3, -1.9)], .012, 'Iron', 4); M.tube([R(s * 1.4, 1.3, -1.9), R(s * 4.4, -.4, -1.7)], .012, 'Iron', 4); M.ball(R(s * 3.6, 1.46, -1.9), (.5, .03, .5), 'Cream', 20, 6)
        M.prism([(3.8, .1), (4.9, .1), (5.0, 1.5), (4.4, 1.55)], -.05, .05, 'Red', 'x'); M.box(R(0, .95, .4), (.7, .35, .06), 'Pane', .02); M.ball(R(0, 0, -4.35), .2, 'Steel', 14, 10)
        for q in (0, 1):
            a = .5 + q * m.pi; M.tube([R(0, 0, -4.4), R(.6 * m.cos(a), .6 * m.sin(a), -4.42), R(1.15 * m.cos(a + .2), 1.15 * m.sin(a + .2), -4.3 + .3 * q)], .07, 'Wood', 8)
    r = random.Random(4)
    for i in range(18):
        a = r.uniform(0, TAU); M.ball((1.3 * m.cos(a), .02, -3.9 + 1.0 * m.sin(a)), (r.uniform(.2, .45), r.uniform(.1, .28), r.uniform(.2, .45)), 'Soil', 10, 7, .15, i)
    M.solid((0, 1.2, -1.2), (1.6, 2.4, 6.2)); M.solid((0, 1.2, -1.7), (10.6, 1.2, 1.5))
    return M


@prop
def Giostra():
    """Giostra coi cavalli, ferma da anni sull'ultima canzone."""
    M = Mesh('Giostra')
    M.lathe((0, 0, 0), [(4.1, 0), (4.1, .3), (3.95, .36), (.4, .37)], 'WoodPale', 44); M.tube(ring_(4.08, .2, 44), .05, 'Gold', 6); M.lathe((0, .36, 0), [(.75, 0), (.75, 3.1), (.95, 3.2)], 'Cream', 24)
    for i in range(12):
        a0, a1 = i * TAU / 12, (i + 1) * TAU / 12; mt = 'FabricRed' if i % 2 else 'FabricCream'
        g = [[(r * m.cos(a0 + (a1 - a0) * u), y, r * m.sin(a0 + (a1 - a0) * u)) for u in (0, .5, 1)] for r, y in ((.05, 5.1), (1.6, 4.5), (4.3, 3.6))]
        M.sheet(g, mt); M.sheet(g, mt, flip=True)
        M.prism([(-1.12, 3.15), (0, 2.95), (1.12, 3.15), (1.12, 3.62), (-1.12, 3.62)], 0, .05, 'Gold' if i % 2 else 'Red', 'z') if False else None
        b = (a0 + a1) / 2; M.ball((4.28 * m.cos(b), 3.45, 4.28 * m.sin(b)), (.3, .22, .3), 'Gold' if i % 2 else 'Teal', 12, 8); M.ball((4.32 * m.cos(a0), 3.62, 4.32 * m.sin(a0)), .09, 'Bulb', 9, 7)
    M.tube(ring_(4.3, 3.6, 44), .07, 'Gold', 7); M.ball((0, 5.25, 0), .22, 'Gold', 16, 10)
    for i in range(8):
        a = i * TAU / 8 + .2; hy = 1.25 + .28 * m.sin(i * 2.2); mt = ('White', 'Teal', 'Cream', 'Pink')[i % 4]
        x, z = 2.9 * m.cos(a), 2.9 * m.sin(a); M.cyl((x, .36, z), (x, 3.7, z), .035, 'Gold', n=10)
        with M.at(x, hy, z, -m.degrees(a)):
            M.soft((0, 0, 0), (.36, .42, .98), mt, .75, 20, 12); M.tube([(0, .1, -.38), (0, .42, -.58), (0, .55, -.62)], .12, mt, 10); M.soft((0, .58, -.76), (.17, .2, .4), mt, .7, 14, 8); M.box((0, .23, .02), (.34, .07, .34), 'Red', .03)
            M.tube([(0, .32, -.44), (0, .62, -.56), (0, .7, -.7)], .05, 'Gold', 6); M.tube([(0, .1, .46), (0, .0, .66), (0, -.25, .7)], .05, 'Gold', 6)
            for s in (-1, 1):
                M.tube([(s * .12, -.12, -.32), (s * .13, -.36, -.52), (s * .13, -.52, -.36)], .045, mt, 6); M.tube([(s * .12, -.12, .32), (s * .13, -.4, .42), (s * .13, -.56, .58)], .045, mt, 6)
    for q in range(0, 180, 30):
        with M.at(yaw=q):
            M.solid((0, .18, 0), (7.8, .36, 2.1))
    M.solid((0, 2, 0), (1.6, 3.6, 1.6)); return M


@prop
def Osservatorio():
    M = Mesh('Osservatorio')
    M.lathe((0, 0, 0), [(3.1, 0), (3.1, .4), (2.8, .5), (2.8, 3.2), (3.0, 3.3), (3.0, 3.5)], 'Cream', 40)
    for i in range(33):   # cupola con la fessura aperta
        if i in (15, 16, 17):
            continue
        a0, a1 = i * TAU / 33 - m.pi / 2 - 16.5 * TAU / 33, (i + 1) * TAU / 33 - m.pi / 2 - 16.5 * TAU / 33
        g = [[(2.9 * m.cos(b) * m.cos(a), 3.5 + 2.75 * m.sin(b), 2.9 * m.cos(b) * m.sin(a)) for a in (a0, a1)] for b in np.linspace(0, m.pi / 2 - .02, 9)]
        M.sheet(g, 'Steel' if i % 2 else 'Teal'); M.sheet(g, 'Steel' if i % 2 else 'Teal', flip=True)
    M.cyl((0, 3.9, .4), (0, 6.0, -3.1), .42, 'White', n=24); M.cyl((0, 5.9, -2.95), (0, 6.15, -3.35), .48, 'Black', n=24); M.cyl((.5, 4.2, .2), (.5, 5.0, -1.1), .1, 'Ottone', n=12); M.lathe((0, 3.3, 0), [(.9, 0), (.8, .5), (.3, .9)], 'Iron', 18)
    M.box((0, 1.25, -2.78), (1.1, 2.3, .12), 'WoodDark', .03); M.box((0, 2.75, -2.9), (3.0, .5, .1), 'FabricDark', .03); M.text('OSSERVATORIO', (0, 2.75, -2.97), .3, 'NeonGold', .02)
    for a in (40, 90, 140, 220, 270, 320):
        with M.at(2.79 * m.sin(m.radians(a)) * -1, 0, 2.79 * m.cos(m.radians(a)) * -1, a):
            M.ball((0, 1.9, -.02), (.34, .34, .06), 'Window', 20, 8)
    r = random.Random(2)
    for i in range(26):
        a, y = r.uniform(0, TAU), r.uniform(.8, 3); M.ball((2.82 * m.cos(a), y, 2.82 * m.sin(a)), .035, 'NeonGold', 7, 5)
    for q in range(0, 180, 45):
        with M.at(yaw=q):
            M.solid((0, 1.7, 0), (5.7, 3.4, 2.3))
    return M


MAZE = ("#############", "#...#.......#", "#.#.#.#####.#", "#.#...#...#.#", "#.#####.#.#.#", "S.......#...E", "#.###.#######", "#.#...#.....#", "#.#.###.###.#", "#...#.....#.#", "#############")


@prop
def Labirinto():
    """Siepi alte due metri: si entra da un lato e si esce dall'altro, se va bene."""
    M = Mesh('Labirinto'); c = 1.55; W, H = len(MAZE[0]), len(MAZE); r = random.Random(6)
    for j, row in enumerate(MAZE):
        run = 0
        while run < W:
            if row[run] != '#':
                run += 1; continue
            end = run
            while end + 1 < W and row[end + 1] == '#':
                end += 1
            if end > run or not ((j > 0 and MAZE[j - 1][run] == '#') or (j < H - 1 and MAZE[j + 1][run] == '#')):
                x0, x1 = (run - W / 2) * c, (end + 1 - W / 2) * c; block(M, (x0 + x1) / 2, (j - H / 2 + .5) * c, x1 - x0 - c * .45, c * .55, r)
            run = end + 1
    for i in range(W):
        run = 0
        while run < H:
            if MAZE[run][i] != '#':
                run += 1; continue
            end = run
            while end + 1 < H and MAZE[end + 1][i] == '#':
                end += 1
            if end > run:
                z0, z1 = (run - H / 2) * c, (end + 1 - H / 2) * c; block(M, (i - W / 2 + .5) * c, (z0 + z1) / 2, c * .55, z1 - z0 - c * .45, r)
            run = end + 1
    x = (4 - W / 2 + .5) * c
    for s, t in ((-1, 'ENTRI'), (1, 'ESCI')):
        with M.at(s * (W / 2 * c + .15), 0, .0, 90 * s + 180):
            for q in (-1, 1):
                M.cyl((q * .85, 0, 0), (q * .85, 2.7, 0), .06, 'WoodDark', n=8)
            M.box((0, 2.6, 0), (2.1, .5, .08), 'WoodDark', .03); M.text(t, (0, 2.6, -.07), .32, 'Cream', .02)
    return M


def block(M, x, z, w, d, r):
    """Siepe potata: pareti mosse, spigoli morbidi e foglie vere che sporgono, non un cubo verde."""
    M.solid((x, 1.0, z), (w, 2.0, d)); H = 2.02
    nx, ny, nz = max(2, round(w / .3)), 7, max(2, round(d / .3))

    def skin(u, v, k):
        """k: 0 -z, 1 +x, 2 +z, 3 -x, 4 cima. La posizione dipende solo dal punto, cosi' le facce combaciano."""
        a, b, c = {0: (u, v, 0), 1: (1, v, u), 2: (1 - u, v, 1), 3: (0, v, 1 - u), 4: (u, 1, v)}[k]
        px, py, pz = x + (a - .5) * w, b * H, z + (c - .5) * d
        n = .035 * (m.sin(px * 5.1 + py * 3.3) + m.sin(pz * 4.7 - py * 2.9) + m.sin((px + pz) * 9.3 + py * 7.7))
        e = .1 * max(0, (py - H + .28) / .28) ** 2   # la cima si stringe appena
        sx, sz = (a - .5) * 2, (c - .5) * 2
        return (px + sx * (n - e), py + (n * .8 if b == 1 else 0), pz + sz * (n - e))
    V, ix, Q = [], {}, []
    for k in range(6):
        A, B = (nx if k in (0, 2, 4, 5) else nz), (nz if k > 3 else ny); g = []
        for j in range(B + 1):
            for i in range(A + 1):
                q = (x + (i / A - .5) * w, 0., z + (j / B - .5) * d) if k == 5 else skin(i / A, j / B, k)
                if k < 4 and j == 0:
                    q = (q[0], 0., q[2])
                if k == 5 and (i in (0, A) or j in (0, B)):
                    q = skin(i / A, 0, 0) if j == 0 else skin(1 - i / A, 0, 2) if j == B else skin(1 - j / B, 0, 3) if i == 0 else skin(j / B, 0, 1); q = (q[0], 0., q[2])
                key = tuple(round(c, 3) for c in q)
                if key not in ix:
                    ix[key] = len(V); V.append(q)
                g.append(ix[key])
        Q += [(g[j * (A + 1) + i], g[j * (A + 1) + i + 1], g[(j + 1) * (A + 1) + i + 1], g[(j + 1) * (A + 1) + i]) for j in range(B) for i in range(A)]
    M.add(V, Q, 'Leaf0', True)
    # ciuffi di foglie: piccoli rombi piegati verso fuori
    for q in range(int((w + d) * 2 * 2.0 * 6 + w * d * 18)):
        k = 4 if r.random() < w * d / (w * d + 4 * (w + d)) else (r.randrange(2) * 2 if r.random() < w / (w + d) else 1 + 2 * r.randrange(2))
        u, v = r.random(), .06 + .92 * r.random() ** .8
        p = np.array(skin(u, v, k)); o = np.array({0: (0, .3, -1), 1: (1, .3, 0), 2: (0, .3, 1), 3: (-1, .3, 0), 4: (0, 1, 0)}[k], float); s = r.uniform(.05, .09)
        t = np.cross(o, (r.uniform(-1, 1), r.uniform(-1, 1), r.uniform(-1, 1))); t /= np.linalg.norm(t) + 1e-6; b = np.cross(o, t)
        c = [p - t * s * .5, p + b * s * .42 + o * .025, p + t * s + o * r.uniform(.03, .06), p - b * s * .42 + o * .025]
        if np.dot(np.cross(c[1] - c[0], c[3] - c[0]), o) < 0:
            c = c[::-1]
        M.add([tuple(e) for e in c], [(0, 1, 2, 3)], ('Greens', 'Leaf2', 'Vine', 'Leaf0')[q % 4], False, orient=False)


@prop
def Faro():
    M = Mesh('Faro')
    M.lathe((0, 0, 0), [(3.0, 0), (2.9, .5), (2.3, .7)], 'Rock', 30)
    prof = [(2.0, .7), (1.9, 2.6), (1.78, 4.5), (1.66, 6.4), (1.55, 8.3), (1.45, 10.2), (1.36, 12)]
    for i in range(6):
        M.lathe((0, 0, 0), [prof[i], prof[i + 1]], 'White' if i % 2 else 'Red', 36)
    M.lathe((0, 12, 0), [(1.4, 0), (2.1, .15), (2.1, .3), (1.1, .32)], 'Iron', 36); M.tube(ring_(2.02, 13.1, 34), .035, 'White', 6); M.tube(ring_(2.02, 12.7, 34), .025, 'White', 6)
    for i in range(16):
        a = i * TAU / 16; M.cyl((2.02 * m.cos(a), 12.3, 2.02 * m.sin(a)), (2.02 * m.cos(a), 13.1, 2.02 * m.sin(a)), .025, 'White', n=6)
    M.lathe((0, 12.3, 0), [(1.0, 0), (1.0, 1.7)], 'Pane', 24); M.ball((0, 13.1, 0), (.45, .6, .45), 'HeadLamp', 18, 12)
    for i in range(8):
        a = i * TAU / 8; M.cyl((1.0 * m.cos(a), 12.3, 1.0 * m.sin(a)), (1.0 * m.cos(a), 14, 1.0 * m.sin(a)), .035, 'Iron', n=6)
    M.lathe((0, 14, 0), [(1.3, 0), (1.15, .25), (.5, .9), (.08, 1.2), (.05, 2.1)], 'Red', 28)
    M.box((0, 1.85, -1.92), (1.0, 2.2, .2), 'WoodDark', .05)
    for i, y in enumerate((4.2, 6.9, 9.6)):
        # finestre vere: cornice di pietra, vetro incassato, davanzale
        q = float(np.interp(y, [p[1] for p in prof], [p[0] for p in prof]))
        with M.at(yaw=(0, 130, 250)[i]):
            M.box((0, y, -q + .04), (.72, 1.06, .2), 'Stone', .05); M.box((0, y, -q - .05), (.5, .84, .06), 'Window', .02); M.box((0, y, -q - .085), (.04, .84, .03), 'WoodDark'); M.box((0, y + .06, -q - .085), (.5, .04, .03), 'WoodDark'); M.box((0, y - .56, -q - .04), (.84, .09, .3), 'Stone', .03)
    for q in (0, 45, 90, 135):
        with M.at(yaw=q):
            M.solid((0, 1.6, 0), (4.4, 3.2, 1.8))
    return M


# ---------------------------------------------------------------- cortili: poche copie, tutte diverse
@prop
def Pollaio():
    M = Mesh('Pollaio')
    M.box((-.9, .95, .3), (1.5, 1.1, 1.3), 'Red', .03); M.prism([(-.45, 1.45), (1.05, 1.45), (.3, 2.05)], -1.8, 0, 'RoofTile', 'x'); M.box((-.9, .85, -.36), (.45, .55, .04), 'Black'); M.prism([(-1.2, 0), (-.36, .58), (-.36, .52), (-1.2, -.05)], -1.1, -.7, 'WoodPale', 'x')
    for x in (-1.55, -.25):
        for z in (-.25, .85):
            M.cyl((x, 0, z), (x, .45, z), .04, 'WoodDark', n=6)
    for x0, z0, x1, z1 in ((0, -1.3, 2.2, -1.3), (2.2, -1.3, 2.2, 1.2), (0, 1.2, 2.2, 1.2)):
        for i in range(7):
            u = i / 6; M.box((x0 + (x1 - x0) * u, .45, z0 + (z1 - z0) * u), (.07, .9, .07), 'WoodPale', .01)
        for y in (.3, .7):
            M.cyl((x0, y, z0), (x1, y, z1), .02, 'WoodPale', n=5)
        M.solid(((x0 + x1) / 2, .45, (z0 + z1) / 2), (abs(x1 - x0) + .08, .9, abs(z1 - z0) + .08))
    r = random.Random(3)
    for x, z, t in ((.7, -.4, 'White'), (1.4, .4, 'Rust'), (1.7, -.7, 'White'), (.5, .6, 'Cream')):
        with M.at(x, 0, z, r.uniform(0, 360)):
            M.ball((0, .24, 0), (.13, .13, .19), t, 14, 10); M.ball((0, .43, -.16), .07, t, 10, 8); M.box((0, .43, -.25), (.025, .025, .06), 'Yellow'); M.ball((0, .51, -.16), (.015, .035, .045), 'Red', 8, 6); M.tube([(0, .28, .14), (0, .42, .26)], .05, t, 6)
            for s in (-1, 1):
                M.cyl((s * .05, 0, 0), (s * .05, .14, 0), .01, 'Yellow', n=5)
    M.solid((-.9, 1, .3), (1.6, 2, 1.4)); return M


@prop
def Grigliata():
    M = Mesh('Grigliata')
    M.box((-1.4, .5, .5), (1.1, 1.0, .8), 'Brick', .03); M.box((-1.4, 1.05, .5), (1.2, .1, .9), 'Stone', .02); M.box((-1.4, 1.75, .75), (1.0, 1.4, .3), 'Brick', .02); M.box((-1.4, 2.7, .75), (.42, .8, .3), 'Brick', .02)
    for i in range(9):
        M.cyl((-1.85 + i * .11, 1.16, .15), (-1.85 + i * .11, 1.16, .6), .01, 'Steel', n=5)
    for x in (-1.65, -1.4, -1.15):
        M.tube([(x, 1.2, .22), (x + .04, 1.21, .35), (x, 1.2, .5)], .035, 'Rust', 7)
    M.box((.9, .74, 0), (1.8, .07, .8), 'Wood', .02)
    for s in (-1, 1):
        M.box((.9, .44, s * .68), (1.8, .06, .28), 'Wood', .02)
        M.tube([(.9 + s * .7, 0, -.75), (.9 + s * .7, .72, -.2), (.9 + s * .7, .72, .2), (.9 + s * .7, 0, .75)], .035, 'WoodDark', 6)
    M.cyl((.9, .78, 0), (.9, 2.4, 0), .025, 'White', n=8); n = 8
    for i in range(n):
        a0, a1 = i * TAU / n, (i + 1) * TAU / n; g = [[(.9 + r * m.cos(a), y, r * m.sin(a)) for a in (a0, a1)] for r, y in ((.02, 2.45), (1.35, 2.05))]; mt = 'Orange' if i % 2 else 'FabricCream'; M.sheet(g, mt); M.sheet(g, mt, flip=True)
    for x, z, t in ((.4, .1, 'Green'), (1.3, -.15, 'Rust'), (.8, .2, 'Green')):
        M.cyl((x, .78, z), (x, .98, z), .03, t, .015, 10)
    M.solid((-1.4, .8, .6), (1.2, 1.6, .9)); M.solid((.9, .4, 0), (1.8, .8, 1.6)); return M


@prop
def Piscinetta():
    M = Mesh('Piscinetta')
    for y, t in ((.12, 'Teal'), (.3, 'White'), (.48, 'Teal')):
        M.tube(ring_(1.45, y, 34), .115, t, 10)
    M.lathe((0, 0, 0), [(1.4, .42), (.02, .43)], 'Water', 30); M.ball((.5, .5, .2), .19, 'Red', 16, 12); M.ball((.5, .5, .2), (.193, .06, .193), 'White', 16, 8)
    with M.at(-.5, .5, -.3, 30):
        M.ball((0, .05, 0), (.17, .11, .22), 'Yellow', 14, 10); M.ball((0, .2, -.13), .1, 'Yellow', 12, 9); M.box((0, .19, -.25), (.08, .03, .08), 'Orange', .01)
    with M.at(2.3, 0, .1, 60):
        M.box((0, .3, .1), (.6, .05, 1.2), 'FabricBlue', .02); M.box((0, .55, .82), (.6, .05, .7), 'FabricBlue', .02, tilt=(-48, 0))
        for x in (-.28, .28):
            M.tube([(x, 0, -.45), (x, .3, -.4), (x, .3, .6), (x, .8, 1.05)], .02, 'White', 6)
    M.solid((0, .3, 0), (2.3, .6, 2.3)); return M


@prop
def PingPong():
    M = Mesh('PingPong')
    M.box((0, .76, 0), (1.52, .05, 2.74), 'Teal', .01)
    for x in (-.74, 0, .74):
        M.box((x, .79, 0), (.02, .004, 2.72), 'White')
    for z in (-1.35, 1.35):
        M.box((0, .79, z), (1.5, .004, .02), 'White')
    M.box((0, .87, 0), (1.72, .15, .01), 'White')
    for x in (-.6, .6):
        for z in (-1.0, 1.0):
            M.box((x, .37, z), (.07, .74, .07), 'Iron', .01)
    M.solid((0, .4, 0), (1.5, .8, 2.7)); return M


@prop
def Mattoni():
    """L'auto che qualcuno finira' di aggiustare. Domani."""
    M = Mesh('Mattoni')
    M.loft([superellipse(w, y0, y1, z, 22, .4) for z, w, y0, y1 in ((-1.95, .6, .55, .85), (-1.75, .8, .42, .95), (-.6, .86, .38, 1.0), (.9, .86, .38, 1.02), (1.7, .8, .42, .98), (1.95, .6, .55, .85))], 'Rust'); M.loft([superellipse(w, .95, y1, z, 20, .45) for z, w, y1 in ((-.75, .7, 1.05), (-.25, .72, 1.45), (.75, .72, 1.45), (1.35, .68, 1.06))], 'FabricBlue')
    for s in (-1, 1):
        for z in (-1.25, 1.2):
            for k in range(3):
                M.box((s * .62, .07 + k * .12, z), (.26, .11, .14), 'Brick', .01)
        M.box((s * .73, 1.24, .25), (.02, .28, .8), 'Black', .01); M.ball((s * .55, .72, -1.92), (.11, .11, .04), 'Black' if s > 0 else 'HeadLamp', 14, 8)
    M.box((0, 1.25, -1.5), (1.25, .04, .8), 'Orange', .02, tilt=(-52, 0)); M.box((0, .9, -1.35), (.6, .3, .5), 'Iron', .04)
    with M.at(1.5, 0, -1.2, 25):
        M.box((0, .16, 0), (.5, .3, .26), 'Red', .03); M.tube([(-.12, .32, 0), (0, .42, 0), (.12, .32, 0)], .015, 'Steel', 6)
    with M.at(-1.5, 0, 1.0):
        for k in range(3):
            M.lathe((.03 * k, .1 + k * .19, 0), [(.2, -.09), (.33, -.08), (.35, 0), (.33, .08), (.2, .09)], 'Rubber', 22)
    M.solid((0, .7, 0), (1.75, 1.4, 3.9)); return M


@prop
def Amaca():
    M = Mesh('Amaca')
    for s in (-1, 1):
        M.tube([(0, 0, s * 1.5), (0, 1.0, s * 1.75), (0, 1.75, s * 1.75)], .06, 'WoodDark', 8); M.box((0, .05, s * 1.3), (1.1, .09, .12), 'WoodDark', .02); M.solid((0, .9, s * 1.7), (.25, 1.8, .25))
        for k in range(7):
            M.tube([(0, 1.65, s * 1.72), ((k - 3) * .13, 1.05, s * 1.0)], .008, 'Hay', 4)
    M.box((0, .05, 0), (.12, .09, 2.9), 'WoodDark', .02); n = 9
    for k in range(6):
        g = [[(-.42 + .84 * (k + i) / 6, .62 + .43 * (z / 1.0) ** 2 + .16 * ((k + i) / 3 - 1) ** 2, z) for i in (0, 1)] for z in np.linspace(-1, 1, n)]; mt = ('Orange', 'FabricCream', 'Teal')[k % 3]; M.sheet(g, mt); M.sheet(g, mt, flip=True)
    M.soft((0, .92, .72), (.5, .14, .3), 'White', .6, 16, 8, tilt=20); M.box((.75, .22, .2), (.36, .44, .36), 'WoodPale', .02); M.lathe((.75, .44, .2), [(.03, 0), (.035, .13), (.03, .14)], 'Citrus', 12); return M


@prop
def Nani():
    """Sei nani da giardino che giocano a carte. Il settimo e' andato a prendere le birre."""
    M = Mesh('Nani')
    M.lathe((0, 0, 0), [(.42, 0), (.38, .05), (.12, .08), (.1, .3), (.5, .34), (.5, .4), (.02, .4)], 'Stone', 24); r = random.Random(7)
    for i in range(6):
        a = i * TAU / 6; hat = ('Red', 'Teal', 'Yellow', 'Purple', 'Orange', 'Green')[i]
        with M.at(.95 * m.cos(a), 0, .95 * m.sin(a), 90 - m.degrees(a)):
            M.lathe((0, 0, 0), [(.17, 0), (.21, .08), (.19, .3), (.12, .4)], ('Blue', 'Green', 'Rust', 'Teal', 'Purple', 'Red')[i], 16); M.ball((0, .47, 0), (.12, .12, .115), 'Skin', 14, 10); M.ball((0, .4, -.07), (.12, .14, .08), 'White', 12, 9); M.ball((0, .47, -.13), .035, 'Rose', 9, 7); M.lathe((0, .52, 0), [(.15, 0), (.1, .14), (.02, .36)], hat, 16)
            M.box((0, .27, -.21), (.15, .11, .01), 'Cream', .003, tilt=(-25, 0))
        M.box((.22 * m.cos(a), .41, .22 * m.sin(a)), (.09, .006, .12), 'Cream' if i % 2 else 'Red')
    for i in range(9):
        a, q = r.uniform(0, TAU), r.uniform(1.25, 1.6); h = r.uniform(.1, .2); M.cyl((q * m.cos(a), 0, q * m.sin(a)), (q * m.cos(a), h, q * m.sin(a)), .035, 'Cream', n=8); M.ball((q * m.cos(a), h, q * m.sin(a)), (.11, .07, .11), 'Red', 12, 7)
    M.solid((0, .25, 0), (1.9, .5, 1.9)); return M
