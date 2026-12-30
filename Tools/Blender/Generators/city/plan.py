"""Planimetria: terreno, lotti, arredi, collisioni, percorsi. Unita' in metri, assi Unity."""
import math as m, random
import numpy as np
from kit import Mesh, rounded
from props import BOUND, hump, height

ROAD = 4.5
XL, XR, ZS, ZM, ZN = -44, 44, -30, 22, 66
WALK = .14
# mondo: due zone compatte ai lati di un canale, unite da un ponte (z=22) e da una galleria (z=66)
WORLD = (-80, -66, 278, 118)
RING = (44, 22, 150, 66)
RIVER = (72, 130, -58, 47.5)
TOWNS = {'riva': dict(x=(150, 194, 238), z=(-30, 22, 66), out=(130, -58, 274, 110), exits=('W1', 'W2'))}


def blocks(T):
    return [(a + ROAD, c + ROAD, b - ROAD, d - ROAD) for a, b in zip(T['x'], T['x'][1:]) for c, d in zip(T['z'], T['z'][1:])]


def outside(T):
    """Marciapiedi esterni, interrotti dove escono le strade."""
    a, c, z0, z1 = T['x'][0] - ROAD, T['x'][-1] + ROAD, T['z'][0] - ROAD, T['z'][-1] + ROAD
    o0, p0, o1, p1 = T['out']
    out = [(a, p0, c, z0), (a, z1, c, p1), (c, p0, o1, p1)]
    cut = [p0] + [q for e in T['exits'] for q in (T['z'][int(e[1])] - ROAD, T['z'][int(e[1])] + ROAD)] + [p1]
    return out + [(o0, cut[i], a, cut[i + 1]) for i in range(0, len(cut), 2)]


BLOCKS = {'SW': (-39.5, -25.5, -5, 17.5), 'SE': (5, -25.5, 39.5, 17.5), 'NW': (-39.5, 26.5, -4.5, 61.5), 'NE': (4.5, 26.5, 39.5, 61.5)}

PIERS = ((72, -12, 1), (130, -20, -1))  # x, z, verso
BORGO_OUT = [(-72, -58, -48.5, 110), (-48.5, -58, 72, -34.5), (48.5, -34.5, 72, 17.5), (48.5, 26.5, 72, 61.5), (48.5, 70.5, 72, 110), (-48.5, 70.5, 48.5, 110)]
PADS = list(BLOCKS.values()) + BORGO_OUT + [q for T in TOWNS.values() for q in blocks(T) + outside(T)]


def signals():
    """Un semaforo per ogni ingresso dei quattro incroci: r = direzione di marcia, (lx, lz) = arresto a centro strada."""
    out = []
    for k, (x, z, arms) in enumerate(((XL, ZM, 'NSE'), (0, ZM, 'WEN'), (XR, ZM, 'NSWE'), (0, ZN, 'WES'), (XR, ZN, 'WSE'), (150, 22, 'WENS'), (194, 22, 'WENS'), (238, 22, 'WNS'), (150, 66, 'WES'), (194, 66, 'WES'), (194, -30, 'WEN'))):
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
    M.solid((99, -.5, 26), (380, 1, 200))
    g = WALK + .012
    for a, c, b, d in ((-35.5, 44.5, -8.5, 57.5), (-25.5, -11, -14, 3.2), (14, -11, 25.5, 3.2), (-65.8, -52, -53.6, 108), (53.6, -52, 66, 12), (53.6, 32, 66, 60), (53.6, 73, 71, 108), (-52, -57, 52, -39.5), (-52, 86, -20, 108), (20, 86, 52, 108)):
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
    zebra(50.1, ZM, 'z'); zebra(50.1, ZN, 'z')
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
    """Fuori da Borgo Grotta: prati, canale, seconda zona."""
    M = Mesh('Country')
    xs, zs = [WORLD[0], -72, -20, 30, 72, 101, 130, 180, 230, 274, WORLD[2]], [WORLD[1], -58, 0, 47.5, 80, 110, WORLD[3]]
    for a, b in zip(xs, xs[1:]):
        for c, d in zip(zs, zs[1:]):
            if a >= 72 and b <= 130 and d <= 47.5 or a >= -72 and b <= 72 and c >= -58 and d <= 110 or a >= 130 and b <= 274 and c >= -58 and d <= 110:
                continue
            M.sheet([[(a, -.03, c), (b, -.03, c)], [(a, -.03, d), (b, -.03, d)]], 'Grass', False)
    # canale: acqua un metro e mezzo piu' in basso, argini in pietra, ringhiera, cascata in fondo
    x0, x1, z0, z1 = RIVER
    M.sheet([[(x0 + (x1 - x0) * i / 12, -1.5, z0 - 4 + (z1 - z0 + 4) * j / 20) for i in range(13)] for j in range(21)], 'Lake', True)
    for s, x in ((1, x0), (-1, x1)):
        M.box((x + s * .3, -1.2, (z0 + z1) / 2), (.7, 2.7, z1 - z0), 'Stone', .05)
        M.box((x + s * .3, .2, (z0 + z1) / 2), (.9, .14, z1 - z0), 'StoneDark', .03) if False else None
        z = z0 + 4
        while z < z1 - 1:
            if not 15.4 < z < 28.6 and not any(abs(z - p[1]) < 2.2 and p[2] == s for p in PIERS):
                M.cyl((x - s * .25, .1, z), (x - s * .25, 1.12, z), .045, 'Iron', n=8)
                e = z + 2
                if e < z1 - 1 and not 15.4 < e < 28.6 and not any(abs(e - p[1]) < 2.2 and p[2] == s for p in PIERS):
                    for y in (.62, 1.1):
                        M.cyl((x - s * .25, y, z), (x - s * .25, y, e), .03, 'Iron', n=7)
            z += 2
    r = random.Random(5)
    for i in range(46):
        a, c = r.uniform(76, 126), r.uniform(-46, 44)
        q = r.uniform(.8, 2.2)
        M.box((a, -1.485, c), (q, .012, .09), 'Foam')
    g = [[(x, height(x, BOUND[1] - d, d) + .45 + .2 * m.sin(x * 3 + d), BOUND[1] - d) for x in np.linspace(97, 105, 9)] for d in (14, 11, 8.5, 6.5, 5, 3.5, 2.4, 1.5, .8, .2)]
    g += [[(x, -1.45, BOUND[1] + .8) for x in np.linspace(96.4, 105.6, 9)]]
    M.sheet(g, 'Foam', True); M.sheet(g, 'Foam', True, flip=True)
    for i in range(14):
        M.ball((97 + i * .62, -1.45, BOUND[1] + 1.4 + .5 * m.sin(i * 2)), (.7, .3, .6), 'Foam', 10, 6)
    M.box((101, -.09, 66), (63, .18, 9), 'Asphalt')
    T = TOWNS['riva']
    M.sheet([[(130, 0, -35), (243, 0, -35)], [(130, 0, 71), (243, 0, 71)]], 'Asphalt', False)
    for a, c, b, d in blocks(T):
        M.prism(rounded(a, c, b, d, 2.6, 8), -.1, WALK - .012, 'Curb')
        M.prism(rounded(a + .2, c + .2, b - .2, d - .2, 2.4, 8), -.1, WALK, 'Paving')
        M.solid(((a + b) / 2, 0, (c + d) / 2), (b - a, WALK * 2, d - c))
    for a, c, b, d in outside(T):
        M.box(((a + b) / 2, .01, (c + d) / 2), (b - a, .24, d - c), 'Curb')
        M.box(((a + b) / 2, .02, (c + d) / 2), (b - a - .36, .24, d - c - .36), 'Paving')
        M.solid(((a + b) / 2, 0, (c + d) / 2), (b - a, WALK * 2, d - c))
    g = WALK + .012
    for a, c, b, d in ((134, -56, 141.8, 14), (134, 30, 141.8, 58), (134, 74, 142, 108), (246, -56, 273, 109), (143, -57, 240, -40), (143, 90, 170, 109), (218, 90, 244, 109), (158, 53.4, 187, 58.6), (158, -13, 163.6, 12), (180.6, -13, 187, 8)):
        M.prism(rounded(a, c, b, d, 1.2, 5), .02, g, 'Grass')
    M.prism(rounded(175, 71.5, 213, 82, 1, 4), .03, g + .004, 'Cobble')

    def paint(x, z, sx, sz):
        M.box((x, .006, z), (sx, .006, sz), 'Line')
    X, Z = T['x'], T['z']
    for z in Z:
        for i in range(40):
            x = X[0] + 1 + i * 2.2
            if x < X[-1] and min(abs(x - q) for q in X) > 9:
                paint(x, z, 1.3, .12)
    for x in X:
        for i in range(44):
            z = Z[0] + 1 + i * 2.2
            if z < Z[-1] and min(abs(z - q) for q in Z) > 9:
                paint(x, z, .12, 1.3)
    for x in (136, 141):
        for z in (22, 66):
            paint(x, z, 1.3, .12)
    done = set()
    for a, c, b, d in blocks(T):
        for i in range(9):
            k = -3.8 + i * .95
            for x in (a + 1.6, b - 1.6):
                for z in (c - 4.5, d + 4.5):
                    paint(x, z + k, 2.4, .5) if (x, z, i) not in done else None
                    done.add((x, z, i))
            for z in (c + 1.6, d - 1.6):
                for x in (a - 4.5, b + 4.5):
                    paint(x + k, z, .5, 2.4) if (z, x, i, 0) not in done else None
                    done.add((z, x, i, 0))
    for s in signals():
        if s['cross'] >= 5:
            h = m.radians(s['r'])
            sx, sz = m.sin(h), m.cos(h)
            M.box((s['lx'] + sz * 2.2, .006, s['lz'] - sx * 2.2), (3.9 if abs(sz) > .5 else .38, .006, .38 if abs(sz) > .5 else 3.9), 'Line')
    return M


class Plan:
    def __init__(self, models):
        self.models = models
        self.owner = []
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
            self.owner.append(len(self.items) - 1)
            self.solids.append(dict(x=round(X, 3), y=round(y + b * s, 3), z=round(Z, 3), sx=round(sx * s, 3), sy=round(sy * s, 3), sz=round(sz * s, 3), r=t))

    SOFT = ('Tree', 'Pine', 'Cypress', 'Bush', 'Planter', 'Lamp1', 'Lamp2', 'TrashCan', 'Crates', 'Barrel', 'Rock', 'Hydrant', 'Mailbox', 'ParkBench', 'CafeSet', 'Umbrella', 'Bicycle', 'Hedge', 'Tires', 'BoxStack', 'Container', 'Fence', 'Sunbed', 'Palm', 'PlantPot', 'Pole', 'PhoneBox', 'Billboard', 'HayBale', 'Basket', 'Kiosk', 'MarketStall', 'Clothesline', 'Ivy', 'SlotCrate', 'Fountain')

    def prune(self):
        """Un arredo che entra in un muro, in un altro arredo o in un'auto parcheggiata viene tolto."""
        def rect(s, pad=0.):
            a = m.radians(s['r'])
            c, k = m.cos(a), m.sin(a)
            return [(s['x'] + u * c + v * k, s['z'] - u * k + v * c) for u, v in ((-s['sx'] / 2 - pad, -s['sz'] / 2 - pad), (s['sx'] / 2 + pad, -s['sz'] / 2 - pad), (s['sx'] / 2 + pad, s['sz'] / 2 + pad), (-s['sx'] / 2 - pad, s['sz'] / 2 + pad))]

        def cross(p, q):
            for A, B in ((p, q), (q, p)):
                for i in range(4):
                    ex, ez = A[(i + 1) % 4][0] - A[i][0], A[(i + 1) % 4][1] - A[i][1]
                    n = (-ez, ex)
                    u, v = [w[0] * n[0] + w[1] * n[1] for w in A], [w[0] * n[0] + w[1] * n[1] for w in B]
                    if max(u) <= min(v) + .02 or max(v) <= min(u) + .02:
                        return False
            return True
        flat = lambda s: s['y'] + s['sy'] / 2 < .35
        soft = lambda i: self.items[i]['m'].startswith(self.SOFT)
        kept, gone = [], set()
        order = sorted(range(len(self.solids)), key=lambda k: (self.owner[k] < 0 or soft(self.owner[k]), k))
        for p in self.parked:
            kept.append((-2, rect(dict(x=p['x'], z=p['z'], sx=1.95, sz=4.4, r=p['r']), .1), 0, 2))
        # niente arredi sui percorsi dei passanti
        ends = {s['node'] for s in self.spots}
        near = {}
        for a, b in self.edges:
            A, B = self.nodes[a], self.nodes[b]
            L = m.hypot(A['x'] - B['x'], A['z'] - B['z'])
            for i in range(int(L / .3) + 1):
                t = min(1, i * .3 / (L or 1))
                if b in ends and (1 - t) * L < .7 or a in ends and t * L < .7:
                    continue
                x, z = A['x'] + (B['x'] - A['x']) * t, A['z'] + (B['z'] - A['z']) * t
                near.setdefault((int(x // 3), int(z // 3)), []).append((x, z))
        for s, o in zip(self.solids, self.owner):
            if o < 0 or flat(s) or not soft(o) or s['y'] - s['sy'] / 2 > 1.6:
                continue
            a = m.radians(s['r'])
            c, k = m.cos(a), m.sin(a)
            for i in range(-1, 2):
                for j in range(-1, 2):
                    for x, z in near.get((int(s['x'] // 3) + i, int(s['z'] // 3) + j), ()):
                        dx, dz = x - s['x'], z - s['z']
                        if abs(dx * c - dz * k) < s['sx'] / 2 + .27 and abs(dx * k + dz * c) < s['sz'] / 2 + .27:
                            gone.add(o)
        clash = []
        for k in order:
            s, i = self.solids[k], self.owner[k]
            if i < 0 or flat(s) or i in gone or self.items[i]['m'] in ('Ground', 'Country', 'Bridge', 'Tunnel', 'Cave'):
                if i >= 0 and self.items[i]['m'] in ('Bridge', 'Tunnel', 'Cave') and not flat(s) and s['sy'] > 1.2:
                    kept.append((i, rect(s), s['y'] - s['sy'] / 2, s['y'] + s['sy'] / 2))
                continue
            q, lo, hi = rect(s), s['y'] - s['sy'] / 2, s['y'] + s['sy'] / 2
            for j, w, a, b in kept:
                if j != i and a < hi - .05 and b > lo + .05 and abs(w[0][0] - q[0][0]) < 40 and cross(q, w):
                    if soft(i):
                        gone.add(i)
                    else:
                        clash.append((self.items[i]['m'], round(s['x'], 1), round(s['z'], 1), self.items[j]['m'] if j >= 0 else 'auto'))
                    break
            else:
                kept.append((i, q, lo, hi))
        keep = [i for i in range(len(self.items)) if i not in gone]
        self.items = [self.items[i] for i in keep]
        self.solids = [s for s, o in zip(self.solids, self.owner) if o not in gone]
        return len(gone), sorted(set(clash))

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
    P.put('Bridge', 0, 0, y=0); P.put('Tunnel', 0, 0, y=0)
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
        P.ring((T['x'][0] - ROAD - e, T['z'][0] - ROAD - e, T['x'][2] + ROAD + e, T['z'][-1] + ROAD + e))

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
    L.put('Shelf', 2.9, 3.0, 90); L.put('Shelf', 1.25, 4.5, 90); L.put('Fridge', 3.85, 5.9, 0); L.put('Fridge', -3.9, 3.2, -90)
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
    P.put('CasinoRoyal', 194, 80, 0)
    L = Local(P, 194, 80, 0, 'royal')
    P.places.append(dict(id='royal', title='Casinò Royal', x=194, z=80.25, r=0, w=4.4, cx=194, cz=90))
    a = P.attach(194, 72.1)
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
        P.put('Palm', 194 + s * 10.5, 74.2, s=2.2); P.put('Palm', 194 + s * 14.5, 74.2, s=2); P.put('Fountain', 194 + s * 15.6, 76.8, s=.62)
    house('House5', -27.6, 74.3, 0); house('House3', -40, 74.3, 0, 'Wall6'); house('House8', -15.6, 74.3, 0); house('House2', 14.6, 74.3, 0); house('House6', 26, 74.3, 0); house('House9', 37.5, 74.3, 0, 'Wall8')
    # --- cornice ovest, est, sud
    for n, z, t in (('House7', -16, ''), ('House2', -5.8, ''), ('Police', 6.6, ''), ('House8', 20.5, ''), ('House6', 31, ''), ('House10', 41.5, ''), ('House9', 52, ''), ('House4', 63.5, '')):
        house(n, -52, z, -90, t)
    for n, z, t in (('House11', -17, ''), ('House8', -7, 'Wall3'), ('House0', 3.5, 'Wall5'), ('House12', 13, ''), ('House1', 33.4, ''), ('House7', 43.6, 'Wall1'), ('House2', 53.4, 'Wall7'), ('House0', 78, 'Wall2')):
        house(n, 52, z, 90, t)
    for n, x, t in (('House10', -43, 'Wall4'), ('House11', -32, 'Wall2'), ('House2', -20.5, 'Wall1'), ('House7', 18, 'Wall0'), ('House10', 30, ''), ('House9', 41, 'Wall6')):
        house(n, x, -38, 180, t)
    # --- isolato del vicolo
    for n, x, t in (('House8', -31, 'Wall0'), ('House10', -20.8, 'Wall5'), ('House9', -11, 'Wall3'), ('House4', 11.5, ''), ('House11', 22.5, ''), ('House6', 32, '')):
        house(n, x, -22, 0, t)
    house('House2', -36, -5, 90, 'Wall9'); house('House8', 36, -5, -90, 'Wall1')
    botteghe(P, shop)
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
    P.put('Ivy', -5.47, 6, -90);
    P.put('CafeSet', 4.35, -1.4, 80); P.put('Barrel', -4.7, 3.2); P.put('Barrel', -4.75, 2.45); P.put('Planter', -4.7, -4.1); P.put('Planter', 4.7, -4.2); P.put('Crates', 4.6, -9.8, 95); P.put('Hydrant', -3.75, 9.2); P.put('Lamp1', -3.75, -5.2); P.put('Lamp1', 3.75, 4.6); P.put('TrashCan', 4.7, 5.1); 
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
    for n, x, z, q in (('Mailbox', -25, 16.9, 0), ('Hydrant', 24, 17.0, 0), ('PhoneBox', 27.6, 27.12, 180), ('TrashCan', 12.2, 27, 0), ('TrashCan', -21.5, 17, 0), ('TrashCan', 34.6, 17, 0), ('BusStop', -20, 17.9 - .8, 0), ('MarketStall', 5.6 + 1.6, 40.5 - 6.5, 90) if False else ('Hydrant', -36, 27, 0), ('TrashCan', -22, 60.9, 0), ('Billboard', 60, 80, 20), ('Billboard', -45, -42, 200), ('Mailbox', 30, 60.9, 0)):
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
    def lot(x, z, yaw, cars):
        P.put('ParkingLot', x, z, yaw)
        q = m.radians(yaw)
        for i, n in enumerate(cars):
            if n:
                u = -7 + i * 2.8
                P.parked.append(dict(m=n, x=round(x + u * m.cos(q), 2), y=WALK, z=round(z - u * m.sin(q), 2), r=yaw + (180 if i % 3 == 1 else 0)))
    lot(-60.8, 86, 90, ('CarPolice', 'CarPolice', None, 'CarSedan', 'CarClassic', None))
    lot(60.4, 92, 90, ('CarCity', None, 'Pickup', 'CarSedan', None, 'CarCity'))
    lot(172.5, 56.6, 0, ('CarSport', 'CarClassic', None, 'CarSport', None, 'CarSedan'))
    lot(216, -8, 0, ('Van', None, 'Pickup', 'CarTaxi', None, 'CarCity'))
    for x, z, q in ((-9, 17, 60), (-10.2, 17, 60), (163, 27.2, 80)):
        P.parked.append(dict(m='Scooter', x=x, y=WALK, z=z, r=q))
    # lattine: primo gruzzolo
    for x, z in ((-3.6, 3.2), (3.4, -5.6), (-1.8, -9.3), (3.1, 8.4), (-4, -20), (1.6, -18), (-2.5, 14.8), (-12, 16.4), (12, 28.8), (-9.5, -36.6), (7, -24.4), (-24, 53.6), (-19.2, 47.4), (33, 58), (-36.8, 30), (36.8, 9), (-51, -9), (51, 13), (21, 72.4), (-20, 72.6)):
        P.cans.append(dict(x=x, y=0 if abs(x) < 5 and -26 < z < 17 else WALK, z=z))
    towns(P, house, shop)
    # i marciapiedi delle due zone si parlano attraverso il ponte e la galleria
    for z, w in ((22, 27.3), (66, 71.25)):
        prev = P.attach(50.1, w)
        for x in (73, 86, 101, 116, 129):
            q = P.node(x, w, 0)
            P.link(prev, q)
            prev = q
        P.link(prev, P.attach(143.9, w))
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
        P.owner.append(-1); P.solids.append(dict(x=x, y=20, z=z, sx=a, sy=60, sz=b, r=0))
    n, clash = P.prune()
    print('POTATI', n, 'SCONTRI', clash)
    return P


def lanes():
    """Anelli di marcia, corsia destra, campionati ogni 1,5 m."""
    out = []
    rects = [(XL, ZS, XR, ZN), (XL, ZS, XR, ZM), (XL, ZM, 0, ZN), (0, ZM, XR, ZN), RING]
    (x0, xm, x1), (z0, zm, z1) = TOWNS['riva']['x'], TOWNS['riva']['z']
    rects += [(x0, z0, x1, z1), (x0, z0, x1, zm), (x0, zm, xm, z1), (xm, zm, x1, z1)]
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



def botteghe(P, shop):
    """Le quattro botteghe del vicolo: si entra in tutte."""
    def open_(id, title, model, x, z, yaw):
        L, h = shop(id, title, model, x, z, yaw)
        L.light(0, 2.9, 2.4, 7, 9); L.light(0, 2.9, 5.6, 7, 9)
        return L, h
    L, h = open_('osteria', 'Osteria', 'Osteria', -5.5, 0, -90)
    L.put('Bar', -1.5, 5.3); L.act('osteria', -1.5, 4.8); L.p.spots.append(dict(node=L.node(-1.5, 6.1), kind='clerk', place='osteria', r=L.yaw)); L.spot(h, -1.9, 4.0, 0, 'bar'); L.spot(h, -.7, 4.0, 0, 'bar')
    L, h = open_('lotto', 'Lotto e tabacchi', 'Lotto', -5.5, -8, -90)
    L.put('Counter', -1.4, 5.3); L.act('lotto', -1.4, 4.9); L.p.spots.append(dict(node=L.node(-1.4, 6.1), kind='clerk', place='lotto', r=L.yaw)); L.spot(h, -.9, 4.1, 0, 'queue')
    L, h = open_('robi', 'Robivecchi', 'Robi', 5.5, 0, 90)
    L.put('Counter', 1.2, 5.3); L.act('robi', 1.2, 4.9); L.p.spots.append(dict(node=L.node(1.2, 6.1), kind='clerk', place='robi', r=L.yaw)); L.spot(h, .9, 4.1, 0, 'queue')
    L, h = open_('farmacia', 'Farmacia', 'Farmacia', 5.5, -8, 90)
    L.put('Counter', -1, 5.2); L.act('farmacia', -1, 4.8); L.p.spots.append(dict(node=L.node(-1, 6.0), kind='clerk', place='farmacia', r=L.yaw)); L.spot(h, -.6, 4.0, 0, 'queue')


# arredo degli interni: (modello, x, z, rotazione, quota, scala), nel sistema del locale
INSIDE = dict(
    market=[('WallShelf', -3.3, 7.5, 0, 1.05), ('WallShelf', -1.2, 7.5, 0, 1.05), ('Vending', 4.2, 1.4, 90), ('BreadShelf', -4.1, 1.3, -90), ('GumStand', -1.6, .95), ('BoxStack', -4.2, 6.9, 0, 0, .8), ('WallClock', .9, 7.55, 0, 2.7), ('OpenSign', -3, .5, 0, 2.95), ('Rug', 0, 1.7, 0, .02, .7), ('PaintingB', 4.62, 3.6, 90, 1.9)],
    cafe=[('WineRack', -1.8, 7.36, 0, 0, .95), ('PaintingA', 4.86, 3.7, 90, 1.8), ('PaintingB', -4.86, 3.4, -90, 1.8), ('PlantPot', 4.6, 1.0), ('PlantPot', -4.6, 6.9), ('CoatStand', 1.7, 7.0), ('WallClock', 1.0, 7.55, 0, 2.6), ('Rug', -3.0, 3.1, 0, .02), ('StringLights', 0, 4.2, 0, 3.35), ('OpenSign', 3.2, .5, 0, 2.95), ('GumStand', -4.6, 4.9)],
    pawn=[('Showcase', -2.4, 3.4, 90), ('GumStand', 2.0, 4.6), ('OldStuff', -4.0, 1.3), ('OldStuff', 3.1, 1.3), ('WallShelf', -2.8, 9.6, 0, 1.05), ('WallShelf', -.4, 9.6, 0, 1.05), ('PaintingA', -4.86, 6.6, -90, 1.8), ('PaintingB', 4.86, 6.2, 90, 1.8), ('WallClock', 1.6, 9.6, 0, 2.6), ('Rug', 0, 3.4, 0, .02), ('Jukebox', 4.3, 8.0, 90), ('CoatStand', -4.4, 8.8), ('OpenSign', -3, .5, 0, 2.95)],
    fashion=[('MirrorStand', -4.4, 6.5, -90), ('MirrorStand', 4.45, 5.9, 90), ('ShoeWall', .7, 9.55), ('DisplayTable', -.5, 6.5), ('Rug', 0, 2.6, 0, .02), ('PlantPot', 4.3, 9.0), ('PlantPot', -4.4, 8.9), ('WallClock', 3.3, 9.6, 0, 2.6), ('PaintingB', -4.62, 3.4, -90, 2.2), ('OpenSign', 3, .5, 0, 2.95), ('StringLights', 0, 5.2, 0, 3.35)],
    jewel=[('GumStand', 3.2, 6.6), ('PaintingA', -3.6, 5.2, -90, 1.8), ('PaintingB', 3.6, 5.2, 90, 1.8), ('Rug', 0, 3.0, 0, .02), ('PlantPot', -3.3, 1.0), ('PlantPot', 3.3, 1.0), ('Chandelier', 0, 3.3, 0, 3.45, .7), ('MirrorStand', -2.9, 9.2), ('WallClock', 0, 9.6, 0, 2.6), ('Sofa', -.6, 9.0, 0, 0, .8)],
    cars=[('PlantPot', -7.7, 1.1), ('PlantPot', 7.7, 1.1), ('PaintingA', -3.2, 11.55, 0, 2), ('PaintingB', -1.6, 11.55, 0, 2), ('Vending', 1.0, 11.1), ('Sofa', 3.6, 10.9), ('WallClock', -5.4, 11.55, 0, 2.9), ('Rug', 0, 6, 90, .02, 1.3), ('Tires', -7.4, 8.4), ('CoatStand', -7.6, 10.9)],
    laundry=[('Vending', 5.1, 5.6, 90), ('BoxStack', -5.1, 6.7, 0, 0, .8), ('WallClock', .4, 7.92, 0, 2.7), ('PaintingB', 2.0, 7.92, 0, 1.9), ('PlantPot', -5.1, .95), ('PlantPot', 5.1, .95), ('WallShelf', -2.2, 7.9, 0, 1.1), ('OpenSign', -3.2, .5, 0, 2.95), ('Rug', 0, 2.4, 0, .02)],
    garage=[('BoxStack', 5.7, 5.0, 90), ('Vending', -6.25, 1.3, -90), ('WallClock', 1.6, 7.92, 0, 3.1), ('WallShelf', .9, 7.9, 0, 1.3), ('Tires', 3.2, 1.6, 90, 0, .9), ('PaintingA', 6.62, 2.9, 90, 2), ('Barrel', -6.3, 5.4), ('Barrel', -6.3, 6.1)],
    pizzeria=[('WineRack', 2.4, 7.62), ('PaintingA', -7.1, 4.3, -90, 1.9), ('PaintingB', 7.1, 4.6, 90, 1.9), ('PlantPot', 6.8, 1.0), ('PlantPot', -6.8, 1.0), ('StringLights', 0, 4.4, 0, 3.35, 1.3), ('CoatStand', 6.7, 6.4), ('WallClock', .3, 7.92, 0, 2.7), ('OpenSign', -4, .5, 0, 2.95), ('Rug', 0, 1.9, 0, .02)],
    gym=[('WallClock', .3, 6.92, 0, 3.3), ('Vending', 9.2, 6.0, 90), ('Posters', -1.9, 6.9, 0, 2.2), ('MirrorStand', 9.4, 1.1, 90), ('LaundryBench', 6.0, 6.3), ('PlantPot', -9.1, 1.1), ('PunchBag', 7.7, 4.9, 0, .9), ('WallShelf', 3, 6.9, 0, 1.4)],
    club=[('Sofa', 9.2, 3.4, 90), ('Sofa', 9.2, 5.6, 90), ('PlantPot', 9.0, 1.2), ('PlantPot', -9.0, 1.2), ('StringLights', -4.7, 3.4, 0, 4.2), ('StringLights', 4.7, 3.4, 0, 4.2), ('PaintingB', 9.62, 7.2, 90, 2.2)],
    osteria=[('WineRack', -1.5, 7.36, 0, 0, .95), ('PizzaTable', 2.5, 2.4, 90), ('PizzaTable', 2.5, 4.9, 90), ('PaintingA', 3.6, 3.6, 90, 1.9), ('PaintingB', -3.6, 2.6, -90, 1.9), ('PlantPot', -3.3, 1.0), ('StringLights', 0, 3.6, 0, 3.35, .9), ('CoatStand', 3.2, 7.2), ('OpenSign', 2.2, .5, 0, 2.95), ('WallClock', .4, 7.6, 0, 2.7)],
    lotto=[('CafeSet', 1.7, 3.3, 30), ('LottoWheel', 2.4, 5.9, 0), ('WallShelf', -2.4, 7.55, 0, 1.05), ('WallShelf', -.4, 7.55, 0, 1.05), ('Vending', 3.25, 1.5, 90), ('SlotMachine', -3.15, 2.0, -90), ('SlotMachine', -3.15, 3.3, -90), ('Posters', 2.1, 7.55, 0, 2.4), ('GumStand', -1.5, .95), ('OpenSign', 2.2, .5, 0, 2.95), ('WallClock', 3.62, 4.2, 90, 2.5)],
    robi=[('BoxStack', -1.5, 5.6, 0, 0, .8), ('DisplayTable', 2.2, 7.0 - .1, 0, 0, .7), ('OldStuff', -3.1, 1.5), ('OldStuff', -3.1, 6.8), ('WallShelf', -.6, 7.55, 0, 1.05), ('WallShelf', 1.6, 7.55, 0, 1.05), ('PaintingA', -3.6, 3.4, -90, 1.8), ('PaintingB', -3.6, 4.8, -90, 1.8), ('Jukebox', 3.1, 2.0, 90), ('Bicycle', -2.9, 4.2, 4, .02), ('Rug', .4, 2.6, 0, .02, .8), ('WallClock', 3.62, 4.6, 90, 2.3), ('MirrorStand', 3.3, 3.5, 90)],
    farmacia=[('DisplayTable', 1.9, 3.6, 90, 0, .8), ('GumStand', 1.6, 5.5), ('MedShelf', -2.2, 7.45), ('MedShelf', .3, 7.45), ('MedShelf', 3.45, 3.6, 90), ('MedShelf', -3.45, 2.6, -90), ('PlantPot', 3.0, 7.0), ('LaundryBench', 2.4, 1.2, 0, 0, .7), ('OpenSign', 2.2, .5, 0, 2.95), ('WallClock', 2.2, 7.6, 0, 2.7), ('PlantPot', -3.2, 1.0)],
    barber=[('BarberMirror', -3.95, 2.5, -90), ('BarberMirror', -3.95, 4.7, -90), ('BarberChair', -2.6, 2.5, 90), ('BarberChair', -2.6, 4.7, 90), ('Sofa', 3.7, 3.0, 90), ('WallShelf', 1.2, 8.55, 0, 1.05), ('PlantPot', 3.8, 1.0), ('PlantPot', -3.8, 7.9), ('WallClock', -.8, 8.6, 0, 2.7), ('PaintingA', 4.1, 5.4, 90, 1.8), ('PaintingB', 4.1, 6.8, 90, 1.8), ('CoatStand', 3.6, 7.9), ('Rug', .8, 4.4, 90, .02), ('OpenSign', 2.4, .5, 0, 2.95)])


def furnish(P):
    where = {p['id']: p for p in P.places}
    for id, rows in INSIDE.items():
        q = where[id]
        c, s = m.cos(m.radians(q['r'])), m.sin(m.radians(q['r']))
        L = Local(P, q['x'] - .16 * s, q['z'] - .16 * c, q['r'], id)
        for name, x, z, *o in rows:
            o = o + [0, 0, 1][len(o):]
            L.put(name, x, z, o[0], o[1], o[2])


def towns(P, house, shop):
    """Riva d'Oro: porto a sud, casino' e lungocanale a nord."""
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
            q += w + r.choice((.3, .4, 2.2))
            k += 1

    def lampline(a, b, fixed, yaw, step=11, tall=False):
        for i in range(int((b - a) / step) + 1):
            x, z = (a + i * step, fixed) if yaw in (0, 180) else (fixed, a + i * step)
            k = 0 if yaw in (0, 180) else 1
            edge = [q for b_ in blocks(TOWNS['riva']) for q in (b_[k] + 1.6, b_[k + 2] - 1.6)]
            near = min(edge, key=lambda q: abs(q - (x, z)[k]))
            if abs(near - (x, z)[k]) < 1.3:
                x, z = (x + 2, z) if k == 0 else (x, z + 2)
            P.put('Lamp2' if tall else 'Lamp1', x, z, yaw)
    # ------------------------------------------------ porto: officina, magazzino, barbiere
    L, h = shop('garage', 'Officina', 'Garage', 178, 14, 180, 3.4)
    L.put('CarLift', -3.4, 4.2); L.put('CarClassic', -3.4, 4.2, 0, 1.28); L.put('ToolBench', -4.6, 7.35); L.put('Tires', 5.6, 2.2); L.put('Counter', 1.6, 6.5); L.act('venue', 1.6, 6.1); L.dock(-6)
    L.p.spots.append(dict(node=L.node(1.6, 7.2), kind='clerk', place='garage', r=L.yaw))
    L.spot(h, .6, 5.2, 0, 'queue'); L.spot(h, 4.4, 3.8, 180, 'buy')
    L.mount('backdoor', 5.2, 8.08, 0)
    L.goods(dict(slot=[(-5.85, 9.6 + i * 1.3, -90) for i in range(4)], blackjack=[(-1.7, 12.4), (2.9, 12.4)], jukebox=[(.6, 15.1)], palm=[(6, 15)]))
    L.light(-3.5, 3.4, 4, 9, 10); L.light(3.5, 3.4, 4, 9, 10); L.light(0, 3.4, 12, 10, 12, 'FFB070')
    L, h = shop('barber', 'Barbiere', 'Barber', 163, 14, 180)
    L.act('barber', -2.4, 3.6, reach=2.2); L.p.spots.append(dict(node=L.node(-1.4, 6.2), kind='clerk', place='barber', r=L.yaw)); L.spot(h, 2.4, 3.0, 90, 'queue')
    L.light(-1, 3, 3, 8, 10); L.light(1, 3, 6.5, 8, 10)
    P.put('Warehouse', 216, 14, 180)
    P.places.append(dict(id='depot', title='Magazzino', x=216, z=12.6, r=180, w=0, cx=216, cz=8))
    P.acts.append(dict(kind='depot', place='depot', x=216, y=1.2, z=15, reach=3))
    for x, z, q in ((209.6, 13.0, 0), (208.4, 13.2, 8), (223.8, 13.2, 0)):
        P.put('SlotCrate', x, z, q)
    row(0, 157.4, 187, -22, 0, ['House10', 'House11', 'House8'], ['Wall5', 'Wall1', 'Wall9']); row(1, 201.4, 231, -22, 0, ['House2', 'House10', 'House11'], ['Wall8', 'Wall0', 'Wall6'])
    P.put('Crane', 137.5, -47, 0)
    for x, z, q in ((134.8, -38, 0), (138, -37.6, 0), (134.9, -30.4, 0), (134.8, -38, 0)):
        P.put('Container', x, z, q, WALK if q == 0 else WALK, tint=['CarA', 'CarC', 'CarG'][int(x) % 3])
    P.put('Basket', 178, -9.5, 180); P.put('Tires', 168.2, 12.4)
    # ------------------------------------------------ club, Palace, Royal
    L, h = shop('club', 'Club Luna Rossa', 'Club', 172, 30, 0, 2.4)
    L.put('DanceFloor', -4.7, 3.4); L.put('DjBooth', -4.7, 6.9); L.put('Bar', 3.6, 6.0); L.act('venue', 3.6, 5.1, reach=2); L.dock(-8.8)
    L.p.spots.append(dict(node=L.node(3.6, 6.75), kind='clerk', place='club', r=L.yaw))
    L.spot(h, -3.6, 3, 40, 'table'); L.spot(h, -5.8, 4, -60, 'table'); L.spot(h, 2.6, 4.5, 0, 'bar'); L.spot(h, 4.6, 4.5, 0, 'bar')
    L.mount('backdoor', 8, 8.08, 0)
    L.goods(dict(slot=[(-8.85, 9.6 + i * 1.3, -90) for i in range(6)], baccarat=[(-5, 12), (-5, 16.4)], dice=[(-.2, 11.4)], roulette=[(-.2, 15.6), (4.8, 12.6)], wheel=[(0, 20.7)], bar=[(5.4, 20.4)], sofa=[(9, 16.4, 90), (-5.4, 21)], chandelier=[(-2.4, 13.6), (3.4, 16.6)], jukebox=[(-9, 19.2, -90)]))
    for x, z, c in ((-5, 3.5, 'FF5FA8'), (4, 4, '7FD0FF'), (-5, 11, 'FFB070'), (3, 11, 'FFB070'), (-5, 17, 'FFB070'), (4, 18, 'FFB070')):
        L.light(x, 3.7, z, 10, 12, c)
    L, h = shop('palace', 'Fortuna Palace', 'Palace', 216, 33, 0, 3.6)
    L.put('WorkDesk', -13, 3, 90); L.act('venue', -12.6, 3, reach=2.4); L.dock(-9)
    L.goods(dict(slot=[(s * x, z, q) for s in (-1, 1) for x in (6.2, 7.5, 8.8) for z, q in ((13.4, 0), (14.4, 180))], wheel=[(0, 22.3)], bar=[(-9, 21.6)], statue=[(0, 11.5)], palm=[(-2.7, 1.5), (2.7, 1.5), (-13.6, 12), (13.6, 15)], aquarium=[(13.9, 19, 90)], sofa=[(8.6, 22.6)], chandelier=[(0, 7)]))
    L.goods(dict(blackjack=[(-7.6, 5.2), (-2.6, 5.2), (2.6, 5.2)], baccarat=[(-7.6, 11), (-2.6, 11)], roulette=[(3.6, 11), (3.6, 15.4)], dice=[(-4.6, 16)], bar=[(-9, 21.6)], sofa=[(7, 22.6), (-13.6, 16, -90)], chandelier=[(0, 8.4)], jukebox=[(13.6, 20.6, 90)]), 4.6)
    L.goods(dict(poker=[(-4.6, 8), (4.8, 8)], sofa=[(0, 22.6)], aquarium=[(9, 22.8)], chandelier=[(0, 14)]), 9.2)
    for k in range(3):
        for x in (-8, 0, 8):
            for z in (6, 16):
                L.light(x, k * 4.6 + 3.6, z, 11, 13, 'FFC98C')
        for z, n in ((3.4, 'PaintingA'), (14, 'PaintingB'), (17.4, 'PaintingA'), (20.6, 'PaintingB')):
            for s in (-1, 1):
                L.put(n, s * 14.58, z, 90 * s, k * 4.6 + 2.1, 1.3)
        for x in (-11.4, 11.4):
            L.put('PlantPot', x, 1.2, 0, k * 4.6, 1.3)
        L.put('Rug', 0, 3.2 if k else 4.4, 0, k * 4.6 + .06, 1.4); L.put('Rug', -9, 18.8, 0, k * 4.6 + .06, 1.2)
        L.put('WallClock', 0, 23.6, 0, k * 4.6 + 3.2, 1.6)
    for x in (203, 216, 229):
        for y in (4, 11):
            P.lights.append(dict(x=x, y=y, z=28, range=16, power=34, color='FFC27A', night=1))
    # ------------------------------------------------ cornici
    row(0, -35, 60, 246, 90, names, ['Wall5', '', 'Wall8', 'Wall1', 'Wall9']); row(3, 150, 240, -38, 180, names, ['', 'Wall6', 'Wall0', 'Wall9'])
    row(1, 147, 174, 74.3, 0, ['House9', 'House5', 'House1'], ['Wall9', '', 'Wall5']); row(4, 214.4, 240, 74.3, 0, ['House3', 'House0'], ['', 'Wall9'])
    lampline(156, 234, 17.0, 0, 12); lampline(158, 230, 27.0, 0, 12); lampline(156, 234, 61.0, 0, 13); lampline(148, 238, 71.0, 180, 13); lampline(-24, 12, 145.0, -90, 12, True); lampline(30, 58, 145.0, -90, 13); lampline(-24, 60, 242.9, 90, 13, True); lampline(156, 234, -34.9, 180, 13, True)
    lampline(-20, 14, 193.0 - 3.6, -90, 14); lampline(30, 60, 198.9, 90, 12)
    # lungocanale: ruota panoramica, palme, chiosco, pontili
    P.put('FerrisWheel', 137.6, 44, 90, s=.8); P.lights.append(dict(x=134, y=9, z=44, range=22, power=34, color='FF9AC4', night=1))
    for z in (-24, -14, 2, 33, 55):
        P.put('Palm', 142.6, z, 0, s=2.0)
    for z in (-26, 8, 32):
        P.put('ParkBench', 132.6, z, 90); P.put('Planter', 132.7, z + 2.4)
    P.put('Kiosk', 139, -3, 90); P.put('CafeSet', 136, 0, 20); P.put('Umbrella', 136.6, .2); P.put('CafeSet', 136, -6, -20); P.put('Umbrella', 136.6, -5.8)
    for i in range(4):
        P.put('Sunbed', 134.2, 5 + i * 1.9, 90)
    for x, z, k in PIERS:
        for i in range(2):
            P.put('Pier', x + k * i * 10, z, 90 if k > 0 else -90, WALK - .1)
        P.owner.append(-1); P.solids.append(dict(x=x + k * 20.2, y=1, z=z, sx=.4, sy=2.6, sz=3.4, r=0))
    P.put('FishingBoat', 84, -16.6, 90, -1.35); P.put('FishingBoat', 86, -7.2, -88, -1.35); P.put('FishingBoat', 100, 38, 20, -1.35); P.put('Yacht', 117, -14, 92, -1.2, .8); P.put('Yacht', 119, -34, 2, -1.2, .8); P.put('NoteBuoy', 101, -30, 0, -1.5); P.put('NoteBuoy', 101, 6, 0, -1.5)
    for x, z, k in PIERS:
        for s in (-1, 1):
            P.owner.append(-1); P.solids.append(dict(x=x + k * .4, y=1, z=z + s * 2.2, sx=.8, sy=2.6, sz=1.4, r=0))
    # argini: nessuno finisce in acqua
    for x, k in ((RIVER[0] - .3, 1), (RIVER[1] + .3, -1)):
        cut = [RIVER[2]] + sorted(q for z, w in [(22, 6.1)] + [(p[1], 2.9) for p in PIERS if p[2] == k] for q in (z - w, z + w)) + [RIVER[3]]
        for a, b in zip(cut[::2], cut[1::2]):
            P.owner.append(-1); P.solids.append(dict(x=x, y=1, z=(a + b) / 2, sx=.5, sy=2.6, sz=round(b - a, 2), r=0))
    # verde, cartelli, fermate
    for x, z in ((250, -48), (262, -40), (258, -20), (268, -6), (262, 14), (268, 34), (260, 52), (266, 70), (256, 84), (264, 98), (150, -50), (176, -52), (204, -50), (228, -52), (150, 98), (164, 102), (224, 100), (238, 96), (136, 84), (138, 100), (60, 40), (63, 54), (62, 4), (60, -14), (64, -30), (162, -7), (184, -6), (161, 57), (186, 55)):
        P.put(['TreeA', 'PineA', 'TreeB', 'Cypress', 'TreeC'][int(abs(x + z)) % 5], x, z, r.uniform(0, 360), s=r.uniform(.8, 1.1))
    for x, z in ((156, 28), (188.6, 28), (200.4, 60), (232, 60), (180, 60.4), (165, 72.6), (222, 72.6), (147, -20)):
        P.put('Planter', x + 1.5, z)
    for n, x, z, q in (('Hydrant', 169, 17.1, 0), ('Mailbox', 226, 17.0, 0), ('TrashCan', 187, 17, 0), ('TrashCan', 206, 27, 0), ('PhoneBox', 157.6, 60.8, 0), ('TrashCan', 141.5, -7, 0), ('Billboard', 248, 86, 20)):
        P.put(n, x, z, q)
    P.put('BusStop', 204, 17.2, 0); P.acts.append(dict(kind='bus', place='riva', x=204, y=1.2, z=17.2, reach=2.6)); P.acts.append(dict(kind='bus', place='borgo', x=-20, y=1.2, z=17.1, reach=2.6))
    P.put('SignRiva', 133.4, 31.6, 90); P.put('SignBorgo', 68.6, 29.6, -90); P.put('SignRiva', 133, 73.6, 90); P.put('SignBorgo', 69.6, 73.6, -90)
    for id, n, x, z in (('riva', "Riva d'Oro", 194, 28.1), ('borgo', 'Borgo Grotta', 14, 28.1)):
        P.places.append(dict(id=id, title=n, x=x, z=z, r=0, w=0, cx=x, cz=z))
    L, h = shop('pizzeria', 'Pizzeria', 'Pizzeria', 0, 77, 0)
    L.put('PizzaOven', -5.6, 6.9); L.put('Counter', -1.8, 6.1); L.act('venue', -1.8, 5.7); L.put('PizzaTable', -4.9, 2.6, 90); L.put('PizzaTable', 4.6, 2.4, 90); L.put('PizzaTable', 3.0, 5.4, 90); L.dock(-6.6)
    L.p.spots.append(dict(node=L.node(-1.8, 6.9), kind='clerk', place='pizzeria', r=L.yaw))
    L.spot(h, -1, 4.8, 0, 'queue'); L.spot(h, 1.1, 3.9, 90, 'bar'); L.spot(h, -2.6, 3.4, -90, 'bar')
    L.mount('backdoor', 5.6, 8.08, 0)
    L.goods(dict(slot=[(-6.35, 9.7 + i * 1.3, -90) for i in range(5)], blackjack=[(-2.3, 11.2), (2.2, 11.2)], baccarat=[(-2.3, 15.6), (2.2, 15.6)], bar=[(6.2, 14.6, 90)], sofa=[(6.6, 11.2, 90)], palm=[(-6.7, 17), (4.6, 17.1)]))
    for x in (-4, 3.5):
        L.light(x, 2.9, 3.5, 8, 9); L.light(x, 2.9, 11, 8, 10, 'FFB070'); L.light(x, 2.9, 15.4, 8, 10, 'FFB070')
    for x in (-4.2, 4.2):
        L.put('CafeSet', x, -1.6, 90); L.put('Umbrella', x + .5, -1.55)
    P.cans += [dict(x=x, y=WALK, z=z) for x, z in ((166, 16.4), (188.4, -19.6), (228, 28.6), (133, -8), (147.4, 40), (207, 72.4), (240.5, 6), (156.4, 45), (136, 57), (222, -36.4))]
    furnish(P)
