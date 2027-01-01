"""Le inquadrature di "All in" (0.44): le fiches al posto dei soldi, a 24 fotogrammi.

python flex_scene.py citta.blend cartella scena [larghezza] [campioni] [frazioni]
"""
from amici_scene import *

FPS = 24
# scena, inizio (secondi). Ogni taglio cade sul battito (120 bpm)
TAGLI = [('allin', 0), ('passo', 3), ('telefono', 5), ('ventaglio', 6.5), ('vasca', 8), ('trono', 10), ('spider', 12), ('mancia', 14), ('torre', 16), ('ancora', 18), ('strada', 20.5), ('logo', 23), ('', 24.5)]
RICCO_F = dict(IO, hair=10, top=17, style=7, neck=7, tone=18, extra=2, shoe=2)      # cilindro, cappotto bianco, pelliccia, occhiali scuri
VALORI = (('Fiche500', 5), ('Fiche100', 2), ('Fiche25', 2), ('Fiche5', 2), ('Fiche1', 1))
ALTA = .0102                                                                        # spessore di una fiche


def oro(k=.55):
    """Le tacche ocra prendono un po' di metallo, cosi' brillano sotto le lampade."""
    b = surfaces.blender('Ocra').node_tree.nodes['Principled BSDF']
    b.inputs['Metallic'].default_value, b.inputs['Roughness'].default_value = k, .28 if k > .3 else .4


def una(r, solo=None):
    return Prop(solo or r.choices([v for v, _ in VALORI], [p for _, p in VALORI])[0])


def pila(x, y, z, n, v, sc=1., r=None, R=None):
    """Pila ordinata ma fatta a mano. Ritorna le fiches con la loro posizione."""
    r = r or random.Random(n)
    out = []
    for i in range(n):
        p = Prop(v)
        q = T(x + r.uniform(-.003, .003) * sc, y + i * ALTA * sc, z + r.uniform(-.003, .003) * sc) @ E(0, r.uniform(0, 360)) @ S(sc)
        p.set((R or Matrix()) @ q)
        out.append((p, q))
    return out


def mucchio(x, y, z, raggio, alto, n, sc=1.6, seme=3, buco=None, esp=1.5, rz=None):
    """Montagna di fiches: una collina sotto, fiches vere sopra."""
    r = random.Random(seme)
    rz = rz or raggio
    h = lambda q: alto * max(0, 1 - q ** esp)
    g = Mesh('Collina')
    for i in range(14):
        a, b = h((i + 1) / 14) - .03, h(i / 14) - .03
        if b > 0:
            k = (i + .6) / 14
            g.lathe((0, 0, 0), [(.001, 0), (k, 0), (k, max(.005, (a + b) / 2)), (.001, max(.005, (a + b) / 2))], 'Noce', 36)
    o = Oggetto(g)
    o.set(T(x, y, z) @ S(raggio, 1, rz))
    for _ in range(n):
        q, a = m.sqrt(r.random()), r.uniform(0, 360)
        px, pz = q * m.sin(m.radians(a)), q * m.cos(m.radians(a))
        if buco and buco(x + px * raggio, z + pz * rz):
            continue
        pend = m.degrees(m.atan(alto * esp * q ** (esp - 1) / raggio))
        una(r).set(T(x + px * raggio, y + h(q) + r.uniform(-.01, .035), z + pz * rz) @ E(0, a) @ E(pend + r.gauss(0, 15), 0, r.gauss(0, 15)) @ E(0, r.uniform(0, 360)) @ S(sc))


class F(Z):
    def mosso(self, t, e, v, k=1, roll=0):
        d = (.012 * k * m.sin(t * 5.1) + .006 * k * m.sin(t * 11.3), .012 * k * m.sin(t * 6.3 + 1), 0)
        self.cam.look(tuple(a + b for a, b in zip(e, d)), v, self.fov, roll=roll + .8 * k * m.sin(t * 4.3))

    def piove(self, n, x, y, z, v=(1.2, 2.2), sc=1.8, seme=5):
        """Fiches che cadono girando, in un volume (x0,x1),(y0,y1),(z0,z1)."""
        r = random.Random(seme)
        self.pv, self.ps, self.py = [(una(r), r.uniform(*x), r.uniform(0, 1), r.uniform(*z), r.uniform(*v), r.uniform(0, 360), r.uniform(200, 620)) for _ in range(n)], sc, y

    def cade(self, t):
        a, b = self.py
        for c, x, h, z, v, p, w in self.pv:
            y = a + (h * (b - a) - v * t) % (b - a)
            c.set(T(x, y, z) @ E(p + t * w, p * 2, p + t * w * .4) @ S(self.ps))

    def ciondolo(self, a):
        """Una fiche da 500 al collo, grossa come un piatto."""
        if not hasattr(a, 'cio'):
            a.cio = Prop('Fiche500')
        a.cio.set(a.bones['spine'] @ T(0, .90 - HIP, .262) @ E(86, 0, 0) @ E(0, 180) @ S(2.3))

    def frame(self, f):
        Z.frame(self, f)
        for a in self.gente:
            if hasattr(a, 'cio'):
                self.ciondolo(a)

    def ricco(self, *p, **k):
        a = self.metti(*p, chi=RICCO_F, phase=1.1, **k)
        for i, (o, b, off, q) in enumerate(a.pieces):          # la pelliccia scende: si deve vedere la faccia
            if o.name.startswith('Fur'):
                a.pieces[i] = (o, b, T(0, -.065, -.01) @ off, q)
        self.ciondolo(a)
        return a


def salone(w=9, d=9, h=4.2, lampadario=False, muro='FeltRed', neon_='NeonGold'):
    stanza(muro, 'WoodDark', 'Parquet', neon_, w=w, d=d, h=h)
    oro()
    for x in (-w / 2 + .75, w / 2 - .75):
        Prop('SalaColonna', x, 0, d / 2 - .7)
    if lampadario:
        Prop('Chandelier', 0, h, d / 2 - 2.2, 0, 1.25)


class Allin(F):
    """Tre voci che dicono no. Lui guarda in camera e spinge tutto."""
    citta = False
    fov = 54
    cam_, cam2 = ((.25, 1.72, -1.75), (0, 1.15, .9)), ((.0, 1.52, -1.02), (0, 1.16, .9))
    chi, sc = dict(IO), 1.7
    giu = .0

    def prepara(self):
        salone()
        lamp(0, 2.9, -.5, 230, 'FFECD0', .4), lamp(-.5, 1.75, -1.5, 85, 'FFF1DF', .35), lamp(-2.6, 2.4, 1.6, 188, 'FF6040', .4), lamp(2.6, 2.4, 1.6, 188, '6A8CFF', .4)
        for x in (-2.2, -1.2, 1.2, 2.2):
            Prop('SlotMachine', x, 0, 4.0)
        self.tav = Prop('BlackjackTable', 0, 0, -.52, 180, .85)
        bpy.context.view_layer.update()
        self.top = suolo(0, .0, 1.6) + .002
        self.persone()
        r = random.Random(4)
        self.pile = []
        for i, (x, z, n, v) in enumerate(self.quali()):
            self.pile += pila(x, self.top, z, n, v, self.sc, r)

    def quali(self):
        return ((-.17, .28, 9, 'Fiche5'), (0, .32, 13, 'Fiche25'), (.17, .28, 7, 'Fiche100'), (-.085, .15, 5, 'Fiche1'), (.085, .15, 6, 'Fiche500'))

    def persone(self):
        self.k = self.metti(0, 0, .86, 180, 'Stand', chi=self.chi, phase=1.1)
        self.a = [self.metti(-.66, 0, .98, 152, 'Stand', chi=MAX, phase=2), self.metti(.66, 0, .98, 208, 'Stand', chi=ZOE, phase=3), self.metti(.42, 0, 1.65, 190, 'Shock', chi=LEO, phase=4)]

    def anima(self, t):
        k, u = self.k, smooth((t - 1.95) / .4)
        k.lean, k.nod = 9 + 9 * u, -3 + 3 * u
        k.over = {0: (-44 - 18 * u, -44 + 30 * u, 12, -4), 1: (-44 - 18 * u, -44 + 30 * u, -12, 4)}
        v = smooth((t - 1.1) / .2)
        k.turn = (26 * m.sin(t * 6) if t < 1.05 else 0) * (1 - v)
        k.brow = -.4 - .7 * v
        for i, a in enumerate(self.a[:2]):                     # gli urlano nelle orecchie
            a.lean, a.nod, a.turn, a.brow = 10, 7 * m.sin(t * 16 + i * 2), (1 - 2 * i) * -14, 1.2
            b = -30 * abs(m.sin(t * 8 + i))
            a.over = {0: (-58 + b, -60, 10, 0), 1: (-58 - b / 2, -60, -10, 0)}
        self.a[2].turn = 12 * m.sin(t * 14)
        for p, q in self.pile:
            p.set(T(0, 0, -.27 * u) @ q)


class Ancora(Allin):
    """Lo stesso tavolo, da ricco: la montagna parte, il rastrello se la porta via."""
    fov = 56
    cam_, cam2 = ((0, 1.78, -1.55), (0, 1.15, .9)), ((0, 1.66, -1.25), (0, 1.15, .9))

    def quali(self):
        r, out = random.Random(8), []
        for i in range(-4, 5):
            for j in range(3):
                out.append((i * .135 + r.uniform(-.012, .012) + .06 * (j % 2), .36 - j * .14, r.randrange(6, 19), r.choice(('Fiche500', 'Fiche500', 'Fiche100', 'Fiche25', 'Fiche5'))))
        return out

    def persone(self):
        Allin.persone(self)
        for p in self.k.pieces:
            p[0].hide_render = True
            bpy.data.objects.remove(p[0])
        self.gente.remove(self.k)
        self.k = self.ricco(0, 0, .86, 180, 'Stand')
        for a in self.a[:2]:
            a.pose = 'Shock'
        g = Mesh('Rastrello')
        g.box((0, .035, 0), (1.25, .07, .035), 'WoodDark', .01), g.cyl((0, .06, 0), (0, .5, -1.6), .014, 'Gold', n=10)
        self.ra = Oggetto(g)

    def anima(self, t):
        k, u, w = self.k, smooth((t - .15) / .3), smooth((t - 1.15) / .45)
        k.lean, k.nod, k.brow = 9 + 9 * u - 14 * w, -4 - 4 * w, -.9 + 2.4 * smooth((t - 1.05) / .12)
        k.over = {0: (-44 - 18 * u, -44 + 30 * u, 12, -4), 1: (-44 - 18 * u, -44 + 30 * u, -12, 4)}
        if t > 1.5:                                            # mani nei capelli
            z = smooth((t - 1.5) / .15)
            k.over = {i: (-62 - 50 * z, -14 - 102 * z, 0, (i * 2 - 1) * 20 * z) for i in (0, 1)}
        for i, a in enumerate(self.a):
            a.turn, a.brow, a.lean = 10 * m.sin(t * 13 + i) * (1 - w), 1.5, 8
            a.hop = .05 * abs(m.sin(t * 9 + i)) * (1 - w)
        for p, q in self.pile:
            p.set(T(0, 0, -.12 * u - 1.9 * w) @ q)
        self.ra.set(T(0, self.top, 1.2 - .62 * smooth((t - .75) / .3) - 1.9 * w + .0) @ E(0, 0, 0))


class Passo(F):
    """Tappeto rosso, scorta, pioggia di fiches. Passo lento."""
    citta = False
    fov = 58
    cam_, cam2 = ((.55, .42, -2.7), (-.05, 1.25, 2)), ((-.35, .55, -2.0), (0, 1.32, 2))

    def prepara(self):
        salone(8, 12, 4.4, True)
        g = Mesh('Passerella')
        g.box((0, .012, 0), (1.7, .024, 12), 'Velluto', .005)
        for s in (-1, 1):
            g.box((s * .78, .026, 0), (.05, .006, 12), 'Gold', .002)
        g.build(surfaces.blender)
        for z in (1.2, 3.6):
            for s in (-1, 1):
                Prop('SalaCordone', s * 1.08, 0, z, 90)
        r = random.Random(12)
        for i in range(7):
            s = (-1) ** i
            self.metti(s * r.uniform(1.5, 1.85), 0, .2 + i * .72, 90 * -s + 180 * 0 + (-20 * s), 'Cheer', chi=caso(r), phase=i * 1.3)
        self.pubblico = list(self.gente)
        self.k = self.ricco(0, .02, 2.5, 180, 'Stand', speed=.85)
        self.b = [self.metti(s * .72, .02, 3.3, 180, 'Cross', speed=.85, chi=BUTTAFUORI, phase=1.1) for s in (-1, 1)]
        lamp(-1.0, 1.8, -.9, 159, 'FFF1DF', .4), lamp(1.7, 3.2, 1.8, 304, 'FFC070', .4), lamp(-1.7, 3.2, 3.2, 246, 'FF6A60', .4), lamp(0, 3.4, 5.2, 232, 'FFD8A0', .4)
        self.piove(150, (-2.4, 2.4), (0, 4.2), (-1.3, 5))
        for i in range(160):                                   # quelle gia' a terra
            una(r).set(T(r.uniform(-2.3, 2.3), .03 + r.uniform(0, .01), r.uniform(-1.6, 5)) @ E(r.gauss(0, 5), r.uniform(0, 360), r.gauss(0, 5)) @ S(1.8))

    def anima(self, t):
        self.k.z = 2.5 - .75 * t
        for b in self.b:
            b.z = 3.35 - .75 * t
        self.k.over = {0: (-46, -96, 28, -14), 1: (20 * m.sin(t * 4), -26, 0, 22)}
        self.k.nod, self.k.brow, self.k.turn = -8, -.6, 12 * m.sin(t * 2.2)
        for i, a in enumerate(self.pubblico):
            a.hop = .1 * abs(m.sin(m.pi * t * 2 + i))
        self.cade(t * .75)


class Telefono(F):
    """Una pila di fiches all'orecchio, come fosse il telefono."""
    citta = False
    fov = 42
    cam_, cam2 = ((-.35, 1.46, -1.55), (.0, 1.38, .8)), ((-.10, 1.46, -1.05), (.03, 1.40, .8))

    def prepara(self):
        salone(muro='Purple', neon_='NeonPink')
        for x in (-2.1, -1.1, -.1, .9, 1.9):
            Prop('SlotMachine', x, 0, 3.2)
        self.k = self.ricco(0, 0, .8, 192, 'Stand')
        lamp(-.9, 2.0, -.7, 137, 'FFF1DF', .35), lamp(1.5, 1.9, 1.7, 174, 'FF5AB0', .3), lamp(-1.6, 2.2, 1.9, 174, 'FFB040', .3)
        r = random.Random(2)
        self.p = [pila(0, 0, 0, 20, v, 1.6, r) for v in ('Fiche500',)][0]
        self.c = Prop('Fiche100')

    def anima(self, t):
        k = self.k
        k.over = {0: (-46, -134, 6, -24), 1: (-36, -72, 4, 30)}
        k.nod, k.brow = 3 * m.sin(t * 15), -.3 + .6 * m.sin(t * 7)
        k.turn = 20 - 26 * smooth((t - .75) / .18)
        k.update(t)
        a = k.bones['elbow0'] @ Vector((0, -.34, .05))
        R = T(a.x + .035, a.y + .03, a.z - .085) @ E(-10, 0, -14) @ T(0, -.15, 0)
        for p, q in self.p:
            p.set(R @ q)
        b = k.bones['elbow1'] @ Vector((0, -.30, .05))         # nell'altra mano fa saltare una fiche
        h = (t * 2 % 1)
        self.c.set(T(b.x, b.y + .06 + .6 * h * (1 - h), b.z) @ E(h * 720, 0, 0) @ S(1.5))


class Ventaglio(F):
    """Il gesto dei soldi: via una dopo l'altra, dritte in camera."""
    citta = False
    fov = 56
    cam_, cam2 = ((.05, 1.42, -1.5), (0, 1.26, .8)), ((-.05, 1.38, -1.25), (0, 1.27, .8))

    def prepara(self):
        salone(muro='Petrolio')
        self.k = self.ricco(0, 0, .8, 180, 'Stand')
        r = random.Random(23)
        for x, z, w in ((-1.0, 1.9, 165), (1.05, 1.9, 195), (-.35, 2.5, 180), (.5, 2.6, 180), (-1.7, 2.6, 160), (1.75, 2.6, 200)):
            self.metti(x, 0, z, w, 'Cheer', chi=caso(r), phase=x * 3)
        lamp(-.8, 2.1, -.9, 159, 'FFF1DF', .35), lamp(1.8, 2.8, 1.5, 217, 'FFB050', .3), lamp(-1.9, 2.6, 1.9, 188, '9A6AFF', .3)
        self.p = pila(0, 0, 0, 16, 'Fiche500', 1.6, r)
        self.v = [(una(r), i * .0625 - .5, r.uniform(-.55, .55), r.uniform(.25, .95), r.uniform(1.4, 2.6), r.uniform(0, 360)) for i in range(40)]

    def anima(self, t):
        k = self.k
        s = m.sin(t * 8 * m.pi)
        k.over = {0: (-30, -62, 20, -4), 1: (-36, -66 - 20 * s, -16, 4)}
        k.nod, k.brow, k.turn, k.lean = -7, -.7, 5 * m.sin(t * 4), -3
        for i, a in enumerate(self.gente[1:]):
            a.hop = .1 * abs(m.sin(m.pi * t * 2 + i))
        k.update(t)
        h = k.bones['elbow0'] @ Vector((0, -.30, .05))
        R = T(h.x, h.y + .015, h.z - .01) @ E(-16, 0, 0)
        for p, q in self.p:
            p.set(R @ q)
        for c, t0, dx, up, v, w in self.v:
            q = t - t0
            c.show(0 <= q < 1.0)
            if 0 <= q < 1.0:
                c.set(T(h.x * .4 + dx * q * 1.9, h.y + .16 + up * q - 1.5 * q * q, h.z - v * q) @ E(-60 + w * .1 + q * 300, w + q * 240) @ S(1.6))


class VascaS(F):
    """Bagno di fiches nella vasca coi piedini dorati."""
    citta = False
    fov = 52
    cam_ = ((0, 1, 0), (0, 1, 1))

    def prepara(self):
        stanza('Teal', 'Cream', 'Tiles', 'NeonGold', w=7, d=6, h=3.6)
        oro()
        y = self.y = 0
        z = self.z = .4
        for x in (-2.7, 2.7):
            Prop('PlantPot', x, 0, 2.4)
        Prop('Chandelier', 0, 3.9, 1.6)
        Prop('Vasca', 0, y, z, 0, 1.15)
        bpy.context.view_layer.update()
        for o in [o for o in bpy.context.scene.objects if o.name.startswith('Vasca') and o.type == 'MESH']:
            fiori = {i for i, s in enumerate(o.material_slots) if s.material.name.split('.')[0] not in ('White', 'Ottone')}
            o.data = o.data.copy()                             # via i fiori, al loro posto le fiches
            import bmesh
            b = bmesh.new()
            b.from_mesh(o.data)
            bmesh.ops.delete(b, geom=[q for q in b.faces if q.material_index in fiori], context='FACES')
            b.verts.ensure_lookup_table()
            visti, petali = set(), []
            for v in b.verts:                                  # restano solo i pezzi grossi: vasca, piedini, rubinetto
                if v.index in visti:
                    continue
                isola, coda = [], [v]
                visti.add(v.index)
                while coda:
                    q = coda.pop()
                    isola.append(q)
                    for e in q.link_edges:
                        w = e.other_vert(q)
                        if w.index not in visti:
                            visti.add(w.index)
                            coda.append(w)
                lati = [max(q.co[i] for q in isola) - min(q.co[i] for q in isola) for i in range(3)]
                bianco = all(o.material_slots[f.material_index].material.name.startswith('White') for q in isola for f in q.link_faces)
                if bianco and max(lati) * max(o.matrix_world.to_scale()) < .3:
                    petali += isola
            bmesh.ops.delete(b, geom=petali, context='VERTS')
            b.to_mesh(o.data)
            b.free()
        mucchio(-.05, y + .62, z, .80, .24, 620, 1.9, 6, lambda a, b: a > .18 and abs(b - z) < .16, 2.2, .33)
        r = random.Random(31)
        for i in range(420):
            a, q = r.uniform(0, 6.28), r.uniform(.75, 2.0)
            una(r).set(T(1.25 * q * m.sin(a), y + .012 + r.uniform(0, .03) * (2.2 - q), z + .8 * q * m.cos(a)) @ E(r.gauss(0, 9), r.uniform(0, 360), r.gauss(0, 9)) @ S(1.8))
        for x, n in ((-1.35, 26), (-1.52, 18), (1.42, 30), (1.25, 14), (1.6, 20)):
            pila(x, y, z + .35 * m.sin(x * 9), n, r.choice(('Fiche500', 'Fiche100', 'Fiche25')), 1.7, r)
        self.k = self.ricco(.28, y + .18, z, 270, 'Sit')
        self.sbirciano = [self.metti(-.75, y, z + 1.05, 165, 'Stand', chi=MAX, phase=2), self.metti(1.05, y, z + 1.15, 195, 'Stand', chi=ZOE, phase=3)]
        lamp(-1.2, 2.9, z - 2.0, 330, 'FFF1DF', .6), lamp(2.0, 2.6, z + 1.6, 170, 'FFC070', .5), lamp(.6, 1.5, z - 2.0, 60, 'FFF1DF', .5)
        self.piove(34, (-1.1, 1.1), (y + .8, y + 3.6), (z - .4, z + .4), (1.5, 2.4), 1.8)

    def frame(self, f):
        F.frame(self, f)
        for o, b, *_ in self.k.pieces:                         # le gambe stanno sotto le fiches
            if b == 'body' or b[:-1] in ('hip', 'knee', 'foot'):
                o.hide_render = True

    def anima(self, t):
        k, y, z = self.k, self.y, self.z
        k.lean, k.nod, k.turn, k.brow = -24, 6, -58 + 8 * m.sin(t * 3), -.6
        k.over = {0: (-150, -96, 0, -24), 1: (-96 - 16 * m.sin(t * 9), -30, 0, 16)}
        for i, a in enumerate(self.sbirciano):
            a.over = {0: (-150 - 9 * m.sin(t * 9 + i), -22, 0, -8), 1: (-150 + 9 * m.sin(t * 9 + i), -22, 0, 8)}
            a.hop = .09 * abs(m.sin(m.pi * t * 2 + i))
        self.cade(t)
        u = smooth(t / 2)
        self.cam.look((-1.2 + .9 * u, 1.95 - .15 * u, z - 2.9 + .5 * u), (.16, 1.0, z), self.fov)


class TronoS(F):
    """Il trono del Principale in cima a una montagna di fiches."""
    citta = False
    fov = 56
    cam_, cam2 = ((.9, .35, -3.6), (0, 1.0, 1.5)), ((-.2, 1.75, -1.55), (0, 1.90, 1.6))

    def prepara(self):
        salone(10, 9, 5, muro='Purple')
        mucchio(0, 0, 1.5, 3.0, 1.05, 4200, 1.9, 7, lambda a, b: abs(a) < .5 and 1.15 < b < 2.0)
        Prop('Trono', 0, .93, 1.7, 0, 1)
        self.k = self.ricco(0, 1.03, 1.52, 180, 'Sit')
        r = random.Random(44)
        for x, z, n in ((-.85, 1.0, 34), (-1.05, 1.3, 46), (.85, 1.0, 40), (1.08, 1.32, 30), (-.7, .75, 16), (.72, .72, 20)):
            pila(x, .55, z, n, r.choice(('Fiche500', 'Fiche500', 'Fiche100', 'Fiche25')), 1.9, r)
        for s in (-1, 1):
            self.metti(s * 1.75, .5, 2.2, 180 + s * 12, 'Cross', chi=BUTTAFUORI, phase=s)
        lamp(0, 4.0, -1.0, 493, 'FFE0B0', .5), lamp(-3.2, 2.6, .5, 290, 'FF7040', .4), lamp(3.2, 2.6, .5, 290, 'FFB050', .4), lamp(0, 2.6, 3.9, 200, 'FFB050', .4)
        self.piove(70, (-2.8, 2.8), (.4, 4.8), (-.6, 3.6), (1.0, 2.0), 1.9)
        self.c = Prop('Fiche500')

    def anima(self, t):
        k = self.k
        k.over = {0: (-34, -42, 0, -12), 1: (-52, -88, 0, 12)}
        k.nod, k.brow, k.turn = -4, -.8, 10 * m.sin(t * 2)
        k.update(t)
        p = k.bones['elbow1'] @ Vector((0, -.34, .02))         # una fiche gira in punta di dito
        self.c.set(T(p.x, p.y + .10, p.z) @ E(90, t * 900, 0) @ S(2))
        self.cade(t * .8)


class SpiderF(Spider):
    """Decappottabile piena fino all'orlo: volano via dietro."""
    corsa, fov = 1, 56

    def prepara(self):
        Spider.prepara(self)
        oro(.15)
        for a in self.q:
            for p in a.pieces:
                bpy.data.objects.remove(p[0])
        self.gente.clear()
        self.posti = ((RICCO_F, -.37, .26, -.26), (MAX, .37, .26, -.26), (ZOE, .0, .78, -1.2))
        self.q = [self.metti(0, 0, 0, 180, 'Sit', chi=c, phase=1.1 + i * 1.9) for i, (c, *_) in enumerate(self.posti)]
        r = random.Random(17)
        self.carico = []
        for i in range(900):                                   # mucchio sul baule e sui sedili dietro
            x, z = r.uniform(-.84, .84), r.uniform(-2.05, -.55)
            h = .98 + .50 * max(0, 1 - (x / .8) ** 2) * max(0, 1 - ((z + 1.35) / .75) ** 2)
            self.carico.append((una(r), T(x, h + r.uniform(-.05, .04), z) @ E(r.gauss(0, 24), r.uniform(0, 360), r.gauss(0, 24)) @ S(1.7)))
        for x in (-.55, -.3, -.05, .2, .45):                   # pile in piedi sul cofano
            for j in range(r.randrange(5, 15)):
                self.carico.append((Prop(r.choice(('Fiche500', 'Fiche100'))), T(x + r.uniform(-.006, .006), .985 + j * ALTA * 1.7, 1.15) @ E(0, r.uniform(0, 360)) @ S(1.7)))
        self.volo = [(una(r), r.uniform(-.7, .7), r.random(), r.uniform(.3, 1.6), r.uniform(-.9, .9), r.uniform(0, 360)) for _ in range(110)]
        for l, e in zip(self.l, (330, 260)):
            l.data.energy = e
        self.cio = Prop('Fiche500')

    def anima(self, t):
        self.via(t, 54 - 8.5 * t, 1.2 * m.sin(t * 9), .02 * abs(m.sin(t * 17)))
        a = self.q
        a[0].over = {0: (-58, -26, 8, 0), 1: (-118 - 10 * m.sin(t * 8), -18, 0, 26)}
        a[0].nod, a[0].brow = -5, -.7
        a[1].over = {i: (-150 - 12 * m.sin(t * 12 + i * 2), -22, 0, (i * 2 - 1) * 10) for i in (0, 1)}
        a[2].over = {i: (-150 - 12 * m.sin(t * 11 + i * 2), -22, 0, (i * 2 - 1) * 12) for i in (0, 1)}
        for p, q in self.carico:
            p.set(self.R @ q)
        for c, x, w, up, dx, g in self.volo:
            h = (t * 1.3 + w) % 1
            c.set(self.R @ T(x + dx * h, 1.15 + up * h * 1.4 - 1.5 * h * h, -1.3 - 6.5 * h) @ E(g + h * 900, g, h * 500) @ S(2.6))
        u = smooth(t / 2)
        self.occhio((2.3 - 1.5 * u, 2.1 + .55 * u, 3.1 - .35 * u), (0, 1.22, -.75), 2)

    def frame(self, f):
        H.frame(self, f * 1.)
        self.cio.set(self.q[0].bones['spine'] @ T(0, .90 - HIP, .262) @ E(86, 0, 0) @ E(0, 180) @ S(2.3))


class Mancia(F):
    """"Tieni il resto": la pila piega il cameriere."""
    citta = False
    fov = 50
    cam_, cam2 = ((.1, 1.45, -2.35), (0, 1.12, .8)), ((.02, 1.35, -1.9), (.02, 1.06, .8))

    def prepara(self):
        salone(muro='Petrolio')
        for x in (-2.1, -1.1, 1.1, 2.1):
            Prop('SlotMachine', x, 0, 3.4)
        self.k = self.ricco(-.50, 0, .8, 120, 'Stand')
        self.c = self.metti(.52, 0, .8, 250, 'Stand', chi='croupier', phase=2)
        r = random.Random(3)
        g = Mesh('Vassoio')
        g.lathe((0, 0, 0), [(.001, 0), (.2, 0), (.215, .018), (.205, .018), (.195, .006), (.001, .006)], 'Chrome', 40)
        self.v = Oggetto(g)
        self.p = []
        for x, z, n, v in ((0, 0, 34, 'Fiche500'), (-.11, .05, 24, 'Fiche100'), (.09, .07, 28, 'Fiche500'), (.03, -.10, 20, 'Fiche25')):
            self.p += pila(x, .008, z, n, v, 1.3, r)
        lamp(-.6, 2.5, -1.2, 246, 'FFF1DF', .4), lamp(2.2, 2.6, 1.6, 217, 'FF6050', .4), lamp(-2.2, 2.6, 1.6, 188, 'FFB050', .4)

    def anima(self, t):
        k, c = self.k, self.c
        u = min(1, max(0, t - .08) / .42) ** 2                   # la pila piomba giu'
        w = max(0, t - .5)
        giu = 0 if t < .5 else 1 - m.exp(-w * 6) * m.cos(w * 16)
        c.lean, c.nod, c.brow = 6 + 17 * giu, -14 * giu, 1.7 * min(1, giu)
        c.over = {i: (-58 + 26 * giu, -38 + 22 * giu, (1 - 2 * i) * 14, 0) for i in (0, 1)}
        if t > .9:
            c.x = .52 + .008 * m.sin(t * 60)
        z = smooth((t - .95) / .25)
        k.over = {0: (-30, -50, 0, -8), 1: (-66 * (1 - z) - 14, -30 * (1 - z) - 14 - 0 * z, 0, 6)}
        k.nod, k.brow, k.turn = -5, -.7, 52 * z
        c.update(t)
        a, b = (c.bones[f'elbow{i}'] @ Vector((0, -.32, .04)) for i in (0, 1))
        h = (a + b) / 2
        R = T(h.x, h.y + .03, h.z) @ E(0, 250) @ E(7 * giu, 0, 2 * m.sin(t * 30) * min(1, giu))
        self.v.set(R)
        for i, (p, q) in enumerate(self.p):
            p.set(T(0, 1.5 * (1 - u), 0) @ R @ q)


class TorreF(F):
    """Una pila alta come un palazzo, lui in cima. La camera scappa indietro."""
    centro, far, luci = (0, 62), 230, 46
    fov = 62
    cam_ = ((0, 1, 0), (0, 1, 1))

    def prepara(self):
        sky(**NOTTE2)
        neon(2.6)
        oro()
        libera(-.2, 57, 9, *AUTO)
        x, z = self.x, self.z = -.2, 57.
        self.y0 = suolo(x, z, 40)
        r, sc = random.Random(90), 26.
        y = self.y0
        self.alt = []
        for i in range(92):
            p = una(r, 'Fiche500' if i > 88 else None)
            self.alt.append((p, x + .10 * m.sin(i * .21) + r.uniform(-.05, .05), y, 0 if i == 91 else r.uniform(0, 360), sc))
            y += ALTA * sc
        self.top = y
        self.k = self.ricco(x, y, z, 180, 'Stand')
        lamp(x - 1.6, y + 2.4, z - 2.4, 260, 'FFF1DF', .5), lamp(x + 2.2, y + 1.6, z + 1.8, 150, '8FA8FF', .5)
        for h in (4, 11, 18):
            lamp(x - 4, self.y0 + h, z - 6, 2200, 'FFE0B0', .8)
        self.piove(90, (x - 8, x + 8), (self.y0, self.y0 + 32), (z - 14, z + 6), (3, 5), 3.2)
        for p, px, py, g, s in self.alt:
            p.set(T(px, py, z) @ E(0, g) @ S(s))

    def anima(self, t):
        k = self.k
        a = self.alt[-1]
        k.x = a[1]
        k.over = {i: (-88 - 62 * smooth((t - .2) / .3), -10, 0, (i * 2 - 1) * (30 - 8 * m.sin(t * 9))) for i in (0, 1)}
        k.nod, k.brow = -8, -.7
        self.cade(t)
        u = smooth((t - .35) / 1.45)
        y = self.top
        self.cam.look((self.x + .3 + 7 * u, y + 1.5 - 7.5 * u, self.z - 2.3 - 25 * u), (self.x, lerp(y + 1.1, y - 8.5, u), self.z), self.fov)


class StradaF(F):
    """Marciapiede, notte, cilindro storto e una fiche da 1."""
    centro, far, luci = (0, 10), 120, 30
    fov = 48
    cam_, cam2 = ((.5, 1.25, -2.9), (.02, .85, .6)), ((.1, 1.08, -1.95), (.03, .90, .6))

    def prepara(self):
        sky(**NOTTE2)
        neon()
        sgombra()
        libera(0, 7, 10, *AUTO)
        Prop('Cartone', 0, 0, .85, 12, .8)
        bpy.context.view_layer.update()
        self.k = self.metti(0, .02, .62, 180, 'Sit', chi=dict(IO, hair=10), phase=1.1)
        self.a = [self.metti(-.85, 0, 1.0, 145, 'Cross', chi=MAX, phase=2), self.metti(.85, 0, 1.0, 215, 'Cross', chi=ZOE, phase=3)]
        lamp(0, 3.2, -.9, 150, 'FFD8A0', .25, 'SPOT', (0, .4, .6), 70), lamp(-1.3, 1.8, -1.8, 110, 'FFF1DF', .4), lamp(1.8, 2.4, 2.2, 150, '7FA8FF', .5)
        self.c = Prop('Fiche1')

    def anima(self, t):
        k = self.k
        u = smooth((t - 1.35) / .15)
        k.over = {0: (-34, -36, 0, 0), 1: (-40 - 10 * u, -72 - 8 * u, 10, 26)}
        k.nod, k.turn, k.brow = 16 * (1 - u) - 2 * u, -6 * (1 - u), 1.1 - 1.9 * u
        k.update(t)
        p = k.bones['elbow1'] @ Vector((0, -.35, .03))
        self.c.set(T(p.x, p.y + .09, p.z - .03) @ E(-90, 0, 0) @ S(2.6))
        z = smooth((t - 1.75) / .15)
        for i, a in enumerate(self.a):
            a.nod, a.brow = 8, -.8
            a.turn = (2 * i - 1) * 8 + 20 * m.sin((t - 1.75) * 15) * z   # no, no, no


SCENE = dict(allin=Allin, passo=Passo, telefono=Telefono, ventaglio=Ventaglio, vasca=VascaS, trono=TronoS, spider=SpiderF, mancia=Mancia, torre=TorreF, ancora=Ancora, strada=StradaF)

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
    tot = round(d * FPS)
    for f in [int(q * (tot - 1)) for q in only] if only else range(tot):
        path = out / f'{f:04d}.jpg'
        if not path.exists():
            s.frame(f)
            bpy.context.scene.render.filepath = str(path)
            bpy.ops.render.render(write_still=True)
