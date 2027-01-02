"""Planimetria: terreno, lotti, arredi, collisioni, percorsi. Unita' in metri, assi Unity."""
import math as m, random
import numpy as np
from shapely.geometry import LineString, Point, Polygon
import terrain
from props import BOUND
from terrain import PADS, PIERS, WALK, base, ground, country, lanes, signals

WORLD = (-80, -66, 296, 118)


class Plan:
    def __init__(self, models):
        self.rears = []
        self.models = models
        self.owner = []
        self.items, self.solids, self.nodes, self.edges = [], [], [], []
        self.places, self.acts, self.spots, self.lights, self.mounts, self.cans, self.parked = [], [], [], [], [], [], []
        self.rings = []
        self.quay = False    # vero mentre si arreda la banchina bassa, anche sotto il ponte

    def put(self, name, x, z, yaw=0, y=WALK, s=1., tint='', up=None):
        up = 0. if self.quay else up
        y += base(x, z) if up is None else up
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

    SOFT = ('BoxAuto', 'Orto', 'Legnaia', 'Stendino', 'Altalena', 'Campetto', 'Pergola', 'Baracca', 'Flower', 'Tree', 'Pine', 'Cypress', 'Bush', 'Planter', 'Lamp1', 'Lamp2', 'TrashCan', 'Crates', 'Barrel', 'Rock', 'Hydrant', 'Mailbox', 'ParkBench', 'CafeSet', 'Umbrella', 'Bicycle', 'Hedge', 'Tires', 'BoxStack', 'Container', 'Fence', 'Sunbed', 'Palm', 'PlantPot', 'Pole', 'PhoneBox', 'Billboard', 'HayBale', 'Basket', 'Kiosk', 'MarketStall', 'BusStop', 'Clothesline', 'Ivy', 'SlotCrate', 'Fountain')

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
        lift = [base(s['x'], s['z']) if abs(s['x']) < 358 else 0 for s in self.solids]
        for s, q in zip(self.solids, lift):
            s['g'] = q
        flat = lambda s: s['y'] + s['sy'] / 2 < s['g'] + .35
        soft = lambda i: self.items[i]['m'].startswith(self.SOFT)
        kept, gone = [], set()
        order = sorted(range(len(self.solids)), key=lambda k: (0 if self.owner[k] >= 0 and not soft(self.owner[k]) else 1 if self.owner[k] >= 0 and self.items[self.owner[k]]['m'] in ('BusStop', 'ParkBench', 'CafeSet') else 2, k))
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
            if o < 0 or flat(s) or not soft(o) or s['y'] - s['sy'] / 2 > s['g'] + 1.6:
                continue
            a = m.radians(s['r'])
            c, k = m.cos(a), m.sin(a)
            for i in range(-1, 2):
                for j in range(-1, 2):
                    for x, z in near.get((int(s['x'] // 3) + i, int(s['z'] // 3) + j), ()):
                        dx, dz = x - s['x'], z - s['z']
                        if abs(dx * c - dz * k) < s['sx'] / 2 + .27 and abs(dx * k + dz * c) < s['sz'] / 2 + .27:
                            gone.add(o)
        roads = terrain.unary_union([terrain.borgo_roads, terrain.riva_roads]).buffer(-.12)
        for i, q in enumerate(self.items):
            if soft(i) and not self.low(q) and roads.contains(Point(q['x'], q['z'])):
                gone.add(i)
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
        # chiome e cespugli: spazio vero fra uno e l'altro, dai muri, dai lampioni e dalle auto
        crown = lambda n: 2.3 if n in ('TreeA', 'TreeB') else 1.95 if n == 'TreeC' else 1.6 if n.startswith('Pine') else .75 if n.startswith('Cypress') else .85 if n == 'Bush' else 0
        still = [(q['x'], q['z'], 1.5 if q['m'] == 'Umbrella' else .55) for i, q in enumerate(self.items) if i not in gone and q['m'].startswith(('Lamp', 'Umbrella', 'SignRiva', 'SignBorgo', 'TrafficLight', 'BusStop'))]
        walls_ = [(j, rect(s, .0), s) for s, j in zip(self.solids, self.owner) if j >= 0 and j not in gone and not soft(j) and s['sy'] > 1.3 and self.items[j]['m'] not in ('Ground', 'Country', 'Bridge', 'Tunnel', 'Cave', 'Mountains', 'Forest')]
        cars = [dict(x=p['x'], z=p['z'], sx=1.95, sz=4.4, r=p['r']) for p in self.parked]
        # cestini, idranti e cassette: mai infilati in un lampione, un semaforo o un palo
        posts = [(q['x'], q['z']) for i, q in enumerate(self.items) if i not in gone and q['m'].startswith(('Lamp', 'Pole'))] + [(s['x'], s['z']) for s in terrain.signals()]
        for i, q in enumerate(self.items):
            if q['m'] in ('TrashCan', 'Hydrant', 'Mailbox', 'PhoneBox', 'Barrel', 'Crates', 'Bicycle', 'Planter') and i not in gone:
                need = .95 if q['m'] != 'PhoneBox' else 1.25
                near_ = min(posts, key=lambda g: m.dist(g, (q['x'], q['z'])))
                if m.dist(near_, (q['x'], q['z'])) < need:
                    gone.add(i)
        green_ = []
        for i, q in enumerate(self.items):
            c = crown(q['m']) * q['s']
            if i in gone or not c:
                continue
            x, z = q['x'], q['z']

            def gap_(s):
                a = m.radians(s['r']); dx, dz = x - s['x'], z - s['z']
                u, v = abs(dx * m.cos(a) - dz * m.sin(a)) - s['sx'] / 2, abs(dx * m.sin(a) + dz * m.cos(a)) - s['sz'] / 2
                return m.hypot(max(0, u), max(0, v))
            if any(m.dist((x, z), g[:2]) < (c + g[2]) * 1.06 for g in green_) or any(m.dist((x, z), g[:2]) < g[2] + c * (.62 if q['m'] != 'Bush' and g[2] < 1 else .9) for g in still) or any(abs(s['x'] - x) < 30 and gap_(s) < (c if q['m'] == 'Bush' or q['m'].startswith('Cyp') else c * .5) for j, _, s in walls_) or any(gap_(s) < c * .8 for s in cars):
                gone.add(i)
            else:
                green_.append((x, z, c))
        keep = [i for i in range(len(self.items)) if i not in gone]
        self.items = [self.items[i] for i in keep]
        self.solids = [{k: v for k, v in s.items() if k != 'g'} for s, o in zip(self.solids, self.owner) if o not in gone]
        trunks = {(q['x'], q['z']) for q in self.items if q['m'].startswith(('Tree', 'Pine', 'Cypress'))}
        for x, z, yaw in self.beds:
            if (x, z) in trunks:
                self.put('TreeBed', x, z, yaw)
        return len(gone), sorted(set(clash))

    @staticmethod
    def low(q):
        """Vero se l'oggetto sta sulla banchina, sotto il ponte o la strada alta."""
        return 100 < q['x'] < terrain.QUAY and q['z'] < 47.5

    def node(self, x, z, y=WALK, up=None):
        y = round(y + (base(x, z) if up is None else up), 3)
        for i, n in enumerate(self.nodes):
            if abs(n['x'] - x) < .05 and abs(n['z'] - z) < .05:
                return i
        self.nodes.append(dict(x=round(x, 3), y=y, z=round(z, 3)))
        return len(self.nodes) - 1

    def link(self, a, b):
        if a != b and [a, b] not in self.edges and [b, a] not in self.edges:
            self.edges.append([a, b])

    def ring(self, poly):
        c = LineString(poly.exterior.simplify(.12).coords)
        self.rings.append((c, {}))

    def attach(self, x, z):
        """Nodo proiettato sul marciapiede piu' vicino."""
        q = Point(x, z)
        c, pts = min(self.rings, key=lambda r: r[0].distance(q))
        s = c.project(q)
        for k, i in pts.items():
            if abs(k - s) < .3:
                return i
        p = c.interpolate(s)
        pts[s] = self.node(p.x, p.y)
        return pts[s]

    def close_rings(self):
        for c, pts in self.rings:
            s = 0
            xy = list(c.coords)
            for a, b in zip(xy, xy[1:]):
                if all(abs(k - s) > .9 for k in pts):
                    pts[s] = self.node(*a)
                s += m.dist(a, b)
            # punti intermedi sulla rampa: la pendenza si segue passo passo
            for s in np.arange(0, c.length, 6.):
                q = c.interpolate(s)
                if q.x > 128 and -26 < q.y < 20 and all(abs(k - s) > 2 for k in pts):
                    pts[s] = self.node(q.x, q.y)
            o = [pts[k] for k in sorted(pts)]
            for i, j in zip(o, o[1:] + o[:1]):
                if self.free(i, j):
                    self.link(i, j)

    def free(self, i, j):
        """Il marciapiede non attraversa l'imbocco di ponte e galleria se non sulle strisce."""
        A, B = self.nodes[i], self.nodes[j]
        return not LineString([(A['x'], A['z']), (B['x'], B['z'])]).intersects(self.never)


class Local:
    def __init__(self, plan, x, z, yaw, id):
        self.p, self.x, self.z, self.yaw, self.id = plan, x, z, yaw, id
        q = m.radians(yaw)
        self.c, self.s = m.cos(q), m.sin(q)
        self.up = base(x + .4 * self.s, z + .4 * self.c)

    def w(self, x, z):
        return self.x + x * self.c + z * self.s, self.z - x * self.s + z * self.c

    def put(self, name, x, z, yaw=0, y=0, s=1., tint=''):
        self.p.put(name, *self.w(x, z), yaw + self.yaw, WALK + y, s, tint, self.up)

    def car(self, name, x, z, yaw=0, y=.02, high=1.5, tint=''):
        """Auto ferma in un locale: modello e ingombro pieno, da terra fino a high."""
        long, wide = dict(CarClassic=(4.15, 1.86), CarSport=(3.95, 1.88), CarSpider=(3.95, 1.84))[name]
        self.put(name, x, z, yaw, y, tint=tint)
        a, b = self.w(x, z)
        t = (yaw + self.yaw) % 180
        self.p.owner.append(-1)
        self.p.solids.append(dict(x=round(a, 3), y=round(self.up + WALK + high / 2, 3), z=round(b, 3), sx=wide, sy=high, sz=long, r=t))

    def node(self, x, z):
        return self.p.node(*self.w(x, z), up=self.up)

    def light(self, x, y, z, rng=8, power=11, color='FFDDB8'):
        a, b = self.w(x, z)
        self.p.lights.append(dict(x=round(a, 2), y=round(self.up + WALK + y, 3), z=round(b, 2), range=rng, power=power, color=color, night=0))

    def act(self, kind, x, z, y=1.1, reach=1.7):
        a, b = self.w(x, z)
        self.p.acts.append(dict(kind=kind, place=self.id, x=round(a, 2), y=round(self.up + WALK + y, 3), z=round(b, 2), reach=reach))

    def mount(self, kind, x, z, yaw=0, model='', y=0):
        a, b = self.w(x, z)
        self.p.mounts.append(dict(kind=kind, place=self.id, model=model, x=round(a, 2), y=round(self.up + WALK + y, 3), z=round(b, 2), r=yaw + self.yaw))

    def goods(self, table, y=0):
        MODEL = dict(slot='SlotMachine', blackjack='BlackjackTable', baccarat='BaccaratTable', dice='DiceTable', roulette='RouletteTable', wheel='FortuneWheel', poker='PokerTable', bar='Bar', palm='Palm', sofa='Sofa', chandelier='Chandelier', jukebox='Jukebox', aquarium='Aquarium', statue='Statue', vip='AreaVip')
        for kind, spots in table.items():
            for q in spots:
                self.mount(kind, q[0], q[1], q[2] if len(q) > 2 else 0, MODEL[kind], y)

    def arredo(self, y, **spots):
        """Arredi fissi della sala: si vedono appena il locale e' vostro. Il tipo dice quanto ingombrano."""
        WHAT = dict(tavolino='SalaTavolino', separe='SalaSepare', cordone='SalaCordone', colonna='SalaColonna', piano='SalaTappeto', neon='SalaNeon', bottiglie='SalaBottiglie', lampada='SalaLampada', cassa='SalaCassa', acquario='SalaAcquario', dadi='SalaDadi', vaso='SalaVaso', luna='SalaLuna', specchi='SalaSpecchi', palco='PalcoVip', podio='PodioVip', divano='DiscoDivano')
        for k, l in spots.items():
            for q in l:
                wall = k in ('neon', 'bottiglie', 'lampada', 'luna', 'specchi'); self.mount('arredo_' + ('muro' if wall else k), q[0], q[1], q[2] if len(q) > 2 else 0, WHAT[k], y + dict(neon=2.55, lampada=1.95, luna=2.5, specchi=3.35).get(k, 0) + (.028 if k == 'piano' else 0))

    def dock(self, x):
        self.act('dock', x, -1.3, .8, 2.2)

    def rear(self, x, z, yaw, out, inside):
        """Porta sul retro: x, z del varco; out: strada dal marciapiede fin davanti, inside: primo passo in sala."""
        a, b = self.w(x, z); y = round(self.up + WALK, 3)
        pt = lambda q: dict(zip('xz', (round(c, 2) for c in self.w(*q))), y=y)
        way = [pt(q) for q in out]
        self.p.rears.append(dict(place=self.id, x=round(a, 2), y=round(self.up, 2), z=round(b, 2), r=yaw + self.yaw, w=1.4, d=len(way) - 1, p=way + [pt(inside)]))

    def spot(self, hub, x, z, face, kind):
        """face: direzione locale in gradi dello sguardo (0 = verso +z)."""
        i = self.node(x, z)
        self.p.link(hub, i)
        self.p.spots.append(dict(node=i, kind=kind, place=self.id, r=face + self.yaw))


def compose(models):
    P = Plan(models)
    P.put('Ground', 0, 0, y=0)
    P.put('Country', 0, 0, y=0)
    for a, b, seat in (('House7', 'ScalaRetroA', (57.031, 43.237)), ('House2', 'ScalaRetroB', (59.252, 53.013))):   # gradini dalle porte sul vicolo
        for q in [q for q in P.items if q['m'] == a and m.hypot(q['x'] - seat[0], q['z'] - seat[1]) < 1]:
            P.items.append(dict(q, m=b, tint=''))
    P.put('Bridge', 0, 0, y=0); P.put('Tunnel', 0, 0, y=0); P.put('Raccordi', 0, 0, y=0)
    P.put('Waterfall', 0, 0, y=0); P.put('Splash', terrain.FALL + .9 * m.sin(-56 * .32), -54.4, y=-1.5, up=0)
    P.put('Mountains', 0, 0, y=0)
    P.put('Forest', 0, 0, y=0)
    P.never = terrain.box(59, 63, 62, 69).union(terrain.box(45.6, 19, 47.4, 25))
    walk = [q for q in terrain.BORGO] + [q for q in terrain.RIVA]
    outer = lambda q: q.bounds[0] < -60 or q.bounds[2] > 278 or q.area > 5000 or q.bounds[2] > 71 and q.bounds[0] < 60 or 120 < q.bounds[0] < 150
    # marciapiedi: dentro gli isolati, e attorno alle strade per i bordi esterni
    alley = [q for q in walk if -41 < q.bounds[0] and q.bounds[2] < 41 and q.bounds[3] < 20]
    walk = [q for q in walk if q not in alley] + [terrain.unary_union(alley + [terrain.box(-7, -25.5, 7, 17.5)])]
    for q in walk:
        if not outer(q):
            for g in terrain.parts(q.buffer(-1.6, 8)):
                P.ring(g)
    P.ring(max(terrain.parts(Polygon(max(terrain.parts(terrain.borgo_roads.intersection(terrain.box(-60, -60, 48.5, 90))), key=lambda g: g.area).exterior).buffer(1.6, 8)), key=lambda g: g.area))
    P.ring(max(terrain.parts(Polygon(max(terrain.parts(terrain.riva_roads.intersection(terrain.box(143.5, -60, 288, 90))), key=lambda g: g.area).exterior).buffer(1.6, 8)), key=lambda g: g.area))
    for o, u, a, b in terrain.crossings():
        P.link(P.attach(*a), P.attach(*b))

    size = dict(House12=8, House13=8, House14=8, House15=8, House0=10, House1=10, House2=9, House3=12, House4=11, House5=12, House6=10, House7=10, House8=9, House9=10, House10=8, House11=9, Police=13)

    def house(n, x, z, yaw, tint=''):
        L = Local(P, x, z, yaw, 'home')
        # sulle strade in salita la casa sta alla quota del lato alto e la porta riceve i gradini
        dx = -size[n] / 2 + 1.5
        ups = [base(*L.w(k, -.6)) for k in (-size[n] / 2, dx, size[n] / 2)]
        L.up = max(ups)
        P.put(n, x, z, yaw, tint=tint, up=L.up)
        drop = L.up - ups[1]
        if drop > .12:
            P.put('Stoop', *L.w(dx, 0), yaw, y=WALK, up=L.up)
        a = P.node(*L.w(dx, -1.1 - min(1.6, drop * 1.45)))
        P.link(P.attach(*L.w(dx, -1.1)), a)
        P.spots.append(dict(node=a, kind='home', place='home', r=yaw))
    size['Infill'] = 6
    P.size = size

    def shop(id, title, model, x, z, yaw, doorw=1.5, tint=''):
        P.put(model, x, z, yaw, tint=tint)
        L = Local(P, x, z, yaw, id)
        a = P.attach(*L.w(0, -1))
        o = L.node(0, -1)
        P.link(a, o)
        i = L.node(0, 1.3)
        P.link(o, i)
        dx, dz = L.w(0, .16)
        P.places.append(dict(id=id, title=title, x=round(dx, 2), z=round(dz, 2), r=yaw, w=doorw, cx=round(L.w(0, 5)[0], 2), cz=round(L.w(0, 5)[1], 2), y=round(L.up, 2)))
        return L, i
    # --- Corso, lato sud
    L, h = shop('market', 'Minimarket', 'Market', -31, 14, 180)
    L.put('BancoMercato', -2.6, 5.9, 0); L.act('market', -2.6, 5.5)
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
        L.put('CafeSet', x, -1.45, 90)
    L, h = shop('pawn', 'Banco dei pegni', 'Pawn', 10.75, 14, 180)
    L.put('BancoPegni', 0, 6.2, 0); L.act('pawn', 0, 5.8)
    L.put('Shelf', -4.3, 4, 90); L.put('Shelf', 4.3, 4, 90); L.put('Safe', 3, 8.9, 0); L.put('Barrel', -3.4, 8.8); L.put('Crates', 2.6, 1.3)
    L.spot(h, -.6, 5, 0, 'queue'); L.spot(h, 2.4, 3.6, 90, 'buy')
    L.p.spots.append(dict(node=L.node(0, 7), kind='clerk', place='pawn', r=L.yaw))
    L.light(0, 3, 3); L.light(0, 3, 7)
    house('House1', 21, 14, 180)
    L, h = shop('fashion', 'Eleganza', 'Fashion', 31, 14, 180)
    L.put('BancoModa', 2.6, 7.2, 0); L.act('fashion', 2.6, 6.8)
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
    for i, n in enumerate(('CabinatoRazzo', 'CabinatoCorsa', 'CabinatoPesca')):   # si gioca mentre gira il bucato
        L.put(n, 5.22, 4.86 + i * .84, 90)
    L.put('LaundryBench', 0, 5.2, 90); L.put('Asciugatrice', -5.2, 5.55, -90); L.put('Detersivo', 1.1, 7.6); L.put('CarrelloBucato', 2.3, 3.0, 60); L.put('BancoLavanderia', -1.6, 7, 0); L.act('venue', -1.6, 6.6)
    for i in range(3):
        L.spot(h, -4.2, 1.9 + i * 1.1, -90, 'wash')
    L.spot(h, 4.2, 2.2, 90, 'wash'); L.spot(h, 4.2, 3.4, 90, 'wash')
    L.p.spots.append(dict(node=L.node(-1.6, 7.62), kind='clerk', place='laundry', r=L.yaw))
    L.light(-2.5, 3, 3.5, color='D8F2F0'); L.light(2.5, 3, 3.5, color='D8F2F0'); L.light(0, 2.8, 10.4, 7, 7, 'FF8E5A')
    L.mount('backdoor', 4.3, 8.08, 0)
    L.dock(-5); L.goods(dict(slot=[(-4.7, 12.05), (-3.4, 12.05), (-2.1, 12.05), (-.8, 12.05), (-4.2, 8.65, 180), (-2.9, 8.65, 180)], palm=[(-5.3, 10.4), (5.3, 12.4)]))
    L.arredo(0, piano=[(-2.6, 10.35)], tavolino=[(.6, 9.3)], neon=[(-2.7, 12.6)], lampada=[(.5, 12.62), (3.6, 12.62)])
    L.mount('desk', 2.0, 11.5, 0, 'Direzione')
    L.rear(6, 11.0, -90, [(18.1, -1), (18.1, 1.2), (18.2, 11.0), (17, 11.4), (7.4, 11.0)], (4.8, 11.0))
    house('House4', -18.5, 30, 0)
    L, h = shop('gym', 'Palestra', 'Gym', 18, 30, 0, 2.4)
    L.put('BoxingRing', -5.4, 3.6); L.put('PunchBag', 4.4, 1.9); L.put('SaccoTelaio', 4.4, 1.9); L.put('PunchBag', 6.25, 2.3); L.put('SaccoTelaio', 6.25, 2.3); L.put('Panca', -1.7, 5.3); L.put('Guantoni', 5.45, 6.27, 15, y=.44); L.put('Dumbbells', 9.1, 3.2, 90); L.put('Dumbbells', -9.1, 3.2, -90)
    L.put('BancoPalestra', 3, 5.7); L.act('venue', 3, 5.3); L.dock(-8.6)
    L.p.spots.append(dict(node=L.node(3, 6.4), kind='clerk', place='gym', r=L.yaw))
    L.spot(h, 4.4, 2.75, 180, 'wash'); L.spot(h, 1.9, 4.6, 0, 'queue'); L.spot(h, 7.7, 3.2, 90, 'wash')
    L.mount('backdoor', 8, 7.08, 0)
    L.goods(dict(slot=[(-8.85, 8.5 + i * 1.3, -90) for i in range(6)], blackjack=[(-4.9, 11.4), (-4.9, 15.3)], dice=[(-.5, 11.0), (-.5, 14.45)], roulette=[(4.3, 11.8)], bar=[(4.6, 15.5)], sofa=[(9, 9.6, 90), (-2.2, 16.4, 0)], aquarium=[(1.6, 16.4)], jukebox=[(-7.5, 16.3)], palm=[(9.2, 11.6), (-9.1, 16.2)], chandelier=[(-4.9, 13.2), (4.3, 11.8)]))
    L.arredo(0, separe=[(-3.6, 8.2, 180), (1.2, 8.2, 180), (4.6, 8.2, 180)], piano=[(-4.9, 11), (-4.9, 15), (4.3, 11.9)], neon=[(-3.6, 16.6)], bottiglie=[(4.6, 16.6)], lampada=[(-6.2, 16.62), (-.4, 16.62), (2.4, 16.62), (7, 16.62), (-6, 7.35, 180), (-1.2, 7.35, 180), (2.9, 7.35, 180)])
    L.mount('desk', 8.1, 15.4, 0, 'Direzione')
    L.rear(10, 13.4, -90, [(19.4, -1), (19.4, 1), (19.9, 11.2), (12.2, 11.4), (11.5, 13.4)], (8.8, 13.4))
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
    for n, x in (('CarSport', -4.9), ('CarClassic', 3.9), ('CarSpider', 6.7)):   # in fila, muso alla vetrina
        L.car(n, x, 3.7, 180)
    # la moto in mostra sulla pedana, la parete delle corse, la pompa d'epoca, un angolo per aspettare
    L.put('PedanaMoto', 4.6, 8.4); L.put('Scooter', 4.6, 8.4, 35, y=.2, tint='CarF'); L.put('PareteCorse', 4.8, 11.63); L.put('PompaVecchia', 7.55, 10.4, 45); L.put('Sofa', -7.65, 5.6, -90); L.put('ToolBench', -1.1, 11.2); L.put('PlantPot', -7.7, 3.8, -90)
    for x, z in ((2.8, 7.0), (2.25, 2.1), (-3.2, 2.1)):
        L.put('LeggioAuto', x, z)
    L.put('WorkDesk', -5.4, 10, 0); L.act('cars', -5.4, 9.7, reach=2)
    L.spot(h, -1.8, 4, -90, 'buy'); L.spot(h, 1.8, 4.2, 90, 'buy')
    L.p.spots.append(dict(node=L.node(-5.4, 10.8), kind='clerk', place='cars', r=L.yaw))
    L.light(-4, 3.8, 5, 9, 11, 'EAF4FF'); L.light(4, 3.8, 5, 9, 11, 'EAF4FF')
    P.put('GasStation', 35, 52.6)
    # --- Viale nord: il rivale
    P.put('CasinoRoyal', 194, 80, 0)
    L = Local(P, 194, 80, 0, 'royal')
    P.places.append(dict(id='royal', title='Casinò Royal', x=194, z=80.25, r=0, w=4.4, cx=194, cz=90, y=L.up))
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
    # --- cornici di Borgo: seguono le curve della strada
    R = terrain.ROADS
    ring = list(reversed(R['EA'])) if m.dist(R['EA'][0], (0, -30)) < 1 else list(R['EA'])
    west = list(reversed(R['EA'])) + R['EF'][1:]
    row(P, house, west, 1, 13.5, lambda q: q[0] > -18.5 and q[1] > 60, ['House11', 'House2', 'House10', 'House7', 'House2', 'Police', 'House8', 'House6', 'House10', 'House9', 'House4', 'House3', 'House5', 'House8'], ['Wall2', 'Wall1', 'Wall4', '', '', '', '', '', '', '', '', 'Wall6', '', ''])
    row(P, house, [(18, 66), (57, 66)], 1, 0, None, ['House2', 'House6', 'House10', 'House9'], ['', '', 'Wall8', 'Wall3'])
    row(P, house, list(reversed(R['AC'])), 1, 6, lambda q: q[0] < 14, ['House12', 'House0', 'House8', 'House11', 'House2', 'House9', 'House10', 'House7'], ['', 'Wall5', 'Wall3', '', 'Wall7', 'Wall6', '', 'Wall0'])
    row(P, house, list(reversed(R['CG'])), 1, 7, lambda q: q[1] < 29, ['House2', 'House7', 'House1'], ['Wall7', 'Wall1', ''])
    # --- isolato del vicolo
    for n, x, t in (('House10', -20.8, 'Wall5'), ('House9', -11, 'Wall3'), ('House4', 11.5, ''), ('House11', 22.5, '')):
        house(n, x, -22, 0, t)
    house('House8', 36, -5, -90, 'Wall1')
    botteghe(P, shop)
    # --- caverna
    P.put('Cave', 0, -39.2, 180)
    L = Local(P, 0, -39.2, 180, 'cave')
    P.places.append(dict(id='cave', title='La caverna', x=0, z=-39, r=180, w=0, cx=0, cz=-46, y=0))
    L.act('bed', -2.7, 9.7, .5, 1.6); L.act('desk', 2.4, 10.0, .9, 1.7)
    L.mount('bed0', -2.7, 9.7, 180, 'Mattress'); L.mount('bed1', -2.7, 9.7, 180, 'Bed')
    for i, (x, z) in enumerate(((-2.8, 7.5), (-2.7, 5.3), (-2.3, 3.1))):   # un letto a testa: compaiono quando arriva gente
        L.mount(f'bed0:{i + 1}', x, z, 180, 'Mattress'); L.mount(f'bed1:{i + 1}', x, z, 180, 'Bed'); L.act('bed', x, z, .5, 1.6); P.acts[-1]['place'] = f'cave:{i + 1}'
    L.mount('light1', .6, 11.2, 0, 'Stove'); L.mount('safe1', -1.0, 11.6, 0, 'Safe')
    L.put('WorkDesk', 2.8, 10.0, 90); L.put('PareteZio', 3.4, 7.0, 90); L.put('AngoloCaffe', 2.85, 3.9, 90); L.put('TappetoSole', .5, 7.2, 0, .01); L.put('Crates', 2.35, 2.35, 70); L.put('Barrel', 2.1, 1.45)
    L.light(0, 2.3, 2, 7, 7); L.light(1.4, 2.2, 8.2, 9, 13, 'FFAE66'); L.light(-1.5, 2.2, 5.5, 8, 5, '7FB6C8'); L.light(2.5, 2.0, 7.0, 5, 9, 'FFC27A'); L.light(2.2, 1.7, 3.9, 4, 6, 'FFAE66')
    # il pavimento della caverna e' rialzato di 7 cm
    for q in P.items + P.mounts:
        if abs(q['x']) < 5 and -53 < q['z'] < -40.5:
            q['y'] = round(q['y'] + .07, 3)
    # --- vicolo: secondo tavolino per le tre carte
    P.places.append(dict(id='alley', title='Il vicolo', x=0, z=0, r=0, w=0, cx=0, cz=0, y=0))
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
    P.put('CafeSet', 4.35, -1.4, 80); P.put('Barrel', -4.7, 3.2); P.put('Barrel', -4.75, 2.45); P.put('Planter', -4.7, -4.1); P.put('Planter', 4.7, -4.2); P.put('Crates', 4.6, -9.8, 95); P.put('Hydrant', -3.75, 9.2); P.put('Lamp1', -3.75, -5.2); P.put('Lamp1', 3.75, 6.9); 
    P.put('Ivy', -5.95, -17.2, -90); P.put('Ivy', 7.95, 41, 90); P.put('Ivy', 7.95, 44.4, 90); P.put('Ivy', -36.05, -9.4, 90)
    P.put('Bicycle', -4.85, 11.2, 4, .14); P.put('Bicycle', -14.2, 17, 95); P.put('Bicycle', -20, 59.2, 80); P.put('Bicycle', 13.2, 27.1, 100)
    # --- parco
    P.put('Fountain', -22, 53, s=1.05)
    k = P.attach(-22, 59.9)
    ringn = [P.node(-22 + 4.3 * m.cos(i * m.tau / 8), 53 + 4.3 * m.sin(i * m.tau / 8)) for i in range(8)]
    for i in range(8):
        P.link(ringn[i], ringn[(i + 1) % 8])
    P.link(k, ringn[2]); g_ = P.node(-9.6, 57.4); P.link(P.attach(-6.1, 58.8), g_); P.link(g_, ringn[1]); s_ = [P.node(-9.65, z) for z in (42, 39.6)]; q_ = [P.node(-9.65, z) for z in (47.0, 48.4)]; P.link(s_[1], s_[0]); P.link(s_[0], q_[0]); P.link(q_[0], q_[1]); P.link(q_[1], ringn[0]); e_ = [P.node(-9.4, z) for z in (31.2, 36)]; P.link(P.attach(-6.1, 31.2), e_[0]); P.link(e_[0], e_[1]); P.link(e_[1], s_[1])
    for i, (x, z, r) in enumerate(((-26.6, 49.4, 0), (-14.6, 55.2, 180), (-15.4, 50.8, 0))):
        P.put('ParkBench', x, z, r + 180)
        q = P.node(x, 54.6 if z > 53 else z + .6)
        P.link(q, ringn[4 if x < -22 else 0])
        P.spots.append(dict(node=q, kind='sit', place='park', r=r + 180))
    r = random.Random(12)
    for i, (x, z) in enumerate(((-24.8, 57.4), (-29, 57), (-17, 57.4), (-10.4, 56.6), (-28, 48.6), (-16.4, 48.4), (-31.6, 53), (-26, 45.4), (-32, 45.4))):
        P.put(['TreeA', 'TreeB', 'TreeC'][i % 3], x, z, r.uniform(0, 360), s=r.uniform(.8, 1.1))
    for x, z in ((-18.8, 58), (-9.2, 50.2), (-9.4, 55), (-31, 50.6)):
        P.put('Bush', x, z, r.uniform(0, 360))
    for x in (-13.2, -10):
        P.put('Hedge', x, 57.2)
    P.put('Kiosk', -25.5, 59.0 - .4, 180) if False else None
    for x, z in ((-20, -2), (-18, -7), (-22, -8), (18.6, -1), (21.5, -5), (17.8, -8)):
        P.put(['TreeA', 'TreeB'][int(abs(z)) % 2], x, z, s=.85)
    P.put('ParkBench', 19.7, 1.6, 0); P.put('ParkBench', -20, 1.6, 0)
    # --- arredo lungo i marciapiedi: lampioni e alberi in aiuola si alternano, lontani da porte e strisce
    street(P, R['ED'], -1); street(P, R['ED'], 1); street(P, R['DC'], -1); street(P, R['DC'], 1)
    street(P, R['DF'], 1, 'Cypress', 9); street(P, R['DF'], -1, 'Cypress', 9)
    street(P, west, 1, 'TreeA', 13, 'Lamp2'); street(P, west, -1, 'TreeC', 13); street(P, R['AC'], -1, 'TreeB', 13, 'Lamp2'); street(P, R['AC'], 1, 'TreeC', 13)
    street(P, R['CG'], -1, 'TreeA', 13, 'Lamp2'); street(P, R['CG'], 1, 'TreeC', 13); street(P, R['FG'], 1); street(P, R['FG'], -1)
    for n, x, z, q in (('Mailbox', -25, 16.9, 0), ('Hydrant', 24, 17.0, 0), ('PhoneBox', 27.6, 27.12, 180), ('TrashCan', 12.2, 27, 0), ('TrashCan', -21.5, 17, 0), ('TrashCan', 34.6, 17, 0), ('Hydrant', -35, 27, 0), ('TrashCan', -14, 60.9, 0), ('Billboard', 60, 82, 20), ('Mailbox', 30, 60.9, 0)):
        P.put(n, x, z, q)
    # mercatino davanti al parco
    for i, x in enumerate((-15.4, -19.4)):
        P.put('MarketStall', x, 43.4, 0)
    for x, z in ((-8.6, -41), (8.2, -41.5), (-13, -49), (13.4, -50), (6.4, -37.6)):
        P.put('RockA', x, z, r.uniform(0, 360), s=r.uniform(.7, 1.3))
    for x, z in ((-4.6, -37), (4.6, -36.8), (-25, -44), (56, 90)):
        P.put('RockB', x, z, r.uniform(0, 360))
    for x, z in ((-6.5, -37.4), (9.8, -38.2), (-14.8, -39), (24, -40), (-37.5, -40)):
        P.put('Bush', x, z)
    for x, z in ((30, -24.4), (-15.4, -24.4), (50.3, 73.4)):
        P.put('Pole', x, z)
    # auto in sosta (colore variato nel gioco)
    def lot(x, z, yaw, cars):
        P.put('ParkingLot', x, z, yaw)
        q = m.radians(yaw)
        for i, n in enumerate(cars):
            if n:
                u = -7 + i * 2.8
                P.parked.append(dict(m=n, x=round(x + u * m.cos(q), 2), y=round(WALK + base(x, z), 3), z=round(z - u * m.sin(q), 2), r=yaw + (180 if i % 3 == 1 else 0)))
    # niente parcheggi dietro le case: di li' non passa nessuna strada
    lot(238.4, 54.4, 0, ('CarSpider', 'CarLimo', None, 'CarSport', None, 'CarSedan'))
    for x, z, q in ((-13.4, 17, 60), (-14.6, 17, 60), (182, 30.4, 80)):
        P.parked.append(dict(m='Scooter', x=x, y=round(WALK + base(x, z), 3), z=z, r=q))
    # lattine: primo gruzzolo
    for x, z in ((-3.6, 3.2), (3.4, -5.6), (-1.8, -9.3), (3.1, 8.4), (-4, -20), (1.6, -18), (-2.5, 14.8), (-12, 16.4), (12, 28.8), (-9.5, -36.6), (7, -24.4), (-18, 53.6), (-19.2, 50), (31, 58.4), (-36.4, 30), (36.8, 9), (-46.5, -9), (51, 13), (21, 72.4), (-20, 72.6)):
        P.cans.append(dict(x=x, y=0 if abs(x) < 5 and -26 < z < 17 else WALK, z=z))
    towns(P, house, shop)
    # i marciapiedi delle due zone si parlano attraverso il ponte e la galleria
    for z, w, e in ((22, 27.3, 142), (66, 71.25, 146)):
        prev = P.attach(50.1 if z == 22 else 60.4, w)
        for x in [73] + list(range(78, 142 if z == 22 else 128, 8)):
            q = P.node(x, w)
            P.link(prev, q)
            prev = q
        P.link(prev, P.attach(e, w))
    # passeggiata bassa: scalinata, chiosco, ruota, e in fondo il porto
    prev = P.attach(141.9, 29.2)
    for x, z in ((138.8, 29.2), (138.8, 31), (138.8, 34.2), (138.8, 38), (138.8, 39.6), (133.6, 39.6), (133.6, 30), (133.6, 20), (133.2, 10), (133.6, 0), (133.6, -10), (133.6, -18), (135, -26)):
        q = P.node(x, z, up=0 if x < 136 else None); P.link(prev, q); prev = q
    P.link(prev, P.attach(146.4, -30))
    prev = P.attach(190, 18.6)
    for x, z in ((190, 6), (190, -3.6), (190, -5.2), (190, -9.2), (190, -13.2), (190, -16)):
        q = P.node(x, z); P.link(prev, q); prev = q
    P.link(prev, P.attach(190, -29.6))
    P.close_rings()
    # nessun lampione davanti a un portone
    wide = [10, 10, 9, 12, 11, 12, 10, 10, 9, 10, 8, 9, 8, 8, 8, 8]; doors_ = []
    for it in P.items:
        if it['m'].startswith('House') and it['m'][5:].isdigit():
            q = m.radians(it['r']); u = (-wide[int(it['m'][5:])] / 2 + 1.5) * it['s']; doors_.append((it['x'] + u * m.cos(q) - .9 * m.sin(q), it['z'] - u * m.sin(q) - .9 * m.cos(q)))
    off_ = [(it['x'], it['z']) for it in P.items if it['m'] in ('Lamp1', 'Lamp2') and any(m.dist((it['x'], it['z']), q) < 2.6 for q in doors_)]
    keep_ = [not (s['sx'] < 1.2 and s['sz'] < 1.2 and any(m.dist((s['x'], s['z']), q) < .5 for q in off_)) for s in P.solids]
    stay_ = [k for k, it in enumerate(P.items) if not (it['m'] in ('Lamp1', 'Lamp2') and (it['x'], it['z']) in off_)]; ix_ = {k: n for n, k in enumerate(stay_)}
    P.owner[:] = [ix_.get(o, -1) for o, k in zip(P.owner, keep_) if k]; P.solids[:] = [s for s, k in zip(P.solids, keep_) if k]
    P.items[:] = [it for it in P.items if not (it['m'] in ('Lamp1', 'Lamp2') and (it['x'], it['z']) in off_)]; print('lampioni davanti ai portoni tolti', len(off_))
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
    beds(P)
    n, clash = P.prune()
    print('POTATI', n, 'SCONTRI', clash)
    return P


def frame(path, s, side, off):
    """Punto a distanza off dalla mezzeria e rotazione di chi guarda la strada. side: 1 sinistra, -1 destra."""
    L = path if isinstance(path, LineString) else LineString(path)
    a, b = L.interpolate(max(0, s - .4)), L.interpolate(min(L.length, s + .4))
    c = L.interpolate(s)
    u = np.array((b.x - a.x, b.y - a.y)); u /= np.linalg.norm(u)
    n = np.array((-u[1], u[0])) * side
    return float(c.x + n[0] * off), float(c.y + n[1] * off), m.degrees(m.atan2(n[0], n[1]))


def facing(path, x, side, off=8.):
    """Come frame, ma si sceglie il punto della strada con quella ascissa."""
    L = LineString(path)
    s = min(np.arange(0, L.length, .1), key=lambda q: abs(L.interpolate(q).x - x))
    return frame(L, s, side, off)


def row(P, house, path, side, start, stop, names, tints, off=8., gaps=(.5, .4, 2.0)):
    """Schiera di case che segue la strada, curve comprese."""
    f = LineString(path).offset_curve(off * side, join_style='mitre') if len(path) < 4 else LineString(path).offset_curve(off * side)
    if m.dist(f.coords[0], path[0]) > m.dist(f.coords[-1], path[0]):
        f = f.reverse()
    s, k = start, 0
    while k < len(names):
        n = names[k]
        w = P.size[n] if hasattr(P, 'size') else 10
        a = f.interpolate(s)
        e = s + w
        while e < f.length and m.dist((a.x, a.y), f.interpolate(e).coords[0]) < w:
            e += .05
        if e > f.length + .01:
            break
        b = f.interpolate(e)
        if stop and stop((b.x, b.y)):
            break
        d = np.array((b.x - a.x, b.y - a.y)); d /= np.linalg.norm(d)
        nn = np.array((-d[1], d[0])) * side
        house(n, (a.x + b.x) / 2, (a.y + b.y) / 2, m.degrees(m.atan2(nn[0], nn[1])), tints[k % len(tints)])
        s = e + gaps[k % len(gaps)]
        k += 1


def street(P, path, side, tree='TreeC', step=9, lamp='Lamp1', a=8, b=8):
    """Lampioni e alberi alternati sul filo del cordolo."""
    L = LineString(path)
    r = random.Random(int(L.length * 7) + side)
    s, k = a, 0
    stripes = [q for c in terrain.crossings() for q in (c[2], c[3])]
    doors = [(p['x'], p['z']) for p in P.places if p.get('w')]
    while s < L.length - b:
        x, z, yaw = frame(L, s, side, 5.05)
        near = lambda pts, d: any(m.dist((x, z), q) < d for q in pts)
        if near(stripes, 3.2) or near(doors, 4.2 if k % 2 else 3.8):
            s += 1.2
            continue
        # in salita niente aiuole: resterebbero storte
        steep = abs(terrain.road(x, z + .7) - terrain.road(x, z - .7)) > .05
        if k % 2 == 0 or steep and k % 4 == 1:
            P.put(lamp, x, z, yaw)
        elif steep:
            pass
        else:
            P.put(tree, x, z, r.uniform(0, 360), s=.62 if tree in ('TreeA', 'TreeB') else .72 if tree == 'TreeC' else .8)
        s += step / 2
        k += 1


def beds(P):
    """Nessun albero nell'asfalto: fuori dai prati ogni tronco riceve la sua aiuola, sulla strada viene tolto."""
    roads = terrain.unary_union([terrain.borgo_roads, terrain.riva_roads])
    keep, add = [], []
    out = set()
    stops = [(q['x'], q['z']) for q in P.items if q['m'] in ('BusStop', 'Kiosk')]
    for i, q in enumerate(P.items):
        if q['m'].startswith(('Tree', 'Pine', 'Cypress', 'Lamp', 'TrashCan')) and any(m.dist((q['x'], q['z']), s) < 3 for s in stops):
            out.add(i)
            continue
        if not q['m'].startswith(('Tree', 'Pine', 'Cypress')):
            continue
        c = Point(q['x'], q['z'])
        if roads.contains(c):
            out.add(i)
        elif not terrain.green.contains(c):
            L = min(terrain.line.values(), key=lambda g: g.distance(c))
            a, b = L.interpolate(L.project(c) - .5), L.interpolate(L.project(c) + .5)
            add.append((q['x'], q['z'], m.degrees(m.atan2(b.x - a.x, b.y - a.y))))
    P.items = [q for i, q in enumerate(P.items) if i not in out]
    ix = {o: n for n, o in enumerate(i for i in range(len(P.owner) + 9999) if i not in out)}
    P.solids, P.owner = [s for s, o in zip(P.solids, P.owner) if o not in out], [ix[o] if o >= 0 else o for o in P.owner if o not in out]
    P.beds = add
    print('AIUOLE', len(add), 'TOLTI DALLA STRADA', len(out))


def botteghe(P, shop):
    """Le quattro botteghe del vicolo: si entra in tutte."""
    def open_(id, title, model, x, z, yaw):
        L, h = shop(id, title, model, x, z, yaw)
        L.light(0, 2.9, 2.4, 7, 9); L.light(0, 2.9, 5.6, 7, 9)
        return L, h
    L, h = open_('osteria', 'Osteria', 'Osteria', -5.5, 0, -90)
    L.put('Bar', -1.5, 5.3); L.act('osteria', -1.5, 4.8); L.p.spots.append(dict(node=L.node(-1.5, 6.1), kind='clerk', place='osteria', r=L.yaw)); L.spot(h, -1.9, 4.0, 0, 'bar'); L.spot(h, -.7, 4.0, 0, 'bar')
    L, h = open_('lotto', 'Lotto e tabacchi', 'Lotto', -5.5, -8, -90)
    L.put('BancoLotto', -1.4, 5.3); L.act('lotto', -1.4, 4.9); L.p.spots.append(dict(node=L.node(-1.4, 6.1), kind='clerk', place='lotto', r=L.yaw)); L.spot(h, -.9, 4.1, 0, 'queue')
    L, h = open_('robi', 'Robivecchi', 'Robi', 5.5, 0, 90)
    L.put('BancoRobi', 1.2, 5.3); L.act('robi', 1.2, 4.9); L.p.spots.append(dict(node=L.node(1.2, 6.1), kind='clerk', place='robi', r=L.yaw)); L.spot(h, .9, 4.1, 0, 'queue')
    L, h = open_('farmacia', 'Farmacia', 'Farmacia', 5.5, -8, 90)
    L.put('BancoFarmacia', -1, 5.2); L.act('farmacia', -1, 4.8); L.p.spots.append(dict(node=L.node(-1, 6.0), kind='clerk', place='farmacia', r=L.yaw)); L.spot(h, -.6, 4.0, 0, 'queue')


# arredo degli interni: (modello, x, z, rotazione, quota, scala), nel sistema del locale
INSIDE = dict(
    market=[('WallShelf', -3.3, 7.5, 0, 1.05), ('WallShelf', -1.2, 7.5, 0, 1.05), ('Vending', 4.2, 1.4, 90), ('BreadShelf', -4.1, 1.3, -90), ('GumStand', -1.6, .95), ('BoxStack', -4.2, 6.9, 0, 0, .8), ('WallClock', .9, 7.55, 0, 2.7), ('OpenSign', -3, .5, 0, 2.95), ('TappetoOnde', 0, 1.7, 0, .02, .8), ('QuadroScossa', -4.62, 4.9, -90, 1.9), ('QuadroMenta', 1.9, 7.55, 0, 1.75), ('QuadroCaffe', 3.1, 7.55, 0, 1.75)],
    cafe=[('WineRack', -1.8, 7.36, 0, 0, .95), ('QuadroCaffe', 4.86, 3.1, 90, 1.95, 1.15), ('QuadroStella', 4.86, 4.7, 90, 1.95, 1.15), ('QuadroBorgo', -4.86, 2.9, -90, 1.95, 1.1), ('QuadroNives', -4.86, 4.3, -90, 1.95, 1.1), ('PlantPot', 4.6, 1.0), ('PlantPot', -4.6, 6.9), ('CoatStand', 1.7, 7.0), ('WallClock', 1.0, 7.55, 0, 2.6), ('TappetoSole', -2.9, 3.2, 0, .02), ('StringLights', 0, 4.2, 0, 3.35), ('OpenSign', 3.2, .5, 0, 2.95), ('GumStand', -4.6, 4.9)],
    pawn=[('Showcase', -2.4, 3.4, 90), ('GumStand', 2.0, 4.6), ('OldStuff', -4.0, 1.3), ('OldStuff', 3.1, 1.3), ('WallShelf', -2.8, 9.6, 0, 1.05), ('WallShelf', -.4, 9.6, 0, 1.05), ('QuadroStella', -4.86, 6.6, -90, 1.95, 1.1), ('QuadroRoyal', 4.86, 6.2, 90, 1.95, 1.1), ('WallClock', 1.6, 9.6, 0, 2.6), ('TappetoCarte', 0, 3.4, 0, .02), ('Jukebox', 4.3, 8.0, 90), ('CoatStand', -4.4, 8.8), ('OpenSign', -3, .5, 0, 2.95)],
    fashion=[('MirrorStand', -4.4, 6.5, -90), ('MirrorStand', 4.45, 5.9, 90), ('ShoeWall', .7, 9.55), ('DisplayTable', -.5, 6.5), ('TappetoFiore', 0, 3.0, 0, .02, 1.15), ('PlantPot', 4.3, 9.0), ('PlantPot', -4.4, 8.9), ('WallClock', 3.3, 9.6, 0, 2.6), ('QuadroNives', -4.62, 3.2, -90, 2.15, 1.1), ('QuadroRiva', 4.62, 3.2, 90, 2.15, 1.1), ('OpenSign', 3, .5, 0, 2.95), ('StringLights', 0, 5.2, 0, 3.35)],
    jewel=[('GumStand', 3.2, 6.6), ('QuadroRoyal', -3.6, 5.2, -90, 1.95, 1.2), ('QuadroRiva', 3.6, 5.2, 90, 1.95, 1.2), ('TappetoReale', 0, 3.2, 90, .02, 1.05), ('PlantPot', -3.3, 1.0), ('PlantPot', 3.3, 1.0), ('Chandelier', 0, 3.3, 0, 3.45, .7), ('MirrorStand', -2.9, 9.2), ('WallClock', 0, 9.6, 0, 2.6), ('Sofa', -.6, 9.0, 0, 0, .8)],
    cars=[('PlantPot', -7.7, 1.1), ('PlantPot', 7.7, 1.1), ('QuadroAuto', -3.3, 11.55, 0, 2.1, 1.4), ('QuadroRiva', -1.7, 11.55, 0, 2.1, 1.4), ('Vending', 1.0, 11.1), ('WallClock', -5.4, 11.55, 0, 2.9), ('TappetoOnde', -5.4, 8.7, 0, .055), ('Tires', -7.4, 8.4), ('CoatStand', -7.6, 10.9)],
    laundry=[('BoxStack', -5.1, 6.7, 0, 0, .8), ('WallClock', .4, 7.92, 0, 2.7), ('QuadroFesta', 2.1, 7.92, 0, 1.9, .95), ('PlantPot', -5.1, .95), ('PlantPot', 5.1, .95), ('QuadroMenta', -2.9, 7.92, 0, 1.9, .95), ('QuadroBorgo', -1.75, 7.92, 0, 1.9, .95), ('OpenSign', -3.2, .5, 0, 2.95), ('TappetoOnde', 0, 2.4, 0, .02, 1.1)],
    garage=[('BoxStack', 5.7, 5.0, 90), ('Vending', -6.25, 1.3, -90), ('WallClock', 1.6, 7.92, 0, 3.1), ('WallShelf', .1, 7.9, 0, 1.3), ('Tires', 3.2, 1.6, 90, 0, .9), ('QuadroAuto', 6.62, 2.9, 90, 2, 1.3), ('Barrel', -6.3, 5.4), ('Barrel', -6.3, 6.1)],
    pizzeria=[('WineRack', 2.4, 7.62), ('QuadroPizza', -7.1, 3.6, -90, 1.95, 1.3), ('QuadroRiva', -7.1, 5.3, -90, 1.95, 1.3), ('QuadroFesta', 7.1, 4.6, 90, 1.95, 1.3), ('PlantPot', 6.8, 1.0), ('PlantPot', -6.8, 1.0), ('StringLights', 0, 4.4, 0, 3.35, 1.3), ('CoatStand', 6.7, 6.4), ('WallClock', .3, 7.92, 0, 2.7), ('OpenSign', -4, .5, 0, 2.95), ('TappetoSole', 0, 2.3, 0, .02, 1.05)],
    gym=[('WallClock', .3, 6.92, 0, 3.3), ('Vending', 9.2, 6.0, 90), ('QuadroPugni', -2.3, 6.92, 0, 2.2, 1.35), ('QuadroScossa', -.9, 6.92, 0, 2.2, 1.1), ('MirrorStand', 9.4, 1.1, 90), ('LaundryBench', 6.0, 6.3), ('PlantPot', -9.1, 1.1), ('PunchBag', 7.7, 4.9), ('SaccoTelaio', 7.7, 4.9), ('QuadroTombola', 3, 6.92, 0, 2.15, 1.05)],
    club=[('Sofa', 9.2, 3.2, 90), ('Sofa', 9.2, 5.75, 90), ('Palm', -9.0, 1.2), ('DiscoPanca', -9.4, 3.59, -90), ('DiscoDivano', -.15, 6.54), ('DiscoInsegna', 3.6, 7.94, 0, 3.45), ('QuadroStella', -9.62, 2.71, -90, 2.3, 1.3), ('StringLights', -4.7, 3.4, 0, 4.2), ('StringLights', 4.7, 3.4, 0, 4.2), ('QuadroNives', 9.62, 7.2, 90, 2.3, 1.3), ('QuadroFesta', -9.62, 4.46, -90, 2.3, 1.3)],
    osteria=[('WineRack', -1.5, 7.36, 0, 0, .95), ('PizzaTable', 2.5, 2.4, 90), ('PizzaTable', 2.5, 4.9, 90), ('QuadroTombola', 3.6, 3.6, 90, 1.95), ('QuadroBorgo', -3.6, 2.2, -90, 1.95), ('QuadroPugni', -3.6, 3.4, -90, 1.95), ('PlantPot', -3.3, 1.0), ('StringLights', 0, 3.6, 0, 3.35, .9), ('CoatStand', 3.2, 7.2), ('OpenSign', 2.2, .5, 0, 2.95), ('WallClock', .4, 7.6, 0, 2.7)],
    lotto=[('CafeSet', 1.7, 3.3, 30), ('LottoWheel', 2.4, 5.9, 0), ('WallShelf', -2.4, 7.55, 0, 1.05), ('WallShelf', -.4, 7.55, 0, 1.05), ('Vending', 3.25, 1.5, 90), ('SlotMachine', -3.15, 2.0, -90), ('SlotMachine', -3.15, 3.3, -90), ('QuadroTombola', 1.75, 7.6, 0, 2.1, 1.1), ('QuadroFesta', 2.95, 7.6, 0, 2.1, 1.1), ('GumStand', -1.5, .95), ('OpenSign', 2.2, .5, 0, 2.95), ('WallClock', 3.62, 4.2, 90, 2.5)],
    robi=[('BoxStack', -1.5, 5.6, 0, 0, .8), ('DisplayTable', 2.2, 7.0 - .1, 0, 0, .7), ('OldStuff', -3.1, 1.5), ('OldStuff', -3.1, 6.8), ('WallShelf', -.6, 7.55, 0, 1.05), ('WallShelf', 1.6, 7.55, 0, 1.05), ('QuadroStella', -3.6, 3.2, -90, 1.9), ('QuadroAuto', -3.6, 4.35, -90, 1.9), ('QuadroRoyal', -3.6, 5.5, -90, 1.9), ('Jukebox', 3.1, 2.0, 90), ('Bicycle', -2.9, 4.2, 4, .02), ('TappetoCarte', .4, 2.6, 0, .02, .8), ('WallClock', 3.62, 4.6, 90, 2.3), ('MirrorStand', 3.3, 3.5, 90)],
    farmacia=[('DisplayTable', 1.9, 3.6, 90, 0, .8), ('GumStand', 1.6, 5.5), ('MedShelf', -2.2, 7.45), ('MedShelf', .3, 7.45), ('MedShelf', 3.45, 3.6, 90), ('MedShelf', -3.45, 2.6, -90), ('PlantPot', 3.0, 7.0), ('LaundryBench', 2.4, 1.2, 0, 0, .7), ('OpenSign', 2.2, .5, 0, 2.95), ('WallClock', 2.2, 7.6, 0, 2.7), ('PlantPot', -3.2, 1.0)],
    barber=[('BarberMirror', -3.95, 2.5, -90), ('BarberMirror', -3.95, 4.7, -90), ('BarberChair', -2.6, 2.5, 90), ('BarberChair', -2.6, 4.7, 90), ('Sofa', 3.7, 3.0, 90), ('WallShelf', 1.2, 8.55, 0, 1.05), ('PlantPot', 3.8, 1.0), ('PlantPot', -3.8, 7.9), ('WallClock', -.8, 8.6, 0, 2.7), ('QuadroBarba', 4.1, 5.0, 90, 1.95, 1.2), ('QuadroPugni', 4.1, 6.5, 90, 1.95, 1.2), ('CoatStand', 3.6, 7.9), ('TappetoScacchi', .8, 4.4, 90, .02, 1.1), ('OpenSign', 2.4, .5, 0, 2.95)])


def furnish(P):
    where = {p['id']: p for p in P.places}
    for id, rows in INSIDE.items():
        q = where[id]
        c, s = m.cos(m.radians(q['r'])), m.sin(m.radians(q['r']))
        L = Local(P, q['x'] - .16 * s, q['z'] - .16 * c, q['r'], id)
        for name, x, z, *o in rows:
            o = o + [0, 0, 1][len(o):]
            L.put(name, x, z, o[0], o[1], o[2])


def species(P):
    """Sei specie in piu', distribuite per zona: pini marittimi e ulivi sulla riviera, platani e ciliegi nei viali, betulle e salici in collina e vicino all'acqua."""
    size = dict(TreePino=(1, .9), TreePlatano=(1, .82), TreeBetulla=(1, .9), TreeCiliegio=(1, .92), TreeOlivo=(1, .95), TreeSalice=(1, .85))
    n = 0
    for q in P.items:
        if q['m'] not in ('TreeA', 'TreeB', 'TreeC'):
            continue
        n += 1
        k = (int(abs(q['x'] * 7.3) + abs(q['z'] * 3.1)) + n) % 6
        if q['x'] > terrain.EAST:
            to = ('TreeBetulla', None, 'TreeOlivo', 'TreePino', None, 'TreeCiliegio')[k]
        elif terrain.WATER.distance(Point(q['x'], q['z'])) < 14:
            to = ('TreePino', 'TreeSalice', 'TreePino', None, 'TreeOlivo', 'TreePino')[k]
        elif q['m'] == 'TreeC':
            to = ('TreeCiliegio', None, 'TreeOlivo', 'TreeCiliegio', None, 'TreeBetulla')[k]
        else:
            to = ('TreePlatano', None, 'TreeBetulla', 'TreePlatano', 'TreeSalice' if k and q['x'] < 100 else None, 'TreePino')[k]
        if to:
            q['m'] = to; q['s'] = round(q['s'] * size[to][1], 3)


# (modello, x, z, rotazione, scala, raggio di scoperta): un esemplare solo per ognuno
WONDERS = (('CinemaStella', 230.4, -14.2, 90, 1, 12), ('Rotonda', 211.6, -11.6, 0, 1, 9), ('Bocciofila', -20, -4, 90, 1, 8), ('Serra', 20, -4, 0, 1, 8), ('BarcaSecca', 250, -48, 78, 1, 12), ('Skatepark', 273.6, -46.4, 0, 1, 13),
           ('Mongolfiera', 280, 24, 0, 1, 12), ('Domino', 280, 74, 0, 1, 10), ('Tram', 57, 82, 90, 1, 11), ('Aereo', -53, 89, 35, 1, 12), ('Osservatorio', 46, 98, 0, 1, 10), ('Labirinto', 152, 102, 0, .82, 13), ('Faro', 54.5, -46.5, 200, 1, 12))


def wonders(P):
    """I luoghi da scoprire. Si posano prima dei cortili, che riempiono solo cio' che avanza; alberi e siepi si fanno da parte."""
    from shapely.geometry import box as rect_
    from shapely.affinity import rotate, translate
    P.finds, P.zones = [], []
    for n, x, z, yaw, s, reach in WONDERS:
        q = [c for c in P.models[n]]
        hx = max(abs(a) + sx / 2 for a, b, c, sx, sy, sz, r in q) * s + .8; hz = max(abs(c) + sz / 2 for a, b, c, sx, sy, sz, r in q) * s + .8
        hx, hz = max(hx, 3), max(hz, 3); g = translate(rotate(rect_(-hx, -hz, hx, hz), -yaw, origin=(0, 0)), x, z)
        gone = [k for k, i in enumerate(P.items) if i['m'].startswith(('Tree', 'Pine', 'Cypress', 'Bush', 'Rock', 'Planter', 'Bougain', 'TrashCan', 'Barrel', 'Crates')) and g.contains(Point(i['x'], i['z']))]
        if gone:
            spots = [(P.items[k]['x'], P.items[k]['z']) for k in gone]
            P.solids[:] = [s for s in P.solids if s['sx'] > 3 or s['sz'] > 3 or not any(m.dist((s['x'], s['z']), q) < .9 for q in spots)]
            P.items[:] = [i for k, i in enumerate(P.items) if k not in set(gone)]
        # niente sovrapposizioni con palazzi, strade o sentieri
        bad = [i['m'] for i in P.items if i['m'].startswith('House') and g.distance(Point(i['x'], i['z'])) < 3]
        cut = sum(1 for a, b in P.edges if LineString([(P.nodes[a]['x'], P.nodes[a]['z']), (P.nodes[b]['x'], P.nodes[b]['z'] + .01)]).intersects(g))
        h = [base(a, b) for a, b in list(g.exterior.coords)[:4]]
        P.zones.append(g); P.put(n, x, z, yaw, s=s)
        W = Local(P, x, z, yaw, n.lower())
        if n == 'CinemaStella':   # poltroncine vere: ci si siede
            for v, up in ((3.5, 0), (2.4, 0), (.7, .18), (-.4, .18), (-2.2, .36), (-3.3, .36), (-5.0, .54)):
                for u in (-2.95, 2.95):
                    a, b = W.w(u, v); P.put('FilaCinema', a, b, yaw + 180, y=WALK + up)
        elif n == 'Mongolfiera':
            P.put('MongolfieraPali', x, z)
        elif n == 'Rotonda':
            for u in (-6.5, 6.5):
                a, b = W.w(u, 0); P.put('ParkBench', a, b, yaw + (90 if u > 0 else -90))
        P.finds.append(dict(id=n, x=x, y=round(base(x, z) + WALK, 2), z=z, reach=reach + 0.))
        print('LUOGO', n, 'tolti', len(gone), 'case', bad, 'sentieri tagliati', cut, 'dislivello', round(max(h) - min(h), 2), 'sull acqua' if terrain.WATER.intersects(g) else '', 'su strada' if terrain.unary_union([terrain.borgo_roads, terrain.riva_roads]).intersects(g) else '')
    for x, y, z, c, w in ((230.5, 4, -14, 'FFC27A', 16), (57, 7, 79, 'FFC27A', 14), (152, 8, 102, 'FFE2AE', 9), (280, 8, 74, 'FFE2AE', 9), (274, 4, -47, 'BFE0FF', 14), (50, 13, -52, 'FFE2AE', 26)):
        P.lights.append(dict(x=x, y=y, z=z, range=17, power=w, color=c, night=1))


def corners(P):
    """Un pezzo unico vicino a ogni angolo, e gli sportelli del conto comune: si cerca il primo posto davvero libero."""
    import angoli
    from shapely.affinity import rotate, translate
    from shapely.geometry import box as rect_
    from shapely.strtree import STRtree
    roads = terrain.unary_union([terrain.borgo_roads, terrain.riva_roads]); lots = terrain.unary_union([q[0] for q in terrain.PADS])
    from shapely.prepared import prep
    lost = []; kerb, ground_ = prep(roads.buffer(.5)), prep(lots); edge = roads.boundary
    for n, x0, z0, w, d in angoli.CORNERS:
        best = None
        for slack, lane, reach, grid in ((.3, .75, 16, .5), (.04, .48, 20, .25)):
          if best:
            break
          busy = [translate(rotate(rect_(-s['sx'] / 2, -s['sz'] / 2, s['sx'] / 2, s['sz'] / 2), -s['r'], origin=(0, 0)), s['x'], s['z']).buffer(slack) for s in P.solids if s['sx'] < 60 and s['sz'] < 60 and s['sy'] > .3 and m.dist((s['x'], s['z']), (x0, z0)) < 45]
          busy += [LineString([(P.nodes[a]['x'], P.nodes[a]['z']), (P.nodes[b]['x'] + .01, P.nodes[b]['z'])]).buffer(lane) for a, b in P.edges if m.dist((P.nodes[a]['x'], P.nodes[a]['z']), (x0, z0)) < 60]
          busy += [LineString([(q['x'], q['z']) for q in r['p']]).buffer(.9) for r in P.rears] + [Point(q['x'], q['z']).buffer(1.7) for q in P.acts if q['kind'] != 'dock'] + [Point(q['x'], q['z']).buffer(2.3) for q in P.parked] + [Point(q['x'], q['z']).buffer(1.9) for q in P.places if q['w'] > 0] + [Point(q['x'], q['z']).buffer(1.1) for q in P.items if q['m'].startswith(('Tree', 'Pine', 'Cyp', 'Bush', 'Lamp', 'Fountain')) or 'Light' in q['m']]
          tree_ = STRtree(busy); best = None
          for i in range(-int(reach / grid), int(reach / grid) + 1):
              for j in range(-int(reach / grid), int(reach / grid) + 1):
                  x, z = x0 + i * grid, z0 + j * grid; far = m.hypot(i, j) * grid
                  if far > reach or best and far >= best[0]:
                      continue
                  p = Point(x, z); c = edge.interpolate(edge.project(p)); dist = c.distance(p)
                  if not ground_.contains(p) or dist > 9 or dist < (2.4 if n == 'Bancomat' else w * .5):   # lo sportello sta contro il muro, il marciapiede resta davanti
                      continue
                  yaw = m.degrees(m.atan2(x - c.x, z - c.y)); r = translate(rotate(rect_(-w / 2, -d / 2, w / 2, d / 2), -yaw, origin=(0, 0)), x, z)
                  if kerb.intersects(r) or not ground_.contains(r) or any(busy[k].intersects(r) for k in tree_.query(r)) or any(z_.intersects(r) for z_ in P.zones):
                      continue
                  h = [base(a, b) for a, b in list(r.exterior.coords)[:4] + [(x, z)]]
                  if max(h) - min(h) < .1:
                      best = (far, x, z, yaw)
        if not best:
            lost.append(n); continue
        _, x, z, yaw = best; P.put(n, x, z, yaw)
        if n == 'Bancomat':
            a = m.radians(yaw); up = base(x, z) + WALK; P.acts.append(dict(kind='atm', place='atm', x=round(x - .5 * m.sin(a), 2), y=round(up + 1.1, 3), z=round(z - .5 * m.cos(a), 2), reach=2.0)); P.lights.append(dict(x=round(x - 1.1 * m.sin(a), 2), y=round(up + 2.2, 2), z=round(z - 1.1 * m.cos(a), 2), range=5, power=5, color='BFF5D8', night=1))
        print('ANGOLO', n, round(x, 1), round(z, 1), 'a', round(best[0], 1))
    print('ANGOLI SENZA POSTO', lost)


# I bordi della citta': poche zone, ognuna con un senso, e verde in mezzo. (nome, [(pezzo, x, z, verso)]); verso puo' essere un punto da guardare
YARDS = (
    ('giardinetti, dietro la grotta', [('Altalena', -59.2, -32.5, 90), ('ParkBench', -57, -38.4, (-57, -46)), ('ParkBench', -55.4, -27.6, (-59, -32)), ('Lamp1', -54.4, -37.4, 0)]),
    ('prato del faro', [('ParkBench', 43.6, -48.6, (54.5, -46.5)), ('ParkBench', 50.4, -45.6, (54.5, -46.5)), ('Lamp1', 46, -46.2, 0)]),
    ('merenda sul lago', [('Pergola', 60.6, -16.2, 90), ('Grigliata', 62.4, -22.4, 180), ('ParkBench', 66.4, -10.6, (74, -10)), ('ParkBench', 65.6, 2.4, (74, 2)), ('Lamp1', 65.8, -4.4, 0)]),
    ('campo sportivo', [('Campetto', -30.6, 97.4, 0), ('PingPong', -41.4, 98.2, 0), ('ParkBench', -36.8, 95.4, (-30, 97)), ('ParkBench', -36.8, 99.6, (-41, 98)), ('Lamp1', -36.6, 92.6, 0)]),
    ('prato dell\'osservatorio', [('ParkBench', 39.4, 97, (46, 98)), ('ParkBench', 50.6, 92.4, (46, 98)), ('Lamp1', 41.4, 92.4, 0)]),
    ('giardino del labirinto', [('ParkBench', 141.4, 101.4, (152, 101.4)), ('ParkBench', 141.4, 95.2, (152, 98)), ('Lamp1', 141.4, 91.6, 0)]),
    ('stenditoi dietro le case di Riva', [('Stendino', 217, 90.4, 0), ('Stendino', 223.4, 90.4, 0), ('Stendino', 229.8, 90.4, 0), ('ParkBench', 235.8, 90, (229, 90))]),
    ('giochi di Riva', [('Altalena', 258.6, 95.4, 0), ('PingPong', 267.6, 95.2, 0), ('ParkBench', 252.8, 95.2, (258, 95)), ('ParkBench', 263.6, 90.6, (263, 96)), ('Lamp1', 255.4, 90.6, 0)]),
    ('prato della mongolfiera', [('ParkBench', 273.4, 27.6, (280, 24)), ('ParkBench', 274.8, 18.4, (280, 24))]),
)


def garden(kind, x, z, yaw=0):
    """Un giardinetto intorno a (x, z). Cinque modi di stare fuori, nessuno uguale al vicino; yaw gira tutto l'insieme."""
    sets = {
        # la domenica in famiglia: brace, tavolo sotto le luci, siepe alle spalle
        'griglia': [('TavoloPicnic', 0, 0, 0), ('Barbecue', -2.5, 1.1, 200), ('LuciGiardino', 0, .2, 0), ('Siepe', 0, 3.2, 0), ('Nano', 2.2, 2.3, 20), ('Vialetto', .4, -3.9, 0)],
        # il pomeriggio al sole: due sdraio, ombrellone, piscinetta, staccionata
        'sole': [('Sdraio', -1.1, 0, 180), ('Sdraio', .5, .1, 172), ('Umbrella', -.3, .7, 0), ('Piscinetta', 2.9, -1.0, 0), ('Staccionata', -.2, 2.7, 0), ('Nano', -2.6, 1.7, -30)],
        # la sera attorno al fuoco
        'fuoco': [('Braciere', 0, 0, 0), ('ParkBench', 0, 2.5, (0, 0)), ('ParkBench', -2.9, .2, (0, 0)), ('Siepe', .1, 3.6, 0), ('Lamp1', 2.6, 2.6, 0)],
        # il gazebo coi vasi
        'gazebo': [('Gazebo', 0, 0, 0), ('Planter', -2.7, -1.7, 0), ('Planter', 2.7, -1.7, 0), ('Siepe', 0, 3.2, 0), ('Vialetto', 0, -4.8, 0), ('ParkBench', 3.2, 1.0, (0, 0))],
        # dolce far niente
        'amaca': [('Amaca', -.4, .2, 0), ('Dondolo', 3.3, .6, 35), ('Staccionata', -.6, 2.3, 0), ('Nano', 1.5, -1.3, 10), ('CafeSet', 1.7, 1.5, 30)]}
    a = m.radians(yaw); c, k = m.cos(a), m.sin(a); out = []
    for n, u, v, w in sets[kind]:
        out.append((n, x + u * c + v * k, z - u * k + v * c, (x, z) if isinstance(w, tuple) else w + yaw))
    return f'giardinetto {kind} {x:.0f} {z:.0f}', out


YARDS += tuple(garden(*g) for g in (
    ('griglia', -55, -46), ('amaca', -43, -47), ('fuoco', -32, -47.5), ('sole', -18, -48), ('griglia', -55, 77, 90), ('gazebo', -43.5, 86), ('amaca', -28, 89), ('fuoco', -57, 68, 90), ('sole', 32, 91.5), ('gazebo', 64, 91.5), ('griglia', 46.5, 86.5),
    ('sole', 64.5, -31.5, -90), ('fuoco', 57.5, -39.5), ('griglia', 137, 84.5), ('amaca', 147.5, 88), ('gazebo', 168, 90.5), ('fuoco', 159, 89.5), ('griglia', 245, 90), ('gazebo', 268, 82), ('sole', 258.5, 84.5), ('amaca', 274, 91),
    ('griglia', 269, -29, 90), ('sole', 271, -17, 90), ('gazebo', 261.5, -37), ('amaca', 274, -6, 90), ('fuoco', 273, -38), ('sole', 217, -48), ('griglia', 227, -47.5), ('fuoco', 209.5, -48), ('amaca', 239.5, -46.5), ('griglia', 254, -42),
    ('fuoco', 239, 0), ('sole', 216, 0), ('amaca', 170, 0), ('sole', -58, -22, 90), ('amaca', -55, 94)))
# dove il monte comincia davvero: oltre, tutto finirebbe dentro la roccia
FOOT_ = dict(south=-51.8, north=102.8, west=-65.0)


def props_mouth():
    import props
    return props.MOUTH


def backs(P):
    """Bordi composti: le zone di YARDS al loro posto, una fila d'alberi ai piedi del monte, e nient'altro."""
    from shapely.affinity import rotate, translate
    from shapely.geometry import box as rect_
    from shapely.strtree import STRtree
    size = {n: (max(abs(a) + sx / 2 for a, b, c, sx, sy, sz, r in P.models[n]), max(abs(c) + sz / 2 for a, b, c, sx, sy, sz, r in P.models[n])) for n in {q[0] for _, row in YARDS for q in row} if P.models.get(n)}
    size.update(Vialetto=(.45, 2.6), LuciGiardino=(2.8, 2.5), Umbrella=(.3, .3), Nano=(.25, .25), Planter=(.5, .5), CafeSet=(.95, .95), Piscinetta=(1.6, 1.6), Altalena=(3.7, 2.1), Campetto=(4.2, 3.4), PingPong=(2.0, 3.4), Orto=(2.5, 1.95), OrtoZucche=(2.45, 1.95), OrtoGirasoli=(2.45, 1.95), OrtoFagioli=(2.4, 1.85), Pergola=(2.5, 1.9), Grigliata=(2.4, 1.6), Stendino=(2.7, 1.1), ParkBench=(1.0, .5), Lamp1=(.3, .3), Pollaio=(2.8, 1.9), Baracca=(1.8, 1.6), Arnie=(1.6, 1.0), Legnaia=(1.7, .8))
    busy = [translate(rotate(rect_(-s['sx'] / 2, -s['sz'] / 2, s['sx'] / 2, s['sz'] / 2), -s['r'], origin=(0, 0)), s['x'], s['z']).buffer(.35) for s in P.solids if s['sx'] < 60 and s['sz'] < 60 and s['sy'] > .3]
    busy += [LineString([(P.nodes[a]['x'], P.nodes[a]['z']), (P.nodes[b]['x'] + .01, P.nodes[b]['z'])]).buffer(.9) for a, b in P.edges]
    busy += [LineString([(q['x'], q['z']) for q in r_['p']]).buffer(1.0) for r_ in P.rears] + [Point(q['x'], q['z']).buffer(1.6) for q in P.items if q['m'].startswith(('Tree', 'Pine', 'Cyp'))]
    busy += [Point(i['x'], i['z']).buffer(1.8) for i in P.acts] + [Point(i['x'], i['z']).buffer(2.6) for i in P.parked]
    trail = terrain._lane.buffer(4.4).union(terrain._foot.buffer(2.8)); busy += [trail]   # sulla strada bianca e sulla scaletta non si pianta niente
    lots = terrain.unary_union([q[0] for q in terrain.PADS])
    room = lots.intersection(rect_(FOOT_['west'], FOOT_['south'], terrain.EAST - 1.2, FOOT_['north'])).difference(terrain.WATER.buffer(2.2)).difference(terrain.unary_union([terrain.borgo_roads, terrain.riva_roads]).buffer(terrain.SIDE + .3))
    tree_ = STRtree(busy); put_ = []; lost = []
    lawn_ = terrain.unary_union(terrain.GREEN)
    for side, (x0, L) in props_mouth().items():   # la roccia agli imbocchi della galleria occupa il suo posto
        P.zones.append(rect_(min(x0, x0 + side * (L + 1.2)), 47, max(x0, x0 + side * (L + 1.2)), 56.6)); P.zones.append(rect_(min(x0, x0 + side * (L + 1.2)), 75.4, max(x0, x0 + side * (L + 1.2)), 108))
    # gli alberi che stavano contro la vecchia parete lasciano il posto alla roccia
    import props
    def buried(x, z):
        return any(0 < (x - x0) * side < props.lean(side, z) + 1.6 and z > 47 for side, (x0, _) in props.MOUTH.items())
    off = {k for k, i in enumerate(P.items) if i['m'].startswith(('Tree', 'Pine', 'Cypress', 'Bush', 'Rock', 'Lamp')) and buried(i['x'], i['z']) or i['m'].startswith(('Tree', 'Pine', 'Cypress', 'Bush', 'Rock')) and trail.buffer(-.9).contains(Point(i['x'], i['z']))}; spots = [(P.items[k]['x'], P.items[k]['z']) for k in off]
    P.solids[:] = [s for s in P.solids if s['sx'] > 3 or not any(m.dist((s['x'], s['z']), q) < .5 for q in spots)]; P.items[:] = [i for k, i in enumerate(P.items) if k not in off]; print('ROCCIA alberi tolti', len(off))
    for name, row in YARDS:
        for n, x0, z0, way in row:
            w, d = size[n]; best = None; over = n in ('LuciGiardino', 'Vialetto', 'Umbrella')
            for i in range(-6, 7):
                for j in range(-6, 7):
                    x, z = x0 + i * .4, z0 + j * .4; far = m.hypot(i, j)
                    if best and far >= best[0]:
                        continue
                    yaw = way if not isinstance(way, tuple) else m.degrees(m.atan2(x - way[0], z - way[1])) + 180
                    g = translate(rotate(rect_(-w, -d, w, d), -yaw, origin=(0, 0)), x, z)
                    if not room.contains(g) or not lawn_.buffer(.4).contains(g) or any(busy[k].intersects(g) for k in tree_.query(g)) or not over and any(q.intersects(g) for q in put_) or any(q.intersects(g) for q in P.zones):
                        continue
                    h = [base(a, b) for a, b in list(g.exterior.coords)[:4] + [(x, z)]]
                    if max(h) - min(h) < .12:
                        best = (far, x, z, yaw, g)
            if not best:
                lost.append((name, n)); continue
            P.put(n, best[1], best[2], best[3])
            if not over:
                put_.append(best[4].buffer(.2 if name.startswith('giardinetto') else .45))
            if n in ('Lamp1', 'LuciGiardino', 'Braciere'):
                P.lights.append(dict(x=round(best[1], 2), y=round(base(best[1], best[2]) + WALK + 3.1, 3), z=round(best[2], 2), range=11, power=11, color='FFB870', night=1))
    # la fascia: boschetti della stessa specie ai piedi del monte, che ne nascondono l'attacco
    r = random.Random(77); rim = []
    rim += [(x, FOOT_['south'] + .5, 0) for x in range(-62, 58, 5)] + [(x, FOOT_['north'] - .5, 0) for x in range(-62, 72, 5)] + [(FOOT_['west'] + .5, z, 1) for z in range(-48, 102, 5)]
    rim += [(x, FOOT_['south'] + .5, 0) for x in range(146, 284, 5)] + [(x, FOOT_['north'] - .5, 0) for x in range(130, 284, 5)] + [(terrain.EAST - 2.4, z, 1) for z in range(-48, 102, 5)]
    group = {}; n_ = 0; kerbs = terrain.unary_union([terrain.borgo_roads, terrain.riva_roads]).buffer(5)
    for k, (x, z, side) in enumerate(rim):
        x += r.uniform(-1.3, 1.3) * (1 - side) + (r.uniform(0, 1.2) if side and x < 0 else -r.uniform(0, 1.2) if side else 0); z += r.uniform(-1.3, 1.3) * side + (0 if side else r.uniform(0, 1.2) * (1 if z < 0 else -1))
        kind = group.setdefault(k // 4, r.choice(('PineA', 'PineB', 'PineA', 'TreeB', 'TreeA')))
        g = Point(x, z).buffer(1.5)
        if not lawn_.contains(Point(x, z).buffer(.5)) or kerbs.intersects(g) or any(busy[q].intersects(g) for q in tree_.query(g)) or any(q.intersects(g) for q in put_) or any(q.intersects(Point(x, z).buffer(2.2)) for q in P.zones) or terrain.WATER.buffer(2).intersects(g):
            continue
        P.put(kind, x, z, r.uniform(0, 360), s=r.uniform(.85, 1.2)); n_ += 1
        if r.random() < .5:   # sottobosco solo sotto gli alberi
            a = r.uniform(0, m.tau); u, v = x + 1.9 * m.cos(a), z + 1.9 * m.sin(a); q = Point(u, v).buffer(.9)
            if lawn_.contains(q) and room.contains(q) and not any(busy[i].intersects(q) for i in tree_.query(q)) and not any(i.intersects(q) for i in put_) and not any(i.intersects(q) for i in P.zones):
                P.put('Bush', u, v, r.uniform(0, 360), s=r.uniform(.8, 1.1))
    # un cespuglio da solo sul lastricato non ha senso: resta solo dove c'e' prato
    off = [k for k, i in enumerate(P.items) if i['m'] == 'Bush' and i['x'] < terrain.EAST and not lawn_.buffer(-.4).contains(Point(i['x'], i['z']))]
    spots = [(P.items[k]['x'], P.items[k]['z']) for k in off]
    P.solids[:] = [s for s in P.solids if s['sx'] > 3 or not any(m.dist((s['x'], s['z']), q) < .5 for q in spots)]
    P.items[:] = [i for k, i in enumerate(P.items) if k not in set(off)]
    print('BORDI pezzi', len(put_), 'alberi', n_, 'cespugli tolti', len(off), 'SENZA POSTO', lost)


def tunnel_lights(P):
    for i in range(6):
        x = 79 + i * 8.6
        P.lights.append(dict(x=round(x, 2), y=round(terrain.pipe(x) + 4.0, 2), z=66, range=13, power=17, color='FFD39A', night=0))


def litter(P):
    """Cose da raccattare: lattine, sigarette, pacchetti. Stanno dove passa o si ferma la gente."""
    r = random.Random(41)
    kinds = ('CanBent', 'Cicca', 'CanFlat', 'Cicca', 'Can', 'CanFlat', 'Cicca', 'CanBent', 'Pacchetto')
    box_ = [(s['x'], s['z'], max(s['sx'], s['sz']) * .5 + .25) for s in P.solids]
    out = [dict(c, m='Can' if i % 2 else 'CanBent') for i, c in enumerate(P.cans)]

    def drop(x, z):
        if any(abs(x - a) < k and abs(z - b) < k for a, b, k in box_ if k < 9) or any(m.dist((x, z), (c['x'], c['z'])) < 2.4 for c in out) or terrain.WATER.buffer(.6).contains(Point(x, z)):
            return
        out.append(dict(x=round(x, 2), y=round(base(x, z) + WALK, 3), z=round(z, 2), m=kinds[len(out) % len(kinds)]))
    for i in P.items:
        if i['m'] in ('ParkBench', 'BusStop', 'TrashCan', 'CafeSet', 'Vending', 'Kiosk') and r.random() < .55 and abs(i['y'] - base(i['x'], i['z']) - WALK) < .1:
            a = r.uniform(0, m.tau); drop(i['x'] + 1.15 * m.cos(a), i['z'] + 1.15 * m.sin(a))
    for k, L in terrain.line.items():
        if k in ('CH', 'GT'):
            continue
        for s in range(9, int(L.length) - 8, 17):
            s += r.uniform(-4, 4); a, b = L.interpolate(s), L.interpolate(s + .5)
            u = (b.x - a.x, b.y - a.y); n = m.hypot(*u); o = r.choice((-1, 1)) * r.uniform(5.0, 7.3)
            x, z = a.x - u[1] / n * o, a.y + u[0] / n * o
            if terrain.padded(x, z):
                drop(x, z)
    P.cans = out


def meadows(P):
    """Erba alta e fiori sui prati, a riquadri di 44 metri cosi' si disegna solo cio' che si vede."""
    import props
    r = random.Random(17)
    cell = {}
    block = {}
    for s in P.solids:
        if s['sx'] > 60 or s['sz'] > 60 or s['y'] + s['sy'] / 2 < base(s['x'], s['z']) + .22:
            continue   # il suolo stesso non e' un ostacolo
        k = m.hypot(s['sx'], s['sz']) / 2
        for i in range(int((s['x'] - k) // 4), int((s['x'] + k) // 4) + 1):
            for j in range(int((s['z'] - k) // 4), int((s['z'] + k) // 4) + 1):
                block.setdefault((i, j), []).append(s)
    from shapely.prepared import prep as prep_
    flat_, seen_ = [], {}
    for q in P.items:
        n = q['m']
        if n in ('Ground', 'Country', 'Bridge', 'Raccordi', 'Tunnel', 'Mountains', 'Forest', 'Waterfall', 'Splash', 'Cave') or n.startswith(('House', 'Meadow', 'Tree', 'Pine', 'Cyp', 'Bush', 'Flower')) or n not in props.ALL:
            continue
        if n not in seen_:
            M_ = props.ALL[n](); pol = []
            for f in M_.f:
                c = [M_.v[i] for i in f]
                if max(v[1] for v in c) < .3:
                    g = Polygon([(v[0], v[2]) for v in c])
                    if g.is_valid and g.area > .004:
                        pol.append(g)
            seen_[n] = terrain.unary_union(pol).buffer(.02).buffer(.14) if pol else None
        if seen_[n] is not None and seen_[n].area > .25:
            from shapely.affinity import rotate as rot_, translate as mov_, scale as sc_
            flat_.append(mov_(rot_(sc_(seen_[n], q['s'], q['s'], origin=(0, 0)), -q['r'], origin=(0, 0)), q['x'], q['z']))
    flat_ = prep_(terrain.unary_union(flat_))
    way = [LineString([(P.nodes[a]['x'], P.nodes[a]['z']), (P.nodes[b]['x'], P.nodes[b]['z'])]) for a, b in P.edges]
    from shapely.strtree import STRtree
    tree_ = STRtree(way)

    def free(x, z):
        for s in block.get((int(x // 4), int(z // 4)), []):
            a = m.radians(s['r']); dx, dz = x - s['x'], z - s['z']
            u, v = dx * m.cos(a) - dz * m.sin(a), dx * m.sin(a) + dz * m.cos(a)
            if abs(u) < s['sx'] / 2 + .12 and abs(v) < s['sz'] / 2 + .12:
                return False
        q = Point(x, z)
        return way[tree_.nearest(q)].distance(q) > .75 and not flat_.contains(q)

    from shapely.prepared import prep
    # le lame si piegano fino a 15 cm: il ciuffo nasce a un palmo abbondante dal bordo del prato
    inside = prep(terrain.unary_union([q.buffer(-.3) for g in terrain.GREEN for q in terrain.parts(g)]).difference(terrain.PAVED.buffer(.3)))
    zone_ = lambda x, z: (inside.contains(Point(x, z)) if terrain.padded(x, z) else terrain.unary_union([terrain.borgo_roads, terrain.riva_roads]).distance(Point(x, z)) > 9) and free(x, z) if x < terrain.EAST else min(terrain._lane.distance(Point(x, z)) - 1.4, terrain._foot.distance(Point(x, z))) > 1.2 and free(x, z)

    # la prova del nove: guardando dall'alto, sotto ogni ciuffo ci dev'essere prato vero, a quella quota. Mai acqua, ponte, muri o strada
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree
    V, F, T = [], [], []
    for M in (ground(), country(), props.ALL['Bridge'](), props.ALL['Tunnel']()):
        n = len(V); V += [Vector(q) for q in M.v]; F += [tuple(n + i for i in f) for f in M.f]; T += [M.slots[k] if isinstance(k, int) else k for k in M.mat]
    top = BVHTree.FromPolygons(V, F)
    wet = prep(terrain.WATER.buffer(.7))

    def soil(x, y, z):
        if x < terrain.EAST and wet.contains(Point(x, z)):
            return False
        hit, _, k, _ = top.ray_cast(Vector((x, y + 1.6, z)), Vector((0, -1, 0)), 4)
        return hit is not None and T[k] in ('Grass', 'Alpine') and -.09 < y - hit.y < .16

    laid = prep(terrain.unary_union(P.zones))
    lawn_ = lambda x, z, y=None: (y is None or soil(x, y, z)) and not laid.contains(Point(x, z)) and zone_(x, z)

    def seed(x, y, z, k):
        cell.setdefault((int(x // 44), int(z // 44)), []).append((x, y, z, k))
    for g in terrain.GREEN:
        for q in terrain.parts(g):
            a, b, c, d = q.bounds
            rim = q.exterior
            for i in range(int((c - a) / 1.3) + 1):
                for j in range(int((d - b) / 1.3) + 1):
                    x, z = a + i * 1.3 + r.uniform(-.6, .6), b + j * 1.3 + r.uniform(-.6, .6)
                    e = Point(x, z)
                    if lawn_(x, z, base(x, z) + WALK):
                        seed(x, base(x, z) + WALK + .02, z, .9 if rim.distance(e) < 1 else .35)
    # le pendici attorno alla citta' fioriscono anche loro
    for x, y, z, _ in props.mountain_spots(2600, 31):
        if y < 11 and x < terrain.EAST and not terrain.padded(x, z) and terrain.WATER.distance(Point(x, z)) > 2 and free(x, z) and soil(x, y, z):
            seed(x, y - .02, z, r.uniform(.4, 1)); cell[(int(x // 44), int(z // 44))][-1] += (True,)
    for i in range(5200):
        x, z = r.uniform(terrain.EAST + 1.5, 346), r.uniform(-50, 100)
        e = Point(x, z); d = min(terrain._lane.distance(e), terrain._foot.distance(e) + 1)
        if 2.5 < d < 17 and free(x, z) and soil(x, terrain.hill(x, z), z):
            seed(x, terrain.hill(x, z) - .03, z, r.uniform(.3, 1))
    out = []
    for n, (k, q) in enumerate(sorted(cell.items())):
        name = f'Meadow{n}'
        out.append(props.meadow(name, q, n + 1, lawn_))
        P.items.append(dict(m=name, x=0, y=0, z=0, r=0, s=1., tint=''))
    for M in props.erbetta(next(q for q in P.items if q['m'] == 'Cave')):
        out.append(M); P.items.append(dict(m=M.name, x=0, y=0, z=0, r=0, s=1., tint=''))
    return out


def centre(P):
    """Piazza centrale davanti al Royal: fontana in mezzo, ruota a est, baracconi e mercato tutt'attorno."""
    cx, cz = 193.6, 45
    P.put('Fountain', cx, cz, s=1.2)
    for a in (45, 135, 225, 315):
        q = m.radians(a)
        P.put('ParkBench', cx + 7.0 * m.sin(q), cz + 7.0 * m.cos(q), a + 180)
    P.put('FerrisWheel', 203.4, 45, 90, s=.62); P.acts.append(dict(kind='ferris', place='riva', x=200.4, y=6.2, z=45, reach=2.5))
    # luna park lungo il fianco del club
    P.put('FairHammer', 184.3, 38.6, -90); P.put('FairCandy', 184.2, 43.4, -90); P.put('FairShoot', 184.1, 49.0, -90)
    for k, z, w in (('forza', 38.6, 185.1), ('fiera', 43.4, 185.4), ('tiro', 49.0, 185.4)):
        P.acts.append(dict(kind=k, place='fiera', x=w, y=6.2, z=z, reach=2.5))
    # mercato: a nord verso il Royal, a sud verso il viale
    for n, x, z, q in (('StallFruit', 188.2, 55.8, 0), ('StallCheese', 192.4, 55.8, 0), ('StallFlower', 196.6, 55.8, 0), ('StallBooks', 189.4, 34.2, 180), ('StallFruit', 198.2, 35.5, 180)):
        P.put(n, x, z, q)
    # pennoni agli angoli e festoni che convergono sulla fontana
    poles = [(187.6, 37.0), (199.2, 37.4), (187.6, 53.0), (199.2, 53.0)]
    for x, z in poles:
        P.put('FairPole', x, z)
    for (a, b), (c, d) in ((poles[0], poles[1]), (poles[2], poles[3]), (poles[0], poles[2]), (poles[1], poles[3])):
        L_ = m.dist((a, b), (c, d))
        P.put('StringLights', (a + c) / 2, (b + d) / 2, m.degrees(m.atan2(-(d - b), c - a)), 4.55, L_ / 8)
    for x, z in ((187, 57.6), (200.6, 57.6), (187, 32.8), (201.4, 33.4)):
        P.put('Palm', x, z, s=1.7) if z > 50 else P.put('Planter', x, z, s=1.1)
    for x, z in ((190.0, 51.7), (197.2, 51.7), (190.0, 38.3), (197.2, 38.3)):
        P.put('FlowerBed', x, z, 0 if z > 45 else 180)
    # chi vende sta dietro al banco
    for x, z, q in ((188.2, 56.62, 0), (192.4, 56.62, 0), (196.6, 56.62, 0), (189.4, 33.38, 180), (198.2, 34.68, 180)):
        P.spots.append(dict(node=P.node(x, z), kind='clerk', place='fiera', r=q))
    for x, z, c in ((188, 40, 'FF9AC4'), (188, 50, 'FFC27A'), (199, 40, 'FFC27A'), (199, 50, 'FF9AC4'), (193.6, 55, 'FFC27A'), (193.6, 35.4, 'FFC27A')):
        P.lights.append(dict(x=x, y=terrain.HI + 4.4, z=z, range=13, power=20, color=c, night=1))
    # anello di passeggio attorno alla fontana, agganciato ai marciapiedi
    ring_ = [P.node(cx + 4.9 * m.sin(m.radians(a)), cz + 4.9 * m.cos(m.radians(a))) for a in range(0, 360, 45)]
    for a, b in zip(ring_, ring_[1:] + ring_[:1]):
        P.link(a, b)
    out = [P.node(cx, 52.6), P.node(cx, 37.6)]
    P.link(ring_[0], out[0]); P.link(ring_[4], out[1])
    P.link(out[1], P.attach(cx, 30)); n_ = P.node(190.3, 53.9); m_ = P.node(194.5, 53.9)
    P.link(out[0], n_); P.link(out[0], m_); P.link(m_, P.node(194.5, 57.8)); P.link(P.node(194.5, 57.8), P.attach(194.5, 61))
    for x, z, q, kind, way in ((186.2, 43.0, -90, 'buy', 6), (187.0, 44.4, -100, 'queue', 6), (186.2, 48.6, -90, 'buy', 6), (187.0, 47.4, -80, 'queue', 6), (186.8, 39.6, -90, 'queue', 5), (199.8, 46.8, 90, 'queue', 2), (199.6, 43.4, 90, 'queue', 2), (199.4, 48.4, 100, 'queue', 1)):
        i = P.node(x, z); P.link(ring_[way], i); P.spots.append(dict(node=i, kind=kind, place='fiera', r=q))
    for x, z, q, way in ((188.4, 54.5, 0, n_), (192.0, 54.5, 0, n_), (196.4, 54.5, 0, m_), (189.6, 35.5, 180, out[1]), (198.0, 36.8, 180, out[1])):
        i = P.node(x, z); P.link(way, i); P.spots.append(dict(node=i, kind='buy', place='fiera', r=q))


def towns(P, house, shop):
    """Riva d'Oro: citta' alta col Royal e il viale obliquo, porto in basso, passeggiata lungo il canale."""
    R = terrain.ROADS
    r = random.Random(21)
    avenue, shore = R['HK'] + R['KL'][1:], R['HS'] + R['SL'][1:]
    # ------------------------------------------------ porto: officina, magazzino
    L, h = shop('garage', 'Officina', 'Garage', *facing(shore, 169, 1), 3.4)
    L.car('CarClassic', -3.4, 3.8); L.put('CarrelloAttrezzi', -1.75, 5.4, 90); L.put('Compressore', -6.1, 3.3, -90); L.put('ToolBench', -4.6, 7.35); L.put('Tires', 5.6, 2.2); L.put('BancoOfficina', 1.6, 6.5); L.act('venue', 1.6, 6.1); L.dock(-6)
    L.p.spots.append(dict(node=L.node(1.6, 7.2), kind='clerk', place='garage', r=L.yaw))
    L.spot(h, .6, 5.2, 0, 'queue'); L.spot(h, 4.4, 3.8, 180, 'buy')
    L.mount('backdoor', 5.2, 8.08, 0)
    L.goods(dict(slot=[(-5.85, 9.6 + i * 1.3, -90) for i in range(4)] + [(-3.2, 8.65, 180), (-1.9, 8.65, 180)], blackjack=[(-2.1, 12.4), (1.7, 12.4)], jukebox=[(.7, 15.2)], bar=[(5.35, 12.2, 90)], sofa=[(-1.7, 15.3)], palm=[(5.9, 15.2), (-6.1, 15.1)]))
    L.arredo(0, piano=[(-2.1, 12.1), (1.7, 12.1)], tavolino=[(1.0, 9.5)], bottiglie=[(6.55, 12.2, 90)], neon=[(-1.7, 15.6)], lampada=[(-3.2, 15.62), (1.9, 15.62), (.6, 8.35, 180), (3.0, 8.35, 180)])
    L.act('fix', -4.6, 6.7, 1.1, 1.9)
    L.mount('desk', 3.5, 14.9, 0, 'Direzione')
    L.rear(-4.4, 16, 180, [(-8.6, -1), (-8.6, 17.4), (-4.4, 17.5)], (-4.4, 14.9))
    L.light(-3.5, 3.4, 4, 9, 10); L.light(3.5, 3.4, 4, 9, 10); L.light(0, 3.4, 12, 10, 12, 'FFB070')
    house('House4', *facing(shore, 203, 1), 'Wall6'); house('House13', *facing(shore, 212.6, 1), 'Wall3')
    x, z, q = 118.2, -24.6, 238.
    P.put('Warehouse', x, z, q)
    L = Local(P, x, z, q, 'depot')
    a, b = L.w(0, 6)
    c, d = L.w(-5.35, -1.1)   # lo sportello dell'ingrosso: il portone e' un'altra cosa
    P.places.append(dict(id='depot', title='Magazzino', x=round(c, 2), z=round(d, 2), r=q, w=0, cx=round(a, 2), cz=round(b, 2), y=round(L.up, 2)))
    L.act('depot', -5.35, -.9, reach=2.6)
    for u, v, w in ((6.4, 1.0, 0), (7.6, .8, 8), (-7.8, .8, 0)):
        L.put('SlotCrate', u, v, w)
    house('House8', *facing(shore, 182, 1), 'Wall9')
    row(P, house, shore, -1, 62, lambda q: q[0] > 238, ['House10', 'House11', 'House13', 'House12', 'House10', 'House11'], ['Wall5', 'Wall1', 'Wall9', 'Wall0', '', 'Wall6'])
    for x, z, q, t in ((146.5, -42, 14, 'CarC'), (150.4, -46, 80, 'CarA'), (143.6, -48.6, 4, 'CarG'), (131.4, -45.6, 24, 'CarA'), (127, -42.4, 24, 'CarC')):
        P.put('Container', x, z, q, tint=t)
    for x, z in ((132.6, -34), (134, -34.4), (133.2, -35.6)):
        P.put('Barrel', x, z)
    P.put('Crates', 132.8, -30, 30); P.put('Crates', 142, -37, 70)
    # ------------------------------------------------ viale: barbiere, club, pizzeria
    L, h = shop('barber', 'Barbiere', 'Barber', *facing(avenue, 163.4, -1))
    L.act('barber', -2.4, 3.6, reach=2.2); L.p.spots.append(dict(node=L.node(-1.4, 6.2), kind='clerk', place='barber', r=L.yaw)); L.spot(h, 2.4, 3.0, 90, 'queue')
    L.light(-1, 3, 3, 8, 10); L.light(1, 3, 6.5, 8, 10)
    house('House2', *facing(avenue, 173.6, -1), 'Wall8'); house('House8', *facing(avenue, 205.4, -1), 'Wall0'); house('House10', *facing(avenue, 220.6, -1), ''); house('House11', *facing(avenue, 229.8, -1), 'Wall6'); house('House6', *facing(avenue, 241, -1), 'Wall4'); house('House13', *facing(avenue, 250.4, -1), 'Wall9')
    L, h = shop('club', 'Club Luna Rossa', 'Club', *facing(avenue, 170.4, 1), 2.4)
    L.put('DanceFloor', -4.7, 3.4); L.put('DjBooth', -4.7, 6.9); L.put('Bar', 3.6, 6.0); L.act('venue', 3.6, 5.1, reach=2); L.dock(-8.8)
    L.p.spots.append(dict(node=L.node(3.6, 6.75), kind='clerk', place='club', r=L.yaw))
    L.spot(h, -3.6, 3, 40, 'table'); L.spot(h, -5.8, 4, -60, 'table'); L.spot(h, 2.6, 4.5, 0, 'bar'); L.spot(h, 4.6, 4.5, 0, 'bar')
    L.mount('backdoor', 8, 8.08, 0)
    L.goods(dict(vip=[(6.9, 2.55)], slot=[(-8.85, 9.4 + i * 1.25, -90) for i in range(8)], baccarat=[(-5, 12.6), (-5, 16.9)], blackjack=[(4.6, 17.0)], dice=[(4.8, 12.9)], roulette=[(-.2, 16.2), (-.2, 12.2)], wheel=[(0, 20.9)], bar=[(5.2, 20.5)], sofa=[(9, 16.4, 90), (-5.4, 21)], chandelier=[(-2.4, 14.4), (3.4, 15), (0, 19)], jukebox=[(-9, 20.1, -90)], aquarium=[(2.3, 21.4)], palm=[(9.2, 12.4), (-9.1, 21.3), (-2.9, 21.3)]))
    L.arredo(0, separe=[(-1.6, 9.2, 180), (2.0, 9.2, 180), (5.2, 9.2, 180)], tavolino=[(8.0, 14.2), (-2.6, 19.0), (-7.0, 19.4)], piano=[(-5, 12.3), (-5, 16.6), (-.2, 16.2), (4.8, 12.9), (4.6, 16.7)], colonna=[(7.4, 18.3)], acquario=[(-2.55, 14.4), (2.2, 14.6)], luna=[(9.62, 16.4, 90)], specchi=[(-5, 12.6), (5.6, 11)], dadi=[(9.2, 10.8)], vaso=[(-3.68, 8.8)], cordone=[(8.0, 9.9, 90)], neon=[(0, 21.55), (-5.4, 21.55)], bottiglie=[(5.2, 21.58)], lampada=[(-7.3, 21.6), (-3.4, 21.6), (2.3, 21.6), (-3.4, 8.35, 180), (.2, 8.35, 180), (3.6, 8.35, 180)])
    L.mount('desk', -5.2, 9.25, 180, 'Direzione')
    L.rear(8.6, 22, 180, [(11.6, -1), (11.6, 23.4), (8.6, 23.5)], (8.6, 20.8))
    for x, z, c in ((-5, 3.5, 'FF5FA8'), (4, 4, '7FD0FF'), (-5, 11, 'FFB070'), (3, 11, 'FFB070'), (-5, 17, 'FFB070'), (4, 18, 'FFB070')):
        L.light(x, 3.7, z, 10, 12, c)
    # ------------------------------------------------ il Palace, a Borgo, in fondo al viale
    L, h = shop('palace', 'Fortuna Palace', 'Palace', 0, 77, 0, 3.6)
    L.act('venue', -12.4, 3.4, reach=2.6); L.dock(-9)
    L.goods(dict(slot=[(s * x, z, q) for s in (-1, 1) for x in (6.2, 7.5, 8.8) for z, q in ((13.4, 0), (14.4, 180))] + [(s * x, z, q) for s in (-1, 1) for x in (6.2, 7.5, 8.8) for z, q in ((6.8, 0), (7.8, 180))], wheel=[(0, 22.3), (4.6, 22.3)], bar=[(-9, 21.6)], statue=[(0, 11.5)],
                 palm=[(-2.7, 1.5), (2.7, 1.5), (-13.7, 12.4), (13.6, 16.8), (-2.7, 19.6), (2.5, 19.6), (-13.7, 18), (-13.7, 6.6)], aquarium=[(13.9, 19, 90)], sofa=[(8.9, 22.6)], chandelier=[(0, 7), (0, 16.6)], jukebox=[(13.6, 21.8, 90)]))
    L.arredo(0, colonna=[(s * 4.2, z) for s in (-1, 1) for z in (4.6, 17.4)], acquario=[(s * 4.2, 10.6) for s in (-1, 1)], dadi=[(-13.5, 20.2)], vaso=[(13.6, 1.8), (-13.6, 1.3)], cordone=[(s * 2.15, z, 90) for s in (-1, 1) for z in (3.6, 5.9)], separe=[(-13.5, 9.6, -90), (-13.5, 15.2, -90), (13.5, 14.4, 90), (-6.8, 1.5, 180), (6.8, 1.5, 180), (10.6, 1.5, 180)], cassa=[(-12.8, 3.4, -90)],
             tavolino=[(-11.0, 18.3), (-6.4, 18.3), (6.6, 18.3), (10.8, 18.3), (8.7, 4.0), (-8.7, 4.0), (0, 14.4)], piano=[(-7.5, 7.3), (7.5, 7.3), (-7.5, 13.9), (7.5, 13.9), (4.6, 20.2), (0, 20.2)], bottiglie=[(-9, 23.58)], neon=[(-4.4, 23.58), (8.9, 23.58)], lampada=[(-2, 23.6), (2.3, 23.6), (11.6, 23.6), (-12.2, 23.6)])
    L.goods(dict(blackjack=[(-7.6, 5.2), (-2.6, 5.2), (2.6, 5.2), (7.6, 5.2)], baccarat=[(-7.6, 11), (-2.6, 11), (8.3, 11)], roulette=[(3.4, 11), (3.4, 15.6), (8.8, 16)], dice=[(-3.6, 16), (-8.4, 16)], bar=[(-9, 21.6)], sofa=[(7, 22.6), (-13.6, 16, -90)], chandelier=[(0, 8.4)], jukebox=[(13.6, 20.6, 90)]), 4.6)
    L.arredo(4.6, colonna=[(-5.1, 8.1), (5.4, 8.1)], acquario=[(0, 13.5)], dadi=[(13.6, 2)], vaso=[(-13.6, 2), (-13.6, 13.4)], separe=[(13.5, 14.4, 90), (13.5, 17.6, 90), (-13.5, 19.6, -90), (3.2, 22.6)], tavolino=[(.2, 19.6), (4.6, 19.6), (-4.4, 19.8), (10.6, 19.4), (10.6, 3.4)], piano=[(x, z) for x in (-7.6, -2.6) for z in (4.9, 10.7)] + [(2.6, 4.9), (7.6, 4.9), (3.4, 10.9), (8.3, 10.7), (3.4, 15.6), (8.8, 16)], bottiglie=[(-9, 23.58)], neon=[(-4, 23.58), (7, 23.58)], lampada=[(-1.6, 23.6), (1.2, 23.6), (5.2, 23.6), (11.6, 23.6)])
    # terzo piano: i tavoli davanti alle finestre, dietro la sala VIP col palco, i podi e i divani
    L.goods(dict(poker=[(-4.85, 4.4), (1.1, 4.4), (7.05, 4.4)], blackjack=[(-10.1, 4.4)], roulette=[(12.3, 4.4)], bar=[(-9, 21.6)], sofa=[(-4.4, 22.8), (10.6, 22.8), (13.9, 11.6, 90)], aquarium=[(13.2, 22.9), (10.9, 16.2, 90)], chandelier=[(3, 7.4)]), 9.2)
    L.arredo(9.2, colonna=[(-4.3, 9), (10.3, 9)], acquario=[(-8.9, 9.6)], dadi=[(13.6, 18.6)], vaso=[(-13.6, 2), (13.6, 1.6)], separe=[(13.5, 8.4, 90), (13.5, 15.8, 90), (-13.5, 15.4, -90), (-13.5, 19.4, -90)], tavolino=[(-8.6, 13.2), (-8.8, 17), (10.6, 18.4), (-6.4, 9.6), (-5.2, 17.2)], cordone=[(-4.85, 7.2), (1.1, 7.2), (7.05, 7.2)], piano=[(-4.85, 4.4), (1.1, 4.4), (7.05, 4.4), (-10.1, 4.2), (12.3, 4.4)], bottiglie=[(-9, 23.58)], neon=[(-4.4, 23.58)], lampada=[(-6.2, 23.6), (-2.7, 23.6), (9.2, 23.6), (12, 23.6)], palco=[(3, 21)], podio=[(-5.2, 13.2), (11.2, 13.2)], divano=[(-1.5, 16.2, -90), (-1.5, 13.1, -90), (7.5, 16.2, 90), (7.5, 13.1, 90), (.9, 10.2, 180), (5.1, 10.2, 180)])
    for k in range(3):
        for x in (-8, 0, 8):
            for z in (6, 16):
                L.light(x, k * 4.6 + 3.6, z, 11, 13, 'FFC98C')
        for z, n in ((3.4, 'QuadroNives'), (14, 'QuadroRoyal'), (17.4, 'QuadroRiva'), (20.6, 'QuadroStella')):
            for s in (-1, 1):
                L.put(n, s * 14.58, z, 90 * s, k * 4.6 + 2.1, 1.3)
        for x in (-11.4, 11.4):
            L.put('PlantPot', x, 1.2, 0, k * 4.6, 1.3)
        L.put('TappetoReale', 0, 3.2 if k else 4.4, 0, k * 4.6 + .06, 1.5); L.put('TappetoCarte', -9, 18.8, 0, k * 4.6 + .06, 1.3)
        L.put('WallClock', -12.6 if k == 2 else 0, 23.6, 0, k * 4.6 + 3.2, 1.6)
    for x in (-13, 0, 13):
        for y in (4, 11):
            P.lights.append(dict(x=x, y=y, z=72, range=16, power=34, color='FFC27A', night=1))
    for x in (-13.4, 13.4):
        P.put('Palm', x, 74.8, s=1.9)
    # ------------------------------------------------ cornici della citta' alta
    row(P, house, R['TR'], 1, 1.5, lambda q: q[0] > 176.4, ['House9', 'House10', 'House2'], ['Wall9', '', 'Wall5'])
    row(P, house, R['RL'], 1, 1.6, lambda q: q[1] < 22, ['House3', 'House0', 'House9', 'House6', 'House2', 'House7', 'House8'], ['', 'Wall9', 'Wall1', '', 'Wall5', 'Wall8', ''])
    house('House12', *frame(R['KR'], 20.5, -1, 8.4), 'Wall3'); house('House10', *frame(R['KR'], 10.6, -1, 8.4), 'Wall8')
    for q, side, tree, lamp in ((R['HK'], -1, 'TreeC', 'Lamp1'), (R['HK'], 1, 'TreeC', 'Lamp1'), (R['KL'], -1, 'TreeC', 'Lamp1'), (R['KL'], 1, 'TreeC', 'Lamp1'), (R['TR'], 1, 'Cypress', 'Lamp1'), (R['TR'], -1, 'TreeC', 'Lamp1'), (R['RL'], 1, 'TreeA', 'Lamp2'), (R['RL'], -1, 'TreeC', 'Lamp1'), (R['KR'], 1, 'Cypress', 'Lamp1'), (R['KR'], -1, 'Cypress', 'Lamp1'), (R['HT'], -1, 'TreeC', 'Lamp1'), (shore, 1, 'TreeB', 'Lamp2'), (shore, -1, 'TreeA', 'Lamp1')):
        street(P, q, side, tree, 12, lamp)
    centre(P)
    # belvedere sul porto: panchine, vasi, tavolini
    for x, z, q in ((184.8, -3.4, 0), (195.2, -3.4, 0), (185.4, 9, 90), (194.6, 9, -90)):
        P.put('ParkBench', x, z, q)
    for x, z in ((184.4, 13.2), (195.6, 13.2), (184.4, 4), (195.6, 4)):
        P.put('Planter', x, z, s=1.1)
    for x, z in ((186.4, 16.6), (193.6, 16.6), (186.2, .6), (193.8, .6)):
        P.put('CafeSet', x, z, r.uniform(0, 90)); P.put('Umbrella', x + .55, z + .5)
    # ------------------------------------------------ passeggiata sotto il ponte
    P.quay = True
    # magazzini dei pescatori nel muro, fiori che scendono dalla strada
    for i, z in enumerate((7,)):   # la porta del Principale
        P.put('QuayArch', 140.22, z, 90); P.lights.append(dict(x=139.6, y=2.8, z=z, range=7, power=9, color='FFC27A', night=1))
    for z in (.5, 3.4, 12.6):
        P.put('Bougainvillea', 140.2 if z < 20 else 140.2, z, 90, (terrain.slope(z) if z < 16 else 5) + .5) if z < 16 else None
    P.put('Crates', 137.6, 5.5, 14); P.put('Barrel', 138.6, 9.8)
    for z in (-14, .6, 14.6):
        P.put('Palm', 138.4, z, 0, s=1.7)
    for x, z in ((132.4, -7.5), (132.2, 35), (130.8, 42.4)):
        P.put('ParkBench', x, z, -90)
    for x, z in ((132.4, -10.4), (132.2, 31.4), (130.8, 39.4)):
        P.put('Planter', x, z)
    P.put('Kiosk', 138.6, 43.4, 90); P.put('CafeSet', 135.6, 40.6, 20); P.put('CafeSet', 135.2, 45.2, -20); P.put('Umbrella', 136.3, 40.4); P.put('Umbrella', 135.9, 45.4)
    for z in (17, 28):
        P.lights.append(dict(x=135, y=3.6, z=z, range=13, power=16, color='FFB870', night=1))
    for i in range(3):
        P.put('Sunbed', 137.6, -10.4 + i * 3.1, -90); P.put('Umbrella', 138.5, -8.9 + i * 3.1) if i < 3 else None
    for x, z in ((128.6, -20), (132.6, -4), (131.6, 33.4), (130.4, 45)):
        P.put('Lamp1', x, z, -90)
    P.quay = False
    for x, z, k in PIERS:
        for i in range(2):
            P.put('Pier', x + k * i * 10, z, 90 if k > 0 else -90, WALK + (terrain.shore_y(x, z) if x < 90 else 0), up=0)
        P.put('PierHead', x, z, 90 if k > 0 else -90, WALK, up=0)
        P.owner.append(-1); P.solids.append(dict(x=x + k * 20.2, y=1, z=z, sx=.4, sy=2.6, sz=3.4, r=0))
    for n, x, z, q, s in (('FishingBoat', 85, -1.6, 90, 1), ('FishingBoat', 87, -8.6, -88, 1), ('FishingBoat', 100.4, 33.6, 0, 1), ('Yacht', 117, 12.4, 88, 1), ('Yacht', 86, -36, 200, 1), ('FishingBoat', 77, 11, 4, .8), ('NoteBuoy', 95, -19, 0, 1), ('NoteBuoy', 96, 14, 0, 1)):
        P.put(n, x, z, q, -1.5 if n == 'NoteBuoy' else -1.35, s, up=0)
    for x, z, k in PIERS:
        for s in (-1, 1):
            P.owner.append(-1); P.solids.append(dict(x=x + k * 1, y=1, z=z + s * 2.05, sx=2.4, sy=2.6, sz=1.0, r=0))
    # ------------------------------------------------ molo: magazzino in punta, gru e casse
    L = Local(P, 108.4, -18.2, 238, 'molo')
    P.put('Crane', 124.8, -33.4, 60)
    # ------------------------------------------------ collina: ville, mulino, belvedere
    for n, x, z, yy, rad, tint in (('House12', 0, 0, 0, 0, ''),):
        pass
    for (x, z, y, rad), n, tint in zip(terrain.VILLAS, ('House12', 'House13', 'House14', 'Windmill'), ('Wall6', 'Wall9', 'Wall3', '')):
        c = terrain._lane.interpolate(terrain._lane.project(Point(x, z)))
        q = m.atan2(x - c.x, z - c.y)
        k = 3.4 if n != 'Windmill' else 0
        P.put(n, x - k * m.sin(q), z - k * m.cos(q), m.degrees(q), tint=tint)
    # in cima: tavolo e brace per chi sale, cannocchiale verso le luci della citta'
    P.put('TavoloPicnic', 321.4, 29.4, 80); P.put('Barbecue', 320.4, 33.2, 50); P.put('Cannocchiale', 310.2, 32.2, 270); P.put('Nano', 319.4, 24.6, 120)
    for x, z in ((310.4, 24.4), (309.6, 29.4)):
        P.put('ParkBench', x, z, 90)
    P.put('Lamp1', 309.4, 26.8)
    for i in range(3, len(terrain.LANE) - 3, 9):
        a, b = terrain.LANE[i], terrain.LANE[i + 1]
        u = (b[0] - a[0], b[1] - a[1]); l = m.hypot(*u)
        k = 3.0 * (1 if i % 2 else -1)
        P.put('Lamp1', a[0] - u[1] / l * k, a[1] + u[0] / l * k)
    for i in range(150):
        x, z = r.uniform(terrain.EAST + 2, 344), r.uniform(-44, 98)
        d = min(terrain._lane.distance(Point(x, z)), terrain._foot.distance(Point(x, z)) + 1.0)
        if d < 5.2 or any(m.dist((x, z), v[:2]) < v[3] + 2.4 for v in terrain.VILLAS):
            continue
        P.put(['PineA', 'TreeA', 'PineB', 'TreeB', 'RockA', 'Bush', 'TreeC'][i % 7], x, z, r.uniform(0, 360), y=-.16, s=r.uniform(.8, 1.15))
    # verde, cartelli, fermate
    for x, z in ((226, 42), (222, 52), (68, 40), (69, 52), (64, 2), (70, -8), (68, 33), (136, 55), (132, 57), (156.6, 46), (155.8, 54), (252, 50), (164, 2), (176, 1), (210, 2), (222, 0.6)):
        P.put(['TreeA', 'PineA', 'TreeB', 'Cypress', 'TreeC'][int(abs(x + z)) % 5], x, z, r.uniform(0, 360), s=r.uniform(.8, 1.1))
    for x, z in ((160, -1), (170, -2), (181, 0), (201, -1), (215, -2), (229, 0), (246, -1), (158, 48)):
        P.put('Bush', x, z, r.uniform(0, 360))
    for q, x, side in ((avenue, 183, -1), (avenue, 208, 1), (shore, 176, 1), (R['TR'], 160, -1)):
        P.put('TrashCan', *facing(q, x, side, 5.1))
    P.put('Hydrant', *facing(avenue, 180, 1, 5.1)); P.put('Mailbox', *facing(avenue, 224, 1, 5.1)); P.put('PhoneBox', *facing(R['TR'], 157.6, -1, 5.3))
    x, z, q = facing(avenue, 184.6, -1, 5.3)
    P.put('BusStop', x, z, 0); P.acts.append(dict(kind='bus', place='riva', x=round(x, 2), y=round(1.2 + base(x, z), 2), z=round(z, 2), reach=2.6)); P.acts.append(dict(kind='bus', place='borgo', x=-20, y=1.2, z=17.1, reach=2.6)); P.put('BusStop', -20, 17.1, 0)
    P.put('SignRiva', 142.9, 33.4, 90); P.put('SignBorgo', 68.6, 29.6, -90); P.put('SignRiva', 133, 76.4, 90); P.put('SignBorgo', 69.6, 73.6, -90)
    x, z, q = facing(avenue, 197, -1, 6.1)
    for id, n, x, z in (('riva', "Riva d'Oro", x, z), ('borgo', 'Borgo Grotta', 14, 28.1)):
        P.places.append(dict(id=id, title=n, x=round(x, 2), z=round(z, 2), r=0, w=0, cx=round(x, 2), cz=round(z, 2), y=base(x, z)))
    L, h = shop('pizzeria', 'Pizzeria', 'Pizzeria', *facing(avenue, 240, 1))
    L.put('PizzaOven', -5.6, 6.9); L.put('BancoPizza', -1.8, 6.1); L.act('venue', -1.8, 5.7); L.put('PizzaTable', -4.9, 2.6, 90); L.put('PizzaTable', 4.6, 2.4, 90); L.put('PizzaTable', 3.0, 5.4, 90); L.dock(-6.6)
    L.p.spots.append(dict(node=L.node(-1.8, 6.9), kind='clerk', place='pizzeria', r=L.yaw))
    L.spot(h, -1, 4.8, 0, 'queue'); L.spot(h, 1.1, 3.9, 90, 'bar'); L.spot(h, -2.6, 3.4, -90, 'bar')
    L.mount('backdoor', 5.6, 8.08, 0)
    L.goods(dict(slot=[(-6.35, 9.7 + i * 1.3, -90) for i in range(5)], blackjack=[(-2.3, 11.2), (2.2, 11.2)], baccarat=[(-2.9, 15.0), (2.8, 15.0)], bar=[(5.9, 14.6, 90)], sofa=[(6.6, 11.2, 90)], palm=[(-6.7, 17), (4.3, 17.1), (6.7, 9.4)]))
    L.arredo(0, piano=[(-2.3, 10.9), (2.2, 10.9), (-2.9, 14.7), (2.7, 14.7)], bottiglie=[(7.05, 14.6, 90)], neon=[(-2.4, 17.6)], lampada=[(-5.6, 17.62), (2.2, 17.62), (-3.4, 8.35, 180), (0, 8.35, 180), (3.2, 8.35, 180)])
    L.mount('desk', -4.4, 16.6, 0, 'Direzione')
    L.rear(0, 18, 180, [(-8.9, -1), (-8.9, 19.5), (0, 19.5)], (0, 16.9))
    for x in (-4, 3.5):
        L.light(x, 2.9, 3.5, 8, 9); L.light(x, 2.9, 11, 8, 10, 'FFB070'); L.light(x, 2.9, 15.4, 8, 10, 'FFB070')
    for x in (-4.2, 4.2):
        L.put('CafeSet', x, -1.95, 90)
    # aiuole: belvedere, davanti al Royal, piazza del Palace, parco
    for n, x, z, q in (('FlowerBed', 178, -3.4, 0), ('FlowerBed', 184.4, -3.4, 0), ('FlowerBed', 195.6, -3.4, 0), ('FlowerBed', 203, -3.4, 0), ('FlowerBed', 210, -3.4, 0), ('FlowerRound', 183.6, 73.6, 0), ('FlowerRound', 204.4, 73.6, 0),
                       ('FlowerBed', -14.5, 73, 0), ('FlowerBed', 14.5, 73, 0), ('FlowerRound', -27.5, 49.6, 0), ('FlowerRound', -16.4, 56.8, 0), ('FlowerBed', 146, 31.6, 90), ('FlowerBed', 146, 44, 90), ('FlowerBed', 134.4, -14, 60)):
        P.put(n, x, z, q)
    P.cans += [dict(x=x, y=round(WALK + base(x, z), 3), z=z) for x, z in ((166, 16.4), (190, -20), (204, 33.4), (133, -8), (142.6, 40), (207, 72.4), (262, 4), (158.4, 45), (136, 45), (222, -39.4))]
    furnish(P)


def retouch(P):
    """Piccoli spostamenti trovati da incroci.py: nessun oggetto resta infilato in un altro."""
    import json, pathlib
    n = 0
    for e in json.loads(pathlib.Path(__file__).with_name('ritocchi.json').read_text()):
        i = next((i for i in P.items if i['m'] == e['m'] and abs(i['x'] - e['x']) < .03 and abs(i['z'] - e['z']) < .03), None)
        if i is None:
            print('RITOCCO SENZA OGGETTO', e['m'], e['x'], e['z']); continue
        q = m.radians(i['r']); c, k, s = m.cos(q), m.sin(q), i['s']
        for a, b, d, sx, sy, sz, r in P.models[i['m']]:
            X, Z = i['x'] + s * (a * c + d * k), i['z'] + s * (-a * k + d * c)
            for v in P.solids:
                if abs(v['x'] - X) < .02 and abs(v['z'] - Z) < .02 and abs(v['sy'] - sy * s) < .02:
                    v['x'] = round(v['x'] + e['dx'], 3); v['z'] = round(v['z'] + e['dz'], 3); break
        i['x'] = round(i['x'] + e['dx'], 3); i['z'] = round(i['z'] + e['dz'], 3); n += 1
    print('RITOCCHI', n)
