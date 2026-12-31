"""Macchine e tavoli da gioco, banchetto dei bicchieri, jukebox, cabinati, bancomat, edicola, benzinaio: dai disegni approvati. Il davanti guarda -z.

Le misure che il gioco usa per rulli, ruota, carte e fiches stanno in Felt.cs, Casino.cs e Street.cs: qui si rispettano, non si cambiano.
"""
import math as m, random
import numpy as np
from props import prop, Mesh, carve, stool, flat_text
from kit import TAU, rounded, arch
from negozi import label, card, slab, bezel, plate, whirl, flank, drink, FOOD
from luoghi import star, disc
import etichette


def decal(M, name, x, y, z, w, h=None, yaw=0):
    """Grafica stesa in piano, dritta per chi guarda da -z."""
    rim, px, ratio = etichette.contour(name, 40); h = h or w / ratio; c, s = m.cos(m.radians(yaw)), m.sin(m.radians(yaw))
    q = [(0, 0)] + rim; v = [(x + u * w / 2 * c + k * h / 2 * s, y, z - u * w / 2 * s + k * h / 2 * c) for u, k in q]; uv = [px(p) for p in q]; n = len(rim); f = [(0, 1 + i, 1 + (i + 1) % n) for i in range(n)]
    M.add(v, f, etichette.paint_of(name), False, orient=False, uvs=[[uv[i] for i in t] for t in f])


def patch(M, name, p, w, h, r):
    """Grafica ritagliata in un rettangolo stondato, qualunque sia il fondo della tavola."""
    c = etichette.corners(name); (u0, v0), (u1, v1) = c[0], c[2]; q = rounded(-w / 2, -h / 2, w / 2, h / 2, r, 8); v = [(p[0] + x, p[1] + y, p[2]) for x, y in q]; M.add(v, [tuple(range(len(q)))], etichette.paint_of(name), False, orient=False, uvs=[[(u0 + (u1 - u0) * (x / w + .5), v0 + (v1 - v0) * (y / h + .5)) for x, y in q]])


def blob(poly, k):
    """Sagoma rimpicciolita verso il centro."""
    cx, cy = np.mean(poly, 0); return [(cx + (x - cx) * k, cy + (y - cy) * k) for x, y in poly]


# ---------------------------------------------------------------- slot
@prop
def SlotMachine():
    """Slot da pavimento: insegna ovale con le lampadine, finestra dei rulli, tabella dei premi vera, GIRA, gettoniera, vaschetta."""
    M = Mesh('SlotMachine'); zf = -.3
    top = [(.385 - .27 * (1 - m.sin(a)), 1.5 + .27 * (1 - (1 - m.sin(a))) + .0) for a in ()]
    P = [(-.385, .1), (.385, .1)] + [(.385 - .24 + .24 * m.cos(a), 1.52 + .24 * m.sin(a)) for a in np.linspace(0, m.pi / 2, 9)] + [(-.385 + .24 - .24 * m.sin(a), 1.52 + .24 * m.cos(a)) for a in np.linspace(0, m.pi / 2, 9)]
    body = Mesh('corpo'); ring = lambda z, k: [(x, y, z) for x, y in blob(P, k)]
    body.loft([ring(zf, .975), ring(zf + .006, .99), ring(zf + .02, 1), ring(.285, 1), ring(.3, .98)], 'Vino')
    q = Mesh('vano'); q.loft([[(x, y, z) for x, y in rounded(-.302, 1.172, .302, 1.648, .03, 5)] for z in (zf - .1, zf + .42)], 'Interior'); carve(M, body, [(q, 'm')], 'Vino')
    # pannello crema e onde che scendono ai lati, davanti e sui fianchi
    slab(M, -.30, .13, .30, 1.13, zf - .006, zf + .01, 'Crema', .05, .003)
    for s in (-1, 1):
        T = np.linspace(0, 1, 14); path = lambda t, k: (s * (.302 + .074 * (3 * t * t - 2 * t * t * t)), 1.16 - .36 * t - k * (.05 + .2 * t))
        for lo, hi, mt in ((0, .36, 'Crema'), (.36, .68, 'Ocra'), (.68, 1., 'Orange')):
            M.sheet([[(*path(t, k), zf + .0065 - .013) for t in T] for k in (lo, hi)], mt, False, flip=s > 0)
        flank(M, s * .3862, -.28, .29, .62, 1.02, ((0, .36, 'Crema'), (.36, .68, 'Ocra'), (.68, 1., 'Orange')))
    # finestra
    bezel(M, (-.35, 1.122, .35, 1.698), (-.302, 1.172, .302, 1.648), zf - .035, zf + .012, 'Ottone', .06, .035)
    for x in (-.099, .099):
        M.box((x, 1.41, zf + .035), (.014, .47, .03), 'Ottone', .005)
    M.tube([(-.345, 1.41, zf - .03), (-.29, 1.41, zf - .012), (.29, 1.41, zf - .012), (.345, 1.41, zf - .03)], .0045, 'Ottone', 6)
    for s in (-1, 1):
        M.ball((s * .335, 1.41, zf - .036), .02, 'Ottone', 12, 8)
    M.box((0, 1.637, zf + .05), (.56, .012, .03), 'Bulb')
    # insegna ovale con lampadine
    E = lambda a, b, n=44: [(a * m.cos(t), 1.93 + b * m.sin(t)) for t in np.linspace(0, TAU, n, endpoint=False)]
    plate(M, E(.4, .262), -.24, -.09, 'Ottone', .02); label(M, 'o_FORTUNA', (0, 1.93, -.2425), .66, .41)
    for i in range(20):
        a = (i + .5) * TAU / 20; M.ball((.365 * m.cos(a), 1.93 + .233 * m.sin(a), -.243), .019, 'Bulb', 10, 7)
    M.box((0, 1.74, -.05), (.4, .14, .3), 'Ottone', .04)
    # tabella dei premi, GIRA, gettoniera
    slab(M, -.262, .735, .262, 1.105, zf - .02, zf, 'Ottone', .05, .005); label(M, 'o_tabella', (0, .92, zf - .0215), .5, .355)
    whirl(M, .13, .632, [(.088, zf), (.088, zf - .02), (.078, zf - .03), (.07, zf - .026)], 'Ottone', 28); M.cyl((.13, .632, zf), (.13, .632, zf - .03), .07, 'Red', n=28); label(M, 'o_GIRA', (.13, .632, zf - .0312), .145)
    slab(M, -.215, .572, -.105, .692, zf - .022, zf, 'Ottone', .02, .005); M.box((-.16, .632, zf - .022), (.016, .07, .005), 'Black', .003)
    for s in (-1, 1):
        for t in (-1, 1):
            M.ball((-.16 + s * .042, .632 + t * .047, zf - .022), .006, 'Chrome', 8, 5)
    # vaschetta con le monete
    bezel(M, (-.29, .3, .29, .52), (-.25, .345, .25, .485), zf - .1, zf, 'Ottone', .05, .03); M.box((0, .415, zf - .004), (.5, .14, .004), 'Interior'); M.box((0, .335, zf - .05), (.5, .02, .1), 'Ottone')
    r = random.Random(5)
    for i in range(26):
        x, z = r.uniform(-.21, .21), zf - r.uniform(.02, .085); y = .347 + .009 * (i // 7); M.cyl((x, y, z), (x + r.uniform(-.004, .004), y + .008, z), .026, 'Ottone', n=12)
    star(M, 0, .215, zf - .01, .06, 'Vino', .012)
    for x in (-.16, .16):
        star(M, x, .215, zf - .009, .035, 'Ocra', .01)
    M.prism(rounded(-.42, -.345, .42, .33, .05, 5), .035, .1, 'Ottone'); M.prism(rounded(-.4, -.325, .4, .31, .05, 5), .1, .125, 'Ottone')
    for x in (-.33, .33):
        for z in (-.26, .25):
            M.cyl((x, 0, z), (x, .04, z), .045, 'Ottone', n=14)
    M.cyl((.375, 1.15, -.05), (.41, 1.15, -.05), .075, 'Ottone', .066, 20)
    M.solid((0, 1, 0), (.82, 2, .68)); return M


@prop
def SlotLever():
    M = Mesh('SlotLever'); M.cyl((-.02, 0, 0), (.035, 0, 0), .052, 'Ottone', .045, 20); M.cyl((.01, .02, 0), (.03, .39, -.04), .018, 'Ottone', .014, 12); M.lathe((.0285, .37, -.042), [(.018, 0), (.024, .008), (.02, .018)], 'Ottone', 14); M.ball((.03, .43, -.045), .054, 'Rosso', 22, 16); return M


# ---------------------------------------------------------------- fiches e tavoli
def token(name, tone, tick):
    M = Mesh(name); M.lathe((0, 0, 0), [(.036, 0), (.038, .0015), (.038, .0085), (.036, .01), (.001, .01)], tone, 26)
    for i in range(8):
        with M.at(yaw=i * 45):
            M.box((0, .005, .0375), (.013, .0099, .003), tick)
    decal(M, 'c_f' + name[5:], 0, .0104, 0, .073, .073); return M


@prop
def Fiche1(): return token('Fiche1', 'Crema', 'Vino')


@prop
def Fiche5(): return token('Fiche5', 'Corallo', 'Crema')


@prop
def Fiche25(): return token('Fiche25', 'Petrolio', 'Crema')


@prop
def Fiche100(): return token('Fiche100', 'Caffe', 'Crema')


@prop
def Fiche500(): return token('Fiche500', 'Ocra', 'Crema')


TONES = ('Crema', 'Corallo', 'Petrolio', 'Caffe', 'Ocra')


def cards_table(name, felt, title):
    """Tavolo a mezzaluna: bordo imbottito con le borchie, fascia d'ottone, colonna di noce, cassetto delle fiches, sabot."""
    M = Mesh(name); half = [(1.25 * m.cos(m.pi + i * m.pi / 28), 1.05 * m.sin(m.pi + i * m.pi / 28)) for i in range(29)]; shape = half + [(1.25, .25), (-1.25, .25)]
    M.prism(shape, .86, .928, 'Noce'); black = title.startswith('BLACK')
    M.prism(blob(shape, .985), .92, .931, felt)
    if black:   # la fascia ad arco con la scritta, presa dal panno disegnato: cerchi attorno a (761, 1343) sulla tavola
        ox, oy = etichette.BOX2['c_panno'][0] - 20 * etichette.K2, etichette.BOX2['c_panno'][1] - 30 * etichette.K2; g, uv = [], []
        for q in np.linspace(1136, 1298, 4):
            for a in np.linspace(-m.radians(30.6), m.radians(30.6), 29):
                px, py = 761 + q * m.sin(a), 1343 - q * m.cos(a); g.append(((px - 761) / 940, .9318, -.235 - (py - 45) / 940)); uv.append(((ox + px * etichette.K2) / etichette.SIDE2, 1 - (oy + py * etichette.K2) / etichette.SIDE2))
        f = [(j * 29 + i, j * 29 + i + 1, (j + 1) * 29 + i + 1, (j + 1) * 29 + i) for j in range(3) for i in range(28)]; M.add(g, f, 'Etichette2', False, orient=False, uvs=[[uv[i] for i in t] for t in f])
    # bordo imbottito a spicchi, cuciture, borchie
    path = [(-1.25, .25)] + half + [(1.25, .25)]; dense = []
    for a, b in zip(path, path[1:]):
        k = max(1, int(m.dist(a, b) / .06)); dense += [(a[0] + (b[0] - a[0]) * i / k, a[1] + (b[1] - a[1]) * i / k) for i in range(k)]
    dense.append(path[-1]); n = len(dense); cut = [round(i * (n - 1) / 7) for i in range(8)]
    for a, b in zip(cut, cut[1:]):
        M.tube([(x, .945, z) for x, z in dense[a:b + 1]], .074, 'Pelle', 12)
    for i in cut[1:-1]:
        x, z = dense[i]; M.ball((x, .945, z), (.077, .077, .077), 'Vino', 12, 9)
    M.tube([(x * 1.012, .872, z * 1.012) for x, z in dense], .016, 'Ottone', 8)
    for i in range(2, n - 2, 4):
        x, z = dense[i]; q = m.hypot(x / 1.25, z / 1.05) or 1; M.ball((x * 1.055, .912, z * 1.06), .014, 'Ottone', 9, 6)
    M.prism(blob(shape, .93), .74, .87, 'Noce'); M.lathe((0, 0, -.32), [(.62, 0), (.62, .05), (.58, .075), (.42, .08)], 'Ottone', 36); M.lathe((0, .07, -.32), [(.44, 0), (.42, .06), (.3, .2), (.27, .36), (.33, .52), (.55, .68)], 'Noce', 32)
    for i in range(10):
        a = i * TAU / 10; M.tube([(q * m.cos(a), .07 + y, -.32 + q * m.sin(a)) for q, y in ((.445, 0), (.425, .06), (.305, .2), (.275, .36), (.335, .52), (.545, .67))], .011, 'Ottone', 6)
    # cassetto con le fiches in piedi
    for x, z, sx, sz in ((0, .175, .86, .02), (0, .045, .86, .02), (-.42, .11, .02, .15), (.42, .11, .02, .15)):
        M.box((x, .955, z), (sx, .055, sz), 'Noce', .006)
    for g in range(5):
        for s in (-1, 1):
            x = -.32 + g * .16 + s * .037
            for i in range(9):
                M.cyl((x, .957, .058 + i * .0118), (x, .957, .068 + i * .0118), .033, TONES[g], n=12)
            for i in (2, 5):
                M.cyl((x, .957, .0581 + i * .0118), (x, .957, .0679 + i * .0118), .0338, 'White', n=12)
    # sabot d'ottone col mazzo, scarti
    with M.at(.78, .932, .05):
        for s in (-1, 1):
            M.prism([(-.16, 0), (.16, 0), (.16, .15), (.1, .16), (-.16, .06)], s * .085 - .006, s * .085 + .006, 'Ottone', 'x')
        M.box((0, .08, .158), (.17, .16, .012), 'Ottone'); M.box((0, .01, 0), (.17, .012, .32), 'Ottone'); M.box((0, .05, .03), (.14, .08, .22), 'White', .004, tilt=(-14, 0)); M.add([(-.066, .075, -.095), (.066, .075, -.095), (.066, .133, .12), (-.066, .133, .12)], [(0, 1, 2, 3)], 'Etichette2', False, orient=False, uvs=[etichette.corners('c_dorso')])
    M.box((-.78, .945, .08), (.2, .02, .26), 'Noce', .006)
    for x, z, sx, sz in ((-.88, .08, .015, .26), (-.68, .08, .015, .26), (-.78, .205, .2, .015)):
        M.box((x, .965, z), (sx, .05, sz), 'Noce', .004)
    for i in range(4):
        with M.at(-.78 + .003 * i, .957 + i * .003, .075, i * 5):
            M.box((0, 0, 0), (.115, .002, .161), 'White'); decal(M, 'c_dorso', 0, .0016, 0, .113, .159) if i == 3 else None
    # caselle dove il gioco posa le puntate
    for i in range(5):
        a = m.pi + (i + .8) * m.pi / 5.6; x, z = .92 * m.cos(a), .82 * m.sin(a); stool(M, 1.62 * m.cos(a), 1.42 * m.sin(a), 'Pelle')
        if black:
            with M.at(x, .934, z, m.degrees(m.atan2(-x / 1.25, -z / 1.05)) * .8):
                p = rounded(-.085, -.075, .085, .075, .03, 5); M.tube([(u, 0, k) for u, k in p + p[:1]], .0042, 'Ottone', 6)
    if not black:
        for x, w, s_ in ((-.44, .5, 'PUNTO'), (.44, .5, 'BANCO'), (0, .3, 'PARI')):
            p = rounded(x - w / 2, -.7, x + w / 2, -.44, .05, 4); M.tube([(u, .933, q) for u, q in p + p[:1]], .0042, 'Ottone', 6)
            with M.at(x, .9355, -.66):
                M.add(*flat_text(s_, .06), 'Crema')
        with M.at(0, .9355, -.4):
            M.add(*flat_text(title, .085), 'Crema')
        for s in (-1, 1):
            M.tube([(x, .933, -.30 - s * .0 + .05 * m.cos(x * 1.5) - (.13 if s > 0 else 0)) for x in np.linspace(-.62, .62, 17)], .0035, 'Ottone', 5)
    M.solid((0, .5, -.3), (2.6, 1, 1.45)); return M


@prop
def BlackjackTable():
    return cards_table('BlackjackTable', 'Petrolio', 'BLACKJACK PAGA 3 A 2')


@prop
def BaccaratTable():
    return cards_table('BaccaratTable', 'Vino', 'BACCARAT')


@prop
def RouletteTable():
    """Tavolo da roulette: noce spesso con l'ansa per la ruota, gambe tornite, panno verde, bacino con rombi d'ottone."""
    M = Mesh('RouletteTable'); cx = -1.0
    from shapely.geometry import Point, box
    shp = box(-1.45, -.62, 1.5, .62).buffer(.24, 10).union(Point(cx, 0).buffer(.8, 24)).buffer(.12, 8).buffer(-.12, 8)
    ring = lambda k: [(float(x), float(z)) for x, z in list(shp.buffer(k, 10).simplify(.004).exterior.coords)[:-1]]
    M.prism(ring(-.02), .85, .925, 'Noce'); inner = ring(-.1); M.prism(inner, .92, .9365, 'Petrolio')
    rim = ring(-.045); M.tube([(x, .94, z) for x, z in rim + rim[:1]], .062, 'Noce', 12); low = ring(.012); M.tube([(x, .9, z) for x, z in low + low[:1]], .011, 'Ottone', 6)
    M.box((.1, .8, 0), (2.3, .12, .96), 'Noce', .02)
    for x in (-1.2, 1.2):
        for z in (-.42, .42):
            M.lathe((x, 0, z), [(.075, 0), (.095, .03), (.085, .09), (.055, .12), (.085, .16), (.1, .21), (.085, .26), (.055, .29), (.09, .34), (.135, .43), (.14, .5), (.11, .58), (.065, .63), (.1, .67), (.1, .7)], 'Noce', 20); M.box((x, .78, z), (.24, .17, .24), 'Noce', .015); M.lathe((x, .625, z), [(.068, 0), (.076, .01), (.068, .02)], 'Ottone', 18)
    # bacino: stesse quote che usa la pallina
    M.lathe((cx, .93, 0), [(.6, 0), (.625, .03), (.625, .1), (.605, .14), (.565, .155), (.53, .14), (.47, .1), (.42, .07), (.05, .07)], 'Noce', 48)
    for q, y, w in ((.628, 1.0, .013), (.548, 1.082, .007), (.424, 1.004, .008)):
        M.tube([(cx + q * m.cos(a), y, q * m.sin(a)) for a in np.linspace(0, TAU, 49)], w, 'Ottone', 7)
    for i in range(8):
        with M.at(cx, 0, 0, i * 45 + 22.5):
            g = [(0, 1.052, .452), (.016, 1.063, .488), (0, 1.076, .522), (-.016, 1.063, .488), (0, 1.075, .486)]; M.add(g, [(4, 1, 0), (4, 2, 1), (4, 3, 2), (4, 0, 3), (4, 0, 1), (4, 1, 2), (4, 2, 3), (4, 3, 0)], 'Ottone', False, orient=False)
    for i in range(5):
        stool(M, -.5 + i * .5, -1.05, 'Pelle')
    # rastrello e fiches del banco
    M.box((1.2, .955, .5), (.6, .035, .17), 'Noce', .01)
    for g in range(5):
        for i in range(7):
            M.cyl((.97 + g * .115, .973 + i * .0102, .5), (.97 + g * .115, .9825 + i * .0102, .5), .037, TONES[g], n=16)
        M.cyl((.97 + g * .115, .973 + .03, .5), (.97 + g * .115, .973 + .04, .5), .0378, 'White', n=16)
    M.cyl((.1, .95, .56), (.75, .95, .5), .008, 'Noce', n=8); M.box((.09, .945, .565), (.02, .02, .12), 'Ottone', .004)
    M.solid((.03, .5, 0), (3.42, 1, 1.5)); return M


@prop
def RouletteHub():
    """Torretta d'ottone con i quattro bracci a pallina: gira con le caselle."""
    M = Mesh('RouletteHub'); M.lathe((0, 0, 0), [(.085, 0), (.085, .014), (.07, .024), (.05, .03), (.034, .05), (.032, .075), (.05, .09), (.05, .125), (.034, .135), (.022, .15), (.026, .165), (.02, .175)], 'Ottone', 28); M.ball((0, .2, 0), .032, 'Ottone', 18, 12)
    for i in range(4):
        a = i * TAU / 4; c, s = m.cos(a), m.sin(a); M.cyl((.04 * c, .107, .04 * s), (.15 * c, .107, .15 * s), .011, 'Ottone', .008, 10); M.ball((.16 * c, .107, .16 * s), .021, 'Ottone', 14, 9)
    return M


# ---------------------------------------------------------------- tre bicchieri
@prop
def Bicchiere():
    """Bicchiere smaltato capovolto: stella, due righe, bordi scheggiati. Origine sul tavolo."""
    M = Mesh('Bicchiere'); R = lambda y: .056 - .017 * y / .122
    M.lathe((0, 0, 0), [(.0585, .0015), (.06, .004), (.0585, .0075), (.0555, .009), (R(.115), .115), (R(.122), .122), (.034, .1245), (.033, .1225), (.001, .1222)], 'Crema', 30)
    for q, y, w in ((.0592, .0042, .003), (.0382, .1222, .0024)):   # bordi di ferro dove lo smalto e' saltato
        M.tube([(q * m.cos(a), y, q * m.sin(a)) for a in np.linspace(0, TAU, 33)], w, 'StoneDark', 7)
    for a, b in ((.014, .023), (.03, .039)):
        M.lathe((0, 0, 0), [(R(a) + .0009, a), (R(b) + .0009, b)], 'Rosso', 30)
    for q in (0, 180):   # stella davanti e dietro, avvolta sul cono
        with M.at(yaw=q):
            pts = [(0., 0.)] + [((.0165 if k % 2 == 0 else .007) * m.sin(k * m.pi / 5), (.0165 if k % 2 == 0 else .007) * m.cos(k * m.pi / 5)) for k in range(10)]
            v = [((R(.074 + y) + .001) * m.sin(x / R(.074 + y)), .074 + y, -(R(.074 + y) + .001) * m.cos(x / R(.074 + y))) for x, y in pts]; M.add(v, [(0, 1 + i, 1 + (i + 1) % 10) for i in range(10)] + [(0, 1 + (i + 1) % 10, 1 + i) for i in range(10)], 'Rosso', False, orient=False)
    return M


@prop
def PallinaRossa():
    M = Mesh('PallinaRossa'); M.ball((0, .023, 0), .023, 'FabricRed', 20, 14); return M


@prop
def Cartone():
    """Il banco da strada: cassetta della frutta, panno rosso sfrangiato, cartone, barattolo delle vincite e cartello. Il piano sta a .7805."""
    M = Mesh('Cartone'); r = random.Random(4)
    for z in (-.25, .25):   # cassetta: assi con la fessura, montanti, borchie
        for k in range(3):
            M.box((0, .13 + k * .225, z), (.8, .205, .03), 'WoodPale' if k == 1 else 'Wood', .006)
    for x in (-.4, .4):
        for k in range(3):
            M.box((x, .13 + k * .225, 0), (.03, .205, .5), 'Wood' if k != 1 else 'WoodPale', .006)
        for z in (-.255, .255):
            M.box((x, .36, z), (.075, .72, .045), 'Noce', .008)
            for y in (.13, .355, .58):
                M.ball((x, y, z + m.copysign(.024, z)), (.012, .012, .006), 'Ottone', 9, 6)
        M.box((x + m.copysign(.0155, x), .5, 0), (.004, .05, .16), 'Black', .002)
    label(M, 't_fragile', (.06, .25, -.2665), .34, None, tilt=6)
    with M.at(yaw=180):
        label(M, 't_fragile', (-.06, .25, -.2665), .34, None, tilt=-4)
    # panno rosso, orlo strappato
    p = []; x0, z0 = .485, .325
    for a, b in (((-x0, -z0), (x0, -z0)), ((x0, -z0), (x0, z0)), ((x0, z0), (-x0, z0)), ((-x0, z0), (-x0, -z0))):
        k = 26 if abs(a[0] - b[0]) > .1 else 18; p += [(a[0] + (b[0] - a[0]) * i / k, a[1] + (b[1] - a[1]) * i / k) for i in range(k)]
    p.append(p[0]); hem = []
    for i, (x, z) in enumerate(p[:-1]):
        sag = .1 + .14 * max(0, 1 - abs(x + .12) / .22) * (abs(z) > .3) + .07 * (abs(x) > .42 and abs(z) > .25) + .025 * m.sin(i * 1.3) + r.uniform(-.018, .018); hem.append(.735 - sag)
    hem.append(hem[0]); wav = lambda i, k: 1 + k * (.02 * m.sin(i * .9))
    g = [[(x * .99, .7515, z * .99) for x, z in p], [(x * 1.005, .74, z * 1.01) for x, z in p], [(x * wav(i, 1), (.74 + h) / 2, z * wav(i, 1.4)) for i, ((x, z), h) in enumerate(zip(p, hem))], [(x * wav(i, 1.6), h, z * wav(i, 2)) for i, ((x, z), h) in enumerate(zip(p, hem))]]
    M.sheet(g, 'FabricRed', True, flip=True); M.sheet([[(x * .992, y, z * .988) for x, y, z in q] for q in g], 'FabricRed', True); M.box((0, .737, 0), (.92, .02, .61), 'FabricRed')
    # cartone ondulato
    Q = [(-.56, -.33), (-.2, -.345), (.3, -.33), (.57, -.34), (.555, .1), (.57, .335), (.1, .33), (-.55, .345), (-.565, 0)]
    M.prism(Q, .7735, .7805, 'Cardboard'); M.prism(Q, .7515, .757, 'Cardboard')
    for a, b in (((-.555, -.329), (.56, -.329)), ((.555, .325), (-.545, .325)), ((.556, -.33), (.556, .325)), ((-.556, .33), (-.556, -.325))):
        L = m.dist(a, b); k = int(L / .013); M.tube([(a[0] + (b[0] - a[0]) * i / k, .7585 if i % 2 else .772, a[1] + (b[1] - a[1]) * i / k) for i in range(k + 1)], .0022, 'CardboardDark', 4)
    M.box((0, .765, 0), (1.09, .013, .63), 'CardboardDark')
    # barattolo delle vincite
    with M.at(-.475, .7805, .25):
        M.lathe((0, 0, 0), [(.05, 0), (.056, .006), (.056, .085), (.05, .098), (.046, .102)], 'Crema', 24); M.lathe((0, .1, 0), [(.052, 0), (.052, .02), (.046, .026), (.002, .027)], 'Ottone', 24); M.box((0, .127, 0), (.034, .003, .006), 'Black')
        for q in (0, 180):
            with M.at(yaw=q):
                label(M, 't_vincite', (0, .046, 0), .098, .062, .0573)
    # cartello a cavalletto, si legge da tutte e due le parti
    with M.at(.465, .7805, .262, -14):
        for q in (0, 180):
            with M.at(yaw=q):
                w, h, t = .105, .148, .042; v = [(-w, 0, -t), (w, 0, -t), (w, h, -.003), (-w, h, -.003)]; M.add(v, [(0, 1, 2, 3), (3, 2, 1, 0)], 'Cardboard', False, orient=False)
                V = [(x * .97, y * .97 + .003, z - .0012) for x, y, z in v]; M.add(V, [(0, 1, 2, 3)], 'Etichette2', False, orient=False, uvs=[etichette.corners('t_cartello')])
                for x in (-.093, .093):
                    M.ball((x, .135, -.0075), (.005, .005, .003), 'Ottone', 8, 5)
    return M


# ---------------------------------------------------------------- jukebox e cabinati
@prop
def Jukebox():
    """Jukebox ad arco: tubi accesi, insegna, dischi in vetrina, sei canzoni, griglia con la stella."""
    M = Mesh('Jukebox'); zf = -.3; A = lambda w, h, n=22: arch(0, .1, w, h, n)
    M.prism(A(1.0, 1.66), zf + .04, .3, 'Noce', 'z'); M.prism(A(.97, 1.64), zf, zf + .05, 'Vino', 'z')
    for r, mt, q, z in ((.96, 'Vino', .032, -.005), (.88, 'TuboArancio', .03, -.012), (.8, 'TuboGiallo', .03, -.008)):
        p = arch(0, .42, r, 1.31 - (.96 - r) * .5, 24); M.tube([(x, y, zf + z) for x, y in p[1:-1]] if False else [(p[0][0], p[0][1], zf + z)] + [(x, y, zf + z) for x, y in p[1:-1]] + [(p[-1][0], p[-1][1], zf + z)], q, mt, 9)
    for s in (-1, 1):   # basi crema e fasce d'ottone
        M.box((s * .43, .32, zf - .005), (.16, .24, .06), 'Crema', .02)
        for y0 in (1.07, .17):
            for k in range(3):
                M.box((s * .43, y0 + k * .036, zf - .01), (.2, .031, .1), 'Ottone', .013)
    for k in range(4):
        M.box((-.06 + k * .04, 1.705, zf - .01), (.036, .15, .12), 'Ottone', .015)
    label(M, 'j_musica', (0, 1.42, zf - .006), .66, .3)
    # vetrina dei dischi
    bezel(M, (-.335, .93, .335, 1.262), (-.305, .96, .305, 1.235), zf - .03, zf + .01, 'Ottone', .1, .08); M.box((0, 1.095, zf - .001), (.61, .28, .004), 'Interior')
    for i, (x, mt) in enumerate(((.13, 'Vino'), (.085, 'Black'), (.045, 'Ocra'), (0, 'Black'))):
        M.cyl((x, 1.09, zf - .004 - i * .004), (x, 1.09, zf - .007 - i * .004), .124, mt, n=40)
    for q in (.07, .085, .1, .113):
        M.tube([(q * m.cos(a), 1.09 + q * m.sin(a), zf - .0236) for a in np.linspace(0, TAU, 37)], .0012, 'StoneDark', 4)
    label(M, 'j_disco', (0, 1.09, zf - .0242), .105, .105); M.ball((0, 1.09, zf - .025), .008, 'Ottone', 10, 7)
    M.add([(-.31, .955, zf - .0295), (.31, .955, zf - .0295), (.31, 1.24, zf - .0295), (-.31, 1.24, zf - .0295)], [(0, 1, 2, 3)], 'Pane', False, orient=False)
    for i in range(6):
        s = -1 if i % 2 == 0 else 1; y = .86 - i // 2 * .092; slab(M, s * .152 - .118, y - .036, s * .152 + .118, y + .036, zf - .012, zf, 'Crema', .02, .003); label(M, f'j_s{i}', (s * .152, y, zf - .0135), .226, .066); M.cyl((s * .305, y, zf), (s * .305, y, zf - .012), .026, 'Ottone', n=18); M.ball((s * .305, y, zf - .012), (.018, .018, .012), 'Crema', 14, 9)
    label(M, 'j_griglia', (-.055, .42, zf - .012), .46, .37); slab(M, -.285, .232, .175, .608, zf - .01, zf, 'Ottone', .04, .003); star(M, -.055, .42, zf - .018, .045, 'Ottone', .014)
    slab(M, .21, .43, .29, .6, zf - .014, zf, 'Ottone', .014, .003); M.box((.25, .53, zf - .015), (.01, .06, .004), 'Black', .002); M.ball((.25, .455, zf - .015), .008, 'Chrome', 8, 6)
    M.prism(rounded(-.53, -.35, .53, .32, .05, 5), .06, .16, 'Noce'); M.box((0, .14, zf - .055), (.66, .12, .05), 'Crema', .025); M.box((0, .14, zf - .058), (.3, .121, .05), 'Vino', .0)
    for x in (-.42, .42):
        for z in (-.26, .22):
            M.lathe((x, 0, z), [(.06, 0), (.07, .02), (.06, .06)], 'Ottone', 16)
    M.solid((0, .85, 0), (1.06, 1.7, .68)); return M


def cabinet(name, i, tone, dark):
    """Cabinato da sala giochi. Lo schermo e' il piano x +-.235, y 1.02-1.36, z -.115 (inclinato): Sala.cs ci disegna sopra la partita."""
    M = Mesh(name); W = .36
    side = [(-.33, .08), (.33, .08), (.33, 1.72), (.24, 1.82), (-.24, 1.82), (-.34, 1.76), (-.34, 1.56), (-.24, 1.47), (-.13, 1.36), (-.2, 1.02), (-.37, .92), (-.37, .84), (-.33, .8)]
    M.prism(blob(side, .985), -W + .02, W - .02, tone, 'x')
    for s in (-1, 1):
        M.prism(side, s * W - .022, s * W + .022, tone, 'x'); M.tube([(s * W, y, z) for z, y in side + side[:1]], .0145, 'Ottone', 6)
        for lo, hi, mt in ((0, .4, 'Orange'), (.4, .7, 'Ocra'), (.7, 1., 'Crema')):   # arco di colore sul fianco
            M.sheet([[(s * (W + .0235), .3 + 1.25 * m.sin(t * m.pi / 2) - .34 * k * (.25 + t), .3 - .5 * (1 - m.cos(t * m.pi / 2)) * 1.05 - .02) for t in np.linspace(0, 1, 16)] for k in (lo, hi)], mt, False, flip=s < 0)
    zf = -.33; label(M, f'x_f{i}', (0, .47, zf - .0085), .62, .6 * .74 + .13); slab(M, .1, .16, .26, .36, zf - .024, zf, 'Ottone', .02, .004)
    for x in (.155, .195):
        M.box((x, .29, zf - .026), (.01, .05, .004), 'Black', .002)
    M.cyl((.225, .2, zf - .02), (.225, .2, zf - .03), .012, 'Steel', n=12)
    label(M, f'x_i{i}', (0, 1.66, -.347), .64, .19)
    # schermo inclinato e plancia
    P = lambda x, y: (x, y, -.2 + (y - 1.02) * (.07 / .34) - .006)
    v = [P(-.33, 1.015), P(.33, 1.015), P(.33, 1.375), P(-.33, 1.375)]; M.add(v, [(0, 1, 2, 3)], 'Black', False, orient=False)
    q = rounded(-.265, 1.03, .265, 1.365, .05, 6); t = rounded(-.24, 1.05, .24, 1.345, .04, 6); n = len(q); f3 = lambda L, d: [(x, y, P(x, y)[2] - d) for x, y in L]
    M.add(f3(q, .004) + f3(t, .012), [(k, (k + 1) % n, n + (k + 1) % n, n + k) for k in range(n)], 'Fondo', True, orient=False)
    uv = etichette.corners(f'x_s{i}'); g = [(x, y, P(x, y)[2] - .004) for x, y in ((-.242, 1.047), (.242, 1.047), (.242, 1.348), (-.242, 1.348))]; M.add(g, [(0, 1, 2, 3)], 'Etichette2', False, orient=False, uvs=[uv])
    D = lambda x, u, h=0.: (x, .92 + .1 * u + h, -.37 + .17 * u - h * .55)   # plancia: u da 0 (davanti) a 1
    M.add([D(-.335, 0, .004), D(.335, 0, .004), D(.335, 1, .004), D(-.335, 1, .004)], [(0, 1, 2, 3)], 'Fondo', False, orient=False)
    a = D(-.19, .5); M.lathe((a[0], a[1] - .002, a[2]), [(.045, 0), (.04, .012), (.014, .018)], 'Ottone', 20); M.cyl((a[0], a[1], a[2]), (a[0], a[1] + .085, a[2] - .03), .009, 'Ottone', n=10); M.ball((a[0], a[1] + .1, a[2] - .036), .03, 'Rosso', 18, 12)
    for k, mt in enumerate(('Ocra', 'Orange', 'Turchese')):
        c = D(.02 + k * .1, .5); M.cyl(c, (c[0], c[1] + .012, c[2] - .007), .034, 'Fondo', n=20); M.cyl((c[0], c[1] + .01, c[2] - .006), (c[0], c[1] + .028, c[2] - .016), .028, mt, .024, 20)
    M.box((0, 1.465, -.25), (.6, .02, .1), 'Bulb')
    for x in (-.28, .28):
        for z in (-.26, .26):
            M.cyl((x, 0, z), (x, .09, z), .035, 'Fondo', n=12)
    M.solid((0, .92, 0), (.78, 1.84, .72)); return M


@prop
def CabinatoRazzo(): return cabinet('CabinatoRazzo', 0, 'Petrolio', 'Fondo')


@prop
def CabinatoCorsa(): return cabinet('CabinatoCorsa', 1, 'Rosso', 'Vino')


@prop
def CabinatoPesca(): return cabinet('CabinatoPesca', 2, 'Turchese', 'Petrolio')


# ---------------------------------------------------------------- bancomat, edicola, benzinaio
@prop
def Bancomat():
    """Sportello del conto comune: insegna accesa, tettuccio, schermo bombato, tastiera inclinata, scontrino, cassetto dei contanti, sportello di servizio."""
    M = Mesh('Bancomat'); zf = -.28
    M.box((0, .1, .02), (1.0, .09, .76), 'Fondo', .02); M.box((0, .165, .02), (.92, .06, .68), 'Fondo', .02)
    for x in (-.36, .36):
        for z in (-.24, .28):
            M.cyl((x, 0, z), (x, .07, z), .06, 'Fondo', n=16)
    body = Mesh('corpo'); ring = lambda z, k: [(x, y, z) for x, y in rounded(-.43 + k, .19 + k, .43 - k, 2.24 - k, .16 - k * .6, 7)]; body.loft([ring(zf, .02), ring(zf + .006, .008), ring(zf + .02, 0), ring(.32, 0), ring(.335, .016)], 'Petrolio')
    q = Mesh('vano'); q.loft([[(x, y, z) for x, y in rounded(-.36, .98, .36, 1.84, .03, 4)] for z in (zf - .1, zf + .1)], 'Interior'); carve(M, body, [(q, 'm')], 'Petrolio')
    label(M, 'k_BANCOMAT', (0, 2.08, zf - .024), .74, .17); slab(M, -.385, 1.985, .385, 2.175, zf - .022, zf + .01, 'Crema', .09, .006)
    M.loft([[(x, 1.89 + y * .8, z) for y, z in ((-.06, zf + .02), (-.055, zf - .16), (-.01, zf - .2), (.05, zf - .17), (.08, zf + .02))] for x in np.linspace(-.47, .47, 7)], 'Petrolio', True); M.box((0, 1.835, zf - .05), (.6, .014, .05), 'Bulb')
    slab(M, -.355, 1.42, .355, 1.835, zf + .012, zf + .09, 'Crema', .02, .004)
    # schermo bombato
    bezel(M, (-.325, 1.455, .115, 1.8), (-.285, 1.492, .075, 1.765), zf - .02, zf + .03, 'Fondo', .07, .06); label(M, 'k_schermo', (-.105, 1.628, zf + .008), .375, .285); M.add([(-.285, 1.49, zf + .001), (.075, 1.49, zf + .001), (.075, 1.766, zf + .001), (-.285, 1.766, zf + .001)], [(0, 1, 2, 3)], 'Pane', False, orient=False)
    label(M, 'k_carta', (.235, 1.725, zf + .0095), .19, .15); slab(M, .15, 1.52, .32, 1.6, zf - .012, zf + .02, 'Orange', .02, .006); M.box((.235, 1.56, zf - .013), (.12, .012, .004), 'Black', .001)
    # piano inclinato: tastiera, tasti colorati, scontrino
    y0, y1, z0, z1 = 1.1, 1.42, zf - .11, zf + .03; F = lambda x, u, d=0.: (x, y0 + (y1 - y0) * u + d * .4, z0 + (z1 - z0) * u - d * .92)
    v = [F(-.375, 0), F(.375, 0), F(.375, 1), F(-.375, 1), (-.375, y0, zf + .08), (.375, y0, zf + .08), (.375, y1, zf + .08), (-.375, y1, zf + .08)]; M.add(v, [(0, 1, 2, 3), (1, 5, 6, 2), (4, 0, 3, 7), (4, 5, 1, 0), (3, 2, 6, 7), (5, 4, 7, 6)], 'Steel')

    def key(x, u, w, h, mt, lab=None):
        c = [F(x + a * w / 2, u + b * h / 2, d) for d in (0, .016) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; M.add(c, [(4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], mt)
        if lab:
            M.add([F(x + a * w * .46, u + b * h * .46, .0168) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))], [(0, 1, 2, 3)], 'Etichette2', False, orient=False, uvs=[etichette.corners(lab)])
    for k, d in enumerate('123456789 0 '):
        key(-.27 + k % 3 * .088, .84 - k // 3 * .22, .074, .17, 'Crema', None if d == ' ' else f'k_n{d}')
    for k, mt in enumerate(('Vino', 'Ocra', 'Green')):
        key(.045, .8 - k * .26, .09, .17, mt)
    key(.235, .8, .16, .1, 'Steel'); a = [F(.175, .74, .02), F(.295, .74, .02), F(.295, .3, .03), F(.175, .3, .03)]; M.add(a, [(3, 2, 1, 0), (0, 1, 2, 3)], 'White', False, orient=False)
    # cassetto dei contanti e sportello di servizio
    bezel(M, (-.375, .86, .375, 1.095), (-.31, .905, .31, 1.05), zf - .05, zf + .01, 'Steel', .05, .035); M.box((0, .978, zf - .004), (.62, .145, .01), 'Steel'); label(M, 'k_contanti', (0, .978, zf - .0105), .2, .135)
    slab(M, -.345, .29, .345, .82, zf - .014, zf + .01, 'Petrolio', .05, .006)
    for y in (.42, .7):
        M.box((-.335, y, zf - .018), (.05, .1, .02), 'Steel', .006)
    M.cyl((.25, .62, zf - .012), (.25, .62, zf - .024), .032, 'Steel', n=18); M.box((.25, .616, zf - .025), (.007, .024, .003), 'Black')
    for k in range(3):
        M.box((-.02, .38 + k * .05, zf - .0145), (.26, .016, .004), 'Fondo', .002)
    for s in (-1, 1):
        flank(M, s * .4315, zf + .03, .31, .95, 1.72, ((0, .36, 'Ocra'), (.36, .62, 'Crema'), (.62, 1., 'Orange')))
    M.solid((0, 1.12, .02), (.96, 2.24, .72)); return M


@prop
def Kiosk():
    """Edicola: chiosco stondato, insegna, tenda smerlata, riviste appese, giornali, vasi di caramelle, gomme, cartoline sul girello."""
    M = Mesh('Kiosk'); r = random.Random(7); P = lambda k=0.: rounded(-1.5 - k, -.8 - k, 1.5 + k, .85 + k, .34 + k, 7)
    M.prism(P(.05), 0, .1, 'Ottone'); M.prism(P(), .1, .98, 'Petrolio'); M.prism(P(.06), .98, 1.05, 'Ottone'); back = rounded(-1.5, .1, 1.5, .85, .34, 7)
    M.prism(back, 1.05, 2.5, 'Petrolio')
    for s in (-1, 1):   # spalle con finestra
        M.prism(rounded(min(s * 1.5, s * 1.36), -.62, max(s * 1.5, s * 1.36), .3, .05, 4), 1.05, 2.5, 'Petrolio'); M.box((s * 1.505, 1.8, -.12), (.03, .95, .56), 'Ottone', .02); M.box((s * 1.515, 1.8, -.12), (.03, .85, .46), 'Window'); M.box((s * 1.53, 1.8, -.12), (.02, .04, .46), 'Ottone')
    M.box((0, 1.77, .09), (2.74, 1.44, .02), 'Noce')
    # onda dipinta sul bancone
    T = np.linspace(0, 1, 24)
    for lo, hi, mt in ((0, .3, 'Crema'), (.3, .62, 'Orange'), (.62, 1., 'Rosso')):
        M.sheet([[(-1.05 + 2.1 * t, .72 + .17 * m.sin((t - .5) * m.pi) - .34 * k * (1 - .35 * t), -.803) for t in T] for k in (lo, hi)], mt, False, flip=True)
    # interno: ripiano di pacchi, filo delle riviste
    M.box((-.35, 1.62, .0), (1.9, .03, .2), 'Noce', .008)
    for i in range(6):
        for k in range(4):
            M.box((-1.05 + i * .28, 1.645 + k * .022, .0), (.2, .02, .14), 'Crema' if (i + k) % 3 else 'WoodPale', .002)
    M.cyl((-1.36, 2.25, -.5), (1.36, 2.25, -.5), .012, 'Ottone', n=8)
    for i, n in enumerate(('Motori', 'Mare', 'Gol', 'Suono', 'Casa', 'Stelle')):
        x = -1.1 + i * .44; a = r.uniform(-2, 2)
        with M.at(x, 2.0, -.5, a):
            M.box((0, 0, 0), (.335, .49, .012), 'White', .002); card(M, 'e_' + n, (0, 0, -.0075), .325, .475); M.box((0, .245, -.004), (.045, .075, .03), 'Ottone', .008)
        with M.at(x + .02, 1.99, -.47, -a):
            M.box((0, 0, 0), (.33, .48, .012), ('Rosso', 'Turchese', 'Green', 'Corallo', 'Crema', 'FabricDark')[i], .002)
    # giornali nel leggio inclinato
    for i, n in enumerate(('e_Borgo', 'e_Riva')):
        x = -.92 + i * .62; M.box((x, 1.075, -.42), (.58, .05, .4), 'Noce', .01)
        for s in (-1, 1):
            M.prism([(-.62, 1.06), (-.2, 1.06), (-.2, 1.42), (-.26, 1.42), (-.62, 1.16)], x + s * .285 - .012, x + s * .285 + .012, 'Noce', 'x')
        for k in range(4):
            d = .02 * k; v = [(x - .26 + .006 * k, 1.1 + d * .4, -.585 + d), (x + .26 + .006 * k, 1.1 + d * .4, -.585 + d), (x + .26 + .006 * k, 1.47 + d * .4, -.3 + d), (x - .26 + .006 * k, 1.47 + d * .4, -.3 + d)]
            if k == 0:
                M.add(v, [(0, 1, 2, 3)], 'Etichette2', False, orient=False, uvs=[etichette.corners(n)])
            else:
                M.add(v, [(0, 1, 2, 3), (3, 2, 1, 0)], 'White', False, orient=False)
    # vasi di caramelle
    M.box((.5, 1.11, -.3), (.62, .12, .34), 'Petrolio', .015); M.box((.5, 1.175, -.3), (.64, .02, .36), 'Ottone', .006)
    for i, x in enumerate((.35, .64)):
        M.lathe((x, 1.185, -.32), [(.1, 0), (.125, .03), (.125, .2), (.1, .235), (.095, .25)], 'Pane', 22); M.lathe((x, 1.43, -.32), [(.105, 0), (.11, .02), (.08, .05), (.02, .06), (.025, .085), (.002, .1)], 'Ottone', 22)
        for k in range(34):
            a = k * 2.4; q = .085 * (((k * 7) % 11) / 11) ** .5; y = 1.21 + (k // 7) * .042
            M.ball((x + q * m.cos(a), y, -.32 + q * m.sin(a)), .03, (('Pink', 'White', 'Rosso') if i == 0 else ('Ocra', 'Rosso', 'Turchese', 'Orange'))[k % (3 if i == 0 else 4)], 8, 6)
    # espositore delle gomme
    for j in range(2):
        M.box((1.08, 1.08 + j * .1, -.5 + j * .16), (.5, .06, .16), 'Ottone', .008)
        for i in range(3):
            x = .92 + i * .16; y = 1.155 + j * .1; z = -.52 + j * .16
            for k in range(3):
                M.box((x, y, z + k * .036), (.145, .06, .03), 'Petrolio', .004)
            label(M, 'm_menta', (x, y, z - .0165), .142, .055)
    # tenda a righe smerlata
    n = 15; W = 2.96
    for i in range(n):
        x0 = -W / 2 + i * W / n; x1 = x0 + W / n; mt = 'Corallo' if i % 2 == 0 else 'Crema'; g = [[(x0 + (x1 - x0) * u, y, z) for u in np.linspace(0, 1, 5)] for y, z in ((2.62, -.58), (2.58, -.76), (2.48, -.94), (2.36, -1.04))] + [[(x0 + (x1 - x0) * u, 2.28 - .055 * m.sin(m.pi * u), -1.05) for u in np.linspace(0, 1, 5)]]
        M.sheet(g, mt, True); M.sheet(g, mt, True, flip=True)
    for s in (-1, 1):
        M.tube([(s * 1.46, 2.3, -.55), (s * 1.46, 2.36, -1.02)], .016, 'Ottone', 7)
    # tetto a cupola bassa e insegna
    M.prism(P(.1), 2.5, 2.6, 'Ottone'); M.loft([[(x, y, z) for x, z in P(k)] for y, k in ((2.6, .13), (2.68, .17), (2.78, .14), (2.86, .02), (2.92, -.2), (2.95, -.5))], 'Petrolio')
    slab(M, -1.22, 2.6, 1.22, 3.12, -1.0, -.84, 'Petrolio', .25, .02); slab(M, -1.17, 2.645, 1.17, 3.075, -1.02, -.98, 'Crema', .21, .006); patch(M, 'e_EDICOLA', (0, 2.86, -1.0215), 2.3, .39, .19)
    M.box((0, 2.485, -.3), (2.6, .04, .1), 'Bulb')
    # girello delle cartoline
    with M.at(-1.86, 0, -.62, 18):
        M.lathe((0, 0, 0), [(.22, 0), (.22, .03), (.06, .07), (.03, .12), (.03, 1.0)], 'Ottone', 20); M.cyl((0, 1.0, 0), (0, 2.0, 0), .018, 'Ottone', n=8); M.ball((0, 2.04, 0), .04, 'Ottone', 12, 8)
        for q in range(4):
            with M.at(yaw=q * 90):
                for j, n_ in enumerate(('e_c_Riva', 'e_c_Borgo')):
                    y = 1.22 + j * .42; M.box((0, y, -.15), (.3, .32, .01), 'White', .002); card(M, n_, (0, y, -.1565), .29, .31); M.tube([(-.16, y - .17, -.13), (-.16, y - .17, -.18), (.16, y - .17, -.18), (.16, y - .17, -.13)], .008, 'Ottone', 6)
        M.solid((0, 1, 0), (.42, 2, .42))
    M.solid((0, .55, 0), (3.12, 1.1, 1.75)); M.solid((0, 1.8, .45), (3.1, 1.5, .85)); return M


def pump(M, x, tone, name, price, side):
    """Pompa di benzina: contalitri a rulli, ovale, prezzo, globo col sole, pistola col tubo."""
    with M.at(x, .16, 0):
        M.box((0, .05, 0), (.66, .1, .5), tone, .02); zf = -.2
        ring = lambda z, k: [(u, v, z) for u, v in rounded(-.27 + k, .1 + k, .27 - k, 1.62 - k, .1 - k * .5, 6)]; M.loft([ring(zf, .018), ring(zf + .006, .007), ring(zf + .02, 0), ring(.18, 0), ring(.2, .018)], tone)
        for s in (-1, 1):   # davanti e dietro
            with M.at(yaw=0 if s < 0 else 180):
                slab(M, -.225, 1.13, .225, 1.585, zf - .012, zf, 'Crema', .08, .005); bezel(M, (-.18, 1.23, .18, 1.45), (-.145, 1.265, .145, 1.415), zf - .03, zf - .01, 'Steel', .025, .012); M.box((0, 1.34, zf - .0125), (.29, .15, .002), 'Black')
                for k in range(5):
                    card(M, f'z_n{(k * 3 + (2 if s < 0 else 5)) % 10 if k > 2 else 0}', (-.112 + k * .056, 1.34, zf - .0145), .052, .105)
                label(M, name, (0, .9, zf - .002), .43, .27); slab(M, -.14, .5, .14, .66, zf - .01, zf, 'Crema', .025, .003); label(M, price, (0, .58, zf - .0115), .24, .11)
                for u in (-.12, .12):
                    for v in (.52, .64):
                        M.ball((u, v, zf - .011), .007, 'Chrome', 8, 5)
                for k in range(3):
                    M.box((0, .27 + k * .05, zf - .004), (.26, .018, .012), tone, .006)
        M.lathe((0, 1.6, 0), [(.17, 0), (.17, .03), (.13, .05), (.13, .12), (.15, .14)], 'Vino', 24); M.ball((0, 1.93, 0), (.225, .225, .225), 'Crema', 26, 18)
        for q in (0, 180):   # sole dipinto sul globo
            with M.at(yaw=q):
                R = .2262; put = lambda u, v: (R * m.sin(u / R) * m.cos(v / R), 1.93 + R * m.sin(v / R), -R * m.cos(u / R) * m.cos(v / R))
                hub = [(0, -.05)] + [(.06 * m.cos(a), -.05 + .06 * m.sin(a)) for a in np.linspace(0, m.pi, 9)]; M.add([put(*p) for p in hub], [(0, i, i + 1) for i in range(1, 9)] + [(0, i + 1, i) for i in range(1, 9)], 'Ocra', False, orient=False)
                for k in range(7):
                    a = m.radians(8 + k * 27.3); c, s_ = m.cos(a), m.sin(a); p = [(c * d - s_ * w, -.05 + s_ * d + c * w) for d, w in ((.078, -.012), (.155, -.021), (.155, .021), (.078, .012))]; M.add([put(*e) for e in p], [(0, 1, 2, 3), (3, 2, 1, 0)], 'Ocra', False, orient=False)
        # pistola e tubo
        s = side; M.box((s * .295, 1.02, 0), (.06, .34, .16), 'Steel', .015); M.tube([(s * .34, 1.2, .0), (s * .36, 1.1, -.03), (s * .37, .98, 0)], .035, 'Steel', 10); M.tube([(s * .34, 1.2, 0), (s * .33, 1.32, .06), (s * .3, 1.36, .1)], .017, 'Steel', 8); M.tube([(s * .4, 1.12, -.02), (s * .43, 1.04, -.02), (s * .4, .96, -.01)], .009, 'Chrome', 6)
        M.tube([(s * .37, .98, 0), (s * .385, .7, .02), (s * .41, .38, .03), (s * .47, .24, .02), (s * .53, .36, 0), (s * .5, .7, 0), (s * .4, .98, .03), (s * .28, 1.08, .06)], .026, 'Rubber', 9)


@prop
def GasStation():
    """Benzinaio: pensilina stondata con BENZINA, due isole di pompe, estintore, casotto con la porta e l'orario."""
    M = Mesh('GasStation'); P = lambda k: rounded(-5.5 - k, -3.2 - k, 5.5 + k, 3.2 + k, 1.2 + k, 10)
    M.prism(P(-.25), 3.95, 4.05, 'Crema'); M.loft([[(x, y, z) for x, z in P(k)] for y, k in ((4.02, -.1), (4.08, 0), (4.1, .02))], 'Crema')
    for y0, y1, mt, k in ((4.08, 4.24, 'Ocra', .02), (4.24, 4.4, 'Crema', .02), (4.4, 4.82, 'Vino', .02)):
        M.prism(P(k), y0, y1, mt)
    M.loft([[(x, y, z) for x, z in P(k)] for y, k in ((4.82, .02), (4.88, -.05), (4.9, -.3))], 'Vino')
    for s in (-1, 1):   # insegna sui due lati lunghi, sole in rilievo e onde ai lati
        with M.at(yaw=0 if s < 0 else 180):
            slab(M, -1.72, 3.9, 1.72, 5.12, -3.34, -3.18, 'Crema', .3, .02); label(M, 'z_BENZINA', (0, 4.51, -3.343), 3.3, 1.14)
    for x, z in ((-3, 0), (4.4, 1.9), (4.4, -1.9)):
        M.lathe((x, .1, z), [(.34, 0), (.34, .3), (.3, .34), (.24, .36), (.23, 3.4), (.34, 3.5), (.38, 3.86)], 'Petrolio', 24); M.lathe((x, .1, z), [(.35, 0), (.35, .3), (.28, .35)], 'Stone', 24); M.solid((x, 2, z), (.6, 4, .6))
    for x, z in ((-3, -1.6), (-3, 1.6), (-.4, -1.6), (-.4, 1.6), (2.6, -2.4)):
        M.lathe((x, 3.9, z), [(.34, 0), (.36, .03), (.36, .08)], 'Ottone', 24); M.ball((x, 3.92, z), (.27, .05, .27), 'Bulb', 20, 8)
    # isola con quattro pompe attorno al pilastro
    M.prism(rounded(-5.0, -.6, -1.0, .6, .55, 7), 0, .16, 'Curb'); M.solid((-3, .08, 0), (4, .16, 1.2))
    for x, tone, n, p, s in ((-4.35, 'Vino', 'z_Super', 'z_p4', -1), (-3.72, 'Petrolio', 'z_Diesel', 'z_p3', 1), (-2.28, 'Vino', 'z_Super', 'z_p4', -1), (-1.65, 'Petrolio', 'z_Diesel', 'z_p3', 1)):
        pump(M, x, tone, n, p, s); M.solid((x, 1.1, 0), (.72, 2.2, .52))
    M.box((-3, 1.25, -.27), (.16, .1, .06), 'Iron'); M.lathe((-3, .85, -.36), [(.07, 0), (.085, .02), (.085, .42), (.05, .5), (.025, .54)], 'Rosso', 18); M.box((-3, 1.1, -.447), (.1, .16, .004), 'White'); M.tube([(-3, 1.4, -.36), (-2.9, 1.44, -.36), (-2.87, 1.1, -.36), (-2.9, .95, -.4)], .012, 'Black', 6); M.box((-2.95, 1.42, -.36), (.14, .025, .03), 'Black', .006)
    # casotto stondato
    x0, x1, z0, z1 = 1.7, 4.1, -1.5, 1.5; Q = lambda k=0.: rounded(x0 - k, z0 - k, x1 + k, z1 + k, .45 + k, 8)
    M.prism(Q(.14), 0, .14, 'Stone'); M.prism(Q(), .14, .52, 'Crema'); M.prism(Q(.004), .52, .62, 'Vino'); M.prism(Q(), .62, .7, 'Crema'); M.prism(Q(.004), .7, .8, 'Ocra'); M.prism(Q(), .8, 1.06, 'Crema'); M.prism(Q(.05), 1.06, 1.13, 'Noce'); M.prism(Q(-.03), 1.13, 2.62, 'Window'); M.prism(Q(.03), 2.62, 2.74, 'Petrolio'); M.prism(Q(.02), 2.74, 3.95, 'Crema'); ring = Q()
    L = [0.]
    for a, b in zip(ring, ring[1:] + ring[:1]):
        L.append(L[-1] + m.dist(a, b))
    for i in range(16):   # montanti lungo il vetro
        d = L[-1] * i / 16; k = max(j for j in range(len(ring)) if L[j] <= d); a, b = ring[k], ring[(k + 1) % len(ring)]; t = (d - L[k]) / (L[k + 1] - L[k]); x, z = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t; M.box((x, 1.88, z), (.07, 1.5, .07), 'Petrolio', .01)
    M.prism(Q(-.01), 2.12, 2.17, 'Petrolio')
    M.box((2.5, 1.32, z0 - .03), (.98, 2.4, .1), 'Petrolio', .02); M.box((2.5, 1.9, z0 - .085), (.7, .95, .02), 'Window', .01); M.box((2.5, .75, z0 - .085), (.7, .8, .02), 'Petrolio', .02); M.box((2.86, 1.25, z0 - .1), (.05, .22, .04), 'Steel', .012); M.box((2.5, .18, z0 - .25), (1.1, .1, .4), 'Stone', .02)
    slab(M, 2.2, 1.78, 2.8, 1.92, z0 - .115, z0 - .1, 'Rosso', .03, .003); label(M, 'z_aperto', (2.5, 1.85, z0 - .117), .58, .125); M.tube([(2.3, 1.92, z0 - .1), (2.5, 2.1, z0 - .1), (2.7, 1.92, z0 - .1)], .006, 'Black', 5)
    for i, (x, mt) in enumerate(((3.3, 'Rosso'), (3.6, 'Ocra'))):   # latte d'olio sul davanzale
        M.lathe((x, 1.13, z0 - .02), [(.09, 0), (.1, .02), (.1, .2), (.03, .3), (.02, .36)], mt, 16)
    M.solid((2.9, 1.9, 0), (2.5, 3.8, 3.1)); return M


# ---------------------------------------------------------------- farmacia
def remedy(M, name, x, y, z, back=False):
    """Un prodotto da farmacia col davanti verso -z; larghezza in REMEDY."""
    with M.at(x, y, z):
        if name == 'Sciroppo':
            M.lathe((0, 0, 0), [(.036, 0), (.041, .008), (.041, .1), (.03, .125), (.018, .135), (.018, .15)], 'VetroBruno', 14); M.lathe((0, .148, 0), [(.022, 0), (.022, .022), (.018, .026)], 'Crema', 12)
            back or label(M, 'h_Sciroppo', (0, .052, 0), .082, .08, .0424)
        else:
            w, h, d, mt = dict(Pillole=(.096, .14, .05, 'Crema'), Sole=(.1, .145, .05, 'Ocra'), Cerotti=(.105, .15, .045, 'Vino'), Garza=(.13, .137, .075, 'Petrolio'))[name]; M.box((0, h / 2, 0), (w, h, d), mt, .004 if not back else 0)
            back or label(M, 'h_' + name, (0, h / 2, -d / 2 - .0012), w * .97, h * .97)


REMEDY = dict(Pillole=(.106, 'h_p4'), Sole=(.11, 'h_p5'), Sciroppo=(.095, 'h_p5'), Cerotti=(.115, 'h_p3'), Garza=(.14, 'h_p4'))


@prop
def MedShelf():
    """Scaffale della farmacia: cornice crema stondata, croce accesa, medicine in fila coi cartellini, cassettiera."""
    from negozi import tag
    M = Mesh('MedShelf'); a, b = rounded(-1.05, 0, 1.05, 2.12, .16, 7), rounded(-.98, .5, .98, 2.04, .1, 7)
    M.prism([(x, y) for x, y in a], .06, .15, 'Petrolio', 'z'); n = len(a)
    for s in (-1, 1):
        M.box((s * 1.015, 1.0, -.01), (.07, 1.9, .3), 'Crema', .02)
    M.loft([[(x, y, z) for x, y in rounded(-1.05, 2.0 - q, 1.05, 2.14 + q * .4, .06, 5)] for z, q in ((-.16, 0), (-.13, .015), (.15, .015))], 'Crema'); M.box((0, .245, -.01), (2.1, .49, .31), 'Crema', .02)
    for i in range(4):   # cassetti con maniglia a coppa
        x = -.75 + i * .5
        for y in (.13, .345):
            slab(M, x - .23, y - .095, x + .23, y + .095, -.182, -.16, 'Petrolio', .02, .005); M.lathe((x, y + .005, -.185), [(.035, 0), (.03, .012), (.01, .018)], 'Ottone', 14)
    plans = (['Garza'] * 5 + [None] + ['Cerotti'] * 5 + [None] + ['Garza'] * 2, ['Sciroppo'] * 6 + [None] + ['Pillole'] * 4 + [None] + ['Sole'] * 4, ['Cerotti'] * 4 + [None] + ['Sole'] * 5 + [None] + ['Pillole'] * 5, ['Pillole'] * 6 + [None] + ['Sciroppo'] * 5 + [None] + ['Cerotti'] * 4)
    for k, row_ in enumerate(plans):
        y = .56 + k * .365; M.box((0, y - .012, -.02), (1.97, .024, .27), 'Noce'); M.box((0, y - .02, -.155), (1.98, .056, .02), 'Noce', .006); x, g = -.94, []
        for q in row_ + [None]:
            if q is None or g and g[-1][0] != q:
                if g:
                    tag(M, REMEDY[g[0][0]][1], (g[0][1] + g[-1][1]) / 2, y - .015, -.167, .09)
                g = []
            if q is None:
                x += .08; continue
            w = REMEDY[q][0]; c = x + w / 2; remedy(M, q, c, y, -.09); remedy(M, q, c, y, .0, True); g.append((q, c)); x += w + .012
    M.box((0, 1.985, -.1), (1.7, .014, .03), 'Bulb')
    with M.at(0, 2.36, -.02):   # croce
        for w, h, d, mt in ((.2, .62, .1, 'Crema'), (.62, .2, .1, 'Crema'), (.15, .56, .125, 'NeonGreen'), (.56, .15, .125, 'NeonGreen')):
            M.box((0, 0, 0), (w, h, d), mt, .015)
    M.box((0, 2.09, -.02), (.3, .06, .16), 'Ottone', .015); M.solid((0, 1.05, 0), (2.12, 2.1, .36)); return M
