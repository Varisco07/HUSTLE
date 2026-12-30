"""Corto "Laundry": un casino' clandestino che in due secondi diventa una lavanderia.

python corto.py citta.blend cartella inquadratura [parte/parti] [larghezza] [campioni] [fotogrammi a,b,c]
"""
import trailer
from trailer import *

B = BEAT
ALLARME, CAMBIO, CONTROLLO, FINE_SALA = 6 * B, 8 * B, 12 * B, 19 * B


def cesta():
    g = Mesh('Cesta')
    g.lathe((0, 0, 0), [(.02, 0), (.25, .0), (.33, .34), (.36, .36), (.36, .39), (.31, .39), (.24, .03), (.02, .03)], 'Blue', 28)
    return g


def panni():
    g = Mesh('Panni')
    for i, (x, y, z, c) in enumerate([(-.12, .36, .04, 'White'), (.12, .38, -.05, 'Pink'), (0, .43, .1, 'Cream'), (.05, .41, -.14, 'White'), (-.1, .42, -.12, 'Yellow')]):
        g.ball((x, y, z), (.17, .1, .15), c, 14, 9, .15, i)
    return g


class Oggetto:
    """Mesh costruita qui, mossa come un Prop."""
    def __init__(self, g):
        self.o = g.build(surfaces.blender) if isinstance(g, Mesh) else g
        self.b = self.o.matrix_world.copy()

    def set(self, mat):
        self.o.matrix_world = C @ mat @ CI @ self.b

    def show(self, on):
        self.o.hide_render = not on


class Sala3:
    """La stanza: ogni slot ha una lavatrice sulla schiena, l'insegna ha due facce."""
    dur = FINE_SALA
    X = (-1.95, -1.08, 1.08, 1.95)

    def __init__(self):
        for o in list(bpy.context.scene.objects):
            bpy.data.objects.remove(o)
        g = Mesh('Stanza')
        g.box((0, -.1, .2), (6.4, .2, 9), 'Tiles')
        for s in (-1, 1):
            g.box((s * 1.98, 1.8, 3.05), (2.44, 3.6, .2), 'Cream')
            g.box((s * 1.98, .55, 2.93), (2.44, 1.1, .05), 'Teal')
            g.box((s * 3.1, 1.8, .2), (.2, 3.6, 9), 'Cream')
            g.box((s * 2.98, .55, .2), (.05, 1.1, 9), 'Teal')
            g.box((s * .8, 1.2, 2.93), (.12, 2.5, .12), 'WoodDark')
        g.box((0, 3.0, 3.05), (1.52, 1.2, .2), 'Cream')
        g.box((0, 2.45, 2.93), (1.72, .12, .12), 'WoodDark')
        g.box((0, 3.65, .2), (6.4, .1, 9), 'Cream')
        g.box((0, -.05, 5), (3, .1, 4), 'Asphalt')
        g.box((0, 2, 6.8), (6, 5, .1), 'BrickDark')
        g.build(surfaces.blender)
        sky('8FA0C0', '8FA0C0', .35)
        self.party = [lamp(-1.7, 3.2, .2, 0, 'FF2A8A', .3), lamp(1.7, 3.2, .2, 0, '6A3AFF', .3), lamp(0, 3.2, -1.6, 0, 'FFC060', .5)]
        self.neon = [lamp(-1.5, 3.3, -.6, 0, 'E4F4FF', .6), lamp(1.5, 3.3, -.6, 0, 'E4F4FF', .6), lamp(0, 3.0, -3.4, 0, 'F4F8FF', .8)]
        self.siren = [lamp(-.6, 1.9, 4.2, 0, 'FF1010', .2), lamp(.6, 1.9, 4.2, 0, '1030FF', .2)]
        self.slot = [Prop('SlotMachine') for _ in self.X]
        self.wash = [Prop('Washer') for _ in self.X]
        self.door = Prop('Door')
        self.table = Prop('BlackjackTable')
        self.chan = Prop('Chandelier')
        # insegna girevole
        b = Mesh('Insegna')
        b.box((0, 0, 0), (2.7, .66, .16), 'Black', .04)
        self.board = Oggetto(b)
        self.words = []
        for w, c, flip in (('CASINO', 'FFC23A', 0), ('LAUNDRY', '58E0FF', 180)):
            o = text3d(w, .52, paint(c, 4), .03, FONT)
            place_text(o, 0, 0, -.12)
            bpy.context.view_layer.update()
            self.words.append((Oggetto(o), flip))
        r = random.Random(12)
        A = AMICI
        self.red = Actor(-1.75, 0, 1.75, 150, 'Cheer', phase=.3, **A[0])
        self.yel = Actor(-1.42, 0, .25, 140, 'Cheer', phase=1.4, **A[1])
        self.hat = Actor(0, 0, 1.25, 180, 'Deal', phase=.8, **A[2])
        self.pur = Actor(1.75, 0, 1.75, 210, 'Cheer', phase=2.2, **A[3])
        self.p1 = Actor(-2.35, 0, 1.0, 0, 'Use', phase=3, **anyone(r, sex=0, hair=5, style=8, top=3))
        self.p2 = Actor(2.35, 0, 1.0, 0, 'Use', phase=4, **anyone(r, sex=1, hair=18, style=4, top=12))
        self.p3 = Actor(1.45, 0, .2, 220, 'Cheer', phase=5, **anyone(r, sex=0, hair=11, style=6, top=10, face=2))
        self.cop = Actor(0, 0, 9, 180, phase=.5, sex=1, skin=3, hair=22, shade=1, top=9, pants=6, style=15, shoe=2)
        # (attore, posa finale, cesta in mano)
        self.end = {self.red: (-1.42, .95, 172, 'Hold'), self.yel: (-.86, .3, 168, 'Hold'), self.hat: (.88, .35, 184, 'Hat'), self.pur: (1.45, 1.0, 190, 'Hold'), self.p3: (2.1, .15, 230, 'Hold')}
        self.start = {q: (q.x, q.z, q.yaw, q.pose) for q in self.end}
        self.basket = {q: (Oggetto(cesta()), Oggetto(panni())) for q in self.end}
        self.puff = []
        for x in self.X + (-.7, 0, .7):
            for k in range(5):
                m1 = Mesh('Sbuffo')
                m1.ball((0, 0, 0), (1, 1, 1), 'White', 12, 8)
                z, y = (2.1, .9) if abs(x) > .8 else (.1, .5)
                self.puff.append((Oggetto(m1), x + r.uniform(-.4, .4), y + r.uniform(-.6, .8), z - r.uniform(0, .5), r.uniform(.16, .34), r.uniform(0, .25)))
        self.coins = [(Prop('Coin'), r.uniform(-1, 1), r.uniform(2.2, 4.2), r.uniform(-1, .2), r.random()) for _ in range(26)]
        self.roll = Prop('Coin', s=1.5)
        self.roll.show(False)
        lamp(-.6, .9, -2.0, 14, 'FFF4DC', .4)
        self.cam = Camera()

    def stato(self, t):
        beat = (t / B) % 1
        q = (t - CAMBIO) / (CONTROLLO - CAMBIO)
        fest = t < ALLARME
        laundry = smooth((t - CAMBIO - .35) / .5)
        flick = 1 if t < ALLARME else 0
        for i, l in enumerate(self.party):
            l.data.energy = (1 - laundry) * ((330, 330, 420)[i] * (.55 + .8 * m.exp(-((t / B + i * .5) % 1) * 3)) if fest else (90, 90, 330)[i])
        for l in self.neon:
            l.data.energy = 175 * laundry * (1 if q > .75 or int(t * 24) % 5 else .3)
        for i, l in enumerate(self.siren):
            on = (t * 5) % 1 < .5
            l.data.energy = 900 if t > ALLARME and on == bool(i) and t < CONTROLLO + 1.2 else 0
        for i, x in enumerate(self.X):
            g = smooth((t - CAMBIO - .12 * i - .1) / .42)
            sp = g * 180
            self.slot[i].set(T(x, 0, 2.62) @ E(0, sp) @ T(0, 0, -.32) @ S(.92))
            self.slot[i].show(g < .98)
            self.wash[i].set(T(x, 0, 2.62) @ E(0, 180 + sp) @ T(0, 0, -.32) @ S(1.08))
            self.wash[i].show(g > .02)
        f = smooth((t - CAMBIO - .25) / .5) * 180
        self.board.set(T(0, 2.86, 2.78) @ E(f))
        for w, flip in self.words:
            w.set(T(0, 2.86, 2.78) @ E(f + flip) @ (E(0, 0, 180) if False else S(1)))
        sink = smooth((t - CAMBIO - .15) / .5)
        self.table.set(T(0, -1.35 * sink, .75) @ S(.8, .9, .8))
        self.table.show(sink < .99)
        self.chan.set(T(0, 3.6 + 1.6 * sink, .9) @ S(.9))
        self.chan.show(False)
        op = smooth((t - CONTROLLO - .1) / .35)
        self.door.set(T(-.74, 0, 2.98) @ E(0, 100 * op) @ S(2.02, .99, 1))
        for o, x, y, z, s, d in self.puff:
            u = (t - CAMBIO - .15 - d) / .55
            o.show(0 < u < 1)
            if 0 < u < 1:
                o.set(T(x, y + u * .3, z) @ S(max(.01, s * m.sin(m.pi * u ** .6))))
        for o, x, up, z, w in self.coins:
            h = (t + w * 1.1) % 1.1
            o.show(fest)
            o.set(T((-1.05 if x < 0 else 1.05) + x * .5 * h, max(.02, 1.0 + up * h - 4.9 * h * h), 1.9 + z * h) @ E(h * 800, x * 300) @ S(1.3))
        for a in (self.red, self.yel, self.hat, self.pur, self.p3):
            x0, z0, y0, p0 = self.start[a]
            x1, z1, y1, kind = self.end[a]
            k = smooth((t - CAMBIO - .1) / 1.1)
            a.x, a.z = lerp(x0, x1, k), lerp(z0, z1, k)
            a.yaw = lerp(y0, y1, k)
            a.over, a.gape, a.brow, a.hop, a.speed, a.nod, a.turn = {}, 0, 0, 0, 0, 0, 0
            a.pose = p0
            c, w = self.basket[a]
            if fest:
                a.hop = .1 * abs(m.sin(m.pi * t / B)) if p0 == 'Cheer' else 0
            elif t < CAMBIO:
                a.pose, a.gape, a.brow = 'Shock', 1.1, 1.3
                a.yaw = lerp(y0, 180, smooth((t - ALLARME) / .15)) if a is not self.hat else 180
                a.hop = .16 * max(0, m.sin(m.pi * (t - ALLARME) / .3)) if t - ALLARME < .3 else 0
            else:
                a.pose = 'Stand'
                a.speed = 3.2 if .02 < k < .98 else 0
                a.gape, a.brow = (.9, 1.2) if k < 1 else (0, .9)
                if kind == 'Hold':
                    a.over = {0: (-42, -62, 14, -4), 1: (-42, -62, -14, 4)}
                if k >= 1 and t > CONTROLLO + .3:
                    dx, dz = self.cop.x - a.x, self.cop.z - a.z
                    want = (m.degrees(m.atan2(dx, dz)) - a.yaw + 180) % 360 - 180
                    a.turn = max(-62, min(62, want)) * .8
            on = t > CAMBIO + .75
            c.show(on)
            w.show(on and kind == 'Hold')
            if kind == 'Hold':
                a.nod = 0
                root = T(a.x, .78, a.z) @ E(0, a.yaw) @ T(0, 0, .42)
                c.set(root), w.set(root)
            else:
                lift = self.alza(t)
                c.set(T(a.x, 1.93 + lift, a.z) @ E(180, 0, 0) @ E(-lift * 60, 0, 0))
                for o, bone, _, _ in a.pieces:
                    if o.name.startswith('TopHat'):
                        o['via'] = on
                if lift > .02:
                    a.gape, a.brow = .6, 1.3
                    a.over = {0: (-150, -34, 0, -20), 1: (-150, -34, 0, 20)}
            a.update(t)
            if a is self.hat and on:
                for o, *_ in a.pieces:
                    if o.get('via'):
                        o.hide_render = True
        for a in (self.p1, self.p2):
            a.pose = 'Use' if fest or t > CAMBIO + .8 else 'Shock'
            a.yaw = 0 if fest or t > CAMBIO + .8 else 170
            a.gape = 0 if fest else 1
            a.update(t)
        u = t - CONTROLLO - .35
        w = min(max(u, 0) * 1.55, 3.75)
        c = self.cop
        c.z, c.x = 3.45 - w, 0
        c.speed = 1.35 if 0 < w < 3.75 else 0
        c.pose, c.brow = ('Stand', -.35)
        c.turn = 0 if w < 3.75 else 34 * m.sin((u - 3.75 / 1.55) * 5)
        c.nod, c.lean = 0, 0
        c.over = {} if c.speed else {0: (12, -70, 60, -34), 1: (12, -70, -60, 34)}
        if u < -.3:
            c.z = 9

    def alza(self, t):
        return 0

    def frame(self, f):
        t = f / FPS
        self.stato(t)
        self.cop.update(t)
        k = smooth(t / ALLARME)
        z = lerp(-4.0, -4.45, k)
        punch = m.exp(-(t - ALLARME) * 5) if t > ALLARME else 0
        tail = smooth((t - CONTROLLO - .4) / 2.4)
        self.cam.look((lerp(-.6, 0, k), lerp(1.75, 1.9, k) - .4 * tail, z + .55 * punch + .25 * tail), (0, 1.36 - .02 * tail, 1), 60, roll=lerp(-3, 0, k), shake=.05 * punch + (.012 if CAMBIO < t < CAMBIO + 1 else 0), t=t)


class Moneta(Sala3):
    dur = 4 * B

    def frame(self, f):
        t = f / FPS
        self.stato(FINE_SALA)
        for a in (self.red, self.yel, self.hat, self.pur):
            a.gape = .5
        c = self.cop
        c.x, c.z, c.turn = .2, -.4, 0
        c.over = {0: (12, -70, 60, -34), 1: (12, -70, -60, 34)}
        c.update(FINE_SALA)
        hit, r = 2.1 * B, .135
        k = min(1, t / hit)
        x = lerp(-1.15, -.10, 1 - (1 - k) ** 1.7)
        self.roll.show(True)
        if t < hit:
            tilt = 90 + 4 * m.sin(t * 14)
            self.roll.set(T(x, r, -.72) @ E(0, 0, -(x + 1.15) / r * 57.3) @ E(tilt) @ S(1.5))
        else:
            u = t - hit
            fall = smooth(u / .4)
            wob = 9 * m.exp(-max(0, u - .35) * 5) * m.sin(u * 40) * fall
            self.roll.set(T(-.10 - .05 * fall, lerp(r, .02, fall), -.72 - .06 * fall) @ E(lerp(90, 0, fall) + wob, 0, wob * .8) @ S(1.5))
        self.cam.look((lerp(-.62, -.16, k), .27, -1.95), (lerp(-.72, -.05, k), .24, -.6), 50)


class Sguardo(Sala3):
    dur = 3 * B

    def frame(self, f):
        t = f / FPS
        self.stato(FINE_SALA)
        c = self.cop
        c.x, c.z, c.turn = 0, -.4, 0
        k = smooth((t - .45) / .55)
        c.nod, c.brow = lerp(34, -1, k), lerp(0, -.5, k)
        c.update(1.1)
        self.cam.look((0, 1.36, lerp(-1.95, -1.62, t / self.dur)), (0, 1.5, -.4), 45)


class Occhi(Sala3):
    """Il cilindro sbircia da sotto la cesta."""
    dur = 2 * B

    def alza(self, t):
        return self.l

    def __init__(self):
        self.l = 0
        super().__init__()

    def frame(self, f):
        t = f / FPS
        self.l = .34 * smooth((t - .12) / .2) * (1 - smooth((t - .74) / .1))
        self.stato(FINE_SALA)
        self.cop.z = 9
        self.cop.update(0)
        self.cam.look((.84, 1.42, lerp(-1.4, -1.1, t / self.dur)), (.88, 1.56, .35), 46)


class Piano(Fuga):
    """Piano B: via tutti, ma la slot viene con noi."""
    dur = 6 * B

    def __init__(self):
        super().__init__()
        self.load = Prop('SlotMachine')
        for (a, x) in zip(self.cast, (-.46, .46, 0, 0)):
            a.x = x
            a.speed = 3.3
        self.red, self.yel, self.hat, self.pur = self.cast
        r = random.Random(5)
        self.spill = [(Prop('Coin'), r.uniform(-.8, .8), r.random(), r.uniform(1, 3)) for _ in range(26)]

    def frame(self, f):
        t = f / FPS
        z = 52 - 4.6 * t
        bob = .05 * abs(m.sin(t * 15.5))
        for a, d in ((self.red, -.62), (self.yel, -.55), (self.pur, .8)):
            a.z = z + d
            a.over = {0: (-176, -8, 0, -3), 1: (-176, -8, 0, 3)}
            a.gape, a.brow, a.turn = .9, 1, 0
            a.update(t)
        y = 2.24 + bob
        self.load.set(T(0, y, z - 1.0) @ E(90 + 2 * m.sin(t * 9), 0, 2.5 * m.sin(t * 7)) @ S(.95))
        h = self.hat
        h.pose, h.speed, h.y, h.z = 'Sit', 0, y - .06, z + .15
        h.over = {0: (-30, -30, 0, -14), 1: (-150 - 16 * m.sin(t * 13), -26, 0, 12)}
        h.gape, h.brow = 1, 1
        h.update(t)
        for i, c in enumerate(self.cars):
            x, q = ((-2.6, 3.6), (2.7, 4.3), (.1, 7.4))[i]
            q = z + q - t * .8
            c.set(T(x + .15 * m.sin(t * 5 + i * 2), 0, q) @ E(0, 180 + 3 * m.sin(t * 5 + i * 2)))
            on = (t * 7 + i * .4) % 1 < .5
            for j, l in enumerate(self.lights[i]):
                l.location = to_blender((x + (.45 if j else -.45), 1.95, q - .4))
                l.data.energy = 900 if on == bool(j) else 0
        self.key.location = to_blender((0, 3.4, z - 3.8))
        self.key.data.energy = 520
        self.fill.location = to_blender((0, 5.0, z + 2.2))
        for b, x, u, s in self.bills:
            b.show(False)
        for b, x, u, s in self.spill:
            k = (t * 1.2 + u) % 1
            b.set(T(x * (.5 + k), max(.03, y + .4 + 1.2 * k - 4.2 * k * k), z + 1.1 + k * 3.4) @ E(k * 700 * s, s * 90) @ S(1.6))
        self.cam.look((.7 * m.sin(t * 1.3 + .4), 2.1, z - 5.6), (0, 1.95, z + .5), 62, roll=3 * m.sin(t * 3), shake=.02, t=t)


trailer.SHOTS.clear()
trailer.SHOTS.update(casino=Sala3, moneta=Moneta, sguardo=Sguardo, occhi=Occhi, piano=Piano)

if __name__ == '__main__':
    trailer.main()
