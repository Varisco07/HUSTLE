"""La versione 0.14 al tramonto: dal cartone alla cima dell'insegna, diciotto inquadrature.

python nuovo.py citta.blend cartella nome [larghezza] [campioni] [fotogrammi]
"""
import cartoline
from cartoline import *
from finale import ELE, BLU, NOTA, mazzette
from kit import Mesh

GX, GY, GZ = 0, 4.14, 77           # il Fortuna Palace, in fondo al viale


def suolo(x, z, da=30):
    """Quota calpestabile sotto un punto, misurata con un raggio."""
    dg = bpy.context.evaluated_depsgraph_get()
    for d in (0, .013, -.017):                              # il raggio puo' infilarsi nella giunta fra due pezzi
        ok, p, *_ = bpy.context.scene.ray_cast(dg, Vector(to_blender((x + d, da, z + d * 1.3))), Vector((0, 0, -1)))
        if ok:
            return p.z
    return 0


def neon(forza=3.2):
    mt = paint('FFC23B', forza)
    for i, c in enumerate('HUSTLE'):
        place_text(text3d(c, 2.6, mt, .16, FONT), GX - 5.9 + i * 2.36, GY + 13.8 + 1.62, GZ - .45)
    lamp(GX, GY + 15.7, GZ - 3.1, 700, 'FFC060', 1.5)


def gente(r, posti, pose='Stand', y=None):
    return [Actor(x, suolo(x, z) if y is None else y, z, yaw, p or pose, phase=x * 1.3 + z, **anyone(r)) for x, z, yaw, p in posti]


class N(Clip):
    centro, far, luci = (0, 0), 150, 34
    fov = 42

    def __init__(self):
        Clip.__init__(self)
        self.dur = self.b * NOTA


def sgombra():
    drop(['Table', 'Cup', 'Die', 'Cartone', 'CarrettoTelo'], 0, 0, 3)
    for o in list(bpy.context.scene.objects):
        if o.name.split('.')[0] in ('Hand', 'Forearm'):
            bpy.data.objects.remove(o)


class Banchetto(N):
    """Tre bicchieri sul cartone."""
    top = None

    def monta(self):
        sgombra()
        self.box = Prop('Cartone')
        pts = [CI @ (o.matrix_world @ Vector(c)) for o, _ in self.box.parts for c in o.bound_box]
        self.top = max(p.y for p in pts)
        trailer.Gioco.SW and None
        self.cup = [Prop('Cup') for _ in range(3)]
        self.die = Prop('Die')
        self.cups = lambda t: trailer.Gioco.cups(self, t)
        self.SW, self.X, self.TRICK = trailer.Gioco.SW, (-.2, 0, .2), 5

    def gira(self, t):
        p, lift, die, act, dx = self.cups(1.05 + t * 1.1)
        for i in range(3):
            self.cup[i].set(T(p[i][0], self.top, p[i][2] * .8))
        d = dx or tuple(p[die])
        self.die.set(T(d[0], self.top + .02, d[2] * .8))


class A1(Banchetto):
    b = 3
    cam_ = ((-1.7, .85, -3.3), (.05, .8, .5), (-1.15, .95, -2.7), (.05, .85, .5))

    def prepara(self):
        sole(188, 10, 4.6)
        neon()
        self.monta()
        self.gente = [Actor(0, 0, .62, 180, 'Deal', phase=.4, **AMICI[2]), Actor(1.15, 0, -.15, 300, 'Stand', phase=2, skin=2, hair=0, shade=1, top=7, style=0, face=1, pants=1), Actor(1.7, 0, .7, 262, 'Stand', phase=4, **AMICI[1])]
        self.gente[0].over = {i: (-34, -42, (1 - 2 * i) * -14, 0) for i in (0, 1)}
        self.gente[0].lean, self.gente[0].nod = 9, 12
        self.gente[1].nod, self.gente[1].turn = 16, -8

    def anima(self, t):
        self.gira(t)
        self.gente[0].over = {i: (-30 + 8 * m.sin(t * 11 + i * 2.5), -40, (1 - 2 * i) * -14, 0) for i in (0, 1)}


class A2(Banchetto):
    b, fov = 1, 34
    cam_ = ((-.30, 1.0, -.98), (.02, .56, .05), (-.16, .98, -1.0), (.02, .56, .05))

    def prepara(self):
        sole(170, 12, 5)
        self.monta()
        self.cam_ = tuple((e[0], e[1] - .5 + self.top, e[2]) for e in self.cam_)
        self.gente = [Actor(0, 0, .62, 180, 'Deal', phase=.4, **AMICI[2])]
        self.gente[0].lean = 9

    def anima(self, t):
        self.gira(t + .3)
        self.gente[0].over = {i: (-30 + 8 * m.sin(t * 11 + i * 2.5), -40, (1 - 2 * i) * -14, 0) for i in (0, 1)}


class Covo(N):
    centro, far, luci = (0, -46), 60, 14
    cam_ = ((2.2, 1.5, -41.0), (-.2, 1.0, -47), (1.8, 1.45, -41.4), (-.2, 1.0, -47))

    def prepara(self):
        sky(**SERA)
        lamp(-.6, 1.3, -48.6, 420, 'FF9A4C', .3), lamp(-1.5, 2.6, -43, 90, 'FFC890', .4), lamp(2.4, 2.4, -44, 90, '6FA8FF', .5)
        self.gente = amici([(-1.35, .21, -46.6, 150, 'Stand'), (.55, .21, -46.8, 215, 'Stand'), (-.5, .21, -45.8, 185, 'Stand'), (1.45, .21, -45.9, 230, 'Stand')])


class Ponte(N):
    b, centro, far = 2, (105, 20), 230
    cam_ = ((88, 2.4, -12), (112, 6.4, 22), (89.4, 2.5, -11.4), (112, 6.6, 22))
    fov = 46

    def prepara(self):
        sole(35, 11, 4.8)
        self.v = Prop('Van')
        self.q = [suolo(96 + k * 2, 20.2, 16) for k in range(14)]

    def anima(self, t):
        x = 101 + 5 * t
        k = (x - 96) / 2
        y = lerp(self.q[int(k)], self.q[int(k) + 1], k % 1)
        self.v.set(T(x, y, 20.2) @ E(0, 90))


class Cascata(N):
    b, centro, far = 2, (92, -45), 150
    cam_ = ((99.5, 1.5, -36), (88.5, 5.2, -61), (98.4, 1.5, -37.2), (88.5, 5.4, -61))
    fov = 46

    def prepara(self):
        sole(120, 16, 2.4)


class Carretto(N):
    cam_ = ((2.7, 1.5, -3.6), (-.1, 1.05, .8), (2.3, 1.5, -3.7), (-.1, 1.05, .8))
    fov = 46

    def prepara(self):
        sole(200, 11, 4.6)
        neon()
        sgombra()
        Prop('CarrettoTelo', 0, 0, 0)
        for x in (-.28, 0, .28):
            Prop('Cup', x, .95, -.1)
        r = random.Random(5)
        self.gente = [Actor(0, 0, 1.0, 180, 'Deal', phase=.4, **AMICI[2])] + gente(r, [(-1.4, -.9, 40, 'Cheer'), (-.5, -1.5, 15, 'Stand'), (1.5, .2, 280, 'Cheer'), (-1.9, .2, 80, 'Stand')], y=0)


class Lavatrici(N):
    b, centro, far, luci = 2, (-30, 35), 60, 14
    cam_ = ((-26.4, 1.5, 31.4), (-32.6, .95, 35.6), (-27.2, 1.45, 31.6), (-32.8, .95, 35.6))
    fov = 50

    def prepara(self):
        sole(20, 12, 4)
        lamp(-29, 2.9, 33, 80, 'FFE8D0', .5)
        self.gente = [Actor(-33.2, .14, 34.6, 300, 'Use', **AMICI[3]), Actor(-30.4, .14, 35.4, 215, 'Cross', phase=2, **AMICI[0])]


class SlotN(N):
    centro, far, luci = (-31, 40), 40, 10
    cam_ = ((-28.7, 1.35, 39.2), (-34.2, 1.15, 42), (-29.0, 1.35, 39.1), (-34.2, 1.15, 42))

    def prepara(self):
        sky(**NOTTE)
        lamp(-31.5, 2.7, 40, 70, 'FF8A40', .4), lamp(-34.5, 2.2, 40.5, 120, 'C050FF', .4), lamp(-29, 2.4, 41, 60, 'FF5080', .4)
        for x in (-34.7, -33.4, -32.1, -30.8):
            Prop('SlotMachine', x, .14, 42.05)
        self.gente = [Actor(-34.6, .14, 41.2, 10, 'Use', **AMICI[1]), Actor(-33.3, .14, 41.2, 0, 'Use', phase=2, **AMICI[0]), Actor(-32.0, .14, 41.2, 0, 'Cheer', phase=3, **AMICI[3])]


class LunaPark(N):
    b, centro, far, luci = 2, (194, 46), 90, 40
    cam_ = ((191.6, 6.5, 31.6), (195.2, 8.0, 48), (191.9, 6.5, 32.6), (195.2, 8.2, 48))
    fov = 56

    def prepara(self):
        sky(**SERA, sun=(24, 300), power=3.4, tint='FF9A60')
        lamp(190, 8.6, 38, 160, 'FFC080', .5), lamp(197, 8.6, 44, 160, 'FFC080', .5)
        r = random.Random(12)
        self.gente = gente(r, [(189.6, 41.5, 95, 'Cheer'), (197.4, 40.8, 200, 'Stand'), (188.6, 46, 80, 'Stand'), (198.6, 47.2, 250, 'Wave')], y=5.14)
        for i, x in enumerate((191.9, 192.6, 193.3, 194.0)):
            self.gente.append(Actor(x, 5.14, 37.4 + (i % 2) * .3, 5, 'Stand', speed=1.0, phase=i, **AMICI[i]))

    def anima(self, t):
        for i, a in enumerate(self.gente[-4:]):
            a.z = 37.4 + (i % 2) * .3 + 1.1 * t


class Baia(N):
    b, centro, far, luci = 3, (120, 15), 330, 20
    cam_ = ((70, 20, -62), (132, 2, 22), (76, 18.5, -58), (132, 2.5, 22))
    fov = 46

    def prepara(self):
        sole(30, 12, 5)


class RuotaP(N):
    centro, far, luci = (200, 46), 90, 40
    cam_ = ((196.2, 6.3, 36.6), (203.6, 13.5, 46), (196.6, 6.3, 36.8), (203.6, 13.8, 46))
    fov = 50

    def prepara(self):
        sky(**BLU)
        lamp(200, 9, 40, 160, 'FFC890', .6)


class ClubP(N):
    centro, far, luci = (166, 45), 40, 14
    fov = 48

    def prepara(self):
        # il locale e' ruotato di -6 gradi: lavoro nel suo riferimento
        sky(**NOTTE)
        a = m.radians(-5.964)
        def L(x, z):
            return 169.53 + x * m.cos(a) + z * m.sin(a), 32.45 - x * m.sin(a) + z * m.cos(a)
        self.L = L
        r = random.Random(21)
        self.gente = []
        for i, (x, z) in enumerate([(-5.6, 2.8), (-4.5, 2.2), (-3.4, 2.7), (-5.2, 4.1), (-4.0, 4.0), (-2.9, 4.1), (-6.2, 4.6)]):
            X, Z = L(x, z)
            self.gente.append(Actor(X, 5.24, Z, r.uniform(140, 220), 'Cheer', phase=i * .35, **(AMICI[(1, 3, 0)[i % 3]] if i in (1, 2, 4) else anyone(r))))
        self.spot = []
        for x, z, c in ((-6, 1.5, 'FF2A8A'), (-3, 1.8, '2A6AFF'), (-4.5, 5, 'B040FF')):
            X, Z = L(x, z)
            self.spot.append(lamp(X, 8.6, Z, 0, c, .3))
        X, Z = L(-4.4, -.2 + .9)
        lamp(X, 7.6, Z, 60, 'FFE0D0', .5)
        e, g = L(-6.2, .7), L(-4.3, 4)
        h = L(-5.6, .7)
        self.cam_ = ((e[0], 6.5, e[1]), (g[0], 6.45, g[1]), (h[0], 6.5, h[1]), (g[0], 6.45, g[1]))

    def anima(self, t):
        for i, l in enumerate(self.spot):
            l.data.energy = 700 * m.exp(-((t / NOTA - i * .5) % 1.5) * 1.5) + 90
        for i, a in enumerate(self.gente):
            a.hop = .15 * abs(m.sin(m.pi * t / NOTA + (i % 2) * .6))


class Caccia(N):
    """Volanti sul ponte rosso."""
    b, centro, far = 2, (112, 20), 170
    fov = 40

    def prepara(self):
        sky(**BLU)
        via(('Car', 'Bus', 'Van'), 112, 21, 45)
        self.q = [suolo(92 + k * 2, 20.4, 16) for k in range(30)]
        y = self.y(103)
        self.cam_ = ((101.5, y + .6, 17.6), (114, y + 1.6, 20.8), (100.6, y + .6, 17.7), (112, y + 1.3, 20.8))
        self.f, self.p = Prop('CarSport'), [Prop('CarPolice') for _ in range(2)]
        self.l = [(lamp(0, 0, 0, 0, 'FF1A1A', .15), lamp(0, 0, 0, 0, '1A40FF', .15)) for _ in range(2)]
        self.h = lamp(0, 0, 0, 80, 'FFE8C0', .15)
        lamp(100, y + 3.4, 18, 420, 'FFB070', .6), lamp(110, y + 4, 23, 380, '8FA8FF', .6)

    def y(self, x):
        k = min(max((x - 92) / 2, 0), 28)
        return lerp(self.q[int(k)], self.q[int(k) + 1], k % 1)

    def anima(self, t):
        x = 117 - 13 * t
        self.f.set(T(x, self.y(x), 20.3) @ E(0, 270))
        self.h.location = to_blender((x - 2.6, self.y(x) + .7, 20.3))
        for i, c in enumerate(self.p):
            X = 122 + 5.2 * i - 14.4 * t
            Z = (21.4, 19.7)[i]
            c.set(T(X, self.y(X), Z) @ E(0, 270))
            on = (t * 6 + i * .4) % 1 < .5
            for j, l in enumerate(self.l[i]):
                l.location = to_blender((X, self.y(X) + 1.95, Z + (.45 if j else -.45)))
                l.data.energy = 1100 if on == bool(j) else 0


class Approdo(N):
    centro, far = (101, 36), 120
    cam_ = ((106.4, 1.0, 26.4), (99.6, 1.9, 40), (105.9, 1.0, 26.8), (99.6, 1.9, 40))
    fov = 46

    def prepara(self):
        sole(20, 14, 4.8)


class RoyalN(N):
    b, centro, far, luci = 2, (194, 76), 90, 44
    cam_ = ((187.8, 6.0, 56.5), (195, 10.2, 80), (188.6, 6.0, 57.4), (195, 10.4, 80))
    fov = 50

    def prepara(self):
        sky(**BLU)
        via(('Car', 'Bus', 'Van', 'Tree', 'Cypress'), 191, 62, 13)
        Prop('CarSport', 193.6, suolo(193.6, 65.5, 9), 65.5, 70)


class PalaceN(N):
    b, centro, far, luci = 2, (0, 88), 50, 24
    fov = 52
    cam_ = ((-1.3, 4.9, 78.9), (.2, 6.7, 92), (-.8, 5.0, 80.2), (.2, 6.8, 92))

    def prepara(self):
        sky(**NOTTE)
        for x, z, p, c in ((0, 80.6, 260, 'FFF0DC'), (0, 91.6, 360, 'FFE4C0'), (-7, 87.6, 120, 'FF7040'), (7, 87.6, 120, 'FF7040'), (0, 97.6, 150, 'FFB050')):
            lamp(x, 7.7, z, p, c, .5)
        r = random.Random(8)
        self.gente = gente(r, [(-6.2, 89.5, 0, 'Use'), (-7.5, 89.5, 0, 'Cheer'), (6.2, 89.5, 0, 'Use'), (7.5, 89.5, 0, 'Cheer'), (-3.8, 85.2, 60, 'Stand'), (3.9, 85.6, 290, 'Cheer'), (-4.9, 87.2, 80, 'Bar'), (4.8, 87.8, 280, 'Bar'), (-2.6, 94, 170, 'Cheer'), (2.7, 94.2, 190, 'Cheer')], y=4.2)
        self.n = len(self.gente)
        self.gente += [Actor(x, 4.2, 82.2 + (i % 2) * .3, 0, 'Stand', speed=1.0, phase=i, **ELE[i]) for i, x in enumerate((-.95, -.3, .38, 1.02))]

    def anima(self, t):
        for i, a in enumerate(self.gente[self.n:]):
            a.z = 82.2 + (i % 2) * .3 + 1.1 * t


class Molo(N):
    """I quattro in fondo al molo, il ponte e il sole davanti."""
    b, centro, far = 3, (105, 12), 280
    fov = 36

    def prepara(self):
        sole(75, 9, 5.4)
        x0 = 118.6
        y = suolo(x0, 7, 3)
        self.cam_ = ((124.9, y + 1.75, 5.6), (108, y + 2.35, 9.6), (124.2, y + 1.7, 5.75), (108, y + 2.35, 9.6))
        via(('Bollard', 'Lamp', 'Barrel', 'Crates', 'Umbrella', 'Planter'), 120, 7, 8)
        self.gente = [Actor(x0 + (i % 2) * .2, y, 7 + d, 282 + (6, -4, 3, -7)[i], 'Stand', phase=i * 1.9, **AMICI[i]) for i, d in enumerate((1.05, .35, -.35, -1.05))]
        lamp(124, y + 3.4, 6, 120, 'FFB27A', 1)


class Cima(N):
    b, centro, far, luci = 4.4, (0, 82), 330, 40
    cam_ = ((-1.6, 18.4, 65.0), (0, 20.75, 76.6), (.4, 19.6, 62.4), (0, 20.7, 76.6))
    fov = 40

    def prepara(self):
        sky(**SERA, sun=(26, 200), power=1.6, tint='FF9058')
        neon(2.6)
        y = GY + 16.38
        self.gente = [Actor(x, y, GZ - .4, 180 + (10, 4, -4, -10)[i], 'Sit', phase=i * 1.9, **ELE[i]) for i, x in enumerate((-3.0, -1.0, 1.05, 3.05))]
        lamp(-2, 22.6, 70.6, 420, 'FFD8B0', .6), lamp(5, 22, 71.6, 180, '7A9CFF', .6), lamp(0, 23, 81.6, 520, 'FFB860', .8)
        r = random.Random(77)
        self.pioggia = [(Prop('Note'), r.uniform(-7, 7), r.uniform(0, 9), r.uniform(-6, 4), r.uniform(1.2, 2.0), r.uniform(0, 9)) for _ in range(90)]

    def anima(self, t):
        g = self.gente
        g[1].over = {0: (-150 - 9 * m.sin(t * 6), -22, 0, -10), 1: (-34, -38, 0, 0)}
        g[2].over = {0: (-34, -38, 0, 0), 1: (-150 - 9 * m.sin(t * 6), -22, 0, 10)}
        for n, x, y, z, v, p in self.pioggia:
            n.set(T(x + .4 * m.sin(t * 2 + p), 17.6 + (y - v * t) % 9, 73.6 + z + .3 * m.cos(t * 1.7 + p)) @ E(t * 170 + p * 40, p * 90, 40 * m.sin(t * 3 + p)) @ S(1.7))


NUOVO = [('01cartone', A1), ('02bicchieri', A2), ('03covo', Covo), ('04ponte', Ponte), ('05cascata', Cascata), ('06carretto', Carretto), ('07lavatrici', Lavatrici), ('08slot', SlotN), ('09lunapark', LunaPark), ('10baia', Baia),
         ('11ruota', RuotaP), ('12club', ClubP), ('13caccia', Caccia), ('14approdo', Approdo), ('15royal', RoyalN), ('16palace', PalaceN), ('17molo', Molo), ('18cima', Cima)]

if __name__ == '__main__':
    blend, out, nome = sys.argv[1:4]
    wide = int(sys.argv[4]) if len(sys.argv) > 4 else 1080
    samples = int(sys.argv[5]) if len(sys.argv) > 5 else 6
    only = [int(q) for q in sys.argv[6].split(',')] if len(sys.argv) > 6 else None
    out = pathlib.Path(out) / nome
    out.mkdir(parents=True, exist_ok=True)
    random.seed(1)
    bpy.ops.wm.open_mainfile(filepath=blend)
    c = dict(NUOVO)[nome]()
    engine((wide, round(wide * 9 / 16 / 2) * 2), samples)
    for f in only or range(round(c.dur * FPS) + 1):
        path = out / f'{f:04d}.jpg'
        c.frame(f)
        if not path.exists():
            bpy.context.scene.render.filepath = str(path)
            bpy.ops.render.render(write_still=True)
