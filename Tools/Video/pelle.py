"""Omini in un pezzo solo: i pezzi rigidi del gioco si fondono in un'unica pelle che si piega a spalle, gomiti, polsi, anche e ginocchia.

Ogni punto ruota attorno al giunto di una frazione dell'angolo: niente buchi e niente strozzature. Mani con dita vere che si chiudono.
"""
from gente import *
import bmesh

GOMITO, POLSO, PALMO, ALLARGA = ELBOW, .69, .585, 82                        # quote del braccio steso in giu'; apertura a riposo, in gradi
L1, L2 = 1.12 - GOMITO, GOMITO - POLSO
DITA = [(.046, 6, .118, .0158), (.0155, 2, .134, .0165), (-.0155, -2, .128, .0162), (-.045, -7, .104, .0148)]   # indice, medio, anulare, mignolo: z, ventaglio, lungo, raggio
NOCCHE = .532
POLLICE = Vector((-.012, .612, .046)), Vector((-.30, -.62, .72)).normalized(), .104, .0185
PRESE = dict(piatta=(4, 2, 4), rilassata=(20, 26, 10), coppa=(34, 36, 22), presa=(50, 56, 30), pugno=(82, 92, 48), indica=(82, 92, 48))


def sm(x):
    x = np.clip(x, 0, 1)
    return x * x * (3 - 2 * x)


def nm(M):
    return np.array(M)[:3, :3]


def rot(asse, gradi):
    """Rotazioni di Rodrigues, una per riga. asse (3,) o (n,3), gradi (n,)."""
    a = np.radians(np.asarray(gradi, float))
    k = np.broadcast_to(np.asarray(asse, float), (len(a), 3))
    return k, np.cos(a)[:, None], np.sin(a)[:, None]


def gira(P, asse, gradi, perno=(0, 0, 0)):
    k, c, s = rot(asse, gradi)
    p = P - np.asarray(perno, float)
    return p * c + np.cross(k, p) * s + k * (np.sum(k * p, 1)[:, None]) * (1 - c) + np.asarray(perno, float)


def asse_angolo(R):
    q = Matrix(np.asarray(R).tolist()).to_quaternion()
    if q.w < 0:
        q.negate()
    a, g = q.to_axis_angle()
    return np.array(a), m.degrees(g)


def E3(x, y=0, z=0):
    return nm(E(x, y, z))


# ---- forme chiuse, da fondere
def _mesh(bm):
    bmesh.ops.triangulate(bm, faces=bm.faces)
    bm.verts.index_update()
    r = np.array([v.co for v in bm.verts]), [[v.index for v in f.verts] for f in bm.faces]
    bm.free()
    return r


def palla(centro, raggi, n=20):
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=n, v_segments=n // 2, radius=1)
    P, F = _mesh(bm)
    return P * np.array(raggi) + np.array(centro), F


def tubo(a, b, ra, rb, n=14):
    """Capsula conica fra due punti."""
    a, b = Vector(a), Vector(b)
    q = Vector((0, 0, 1)).rotation_difference((b - a).normalized()).to_matrix()
    l, V, F = (b - a).length, [], []
    an = [(a_ - r_ * 0, 0) for a_, r_ in ()]
    file_ = [(-ra * m.cos(t), ra * m.sin(t)) for t in np.linspace(0, m.pi / 2, 5)[1:]] + [(l + rb * m.sin(t), rb * m.cos(t)) for t in np.linspace(0, m.pi / 2, 5)[:-1]]
    for h, r in file_:
        V += [a + q @ Vector((r * m.cos(w), r * m.sin(w), h)) for w in np.linspace(0, 2 * m.pi, n, endpoint=False)]
    V += [a + q @ Vector((0, 0, -ra)), a + q @ Vector((0, 0, l + rb))]
    k = len(file_)
    for i in range(k - 1):
        for j in range(n):
            j2 = (j + 1) % n
            F += [[i * n + j, i * n + j2, (i + 1) * n + j2], [i * n + j, (i + 1) * n + j2, (i + 1) * n + j]]
    for j in range(n):
        j2 = (j + 1) % n
        F += [[k * n, j2, j], [k * n + 1, (k - 1) * n + j, (k - 1) * n + j2]]
    return np.array([list(v) for v in V]), F


def fondi(pezzi, voxel, giri):
    """Unione a voxel dei pezzi chiusi, poi levigata. Torna punti e facce."""
    V, F, n = [], [], 0
    for P, f in pezzi:
        V.append(P)
        F += [[i + n for i in q] for q in f]
        n += len(P)
    me = bpy.data.meshes.new('fuso')
    me.from_pydata(np.concatenate(V).tolist(), [], F)
    o = bpy.data.objects.new('fuso', me)
    bpy.context.scene.collection.objects.link(o)
    r = o.modifiers.new('r', 'REMESH')
    r.mode, r.voxel_size, r.adaptivity = 'VOXEL', voxel, 0
    d = bpy.context.evaluated_depsgraph_get()
    d.update()
    e = o.evaluated_get(d).to_mesh()
    P = np.empty(len(e.vertices) * 3)
    e.vertices.foreach_get('co', P)
    P = P.reshape(-1, 3)
    Q = [list(p.vertices) for p in e.polygons]
    ed = np.empty(len(e.edges) * 2, int)
    e.edges.foreach_get('vertices', ed)
    bpy.data.objects.remove(o)
    ed = ed.reshape(-1, 2)
    P = leviga(P, ed, giri)
    return P, Q, ed


def leviga(X, ed, giri, k=.5):
    """Media coi vicini; per i punti alterna spinta e ritorno, cosi' non si sgonfia."""
    g = np.bincount(ed.ravel(), minlength=len(X)).astype(float)
    g[g == 0] = 1
    solo = X.ndim == 1
    Y = X[:, None] if solo else X
    for j in range(giri * (1 if solo else 2)):
        S_ = np.stack([np.bincount(ed[:, 0], Y[ed[:, 1], c], len(Y)) + np.bincount(ed[:, 1], Y[ed[:, 0], c], len(Y)) for c in range(Y.shape[1])], 1) / g[:, None]
        Y = Y + (k if solo or j % 2 == 0 else -k * 1.04) * (S_ - Y)
    return Y[:, 0] if solo else Y


_MANO = {}


def mano_forma():
    """Mano destra lungo il braccio steso: palmo verso -x, pollice verso +z."""
    if not _MANO:
        pz = [palla((0, .588, .002), (.030, .070, .064)), palla((-.004, .552, 0), (.028, .040, .066)), tubo((0, .78, 0), (0, .63, 0), .040, .036)]
        for z, v, l, r in DITA:
            d = Vector((0, -m.cos(m.radians(v)), m.sin(m.radians(v))))
            a = Vector((.002, NOCCHE + .02, z))
            pz.append(tubo(a, a + d * (l + .02 - r), r * 1.12, r * .92))
        a, d, l, r = POLLICE
        pz += [tubo(a - d * .02, a + d * (l - r), r * 1.2, r), palla((-.012, .60, .036), (.026, .045, .032))]
        P, F, ed = fondi(pz, .0032, 5)
        # a quale dito appartiene ogni punto, e quanto lungo il dito
        n = len(P)
        D, U = np.full((5, n), 9.), np.zeros((5, n))
        for j in range(5):
            if j < 4:
                z, v, l, r = DITA[j]
                a, d = np.array((.002, NOCCHE, z)), np.array((0, -m.cos(m.radians(v)), m.sin(m.radians(v))))
            else:
                a, d, l, r = np.array(POLLICE[0]), np.array(POLLICE[1]), POLLICE[2], POLLICE[3]
            u = (P - a) @ d
            D[j] = np.linalg.norm(P - a - np.clip(u, 0, l)[:, None] * d, axis=1)
            U[j] = u
        chi = D.argmin(0)
        _MANO['m'] = P, F, ed, chi, U[chi, np.arange(n)]
    return _MANO['m']


def chiudi(P, chi, U, gradi, apri=0, poll=None):
    """Piega le dita. gradi: tre angoli per tutte, oppure uno per dito (4) con poll per il pollice."""
    P = P.copy()
    for j in range(4):
        z, v, l, r = DITA[j]
        g = gradi[j] if isinstance(gradi[0], (tuple, list, np.ndarray)) else gradi
        d = np.array((0, -m.cos(m.radians(v)), m.sin(m.radians(v))))
        a = np.array((.002, NOCCHE, z))
        q = np.nonzero((chi == j) & (U > -.03))[0]
        if not len(q):
            continue
        ax = np.cross((-1, 0, 0), d)                                        # porta il dito verso il palmo
        for s_, an in ((l * .70, g[2]), (l * .38, g[1]), (0, g[0])):
            w = sm((U[q] - s_ + .012) / .024)
            P[q] = gira(P[q], ax, -an * w, a + d * s_)
        if apri:
            P[q] = gira(P[q], (1, 0, 0), np.full(len(q), 0.) + apri * (1.5 - j) / 1.5 * sm((U[q] + .01) / .03), a)
    q = np.nonzero((chi == 4) & (U > -.02))[0]
    a, d, l, r = np.array(POLLICE[0]), np.array(POLLICE[1]), POLLICE[2], POLLICE[3]
    p0, p1, p2 = poll or (0, 0, 0)                                          # verso il palmo, piega della punta, verso le dita
    ax = np.cross((-1, 0, 0), d)
    ax /= np.linalg.norm(ax)
    P[q] = gira(P[q], ax, -p1 * sm((U[q] - l * .5 + .012) / .024), a + d * l * .5)
    w = sm((U[q] + .015) / .03)
    P[q] = gira(P[q], (0, 1, 0), -p0 * w, a)
    P[q] = gira(P[q], (1, 0, 0), p2 * w, a)
    return P


def lineare(h):
    v = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return [x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4 for x in v]


# ---- stoffe e pelle con un po' di grana
def grana(hexa, tipo, kd=0, secondo=None):
    """La tinta del gioco con sopra una trama che segue il corpo (attributo 'riposo')."""
    nome = f'G{tipo}{hexa}{kd}{secondo or ""}'
    if nome in bpy.data.materials:
        return bpy.data.materials[nome]
    if kd:
        mt = stoffa(hexa, kd, secondo).copy()
        mt.name = nome
    else:
        mt = bpy.data.materials.new(nome)
        mt.use_nodes = True
    nd, ln = mt.node_tree.nodes, mt.node_tree.links
    b = next(n for n in nd if n.type == 'BSDF_PRINCIPLED')
    mt.diffuse_color = (*lineare(hexa), 1)
    if not kd:
        b.inputs['Base Color'].default_value = (*lineare(hexa), 1)
    for n in nd:
        if n.type == 'MAPPING':
            n.inputs['Scale'].default_value = [v * 1.7 for v in n.inputs['Scale'].default_value]
    if tipo == 'liscio':
        b.inputs['Roughness'].default_value = .5
        return mt
    at = nd.new('ShaderNodeAttribute')
    at.attribute_name = 'riposo'
    no, no2, mx, bu = nd.new('ShaderNodeTexNoise'), nd.new('ShaderNodeTexNoise'), nd.new('ShaderNodeMath'), nd.new('ShaderNodeBump')
    ln.new(at.outputs['Vector'], no.inputs['Vector']), ln.new(at.outputs['Vector'], no2.inputs['Vector'])
    if tipo == 'pelle':
        no.inputs['Scale'].default_value, no2.inputs['Scale'].default_value = 90, 9
        bu.inputs['Strength'].default_value, bu.inputs['Distance'].default_value = .06, .004
        b.inputs['Roughness'].default_value = .46
        b.inputs['Subsurface Weight'].default_value = .18
        b.inputs['Subsurface Radius'].default_value = (.035, .012, .006)
        b.inputs['Subsurface Scale'].default_value = 1
    else:
        no.inputs['Scale'].default_value, no2.inputs['Scale'].default_value = 260, 11
        no2.inputs['Distortion'].default_value = .8
        bu.inputs['Strength'].default_value, bu.inputs['Distance'].default_value = .30, .010
        b.inputs['Roughness'].default_value = .88
        if 'Sheen Weight' in b.inputs:
            b.inputs['Sheen Weight'].default_value, b.inputs['Sheen Roughness'].default_value = .06, .5
    mx.operation = 'MULTIPLY_ADD'
    ln.new(no.outputs['Fac'], mx.inputs[0])
    mx.inputs[1].default_value = .22
    ln.new(no2.outputs['Fac'], mx.inputs[2]), ln.new(mx.outputs[0], bu.inputs['Height']), ln.new(bu.outputs[0], b.inputs['Normal'])
    return mt


TESSUTI = ('Cloth', 'Collar', 'Pants', 'Skirt', 'Hat', 'Under', 'Apron', 'Trim', 'Band')
TONDI = ('Head', 'Lid', 'Beanie', 'Foot', 'Hood', 'Moustache', 'Walrus', 'Beard', 'Pencil', 'Bun', 'Curly', 'Crop', 'Waves', 'Afro', 'Bob', 'LongHair', 'Ponytail', 'Quiff', 'Mullet', 'Cap', 'FlatCap', 'PoliceCap', 'Bucket', 'NeckRoll', 'Scarf', 'Cheeks', 'Pupils', 'Blink', 'Thinning', 'Brow')


class Pelle(Omino):
    """Omino in un blocco solo.

    dita[i]: nome in PRESE, oppure (tre angoli, pollice). meta[i]: dict(p=punto del palmo nel mondo, R=orientamento 3x3 facoltativo, polo=verso del gomito).
    """
    bozza = False                                                           # True: solo ossa e mani, niente pelle (passi intermedi)

    def __init__(self, *a, **k):
        self.pelli = []
        self.gambe, self.piedi, self.bacino = {}, {}, (0, 0, 0)
        self.dita = {0: 'rilassata', 1: 'rilassata'}
        self.meta, self.polso, self.ruota = {}, {}, {}
        self.sguardo = (0, 0)
        super().__init__(*a, **k)
        self._cuci()
        self.update(0)

    # ---- costruzione
    def _cuci(self):
        l = self.l
        secondo = TOPS[l['tone'] - 1] if l['tone'] and l['tone'] - 1 != l['top'] else '34548C' if _light_(l) else 'E9DFC8'
        gruppi, resta, sciolti = {}, [], []
        for pz in self.pieces:
            o, osso, off, bs = pz
            nome = o.name.split('.')[0]
            for mt_ in range(len(o.data.materials)):
                pass
            if osso.rstrip('01') in ('head', 'eyes', 'lids', 'brow', 'foot'):
                if nome.startswith(TONDI):
                    o.data.use_auto_smooth = False
                    for p in o.data.polygons:
                        p.use_smooth = True
                    md = o.modifiers.new('s', 'SUBSURF')
                    md.levels = md.render_levels = 1
                self._veste(o, l, secondo)
                resta.append(pz)
                continue
            M_ = np.array(off @ CI @ bs)
            s_ = 2 * int(osso[-1]) - 1 if osso[-1] in '01' else 0
            sp = {'arm': (.2 * s_, 1.12, 0), 'elbow': (.2 * s_, GOMITO, 0), 'hip': (.112 * s_, HIP, 0), 'knee': (.112 * s_, KNEE, 0), 'spine': (0, HIP, 0), 'body': (0, 0, 0)}[osso.rstrip('01')]
            P = np.array([v.co for v in o.data.vertices]) @ M_[:3, :3].T + M_[:3, 3] + np.array(sp)
            braccio = osso.rstrip('01') in ('arm', 'elbow')
            facce = [list(p.vertices) for p in o.data.polygons]
            if np.linalg.det(M_[:3, :3]) < 0:
                facce = [f[::-1] for f in facce]
            # isole chiuse dello stesso materiale
            padre = list(range(len(P)))

            def cerca(a):
                while padre[a] != a:
                    padre[a] = padre[padre[a]]
                    a = padre[a]
                return a
            for f in facce:
                for v in f[1:]:
                    padre[cerca(v)] = cerca(f[0])
            rad = np.array([cerca(i) for i in range(len(P))])
            mat = [mt.name for mt in source_mat(nome)]
            per = {}
            for f, p in zip(facce, o.data.polygons):
                per.setdefault(rad[f[0]], []).append((f, mat[p.material_index]))
            for r, ff in per.items():
                lati = {}
                for f, _ in ff:
                    for a_, b_ in zip(f, f[1:] + f[:1]):
                        q = (min(a_, b_), max(a_, b_))
                        lati[q] = lati.get(q, 0) + 1
                chiuso = all(v == 2 for v in lati.values()) and len({k_ for _, k_ in ff}) == 1
                idx = sorted({v for f, _ in ff for v in f})
                rim = {v: i for i, v in enumerate(idx)}
                PP, FF, k_ = P[idx].copy(), [[rim[v] for v in f] for f, _ in ff], ff[0][1]
                if braccio and k_ == 'Palm':
                    continue                                                # al suo posto la mano con le dita
                if braccio:
                    b_ = PP - np.array((.2 * s_, 0, 0))
                    t_ = np.interp(b_[:, 1], (.60, .66, .80, .95), (.84, .84, .93, 1))      # la manica si stringe al polso
                    b_[:, 0] *= t_
                    b_[:, 2] *= t_
                    PP = self._apri(b_, s_)
                fuso = chiuso and len(idx) > 100 and (braccio or nome.startswith(('Torso', 'Belly', 'Thigh', 'Shin', 'Suit')) and k_ in ('Cloth', 'Under', 'Pants', 'Skin'))
                quando = self.quando[o.name]
                if fuso and quando == 0:
                    gruppi.setdefault(k_, []).append((PP, FF))
                    if braccio and nome.startswith(('Fore', 'Semi')) and k_ in ('Cloth', 'Under'):
                        bm = bmesh.new()                                    # il polsino arrotolato
                        bmesh.ops.create_cone(bm, cap_ends=True, segments=24, radius1=.056, radius2=.060, depth=.046)
                        bmesh.ops.bevel(bm, geom=[e for e in bm.edges if len({round(v.co.z, 3) for v in e.verts}) == 1], offset=.012, segments=3, affect='EDGES')
                        Pc, Fc = _mesh(bm)
                        Pc = np.stack([Pc[:, 0], -Pc[:, 2] + .640, Pc[:, 1]], 1)
                        gruppi[k_].append((self._apri(Pc, s_), Fc))
                else:
                    sciolti.append((nome, k_, PP, FF, osso, quando))
            bpy.data.objects.remove(o)
        if 'Pants' in gruppi:
            gruppi['Pants'].append(palla((0, .665, 0), (.205, .13, .155)))
        elif l['style'] in (4, 5, DRESS) and 'Skin' in gruppi:
            pass
        self.pieces = resta
        for k_, pz in gruppi.items():
            P, F, ed = fondi(pz, .0075, 4)
            self._aggiungi('Pelle' + k_, k_, P, F, ed, secondo, 1)
        for nome, k_, PP, FF, osso, quando in sciolti:
            ed = np.array(sorted({(min(a_, b_), max(a_, b_)) for f in FF for a_, b_ in zip(f, f[1:] + f[:1])}))
            self._aggiungi(nome, k_, PP, FF, ed, secondo, 0, osso, quando)
        P, F, ed, chi, U = mano_forma()
        for i in (0, 1):
            self._aggiungi(f'Mano{i}', 'Palm', P, F if i else [f[::-1] for f in F], ed, secondo, 0, f'elbow{i}', 0, mano=i)

    def _apri(self, b_, s_):
        """Dal braccio steso in giu' (attorno a x=0) alla posa a riposo, braccia aperte."""
        R0 = E3(0, 0, s_ * ALLARGA)
        return (b_ - np.array((0, 1.12, 0))) @ R0.T + np.array((.2 * s_, 1.12, 0))

    def _veste(self, o, l, secondo):
        nome = o.name.split('.')[0]
        mat = [mt.name for mt in source_mat(nome)]
        P = np.array([v.co for v in o.data.vertices], np.float32)
        at = o.data.attributes.new('riposo', 'FLOAT_VECTOR', 'POINT')
        k = np.abs(np.diagonal(np.array(o.matrix_world))[:3]).max() or 1
        at.data.foreach_set('vector', (P * (1 if P.ptp() < 5 else .01)).ravel())
        for i, k_ in enumerate(mat):
            if k_ in TESSUTI:
                o.data.materials[i] = grana(tinta(k_, l), 'stoffa', disegno(k_, l), secondo)
            elif k_ in ('Skin', 'Lid', 'Palm'):
                o.data.materials[i] = grana(tinta(k_, l), 'pelle')

    def _aggiungi(self, nome, k_, P, F, ed, secondo, fuso, osso='', quando=0, mano=None):
        l = self.l
        me = bpy.data.meshes.new(nome)
        R = P
        if mano is not None:
            s_ = 2 * mano - 1
            R = self._apri(P * np.array((s_, 1, 1)), s_)
        me.from_pydata((R @ np.array(C)[:3, :3].T).tolist(), [], F)
        me.polygons.foreach_set('use_smooth', [True] * len(F))
        at = me.attributes.new('riposo', 'FLOAT_VECTOR', 'POINT')
        at.data.foreach_set('vector', R.astype(np.float32).ravel())
        uv = me.uv_layers.new(name='UVMap')
        vi = np.empty(len(me.loops), int)
        me.loops.foreach_get('vertex_index', vi)
        uv.data.foreach_set('uv', np.stack([R[vi, 0] + .7 * R[vi, 2], R[vi, 1] + .25 * R[vi, 2]], 1).astype(np.float32).ravel())
        o = bpy.data.objects.new(nome, me)
        bpy.context.scene.collection.objects.link(o)
        me.materials.append(grana(tinta(k_, l), 'stoffa', disegno(k_, l), secondo) if k_ in TESSUTI else grana(tinta(k_, l), 'pelle') if k_ in ('Skin', 'Palm') else grana(tinta(k_, l), 'liscio'))
        if not fuso and mano is None and nome.startswith(TONDI):
            md = o.modifiers.new('s', 'SUBSURF')
            md.levels = md.render_levels = 1
        self.pieces.append((o, 'body', Matrix.Identity(4), Matrix.Identity(4)))
        self.quando[o.name] = quando
        # pesi
        x, y, z = R.T
        d = dict(o=o, R=R, lati=[], mano=mano)
        rigido = osso.rstrip('01')
        d['schiena'] = np.ones(len(R)) if rigido in ('arm', 'elbow') else sm((y - .60) / .34)
        d['collo'] = sm((y - 1.17) / .10) if nome == 'Throat' else .0 * y
        for i in (0, 1):
            s_ = 2 * i - 1
            R0 = E3(0, 0, s_ * ALLARGA)
            L = (R - np.array((.2 * s_, 1.12, 0))) @ R0 + np.array((0, 1.12, 0))      # braccio steso in giu', attorno a x=0
            r_ = np.hypot(L[:, 0], L[:, 2])
            ws = sm((1.12 - L[:, 1] + .10) / .21) * (1 - sm((r_ - .10) / .09) * (L[:, 1] > .98)) * (x * s_ > .02)
            if mano is not None or rigido in ('arm', 'elbow'):
                ws = np.where(x * s_ > 0, np.maximum(ws, 1. if mano is not None else ws), 0)
            we = sm((GOMITO + .055 - L[:, 1]) / .11) * (ws > .5)
            wg = sm((HIP + .06 - y) / .15) * sm(x * s_ / .05 + .35) * (1 if y.min() < .75 and rigido not in ('spine', 'arm', 'elbow', 'body') else 0) if fuso or rigido in ('hip', 'knee') else 0 * y
            if fuso and k_ != 'Pants' and k_ != 'Skin' or fuso and k_ == 'Skin' and y.min() > .5:
                wg = 0 * y
            wk = sm((KNEE + .05 - y) / .10) * (wg > .5)
            if fuso:
                ws, we, wg, wk = (leviga(w.astype(float), ed, n_) for w, n_ in ((ws, 16), (we, 3), (wg, 5), (wk, 3)))
            d['lati'].append((L, ws, we, wg, wk))
        if nome in ('Skirt', 'DressSkirt') or nome.startswith('Tail'):
            d['gonna'] = sm((.64 - y) / .25)
        if mano is not None:
            d['forma'] = mano_forma()
        self.pelli.append(d)

    # ---- posa
    def presa(self, i):
        q = self.dita[i]
        if isinstance(q, str):
            g = PRESE[q]
            k = min(1, g[0] / 60)
            poll = (38 * k, 20 * k, 10 * k)
            return ([(6, 4, 4)] + [g] * 3 if q == 'indica' else g), poll
        return q

    def _ik(self, i, sp):
        """Due ossa e un polso: dal punto del palmo agli angoli. Spazio del busto."""
        s_ = 2 * i - 1
        q = self.meta[i]
        inv = sp.inverted()
        p = np.array(inv @ Vector(q['p']))
        R = q.get('R')
        if R is not None:
            R = nm(inv) @ np.asarray(R, float)
            R, _ = _orto(R)
        S_ = np.array((.2 * s_, 1.12 - HIP, 0))
        W_ = p - (R @ np.array((-.018 * s_, PALMO - POLSO, 0)) if R is not None else 0)
        for giro in range(1 if R is not None else 4):
            v = W_ - S_
            d_ = np.linalg.norm(v)
            k = min(1.35, max(1, d_ / (.985 * (L1 + L2))))
            a, b = L1 * k, L2 * k
            d2 = min(d_, a + b - 1e-4)
            d2 = max(d2, abs(a - b) + .03)
            u = v / max(d_, 1e-6)
            polo = np.array(q.get('polo', (.55 * s_, -.75, -.35)), float)
            h = polo - u * (polo @ u)
            h /= max(np.linalg.norm(h), 1e-6)
            co = (a * a + d2 * d2 - b * b) / (2 * a * d2)
            co = max(-1, min(1, co))
            el = S_ + u * a * co + h * a * m.sqrt(1 - co * co)
            su = (el - S_) / a
            giu = (S_ + u * d2 - el) / b
            y_ = -su
            z_ = -(h - su * (h @ su))
            z_ /= max(np.linalg.norm(z_), 1e-6)
            Ra = np.stack([np.cross(y_, z_), y_, z_], 1)
            ang = m.degrees(m.acos(max(-1, min(1, float(su @ giu)))))
            Rb = E3(-ang)
            if R is None:
                fl = self.polso.get(i, (0, 0, 0))
                W_ = p - Ra @ Rb @ E3(0, fl[1] * s_, 0) @ E3(fl[0], 0, fl[2] * s_) @ np.array((-.018 * s_, PALMO - POLSO, 0))
        return Ra, ang, R, k

    def _gambe(self, b):
        """gambe[i] = (anca avanti, anca fuori, ginocchio, caviglia); piedi[i] = (x, y, z, giro) nel mondo: il piede resta li'."""
        corpo = b['body']
        for i in (0, 1):
            s_ = 2 * i - 1
            if i in self.piedi:
                x, y, z, g = (*self.piedi[i], 0)[:4]
                v = np.array(corpo.inverted() @ Vector((x, y + ANKLE * self.alto, z))) - np.array((.112 * s_, HIP, 0))
                a, c = HIP - KNEE, KNEE - ANKLE
                d = min(max(np.linalg.norm(v), .12), a + c - 1e-3)
                u = v / max(np.linalg.norm(v), 1e-6)
                av = np.array((.12 * s_, 0, 1.))
                h = av - u * (av @ u)
                h /= np.linalg.norm(h)
                co = max(-1, min(1, (a * a + d * d - c * c) / (2 * a * d)))
                kn = u * a * co + h * a * m.sqrt(1 - co * co)
                y_ = -kn / a
                z_ = h - y_ * (h @ y_)
                z_ /= np.linalg.norm(z_)
                Ra = np.stack([np.cross(y_, z_), y_, z_], 1)
                giu = (u * d - kn) / c
                an = m.degrees(m.acos(max(-1, min(1, float(-y_ @ giu)))))
                b[f'hip{i}'] = corpo @ Matrix.Translation((.112 * s_, HIP, 0)) @ Matrix(Ra.tolist()).to_4x4()
                b[f'knee{i}'] = b[f'hip{i}'] @ Matrix.Translation((0, KNEE - HIP, 0)) @ E(an, 0, 0)
                q = b[f'knee{i}'] @ Vector((0, ANKLE - KNEE, 0))
                b[f'foot{i}'] = Matrix.Translation(q) @ E(getattr(self, 'tacco', {}).get(i, 0), self.yaw + g * s_, 0)
            elif i in self.gambe:
                av, fu, gi, ca = self.gambe[i]
                b[f'hip{i}'] = corpo @ T(s_ * .112, HIP, 0) @ E(-av, 0, s_ * fu)
                b[f'knee{i}'] = b[f'hip{i}'] @ T(0, KNEE - HIP, 0) @ E(gi, 0, 0)
                b[f'foot{i}'] = b[f'knee{i}'] @ T(0, ANKLE - KNEE, 0) @ E(ca, 0, 0)
            else:
                continue
            for o, osso, off, bs in self.pieces:
                if osso == f'foot{i}':
                    o.matrix_world = C @ b[osso] @ off @ CI @ bs

    def update(self, t):
        x, h, z = self.x, self.hop, self.z
        self.x, self.hop, self.z = x + self.bacino[0], h + self.bacino[1], z + self.bacino[2]
        super().update(t)
        self.x, self.hop, self.z = x, h, z
        if not self.pelli:
            return
        b = self.bones
        self._gambe(b)
        corpo, sp, te = b['body'], b['spine'], b['head']
        ic = corpo.inverted()
        Rsp = nm(ic @ sp)
        Rsp, _ = _orto(Rsp)
        asp, gsp = asse_angolo(Rsp)
        Rte, _ = _orto(nm(sp.inverted() @ te))
        ate, gte = asse_angolo(Rte)
        if self.sguardo != (0, 0):
            for o, osso, off, bs in self.pieces:
                if osso == 'eyes':
                    o.matrix_world = C @ b['eyes'] @ T(self.sguardo[0], self.sguardo[1], 0) @ off @ CI @ bs
        lati = []
        for i in (0, 1):
            s_ = 2 * i - 1
            if i in self.meta:
                Ra, ang, Rm, k = self._ik(i, sp)
                Rb = E3(-ang)
            else:
                Ra, _ = _orto(nm(sp.inverted() @ b[f'arm{i}']))
                Re, _ = _orto(nm(b[f'arm{i}'].inverted() @ b[f'elbow{i}']))
                Rb, Rm, k = Re, None, 1
            Rf = Ra @ Rb
            if Rm is None:
                fl = self.polso.get(i, (-6, 0, 0))
                rel = E3(0, fl[1] * s_, 0) @ E3(fl[0], 0, fl[2] * s_)
            else:
                rel = Rf.T @ Rm
            q = Matrix(rel.tolist()).to_quaternion()
            rollio = 2 * m.degrees(m.atan2(q.y, q.w))
            rollio = (rollio + 180) % 360 - 180
            Rr = E3(0, rollio, 0)
            aw, gw = asse_angolo(Rr.T @ rel)
            ab, gb = asse_angolo(Rb)
            R0 = E3(0, 0, s_ * ALLARGA)
            # spalla: prima la direzione, poi la torsione lungo il braccio
            d0, d1 = R0 @ np.array((0, -1, 0)), Ra @ np.array((0, -1, 0))
            ax = np.cross(d0, d1)
            n_ = np.linalg.norm(ax)
            gs = m.degrees(m.atan2(n_, float(d0 @ d1)))
            ax = ax / n_ if n_ > 1e-6 else np.array((1., 0, 0))
            Rs = np.array(Matrix.Rotation(m.radians(gs), 3, Vector(ax)))
            tw = (Rs @ R0).T @ Ra
            tors = m.degrees(m.atan2(tw[0, 2], tw[0, 0]))
            su = .035 * sm(np.array((d1[1] + .35) / 1.2)) + 0.
            lati.append(dict(ax=ax, gs=gs, R0=R0, tors=tors, ab=ab, gb=gb, rollio=rollio, aw=aw, gw=gw, k=k, su=float(su), alza=float(sm(np.array((d1[1] + .1) / 1.0)))))
            M_ = corpo @ Matrix.Translation((0, HIP, 0)) @ Matrix(Rsp.tolist()).to_4x4() @ Matrix.Translation((.2 * s_, 1.12 - HIP + float(su), 0))
            M_ = M_ @ Matrix(Ra.tolist()).to_4x4() @ Matrix.Translation((0, -L1 * k, 0)) @ Matrix(Rb.tolist()).to_4x4() @ Matrix.Translation((0, -L2 * k, 0)) @ Matrix(rel.tolist()).to_4x4()
            b[f'mano{i}'] = M_                                              # origine al polso, come il braccio steso in giu'
        for d in () if Pelle.bozza else self.pelli:
            if d['o'].hide_render:
                continue
            X = d['R'].copy()
            n = len(X)
            for i in (0, 1):
                s_, g = 2 * i - 1, lati[i]
                L, ws, we, wg, wk = d['lati'][i]
                q = np.nonzero(ws > 1e-4)[0]
                if len(q) and (d['mano'] is None or d['mano'] == i):
                    if d['mano'] is not None:
                        P, F, ed, chi, U = d['forma']
                        gr, po = self.presa(i)
                        p = chiudi(P, chi, U, gr, 0, po) * np.array((s_, 1, 1))
                        q = np.arange(n)
                    else:
                        p = L[q].copy()
                    y0 = p[:, 1].copy() if d['mano'] is None else d['forma'][0][:, 1]
                    w = ws[q]
                    p = gira(p, g['aw'], g['gw'] * sm((POLSO + .03 - y0) / .06) * (w > .5), (0, POLSO, 0))
                    p = gira(p, (0, 1, 0), g['rollio'] * sm((GOMITO - .01 - y0) / (GOMITO - POLSO)) * (w > .5))
                    if g['k'] > 1:
                        p[:, 1] = np.where(y0 > POLSO, 1.12 - (1.12 - p[:, 1]) * (1 + (g['k'] - 1) * w), p[:, 1] - (1.12 - POLSO) * (g['k'] - 1))
                    gk = 1.12 - L1 * g['k']
                    p = gira(p, g['ab'], g['gb'] * we[q], (0, gk, 0))
                    p = gira(p, (0, 1, 0), g['tors'] * sm((1.10 - y0) / (L1 * .9)) * w)
                    p = (p - np.array((0, 1.12, 0))) @ g['R0'].T
                    p *= (1 - .42 * g['alza'] * 4 * w * (1 - w))[:, None]      # a braccio alzato l'ascella rientra
                    p = gira(p, g['ax'], g['gs'] * w) + np.array((.2 * s_, 1.12, 0))
                    p[:, 1] += g['su'] * w
                    X[q] = p
                q = np.nonzero(wg > 1e-4)[0]
                if len(q):
                    Rh, _ = _orto(nm(ic @ b[f'hip{i}']))
                    Rk, _ = _orto(nm(b[f'hip{i}'].inverted() @ b[f'knee{i}']))
                    ah, gh = asse_angolo(Rh)
                    ak, gk_ = asse_angolo(Rk)
                    p = gira(X[q], ak, gk_ * wk[q], (.112 * s_, KNEE, 0))
                    X[q] = gira(p, ah, gh * wg[q], (.112 * s_, HIP, 0))
            if 'gonna' in d:                                                # la gonna segue le gambe a meta'
                for i in (0, 1):
                    s_ = 2 * i - 1
                    Rh, _ = _orto(nm(ic @ b[f'hip{i}']))
                    ah, gh = asse_angolo(Rh)
                    X = gira(X, ah, gh * .7 * d['gonna'] * sm(d['R'][:, 0] * s_ / .16 + .5), (.112 * s_, HIP, 0))
            if d['collo'].any():
                X = gira(X, ate, gte * d['collo'], (0, NECK, 0))
            X = gira(X, asp, gsp * d['schiena'], (0, HIP, 0))
            d['o'].data.vertices.foreach_set('co', (X @ np.array(C)[:3, :3].T).astype(np.float32).ravel())
            d['o'].data.update()

    def via(self, si):
        for o, *_ in self.pieces:
            o.hide_render = si


def _light_(l):
    h = BLUE if l['style'] >= POLICE else TOPS[l['top']]
    return sum(int(h[i:i + 2], 16) for i in (0, 2, 4)) > 400


def _orto(R):
    U, s, V = np.linalg.svd(np.asarray(R, float))
    Q = U @ V
    if np.linalg.det(Q) < 0:
        U[:, -1] *= -1
        Q = U @ V
    return Q, s


_MAT = {}


def source_mat(nome):
    """I nomi dei materiali come nell'FBX."""
    if nome not in _MAT:
        o = next(o for o in source('Extras').objects if o.name.split('.')[0] == nome)

        class N:
            def __init__(self, s):
                self.name = s
        _MAT[nome] = [N(mt.name.split('.')[0]) for mt in o.data.materials]
    return _MAT[nome]


def verso(giu, palmo):
    """Orientamento della mano: dove puntano le dita e dove guarda il palmo (mano destra, i=1). Colonne x, y, z della mano."""
    y = -np.array(giu, float)
    y /= np.linalg.norm(y)
    x = -np.array(palmo, float)
    x -= y * (x @ y)
    x /= np.linalg.norm(x)
    return np.stack([x, y, np.cross(x, y)], 1)


def verso_s(giu, palmo):
    """Come sopra per la sinistra (i=0), che e' specchiata: il palmo guarda +x."""
    y = -np.array(giu, float)
    y /= np.linalg.norm(y)
    x = np.array(palmo, float)
    x -= y * (x @ y)
    x /= np.linalg.norm(x)
    return np.stack([x, y, np.cross(x, y)], 1)
