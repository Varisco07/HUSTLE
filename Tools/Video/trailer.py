"""Inquadrature del trailer verticale, girate con i modelli e la citta' del gioco.

python trailer.py citta.blend cartella inquadratura [parte/parti] [larghezza] [campioni] [fotogrammi a,b,c]
citta.blend si ottiene con Tools/Blender/Generators/city/shots.py assemble.
"""
import math as m, pathlib, random, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import bpy
from troupe import *
from kit import Mesh

FPS = 24
BEAT = 60 / 126
BAR = BEAT * 4
FONT = pathlib.Path(__file__).resolve().parent / 'Fonts/BowlbyOne.ttf'
DUSK = dict(top='3D5C9E', low='F0A070', strength=.8, sun=(24, 150), power=3.2)
NIGHT = dict(top='0A1030', low='26245A', strength=.8, sun=(40, 160), power=.25, tint='90A8FF')
AMICI = [dict(skin=0, hair=8, shade=5, top=2, pants=0, style=0, shoe=0, extra=4), dict(sex=1, skin=5, hair=20, shade=4, top=10, pants=6, style=8, shoe=0),
         dict(skin=4, hair=10, shade=1, top=8, pants=0, style=12, shoe=2, face=1), dict(sex=1, skin=6, hair=9, shade=7, top=7, pants=1, style=9, shoe=3)]


def anyone(r, **k):
    girl = r.random() < .5
    l = dict(sex=int(girl), skin=r.randrange(8), shade=r.choice([0, 1, 1, 2, 5, 6]), top=r.choice([1, 2, 3, 4, 7, 8, 10, 11, 12]), pants=r.randrange(8), shoe=r.randrange(6),
             hair=r.choice([3, 4, 5, 9, 18, 19, 20, 21] if girl else [1, 2, 5, 11, 13, 14, 17, 2]), style=r.choice([0, 1, 4, 6, 8, 14] if girl else [0, 1, 6, 7, 8, 13]), face=0 if girl else r.choice([0, 1, 2]), extra=r.choice([0, 0, 1, 4]))
    l.update(k)
    return l


class Gioco:
    """Tre bicchieri in soggettiva. Il dado passa di mano davvero, a meta' del sesto scambio."""
    dur = 7.1
    size_text = None
    SW = [(1.05, .40, 0, 1), (1.52, .38, 1, 2), (1.96, .36, 0, 2), (2.38, .34, 0, 1), (2.78, .33, 1, 2), (3.17, .34, 1, 0), (3.57, .33, 0, 2), (3.96, .33, 1, 2)]
    TRICK = 5
    X = (-.28, 0, .28)

    def __init__(self):
        cull(0, 0, 120, 26)
        drop(['Cup'], 0, 0, 3)
        for o in list(bpy.context.scene.objects):
            if o.name.split('.')[0] in ('Hand', 'Forearm'):
                bpy.data.objects.remove(o)
        sky(**DUSK)
        lamp(-1.3, 2.9, -.9, 230, 'FFE0B8', .5)
        lamp(1.9, 2.3, -.2, 70, '8FBCFF', .6)
        lamp(.2, 2.9, 3.0, 150, 'FFB070', .3)
        self.cup = [Prop('Cup') for _ in range(3)]
        self.die = Prop('Die')
        self.hands = Hands()
        self.client = Actor(0, 0, .95, 180, skin=2, hair=0, shade=1, top=7, style=0, face=1, pants=1, phase=1.2)
        r = random.Random(5)
        self.crowd = [Actor(x, 0, z, m.degrees(m.atan2(-x, -z)), phase=i * 1.7, **anyone(r)) for i, (x, z) in enumerate([(-.78, 1.5), (.8, 1.45), (-.3, 2.1), (.42, 2.2), (-1.35, 2.1), (1.4, 2.2)])]
        self.notes = []
        for k in range(12):
            self.notes.append(Prop('Note', -.5 + .004 * m.sin(k * 3), .784 + k * .006, .3, -14 + k * 7 % 11))
        self.cam = Camera()
        self.pos = [Vector((-.27, .822, -.3)), Vector((.27, .822, -.3))]

    def cups(self, t):
        slot, lift = [0, 1, 2], [0, 0, 0]
        p = [[self.X[i], 0, 0] for i in range(3)]
        die, act, dx = 1, None, None
        for n, (s, d, a, b) in enumerate(self.SW):
            if t < s:
                break
            k = min(1, (t - s) / d)
            e = smooth(k)
            xa, xb = self.X[slot[a]], self.X[slot[b]]
            wide = .115 if abs(slot[a] - slot[b]) == 1 else .15
            p[a] = [lerp(xa, xb, e), 0, -wide * m.sin(m.pi * e)]
            p[b] = [lerp(xb, xa, e), 0, wide * m.sin(m.pi * e)]
            if k < 1:
                act = (a, b)
            if n == self.TRICK:
                # l'impulso: il dado scivola dal bicchiere davanti a quello dietro
                q = smooth((k - .14) / .26)
                if q >= 1:
                    die = 0
                elif q > 0:
                    dx = lerp(tuple(p[1]), tuple(p[0]), q)
            if k >= 1:
                slot[a], slot[b] = slot[b], slot[a]
        self.slot = slot
        lift[1] = 1 - smooth((t - .55) / .3) + smooth((t - 5.05) / .16)
        lift[0] = smooth((t - 6.0) / .16)
        return p, lift, die, act, dx

    def frame(self, f, t=None, eye=None):
        t = f / FPS if t is None else t
        p, lift, die, act, dx = self.cups(t)
        for i in range(3):
            self.cup[i].set(T(p[i][0], .781 + lift[i] * .2, p[i][2] + lift[i] * .03) @ E(-24 * lift[i], 0, 0))
        d = dx or tuple(p[die])
        self.die.set(T(d[0], .8015, d[2]) @ E(0, 20 + (d[0] * 600 if dx else 0)))
        self.pointer = p
        # mani: ognuna segue un bicchiere, con una rincorsa morbida
        want = [((-.27, .822, -.3), 'Rest'), ((.27, .822, -.3), 'Rest')]
        up = next((i for i in range(3) if lift[i] > .02 and not (i == 1 and t > 5.95)), None)
        nxt = act or next(((a, b) for s, _, a, b in self.SW if 0 < s - t < .14), None)
        if up is not None and (t < 1 or t > 5):
            h = 1 if p[up][0] > -.1 else 0
            want[h] = ((p[up][0], .899 + lift[up] * .2, p[up][2] + lift[up] * -.02), 'Grip')
        elif 4.86 < t < 5.05:
            h = 1 if p[1][0] > -.1 else 0
            want[h] = ((p[1][0], .899, p[1][2]), 'Grip')
        elif 5.85 < t < 6.05:
            h = 1 if p[0][0] > -.1 else 0
            want[h] = ((p[0][0], .899, p[0][2]), 'Grip')
        elif nxt:
            a, b = nxt
            # le mani si passano i bicchieri a meta' strada: le braccia non si incrociano davanti alla camera
            self.side = (a, b) if p[a][0] < p[b][0] else (b, a)
            for h in (0, 1):
                c = self.side[h]
                want[h] = ((p[c][0], .899, p[c][2]), 'Grip')
        for h in (0, 1):
            goal, grip = want[h]
            k = 1 - m.exp(-(44 if grip == 'Grip' else 13) / FPS)
            self.pos[h] = self.pos[h].lerp(Vector(goal), k)
            self.hands.drive(h, self.pos[h], grip)
        c = self.client
        look = p[1][0]
        c.turn, c.nod, c.lean = -look * 60, 16, 7
        c.over, c.gape, c.brow, c.pose = {}, 0, 0, 'Stand'
        side = 0 if look > 0 else 1
        if 4.35 < t < 5.1:
            k = smooth((t - 4.35) / .2)
            c.over[side] = (lerp(-14, -60, k), lerp(-14, -12, k), (1 - 2 * side) * 24 * k, 0)
            c.brow = .4
        if t > 5.12:
            k = smooth((t - 5.12) / .14)
            c.pose, c.gape, c.brow, c.nod, c.lean = 'Shock' if t > 5.3 else 'Stand', k * 1.1, k * 1.3, lerp(16, 4, k), lerp(7, -6, k)
        c.update(t)
        for i, a in enumerate(self.crowd):
            a.nod, a.pose, a.gape = 8, 'Cheer' if t > 6.1 else 'Stand', .6 if t > 5.15 else 0
            a.update(t)
        for k, n in enumerate(self.notes):
            n.show(k < 4 or t > 6.15 + k * .035)
        push = smooth(t / 4.4)
        z = smooth((t - 5.0) / .18)
        if eye:
            return
        self.cam.look((0, lerp(1.52, 1.44, push), lerp(-1.22, -1.06, push)), (0, lerp(1.06, 1.1, push) + .05 * z, .3), lerp(68, 63, push), shake=.012 * max(0, 1 - abs(t - 5.15) * 4) + .012 * max(0, 1 - abs(t - 6.15) * 4), t=t)


class Replay(Gioco):
    """Lo stesso scambio, rallentato: si vede il dado che scappa."""
    dur = 2.3

    def __init__(self):
        super().__init__()
        lamp(.1, 1.7, -.9, 14, 'FFFFFF', .2)
        for q in self.hands.hand + self.hands.fore:
            q.show(False)

    def frame(self, f):
        u = f / FPS
        s, d = self.SW[self.TRICK][:2]
        t = s - .03 + d * 1.15 * (u / self.dur)
        if f == 0:
            for q in range(60):
                super().frame(0, t - (60 - q) * .02, True)
        super().frame(f, t, True)
        k = u / self.dur
        self.cam.look((lerp(.26, .1, k), lerp(1.5, 1.42, k), lerp(-.74, -.68, k)), (.14, .82, .02), 48, roll=lerp(-5, 3, k))


class Stampa:
    """Il lavoro noioso degli altri, e il nostro bicchiere che gli cade sopra."""
    dur = 8 * BEAT
    HIT = 4 * BEAT

    def __init__(self):
        for o in list(bpy.context.scene.objects):
            bpy.data.objects.remove(o)
        g = Mesh('Stanza')
        g.box((0, -.1, 0), (14, .2, 12), 'Concrete' if 'Concrete' in surfaces.MATS else 'StoneDark')
        g.box((0, 5, 3), (20, 10, .2), 'StoneDark')
        w = Mesh('Postazione')
        g, room = w, g
        g.box((0, .74, 0), (1.9, .06, .9), 'StoneDark', .01)
        for x in (-.85, .85):
            for z in (-.36, .36):
                g.box((x, .37, z), (.06, .74, .06), 'Iron')
        g.box((.1, .92, .1), (.86, .3, .5), 'Steel', .04)
        g.box((.1, 1.1, .16), (.7, .07, .34), 'StoneDark', .02)
        g.box((.1, .86, -.17), (.66, .05, .06), 'Black')
        g.box((.4, 1.02, -.16), (.14, .06, .01), 'Black')
        room.build(surfaces.blender)
        self.desk = w.build(surfaces.blender)
        sky('6A7078', '6A7078', .8)
        self.lamps = [lamp(0, 3.4, -.9, 330, 'DCE8EC', .5), lamp(-2.2, 2.2, -2.6, 170, 'B8C8D0', .7)]
        self.boost = lamp(1.6, 3.2, -3.4, 0, 'FFD9A0', .7)
        self.man = Actor(.05, 0, .78, 180, skin=6, hair=17, shade=3, top=6, style=1, extra=1, pants=3, phase=.4)
        grey = paint('9DA39A')
        self.bills = []
        for i in range(16):
            b = Prop('Note')
            b.dye(grey)
            self.bills.append(b)
        self.cup = Prop('Cup', s=21)
        self.dust = []
        r = random.Random(2)
        for i in range(26):
            b = Prop('Note')
            a = r.random() * m.tau
            self.dust.append((b, a, r.uniform(1.6, 3.4), r.uniform(2.6, 5.5), r.random() * 9))
        self.cam = Camera()

    def frame(self, f):
        t = f / FPS
        h = t - self.HIT
        for i, b in enumerate(self.bills):
            s = i * .26 - 1.6
            k = min(1, max(0, (t - s) / .5))
            b.set(T(.1 + .02 * m.sin(i * 5), lerp(.862, .785 + i * .004, smooth(k * 1.5 - .5)), lerp(-.05, -.33, k)) @ E(0, m.sin(i * 7) * 9 * k) @ S(1.3))
            b.show(t >= s)
        self.man.over = {0: (-42, -52, 0, 0), 1: (-42, -52, 0, 0)}
        self.man.nod, self.man.lean, self.man.brow = 14, 5, -.2
        if h > -.28:
            self.man.nod, self.man.gape, self.man.brow = -24, 1, 1.2
        self.man.update(t)
        y = 9 * max(0, -h / .24) if h < 0 else .16 * abs(m.sin(h * 16)) * m.exp(-h * 9)
        self.cup.set(T(0, y, .35) @ E(0, 0, 3 * m.sin(h * 22) * m.exp(-h * 7) if h > 0 else 0) @ S(21))
        self.cup.show(h > -.26)
        for b, a, v, up, sp in self.dust:
            b.show(h > 0)
            b.set(T(m.sin(a) * (1.45 + v * h), max(.03, .1 + up * h - 3.6 * h * h), .35 - abs(m.cos(a)) * (1.45 + v * h)) @ E(sp * 60 * h, sp * 200, sp * 90 * h) @ S(3))
        if h > 0:
            self.desk.hide_render = True
            for o, *_ in self.man.pieces:
                o.hide_render = True
            for b in self.bills:
                b.show(False)
            self.boost.data.energy = 900
        e = smooth(t / self.HIT)
        eye, aim = lerp((0, 1.5, -2.7), (0, 1.45, -2.3), e), (0, 1.05, .1)
        k = smooth((h + .12) / .2)
        self.cam.look(lerp(eye, (0, 1.5, -5.6), k), lerp(aim, (0, 1.75, .3), k), lerp(50, 56, k), shake=.16 * m.exp(-h * 7) if h > 0 else 0, t=t)


class Grotta:
    dur = BAR

    def __init__(self):
        cull(0, -46, 60, 14)
        sky(**DUSK)
        lamp(-.6, 2.5, -42.2, 260, 'FFD8A0', .5)
        lamp(-2.6, 1.2, -48.6, 260, 'FF8A3C', .3)
        lamp(2.4, 2.2, -47.5, 130, '6FA8FF', .5)
        self.cast = [Actor(x, .21, z, y, p, phase=i * 2.1, **AMICI[i]) for i, (x, z, y, p) in enumerate([(-.95, -45.1, 8, 'Cross'), (-.34, -45.7, 3, 'Stand'), (.38, -45.5, -4, 'Stand'), (1.0, -45.0, -10, 'Wave')])]
        self.coin = Prop('Coin')
        self.cam = Camera()

    def frame(self, f):
        t = f / FPS
        for i, a in enumerate(self.cast):
            a.hop = .1 * abs(m.sin(m.pi * t / BEAT)) if i % 2 == int(t / BEAT) % 2 else 0
            a.update(t)
        self.coin.show(False)
        k = t / self.dur
        self.cam.look((lerp(-.7, .5, k), 1.25, lerp(-40.2, -41.0, smooth(k))), (0, 1.2, -45.4), 54, shake=.004, t=t)


class Lavanderia:
    """Un unico movimento: facciata pulita, porta sul retro, slot."""
    dur = BAR * 2
    PATH = [(0, (-30.6, 1.7, 21.5), (-30, 2.4, 30)), (.26, (-30, 1.6, 28.6), (-30, 1.6, 36)), (.44, (-26.6, 1.6, 34.4), (-25.7, 1.5, 39)), (.58, (-25.7, 1.55, 38.3), (-28.4, 1.4, 41.2)), (.7, (-26.6, 1.6, 39.5), (-31.4, 1.25, 41.3)), (1, (-29.0, 1.6, 39.6), (-32.4, 1.2, 41.6))]

    def __init__(self):
        cull(-30, 33, 80, 22)
        sky(**DUSK)
        lamp(-30, 2.9, 34, 90, 'CFF0E8', .5)
        lamp(-31.5, 2.7, 40, 200, 'FFC080', .4)
        lamp(-30, 4.4, 24, 260, 'FFD8B0', .5)
        lamp(-34.5, 2.2, 40.5, 90, 'C050FF', .4)
        lamp(-28, 2.4, 41, 70, '40D0FF', .4)
        r = random.Random(11)
        self.cast = [Actor(x, .14, 41.25, 0, 'Use', phase=i, **anyone(r)) for i, x in enumerate((-34.7, -33.4))]
        self.win = [Actor(-32.0, .14, 40.9, 110, 'Cheer', **AMICI[0]), Actor(-31.1, .14, 41.0, 140, 'Cheer', **AMICI[2])]
        self.slots = [Prop('SlotMachine', x, .14, 42.05, 0) for x in (-34.7, -33.4, -32.1, -30.8)]
        r = random.Random(4)
        self.cash = [(Prop('Coin'), r.uniform(-1, 1), r.uniform(1.5, 3.4), r.uniform(-1.6, -.2), r.uniform(0, 1.2)) for _ in range(44)]
        self.clerk = Actor(-31.5, .14, 36.9, 180, 'Stand', phase=2, sex=1, skin=2, hair=4, shade=3, top=12, pants=2, style=5, extra=1, shoe=1)
        self.cam = Camera()

    def frame(self, f):
        t = f / FPS
        for a in self.cast + self.win + [self.clerk]:
            a.update(t)
        for c, x, up, z, w in self.cash:
            h = (t - 2.1 - w * .6) % 1.3
            c.show(t > 2.1 + w * .6)
            c.set(T(-32.1 + x * h, max(.17, 1.1 + up * h - 4.9 * h * h), 41.6 + z * h) @ E(h * 700, x * 300, 0) @ S(1.6))
        k = t / self.dur
        k = lerp(k, smooth(k), .35)
        q = next(i for i in range(len(self.PATH) - 1) if k <= self.PATH[i + 1][0] + 1e-6)

        def spline(c):
            P = [self.PATH[max(0, min(len(self.PATH) - 1, q + j))] for j in (-1, 0, 1, 2)]
            u = (k - P[1][0]) / (P[2][0] - P[1][0])
            out = []
            for i in range(3):
                a, b, d, e = (p[c][i] for p in P)
                w = P[2][0] - P[1][0]
                m1 = (d - a) / max(.01, P[2][0] - P[0][0]) * w
                m2 = (e - b) / max(.01, P[3][0] - P[1][0]) * w
                out.append((2 * u ** 3 - 3 * u * u + 1) * b + (u ** 3 - 2 * u * u + u) * m1 + (3 * u * u - 2 * u ** 3) * d + (u ** 3 - u * u) * m2)
            return tuple(out)
        self.cam.look(spline(1), spline(2), 68)


class Club:
    dur = BAR

    def __init__(self):
        cull(253, 246, 40, 16)
        sky(**NIGHT)
        self.spot = [lamp(248.3 + x, 3.4, 242 + z, 0, c, .3) for x, z, c in ((-2.4, -1.5, 'FF2A8A'), (2.4, -1.2, '2A6AFF'), (0, 2, 'B040FF'), (-1, -3, 'FFB030'))]
        lamp(248.3, 2.6, 239.4, 150, 'FFE8D8', .6)
        r = random.Random(21)
        P = [(-1.5, .9), (-.6, .2), (.55, .3), (1.6, 1.0), (-1.1, 1.7), (0, 1.3), (1.0, 1.8), (-1.9, 2.0), (1.9, 2.1), (-1.9, -.2), (1.95, -.1)]
        self.cast = [Actor(248.3 + x, .22, 242 + z, r.uniform(140, 220), 'Cheer', phase=i * .35, **(AMICI[[1, 3][i - 1]] if i in (1, 2) else anyone(r))) for i, (x, z) in enumerate(P)]
        self.dj = Actor(248.3, .3, 246.2, 180, 'Use', skin=5, hair=13, shade=0, top=4, style=0, extra=2)
        self.cam = Camera()

    def frame(self, f):
        t = f / FPS
        beat = (t / BEAT) % 1
        for i, l in enumerate(self.spot):
            l.data.energy = 700 * m.exp(-((t / BEAT - i * .5) % 2) * 1.5) + 60
        for i, a in enumerate(self.cast):
            a.hop = .16 * abs(m.sin(m.pi * t / BEAT + (i % 2) * .6))
            a.update(t)
        self.dj.nod = 14 * m.exp(-beat * 3)
        self.dj.update(t)
        k = t / self.dur
        self.cam.look((248.3 + lerp(-1.7, 1.5, k), lerp(1.0, 1.9, k), 239.1), (248.3, 1.35, 242.8), 66, roll=lerp(-7, 6, k))


class Fuga:
    dur = BAR * 1.5

    def __init__(self):
        cull(0, 40, 110, 40)
        for o in list(bpy.context.scene.objects):
            p = CI @ o.location
            if o.name.split('.')[0].startswith(('Car', 'Bus', 'Taxi')) and abs(p.x) < 5 and 10 < p.z < 72:
                bpy.data.objects.remove(o)
        sky(**NIGHT)
        self.cast = [Actor(x, 0, 0, 180, speed=v, phase=i * 1.3, **AMICI[i]) for i, (x, v) in enumerate([(-1.05, 3.2), (-.3, 3.5), (.42, 3.3), (1.15, 3.6)])]
        self.off = (.3, -.5, .4, -.2)
        self.sack = [Prop('NoteBuoy') for _ in ()]
        self.cars = [Prop('CarPolice') for _ in range(3)]
        self.lights = [(lamp(0, 0, 0, 0, 'FF1A1A', .15), lamp(0, 0, 0, 0, '1A40FF', .15)) for _ in range(3)]
        self.key = lamp(0, 0, 0, 420, 'FFE8D0', .5)
        self.fill = lamp(0, 0, 0, 380, 'B8C8FF', .6)
        r = random.Random(9)
        self.bills = [(Prop('Note'), r.uniform(-1.3, 1.3), r.uniform(0, 1), r.uniform(1, 3)) for _ in range(34)]
        self.cam = Camera()

    def frame(self, f):
        t = f / FPS
        z = 52 - 4.6 * t
        for a, d in zip(self.cast, self.off):
            a.z = z + d
            a.over = {0: (-150 - 14 * m.sin(t * 13 + d * 9), -22, 0, -8), 1: (-150 - 14 * m.sin(t * 12 + d * 5), -22, 0, 8)} if a is self.cast[2] else {}
            a.gape, a.brow = .9, 1
            a.turn = 0
            a.update(t)
        for i, c in enumerate(self.cars):
            x, q = ((-2.5, 3.4), (2.6, 4.2), (.1, 7.2))[i]
            q = z + q - t * 1.2
            sway = 3 * m.sin(t * 5 + i * 2)
            c.set(T(x + .15 * m.sin(t * 5 + i * 2), 0, q) @ E(0, 180 + sway))
            on = (t * 7 + i * .4) % 1 < .5
            for j, l in enumerate(self.lights[i]):
                l.location = to_blender((x + (.45 if j else -.45), 1.95, q - .4))
                l.data.energy = 900 if on == bool(j) else 0
        self.key.location = to_blender((0, 2.9, z - 3.4))
        self.fill.location = to_blender((0, 4.6, z + 2.2))
        for b, x, u, s in self.bills:
            h = (t + u) % 1
            zz = z + .6 + h * 4.6
            b.set(T(x + .3 * m.sin(h * 6 + s), 1.2 + s * .5 * h - 1.2 * h * h, zz) @ E(h * 500 * s, s * 90, h * 300) @ S(1.5))
        self.cam.look((.6 * m.sin(t * 1.4), 2.5, z - 4.8), (0, 1.1, z + .8), 62, roll=3 * m.sin(t * 3), shake=.02, t=t)


class Roulette:
    """Palace, primo piano: la pallina gira e la sala esplode."""
    dur = BAR

    def __init__(self):
        cull(293, 252, 40, 20)
        sky(**NIGHT)
        cx, cz = 296.6, 252.4
        lamp(cx, 7.7, cz - .9, 420, 'FFEBD0', .5)
        lamp(cx - 2.6, 6.8, cz - 2.2, 150, 'FFD090', .4)
        lamp(cx + 2.4, 6.6, cz + 1.8, 130, 'FF5080', .4)
        r = random.Random(33)
        self.nives = Actor(cx, 4.74, cz + 1.05, 180, 'Deal', sex=1, skin=4, hair=3, shade=0, top=0, pants=0, style=12, shoe=2, phase=.2)
        self.cast = [Actor(cx + x, 4.74, cz + z, m.degrees(m.atan2(-x, -z)), 'Stand', phase=i * .9, **(AMICI[i] if i < 4 else anyone(r))) for i, (x, z) in enumerate([(-1.75, -.55), (-1.8, .45), (1.8, .5), (1.75, -.5), (-1.1, 1.5), (1.2, 1.6), (2.4, 1.3), (-2.5, 1.2)])]
        self.chip = []
        r = random.Random(3)
        for i in range(40):
            self.chip.append((Prop('Coin'), r.uniform(-1, 1), r.uniform(2, 4.4), r.uniform(-1, 1), r.random()))
        self.c = (cx, cz)
        self.cam = Camera()

    def frame(self, f):
        t = f / FPS
        cx, cz = self.c
        hit = 2 * BEAT
        for a in self.cast:
            a.pose, a.nod, a.gape = ('Cheer', 0, 0) if t > hit else ('Stand', 14, .4)
            a.update(t)
        self.nives.nod = 10
        self.nives.update(t)
        for c, x, up, z, w in self.chip:
            h = t - hit - w * .12
            c.show(h > 0)
            c.set(T(cx + x * 1.3 * max(h, 0), 5.7 + up * h - 4.9 * h * h, cz + z * h) @ E(h * 800, x * 300, 0) @ S(.8))
        k = smooth(t / self.dur)
        self.cam.look((cx + lerp(-.8, .5, k), lerp(6.95, 6.75, k), cz - lerp(1.5, 1.9, k)), (cx, lerp(5.5, 5.8, k), cz + .5), lerp(62, 70, k), roll=lerp(-6, 3, k))


class Sala:
    """Palace, piano terra: si entra dalla porta principale."""
    dur = BAR

    def __init__(self):
        cull(293, 252, 40, 26)
        sky(**NIGHT)
        for x, z, p, c in ((293, 245.5, 260, 'FFF0DC'), (293, 256, 420, 'FFE4C0'), (286, 252, 240, 'FF7040'), (300, 252, 240, 'FF7040'), (293, 262, 260, 'FFB050')):
            lamp(x, 3.6, z, p, c, .5)
        r = random.Random(8)
        self.cast = []
        for x in (286.8, 285.5, 299.2, 300.5):
            self.cast.append(Actor(x, .2, 253.95, 0, 'Use', phase=x, **anyone(r)))
        for x, z, y, p in ((291.3, 246.6, 150, 'Cheer'), (294.8, 247.4, 210, 'Cheer'), (291.2, 249.2, 160, 'Wave'), (294.9, 249.9, 200, 'Cheer'), (290.4, 251.4, 130, 'Cheer'), (295.7, 251.9, 230, 'Cheer'), (291.7, 254.6, 170, 'Cheer'), (294.4, 254.4, 185, 'Cheer'), (291.2, 258.5, 170, 'Cheer'), (294.9, 258.8, 190, 'Cheer'), (289.6, 256.5, 120, 'Stand'), (296.6, 256.6, 240, 'Stand')):
            self.cast.append(Actor(x, .2, z, y, p, phase=x * 1.3 + z, **anyone(r)))
        self.boss = [Actor(293 + x, .2, 0, 180, speed=1.25, phase=i * .15 + i % 2 * .67, **AMICI[i]) for i, x in enumerate((-1.02, -.34, .36, 1.05))]
        self.key = lamp(293, 2.8, 246, 170, 'FFF0E0', .5)
        self.cam = Camera()

    def frame(self, f):
        t = f / FPS
        for a in self.cast:
            a.update(t)
        z = 251 - 1.9 * t
        for i, a in enumerate(self.boss):
            a.z = z + (.35, 0, 0, .35)[i]
            a.nod = -4
            a.update(t)
        self.key.location = to_blender((293, 2.9, z - 2.4))
        k = t / self.dur
        self.cam.look((293 + lerp(-.5, .4, k), lerp(.8, 1.0, k), z - 3.7), (293, 1.5, z), 62, roll=lerp(-3, 3, k))


class Finale:
    dur = BAR * 3.5
    WORD = 'HUSTLE'

    def __init__(self):
        cull(293, 240, 70, 34)
        for o in list(bpy.context.scene.objects):
            p = CI @ o.location
            n = o.name.split('.')[0]
            if 284 < p.x < 302 and 219 < p.z < 240 and n.startswith(('Lamp', 'Palm', 'Car', 'Bus', 'Tree', 'Trash', 'Planter', 'Kiosk', 'Umbrella', 'Billboard')):
                bpy.data.objects.remove(o)
        sky(**NIGHT)
        self.on = [paint('FFC23A', 5 + i * .001) for i in range(6)]
        self.letters = []
        x = 293 - 5.9
        for i, c in enumerate(self.WORD):
            o = text3d(c, 2.6, self.on[i], .16, FONT)
            place_text(o, x + i * 2.36, .14 + 13.8 + 1.62, 240.95)
            self.letters.append(o)
        self.glow = lamp(293, 15.8, 238.5, 0, 'FFC060', 1.5)
        lamp(290.4, 3.4, 230.6, 420, 'FFE4C8', .5)
        lamp(296, 2.6, 231.2, 170, '7A9CFF', .5)
        lamp(293, 6.5, 236.5, 260, 'FFB860', .8)
        self.beams = []
        self.cast = [Actor(x, .14, z, y, p, phase=i * 1.9, **AMICI[i]) for i, (x, z, y, p) in enumerate([(291.55, 234.2, 168, 'Cross'), (292.55, 233.8, 176, 'Cheer'), (293.55, 233.8, 184, 'Cheer'), (294.5, 234.2, 192, 'Cross')])]
        r = random.Random(77)
        self.rain = [(Prop('Note'), r.uniform(-4.2, 4.2), r.uniform(0, 12), r.uniform(-2.8, 5), r.uniform(1.6, 2.6), r.uniform(0, 9)) for _ in range(120)]
        self.cam = Camera()

    def frame(self, f):
        t = f / FPS
        lit = 0
        for i, mt in enumerate(self.on):
            s = i * BEAT / 2
            e = 0 if t < s else 3 + 14 * m.exp(-(t - s) * 7)
            if t > 7 * BEAT:
                e = 3 + 2 * m.exp(-((t / BEAT) % 1) * 4)
            lit += min(e, 3) / 18
            mt.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = e
            mt.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (.5, .28, .05, 1)
        self.glow.data.energy = 900 * lit
        for i, a in enumerate(self.cast):
            a.hop = .12 * abs(m.sin(m.pi * t / BEAT)) if a.pose == 'Cheer' else 0
            a.nod = -4
            a.update(t)
        for n, x, y, z, v, p in self.rain:
            h = t - 3 * BEAT
            yy = 13 + y - v * h * 1.5 if h > 0 else 99
            while yy < .2:
                yy += 12
            n.show(h > 0 and yy < 13)
            n.set(T(293 + x + .4 * m.sin(h * 2 + p), yy, 232.5 + z + .3 * m.cos(h * 1.7 + p)) @ E(h * 170 + p * 40, p * 90, 40 * m.sin(h * 3 + p)) @ S(1.9))
        k = smooth(t / (self.dur * .6))
        self.cam.look((293, lerp(.75, 1.05, k), lerp(230.2, 227.0, k)), (293, lerp(8.8, 7.9, k), 240.5), lerp(84, 78, k), shake=.01 if t < 1.5 else .003, t=t)


class Profilo:
    """Immagine profilo: leggibile anche a 48 pixel, dentro il cerchio di TikTok."""
    dur = 1

    def __init__(self):
        for o in list(bpy.context.scene.objects):
            bpy.data.objects.remove(o)
        sky('C8D4D0', 'C8D4D0', .9)
        g = Mesh('Fondo')
        g.box((0, 1.4, 2.6), (14, 14, .1), 'X17694A')
        paint('17694A')
        g.build(surfaces.blender)
        lamp(-1.6, 2.9, -1.9, 190, 'FFF4E0', .7)
        lamp(1.7, 1.5, -1.5, 45, 'FFB0A0', .6)
        lamp(1.3, 2.6, 1.6, 200, 'FFF0C0', .4)
        self.a = Actor(0, 0, 0, 180, skin=0, hair=2, shade=1, top=0, style=2, extra=0, face=1, phase=.1)
        for o, bone, _, _ in self.a.pieces:
            if o.name.startswith('Crop'):
                o.scale = (0, 0, 0)
                self.crop = o
        self.a.pieces = [q for q in self.a.pieces if q[0] is not self.crop]
        bpy.data.objects.remove(self.crop)
        self.cup = Prop('Cup')
        self.die = Prop('Die')
        self.cam = Camera()

    def frame(self, f):
        a = self.a
        a.over = {0: (-14, -14, 0, 0), 1: (-14, -14, 0, 0)}
        a.brow, a.nod = .5, -2
        a.update(0)
        self.cup.set(T(.0, 1.60, 0) @ E(-6, 0, -10) @ S(5.1, 3.7, 5.1))
        self.die.set(T(.33, 1.17, -.42) @ E(22, 28, 12) @ S(5))
        self.cam.look((0, 1.52, -3.4), (0, 1.52, 0), 23.5)


SHOTS = dict(profilo=Profilo, gioco=Gioco, replay=Replay, stampa=Stampa, grotta=Grotta, lavanderia=Lavanderia, club=Club, fuga=Fuga, roulette=Roulette, sala=Sala, finale=Finale)

if __name__ == '__main__':
    blend, out, name = sys.argv[1:4]
    part, parts = map(int, (sys.argv[4] if len(sys.argv) > 4 else '0/1').split('/'))
    wide = int(sys.argv[5]) if len(sys.argv) > 5 else 720
    samples = int(sys.argv[6]) if len(sys.argv) > 6 else 10
    only = [int(q) for q in sys.argv[7].split(',')] if len(sys.argv) > 7 else None
    out = pathlib.Path(out) / name
    out.mkdir(parents=True, exist_ok=True)
    random.seed(1)
    bpy.ops.wm.open_mainfile(filepath=blend)
    shot = SHOTS[name]()
    engine((wide, wide if name == 'profilo' else wide * 16 // 9), samples, threads=4 if name == 'profilo' else 1)
    for f in range(round(shot.dur * FPS)):
        mine = f in only if only else f % parts == part
        path = out / f'{f:04d}.jpg'
        if name in ('gioco', 'replay') or mine:
            shot.frame(f)
        if mine and not path.exists():
            bpy.context.scene.render.filepath = str(path)
            bpy.ops.render.render(write_still=True)
