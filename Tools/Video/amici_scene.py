"""Le inquadrature di "One job" (0.37).  python amici_scene.py citta.blend cartella scena [larghezza] [campioni] [frazioni]"""
from huss_scene import *
from corto import cesta, panni

TA = json.loads((pathlib.Path(__file__).parent / 'Voce/amici/tempi.json').read_text())
BATT = TA['battute']
INIZI = [0] + [b['t'] - .04 for b in BATT[1:]] + [TA['fine']]
LEO = 'socio_lungo'
MAX, ZOE = 'socio_verde', 'socia_blu'


def torta_in(R, sc=.16):
    p = Prop('Food_torta')
    p.set(R @ S(sc))
    return p


class Covo(H):
    """La lavanderia col tavolo da gioco davanti alle lavatrici."""
    citta = False
    cam_, fov = ((0, 1.6, -3.2), (0, 1.2, .6)), 54
    tavolo, clienti = True, 0

    def prepara(self):
        stanza('Cream', 'Teal', 'Tiles', None, w=6.6, d=7)
        lamp(0, 3.2, -.6, 330, 'FFF0D8', .7), lamp(-2.2, 2.0, -2.0, 120, 'FFC890', .5), lamp(2.3, 2.2, .2, 90, '9FD8FF', .5)
        for x in (-2.55, -1.6, -.65, .3, 1.25, 2.2):
            Prop('Washer', x, 0, 2.95, 0, 1.05)
        g = Mesh('Porta')
        g.box((-3.16, 1.1, 0), (.06, 2.2, 1.1), 'WoodDark', .02), g.box((-3.11, 1.1, 0), (.04, 2.0, .9), 'Teal', .02), g.ball((-3.06, 1.05, .34), (.045, .045, .045), 'NeonGold', 14, 10)
        g.build(surfaces.blender)
        self.monta()

    def parla(self, a, t, dal=0):
        """Chi parla muove testa e mani."""
        a.nod, a.turn = 5 * m.sin((t - dal) * 15), 6 * m.sin((t - dal) * 7)


class Piano(Covo):
    """In cerchio, teste vicine, da sotto."""
    cam_, fov = ((0, .75, -1.75), (0, 1.45, .35)), 62

    def monta(self):
        self.k = self.metti(0, 0, .85, 180, 'Stand', chi=IO, phase=1)
        self.m = self.metti(-.66, 0, .42, 128, 'Stand', chi=MAX, phase=2)
        self.z = self.metti(.66, 0, .42, 232, 'Stand', chi=ZOE, phase=3)
        self.l = self.metti(.34, 0, 1.45, 190, 'Stand', chi=LEO, phase=4)

    def anima(self, t):
        self.parla(self.k, t)
        u = smooth((t - .9) / .2)
        self.k.lean, self.m.lean, self.z.lean = 12, 10, 10
        self.k.over = {1: (-30 - 60 * u, -96 + 50 * u, -18, 6)}
        self.m.nod = self.z.nod = 6
        self.l.turn, self.l.nod = 40 * m.sin(t * 2.2), -12          # Leo guarda per aria


class MaxS(Covo):
    cam_, fov = ((-.35, 1.5, -1.9), (0, 1.15, .9)), 50

    def monta(self):
        Prop('RouletteTable', 0, 0, .3, 0, .8)
        self.a = self.metti(0, 0, 1.3, 182, 'Deal', chi=MAX, phase=2)

    def anima(self, t):
        u = smooth((t - .55) / .2)
        self.a.over = {1: (-150 * u - 20, -24, 0, 6), 0: (-20, -40, 14, 0)}
        self.a.brow, self.a.nod = .8 * u, -6 * u


class ZoeS(Covo):
    """Alla porta, occhi ovunque."""
    cam_, fov = ((-1.15, 1.35, -1.25), (-2.45, 1.22, .05)), 50

    def monta(self):
        self.a = self.metti(-2.5, 0, .0, 128, 'Cross', chi=ZOE, phase=3)

    def anima(self, t):
        self.a.turn = 52 * m.sin(t * 9)
        self.a.brow = -.6


class LeoS(Covo):
    """Leo, immobile. Dietro, lo scaffale che ha gia' rovesciato."""
    cam_, fov = ((.1, 1.45, -1.25), (0, 1.5, .8)), 46

    def monta(self):
        self.a = self.metti(0, 0, .85, 180, 'Stand', chi=LEO, phase=4)
        self.c = [Oggetto(cesta()), Oggetto(panni())]
        for o in self.c:
            o.set(T(.85, .28, 1.7) @ E(0, 0, 80))
        self.b = Prop('Food_banana')

    def anima(self, t):
        self.b.show(False)
        u = smooth((t - .45) / .15)
        self.a.turn, self.a.brow, self.a.nod = 24 - 24 * u, 1.1 * u, 2
        self.a.over = {0: (-14 - 24 * (1 - u), -14 - 60 * (1 - u), 0, -6)}


class Perche(LeoS):
    """Mentre lo dice si appoggia e fa cadere tutto."""
    cam_, fov = ((.1, 1.45, -1.5), (.1, 1.42, .8)), 50

    def anima(self, t):
        self.b.show(False)
        self.parla(self.a, t)
        self.a.over = {0: (-38, -70, 34, -20), 1: (-38, -70, -34, 20)}
        self.a.brow = 1.2
        k = min(1, max(0, t - .8) / .35)
        for o in self.c:
            o.set(T(.85, .28 + .9 * (1 - k * k), 1.7) @ E(0, 0, 80 * k))


class Soldi(Covo):
    """La sala va: clienti, monete, Max a braccia alzate."""
    cam_, fov = ((.2, 1.95, -2.9), (0, 1.1, .9)), 60

    def monta(self):
        Prop('RouletteTable', 0, 0, .35, 0, .8)
        self.a = self.metti(0, 0, 1.35, 180, 'Cheer', chi=MAX, phase=2)
        r = random.Random(71)
        for x, z, w in ((-1.35, .7, 120), (1.4, .7, 240), (-1.0, 1.75, 155), (1.1, 1.8, 205), (-.95, -.75, 20), (1.05, -.7, 340)):
            self.metti(x, 0, z, w, 'Cheer', chi=caso(r), phase=x)
        self.c = [(Prop('Coin'), r.uniform(-1.3, 1.3), r.uniform(2.4, 4.2), r.uniform(-1, .8), r.random()) for _ in range(34)]

    def anima(self, t):
        for i, a in enumerate(self.gente):
            a.hop = .1 * abs(m.sin(m.pi * t * 2.2 + i))
        for c, x, up, z, w in self.c:
            h = (t + w) % 1.0
            c.set(T(x * (.4 + h), 1.0 + up * h - 4.9 * h * h, .5 + z * h) @ E(h * 800, x * 300) @ S(1.4))


class Banana(Covo):
    """La sbuccia, la mangia, e butta la buccia alle spalle."""
    cam_, fov = ((.25, 1.35, -1.5), (.05, 1.28, .7)), 50

    def monta(self):
        self.a = self.metti(0, 0, .8, 180, 'Stand', chi=LEO, phase=4)
        self.b, self.p = Prop('Food_banana'), Prop('Food_buccia')

    def anima(self, t):
        v = smooth((t - 1.45) / .18)
        su = smooth(t / .2)
        self.a.over = {1: (-14 - 50 * su * (1 - v) - 150 * v, -14 - 72 * su * (1 - v) - 10 * v, -12, 8)}
        self.a.brow, self.a.nod = 1.2, -3
        self.a.turn = 7 * m.sin(t * 8)
        self.a.update(t)
        p = self.a.bones['elbow1'] @ Vector((0, -.30, .05))
        self.b.show(t < 1.5)
        self.b.set(T(p.x, p.y + .02, p.z) @ E(0, 30, 20) @ S(SB))
        u = max(0, t - 1.5)
        self.p.show(t >= 1.5)
        self.p.set(T(p.x - .5 * u, max(.02, p.y + 2.6 * u - 4.9 * u * u), p.z + 1.9 * u) @ E(u * 500, u * 300) @ S(SP))


class Polizia(Covo):
    """Zoe irrompe, poi tutti corrono a caso con i panni in mano."""
    cam_, fov = ((.2, 1.55, -3.0), (-.1, 1.15, .6)), 58

    def monta(self):
        self.luci_ = [lamp(-2.2, 2.4, -2.4, 0, 'FF1818', .3), lamp(2.2, 2.4, -2.4, 0, '2040FF', .3)]
        self.z = self.metti(-.3, 0, .1, 180, 'Shock', chi=ZOE, phase=3)
        self.q = [self.metti(1.6, 0, 1.5, 180, 'Stand', speed=2.4, chi=c, phase=i * 1.3) for i, c in enumerate((IO, MAX, LEO))]
        self.c = [(Oggetto(cesta()), Oggetto(panni())) for _ in range(3)]

    def anima(self, t):
        for i, l in enumerate(self.luci_):
            l.data.energy = 330 if (t * 2.6 % 1 < .5) == (i == 0) else 0       # lampeggia piano
        self.z.brow, self.z.turn, self.z.hop = 1.5, 14 * m.sin(t * 17), .07 * abs(m.sin(t * 11))
        for i, a in enumerate(self.q):
            v, z = (1.9, 2.4, 2.1)[i], (.95, 1.55, 2.1)[i]
            s = (t * v + i * 1.7) % 7.2
            avanti = s < 3.6
            a.x, a.z, a.yaw = (-1.8 + s if avanti else 1.8 - (s - 3.6)), z, 90 if avanti else 270
            a.over = {0: (-52, -58, 14, -4), 1: (-52, -58, -14, 4)}
            a.brow = 1.3
            R = T(a.x, .80 * a.alto, a.z) @ E(0, a.yaw) @ T(0, 0, .42)
            for o in self.c[i]:
                o.set(R)


class Fila(Covo):
    """Tutti e quattro in fila, panni in mano, innocenti."""
    def fila(self, z=1.5):
        self.q = [self.metti(x, 0, z, 180, 'Stand', chi=c, phase=i * 1.9) for i, (x, c) in enumerate(((-1.05, MAX), (-.36, IO), (.36, ZOE), (1.05, LEO)))]
        self.c = [(Oggetto(cesta()), Oggetto(panni())) for _ in self.q]

    def tieni(self):
        for a, (c, w) in zip(self.q, self.c):
            a.over = {0: (-42, -62, 14, -4), 1: (-42, -62, -14, 4)}
            R = T(a.x, .74 * a.alto, a.z) @ E(0, a.yaw) @ T(0, 0, .40)
            c.set(R), w.set(R)


class Entra(Fila):
    """Bruni sulla porta; davanti a lei, la buccia."""
    cam_, fov = ((-.75, .55, -2.0), (-.35, .92, .8)), 62

    def monta(self):
        self.fila(2.0)
        self.b = self.metti(-.35, 0, .35, 184, 'Cross', chi='bruni', phase=.4)
        r = Prop('Food_buccia')
        r.set(T(-.42, .0, -.72) @ E(0, 30) @ S(SP * 1.25))
        self.p = self.metti(.75, 0, .75, 190, 'Stand', chi='poliziotto', phase=2)

    def anima(self, t):
        self.tieni()
        self.b.nod, self.b.brow = 5 * m.sin(t * 13), -.6
        for i, a in enumerate(self.q):
            a.brow, a.turn = 1.0, 9 * m.sin(t * 4 + i)


class Scivola(Fila):
    """Un passo, la buccia, le gambe per aria."""
    cam_, fov = ((1.6, 1.0, -2.3), (-.15, .95, .3)), 58

    def monta(self):
        self.fila(2.0)
        self.b = self.metti(0, 0, .6, 200, 'Stand', speed=1.2, chi='bruni', phase=0)
        self.p = Prop('Food_buccia')
        self.g = self.metti(-1.25, 0, 1.15, 150, 'Shock', chi='poliziotto', phase=2)

    def anima(self, t):
        self.tieni()
        t0 = .28
        u = min(1, max(0, t - t0) / .48)
        k = m.radians(200)
        passo = .9 * min(t, t0) + .35 * u
        b = self.b
        b.x, b.z = passo * m.sin(k), .6 + passo * m.cos(k)
        b.speed = 1.2 if t < t0 else 0
        b.cade = 92 * smooth(u * 1.15)
        b.y = .55 * m.sin(u * m.pi) - .44 * smooth(u) + .05 * m.exp(-max(0, t - t0 - .48) * 8) * abs(m.sin((t - t0) * 24)) * (u >= 1)
        b.brow = 1.5
        b.over = {0: (-150, -20, 0, -40), 1: (-150, -20, 0, 40)} if u > 0 else {}
        b.hop = 0
        q = max(0, t - t0)
        self.p.set(T(.9 * t0 * m.sin(k) - 1.6 * q, .02 + max(0, 3.0 * q - 4.9 * q * q), .6 + .9 * t0 * m.cos(k) - .9 * q) @ E(q * 900, 30, q * 500) @ S(SP * 1.15))
        for i, a in enumerate(self.q):
            a.brow = 1.5 * smooth((t - t0 - .3) / .1)
            a.nod = 14 * smooth((t - t0 - .3) / .2)


class Silenzio(Fila):
    """Tre teste si voltano verso Leo."""
    cam_, fov = ((.0, 1.5, -2.2), (.06, 1.24, 1.2)), 54

    def monta(self):
        self.q = [self.metti(x, 0, 1.0, 180, 'Stand', chi=c, phase=i * 1.9) for i, (x, c) in enumerate(((-.72, MAX), (-.24, IO), (.24, ZOE), (.74, LEO)))]
        self.c = [(Oggetto(cesta()), Oggetto(panni())) for _ in self.q]

    def anima(self, t):
        self.tieni()
        u = smooth((t - .05) / .22)
        for i, a in enumerate(self.q[:3]):
            a.turn, a.brow, a.nod = -54 * u, -.8, 0
        self.q[3].turn, self.q[3].brow = 10, .8
        self.q[0].nod = 5 * m.sin(t * 14)


class Prego(Silenzio):
    cam_, fov = ((.66, 1.45, -.75), (.72, 1.40, 1.0)), 44

    def anima(self, t):
        Silenzio.anima(self, 9)
        self.parla(self.q[3], t)
        self.q[3].brow, self.q[3].turn = 1.1, 4


class Corri(H):
    """Giu' per il corso, la polizia dietro."""
    fov = 66
    cam_ = ((0, 1, 0), (0, 1, 1))

    def prepara(self):
        self.strada(NOTTE2, 26)
        self.q = [self.metti(x, 0, z, 180, 'Stand', speed=3.4, chi=c, phase=i * 1.37) for i, (x, z, c) in enumerate(((-.08, 0, IO), (-.72, .6, MAX), (.66, .5, ZOE), (.12, 1.3, LEO)))]
        self.p = [self.metti(x, 0, z, 180, 'Stand', speed=3.3, chi=c, phase=i * 2.1) for i, (x, z, c) in enumerate(((-1.35, 1.5, 'poliziotto'), (1.25, 1.3, 'bruni'), (.42, 2.4, 'poliziotta')))]
        self.z0 = [a.z for a in self.gente]
        self.l = [lamp(0, 3, 0, 420, 'FFD8A8', .5), lamp(-1.5, 2.6, 0, 0, 'FF2020', .3), lamp(1.5, 2.6, 0, 0, '3050FF', .3)]
        self.b = Prop('Food_torta')

    def anima(self, t):
        v = 4.2 * t
        for a, z in zip(self.gente, self.z0):
            a.z = 11 + z - v
            a.brow = 1.3
        for a in self.p:
            a.over = {1: (-96, -12, 0, 6)}
            a.brow = -.8
        l = self.q[3]                                    # Leo corre con la torta in alto
        l.over = {1: (-165, -14, 0, 6)}
        l.update(t)
        p = l.bones['elbow1'] @ Vector((0, -.32, .02))
        self.b.set(T(p.x, p.y + .03, p.z) @ S(ST))
        z = 11 - v
        for i, (dx, dy, dz) in enumerate(((-.8, 3.0, -2.4), (-1.6, 2.6, 3.0), (1.6, 2.6, 3.0))):
            self.l[i].location = to_blender((dx, dy, z + dz))
        for i in (1, 2):
            self.l[i].data.energy = 330 if (t * 2.6 % 1 < .5) == (i == 1) else 0
        self.cam.look((.5, 1.75 + .05 * m.sin(t * 15), z - 3.2), (0, 1.12, z + 1.0), self.fov, roll=2 * m.sin(t * 8))


class Spider(H):
    """Quattro in una spider. Guida Leo."""
    cam_ = ((0, 1, 0), (0, 1, 1))
    fov = 54
    corsa = 0
    centro, far, luci = (0, 30), 140, 34

    def prepara(self):
        sky(**NOTTE2)
        neon()
        sgombra()
        libera(0, 30, 46, *AUTO)
        self.auto = Prop('CarSpider')
        self.w = [Prop('WheelWire') for _ in range(4)]
        self.posti = ((LEO, -.37, .16, -.26), (IO, .37, .26, -.26), (MAX, -.36, .48, -1.05), (ZOE, .36, .50, -1.05))
        self.q = [self.metti(0, 0, 0, 180, 'Sit', chi=c, phase=i * 1.9) for i, (c, *_) in enumerate(self.posti)]
        self.l = [lamp(0, 0, 0, 190, 'FFD8A8', .4), lamp(0, 0, 0, 150, '8FA8FF', .4)]
        self.g = [suolo(0, z, 30) for z in range(-6, 76)]
        self.via(0)

    def quota(self, z):
        z = min(74.9, max(-6, z)) + 6
        i = int(z)
        return lerp(self.g[i], self.g[i + 1], z - i)

    def via(self, t, z=12., rollio=0, salto=0):
        y = (self.quota(z - 1.3) + self.quota(z + 1.3)) / 2
        pend = m.degrees(m.atan2(self.quota(z + 1.3) - self.quota(z - 1.3), 2.6))
        R = T(-1.5, y + salto, z) @ E(0, 180) @ E(pend, 0, rollio)
        self.R = R
        self.auto.set(R)
        for i, (sx, zz) in enumerate(((-1, 1.24), (1, 1.24), (-1, -1.22), (1, -1.22))):
            self.w[i].set(R @ T(sx * .80, .35, zz) @ E(self.corsa * t * 2000, 0 if sx > 0 else 180) @ S(1.35, .35, .35))
        for a, (_, x, dy, zz) in zip(self.q, self.posti):
            p = R @ Vector((x, dy + SEDE, zz))
            a.x, a.y, a.z = p.x, p.y, p.z
        for l, d in zip(self.l, ((-.8, 2.0, 2.4), (1.0, 2.2, -2.6))):
            p = R @ Vector(d)
            l.location = to_blender((p.x, p.y, p.z))

    def occhio(self, e, v, roll=0):
        e, v = self.R @ Vector(e), self.R @ Vector(v)
        self.cam.look(tuple(e), tuple(v), self.fov, roll=roll)


class Guida(Spider):
    """Fermi, motore acceso. Zoe si accorge di chi ha il volante."""
    def anima(self, t):
        self.via(t, 12)
        for a in self.q:
            a.over = {0: (-40, -46, 10, -4), 1: (-40, -46, -10, 4)}
        u = smooth((t - .4) / .2)
        self.q[3].turn, self.q[3].brow, self.q[3].nod = 26 * u, 1.3 * u, 5 * m.sin(t * 13)
        self.q[0].over = {0: (-58, -26, 8, 0), 1: (-58, -26, -8, 0)}
        self.q[0].nod = -4
        self.occhio((.45, 2.0, 1.95), (.0, 1.22, -.6))


class Leo2(Spider):
    fov = 42

    def prepara(self):
        Spider.prepara(self)
        p = self.R @ Vector((-1.5, 2.1, 1.0))
        lamp(p.x, p.y, p.z, 90, 'FFE4C0', .3)

    def anima(self, t):
        self.via(t, 12)
        for a in self.q:
            a.over = {0: (-40, -46, 10, -4), 1: (-40, -46, -10, 4)}
        u = smooth(t / .15)
        self.q[0].over = {0: (-58, -26, 8, 0), 1: (-58 - 80 * u, -26, 0, 8)}
        self.q[0].brow = 1.4
        for a in self.q[1:]:
            a.brow, a.turn = 1.3, 30 if a.x > -1.5 else -10
        self.q[0].turn = -62 * u
        self.occhio((-1.75, 1.55, .55), (-.30, 1.32, -.35))


class No(Spider):
    """A rotta di collo giu' dalla discesa del Palace."""
    fov = 62
    corsa = 1

    def anima(self, t):
        z = 60 - 15 * t - 5 * t * t
        self.via(t, z, 3.5 * m.sin(t * 13), .10 * abs(m.sin(t * 9)))
        for i, a in enumerate(self.q):
            a.over = {0: (-160 - 8 * m.sin(t * 19 + i), -14, 0, -12), 1: (-160 - 8 * m.sin(t * 17 + i), -14, 0, 12)}
            a.brow, a.nod, a.turn = 1.5, -8, 8 * m.sin(t * 21 + i)
        self.q[0].over = {0: (-58, -26, 8 * m.sin(t * 15), 0), 1: (-58, -26, 8 * m.sin(t * 15), 0)}
        self.occhio((.55, 2.15, 2.35), (0, 1.2, -.6), 4 * m.sin(t * 10))


class Cella(H):
    """Dentro tutti insieme: se ne prendono uno, li prendono tutti."""
    citta = False
    cam_, fov = ((0, 1.35, -3.5), (0, 1.05, .6)), 52
    sbarre = True

    def prepara(self):
        stanza('RockDark', 'Black', 'Stone', None, w=4.6, d=4.6, h=3.0)
        lamp(-.3, 2.6, -1.0, 330, 'FFE4B8', .3), lamp(1.5, 2.2, -1.6, 110, '8FB0FF', .4)
        g = Mesh('Panca')
        g.box((0, .40, 1.15), (3.3, .09, .55), 'WoodDark', .02)
        for x in (-1.4, 1.4):
            g.box((x, .18, 1.15), (.1, .36, .45), 'Steel')
        if self.sbarre:
            for i in range(15):
                x = -1.61 + i * .23
                g.cyl((x, 0, -1.35), (x, 3.0, -1.35), .022, 'Steel', n=12)
            g.box((0, 2.35, -1.35), (4.4, .06, .06), 'Steel'), g.box((0, .25, -1.35), (4.4, .06, .06), 'Steel')
        g.build(surfaces.blender)
        self.q = [self.metti(x, -.02, .98, 180, 'Sit', chi=c, phase=i * 1.9) for i, (x, c) in enumerate(((-.96, MAX), (-.33, IO), (.33, LEO), (.96, ZOE)))]
        self.t = Prop('Food_torta')
        self.t.show(False)

    def anima(self, t):
        for a in self.q:
            a.over = {0: (-28, -34, 8, -2), 1: (-28, -34, -8, 2)}
            a.nod, a.brow = 10, -.5
        k, l = self.q[1], self.q[2]
        k.turn, k.nod = -50 * smooth(t / .2), 4 * m.sin(t * 9)
        l.turn, l.brow, l.nod = 0, .6, -4


class TortaS(Cella):
    """Leo tira fuori la torta da sotto il cappotto."""
    cam_, fov = ((.12, 1.32, -1.2), (.08, 1.14, .9)), 50
    sbarre = False

    def anima(self, t):
        Cella.anima(self, 9)
        k, l = self.q[1], self.q[2]
        u = smooth((t - .25) / .3)
        l.over = {0: (-28, -34, 8, -2), 1: (-30 - 14 * u, -50 - 26 * u, -14, 8)}
        l.brow, l.nod, l.turn = 1.2, 4 * m.sin(t * 13), 34 * u
        k.brow = 1.1 * smooth((t - .6) / .15)
        l.update(t)
        p = l.bones['elbow1'] @ Vector((0, -.32, .02))
        self.t.show(u > .2)
        self.t.set(T(p.x, p.y + .04, p.z) @ S(ST))


class Dai(TortaS):
    """Occhi negli occhi."""
    cam_, fov = ((.04, 1.30, -1.0), (.02, 1.17, .9)), 50

    def anima(self, t):
        TortaS.anima(self, 9)
        k, l = self.q[1], self.q[2]
        k.over = {1: (-64, -50, -10 * m.sin(t * 15), 6), 0: (-28, -34, 8, -2)}
        k.nod, k.turn = 4 * m.sin(t * 13), -52
        l.turn, l.nod = 46, 0


class FineA(TortaS):
    """Splat."""
    cam_, fov = ((-.15, 1.32, -1.2), (-.12, 1.17, .9)), 52

    def prepara(self):
        TortaS.prepara(self)
        g = Mesh('Panna')
        r = random.Random(4)
        c = tinta_('FFF6E4')
        for i in range(15):
            a, q = r.uniform(0, 6.28), r.uniform(0, .125)
            g.ball((q * m.cos(a), q * 1.05 * m.sin(a), r.uniform(-.012, .02)), (r.uniform(.045, .08), r.uniform(.045, .085), .035), c, 14, 10, .15, i)
        for x in (-.07, .02, .09):
            g.ball((x, -.19 - abs(x), 0), (.022, .06, .02), c, 12, 8)
        g.ball((.03, .12, .05), (.032, .032, .032), 'NeonRed' if 'NeonRed' in surfaces.MATS else tinta_('C8202C'), 14, 10)
        self.s = Oggetto(g)

    def anima(self, t):
        TortaS.anima(self, 9)
        k, l = self.q[1], self.q[2]
        u = smooth(t / .12)
        v = min(1, t / .16)
        l.over = {0: (-28, -34, 8, -2), 1: (-76 - 10 * u, -74 + 60 * u, 40 * u, 6)}
        l.turn, l.brow = 46, 1.0
        k.turn = -52 + 52 * smooth((t - .55) / .4)
        k.nod, k.brow, k.over = -9 * m.exp(-max(0, t - .14) * 5), 0, {0: (-28, -34, 8, -2), 1: (-28, -34, -8, 2)}
        for a in (self.q[0], self.q[3]):
            a.turn, a.brow, a.nod = (-40 if a is self.q[0] else 50), 1.4, 0
        k.update(t), l.update(t)
        H_ = k.bones['head']
        p = l.bones['elbow1'] @ Vector((0, -.32, .02))
        w = H_ @ Vector((0, .20, .30))
        self.t.show(v < 1)
        self.t.set(T(*[lerp(a, b, v) for a, b in zip((p.x, p.y + .04, p.z), w)]) @ E(0, 180 + k.turn) @ E(-80 * v, 0) @ S(ST))
        self.s.show(v >= 1)
        self.s.set(H_ @ T(0, .215 - .02 * smooth((t - .3) / 1.5), .185) @ S(1.15))


SB, SP, ST, SEDE = .2, .2, .2, .0          # misure, corrette sotto
for nome, quanto, var in (('Food_banana', .36, 'SB'), ('Food_buccia', .32, 'SP'), ('Food_torta', .27, 'ST')):
    v = [CI @ (o.matrix_world @ Vector(c)) for o, _ in Prop(nome).parts for c in o.bound_box]
    globals()[var] = quanto / max(max(q[i] for q in v) - min(q[i] for q in v) for i in range(3))

SCENE = dict(piano=Piano, max=MaxS, zoe=ZoeS, leo=LeoS, perche=Perche, soldi=Soldi, banana=Banana, polizia=Polizia, entra=Entra, scivola=Scivola, silenzio=Silenzio, prego=Prego, corri=Corri, guida=Guida, leo2=Leo2, no=No, cella=Cella, torta=TortaS, dai=Dai, fine=FineA)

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
