"""Planimetria: terreno, lotti, arredi, collisioni, percorsi. Unita' in metri, assi Unity."""
import math as m, random
import numpy as np
from kit import Mesh, rounded
from props import BOUND

ROAD = 4.5
XL, XR, ZS, ZM, ZN = -44, 44, -30, 22, 66
WALK = .14
# mondo: quattro cittadine agli angoli di un anello, il lago in mezzo
WORLD = (-80, -66, 356, 330)
RING = (44, 22, 316, 230)
TOWNS = {
    'porto': dict(x=(236, 276, 316), z=(-30, 22), out=(212, -58, 352, 45), exits=('W1', 'N2')),
    'riva': dict(x=(236, 270, 316), z=(230, 290), out=(212, 206, 352, 326), exits=('W0', 'S2')),
    'colle': dict(x=(-44, 0, 44), z=(230, 290), out=(-76, 206, 72, 326), exits=('E0', 'S2')),
}


def blocks(T):
    (a, b, c), (z0, z1) = T['x'], T['z']
    return [(a + ROAD, z0 + ROAD, b - ROAD, z1 - ROAD), (b + ROAD, z0 + ROAD, c - ROAD, z1 - ROAD)]


def outside(T):
    """Marciapiedi esterni, interrotti dove escono le strade."""
    (a, _, c), (z0, z1), (o0, p0, o1, p1) = T['x'], T['z'], T['out']
    a, c, z0, z1 = a - ROAD, c + ROAD, z0 - ROAD, z1 + ROAD
    out = []
    for side, x0, x1 in (('W', o0, a), ('E', c, o1)):
        cut = [p0, p1]
        for e in T['exits']:
            if e[0] == side:
                q = T['z'][int(e[1])]
                cut = [p0, q - ROAD, q + ROAD, p1]
        out += [(x0, cut[i], x1, cut[i + 1]) for i in range(0, len(cut), 2)]
    for side, q0, q1 in (('S', p0, z0), ('N', z1, p1)):
        cut = [a, c]
        for e in T['exits']:
            if e[0] == side:
                q = T['x'][int(e[1])]
                cut = [a, q - ROAD, q + ROAD, c]
        out += [(cut[i], q0, cut[i + 1], q1) for i in range(0, len(cut), 2) if cut[i + 1] - cut[i] > .5]
    return out


def lake(grow=0):
    out = []
    for i in range(280):
        a = i * m.tau / 280
        c, s = m.cos(a), m.sin(a)
        q = (abs(c) ** 5 + abs(s) ** 5) ** (-1 / 5)
        w = 1.2 * m.sin(a * 7 + 1) + .8 * m.sin(a * 13 + 2) - 2
        out.append((190 + (106 + w + grow) * c * q, 126 + (79 + w + grow) * s * q))
    return out


SHORE = lake()
PIERS = ((250, 45, 1), (288, 206.5, -1))


BLOCKS = {'SW': (-39.5, -25.5, -5, 17.5), 'SE': (5, -25.5, 39.5, 17.5), 'NW': (-39.5, 26.5, -4.5, 61.5), 'NE': (4.5, 26.5, 39.5, 61.5)}

BORGO_OUT = [(-72, -58, -48.5, 110), (-48.5, -58, 72, -34.5), (48.5, -34.5, 72, 17.5), (48.5, 26.5, 72, 110), (-48.5, 70.5, 39.5, 110)]
PADS = list(BLOCKS.values()) + BORGO_OUT + [q for T in TOWNS.values() for q in blocks(T) + outside(T)]


def signals():
    """Un semaforo per ogni ingresso dei quattro incroci: r = direzione di marcia, (lx, lz) = arresto a centro strada."""
    out = []
    for k, (x, z, arms) in enumerate(((XL, ZM, 'NSE'), (0, ZM, 'WEN'), (XR, ZM, 'NSWE'), (0, ZN, 'WES'), (XR, ZN, 'NSW'), (236, 22, 'WES'), (276, 22, 'WES'), (316, 22, 'WSN'), (276, -30, 'WEN'), (316, 230, 'SNW'), (270, 230, 'WEN'), (236, 230, 'WEN'), (270, 290, 'WES'), (44, 230, 'ENWS'), (0, 230, 'WEN'), (0, 290, 'WES'))):
        for phase, a in enumerate(arms):
            hx, hz = {'N': (0, -1), 'S': (0, 1), 'E': (-1, 0), 'W': (1, 0)}[a]  # chi arriva da nord va verso sud
            lx, lz = x - hx * 8.4, z - hz * 8.4
            # palo a destra della corsia, oltre il cordolo
            out.append(dict(cross=k, phase=phase, cx=x, cz=z, hx=hx, hz=hz, lx=lx, lz=lz, x=lx + hz * 5.1, z=lz - hx * 5.1, r=m.degrees(m.atan2(hx, hz))))
    return out


def ground():
    M = Mesh('Ground')
    x0, z0, x1, z1 = -72, -58, 72, 110
    hole = (-6, -13, 6, 13)
    xs = [x0, -50, -30, -6, 6, 30, 50, x1]
    zs = [z0, -30, -13, 13, 30, 50, 70, 90, z1]
    for a, b in zip(xs, xs[1:]):
        for c, d in zip(zs, zs[1:]):
            if (a, c, b, d) == hole:
                continue
            M.sheet([[(a, 0, c), (b, 0, c)], [(a, 0, d), (b, 0, d)]], 'Asphalt', False)
    for n, (a, c, b, d) in BLOCKS.items():
        M.prism(rounded(a, c, b, d, 2.6, 8), -.1, WALK - .012, 'Curb')
        M.prism(rounded(a + .2, c + .2, b - .2, d - .2, 2.4, 8), -.1, WALK, 'Paving')
        M.solid(((a + b) / 2, 0, (c + d) / 2), (b - a, WALK * 2, d - c))
    for a, c, b, d in BORGO_OUT:
        M.box(((a + b) / 2, .01, (c + d) / 2), (b - a, .24, d - c), 'Curb')
        M.box(((a + b) / 2, .02, (c + d) / 2), (b - a - .36, .24, d - c - .36), 'Paving')
        M.solid(((a + b) / 2, 0, (c + d) / 2), (b - a, WALK * 2, d - c))
    M.solid((138, -.5, 132), (440, 1, 400))
    g = WALK + .012
    for a, c, b, d in ((-35.5, 44.5, -8.5, 57.5), (-25.5, -11, -14, 3.2), (14, -11, 25.5, 3.2), (-65.8, -52, -53.6, 108), (53.6, -52, 71, 12), (53.6, 32, 71, 108), (-52, -57, 52, -39.5), (-52, 86, -20, 108), (20, 86, 52, 108)):
        M.prism(rounded(a, c, b, d, 1.5, 5), .02, g, 'Grass')
    # vialetti del parco e piazza del casino'
    M.prism(rounded(-23.2, 43.6, -20.8, 58, .3), .03, g + .012, 'Cobble')
    M.prism(rounded(-35.6, 49.8, -8.2, 52.2, .3), .03, g + .016, 'Cobble')
    M.prism([(-22 + 5.4 * m.cos(i * m.tau / 40), 51 + 5.4 * m.sin(i * m.tau / 40)) for i in range(40)], .03, g + .02, 'Cobble')
    M.prism(rounded(-19, 71.5, 19, 82, 1, 4), .03, g + .004, 'Cobble')
    M.prism(rounded(-3.33, -13, 3.33, 13, .1, 2), -.05, .012, 'Cobble')
    M.prism(rounded(-4.9, 13, 4.9, 17.4, .1, 2), -.05, .012, 'Cobble')
    M.prism(rounded(-4.9, -25.4, 4.9, -13, .1, 2), -.05, .012, 'Cobble')
    M.prism(rounded(-2.4, -40, 2.4, -34.6, .1, 2), .03, g + .02, 'Soil')
    y = .006

    def paint(x, z, sx, sz, mt='Line'):
        M.box((x, y, z), (sx, .006, sz), mt)
    for z in (ZS, ZM, ZN):
        for i in range(-19, 20):
            if any(abs(i * 2.2 - q) < 9 for q in (XL, XR)) or (z != ZS and abs(i * 2.2) < 9):
                continue
            paint(i * 2.2, z, 1.3, .12)
    for x, a, b in ((XL, ZS, ZN), (XR, ZS, ZN), (0, ZM, ZN)):
        for i in range(int((b - a) / 2.2)):
            z = a + i * 2.2
            if min(abs(z - q) for q in (ZS, ZM, ZN)) < 9:
                continue
            paint(x, z, .12, 1.3)

    def zebra(x, z, along):
        for i in range(9):
            k = -3.8 + i * .95
            if along == 'x':
                paint(x + k, z, .5, 2.4)
            else:
                paint(x, z + k, 2.4, .5)
    for x in (-37.9, 37.9, -6.1, 6.1):
        zebra(x, ZM, 'z')
    for x in (-37.9, 37.9):
        zebra(x, ZS, 'z')
    for x in (-37.9, 37.9, -6.1, 6.1):
        zebra(x, ZN, 'z')
    for x in (XL, XR):
        for z in (-23.9, 15.9, 28.1, 59.9):
            zebra(x, z, 'x')
    for z in (28.1, 59.9):
        zebra(0, z, 'x')
    zebra(0, ZS, 'z')
    zebra(XR, 72.1, 'x'); zebra(50.1, ZM, 'z')
    for s in [q for q in signals() if q['cross'] < 5]:
        h = m.radians(s['r'])
        sx, sz = m.sin(h), m.cos(h)
        c = (s['lx'] + sz * 2.2, s['lz'] - sx * 2.2)
        paint(*c, 3.9 if abs(sz) > .5 else .38, .38 if abs(sz) > .5 else 3.9)
    r = random.Random(3)
    for i in range(26):
        x, z = r.choice([(XL + r.uniform(-3, 3), r.uniform(-28, 64)), (XR + r.uniform(-3, 3), r.uniform(-28, 64)), (r.uniform(-40, 40), r.choice([ZS, ZM, ZN]) + r.uniform(-3, 3))])
        if i % 2:
            M.cyl((x, -.02, z), (x, .008, z), .36, 'Iron', n=20)
            M.cyl((x, .0, z), (x, .012, z), .28, 'Rust', n=20)
        else:
            q = r.uniform(.5, 1.3)
            M.prism([(x + q * (1 + .3 * m.sin(a * 3 + i)) * m.cos(a), z + q * .7 * m.sin(a)) for a in [k * m.tau / 14 for k in range(14)]], -.01, .004, 'Tar')
    return M


def country():
    """Tutto cio' che sta fuori da Borgo Grotta: prati, lago, anello, le altre tre cittadine."""
    M = Mesh('Country')
    r = random.Random(8)
    xs, zs = [WORLD[0] + i * (WORLD[2] - WORLD[0]) / 14 for i in range(15)], [WORLD[1] + i * (WORLD[3] - WORLD[1]) / 13 for i in range(14)]
    for a, b in zip(xs, xs[1:]):
        for c, d in zip(zs, zs[1:]):
            if a > -73 and b < 73 and c > -59 and d < 111:
                continue
            M.sheet([[(a, -.03, c), (b, -.03, c)], [(a, -.03, d), (b, -.03, d)]], 'Grass', False)

    def flat(pts, y, mt):
        c = (sum(p[0] for p in pts) / len(pts), y, sum(p[1] for p in pts) / len(pts))
        n = len(pts)
        M.add([(x, y, z) for x, z in pts] + [c], [((i + 1) % n, i, n) for i in range(n)], mt, orient=False)
    flat(lake(5), -.02, 'Sand'); flat(SHORE, -.008, 'Lake')
    # ringhiera del lungolago davanti a Porto e Riva
    for (x0, z0), (x1, z1) in zip(SHORE, SHORE[1:] + SHORE[:1]):
        if x0 > 226 and (z0 > 190 or z0 < 62) and not any(abs(x0 - p[0]) < 3 for p in PIERS):
            M.cyl((x0, 0, z0), (x0, 1, z0), .04, 'White', n=6)
            for y in (.55, 1):
                M.cyl((x0, y, z0), (x1, y, z1), .025, 'White', n=5)
    # campi
    for a, c, b, d, mt in ((78, -48, 118, 6, 'GrassDry'), (124, -48, 160, 6, 'Soil'), (166, -48, 206, 6, 'GrassDry'), (80, 242, 126, 300, 'Soil'), (132, 242, 170, 300, 'GrassDry'), (176, 242, 206, 300, 'GrassDry'), (-60, 118, -14, 160, 'GrassDry'), (-8, 118, 32, 160, 'Soil')):
        M.prism(rounded(a, c, b, d, 3, 5), -.06, -.018, mt)
        if mt == 'Soil':
            for i in range(int((d - c) / 1.6)):
                M.box(((a + b) / 2, 0, c + 1 + i * 1.6), (b - a - 3, .16, .5), 'Soil', .05)
    # strade dell'anello con banchina
    a, c, b, d = RING
    for x, z, w, l in (((72 + 231.5) / 2, c, 159.5, 9), (a, (110 + 225.5) / 2, 9, 115.5), (b, (26.5 + 225.5) / 2, 9, 199), ((48.5 + 231.5) / 2, d, 183, 9)):
        M.box((x, -.09, z), (w, .18, l), 'Asphalt')
        s = (w, .1, 1.2) if w > l else (1.2, .1, l)
        for q in (-1, 1):
            o = (0, q * 5.0) if w > l else (q * 5.0, 0)
            M.box((x + o[0], -.058, z + o[1]), s, 'Soil')
            o = (0, q * 4.2) if w > l else (q * 4.2, 0)
            M.box((x + o[0], .004, z + o[1]), (w, .006, .12) if w > l else (.12, .006, l), 'Line')
        n = int(max(w, l) / 4)
        for i in range(n):
            t = -max(w, l) / 2 + (i + .5) * 4
            M.box((x + (t if w > l else 0), .004, z + (0 if w > l else t)), (2, .006, .13) if w > l else (.13, .006, 2), 'LineGold')
    cross = [(s['cx'], s['cz']) for s in signals()]
    for name, T in TOWNS.items():
        (x0, xm, x1), (z0, z1) = T['x'], T['z']
        M.sheet([[(x0 - 4.6, 0, z0 - 4.6), (x1 + 4.6, 0, z0 - 4.6)], [(x0 - 4.6, 0, z1 + 4.6), (x1 + 4.6, 0, z1 + 4.6)]], 'Asphalt', False)
        for e in T['exits']:
            if e[0] in 'WE':
                z = T['z'][int(e[1])]
                q = (T['out'][0], x0 - 4.4) if e[0] == 'W' else (x1 + 4.4, T['out'][2])
                M.sheet([[(q[0], 0, z - 4.5), (q[1], 0, z - 4.5)], [(q[0], 0, z + 4.5), (q[1], 0, z + 4.5)]], 'Asphalt', False)
        for a, c, b, d in blocks(T):
            M.prism(rounded(a, c, b, d, 2.6, 8), -.1, WALK - .012, 'Curb')
            M.prism(rounded(a + .2, c + .2, b - .2, d - .2, 2.4, 8), -.1, WALK, 'Cobble' if name == 'colle' else 'Paving')
            M.solid(((a + b) / 2, 0, (c + d) / 2), (b - a, WALK * 2, d - c))
        for a, c, b, d in outside(T):
            M.box(((a + b) / 2, .01, (c + d) / 2), (b - a, .24, d - c), 'Curb')
            M.box(((a + b) / 2, .02, (c + d) / 2), (b - a - .36, .24, d - c - .36), 'Paving')
            M.solid(((a + b) / 2, 0, (c + d) / 2), (b - a, WALK * 2, d - c))
        g = WALK + .012
        o0, p0, o1, p1 = T['out']
        for a, c, b, d in ((o0 + 1, p0 + 1, x0 - 12, z0 + 60 if False else (z1 - 6 if 'W1' in T['exits'] else p1 - 1)), (x1 + 12, (z0 + 6 if 'E0' in T['exits'] else p0 + 1), o1 - 1, p1 - 1), (x0 - 4, p0 + 1, x1 - 6, z0 - 12), (x0 - 4, z1 + 12, x1 - 6, p1 - 1)):
            if b - a > 2 and d - c > 2:
                M.prism(rounded(a, c, b, d, 1, 4), .02, g, 'Grass')

        def paint(x, z, sx, sz):
            M.box((x, .006, z), (sx, .006, sz), 'Line')
        for z in (z0, z1):
            for i in range(int((x1 - x0) / 2.2)):
                x = x0 + 1 + i * 2.2
                if min(abs(x - q) for q in (x0, xm, x1)) > 9:
                    paint(x, z, 1.3, .12)
        for x in (x0, xm, x1):
            for i in range(int((z1 - z0) / 2.2)):
                z = z0 + 1 + i * 2.2
                if min(abs(z - q) for q in (z0, z1)) > 9:
                    paint(x, z, .12, 1.3)
        for a, c, b, d in blocks(T):
            for i in range(9):
                k = -3.8 + i * .95
                for x in (a + 1.6, b - 1.6):
                    for z in (c - 4.5, d + 4.5):
                        paint(x, z + k, 2.4, .5)
                for z in (c + 1.6, d - 1.6):
                    for x in (a - 4.5, b + 4.5):
                        paint(x + k, z, .5, 2.4)
    for s in signals():
        if s['cross'] >= 5:
            h = m.radians(s['r'])
            sx, sz = m.sin(h), m.cos(h)
            M.box((s['lx'] + sz * 2.2, .006, s['lz'] - sx * 2.2), (3.9 if abs(sz) > .5 else .38, .006, .38 if abs(sz) > .5 else 3.9), 'Line')
    # piazza di Collefiore
    M.prism(rounded(8, 238, 36, 268, 2, 6), .03, WALK + .014, 'Paving')
    return M


class Plan:
    def __init__(self, models):
        self.models = models
        self.items, self.solids, self.nodes, self.edges = [], [], [], []
        self.places, self.acts, self.spots, self.lights, self.mounts, self.cans, self.parked = [], [], [], [], [], [], []
        self.rings = []

    def put(self, name, x, z, yaw=0, y=WALK, s=1., tint=''):
        self.items.append(dict(m=name, x=round(x, 3), y=round(y, 3), z=round(z, 3), r=yaw, s=s, tint=tint))
        q = m.radians(yaw)
        c, k = m.cos(q), m.sin(q)
        for a, b, d, sx, sy, sz, r in self.models[name]:
            X, Z = x + s * (a * c + d * k), z + s * (-a * k + d * c)
            t = r + yaw
            if round(t) % 180 == 90 and abs(t - round(t)) < .01:
                sx, sz, t = sz, sx, 0
            elif round(t) % 180 == 0:
                t = 0
            self.solids.append(dict(x=round(X, 3), y=round(y + b * s, 3), z=round(Z, 3), sx=round(sx * s, 3), sy=round(sy * s, 3), sz=round(sz * s, 3), r=t))

    def node(self, x, z, y=WALK):
        for i, n in enumerate(self.nodes):
            if abs(n['x'] - x) < .05 and abs(n['z'] - z) < .05:
                return i
        self.nodes.append(dict(x=round(x, 3), y=y, z=round(z, 3)))
        return len(self.nodes) - 1

    def link(self, a, b):
        if a != b and [a, b] not in self.edges and [b, a] not in self.edges:
            self.edges.append([a, b])

    def ring(self, rect):
        self.rings.append((rect, []))

    def attach(self, x, z):
        """Nodo proiettato sul marciapiede piu' vicino."""
        best = None
        for k, ((a, c, b, d), pts) in enumerate(self.rings):
            X, Z = min(max(x, a), b), min(max(z, c), d)
            if a < x < b and c < z < d:
                e = min((x - a, 'a'), (b - x, 'b'), (z - c, 'c'), (d - z, 'd'))[1]
                X, Z = {'a': (a, z), 'b': (b, z), 'c': (x, c), 'd': (x, d)}[e]
            q = m.hypot(X - x, Z - z)
            if best is None or q < best[0]:
                best = (q, X, Z, pts)
        i = self.node(best[1], best[2])
        if i not in best[3]:
            best[3].append(i)
        return i

    def close_rings(self):
        for (a, c, b, d), pts in self.rings:
            for x, z in ((a, c), (b, c), (b, d), (a, d)):
                i = self.node(x, z)
                if i not in pts:
                    pts.append(i)

            def key(i):
                n = self.nodes[i]
                x, z = n['x'], n['z']
                if abs(z - c) < .01:
                    return x - a
                if abs(x - b) < .01:
                    return b - a + z - c
                if abs(z - d) < .01:
                    return b - a + d - c + b - x
                return 2 * (b - a) + d - c + d - z
            pts.sort(key=key)
            for i, j in zip(pts, pts[1:] + pts[:1]):
                self.link(i, j)


class Local:
    def __init__(self, plan, x, z, yaw, id):
        self.p, self.x, self.z, self.yaw, self.id = plan, x, z, yaw, id
        q = m.radians(yaw)
        self.c, self.s = m.cos(q), m.sin(q)

    def w(self, x, z):
        return self.x + x * self.c + z * self.s, self.z - x * self.s + z * self.c

    def put(self, name, x, z, yaw=0, y=0, s=1., tint=''):
        self.p.put(name, *self.w(x, z), yaw + self.yaw, WALK + y, s, tint)

    def node(self, x, z):
        return self.p.node(*self.w(x, z))

    def light(self, x, y, z, rng=7, power=9, color='FFC98C'):
        a, b = self.w(x, z)
        self.p.lights.append(dict(x=round(a, 2), y=WALK + y, z=round(b, 2), range=rng, power=power, color=color, night=0))

    def act(self, kind, x, z, y=1.1, reach=1.7):
        a, b = self.w(x, z)
        self.p.acts.append(dict(kind=kind, place=self.id, x=round(a, 2), y=WALK + y, z=round(b, 2), reach=reach))

    def mount(self, kind, x, z, yaw=0, model='', y=0):
        a, b = self.w(x, z)
        self.p.mounts.append(dict(kind=kind, place=self.id, model=model, x=round(a, 2), y=round(WALK + y, 3), z=round(b, 2), r=yaw + self.yaw))

    def goods(self, table, y=0):
        MODEL = dict(slot='SlotMachine', blackjack='BlackjackTable', baccarat='BaccaratTable', dice='DiceTable', roulette='RouletteTable', wheel='FortuneWheel', poker='PokerTable', bar='Bar', palm='Palm', sofa='Sofa', chandelier='Chandelier', jukebox='Jukebox', aquarium='Aquarium', statue='Statue')
        for kind, spots in table.items():
            for q in spots:
                self.mount(kind, q[0], q[1], q[2] if len(q) > 2 else 0, MODEL[kind], y)

    def dock(self, x):
        self.act('dock', x, -1.3, .8, 2.2)

    def spot(self, hub, x, z, face, kind):
        """face: direzione locale in gradi dello sguardo (0 = verso +z)."""
        i = self.node(x, z)
        self.p.link(hub, i)
        self.p.spots.append(dict(node=i, kind=kind, place=self.id, r=face + self.yaw))


def compose(models):
    P = Plan(models)
    P.put('Ground', 0, 0, y=0)
    P.put('Country', 0, 0, y=0)
    P.put('Mountains', 0, 0, y=0)
    P.put('Forest', 0, 0, y=0)
    e = 1.6
    P.ring((-39.5 + e, -25.5 + e, 39.5 - e, 17.5 - e))
    P.ring((-39.5 + e, 26.5 + e, -4.5 - e, 61.5 - e))
    P.ring((4.5 + e, 26.5 + e, 39.5 - e, 61.5 - e))
    P.ring((-48.5 - e, -34.5 - e, 48.5 + e, 70.5 + e))
    for T in TOWNS.values():
        for a, c, b, d in blocks(T):
            P.ring((a + e, c + e, b - e, d - e))
        P.ring((T['x'][0] - ROAD - e, T['z'][0] - ROAD - e, T['x'][2] + ROAD + e, T['z'][1] + ROAD + e))

    def cross(x0, z0, x1, z1):
        P.link(P.attach(x0, z0), P.attach(x1, z1))
    for x in (-37.9, 37.9, -6.1, 6.1):
        cross(x, 15.9, x, 28.1)
        cross(x, 59.9, x, 72.1)
    for x in (-37.9, 37.9, 0):
        cross(x, -23.9, x, -36.1)
    for z in (28.1, 59.9):
        cross(-6.1, z, 6.1, z)
    for z in (-23.9, 15.9, 28.1, 59.9):
        cross(-37.9, z, -50.1, z)
        cross(37.9, z, 50.1, z)

    for T in TOWNS.values():
        for a, c, b, d in blocks(T):
            a, c, b, d = a + e, c + e, b - e, d - e
            for x in (a, b):
                cross(x, c, x, c - 12.2); cross(x, d, x, d + 12.2)
            for z in (c, d):
                cross(a, z, a - 12.2, z); cross(b, z, b + 12.2, z)

    size = dict(House12=8, House13=8, House14=8, House15=8, House0=10, House1=10, House2=9, House3=12, House4=11, House5=12, House6=10, House7=10, House8=9, House9=10, House10=8, House11=9, Police=13)

    def house(n, x, z, yaw, tint=''):
        P.put(n, x, z, yaw, tint=tint)
        if n == 'Infill':
            return
        L = Local(P, x, z, yaw, 'home')
        dx = -size[n] / 2 + 1.5
        a = L.node(dx, -1.1)
        P.link(P.attach(*L.w(dx, -1.1)), a)
        P.spots.append(dict(node=a, kind='home', place='home', r=yaw))

    def shop(id, title, model, x, z, yaw, doorw=1.5, tint=''):
        P.put(model, x, z, yaw, tint=tint)
        L = Local(P, x, z, yaw, id)
        a = P.attach(*L.w(0, -1))
        o = L.node(0, -1)
        P.link(a, o)
        i = L.node(0, 1.3)
        P.link(o, i)
        dx, dz = L.w(0, .16)
        P.places.append(dict(id=id, title=title, x=round(dx, 2), z=round(dz, 2), r=yaw, w=doorw, cx=round(L.w(0, 5)[0], 2), cz=round(L.w(0, 5)[1], 2)))
        return L, i
    # --- Corso, lato sud
    L, h = shop('market', 'Minimarket', 'Market', -31, 14, 180)
    L.put('Counter', -2.6, 5.9, 0); L.act('market', -2.6, 5.5)
    L.put('Shelf', 2.9, 3.0, 90); L.put('Shelf', 1.25, 4.5, 90); L.put('Fridge', 4.1, 5.9, 0); L.put('Fridge', -4.2, 3.2, 90)
    L.spot(h, -1.2, 3.6, 0, 'buy'); L.spot(h, -2.6, 4.7, 0, 'queue'); L.spot(h, 2.05, 1.9, 0, 'buy')
    L.p.spots.append(dict(node=L.node(-2.6, 6.7), kind='clerk', place='market', r=L.yaw))
    L.light(0, 3, 3.4); L.light(0, 3, 6.4)
    house('House0', -21, 14, 180)
    L, h = shop('cafe', 'Caffè Luna', 'Cafe', -10.75, 14, 180)
    L.put('Bar', -1.5, 5.4, 0); L.act('cafe', -1.5, 4.9)
    L.put('CafeSet', 3.2, 2.4, 20); L.put('CafeSet', 3.4, 5.2, -15); L.put('Sofa', -3.6, 1.7, 180)
    for x in (-2.5, -.5):
        L.spot(h, x, 4.15, 0, 'bar')
    L.p.spots.append(dict(node=L.node(-1.5, 6.15), kind='clerk', place='cafe', r=L.yaw))
    L.light(0, 3, 3); L.light(0, 3, 6)
    for x in (-3.4, 3.4):
        L.put('CafeSet', x, -.82, 90); L.put('Umbrella', x + .55, -.75, 0)
    L, h = shop('pawn', 'Banco dei pegni', 'Pawn', 10.75, 14, 180)
    L.put('Counter', 0, 6.2, 0); L.act('pawn', 0, 5.8)
    L.put('Shelf', -4.3, 4, 90); L.put('Shelf', 4.3, 4, 90); L.put('Safe', 3, 8.9, 0); L.put('Barrel', -3.4, 8.8); L.put('Crates', 2.6, 1.3)
    L.spot(h, -.6, 5, 0, 'queue'); L.spot(h, 2.4, 3.6, 90, 'buy')
    L.p.spots.append(dict(node=L.node(0, 7), kind='clerk', place='pawn', r=L.yaw))
    L.light(0, 3, 3); L.light(0, 3, 7)
    house('House1', 21, 14, 180)
    L, h = shop('fashion', 'Eleganza', 'Fashion', 31, 14, 180)
    L.put('Counter', 2.6, 7.2, 0); L.act('fashion', 2.6, 6.8)
    for z in (2.4, 4.4):
        L.put('ClothesRack', -3.2, z); L.put('ClothesRack', 3.3, z)
    L.put('Mannequin', -4.1, .95); L.put('Mannequin', -2.4, .95); L.put('Mannequin', 4.1, .95); L.put('Sofa', -2.6, 8.8)
    L.spot(h, -1.7, 3.5, -90, 'buy'); L.spot(h, 1.6, 3.4, 90, 'buy'); L.spot(h, 1.6, 6.1, 0, 'queue')
    L.p.spots.append(dict(node=L.node(2.6, 8), kind='clerk', place='fashion', r=L.yaw))
    L.light(0, 3, 3, color='FFE2C4'); L.light(0, 3, 7, color='FFE2C4')
    # --- Corso, lato nord
    L, h = shop('laundry', 'Lavanderia', 'Laundry', -30, 30, 0)
    for i in range(4):
        L.put('Washer', -5.2, 1.7 + i * .95, -90)
    for i in range(3):
        L.put('Washer', 5.2, 1.7 + i * .95, 90)
    L.put('LaundryBench', 0, 5.2, 90); L.put('Counter', -1.6, 7, 0); L.act('venue', -1.6, 6.6)
    for i in range(3):
        L.spot(h, -4.2, 1.9 + i * 1.1, -90, 'wash')
    L.spot(h, 4.2, 2.2, 90, 'wash'); L.spot(h, 4.2, 3.4, 90, 'wash')
    L.p.spots.append(dict(node=L.node(-1.6, 7.62), kind='clerk', place='laundry', r=L.yaw))
    L.light(-2.5, 3, 3.5, color='D8F2F0'); L.light(2.5, 3, 3.5, color='D8F2F0'); L.light(0, 2.8, 10.4, 7, 7, 'FF8E5A')
    L.mount('backdoor', 4.3, 8.08, 0)
    L.dock(-5); L.goods(dict(slot=[(-4.7, 12.05), (-3.4, 12.05), (-2.1, 12.05), (-.8, 12.05)], palm=[(-5.2, 9.1)]))
    house('House4', -18.5, 30, 0)
    L, h = shop('gym', 'Palestra', 'Gym', 18, 30, 0, 2.4)
    L.put('BoxingRing', -5.4, 3.6); L.put('PunchBag', 4.4, 1.9, y=.9); L.put('PunchBag', 6.2, 2.3, y=.9); L.put('Dumbbells', 9.1, 3.2, 90); L.put('Dumbbells', -9.1, 3.2, -90)
    L.put('Counter', 3, 5.7); L.act('venue', 3, 5.3); L.dock(-8.6)
    L.p.spots.append(dict(node=L.node(3, 6.4), kind='clerk', place='gym', r=L.yaw))
    L.spot(h, 4.4, 2.75, 180, 'wash'); L.spot(h, 1.9, 4.6, 0, 'queue'); L.spot(h, 7.7, 3.2, 90, 'wash')
    L.mount('backdoor', 8, 7.08, 0)
    L.goods(dict(slot=[(-8.85, 8.5 + i * 1.3, -90) for i in range(6)], blackjack=[(-4.9, 11), (-4.9, 15.2)], dice=[(-.5, 10.6), (-.5, 14.6)], roulette=[(4.3, 11.8)], bar=[(4.6, 16)], sofa=[(9, 11.6, 90), (9, 14.2, 90)], aquarium=[(1.6, 16.4)]))
    for x in (-5, 0, 5):
        L.light(x, 3.6, 3.5, 9, 9); L.light(x, 3.6, 12, 9, 11, 'FFB070')
    L, h = shop('jewel', 'Gioielli', 'Jewel', 32, 30, 0)
    L.put('Showcase', -2.6, 3.2, 90); L.put('Showcase', 2.6, 3.2, 90); L.put('Showcase', 0, 6.3, 0); L.act('jewel', 0, 5.9)
    L.put('Safe', 2.8, 9, 0)
    L.spot(h, -1.5, 3.2, -90, 'buy'); L.spot(h, 1.5, 4, 90, 'buy')
    L.p.spots.append(dict(node=L.node(0, 7.1), kind='clerk', place='jewel', r=L.yaw))
    L.light(0, 3, 3.5, color='D9F4FF'); L.light(0, 3, 7, color='D9F4FF')
    # --- concessionaria e distributore
    L, h = shop('cars', 'Auto Sprint', 'Cars', 17, 59.3, 180, 3.6)
    L.put('CarSport', -4.7, 5.4, 150, .02); L.put('CarClassic', 4.7, 5.2, 205, .02); L.put('CarCity', 5, 9.4, 160, .02)
    L.put('WorkDesk', -5.4, 10, 0); L.act('cars', -5.4, 9.7, reach=2)
    L.spot(h, -1.8, 4, -90, 'buy'); L.spot(h, 1.8, 4.2, 90, 'buy')
    L.p.spots.append(dict(node=L.node(-5.4, 10.8), kind='clerk', place='cars', r=L.yaw))
    L.light(-4, 3.8, 5, 9, 11, 'EAF4FF'); L.light(4, 3.8, 5, 9, 11, 'EAF4FF')
    P.put('GasStation', 31.8, 52.5)
    # --- Viale nord: il rivale
    P.put('CasinoRoyal', 0, 80, 0)
    L = Local(P, 0, 80, 0, 'royal')
    P.places.append(dict(id='royal', title='Casinò Royal', x=0, z=80.25, r=0, w=4.4, cx=0, cz=90))
    a = P.attach(0, 72.1)
    b, c, d, f = L.node(0, -5.3), L.node(0, 1.6), L.node(0, 6.2), L.node(0, 12.2)
    for q, w in ((a, b), (b, c), (c, d), (d, f)):
        P.link(q, w)
    for i in range(5):
        for s in (-1, 1):
            L.put('SlotMachine', s * (14.9 - .4), 5 + i * 1.2, 90 * s)
    for s in (-1, 1):
        L.put('BlackjackTable', s * 5.4, 7.4); L.put('BaccaratTable', s * 5.4, 16.2)
    L.put('RouletteTable', -5, 12.3); L.put('RouletteTable', 5.2, 12.3)
    L.put('Bar', 0, 17.6); L.put('Chandelier', 0, 9.5, 0, 7.2, 1.7)
    for s in (-1, 1):
        L.put('Chandelier', s * 9, 9.5, 0, 7.2, 1.2); L.put('Palm', s * 3.2, 1.2, 0, 0, 1.3); L.put('Sofa', s * 12.3, 17.7)
    L.act('slot', -13.9, 6, reach=3); L.act('slot', 13.9, 6, reach=3)
    L.act('blackjack', -5.4, 6.8, reach=2.4); L.act('blackjack', 5.4, 6.8, reach=2.4)
    L.act('roulette', -5, 11.9, reach=2.6); L.act('roulette', 5.2, 11.9, reach=2.6)
    L.act('baccarat', -5.4, 15.6, reach=2.4); L.act('baccarat', 5.4, 15.6, reach=2.4)
    for s in (-1, 1):
        L.spot(d, s * 2.9, 5.9, s * 60, 'table'); L.spot(f, s * 2.4, 13.6, s * 100, 'table')
        w = L.node(s * 7.9, 4.8)
        P.link(d, w)
        for z in (5, 6.2):
            L.spot(w, s * 13.2, z, 90 * s, 'slot')
    L.spot(f, -1, 16.2, 0, 'bar'); L.spot(f, 1, 16.2, 0, 'bar')
    for x, z in ((-10, 6), (10, 6), (-10, 14), (10, 14), (0, 9)):
        L.light(x, 5.8, z, 12, 26, 'FFC27A')
    for s in (-1, 1):
        L.light(s * 5, 4.4, -2.5, 9, 14, 'FFC27A')
    for s in (-1, 1):
        P.put('Palm', s * 10.5, 74.2, s=2.2); P.put('Palm', s * 14.5, 74.2, s=2); P.put('Fountain', s * 15.6, 76.8 if s else 0, s=.62)
    house('House5', -27.5, 74.3, 0); house('House3', -40, 74.3, 0, 'Wall6'); house('House6', 26.5, 74.3, 0); house('House15', 35.4, 74.3, 0)
    # --- cornice ovest, est, sud
    for n, z, t in (('House7', -16, ''), ('House2', -5.8, ''), ('Police', 6.6, ''), ('House8', 20.5, ''), ('House6', 31, ''), ('House10', 41.5, ''), ('House9', 52, ''), ('House4', 63.5, '')):
        house(n, -52, z, -90, t)
    for n, z, t in (('House11', -17, ''), ('House8', -7, 'Wall3'), ('House0', 3.5, 'Wall5'), ('House12', 13, ''), ('House1', 32, ''), ('House7', 43, 'Wall1'), ('House2', 53, 'Wall7'), ('House5', 64, 'Wall2')):
        house(n, 52, z, 90, t)
    for n, x, t in (('House10', -43, 'Wall4'), ('House11', -32, 'Wall2'), ('House2', -20.5, 'Wall1'), ('House7', 18, 'Wall0'), ('House10', 30, ''), ('House9', 41, 'Wall6')):
        house(n, x, -38, 180, t)
    # --- isolato del vicolo
    for n, x, t in (('House8', -31, 'Wall0'), ('House10', -20.8, 'Wall5'), ('House9', -11, 'Wall3'), ('House4', 11.5, ''), ('House11', 22.5, ''), ('House6', 32, '')):
        house(n, x, -22, 0, t)
    house('House2', -36, -5, 90, 'Wall9'); house('House8', 36, -5, -90, 'Wall1')
    P.put('House12', -5.5, 0, -90); P.put('House13', -5.5, -8, -90); P.put('House14', 5.5, 0, 90); P.put('House15', 5.5, -8, 90)
    # --- caverna
    P.put('Cave', 0, -39.2, 180)
    L = Local(P, 0, -39.2, 180, 'cave')
    P.places.append(dict(id='cave', title='La caverna', x=0, z=-39, r=180, w=0, cx=0, cz=-46))
    L.act('bed', -2.4, 9.4, .5, 2); L.act('desk', 2.4, 8.6, .9, 2)
    L.mount('bed0', -2.4, 9.6, 90, 'Mattress'); L.mount('bed1', -2.5, 9.6, 90, 'Bed')
    L.mount('light1', .6, 11.2, 0, 'Stove'); L.mount('safe1', 3.2, 6.6, 90, 'Safe')
    L.put('WorkDesk', 2.7, 8.8, 90); L.put('Crates', -2.6, 3.6, 70); L.put('Barrel', 2.6, 3.2); L.put('Barrel', 2.5, 4)
    L.light(0, 2.3, 2, 7, 7); L.light(1.4, 2.2, 8.2, 9, 13, 'FFAE66'); L.light(-1.5, 2.2, 5.5, 8, 5, '7FB6C8')
    # il pavimento della caverna e' rialzato di 7 cm
    for q in P.items + P.mounts:
        if abs(q['x']) < 5 and -53 < q['z'] < -40.5:
            q['y'] = round(q['y'] + .07, 3)
    # --- vicolo: secondo tavolino per le tre carte
    P.places.append(dict(id='alley', title='Il vicolo', x=0, z=0, r=0, w=0, cx=0, cz=0))
    P.acts.append(dict(kind='cards', place='alley', x=0, y=.9, z=14.6, reach=2))
    P.put('Lamp1', -3.9, 13.6, y=.0); P.put('Lamp1', 3.9, 13.6, y=.0)
    P.put('Lamp1', -3.9, -14.5, y=.0); P.put('Lamp1', 3.9, -21, y=.0)
    P.put('Crates', -3.7, -17.4, 80, y=.0); P.put('TrashCan', 4.2, -16, y=0); P.put('Scooter', 3.6, -13.4, 200, y=0); P.put('Planter', -4.2, -22.5, y=0); P.put('Barrel', -4.2, -19.3, y=0)
    P.put('Planter', 4.3, -22.4, y=0)
    a = P.attach(2.6, 15.9)
    prev = a
    for x, z in ((2.55, 11), (2.55, 4), (2.55, -4), (2.2, -11.5), (0, -14), (0, -23.9)):
        q = P.node(x, z, 0) if z != -23.9 else P.attach(x, z)
        P.link(prev, q)
        prev = q
    prev = P.attach(-2.6, 15.9)
    for x, z in ((-2.55, 11), (-2.55, 4), (-2.55, -4), (0, -14)):
        q = P.node(x, z, 0)
        P.link(prev, q)
        prev = q
    # --- vita del vicolo e delle strade
    P.put('Clothesline', 0, 5.6, 0, 6.1); P.put('Clothesline', 0, -5.2, 0, 5.7); P.put('Clothesline', 0, -16.5, 0, 6.6)
    P.put('Posters', -5.47, 9.4, -90, 1.6); P.put('Posters', 5.47, 11.2, 90, 1.6); P.put('Graffiti', 5.47, 7, 90, 1.8); P.put('Ivy', -5.47, 6, -90);
    P.put('CafeSet', 4.35, -1.4, 80); P.put('Barrel', -4.7, 3.2); P.put('Barrel', -4.75, 2.45); P.put('Planter', -4.7, -4.1); P.put('Planter', 4.7, -4.2); P.put('Crates', 4.6, -9.8, 95); P.put('Hydrant', -3.75, 9.2); P.put('Lamp1', -3.75, -5.2); P.put('Lamp1', 3.75, 4.6); P.put('TrashCan', 4.7, 5.1); P.put('Graffiti', 5.95, -17.6, 90, 1.7); P.put('Graffiti', -8.05, 38.4, -90, 1.7)
    P.put('Ivy', -5.95, -17.2, -90); P.put('Ivy', 7.95, 41, 90); P.put('Ivy', 7.95, 44.4, 90); P.put('Ivy', -36.05, -9.4, 90)
    P.put('Bicycle', -4.85, 11.2, 4, .14); P.put('Bicycle', -14.2, 17, 95); P.put('Bicycle', -26.6, 59.2, 80); P.put('Bicycle', 13.2, 27.1, 100)
    P.put('Boat', -14.6, 55.6, 25, 0.55)
    # --- parco
    P.put('Fountain', -22, 51, s=1.05)
    k = P.attach(-22, 59.9)
    ringn = [P.node(-22 + 4.3 * m.cos(i * m.tau / 8), 51 + 4.3 * m.sin(i * m.tau / 8)) for i in range(8)]
    for i in range(8):
        P.link(ringn[i], ringn[(i + 1) % 8])
    P.link(k, ringn[2]); P.link(P.attach(-6.1, 51), ringn[0]); P.link(P.attach(-37.9, 51), ringn[4])
    for i, (x, z, r) in enumerate(((-28.5, 53, 180), (-28.5, 49, 0), (-15.5, 53, 180), (-15.5, 49, 0))):
        P.put('ParkBench', x, z, r + 180)
        q = P.node(x, 52.9 if z > 51 else 49.1)
        P.link(q, ringn[4 if x < -22 else 0])
        P.spots.append(dict(node=q, kind='sit', place='park', r=r + 180))
    r = random.Random(12)
    for i, (x, z) in enumerate(((-33, 55), (-28, 56), (-17, 55.8), (-11, 55.5), (-33.5, 47), (-27, 46.4), (-16, 46.3), (-11, 47), (-31, 51 + 4.6), (-13.5, 53.6))):
        P.put(['TreeA', 'TreeB', 'TreeC'][i % 3], x, z, r.uniform(0, 360), s=r.uniform(.8, 1.1))
    for x, z in ((-30.5, 47.5), (-18.8, 56.8), (-25.4, 56.8), (-13.7, 47.6), (-35, 53.4), (-9, 53.4), (-9, 48.6), (-35, 48.6)):
        P.put('Bush', x, z, r.uniform(0, 360))
    for x in (-34, -30.8, -13.2, -10):
        P.put('Hedge', x, 58.4)
    P.put('Kiosk', -25.5, 59.0 - .4, 180) if False else P.put('Kiosk', -10.5, 32.5, 0)
    for x, z in ((-20, -2), (-18, -7), (-22, -8), (18.6, -1), (21.5, -5), (17.8, -8)):
        P.put(['TreeA', 'TreeB'][int(abs(z)) % 2], x, z, s=.85)
    P.put('Basket', 23.5, 2, 90); P.put('LaundryBench', -20, 1.5)
    # --- arredo lungo i marciapiedi, sul filo del cordolo
    for x in range(-34, 36, 9):
        if abs(x) > 7:
            P.put('Lamp1', x, 17.0, 0)
            P.put('Lamp1', x + 2, 27.0, 0)
        if abs(x) > 7:
            P.put('Lamp1', x, 61.0)
        P.put('Lamp1', x, 71.0) if abs(x) > 9 else None
        P.put('Lamp2', x, -34.9, 180) if abs(x) > 3 else None
    for z in list(range(-22, 14, 9)) + list(range(33, 60, 9)):
        P.put('Lamp2', -48.9, z, -90); P.put('Lamp2', 48.9, z, 90)
        if z > 30:
            P.put('Lamp1', -5.0, z, 90); P.put('Lamp1', 5.0, z, 90)
    for x, z in ((-26.5, 17), (-15.8, 17), (15.5, 17), (26, 17), (-24.2, 27), (-14.8, 27), (28, 27), (-29, 61), (-15, 61), (12, 61), (22, 61)):
        P.put('TreeC', x, z, r.uniform(0, 360), s=.82)
        P.put('Planter', x + 2.6, z, s=.8)
    for i, z in enumerate((36, 44, 53)):
        P.put('Cypress', -5.1, z + 2.6, s=.9); P.put('Cypress', 5.1, z + 2.6, s=.9)
    for z in (-13, -2, 9, 37, 46):
        P.put('TreeB' if z % 2 else 'TreeA', -49.1, z + 2, r.uniform(0, 360), s=.72); P.put('TreeA', 49.1, z + 2, r.uniform(0, 360), s=.72)
    for n, x, z, q in (('Mailbox', -25, 16.9, 0), ('Hydrant', 24, 17.0, 0), ('PhoneBox', 27.6, 27.12, 180), ('TrashCan', 12.2, 27, 0), ('TrashCan', -21.5, 17, 0), ('TrashCan', 34.6, 17, 0), ('BusStop', -20, 17.9 - .8, 0), ('BusStop', 14, 70.9 + .3, 180), ('MarketStall', 5.6 + 1.6, 40.5 - 6.5, 90) if False else ('Hydrant', -36, 27, 0), ('TrashCan', -22, 60.9, 0), ('Billboard', 60, 80, 20), ('Billboard', -45, -42, 200), ('Mailbox', 30, 60.9, 0)):
        P.put(n, x, z, q)
    # mercatino davanti al parco
    for i, x in enumerate((-33.5, -29.4)):
        P.put('MarketStall', x, 57.0, 180)
    for x, z in ((-47, -46), (-26, -46), (-12, -45), (10, -45), (24, -47), (36, -46), (-58, 90), (-46, 92), (-32, 95), (30, 94), (56, 97), (62, 88), (-58, -25), (58, -28), (-60, 75), (60, 74)):
        P.put(['PineA', 'TreeB', 'PineB', 'TreeA'][abs(int(x)) % 4], x, z, r.uniform(0, 360))
    for x, z in ((-8.6, -41), (8.2, -41.5), (-13, -49), (13.4, -50), (6.4, -37.6)):
        P.put('RockA', x, z, r.uniform(0, 360), s=r.uniform(.7, 1.3))
    for x, z in ((-4.6, -37), (4.6, -36.8), (-25, -44), (56, 90)):
        P.put('RockB', x, z, r.uniform(0, 360))
    for x, z in ((-6.5, -37.4), (9.8, -38.2), (-14.8, -39), (24, -40), (-37.5, -40)):
        P.put('Bush', x, z)
    for x, z in ((30, -24.4), (-15.4, -24.4), (-47.6 - 1.2, 69.6 + 1), (50.3, 73.4)):
        P.put('Pole', x, z)
    # auto in sosta (colore variato nel gioco)
    for n, x, z, q in (('CarCity', -28, 18.75, 90), ('CarClassic', 26, 18.75, 90), ('CarSedan', -18, 25.25, -90), ('Van', -32, -33.2, -90), ('CarCity', 12, -26.8, 90), ('CarSedan', 28, 62.75, 90), ('CarTaxi', 10.5, 69.2, -90), ('CarPolice', -47.2, 10.5, 0), ('CarPolice', -47.2, 3.5, 0), ('CarClassic', 40.8, -6, 180), ('CarSedan', 40.8, 46, 180), ('CarCity', -40.8, 40, 0), ('Scooter', -9, 18.4, 60), ('Scooter', -10.2, 18.4, 60)):
        P.parked.append(dict(m=n, x=x, y=0, z=z, r=q))
    # lattine: primo gruzzolo
    for x, z in ((-3.6, 3.2), (3.4, -5.6), (-1.8, -9.3), (3.1, 8.4), (-4, -20), (1.6, -18), (-2.5, 14.8), (-12, 16.4), (12, 28.8), (-9.5, -36.6), (7, -24.4), (-24, 53.6), (-19.2, 47.4), (33, 58), (-36.8, 30), (36.8, 9), (-51, -9), (51, 22), (21, 72.4), (-20, 72.6)):
        P.cans.append(dict(x=x, y=0 if abs(x) < 5 and -26 < z < 17 else WALK, z=z))
    towns(P, house, shop)
    P.close_rings()
    for it in P.items:
        if it['m'] in ('Lamp1', 'Lamp2'):
            q = m.radians(it['r'])
            off = 0 if it['m'] == 'Lamp1' else -1.7
            P.lights.append(dict(x=round(it['x'] + off * m.sin(q), 2), y=it['y'] + (3.1 if it['m'] == 'Lamp1' else 5.6), z=round(it['z'] + off * m.cos(q), 2), range=11 if it['m'] == 'Lamp1' else 15, power=11 if it['m'] == 'Lamp1' else 26, color='FFB870' if it['m'] == 'Lamp1' else 'FFE0B0', night=1))
    # confini invisibili ai piedi delle montagne
    x0, z0, x1, z1 = BOUND
    cx, cz = (x0 + x1) / 2, (z0 + z1) / 2
    for x, z, a, b in ((x0 - 1, cz, 4, 420), (x1 + 1, cz, 4, 420), (cx, z0 - 1, 460, 4), (cx, z1 + 1, 460, 4)):
        P.solids.append(dict(x=x, y=20, z=z, sx=a, sy=60, sz=b, r=0))
    return P


def lanes():
    """Anelli di marcia, corsia destra, campionati ogni 1,5 m."""
    out = []
    rects = [(XL, ZS, XR, ZN), (XL, ZS, XR, ZM), (XL, ZM, 0, ZN), (0, ZM, XR, ZN), RING]
    for T in TOWNS.values():
        (x0, xm, x1), (z0, z1) = T['x'], T['z']
        rects += [(x0, z0, x1, z1), (x0, z0, xm, z1), (xm, z0, x1, z1)]
    for a, c, b, d in rects:
        for ccw in (True, False):
            o = 2.2 if ccw else -2.2
            r = 5.5 if ccw else 3
            pts = rounded(a - o, c - o, b + o, d + o, r, 8)
            pts = [np.array(p) for p in pts]
            q = []
            for i, p in enumerate(pts):
                n = pts[(i + 1) % len(pts)]
                L = np.linalg.norm(n - p)
                k = max(1, int(L / 1.5))
                q += [p + (n - p) * t / k for t in range(k)]
            if not ccw:
                q = q[::-1]
            out.append(dict(p=[dict(x=round(float(v[0]), 2), y=0, z=round(float(v[1]), 2)) for v in q]))
    return out


def towns(P, house, shop):
    """Porto Ruggine, Collefiore, Riva d'Oro e la campagna fra una e l'altra."""
    r = random.Random(21)
    names = [f'House{i}' for i in range(12)]
    wide = dict(House0=10, House1=10, House2=9, House3=12, House4=11, House5=12, House6=10, House7=10, House8=9, House9=10, House10=8, House11=9)

    def row(at, a, b, fixed, yaw, pool, tints):
        """Schiera di case fra a e b lungo un asse; fixed e' la quota del filo strada."""
        q, k = a, at
        while True:
            n = pool[k % len(pool)]
            w = wide[n]
            if q + w > b:
                break
            c = q + w / 2
            x, z = (c, fixed) if yaw in (0, 180) else (fixed, c)
            house(n, x, z, yaw, tints[k % len(tints)])
            q += w + r.choice((.6, .8, 2.4))
            k += 1

    def lampline(a, b, fixed, yaw, step=11, tall=False):
        for i in range(int((b - a) / step) + 1):
            x, z = (a + i * step, fixed) if yaw in (0, 180) else (fixed, a + i * step)
            k = 0 if yaw in (0, 180) else 1
            edge = [q for T in TOWNS.values() for b_ in blocks(T) for q in (b_[k] + 1.6, b_[k + 2] - 1.6)]
            near = min(edge, key=lambda q: abs(q - (x, z)[k]))
            if abs(near - (x, z)[k]) < 1.3:
                x, z = (x + 2, z) if k == 0 else (x, z + 2)
            P.put('Lamp2' if tall else 'Lamp1', x, z, yaw)

    def busstop(x, z, yaw, id):
        P.put('BusStop', x, z, yaw)
        P.acts.append(dict(kind='bus', place=id, x=x, y=1.2, z=z, reach=2.6))

    def cans(*pts):
        for x, z in pts:
            P.cans.append(dict(x=x, y=WALK, z=z))

    def parked(*rows):
        for n, x, z, q in rows:
            P.parked.append(dict(m=n, x=x, y=0, z=z, r=q))

    def title(id, name, x, z):
        P.places.append(dict(id=id, title=name, x=x, z=z, r=0, w=0, cx=x, cz=z))
    # ------------------------------------------------ Porto Ruggine
    L, h = shop('garage', 'Officina', 'Garage', 256, 14, 180, 3.4)
    L.put('CarLift', -3.4, 4.2); L.put('CarClassic', -3.4, 4.2, 0, 1.28); L.put('ToolBench', -4.6, 7.35); L.put('Tires', 5.4, 1.9); L.put('Counter', 1.6, 6.5); L.act('venue', 1.6, 6.1); L.dock(-6)
    L.p.spots.append(dict(node=L.node(1.6, 7.2), kind='clerk', place='garage', r=L.yaw))
    L.spot(h, .6, 5.2, 0, 'queue'); L.spot(h, 4.6, 3.6, 180, 'buy')
    L.mount('backdoor', 5.2, 8.08, 0)
    L.goods(dict(slot=[(-5.85, 9.6 + i * 1.3, -90) for i in range(4)], blackjack=[(-1.7, 12.4), (2.9, 12.4)], jukebox=[(.6, 15.1)], palm=[(6, 15)]))
    L.light(-3.5, 3.4, 4, 9, 10); L.light(3.5, 3.4, 4, 9, 10); L.light(0, 3.4, 12, 10, 12, 'FFB070')
    P.put('Warehouse', 296, 14, 180)
    P.places.append(dict(id='depot', title='Magazzino', x=296, z=12.6, r=180, w=0, cx=296, cz=8))
    P.acts.append(dict(kind='depot', place='depot', x=296, y=1.2, z=15, reach=3))
    for x, z, q in ((289.6, 13.4, 10), (303.8, 15.6, -20), (304.6, 14.7, 5)):
        P.put('SlotCrate', x, z, q)
    row(0, 243.4, 268, -22, 0, ['House12' if False else 'House10', 'House11', 'House8'], ['Wall5', 'Wall1', 'Wall9']); row(1, 283.4, 309, -22, 0, ['House2', 'House10', 'House11'], ['Wall8', 'Wall0', 'Wall6'])
    row(2, -27, 15, 228, -90, ['House8', 'House2', 'House10', 'House7'], ['Wall5', '', 'Wall1', 'Wall6']); row(0, -33, 40, 324, 90, names, ['Wall5', '', 'Wall8', 'Wall1', 'Wall9']); row(3, 236, 318, -38, 180, names, ['', 'Wall6', 'Wall0', 'Wall9'])
    lampline(240, 312, 17.0, 0, 12); lampline(244, 306, 27.0, 0, 12); lampline(-24, 12, 231.1, -90, 9, True); lampline(-24, 14, 320.9, 90, 9, True); lampline(240, 312, -34.9, 180, 12, True)
    for x, z, q in ((268, 34, 0), (271, 34.4, 0), (268.2, 40.6, 0), (284, 33, 90), (284.4, 36.4, 90), (298, 39, 0)):
        P.put('Container', x, z, q, tint=['CarA', 'CarC', 'CarF', 'CarG', 'CarB', 'CarC'][int(x) % 6])
    P.put('Container', 268.1, 34.1, 0, WALK + 2.6, tint='CarG')
    P.put('Crane', 259, 38, 0); P.put('Crane', 306, 38, 0)
    for x, z, k in PIERS:
        for i in range(2):
            P.put('Pier', x, z + k * i * 10, 0 if k > 0 else 180)
        P.solids.append(dict(x=x, y=1, z=z + k * 20.2, sx=3.4, sy=2.6, sz=.4, r=0))
        for s in (-1, 1):
            P.solids.append(dict(x=x + s * 2.6, y=1, z=z + k * 2.5, sx=1.9, sy=2.6, sz=7, r=0))
    P.put('FishingBoat', 246, 57, 8, .1); P.put('FishingBoat', 254.6, 60, 176, .1); P.put('FishingBoat', 281, 62, 70, .1); P.put('NoteBuoy', 236, 78, 0, 0); P.put('NoteBuoy', 262, 84, 0, 0)
    for x, z, q in ((244, 16.2, 0), (278.6, 6, 0)):
        P.put('Tires', x + 2, z - 1, q)
    P.put('Crates', 262, 33, 20); P.put('Crates', 291, 30.8, 70); P.put('Barrel', 293, 31); P.put('Barrel', 293.8, 31.6); P.put('TrashCan', 266, 17); P.put('Graffiti', 248.95, 5, 90, 1.7); P.put('Graffiti', 303.05, 7, -90, 1.8); P.put('GasStation', 256, -11.5, 180) if False else P.put('Basket', 256, -7, 0)
    busstop(288.4, 17.3, 0, 'porto'); P.put('SignPorto', 211, 28.3, 90); P.put('SignPorto', 322.6, 47, 0); title('porto', 'Porto Ruggine', 276, 28.1)
    parked(('Van', 246, 18.75, 90), ('CarSedan', 300, 25.25, -90), ('Van', 279.2, -8, 180), ('CarCity', 232.8, -12, 0), ('CarSedan', 319.2, 2, 180), ('Scooter', 264, 18.4, 60))
    cans((262, 28.6), (240.4, -20), (290, -36.4), (271.4, 6), (322.4, 10), (250, 43))
    # ------------------------------------------------ Collefiore
    L, h = shop('pizzeria', 'Pizzeria', 'Pizzeria', -22, 238, 0)
    L.put('PizzaOven', -5.6, 6.9); L.put('Counter', -1.8, 6.1); L.act('venue', -1.8, 5.7); L.put('PizzaTable', -4.9, 2.6, 90); L.put('PizzaTable', 4.6, 2.4, 90); L.put('PizzaTable', 3.0, 5.4, 90); L.dock(-6.6)
    L.p.spots.append(dict(node=L.node(-1.8, 6.9), kind='clerk', place='pizzeria', r=L.yaw))
    L.spot(h, -1, 4.8, 0, 'queue'); L.spot(h, 1.1, 3.9, 90, 'bar'); L.spot(h, -2.6, 3.4, -90, 'bar')
    L.mount('backdoor', 5.6, 8.08, 0)
    L.goods(dict(slot=[(-6.35, 9.7 + i * 1.3, -90) for i in range(5)], blackjack=[(-2.3, 11.2), (2.2, 11.2)], baccarat=[(-2.3, 15.6), (2.2, 15.6)], bar=[(6.2, 14.6, 90)], sofa=[(6.6, 11.2, 90)], palm=[(-6.7, 17), (4.6, 17.1)]))
    for x in (-4, 3.5):
        L.light(x, 2.9, 3.5, 8, 9); L.light(x, 2.9, 11, 8, 10, 'FFB070'); L.light(x, 2.9, 15.4, 8, 10, 'FFB070')
    for x in (-4, 4):
        L.put('CafeSet', x, -1.0, 90); L.put('Umbrella', x + .5, -.95)
    P.put('BellTower', 33, 279.5, 180); P.put('Fountain', 22, 253, s=1.1)
    ring = [P.node(22 + 4.6 * m.cos(i * m.tau / 8), 253 + 4.6 * m.sin(i * m.tau / 8)) for i in range(8)]
    for i in range(8):
        P.link(ring[i], ring[(i + 1) % 8])
    P.link(P.attach(22, 236.1), ring[6]); P.link(P.attach(6.1, 253), ring[4]); P.link(P.attach(37.9, 253), ring[0])
    for x, z, q in ((14, 247, 45), (30, 247, -45), (14, 259, 135), (30, 259, -135)):
        P.put('ParkBench', x, z, q)
    for x, z in ((10, 264), (34, 264), (10, 243), (34, 243)):
        P.put('TreeC', x, z, r.uniform(0, 360)); P.put('Planter', x + (2.4 if x < 20 else -2.4), z)
    for i in range(3):
        P.put('MarketStall', 13.5 + i * 5.4, 267.6, 180)
    row(4, -36.8, -7, 283.3, 180, ['House4', 'House7', 'House2', 'House11'], ['', 'Wall7', 'Wall0', 'Wall3']); row(7, 7.4, 28, 283.3, 180, ['House7', 'House8'], ['', 'Wall0'])
    row(1, 224, 300, -52, -90, names, ['', 'Wall0', 'Wall3', '', 'Wall7']); row(5, 240, 300, 52, 90, names, ['Wall0', '', 'Wall7', 'Wall3']); row(6, -44, 46, 298.3, 0, names, ['', 'Wall0', '', 'Wall3']); row(8, -44, 36, 222, 180, ['House2', 'House11', 'House8', 'House10'], ['Wall7', '', 'Wall3', 'Wall0'])
    house('House10', -35, 262, 90, 'Wall0')
    lampline(-38, 38, 235.0, 0, 11); lampline(-36, 30, 225.1, 180, 11); lampline(240, 284, -48.9, -90, 11); lampline(240, 284, 48.9, 90, 11); lampline(-38, 38, 295.0, 0, 13)
    P.put('Clothesline', -5.5 - 24, 268, 0, 5.6) if False else None
    for x, z in ((-13, 235.4), (-31, 235.4), (12, 225.2), (-20, 225.2)):
        P.put('Planter', x, z)
    P.put('Bicycle', -12.4, 237.2, 90); P.put('Bicycle', 26, 235.4, 80); P.put('Mailbox', 7.4, 235.2)
    busstop(18, 225.3, 180, 'colle'); P.put('SignColle', 74, 236.2, -90); P.put('SignColle', 37.6, 204, 180); title('colle', 'Collefiore', 22, 236.1)
    parked(('CarCity', -32, 226.75, 90), ('CarClassic', 26, 233.25, -90), ('CarSedan', -3.2, 262, 0), ('Scooter', -16, 234, 60), ('Scooter', -17.4, 234, 60), ('CarCity', -40.8, 250, 0))
    cans((-10, 236), (12, 262), (31, 250), (-50.4, 262), (4, 296.6), (-30, 224.4))
    # ------------------------------------------------ Riva d'Oro
    L, h = shop('club', 'Club Luna Rossa', 'Club', 253, 238.6, 0, 2.4)
    L.put('DanceFloor', -4.7, 3.4); L.put('DjBooth', -4.7, 6.9); L.put('Bar', 3.6, 6.6); L.act('venue', 3.6, 5.6, reach=2); L.dock(-8.8)
    L.p.spots.append(dict(node=L.node(3.6, 7.35), kind='clerk', place='club', r=L.yaw))
    L.spot(h, -3.6, 3, 40, 'table'); L.spot(h, -5.8, 4, -60, 'table'); L.spot(h, 2.6, 5.1, 0, 'bar'); L.spot(h, 4.6, 5.1, 0, 'bar')
    L.mount('backdoor', 8, 8.08, 0)
    L.goods(dict(slot=[(-8.85, 9.6 + i * 1.3, -90) for i in range(6)], baccarat=[(-5, 12), (-5, 16.4)], dice=[(-.2, 11.4)], roulette=[(-.2, 15.6), (4.8, 12.6)], wheel=[(0, 20.7)], bar=[(5.4, 20.4)], sofa=[(9, 16.4, 90), (-5.4, 21)], chandelier=[(-2.4, 13.6), (3.4, 16.6)], jukebox=[(-9, 19.2, -90)]))
    for x, z, c in ((-5, 3.5, 'FF5FA8'), (4, 4, '7FD0FF'), (-5, 11, 'FFB070'), (3, 11, 'FFB070'), (-5, 17, 'FFB070'), (4, 18, 'FFB070')):
        L.light(x, 3.7, z, 10, 12, c)
    L, h = shop('palace', 'Fortuna Palace', 'Palace', 293, 241.4, 0, 3.6)
    L.put('WorkDesk', -13, 3, 90); L.act('venue', -12.6, 3, reach=2.4); L.dock(-9)
    L.p.spots.append(dict(node=L.node(-13.8, 3), kind='clerk', place='palace', r=L.yaw + 90 - 180)) if False else None
    L.goods(dict(slot=[(s * x, z, q) for s in (-1, 1) for x in (6.2, 7.5, 8.8) for z, q in ((13.4, 0), (14.4, 180))], wheel=[(0, 22.3)], bar=[(-9, 21.6)], statue=[(0, 11.5)], palm=[(-2.7, 1.5), (2.7, 1.5), (-13.6, 12), (13.6, 15)], aquarium=[(13.9, 19, 90)], sofa=[(8.6, 22.6)], chandelier=[(0, 7)]))
    L.goods(dict(blackjack=[(-7.6, 5.2), (-2.6, 5.2), (2.6, 5.2)], baccarat=[(-7.6, 11), (-2.6, 11)], roulette=[(3.6, 11), (3.6, 15.4)], dice=[(-4.6, 16)], bar=[(-9, 21.6)], sofa=[(7, 22.6), (-13.6, 16, -90)], chandelier=[(0, 8.4)], jukebox=[(13.6, 20.6, 90)]), 4.6)
    L.goods(dict(poker=[(-4.6, 8), (4.8, 8)], sofa=[(0, 22.6)], aquarium=[(9, 22.8)], chandelier=[(0, 14)]), 9.2)
    for k in range(3):
        for x in (-8, 0, 8):
            for z in (6, 16):
                L.light(x, k * 4.6 + 3.6, z, 11, 13, 'FFC98C')
    P.put('FerrisWheel', 262, 213.5, 0, s=.86)
    for x in (280, 293, 306):
        for y in (4, 11):
            P.lights.append(dict(x=x, y=y, z=236.5, range=16, power=34, color='FFC27A', night=1))
    for x, c in ((257, 'FF9AC4'), (267, '9AD8FF')):
        P.lights.append(dict(x=x, y=9, z=209, range=20, power=30, color=c, night=1))
    for i in range(7):
        P.put('Sunbed', 296 + i * 2.1, 209.6, 180)
    row(0, 243.2, 263.4, 283.3, 180, ['House9', 'House2'], ['Wall9', 'Wall8']); row(0, 277.4, 309, 283.3, 180, ['House1', 'House5', 'House0'], ['Wall9', '', 'Wall5'])
    row(3, 238, 300, 228, -90, ['House1', 'House5', 'House3', 'House9'], ['Wall9', 'Wall5', '', 'Wall8']); row(4, 226, 300, 324, 90, ['House3', 'House0', 'House9', 'House5', 'House6'], ['', 'Wall9', 'Wall5', 'Wall8']); row(1, 236, 318, 298.3, 0, ['House9', 'House5', 'House1', 'House3'], ['Wall9', '', 'Wall5'])
    lampline(240, 310, 225.1, 180, 10); lampline(240, 310, 235.0, 0, 14); lampline(240, 286, 231.1, -90, 11); lampline(242, 286, 320.9, 90, 11); lampline(240, 310, 295.0, 0, 13)
    for i in range(9):
        P.put('Palm', 243 + i * 8.2, 222.6, 0, s=2.1)
    for x in (279.4, 306.6):
        P.put('Palm', x, 238.6, 0, s=2); P.put('Fountain', x + (3.6 if x < 290 else -3.6), 238.9, s=.5)
    for x, z in ((276, 216), (284, 218), (244, 214)):
        P.put('CafeSet', x, z, 30); P.put('Umbrella', x + .6, z + .2)
    P.put('Kiosk', 279.6, 212, 180)
    P.put('Yacht', 281, 191, 184, .3); P.put('Yacht', 296.4, 189, 176, .3); P.put('Yacht', 238, 188, 80, .3)
    busstop(306, 225.3, 180, 'riva'); P.put('SignRiva', 211, 236.4, 90); P.put('SignRiva', 322.6, 204, 180); title('riva', 'Riva d\'Oro', 270, 224)
    parked(('CarSport', 242, 233.25, -90), ('CarClassic', 262, 233.25, -90), ('CarSport', 266.8, 262, 180), ('CarSport', 319.2, 256, 180), ('CarClassic', 239.2, 270, 0))
    cans((272, 224.4), (300, 212), (240.8, 262), (312, 236), (322.4, 270), (252, 296.4))
    # ------------------------------------------------ Borgo: cartelli e fermata
    P.put('SignBorgo', 74, 28.6, -90); P.put('SignBorgo', 37.4, 112, 0); title('borgo', 'Borgo Grotta', 14, 72.1)
    P.acts.append(dict(kind='bus', place='borgo', x=-20, y=1.2, z=17.1, reach=2.6))
    # ------------------------------------------------ campagna
    P.put('Lighthouse', 176, 128, 20, 0, 1.25)
    P.put('Windmill', 140, 258, 160, -.05, 1.2); P.put('Windmill', 188, -36, 10, -.05, 1.1)
    P.put('Barn', 98, -44, 0, -.05); P.put('Barn', -38, 150, 180 - 40, -.05); P.put('Barn', 196, 292, 180, -.05)
    for i in range(7):
        P.put('VineRow', 142, -44 + i * 7, 0, -.05); P.put('VineRow', 12, 122 + i * 5.6, 0, -.05)
        P.put('VineRow', 92, 246 + i * 8, 0, -.05); P.put('VineRow', 114, 246 + i * 8, 0, -.05)
    for x, z in ((86, -20), (94, -10), (108, -26), (112, -6), (174, -12), (184, -4), (198, -18), (140, 288), (158, 280), (152, 262), (184, 270), (-52, 126), (-40, 122), (-26, 134), (-48, 138)):
        P.put('HayBale', x, z, r.uniform(0, 180), -.04)
    for x in range(82, 206, 13):
        P.put('Fence', x, 13, 0, -.03)
        P.put('Fence', x, 239, 0, -.03) if not 72 < x < 80 else None
    for z in range(120, 200, 13):
        P.put('Fence', 53.4, z, 90, -.03) if z > 124 else None; P.put('Fence', 35, z, 90, -.03)
    for x, z, s in ((62, 150, 1), (66, 182, .9), (150, 312, 1.2), (110, 311, 1), (-50, 186, 1.2), (-18, 184, 1.1), (6, 190, .8), (212, -50, .9), (336, 90, .8), (334, 130, .9), (336, 170, .8), (74, 306, 1)):
        P.put('Hill', x, z, r.uniform(0, 360), -.03, s)
    trees = ['TreeA', 'TreeB', 'TreeC', 'PineA', 'PineB', 'Cypress']
    from props import BOUND as W
    shore = SHORE

    def free(x, z, pad=3.):
        if x < W[0] + 3 or x > W[2] - 3 or z < W[1] + 3 or z > W[3] - 3:
            return False
        if any(a - pad < x < b + pad and c - pad < z < d + pad for a, c, b, d in PADS):
            return False
        if -74 < x < 74 and z < 112 or any(T['out'][0] - 3 < x < T['out'][2] and T['out'][1] - 3 < z < T['out'][3] for T in TOWNS.values()):
            return False
        a, c, b, d = RING
        if (abs(z - c) < 9 or abs(z - d) < 9) and a - 9 < x < b + 9 or (abs(x - a) < 9 or abs(x - b) < 9) and c - 9 < z < d + 9:
            return False
        if ((x - 190) / 112) ** 6 + ((z - 126) / 85) ** 6 < 1:
            return False
        return all((x - i['x']) ** 2 + (z - i['z']) ** 2 > (16 if i['m'] in ('Hill', 'Barn', 'Windmill', 'VineRow') else 4.2) ** 2 for i in P.items if i['m'] not in ('Ground', 'Country', 'Mountains', 'Forest'))
    n = 0
    for _ in range(6000):
        x, z = r.uniform(W[0], W[2]), r.uniform(W[1], W[3])
        if free(x, z):
            P.put(r.choice(trees), x, z, r.uniform(0, 360), -.04, r.uniform(.8, 1.25))
            n += 1
            if n >= 230:
                break
    for i in range(0, 280, 7):
        x, z = shore[i]
        if x < 226 or 66 < z < 186:
            P.put(['RockA', 'Bush', 'RockB', 'Bush'][i // 7 % 4], 190 + (x - 190) * 1.018, 126 + (z - 126) * 1.024, r.uniform(0, 360), -.05, r.uniform(.6, 1.1))
    for x, z, q in ((120, 31, 15), (190, 14.5 + 14, 190), (52, 118, 100), (308, 120, -80)):
        P.put('Billboard', x, z, q, -.05)
    # riva: muretto invisibile, con un varco per ogni pontile
    for (x0, z0), (x1, z1) in zip(shore, shore[1:] + shore[:1]):
        x, z = (x0 + x1) / 2, (z0 + z1) / 2
        if any(abs(x - a) < 3 and abs(z - b) < 12 for a, b, _ in PIERS):
            continue
        P.solids.append(dict(x=round(x, 2), y=1, z=round(z, 2), sx=round(m.hypot(x1 - x0, z1 - z0) + .4, 2), sy=2.6, sz=.5, r=round(-m.degrees(m.atan2(z1 - z0, x1 - x0)), 2)))
