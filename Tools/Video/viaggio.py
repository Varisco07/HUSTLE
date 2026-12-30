"""Zoom infinito: sette mondi di HUSTLE uno dentro l'altro, senza tagli. L'ultimo riporta al primo.

python viaggio.py citta.blend cartella scena [parte/parti] [larghezza] [campioni] [fotogrammi]
Ogni scena finisce con la camera davanti a un varco (TV, pupilla, oblo', lente...) che riempie il quadro.
viaggio_montaggio.py ci mette dentro la scena dopo.
"""
import trailer
from trailer import *
from corto import Sala3, Oggetto, cesta, panni
import corto

B = BEAT
FOV = 60
TANG = m.tan(m.radians(FOV / 2))
LENTO = .16     # velocita' con cui si entra in un mondo


class Varco:
    """P centro, hp altezza del rettangolo 9:16 che alla fine coincide col quadro, D0 distanza iniziale, lato di partenza."""
    battute = 6
    ellisse = False
    D0, hp, fuori = 5., 1., (0, .3)

    def punto(self):
        return self.P

    def giro(self, t, roll=0):
        T = self.dur
        u = min(1, t / T)
        s = LENTO * u + (1 - LENTO) * u ** 2.2          # si atterra piano, poi il varco risucchia
        Df = self.hp / 2 / TANG
        D = self.D0 * (Df / self.D0) ** s
        w = max(0, (D - Df) / (self.D0 - Df))
        P = self.punto()
        eye = (P[0] + self.fuori[0] * w, P[1] + self.fuori[1] * w, P[2] + self.verso * D)
        k = w ** .8
        aim = (P[0], P[1] + getattr(self, 'mira', 0) * k, P[2])
        self.cam.look(eye, aim, FOV, roll=roll * m.sin(m.pi * u) * min(1, w * 4))
        self.eye, self.P_ = eye, P


def tv():
    """Una vecchia TV messa in piedi su un barile."""
    g = Mesh('TV')
    g.box((0, 0, .22), (.62, .94, .40), 'WoodDark', .05)
    g.box((0, 0, .02), (.54, .86, .04), 'Black', .02)
    for x in (-.12, .12):
        g.cyl((x * .3, .47, .2), (x * 2.6, .92, .3), .012, 'Chrome', n=8)
    return g


class Grotta1(Varco):
    battute = 6
    P, hp, D0, verso, fuori = (0, 1.42, -46.02), .74, 5.6, 1, (0, .35)

    def __init__(self):
        self.dur = self.battute * B
        cull(0, -46, 60, 14)
        sky(**DUSK)
        lamp(-.8, 2.7, -42.0, 260, 'FFD8A0', .5), lamp(-2.6, 1.2, -48.6, 260, 'FF8A3C', .3), lamp(2.4, 2.2, -47.5, 150, '6FA8FF', .5)
        self.glow = lamp(0, 1.4, -45.5, 18, '9FD0FF', .3)
        self.tv = Oggetto(tv())
        self.tv.set(T(*self.P) @ E(0, 180) @ T(0, 0, .001))
        Prop('Barrel', 0, .2, -46.25, 0, .78)
        self.cast = [Actor(x, .21, z, y, p, phase=i * 1.7, **AMICI[i]) for i, (x, z, y, p) in enumerate([(-.95, -45.7, 25, 'Cheer'), (-1.55, -44.9, 40, 'Wave'), (.98, -45.7, -25, 'Cheer'), (1.55, -44.8, -40, 'Cross')])]
        self.cam = Camera()

    def frame(self, f):
        t = f / FPS
        for i, a in enumerate(self.cast):
            a.hop = .1 * abs(m.sin(m.pi * t / B)) if a.pose == 'Cheer' else 0
            a.gape = .5
            a.update(t)
        self.giro(t, 5)


class Vicolo2(Varco, trailer.Gioco):
    battute = 7
    hp, D0, verso, fuori, ellisse = .0732, 2.9, -1, (.10, .25), (.034, .046)
    mira = -.28

    def __init__(self):
        trailer.Gioco.__init__(self)
        self.dur = self.battute * B
        for h in self.hands.hand + self.hands.fore:
            h.show(False)
        for a in [self.client] + self.crowd:
            for o, *_ in a.pieces:
                bpy.data.objects.remove(o)
        r = random.Random(5)
        self.boss = Actor(0, 0, .95, 180, 'Deal', phase=.4, **AMICI[2])
        self.crowd = [Actor(x, 0, z, y, 'Cheer', phase=i * 1.7, **l) for i, (x, z, y, l) in enumerate([(-.98, 1.05, 160, AMICI[0]), (1.0, 1.1, 200, AMICI[1]), (-1.75, .4, 120, dict(skin=2, hair=0, shade=1, top=7, style=0, face=1, pants=1)), (1.75, .4, 240, anyone(r)), (-.5, 2.1, 175, anyone(r)), (.55, 2.2, 185, AMICI[3])])]
        lamp(-.5, 1.75, -.3, 22, 'FFF0D8', .3)

    def punto(self):
        q = self.boss.bones['eyes'] @ Vector((.075, 0, .0225))
        return tuple(q)

    def frame(self, f):
        t = f / FPS
        p, lift, die, act, dx = self.cups(1.0 + t * 1.0)
        for i in range(3):
            self.cup[i].set(T(p[i][0], .781, p[i][2]))
        d = dx or tuple(p[die])
        self.die.set(T(d[0], .8015, d[2]))
        b, tt = self.boss, t + .4
        k = 1 - smooth(t / self.dur * 1.5)
        b.nod = -m.sin(tt * .7) * 3 + 10 * k
        b.turn = -m.sin(tt * .43) * 7 + 5 * m.sin(t * 5) * k
        b.brow = 1.1 * smooth((t - 1.4) / .3)
        b.over = {i: (-46 + 9 * m.sin(t * 13 + i * 2.5), -34 - 9 * m.sin(t * 13 + i * 2.5), (1 - 2 * i) * -12, (i * 2 - 1) * 5) for i in (0, 1)}
        b.update(t)
        if b.bones['lids'] is not None:       # la pupilla resta aperta
            for o, bone, *_ in b.pieces:
                if bone == 'lids':
                    o.hide_render = True
        for a in self.crowd:
            a.hop = .08 * abs(m.sin(m.pi * t / B + a.phase))
            a.gape = .6
            a.update(t)
        self.giro(t, -5)


class Lavanderia3(Varco, Sala3):
    battute = 6
    P, hp, D0, verso, fuori, ellisse = (0, .799, .628), .593, 5.1, -1, (0, .75), (.34, .34)
    mira = .55

    def __init__(self):
        Sala3.__init__(self)
        self.dur = self.battute * B
        self.big = Prop('Washer', 0, 0, 1.4, 0, 1.7)
        self.base = corto.CONTROLLO
        self.inside = lamp(0, .85, .2, 10, 'FF60D0', .2)
        for a, q in ((self.red, (-1.15, .75, 165, 'Hold')), (self.yel, (-1.75, .1, 150, 'Hold')), (self.hat, (1.1, .7, 195, 'Hat')), (self.pur, (1.75, .1, 210, 'Hold')), (self.p3, (2.4, 1.2, 230, 'Hold'))):
            self.end[a] = q

    def frame(self, f):
        t = f / FPS
        self.cop.z = 9
        self.stato(self.base)
        self.door.set(T(-.74, 0, 2.98) @ S(2.02, .99, 1))
        for i, a in enumerate((self.red, self.yel, self.hat, self.pur)):
            a.hop = .09 * abs(m.sin(m.pi * t / B + i))
            a.turn = 14 * m.sin(t * 6.6 + i)
            a.update(t)
            c, w = self.basket[a]
            if a is self.hat:
                for o, bone, *_ in a.pieces:
                    if o.name.startswith('TopHat'):
                        o.hide_render = True
                c.set(T(a.x, 1.93 + a.hop, a.z) @ E(180, 0, 0))
            else:
                root = T(a.x, .78 + a.hop, a.z) @ E(0, a.yaw) @ T(0, 0, .42)
                c.set(root), w.set(root)
        self.big.set(T(.012 * m.sin(t * 60), 0, 1.4) @ E(0, 0, .8 * m.sin(t * 47)) @ S(1.7)) if t < self.dur * .8 else self.big.set(T(0, 0, 1.4) @ S(1.7))
        self.inside.data.energy = 12 + 10 * m.sin(m.tau * t / B)
        self.cop.update(0)
        self.giro(t, 4)


class Club4(Varco, trailer.Club):
    battute = 6
    P, hp, D0, verso, fuori = (248.3, 2.05, 246.0), 1.05, 6.6, -1, (0, -.35)
    mira = -.35

    def __init__(self):
        trailer.Club.__init__(self)
        self.dur = self.battute * B
        g = Mesh('Schermo')
        g.box((0, 0, .06), (.74, 1.19, .1), 'Black', .02)
        for s in (-1, 1):
            g.box((s * .39, 0, .02), (.05, 1.25, .1), 'NeonPink')
            g.box((0, s * .63, .02), (.83, .05, .1), 'NeonCyan')
        self.led = Oggetto(g)
        self.led.set(T(*self.P))
        for a, (x, z) in zip(self.cast, [(-1.5, .9), (-.95, .1), (.95, .2), (1.55, 1.0), (-1.1, 1.9), (-2.3, .2), (1.15, 1.9), (-1.9, 2.4), (1.9, 2.4), (2.4, .1)]):
            a.x, a.z = 248.3 + x, 242 + z
            a.yaw = 180 + x * 14
        self.dj.x, self.dj.yaw = 249.35, 195
        lamp(248.3, 1.6, 239.3, 60, 'FFE8F4', .5)

    def frame(self, f):
        t = f / FPS
        beat = (t / B) % 1
        for i, l in enumerate(self.spot):
            l.data.energy = 900 * m.exp(-((t / B - i * .5) % 2) * 1.5) + 90
        for i, a in enumerate(self.cast):
            a.hop = .17 * abs(m.sin(m.pi * t / B + (i % 2) * .6))
            a.update(t)
        self.dj.nod = 14 * m.exp(-beat * 3)
        self.dj.update(t)
        self.giro(t, -6)


class Polizia5(Varco, trailer.Fuga):
    battute = 6
    hp, D0, verso, fuori, ellisse = .115, 4.6, -1, (-.15, .35), (.086, .062)
    mira = -.35

    def __init__(self):
        trailer.Fuga.__init__(self)
        self.dur = self.battute * B
        self.cop = Actor(0, 0, 50, 180, 'Cross', phase=.5, skin=1, hair=22, shade=1, top=9, pants=6, style=17, shoe=2, face=1, extra=2)
        self.side = [Actor(x, 0, z, 180, 'Stand', speed=0, phase=x, sex=1, skin=3, hair=22, shade=1, top=9, pants=6, style=15, shoe=2) for x, z in ((-1.35, 50.9), (1.35, 50.9))]
        for b, *_ in self.bills:
            b.show(False)
        self.key.data.energy, self.fill.data.energy = 330, 380

    def punto(self):
        return tuple(self.cop.bones['head'] @ Vector((.097, 1.5 - NECK, .286)))

    def frame(self, f):
        t = f / FPS
        c, tt = self.cop, t + .5
        c.nod, c.turn, c.brow = -m.sin(tt * .7) * 3, -m.sin(tt * .43) * 7, -.4
        c.update(t)
        for a in self.side:
            a.over = {0: (12, -70, 60, -34), 1: (12, -70, -60, 34)}
            a.update(t)
        for i, a in enumerate(self.cast):       # i soci scappano oltre la camera
            a.x = (-1.0, .95, -1.5, 1.5)[i]
            a.z = 49.3 + (0, .3, -.9, -.7)[i] - 3.4 * t
            a.over, a.gape, a.brow, a.speed = ({0: (-150, -22, 0, -8), 1: (-150, -22, 0, 8)} if i == 2 else {}), .9, 1, 3.4
            a.update(t)
        for i, k in enumerate(self.cars):
            x, z = ((-2.7, 52.6), (2.7, 52.9), (0, 54.6))[i]
            k.set(T(x, 0, z) @ E(0, 180 + (14, -14, 0)[i]))
            on = (t * 6 + i * .4) % 1 < .5
            for j, l in enumerate(self.lights[i]):
                l.location = to_blender((x + (.45 if j else -.45), 1.95, z - .5))
                l.data.energy = 900 if on == bool(j) else 0
        self.key.location, self.fill.location = to_blender((.8, 2.9, 46.8)), to_blender((0, 4.6, 52.6))
        self.giro(t, 5)


class Palazzo6(Varco, trailer.Finale):
    battute = 6
    P, hp, D0, verso, fuori = (293, 1.5, 241.3), 2.5, 20.5, -1, (0, .2)
    mira = 6.6

    def __init__(self):
        trailer.Finale.__init__(self)
        self.dur = self.battute * B
        for a, (x, z, y) in zip(self.cast, ((-1.9, 234.4, 160), (-1.25, 235.6, 168), (1.25, 235.6, 192), (1.9, 234.4, 200))):
            a.x, a.z, a.yaw, a.pose = 293 + x, z, y, 'Cheer'

    def frame(self, f):
        t = f / FPS
        for i, mt in enumerate(self.on):
            n = mt.node_tree.nodes['Principled BSDF'].inputs
            n['Emission Strength'].default_value = 3 + 2.5 * m.exp(-((t / B - i / 6) % 1) * 4)
            n['Base Color'].default_value = (.5, .28, .05, 1)
        self.glow.data.energy = 900
        for i, a in enumerate(self.cast):
            a.hop = .13 * abs(m.sin(m.pi * t / B + i % 2))
            a.nod = -4
            a.update(t)
        for n, x, y, z, v, p in self.rain:
            yy = (y + 13 - v * (t + 4) * 1.5) % 13 + .2
            xx = x if abs(x) > .75 else x + m.copysign(1.0, x)
            n.show(True)
            n.set(T(293 + xx + .4 * m.sin(t * 2 + p), yy, 232.5 + z + .3 * m.cos(t * 1.7 + p)) @ E(t * 170 + p * 40, p * 90, 40 * m.sin(t * 3 + p)) @ S(1.9))
        self.giro(t, -3)


class Dado7(Varco, trailer.Sala):
    battute = 8
    P, hp, D0, verso, fuori, ellisse = (292.941, 1.44, 252.603), .071, 7.4, -1, (0, .25), (.040, .042)
    mira = .25

    def __init__(self):
        trailer.Sala.__init__(self)
        self.dur = self.battute * B
        for a, (x, z, y) in zip(self.boss, ((-1.0, 252.3, 150), (-1.75, 251.4, 135), (1.0, 252.3, 210), (1.75, 251.4, 225))):
            a.x, a.z, a.yaw, a.speed, a.pose = 293 + x, z, y, 0, 'Cheer'
        self.key.location = to_blender((292.2, 2.8, 250.4))
        self.key.data.energy = 120
        r = random.Random(3)
        self.chip = [(Prop('Coin'), r.uniform(-1, 1), r.uniform(2.2, 4.4), r.uniform(-1.2, .2), r.random()) for _ in range(30)]

    def frame(self, f):
        t = f / FPS
        for a in self.cast:
            a.update(t)
        tesi = t > self.dur * .5
        for i, a in enumerate(self.boss):
            a.hop = .11 * abs(m.sin(m.pi * t / B + i)) if not tesi else 0
            a.pose = 'Shock' if tesi else 'Cheer'
            a.gape, a.brow = (1, 1.2) if tesi else (.3, .2)
            a.update(t)
        for c, x, up, z, w in self.chip:
            h = (t + w) % 1
            x = x if abs(x) > .25 else m.copysign(.25, x) + x
            c.show(not tesi)
            c.set(T(293 + x * (.5 + h), 1.5 + up * h - 4.9 * h * h, 252.4 + z * h) @ E(h * 800, x * 300) @ S(1.3))
        self.giro(t, 5)


SCENE = [('v1', Grotta1), ('v2', Vicolo2), ('v3', Lavanderia3), ('v4', Club4), ('v5', Polizia5), ('v6', Palazzo6), ('v7', Dado7)]


def registra(cls):
    """Accanto ai fotogrammi salva dove cade il varco nel quadro (angoli del rettangolo e, se serve, ellisse)."""
    import json
    vecchia = cls.frame

    def frame(self, f):
        vecchia(self, f)
        bpy.context.view_layer.update()
        M_ = self.cam.o.matrix_world.inverted()

        def pr(x, y):
            P = self.P_
            q = M_ @ Vector(to_blender((P[0] + x * -self.verso, P[1] + y, P[2])))
            k = 1 / (-q.z * TANG)
            return [(.5 + q.x * k * 16 / 9 / 2), .5 - q.y * k / 2]
        h, w = self.hp / 2, self.hp / 2 * 9 / 16
        d = dict(q=[pr(-w, h), pr(w, h), pr(w, -h), pr(-w, -h)])
        if self.ellisse:
            a, b = self.ellisse
            d['e'] = [pr(a * m.cos(i * m.tau / 40), b * m.sin(i * m.tau / 40)) for i in range(40)]
        cart = pathlib.Path(sys.argv[2]) / sys.argv[3]
        cart.mkdir(parents=True, exist_ok=True)
        (cart / f'{f:04d}.json').write_text(json.dumps(d))
    cls.frame = frame
    return cls


trailer.SHOTS.clear()
trailer.SHOTS.update({n: registra(c) for n, c in SCENE})

if __name__ == '__main__':
    trailer.main()
