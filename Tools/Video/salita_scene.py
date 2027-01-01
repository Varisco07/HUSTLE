"""Le inquadrature di "3 cups" (0.39): dal niente alla citta', senza voce, a 24 fotogrammi.

python salita_scene.py citta.blend cartella scena [larghezza] [campioni] [frazioni]
"""
from amici_scene import *
from troupe import S as _scala

FPS = 24
# scena, inizio (secondi). Ogni taglio cade sul battito (120 bpm)
TAGLI = [('selfie', 0), ('coppe', 2.5), ('soldi', 4.5), ('bottega', 6), ('slot', 8), ('sala', 9.5), ('oblo', 11.5), ('limo', 13.5), ('torre', 15.5), ('selfie2', 17.5), ('logo', 20), ('', 21.5)]
RICCO_IO = dict(IO, hair=10, top=17, style=7, neck=7, tone=18, extra=4, shoe=2)     # cilindro, cappotto bianco, pelliccia, catena


def senza_testa(a):
    """Per la soggettiva: via la testa e il collo, restano braccia e petto."""
    for q in a.pieces:
        if q[1] in ('head', 'eyes', 'lids', 'brow0', 'brow1'):
            q[0].hide_render = True


class Ripresa(Z):
    def mosso(self, t, e, v, k=1, roll=0):
        """Camera a mano: respira, non e' un treppiede."""
        d = (.012 * k * m.sin(t * 5.1) + .006 * k * m.sin(t * 11.3), .012 * k * m.sin(t * 6.3 + 1), 0)
        self.cam.look(tuple(a + b for a, b in zip(e, d)), v, self.fov, roll=roll + .8 * k * m.sin(t * 4.3))

    def braccio(self, a, t):
        """La mano destra regge il telefono: finisce fuori campo, vicino all'obiettivo."""
        a.over[0] = (-80 + 1.5 * m.sin(t * 5.1), -6, -16, -8)


class Selfie(Ripresa):
    """Solo, di notte, davanti allo scatolone."""
    fov = 62
    cam_ = ((0, 1, 0), (0, 1, 1))

    def prepara(self):
        self.y = 0
        sky(**NOTTE2)
        neon()
        sgombra()
        libera(0, 7, 10, *AUTO)
        lamp(-.8, 2.0, -1.5, 150, 'FFE0B8', .4), lamp(1.5, 2.6, 1.8, 190, '7FA8FF', .5)
        self.k = self.io(0, 0, 0, 180, 'Stand')
        self.b = Prop('Cartone')
        self.b.set(T(.75, 0, 1.35) @ E(0, 24))
        self.c = [Prop('Bicchiere') for _ in range(3)]

    def anima(self, t):
        k = self.k
        k.over = {1: (-54, -64 - 5 * m.sin(t * 9), -6, 14)}
        self.braccio(k, t)
        k.turn, k.nod, k.brow = 6 + 10 * smooth((t - 1.1) / .2), -3 + 3 * m.sin(t * 6), -.3 + 1.3 * smooth((t - 1.1) / .2)
        k.update(t)
        p = k.bones['elbow1'] @ Vector((0, -.30, .05))
        for i, c in enumerate(self.c):                       # tre bicchieri impilati in mano
            c.set(T(p.x - .05, p.y - .06 + .035 * i, p.z) @ E(8, 20, 6) @ _scala(1.35))
        u = smooth(t / .35)
        self.mosso(t, (-.28, 1.52 - .25 * (1 - u), -1.02), (.07, 1.24, .3), 1.3, 5)






class CoppeS(Ripresa):
    """Soggettiva: le mie mani, la pallina rossa, tre facce che seguono."""
    fov = 66
    cam_ = ((0, 1, 0), (0, 1, 1))

    def prepara(self):
        sky(**GIORNO)
        neon()
        sgombra()
        libera(0, 7, 10, *AUTO)
        self.b = Prop('Cartone')
        bpy.context.view_layer.update()
        self.top = suolo(0, 0, 1.6)
        self.cup, self.p = [Prop('Bicchiere') for _ in range(3)], Prop('PallinaRossa')
        self.k = self.io(0, 0, -.66, 0, 'Stand')
        r = random.Random(15)
        for x, z, q in ((0, .95, dict(size=1, girth=5, nose=1, lid=1, extra=1)), (-.62, 1.05, dict(size=6, girth=1, nose=4, lid=0, style=7, neck=6)), (.64, 1.0, dict(size=2, girth=6, nose=6, lid=1, sex=1))):
            self.metti(x, 0, z, 180, 'Stand', chi=caso(r, **q), phase=x)
        lamp(0, 2.3, -.3, 60, 'FFF0D8', .4)

    def anima(self, t):
        D = .25
        n, u = divmod(min(t, 1.74) / D, 1)
        slot = [0, 1, 2]
        for q in range(int(n)):
            i, j = SCAMBI[q % 6]
            slot[i], slot[j] = slot[j], slot[i]
        X = lambda i: (i - 1) * .185
        xy = {c: (X(i), 0.) for i, c in enumerate(slot)}
        if t < 1.74:
            i, j = SCAMBI[int(n) % 6]
            u = smooth(u)
            z = .11 * m.sin(u * m.pi)
            xy[slot[i]], xy[slot[j]] = (lerp(X(i), X(j), u), z), (lerp(X(j), X(i), u), -z)
        su = max(1 - smooth((t - .02) / .12), 0)
        for c in range(3):
            self.cup[c].set(T(xy[c][0], self.top + (.16 * su if c == 1 else 0), xy[c][1]) @ _scala(1.35))
        self.p.set(T(xy[1][0], self.top, xy[1][1]) @ _scala(1.3))
        self.k.over = {q: (-50 + 12 * m.sin(t * 2 * m.pi / .5 + q * 2.6), -34, (1 - 2 * q) * -4, 0) for q in (0, 1)}
        self.k.lean = 10
        for i, a in enumerate(self.gente[1:]):
            a.nod, a.turn = 20, -(xy[1][0] - a.x * .5) * 70
        self.mosso(t, (.0, 1.62, -.72), (0, .96, .34), .8)

    def frame(self, f):
        Z.frame(self, f)
        senza_testa(self.k)


class SoldiS(Ripresa):
    """Mazzetta in mano, contata davanti alla camera."""
    fov = 58
    cam_ = ((0, 1, 0), (0, 1, 1))

    def prepara(self):
        sky(**GIORNO)
        neon()
        sgombra()
        libera(0, 7, 10, *AUTO)
        self.k = self.io(0, 0, 0, 0, 'Stand')
        self.n = [Prop('Note') for _ in range(16)]
        lamp(-.3, 2.1, .2, 40, 'FFF0D8', .3)
        r = random.Random(3)
        self.metti(-.8, 0, 3.4, 20, 'Stand', speed=1, chi=caso(r)), self.metti(1.1, 0, 4.2, 340, 'Stand', speed=1, chi=caso(r))

    def anima(self, t):
        self.k.over = {0: (-58, -52, 20, -6), 1: (-58 - 7 * m.sin(t * 25), -52, -20, 6)}
        for i, n in enumerate(self.n):
            via = max(0, t - .12 - i * .075)
            v = min(1, via / .28)
            n.set(T(-.10 + .012 * i + .34 * v, 1.13 + .003 * i + .30 * m.sin(v * m.pi * .8) - .1 * v, .52 - .004 * i) @ E(-62 + 90 * v, 16 - i * 2 + 160 * v, (i - 8) * 3.2) @ _scala(1.7))
        for a in self.gente[1:]:
            a.z += .035
        self.mosso(t, (.02, 1.50, .02), (.03, 1.12, .62), .8)

    def frame(self, f):
        Z.frame(self, f)
        senza_testa(self.k)


class Bottega(Ripresa):
    """La lavanderia e' sua: chiave in alto."""
    centro, far, luci = (-30, 26), 90, 34
    fov = 64
    cam_, cam2 = ((-29.2, .75, 21.9), (-29.7, 2.9, 30)), ((-29.5, 1.25, 23.6), (-29.65, 2.2, 30))

    def prepara(self):
        sky(**TRAMONTO)
        lamp(-31.0, 2.9, 24.4, 150, 'FFE0B8', .5), lamp(-26.8, 2.4, 27.6, 90, '60E0FF', .5)
        self.k = self.io(-29.6, .14, 26.6, 178, 'Stand')
        self.c = Prop('Food_key')
        v = [CI @ (o.matrix_world @ Vector(c)) for o, _ in self.c.parts for c in o.bound_box]
        self.sc = .34 / max(max(q[i] for q in v) - min(q[i] for q in v) for i in range(3))

    def anima(self, t):
        u = smooth((t - .25) / .2)
        self.k.over = {1: (-14 - 150 * u, -10, 0, 8), 0: (-14 - 22 * u, -14 - 70 * u, 30 * u, -20 * u - 4)}
        self.k.hop = .10 * abs(m.sin(m.pi * t * 2)) * u
        self.k.brow = u
        self.k.update(t)
        p = self.k.bones['elbow1'] @ Vector((0, -.34, .02))
        self.c.set(T(p.x, p.y + .05, p.z) @ E(0, t * 260) @ _scala(self.sc))


class SlotS(Ripresa):
    """Una fila di slot che sputano monete, di corsa lungo la fila."""
    citta = False
    fov = 62
    cam_, cam2 = ((-1.9, 1.35, -.6), (-.7, 1.15, 1.9)), ((.9, 1.5, -.9), (.3, 1.1, 1.9))

    def prepara(self):
        stanza('Purple', 'Black', 'Parquet', 'NeonPink', w=9)
        lamp(-2.4, 2.9, -.8, 210, 'FFD8A0', .4), lamp(1.6, 2.9, -.8, 210, 'FF6AC0', .4), lamp(3.4, 2.2, .6, 110, '6A8CFF', .4)
        r = random.Random(81)
        for i in range(8):
            Prop('SlotMachine', -3.5 + i, 0, 2.1)
        for x in (-2.5, 1.5, 3.5):
            self.metti(x, 0, 1.25, 0, 'Use', chi=caso(r), phase=x)
        self.c = [(Prop('Coin'), -3.5 + i % 8, r.uniform(-.5, .5), r.uniform(1.2, 3.0), r.uniform(.5, 1.7), r.random()) for i in range(72)]

    def anima(self, t):
        for c, x, dx, up, z, w in self.c:
            h = (t * 1.1 + w) % 1
            c.set(T(x + dx * h, .95 + up * h - 4.9 * h * h, 1.65 - z * h) @ E(h * 800, dx * 600) @ _scala(1.5))


class SalaS(Ripresa):
    """La sala piena, volando sopra i tavoli."""
    citta = False
    fov = 66
    cam_, cam2 = ((-2.6, 2.5, -3.6), (.2, .9, 1.0)), ((1.6, 2.2, -2.5), (.1, .95, 1.2))

    def prepara(self):
        stanza('FeltRed', 'WoodDark', 'Parquet', 'NeonGold', w=11, d=9, h=4)
        for x, c in ((-2.6, 'FFD8A0'), (0, 'FFE0B8'), (2.6, 'FFD8A0')):
            lamp(x, 3.5, .2, 330, c, .4)
        lamp(4.4, 2, 2.5, 120, 'FF5040', .5)
        r = random.Random(33)
        for nome, x, z, dea in (('RouletteTable', -.1, .2, MAX), ('BlackjackTable', -3.3, 1.6, 'croupier'), ('DiceTable', 3.2, 1.4, ZOE), ('PokerTable', 0, 3.2, 'croupiera')):
            Prop(nome, x, 0, z, 0, .8)
            self.metti(x, 0, z + 1.0, 180, 'Deal', chi=dea, phase=x)
            for dx, dz, w in ((-1.45, .1, 75), (1.5, .1, 285), (-.7, -1.15, 10), (.75, -1.15, 350)):
                if abs(x + dx) < 5 and z + dz > -1.4:
                    self.metti(x + dx, 0, z + dz, w, r.choice(('Cheer', 'Cheer', 'Stand', 'Shock')), chi=caso(r), phase=dx + x)
        self.c = [(Prop('Chip'), r.uniform(-4, 4), r.uniform(0, 3.6), r.uniform(-1, 3.5), r.uniform(0, 9)) for _ in range(60)]

    def anima(self, t):
        for i, a in enumerate(self.gente):
            a.hop = .1 * abs(m.sin(m.pi * t * 2 + i)) if a.pose == 'Cheer' else 0
        for c, x, y, z, p in self.c:
            c.set(T(x, (y - 1.5 * t) % 3.6, z) @ E(t * 300 + p * 40, p * 90) @ _scala(2.2))


class Oblo(Ripresa):
    """Dentro la lavatrice: banconote al posto del bucato."""
    citta = False
    fov = 40
    cam_, cam2 = ((.12, .80, -2.15), (0, .74, 0)), ((.0, .74, -1.05), (0, .70, 0))

    def prepara(self):
        stanza('Cream', 'Teal', 'Tiles', None)
        lamp(-.5, 1.7, -1.3, 75, 'FFF0D8', .4), lamp(.7, .8, -1.2, 28, 'BFE8FF', .3)
        R = T(0, 0, .55)
        self.w = [Prop('Washer', x, 0, .55, 0, 1) for x in (-.86, 0, .86)]
        r = random.Random(7)
        self.n = [(Prop('Note'), r.uniform(.02, .145), r.uniform(0, 360), r.uniform(-.03, .03), r.uniform(0, 360), r.uniform(.7, 1.2)) for _ in range(46)]
        self.f = [(Prop('Note'), r.uniform(-.7, .7), r.uniform(.5, 1.6), r.random()) for _ in range(14)]

    def anima(self, t):
        sc = 1 + .006 * m.sin(t * 50)
        self.w[1].set(T(.006 * m.sin(t * 61), 0, .55) @ E(0, 0, .7 * m.sin(t * 43)) @ _scala(sc))
        for n, q, a, dz, g, v in self.n:
            ang = m.radians(a + 400 * t * v)
            q2 = q * (1 + .12 * m.sin(t * 9 + a))
            n.set(T(q2 * m.cos(ang), OBLO_Y + q2 * m.sin(ang), OBLO_Z + dz) @ E(90 + 30 * m.sin(g + t * 7), 0, g + 300 * t * v) @ _scala(1.15))
        for n, x, up, w in self.f:
            h = (t * 1.2 + w) % 1
            n.set(T(x * h, .95 + up * h - 3.2 * h * h, .05 - .7 * h) @ E(h * 500, x * 300, h * 200) @ _scala(1.5))


class Limo(Ripresa):
    """Cilindro, cappotto bianco, scorta. Passo lento."""
    fov = 60
    cam_, cam2 = ((.9, .45, -2.6), (-.1, 1.35, 2)), ((-.35, .6, -1.75), (0, 1.4, 2))

    def prepara(self):
        sky(**NOTTE2)
        neon()
        sgombra()
        libera(0, 9, 14, *AUTO)
        R = T(.1, 0, 5.4) @ E(0, 90)
        Prop('CarLimo').set(R)
        for sx in (-1, 1):
            for zz in (2.05, -2.02):
                Prop('WheelLux').set(R @ T(sx * .82, .36, zz) @ E(0, 0 if sx > 0 else 180) @ _scala(.36) @ Matrix.Scale(1, 4))
        self.k = self.metti(0, 0, 2.4, 180, 'Stand', speed=.9, chi=RICCO_IO, phase=0)
        for s in (-1, 1):
            self.metti(s * 1.0, 0, 3.1, 180, 'Stand', speed=.9, chi=BUTTAFUORI, phase=s * .1)
        lamp(-1.0, 1.9, -.6, 130, 'FFE4C0', .4), lamp(1.9, 2.6, 2.4, 230, 'FFB060', .4), lamp(-2.2, 2.4, 3.6, 200, '8FA8FF', .4)
        r = random.Random(5)
        self.n = [(Prop('Note'), r.uniform(-2, 2), r.uniform(0, 4), r.uniform(-.8, 5), r.uniform(0, 9)) for _ in range(70)]

    def anima(self, t):
        self.k.z = 2.4 - .8 * t
        for a in self.gente[1:]:
            a.z = 3.1 - .8 * t
        self.k.over = {1: (-60, -36 - 34 * abs(m.sin(t * 7)), -34, 14)}
        self.k.nod, self.k.brow = -8, -.5
        for c, x, y, z, p in self.n:
            c.set(T(x + .3 * m.sin(t * 2 + p), (y - 1.4 * t) % 4, z) @ E(t * 170 + p * 40, p * 90, 40 * m.sin(t * 3 + p)) @ _scala(1.7))


class Torre(Ripresa):
    """Dal marciapiede fino in cima al Palace."""
    centro, far, luci = (0, 70), 170, 46
    fov = 66
    cam_, cam2 = ((-3.5, 9.5, 49), (0, 13, 77)), ((.9, 22.6, 70.2), (0, 21.7, 77))

    def prepara(self):
        sky(**NOTTE2)
        neon(2.6)
        self.y = GY + 16.38
        self.k = self.metti(0, self.y, GZ - .4, 180, 'Cheer', chi=RICCO_IO, phase=0)
        lamp(-1.2, self.y + 2.6, GZ - 3.2, 260, 'FFE0B8', .5), lamp(4, self.y + 2, GZ - 5, 180, '7A9CFF', .6)
        r = random.Random(77)
        self.n = [(Prop('Note'), r.uniform(-7, 7), r.uniform(0, 14), r.uniform(-15, 2), r.uniform(1.2, 2.0), r.uniform(0, 9)) for _ in range(130)]

    def anima(self, t):
        self.k.hop = .12 * abs(m.sin(m.pi * t * 2))
        for n, x, y, z, v, p in self.n:
            n.set(T(x + .4 * m.sin(t * 2 + p), 11 + (y - v * t) % 14, 75 + z) @ E(t * 170 + p * 40, p * 90, 40 * m.sin(t * 3 + p)) @ _scala(2.0))


class Selfie2(Ripresa):
    """Selfie sul tetto, la citta' dietro. Poi entra Bruni."""
    centro, far, luci = (0, 50), 190, 40
    fov = 64
    cam_ = ((0, 1, 0), (0, 1, 1))

    def prepara(self):
        sky(**NOTTE2)
        neon(2.6)
        self.y = GY + 16.38
        y = self.y
        self.k = self.metti(0, y, GZ - .5, 0, 'Stand', chi=RICCO_IO, phase=1.1)
        self.b = self.metti(1.2, y, GZ - .95, 0, 'Stand', chi='bruni', phase=2)
        lamp(-.9, y + 2.3, GZ + 1.1, 90, 'FFE4C0', .4), lamp(1.6, y + 2.6, GZ - 2.6, 120, '8FA8FF', .4), lamp(.9, y + 2.0, GZ + .5, 45, 'FFE4C0', .3)
        self.s = [lamp(-1.8, y + 2.2, GZ - 1.2, 0, 'FF2020', .3), lamp(1.9, y + 2.2, GZ - .4, 0, '3050FF', .3)]
        r = random.Random(9)
        self.n = [(Prop('Note'), r.uniform(-2.2, 2.2), r.uniform(0, 4), r.uniform(-4, .2), r.uniform(0, 9)) for _ in range(46)]

    def anima(self, t):
        k, b, y = self.k, self.b, self.y
        u, v = smooth((t - 1.0) / .22), smooth((t - 1.55) / .15)
        k.over = {1: (-150 * (1 - v) - 14, -24, 0, 10)}
        self.braccio(k, t)
        k.turn, k.nod, k.brow = -6 + 34 * v, -4, -.2 + 1.7 * v
        b.x = 1.45 - .94 * u
        b.lean, b.brow, b.nod, b.turn = 0, -.7, 4, -10 * u
        b.over = {0: (-60, -60, 10, -4), 1: (-20, -14, 0, 4)}
        for i, l in enumerate(self.s):
            l.data.energy = 150 * u if (t * 2.6 % 1 < .5) == (i == 0) else 0
        for c, x, h, z, p in self.n:
            c.set(T(x + .3 * m.sin(t * 2 + p), y + (h - 1.2 * t) % 4, GZ + z) @ E(t * 170 + p * 40, p * 90, 40 * m.sin(t * 3 + p)) @ _scala(1.6))
        self.mosso(t, (.30, y + 1.60, GZ + .58), (-.02 + .14 * u, y + 1.30, GZ - .8), 1.2, -5)


OBLO_Y, OBLO_Z = .62, .08
SCENE = dict(selfie=Selfie, coppe=CoppeS, soldi=SoldiS, bottega=Bottega, slot=SlotS, sala=SalaS, oblo=Oblo, limo=Limo, torre=Torre, selfie2=Selfie2)

if __name__ == '__main__':
    blend, out, nome = sys.argv[1:4]
    wide = int(sys.argv[4]) if len(sys.argv) > 4 else 720
    samples = int(sys.argv[5]) if len(sys.argv) > 5 else 6
    i = [n for n, _ in TAGLI].index(nome)
    d = TAGLI[i + 1][1] - TAGLI[i][1]
    only = [float(q) for q in sys.argv[6].split(',')] if len(sys.argv) > 6 else None
    out = pathlib.Path(out) / nome
    out.mkdir(parents=True, exist_ok=True)
    random.seed(1)
    c = SCENE[nome]
    if c.citta:
        bpy.ops.wm.open_mainfile(filepath=blend)
    s = c(d)
    engine((wide, wide * 16 // 9), samples, threads=2, exposure=.55)
    tot = int(d * FPS)
    for f in [int(q * (tot - 1)) for q in only] if only else range(tot):
        path = out / f'{f:04d}.jpg'
        if not path.exists():
            s.frame(f)
            bpy.context.scene.render.filepath = str(path)
            bpy.ops.render.render(write_still=True)
