"""La fase finale: diciotto inquadrature del Fortuna Palace, dal rifugio alla cima dell'insegna.

python finale.py citta.blend cartella nome [larghezza] [campioni] [fotogrammi]
"""
import cartoline
from cartoline import *
from kit import Mesh

NOTA = .406
BLU = dict(top='0B1238', low='5A3E78', strength=.9)
BARONE = dict(skin=0, hair=7, shade=1, top=13, pants=4, style=2, face=1, shoe=1, extra=5)
NIVES = dict(sex=1, skin=4, hair=3, shade=0, top=0, pants=0, style=12, shoe=2)
ELE = [dict(AMICI[0], style=2, top=8, pants=0, shoe=2), dict(AMICI[1], style=14, top=10, shoe=5), dict(AMICI[2]), dict(AMICI[3], style=14, top=4, shoe=3)]   # vestiti da padroni
PX, PZ = 293, 241.4


def ricchi(posti):
    return [Actor(x, y, z, yaw, p, phase=i * 1.9, **ELE[i]) for i, (x, y, z, yaw, p) in enumerate(posti)]


def insegna(forza=3.2):
    mt = paint('FFC23B', forza)
    x = PX - 5.9
    for i, c in enumerate('HUSTLE'):
        place_text(text3d(c, 2.6, mt, .16, FONT), x + i * 2.36, .14 + 13.8 + 1.62, 240.95)
    lamp(PX, 15.8, 238.3, 700, 'FFC060', 1.5)


def folla(r, posti, y=.2, pose='Cheer'):
    return [Actor(x, y, z, yaw, p or pose, phase=x * 1.3 + z, **anyone(r)) for x, z, yaw, p in posti]


class F(Clip):
    centro, far, luci = (PX, 250), 60, 26
    fov = 42

    def __init__(self):
        Clip.__init__(self)
        self.dur = self.b * NOTA


class Rifugio0(F):
    b, centro, far, luci = 2, (0, -46), 60, 12
    cam_ = ((1.5, 1.5, -41.2), (-.1, .95, -47), (1.2, 1.45, -41.7), (-.1, .95, -47))
    fov = 40

    def prepara(self):
        sky(**SERA)
        lamp(-.6, 1.2, -48.9, 300, 'FF8A3C', .3), lamp(2.6, 2.6, -44, 45, '6FA8FF', .5)
        self.gente = amici([(-1.5, .21, -47.0, 150, 'Stand'), (.55, .21, -47.2, 215, 'Stand'), (-.6, .21, -46.3, 185, 'Stand'), (1.4, .21, -46.5, 230, 'Stand')])


class Facciata(F):
    b, centro, far, luci = 3, (PX, 236), 110, 40
    cam_ = ((286.6, .8, 217.5), (PX, 5.2, 241), (288.6, 2.2, 219.0), (PX, 8.4, 241))
    fov = 54

    def prepara(self):
        sky(**BLU)
        via(('Palm', 'Tree', 'Cypress', 'Pine', 'Lamp', 'Car', 'Bus', 'Van', 'Trash', 'Planter', 'Kiosk'), PX, 226, 13)
        insegna()
        lamp(PX, 6.5, 236, 420, 'FFB860', .8), lamp(PX - 6, 3, 228, 260, 'FFD0A0', .6), lamp(PX + 7, 3, 229, 200, '7A9CFF', .6)
        Prop('CarSport', 290.2, 0, 229.6, 62), Prop('CarClassic', 297.0, 0, 230.2, 108)
        for s in (-1, 1):
            for z in (234, 231):
                Prop('Palm', PX + s * 5.2, .14, z, 0, 1.5)
        r = random.Random(4)
        self.gente = folla(r, [(PX + s * (1.9 + .25 * (k % 2)), 238.2 - k * 1.05, 90 * -s + 180 * (s < 0) * 0, 'Cheer' if k % 2 else 'Wave') for s in (-1, 1) for k in range(4)], .14)
        for a in self.gente:
            a.yaw = 90 if a.x < PX else -90
        self.boss = ricchi([(PX + d, .14, 233.4 + abs(d) * .3, 0, 'Stand') for d in (-1.05, -.35, .38, 1.1)])
        for a in self.boss:
            a.speed = 1.15

    def anima(self, t):
        for i, a in enumerate(self.boss):
            a.z = 233.4 + (i % 3 == 0) * .3 + 1.25 * t
            a.update(t)


class Atrio(F):
    b = 2
    cam_ = ((PX - 1.3, .7, 243.2), (PX, 2.2, 256), (PX - .7, 1.25, 245.8), (PX, 2.3, 256))
    fov = 56

    def prepara(self):
        trailer.Sala.__init__(self)
        self.dur = self.b * NOTA
        for a in self.boss:
            for o, *_ in a.pieces:
                bpy.data.objects.remove(o)
        r = random.Random(17)
        self.cast += folla(r, [(PX + x, z, y, p) for x, z, y, p in ((-3.4, 247.2, 60, 'Stand'), (-4.2, 249.0, 80, 'Cheer'), (3.3, 247.8, 290, 'Stand'), (4.3, 249.6, 280, 'Cheer'), (-2.6, 251.6, 30, 'Bar'), (2.7, 251.8, 330, 'Bar'), (-5.4, 251.4, 70, 'Stand'), (5.4, 251.8, 300, 'Stand'))])
        self.key.data.energy = 60

    def anima(self, t):
        for a in self.cast:
            a.update(t)


class FilaSlot(F):
    b = 1
    cam_ = ((288.6, 1.45, 253.6), (284.0, 1.15, 254.7), (287.8, 1.45, 253.5), (283.4, 1.15, 254.7))

    def prepara(self):
        sky(**NOTTE)
        lamp(285.5, 3.4, 252.6, 190, 'FFC890', .5), lamp(283, 2.2, 253.6, 90, 'FF4070', .4)
        r = random.Random(6)
        self.gente = folla(r, [(286.8, 254.0, 5, 'Use'), (285.5, 253.95, 0, 'Cheer'), (284.2, 254.0, -5, 'Use')])


class RuotaF(F):
    b = 1
    cam_ = ((PX - 1.6, 1.3, 260.6), (PX + .1, 1.75, 263.7), (PX - 1.2, 1.25, 260.9), (PX + .1, 1.8, 263.7))
    fov = 50

    def prepara(self):
        sky(**NOTTE)
        lamp(PX - 1.5, 3.4, 261, 230, 'FFE0B0', .4), lamp(PX + 2.6, 2.6, 262, 90, 'FF60B0', .4)
        self.gente = [Actor(PX + 1.35, .2, 262.9, 215, 'Cheer', **ELE[1])]


class RouletteAlta(F):
    b = 2
    cam_ = ((294.4, 7.9, 250.2), (296.5, 5.4, 252.5), (295.4, 8.0, 249.7), (296.7, 5.4, 252.5))
    fov = 48

    def prepara(self):
        sky(**NOTTE)
        cx, cz = 296.6, 252.4
        lamp(cx, 8.0, cz - .4, 420, 'FFD8A0', .4), lamp(cx - 3, 6.8, cz + 1, 120, 'FF7040', .4)
        r = random.Random(33)
        self.gente = [Actor(cx, 4.74, cz + 1.05, 180, 'Deal', phase=.2, **NIVES)] + folla(r, [(cx + x, cz + z, m.degrees(m.atan2(-x, -z)), 'Stand') for x, z in ((-1.95, -.2), (1.95, .1), (-1.3, 1.5), (1.35, 1.5), (2.3, 1.0))], 4.74)


class Blackjack(F):
    b = 1
    cam_ = ((291.3, 5.95, 244.9), (290.3, 5.75, 247.2), (291.0, 5.9, 244.95), (290.3, 5.75, 247.2))

    def prepara(self):
        sky(**NOTTE)
        lamp(290.4, 7.8, 246, 260, 'FFD8A0', .4), lamp(292.4, 6.6, 247.6, 90, 'FF5070', .4)
        self.gente = [Actor(290.4, 4.74, 247.25, 180, 'Deal', skin=2, hair=2, shade=0, top=8, pants=0, style=12, shoe=2, face=1), Actor(289.2, 4.74, 245.6, 25, 'Stand', **ELE[0]), Actor(291.9, 4.74, 246.1, 310, 'Cheer', **ELE[3])]


def mazzette(n, seme):
    g, r = Mesh('Mazzette'), random.Random(seme)
    for i in range(n):
        x, z, y = (i % 6 - 2.5) * .21 + r.uniform(-.02, .02), (i // 6 % 4 - 1.5) * .115 + r.uniform(-.01, .01), (i // 24) * .046
        with g.at(x, y, z, r.uniform(-7, 7)):
            g.box((0, .022, 0), (.19, .042, .095), 'Green', .004)
            g.box((0, .022, 0), (.036, .044, .097), 'Cream', .001)
    return g


class Soldi(F):
    b = 2
    cam_ = ((288.0, 10.62, 248.0), (288.5, 10.32, 249.6), (288.9, 10.58, 247.95), (288.45, 10.34, 249.6))
    fov = 34

    def prepara(self):
        sky(**NOTTE)
        lamp(288.4, 12.6, 249, 330, 'FFD8A0', .35), lamp(286.4, 11, 248, 60, '6A8CFF', .4)
        mazzette(86, 3).build(surfaces.blender).location = to_blender((288.4, 10.28, 249.2))
        r = random.Random(8)
        for i in range(70):
            Prop('Coin', 288.4 + r.gauss(0, .55), 10.29 + .014 * (i % 5), 248.95 + r.gauss(0, .16), r.uniform(0, 360), r.uniform(.45, .6))
        self.gente = [Actor(288.4, 9.34, 250.6, 180, 'Stand', phase=.3, **ELE[2])]
        self.gente[0].over = {0: (-52, -30, 14, -6), 1: (-52, -30, -14, 6)}
        self.piove = [(Prop('Coin', s=.6), r.uniform(-.7, .7), r.uniform(0, 1), r.uniform(-.25, .2)) for _ in range(18)]

    def anima(self, t):
        for c, x, u, z in self.piove:
            h = (t * 1.3 + u) % 1
            c.set(T(288.4 + x, 11.8 - 1.5 * h * h, 249.0 + z) @ E(h * 900, x * 400) @ S(.6))


class BarNotte(F):
    b = 1
    cam_ = ((286.6, 1.35, 259.8), (284.0, 1.2, 263), (286.1, 1.35, 259.9), (284.0, 1.2, 263))

    def prepara(self):
        sky(**NOTTE)
        lamp(284.4, 3.3, 261.2, 170, 'FFB060', .4), lamp(282, 2.4, 261.5, 80, 'B050FF', .4)
        self.gente = [Actor(283.4, .2, 261.6, 20, 'Bar', **ELE[3]), Actor(284.6, .2, 261.6, -10, 'Bar', phase=2, **ELE[1])]


class Poker(F):
    b = 3
    cam_ = ((285.4, 11.5, 246.2), (288.6, 10.55, 249.8), (286.8, 11.1, 245.7), (288.5, 10.5, 249.8))
    fov = 46

    def prepara(self):
        sky(**NOTTE)
        x, z = 288.4, 249.4
        lamp(x, 12.6, z, 380, 'FFD090', .3), lamp(x - 4, 11.4, z + 2, 90, 'FF4050', .4), lamp(x + 4, 11.4, z + 1, 80, '5070FF', .4)
        mazzette(48, 5).build(surfaces.blender).location = to_blender((x + .2, 10.26, z))
        self.gente = [Actor(x + 1.75, 9.34, z + .9, 235, 'Stand', phase=.7, **BARONE), Actor(x - 1.75, 9.34, z + .8, 118, 'Stand', phase=1.7, **ELE[2]), Actor(x, 9.34, z + 1.5, 180, 'Deal', **NIVES),
                      Actor(x - 2.7, 9.34, z + 1.5, 125, 'Cross', **ELE[0]), Actor(x + 2.8, 9.34, z + 1.7, 230, 'Cross', skin=3, hair=6, top=0, style=2, extra=2, shoe=2), Actor(x - 2.6, 9.34, z + .1, 95, 'Stand', phase=4, **ELE[3])]
        self.gente[0].over = {0: (-50, -40, 10, -5), 1: (-50, -40, -10, 5)}
        self.gente[1].over = {0: (-56, -26, 10, -5), 1: (-56, -26, -10, 5)}


class Volto(F):
    b = 1
    chi, espr = ELE[2], (.5, 0)
    cam_ = ((288.05, 10.95, 248.6), (288.4, 10.86, 250.2), (288.15, 10.93, 248.75), (288.4, 10.86, 250.2))
    fov = 36

    def prepara(self):
        sky(**NOTTE)
        lamp(287.4, 12.2, 248.8, 120, 'FFD090', .3), lamp(290, 11.2, 250.8, 110, self.taglio, .3)
        self.gente = [Actor(288.4, 9.34, 250.4, 180, 'Stand', phase=.35, **self.chi)]
        self.gente[0].brow, self.gente[0].gape = self.espr

    taglio = 'FFB040'


class VoltoBarone(Volto):
    chi, espr, taglio = {**BARONE, 'extra': 0}, (1.35, 1.2), 'FF3040'

    def anima(self, t):
        g = self.gente[0]
        g.pose, g.lean = 'Shock', -4 * smooth(t / .2)


class Corsa(F):
    b, centro, far, luci = 2, (0, 44), 140, 40
    cam_ = ((-3.2, .55, 34), (.6, .8, 45), (-3.0, .55, 33.2), (1.1, .8, 40))
    fov = 44

    def prepara(self):
        sky(**BLU)
        via(('Car', 'Bus', 'Van'), 0, 42, 28)
        self.a, self.z = Prop('CarSport'), Prop('CarSport')
        self.l = [lamp(0, .7, 0, 90, 'FFE8C0', .15) for _ in range(2)]
        lamp(-4, 3, 36, 200, 'FFB070', .5)

    def anima(self, t):
        for p, l, x, z in ((self.a, self.l[0], 1.5, 49 - 12 * t), (self.z, self.l[1], -1.4, 58 - 13 * t)):
            p.set(T(x, 0, z) @ E(0, 180))
            l.location = to_blender((x, .7, z - 2.6))


class YachtF(F):
    b, centro, far, luci = 2, (262, 200), 210, 40
    cam_ = ((236.5, 2.0, 177.0), (247.5, 3.4, 190), (238.0, 2.0, 176.4), (247.5, 3.4, 190))
    fov = 44

    def prepara(self):
        sky(**SERA, sun=(24, 235), power=4, tint='FF9A60')
        self.y = Prop('Yacht', 247, -.1, 189, 25, 1)
        self.gente = []


class RuotaNotte(F):
    b, centro, far, luci = 1, (262, 215), 180, 60
    cam_ = ((231, 1.7, 197), (268, 9, 228), (231.8, 1.7, 197.2), (268, 9.2, 228))
    fov = 38

    def prepara(self):
        sky(**BLU)


class Tetto(F):
    """Da dietro: seduti sull'insegna, la citta' sotto."""
    b, centro, far, luci = 3, (PX - 20, 190), 330, 70
    cam_ = ((PX + 1.6, 18.2, 246.4), (PX - 5, 16.2, 225), (PX + .9, 18.35, 245.6), (PX - 5, 16.4, 225))
    fov = 48

    def prepara(self):
        sky(**SERA, sun=(23, 28), power=3.2, tint='FF9058')
        self.gente = ricchi([(PX + x, 16.52, 241.15, 180 + (6, -5, 4, -8)[i], 'Sit') for i, x in enumerate((-1.75, -.62, .55, 1.7))])
        lamp(PX, 18.6, 243.4, 150, 'FFC080', .6)


class Drone(F):
    b, centro, far, luci = 2, (PX, 236), 230, 60
    cam_ = ((262, 27, 200), (PX, 7, 243), (268, 25, 199), (PX, 7.4, 243))
    fov = 44

    def prepara(self):
        sky(**BLU)
        insegna()
        lamp(PX, 6.5, 234, 500, 'FFB860', .8)


class Manifesto(F):
    """L'ultima: i quattro padroni sulla loro insegna."""
    b, centro, far, luci = 4.4, (PX, 246), 60, 30
    cam_ = ((PX - 1.4, 14.6, 229.8), (PX, 16.75, 241), (PX + .3, 15.6, 227.4), (PX, 16.7, 241))
    fov = 40

    def prepara(self):
        sky(**BLU)
        insegna(2.6)
        self.gente = ricchi([(PX + x, 16.52, 241.0, 180 + (10, 4, -4, -10)[i], 'Sit') for i, x in enumerate((-3.2, -1.05, 1.1, 3.2))])
        lamp(PX - 2, 18.6, 235, 420, 'FFD8B0', .6), lamp(PX + 5, 18, 236, 180, '7A9CFF', .6), lamp(PX, 19, 246, 520, 'FFB860', .8)
        r = random.Random(77)
        self.pioggia = [(Prop('Note'), r.uniform(-7, 7), r.uniform(0, 9), r.uniform(-6, 4), r.uniform(1.2, 2.0), r.uniform(0, 9)) for _ in range(90)]

    def anima(self, t):
        for i, a in enumerate(self.gente):
            if i in (1, 2):
                a.over = {0: (-150 - 9 * m.sin(t * 6 + i), -22, 0, -10), 1: (-34, -38, 0, 0)} if i == 1 else {0: (-34, -38, 0, 0), 1: (-150 - 9 * m.sin(t * 6), -22, 0, 10)}
            a.gape, a.brow = .4, .4
        for n, x, y, z, v, p in self.pioggia:
            yy = 13.6 + (y - v * t) % 9
            n.set(T(PX + x + .4 * m.sin(t * 2 + p), yy, 238 + z + .3 * m.cos(t * 1.7 + p)) @ E(t * 170 + p * 40, p * 90, 40 * m.sin(t * 3 + p)) @ S(1.7))


FINALE = [('01rifugio', Rifugio0), ('02facciata', Facciata), ('03atrio', Atrio), ('04slot', FilaSlot), ('05ruota', RuotaF), ('06roulette', RouletteAlta), ('07blackjack', Blackjack), ('08soldi', Soldi), ('09bar', BarNotte),
          ('10poker', Poker), ('11volto', Volto), ('12barone', VoltoBarone), ('13corsa', Corsa), ('14yacht', YachtF), ('15riva', RuotaNotte), ('16tetto', Tetto), ('17drone', Drone), ('18manifesto', Manifesto)]

if __name__ == '__main__':
    blend, out, nome = sys.argv[1:4]
    wide = int(sys.argv[4]) if len(sys.argv) > 4 else 1080
    samples = int(sys.argv[5]) if len(sys.argv) > 5 else 6
    only = [int(q) for q in sys.argv[6].split(',')] if len(sys.argv) > 6 else None
    out = pathlib.Path(out) / nome
    out.mkdir(parents=True, exist_ok=True)
    random.seed(1)
    bpy.ops.wm.open_mainfile(filepath=blend)
    c = dict(FINALE)[nome]()
    engine((wide, round(wide * 9 / 16 / 2) * 2), samples)
    for f in only or range(round(c.dur * FPS) + 1):
        path = out / f'{f:04d}.jpg'
        c.frame(f)
        if not path.exists():
            bpy.context.scene.render.filepath = str(path)
            bpy.ops.render.render(write_still=True)
