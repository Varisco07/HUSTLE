"""Day 2, la parte nel gioco. Omini in un pezzo solo (pelle.py), fiches strette in mano, molle su ogni movimento, 30 fotogrammi al secondo.

xvfb-run blender -b --factory-startup -P giorno2_citta.py -- citta53.blend cartella scena [larghezza] [campioni] [frazioni,frazioni | k/n]
"""
import json, pathlib, sys
ARG = sys.argv[sys.argv.index('--') + 1:]
sys.argv = ['x', '--', 'x', 'x', 'x']
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import bpy
import bmesh
import giorno1_citta as g1
from giorno1_citta import molla, passo, naso_grande, IO, MAMMA
from nuovo import *
from pelle import *

FPS, PASSI = 30, 4
TUTTO = json.loads((pathlib.Path(__file__).parent / 'Voce/giorno2/tempi.json').read_text())
W = {}
for b in TUTTO:
    for p, q in b['parole']:
        W.setdefault((b['n'], p.strip('.,!?').lower()), q)
FINE = 31.3
TAGLI = [('apre', 0), ('calcio', W['l1', 'before'] - .05), ('editor', W['l2', 'yesterday'] - .08), ('saluta', W['l4', 'now'] - .06), ('balla', W['l4', 'dance'] - .22), ('editor2', W['l5', 'next'] - .05),
         ('cadono', W['l6', 'but'] - .05), ('dita', W['l7', 'so'] - .06), ('tavolo', W['l8', 'he'] - .05), ('rosso', W['l9', 'everything'] - .08), ('gira', W['l10', 'please'] - .10), ('nero', W['l10b', 'black'] + .42), ('affitto', W['mamma', 'that'] - .08), ('scappa', W['l11', 'tell'] - .08), ('', FINE)]
FICHE = ('Fiche500', 'Fiche100', 'Fiche25', 'Fiche5')
GIU, SU, AVANTI, DENTRO = (0, -1, 0), (0, 1, 0), (0, 0, -1), None
PILA = ([(30, 62, 44), (32, 62, 44), (34, 62, 44), (38, 64, 44)], (62, 38, 12))
PINZA = ([(6, 12, 6), (5, 12, 6), (6, 13, 6), (8, 15, 8)], (84, 0, -25))


def V3(*a):
    return np.array(a, float)


class Molle:
    """Ogni valore insegue il suo bersaglio con una molla: i gesti partono, superano e si assestano da soli."""
    def __init__(self):
        self.s, self.dt = {}, 1 / 120

    def __call__(self, nome, verso_, f=4., z=.62):
        v = np.asarray(verso_, float)
        if nome not in self.s:
            self.s[nome] = [v.copy(), v * 0]
        x, u = self.s[nome]
        w = 2 * m.pi * f
        u = (u + self.dt * w * w * (v - x)) / (1 + 2 * z * w * self.dt + (w * self.dt) ** 2)
        x = x + self.dt * u
        self.s[nome] = [x, u]
        return x if x.ndim else float(x)


def chiavi(t, *k):
    """Valore fra chiavi (tempo, valore), con partenza e arrivo dolci."""
    if t <= k[0][0]:
        return np.asarray(k[0][1], float) if np.ndim(k[0][1]) else k[0][1]
    for (a, x), (b, y) in zip(k, k[1:]):
        if t <= b:
            u = smooth((t - a) / max(1e-6, b - a))
            return np.asarray(x, float) * (1 - u) + np.asarray(y, float) * u if np.ndim(x) else x + (y - x) * u
    return np.asarray(k[-1][1], float) if np.ndim(k[-1][1]) else k[-1][1]


def orienta(i, dita, palmo):
    return (verso if i else verso_s)(dita, palmo)


class Fiche(Prop):
    def via(self):
        self.set(T(0, -5, 0))


def pila_in_mano(k, i, ff, r=1.38, da=-.40, y=.556):
    """Le fiches stanno nell'incavo della mano, una sull'altra lungo il pollice."""
    M_, s_, n = k.bones[f'mano{i}'], 2 * i - 1, len(ff)
    for j, f in enumerate(ff):
        f.set(M_ @ T(-(.031 + .039 * r) * s_, y - POLSO, (j + da * (n - 1)) * .0101 * r) @ E(90, 17 * (j % 3), 0) @ S(r))


def fiche_in_pinza(k, i, f, r=1.62, giro=0):
    M_, s_ = k.bones[f'mano{i}'], 2 * i - 1
    f.set(M_ @ T(-.062 * s_, .512 - POLSO, .016) @ E(0, 0, 90 * s_) @ E(0, 180 + giro, 0) @ S(r))


def senza_sgabelli(tav):
    """Toglie le isole di mesh davanti al tavolo, dalla parte dei clienti."""
    for o, b_ in tav.parts:
        bm = bmesh.new()
        bm.from_mesh(o.data)
        M_ = CI @ b_
        visti, butta = set(), []
        for v in bm.verts:
            if v in visti:
                continue
            st, c = [v], []
            visti.add(v)
            while st:
                a = st.pop()
                c.append(a)
                for e in a.link_edges:
                    w = e.other_vert(a)
                    if w not in visti:
                        visti.add(w), st.append(w)
            zz = [(M_ @ q.co).z for q in c]
            if (min(zz) + max(zz)) / 2 < -.80 and max(zz) - min(zz) < .6:
                butta += c
        bmesh.ops.delete(bm, geom=butta, context='VERTS')
        bm.to_mesh(o.data)
        bm.free()


class Roulette:
    """Il tavolo del gioco senza sgabelli, col panno stampato e la ruota che gira (misure di RouletteWheel in Felt.cs)."""
    def __init__(self, x, z, scala=.8):
        self.tav = Prop('RouletteTable', own=True)
        senza_sgabelli(self.tav)
        ic = ROOT / 'Assets/Resources/City/Icons'
        self.panno = self._piano('Panno', [(-.36, .9397, -.39), (1.46, .9397, -.39), (1.46, .9397, .39), (-.36, .9397, .39)], [(0, 0), (1, 0), (1, 1), (0, 1)], ic / 'g_panno.png')
        n, r_, y_ = 74, (.02, .25, .262, .335, .41), (.012, .012, .004, .01, .034)
        V_, U_, F_ = [], [], []
        for r, y in zip(r_, y_):
            for j in range(n):
                a = j * 2 * m.pi / n
                V_.append((r * m.sin(a), y, r * m.cos(a)))
                U_.append((.5 + .5 * r / .416 * m.sin(a), .5 + .5 * r / .416 * m.cos(a)))
        for j in range(len(r_) - 1):
            for i in range(n):
                F_.append((j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i)[::-1])
        self.rot = self._piano('Caselle', V_, U_, ic / 'g_ruota.png', F_)
        self.hub = Prop('RouletteHub')
        bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=12, radius=.019)
        self.ball = bpy.context.object
        for p in self.ball.data.polygons:
            p.use_smooth = True
        self.ball.data.materials.append(grana('F7F4EC', 'liscio'))
        self.x, self.z, self.sc = x, z, scala
        self.su(0)

    def _piano(self, nome, P, uv, img, F=None):
        me = bpy.data.meshes.new(nome)
        me.from_pydata([tuple(C @ Vector(p)) for p in P], [], F or [(0, 1, 2, 3)])
        u = me.uv_layers.new(name='UVMap')
        for l_ in me.loops:
            u.data[l_.index].uv = uv[l_.vertex_index]
        mt = bpy.data.materials.new(nome)
        mt.use_nodes = True
        tx = mt.node_tree.nodes.new('ShaderNodeTexImage')
        tx.image = bpy.data.images.load(str(img))
        b_ = mt.node_tree.nodes['Principled BSDF']
        mt.node_tree.links.new(tx.outputs[0], b_.inputs['Base Color'])
        b_.inputs['Roughness'].default_value = .85 if nome == 'Panno' else .35
        me.materials.append(mt)
        o = bpy.data.objects.new(nome, me)
        bpy.context.scene.collection.objects.link(o)
        return o

    def su(self, h, schiac=1., storto=0.):
        self.M = T(self.x, h, self.z) @ E(0, 0, storto) @ S(self.sc / m.sqrt(schiac), self.sc * schiac, self.sc / m.sqrt(schiac))
        self.tav.set(self.M)
        self.panno.matrix_world = C @ self.M @ CI
        self.ruota(getattr(self, 'ang', 0), *getattr(self, 'pal', (0, .338, .026)))

    def ruota(self, ang, a, r, y):
        self.ang, self.pal = ang, (a, r, y)
        q = self.M @ T(-1, 1, 0)
        self.rot.matrix_world = C @ q @ E(0, ang, 0) @ CI
        self.hub.set(q @ E(0, ang, 0) @ T(0, .012, 0))
        self.ball.matrix_world = C @ q @ T(r * m.sin(m.radians(a)), y + .012, r * m.cos(m.radians(a))) @ CI

    def punto(self, x, z, y=0.):
        return np.array(self.M @ Vector((x, .9397, z))) + V3(0, y, 0)


RUOTA = [0, 32, 15, 19, 4, 21, 2, 25, 17, 34, 6, 27, 13, 36, 11, 30, 8, 23, 10, 5, 24, 16, 33, 1, 20, 14, 31, 9, 22, 18, 29, 7, 28, 12, 35, 3, 26]
VIVI = []


class Scena:
    fov, mosso, fuoco, apertura, raggio = 50, .008, None, 0, 26
    tavolo = False
    fondo, chi_io = (1800, 2400), IO

    def __init__(self, nome):
        self.t0, self.ml, self.nome = dict(TAGLI)[nome], Molle(), nome
        g1.giorno()
        self.prima = set(bpy.data.objects)
        self.cam = Camera()
        d = self.cam.o.data
        d.clip_start, d.clip_end = .06, 900
        self.io = Pelle(0, 0, .92, 180, 'Stand', chi=self.chi_io, phase=1.1)
        naso_grande(self.io)
        if self.tavolo:
            self.r = Roulette(-.28, 0)
        self.prepara()

    def prepara(self):
        pass

    def w(self, b_, p):
        return W[b_, p] - self.t0

    def occhio(self, e, v, fov, t, mosso=None, f=3.2, z=.9, fuoco=None):
        """Operatore a mano: la camera insegue con una molla, piu' un'onda lenta."""
        mo = self.mosso if mosso is None else mosso
        e, v, fov = self.ml('ce', e, f, z), self.ml('cv', v, f, z), self.ml('cf', fov, f, z)
        d = lambda k: mo * (m.sin(t * 1.9 + k) + .5 * m.sin(t * 3.7 + k * 2.3))
        urto = self.ml('urto', 0., 9, .18)
        self.cam.look((e[0] + d(0), e[1] + d(1.7) + urto, e[2] + d(3.1)), (v[0] + .6 * d(5), v[1] + .6 * d(4.2) + urto * .7, v[2]), fov, roll=d(2) * 30 + urto * 20)
        q = self.cam.o.data.dof
        q.use_dof = self.apertura > 0
        if q.use_dof:
            q.focus_distance = self.ml('fuoco', np.linalg.norm(np.asarray(fuoco if fuoco is not None else v) - e), 3, 1)
            q.aperture_fstop = self.apertura

    def colpo(self, forza):
        """Botta alla camera."""
        x, u = self.ml.s.get('urto', [np.array(0.), np.array(0.)])
        self.ml.s['urto'] = [x, u - forza]

    def una_volta(self, nome, t, quando):
        if t >= quando and nome not in self.ml.s:
            self.ml.s[nome] = [np.array(0.), np.array(0.)]
            return True
        return False

    def corpo(self, k, t, piega=0., testa=(0, 0), fronte=0., sguardo=(0, 0), f=3.6, z=.6, bac=(0, 0, 0), chi='io', piedi=True):
        """Busto, testa, occhi e peso sulle gambe, tutto con inerzia; i piedi restano piantati."""
        q = lambda n, v, f_=f, z_=z: self.ml(chi + n, v, f_, z_)
        k.lean, k.nod, k.turn = q('pi', piega), q('no', testa[0], f * 1.15), q('tu', testa[1], f * 1.15)
        k.brow = q('br', fronte, 6, .8)
        k.sguardo = tuple(q('sg', sguardo, 9, 1.))
        k.bacino = tuple(q('ba', bac, f, z))
        if piedi and not k.piedi:
            c_, s_ = m.cos(m.radians(k.yaw)), m.sin(m.radians(k.yaw))
            k.piedi = {i: (k.x + c_ * .135 * (2 * i - 1) * k.largo, 0, k.z - s_ * .135 * (2 * i - 1), 9) for i in (0, 1)}

    def mano(self, k, i, p, dita=None, palmo=None, f=5., z=.66, presa=None, chi='io', polo=None):
        """La mano va a p con una molla; l'orientamento segue un po' in ritardo, come un polso vero."""
        d = dict(p=self.ml(f'{chi}p{i}', p, f, z))
        if dita is not None:
            a, b_ = self.ml(f'{chi}d{i}', np.asarray(dita, float) / np.linalg.norm(dita), f * .8, z), self.ml(f'{chi}l{i}', np.asarray(palmo, float) / np.linalg.norm(palmo), f * .8, z)
            d['R'] = orienta(i, a, b_)
        if polo is not None:
            d['polo'] = polo
        k.meta[i] = d
        if presa is not None:
            g, po = PRESE_(presa)
            x = self.ml(f'{chi}g{i}', np.concatenate([np.ravel(g), po]), 7, .8)
            k.dita[i] = ([tuple(x[j * 3:j * 3 + 3]) for j in range(4)], tuple(x[12:15]))

    def anima(self, t):
        pass


def PRESE_(q):
    if isinstance(q, str):
        g = PRESE[q]
        k = min(1, g[0] / 60)
        return [(4, 4, 4) if q == 'indica' and j == 0 else g for j in range(4)], (38 * k, 20 * k, 10 * k)
    return (q[0] if isinstance(q[0][0], (tuple, list)) else [q[0]] * 4), q[1]


class Apre(Scena):
    """Due pile di fiches in pugno: su, giu' sul tavolo, e una verso di noi."""
    fov, tavolo = 50, True

    def prepara(self):
        r = random.Random(4)
        self.p = {i: [Fiche(FICHE[(j // 3 + i) % 4]) for j in range(15)] for i in (0, 1)}
        self.sparse = [(Fiche(r.choice(FICHE)), r.uniform(-.55, .62), r.uniform(-.30, .38), r.uniform(0, 360), r.uniform(.6, 1.2), r.uniform(-9, 9)) for _ in range(46)]

    def anima(self, t):
        k, T_ = self.io, .36
        cas = self.w('l1', 'casino')
        giu = t > T_ - .13
        mostra = smooth((t - cas + .12) / .2)
        self.corpo(k, t, piega=chiavi(t, (0, -7), (T_ - .12, -9), (T_ + .03, 15), (T_ + .5, 7), (cas, 9)), testa=(chiavi(t, (0, -8), (T_, 12), (T_ + .4, 3)), 9 * mostra), fronte=1 if t > T_ + .25 else -.6, f=4.5, bac=(.03 * mostra, -.03 * (T_ < t < T_ + .25), 0))
        for i in (0, 1):
            x = (1 - 2 * i)
            tavolo = V3(.27 * x, .752 + .075, .40)
            su = V3(.34 * x, 1.42, .62)
            p = tavolo if giu else su + V3(0, .04 * t, 0)
            if i == 1:
                p = p * (1 - mostra) + V3(-.31, 1.13 + .035 * m.sin(t * 15), .30) * mostra
            self.mano(k, i, p, (-.35 * x, 0, -1), (-1 * x, 0, -.25), f=6.5 if giu else 5, z=.72, presa=PILA)
        k.update(t)
        for i in (0, 1):
            pila_in_mano(k, i, self.p[i])
        if self.una_volta('botto', t, T_):
            self.colpo(1.0)
        e = t - T_
        for f, x, z, g, v, w in self.sparse:
            h = max(0, v * 1.5 * e - 4.9 * e * e) if e > 0 else 0
            f.set(T(x, .753 + h, z) @ E(w * 40 * h, g + 200 * h, w * 30 * h) @ S(1.25))
        self.occhio((.0, 1.30, -1.55 + .12 * t), (0, 1.13, .6), 52, t)


class Calcio(Scena):
    """La mamma prende la rincorsa e lo spedisce fuori campo."""
    raggio = 26

    def prepara(self):
        self.m = Pelle(-.62, 0, .5, 82, 'Stand', chi=MAMMA, phase=.4)
        self.io.x, self.io.z, self.io.yaw = .09, .5, 108
        r = random.Random(8)
        self.f = [(Fiche(r.choice(FICHE)), r.uniform(1.2, 4.6), r.uniform(1.4, 3.8), r.uniform(-1.3, 1.0), r.uniform(0, 360), r.uniform(-900, 900)) for _ in range(40)]
        self.p = {i: [Fiche(FICHE[(j // 3 + i) % 4]) for j in range(14)] for i in (0, 1)}

    def anima(self, t):
        q, k = self.m, self.io
        T_ = self.w('l1', 'kicks') + .07
        ca = chiavi(t, (0, 0), (T_ - .42, 0), (T_ - .17, -48), (T_ + .01, 96), (T_ + .22, 74), (T_ + .55, 0))
        gi = chiavi(t, (0, 4), (T_ - .42, 4), (T_ - .17, 88), (T_ + .01, 4), (T_ + .22, 30), (T_ + .55, 4))
        self.corpo(q, t, piega=chiavi(t, (0, 4), (T_ - .17, 15), (T_, -24), (T_ + .6, 3)), testa=(chiavi(t, (0, 0), (T_, 16), (T_ + .6, 0)), 0), fronte=-1, chi='ma', bac=(chiavi(t, (0, 0), (T_ - .17, -.05), (T_ + .02, .10), (T_ + .6, 0)), 0, 0))
        fermi = q.piedi
        q.piedi = {0: fermi[0]} if T_ - .42 < t < T_ + .55 else fermi
        q.gambe = {1: (ca, 4, gi, chiavi(t, (T_ - .2, 0), (T_, -30), (T_ + .4, 0)))}
        dopo = smooth((t - T_ - .42) / .22)
        su = smooth((t - T_ + .3) / .2) * (1 - dopo)
        for i in (0, 1):
            d = 2 * i - 1
            # prima i pugni ai fianchi, nel calcio le braccia fanno da bilanciere, poi si spolvera le mani
            fian = V3(q.x - .02, .88, q.z - .30 * d)
            bil = V3(q.x - .12 + .30 * d, 1.20, q.z - .42 * d)
            spo = V3(q.x + .36, 1.08 + .05 * d * m.sin(t * 24), q.z - .035 * d)
            p = fian * (1 - su - dopo) + bil * su + spo * dopo
            self.mano(q, i, p, (.9, .25, 0) if dopo > .5 else (.3, -.4, .9 * d) if su < .5 else (.3, .2, -d), (0, 0, d) if dopo > .5 else (0, -.6, .6 * d) if su < .5 else (0, -1, 0), presa='piatta' if dopo > .5 else 'pugno' if su < .5 else 'piatta', chi='ma', f=6)
        q.update(t)
        e = t - T_
        if e < 0:
            self.corpo(k, t, piega=3, testa=(-3, -22 * smooth((t - .25) / .2)), fronte=.3)
            for i in (0, 1):
                x = 1 - 2 * i
                self.mano(k, i, V3(k.x + .20, 1.02 + .02 * m.sin(t * 6), k.z - .17 * -x), (1, 0, .35 * -x * -1), (0, 0, 1 if i else -1), presa=PILA)
        else:
            k.piedi = {}
            k.x, k.hop = .09 + 3.0 * e + .9 * e * e, 2.5 * e - 2.2 * e * e
            k.cade = -min(150, 330 * e)
            k.lean = -28 * m.exp(-3 * e)
            k.bacino = (0, 0, 0)
            k.nod, k.brow = -25, 1
            k.meta = {}
            k.dita = {0: 'piatta', 1: 'piatta'}
            k.over = {i: (-120 + 35 * m.sin(t * 26 + i * 2.4), -30 - 20 * m.sin(t * 30 + i), 0, (2 * i - 1) * 55) for i in (0, 1)}
            k.gambe = {i: (20 + 40 * m.sin(t * 24 + i * 3.1), 14, 46 + 26 * m.sin(t * 24 + 1 + i * 3), -10) for i in (0, 1)}
        k.update(t)
        for i in (0, 1):
            pila_in_mano(k, i, self.p[i]) if e < 0 else [f.via() for f in self.p[i]]
        for f, vx, vy, vz, g, w in self.f:
            if e < 0:
                f.via()
            else:
                y = 1.0 + vy * e - 4.9 * e * e
                f.set(T(.2 + vx * e, max(.02, y), .45 + vz * e) @ E(g + w * e * (y > .02), g, w * .7 * e * (y > .02)) @ S(1.5))
        if self.una_volta('botto', t, T_):
            self.colpo(1.3)
        se = smooth((t - T_ + .05) / .5)
        self.occhio((-.12 + .06 * se, 1.18, -2.0 - .10 * se), (-.18 + .06 * se, 1.02, .5), 55, t, f=3.5)


class Saluta(Scena):
    """Il saluto: braccio, polso e dita arrivano uno dopo l'altro."""
    def anima(self, t):
        k = self.io
        v = self.w('l4', 'wave') - .22
        on = smooth(t / .16)
        o = m.sin((t - v) * 2 * m.pi * 2.5)
        self.corpo(k, t, piega=-3, testa=(-3, 5 + 5 * o), fronte=.9, bac=(.02 * o, .012 * abs(o), 0), f=4)
        x = -.40 - .15 * o * on
        self.mano(k, 1, (x, chiavi(t, (0, .9), (.2, 1.5)) + .03 * abs(o), .66), (-.10 - .62 * m.sin((t - v) * 2 * m.pi * 2.5 - .7) * on, 1, -.05), (0, .05, -1), f=7, z=.62, presa='piatta', polo=(-.9, -.6, .1))
        self.mano(k, 0, (.305, .84, .86), (-.6, -.5, -.6), (-1, 0, 0), presa='pugno', polo=(1, .1, .5))
        k.update(t)
        self.occhio((-.17, 1.36, -1.22 + .12 * t), (-.15, 1.28, .9), 50, t)


class Balla(Scena):
    """Il floss, con due guardie dietro. Poi esagera. Poi basta."""
    def prepara(self):
        self.g = [Pelle(-.72, 0, 2.3, 180, 'Stand', chi='poliziotto', phase=.2), Pelle(.76, 0, 2.45, 180, 'Stand', chi='poliziotta', phase=.9)]
        for i, g in enumerate(self.g):
            g.nome = f'g{i}'

    def floss(self, k, t, chi, passo_=.255, amp=1.):
        n = t / passo_
        lato = m.cos(m.pi * n)                                              # da una parte all'altra
        j = int(n + .5) % 3
        av = (1, -1, 1)[j]                                                  # quale braccio passa davanti
        self.corpo(k, t, piega=3, testa=(4, 7 * lato), fronte=.5, bac=(-.085 * lato * amp, -.035 * abs(m.sin(m.pi * n)) - .01, 0), chi=chi, f=7, z=.8)
        k.ruota_ = lato
        for i in (0, 1):
            x = 1 - 2 * i
            davanti = (1 if i else -1) * av > 0
            p = V3(k.x + .45 * lato * amp + .07 * x, .72 + .10 * lato * lato * amp, k.z + (-.27 if davanti else .24))
            self.mano(k, i, p, (.55 * lato, -1, 0), (-x, 0, 0), presa='pugno', chi=chi, f=8, z=.85, polo=(.9 * x, -.2, .3))

    def anima(self, t):
        k = self.io
        T_E, T_S = self.w('l4b', 'he'), self.w('l4b', 'stop') + .04
        if t < T_E:
            self.floss(k, t, 'io')
        elif t < T_S:                                                       # il mulinello, sempre piu' veloce
            e = t - T_E
            a = 2 * m.pi * (1.9 * e + 1.6 * e * e)
            h = .20 * abs(m.sin(a * .75))
            self.corpo(k, t, piega=10 * m.sin(a * .5), testa=(8 * m.sin(a), 16 * m.sin(a * .5)), fronte=1, f=7, bac=(.06 * m.sin(a * .5), 0, 0))
            k.hop = self.ml('salto', h, 12, .9)
            k.piedi = {}
            k.gambe = {i: (28 * max(0, m.sin(a * .75 + i * m.pi)), 10, 62 * max(0, m.sin(a * .75 + i * m.pi)) + 6, 0) for i in (0, 1)}
            for i in (0, 1):
                x = 1 - 2 * i
                b_ = a + i * m.pi
                self.mano(k, i, (k.x + x * (.33 + .06 * m.sin(b_)), 1.15 + k.hop + .34 * m.cos(b_), k.z - .16 - .22 * m.sin(b_)), None, None, presa='piatta', f=10, z=.9)
        else:                                                               # immobile, com'era
            if self.una_volta('fermo', t, T_S):
                self.colpo(.5)
            self.corpo(k, t, piega=2, testa=(3, 0), fronte=0, f=9, z=.8)
            k.hop = self.ml('salto', 0, 9, .8)
            k.gambe = {}
            for i in (0, 1):
                x = 1 - 2 * i
                self.mano(k, i, (k.x + x * .33, 1.42 if i else .96, k.z - .12) if i else (k.x + .40, .93, k.z - .1), (-x * .2, 1, 0) if i else (.7, -.7, 0), (0, 0, -1) if i else (0, -1, -.3), presa='piatta', f=8, z=.8)
        k.update(t)
        for i, g in enumerate(self.g):
            if t < T_S + .10 + .05 * i:
                self.floss(g, t - .03 * i, g.nome, amp=.9)
            else:
                self.corpo(g, t, piega=0, testa=(0, 12 - 24 * i), fronte=-.8, chi=g.nome, f=5)
                for j in (0, 1):
                    self.mano(g, j, (g.x + .33 * (1 - 2 * j), .70, g.z - .05), (0, -1, 0), (-(1 - 2 * j), 0, 0), presa='rilassata', chi=g.nome, f=5)
            g.update(t)
        z = smooth((t - T_S + .02) / .22)
        self.occhio((.12 * (1 - z), 1.02 + .33 * z, -2.15 + 1.35 * z), (0, .98 + .29 * z, 1.0), 53 - 8 * z, t, f=4.5 if z == 0 else 7, z=.85)


class Cadono(Scena):
    """Le mani a coppa, le fiches ci passano attraverso."""
    fov = 46

    def prepara(self):
        r = random.Random(12)
        self.f = [(Fiche(r.choice(FICHE)), -.42 + i * .056, r.choice((-1, 1)) * r.uniform(.05, .17), r.uniform(.38, .54), r.uniform(0, 360), r.uniform(-500, 500), r.uniform(.5, 1)) for i in range(36)]

    def anima(self, t):
        k = self.io
        h = self.w('l6', 'hands')
        guarda = smooth((t - h - .28) / .2)                                 # le mani, poi noi
        self.corpo(k, t, piega=9 - 5 * guarda, testa=(22 - 24 * guarda, 0), fronte=.6 - 1.2 * guarda + .2, sguardo=(0, -.010 * (1 - guarda)), f=4.5)
        sc = .018 * m.sin(t * 21) * (1 - guarda)
        for i in (0, 1):
            x = 1 - 2 * i
            self.mano(k, i, (.085 * x, 1.00 + sc + .02 * i, .46), (-.42 * x, .12, -1), (-.28 * x, 1, 0), presa='coppa', f=6)
        k.update(t)
        for f, a, x, z, g, w, v in self.f:
            e = t - a
            if e < 0:
                f.via()
                continue
            y0 = 2.25
            te = m.sqrt(2 * (y0 - .02) / 9.8)
            if e < te:
                y, q = y0 - 4.9 * e * e, e
            else:                                                           # rimbalza due volte e si ferma piatta
                u, vy, q = e - te, 1.9 * v, te
                x += u * .5 * m.copysign(v, x) * m.exp(-1.5 * u)
                z -= u * .6 * v * m.exp(-1.5 * u)
                d1 = 2 * vy / 9.8
                y = .02 + (vy * u - 4.9 * u * u if u < d1 else max(0, .4 * vy * (u - d1) - 4.9 * (u - d1) ** 2))
                q = te + min(u, d1)
                g = g * 1. if u < d1 else g
            piatto = smooth((e - te) / .5) if e > te else 0
            f.set(T(x, y, z) @ E((g + w * q) * (1 - piatto), g, w * .8 * q * (1 - piatto)) @ S(1.5))
        self.occhio((.05, 1.42, -1.25 + .10 * t + .12 * guarda), (0, 1.02 + .14 * guarda, .7), 50, t)


class Dita(Scena):
    """Primo piano: le dita si aprono una a una, prendono la fiche, la lanciano e la riprendono."""
    apertura, raggio = 1.1, 18

    def prepara(self):
        self.f = Fiche('Fiche100')

    def anima(self, t):
        k = self.io
        d0 = self.w('l7', 'fingers') - .10
        oo = self.w('l7b', 'ooh')
        sm_ = self.w('l7b', 'smooth')
        T_P, T_L, T_R = oo - .30, oo + .02, sm_ - .02                       # prende, lancia, riprende
        self.corpo(k, t, piega=4, testa=(6, -9), fronte=chiavi(t, (0, .2), (d0 + .5, 1), (T_L, 1), (T_R + .1, 1), (T_R + .3, .4)), sguardo=(.006, chiavi(t, (T_L, -.004), (T_L + .25, .012), (T_R, -.004))), f=3)
        g = []
        for j in range(4):
            u = smooth((t - d0 - .075 * j) / .13)
            onda = 26 * max(0, m.sin((t - d0 - .55) * 11 - j * .75)) * (d0 + .5 < t < T_P - .12)
            g.append(V3(82, 92, 48) * (1 - u) + V3(3 + onda, 3 + onda * 1.1, 4 + onda * .5) * u)
        po = V3(46, 30, 20) * (1 - smooth((t - d0 - .32) / .13))
        cop = smooth((t - T_P + .2) / .16)
        g2, p2 = PRESE_(((16, 18, 10), (26, 10, 0)))
        g = [a * (1 - cop) + np.array(b_, float) * cop for a, b_ in zip(g, g2)]
        po = po * (1 - cop) + np.array(p2) * cop
        pin = smooth((t - T_R - .02) / .13)
        g3, p3 = PINZA
        g = [a * (1 - pin) + np.array(b_, float) * pin for a, b_ in zip(g, g3)]
        po = po * (1 - pin) + np.array(p3) * pin
        giu = .05 * (T_L - .11 < t < T_L - .02) - .07 * (T_L - .02 < t < T_L + .09) + .05 * (T_R < t < T_R + .07)
        c, n = cop * (1 - pin), pin
        sale = .34 * (1 - smooth(t / .24))
        p = V3(-.155, 1.25 - giu - sale + .012 * m.sin(t * 30) * (t < d0), .27) * (1 - c) + V3(-.13, 1.12 - giu, .22) * c
        dita = V3(.05, 1, -.05) * (1 - c) + V3(.25, .22, -1) * c
        palmo = V3(.05, 0, -1) * (1 - c) + V3(0, 1, .2) * c
        self.mano(k, 1, p, dita, palmo, f=6.5, z=.7, presa=(g, tuple(po)), polo=(-.8, -.8, .2))
        self.mano(k, 0, (.33, .74, .84), (0, -1, 0), (-1, 0, 0), presa='rilassata')
        k.update(t)
        M_ = k.bones['mano1']
        posa = np.array(M_ @ Vector((-.050, .560 - POLSO, 0)))
        if t < T_P - .22:
            self.f.via()
        elif t < T_P:                                                       # cade nel palmo
            e = T_P - t
            self.f.set(T(posa[0], posa[1] + 9 * e * e + 1.2 * e, posa[2]) @ E(400 * e, 90, 200 * e) @ S(1.75))
        elif t < T_L or T_R <= t and pin < .5:
            self.f.set(M_ @ T(-.046, .560 - POLSO, 0) @ E(0, 0, 90) @ E(0, 200, 0) @ S(1.75))
        elif t < T_R:                                                       # testa o croce
            u = (t - T_L) / (T_R - T_L)
            self.f.set(T(posa[0], posa[1] + .36 * 4 * u * (1 - u), posa[2]) @ E(1440 * u, 0, 0) @ S(1.75))
        else:
            fiche_in_pinza(k, 1, self.f)
        al = .10 * 4 * max(0, (t - T_L) / (T_R - T_L) * (1 - (t - T_L) / (T_R - T_L))) if T_L < t < T_R else 0
        self.occhio((-.075, 1.27 + .4 * al, -.42), (-.085, 1.235 + .6 * al, .30), 46, t, mosso=.003, f=3.5, fuoco=(-.14, 1.2, .24))


class Tavolo(Scena):
    """Guarda il casino' che non si puo' permettere; poi dal cielo arriva la roulette."""
    tavolo = True

    def prepara(self):
        r = random.Random(3)
        self.p = {i: [Fiche(FICHE[(j // 3 + i) % 4]) for j in range(14)] for i in (0, 1)}
        mt = grana('B9AE9C', 'stoffa')
        self.polv = []
        for i in range(26):
            bpy.ops.mesh.primitive_uv_sphere_add(segments=14, ring_count=8, radius=1)
            o = bpy.context.object
            o.data.materials.append(mt)
            for p in o.data.polygons:
                p.use_smooth = True
            a = i / 26 * 2 * m.pi
            self.polv.append((o, m.cos(a) * 1.25 - .1, m.sin(a) * .62, r.uniform(.6, 1.3), r.uniform(.05, .11)))

    def anima(self, t):
        k = self.io
        so, ro = self.w('l8', 'so'), self.w('l8', 'roulette')
        T_ = ro + .22                                                       # tocca terra
        u = smooth((t - so + .06) / .34)
        giro = 8 + 172 * self.ml('giro', u, 4, .75)
        k.yaw = giro
        sosp = smooth((t - self.w('l8', 'afford')) / .25) * (1 - u)
        e = t - T_
        salto = max(0, 1.5 * e - 5.2 * e * e) if e > 0 else 0
        k.piedi = {} if 0 < u < 1 or salto > 0 else k.piedi
        if u >= 1 and not k.piedi and salto <= 0 or u <= 0 and not k.piedi:
            k.piedi = {}
        self.corpo(k, t, piega=17 * sosp + 6 * smooth(e / .3) * (e > .3), testa=(-14 + 34 * sosp if u < .5 else chiavi(t, (so + .3, -4), (T_ - .22, -22), (T_, 14), (T_ + .5, 2)), -38 * smooth((t - .24) / .2) * (1 - smooth((t - self.w('l8', 'afford') - .15) / .2))), fronte=chiavi(t, (so, -.2), (T_ - .2, 1), (T_ + .8, 1)), f=4, piedi=not (0 < u < 1) and salto <= 0)
        k.hop = salto + .05 * m.sin(m.pi * u) * (0 < u < 1)
        c_, s_ = m.cos(m.radians(k.yaw)), m.sin(m.radians(k.yaw))
        for i in (0, 1):
            d = 2 * i - 1
            x = 1 - 2 * i
            fianco = V3(k.x + .31 * d * c_ + .10 * s_, .76 - .04 * sosp, k.z - .31 * d * s_ + .10 * c_)
            su = V3(.36 * x, 1.42, .74)
            giu = V3(.30 * x, .752 + .07, .50)
            p = fianco if t < T_ - .2 else su if t < T_ + .42 else giu
            av = V3(s_, 0, c_)
            la = V3(c_ * d, 0, -s_ * d)
            if t < T_ - .2:                                                 # guarda quanto ha in mano, poi si affloscia
                conta = smooth((t - .22) / .22) * (1 - smooth((t - self.w('l8', 'afford') - .22) / .2)) * i
                p = p * (1 - conta) + V3(k.x - .44, 1.20 + .02 * m.sin(t * 14), k.z + .10) * conta
                self.mano(k, i, p, av - V3(0, .55 * (1 - conta), 0), -la, presa=PILA, f=5)
            else:
                self.mano(k, i, p, (-.35 * x, .5 if t < T_ + .42 else 0, -1), (-x, 0, -.2), presa=PILA, f=6)
        k.update(t)
        for i in (0, 1):
            pila_in_mano(k, i, self.p[i])
        if e < 0:
            h = min(6, 14 * e * e + 2 * abs(e)) if t > ro - .4 else 9
            self.r.su(h, 1.08, 3)
        else:
            self.r.su(.16 * abs(m.sin(e * 11)) * m.exp(-6 * e), 1 - .20 * m.exp(-9 * e) * m.cos(e * 30), 3 * m.exp(-6 * e) * m.cos(e * 22))
        if self.una_volta('botto', t, T_):
            self.colpo(2.2)
        for o, x, z, v, r in self.polv:
            vis = 0 < e < .75
            o.hide_render = not vis
            if vis:
                q = 1 - m.exp(-5 * e)
                s__ = r * (1.0 * min(1, e / .05)) * (1 - smooth((e - .2) / .55)) * 1.6
                o.matrix_world = C @ T(x * (1 + .55 * v * q), .05 + .16 * v * q, z * (1 + .8 * v * q)) @ S(max(.001, s__)) @ CI
        z_ = smooth((t - so) / .4)
        self.occhio((-.22 + .22 * z_, 1.22 + .22 * z_, -1.30 + .22 * smooth(t / 1.4) * (1 - z_) - 1.0 * z_), (.05 - .08 * (1 - z_), 1.20 - .12 * z_, 1.0), 52, t, f=3)


class Rosso(Scena):
    """Tutte le pile spinte sul rosso."""
    tavolo = True

    def prepara(self):
        r = random.Random(6)
        self.pile = [([Fiche(FICHE[(j // 4 + c_) % 4]) for j in range(n)], x, z, [(r.gauss(0, .004), r.gauss(0, .004), r.uniform(0, 360)) for _ in range(n)]) for c_, (x, z, n) in enumerate(((-.20, 0, 12), (-.09, .02, 15), (.02, 0, 17), (.13, .02, 14), (.24, 0, 11), (-.14, .11, 10), (-.03, .12, 13), (.08, .12, 12), (.19, .11, 9)))]

    def anima(self, t):
        k = self.io
        T_ = self.w('l9', 'everything') + .16
        u = smooth((t - T_) / .30)
        sc = 1 - m.exp(-7 * max(0, t - T_ - .10))                            # le pile scivolano ancora da sole
        rx, rz = self.r.punto(.41, -.315)[[0, 2]]
        z0 = .30
        zf = lerp(z0, rz - .02, .42 * u + .58 * sc * (t > T_))
        xf = lerp(0, rx, .3 * u + .7 * sc * (t > T_))
        red = self.w('l9', 'red')
        self.corpo(k, t, piega=chiavi(t, (0, 2), (T_ - .02, -4), (T_ + .26, 30), (red + .1, 27), (red + .5, 12)), testa=(chiavi(t, (0, 12), (T_ + .2, -14), (red, -12), (red + .4, -2)), 0), fronte=chiavi(t, (0, -.4), (red - .1, -.5), (red + .05, 1)), f=4.5)
        for i in (0, 1):
            x = 1 - 2 * i
            ma = lerp(z0 + .20, z0 - .13, u)
            p = V3(.20 * x, .752 + .085, ma) if t < red + .18 else V3(.42 * x, 1.10, .45)
            self.mano(k, i, p, (-.55 * x, .45, -.5) if t < red + .18 else (.5 * x, .8, -.4), (-.25 * x, 0, -1) if t < red + .18 else (-.1 * x, .3, -1), presa='piatta', f=7, z=.8)
        k.update(t)
        ac = self.ml('ac', zf, 14, .5) - zf                                  # le pile si piegano indietro quando partono
        for ff, x, z, q in self.pile:
            for j, (f, (a, b_, g)) in enumerate(zip(ff, q)):
                f.set(T(xf + x * .92 + a, .7525 + j * .0130, zf + z + b_ + ac * 1.6 * (j / 14) ** 1.3) @ E(0, g, 0) @ S(1.28))
        v = smooth((t - T_ + .05) / .5)
        self.occhio((.04, 1.50 - .05 * v, -1.25 - .10 * v), (.03, .95, .35), 53, t, f=3.5)


def sulla_ruota(t, dur, giri0=5.5):
    """Angolo del rotore, della pallina, raggio e quota: corre sul bordo, scende, rimbalza, si ferma sul 17 nero."""
    rot = -(26 * t + 330 * (1 - m.exp(-1.2 * t)) / 1.2)
    u = min(1, t / dur)
    k_ = 1 - (1 - u) ** 2.4
    a = rot + RUOTA.index(17) * 360 / 37 - 360 * giri0 * (1 - k_)
    giu = smooth((u - .55) / .27)
    r = lerp(.475, .338, giu)
    y = lerp(.09, .020, giu) + (.055 * abs(m.sin((u - .70) * 42)) * (1 - u) / .3 if u > .70 else 0)
    return rot, a, r, y


class Gira(Scena):
    """La ruota, la sua faccia, di nuovo la ruota."""
    tavolo, apertura, raggio = True, 1.6, 20

    def prepara(self):
        self.p = [Fiche(FICHE[j // 3 % 4]) for j in range(7)]
        self.cuts = (self.w('l10', 'please') + .36, self.w('l10', 'please') + 1.10)

    def anima(self, t):
        k = self.io
        c1, c2 = self.cuts
        dur = self.w('l10b', 'black') - .12
        tre = .5 * m.sin(t * 52) * .01
        ce = np.array(self.r.M @ Vector((-1, 1, 0)))
        k.x = -.62
        k.via(False)
        k.piedi = {}
        self.corpo(k, t, piega=7, testa=(6 + 3 * m.sin(t * 13), 6), fronte=1, sguardo=(-.008, -.008), f=5, piedi=False)
        for i in (0, 1):                                                    # le mani giunte, le dita intrecciate
            x = 1 - 2 * i
            self.mano(k, i, (k.x + .045 * x + tre, 1.02 + .025 * m.sin(t * 13), .50), (-.16 * x, 1, -.12), (-x, 0, 0), presa=((40, 52, 30), (10, 20, 30)), f=7)
        k.update(t)
        for f in self.p:
            f.via()
        self.r.ruota(*sulla_ruota(t, dur))
        nuovo_ = [q for q in ('taglio1', 'taglio2') if self.una_volta(q, t, dict(taglio1=c1, taglio2=c2)[q])]
        if nuovo_:
            for q in ('ce', 'cv', 'cf', 'fuoco'):
                self.ml.s.pop(q, None)
        if t < c1:
            self.occhio(ce + V3(.10, .30, -.50), ce + V3(.0, -.02, .05), 50, t, fuoco=ce + V3(0, .03, -.2))
        elif t < c2:
            self.occhio((k.x + .02, 1.25, -.42 + .14 * (t - c1)), (k.x, 1.21, .75), 48, t, fuoco=(k.x, 1.25, .62))
        else:
            e = (t - c2) / max(.1, dur - c2)
            a = m.radians(sulla_ruota(max(t, dur), dur)[1])
            pal = ce + V3(.8 * .338 * m.sin(a), .02, .8 * .338 * m.cos(a))
            k.via(True)
            fu = _u(pal - ce)
            self.occhio(ce + fu * (.02 + .05 * smooth(e)) + V3(0, .40 - .06 * smooth(e), 0), ce + (pal - ce) * (.80 + .2 * smooth(e)), 60 - 18 * smooth(e), t, mosso=.003, fuoco=pal)


class Nero(Scena):
    """Silenzio. La fiche gli scivola di mano. Dietro, lentamente, la mamma."""
    tavolo, apertura = True, 1.7

    def prepara(self):
        self.m = Pelle(.36, 0, 1.55, 188, 'Stand', chi=MAMMA, phase=.9)
        self.f = Fiche('Fiche5')

    def anima(self, t):
        k, q = self.io, self.m
        v = smooth((t - .12) / .5)
        self.corpo(k, t, piega=6, testa=(4, 0 + 14 * smooth((t - .95) / .12)), fronte=chiavi(t, (0, 1), (.25, .1)), sguardo=(-.016 * smooth((t - .80) / .08), 0), f=4)
        self.mano(k, 1, (-.15, 1.14, .46), (.05, 1, -.1), (.1, 0, -1), presa=PINZA if t < .34 else 'rilassata', f=5)
        self.mano(k, 0, (.27, .80, .46), (-.2, 0, -1), (0, -1, 0), presa='piatta')
        k.update(t)
        if t < .36:
            fiche_in_pinza(k, 1, self.f)
            self.da = np.array(CI @ self.f.parts[0][0].matrix_world.translation)
        else:
            e = t - .36
            y = self.da[1] - 4.9 * e * e
            if y > .77:
                self.f.set(T(self.da[0], y, self.da[2] - .1 * e) @ E(90 + 300 * e, 0, 0) @ S(1.75))
            else:
                self.f.set(T(self.da[0], .757, self.da[2] - .03) @ E(0, 40, 0) @ S(1.75))
        q.piedi = {}
        self.corpo(q, t, piega=5, testa=(6, -6), fronte=-1, chi='ma', f=3, piedi=False)
        q.hop = -1.05 * (1 - self.ml('sale', v, 4, .9))
        for i in (0, 1):
            self.mano(q, i, (q.x + .36 * (1 - 2 * i), .84 + q.hop, q.z + .02), (-.5 * (1 - 2 * i), -.5, -.3), (-(1 - 2 * i), 0, 0), presa='pugno', chi='ma', polo=(1 - 2 * i, .1, .4))
        q.update(t)
        self.occhio((-.02, 1.34, -.62 + .10 * t), (.03, 1.27, .9), 47, t, mosso=.004, f=2.5, fuoco=(0, 1.3, .72) if t < .75 else (q.x, 1.4, 1.4))


class Affitto(Scena):
    """L'urlo."""
    tavolo = True

    def prepara(self):
        self.m = Pelle(.40, 0, 1.02, 222, 'Stand', chi=MAMMA, phase=.9)
        self.io.x, self.io.yaw = -.20, 186

    def anima(self, t):
        k, q = self.io, self.m
        re = self.w('mamma', 'rent')
        col = [self.w('mamma', x) for x in ('that', 'was', 'the', 'rent')]
        spinta = sum(m.exp(-9 * (t - c)) * (1.6 if i == 3 else .8) for i, c in enumerate(col) if t > c)
        self.corpo(q, t, piega=13 + 9 * spinta, testa=(4 - 9 * spinta, 4), fronte=-1, chi='ma', f=6, z=.5, bac=(-.03 * spinta, .02 * spinta, 0))
        punta = smooth((t - re + .12) / .1)
        self.mano(q, 0, V3(.62, 1.22 + .09 * m.sin(t * 21), .62) * (1 - punta) + V3(.52, 1.55, .60) * punta, (-.1, 1, -.2), (-.4, 0, -1), presa='piatta', chi='ma', f=7, z=.5)
        self.mano(q, 1, V3(.13, .96 + .07 * spinta, .44), (-.45, -.55, -.75), (-.2, -.7, .5), presa='indica', chi='ma', f=7, z=.5)
        q.update(t)
        tr = .012 * m.sin(t * 70) * min(1, spinta)
        self.corpo(k, t, piega=-4, testa=(8, -14 + 8 * spinta), fronte=1, sguardo=(.006, 0), f=6, z=.45, bac=(-.05 - .07 * spinta + tr, -.04 * spinta, 0))
        for i in (0, 1):
            x = 1 - 2 * i
            self.mano(k, i, (k.x + .13 * x - .05 * spinta + tr, 1.12 + .03 * spinta, .55), (-.1 * x, 1, -.1), (-.9 * x, 0, -.5), presa='rilassata', f=7, z=.5)
        k.update(t)
        if self.una_volta('urlo', t, col[0]):
            self.colpo(.7)
        if self.una_volta('urlo2', t, re):
            self.colpo(1.5)
        z = smooth((t - re + .1) / .2)
        self.occhio((.05, 1.30, -1.02 + .20 * z), (.07, 1.25, .9), 54, t, mosso=.006, f=5)


class Scappa(Scena):
    """Via per il corso con le fiches strette al petto; una scarpa rossa arriva dritta in camera."""
    V, Z0, raggio = 4.1, 9.5, 30

    def prepara(self):
        self.m = Pelle(.5, 0, 9, 180, 'Stand', chi=MAMMA, phase=.9)
        self.g = Pelle(-.9, 0, 9, 180, 'Stand', chi='poliziotto', phase=.2)
        r = random.Random(9)
        self.p = {i: [Fiche(FICHE[(j // 3 + i) % 4]) for j in range(15)] for i in (0, 1)}
        self.f = [(Fiche(r.choice(FICHE)), r.uniform(-.3, .3), r.uniform(0, 1), r.uniform(1.1, 2.2), r.uniform(0, 360), r.uniform(400, 900)) for _ in range(20)]
        o = next(q for q, *_ in self.m.pieces if q.name.startswith('Foot'))
        self.sc = o.copy()
        self.sc.data = o.data
        bpy.context.scene.collection.objects.link(self.sc)
        self.scb = base(next(q for q in source('Extras').objects if q.name.split('.')[0] == 'Foot'))

    def corri(self, k, t, chi, v, braccia=True, piega=13, fr=2.55):
        ph = t * 2 * m.pi * fr + k.phase
        su = abs(m.sin(ph + .5))
        k.hop = .075 * su
        self.corpo(k, t, piega=piega + 2.5 * m.sin(2 * ph), testa=(-piega * .6 + 3 * m.sin(2 * ph + .6), k.testa_ if hasattr(k, 'testa_') else 0), fronte=getattr(k, 'fronte_', 1), chi=chi, f=7, z=.7, bac=(.025 * m.sin(ph), 0, 0), piedi=False)
        for i in (0, 1):
            a = ph + i * m.pi
            avanti, al = m.sin(a), max(0, m.cos(a))                           # la gamba torna avanti col ginocchio piegato
            k.gambe[i] = (52 * avanti + 12, 2, 12 + 82 * al * (1 - .25 * avanti) + 16 * max(0, -avanti), -16 * avanti + 12 * al)
        if braccia:
            for i in (0, 1):
                x, a = 1 - 2 * i, ph + (1 - i) * m.pi
                s_ = m.sin(a - .25)
                self.mano(k, i, (k.x + x * (.30 - .07 * max(0, s_)), .98 + k.hop + .17 * s_, k.z - .10 - .27 * s_), (-.15 * x, .25 + .6 * s_, -1), (-x, 0, 0), presa='pugno', chi=chi, f=9, z=.85)
        return ph

    def anima(self, t):
        k, q, g = self.io, self.m, self.g
        z = self.Z0 - self.V * t
        k.x, k.z = .10 * m.sin(t * 2.6), z
        dy = self.w('l11', 'day')
        T_L = dy + .10                                                      # la scarpa parte
        k.testa_ = 30 * (smooth((t - .55) / .18) - smooth((t - 1.0) / .18))
        ph = self.corri(k, t, 'io', self.V, braccia=False, piega=9)
        st = .018 * m.sin(2 * ph)
        for i in (0, 1):                                                    # due pile strette al petto
            x = 1 - 2 * i
            self.mano(k, i, (k.x + .21 * x, 1.0 + k.hop + st, z - .25), (x, 0, -.5), (-.5 * x, 0, -1), presa=PILA, f=10, z=.85, polo=(1.0 * x, -.5, .1))
        k.update(t)
        for i in (0, 1):
            pila_in_mano(k, i, self.p[i])
        q.x, q.z, q.fronte_ = .62 + .05 * m.sin(t * 3), z + 1.45 - .12 * t, -1
        ph = self.corri(q, t, 'ma', self.V, piega=15, fr=2.8)
        lan = chiavi(t, (T_L - .42, 0), (T_L - .15, 1), (T_L + .02, 2), (T_L + .35, 3))
        if t > T_L - .45:
            p = chiavi(lan, (0, (q.x - .28, 1.0, q.z - .1)), (1, (q.x - .30, 1.72, q.z + .22)), (2, (q.x - .18, 1.42, q.z - .44)), (3, (q.x - .1, .95, q.z - .35)))
            self.mano(q, 1, p + V3(0, q.hop, 0), (0, 1, -.3 - .8 * (lan - 1)), (0, -.2, -1), presa='presa' if t < T_L else 'piatta', chi='ma', f=9, z=.8)
        q.update(t)
        g.x, g.z, g.fronte_ = -.75, z + 2.3 - .1 * t, -1
        self.corri(g, t, 'gu', self.V, piega=10, fr=2.45)
        g.update(t)
        e_ = V3(.30 * m.sin(t * 1.3), .98, z - 2.35 + .20 * t)
        for f, x, w, vy, a, gv in self.f:
            h = (t * 1.3 + w) % 1
            f.set(T(k.x + x * (1 + 2 * h), 1.15 + vy * h - 4.0 * h * h, z + .1 + 2.3 * h) @ E(a + gv * h, a * 2, gv * .6 * h) @ S(1.6)) if 1.15 + vy * h - 4.0 * h * h > .03 else f.via()
        self.occhio(e_, (k.x * .6, 1.14, z + .5), 60, t, mosso=.014, f=9, z=1)
        M_ = q.bones['mano1']
        if t < T_L - .45:
            self.sc.hide_render = True
        else:
            self.sc.hide_render = False
            if t < T_L:
                P = M_ @ T(-.05, .52 - POLSO, 0) @ E(0, 90, 90)
                self.via_ = np.array(P.translation)
            else:
                u = (t - T_L) / (FINE - self.t0 - T_L - .02)
                cam = self.ml.s['ce'][0]
                p = self.via_ * (1 - u) + (cam + V3(0, -.0, .10)) * u + V3(0, .42 * 4 * u * (1 - u), 0)
                P = T(*p) @ E(70 - 200 * (1 - u) * 2.2, 20, 0)
            self.sc.matrix_world = C @ P @ S(1.25) @ T(-.02, -.07, -.06) @ CI @ self.scb


SCENE = dict(apre=Apre, calcio=Calcio, saluta=Saluta, balla=Balla, cadono=Cadono, dita=Dita, tavolo=Tavolo, rosso=Rosso, gira=Gira, nero=Nero, affitto=Affitto, scappa=Scappa)


# ---- resa
def luce():
    """Sole caldo di tre quarti e un controluce freddo: i personaggi si staccano dal fondo."""
    s = bpy.context.scene
    for mt in bpy.data.materials:                                           # le foglie hanno una faccia sola: qui si vedono da tutte e due le parti
        if mt.use_nodes and mt.name.split('.')[0].startswith(('Vine', 'Leaf', 'Birchleaf')):
            nd = mt.node_tree.nodes
            b_, o_ = next((n for n in nd if n.type == 'BSDF_PRINCIPLED'), None), next((n for n in nd if n.type == 'OUTPUT_MATERIAL'), None)
            if b_ and o_:
                mt.node_tree.links.new(b_.outputs[0], o_.inputs[0])
    for n, e, col, rot, om in (('Contro', 1.1, 'BFD8FF', (62, 0, 205), False), ('Riempi', .55, 'FFE6CC', (55, 0, -35), False)):
        L = bpy.data.lights.new(n, 'SUN')
        L.energy, L.color, L.use_shadow = e, lineare(col), om
        o = bpy.data.objects.new(n, L)
        o.rotation_euler = [m.radians(x) for x in rot]
        s.collection.objects.link(o)


def motore(larga, campioni):
    g1.motore(larga, campioni)
    s = bpy.context.scene
    s.render.fps = FPS
    e = s.eevee
    e.use_bloom = False
    e.gtao_distance, e.gtao_factor = .35, 1.15
    e.shadow_cascade_size = '2048'
    e.bokeh_max_size = 60
    e.sss_samples = 5
    e.gi_filter_quality, e.gi_cubemap_resolution, e.gi_visibility_resolution = 1, '64', '8'
    s.render.image_settings.quality = 96


def fondale(sc, cams):
    """Cio' che sta lontano si rende una volta sola, piu' largo e piu' pulito, e diventa un fondale; vicino resta tutto vero."""
    s = bpy.context.scene
    e = sum(np.array(c[0]) for c in cams) / len(cams)
    v = sum(np.array(c[1]) for c in cams) / len(cams)
    d = bpy.context.evaluated_depsgraph_get()
    per = {}
    for q in d.object_instances:
        o = q.object
        if o.type != 'MESH':
            continue
        n = (q.parent or o).name
        M_ = CI @ q.matrix_world
        P = np.array([M_ @ Vector(c) for c in o.bound_box])
        a, b_ = P.min(0), P.max(0)
        dist = min(np.linalg.norm(np.maximum(0, np.maximum(a - np.array(c[0]), np.array(c[0]) - b_))) for c in cams)
        per[n] = min(per.get(n, 9e9), dist)
    sempre = ('Mountains', 'Country', 'Tunnel', 'Forest', 'Meadow', 'Hill', 'Cloud')
    lontani, vicini = [], []
    nuovi = set(bpy.data.objects) - sc.prima
    for o in s.objects:
        if o in nuovi or o.type not in ('MESH', 'EMPTY') or o.hide_render:
            continue
        (lontani if o.name.startswith(sempre) or per.get(o.name, 0) > sc.raggio else vicini).append(o)
    nn = [o for o in nuovi if o.type in ('MESH', 'EMPTY')]
    st = {o: o.hide_render for o in nn + vicini}
    for o in nn + [q for q in vicini if not q.name.startswith('Ground')]:
        o.hide_render = True
    regia = s.camera
    cam = Camera()
    cam.o.data.clip_start, cam.o.data.clip_end = .1, 900
    fov = min(96, max(c[2] for c in cams) + 2 * max(m.degrees(m.acos(max(-1, min(1, float(np.dot(_u(np.array(c[1]) - c[0]), _u(v - e))))))) for c in cams) + 12)
    cam.look(tuple(e), tuple(v), fov)
    r = s.render
    vecchio = r.resolution_x, r.resolution_y, r.filepath, regia, s.eevee.taa_render_samples
    r.resolution_x, r.resolution_y, s.camera, s.eevee.taa_render_samples = *sc.fondo, cam.o, 10
    r.image_settings.file_format, r.image_settings.color_depth = 'OPEN_EXR', '16'
    f = pathlib.Path(bpy.app.tempdir) / 'fondale.exr'
    r.filepath = str(f)
    bpy.ops.render.render(write_still=True)
    r.resolution_x, r.resolution_y, r.filepath, s.camera, s.eevee.taa_render_samples = vecchio
    r.image_settings.file_format, r.image_settings.quality = 'JPEG', 96
    for o, h in st.items():
        o.hide_render = h
    for o in lontani:
        bpy.data.objects.remove(o)
    D = 75.
    hh = m.tan(m.radians(fov) / 2) * D
    ww = hh * sc.fondo[0] / sc.fondo[1]
    me = bpy.data.meshes.new('fondale')
    M_ = cam.o.matrix_world
    me.from_pydata([tuple(M_ @ Vector(p)) for p in ((-ww, -hh, -D), (ww, -hh, -D), (ww, hh, -D), (-ww, hh, -D))], [], [(0, 1, 2, 3)])
    u = me.uv_layers.new(name='UVMap')
    for l_, q in zip(u.data, ((0, 0), (1, 0), (1, 1), (0, 1))):
        l_.uv = q
    mt = bpy.data.materials.new('fondale')
    mt.use_nodes = True
    nd, ln = mt.node_tree.nodes, mt.node_tree.links
    nd.clear()
    tx, em, ou = nd.new('ShaderNodeTexImage'), nd.new('ShaderNodeEmission'), nd.new('ShaderNodeOutputMaterial')
    tx.image, tx.extension = bpy.data.images.load(str(f)), 'EXTEND'
    ln.new(tx.outputs[0], em.inputs[0]), ln.new(em.outputs[0], ou.inputs[0])
    mt.shadow_method = 'NONE'
    me.materials.append(mt)
    o = bpy.data.objects.new('fondale', me)
    s.collection.objects.link(o)
    print('FONDALE', round(fov), 'lontani', len(lontani), 'vicini', len(vicini), flush=True)


def _u(v):
    v = np.asarray(v, float)
    return v / np.linalg.norm(v)


FOTO, FERMO = {}, [False]


def _scatta():
    """Lo stato di tutto cio' che si muove, per la scia di movimento."""
    return [(o, o.matrix_world.copy()) for o in VIVI]


def regia(SCENE, alto=None):
    """Rende una scena. alto(nome): quota dell'immagine in rapporto alla larghezza, se non e' 16:9."""
    blend, out, nome = ARG[:3]
    larga, campioni = int(ARG[3]) if len(ARG) > 3 else 1080, int(ARG[4]) if len(ARG) > 4 else 8
    i = [n for n, _ in TAGLI].index(nome)
    f0, f1 = round(TAGLI[i][1] * FPS), round(TAGLI[i + 1][1] * FPS)
    ff = list(range(f0, f1))
    if len(ARG) > 5 and '/' in ARG[5]:
        a, b = map(int, ARG[5].split('/'))
        ff = ff[len(ff) * a // b:len(ff) * (a + 1) // b]
    elif len(ARG) > 5 and ':' in ARG[5]:
        ff = ff[::int(ARG[5].strip(':'))]
    elif len(ARG) > 5:
        ff = [f0 + int(float(q) * (f1 - f0 - 1)) for q in ARG[5].split(',')]
    out = pathlib.Path(out)
    out.mkdir(parents=True, exist_ok=True)
    random.seed(1)
    bpy.ops.wm.open_mainfile(filepath=blend)
    s = SCENE[nome](nome)
    luce()
    motore(larga, campioni)
    sc = bpy.context.scene
    if alto and alto(nome):
        sc.render.resolution_y = round(larga * alto(nome) / 2) * 2
    sc.camera = s.cam.o
    # una passata a vuoto: dove va la camera
    Pelle.bozza = True
    tutti = [a for k_ in vars(s).values() for a in (k_ if isinstance(k_, (list, tuple)) else [k_]) if isinstance(a, Pelle)]
    inizio = [(a, {q: getattr(a, q) for q in ('x', 'y', 'z', 'yaw', 'lean', 'nod', 'turn', 'brow', 'hop', 'cade', 'sguardo', 'bacino')}) for a in tutti]
    cams, look0 = [], Camera.look

    def spia(self, e, v, fov=50, roll=0, **k):
        cams.append((tuple(e), tuple(v), fov))
        look0(self, e, v, fov, roll=roll, **k)
    Camera.look = spia
    for f in range(f0, f1):
        for j in range(PASSI):
            s.anima((f + j / PASSI) / FPS - TAGLI[i][1])
    Camera.look = look0
    prova = campioni == 0
    if prova:
        for o in s.prima:
            if o.type in ('MESH', 'EMPTY') and not o.name.startswith('Ground'):
                o.hide_render = True
        sc.render.engine = 'BLENDER_WORKBENCH'
        sc.display.shading.light, sc.display.shading.color_type, sc.display.render_aa = 'STUDIO', 'MATERIAL', 'FXAA'
        sc.view_settings.look = 'None'
    import fcntl
    with open('/tmp/hustle_fondale', 'w') as chiave:                         # un fondale alla volta: e' il momento che prende piu' memoria
        fcntl.flock(chiave, fcntl.LOCK_EX)
        alte = [c for c in cams[::PASSI] if _u(np.array(c[1]) - c[0])[1] > -.25]    # le riprese a piombo sul tavolo non vedono il fondo
        prova or fondale(s, alte or cams[::PASSI])
        bpy.data.orphans_purge(do_recursive=True)
    s.ml = Molle()
    for a, d in inizio:                                                     # si riparte puliti dalla passata a vuoto
        a.piedi, a.gambe, a.meta, a.over = {}, {}, {}, {}
        a.dita = {0: 'rilassata', 1: 'rilassata'}
        for q, v in d.items():
            setattr(a, q, v)
    for f in range(f0, f1):
        for j in range(PASSI):
            ora = j == 0 and f in ff and not (out / f'{f:04d}.jpg').exists()
            Pelle.bozza = not ora
            s.anima((f + j / PASSI) / FPS - TAGLI[i][1])
            if ora:
                sc.render.filepath = str(out / f'{f:04d}.jpg')
                bpy.ops.render.render(write_still=True)
                print('FATTO', f, flush=True)


if __name__ == '__main__':
    regia(SCENE)
