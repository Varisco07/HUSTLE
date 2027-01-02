"""Day 3, la parte animata: l'omino diventa il croupier e rifa' sotto quello che si vede nella partita vera sopra.

xvfb-run blender -b --factory-startup -P giorno3_citta.py -- citta56.blend cartella scena [larghezza] [campioni] [frazioni,frazioni | k/n | :passo]
"""
import json, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import giorno2_citta as g2
from giorno2_citta import *
from giorno1_citta import giro_bicchieri

W.clear()
for b in json.loads((pathlib.Path(__file__).parent / 'Voce/giorno3/tempi.json').read_text()):
    for p, q in b['parole']:
        W.setdefault((b['n'], p.strip('.,!?').lower()), q)
FINE3 = 31.7
TAGLI[:] = [('inizio', 0), ('cambio', W['l2', 'yesterday'] - .08), ('tazze', W['l3', 'real'] - .08), ('retro', W['l5', 'then'] - .10), ('carte', W['l6', 'now'] - .08), ('ruota', W['l7', 'roulette'] - .12), ('palazzo', W['l8', 'and'] - .10), ('finale', W['mamma', 'deal'] - .42), ('', FINE3)]
INTERE = ('cambio', 'finale')                                               # le altre stanno sotto la partita vera: 1080x1060
CROUP = dict(IO, style=12, top=8, tone=0, neck=5)
RICCO = dict(IO, hair=10, top=17, style=7, neck=7, tone=18, extra=2, shoe=2)
ICONE = ROOT / 'Assets/Resources/City/Icons'


class Carta:
    """Una carta del mazzo del gioco (atlante g_carte): il davanti guarda +y, il lato lungo sta su z."""
    _mt = None

    def __init__(self, seme=0, valore=1, s=1.25):
        if Carta._mt is None or Carta._mt.name not in bpy.data.materials:
            mt = bpy.data.materials.new('CartaVideo')
            mt.use_nodes = True
            tx = mt.node_tree.nodes.new('ShaderNodeTexImage')
            tx.image = bpy.data.images.load(str(ICONE / 'g_carte.png'))
            b_ = mt.node_tree.nodes['Principled BSDF']
            mt.node_tree.links.new(tx.outputs[0], b_.inputs['Base Color'])
            b_.inputs['Roughness'].default_value = .45
            Carta._mt = mt
        w, h, r = .0565 * s, .0795 * s, .010 * s
        giro = [(sx * (w - r) + r * m.cos(a), sz * (h - r) + r * m.sin(a)) for sx, sz, a0 in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)) for a in [m.radians(a0 + 15 * j) for j in range(7)]]
        n = len(giro)
        me = bpy.data.meshes.new('Carta')
        P = [(x, .0009, z) for x, z in giro] + [(x, -.0009, z) for x, z in giro]
        F = [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))] + [(i, n + i, n + (i + 1) % n, (i + 1) % n) for i in range(n)]
        me.from_pydata([tuple(C @ Vector(p)) for p in P], [], F)
        u = me.uv_layers.new(name='UVMap')
        for k_, f in enumerate(me.polygons):
            for l_ in f.loop_indices:
                x, _, z = P[me.loops[l_].vertex_index]
                a, b_ = .5 + .485 * x / w * (1 if k_ != 1 else -1), .5 + .485 * z / h
                c, ri = (valore - 1, seme) if k_ == 0 else (0, 4)
                u.data[l_].uv = ((c + a) / 13, 1 - (ri + 1 - b_) / 5) if k_ < 2 else (.5 / 13, 1 - 4.02 / 5)
        me.materials.append(Carta._mt)
        self.o = bpy.data.objects.new('Carta', me)
        bpy.context.scene.collection.objects.link(self.o)
        me.calc_normals() if hasattr(me, 'calc_normals') else None

    def set(self, M_):
        self.o.matrix_world = C @ M_ @ CI

    def via(self):
        self.set(T(0, -5, 0))


def carta_in_mano(k, i, c, su=.055, ruota=0, lato=0.):
    """Stretta fra pollice e indice, con la faccia dalla parte del palmo."""
    M_, s_ = k.bones[f'mano{i}'], 2 * i - 1
    c.set(M_ @ T(-.056 * s_, .512 - POLSO - su, .016 + lato) @ E(ruota, 0, 0) @ E(0, 0, 90 * s_) @ E(0, 90, 0))


class Ventuno:
    """Il tavolo da blackjack del gioco, dalla parte dei clienti e senza sgabelli."""
    def __init__(self, z=.16, scala=.8):
        self.tav = Prop('BlackjackTable', own=True)
        for o, b_ in self.tav.parts:
            bm = bmesh.new()
            bm.from_mesh(o.data)
            M_ = CI @ b_
            bm.verts.ensure_lookup_table()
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
                q = np.array([M_ @ x.co for x in c])
                a, b2 = q.min(0), q.max(0)
                ce = (a + b2) / 2
                if m.hypot(ce[0] / 1.62, ce[2] / 1.42) > .88 and max(b2[0] - a[0], b2[2] - a[2]) < .6 and ce[2] < .1:
                    butta += c
            bmesh.ops.delete(bm, geom=butta, context='VERTS')
            bm.to_mesh(o.data)
            bm.free()
        self.M = T(0, 0, z) @ S(scala)
        self.tav.set(self.M)
        self.top = .9375 * scala


class Mezza(Scena):
    """Inquadratura per la meta' di sotto: lui sta in alto, le mani e il tavolo nel mezzo, in fondo c'e' posto per i testi di TikTok."""
    fondo, chi_io = (2400, 2000), CROUP
    banco = True

    def __init__(self, nome):
        if self.banco:
            self._prima = None
        super().__init__(nome)

    def prepara(self):
        if self.banco:
            self.b = Ventuno()
        self.allestisci()

    def allestisci(self):
        pass

    def ferma(self, t, da=(0, 0, 0), a=(0, 0, 0), fov=43, **k):
        self.occhio((0 + da[0], 1.50 + da[1], -1.28 + da[2]), (0 + a[0], .97 + a[1], .75 + a[2]), fov, t, mosso=.005, **k)

    def poggia(self, k, i, x=.30, z=.50, **q):
        s_ = 1 - 2 * i
        self.mano(k, i, (k.x + x * s_, .75 + .045, z), (-.35 * s_, -.05, -1), (0, -1, 0), presa='piatta', **q)


def pioggia(r, n, x=.9, z=(.0, 1.2), y=3.0):
    return [(Fiche(r.choice(FICHE)), r.uniform(-x, x), r.uniform(*z), r.uniform(0, .9), r.uniform(0, 360), r.uniform(-500, 500), y) for _ in range(n)]


def cadi(ff, t, t0, piano=.76):
    """Le fiches piovono e si fermano sul tavolo (o per terra, piu' indietro)."""
    for f, x, z, d, g, w, y0 in ff:
        e = t - t0 - d
        if e < 0:
            f.via()
            continue
        giu = piano if z < .52 else .02
        te = m.sqrt(2 * (y0 - giu) / 9.8)
        u = max(0, e - te)
        h = y0 - 4.9 * e * e if e < te else giu + .16 * abs(m.sin(u * 11)) * m.exp(-5 * u)
        q = min(e, te + .25)
        pi = smooth(u / .3)
        f.set(T(x, h, z) @ E((g + w * q) * (1 - pi), g, .7 * w * q * (1 - pi)) @ S(1.4))


class Inizio(Mezza):
    """Palleggia una fiche fra le mani; dietro spunta la mamma e gli indica la porta."""
    chi_io = IO

    def allestisci(self):
        self.m = Pelle(.47, 0, 1.55, 190, 'Stand', chi=MAMMA, phase=.9)
        self.f = Fiche('Fiche100')
        self.pile = [(Fiche(FICHE[c % 4]), (c - 1.5) * .11, j) for c in range(4) for j in range(4 + 3 * (c % 2))]

    def anima(self, t):
        k, q = self.io, self.m
        mo, ki, ou = self.w('l1', 'mom'), self.w('l1', 'kicks'), self.w('l1', 'out')
        P_ = .62                                                            # un lancio da una mano all'altra
        n, u = divmod(t, P_)
        u /= P_
        stop = t > ki + .05
        da = int(n) % 2
        vola = smooth((u - .18) / .05) > .5
        su = V3(0, 0, 0)
        v = 0 if u < .2 else (u - .2) / .8
        self.corpo(k, t, piega=5, testa=(6 if not stop else -2, 0 if stop else -9 + 18 * (v if da else 1 - v)), fronte=.5 if not stop else 1, sguardo=(.016 if t > ki + .25 else 0, 0), f=4)
        mani = {}
        for i in (0, 1):
            x = 1 - 2 * i
            lancia, prende = i == da and u < .3, i != da and u > .85
            p = V3(.24 * x, 1.00 - .05 * m.sin(m.pi * min(1, u / .2)) * (i == da) * (u < .2) + .05 * lancia * (u > .2) - .03 * prende, .48)
            if stop:
                p = V3(.27 * x, .95, .50)
            self.mano(k, i, p, (-.35 * x, .2, -1), (-.15 * x, 1, 0), presa='coppa', f=7)
        k.update(t)
        a, b_ = (np.array(k.bones[f'mano{i}'] @ Vector((-.045 * (2 * i - 1), .55 - POLSO, 0))) for i in (da, 1 - da))
        if stop:
            e = t - ki - .05
            y = max(self.b.top + .008, 1.05 - 4.9 * e * e) if e < .25 else self.b.top + .008
            self.f.set(T(.04, y, .28) @ E(500 * e * (y > self.b.top + .01), 20, 0) @ S(1.6))
        else:
            p = a * (1 - v) + b_ * v
            self.f.set(T(p[0], p[1] + .02 + .30 * 4 * v * (1 - v), p[2]) @ E(720 * v, 0, 90 * 0) @ S(1.6))
        for f, x, j in self.pile:
            f.set(T(x, self.b.top + .006 + .0125 * j, .17) @ E(0, 31 * j, 0) @ S(1.25))
        self.corpo(q, t, piega=6, testa=(8, -10), fronte=-1, chi='ma', f=4, piedi=False)
        q.hop = -1.55 * (1 - self.ml('sale', smooth((t - mo + .32) / .25), 4.5, .7))
        for i in (0, 1):
            x = 1 - 2 * i
            fianco = V3(q.x + .36 * x, .86 + q.hop, q.z)
            punta = smooth((t - ki + .05) / .15) * (i == 0)
            p = fianco * (1 - punta) + V3(q.x + .36, 1.34 + .05 * m.sin(t * 20), q.z - .34) * punta
            self.mano(q, i, p, (1, .35, 0) if punta > .5 else (-.5 * x, -.5, -.3), (0, 0, -1) if punta > .5 else (-x, 0, 0), presa='indica' if punta > .5 else 'pugno', chi='ma', f=7, polo=(x, .1, .4))
        q.update(t)
        self.ferma(t, da=(0, 0, .05 * t))


class Cambio(Scena):
    """Le mani nei capelli. Poi rialza la testa, gira su se stesso ed e' il croupier."""
    def prepara(self):
        self.b = Ventuno()
        self.c = Pelle(0, 0, .92, 180, 'Stand', chi=CROUP, phase=1.1)
        naso_grande(self.c)
        r = random.Random(5)
        self.car = [Carta(s_, v) for s_, v in ((3, 1), (0, 13))]
        self.vola = [(Carta(r.randrange(4), r.randint(1, 13)), r.uniform(0, 360), r.uniform(.9, 1.9), r.uniform(1.4, 3.4), r.uniform(-700, 700)) for _ in range(26)]

    def anima(self, t):
        re, og, de = self.w('l2', 'rent'), self.w('l2', 'today'), self.w('l2', 'dealer')
        T_ = de + .06
        g = smooth((t - T_ + .24) / .44)
        dopo = t >= T_ - .02
        e = t - T_
        salto = .20 * max(0, 1 - ((t - T_) / .24) ** 2)
        for k, chi, vede in ((self.io, 'io', not dopo), (self.c, 'cr', dopo)):
            k.yaw = 180 + 360 * g
            k.hop = salto
            sco = 5 * m.sin(t * 9) * smooth((t - re + .1) / .2) * (t < og - .15)
            su = smooth((t - og + .12) / .22)
            if t < T_ - .24:
                self.corpo(k, t, piega=18 - 14 * su, testa=(20 - 26 * su, sco), fronte=.9 - 1.9 * su, chi=chi, f=4, piedi=False)
            else:
                self.corpo(k, t, piega=-4 if dopo else 4, testa=(-5, 0), fronte=-.55 if e > .5 else .9, chi=chi, f=5, piedi=False)
            k.piedi = {}
            for i in (0, 1):
                x = 1 - 2 * i
                if t < T_ - .24:
                    capo = V3(.155 * x, 1.45 - .045, .74 - .02)
                    tav = V3(.27 * x, .795, .50)
                    p = capo * (1 - su) + tav * su
                    self.mano(k, i, p, (-.35 * x, .9, .25) if su < .5 else (-.3 * x, 0, -1), (-x, 0, .15) if su < .5 else (0, -1, 0), presa='rilassata' if su < .5 else 'pugno', chi=chi, f=6)
                elif e < .1:
                    self.mano(k, i, (k.x + .10 * x, 1.12 + salto, k.z - .30 * m.cos(2 * m.pi * g)), None, None, presa='pugno', chi=chi, f=12, z=.9)
                else:
                    self.mano(k, i, (.35 * x, 1.33 + .012 * m.sin(t * 5 + i), .56), (.18 * x, 1, -.12), (-.10 * x, 0, -1), presa=PINZA, chi=chi, f=7, z=.55)
            k.update(t)
            vede or k.via(True)
        for i, c in enumerate(self.car):
            carta_in_mano(self.c, i, c) if e > .12 else c.via()
        for c, a, v, vy, w in self.vola:
            if e < 0:
                c.via()
                continue
            fr = (1 - m.exp(-1.6 * e)) / 1.6
            x, z = v * 1.1 * m.cos(m.radians(a)) * fr, .95 + v * .9 * m.sin(m.radians(a)) * fr
            y = 1.1 + vy * e - 3.6 * e * e
            c.set(T(x, max(.02, y), z) @ E(w * fr, a, w * .6 * fr) if y > .02 else T(x, .02, z) @ E(0, a, 0))
        if self.una_volta('botto', t, T_ + .16):
            self.colpo(1.2)
        z = smooth((t - T_ + .1) / .3)
        self.occhio((0, 1.42 + .02 * z, -1.18 + .08 * t * (1 - z) - .42 * z), (0, 1.17 - .03 * z, .8), 48 + 3 * z, t, f=4.5)


# scambi: (inizio, durata, posto, posto)
GIRI = [(0, .17, 0, 1), (.17, .17, 1, 2), (.34, .16, 0, 2), (.50, .15, 0, 1)]


class Tazze(Mezza):
    """Guardate su. Poi i tre bicchieri, la pallina, e i soldi sono suoi."""
    banco = False

    def allestisci(self):
        self.box = Prop('Cartone')
        self.top, self.zt = .7805, .22
        self.box.set(T(0, 0, self.zt))
        self.cup = [Prop('Cup') for _ in range(3)]
        bpy.ops.mesh.primitive_uv_sphere_add(segments=28, ring_count=16, radius=.030)
        self.pal = bpy.context.object
        for p in self.pal.data.polygons:
            p.use_smooth = True
        self.pal.data.materials.append(grana('C8352B', 'liscio'))
        r = random.Random(2)
        self.sol = [(Fiche(FICHE[j % 4]), r.uniform(-.03, .03), r.uniform(0, 360)) for j in range(9)]

    def anima(self, t):
        k = self.io
        re, tr, cu, uno, pal = (self.w('l3', p) for p in ('real', 'three', 'cups', 'one', 'ball'))
        pi, wr, ke, ca = (self.w('l4', p) for p in ('picks', 'wrong', 'keep', 'cash'))
        su = smooth((t - .02) / .16) * (1 - smooth((t - self.w('l3', 'start') + .1) / .3))     # indica la partita di sopra
        g0 = pal + .30
        x, z, m1 = giro_bicchieri(t - g0, GIRI)
        alza = [0, 0, 0]
        for i in range(3):                                                  # "three cups": un tocco per bicchiere
            alza[i] += .045 * max(0, m.sin(m.pi * np.clip((t - tr - .05 - .13 * i) / .22, 0, 1)))
        mostra = smooth((t - uno + .02) / .14) * (1 - smooth((t - g0 + .16) / .13))
        fin = lambda n_: min(range(3), key=lambda j: abs(x[j] - n_))
        vuoto, buono = fin(.22), 1                                          # la pallina viaggia sotto il bicchiere di mezzo
        scopre, vero = smooth((t - wr + .02) / .12), smooth((t - ke + .10) / .12)
        alza[1] += .16 * mostra
        if t > g0 + .7:
            alza[vuoto if vuoto != buono else fin(-.22)] += .17 * scopre * (1 - smooth((t - ke - .02) / .14))
            alza[buono] += .17 * vero
        altro = vuoto if vuoto != buono else fin(-.22)
        for i in range(3):
            self.cup[i].set(T(x[i], self.top + alza[i], self.zt - .04 + z[i]) @ E(-34 * min(1, alza[i] / .14), 0, 0) @ S(1.12))
        vis = mostra > .02 or t < g0 or vero > 0
        self.pal.matrix_world = C @ T(x[buono] if t > g0 else 0, self.top + .030 if vis else -3, self.zt - .04) @ CI
        fu = smooth((t - ca + .05) / .25)
        self.corpo(k, t, piega=chiavi(t, (0, 2), (tr - .1, 9), (wr, 11), (ca, 4)), testa=(chiavi(t, (0, -19), (self.w('l3', 'start'), -15), (tr - .05, 12), (g0 + .66, 14), (wr + .1, -3), (ca, -4)), 4 * m.sin(t * 2.2) + (9 * m.sin((t - g0) * 15) if g0 < t < g0 + .65 else 0)), fronte=chiavi(t, (0, 1), (tr, .2), (g0, -.3), (wr, .9), (ca + .1, .2)), sguardo=(0, .012 if su > .5 else -.006 if t < wr else 0), f=5)
        ordine = sorted(range(3), key=lambda n_: -x[n_])
        att = sorted(m1, key=lambda n_: -x[n_]) if m1 else [ordine[0], ordine[2]]
        for i in (0, 1):
            s_ = 1 - 2 * i
            n_ = att[i]
            p = V3(x[n_] + .005 * s_, self.top + .135 + alza[n_], self.zt + .015 + z[n_])
            if tr - .1 < t < uno - .05:                                     # sfiora i bicchieri
                n_ = min(2, max(0, int((t - tr) / .13)))
                p = V3((n_ - 1) * .2 * (i == 1) + .30 * (i == 0), self.top + .16 + alza[n_] * (i == 1), self.zt + .02) if i == 1 else V3(.34, self.top + .05, self.zt + .13)
            elif uno - .05 <= t < g0 - .03:
                p = V3(0, self.top + .135 + alza[1], self.zt + .015) if i == 1 else V3(.34, self.top + .05, self.zt + .13)
            elif t > g0 + .68:
                chi_ = 0 if x[altro] > x[buono] else 1
                n_ = altro if i == chi_ else buono
                p = V3(x[n_], self.top + .135 + alza[n_], self.zt + .015)
                if i == chi_ and t > ke + .05:                              # si tira i soldi al petto
                    p = V3(.115 + .05 * s_, self.top + .09 + .20 * m.sin(m.pi * fu), lerp(self.zt - .14, self.zt + .17, fu))
            pun = V3(.34 * s_, 1.50 + .035 * m.sin(t * 15), .62)
            giu = su < .5
            p = p * (1 - su) + pun * su
            sopra = t > ke + .05 and i == (0 if x[altro] > x[buono] else 1)
            self.mano(k, i, p, (-.18 * s_, -.55, -.8) if giu else (-.05 * s_, 1, -.1), (-.45 * s_, -.7, .2) if giu else (.1 * s_, 0, -1), presa=('indica' if not giu else 'rilassata' if sopra else 'coppa'), f=10, z=.8, polo=(.9 * s_, -.3, .3))
        k.update(t)
        for j, (f, a, g) in enumerate(self.sol):
            if t < pi - .35:
                f.via()
            else:
                e = np.clip((t - pi + .35 - .03 * j) / .22, 0, 1)
                f.set(T(a * .3 + lerp(.05, .115, fu), self.top + .007 + .0128 * j + .5 * (1 - e) ** 2 + .20 * m.sin(m.pi * fu), lerp(self.zt - .20, self.zt + .12, fu)) @ E(0, g + 300 * (1 - e), 0) @ S(1.25))
        self.ferma(t, da=(0, .04, 0), a=(0, .02, 0))


class Retro(Mezza):
    """Compra la lavanderia, poi si sporge e lo confida all'orecchio."""
    def allestisci(self):
        r = random.Random(7)
        self.pile = [(Fiche(FICHE[c % 4]), (c - 2) * .10, j, r.uniform(-.004, .004)) for c in range(5) for j in range((6, 9, 12, 8, 5)[c])]

    def anima(self, t):
        k = self.io
        bu, be, ca, ba = self.w('l5', 'buy'), self.w('l5', 'because'), self.w('l5', 'casino'), self.w('l5', 'back')
        u = smooth((t - bu + .08) / .28)                                     # spinge via la pila: pagato
        s_ = smooth((t - be + .12) / .3)                                     # il segreto
        occ = 1 if int((t - be) / .42) % 2 else -1
        self.corpo(k, t, piega=chiavi(t, (0, 2), (bu, 12), (bu + .6, 2), (be - .1, 2), (be + .25, 24)), testa=(chiavi(t, (0, 2), (bu, 6), (be, 0), (be + .25, -17)), (14 * occ if t < ca else 0) * s_), fronte=chiavi(t, (0, .2), (bu + .3, 1), (be, -.2), (ca, .9)), sguardo=(.015 * occ * s_ * (t < ca), 0), f=5, bac=(-.03 * s_, -.02 * s_, 0))
        for i in (0, 1):
            x = 1 - 2 * i
            spinge = V3(.18 * x, .84, lerp(.36, .08, u))
            su = V3(.30 * x, 1.06 + .03 * m.sin(t * 9), .46)
            p = spinge if t < bu + .32 else su if t < be - .1 else V3(-.215, 1.055, .36) if i else V3(.30, .80, .42)
            d, l = ((-.25 * x, .5, -.6), (0, 0, -1)) if t < bu + .32 else ((.5 * x, .5, -.6), (0, 1, -.3)) if t < be - .1 else ((.30, 1, -.05), (.75, 0, .55)) if i else ((-.35, 0, -1), (0, -1, 0))
            self.mano(k, i, p, d, l, presa='piatta', f=6, polo=(.9 * x, -.5, .2))
        k.update(t)
        ac = self.ml('ac', lerp(.20, -.10, u), 12, .6)
        for f, x, j, a in self.pile:
            f.set(T(x + a, self.b.top + .006 + .0128 * j, ac + a + .012 * (ac - lerp(.20, -.10, u)) * j) @ E(0, 37 * j, 0) @ S(1.25))
        self.ferma(t, da=(0, 0, .10 * s_), a=(0, .02 * s_, 0))


class Carte(Mezza):
    """Da' le carte verso di noi, mostra blackjack, e la mancia gli piove davanti."""
    def allestisci(self):
        r = random.Random(3)
        self.posti = [(-.38, .03), (-.02, -.03), (.34, .03), (-.30, .01), (.06, -.05), (.42, .01)]
        self.car = [(Carta(s_, v), x, z, 8 * (x - .04) / -.4 + r.uniform(-4, 4)) for (x, z), s_, v in zip(self.posti, (1, 2, 0, 3, 1, 2), (10, 6, 9, 7, 4, 8))]
        self.bj = [Carta(3, 1, 1.35), Carta(0, 13, 1.35)]
        self.man = [(Fiche(r.choice(FICHE)), r.uniform(-.9, .9), r.uniform(-.26, .26), r.uniform(0, .5), r.uniform(0, 360), r.uniform(.02, .16)) for _ in range(34)]

    def anima(self, t):
        k = self.io
        t1, pa = self.w('l6', 'deal') - .16, .205
        ge, bj, qu, ti = self.w('l6', 'gets'), self.w('l6', 'blackjack'), self.w('l6', '40'), self.w('l6', 'tips')
        sab = V3(.56, self.b.top + .13, .24)                                 # il sabot sta alla sua sinistra
        n = (t - t1) / pa
        j = int(np.clip(m.floor(n), 0, 5))
        u = np.clip(n - j, 0, 1)
        da_ = t1 <= t < t1 + 6 * pa
        alto = smooth((t - bj + .16) / .2) * (1 - smooth((t - ti + .30) / .3))
        fe = smooth((t - ti + .15) / .22)
        self.corpo(k, t, piega=chiavi(t, (0, 6), (t1 + 6 * pa, 9), (bj - .1, 6), (bj + .1, -4), (ti, 4)), testa=(chiavi(t, (0, 6), (t1 + 6 * pa, 8), (bj, -5), (ti, 2)), (16 * (u < .3) - 14 * self.posti[j][0] * (u > .3)) if da_ else 0), fronte=chiavi(t, (bj - .25, -.1), (bj, .9), (qu, -.35), (ti, 1)), f=5.5)
        tiro = V3(self.posti[j][0] * .5, self.b.top + .11, .10)
        for i in (0, 1):
            x = 1 - 2 * i
            if fe > 0:
                p, d, l, g = V3(.36 * x, .84, .22) * (1 - fe) + V3(.27 * x, .84, .30) * fe, (-.5 * x, .1, -.8), (-x, 0, -.2), 'coppa'
                if t > ti + .25:
                    p = V3(.17 * x, .84, .36)
            elif alto > .01 or t > bj - .25:
                p, d, l, g = V3(.205 * x, 1.24 + .01 * m.sin(t * 6 + i), .42), (.16 * x, 1, -.1), (-.06 * x, 0, -1), PINZA
            elif i == 0:                                                    # sinistra: sta sul sabot e sfila
                p, d, l, g = sab + V3(-.03 * m.sin(m.pi * u) * da_, 0, -.02), (.25, -.25, -1), (0, -1, 0), 'rilassata'
            else:                                                           # destra: lancia
                a = smooth(u / .45)
                p = (V3(.20, self.b.top + .12, .30) * (1 - a) + tiro * a) if da_ else V3(-.28, .80, .42)
                d, l, g = (.55 - 1.0 * a + 1.2 * self.posti[j][0] * a, -.1, -1), (0, -1, 0), 'rilassata'
                if not da_:
                    d = (.3, 0, -1)
            self.mano(k, i, p, d, l, presa=g, f=11 if da_ else 6.5, z=.75, polo=(.9 * x, -.3, .3))
        k.update(t)
        for q, (c, x, z, yaw) in enumerate(self.car):
            e = (t - t1 - q * pa - .05) / .26
            if e < 0:
                c.via()
                continue
            v = 1 - (1 - min(1, e)) ** 2.2
            via = smooth((t - ti + .2) / .3)
            c.set(T(lerp(.46, x, v), self.b.top + .004 + .001 * q + .07 * m.sin(m.pi * v), lerp(.24, z, v) + .9 * via * 0) @ E(0, yaw + 320 * (1 - v), 0))
        for i, c in enumerate(self.bj):
            carta_in_mano(k, i, c) if t > bj - .2 and fe < .3 else c.set(T(.06 * (1 - 2 * i), self.b.top + .006, .10) @ E(0, 0, 0)) if t >= ti - .2 else c.via()
        for f, x, z, d, g, h in self.man:
            e = (t - qu - d) / .42
            if e < 0:
                f.via()
                continue
            v = 1 - (1 - min(1, e)) ** 2
            rac = smooth((t - ti - .22) / .35)
            f.set(T(lerp(lerp(x * 1.5, x * .5, v), x * .22, rac), self.b.top + .007 + (.55 + h) * 4 * v * (1 - v) * .6 + h * .55 * v * rac, lerp(lerp(-1.1, z, v), .22 + z * .3, rac)) @ E(720 * (1 - v), g + 400 * (1 - v), 0) @ S(1.35))
        if self.una_volta('bj', t, bj):
            self.colpo(.6)
        zz = smooth((t - bj + .1) / .2) * (1 - smooth((t - qu + .1) / .3))
        self.ferma(t, da=(0, .10 - .10 * zz, .14 * zz), a=(0, -.05 + .13 * zz, 0))


class Ruota(Mezza):
    """Lancia la ruota; poi niente piu' puntate, e occhi sulla pallina."""
    banco = False

    def allestisci(self):
        self.r = Roulette(.80 - .02, .18)

    def anima(self, t):
        k = self.io
        sp, no, be = self.w('l7', 'spin'), self.w('l7', 'no'), self.w('l7', 'bets')
        T_ = sp + .02
        e = max(0, t - T_)
        ang = -(520 * (1 - m.exp(-.9 * e)) / .9 + 8 * t)
        pa = 150 + 760 * (1 - m.exp(-.75 * e)) / .75
        self.r.ruota(ang, pa, .475, .09) if t > T_ + .1 else self.r.ruota(ang, 150, .475, .09)
        ce = np.array(self.r.M @ Vector((-1, 1, 0)))
        a = m.radians(pa)
        col = smooth((t - T_ + .30) / .2) * (1 - smooth((t - T_ - .22) / .25))
        v = smooth((t - T_ + .10) / .22)
        tag = smooth((t - no + .16) / .15)
        lar = smooth((t - no + .02) / .30)
        self.corpo(k, t, piega=chiavi(t, (0, 4), (T_ - .15, 6), (T_ + .1, 18), (no - .1, 9), (no + .2, 3)), testa=(12 - 10 * tag, 9 * m.sin(a) * (1 - tag)), fronte=chiavi(t, (T_, .5), (no - .15, .2), (no, -1)), sguardo=(.012 * m.sin(a) * (t > T_) * (1 - tag), -.006), f=5)
        for i in (0, 1):
            x = 1 - 2 * i
            rip = V3(.52 * x, .84, .52)
            if i == 1:                                                      # la destra spazza il bordo della ruota
                an = lerp(-150, -20, v)
                lan = ce + V3(.34 * m.sin(m.radians(an)), .13, .10 - .30 * m.cos(m.radians(an)) * .8)
                p = rip * (1 - col) + lan * col
            else:
                p = rip
            inc = V3(-.10 * x, 1.04, .34)
            ap = V3(.50 * x, 1.00, .34)
            p = p * (1 - tag) + (inc * (1 - lar) + ap * lar) * tag
            self.mano(k, i, p, (-.3 * x, -.25, -1) if tag < .5 else (-.2 * x + .9 * x * lar, 0, -1), (0, -1, 0), presa='rilassata' if tag < .5 else 'piatta', f=8, z=.7, polo=(.9 * x, -.2, .3))
        k.update(t)
        if self.una_volta('via', t, T_ + .08):
            self.colpo(.5)
        self.ferma(t, da=(0, .17, 0), a=(0, -.03, -.05), fov=44)


class Palazzo(Mezza):
    """Una pila per ogni locale; al palazzo diventa ricco, e piovono fiches."""
    def allestisci(self):
        self.c = Pelle(0, 0, .92, 180, 'Stand', chi=RICCO, phase=1.1)
        naso_grande(self.c)
        r = random.Random(4)
        self.pile = [(Fiche(FICHE[(c + j // 5) % 4]), (c - 2) * .17, j, c, r.uniform(-.004, .004)) for c in range(5) for j in range((8, 12, 16, 20, 25)[c])]
        self.pio = pioggia(r, 60)

    def anima(self, t):
        bu, pl, un, ow, pa = (self.w('l8', p) for p in ('buying', 'places', 'until', 'own', 'palace'))
        T_ = pa + .02
        col = [bu - .22, bu, pl, un, ow - .05]
        g = smooth((t - T_ + .2) / .36)
        dopo = t >= T_ - .02
        e = t - T_
        salto = .10 * max(0, 1 - (e / .22) ** 2)
        for k, chi, vede in ((self.io, 'io', not dopo), (self.c, 'cr', dopo)):
            k.yaw, k.hop = 180 + 360 * g, salto
            bat = sum(m.exp(-9 * (t - c)) for c in col if t > c)
            j = sum(t > c - .12 for c in col) - 1
            xj = (max(0, j) - 2) * .17
            self.corpo(k, t, piega=(6 + 6 * bat) if not dopo else -5, testa=(6 - 9 * bat if not dopo else -7, 20 * -xj if not dopo else 0), fronte=.5 if not dopo else .9, chi=chi, f=5, piedi=False)
            k.piedi = {}
            for i in (0, 1):
                x = 1 - 2 * i
                if not dopo:
                    mia = (xj > .01) == (i == 0) if abs(xj) > .01 else i == 1
                    h = self.b.top + .05 + .0128 * (8, 12, 16, 20, 25)[max(0, j)]
                    p = V3(xj, h + .05 * (1 - min(1, bat)), .25) if mia else V3(.42 * x, .80, .45)
                    if t > T_ - .2:
                        p = V3(.1 * x, 1.1 + salto, .92 - .3 * m.cos(2 * m.pi * g))
                    self.mano(k, i, p, (-.2 * x, -.3, -1), (0, -1, 0), presa='piatta', chi=chi, f=9, z=.7)
                else:
                    self.mano(k, i, (.46 * x, 1.44 + .02 * m.sin(t * 7), .60), (.45 * x, 1, -.15), (-.1 * x, .25, -1), presa='piatta', chi=chi, f=7, z=.55)
            k.update(t)
            vede or k.via(True)
        for f, x, j, c, a in self.pile:
            u = (t - col[c] + .16 - .004 * j) / .16
            f.set(T(x + a, self.b.top + .006 + .0128 * j + .9 * (1 - min(1, u)) ** 2, .12 + a) @ E(0, 41 * j, 0) @ S(1.22)) if u > 0 else f.via()
        cadi(self.pio, t, T_ + .02)
        if self.una_volta('botto', t, T_ + .1):
            self.colpo(1.0)
        self.ferma(t, da=(0, .02, -.10 * smooth(e / .4)), a=(0, .05, 0))


class Finale(Scena):
    """La mamma entra di corsa e batte il pugno: gioco anch'io. Lui guarda noi."""
    chi_io = RICCO

    def prepara(self):
        self.b = Ventuno()
        self.m = Pelle(1.9, 0, .98, 205, 'Stand', chi=MAMMA, phase=.9)
        r = random.Random(4)
        self.pile = [(Fiche(FICHE[(c + j // 5) % 4]), (-.30 + c * .125), j, c, r.uniform(-.004, .004), r.uniform(0, 1)) for c in range(5) for j in range((8, 13, 17, 14, 9)[c])]
        self.pug = [Fiche(FICHE[j // 3 % 4]) for j in range(8)]
        self.pio = pioggia(r, 44, y=4.6, z=(.3, 2.0))

    def anima(self, t):
        k, q = self.io, self.m
        de, me, in_ = self.w('mamma', 'deal'), self.w('mamma', 'me'), self.w('mamma', 'in')
        so, wh, da_, fo = self.w('l9', 'so'), self.w('l9', 'what'), self.w('l9', 'day'), self.w('l9', 'four')
        en = self.ml('en', smooth((t - .02) / .36), 5, .75)                  # entra scivolando
        q.x = 1.9 - 1.50 * en
        q.hop = .05 * abs(m.sin(t * 24)) * (t < .42)
        q.yaw = 232 - 30 * smooth((t - so + .1) / .3)
        bo = [de + .02, me + .02, in_ + .02]
        col = sum(m.exp(-10 * (t - c)) for c in bo if t > c)
        rac = smooth((t - wh - .1) / .9)                                     # intanto si porta via le pile
        self.corpo(q, t, piega=12 + 9 * col, testa=(4 - 8 * col, 4), fronte=-1 if t < so else .6, chi='ma', f=6, z=.55, piedi=False)
        q.piedi = {}
        prima = bo[0] - .14 < t < bo[0] or bo[2] - .12 < t < bo[2]
        pug = V3(.30, self.b.top + .075 + .26 * prima, .36)
        lar = V3(.02 + .22 * rac, self.b.top + .07, .17)
        self.mano(q, 1, pug if t < wh else lar, (-.5, -.1, -.9) if t < wh else (-.9, 0, -.5), (0, -1, 0) if t < wh else (.8, 0, .4), presa='pugno' if t < wh else 'coppa', chi='ma', f=8, z=.65)
        self.mano(q, 0, V3(.68, 1.14 + .05 * col, .62) if t < so else V3(.60, self.b.top + .07, .26), (-.1, 1, -.3) if t < so else (-.6, 0, -1), (-.4, 0, -1) if t < so else (-.8, 0, .2), presa=PILA if t < so else 'coppa', chi='ma', f=7)
        q.update(t)
        noi = smooth((t - so + .05) / .2)
        pu = smooth((t - da_ + .14) / .16)
        self.corpo(k, t, piega=-3 - 4 * col * (t < so) + 9 * noi, testa=(4 - 6 * noi, -30 * smooth((t - .2) / .15) * (1 - noi)), fronte=1 if t < so else .5, sguardo=(.010 * (1 - noi), 0), f=5, bac=(-.05 * smooth((t - .2) / .15), 0, 0), piedi=False)
        k.piedi = {}
        k.x = -.22
        for i in (0, 1):
            x = 1 - 2 * i
            p = V3(k.x + .30 * x, 1.28, .60) if t < so else V3(k.x + .33 * x, 1.16 + .02 * m.sin(t * 8), .50)
            d, l = ((.1 * x, 1, -.2), (-.1 * x, 0, -1)) if t < so else ((.75 * x, .35, -.5), (0, 1, -.2))
            g = 'piatta'
            if i == 0 and t >= so:
                p, d, l = V3(k.x + .26, self.b.top + .05, .46), (-.3, 0, -1), (0, -1, 0)
            if i == 1 and pu > .02:
                p = p * (1 - pu) + V3(k.x - .10, 1.20, .22) * pu
                d, l, g = (.05, .10, -1), (.25, -1, 0), 'indica'
            self.mano(k, i, p, d, l, presa=g, f=7, z=.6)
        k.update(t)
        for f, x, j, c, a, ca in self.pile:
            sal = .016 * j * .4 * col * .5
            go = smooth((t - wh - .12 - .10 * (4 - c)) / .5)
            f.set(T(x + a + .30 * go, self.b.top + .006 + .0128 * j + sal, .12 + a + .05 * go) @ E(0, 41 * j, 0) @ S(1.22))
        pila_in_mano(q, 0, self.pug) if t < so else [f.via() for f in self.pug]
        cadi(self.pio, t, -.75)
        for n_, c in enumerate(bo):
            if self.una_volta(f'b{n_}', t, c):
                self.colpo((1.5, .5, 1.2)[n_])
        z = smooth((t - da_ + .2) / .3)
        self.occhio((.09 - .10 * z, 1.46, -1.86 + .30 * z), (.10 - .12 * z, 1.07, .8), 52, t, f=4)


if __name__ == '__main__':
    regia(dict(inizio=Inizio, cambio=Cambio, tazze=Tazze, retro=Retro, carte=Carte, ruota=Ruota, palazzo=Palazzo, finale=Finale), lambda n: None if n in INTERE else 1060 / 1080)
