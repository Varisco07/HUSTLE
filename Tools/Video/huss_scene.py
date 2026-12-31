"""Le inquadrature di "In this town... HUSS!". Pose a 12 al secondo, zoom in montaggio.

python huss_scene.py citta.blend cartella scena [larghezza] [campioni] [frazioni]
"""
from zio_scene import *

FPS = 12
TH = json.loads((pathlib.Path(__file__).parent / 'Voce/huss/tempi.json').read_text())
BATT = TH['battute']
INIZI = [0] + [b['t'] - (.0 if b.get('colpi') else .05) for b in BATT[1:]] + [TH['fine']]
MEZZO = .24          # mezzo battito: ogni scambio di bicchieri dura cosi'
SCAMBI = [(0, 1), (1, 2), (0, 2), (0, 1), (0, 2), (1, 2)]
NOTTE2 = dict(top='10185A', low='4A3E86', strength=1.05)
BUTTAFUORI = dict(skin=4, hair=6, top=0, style=7, neck=4, extra=2, shoe=2, nose=5, skull=2, size=7, girth=7)
BARO = dict(RUOLI['barone'])
SPOGLIO = dict(BARO, hair=17)               # senza cilindro
RE = dict(IO, hair=10)                      # il ragazzino col cilindro
VESTITI = {'Card': None}


class Banco:
    """Uno scatolone, tre bicchieri e chi li mescola."""
    alto = None

    def __init__(self, sc, x, z, yaw, chi, y=0, k=0, scala=1):
        self.R = T(x, y, z) @ E(0, yaw - 180)
        self.box = Prop('Cartone')
        if Banco.alto is None:
            Banco.alto = max((CI @ (o.matrix_world @ Vector(c))).y for o, _ in self.box.parts for c in o.bound_box)
        self.box.set(self.R)
        self.cup = [Prop('Cup') for _ in range(3)]
        p = self.R @ Vector((0, 0, .62))
        self.a = Omino(p.x, y, p.z, yaw, 'Stand', chi=chi, phase=k * 1.7)
        self.k = k
        self.va(0)

    def va(self, t, forza=1):
        """Mescola a tempo: a ogni mezzo battito due bicchieri si scambiano."""
        n, u = divmod(max(0, t) / MEZZO, 1)
        slot = [0, 1, 2]
        for q in range(int(n)):
            i, j = SCAMBI[(q + self.k) % 6]
            slot[i], slot[j] = slot[j], slot[i]
        xy = {c: ((i - 1) * .22, 0.) for i, c in enumerate(slot)}
        if forza:
            i, j = SCAMBI[(int(n) + self.k) % 6]
            u = smooth(u)
            z = .12 * m.sin(u * m.pi)
            xy[slot[i]], xy[slot[j]] = (lerp((i - 1) * .22, (j - 1) * .22, u), z), (lerp((j - 1) * .22, (i - 1) * .22, u), -z)
        for c, (x, z) in xy.items():
            self.cup[c].set(self.R @ T(x, Banco.alto, z) @ S(1.12))
        a = self.a
        a.over = {q: (-34 + 13 * forza * m.sin(t * 2 * m.pi / (2 * MEZZO) + q * 2.6), -42, (1 - 2 * q) * -13, 0) for q in (0, 1)}
        a.lean, a.nod = 6, 8 + 5 * forza * abs(m.sin(t * m.pi / (2 * MEZZO)))
        a.hop = .035 * forza * abs(m.sin(t * m.pi / (2 * MEZZO)))


class H(Z):
    """Base: statica, la camera la muove il montaggio."""
    def frame(self, f):
        t = f / FPS
        self.anima(t)
        for a in self.gente:
            a.update(t)

    def banco(self, *p, **k):
        b = Banco(self, *p, **k)
        self.gente.append(b.a)
        return b

    def strada(self, cielo=NOTTE2, sgombera=9):
        sky(**cielo)
        neon()
        sgombra()
        libera(0, 7, sgombera, *AUTO)


class Tutti(H):
    citta = False
    cam_, fov = ((0, 1.95, -3.3), (0, 1.15, 1.2)), 62

    def prepara(self):
        Q.Retro.prepara(self)
        r = random.Random(8)
        for x, z, c in ((-1.0, 1.7, 'socio_verde'), (1.05, 1.75, 'socia_blu'), (-.75, -.55, None), (.8, -.5, None)):
            self.metti(x, 0, z, 180 if z > 0 else 0, 'Cheer', chi=c or caso(r), phase=x)

    anima = Q.Retro.anima


class Io(H):
    """Solo, sotto un lampione."""
    cam_, fov = ((.0, 1.6, -4.6), (0, 1.25, .6)), 48

    def prepara(self):
        self.strada()
        self.luce = lamp(0, 3.4, -.5, 260, 'FFD8A0', .25, 'SPOT', (0, 0, .3), 62)
        lamp(-1.4, 2, -2.6, 40, '9FB8FF', .5)
        self.b = self.banco(0, 0, 180, IO)

    def anima(self, t):
        self.b.va(0, 0)
        self.b.a.nod, self.b.a.turn, self.b.a.brow = 0, 0, -.6


class Huss1(H):
    cam_, fov = ((.0, 1.62, -2.0), (0, 1.12, .55)), 46

    def prepara(self):
        self.strada()
        lamp(-1.0, 2.5, -1.7, 190, 'FFD8A0', .4), lamp(1.5, 2.3, 1.8, 170, '7FA8FF', .4)
        self.b = self.banco(0, 0, 180, IO)

    def anima(self, t):
        self.b.va(t)


class Roul(H):
    """In lavanderia, fra le lavatrici, la roulette."""
    citta = False
    cam_, fov = ((-.5, 2.25, -2.9), (.05, 1.0, .9)), 58

    def prepara(self):
        stanza('Cream', 'Teal', 'Tiles', None, w=6.4)
        lamp(0, 3.2, -.5, 300, 'FFF0D8', .7), lamp(-2.2, 1.8, -1.6, 90, 'FFC890', .5)
        for x in (-2.5, -1.55, -.6, .35, 1.3, 2.25):
            Prop('Washer', x, 0, 2.95, 0, 1.1)
        Prop('RouletteTable', 0, 0, .5, 0, .8)
        r = random.Random(41)
        self.metti(.1, 0, 1.5, 180, 'Deal', chi='croupier')
        for x, z, w in ((-1.6, .2, 70), (1.65, .3, 290), (-1.15, 1.5, 140), (1.35, 1.6, 215)):
            self.metti(x, 0, z, w, 'Cheer', chi=caso(r))

    def anima(self, t):
        for i, a in enumerate(self.gente[1:]):
            a.hop = .1 * abs(m.sin(m.pi * t * 2.08 + i))


class Dadi(H):
    """Sul ring si tirano i dadi."""
    citta = False
    cam_, fov = ((.5, 2.1, -3.0), (0, 1.05, .6)), 58

    def prepara(self):
        stanza('Black', 'WoodDark', 'WoodDark', 'NeonPink', w=9, d=8, h=4.2)
        lamp(0, 3.6, -.9, 620, 'FFE8C8', .4), lamp(-2.6, 2, -1.5, 110, 'FF5040', .5), lamp(2.8, 2.2, 1.5, 120, '60A0FF', .5)
        Prop('BoxingRing', 0, -.95, 2.0, 0, .9)
        Prop('DiceTable', 0, 0, -.1, 0, .72)
        r = random.Random(52)
        self.metti(-1.25, 0, .75, 150, 'Cheer', chi=caso(r, style=10, hair=28)), self.metti(1.3, 0, .75, 212, 'Cheer', chi=dict(BUTTAFUORI, style=1, neck=0, top=2))
        self.metti(0, 0, 1.05, 180, 'Wave', chi='gino'), self.metti(-1.75, 0, -.3, 80, 'Shock', chi=caso(r)), self.metti(1.8, 0, -.3, 280, 'Cheer', chi=caso(r))
        self.d = [Prop('Die') for _ in range(2)]

    def anima(self, t):
        for i, a in enumerate(self.gente):
            a.hop = .08 * abs(m.sin(m.pi * t * 2.08 + i))
        for i, d in enumerate(self.d):
            u = (t * 1.1 + i * .06) % 1.2
            d.set(T(.5 - 1.0 * u + i * .16, 1.05 + max(0, .75 * u * (1.0 - u)) * 1.4, -.35 + .25 * i) @ E(u * 700, u * 500, i * 40) @ S(2.6))


class BruniH(H):
    """L'ispettrice tira la leva, e guarda se qualcuno la vede."""
    citta = False
    cam_, fov = ((-1.0, 1.5, -1.9), (.12, 1.2, 1.2)), 52

    def prepara(self):
        stanza('Purple', 'Black', 'Parquet', 'NeonPink')
        lamp(-.6, 2.2, -1.2, 260, 'FFE0B8', .4), lamp(1.8, 2.6, .5, 160, 'FF4AA0', .4), lamp(-2.2, 2, 1.8, 110, '6A5AFF', .4)
        for x in (-1.6, -.65, .3, 1.25, 2.2):
            Prop('SlotMachine', x, 0, 1.9)
        self.b = self.metti(.3, 0, .85, 14, 'Use', chi='bruni', phase=.4)
        r = random.Random(3)
        self.m = [(Prop('Coin'), r.uniform(-.9, .9), r.uniform(1.6, 3.2), r.uniform(.4, 1.4), r.random()) for _ in range(26)]

    def anima(self, t):
        self.b.yaw = 14 - 178 * smooth((t - .75) / .16)
        self.b.nod = 0
        self.b.brow = 1.2 * smooth((t - .75) / .16)
        for c, x, up, z, w in self.m:
            h = (t * 1.1 + w) % 1
            c.set(T(.3 + x * h, .85 + up * h - 4.9 * h * h, 1.5 - z * h) @ E(h * 800, x * 300) @ S(1.3))


class Zia(H):
    """Il dente vola sul tavolo da blackjack."""
    citta = False
    cam_, fov = ((.35, 1.55, -1.9), (0, 1.12, .9)), 50

    def prepara(self):
        stanza('Teal', 'WoodDark', 'Parquet', 'NeonGold')
        lamp(-.5, 2.0, -1.1, 210, 'FFE8C8', .4), lamp(2.2, 2.2, 1.4, 130, 'FF6040', .4), lamp(-2.4, 2, 1.8, 90, '60B0FF', .4)
        Prop('BlackjackTable', 0, 0, .0, 180, .85)
        self.z = self.metti(0, 0, 1.0, 180, 'Stand', chi='rosa', phase=.4)
        r = random.Random(14)
        self.metti(-1.15, 0, 1.5, 155, 'Shock', chi=caso(r)), self.metti(1.2, 0, 1.5, 205, 'Cheer', chi=caso(r))
        self.d = Prop('Food_dente')

    def anima(self, t):
        u = max(0, t - .62)
        self.z.pose, self.z.brow = ('Shock', 1.4) if u > 0 else ('Deal', .2)
        self.z.hop = .08 * m.sin(m.pi * min(1, u / .3))
        k = min(1, u / .75)
        self.d.show(u > 0)
        self.d.set(T(.05 - .10 * k, 1.22 + .75 * k * (1 - k) * 2.2 - .28 * k, .72 - 1.25 * k) @ E(k * 540, 160 + k * 200) @ S(.06 + .12 * k))


class Nome(H):
    cam_, fov = ((.12, 1.32, -1.15), (0, 1.27, .55)), 40

    def prepara(self):
        self.strada()
        lamp(-.8, 2.1, -.9, 75, 'FFD8A0', .4), lamp(1.4, 2.3, 1.8, 150, '7FA8FF', .4)
        self.k = self.io(0, 0, .55, 180, 'Stand')

    def anima(self, t):
        self.k.turn = 16 * m.sin(max(0, t - .1) * 13) if t < .6 else 0
        self.k.brow = -.7


class Huss2(H):
    """I giorni passano, lui no: il cielo gira."""
    cam_, fov = ((-1.05, 1.35, -2.5), (.05, 1.15, .9)), 54

    def prepara(self):
        self.strada(dict(GIORNO, sun=(48, 32)))
        self.b = self.banco(0, 0, 180, IO)
        w = bpy.context.scene.world.node_tree.nodes
        self.ramp, self.bg = next(n for n in w if n.type == 'VALTORGB').color_ramp, w['Background']
        self.sole = next(o for o in bpy.context.scene.objects if o.name.startswith('sole'))
        lamp(-1.0, 2.4, -1.8, 130, 'FFE0B8', .4)

    def anima(self, t):
        self.b.va(t * 1.0)
        g = (t / (2 * .48)) % 1                      # un giorno ogni due battiti
        luce = min(1, max(0, .45 + .95 * m.sin(g * 2 * m.pi + .4)))
        alba = max(0, 1 - abs(luce - .35) * 3)
        for e, giorno, notte, rosa in ((0, 'FBE9C8', '3C3468', 'FF9A5C'), (1, '3F93E6', '0E1650', '5A4AA0')):
            a, b, c = (surfaces.linear(q) for q in (giorno, notte, rosa))
            v = [lerp(b[i], a[i], luce) for i in range(3)]
            self.ramp.elements[e].color = (*[lerp(v[i], c[i], alba * .7) for i in range(3)], 1)
        self.sole.data.energy = 3.4 * luce
        a, h = m.radians(-80 + 160 * ((g + .1) * 2 % 1)), m.radians(38)
        self.sole.rotation_euler = Vector(to_blender((m.sin(a) * m.cos(h), -m.sin(h), m.cos(a) * m.cos(h)))).to_track_quat('-Z', 'Y').to_euler()


class BaroneH(H):
    """Limousine, buttafuori e pioggia di soldi."""
    cam_, fov = ((-.55, .85, -1.5), (.1, 1.75, 4)), 60

    def prepara(self):
        self.strada(TRAMONTO, 12)
        y = 0
        R = T(.2, 0, 6.2) @ E(0, 90)
        Prop('CarLimo').set(R)
        for sx in (-1, 1):
            for zz in (2.05, -2.02):
                Prop('WheelLux').set(R @ T(sx * .82, .36, zz) @ E(0, 0 if sx > 0 else 180) @ S(1.35, .36, .36))
        self.b = self.metti(0, 0, 3.2, 182, 'Stand', speed=1.0, chi=BARO, phase=0)
        for s in (-1, 1):
            self.metti(s * 1.05, 0, 4.0, 180, 'Stand', speed=1.0, chi=BUTTAFUORI, phase=s)
        lamp(-1.2, 1.6, .2, 90, 'FFE0B8', .5)
        r = random.Random(5)
        self.n = [(Prop('Note'), r.uniform(-2, 2), r.uniform(0, 4), r.uniform(-.4, 5), r.uniform(0, 9)) for _ in range(60)]

    def anima(self, t):
        self.b.z = 3.5 - .85 * t
        for i, a in enumerate(self.gente[1:]):
            a.z = 4.3 - .85 * t
        self.b.over = {0: (-20, -30, 0, -26), 1: (-70, -40 - 14 * m.sin(t * 5), -10, 6)}
        for c, x, y, z, p in self.n:
            c.set(T(x + .3 * m.sin(t * 2 + p), (y - 1.4 * t) % 4, z) @ E(t * 170 + p * 40, p * 90, 40 * m.sin(t * 3 + p)) @ S(1.6))


class BoxH(H):
    """Lo scatolone piomba davanti al Barone."""
    cam_, fov = ((1.35, 1.5, -2.5), (-.05, 1.0, .1)), 54

    def prepara(self):
        self.strada(TRAMONTO, 12)
        lamp(1.6, 2.4, -1.8, 110, 'FFE0B8', .5)
        self.b = Banco(self, 0, 0, 180, IO, k=1)
        self.gente.append(self.b.a)
        self.r = self.metti(0, 0, -1.05, 8, 'Cross', chi=BARO, phase=2)
        self.r.x = -.25

    def anima(self, t):
        self.b.va(0, 0)
        u = max(0, .45 - t) / .45
        su = 1.6 * u * u
        self.b.box.set(self.b.R @ T(0, su + .05 * m.exp(-max(0, t - .45) * 9) * abs(m.sin(t * 30)), 0))
        for c in self.b.cup:
            c.show(t > .5)
        self.b.a.brow = -.6
        self.b.a.over = {0: (-150 * u - 30, -30, 0, -6), 1: (-150 * u - 30, -30, 0, 6)}


class Risate(H):
    """Tutti ridono tenendosi la pancia."""
    cam_, fov = ((0, 1.35, -2.9), (0, 1.25, .6)), 54

    def prepara(self):
        self.strada(TRAMONTO, 12)
        lamp(-1.2, 2.4, -2.0, 150, 'FFE0B8', .5)
        r = random.Random(23)
        for x, z, c in ((0, .5, BARO), (-.72, .2, 'gino'), (.74, .2, 'rosa'), (-1.15, 1.1, caso(r)), (1.2, 1.15, 'nives'), (-.42, 1.4, BUTTAFUORI), (.48, 1.4, caso(r))):
            self.metti(x, 0, z, 180, 'Stand', chi=c, phase=x * 3)

    def anima(self, t):
        for i, a in enumerate(self.gente):
            q = abs(m.sin(t * 13 + i * .9))
            a.lean, a.nod, a.hop, a.brow = -9 + 14 * q, -14 + 12 * q, .05 * q, 1.0
            a.over = {0: (-34, -92, 34, -4), 1: (-34, -92, -34, 4)} if i % 2 else {0: (-34, -92, 34, -4), 1: (-88, -14, 0, 6)}


class Sfida(H):
    """Lui mescola, il Barone segue con gli occhi."""
    cam_, fov = ((-1.75, 1.6, -1.6), (.0, 1.06, -.05)), 56

    def prepara(self):
        self.strada(TRAMONTO, 12)
        lamp(-1.8, 2.5, -.6, 150, 'FFE0B8', .5)
        self.b = self.banco(0, 0, 180, IO, k=2)
        self.r = self.metti(0, 0, -1.0, 0, 'Stand', chi=BARO, phase=2)
        r = random.Random(61)
        self.metti(1.25, 0, .1, 268, 'Stand', chi='rosa', phase=3), self.metti(1.35, 0, -.75, 290, 'Stand', chi='gino', phase=4)
        self.metti(1.6, 0, 1.0, 240, 'Stand', chi=caso(r), phase=5)

    def anima(self, t):
        self.b.va(t)
        self.r.turn, self.r.nod, self.r.lean, self.r.brow = 22 * m.sin(t * 13), 22, 8, .9 * smooth(t - .8)


class Perso(H):
    """Tre colpi: i soldi, il cilindro, l'insegna del casino'."""
    cam_, fov = ((0, 1.62, -3.05), (0, 1.22, .5)), 54

    def prepara(self):
        self.strada(TRAMONTO, 12)
        lamp(-1.2, 2.5, -2.0, 210, 'FFE0B8', .5)
        b = Mesh('Mazzetta')
        b.box((0, .03, 0), (.15, .06, .3), 'Green', .006), b.box((0, .03, 0), (.152, .062, .06), 'Cream', .002)
        base_ = Oggetto(b)
        self.m = [base_]
        for _ in range(23):
            q = base_.o.copy()
            bpy.context.scene.collection.objects.link(q)
            o = Oggetto.__new__(Oggetto)
            o.o, o.b = q, base_.b.copy()
            self.m.append(o)
        g = Mesh('Asse')
        g.box((0, .72, 0), (1.9, .07, .62), 'WoodDark', .02)
        for s in (-1, 1):
            g.box((s * .8, .35, 0), (.08, .7, .5), 'WoodDark')
        g.build(surfaces.blender)
        self.r = [self.metti(.58, 0, .78, 192, 'Stand', chi=c, phase=2) for c in (BARO, SPOGLIO)]
        self.k = [self.metti(-.58, 0, .78, 168, 'Stand', chi=c, phase=1) for c in (IO, RE)]
        w = [p for p in next(b for b in BATT if b['scena'] == 'perso')['parole']]
        t0 = w[0][1]
        self.c = [next(a for q, a, _ in w if q.lower().startswith(k)) - t0 for k in ('money', 'hat', 'casino')]

    def anima(self, t):
        a, b, c = self.c
        for i, q in enumerate(self.m):
            u = smooth((t - a + .12 - i * .012) / .3)
            col, piano = i % 6, i // 6
            q.set(T(lerp(.12 + .165 * col, -.94 + .165 * col, u), .755 + .062 * piano + .5 * m.sin(u * m.pi), 0) @ E(0, 180 * u))
        for i, q in enumerate(self.r):
            q.brow = 1.3
            q.pose = 'Shock' if t > a else 'Stand'
            q.turn = 6 * m.sin(t * 22) if t > a else 0
        for q in self.k:
            q.nod, q.brow = -4, -.4
            q.hop = .08 * m.sin(m.pi * min(1, max(0, (t - b) / .25)))
            q.over = {0: (-150, -20, 0, -8), 1: (-150, -20, 0, 8)} if t > c else {}
        self.v = t > b

    def frame(self, f):
        H.frame(self, f)
        for via, a in ((self.v, self.r[0]), (not self.v, self.r[1]), (self.v, self.k[0]), (not self.v, self.k[1])):
            if via:
                for o, *_ in a.pieces:
                    o.hide_render = True


class Zitti(H):
    """Tutti immobili, occhi spalancati."""
    cam_, fov = ((0, 1.75, -4.3), (0, 1.2, .6)), 52

    def prepara(self):
        self.strada(TRAMONTO, 12)
        lamp(-1.6, 2.7, -2.6, 260, 'FFE0B8', .5)
        r = random.Random(23)
        for x, z, c in ((-.85, .1, 'rosa'), (-.3, .4, 'gino'), (.3, .1, 'bruni'), (.86, .35, 'nives'), (-1.25, 1.2, caso(r)), (-.6, 1.4, BUTTAFUORI), (.02, 1.3, 'poliziotto'), (.62, 1.45, BUTTAFUORI), (1.25, 1.25, caso(r))):
            self.metti(x, 0, z, 180, 'Shock' if x in (-.3, .86, -1.25) else 'Stand', chi=c, phase=x * 3)

    def anima(self, t):
        for a in self.gente:
            a.brow, a.speed = 1.4, 0


class Come(H):
    """Il Barone senza cappello, da vicino."""
    cam_, fov = ((-.25, 1.42, -1.35), (.0, 1.42, .7)), 44

    def prepara(self):
        self.strada(TRAMONTO, 12)
        lamp(-.9, 2.3, -1.0, 85, 'FFE0B8', .4)
        self.r = self.metti(0, 0, .75, 186, 'Stand', chi=SPOGLIO, phase=2)
        r = random.Random(23)
        self.metti(-.95, 0, 2.2, 172, 'Stand', chi=BUTTAFUORI, phase=1), self.metti(.95, 0, 2.3, 188, 'Stand', chi='gino', phase=3)

    def anima(self, t):
        self.r.nod, self.r.brow = 7 * m.sin(t * 9), 1.2
        self.r.over = {0: (-30, -66, -30, -22), 1: (-30, -66, 30, 22)}


class Segreto(H):
    """Il ragazzino col cilindro."""
    cam_, fov = ((.15, 1.28, -1.45), (0, 1.40, .55)), 46

    def prepara(self):
        self.strada(TRAMONTO, 12)
        lamp(-.8, 2.2, -1.0, 90, 'FFE0B8', .4)
        self.k = self.metti(0, 0, .55, 180, 'Stand', chi=RE, phase=1.1)
        b = Prop('Cup')
        self.c = b

    def anima(self, t):
        u = smooth((t - .95) / .2)
        self.k.brow, self.k.turn, self.k.nod = -.8, 10 - 10 * u, 4 * u
        self.k.over = {1: (-14 - 34 * u, -20 - 78 * u, -14 * u, 6)}
        self.k.update(t)
        p = self.k.bones['elbow1'] @ Vector((0, -.30, .05))
        self.c.set(T(p.x, p.y, p.z) @ E(0, t * 500, 8) @ S(1.25))
        self.c.show(u > .3)


class Vuoto(H):
    """La sala della prima scena, senza nessuno. Solo una ragnatela di silenzio."""
    citta = False
    cam_, fov = ((0, 1.95, -3.3), (0, 1.15, 1.2)), 62

    def prepara(self):
        Q.Retro.prepara(self)
        for a in self.gente:
            for o, *_ in a.pieces:
                bpy.data.objects.remove(o)
        self.gente = []
        for c, *_ in self.m[1:]:
            c.show(False)
        for i, l in enumerate(self.l):
            l.data.energy = (70, 90, 60)[i]

    def anima(self, t):
        x = 1.2 - 1.5 * t                              # una moneta sola rotola via
        self.m[0][0].set(T(x, .11, -.9) @ E(0, 0, 90 * 0) @ E(0, 0, t * 700) @ S(1.6))
        self.l[2].data.energy = 60 if (t * 5) % 1 > .25 else 25


class StradaH(H):
    """Una fila di scatoloni fino in fondo alla via."""
    cam_, fov = ((0, 2.5, -4.6), (0, .95, 3.0)), 56

    def prepara(self):
        self.strada(dict(GIORNO, sun=(40, 6), power=3.8), 24)
        lamp(-1.5, 3, -3.4, 200, 'FFF0D8', .6)
        r = random.Random(77)
        chi = ['rosa', 'bruni', 'gino', 'tano', 'nives', 'poliziotto', 'socio_verde', 'socia_blu', 'capo', SPOGLIO, 'croupier', 'palo', 'ottavio']
        self.b, i = [], 0
        for z in (-1.1, .9, 3.0, 5.2, 7.6, 10.2):
            for x in (-1.45, 0, 1.45) if z > 0 else (-.82, .82):
                self.b.append(self.banco(x, suolo(x, z, 1.5) * 0 + z, 180, chi[i] if i < len(chi) else caso(r), k=i))
                i += 1

    def anima(self, t):
        for b in self.b:
            b.va(t)


class Huss4(StradaH):
    """Un volto a ogni battito: la camera salta da un banco all'altro."""
    fov = 46

    def frame(self, f):
        t = f / FPS
        i = min(5, int(t / .48 + 1e-6))
        b = self.b[(0, 1, 3, 4, 2, 9 if len(self.b) > 9 else 5)[i]]
        x, z = b.a.x, b.a.z
        s = (-1) ** i
        self.cam.look((x + .28 * s, 1.60 * max(.9, b.a.alto), z - 2.15), (x, 1.14 * max(.92, b.a.alto), z), self.fov)
        H.frame(self, f)


class FineH(StradaH):
    cam_, fov = ((-2.2, 3.4, -4.4), (.3, .9, 4.0)), 60


class Fine2(H):
    """Solo nel casino' vuoto: cilindro, piedi sul tavolo."""
    citta = False
    cam_, fov = ((0, 1.5, -3.0), (0, 1.35, 1.0)), 50

    def prepara(self):
        stanza('Purple', 'Black', 'Parquet', 'NeonPink')
        lamp(-.7, 3.0, -.8, 240, 'FFD8A0', .4), lamp(-.3, 1.3, -1.0, 75, 'FFE8C8', .4), lamp(2, 3.1, 1.5, 200, 'FF4AA0', .3), lamp(-2.2, 3, 1.6, 200, '6A5AFF', .3)
        for x in (-2.4, -1.45, 1.45, 2.4):
            Prop('SlotMachine', x, 0, 2.95)
        g = Mesh('Trono')
        g.box((0, .24, 1.25), (.8, .48, .7), 'FeltRed', .08), g.box((0, .85, 1.62), (.86, 1.3, .16), 'FeltRed', .07)
        for s in (-1, 1):
            g.box((s * .44, .42, 1.25), (.14, .5, .72), 'FeltRed', .05), g.ball((s * .40, 1.55, 1.62), (.08, .08, .08), 'NeonGold', 16, 10)
        g.build(surfaces.blender)
        self.k = self.metti(0, .02, 1.12, 180, 'Sit', chi=RE, phase=1.1)
        r = random.Random(9)
        b = Mesh('M')
        b.box((0, .03, 0), (.2, .06, .3), 'Green', .006), b.box((0, .03, 0), (.202, .062, .06), 'Cream', .002)
        o = Oggetto(b)
        o.show(False)
        for i in range(70):
            q = o.o.copy()
            q.hide_render = False
            bpy.context.scene.collection.objects.link(q)
            s = (-1) ** i
            j = i // 2
            q.matrix_world = C @ T(s * (.78 + .23 * (j % 4)), .062 * (j // 4 % 9), .75 + .02 * (j % 3) + (j // 20) * .34) @ E(0, r.uniform(-12, 12)) @ CI @ o.b

    def anima(self, t):
        self.k.brow, self.k.nod = -.7, 2
        self.k.turn = 22 * m.sin(t * 2.4) if t < 1.0 else 0
        self.k.over = {0: (-30, -46, 0, -10), 1: (-30, -46, 0, 10)}


SCENE = dict(tutti=Tutti, io=Io, huss1=Huss1, roul=Roul, dadi=Dadi, bruni=BruniH, zia=Zia, nome=Nome, huss2=Huss2, barone=BaroneH, box=BoxH, risate=Risate, huss3=Sfida, perso=Perso, zitti=Zitti, come=Come, segreto=Segreto, vuoto=Vuoto, strada=StradaH, huss4=Huss4, fine=FineH, fine2=Fine2)

if __name__ == '__main__':
    blend, out, nome = sys.argv[1:4]
    wide = int(sys.argv[4]) if len(sys.argv) > 4 else 720
    samples = int(sys.argv[5]) if len(sys.argv) > 5 else 5
    i = next(k for k, b in enumerate(BATT) if b['scena'] == nome)
    d = INIZI[i + 1] - INIZI[i]
    only = [float(q) for q in sys.argv[6].split(',')] if len(sys.argv) > 6 else None
    out = pathlib.Path(out) / nome
    out.mkdir(parents=True, exist_ok=True)
    random.seed(1)
    c = SCENE[nome]
    if c.citta:
        bpy.ops.wm.open_mainfile(filepath=blend)
    s = c(d)
    engine((wide, wide * 16 // 9), samples, threads=2, exposure=.55)
    tot = int(d * FPS) + 2
    for f in [int(q * (tot - 1)) for q in only] if only else range(tot):
        path = out / f'{f:04d}.jpg'
        if not path.exists():
            s.frame(f)
            bpy.context.scene.render.filepath = str(path)
            bpy.ops.render.render(write_still=True)
