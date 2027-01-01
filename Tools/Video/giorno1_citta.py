"""Day 1, la parte nel gioco: citta' di giorno, motore in tempo reale (EEVEE di Blender 4.0).

xvfb-run blender -b --factory-startup -P giorno1_citta.py -- citta40.blend cartella scena [larghezza] [campioni] [secondi,secondi | k/n]
La citta' si prepara con shots.py assemble lanciato dallo stesso Blender.
"""
import json, pathlib, sys
ARG = sys.argv[sys.argv.index('--') + 1:]
sys.argv = ['x']
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import bpy
from nuovo import *
from gente import *

FPS = 24
TUTTO = json.loads((pathlib.Path(__file__).parent / 'Voce/giorno1/tempi.json').read_text())
W = {}
for b in TUTTO:
    for p, q in b['parole']:
        W.setdefault((b['n'], p.strip('.,!?').lower()), q)
IO = dict(hair=0, top=14, pants=1, style=0, tone=1, shoe=0, size=2)
MAMMA = dict(sex=1, skin=0, hair=4, shade=3, top=12, cloth=2, style=3, pants=6, tone=12, extra=1, shoe=3, nose=3, skull=2, lid=3, size=4, girth=7)
TAGLI = [('corsa', 0), ('mamma', W['l1', 'before'] - .04), ('editor', 3.70), ('cade', W['l7', 'into'] - .02), ('povero', W['l8', 'he'] - .06), ('banco', W['l8', 'cardboard'] - .22), ('gioco', W['l9', 'guess'] - .2), ('clienti', W['l10', 'then'] - .1), ('guardie', W['l10', 'cops'] - .42), ('illegale', W['l10b', 'then'] - .1), ('fuga', W['l10b', 'illegal'] + .72), ('lavoro', W['mamma', 'get'] - .06), ('', 33.0)]


def molla(t, f=3.0, d=7):
    return 0 if t <= 0 else 1 - m.exp(-d * t) * m.cos(2 * m.pi * f * t)


def passo(t, a, b):
    return smooth((t - a) / (b - a))


def naso_grande(k, v=.62):
    """Lo stesso naso scelto col cursore nell'editor."""
    dove = k.x, k.y, k.z, k.yaw
    k.x = k.y = k.z = k.yaw = 0
    k.update(0)
    o, osso, off, bs = next(x for x in k.pieces if x[0].name.startswith('Head'))
    M_ = C @ k.bones['head'] @ off @ CI @ bs
    Mi = M_.inverted()
    for vx in o.data.vertices:
        p = M_ @ vx.co
        w = smooth((-.150 - p.y) / .03) * smooth((.062 - abs(p.x)) / .02) * smooth((1.325 - p.z) / .03) * smooth((p.z - 1.185) / .02)
        if w > 0:
            d = p - Vector((0, -.150, 1.275))
            vx.co = Mi @ (p + v * w * Vector((d.x * .95, d.y * 2.5 - .004, d.z * .72 - .006)))
    o.data.update()
    k.x, k.y, k.z, k.yaw = dove


def mano(a, i, meta, t, giri=9):
    """Porta la mano su un punto: quattro angoli, minimi quadrati smorzati."""
    meta = Vector(meta)
    sp = a.bones['spine']
    s_ = i * 2 - 1
    q = list(getattr(a, 'ik', {}).get(i, (-40, -50, -s_ * 12, 0)))

    def dove(q):
        arm = sp @ T(SPALLA * s_, 1.12 - HIP, 0) @ E(q[0], q[2], q[3])
        return (arm @ T(0, ELBOW - 1.12, 0) @ E(q[1], 0, 0)) @ Vector((0, -.36, .05))
    rip = (-40, -50, -s_ * 12, s_ * 6)
    for _ in range(giri):
        p = dove(q)
        e = np.array(meta - p)
        J = np.zeros((3, 4))
        for j in range(4):
            z = list(q)
            z[j] += .5
            J[:, j] = np.array(dove(z) - p) / .5
        r = np.array(rip) - np.array(q)
        A_ = J.T @ J + np.eye(4) * 2e-6
        d = np.linalg.solve(A_, J.T @ e + 2e-7 * r)
        q = [x + max(-25, min(25, y)) for x, y in zip(q, d)]
        q[1] = max(-150, min(-3, q[1]))
    a.ik = {**getattr(a, 'ik', {}), i: tuple(q)}
    a.over[i] = tuple(q)


def aggiorna(a, t, mani=None):
    a.update(t)
    if mani:
        for i, p in mani.items():
            mano(a, i, p, t)
        a.update(t)


def schiaccia(a, k, px, pz, y0=0):
    """Schiaccia e allunga tutto il corpo, dai piedi."""
    if abs(k - 1) < 1e-4:
        return
    l = 1 / m.sqrt(max(.05, k))
    M_ = C @ T(px, y0, pz) @ S(l, k, l) @ T(-px, -y0, -pz) @ CI
    for o, *_ in a.pieces:
        o.matrix_world = M_ @ o.matrix_world


# ---- scena comune
def giorno():
    s = bpy.context.scene
    sgombra()
    drop(['CafeSet', 'AsseStiro', 'IroningBoard', 'Clothesline'], 0, 0, 14)
    for o in list(s.objects):
        if o.type == 'LIGHT':
            bpy.data.objects.remove(o)
    cull(0, 10, 135, 0)
    dentro = ('SlotMachine', 'Bar', 'BlackjackTable', 'SalaSepare', 'BaccaratTable', 'RouletteTable', 'PokerTable', 'CrapsTable', 'Sofa', 'Shelf', 'Vending', 'Washer', 'Drum', 'Dryer', 'Chandelier', 'BoxingRing', 'Stool', 'BarStool', 'Cashier', 'Fiches', 'ScaffaleFiches')
    for o in list(s.objects):                                               # la camera guarda sempre verso il palazzo: via gli interni e cio' che sta dietro
        p = CI @ o.location
        if o.instance_type == 'COLLECTION' and (o.name.split('.')[0] in dentro or p.z < -14 and not o.name.startswith(('Mountains', 'Ground', 'Country', 'Meadow'))):
            bpy.data.objects.remove(o)
    sky('2F7FE0', 'D6ECFA', 1.05, sun=(50, 9), power=3.6, tint='FFF0D4')
    neon(1)
    for o in list(s.objects):
        if o.type == 'LIGHT' and o.data.type != 'SUN':
            bpy.data.objects.remove(o)
    for mt in bpy.data.materials:                                           # di giorno finestre e lampioni sono spenti
        if mt.use_nodes:
            for n in mt.node_tree.nodes:
                if n.type == 'BSDF_PRINCIPLED':
                    f = n.inputs.get('Emission Strength')
                    if f and not f.is_linked and f.default_value > .25:
                        f.default_value = .25
    for o in s.objects:
        if o.type == 'LIGHT':
            o.data.shadow_cascade_count, o.data.shadow_cascade_max_distance, o.data.use_contact_shadow, o.data.angle = 4, 60, False, .012
            o.data.shadow_cascade_fade, o.data.shadow_cascade_exponent = .2, .85


def motore(larga, campioni):
    s = bpy.context.scene
    s.render.engine = 'BLENDER_EEVEE'
    e = s.eevee
    e.taa_render_samples, e.use_gtao, e.gtao_distance, e.gtao_factor = campioni, True, .5, 1.2
    e.use_soft_shadows, e.shadow_cascade_size, e.use_shadow_high_bitdepth = True, '2048', True
    e.use_bloom, e.bloom_intensity, e.bloom_threshold = True, .02, 1.0
    s.render.resolution_x, s.render.resolution_y, s.render.resolution_percentage = larga, larga * 16 // 9, 100
    s.render.fps = FPS
    s.view_settings.view_transform, s.view_settings.look, s.view_settings.exposure = 'Standard', 'Medium High Contrast', -.12
    s.render.image_settings.file_format, s.render.image_settings.quality = 'JPEG', 95


FICHE = ('Fiche500', 'Fiche100', 'Fiche25', 'Fiche5', 'Fiche1')
CLIENTI = [dict(RUOLI['gino']), dict(RUOLI['socia_blu']), dict(RUOLI['bruni']), dict(RUOLI['socio_verde']), dict(RUOLI['socio_lungo']), dict(RUOLI['nives'])]


class Scena:
    fov, roll = 50, 0

    def __init__(self, nome):
        self.t0 = dict(TAGLI)[nome]
        giorno()
        self.io = Omino(0, 0, .62, 180, 'Stand', chi=IO, phase=1.1)
        naso_grande(self.io)
        self.cam = Camera()
        self.cam.o.data.clip_start, self.cam.o.data.clip_end = .12, 900
        self.prepara()

    def prepara(self):
        pass

    def occhio(self, e, v, fov, t, mosso=.010):
        """Tenuta a mano: due onde lente e un tremito leggero."""
        d = lambda k: mosso * (m.sin(t * 2.3 + k) + .6 * m.sin(t * 4.1 + k * 2.3) + .25 * m.sin(t * 9.7 + k * 1.7))
        self.cam.look((e[0] + d(0), e[1] + d(1.7), e[2] + d(3.1)), (v[0] + .6 * d(5), v[1] + .6 * d(4.2), v[2]), fov, roll=self.roll + d(2) * 40)

    # il banchetto
    def banchetto(self):
        self.box = Prop('Cartone')
        self.top = .7805
        self.cup = [Prop('Cup') for _ in range(3)]
        self.die = Prop('Die')
        for i in range(3):
            self.cup[i].set(T((i - 1) * .2, self.top, -.04))
        self.die.set(T(0, self.top + .03, -.2))

    def bicchieri(self, x, alza=(0, 0, 0), dado=None, z=-.04, zz=(0, 0, 0)):
        for i in range(3):
            self.cup[i].set(T(x[i], self.top + alza[i], z + zz[i]) @ E(-38 * min(1, alza[i] / .14), 0, 0))
        if dado is None:
            self.die.set(T(0, -3, 0))
        else:
            self.die.set(T(dado, self.top + .024, z) @ E(0, 24, 0))


def sbirro(x, z, yaw, **k):
    return Omino(x, 0, z, yaw, 'Stand', chi=k.pop('chi', 'poliziotto'), **k)


class Corsa(Scena):
    """Scappa verso di noi con le fiches che volano, due guardie dietro."""
    V, Z0 = 4.3, 9.0

    def prepara(self):
        self.g = [sbirro(-.75, 0, 180, phase=.7), sbirro(.95, 0, 180, chi='poliziotta', phase=2.4)]
        r = random.Random(5)
        self.pila = [(Prop(r.choice(FICHE)), T(r.gauss(0, .13), 0.90 + min(.24, abs(r.gauss(0, .09))), -.33 + r.gauss(0, .07)) @ E(r.uniform(-50, 50), r.uniform(0, 360), r.uniform(-50, 50)) @ S(1.9)) for _ in range(90 if type(self) is Corsa else 0)]
        self.f = [(Prop(r.choice(FICHE)), r.choice((-1, 1)) * r.uniform(.45, .9), r.uniform(0, 1), r.uniform(-1.0, 1.0), r.uniform(1.6, 3.2), r.uniform(0, 360), r.uniform(500, 1100)) for _ in range(46)]

    def anima(self, t):
        k = self.io
        z = self.Z0 - self.V * t
        k.x, k.z, k.yaw, k.speed, k.phase = .12 * m.sin(t * 3), z, 180 + 4 * m.sin(t * 5), 3.5, .3
        sg = passo(t, .55, .8) - passo(t, 1.15, 1.35)
        k.turn, k.nod, k.brow, k.lean = -75 * sg, -6, 1, 4
        bal = .035 * abs(m.sin(t * 16.5))
        aggiorna(k, t, {0: (k.x + .15, .84 + bal, z - .36), 1: (k.x - .15, .84 + bal, z - .36)})      # un abbraccio di fiches
        for p, q in self.pila:
            p.set(T(k.x, bal, z) @ q)
        for i, g in enumerate(self.g):
            g.z, g.speed, g.brow, g.lean = z + 2.1 + .5 * i - .35 * t, 3.5, -1, 8
            g.over = {1 - i: (-95 - 12 * m.sin(t * 15 + i), -20, 0, 0)}
            g.update(t + i * .4)
        for p, dx, w, vx, vy, g0, gv in self.f:
            h = (t * 1.25 + w) % 1
            if h > t * 1.25 + .35:
                h = h * .5
            p.set(T(k.x + dx * .7 + m.copysign(abs(vx), dx) * h * .9, 1.2 + vy * h * .9 - 4.2 * h * h, z - .25 + (1.9 * h * self.V * .25 if vx > .1 or type(self) is not Corsa else -1.5 * h)) @ E(g0 + gv * h, g0 * 2, gv * h * .6) @ S(2.3))
        self.occhio((.28 * m.sin(t * 2.0), .95 + .07 * abs(m.sin(t * 9.5)), z - 2.15 + .25 * t), (k.x * .5, 1.12, z + .4), 62, t, .02)


class Mamma(Scena):
    """La predica."""
    def prepara(self):
        self.m = Omino(.42, 0, .25, 212, 'Stand', chi=MAMMA, phase=.5)
        self.io.x, self.io.z, self.io.yaw = -.46, .30, 150

    def anima(self, t):
        k, q = self.io, self.m
        q.lean, q.nod, q.brow, q.turn = 15 + 2.5 * m.sin(t * 9), 5 * m.sin(t * 17), -1, 5 * m.sin(t * 6)
        q.hop = .025 * abs(m.sin(t * 12))
        q.over = {0: (-96 + 17 * m.sin(t * 19), -40 + 12 * m.sin(t * 19 + 1), 30, -4), 1: (18, -98, -62, 34)}
        aggiorna(q, t, {0: (-.06 + .03 * m.sin(t * 19 + 1), 1.13 + .09 * m.sin(t * 19), -.18)})
        k.lean, k.nod, k.brow, k.turn = -9 - 3 * passo(t, .2, .5), 20, 1, -18 + 46 * passo(t, 1.0, 1.25)
        k.over = {0: (-6, -12, 0, -5), 1: (-6, -12, 0, 5)}
        k.update(t)
        u = t / 2
        self.occhio((.02 - .1 * u, 1.36, -2.45 + .45 * u), (-.05, 1.10, .25), 51, t)


class Cade(Scena):
    """Dal cielo, sul selciato."""
    def anima(self, t):
        k, a = self.io, .42
        k.x, k.z, k.yaw = 0, .4, 180
        h = max(0, 1 - (t / a) ** 2) * 4.2 if t < a else 0
        q = t - a
        k.hop = h
        k.brow, k.nod = 1, -10 if t < a else 10 * m.exp(-5 * q)
        if t < a:
            k.over = {i: (-160 + 26 * m.sin(t * 30 + i * 2), -20, 0, (i * 2 - 1) * 20) for i in (0, 1)}
        else:
            z = m.exp(-5 * q)
            k.over = {i: (-20 * z, -14 - 20 * z, 0, (i * 2 - 1) * (8 + 62 * z)) for i in (0, 1)}
        k.update(t)
        sq = 1.12 if t < a else 1 - .52 * m.exp(-8.5 * q) * m.cos(2 * m.pi * 3.1 * q)
        schiaccia(k, sq, 0, .4)
        sc = .05 * m.exp(-9 * q) * m.sin(q * 70) if q > 0 else 0
        self.occhio((.45, .62 + sc, -2.7), (0, .95 + sc, .5), 54, t)


class Povero(Scena):
    """Guarda il casino' in fondo al viale, poi noi."""
    def anima(self, t):
        k = self.io
        u = passo(t, .62, .95)
        k.x, k.z, k.yaw = .14, 0, lerp(8, 190, u)
        k.hop = .05 * m.sin(m.pi * min(1, max(0, (t - .62) / .33)))
        k.brow, k.nod, k.turn = lerp(.4, 1, u), lerp(-14, 9, u), 0
        sp = passo(t, 1.0, 1.25)
        k.over = {i: (-34 * sp, -14 - 52 * sp, (i * 2 - 1) * 30 * sp, (i * 2 - 1) * (7 + 20 * sp)) for i in (0, 1)}
        k.update(t)
        self.occhio((-.28, 1.18, -2.1 - .15 * t), (.05, 1.42, 2), 58, t)


class Banco(Scena):
    """Scatola, tre bicchieri, un dado: ognuno cade sulla sua parola."""
    def prepara(self):
        self.banchetto()

    def anima(self, t):
        g = lambda p, a=0: t + self.t0 - W['l8', p] + .06 - a
        b = molla(g('box', .28), 3.2, 8)
        sq = max(.001, b)
        self.box.set(T(0, 0, 0) @ S(1, sq, 1))
        k = self.io
        for i in range(3):
            e = g('cups', .22 - i * .09)
            giu = max(0, 1 - e / .13)
            z = 1 - .4 * m.exp(-10 * max(0, e - .13)) * m.cos(34 * max(0, e - .13)) if e > .13 else 1.15
            self.cup[i].set(T((i - 1) * .2, self.top + 1.1 * giu, -.04) @ S(2 - z, z, 2 - z) if e > 0 else T(0, -3, 0))
        e = g('die', .1)
        h = .9 * max(0, 1 - (e / .16) ** 2) if e < .16 else .11 * abs(m.sin((e - .16) * 13)) * m.exp(-5 * (e - .16))
        self.die.set(T(-.1 + .1 * min(1, max(0, e) * 2), self.top + .03 + h, -.23) @ E(520 * max(0, .55 - e), 24 + 300 * max(0, .55 - e), 0) @ S(1.5) if e > 0 else T(0, -3, 0))
        su = molla(g('box', .28), 3, 7)
        k.hop = .10 * m.exp(-5 * max(0, g('box', .28))) * abs(m.sin(13 * max(0, g('box', .28))))
        k.nod, k.brow, k.lean = 16, .6 + .4 * passo(t, .3, .5), 6
        k.turn = 8 * m.sin(t * 3)
        k.update(t)
        ce = molla(g('die', -.1), 2.5, 7)
        aggiorna(k, t, {0: (.36, self.top + .04 + .25 * max(0, 1 - su), .17), 1: (-.36, self.top + .04 + .25 * max(0, 1 - su), .17)})
        u = passo(t, .3, 2.0)
        self.occhio((.55 - .5 * u, 1.62 - .05 * u, -2.0 + .55 * u), (0, .98, .15), 50, t)


# scambi dei bicchieri: (inizio, durata, posto, posto)
SCAMBI = [(0, .24, 0, 1), (.24, .22, 1, 2), (.46, .20, 0, 2), (.66, .18, 0, 1)]


def giro_bicchieri(t, scambi):
    """Posizione di ogni bicchiere; i due che si scambiano passano uno davanti e uno dietro."""
    posto, x, z, mossi = [0, 1, 2], [0.] * 3, [0.] * 3, ()
    P_ = (-.22, 0, .22)
    for a, d, p, q in scambi:
        i, j = posto.index(p), posto.index(q)
        u = min(1, max(0, (t - a) / d))
        if 0 < u < 1:
            v = smooth(u)
            for n_ in range(3):
                x[n_], z[n_] = P_[posto[n_]], 0
            x[i], x[j] = lerp(P_[p], P_[q], v), lerp(P_[q], P_[p], v)
            z[i], z[j] = .11 * m.sin(m.pi * v), -.11 * m.sin(m.pi * v)
            return x, z, (i, j)
        if u >= 1:
            posto[i], posto[j] = q, p
    return [P_[p] for p in posto], [0.] * 3, ()


class Gioco(Scena):
    """Il gioco visto da chi punta: mescola, vinci; rimescola, perdi."""
    def prepara(self):
        self.banchetto()
        self.soldi = [(Prop('Fiche5'), i) for i in range(4)]

    def anima(self, t):
        k = self.io
        g = lambda p: t + self.t0 - W['l9', p]
        q1 = .12
        a = t - q1
        x, z, m1 = giro_bicchieri(a, SCAMBI[:3])
        alza, dado = [0, 0, 0], None
        tv, tw = W['l9', 'win'] - self.t0, W['l9', 'wrong'] - self.t0
        te = W['l9', 'eat'] - self.t0
        vince = passo(t, tv - .16, tv - .02) - passo(t, tv + .26, tv + .36)
        scopre = passo(t, tw + .0, tw + .14)
        if t < tw - .5 + .0 or vince > 0:
            pass
        alza[1] = .17 * vince
        if t > tv + .36:                                                   # seconda mano, piu' veloce
            x2, z2, m2 = giro_bicchieri(t - tv - .36, [(b * .62, d * .62, p, q) for b, d, p, q in SCAMBI])
            base_ = {round(v, 2): i for i, v in enumerate(x)}
            x, z, m1 = x2, z2, m2
        alza[0] = .17 * scopre
        dado = x[1] if vince > 0 or t < q1 else None
        self.bicchieri(x, alza, dado, zz=z)
        for p, i in self.soldi:
            h = passo(t, te - .25 + i * .04, te + .05 + i * .04)
            p.set(T(lerp(-.12 + .02 * (i % 2), .12, h), self.top + .012 * i + .22 * m.sin(m.pi * h), lerp(-.30, .28, h)) @ E(0, 30 * i + 300 * h, 0) @ S(1.5 * (1 - .98 * passo(h, .92, 1))))
        # le mani stanno sui bicchieri che si muovono
        io = {}
        ordine = sorted(range(3), key=lambda n_: -x[n_])
        att = m1 if m1 else (1, 1) if vince > .02 else (0, 0) if scopre > .02 else (ordine[0], ordine[2])
        att = sorted(set(att), key=lambda n_: -x[n_])
        for mano_, n_ in zip((0, 1), att):
            if len(att) == 1:
                mano_ = 0 if x[n_] > 0 else 1
            io[mano_] = (x[n_], self.top + .13 + alza[n_], -.02 + z[n_])
        if len(att) == 1:
            altra = 1 - (0 if x[att[0]] > 0 else 1)
            io[altra] = (.33 * (1 - 2 * altra), self.top + .05, .12)
        if t > te - .3:
            io[0] = (lerp(io.get(0, (.3, 1, 0))[0], .17, passo(t, te - .3, te)), self.top + .09 + .1 * passo(t, te, te + .25), lerp(-.1, .2, passo(t, te - .2, te + .1)))
        pr = getattr(self, 'pr', None) or io
        f = .55                                                            # le mani inseguono con un filo di ritardo
        self.pr = {i: tuple(lerp(pr.get(i, io[i])[j], io[i][j], f) for j in range(3)) for i in io}
        fu = passo(t, te - .1, te + .2)
        k.lean, k.nod, k.brow, k.turn = 12 - 5 * fu, 20 * (1 - vince) * (1 - fu) - 3 * vince - 2 * fu, .9 * vince - .5 * fu, 0
        k.hop = .05 * abs(m.sin(t * 16)) * vince
        aggiorna(k, t, self.pr)
        u = passo(t, .1, 2.4)
        self.occhio((.03, 1.52 - .1 * fu, -1.25 - .05 * u + .12 * fu), (0, lerp(.98, 1.16, fu), .22), 56, t)


class Clienti(Scena):
    """Spuntano uno alla volta, tutti urlano."""
    POSTI = ((-.72, -.42, 40), (.74, -.46, 320), (-1.15, .15, 75), (1.2, .1, 285), (-1.0, -1.0, 35), (1.05, -1.05, 325))
    con = 0

    def prepara(self):
        self.banchetto()
        self.c = [Omino(x, 0, z, y, 'Cheer', chi=CLIENTI[i], phase=i * 1.3) for i, (x, z, y) in enumerate(self.POSTI)]
        self.g = [sbirro(-.62, 1.75, 172, phase=.7), sbirro(.66, 1.8, 188, chi='poliziotta', phase=2.4)]

    def folla(self, t, dal):
        for i, a in enumerate(self.c):
            e = t - dal - i * .075
            a.hop = .09 * abs(m.sin(t * 9 + i * 1.7)) if e > .3 else 0
            a.brow = .8
            a.update(t)
            s_ = molla(e, 3.1, 7.5)
            schiaccia(a, max(.001, s_), a.x, a.z)
            if e <= 0:
                for o, *_ in a.pieces:
                    o.hide_render = True

    def io_mescola(self, t):
        x, z, m1 = giro_bicchieri((t * 1.25) % .86, SCAMBI)
        self.bicchieri(x, zz=z)
        att = sorted(m1 or (0, 2), key=lambda n_: -x[n_])
        self.io.lean, self.io.nod = 12, 10
        aggiorna(self.io, t, {i: (x[n_], self.top + .13, -.02 + z[n_]) for i, n_ in enumerate(att)})

    def guardie(self, t, dal):
        for i, a in enumerate(self.g):
            e = t - dal - i * .12
            a.brow, a.lean, a.nod = -1, 6, 4
            a.over = {0: (-28, -86, 62, -10), 1: (-36, -92, -62, 10)}
            a.update(t)
            schiaccia(a, max(.001, molla(e, 3.1, 7.5)), a.x, a.z)
            if e <= 0:
                for o, *_ in a.pieces:
                    o.hide_render = True

    def anima(self, t):
        self.io.brow = .7
        self.io_mescola(t)
        self.folla(t, W['l10', 'added'] - self.t0 + .02)
        self.guardie(t, 99)
        u = passo(t, 0, 1.3)
        self.occhio((.2, 1.72 + .12 * u, -2.55 - .55 * u), (0, 1.05, .2), 56, t)


class Guardie(Clienti):
    """Alle sue spalle."""
    def prepara(self):
        Clienti.prepara(self)
        for a in self.c[4:]:
            a.x = 9

    def anima(self, t):
        q = t + self.t0 - W['l10', 'cops']
        self.io.brow = lerp(.7, 1, passo(q, .2, .3))
        self.io_mescola(min(t, W['l10', 'cops'] - self.t0 + .25))
        self.folla(t, -3)
        self.guardie(t, W['l10', 'cops'] - self.t0 - .04)
        z = passo(q, -.1, .12)
        self.occhio((.05, 1.45, -1.75 + .25 * z), (0, 1.25, .7), 50 - 6 * z, t, .008)


class Illegale(Clienti):
    """Silenzio. Gli occhi vanno a destra, poi a noi."""
    def prepara(self):
        Clienti.prepara(self)
        for a in self.c:
            a.x = 19 + a.x
            a.update(0)

    def anima(self, t):
        k = self.io
        ti = W['l10b', 'illegal'] - self.t0
        u, v = passo(t, .35, .6), passo(t, ti - .05, ti + .1)
        self.bicchieri((-.22, 0, .22))
        k.lean, k.nod, k.brow = 8, 4 - 6 * v, .5 + .5 * v
        k.turn = 24 * u * (1 - v)
        aggiorna(k, .9, {0: (.22, self.top + .13, -.02), 1: (-.22, self.top + .13, -.02)})
        for i, a in enumerate(self.g):
            a.x = (-.45, .47)[i]
            a.z = 1.15
        self.guardie(t, -3)
        for i, a in enumerate(self.g):
            pass
        z = t / 2.2
        self.occhio((0, 1.36, -1.5 + .62 * z + .12 * v), (0, 1.27, .5), 42 - 8 * z, t, .006)


class Fuga(Corsa):
    """Via, col banchetto in braccio."""
    def prepara(self):
        Corsa.prepara(self)
        self.box = Prop('Cartone')
        self.cup = [Prop('Cup') for _ in range(3)]

    def anima(self, t):
        Corsa.anima(self, t)
        k = self.io
        k.turn, k.nod = 0, -4
        z = k.z
        k.over = {i: (-168 + 5 * m.sin(t * 16 + i), -16, 0, (i * 2 - 1) * 14) for i in (0, 1)}
        k.update(t)
        b = .05 * abs(m.sin(t * 16.5))
        self.box.set(T(k.x, 2.52 + b, z) @ E(180 + 6 * m.sin(t * 8), 0, 7 * m.sin(t * 11)) @ S(.85))
        for i, c in enumerate(self.cup):
            h = (t * .9 + i * .3) % 1
            c.set(T(k.x + (i - 1) * .5 * (1 + h), 1.9 + 1.2 * h - 3.4 * h * h, z + .4 + 2.4 * h) @ E(700 * h, 90 * i, 400 * h))
        self.occhio((.5 * m.sin(t * 1.6 + .6), .72, z - 2.9 + .28 * t), (k.x * .5, 1.38, z + .4), 64, t, .022)


class Lavoro(Scena):
    """La mamma riempie lo schermo."""
    def prepara(self):
        self.m = Omino(0, 0, .3, 180, 'Stand', chi=MAMMA, phase=.5)
        self.io.x = 9

    def anima(self, t):
        q = self.m
        self.io.update(t)
        u = molla(t, 2.6, 8)
        q.lean, q.nod, q.brow, q.turn = 16 * u, 7 * m.sin(t * 20), -1, 6 * m.sin(t * 11)
        q.over = {0: (-126 + 16 * m.sin(t * 24), -38, 20, -8), 1: (16, -98, -62, 34)}
        q.hop = .03 * abs(m.sin(t * 14))
        q.update(t)
        sc = .012 * m.exp(-2.5 * t)
        self.occhio((sc * m.sin(t * 60), 1.26 + sc * m.sin(t * 47), -1.25 + .42 * u), (0, 1.27, .5), 50, t)


SCENE = dict(corsa=Corsa, mamma=Mamma, cade=Cade, povero=Povero, banco=Banco, gioco=Gioco, clienti=Clienti, guardie=Guardie, illegale=Illegale, fuga=Fuga, lavoro=Lavoro)

if __name__ == '__main__':
    blend, out, nome = ARG[:3]
    larga, campioni = int(ARG[3]) if len(ARG) > 3 else 1080, int(ARG[4]) if len(ARG) > 4 else 8
    i = [n for n, _ in TAGLI].index(nome)
    f0, f1 = round(TAGLI[i][1] * FPS), round(TAGLI[i + 1][1] * FPS)
    ff = list(range(f0, f1))
    if len(ARG) > 5 and '/' in ARG[5]:
        a, b = map(int, ARG[5].split('/'))
        ff = ff[a::b]
    elif len(ARG) > 5:
        ff = [f0 + int(float(q) * (f1 - f0 - 1)) for q in ARG[5].split(',')]
    out = pathlib.Path(out)
    out.mkdir(parents=True, exist_ok=True)
    random.seed(1)
    bpy.ops.wm.open_mainfile(filepath=blend)
    s = SCENE[nome](nome)
    motore(larga, campioni)
    bpy.context.scene.camera = s.cam.o
    for f in range(f0, f1):                                                # anche i saltati si animano: le mani inseguono
        s.anima(f / FPS - TAGLI[i][1])
        if f not in ff or (out / f'{f:04d}.jpg').exists():
            continue
        bpy.context.scene.render.filepath = str(out / f'{f:04d}.jpg')
        bpy.ops.render.render(write_still=True)
        print('FATTO', f, flush=True)
