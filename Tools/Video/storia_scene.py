"""Le inquadrature di "In this game...". Personaggi a dodici pose al secondo, la camera si muove in montaggio.

python storia_scene.py citta.blend cartella scena [larghezza] [campioni] [fotogrammi]
"""
import json
from gente import *
import trailer
from trailer import cull, drop
from nuovo import suolo, neon, sgombra, GY, GZ
from finale import mazzette
from kit import Mesh

FPS = 12
TEMPI = json.loads((pathlib.Path(__file__).parent / 'Voce/storia/tempi.json').read_text())
BATT = TEMPI['battute']
NOTTE = dict(top='0C1440', low='3C3468', strength=.9)
IO = dict(hair=0, top=14, pants=1, style=0, tone=1, shoe=0, size=2)
SOCI = ['socio_verde', 'socia_blu', 'capo']
ZIO = dict(hair=7, shade=3, top=16, tone=11, style=2, face=3, extra=0, shoe=1, size=5, girth=4, skin=0)


def togli(*ann):
    for o in list(bpy.context.scene.objects):
        bpy.data.objects.remove(o)


def stanza(muro, basso, pavimento, striscia=None, w=7, d=7, h=3.5):
    togli()
    g = Mesh('Stanza')
    g.box((0, -.1, 0), (w, .2, d), pavimento)
    g.box((0, h / 2, d / 2), (w, h, .2), muro), g.box((0, .55, d / 2 - .12), (w, 1.1, .05), basso)
    for s in (-1, 1):
        g.box((s * w / 2, h / 2, 0), (.2, h, d), muro), g.box((s * (w / 2 - .12), .55, 0), (.05, 1.1, d), basso)
    g.box((0, h + .05, 0), (w, .1, d), muro)
    if striscia:
        g.box((0, h - .35, d / 2 - .14), (w - .3, .06, .05), striscia)
        for s in (-1, 1):
            g.box((s * (w / 2 - .14), h - .35, 0), (.05, .06, d - .3), striscia)
    g.build(surfaces.blender)
    sky('30304A', '30304A', .5)


class Scena:
    centro, far, luci = (0, 0), 120, 30
    fov = 50
    citta = True

    def __init__(self, dur):
        self.dur = dur
        self.gente = []
        if self.citta:
            cull(*self.centro, self.far, self.luci)
        self.prepara()
        self.cam = Camera()
        self.cam.look(*self.cam_, self.fov, roll=getattr(self, 'roll', 0))

    def anima(self, t):
        pass

    def frame(self, f):
        t = f / FPS
        self.anima(t)
        for a in self.gente:
            a.update(t)

    def io(self, *p, **k):
        a = Omino(*p, chi=IO, phase=1.1, **k)
        self.gente.append(a)
        return a

    def metti(self, *p, **k):
        a = Omino(*p, **k)
        self.gente.append(a)
        return a


class Bicchieri:
    cups = trailer.Gioco.cups

    def tavolo(self, y, x0=0, z0=0, passo=.2):
        self.top, self.x0, self.z0 = y, x0, z0
        self.SW, self.X, self.TRICK = trailer.Gioco.SW, (-passo, 0, passo), 5
        self.cup, self.die = [Prop('Cup') for _ in range(3)], Prop('Die')

    def gira(self, t, alza=None):
        p, lift, die, act, dx = self.cups(t)
        for i in range(3):
            su = alza if alza and i == 1 else 0
            self.cup[i].set(T(self.x0 + p[i][0], self.top + su * .2, self.z0 + p[i][2] * .8) @ E(-20 * su))
        d = dx or tuple(p[die])
        self.die.set(T(self.x0 + d[0], self.top + .02, self.z0 + d[2] * .8))


class Box(Scena, Bicchieri):
    cam_, fov = ((.18, 1.2, -2.45), (0, 1.02, .4)), 52

    def prepara(self):
        sky(**NOTTE)
        neon()
        sgombra()
        b = Prop('Cartone')
        self.tavolo(max((CI @ (o.matrix_world @ Vector(c))).y for o, _ in b.parts for c in o.bound_box))
        lamp(-1.4, 2.6, -1.9, 260, 'FFD8B0', .5), lamp(1.8, 2.4, 1.8, 150, '7FA8FF', .5)
        self.k = self.io(0, 0, .62, 180, 'Deal')
        r = random.Random(4)
        self.metti(1.25, 0, -.2, 295, 'Stand', chi=caso(r, size=6, girth=1, nose=4), phase=2)
        self.metti(-1.35, 0, .1, 62, 'Stand', chi=caso(r, sex=1, style=7, neck=7), phase=5)

    def anima(self, t):
        self.gira(1.05 + t * 1.2)
        self.k.over = {i: (-32 + 9 * m.sin(t * 12 + i * 2.5), -42, (1 - 2 * i) * -14, 0) for i in (0, 1)}
        self.k.lean, self.k.nod, self.k.turn = 6, 2, 8 * m.sin(t * 5)


class Debito(Scena):
    """Tano di spalle al ragazzino, dal basso."""
    cam_, fov = ((.1, 1.05, -1.9), (.1, 1.5, 1.2)), 50

    def prepara(self):
        sky(**NOTTE)
        neon()
        sgombra()
        lamp(-1.5, .5, -1.0, 90, 'FF5040', .4), lamp(1.6, 2.8, -.8, 260, 'FFD8B0', .4), lamp(-1.2, 3.0, 2.6, 420, '7FA8FF', .5)
        self.io(-.12, 0, .15, 180, 'Shock').brow = 1.2
        self.metti(.22, 0, 1.0, 184, 'Cross', chi='tano', phase=.4)

    def anima(self, t):
        self.gente[0].turn = 10 * m.sin(t * 9)


class Zio(Scena):
    centro, far, luci = (0, 66), 110, 40
    cam_, fov = ((-1.2, 4.75, 55.0), (.6, 9.6, 76)), 74

    def prepara(self):
        sky(**NOTTE)
        neon()
        via_ = ('Car', 'Bus', 'Van', 'Tree', 'Cypress', 'Pine', 'Lamp')
        for o in list(bpy.context.scene.objects):
            p = CI @ o.location
            if o.name.split('.')[0].startswith(via_) and abs(p.x) < 7 and 50 < p.z < 72:
                bpy.data.objects.remove(o)
        y = suolo(-.5, 58.4, 12)
        lamp(-2.6, y + 2.6, 56.2, 190, 'FFD8A8', .5), lamp(3, y + 3, 60.5, 160, '7FA8FF', .5)
        self.z = self.metti(-.45, y, 58.3, 190, 'Stand', chi=ZIO, phase=.6)
        r = random.Random(9)
        for x, z, w, p in ((2.4, 62.5, 215, 'Cheer'), (3.3, 63.6, 220, 'Wave'), (-3.2, 63.0, 160, 'Cheer'), (1.6, 65.2, 190, 'Cheer')):
            self.metti(x, suolo(x, z, 12), z, w, p, chi=caso(r))
        self.soldi = [(Prop('Note'), r.uniform(-4, 4), r.uniform(0, 6), r.uniform(57, 68), r.uniform(0, 9)) for _ in range(46)]
        self.y = y

    def anima(self, t):
        self.z.over = {0: (-118, -20, 0, -34), 1: (-118, -20, 0, 34)}
        self.z.nod = -8
        for n, x, h, z, p in self.soldi:
            n.set(T(x + .3 * m.sin(t * 2 + p), self.y + (h + 6 - 1.7 * t) % 6, z) @ E(t * 170 + p * 40, p * 90, 40 * m.sin(t * 3 + p)) @ S(1.7))


class RoyalF(Scena):
    centro, far, luci = (194, 74), 90, 46
    cam_, fov = ((192.7, 5.8, 59.4), (194.2, 8.9, 80)), 72

    def prepara(self):
        sky(**NOTTE)
        for o in list(bpy.context.scene.objects):
            p = CI @ o.location
            if o.name.split('.')[0].startswith(('Car', 'Bus', 'Van', 'Tree', 'Cypress', 'Lamp')) and abs(p.x - 193.5) < 6 and 56 < p.z < 77:
                bpy.data.objects.remove(o)
        lamp(191, 8.2, 60.5, 210, 'FFC890', .6), lamp(197.5, 8, 66, 240, 'FF7090', .6)
        self.z = self.metti(193.6, 5.14, 61.6, 4, 'Stand', speed=1.1, chi=ZIO, phase=0)
        r = random.Random(3)
        self.metti(191.4, 5.14, 67.5, 20, 'Stand', chi=caso(r, sex=1, style=14)), self.metti(196.2, 5.14, 68.5, 350, 'Stand', chi=caso(r))
        self.buttafuori = [self.metti(193.9 + s * 2.3, 5.2, 75.5, 180, 'Cross', chi=dict(skin=4, hair=6, top=0, style=7, neck=4, extra=2, shoe=2, nose=5, skull=2, size=7, girth=7)) for s in (-1, 1)]

    def anima(self, t):
        self.z.z = 61.6 + 1.5 * t


class Perso(Scena):
    citta = False
    cam_, fov = ((.15, 1.5, -2.15), (0, 1.42, .6)), 48

    def prepara(self):
        stanza('FeltRed', 'WoodDark', 'Carpet' if 'Carpet' in surfaces.MATS else 'WoodDark', 'NeonGold')
        lamp(0, 3.0, -.4, 210, 'FFD090', .4), lamp(.5, 1.2, -1.3, 70, 'FFE4C0', .3), lamp(-2, 1.2, -1, 60, '6A8CFF', .4), lamp(2, 2, 2.2, 160, 'FF5040', .4)
        Prop('BaccaratTable', 0, 0, -.35, 180, .8)
        self.z = self.metti(0, 0, .75, 180, 'Shock', chi=ZIO, phase=.35)
        r = random.Random(6)
        self.metti(-1.3, 0, 1.5, 160, 'Stand', chi=caso(r)), self.metti(1.35, 0, 1.6, 200, 'Stand', chi=caso(r, sex=1))
        self.fiches = [(Prop('Chip') if (surfaces.OUT / 'Models/Chip.fbx').exists() else Prop('Coin'), r.uniform(-.8, .8), r.uniform(-.4, .3)) for _ in range(26)]

    def anima(self, t):
        self.z.brow = 1.3
        self.z.turn = 5 * m.sin(t * 22)
        for i, (c, x, z) in enumerate(self.fiches):      # le fiches se ne vanno
            c.set(T(x + max(0, t - .1) * 2.4, .82 + .012 * (i % 5), z - .2) @ S(1.5))


class TanoP(Scena):
    """La grotta: Tano riempie la porta."""
    centro, far, luci = (0, -44), 50, 12
    cam_, fov = ((1.15, 1.9, -48.7), (-.35, 1.25, -42.5)), 54

    def prepara(self):
        sky(**NOTTE)
        lamp(-1.9, 2.4, -46.6, 120, 'FF9A50', .4), lamp(0, 2.8, -40.4, 420, '9FB8FF', .5), lamp(-1.4, 2.4, -45.2, 200, 'FFD0A0', .4), lamp(1.6, 1.6, -45.0, 40, 'FFC890', .4)
        self.t = self.metti(-.5, .2, -43.4, 172, 'Stand', speed=.9, chi='tano', phase=0)
        self.k = self.io(.62, .21, -46.6, 340, 'Stand')

    def anima(self, t):
        self.t.z = -43.2 - .8 * t
        self.k.over = {0: (-20, -90, 40, -14), 1: (-20, -90, -40, 14)} if t > 1 else {}
        self.k.hop = .05 * abs(m.sin(t * 16)) if t > 1.2 else 0


class Rata(Scena):
    centro, far, luci = (0, -44), 50, 12
    cam_, fov = ((.0, 1.32, -44.75), (0, 1.36, -46.4)), 46

    def prepara(self):
        sky(**NOTTE)
        lamp(-1.0, 2.2, -44.8, 95, 'FFC890', .4), lamp(1.5, 1.2, -45.6, 40, '6FA8FF', .4), lamp(0, 2.4, -47.6, 90, 'FF8A3C', .4)
        self.k = self.io(0, .21, -46.4, 0, 'Stand')

    def anima(self, t):
        self.k.brow, self.k.nod = -.3, 3 + 3 * m.sin(t * 6)
        self.k.over = {0: (-14, -14, 0, -6), 1: (-30, -118 + 6 * m.sin(t * 9), -8, 22)}


class Rata2(Rata):
    def anima(self, t):
        self.k.pose, self.k.brow, self.k.over = 'Shock', 1.5, {}
        self.k.turn, self.k.hop = 7 * m.sin(t * 26), .04 * abs(m.sin(t * 20))


class Trucco(Box):
    cam_, fov = ((-.75, 1.6, -1.2), (.0, 1.02, .45)), 50

    def anima(self, t):
        Box.anima(self, t)
        self.k.brow, self.k.nod, self.k.turn = -.8, 6, 26 * smooth(t * 2)


class Coppe(Scena, Bicchieri):
    """Bicchieri in primo piano, tre curiosi che seguono con gli occhi."""
    cam_, fov = ((0, 1.5, -2.0), (0, 1.05, .7)), 54

    def prepara(self):
        Box.prepara(self)
        for a in self.gente:
            for o, *_ in a.pieces:
                bpy.data.objects.remove(o)
        self.gente = []
        r = random.Random(15)
        for x, z, k in ((0, .85, dict(size=1, girth=5, nose=1, lid=1, extra=1)), (-.6, 1.0, dict(size=6, girth=1, nose=4, lid=0, style=7, neck=6)), (.62, .98, dict(size=2, girth=6, nose=6, lid=1, sex=1))):
            self.metti(x, 0, z, 180, 'Stand', chi=caso(r, **k), phase=x)

    def anima(self, t):
        su = smooth((t - 1.0) / .15)
        self.gira(1.05 + min(t, .95) * 3.1, su)
        px = self.cups(1.05 + min(t, .95) * 3.1)[0][1][0]
        for i, a in enumerate(self.gente):
            a.turn, a.nod = -(px - a.x * .6) * 60, 20
            if t > 1.02:
                a.pose, a.brow, a.nod, a.turn = 'Shock', 1.3, 2, 0


class Bucato(Scena):
    centro, far, luci = (-30, 26), 90, 34
    cam_, fov = ((-29.4, 1.0, 21.6), (-29.7, 2.55, 30)), 66

    def prepara(self):
        sky(**NOTTE)
        lamp(-31.4, 2.7, 24.2, 150, 'FFD0A0', .5), lamp(-30, 2.8, 33, 130, 'BFF0FF', .5), lamp(-26.8, 2.4, 27.6, 90, '60E0FF', .5)
        self.k = self.io(-29.6, .14, 26.4, 176, 'Cheer')
        self.metti(-31.1, .14, 27.3, 165, 'Wave', chi='socia_blu', phase=2), self.metti(-28.2, .14, 27.4, 195, 'Cheer', chi='socio_verde', phase=3)

    def anima(self, t):
        for i, a in enumerate(self.gente):
            a.hop = .14 * abs(m.sin(m.pi * t * 2.4 + i))


class Retro(Scena):
    citta = False
    cam_, fov = ((0, 1.75, -3.3), (0, 1.25, 1.2)), 60

    def prepara(self):
        stanza('Purple', 'Black', 'Parquet', 'NeonPink')
        self.l = [lamp(-2, 3.1, -.6, 0, 'FF4AA0', .3), lamp(2, 3.1, -.6, 0, '6A5AFF', .3), lamp(0, 3.1, -2.4, 170, 'FFD8A0', .5)]
        for x in (-2.4, -1.45, 1.45, 2.4):
            Prop('SlotMachine', x, 0, 2.95)
        Prop('RouletteTable', 0, 0, .55, 0, .82)
        r = random.Random(27)
        self.metti(.1, 0, 1.55, 180, 'Deal', chi='croupiera')
        for x, z, w, p in ((-1.75, .3, 60, 'Cheer'), (1.8, .4, 300, 'Cheer'), (-1.3, 1.9, 140, 'Cheer'), (1.35, 1.9, 220, 'Wave'), (-2.4, 2.0, 0, 'Use'), (2.4, 2.0, 0, 'Use'), (-2.35, -.9, 40, 'Stand'), (2.3, -.9, 320, 'Cheer')):
            self.metti(x, 0, z, w, p, chi=caso(r))
        self.m = [(Prop('Coin'), r.uniform(-1.4, 1.4), r.uniform(2.4, 4.4), r.uniform(-1, 1), r.random()) for _ in range(30)]

    def anima(self, t):
        for i, l in enumerate(self.l[:2]):
            l.data.energy = 330 * (.4 + .9 * m.exp(-((t * 2.1 + i * .5) % 1) * 3))
        for i, a in enumerate(self.gente):
            a.hop = .1 * abs(m.sin(m.pi * t * 2.1 + i)) if a.pose in ('Cheer', 'Wave') else 0
        for c, x, up, z, w in self.m:
            h = (t + w) % 1.05
            c.set(T(x * (.4 + h), 1.0 + up * h - 4.9 * h * h, .5 + z * h) @ E(h * 800, x * 300) @ S(1.4))


class Amici(Scena):
    citta = False
    cam_, fov = ((-1.5, 1.75, -2.5), (.25, 1.2, .8)), 54

    def prepara(self):
        stanza('Teal', 'WoodDark', 'Parquet', 'NeonGold')
        lamp(0, 3.1, -.4, 280, 'FFD8A0', .4), lamp(-2.4, 2, 1.8, 90, 'FF6040', .4), lamp(2.6, 2.4, 0, 110, '60B0FF', .4)
        Prop('BlackjackTable', .2, 0, .4, 0, .9)
        self.metti(-.35, 0, 1.15, 172, 'Deal', chi='socio_verde', phase=1), self.metti(.75, 0, 1.15, 190, 'Deal', chi='socia_blu', phase=3)
        r = random.Random(31)
        self.metti(2.0, 0, .1, 285, 'Shock', chi=caso(r)), self.metti(1.7, 0, 1.9, 220, 'Cheer', chi=caso(r))


class Palo(Scena):
    centro, far, luci = (-30, 26), 90, 30
    cam_, fov = ((-31.0, 1.15, 26.7), (-29.6, 1.28, 29.2)), 46

    def prepara(self):
        sky(**NOTTE)
        lamp(-31.6, 2.4, 27.2, 60, 'FFC080', .4), lamp(-28.4, 2.3, 28.0, 60, '60E0FF', .4)
        self.p = self.metti(-29.7, .14, 29.2, 205, 'Cross', chi=dict(RUOLI['palo'], top=0, size=3), phase=.8)

    def anima(self, t):
        self.p.turn = 38 * m.sin(t * 5.2)


class Sbirri(Scena):
    citta = False
    cam_, fov = ((0, 1.65, -4.1), (0, 1.3, 1.5)), 58

    def prepara(self):
        stanza('Cream', 'Teal', 'Tiles', None)
        self.sir = [lamp(-1.8, 2.6, -2.4, 0, 'FF1818', .3), lamp(1.8, 2.6, -2.4, 0, '2040FF', .3)]
        lamp(0, 3.2, -.5, 200, 'E8F4FF', .7)
        for x in (-2.7, -1.75, 1.75, 2.7):
            Prop('Washer', x, 0, 2.95, 0, 1.1)
        self.metti(-.42, 0, 1.2, 180, 'Cross', chi='poliziotto', phase=.2), self.metti(.42, 0, 1.5, 184, 'Cross', chi='poliziotta', phase=1.6)
        self.io(-.78, 0, -.9, 172, 'Stand'), self.metti(.8, 0, -.85, 190, 'Stand', chi='socio_verde', phase=3)
        self.metti(1.35, 0, .6, 205, 'Stand', chi='socia_blu', phase=5)
        from corto import Oggetto, cesta, panni
        self.ceste = [(Oggetto(cesta()), Oggetto(panni())) for _ in range(3)]

    def anima(self, t):
        for i, l in enumerate(self.sir):
            l.data.energy = 420 if (t * 4 % 1 < .5) == (i == 0) else 0
        for (c, w), a in zip(self.ceste, self.gente[2:]):
            a.over = {0: (-42, -62, 14, -4), 1: (-42, -62, -14, 4)}
            a.brow, a.turn = 1.2, 12 * m.sin(t * 14 + a.x)
            r = T(a.x, .74 * a.alto, a.z) @ E(0, a.yaw) @ T(0, 0, .42)
            c.set(r), w.set(r)
        self.gente[0].turn, self.gente[1].turn = 24 * m.sin(t * 2.2), -24 * m.sin(t * 2.2)


class Colpo(Scena):
    centro, far, luci = (32, 34), 40, 0
    cam_, fov = ((30.4, 1.5, 31.6), (32.2, 1.1, 36.4)), 62

    def prepara(self):
        sky('182250', '2A3878', .9)
        for o in list(bpy.context.scene.objects):
            if o.type == 'LIGHT':
                bpy.data.objects.remove(o)
        lamp(32, 3.0, 34.5, 190, '6080FF', .6), lamp(30.6, 1.6, 32.4, 80, 'FFC890', .3)
        self.torcia = lamp(31.95, 1.25, 34.6, 1100, 'FFF0C0', .05, 'SPOT', (33, .9, 37), 30)
        self.k = self.io(31.5, .14, 34.0, 30, 'Use')
        self.s = self.metti(33.4, .14, 34.8, 330, 'Use', chi=dict(RUOLI['palo'], size=4), phase=2)
        r = random.Random(2)
        self.g = [(Prop('Coin'), r.uniform(-.7, .7), r.uniform(1.6, 3), r.random()) for _ in range(14)]

    def anima(self, t):
        self.k.turn = 22 * m.sin(t * 4)
        self.torcia.rotation_euler = (Vector(to_blender((32.4 + 1.4 * m.sin(t * 2.3), 1.0 + .3 * m.sin(t * 3.1), 37))) - self.torcia.location).to_track_quat('-Z', 'Y').to_euler()
        for c, x, up, w in self.g:
            h = (t * 1.1 + w) % .9
            c.set(T(32.6 + x * h, 1.0 + up * h - 4.9 * h * h, 35.2) @ E(h * 800, x * 300))


class Giudizio(Scena):
    centro, far, luci = (32, 34), 40, 0
    cam_, fov = ((31.6, 1.28, 32.9), (31.7, 1.32, 34.4)), 44

    def prepara(self):
        Colpo.prepara(self)
        for a in self.gente:
            for o, *_ in a.pieces:
                bpy.data.objects.remove(o)
        self.gente = []
        lamp(31.0, 1.6, 33.0, 60, 'FFF0C8', .2)
        self.k = self.io(31.7, .14, 34.4, 180, 'Stand')
        import icons
        from corto import Oggetto
        self.sacco = Oggetto(icons.loot())
        for c, *_ in self.g:
            c.show(False)

    def anima(self, t):
        self.k.over = {0: (-26, -66, 22, -6), 1: (-26, -66, -22, 6)}
        self.k.brow, self.k.turn, self.k.nod = -.9, 8 * smooth((t - .5) * 4), 4
        self.sacco.set(T(31.7, .72, 34.0) @ S(.25))
        self.torcia.data.energy = 0


class Undici(Scena):
    """Undici mazzette in fila, manca l'ultima."""
    citta = False
    cam_, fov = ((-.1, 1.75, -1.55), (0, .86, .35)), 52

    def prepara(self):
        stanza('CaveRock', 'RockDark', 'Wood', None)
        lamp(-.8, 2.4, -.9, 95, 'FFC080', .3), lamp(1.4, 1.8, 1.6, 60, '6FA8FF', .4), lamp(0, 2.6, 2.4, 120, 'FF8A3C', .4)
        g = Mesh('Asse')
        g.box((0, .72, .3), (2.2, .08, 1.0), 'WoodDark', .02)
        for s in (-1, 1):
            g.box((s * .95, .35, .3), (.08, .7, .8), 'WoodDark')
        g.build(surfaces.blender)
        from corto import Oggetto
        self.b = []
        for i in range(11):
            b = Mesh('M')
            h = .045 + .018 * i
            b.box((0, h / 2, 0), (.145, h, .3), 'Green', .006), b.box((0, h / 2, 0), (.147, h + .002, .06), 'Cream', .002)
            self.b.append(Oggetto(b))
        self.k = self.io(0, 0, 1.15, 180, 'Stand')

    def anima(self, t):
        for i, b in enumerate(self.b):
            u = min(1, max(0, (t - i * .09) / .12))
            b.show(u > 0)
            b.set(T(-.44 + (i % 6) * .176, .76 + (1 - u) * .8, .12 + (i // 6) * .38))
        self.k.nod, self.k.brow = 14, .8 if t > 1.2 else -.2


class Sorriso(Scena):
    centro, far, luci = (0, -44), 50, 12
    cam_, fov = ((-.35, 1.55, -42.9), (0, 1.66, -44.8)), 44

    def prepara(self):
        sky(**NOTTE)
        lamp(-1.3, 2.5, -42.7, 300, 'FFD0A0', .3), lamp(1.4, 1.6, -44.0, 60, 'FF5040', .3), lamp(0, 2.7, -46.4, 120, '7FA8FF', .4)
        self.t = self.metti(0, .2, -44.8, 0, 'Stand', chi='tano', phase=.4)
        self.n = [Prop('Note', s=1.5) for _ in range(5)]

    def anima(self, t):
        self.t.over = {0: (-40, -74, 24, -8), 1: (-40, -74 + 10 * m.sin(t * 16), -24, 8)}
        self.t.nod = 12 * (1 - smooth((t - 1.4) / .3))
        self.t.brow = .6 * smooth((t - 1.5) / .3)
        for i, n in enumerate(self.n):
            n.set(T(-.12 + .06 * i, 1.12 + .012 * i, -44.3) @ E(-70, 0, (i - 2) * 13) @ S(1.5))


class Bocca(Scena):
    """Tutti in fila: nessuno ha la bocca."""
    cam_, fov = ((0, 1.6, -4.3), (0, 1.3, .4)), 46

    def prepara(self):
        sky(**NOTTE)
        neon()
        sgombra()
        lamp(-1.8, 2.8, -2.4, 260, 'FFD8B0', .5), lamp(2.4, 2.4, -1, 110, '7FA8FF', .5)
        for x, z, k in ((-.86, .35, 'rosa'), (-.31, .1, 'gino'), (.3, .1, 'nives'), (.86, .35, 'bruni'), (-.7, 1.15, 'poliziotto'), (.02, 1.05, 'socio_lungo'), (.72, 1.15, 'capo')):
            self.metti(x, 0, z, 180, 'Stand', chi=k, phase=x * 3)

    def anima(self, t):
        for i, a in enumerate(self.gente):
            a.turn = 0 if t < .75 else (30 if (i * 7 + int((t - .75) * 3)) % 2 else -30)
            a.brow = .9 if t > .75 else 0


class BaroneP(Scena):
    citta = False
    cam_, fov = ((-.3, 1.55, -2.7), (.0, 1.35, 1.6)), 54

    def prepara(self):
        stanza('FeltRed', 'Black', 'MarbleDark', 'NeonGold')
        lamp(-.6, 2.9, .4, 330, 'FFC890', .3), lamp(-2.4, 1.0, .4, 70, 'FF3030', .4), lamp(2.6, 2.2, -1, 60, '6A8CFF', .4)
        for s in (-1, 1):
            Prop('Palm', s * 2.6, 0, 2.6, 0, 1.4)
            self.metti(s * 1.75, 0, 2.3, 180, 'Cross', chi=dict(skin=4, hair=6, top=0, style=7, neck=4, extra=2, shoe=2, nose=5, skull=2, size=7, girth=7), phase=s)
        self.b = self.metti(0, 0, 1.75, 180, 'Stand', chi='barone', phase=.5)
        self.io(.34, 0, -.95, 350, 'Stand')

    def anima(self, t):
        self.b.over = {0: (-20, -30, 0, -26), 1: (-70, -40 - 14 * m.sin(t * 5), -10, 6)}
        self.b.nod = 4


class Tavolo(Scena, Bicchieri):
    citta = False
    cam_, fov = ((0, 1.22, -1.75), (0, 1.12, .8)), 52

    def sala(self):
        stanza('FeltRed', 'Black', 'MarbleDark', 'NeonGold', w=9.4, d=8)
        lamp(0, 2.9, -.1, 170, 'FFC880', .25), lamp(-2.0, 1.2, -.6, 40, 'FF3030', .4), lamp(1.8, 2.2, 1.9, 90, 'FFB060', .4)
        g = Mesh('Tondo')
        g.cyl((0, .74, 0), (0, .8, 0), .85, 'WoodDark', n=48), g.cyl((0, .8, 0), (0, .815, 0), .78, 'FeltRed' if False else 'Green', n=48), g.cyl((0, 0, 0), (0, .74, 0), .12, 'WoodDark', n=20)
        g.build(surfaces.blender)
        self.tavolo(.815, 0, -.15, .26)

    def prepara(self):
        self.sala()
        self.b = self.metti(0, 0, .98, 180, 'Stand', chi='barone', phase=.5)

    def anima(self, t):
        for i in range(3):       # i bicchieri appaiono uno alla volta con le parole "three, red, cups"
            u = smooth((t - (1.35, 1.75, 2.15)[i]) / .12)
            self.cup[i].show(u > 0)
            self.cup[i].set(T(self.x0 + self.X[i], self.top + .5 * (1 - u), self.z0))
        self.die.show(False)
        self.b.over = {0: (-52, -38, 18, -8), 1: (-52, -38, -18, 8)}
        self.b.nod = 8


class Capito(Tavolo):
    cam_, fov = ((.0, 1.36, .15), (0, 1.45, -1.3)), 48

    def prepara(self):
        self.sala()
        g = Mesh('Fondo')
        g.box((0, 1.75, -3.4), (9, 3.5, .1), 'FeltRed'), g.box((0, .55, -3.32), (9, 1.1, .05), 'Black'), g.box((0, 3.1, -3.32), (8, .06, .05), 'NeonGold')
        g.build(surfaces.blender)
        lamp(-.8, 1.9, -.2, 55, 'FFD8A0', .3), lamp(0, 2.4, -2.6, 120, 'FF4040', .4)
        for c in self.cup:
            c.show(False)
        self.die.show(False)
        self.k = self.io(0, 0, -1.25, 0, 'Stand')

    def anima(self, t):
        u = smooth((t - .15) / .15)
        self.k.brow, self.k.nod, self.k.hop = 1.6 * u, 10 - 10 * u, .1 * m.sin(m.pi * min(1, t / .3))
        self.k.over = {0: (-104 * u - 14, -16, 0, -5)} if u else {}


class Sfida(Tavolo):
    """Le mani del ragazzino sui bicchieri, il Barone suda."""
    cam_, fov = ((-4.0, 1.55, -.5), (0, 1.12, -.02)), 52

    def prepara(self):
        self.sala()
        lamp(-2.2, 2.3, -.8, 170, 'FFD8A0', .3)
        self.b = self.metti(.1, 0, 1.0, 186, 'Stand', chi='barone', phase=.5)
        self.k = self.io(0, 0, -1.02, 0, 'Deal')

    def anima(self, t):
        self.gira(1.05 + t * 1.35)
        self.k.over = {i: (-36 + 9 * m.sin(t * 12 + i * 2.5), -40, (1 - 2 * i) * -14, 0) for i in (0, 1)}
        self.k.lean, self.k.turn, self.k.brow = 6, -58 * smooth((t - 1.0) / .25), -.9
        self.b.brow, self.b.nod, self.b.turn = 1.1, 14, 4 * m.sin(t * 20)


class Fine(Scena):
    centro, far, luci = (0, 74), 160, 40
    cam_, fov = ((0, 19.4, 50.5), (0, 19.3, 76.6)), 58

    def prepara(self):
        sky(**NOTTE)
        neon(2.6)
        y = GY + 16.38
        chi = ['socio_verde', IO, 'capo', 'socia_blu']
        for i, x in enumerate((-3.0, -1.0, 1.05, 3.05)):
            self.metti(x, y, GZ - .4, 180 + (10, 4, -4, -10)[i], 'Sit', chi=chi[i], phase=i * 1.9)
        lamp(-2, 22.6, 70.6, 420, 'FFD8B0', .6), lamp(5, 22, 71.6, 180, '7A9CFF', .6), lamp(0, 23, 81.6, 520, 'FFB860', .8), lamp(0, 9.5, 70, 520, 'FFB860', .8), lamp(-2.2, 22.6, 73.4, 130, 'FFE0C0', .4)
        r = random.Random(77)
        self.stacco = 1.62
        self.n = [(Prop('Note'), r.uniform(-7, 7), r.uniform(0, 12), r.uniform(-14, 3), r.uniform(1.2, 2.0), r.uniform(0, 9)) for _ in range(110)]

    def anima(self, t):
        if t > self.stacco:       # "Would you play it?" in faccia al ragazzino
            self.cam.look((-.55, 21.05, 72.6), (-.95, 21.0, 76.6), 40)
        g = self.gente
        g[1].over = {0: (-34, -38, 0, 0), 1: (-150, -30 - 25 * m.sin(t * 9), 0, 10)}
        g[2].over = {0: (-150 - 9 * m.sin(t * 6), -22, 0, -10), 1: (-34, -38, 0, 0)}
        for n, x, y, z, v, p in self.n:
            n.set(T(x + .4 * m.sin(t * 2 + p), 13 + (y - v * t) % 12, 73 + z) @ E(t * 170 + p * 40, p * 90, 40 * m.sin(t * 3 + p)) @ S(1.7))


SCENE = dict(box=Box, debito=Debito, zio=Zio, royal=RoyalF, perso=Perso, tano=TanoP, rate=Rata, rate2=Rata2, trucco=Trucco, coppe=Coppe, bucato=Bucato, retro=Retro, amici=Amici, palo=Palo, sbirri=Sbirri, colpo=Colpo, giudizio=Giudizio,
             undici=Undici, sorriso=Sorriso, bocca=Bocca, barone=BaroneP, tavolo=Tavolo, capito=Capito, sfida=Sfida, fine=Fine)


def durata(nome):
    i = next(k for k, b in enumerate(BATT) if b['scena'] == nome)
    a = 0 if i == 0 else BATT[i]['t'] - .06
    return (BATT[i + 1]['t'] - .06 if i + 1 < len(BATT) else TEMPI['fine']) - a


if __name__ == '__main__':
    blend, out, nome = sys.argv[1:4]
    wide = int(sys.argv[4]) if len(sys.argv) > 4 else 720
    samples = int(sys.argv[5]) if len(sys.argv) > 5 else 6
    only = [int(q) for q in sys.argv[6].split(',')] if len(sys.argv) > 6 else None
    out = pathlib.Path(out) / nome
    out.mkdir(parents=True, exist_ok=True)
    random.seed(1)
    c = SCENE[nome]
    if c.citta:
        bpy.ops.wm.open_mainfile(filepath=blend)
    s = c(durata(nome))
    engine((wide, wide * 16 // 9), samples, threads=2, exposure=.7)
    for f in only or range(int(s.dur * FPS) + 2):
        path = out / f'{f:04d}.jpg'
        s.frame(f)
        if not path.exists():
            bpy.context.scene.render.filepath = str(path)
            bpy.ops.render.render(write_still=True)
