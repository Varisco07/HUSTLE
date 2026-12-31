"""Le inquadrature di "My uncle's notes" (0.19). Lo zio gelataio si nasconde in tre scene: coppe, molo, chiedi.

python zio_scene.py citta.blend cartella scena [larghezza] [campioni] [fotogrammi]
"""
import json
import storia_scene as Q
from storia_scene import *
from corto import Oggetto

FPS = 24
TEMPI = json.loads((pathlib.Path(__file__).parent / 'Voce/zio/tempi.json').read_text())
BATT = TEMPI['battute']
GIORNO = dict(top='3F93E6', low='FBE9C8', strength=.95, sun=(48, 32), power=3.4, tint='FFE8C4')
TRAMONTO = dict(top='4A4FA8', low='FFA061', strength=.85, sun=(24, -62), power=2.6, tint='FFB070')
SCIARPA = dict(neck=6, tone=13)          # la sciarpa rosa: stessa prima e dopo
RICCO = dict(RUOLI['ottavio'], style=2, hair=7, top=10, pants=0, shoe=1, extra=4)


def tinta_(h, lucido=0):
    surfaces.MATS['X' + h] = (h, None, 1, .2, 0, 0)
    return 'X' + h


def cono():
    g = Mesh('Cono')
    g.lathe((0, 0, 0), [(.004, 0), (.036, .13), (.04, .135), (.036, .14)], tinta_('D79A4E'), 20)
    g.ball((0, .165, 0), (.05, .046, .05), tinta_('9CCB6A'), 20, 14, .06, 2)
    g.ball((.006, .225, 0), (.041, .038, .041), tinta_('A8D676'), 20, 14, .06, 5)
    return Oggetto(g)


def carta(righe, firma=None, corpo=104, alto=.5):
    """Un biglietto scritto a mano: immagine su un foglio un po' curvo."""
    from PIL import Image, ImageDraw, ImageFont
    w, h = 820, 980
    im = Image.new('RGB', (w, h), (243, 230, 200))
    d = ImageDraw.Draw(im)
    for y in range(150, h, 88):
        d.line((40, y, w - 40, y), fill=(206, 200, 190), width=3)
    r = random.Random(len(righe))
    for _ in range(5):
        x, y, q = r.randrange(w), r.randrange(h), r.randrange(20, 70)
        d.ellipse((x - q, y - q, x + q, y + q), outline=(226, 205, 165), width=6)
    f = ImageFont.truetype(str(pathlib.Path(__file__).parent / 'Fonts/Caveat.ttf'), corpo)
    y = h * alto - (len(righe) + (1.2 if firma else 0)) * corpo * .5
    for t in righe:
        d.text((w / 2, y), t, font=f, anchor='mt', fill=(38, 34, 74), stroke_width=1, stroke_fill=(38, 34, 74))
        y += corpo * 1.0
    if firma:
        d.text((w - 90, y + corpo * .3), firma, font=f, anchor='rt', fill=(158, 43, 37), stroke_width=1, stroke_fill=(158, 43, 37))
    bi = bpy.data.images.new('biglietto', w, h)
    bi.pixels = np.dstack([np.asarray(im)[::-1] / 255, np.ones((h, w))]).astype(np.float32).ravel()
    bi.pack()
    mt = bpy.data.materials.new('biglietto')
    mt.use_nodes = True
    n, l = mt.node_tree.nodes, mt.node_tree.links
    tx = n.new('ShaderNodeTexImage')
    tx.image = bi
    b = n['Principled BSDF']
    l.new(tx.outputs[0], b.inputs['Base Color']), l.new(tx.outputs[0], b.inputs['Emission Color'])
    b.inputs['Emission Strength'].default_value, b.inputs['Roughness'].default_value = .16, .9
    nx, vs, fs, uv = 9, [], [], []
    for j in range(2):
        for i in range(nx):
            u = i / (nx - 1)
            vs.append(to_blender(((u - .5) * .42, (j - .5) * .5, .03 * m.sin(u * m.pi) + .008 * m.sin(u * 9 + j))))
    for i in range(nx - 1):
        fs.append((i, i + 1, i + 1 + nx, i + nx))
        uv += [(i / (nx - 1), 0), ((i + 1) / (nx - 1), 0), ((i + 1) / (nx - 1), 1), (i / (nx - 1), 1)]
    me = bpy.data.meshes.new('biglietto')
    me.from_pydata(vs, [], fs)
    lay = me.uv_layers.new()
    for k, c in enumerate(uv):
        lay.data[k].uv = c
    me.materials.append(mt)
    o = bpy.data.objects.new('biglietto', me)
    bpy.context.scene.collection.objects.link(o)
    return Oggetto(o)


def furgone(x, z, r, y=None, omino=None, w=None, posa='Stand'):
    """Il furgone dei gelati con le sue ruote, e lui accanto."""
    y = suolo(x, z, 12) if y is None else y
    R = T(x, y, z) @ E(0, r)
    Prop('Gelati').set(R)
    for sx in (-1, 1):
        for zz in (1.42, -1.5):
            Prop('WheelVan').set(R @ T(sx * .84, .37, zz) @ E(0, 0 if sx > 0 else 180) @ S(1.35, .37, .37))
    if omino:
        return Omino(omino[0], y, omino[1], w, posa, chi='ottavio', phase=1.3)


def libera(x, z, raggio, *nomi):
    for o in list(bpy.context.scene.objects):
        p = CI @ o.matrix_world.translation
        if o.name.split('.')[0].startswith(nomi) and m.hypot(p.x - x, p.z - z) < raggio:
            bpy.data.objects.remove(o)


AUTO = ('Car', 'Bus', 'Van', 'Apetta', 'Pickup', 'Gelati', 'Wheel')


class Ruota:
    """La ruota panoramica gira."""
    def __init__(self):
        ob = list(bpy.context.scene.objects)
        self.rim = [(o, o.matrix_world.copy()) for o in ob if o.name.startswith('FerrisRim')]
        self.cab = [(o, o.matrix_world.copy()) for o in ob if o.name.startswith('FerrisCabin')]
        p = [o.matrix_world.translation for o, _ in self.cab]
        self.c = sum(p, Vector()) / max(1, len(p))
        if len(p) > 3:
            self.ax = (p[0] - self.c).cross(p[len(p) // 4] - self.c).normalized()

    def gira(self, a):
        if len(self.cab) < 4:
            return
        R = Matrix.Translation(self.c) @ Matrix.Rotation(m.radians(a), 4, self.ax) @ Matrix.Translation(-self.c)
        for o, b in self.rim:
            o.matrix_world = R @ b
        for o, b in self.cab:
            q = b.copy()
            q.translation = R @ b.translation
            o.matrix_world = q


class Z(Scena):
    """cam_ -> cam2: la macchina si muove davvero."""
    cam2 = None

    def frame(self, f):
        t = f / FPS
        self.anima(t)
        for a in self.gente:
            a.update(t)
        if self.cam2:
            k = min(1, t / self.dur)
            k = .55 * k + .45 * smooth(k)
            self.cam.look(*[tuple(lerp(a, b, k) for a, b in zip(p, q)) for p, q in zip(self.cam_, self.cam2)], self.fov)

    def regge(self, a, cosa, y=1.18, avanti=.46, tilt=-12, sc=1, giro=180):
        """Foglio tenuto con due mani davanti al petto."""
        a.over = {0: (-46, -52, 14, -4), 1: (-46, -52, -14, 4)}
        cosa.set(T(a.x, a.y + y * a.alto, a.z) @ E(0, a.yaw) @ T(0, 0, avanti) @ E(tilt, giro) @ S(sc))


class Perso(Z):
    citta = False
    fov = 50
    cam_, cam2 = ((.75, 1.75, -2.3), (0, 1.25, .6)), ((.18, 1.5, -1.55), (0, 1.38, .7))

    def prepara(self):
        stanza('FeltRed', 'WoodDark', 'MarbleDark', 'NeonGold', w=8, d=7)
        lamp(0, 3.0, -.3, 260, 'FFD8A0', .4), lamp(.6, 1.5, -1.6, 70, 'FFE4C0', .3), lamp(-2.4, 1.4, 1, 90, '6A8CFF', .4), lamp(2.4, 2, 2.2, 160, 'FF5040', .4)
        Prop('BaccaratTable', 0, 0, -.35, 180, .8)
        self.z = self.metti(0, 0, .75, 180, 'Stand', chi=RICCO, phase=.35)
        self.metti(-.82, 0, 1.5, 168, 'Cross', chi='barone', phase=2)
        r = random.Random(6)
        self.metti(1.25, 0, 1.55, 200, 'Stand', chi=caso(r, sex=1, style=14)), self.metti(2.1, 0, 1.0, 230, 'Stand', chi='croupier')
        self.f = [(Prop('Chip'), r.uniform(-.75, .75), r.uniform(-.35, .25), r.randrange(6), r.uniform(0, .5)) for _ in range(46)]
        self.n = [(Prop('Note'), r.uniform(-1.8, 1.8), r.uniform(0, 3), r.uniform(-.6, 1.6), r.uniform(0, 9)) for _ in range(26)]

    def anima(self, t):
        u = smooth((t - .75) / .18)
        self.z.pose, self.z.brow = ('Shock', 1.4) if u > .5 else ('Stand', .2)
        self.z.turn, self.z.hop = (5 * m.sin(t * 24), .05 * m.sin(m.pi * min(1, (t - .75) / .25))) if u > .5 else (0, 0)
        for c, x, z, n, w in self.f:                 # le fiches scivolano dal Barone
            v = max(0, t - .7 - w * .8)
            c.set(T(x - v * v * 3.2, .82 + .014 * n, z - .2 + v * .35) @ S(1.6))
        for c, x, y, z, p in self.n:
            c.set(T(x + .2 * m.sin(t * 2 + p), (y - .9 * t) % 3, z) @ E(t * 150 + p * 40, p * 90, 40 * m.sin(t * 3 + p)) @ S(1.4))


class Sparito(Z):
    """Il lampione si spegne un attimo: resta solo il cappello."""
    fov = 46
    cam_, cam2 = ((.5, .75, -2.6), (-.1, 1.5, 6)), ((.3, .55, -1.9), (-.05, 1.2, 6))

    def prepara(self):
        sky(**NOTTE)
        neon()
        sgombra()
        libera(0, 8, 9, *AUTO)
        self.l = [lamp(-1.0, 3.4, 1.6, 0, 'FFD8A0', .3), lamp(1.4, 3.0, 5.4, 0, '8FB0FF', .4)]
        self.z = self.metti(0, suolo(0, 2.2, 10), 2.2, 2, 'Stand', speed=1.0, phase=0, chi=dict(RICCO, tool=1))
        self.h = [o for o in self.z.pieces if o[1] == 'head' and o[0].name.startswith('Fedora')]
        self.cap = Prop('Note', s=.01)

    def anima(self, t):
        buio = .62 < t < .82 or .50 < t < .55
        for i, l in enumerate(self.l):
            l.data.energy = 0 if buio else (330, 210)[i]
        self.z.z = 2.2 + 1.0 * min(t, .62)
        self.via = t >= .62

    def frame(self, f):
        Z.frame(self, f)
        if self.via:
            t = f / FPS
            y = suolo(0, 2.9, .3) if False else 0
            for o, bone, off, bs in self.z.pieces:
                hat = o.name.startswith('Fedora')
                o.hide_render = not hat
                if hat:                       # il cappello cade e dondola
                    k = min(1, max(0, (t - .82) / .22))
                    su = lerp(1.0, 0, k * k)
                    o.matrix_world = C @ T(0, su - 1.42, 2.9) @ E(0, 25, 9 * m.exp(-max(0, t - 1.04) * 5) * m.sin(t * 24)) @ CI @ bs


class Grotta(Z):
    centro, far, luci = (0, -44), 50, 12
    fov = 54
    cam_, cam2 = ((1.25, 1.9, -48.9), (-.35, 1.3, -42.5)), ((.95, 1.55, -48.2), (-.4, 1.5, -42.5))

    def prepara(self):
        Q.TanoP.prepara(self)

    def anima(self, t):
        self.t.z = -43.0 - .75 * t
        self.k.hop = .05 * abs(m.sin(t * 16)) if t > 1.2 else 0


class Biglietto(Z):
    fov = 52
    cam_, cam2 = ((.55, 1.75, -3.1), (-.12, 1.1, 3)), ((.3, 1.6, -2.2), (-.12, 1.12, 3))

    def prepara(self):
        sky(**NOTTE)
        neon()
        sgombra()
        lamp(-1.6, 2.8, -1.2, 200, 'FFD8B0', .5), lamp(1.8, 2.6, 2.4, 160, '7FA8FF', .5)
        self.k = self.io(-.35, 0, .1, 14, 'Stand', speed=.7)
        self.n = carta(["Don't look", 'for me.'], '- Uncle', 150)
        self.g = lamp(-.1, 1.2, 1.35, 60, 'FFE08A', .15)

    def anima(self, t):
        self.k.z = -.45 + .55 * min(t, 1.1)
        self.k.speed = .7 if t < 1.1 else 0
        self.k.over = {1: (-14 - 62 * smooth((t - .7) / .4), -14, 0, 4)}
        self.n.set(T(-.12, 1.15 + .04 * m.sin(t * 3), 1.5) @ E(6 * m.sin(t * 2.2), 14 * m.sin(t * 1.8), 7 * m.sin(t * 2.6)) @ S(.95))


class Nota(Z):
    """Sopra la spalla: il biglietto nelle mani."""
    fov = 40
    righe, firma, corpo = [], None, 100
    dove, w, cielo = (0, 0), 0, NOTTE

    def prepara(self):
        sky(**self.cielo)
        self.scena()
        x, z = self.dove
        y = suolo(x, z, 12)
        k = m.radians(self.w)
        P = lambda dx, dy, dz: (x + dx * m.cos(k) + dz * m.sin(k), y + dy, z - dx * m.sin(k) + dz * m.cos(k))
        self.k = self.metti(x, y, z, self.w, 'Stand', chi=IO, phase=1.1)
        self.n = carta(self.righe, self.firma, self.corpo, .42)
        lamp(*P(-.6, 2.2, -.3), 34, 'FFE6C0', .3), lamp(*P(.9, 1.9, .9), 30, 'FFD0A0', .3)
        self.cam_ = (P(.50, 1.72, -.42), P(.07, 1.08, .58))
        self.cam2 = (P(.36, 1.62, -.10), P(.05, 1.07, .58))

    def scena(self):
        sgombra()

    def anima(self, t):
        self.k.nod, self.k.turn = 16, 0
        self.regge(self.k, self.n, 1.20, .60, 24 + 1.5 * m.sin(t * 5), 1.0, 0)


class Nota1(Nota):
    righe, firma, corpo = ["Don't", 'look', 'for me.'], '- Uncle', 165
    dove = (-.35, .1)


class Nota2(Nota):
    righe, firma, corpo = ['People who', 'disappear', 'are never far', 'from home.'], None, 150
    centro, far, luci, cielo = (133, -6), 90, 10, TRAMONTO
    dove, w = (133.2, -9.5), 10


class Nota3(Nota):
    righe, firma, corpo = ["I didn't lose", 'that night.', 'I paid.', 'To buy you time.'], '- Uncle', 142
    centro, far, luci = (194, 74), 90, 46
    dove, w = (192.9, 62.5), 8

    def scena(self):
        libera(193, 62, 14, *AUTO, 'Tree', 'Lamp', 'Cypress')


class Cerca(Z):
    """Travestito da detective, dietro al giornale."""
    fov = 46
    cam_, cam2 = ((.25, 1.35, -1.9), (0, 1.12, .6)), ((.05, 1.3, -1.35), (0, 1.2, .6))

    def prepara(self):
        sky(**GIORNO)
        neon()
        sgombra()
        lamp(-1.2, 2.2, -1.6, 60, 'FFF0D8', .5)
        self.k = self.metti(0, 0, .6, 180, 'Stand', chi=dict(IO, style=15, top=13, tone=0, hair=7, neck=3, extra=2, shoe=1, size=2), phase=1.1)
        self.occhiali = [p[0] for p in self.k.pieces if p[0].name.startswith('Shades')]
        self.g = carta(['THE DAILY', 'BORGO', '', 'KID LOOKS', 'NORMAL'], None, 170)
        r = random.Random(12)
        self.metti(-1.5, 0, 3.6, 200, 'Cross', chi=caso(r)), self.metti(1.35, 0, 4.4, 170, 'Stand', speed=.8, chi=caso(r))

    def anima(self, t):
        giu = smooth((t - .35) / .22)
        self.k.turn = 24 * m.sin(max(0, t - .5) * 6)
        self.k.brow = .8
        self.regge(self.k, self.g, 1.42 - .40 * giu, .48, -6, 1.15)
        self.k.over = {0: (-70 + 22 * giu, -40, 16, -6), 1: (-70 + 22 * giu, -40, -16, 6)}


class CoppeG(Z, Bicchieri):
    """Di giorno. In fondo a sinistra: il furgone (1)."""
    fov = 54
    cam_, cam2 = ((.7, 1.55, -2.7), (.0, 1.05, 1.0)), ((-.15, 1.4, -2.15), (-.05, 1.05, 1.0))

    def prepara(self):
        sky(**GIORNO)
        neon()
        sgombra()
        libera(0, 9, 11, *AUTO)
        b = Prop('Cartone')
        self.tavolo(max((CI @ (o.matrix_world @ Vector(c))).y for o, _ in b.parts for c in o.bound_box))
        lamp(-1.0, 2.4, -1.9, 60, 'FFF0D8', .5)
        self.k = self.io(0, 0, .62, 180, 'Deal')
        r = random.Random(4)
        self.a = [self.metti(1.12, 0, .05, 292, 'Stand', chi=caso(r, size=6, girth=1, nose=4, neck=6), phase=2), self.metti(-1.22, 0, -.1, 66, 'Stand', chi=caso(r, sex=1, style=7, neck=7), phase=5)]
        self.metti(2.1, 0, .5, 260, 'Stand', chi=caso(r), phase=7)
        self.gente.append(furgone(-1.75, 8.4, 78, omino=(.98, 5.6), w=186, posa='Wave'))

    def anima(self, t):
        self.gira(1.05 + t * 1.5)
        self.k.over = {i: (-32 + 9 * m.sin(t * 13 + i * 2.5), -42, (1 - 2 * i) * -14, 0) for i in (0, 1)}
        self.k.lean, self.k.nod, self.k.turn = 6, 2, 8 * m.sin(t * 5)
        for a in self.a:
            a.nod = 16


class RetroG(Z):
    citta = False
    fov = 60
    cam_, cam2 = ((-1.5, 1.35, -3.3), (.2, 1.2, 1.2)), ((.9, 1.9, -3.0), (0, 1.2, 1.2))

    def prepara(self):
        Q.Retro.prepara(self)
        for x, c in ((-1.0, 'socio_verde'), (1.05, 'socia_blu')):
            self.metti(x, 0, 1.75, 180, 'Cheer', chi=c, phase=x)

    anima = Q.Retro.anima


class BruniS(Z):
    """In lavanderia: lei col caffe', lui che sorride con gli occhi."""
    citta = False
    fov = 50
    cam_, cam2 = ((-1.1, 1.5, -2.9), (.05, 1.25, 1)), ((-.35, 1.45, -2.2), (.05, 1.3, 1))

    def prepara(self):
        stanza('Cream', 'Teal', 'Tiles', None, w=6.4)
        lamp(0, 3.2, -.5, 330, 'FFF0D8', .7), lamp(-2.2, 1.6, -2.2, 70, 'FFD8A8', .5)
        self.w = [Prop('Washer', x, 0, 2.95, 0, 1.1) for x in (-2.35, -1.4, -.45, .5, 1.45, 2.4)]
        self.b = self.metti(.5, 0, 1.0, 196, 'Stand', chi='bruni', phase=.4)
        self.k = self.metti(-.62, 0, 1.35, 150, 'Cross', chi=IO, phase=1.1)
        self.c = Prop('Food_coffee')

    def anima(self, t):
        su = .5 + .5 * m.sin(t * 3 - 1)
        self.b.over = {1: (-30 - 14 * su, -88 - 12 * su, -14, 8)}
        self.b.turn, self.k.turn, self.k.brow = 24, -20 + 8 * m.sin(t * 9), 1.0
        self.b.update(t)
        p = self.b.bones['elbow1'] @ Vector((0, -.27, .06))
        self.c.set(T(p.x, p.y - .04, p.z) @ S(.11))


class Rumore(BruniS):
    """La lavatrice salta e sputa monete."""
    fov = 48
    cam_, cam2 = ((.5, 1.05, -1.7), (0, .95, 1.6)), ((.3, 1.15, -1.15), (0, .98, 1.6))

    def prepara(self):
        BruniS.prepara(self)
        self.d = Prop('Washer', 0, 0, 1.35, 0, 1.25)
        self.k.x, self.k.z, self.k.yaw = -.78, 1.15, 168
        self.b.x, self.b.z, self.b.yaw = .86, 1.2, 205
        r = random.Random(27)
        self.m = [(Prop('Coin'), r.uniform(-1, 1), r.uniform(1.4, 3.0), r.uniform(.5, 1.6), r.random()) for _ in range(34)]

    def anima(self, t):
        BruniS.anima(self, t)
        self.k.over = {1: (-62, -10, -22, 8)}
        self.b.turn, self.k.turn, self.k.brow = 38, -8, 1.4
        self.d.set(T(.03 * m.sin(t * 60), .05 * abs(m.sin(t * 31)), 1.35) @ E(0, 0, 3.5 * m.sin(t * 47)) @ S(1.25))
        for c, x, up, z, w in self.m:
            h = (t * 1.1 + w) % 1
            c.show(t * 1.1 + w > .55)
            c.set(T(x * h, .75 + up * h - 4.9 * h * h, 1.0 - z * h) @ E(h * 800, x * 300) @ S(1.3))


class Molo(Z):
    """Tramonto sul lungomare. In fondo: il furgone (2)."""
    centro, far, luci = (133, -4), 120, 12
    fov = 56
    cam_, cam2 = ((134.6, 1.75, -16.6), (133.1, 1.35, -4)), ((134.2, 1.6, -14.6), (133.0, 1.3, -4))

    def prepara(self):
        sky(**TRAMONTO)
        libera(133, -9, 6, 'Lounger', 'Planter', 'Pot', 'Parasol', 'Umbrella', 'Sdraio')
        lamp(131.6, 2.4, -14, 80, 'FFD0A0', .5)
        self.k = self.metti(133.3, .14, -12.0, 4, 'Stand', speed=1.5, chi=IO, phase=0)
        self.n = carta(['People who', 'disappear', 'are never far', 'from home.'], None, 150)
        lamp(133.0, 1.5, -8.6, 30, 'FFE08A', .15)
        self.gente.append(furgone(135.3, 1.5, 80, omino=(134.4, -1.2), w=182, posa='Stand'))

    def anima(self, t):
        self.k.z = -12.6 + 1.35 * t
        self.n.set(T(132.75, 1.2 + .04 * m.sin(t * 3), -8.6) @ E(6 * m.sin(t * 2.2), 14 * m.sin(t * 1.8), 7 * m.sin(t * 2.6)))


class Chiedi(Z):
    """Tutti allargano le braccia. Dietro, con un cono in mano: lui (3)."""
    fov = 50
    cam_, cam2 = ((.5, 1.55, -4.3), (0, 1.25, .4)), ((.0, 1.5, -3.6), (0, 1.28, .4))

    def prepara(self):
        sky(**GIORNO)
        neon()
        sgombra()
        libera(0, 6, 9, *AUTO)
        lamp(-1.6, 2.6, -2.6, 110, 'FFF0D8', .5)
        self.t3 = [self.metti(x, 0, z, 180, 'Stand', chi=k, phase=x * 3) for x, z, k in ((-.86, .3, 'rosa'), (0, .1, 'gino'), (.84, .3, 'nives'))]
        self.o = self.metti(-.56, 0, 2.4, 172, 'Stand', chi='ottavio', phase=1)
        self.c = cono()

    def anima(self, t):
        u = smooth((t - .95) / .2) - .0
        for i, a in enumerate(self.t3):
            a.over = {0: (-24 * u, -14 - 62 * u, -26 * u, -6 - 26 * u), 1: (-24 * u, -14 - 62 * u, 26 * u, 6 + 26 * u)}
            a.hop, a.brow = .03 * m.sin(m.pi * min(1, max(0, (t - .95) / .3))), 1.1 * u
            a.turn = 20 * m.sin(max(0, t - 1.1) * 8 + i) * u
        self.o.over = {1: (-50, -96 - 6 * m.sin(t * 7), -20, 6)}
        self.o.update(t)
        p = self.o.bones['elbow1'] @ Vector((0, -.29, .04))
        self.c.set(T(p.x, p.y - .05, p.z) @ S(1.3))


class Ultimo(Z):
    centro, far, luci = (194, 74), 90, 46
    fov = 66
    cam_, cam2 = ((192.4, 5.75, 57.2), (194.0, 8.0, 80)), ((192.9, 6.1, 59.0), (193.9, 7.9, 80))

    def prepara(self):
        sky(**NOTTE)
        libera(193.5, 66, 11, *AUTO, 'Tree', 'Cypress', 'Lamp')
        lamp(191.4, 8, 60, 260, 'FFD8A8', .5), lamp(197, 8, 66, 240, 'FF7090', .6)
        self.k = self.metti(193.0, 5.14, 61.0, 6, 'Stand', speed=1.4, chi=IO, phase=0)
        self.n = carta(["I didn't lose", 'that night.', 'I paid.'], None, 150)
        lamp(193.7, 6.4, 65.6, 50, 'FFE08A', .15)

    def anima(self, t):
        self.k.z = 60.8 + 1.3 * t
        self.n.set(T(193.9, 6.35 + .04 * m.sin(t * 3), 65.8) @ E(6 * m.sin(t * 2.2), 14 * m.sin(t * 1.8), 7 * m.sin(t * 2.6)) @ S(1.15))


GX_, GZ_ = 195.2, 60.4      # dove sta il furgone nel finale


class Luna(Z):
    """Il luna park al tramonto."""
    centro, far, luci = (200, 54), 120, 40

    def prepara(self):
        sky(**dict(TRAMONTO, strength=.8, sun=(24, 60)))
        libera(194, 61.5, 7.5, *AUTO, 'Tree', 'Cypress', 'Lamp', 'Bench', 'Bin', 'Planter', 'Bush', 'Hydrant')
        self.y = suolo(192.5, 62.5, 12)
        self.r = Ruota()
        self.o = furgone(GX_, GZ_, 40, self.y, omino=(GX_ - 1.75, GZ_ + 1.35), w=300)
        self.o.y = self.y
        self.gente.append(self.o)
        self.c = cono()
        self.monta()

    def monta(self):
        pass

    def mano(self, a, sc=1.25, t=0):
        a.update(t)
        p = a.bones['elbow1'] @ Vector((0, -.29, .04))
        self.c.set(T(p.x, p.y - .05, p.z) @ S(sc))


class Gelato(Luna):
    fov = 60

    def monta(self):
        y = self.y
        self.cam_, self.cam2 = ((188.2, y + 1.2, 66.8), (196, y + 3.6, 58)), ((189.4, y + 1.5, 65.4), (195.2, y + 2.6, 59))
        self.k = self.metti(190.6, y, 63.6, 122, 'Stand', speed=.8, chi=IO, phase=0)
        lamp(190.4, y + 3, 65.4, 170, 'FFD8B0', .5), lamp(193.6, y + 2.6, 63.4, 60, 'FFF0D0', .4)

    def anima(self, t):
        self.r.gira(t * 9)
        self.k.x, self.k.z = 190.4 + .62 * t, 63.7 - .40 * t
        self.k.lean, self.k.nod = 7, 16
        self.c.show(False)
        self.o.pose = 'Wave'


class Cono(Luna):
    """Lui porge il cono al ragazzino."""
    fov = 52

    def monta(self):
        y = self.y
        x, z = self.o.x, self.o.z
        self.k = self.metti(x - .98, y, z + .57, 120, 'Stand', chi=IO, phase=1.1)
        self.cam_, self.cam2 = ((x + .55, y + 1.55, z + 3.1), (x - .5, y + 1.12, z + .3)), ((x + .25, y + 1.45, z + 2.6), (x - .5, y + 1.14, z + .3))
        lamp(x + .2, y + 2.6, z + 2.2, 90, 'FFE0B8', .4), lamp(x - 2, y + 2, z + 1.6, 40, 'FFB070', .4)

    def anima(self, t):
        self.r.gira(20 + t * 9)
        u = smooth((t - .15) / .4)
        self.o.over = {1: (-14 - 62 * u, -20, 0, 4)}
        self.o.nod = 6
        self.k.over = {1: (-14 - 52 * smooth((t - .8) / .3), -30, 0, 4)}
        self.k.brow = .9 * smooth((t - 1.4) / .2)
        self.k.hop = .06 * abs(m.sin(t * 14)) if t > 1.5 else 0
        self.mano(self.o, 1.45, t)


class Dubbio(Luna):
    """Il ragazzino si ferma a meta' leccata."""
    fov = 40

    def monta(self):
        y = self.y
        self.k = self.metti(192.0, y, 63.2, 318, 'Stand', chi=IO, phase=1.1)
        a = m.radians(318)
        P = lambda d, h, s=0: (192.0 + m.sin(a) * d + m.cos(a) * s, y + h, 63.2 + m.cos(a) * d - m.sin(a) * s)
        self.cam_, self.cam2 = (P(1.75, 1.38, .15), P(0, 1.2)), (P(1.05, 1.36, .02), P(0, 1.28))
        lamp(*P(1.3, 2.1, -.8), 48, 'FFE0B8', .4), lamp(*P(-1.2, 2.2, .6), 90, 'FF9050', .4)

    def anima(self, t):
        self.r.gira(45 + t * 9)
        fermo = smooth((t - .75) / .12)
        self.k.over = {1: (-52, -100 + (1 - fermo) * 8 * m.sin(t * 12), -16, 6)}
        self.k.brow, self.k.nod = 1.6 * fermo, 6 - 6 * fermo
        self.k.turn = 62 * smooth((t - 1.25) / .35)
        self.mano(self.k, 1.25, t)


class ZioP(Luna):
    """Lui, di spalle, si gira piano."""
    fov = 40

    def monta(self):
        y, x, z = self.y, self.o.x, self.o.z
        a = m.radians(318)
        P = lambda d, h, s=0: (x + m.sin(a) * d + m.cos(a) * s, y + h, z + m.cos(a) * d - m.sin(a) * s)
        self.cam_, self.cam2 = (P(2.3, 1.42, .2), P(0, 1.22)), (P(1.02, 1.34, .0), P(0, 1.27))
        self.o.yaw = 318
        lamp(*P(1.2, 2.2, -.9), 60, 'FFE4C0', .4), lamp(*P(-.6, 2.4, 1.2), 90, 'FF9050', .4)
        self.c.show(False)

    def anima(self, t):
        self.r.gira(60 + t * 9)
        u = smooth((t - .25) / .5)
        self.o.turn, self.o.nod = 62 * (1 - u), 10 * (1 - u)
        self.o.brow = .9 * smooth((t - .95) / .15)
        self.o.over = {1: (-14 - 96 * smooth((t - .95) / .2), -14 - 96 * smooth((t - .95) / .2), -18, 10)}   # mano al cappello


class FineZ(Luna):
    """Seduti sul marciapiede, due coni, la ruota accesa."""
    fov = 56

    def monta(self):
        y = self.y
        sky(**dict(NOTTE, top='141A5C', low='7A4A86', strength=.95))
        for o in list(bpy.context.scene.objects):
            if o.name.startswith('sole'):
                bpy.data.objects.remove(o)
        g = Mesh('Cassa')
        g.box((191.6, y + .21, 63.3), (1.7, .42, .5), 'Wood', .03)
        g.build(surfaces.blender)
        w = 128
        k = m.radians(w)
        self.o.x, self.o.z, self.o.yaw, self.o.pose, self.o.y = 191.95, 63.25, w, 'Sit', y - .02
        self.k = self.metti(191.2, y - .02, 63.35, w, 'Sit', chi=IO, phase=1.1)
        self.cam_, self.cam2 = ((189.7, y + 1.2, 65.0), (194.4, y + 2.0, 60)), ((188.6, y + 1.6, 66.5), (195.3, y + 3.9, 59))
        lamp(189.8, y + 2.6, 64.2, 120, 'FFC890', .5), lamp(194.0, y + 2.4, 62.6, 150, 'FFB060', .5), lamp(191, y + 1.5, 66, 50, '8FA8FF', .5)
        self.c2 = cono()

    def anima(self, t):
        self.r.gira(80 + t * 11)
        self.o.over = {1: (-52, -92 - 8 * m.sin(t * 5), -16, 6)}
        self.k.over = {1: (-52, -92 - 8 * m.sin(t * 6 + 1), -16, 6)}
        self.o.turn, self.k.turn = -30 * smooth((t - .4) / .4), 34 * smooth((t - .4) / .4)
        self.mano(self.o, 1.3, t)
        self.k.update(t)
        p = self.k.bones['elbow1'] @ Vector((0, -.29, .04))
        self.c2.set(T(p.x, p.y - .05, p.z) @ S(1.3))


SCENE = dict(perso=Perso, sparito=Sparito, grotta=Grotta, biglietto=Biglietto, nota1=Nota1, cerca=Cerca, coppe=CoppeG, retro=RetroG, bruni=BruniS, rumore=Rumore, molo=Molo, nota2=Nota2, chiedi=Chiedi, ultimo=Ultimo, nota3=Nota3,
             gelato=Gelato, cono=Cono, dubbio=Dubbio, zio=ZioP, fine=FineZ)
INIZI = [0] + [b['t'] - .05 for b in BATT[1:]] + [TEMPI['fine']]


def durata(nome):
    i = next(k for k, b in enumerate(BATT) if b['scena'] == nome)
    return INIZI[i + 1] - INIZI[i]


if __name__ == '__main__':
    blend, out, nome = sys.argv[1:4]
    wide = int(sys.argv[4]) if len(sys.argv) > 4 else 720
    samples = int(sys.argv[5]) if len(sys.argv) > 5 else 5
    d = durata(nome)
    only = [min(1, float(q)) for q in sys.argv[6].split(',')] if len(sys.argv) > 6 else None     # frazioni della scena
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
        if path.exists():
            continue
        s.frame(f)
        bpy.context.scene.render.filepath = str(path)
        bpy.ops.render.render(write_still=True)
