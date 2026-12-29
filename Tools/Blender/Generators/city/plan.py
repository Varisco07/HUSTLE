"""Planimetria: terreno, lotti, arredi, collisioni, percorsi. Unita' in metri, assi Unity."""
import math as m, random
import numpy as np
from kit import Mesh, rounded
from props import BOUND

ROAD = 4.5
XL, XR, ZS, ZM, ZN = -44, 44, -30, 22, 66
DZ = -8.5  # dal disegno alle coordinate della scena City_Slice
WALK = .14
BLOCKS = {'SW': (-39.5, -25.5, -3, 18), 'SE': (3, -25.5, 39.5, 18), 'NW': (-39.5, 26, -4.5, 61.5), 'NE': (4.5, 26, 39.5, 61.5)}


def ground():
    M = Mesh('Ground')
    x0, z0, x1, z1 = -72, -58, 72, 130
    xs = [x0, -50, -30, -6, 6, 30, 50, x1]
    zs = [z0, -30, -13, 13, 30, 50, 70, 90, 110, z1]
    for a, b in zip(xs, xs[1:]):
        for c, d in zip(zs, zs[1:]):
            M.sheet([[(a, 0, c), (b, 0, c)], [(a, 0, d), (b, 0, d)]], 'Asphalt', False, flip=True)
    for n, (a, c, b, d) in BLOCKS.items():
        M.prism(rounded(a, c, b, d, 2.6, 8), -.1, WALK - .012, 'Curb')
        M.prism(rounded(a + .2, c + .2, b - .2, d - .2, 2.4, 8), -.1, WALK, 'Paving')
        M.solid(((a + b) / 2, 0, (c + d) / 2), (b - a, WALK * 2, d - c))
    for a, c, b, d in ((x0, z0, -48.5, z1), (48.5, z0, x1, z1), (-48.5, z0, 48.5, -34.5), (-48.5, 70.5, 48.5, z1)):
        M.box(((a + b) / 2, .01, (c + d) / 2), (b - a, .24, d - c), 'Curb')
        M.box(((a + b) / 2, .02, (c + d) / 2), (b - a - .36, .24, d - c - .36), 'Paving')
        M.solid(((a + b) / 2, 0, (c + d) / 2), (b - a, WALK * 2, d - c))
    M.solid((0, -.5, 36), (150, 1, 200))
    g = WALK + .012
    for a, c, b, d in ((-35.5, 44.5, -8.5, 57.5), (-25.5, -11, -14, 1.6), (14, -11, 25.5, 1.6), (-65.8, -52, -53.6, 123), (53.6, -52, 65.8, 123), (-52, -57, 52, -39.5), (-52, 86, -16, 128), (33, 86, 52, 128), (-16, 114, 33, 128)):
        M.prism(rounded(a, c, b, d, 1.5, 5), .02, g, 'Grass')
    # vialetti del parco e piazza del casino'
    M.prism(rounded(-23.2, 43.6, -20.8, 58, .3), .03, g + .012, 'Cobble')
    M.prism(rounded(-35.6, 49.8, -8.2, 52.2, .3), .03, g + .016, 'Cobble')
    M.prism([(-22 + 5.4 * m.cos(i * m.tau / 40), 51 + 5.4 * m.sin(i * m.tau / 40)) for i in range(40)], .03, g + .02, 'Cobble')
    M.prism(rounded(-15.5, 71.5, 32.5, 113, 1.5, 4), .03, g + .004, 'Cobble')
    M.prism([(8.5 + 5 * m.cos(i * m.tau / 40), 79 + 5 * m.sin(i * m.tau / 40)) for i in range(40)], .03, g + .012, 'Marble')
    M.prism(rounded(-2.9, 13.6, 2.9, 17.9, .1, 2), -.05, .012, 'Cobble')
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

    def mount(self, kind, x, z, yaw=0, model=''):
        a, b = self.w(x, z)
        self.p.mounts.append(dict(kind=kind, place=self.id, model=model, x=round(a, 2), y=WALK, z=round(b, 2), r=yaw + self.yaw))

    def spot(self, hub, x, z, face, kind):
        """face: direzione locale in gradi dello sguardo (0 = verso +z)."""
        i = self.node(x, z)
        self.p.link(hub, i)
        self.p.spots.append(dict(node=i, kind=kind, place=self.id, r=face + self.yaw))


def compose(models):
    P = Plan(models)
    P.put('Ground', 0, 0, y=0)
    P.put('Mountains', 0, 0, y=0)
    P.put('Forest', 0, 0, y=0)
    e = 1.6
    P.ring((-39.5 + e, -25.5 + e, 39.5 - e, 18 - e))
    P.ring((-39.5 + e, 26 + e, -4.5 - e, 61.5 - e))
    P.ring((4.5 + e, 26 + e, 39.5 - e, 61.5 - e))
    P.ring((-48.5 - e, -34.5 - e, 48.5 + e, 70.5 + e))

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

    size = dict(House0=10, House1=10, House2=9, House3=12, House4=11, House5=12, House6=10, House7=10, House8=9, House9=10, House10=8, House11=9, Police=13)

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
    L, h = shop('market', 'Minimarket', 'Market', -13.2, 30, 0)
    L.put('Counter', -2.6, 5.9, 0); L.act('market', -2.6, 5.5)
    L.put('Shelf', 2.9, 3.0, 90); L.put('Shelf', 1.25, 4.5, 90); L.put('Fridge', 4.1, 5.9, 0); L.put('Fridge', -4.2, 3.2, 90)
    L.spot(h, -1.2, 3.6, 0, 'buy'); L.spot(h, -2.6, 4.7, 0, 'queue'); L.spot(h, 2.05, 1.9, 0, 'buy')
    L.p.spots.append(dict(node=L.node(-2.6, 6.7), kind='clerk', place='market', r=L.yaw))
    L.light(0, 3, 3.4); L.light(0, 3, 6.4)
    L, h = shop('cafe', 'Caffè Luna', 'Cafe', -20.5, 14, 180)
    L.put('Bar', -1.5, 5.4, 0); L.act('cafe', -1.5, 4.9)
    L.put('CafeSet', 3.2, 2.4, 20); L.put('CafeSet', 3.4, 5.2, -15); L.put('Sofa', -3.6, 1.7, 180)
    for x in (-2.5, -.5):
        L.spot(h, x, 4.15, 0, 'bar')
    L.p.spots.append(dict(node=L.node(-1.5, 6.15), kind='clerk', place='cafe', r=L.yaw))
    L.light(0, 3, 3); L.light(0, 3, 6)
    for x in (-3.4, 3.4):
        L.put('CafeSet', x, -.82, 90); L.put('Umbrella', x + .55, -.75, 0)
    L, h = shop('pawn', 'Banco dei pegni', 'Pawn', 19, 14, 180)
    L.put('Counter', 0, 6.2, 0); L.act('pawn', 0, 5.8)
    L.put('Shelf', -4.3, 4, 90); L.put('Shelf', 4.3, 4, 90); L.put('Safe', 3, 8.9, 0); L.put('Barrel', -3.4, 8.8); L.put('Crates', 2.6, 1.3)
    L.spot(h, -.6, 5, 0, 'queue'); L.spot(h, 2.4, 3.6, 90, 'buy')
    L.p.spots.append(dict(node=L.node(0, 7), kind='clerk', place='pawn', r=L.yaw))
    L.light(0, 3, 3); L.light(0, 3, 7)
    L, h = shop('fashion', 'Eleganza', 'Fashion', -31, 14, 180)
    L.put('Counter', 2.6, 7.2, 0); L.act('fashion', 2.6, 6.8)
    for z in (2.4, 4.4):
        L.put('ClothesRack', -3.2, z); L.put('ClothesRack', 3.3, z)
    L.put('Mannequin', -4.1, .95); L.put('Mannequin', -2.4, .95); L.put('Mannequin', 4.1, .95); L.put('Sofa', -2.6, 8.8)
    L.spot(h, -1.7, 3.5, -90, 'buy'); L.spot(h, 1.6, 3.4, 90, 'buy'); L.spot(h, 1.6, 6.1, 0, 'queue')
    L.p.spots.append(dict(node=L.node(2.6, 8), kind='clerk', place='fashion', r=L.yaw))
    L.light(0, 3, 3, color='FFE2C4'); L.light(0, 3, 7, color='FFE2C4')
    # --- Corso, lato nord
    P.put('Retro', 0, -DZ)
    L = Local(P, 0, -DZ, 0, 'laundry')
    P.places.append(dict(id='laundry', title='Lavanderia', x=10.8, z=4.42 - DZ, r=180, w=1.36, cx=8, cz=-DZ))
    o = L.node(10.8, 5.6)
    P.link(P.attach(*L.w(10.8, 5.6)), o)
    h, k = L.node(10.8, 3.1), L.node(9.4, -1.2)
    P.link(o, h); P.link(h, k)
    for x in (4.9, 6.5, 8.1, 9.7):
        L.spot(k, x, -2.4, 180, 'wash')
    L.put('Counter', 6.4, 3.15, 0); L.act('laundry', 6.4, 2.6)
    P.spots.append(dict(node=L.node(6.4, 3.85), kind='clerk', place='laundry', r=0))
    L.put('LaundryBench', 11.9, .6, 90)
    L.act('backroom', 7.3, -9, reach=2.6)
    L.light(7.3, 3, -10.2, 9, 12, 'FF8E5A')
    L.mount('backdoor', 11.1, -4.44, 0)
    for x, z, r, mdl in ((5.6, -10.4, 180, 'BlackjackTable'), (9, -10.8, 180, 'BaccaratTable'), (3.9, -13.2, 0, 'SlotMachine'), (4.9, -13.2, 0, 'SlotMachine'), (11.2, -13.2, 0, 'Safe'), (11.2, -11.6, 0, 'Barrel')):
        L.mount('back0', x, z, r, mdl)
    house('House4', -24, 30, 0)
    house('House1', 30, 14, 180)
    L, h = shop('fortuna', 'Sala Fortuna', 'Fortuna', 18, 30, 0, 2.4)
    L.put('WorkDesk', -8.3, 2.1, 90); L.act('fortuna', -8.3, 2.1, reach=2.2)
    L.light(-5, 3.6, 5, 9, 11); L.light(5, 3.6, 5, 9, 11); L.light(-5, 3.6, 12.5, 9, 11); L.light(5, 3.6, 12.5, 9, 11)
    for i in range(6):
        L.mount('slot', -8.9, 5.2 + i * 1.35, -90, 'SlotMachine')
    for i in range(4):
        L.mount('slot', 8.9, 7 + i * 1.35, 90, 'SlotMachine')
    for x, z in ((-4.6, 7.4), (-4.6, 12.6)):
        L.mount('blackjack', x, z, 0, 'BlackjackTable')
    for x, z in ((4.4, 7.2), (4.4, 12.2)):
        L.mount('roulette', x, z, 0, 'RouletteTable')
    L.mount('baccarat', 0, 14.2, 0, 'BaccaratTable'); L.mount('baccarat', 6.7, 3, 0, 'BaccaratTable')
    L.mount('bar', -5.6, 14.9 + .2, 0, 'Bar')
    for x in (-3, 3):
        L.mount('decor', x, 1.1, 0, 'Palm')
    L.mount('decor', 5.6, 15.9, 0, 'Sofa'); L.mount('decor', 0, 8.3, 0, 'Chandelier')
    mid = L.node(0, 5); low = L.node(0, 10)
    P.link(h, mid); P.link(mid, low)
    for x, z, f in ((-1.6, 5.4, -90), (1.5, 5.3, 90), (-1.6, 9.9, -90), (1.4, 9.9, 90)):
        L.spot(mid if z < 8 else low, x, z, f, 'fortuna')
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
    P.put('GooseHall', 8.5, 90.5, 0)
    L = Local(P, 8.5, 90.5, 0, 'goose')
    P.places.append(dict(id='goose', title='Golden Goose', x=8.5, z=90.7, r=0, w=2.86, cx=8.5, cz=100))
    a = P.attach(8.5, 72.1)
    c, d, f = L.node(0, 1.6), L.node(0, 6.2), L.node(0, 12.2)
    e1 = L.node(5.8, -16.4)
    for q, w in ((a, e1), (e1, L.node(5.8, -9)), (L.node(5.8, -9), L.node(0, -1.6)), (L.node(0, -1.6), c)):
        P.link(q, w)
    for q, w in ((c, d), (d, f)):
        P.link(q, w)
    for i in range(5):
        for s in (-1, 1):
            L.put('SlotMachine', s * 13.9, 3.4 + i * 1.2, 90 * s)
    for s in (-1, 1):
        L.put('BlackjackTable', s * 5.4, 7.4); L.put('BaccaratTable', s * 5.4, 17)
    L.put('RouletteTable', -5, 12.3); L.put('RouletteTable', 5.2, 12.3)
    L.put('Bar', 0, 19.4); L.put('Chandelier', 0, 9.5, 0, 8.3, 1.7)
    for s in (-1, 1):
        L.put('Chandelier', s * 9, 10, 0, 8.3, 1.2); L.put('Palm', s * 3.2, 1.4, 0, 0, 1.3); L.put('Sofa', s * 11.4, 20.6)
    L.act('slot', -13.3, 5.8, reach=3); L.act('slot', 13.3, 5.8, reach=3)
    L.act('blackjack', -5.4, 6.8, reach=2.4); L.act('blackjack', 5.4, 6.8, reach=2.4)
    L.act('roulette', -5, 11.9, reach=2.6); L.act('roulette', 5.2, 11.9, reach=2.6)
    L.act('baccarat', -5.4, 16.4, reach=2.4); L.act('baccarat', 5.4, 16.4, reach=2.4)
    for s in (-1, 1):
        L.spot(d, s * 2.9, 5.9, s * 60, 'table'); L.spot(f, s * 2.4, 13.8, s * 100, 'table')
        w = L.node(s * 7.9, 4.6)
        P.link(d, w)
        for z in (3.4, 4.6, 5.8):
            L.spot(w, s * 12.7, z, 90 * s, 'slot')
    L.spot(f, -1, 18, 0, 'bar'); L.spot(f, 1, 18, 0, 'bar')
    for x, z in ((-9, 6), (9, 6), (-9, 15), (9, 15), (0, 10)):
        L.light(x, 6.6, z, 13, 30, 'FFC27A')
    L.light(0, 3.8, -2, 8, 14, 'FFC27A')
    P.put('Fountain', 8.5, 79)
    for s in (-1, 1):
        for x in (6.5, 11, 15.5):
            P.put('Palm', 8.5 + s * x, 87.4, s=2.2)
        P.put('Lamp1', 8.5 + s * 9, 76); P.put('Lamp1', 8.5 + s * 16, 81); P.put('Hedge', 8.5 + s * 9, 73.6); P.put('Hedge', 8.5 + s * 14, 73.6)
        P.put('ParkBench', 8.5 + s * 7.6, 79, 90 * s)
    house('House5', -28.5, 74.3, 0); house('House3', -41, 74.3, 0, 'Wall6'); house('House6', 40, 74.3, 0)
    # --- cornice ovest, est, sud
    for n, z, t in (('House7', -16, ''), ('House2', -5.8, ''), ('Police', 6.6, ''), ('House8', 20.5, ''), ('House6', 31, ''), ('House10', 41.5, ''), ('House9', 52, ''), ('House4', 63.5, '')):
        house(n, -52, z, -90, t)
    for n, z, t in (('House11', -17, ''), ('House8', -7, 'Wall3'), ('House0', 3.5, 'Wall5'), ('House3', 15.5, ''), ('House1', 27.5, ''), ('House7', 38.5, 'Wall1'), ('House2', 49, 'Wall7'), ('House5', 60.5, 'Wall2')):
        house(n, 52, z, 90, t)
    for n, x, t in (('House10', -43, 'Wall4'), ('House11', -32, 'Wall2'), ('House2', -20.5, 'Wall1'), ('House7', 18, 'Wall0'), ('House10', 30, ''), ('House9', 41, 'Wall6')):
        house(n, x, -38, 180, t)
    # --- isolato del vicolo
    for n, x, t in (('House8', -31, 'Wall0'), ('House10', -20.8, 'Wall5'), ('House9', -11, 'Wall3'), ('House4', 11.5, ''), ('House11', 22.5, ''), ('House6', 32, '')):
        house(n, x, -22, 0, t)
    house('House2', -36, -5, 90, 'Wall9'); house('House8', 36, -5, -90, 'Wall1')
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
    P.acts.append(dict(kind='cards', place='alley', x=0, y=.9, z=6.1 - DZ, reach=2))
    P.put('Lamp1', -4.2, -8.2); P.put('Lamp1', 4.2, -15); P.put('Lamp1', -4.2, -22)
    P.put('Crates', -4.3, -11.4, 80); P.put('TrashCan', 4.4, -10); P.put('Scooter', 4.2, -12.4, 200); P.put('Planter', -4.3, -16.5); P.put('Barrel', -4.3, -13.4); P.put('Planter', 4.3, -20)
    P.put('Planter', -2.4, 3 - DZ, y=0, s=.8); P.put('TrashCan', 2.6, -11.2 - DZ, y=0)
    # le parti fisse del vicolo di City_Slice, solo per la verifica dei percorsi
    P.scene = [(-8, -3.5, 10, 21), (3.1, -2.7, .2, 6.6), (3.1, 2.4, .2, 4.2), (12.4, -.75, .2, 10.5), (6.7, 4.4, 5.8, .2), (9.85, 4.4, .5, .2), (12, 4.4, 1, .2),
               (-2.05, -9.9, 1.1, 1.8), (2.45, -6.9, .8, .6), (-2.4, 4.9, .8, .6), (6.6, 1.4, 3.2, .6), (7.1, -3.65, 6.7, .95), (0, 0, 1.54, .82), (0, 6.1, 1.54, .82)]
    prev = P.attach(-1.7, 16.4)
    for x, z in ((-1.7, 4), (-1.7, -4), (0, -8.2), (0, -14)):
        q = P.node(x, z - DZ, 0)
        P.link(prev, q)
        prev = q
    P.link(prev, P.attach(0, -23.9))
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
    P.put('Kiosk', -25.5, 59.0 - .4, 180) if False else P.put('Kiosk', -32.5, 33.4, 0)
    for x, z in ((-20, -2), (-18, -7), (-22, -8), (18.6, -1), (21.5, -5), (17.8, -8)):
        P.put(['TreeA', 'TreeB'][int(abs(z)) % 2], x, z, s=.85)
    P.put('Basket', 24.6, -4, 90); P.put('ParkBench', -20, .6)
    # --- arredo lungo i marciapiedi, sul filo del cordolo
    for x in range(-34, 36, 9):
        if abs(x) > 7:
            P.put('Lamp1', x, 17.5, 0)
            P.put('Lamp1', x + 2, 26.5, 0)
        if abs(x) > 7:
            P.put('Lamp1', x, 61.0)
        P.put('Lamp1', x, 71.0) if abs(x) > 9 else None
        P.put('Lamp2', x, -34.9, 180) if abs(x) > 3 else None
    for z in list(range(-22, 14, 9)) + list(range(33, 60, 9)):
        P.put('Lamp2', -48.9, z, -90); P.put('Lamp2', 48.9, z, 90)
        if z > 30:
            P.put('Lamp1', -5.0, z, 90); P.put('Lamp1', 5.0, z, 90)
    for x, z in ((-29.5, 17.4), (-14.5, 17.4), (15.2, 17.4), (26, 17.4), (-28.5, 26.6), (-19.5, 26.6), (28, 26.6), (-29, 61), (-15, 61), (12, 61), (22, 61)):
        P.put('TreeC', x, z, r.uniform(0, 360), s=.82)
        P.put('Planter', x + 2.6, z, s=.8)
    for i, z in enumerate((36, 44, 53)):
        P.put('Cypress', -5.1, z + 2.6, s=.9); P.put('Cypress', 5.1, z + 2.6, s=.9)
    for z in (-13, -2, 9, 37, 46):
        P.put('TreeB' if z % 2 else 'TreeA', -49.1, z + 2, r.uniform(0, 360), s=.72); P.put('TreeA', 49.1, z + 2, r.uniform(0, 360), s=.72)
    for n, x, z, q in (('Mailbox', -34.5, 17.4, 0), ('Hydrant', 24, 17.4, 0), ('PhoneBox', 24.4, 26.65, 180), ('TrashCan', 12.2, 26.5, 0), ('TrashCan', -11.4, 17.4, 0), ('TrashCan', 34.6, 17.4, 0), ('BusStop', -20, 71.2, 180), ('MarketStall', 5.6 + 1.6, 40.5 - 6.5, 90) if False else ('Hydrant', -36, 27, 0), ('TrashCan', -22, 60.9, 0), ('Billboard', 45, 90, 20), ('Billboard', -45, -42, 200), ('Mailbox', 30, 60.9, 0)):
        P.put(n, x, z, q)
    # mercatino davanti al parco
    for i, x in enumerate((-33.5, -29.4)):
        P.put('MarketStall', x, 57.0, 180)
    for x, z in ((-47, -46), (-26, -46), (-12, -45), (10, -45), (24, -47), (36, -46), (-58, 90), (-46, 92), (-32, 95), (-22, 100), (-19, 112), (36, 98), (38, 112), (44, 91), (57, 88), (-40, 110), (52, 108), (0, 119), (16, 120), (-58, -25), (58, -28), (-60, 75), (60, 74)):
        P.put(['PineA', 'TreeB', 'PineB', 'TreeA'][abs(int(x)) % 4], x, z, r.uniform(0, 360))
    for x, z in ((-8.6, -41), (8.2, -41.5), (-13, -49), (13.4, -50), (6.4, -37.6)):
        P.put('RockA', x, z, r.uniform(0, 360), s=r.uniform(.7, 1.3))
    for x, z in ((-4.6, -37), (4.6, -36.8), (-25, -44), (47, 100)):
        P.put('RockB', x, z, r.uniform(0, 360))
    for x, z in ((-6.5, -37.4), (9.8, -38.2), (-14.8, -39), (24, -40), (-37.5, -40)):
        P.put('Bush', x, z)
    for x, z in ((30, -24.4), (-15.4, -24.4), (-47.6 - 1.2, 69.6 + 1), (49, 69.8 + 1)):
        P.put('Pole', x, z)
    for x, z, q in ((-39, 17.5, 45), (39, 17.5, -45), (-39, 26.5, 135), (39, 26.5, -135), (-5.1, 26.6, 45), (5.1, 26.6, -45), (-5.1, 60.9, 135), (5.1, 60.9, -135)):
        P.put('TrafficLight', x, z, q + 180)
    # auto in sosta (colore variato nel gioco)
    for n, x, z, q in (('CarCity', -28, 19.1, 90), ('CarClassic', 26, 19.1, 90), ('CarSedan', -21, 24.9, -90), ('Van', -32, -33.2, -90), ('CarCity', 12, -26.8, 90), ('CarSedan', 28, 62.75, 90), ('CarTaxi', 10.5, 69.2, -90), ('CarPolice', -47.2, 10.5, 0), ('CarPolice', -47.2, 3.5, 0), ('CarClassic', 40.8, -6, 180), ('CarSedan', 40.8, 46, 180), ('CarCity', -40.8, 40, 0), ('Scooter', -7, 17.6, 60), ('Scooter', -8.2, 17.6, 60)):
        P.parked.append(dict(m=n, x=x, y=0, z=z, r=q))
    # lattine: primo gruzzolo
    for x, z in ((-2.6, 7.4), (2.5, -.5), (-1.2, -3.6), (2.6, 10.6), (-4, -20), (1.6, -18), (-2.5, 15.4), (-12, 16.8), (12, 28.4), (-9.5, -36.6), (7, -24.4), (-24, 53.6), (-19.2, 47.4), (33, 58), (-36.8, 30), (36.8, 9), (-51, -9), (51, 22), (21, 72.4), (-12, 76)):
        P.cans.append(dict(x=x, y=0 if abs(x) < 3 and -26 < z < 18 else WALK, z=z))
    P.close_rings()
    for it in P.items:
        if it['m'] in ('Lamp1', 'Lamp2'):
            q = m.radians(it['r'])
            off = 0 if it['m'] == 'Lamp1' else -1.7
            P.lights.append(dict(x=round(it['x'] + off * m.sin(q), 2), y=it['y'] + (3.1 if it['m'] == 'Lamp1' else 5.6), z=round(it['z'] + off * m.cos(q), 2), range=11 if it['m'] == 'Lamp1' else 15, power=11 if it['m'] == 'Lamp1' else 26, color='FFB870' if it['m'] == 'Lamp1' else 'FFE0B0', night=1))
    # confini invisibili ai piedi delle montagne
    x0, z0, x1, z1 = BOUND
    for x, z, a, b in ((x0 - 1, 36, 4, 220), (x1 + 1, 36, 4, 220), (0, z0 - 1, 160, 4), (0, z1 + 1, 160, 4)):
        P.solids.append(dict(x=x, y=20, z=z, sx=a, sy=60, sz=b, r=0))
    for group in (P.items, P.solids, P.nodes, P.places, P.acts, P.lights, P.mounts, P.cans, P.parked):
        for q in group:
            q['z'] = round(q['z'] + DZ, 3)
            if 'cz' in q:
                q['cz'] = round(q['cz'] + DZ, 2)
    return P


def lanes():
    """Anelli di marcia, corsia destra, campionati ogni 1,5 m."""
    out = []
    for a, c, b, d in ((XL, ZS, XR, ZN), (XL, ZS, XR, ZM), (XL, ZM, 0, ZN), (0, ZM, XR, ZN)):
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
            out.append(dict(p=[dict(x=round(float(v[0]), 2), y=0, z=round(float(v[1]) + DZ, 2)) for v in q]))
    return out
