"""Rete stradale, quote e suolo. Le strade sono linee libere: isolati, marciapiedi, corsie e strisce ne derivano.

Richiede `pip install shapely`. Unita' in metri, assi Unity (x est, z nord).
"""
import math as m
import bpy  # rende disponibile mathutils
import numpy as np
from mathutils import Vector, geometry
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import unary_union
from kit import Mesh, rounded

ROAD, WALK, HI, BH = 4.5, .14, 5.0, 4.0  # HI = Riva alta, BH = Borgo alto
SIDE = 3.4                       # larghezza del marciapiede
QUAY = 140.3                     # fra banchina bassa e strada alta
EAST = 286                       # dove comincia la collina
FALL = 90                        # ascissa della cascata
EDGE_S = -53                     # dove comincia il monte a sud
TERRACE, STEP = -5.0, 47.2       # muri fra parte alta e bassa: Riva, Borgo
N = dict(A=(-44, -30), B=(44, -30), C=(44, 22), D=(0, 22), E=(-44, 22), F=(0, 66), G=(54, 66),
         H=(148, 22), T=(148, 66), K=(215, 29), R=(211, 66), L=(262, 18))


def bend(pts, r):
    """Raccorda gli spigoli di una spezzata: r = raggio per ogni vertice interno."""
    out = [pts[0]]
    for i in range(1, len(pts) - 1):
        a, b, c = (np.array(p, float) for p in pts[i - 1:i + 2])
        u, v = (a - b) / np.linalg.norm(a - b), (c - b) / np.linalg.norm(c - b)
        ang = m.acos(float(np.clip(np.dot(u, v), -1, 1)))
        t = r / m.tan(ang / 2)
        p, q = b + u * t, b + v * t
        o = b + (u + v) / np.linalg.norm(u + v) * (r / m.sin(ang / 2))
        a0, a1 = m.atan2(*(p - o)[::-1]), m.atan2(*(q - o)[::-1])
        d = (a1 - a0 + m.pi) % m.tau - m.pi
        k = max(3, int(abs(d) * r / 2.4))
        out += [(o[0] + r * m.cos(a0 + d * i_ / k), o[1] + r * m.sin(a0 + d * i_ / k)) for i_ in range(k + 1)]
    return out + [pts[-1]]


# strade: estremi e tracciato
ROADS = {
    'EA': bend([N['E'], (-44, 3), (-31, -30), (0, -30)], 11), 'AC': bend([(0, -30), (44, -30), N['C']], 20),
    'ED': [N['E'], N['D']], 'DC': [N['D'], N['C']], 'DF': [N['D'], N['F']], 'EF': bend([N['E'], (-44, 66), N['F']], 27), 'FG': [N['F'], N['G']], 'CG': [N['C'], N['G']],
    'CH': [N['C'], N['H']], 'GT': [N['G'], N['T']],
    'HT': [N['H'], N['T']], 'HK': [N['H'], N['K']], 'KL': [N['K'], N['L']], 'KR': [N['K'], N['R']], 'TR': [N['T'], N['R']],
    'RL': bend([N['R'], (246, 66), (268, 44), N['L']], 16), 'HS': bend([N['H'], (148, -31), (192, -36)], 18), 'SL': bend([(192, -36), (246, -30), N['L']], 15)}
CROSSES = (('E', 'EA ED EF'), ('D', 'ED DC DF'), ('C', 'DC AC CG CH'), ('F', 'EF FG DF'), ('G', 'FG CG GT'),
           ('H', 'CH HT HK HS'), ('T', 'GT HT TR'), ('R', 'TR RL KR'), ('K', 'HK KL KR'), ('L', 'KL RL SL'))
LOOPS = ('EA AC CG FG EF', 'EA AC DC ED', 'ED DF EF', 'DC CG FG DF', 'CH HT GT CG', 'HS SL RL TR HT', 'HS SL KL HK', 'HK KR TR HT', 'KL RL KR')
MIDWAY = ((0, -30), (-26, -30), (-44, -10), (178, -34), (222, -33), (148, 44))  # altri attraversamenti


def ease(t):
    """Rampa quasi lineare con attacchi dolci. Stessa funzione in City.cs."""
    q = .2
    if t <= 0:
        return 0.
    if t >= 1:
        return 1.
    return t * t / (2 * q * (1 - q)) if t < q else 1 - (1 - t) ** 2 / (2 * q * (1 - q)) if t > 1 - q else (t - q / 2) / (1 - q)


def slope(z):
    return HI * ease((z + 24) / 42)


def rise(z):
    return BH * ease((z - 27) / 34)


def road(x, z):
    """Quota delle strade: a ovest sale il viale di Borgo, a est la rampa fra porto e citta' alta."""
    return rise(z) if x < 100 else slope(z)


deck = lambda x: HI * ease((x - 70) / 72)
pipe = lambda x: BH + (HI - BH) * ease((x - 78) / 46)
line = {k: LineString(v) for k, v in ROADS.items()}
borgo_roads = unary_union([line[k].buffer(ROAD, 12, cap_style='flat') for k in ('EA', 'AC', 'ED', 'DC', 'DF', 'EF', 'FG', 'CG')] + [Point(N[k]).buffer(ROAD * .99) for k in 'CEG'] + [box(44, 17.5, 72, 26.5), box(44, 61.5, 78, 70.5), Point(0, -30).buffer(4.5)])
riva_roads = unary_union([line[k].buffer(ROAD, 12, cap_style='flat') for k in ('HT', 'HK', 'KL', 'KR', 'TR', 'RL', 'HS', 'SL')] + [Point(N[k]).buffer(ROAD) for k in 'HTKRL'] + [box(QUAY, 17.5, 148, 26.5), box(127.4, 61.5, 148, 70.5), Point(192, -36).buffer(ROAD)])
soften = lambda g, r: g.buffer(-r, 8).buffer(r, 8)
parts = lambda g: [q for q in (g.geoms if hasattr(g, 'geoms') else [g]) if q.geom_type == 'Polygon' and q.area > .02]
ALLEY = box(-5, -26, 5, 18)
STAIRS = {'belvedere': (box(188, -13.4, 192, TERRACE), TERRACE, -13.4, HI), 'lungocanale': (box(137.2, 30, QUAY, 38.4), 30, 38.4, HI), 'parco': (box(-11.2, 40.4, -8.1, STEP), STEP, 40.4, BH)}  # area, z in alto, z in basso, dislivello
LANDING = box(137.2, 28.3, QUAY, 30)
# baia: coste irregolari e un molo di traverso
SHORE_W = [(59, -62), (61, -50), (67, -41), (77, -33), (81, -23), (79, -13), (73, -4), (69, 6), (70, 15), (72, 28), (75, 38), (74.4, 48.5)]
SHORE_E = [(127.6, 48.5), (128.5, 38), (131, 28), (130, 16), (132, 4), (131, -8), (126, -20), (125, -36), (117, -47), (112, -62)]
wave = lambda q: list(LineString(q).segmentize(3).coords)


def smooth(pts, k=5):
    P = [np.array(q, float) for q in pts]
    out = []
    for i in range(len(P) - 1):
        a, b, c, d = P[max(i - 1, 0)], P[i], P[i + 1], P[min(i + 2, len(P) - 1)]
        out += [tuple(.5 * (2 * b + (c - a) * u + (2 * a - 5 * b + 4 * c - d) * u * u + (3 * b - a - 3 * c + d) * u ** 3)) for u in np.linspace(0, 1, k, endpoint=False)]
    return out + [tuple(P[-1])]


MOLE = Polygon([(122.6, -45.4), (97.6, -30.4), (109.8, -10.2), (131, -23)])   # largo quanto basta a reggere tutto il magazzino
WATER = Polygon(smooth(SHORE_W) + smooth(SHORE_E)).buffer(0).difference(MOLE)
WATER = max(parts(WATER), key=lambda g: g.area)
# lotti: poligono, tipo (0 piano, 1 segue la strada, 2 scala), quota
PADS, LOTS = [], []              # LOTS: poligono piano, quota, z del muro, quota dall'altra parte
_b = box(-72, -58, 90, 110).difference(borgo_roads).difference(ALLEY).difference(WATER).difference(box(74.4, 47.5, 140, 120))
_c = [p for g in parts(_b) for p in parts(soften(g, 2.4)) if p.area > 20]
BORGO = [q for q in parts(unary_union(_c + [box(70, 70.5, 74.4, 74), box(69, 58.4, 74.4, 61.5), box(66, 12, 70, 17.5).difference(WATER), box(66, 26.5, 71, 32).difference(WATER)]))]


def split(block, at, hi, stairs=None):
    core = block.buffer(-SIDE, 8)
    up, low = core.intersection(box(-400, at, 400, 400)), core.intersection(box(-400, -400, 400, at))
    if stairs is not None:
        low = low.difference(stairs)
    PADS.append((block.difference(core), 1, 0.))
    for g, y, o in ((up, hi, 0.), (low, 0., hi)):
        for q in parts(g):
            PADS.append((q, 0, y)); LOTS.append((q, y, at, o))
    return up, low


for p in BORGO:
    if p.bounds[1] > 26 and p.bounds[3] < 63 and p.bounds[2] < 52 and p.bounds[0] < 20:
        a_, b_ = split(p, STEP, BH, STAIRS['parco'][0])
        if p.bounds[2] < 0:
            PARK = a_
    else:
        PADS.append((p, 1, 0.))
_r = unary_union([box(QUAY, -58, EAST, 110), box(127.4, 47.5, QUAY, 110)]).difference(riva_roads)
RIVA = [p for g in parts(_r) for p in parts(soften(g, 2.4))]
STRIP = [box(QUAY, -27, 143.6, 17.5).difference(riva_roads), box(QUAY, 26.5, 143.5, 49)]
# imbocchi di ponte e galleria: il marciapiede arriva dritto contro la spalla
MOUTH = [box(127.4, 70.5, 133, 74), box(127.4, 58, 133, 61.5)]
RIVA = [q for q in parts(unary_union(RIVA + STRIP + MOUTH))]
WHARF = max(parts(box(110, -58, QUAY, 47.5).difference(WATER).union(MOLE).difference(STAIRS['lungocanale'][0]).difference(LANDING)), key=lambda g: g.area)
for p in RIVA:
    if p.contains(Point(190, 0)):
        big = p
        UPPER, LOWER = split(p, TERRACE, HI, STAIRS['belvedere'][0])
    elif p.bounds[1] > 20:
        PADS.append((p, 0, HI))
    else:
        PADS.append((p, 1, 0.))
PADS += [(WHARF, 0, 0.), (LANDING, 0, HI)] + [(g[0], 2, 0.) for g in STAIRS.values()]
PADS = [(q, k, y) for p, k, y in PADS for q in parts(p)]
_box = [p.bounds for p, _, _ in PADS]
_flat = [(p, k, y, b) for (p, k, y), b in zip(PADS, _box) if k != 1]


def stair_y(x, z):
    for g, a, b, h in STAIRS.values():
        if g.distance(Point(x, z)) < .02:
            return h * min(1, max(0, (z - b) / (a - b)))
    return 0.


# collina a est: strada bianca a tornanti, spiazzi per le ville e il mulino in cima
LANE = smooth([(265.6, 10.5), (276, 6), (286, 2), (298, 8), (306, 20), (299, 31), (294, 41), (303, 50), (317, 47), (327, 36), (330, 22), (323, 12), (314, 25), (315, 33)], 8)
LANE_Y = [4.3, 3.9, 4.2, 6.2, 8.4, 10, 11.3, 12.8, 14.4, 15.6, 16.8, 18.2, 20, 20]
# la scorciatoia scende piano, arriva in piano al prato e passa fra le due case fino al marciapiede
FOOT = smooth([(299, 31), (295, 29.4), (291.4, 31), (289.4, 36), (288.8, 46), (283, 53.5), (278, 56.3), (273.5, 54.8), (270, 52.6)], 6)
VILLAS = ((293.5, 18.5, 7.6, 7.5), (310, 58.5, 14.2, 7.5), (336.5, 29.5, 16.4, 7), (316, 28, 20, 8.5))  # x, z, quota, raggio
_lane, _foot = LineString(LANE), LineString(FOOT)
_lane_s = [_lane.project(Point(p)) for p in LANE[::8]]


def lane_y(s):
    return float(np.interp(s, sorted(_lane_s), LANE_Y))


_lane_s[-1] = _lane.length
FOOT_Y = (lane_y(_lane.project(Point(299, 31))), HI)
_foot_flat = next((s for s in np.arange(0, _foot.length, .25) if _foot.interpolate(s).x < EAST + 3.6), _foot.length)


def foot_y(s):
    """Scende regolare fino ai piedi della collina, poi prosegue in piano."""
    return FOOT_Y[0] + (FOOT_Y[1] + WALK - .02 - FOOT_Y[0]) * min(1, s / _foot_flat)


def hill(x, z):
    """Superficie della collina oltre x = EAST."""
    e = ease((x - EAST) / 12)
    h = slope(z) + WALK + .03 + e * (15.5 * m.exp(-((x - 316) / 25) ** 2 - ((z - 32) / 30) ** 2) + 1.6 * m.sin(x * .13 + 1) * m.cos(z * .11)) * ease((346 - x) / 14)
    q = Point(x, z)
    along = _lane.distance(q)
    for g, yy, w in ((_lane, lane_y, 2.6), (_foot, foot_y, 2.0)):
        d = g.distance(q)
        if d < 13:
            k = 1 - ease((d - w) / (7 if w > 2 else 4.5))
            if g is _foot:
                k *= ease((along - 0.6) / 3.4)   # dove si stacca comanda ancora la strada
            h += (yy(g.project(q)) - h) * k
    for a, b, y, rad in VILLAS:
        d = m.dist((a, b), (x, z))
        h += (y - h) * (1 - ease((d - rad) / 4)) * ease((_lane.distance(q) - 1.5) / 3 + .02 if d > rad - 2 else 1)
    k = 1 - ease((x - EAST) / 3)
    return h + (slope(z) + WALK + .03 - h) * k


def base(x, z):
    """Quota della strada o del lotto, senza i 14 cm del marciapiede."""
    if x > EAST:
        return hill(x, z) - WALK
    if 70 <= x < QUAY and abs(z - 22) < 6.2:
        return deck(x)
    if 74 < x < 127.4 and abs(z - 66) < 6.2:
        return pipe(x)
    q = Point(x, z)
    for p, k, y, b in _flat:
        if b[0] - .01 <= x <= b[2] + .01 and b[1] - .01 <= z <= b[3] + .01 and p.distance(q) < .01:
            return y if k == 0 else stair_y(x, z)
    return road(x, z)


def ground_near(x, z):
    """Quota di fondo sotto le montagne."""
    k = ease((x - 78) / 46)
    return rise(z) * (1 - k) + slope(z) * k


def padded(x, z):
    q = Point(x, z)
    return any(b[0] <= x <= b[2] and b[1] <= z <= b[3] and p.contains(q) for (p, _, _), b in zip(PADS, _box))


# --------------------------------------------------------------- verde
GREEN = [p for p in (
    box(-25.5, -11, -14, 3.2), box(14, -11, 25.5, 3.2), box(54, 32, 70, 60), box(-35, 44, -24, 46.6), box(27.5, -21.5, 37, -12))]
# tutt'attorno, dal retro delle case fino al monte: prato continuo, non riquadri. Restano lastricati grotta, Palace e testa di ponte
RING = box(-66.4, -53, 81, 103.8).difference(unary_union([Polygon(max(parts(borgo_roads), key=lambda g: g.area).exterior).buffer(8.6), box(-13, -60, 13, -28), box(-21, 60, 21, 112), box(66, 8, 82, 36), box(66, 54, 82, 78)]))
GREEN += [g for g in parts(RING) if g.area > 30]
inner = unary_union(BORGO).buffer(-SIDE).difference(WATER.buffer(2.6))
GREEN = [q for g in GREEN for q in parts(soften(g.intersection(inner), 1))] + parts(soften(PARK.buffer(-.6), 1.5))
RIVA_GREEN = [q for p in RIVA if p is not big for q in parts(soften(p.difference(riva_roads.buffer(SIDE + (3.6 if p.bounds[3] > 100 else 0), 8)), 1.2))]
PLAZA = [box(181.6, 31, 207.4, 59.4).intersection(unary_union(RIVA).buffer(-SIDE)), box(175, 71.5, 213, 82), box(183, -5, 197, 21).intersection(UPPER)]
RIVA_GREEN = [q for g in RIVA_GREEN for q in parts(g.difference(unary_union(PLAZA)))]
GARDEN = [q for g in (UPPER.difference(PLAZA[2].buffer(.6)).intersection(box(140, TERRACE + .6, 260, 4.6)),) for q in parts(soften(g, 1))]
GREEN += RIVA_GREEN + GARDEN
# vialetti e piazzole posati sopra il prato: li' non cresce niente
PAVED = unary_union([box(-23.2, 47.8, -20.8, 58), box(-31, 51.8, -8.2, 54.2), Point(-22, 53).buffer(5, 12), box(-12.8, 47.4, -9.2, 54), box(-18, 71, 18, 80)] + PLAZA + [g[0].buffer(.6) for g in STAIRS.values()])
green = unary_union(GREEN + [box(EAST, -60, 358, 120)])


SPUR = (74.3, 127.6)            # lati dello sperone della galleria


GROT = 101                      # mezzeria della grotta sull'acqua


def spur(x, z):
    """Cresta dello sperone: la stessa funzione disegna la roccia sopra la galleria e il monte in cui si innesta."""
    from mathutils import noise
    n = lambda p, q, r: noise.noise(Vector((p, q, r)))
    # un dosso, non un blocco: dai due imbocchi sale con un pendio largo fino a una cresta mossa
    bay = 1 - ease((z - 47) / 10)   # verso la baia gli angoli si arrotondano e scendono alla quota della passeggiata
    shore = (z - 47.5) * 1.15 + 1.5 * n(x * .11, 4, 8) + 15 * ease(1 - (abs(x - GROT) - 5) / 19)   # anche verso la baia e i vicoli sale a pendio; sopra la grotta la roccia resta alta
    e = max(0, min(min(x - SPUR[0], SPUR[1] - x) - 5 * bay, shore)); far = 23 + 4 * n(z * .06, 1, 3); t = min(1, max(0, e + 1.4 * n(z * .12, x * .05, 5)) / far)
    crest = pipe(x) + 13.2 + 4.5 * n(x * .05, z * .06, 4) + 1.8 * n(x * .13, z * .14, 9) + max(0, z - 76) * .3
    side = abs(z - 66); fall = 5.6 * ease((side - 8.5) / 9) + 3.2 * bay if z > 66 else 8.8 * (lambda q: .8 * q + .2 * ease(q))(min(1, max(0, (side - 7.6) / 10.6)))   # verso il vicolo scende a pendio costante, non con un gradino
    low = pipe(x) + 8.7 - fall + 1.1 * n(z * .21, x * .05, 8) + 4.5 * ease((z - 90) / 16)
    if z < 60 and x < 82:   # lungo il vialetto la sponda parte bassa e sale verso l'interno
        low -= max(0, low - pipe(x) + .8) * .6 * (1 - ease((x - SPUR[0]) / 5)) * (1 - ease((z - 54) / 5))
    return low + (crest - low) * (.55 * t + .45 * t * t * (3 - 2 * t)) + .5 * n(x * .3, z * .3, 2) * min(1, e / 4)


def meadow_t(t, x, z):
    from mathutils import noise
    return t + .3 * noise.noise(Vector((x * .16, z * .16, 6))) + .16 * noise.noise(Vector((x * .55, z * .55, 2)))


def meadow_mat(t, x, z):
    """Erba a sfumare: t = 0 prato di citta', 1 erba di montagna. Il confine fra una tinta e l'altra e' mosso."""
    t = meadow_t(t, x, z)
    return 'Grass' if t < .1 else 'Alpine' if t >= .9 else f'Prato{min(3, int((t - .1) * 5))}'


# --------------------------------------------------------------- mesh
def tess(poly):
    """Triangoli di un poligono con eventuali fori."""
    loops = [[Vector((x, z, 0)) for x, z in list(r.coords)[:-1]] for r in (poly.exterior, *poly.interiors)]
    flat_ = [p for l in loops for p in l]
    return [(p.x, p.y) for p in flat_], [tuple(t) for t in geometry.tessellate_polygon(loops)]


def lay(M, poly, h, mat, bands=False, skin=False):
    """Stende un poligono alla quota h(x, z); bands = lo spezza lungo z perche' segua la rampa."""
    cuts = [poly]
    if bands:
        a, b = poly.bounds[1], poly.bounds[3]
        zs = [-1e3] + [z for z in np.arange(-24, 62, 2) if a < z < b] + [1e3]
        cuts = [poly.intersection(box(-1e3, c, 1e3, d)) for c, d in zip(zs, zs[1:])]
    for g in cuts:
        for q in parts(g):
            v, f = tess(q)
            if not f:
                continue
            pts = [(x, h(x, z), z) for x, z in v]
            up = []
            for t in f:
                a, b, c = (v[i] for i in t)
                k = (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
                if abs(k) > 1e-7:
                    up.append(t if k > 0 else t[::-1])
            M.skin = skin
            M.add(pts, up, mat, False, orient=False)
            M.skin = False


def skirt(M, ring, lo, hi, mat, step=2., both=True, skin=False):
    """Parete verticale lungo un contorno, da lo(x,z) a hi(x,z)."""
    pts = []
    for a, b in zip(ring, ring[1:]):
        L = m.hypot(b[0] - a[0], b[1] - a[1])
        k = max(1, int(L / step))
        pts += [(a[0] + (b[0] - a[0]) * i / k, a[1] + (b[1] - a[1]) * i / k) for i in range(k)]
    pts.append(ring[-1])
    g = [[(x, lo(x, z), z) for x, z in pts], [(x, hi(x, z), z) for x, z in pts]]
    M.skin = skin
    M.sheet(g, mat, False)
    if both:
        M.sheet(g, mat, False, flip=True)
    M.skin = False
    return pts


def parapet(M, pts, mat='Stone', h=.95, w=.34, skip=(), lo=None, solid=True):
    """Muro continuo da terra alla copertina: niente blocchi appoggiati. pts = (x, z, quota); skip = varchi tagliati di netto."""
    line_ = [p for k, p in enumerate(pts) if k == 0 or m.dist(p[:2], pts[k - 1][:2]) > .02]
    if len(line_) < 2:
        return
    g = LineString([(float(a), float(b), float(c)) for a, b, c in line_])
    if skip:
        g = g.difference(unary_union(list(skip)))
    for q in (g.geoms if hasattr(g, 'geoms') else [g]):
        P = [c for c in q.coords]
        if q.is_empty or q.length < .35:
            continue
        N_ = []
        for k in range(len(P)):
            d = [np.array((b[0] - a[0], b[1] - a[1])) / m.dist(a[:2], b[:2]) for a, b in zip(P[max(0, k - 1):k + 1], P[max(1, k):k + 2]) if m.dist(a[:2], b[:2]) > 1e-6]
            n = [np.array((-e[1], e[0])) for e in d]
            s = sum(n); s = s / (np.linalg.norm(s) or 1)
            N_.append(s / max(.62, float(np.dot(s, n[0]))))
            if len(d) == 2 and float(np.dot(*d)) < .8:
                pier(M, P[k][0], P[k][1], lo, P[k][2], h)
        under = [min(P[k][2] - .3, (lo(P[k][0], P[k][1]) if lo else P[k][2] - .3)) - .12 for k in range(len(P))]
        for a, b, na, nb, ua, ub in zip(P, P[1:], N_, N_[1:], under, under[1:]):
            for ww, bot, top, mt in ((w, 0, h, mat), (w + .12, h, h + .1, 'StoneDark')):
                v = [(p[0] + s * n[0] * ww / 2, (u if bot == 0 else p[2] + bot) if k == 0 else p[2] + top, p[1] + s * n[1] * ww / 2) for p, n, u in ((a, na, ua), (b, nb, ub)) for s in (-1, 1) for k in (0, 1)]
                M.add(v, [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)], mt)
            if solid:
                L = m.dist(a[:2], b[:2])
                with M.at((a[0] + b[0]) / 2, 0, (a[1] + b[1]) / 2, m.degrees(m.atan2(b[0] - a[0], b[1] - a[1]))):
                    M.solid((0, (a[2] + b[2]) / 2 + .6, 0), (w, 2.0, L + .1))
        for k in (0, -1):
            pier(M, P[k][0], P[k][1], lo, P[k][2], h)


def pier(M, x, z, lo, y, h):
    """Pilastrino d'angolo o di testa: si disegnano tutti insieme alla fine, uno solo per punto."""
    if h > .5:
        M.__dict__.setdefault('piers', []).append((float(x), float(z), min(y - .3, lo(x, z) if lo else y - .3) - .12, y + h))


def piers(M):
    done = []
    for x, z, a, b in M.__dict__.get('piers', []):
        q = next((k for k in done if m.dist(k[:2], (x, z)) < .5), None)
        if q:
            q[2], q[3] = min(q[2], a), max(q[3], b)
        else:
            done.append([x, z, a, b])
    for x, z, a, b in done:
        M.box((x, (a + b + .06) / 2, z), (.5, b + .06 - a, .5), 'Stone', .02); M.box((x, b + .12, z), (.64, .12, .64), 'StoneDark', .03)
        M.solid((x, (a + b) / 2, z), (.5, b - a + .4, .5))


def flight(M, g, za, zb, H, mat='StoneDark'):
    """Scalinata lungo z, da za (alta) a zb (bassa)."""
    x0, _, x1, _ = g.bounds
    n = round(H / .172)
    d = (zb - za) / n
    for i in range(n):
        y = H * (1 - (i + 1) / n) + WALK
        z = za + d * (i + .5)
        # alzata in pietra, pedata piu' chiara che sporge un dito; stretta rispetto ai fianchi, cosi' non sfarfalla
        M.box(((x0 + x1) / 2, y / 2 - .32, z), (x1 - x0 - .12, y + .58, abs(d) + .02), 'Stone')
        M.box(((x0 + x1) / 2, y - .025, z - .02 * (1 if zb > za else -1) * -1), (x1 - x0 - .1, .05, abs(d) + .05), 'StoneDark', .012)
    s = 1 if zb < za else -1
    q = [(x0, H + WALK, za), (x1, H + WALK, za), (x1, WALK, zb), (x0, WALK, zb)]
    M.ghosts.append((q, (0, 1, 2, 3) if s < 0 else (3, 2, 1, 0)))   # rampa di sola collisione sotto i gradini
    for x in (x0, x1):
        # spalla piena che accompagna la rampa, con copertina e pilastrini in cima e in fondo
        parapet(M, [(x, za + (zb - za) * k / 6, H + WALK + (0 - H) * k / 6) for k in range(7)], h=.12, w=.3, lo=lambda a, b: -.1, solid=False)
        if abs(x - QUAY) > .1:   # contro il muraglione basta la copertina
            pier(M, x, za, lambda a, b: -.1, H + WALK, .95); pier(M, x, zb, lambda a, b: -.1, WALK, .95)
        a, b = (x, H + WALK + .1, za), (x, WALK + .1, zb)
        for t in np.linspace(0, 1, 7):
            p = [a[i] + (b[i] - a[i]) * t for i in range(3)]
            M.cyl(p, (p[0], p[1] + .85, p[2]), .03, 'Iron', n=8)
        for h in (.45, .85):
            M.cyl((a[0], a[1] + h, a[2]), (b[0], b[1] + h, b[2]), .035, 'Iron', n=8)
        M.solid((x, H / 2 + .6, (za + zb) / 2), (.14, H + 1.2, abs(za - zb)))


def dash(M, x, z, dx, dz, along, wide, mat='Line', y=None):
    """Segno sull'asfalto, appoggiato alla pendenza."""
    n = (-dz, dx)
    p = [(x + dx * a + n[0] * b, z + dz * a + n[1] * b) for a, b in ((-along / 2, -wide / 2), (along / 2, -wide / 2), (along / 2, wide / 2), (-along / 2, wide / 2))]
    h = y or base
    M.add([(a, h(a, b) + .02, b) for a, b in p], [(0, 1, 2, 3)], mat, False, orient=False)


def arms(name, streets):
    """Bracci di un incrocio: versore uscente e strada."""
    c = np.array(N[name], float)
    out = []
    for k in streets.split():
        q = ROADS[k]
        a, b = (q[0], q[1]) if m.dist(q[0], N[name]) < .1 else (q[-1], q[-2])
        u = np.array(b, float) - np.array(a, float)
        out.append((k, u / np.linalg.norm(u)))
    return c, out


def signals():
    out = []
    for k, (n, s) in enumerate(CROSSES):
        c, bs = arms(n, s)
        for phase, (_, u) in enumerate(bs):
            hx, hz = float(-u[0]), float(-u[1])
            lx, lz = c + u * 8.6
            out.append(dict(cross=k, phase=phase, cx=c[0], cz=c[1], hx=hx, hz=hz, lx=float(lx), lz=float(lz), x=float(lx + hz * 5.1), z=float(lz - hx * 5.1), r=m.degrees(m.atan2(hx, hz))))
    return out


def crossings():
    """Coppie di punti ai due lati della strada, a ogni attraversamento."""
    out = []
    for n, s in CROSSES:
        c, bs = arms(n, s)
        for k, u in bs:
            o = c + u * 6.6
            v = np.array((-u[1], u[0]))
            out.append((o, u, tuple(o + v * 6.1), tuple(o - v * 6.1)))
    for x, z in MIDWAY:
        L = min(line.values(), key=lambda q: q.distance(Point(x, z)))
        s = L.project(Point(x, z)); a, b = L.interpolate(s - .5), L.interpolate(s + .5)
        x, z = (a.x + b.x) / 2, (a.y + b.y) / 2
        u = np.array((b.x - a.x, b.y - a.y)); u /= np.linalg.norm(u)
        v = np.array((-u[1], u[0]))
        o = np.array((x, z), float)
        out.append((o, u, tuple(o + v * 6.1), tuple(o - v * 6.1)))
    return out


def paint(M, here, skip):
    """Mezzeria, strisce pedonali e linee d'arresto."""
    stops = [np.array(p) for p, *_ in crossings()]
    for k in here:
        L = line[k]
        for i in range(int(L.length / 2.2)):
            s = 1.1 + i * 2.2
            if s + 1.1 > L.length:
                break
            p, q = L.interpolate(s - .3), L.interpolate(s + .3)
            c = np.array(((p.x + q.x) / 2, (p.y + q.y) / 2))
            if skip(c[0], c[1]) or min(np.linalg.norm(c - o) for o in stops) < 3 or min(m.dist(c, N[n]) for n, _ in CROSSES) < 9.6:
                continue
            u = np.array((q.x - p.x, q.y - p.y)); u /= np.linalg.norm(u)
            dash(M, *c, *u, 1.3, .13)
    for o, u, _, _ in crossings():
        if skip(*o):
            continue
        v = np.array((-u[1], u[0]))
        for i in range(9):
            dash(M, *(o + v * (-3.8 + i * .95)), *u, 2.4, .5)
    for s in signals():
        if skip(s['lx'], s['lz']):
            continue
        r = (s['hz'], -s['hx'])
        dash(M, s['lx'] + r[0] * 2.2, s['lz'] + r[1] * 2.2, *r, 3.9, .36)


def pads(M, some):
    """Marciapiedi e lotti: cordolo, lastricato, prati."""
    for p, k, y in some:
        if k == 2:
            continue
        h = (lambda x, z: road(x, z) + WALK) if k else (lambda x, z, y=y: y + WALK)
        lay(M, p, h, 'Paving', k == 1, True)
        for r in (p.exterior, *p.interiors):
            c = list(r.coords)
            skirt(M, c, lambda x, z: h(x, z) - WALK - .12, h, 'Curb', skin=True)
            # cordolo a filo, un dito piu' chiaro del lastricato
            e = LineString(c).buffer(.17, 4, cap_style='flat').intersection(p)
            for q in parts(e):
                lay(M, q, lambda x, z: h(x, z) + .006, 'Curb', k == 1)


def hall(x, z, w, d, yaw):
    """Pianta interna di un locale: il davanti e' in (x, z), il fondo verso +z."""
    a = m.radians(yaw); k = .12
    return Polygon([(x + u * m.cos(a) + v * m.sin(a), z - u * m.sin(a) + v * m.cos(a)) for u, v in ((-w / 2 + k, k), (w / 2 - k, k), (w / 2 - k, d - k), (-w / 2 + k, d - k))])


# club e pizzeria stanno in mezzo al prato: il pavimento deve restare scoperto
HALLS = unary_union([hall(169.547, 32.295, 20, 22, -5.964), hall(241.784, 30.948, 15, 18, 13.173)])


def lawn(M, some):
    for q in [g for s in some for g in parts(s.difference(HALLS))]:
        c = q.representative_point()
        lot = next((y for p, k, y in PADS if k == 0 and p.contains(c)), None)
        h = (lambda x, z: road(x, z) + WALK + .024) if lot is None else (lambda x, z: lot + WALK + .024)
        lay(M, q, h, 'Grass', lot is None)
        for ring in (q.exterior, *q.interiors):
            skirt(M, list(ring.coords), lambda x, z: h(x, z) - .1, h, 'Soil')


def thin(run, gap=1.6):
    """Toglie i punti fitti sui tratti dritti: un muretto e un ostacolo ogni metro e mezzo."""
    out = run[:1]
    for a, b in zip(run[1:], run[2:] + [None]):
        far_ = m.dist(out[-1][:2], a[:2])
        turn = b is not None and far_ > .01 and abs((a[0] - out[-1][0]) * (b[1] - a[1]) - (a[1] - out[-1][1]) * (b[0] - a[0])) > .02 * far_
        if b is None or turn or far_ >= gap:
            out.append(a)
    return out


def walls(M, lots, gate):
    """Muri fra quote diverse, con parapetto dove si puo' cadere."""
    for lot, y, at, oth in lots:
        c = list(lot.exterior.coords)
        ramp = unary_union([q[0] for q in STAIRS.values()]).buffer(.08)
        far = lambda x, z: oth if abs(z - at) < .05 else y if ramp.contains(Point(x, z)) else road(x, z)
        skirt(M, c, lambda x, z: min(y, far(x, z)) - .1, lambda x, z: max(y, far(x, z)) + WALK, 'Stone', .3 if ramp.intersects(lot) else 2., skin=True)
        low = lambda x, z: min(y, road(x, z), oth if abs(z - at) < .3 else 9)
        ring = [q[:2] for q in LineString(c).segmentize(.3).coords][:-1]
        need = [abs(far(x, z) - y) > .45 and not (oth > y and abs(z - at) < .05) for x, z in ring]
        k0 = need.index(False) if False in need else 0
        run = []
        for k in list(range(k0, len(ring))) + list(range(k0 + 1)):
            x, z = ring[k]
            if need[k]:
                run.append((x, z, max(far(x, z), y) + WALK))
            elif run:
                parapet(M, thin(run), skip=gate, lo=low); run = []
        if run:
            parapet(M, thin(run), skip=gate, lo=low)
        if y > oth:
            x0, _, x1, _ = lot.bounds
            for x in np.arange(x0 + 3, x1 - 2, 6.5):
                if not any(g.buffer(1).contains(Point(x, at)) for g in gate):
                    M.box((x, y / 2, at - .2), (.8, y, .5), 'Stone', .06)


def bank(M, pts, lo=-1.8):
    """Argine: muro in pietra, copertina e ringhiera; aperto su ponte e pontili."""
    skirt(M, pts, lambda x, z: lo, lambda x, z: -.25 if x < 90 and 15 < z < 29 else -1.55 if abs(x - FALL) < 9 and z < -45 else shore_y(x, z) + WALK, 'Stone')
    L = LineString(pts)
    for i in range(int(L.length / 2)):
        a, b = L.interpolate(i * 2), L.interpolate(min(L.length, i * 2 + 2))
        ya, yb = shore_y(a.x, a.y) + WALK, shore_y(b.x, b.y) + WALK
        yaw = m.degrees(m.atan2(b.x - a.x, b.y - a.y))
        c = ((a.x + b.x) / 2, (a.y + b.y) / 2)
        if c[1] < -57 or c[1] > 47.4 or c[0] < 90 and 15.4 < c[1] < 28.6 or abs(c[0] - FALL) < 10 and c[1] < -45:
            continue
        d = np.array((b.x - a.x, b.y - a.y)); d /= np.linalg.norm(d) or 1
        n = (-d[1] * .3, d[0] * .3)
        M.add([(p[0] + s * n[0], y + t_, p[1] + s * n[1]) for p, y in (((a.x, a.y), ya), ((b.x, b.y), yb)) for s in (-1, 1) for t_ in (-.25, .07)], [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)], 'StoneDark')
        if gap(*c):
            continue
        M.cyl((a.x, ya, a.y), (a.x, ya + 1.0, a.y), .04, 'Iron', n=8); M.ball((a.x, ya + 1.03, a.y), .065, 'Iron', 8, 6)
        for h in (.5, .94):
            M.cyl((a.x, ya + h, a.y), (b.x, yb + h, b.y), .028, 'Iron', n=7)
        with M.at(c[0], 0, c[1], yaw):
            M.solid((0, (ya + yb) / 2 + 1, 0), (.24, 3, 2.1))


def shore_y(x, z):
    return 0. if x > 90 else rise(z)


PIERS = ((74.2, -5, 1), (131.7, 7, -1))  # x, z, verso
gap = lambda x, z: any(abs(z - p[1]) < 1.9 and abs(x - p[0]) < 6 for p in PIERS) or x < 90 and 15.8 < z < 28.2


def alley_floor(M):
    """Ciottoli del vicolo da cordolo a cordolo, svasati sugli angoli tondi dei marciapiedi; in testa una soglia di lastre che li chiude contro l'asfalto."""
    R, W, edge = 2.4, 5.0, 17.5
    half = lambda d: W if d >= R else W + R - m.sqrt(max(0, R * R - (R - d) ** 2))   # d = distanza dal filo della strada
    for s, z0 in ((1, edge), (-1, -25.5)):
        zs = [0, .1, .25, .45, .7, 1, 1.4, 1.9, 2.4]; rows = [(z0 - s * d, half(d)) for d in zs] + [(0 if s > 0 else -4, W)]
        for (a, wa), (b, wb) in zip(rows, rows[1:]):
            q = [(-wa, .012, a), (wa, .012, a), (wb, .012, b), (-wb, .012, b)]
            M.add(q, [(0, 1, 2, 3) if s < 0 else (3, 2, 1, 0)], 'Cobble', False, orient=False)
        for row, (d, t) in enumerate(((.2, .36), (.53, .26))):   # due corsi sfalsati
            w = half(max(0, d - .1)) - .06; n = int(2 * w / (.74 if row == 0 else .5)); L = 2 * w / n
            for i in range(n):
                M.box((-w + (i + .5) * L, .006, z0 - s * d), (L - .025, .05, t - .02), ('Stone', 'Curb', 'Stone', 'StoneDark')[(i * 7 + row * 3) % 4] if row else 'Curb')
    M.add([(-W, .012, -4), (W, .012, -4), (W, .012, 0), (-W, .012, 0)], [(0, 1, 2, 3)], 'Cobble', False, orient=False)


def ground():
    M = Mesh('Ground')
    hole = box(-6, -13, 6, 13)
    lay(M, box(-72, -58, 72, 27).difference(hole).difference(WATER), lambda x, z: 0, 'Asphalt')
    # asfalto ovunque non ci sia un lotto: nessuna fessura agli angoli tondi
    lots = unary_union([q[0] for q in PADS])
    lay(M, unary_union([box(-72, 27, 74.4, 110), box(74, 61.5, 78, 70.5), box(74.3, 70.5, 76.4, 110), box(74.3, 48.6, 76.4, 61.5)]).difference(lots).difference(WATER).difference(box(76.5, 47.5, 90, 61.4)), lambda x, z: rise(z), 'Asphalt', True, True)
    pads(M, [q for q in PADS if q[0].bounds[0] < 60])
    M.solid((-22, -.5, -10), (188, 1, 74))
    lawn(M, [q for q in GREEN if q.bounds[0] < 80])
    g = WALK + .024
    for q, y in ((box(-23.2, 47.8, -20.8, 58), .012), (box(-31, 51.8, -8.2, 54.2), .016), (Point(-22, 53).buffer(5, 12), .02), (box(-12.8, 47.4, -9.2, 54), .012)):
        for s in parts(q.intersection(PARK)):
            lay(M, s, lambda x, z: BH + g + y, 'Cobble')
    lay(M, box(-18, 71, 18, 80), lambda x, z: BH + g + .004, 'Cobble')
    alley_floor(M)
    lay(M, box(-2.6, -39.6, 2.6, -34.6), lambda x, z: g + .02, 'Soil')
    gate = [box(-11.2, STEP - 1, -8.1, STEP + 1), STAIRS['parco'][0].buffer(-.02)]
    walls(M, [q for q in LOTS if q[0].bounds[0] < 60], gate)
    flight(M, *STAIRS['parco']); piers(M)
    paint(M, ('EA', 'AC', 'ED', 'DC', 'DF', 'EF', 'FG', 'CG', 'CH', 'GT'), lambda x, z: x > 70)
    return M


def country():
    """Oltre Borgo Grotta: baia, porto, citta' alta, collina."""
    M = Mesh('Country')
    lay(M, WATER, lambda x, z: -1.5, 'Lake')
    bank(M, smooth(SHORE_W)); bank(M, [p for p in WATER.exterior.coords if p[0] > 95 and p[1] < 48.4 and p[1] > -61] if False else edge_east())
    pads(M, [q for q in PADS if q[0].bounds[0] > 73])
    land = unary_union([box(QUAY, -58, EAST, 110), box(127.4, 47.5, QUAY, 110), box(125.6, 47.5, 127.5, 61.5), box(125.6, 70.5, 127.5, 110)]).difference(unary_union([q[0] for q in PADS]))
    lay(M, land, lambda x, z: slope(z) if x > 140 else HI, 'Asphalt', True, True)
    lawn(M, [q for q in GREEN if q.bounds[0] > 80])
    for q in PLAZA:
        for p in parts(q):
            lay(M, p, lambda x, z: HI + WALK + .018, 'Cobble')
    gate = [STAIRS['belvedere'][0].buffer(-.02), box(188, TERRACE - 1, 192, TERRACE + 1), box(139, 28.3, 144, 30)]
    walls(M, [q for q in LOTS if q[0].bounds[0] > 60], gate)
    # ai lati del ponte il muro arriva al marciapiede, sotto la carreggiata si ferma prima dell'asfalto
    for za, zb, top in ((-24, 15.9, lambda x, z: slope(z) + WALK), (15.9, 28.2, lambda x, z: HI - .08), (28.2, 47.5, lambda x, z: slope(z) + WALK)):
        skirt(M, [(QUAY, z) for z in np.linspace(za, zb, 2 + int((zb - za) / 1.5))], lambda x, z: -.1, top, 'Stone', skin=True)
    foot = lambda x, z: -.1
    parapet(M, [(138.2, 15.7, HI + WALK), (QUAY, 15.7, HI + WALK)], lo=lambda x, z: HI - .4)
    for a, b, h in ((-20, -17, .06), (-17, 15.7, .95), (28.3, 47.5, .95)):
        parapet(M, [(QUAY, z, slope(z) + WALK) for z in np.arange(a, b, 1.5)] + [(QUAY, b, slope(b) + WALK)], skip=gate, h=h, lo=foot, solid=h > .5)
    skirt(M, [(127.4, 47.5), (QUAY, 47.5)], lambda x, z: -1.8, lambda x, z: HI + WALK, 'Stone', skin=True); parapet(M, [(127.6, 47.5, HI + WALK), (QUAY, 47.5, HI + WALK)], lo=foot)
    x0, z0, x1, z1 = LANDING.bounds
    skirt(M, [(x1, z0), (x0, z0), (x0, z1)], lambda x, z: -.1, lambda x, z: HI + WALK, 'Stone', skin=True); parapet(M, [(x1, z0, HI + WALK), (x0, z0, HI + WALK), (x0, z1, HI + WALK)], lo=foot)
    for n in ('belvedere', 'lungocanale'):
        q, a, b, h = STAIRS[n]
        flight(M, q, a, b, h)
    for z in np.arange(-6, 46, 6.5):
        h = slope(z)
        if h > 1.4 and z > 40:
            M.box((QUAY - .2, h / 2, z), (.5, h, .9), 'StoneDark', .06)
    piers(M)
    paint(M, ('HT', 'HK', 'KL', 'KR', 'TR', 'RL', 'HS', 'SL', 'GT', 'CH'), lambda x, z: x < 128 or x < QUAY and z < 47)
    # collina
    xs, zs = np.arange(EAST, 352.1, 1.5), np.arange(-60, 112.1, 1.5)
    H = {(i, j): hill(x, z) for i, x in enumerate(xs) for j, z in enumerate(zs)}
    M.skin = True
    v = [(x, H[i, j], z) for j, z in enumerate(zs) for i, x in enumerate(xs)]
    n = len(xs)
    first = len(M.mat); M.add(v, [(j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i) for j in range(len(zs) - 1) for i in range(n - 1)], 'Alpine', True, orient=False)
    for j in range(len(zs) - 1):
        for i in range(n - 1):
            M.mat[first + j * (n - 1) + i] = M.slot(meadow_mat((xs[i] - EAST) / 30, xs[i], zs[j]))

    def turf(x, z):
        """Quota della collina disegnata, non di quella teorica: il sentiero ci si appoggia senza affondare."""
        i, j = min(n - 2, max(0, int((x - EAST) / 1.5))), min(len(zs) - 2, max(0, int((z + 60) / 1.5))); u, w = (x - xs[i]) / 1.5, (z - zs[j]) / 1.5
        a, b, c, d = H[i, j], H[i + 1, j], H[i + 1, j + 1], H[i, j + 1]
        return max(a + (b - a) * u + (c - b) * w if u > w else a + (c - d) * u + (d - a) * w, a + (b - a) * u + (d - a) * w if u + w < 1 else c + (d - c) * (1 - u) + (b - c) * (1 - w))
    for path, w, mt in ((LANE, 2.1, 'Path'), (FOOT, .8, 'Path')):
        L = LineString(path)
        g = []
        # passo fitto, bordi che entrano nel prato: ne' buchi ne' gradini, anche dove la strada attraversa il marciapiede
        flat_ = lambda x, z: base(x, z) + (WALK if padded(x, z) else 0) + (.024 if padded(x, z) else 0)
        for k in range(int(L.length / .6) + 1):
            p, q = L.interpolate(max(0, k * .6 - .9)), L.interpolate(min(L.length, k * .6 + .9))
            u = np.array((q.x - p.x, q.y - p.y)); u /= np.linalg.norm(u) or 1
            c = L.interpolate(k * .6); wob = 1 + .07 * m.sin(k * .37) + .05 * m.sin(k * .9 + 2); row = []
            for s in (1.12, .98, .8, .6, .4, .2, 0, -.2, -.4, -.6, -.8, -.98, -1.12):
                x, z = c.x - u[1] * w * s * wob, c.y + u[0] * w * s * wob
                row.append((x, (turf(x, z) if x > EAST else max(flat_(x, z), slope(z) + WALK + .024 if x > EAST - 2.5 else -9)) + ((.115 if x > EAST + 2 else .06) if abs(s) < .8 else .07 if abs(s) < 1 else -.06), z))
            g.append(row)
        M.sheet(g, mt, True)
    M.skin = False
    # scaletta di tronchi dove il sentiero scende, col corrimano di corda sul lato a valle
    L = LineString(FOOT); posts = []
    for k in range(int((_foot_flat - 2.6) / .62)):
        s = 2.6 + k * .62; c, q = L.interpolate(s), L.interpolate(s + .3); u = np.array((q.x - c.x, q.y - c.y)); u /= np.linalg.norm(u); a, b = (c.x - u[1] * .95, c.y + u[0] * .95), (c.x + u[1] * .95, c.y - u[0] * .95)
        ya, yb = turf(*a) + .05, turf(*b) + .05; M.cyl((a[0], ya, a[1]), (b[0], yb, b[1]), .085, 'Bark', n=9)
        for e, y in ((a, ya), (b, yb)):
            M.cyl((e[0] + u[0] * .1, y - .2, e[1] + u[1] * .1), (e[0] + u[0] * .1, y + .1, e[1] + u[1] * .1), .035, 'Noce', n=6)
        if k % 3 == 0:
            p = (c.x - u[1] * 1.2, c.y + u[0] * 1.2); posts.append((p[0], turf(*p), p[1]))
    for x, y, z in posts:
        M.cyl((x, y - .2, z), (x, y + .95, z), .05, 'Noce', .042, 8); M.ball((x, y + .96, z), .055, 'Noce', 9, 6)
    for a, b in zip(posts, posts[1:]):
        M.tube([(a[0] + (b[0] - a[0]) * i / 5, a[1] + .84 + (b[1] - a[1]) * i / 5 - .12 * (1 - (2 * i / 5 - 1) ** 2), a[2] + (b[2] - a[2]) * i / 5) for i in range(6)], .018, 'Crema', 6)
    return M


def edge_east():
    """Riva orientale con il molo, da nord a sud."""
    c = list(WATER.exterior.coords)
    i = min(range(len(c)), key=lambda k: m.dist(c[k], SHORE_E[0]))
    c = c[i:-1] + c[:i]
    if c[1][0] < 100:
        c = [c[0]] + c[:0:-1]
    return [p for p in c if p[0] > 95 and p[1] < 48.6]


def lanes():
    """Anelli di marcia, corsia destra, campionati ogni 1,5 m."""
    out = []
    for names in LOOPS:
        seq, end = [], None
        ks = names.split()
        first, second = ROADS[ks[0]], ROADS[ks[1]]
        near = lambda p, q: m.dist(p, q) < .5
        cur = list(first) if near(first[-1], second[0]) or near(first[-1], second[-1]) else list(first)[::-1]
        seq += cur
        for k in ks[1:]:
            q = list(ROADS[k])
            if not near(q[0], seq[-1]):
                q = q[::-1]
            assert near(q[0], seq[-1]), (names, k)
            seq += q[1:]
        P = Polygon(seq).buffer(0)
        P = P.buffer(-5, 16).buffer(10, 16).buffer(-5, 16)
        for ccw in (True, False):
            q = P.buffer(2.2 if ccw else -2.2, 16)
            c = LineString(Polygon(parts(q)[0].exterior).exterior.coords)
            pts = [c.interpolate(i * 1.5) for i in range(int(c.length / 1.5))]
            pts = [(p.x, p.y) for p in pts]
            area = sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(pts, pts[1:] + pts[:1]))
            if (area > 0) != ccw:
                pts = pts[::-1]
            out.append(dict(p=[dict(x=round(x, 2), y=0, z=round(z, 2)) for x, z in pts]))
    return out


# dove si puo' camminare, per le verifiche
LAND = unary_union([box(-80, -70, 363, 120).difference(WATER), box(70, 15.9, QUAY, 28.1)] + [box(min(x, x + k * 20.4), z - 1.5, max(x, x + k * 20.4), z + 1.5) for x, z, k in PIERS])
