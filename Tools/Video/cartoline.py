"""Cartoline al tramonto: diciotto inquadrature orizzontali della citta' di HUSTLE, lente e con luce bassa.

python cartoline.py citta.blend cartella nome [larghezza] [campioni] [fotogrammi]
"""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import trailer
from trailer import *
from corto import Piano

FPS, BATT = 24, 60 / 90
ORO = dict(top='4C6FA8', low='FFA060', strength=1.05)
SERA = dict(top='1E2C5C', low='D9785A', strength=.85)
NOTTE = dict(top='0A1030', low='3A2C62', strength=.7)


def sole(az, h=13, p=4.2, col='FFA460', base=ORO):
    """az: verso dove va la luce, in gradi da +z a +x."""
    sky(**base, sun=(h + 13, az), power=p * 1.35, tint=col)       # piu' basso di cosi' lo coprono le montagne


def amici(posti, **k):
    return [Actor(x, y, z, yaw, p, phase=i * 1.9, **{**AMICI[i], **k}) for i, (x, y, z, yaw, p) in enumerate(posti)]


def via(nomi, x, z, r):
    for o in list(bpy.context.scene.objects):
        p = CI @ o.location
        if o.name.split('.')[0].startswith(nomi) and m.hypot(p.x - x, p.z - z) < r and o.type != 'LIGHT':
            bpy.data.objects.remove(o)


class Clip:
    b = 1                                   # durata in battiti
    fov, roll = 38, 0
    centro, far, luci = (0, 0), 150, 34

    def __init__(self):
        self.dur = self.b * BATT + .1
        cull(*self.centro, self.far, self.luci)
        self.gente = []
        self.prepara()
        self.cam = Camera()

    def anima(self, t):
        pass

    def frame(self, f):
        t = f / FPS
        k = t / self.dur
        self.anima(t)
        for a in self.gente:
            a.update(t)
        e0, a0, e1, a1 = self.cam_
        self.cam.look(lerp(e0, e1, k), lerp(a0, a1, k), self.fov, roll=self.roll)


class Furgone(Clip):
    b, centro, far = 2, (150, 20), 190
    cam_ = ((139.0, 1.0, 17.2), (146, 1.3, 23.5), (139.6, 1.05, 17.0), (150, 1.35, 23.8))
    fov = 48

    def prepara(self):
        sole(215, 12)
        via(('Car', 'Van', 'Bus', 'Pickup'), 150, 22, 60)
        self.v = Prop('Van')
        lamp(136, 3, 15, 260, 'FFB070', 1)

    def anima(self, t):
        self.v.set(T(144.6 + 4.6 * t, 0, 24.2) @ E(0, 90))


class Rifugio(Clip):
    centro, far = (0, -46), 60
    cam_ = ((1.9, 1.5, -41.6), (-.2, .95, -47), (1.5, 1.45, -41.9), (-.2, .95, -47))
    luci = 12

    def prepara(self):
        sole(20, 12)
        lamp(-.6, 1.2, -48.9, 330, 'FF8A3C', .3), lamp(2.6, 2.6, -44, 60, '6FA8FF', .5)
        self.gente = amici([(-1.35, .21, -47.0, 150, 'Sit'), (.55, .21, -47.2, 215, 'Stand'), (-.55, .21, -46.3, 185, 'Stand'), (1.5, .21, -46.4, 230, 'Stand')])
        self.gente[0].y = .1


class Vicolo(Clip):
    far = 130
    cam_ = ((-1.7, 1.25, -7.2), (.3, 1.75, 8), (-1.45, 1.3, -6.6), (.3, 1.8, 8))

    def prepara(self):
        sole(188, 9, 4.6)
        for x in (-.28, 0, .28):
            Prop('Cup', x, .781, 0)
        self.gente = [Actor(0, 0, .95, 180, 'Deal', phase=.4, **AMICI[2]), Actor(-1.15, 0, -.2, 45, 'Stand', phase=2, skin=2, hair=0, shade=1, top=7, style=0, face=1, pants=1), Actor(1.25, 0, -.1, -50, 'Stand', phase=4, **AMICI[1])]


class Bicchieri(Clip, trailer.Gioco):
    fov = 30
    cam_ = ((-.75, 1.05, -.95), (.05, .86, .05), (-.55, 1.02, -.98), (.05, .87, .05))

    def prepara(self):
        trailer.Gioco.__init__(self)
        self.dur = self.b * BATT + .1
        for h in self.hands.hand + self.hands.fore:
            h.show(False)
        for a in [self.client] + self.crowd:
            for o, *_ in a.pieces:
                bpy.data.objects.remove(o)
        for o in list(bpy.context.scene.objects):
            if o.name.startswith(('sole', 'lamp')):
                bpy.data.objects.remove(o)
        sole(170, 12, 5)
        lamp(-1, 1.7, -.8, 26, 'FFB878', .4)
        self.gente = [Actor(0, 0, .95, 180, 'Deal', phase=.4, **AMICI[2])]

    def anima(self, t):
        p, lift, die, act, dx = self.cups(1.05 + t * 1.2)
        for i in range(3):
            self.cup[i].set(T(p[i][0], .781, p[i][2]))
        d = dx or tuple(p[die])
        self.die.set(T(d[0], .8015, d[2]))
        self.gente[0].over = {i: (-46 + 9 * m.sin(t * 11 + i * 2.5), -36, (1 - 2 * i) * -12, 0) for i in (0, 1)}


class Lavanderia(Clip):
    centro, far = (-30, 28), 110
    cam_ = ((-24.6, 1.25, 20.2), (-30.4, 2.3, 30), (-25.2, 1.25, 20.4), (-30.4, 2.3, 30))
    fov = 44

    def prepara(self):
        sole(75, 14, 4.4)
        lamp(-30, 2.7, 33, 110, 'CFF0FF', .5)
        self.gente = [Actor(-28.2, .14, 28.3, 150, 'Cross', **AMICI[3])]


class Slot(Clip):
    centro, far, luci = (-31, 40), 40, 10
    cam_ = ((-28.7, 1.35, 39.2), (-34.2, 1.15, 42), (-29.0, 1.35, 39.1), (-34.2, 1.15, 42))
    fov = 42

    def prepara(self):
        sky(**NOTTE)
        lamp(-31.5, 2.7, 40, 70, 'FF8A40', .4), lamp(-34.5, 2.2, 40.5, 120, 'C050FF', .4), lamp(-29, 2.4, 41, 60, 'FF5080', .4)
        for x in (-34.7, -33.4, -32.1, -30.8):
            Prop('SlotMachine', x, .14, 42.05)
        self.gente = [Actor(-34.6, .14, 41.2, 10, 'Use', **AMICI[1]), Actor(-33.3, .14, 41.2, 0, 'Use', phase=2, **AMICI[0]), Actor(-32.0, .14, 41.2, 0, 'Use', phase=3, **AMICI[3])]


class Porto(Clip):
    centro, far = (262, 40), 200
    cam_ = ((231, 3.2, 63), (277, 7, 20), (232.2, 3.2, 62.4), (277, 7, 20))

    def prepara(self):
        sole(250, 10, 4.6)


class Collina(Clip):
    centro, far = (14, 246), 190
    cam_ = ((-1, 2.0, 226), (22, 8.5, 262), (0, 2.0, 226.6), (22, 8.7, 262))

    def prepara(self):
        sole(215, 11, 4.4)
        via(('Car', 'Bus', 'Van'), 2, 231, 9)
        self.gente = [Actor(6.2, .14, 235.2, 40, 'Stand', speed=1.1, **AMICI[1]), Actor(7.1, .14, 235.0, 40, 'Stand', speed=1.1, phase=1, **AMICI[0])]

    def anima(self, t):
        for i, a in enumerate(self.gente):
            a.x, a.z = (6.2, 7.1)[i] + .75 * t, (235.2, 235.0)[i] + .85 * t


class Roulette(Clip):
    centro, far, luci = (293, 252), 40, 18
    cam_ = ((294.2, 5.95, 250.9), (296.4, 5.65, 252.6), (294.5, 5.95, 250.75), (296.4, 5.65, 252.6))
    fov = 42

    def prepara(self):
        sky(**NOTTE)
        cx, cz = 296.6, 252.4
        lamp(cx, 7.6, cz - .4, 230, 'FFC080', .4), lamp(cx - 2.6, 6.8, cz + 2.4, 120, 'FF7040', .4), lamp(cx + 2.4, 6.6, cz + 1.8, 90, 'FF4070', .4)
        self.gente = [Actor(cx, 4.74, cz + 1.05, 180, 'Deal', sex=1, skin=4, hair=3, shade=0, top=0, pants=0, style=12, shoe=2, phase=.2), Actor(cx + 1.75, 4.74, cz + .2, 260, 'Stand', **AMICI[2]), Actor(cx + 1.2, 4.74, cz + 1.4, 215, 'Stand', phase=3, **AMICI[3])]


class Lago(Clip):
    b, centro, far = 2, (180, 130), 330
    luci = 5
    cam_ = ((74, 15, 24), (190, 5, 135), (78, 14, 27), (190, 5, 135))
    fov = 40

    def prepara(self):
        sole(222, 9, 4.8)


class ClubN(Clip):
    centro, far, luci = (253, 246), 40, 12
    cam_ = ((246.0, 1.5, 239.6), (249, 1.35, 244), (246.8, 1.5, 239.5), (249, 1.35, 244))
    fov = 46

    def prepara(self):
        trailer.Club.__init__(self)
        self.dur = self.b * BATT + .1

    def anima(self, t):
        for i, l in enumerate(self.spot):
            l.data.energy = 560 * m.exp(-((t / BATT * 2 - i * .5) % 2) * 1.5) + 60
        for i, a in enumerate(self.cast):
            a.hop = .15 * abs(m.sin(m.pi * t / BATT * 1.5 + (i % 2) * .6))
            a.update(t)
        self.dj.update(t)


class Volanti(Clip):
    centro, far = (0, 40), 130
    cam_ = ((-2.6, .8, 33.5), (.8, 1.35, 46), (-2.3, .8, 33.2), (.8, 1.35, 46))
    fov = 36

    def prepara(self):
        sky(**NOTTE)
        via(('Car', 'Bus', 'Van'), 0, 42, 26)
        self.cars = [Prop('CarPolice') for _ in range(2)]
        self.lam = [(lamp(0, 0, 0, 0, 'FF1A1A', .15), lamp(0, 0, 0, 0, '1A40FF', .15)) for _ in range(2)]
        lamp(-3.4, 2.6, 34, 120, 'FFB070', .5)

    def anima(self, t):
        for i, c in enumerate(self.cars):
            x, z = (1.7, 47 - 7 * t) if i == 0 else (2.0, 56 - 7.6 * t)
            c.set(T(x, 0, z) @ E(0, 180))
            on = (t * 6 + i * .4) % 1 < .5
            for j, l in enumerate(self.lam[i]):
                l.location = to_blender((x + (.45 if j else -.45), 1.95, z))
                l.data.energy = 1100 if on == bool(j) else 0


class Officina(Clip):
    centro, far, luci = (256, 4), 60, 14
    cam_ = ((252.2, 1.15, 12.4), (257.2, 1.0, 6.4), (252.7, 1.15, 12.4), (257.2, 1.0, 6.4))
    fov = 46

    def prepara(self):
        sole(150, 12, 5)
        lamp(256, 3, 9, 160, 'FFC080', .5)
        Prop('CarSport', 257.4, .14, 8.6, 205)
        self.gente = [Actor(255.6, .14, 7.7, 70, 'Use', **AMICI[0])]


class Royal(Clip):
    centro, far = (0, 60), 150
    cam_ = ((-7.6, 1.1, 53), (1.5, 6.2, 80), (-6.9, 1.1, 53.6), (1.5, 6.3, 80))
    fov = 46

    def prepara(self):
        sole(120, 10, 4.6, base=SERA)
        via(('Bus', 'Cypress', 'Van'), -3, 60, 14)


class Ruota(Clip):
    centro, far = (262, 215), 210
    cam_ = ((228, 1.7, 196), (268, 8.5, 228), (229, 1.7, 196.3), (268, 8.7, 228))
    fov = 36

    def prepara(self):
        sole(235, 10, 4.6)


class Salone(Clip):
    centro, far, luci = (293, 252), 40, 24
    cam_ = ((292.4, .8, 243.4), (293, 2.2, 256), (292.6, .8, 244.2), (293, 2.2, 256))
    fov = 50

    def prepara(self):
        trailer.Sala.__init__(self)
        self.dur = self.b * BATT + .1
        for l in bpy.context.scene.objects:
            if l.name.startswith('lamp'):
                l.data.energy *= .55
        for i, a in enumerate(self.boss):
            a.x, a.z, a.yaw, a.speed = 292.2 + i * .62, 247.6 + (i % 2) * .3, 0, 1.0
        self.key.data.energy = 0
        for a in self.cast[:]:
            if a.z < 250 and abs(a.x - 293) < 2.6 or a.z < 245:
                for o, *_ in a.pieces:
                    bpy.data.objects.remove(o)
                self.cast.remove(a)

    def anima(self, t):
        for i, a in enumerate(self.boss):
            a.z = 247.6 + (i % 2) * .3 + 1.1 * t
            a.update(t)
        for a in self.cast:
            a.update(t)


class Soci(Clip):
    """I quattro di spalle davanti al lago, il sole in faccia."""
    b, centro, far = 2, (100, 45), 330
    luci = 4
    cam_ = ((79.2, 1.75, 29.6), (92, 2.3, 46), (79.8, 1.7, 30.3), (92, 2.3, 46))
    fov = 34

    def prepara(self):
        sole(218, 8, 5.2)
        import math
        yaw = math.degrees(math.atan2(12.8, 16.4))
        r, u = (math.cos(math.radians(yaw)), -math.sin(math.radians(yaw))), (math.sin(math.radians(yaw)), math.cos(math.radians(yaw)))
        via(('Tree', 'Bush', 'Pine', 'Rock', 'Lamp', 'Fence', 'Hedge', 'Sign'), 83, 35, 9)
        posti = []
        for i, d in enumerate((-1.35, -.45, .5, 1.4)):
            posti.append((83.4 + r[0] * d + u[0] * (i % 2) * .2, .05, 35.2 + r[1] * d + u[1] * (i % 2) * .2, yaw + (6, -4, 3, -7)[i], 'Stand'))
        self.gente = amici(posti)
        lamp(80.6, 3.4, 30.5, 160, 'FFB27A', 1)


class Insegna(Clip, trailer.Finale):
    b, centro, far = 2, (293, 240), 120
    cam_ = ((284.5, 1.1, 221.5), (293, 8.6, 241), (285.4, 1.1, 222.0), (293, 9.0, 241))
    fov = 50

    def prepara(self):
        trailer.Finale.__init__(self)
        self.dur = self.b * BATT + .1
        sky(**SERA)
        via(('Palm', 'Tree', 'Cypress', 'Pine'), 286, 225, 13)
        for a in self.cast:
            a.yaw, a.z, a.pose = 0, a.z - 4.5, 'Stand'
        for n, *_ in self.rain:
            n.show(False)

    def anima(self, t):
        for i, mt in enumerate(self.on):
            n = mt.node_tree.nodes['Principled BSDF'].inputs
            n['Emission Strength'].default_value = 3.4
            n['Base Color'].default_value = (.5, .28, .05, 1)
        self.glow.data.energy = 900
        for a in self.cast:
            a.nod = -14
            a.update(t)


CLIP = [('01furgone', Furgone), ('02rifugio', Rifugio), ('03vicolo', Vicolo), ('04bicchieri', Bicchieri), ('05lavanderia', Lavanderia), ('06slot', Slot), ('07porto', Porto), ('08collina', Collina), ('09roulette', Roulette), ('10lago', Lago),
        ('11club', ClubN), ('12volanti', Volanti), ('13officina', Officina), ('14royal', Royal), ('15ruota', Ruota), ('16salone', Salone), ('17soci', Soci), ('18insegna', Insegna)]

if __name__ == '__main__':
    blend, out, nome = sys.argv[1:4]
    wide = int(sys.argv[4]) if len(sys.argv) > 4 else 1080
    samples = int(sys.argv[5]) if len(sys.argv) > 5 else 5
    only = [int(q) for q in sys.argv[6].split(',')] if len(sys.argv) > 6 else None
    out = pathlib.Path(out) / nome
    out.mkdir(parents=True, exist_ok=True)
    random.seed(1)
    bpy.ops.wm.open_mainfile(filepath=blend)
    c = dict(CLIP)[nome]()
    engine((wide, wide * 9 // 16), samples)
    for f in only or range(round(c.dur * FPS)):
        path = out / f'{f:04d}.jpg'
        c.frame(f)
        if not path.exists():
            bpy.context.scene.render.filepath = str(path)
            bpy.ops.render.render(write_still=True)
