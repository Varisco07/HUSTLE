"""Il gigante delle fiches, in piedi, e il suo trono grande: personaggio originale, solo modello (non e' montato nel gioco).

blender -b --factory-startup --python-exit-code 1 -P gigante.py -- [cartella dei provini] [campioni]
Guarda verso z+, metri, origine a terra. Salva .blend e .fbx in Tools/Blender/Modelli.
"""
import math as m, pathlib, random, sys
H = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(H), str(H / 'city')]
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
import preview, surfaces
from kit import Mesh, TAU, to_blender, arch

ROOT = H.parents[2]; OUT = H.parent / 'Modelli'; PEZZI = []
NUOVI = ('PelleViola', 'PelleViolaScura', 'PeloRosso', 'PeloScuro', 'PeloChiaro', 'Gilet', 'Riga', 'Camicia', 'Pantaloni', 'Lente', 'Cuoio', 'Lucido', 'Sigaro', 'Brace', 'Cicatrice', 'AcciaioLiscio', 'OroLiscio', 'Mantello', 'Ferro')
SEDUTO = False                                          # seduto: stesso corpo, gambe e braccia per il trono
GIU = Vector((0, -.24, .10)); COLLO = Vector((0, 2.035, -.03))
COLORI = ('Rosso', 'Ocra', 'Turchese', 'Purple', 'Green', 'Orange')      # le sei fiches


def unity(v):
    return (-v[0], v[2], -v[1])


def posa(M):
    o = M.build(surfaces.blender); PEZZI.append(o); return o


def fuso(name, prims, mat, voxel=.017, giri=5):
    """Carne e stoffa: ellissoidi e salsicciotti fusi in una pelle sola e lisciati. Restituisce l'oggetto e il suo albero per appoggiarci sopra le cose."""
    M = Mesh(name)
    for p in prims:
        if len(p) == 2:
            M.ball(p[0], p[1], mat, 28, 18)
        else:
            a, b, ra, rb = p; M.cyl(a, b, ra, mat, rb, 24); M.ball(a, ra, mat, 24, 14); M.ball(b, rb, mat, 24, 14)
    o = M.build(surfaces.blender); bpy.context.view_layer.objects.active = o
    r = o.modifiers.new('r', 'REMESH'); r.mode = 'VOXEL'; r.voxel_size = voxel; r.use_smooth_shade = True
    s = o.modifiers.new('s', 'SMOOTH'); s.iterations = giri; s.factor = .5
    d = o.modifiers.new('d', 'DECIMATE'); d.ratio = .3
    g = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(o.evaluated_get(g)); o.modifiers.clear(); o.data = me
    me.materials.clear(); me.materials.append(surfaces.blender(mat))
    for f in me.polygons:
        f.use_smooth = True; f.material_index = 0
    PEZZI.append(o)
    return o, BVHTree.FromPolygons([v.co for v in me.vertices], [f.vertices for f in me.polygons])


def tocca(tree, a, d):
    """Dove un raggio da a verso d incontra la pelle: punto e normale."""
    h = tree.ray_cast(Vector(to_blender(a)), Vector(to_blender(d)).normalized()); assert h[0] is not None, (a, d)
    return Vector(unity(h[0])), Vector(unity(h[1]))


def fiche(M, c, n, r, tone, h=.03, edge='Avorio', gira=0.):
    """Una fiche nello spazio: centro, verso della faccia, raggio."""
    n = Vector(n).normalized(); u = n.cross(Vector((0, 1, 0)) if abs(n.y) < .9 else Vector((0, 0, 1))).normalized(); w = n.cross(u); c = Vector(c)
    M.cyl(tuple(c - n * h / 2), tuple(c + n * h / 2), r, tone, n=32)
    for s in (-1, 1):
        e = max(h * .08, .0075); M.cyl(tuple(c + n * s * h * .4), tuple(c + n * s * (h / 2 + e)), r * .66, edge, n=28); M.cyl(tuple(c + n * s * h * .4), tuple(c + n * s * (h / 2 + e * 2)), r * .55, tone, n=28)
    for i in range(8):
        a = gira + i * TAU / 8; v = []
        for q, e in ((r * 1.02, -.14), (r * 1.02, .14), (r * .78, .14), (r * .78, -.14)):
            v.append(c + (u * m.cos(a + e) + w * m.sin(a + e)) * q)
        M.add([tuple(p + n * s * h * .54) for s in (-1, 1) for p in v], [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)], edge)


def trono():
    """Largo 2,2 e alto 3: noce scuro, velluto rosso, arco d'oro con le sei fiches."""
    M = Mesh('TronoGigante')
    M.box((0, .09, .08), (2.3, .18, 1.9), 'Noce', .04); M.box((0, .2, .08), (2.16, .05, 1.76), 'OroLiscio', .02)
    M.box((0, .4, -.02), (1.56, .38, 1.16), 'Noce', .05); M.soft((0, .635, .03), (1.46, .2, 1.2), 'Velluto', .3, 40, 18)
    M.prism(arch(0, .2, 2.02, 2.62, 28, .78), -.72, -.5, 'Noce', 'z'); M.prism(arch(0, .5, 1.62, 2.14, 28, .62), -.52, -.44, 'Velluto', 'z')
    for w, h, y, rise, z, r in ((2.02, 2.62, .2, .78, -.5, .045), (1.62, 2.14, .5, .62, -.435, .026)):
        M.tube([(x, q, z) for x, q in arch(0, y, w, h, 28, rise)], r, 'OroLiscio', 10)
    for j in range(5):                                   # trapuntato
        for i in range(-2, 3):
            x = i * .29 + (.145 if j % 2 else 0); y = .98 + j * .33
            if abs(x) < .68 and y < 2.25 + .32 * (1 - abs(x)):
                M.ball((x, y, -.435), (.03, .03, .018), 'OroLiscio', 12, 7)
    for s in (-1, 1):
        M.box((s * .9, .62, .0), (.3, .8, 1.16), 'Noce', .05); M.box((s * 1.045, .62, .0), (.03, .5, .84), 'OroLiscio', .012); M.box((s * 1.055, .62, .0), (.03, .42, .76), 'Velluto', .01)
        M.cyl((s * .9, 1.03, -.48), (s * .9, 1.03, .66), .135, 'Velluto', n=28); M.cyl((s * .9, 1.03, .64), (s * .9, 1.03, .69), .15, 'OroLiscio', n=30)
        fiche(M, (s * .9, 1.03, .70), (0, 0, 1), .125, 'Rosso' if s < 0 else 'Ocra', .03)
        M.box((s * .9, .62, .595), (.22, .62, .03), 'OroLiscio', .012)
        M.lathe((s * 1.0, .2, -.6), [(.12, 0), (.14, .06), (.09, .14), (.085, 1.7), (.13, 1.78), (.12, 1.86)], 'Noce', 22); M.ball((s * 1.0, 2.2, -.6), .13, 'OroLiscio', 24, 14)
        for z in (-.72, .88):
            M.ball((s * 1.05, .07, z), (.13, .1, .13), 'OroLiscio', 18, 10)
    for i, c in enumerate(COLORI):                       # le sei fiches sull'arco
        a = m.radians(28 + i * 24.8); fiche(M, (1.03 * m.cos(a), 2.05 + .86 * m.sin(a), -.58), (0, 0, 1), .135, c, .09, gira=i)
    M.lathe((0, 2.85, -.6), [(.1, 0), (.15, .03), (.08, .09), (.12, .16), (.02, .3)], 'OroLiscio', 20)
    return posa(M)


# ---- attrezzi: veli di stoffa con spessore, lastre di metallo orientate
def velo(M, g, th, mat, smooth=True):
    """Guscio chiuso sopra una griglia di punti: stoffa con spessore th."""
    K, N = len(g), len(g[0]); P = [[Vector(p) for p in r] for r in g]; v = []; f = []
    for j in range(K):
        for i in range(N):
            a = P[j][min(N - 1, i + 1)] - P[j][max(0, i - 1)]; b = P[min(K - 1, j + 1)][i] - P[max(0, j - 1)][i]; n = a.cross(b); n = n.normalized() if n.length > 1e-9 else Vector((0, 0, 1)); v.append((tuple(P[j][i]), tuple(P[j][i] + n * th)))
    T = [q[0] for q in v] + [q[1] for q in v]; o = K * N
    for j in range(K - 1):
        for i in range(N - 1):
            a, b, c, d = j * N + i, j * N + i + 1, (j + 1) * N + i + 1, (j + 1) * N + i; f += [(a, b, c, d), (o + d, o + c, o + b, o + a)]
    giro = [i for i in range(N)] + [j * N + N - 1 for j in range(1, K)] + [(K - 1) * N + i for i in range(N - 2, -1, -1)] + [j * N for j in range(K - 2, 0, -1)]
    f += [(b, a, o + a, o + b) for a, b in zip(giro, giro[1:] + giro[:1])]
    M.add(T, f, mat, smooth)


def toppa(M, tree, q, off, mat, n=7, th=.008, k=None):
    """Quadrilatero (x,y) steso sul davanti del corpo, staccato di off."""
    g = []
    for j in range(k or n):
        v = j / ((k or n) - 1); r = []
        for i in range(n):
            u = i / (n - 1); x, y = [(1 - v) * ((1 - u) * q[0][c] + u * q[1][c]) + v * ((1 - u) * q[3][c] + u * q[2][c]) for c in (0, 1)]; p, _ = tocca(tree, (x, y, 2), (0, 0, -1)); r.append(tuple(p + Vector((0, 0, off))))
        g.append(r)
    velo(M, g, th, mat)


def lungo(tree, pts, off, n=10):
    """Una linea (x,y) proiettata sul davanti."""
    o = []
    for a, b in zip(pts, pts[1:]):
        for i in range(n):
            t = i / n; o.append(tuple(tocca(tree, (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, 2), (0, 0, -1))[0] + Vector((0, 0, off))))
    o.append(tuple(tocca(tree, (*pts[-1], 2), (0, 0, -1))[0] + Vector((0, 0, off)))); return o


class Assi:
    """Terna: c origine, u lungo il pezzo, n verso chi guarda, w di lato."""
    def __init__(self, c, u, n):
        self.c, self.u = Vector(c), Vector(u).normalized(); n = Vector(n); self.n = (n - self.u * n.dot(self.u)).normalized(); self.w = self.u.cross(self.n).normalized()

    def p(self, u, w, n):
        return self.c + self.u * u + self.w * w + self.n * n


def lastra(M, A, poly, a, b, mat, smusso=.006):
    """Piastra col bordo smussato: contorno (u,w) in senso qualunque, da quota a a quota b."""
    N = len(poly); cu, cw = sum(p[0] for p in poly) / N, sum(p[1] for p in poly) / N; v = []
    def anello(q, h):
        for u, w in poly:
            d = m.hypot(u - cu, w - cw); k = max(0, 1 - q / max(d, 1e-6)); v.append(tuple(A.p(cu + (u - cu) * k, cw + (w - cw) * k, h)))
    anello(smusso, a); anello(0, a + smusso); anello(0, b - smusso); anello(smusso, b)
    f = [tuple(range(N)), tuple(range(4 * N - 1, 3 * N - 1, -1))] + [(j * N + (i + 1) % N, j * N + i, (j + 1) * N + i, (j + 1) * N + (i + 1) % N) for j in range(3) for i in range(N)]
    M.add(v, f, mat)


def picca(M, A, r, mat, th=.014):
    """Il seme di picche in rilievo, punta verso u."""
    half = []
    for i in range(15):
        t = i / 14; half.append((r * (1.05 - 1.35 * t), r * .74 * m.sin(m.pi * t ** 1.35) ** .85 if 0 < t < 1 else 0))
    for lato in (1, -1):                                  # due meta' convesse: niente facce strane
        for (u0, w0), (u1, w1) in zip(half, half[1:]):
            q = [(u0, 0), (u0, w0 * lato), (u1, w1 * lato), (u1, 0)]
            v = [tuple(A.p(u, w, h)) for h in (0, th) for u, w in q]; M.add(v, [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], mat)
    lastra(M, A, [(-r * .1, -r * .05), (-r * .1, r * .05), (-r * .72, r * .26), (-r * .72, -r * .26)], 0, th, mat, .002)


# ---- il personaggio, in piedi: 2,45 m alla testa, 2,75 con la corona
def corpo():
    base = [((0, 1.76, -.01), (.345, .22, .225)), ((0, 1.56, .025), (.345, .25, .25)), ((0, 1.41, .02), (.315, .16, .225))]
    fuso('Busto', base + [((0, 1.92, -.03), (0, 2.1, -.02), .16, .15)], 'PelleViola', .0125)
    def strato(name, k, mat, prims):
        return fuso(name, [(p, tuple(c + k for c in r)) for p, r in prims], mat, .0125)
    cam, C = strato('Camicia', .012, 'Camicia', base + [((0, 1.93, -.04), (.25, .1, .14))])
    gil, G = strato('Panciotto', .028, 'Gilet', base + [((-.2, 1.91, -.03), (.13, .09, .12)), ((.2, 1.91, -.03), (.13, .09, .12))])
    taglia(cam, .145, 1.80, 2.02); taglia(gil, .205, 1.64, 1.96)
    M = Mesh('Finiture')
    # gessato
    for i in range(-5, 6):
        x = i * .062; t = 1.64 + .32 * abs(x) / .205
        top = min(1.9, t) if abs(x) < .205 else 1.9
        pts = []
        for j in range(15):
            y = 1.33 + (top - .01 - 1.33) * j / 14; h = G.ray_cast(Vector(to_blender((x, y, 2))), Vector(to_blender((0, 0, -1))))
            if h[0] is not None:
                pts.append(tuple(Vector(unity(h[0])) + Vector((0, 0, .0005))))
        M.tube(pts, .0042, 'Riga', 5)
    # petto incrociato, risvolti e filo d'oro
    def bordo(pts, r=.0125, off=.016):
        M.tube(lungo(G, pts, off), r, 'OroLiscio', 7)
    toppa(M, G, [(-.13, 1.335), (.075, 1.335), (.1, 1.60), (-.10, 1.60)], .004, 'Gilet', 9, .01)
    bordo([(.10, 1.61), (.1, 1.58), (.078, 1.36), (-.03, 1.285)], .0125)
    for s in (-1, 1):
        q = [(s * .004, 1.635), (s * .105, 1.64), (s * .285, 1.86), (s * .2, 1.945)]
        toppa(M, G, q, .012, 'Gilet', 9, .012); bordo([(s * .012, 1.632), (s * .105, 1.64), (s * .22, 1.775), (s * .195, 1.81), (s * .285, 1.86), (s * .262, 1.895)], .0125, .024)
        bordo([(s * .004, 1.637), (s * .1, 1.79), (s * .196, 1.935)], .0095, .022)
        bordo([(s * .12, 1.425), (s * .2, 1.437)], .0125, .008)
        for j in range(3):
            p, n = tocca(G, (s * .058 - .012, 1.565 - j * .088, 2), (0, 0, -1)); p = p + Vector((0, 0, .012)); M.cyl(tuple(p), tuple(p + n * .012), .031, 'OroLiscio', .027, 20); M.ball(tuple(p + n * .011), (.025, .025, .013), 'OroLiscio', 16, 9)
    # orlo del gilet e cintura
    def giro(tree, y, r, mat, off=0, k=56, n=8, punta=0):
        pts = []
        for i in range(k + 1):
            a = TAU * i / k; yy = y - punta * max(0, 1 - abs(m.sin(a)) * 1.5) * (m.cos(a) > 0); d = Vector((m.sin(a), 0, m.cos(a))); pts.append(tuple(tocca(tree, tuple(d * 2 + Vector((0, yy, 0))), tuple(-d))[0] + d * off))
        M.tube(pts, r, mat, n); return pts
    giro(G, 1.315, .0125, 'OroLiscio', .003, punta=.045)
    # cravatta allentata
    toppa(M, C, [(-.05, 1.815), (.05, 1.815), (.036, 1.878), (-.036, 1.878)], .012, 'Rosso', 6, .03)
    toppa(M, C, [(-.052, 1.60), (.052, 1.60), (.034, 1.82), (-.034, 1.82)], .005, 'Rosso', 7, .016, 12)
    for s in (-1, 1):
        M.tube(lungo(C, [(s * .02, 1.855), (s * .1, 1.925), (s * .135, 1.972)], .008, 8), .014, 'Rosso', 8)
        # colletto aperto
        g = []
        for j, (r, y, pu) in enumerate(((.168, 1.975, 0), (.182, 2.055, 0), (.2, 2.062, 0), (.228, 2.0, .05), (.25, 1.945, .1))):
            riga = []
            for i in range(13):
                a = m.radians(28 + 152 * i / 12); k = max(0, 1 - i / 5); riga.append((s * (r * m.sin(a) + pu * k * .5), y - pu * k * .55 - .03 * (1 - i / 12) * 0, r * .92 * m.cos(a) - .025 + pu * k * .25))
            g.append(riga)
        velo(M, g, .007, 'Camicia')
    posa(M)
    # gambe larghe, pieghe e scarpe
    bacino = [((0, 1.24, .0), (.285, .12, .195)), ((-.13, 1.12, -.01), (.175, .17, .2)), ((.13, 1.12, -.01), (.175, .17, .2))]
    _, P = fuso('Pantaloni', bacino + [q for s in (-1, 1) for q in (((s * .16, 1.15, .02), (s * .33, 1.16, .56), .185, .17), ((s * .33, 1.16, .56), (s * .36, .50, .63), .165, .145), ((s * .345, 1.10, .60), (.165, .14, .15)), ((s * .36, .46, .63), (.16, .1, .165)))] if SEDUTO else bacino + [q for s in (-1, 1) for q in (((s * .16, 1.12, .0), (s * .33, .66, .05), .19, .165), ((s * .33, .66, .05), (s * .46, .2, .0), .165, .15), ((s * .46, .2, .0), (s * .475, .14, .0), .158, .165), ((s * .40, .42, -.02), (.16, .1, .165)), ((s * .345, .7, .09), (.13, .12, .13)))], 'Pantaloni', .0145)
    orlo(bpy.data.objects['Pantaloni'], .52 if SEDUTO else .085)
    vita, yv = (G, 1.34) if SEDUTO else (P, 1.25)          # da seduto le cosce stanno davanti: il giro si prende sul gilet
    M = Mesh('Cintura'); giro_p = []
    for h in (1.262, 1.285, 1.308):
        pts = []
        for i in range(49):
            a = TAU * i / 48; d = Vector((m.sin(a), 0, m.cos(a))); pts.append(tuple(tocca(vita, tuple(d * 2 + Vector((0, yv, 0))), tuple(-d))[0] + d * .008 + Vector((0, h - yv, 0))))
        giro_p.append(pts)
    velo(M, giro_p, -.014, 'Cuoio'); zc = giro_p[0][0][2] + .016
    M.tube([(x - .0, y, zc + .008) for x, y in ((-.052, 1.247), (.052, 1.247), (.052, 1.323), (-.052, 1.323), (-.052, 1.247))], .0095, 'OroLiscio', 8); M.box((.012, 1.285, zc + .012), (.07, .011, .011), 'OroLiscio', .004)
    for s in (-1, 1):
        with M.at(s * .38, .465, .62, s * 12, 1.25) if SEDUTO else M.at(s * .48, 0, .04, s * 24, 1.25):
            M.soft((0, .075, .085), (.2, .15, .5), 'Lucido', .6, 34, 18); M.soft((0, .105, -.03), (.185, .17, .22), 'Lucido', .6, 28, 16); M.soft((0, .018, .085), (.215, .036, .52), 'Black', .5, 34, 8); M.box((0, .016, -.065), (.17, .032, .12), 'Black', .008)
            M.tube([(.098 * m.cos(a), .088 + .045 * m.sin(a), .2 - .0 * a) for a in (m.pi * i / 14 for i in range(15))], .0035, 'Black', 6)
            for z in (.055, .085, .115):
                M.tube([(-.035, .153 - .25 * (z - .05), z), (0, .16 - .25 * (z - .05), z + .004), (.035, .153 - .25 * (z - .05), z)], .004, 'Black', 6)
    posa(M)


def orlo(o, y):
    """Taglia dritto il fondo dei pantaloni."""
    import bmesh
    b = bmesh.new(); b.from_mesh(o.data); bmesh.ops.bisect_plane(b, geom=b.verts[:] + b.edges[:] + b.faces[:], plane_co=(0, 0, y), plane_no=(0, 0, -1), clear_outer=True); bmesh.ops.holes_fill(b, edges=[e for e in b.edges if e.is_boundary]); b.to_mesh(o.data); b.free()


def taglia(o, half, base, top):
    """Scollo a V: apre il davanti di una stoffa seguendo le linee del bordo."""
    import bmesh
    b = bmesh.new(); b.from_mesh(o.data)
    for s in (-1, 1):
        d = Vector((-s * half, 0, base - top)); bmesh.ops.bisect_plane(b, geom=b.verts[:] + b.edges[:] + b.faces[:], plane_co=(s * half, 0, top), plane_no=(-d.z, 0, d.x))
    bmesh.ops.delete(b, geom=[f for f in b.faces if f.calc_center_median().y < .03 and f.calc_center_median().z > base and abs(f.calc_center_median().x) < half * (f.calc_center_median().z - base) / (top - base)], context='FACES')
    b.to_mesh(o.data); b.free()


def dita(pr, c, av, lato, giu, pieghe, lungh, r, passo):
    """Tre dita cicciotte: c attacco, av avanti, lato verso il pollice, giu verso il palmo."""
    for i in (-1, 0, 1):
        q = c + lato * passo * i - av * .012 * abs(i); a = 0; k = r
        for g, l in zip(pieghe, lungh):
            a += m.radians(g); n = q + (av * m.cos(a) + giu * m.sin(a)) * l; pr.append((tuple(q), tuple(n), k, k * .95)); q = n; k *= .95


def braccio_umano():
    """Il sinistro: liscio e grosso, mano a tre dita come tutti."""
    if SEDUTO:                                             # mano sul bracciolo, dita sul bordo
        sp, go, po = (-.38, 1.80, .0), (-.80, 1.53, -.02), (-.9, 1.52, .30); c = Vector((-.9, 1.485, .44)); av, giu = Vector((0, 0, 1)), Vector((0, -1, 0)); lato = Vector((1, 0, 0)); pieghe = (12, 48, 42)
    else:
        sp, go, po = (-.38, 1.80, .0), (-.76, 1.55, .15), (-.48, 1.36, .27); c = Vector((-.40, 1.27, .285)); av = Vector((.45, -.86, .0)).normalized(); giu = Vector((-.25, -.1, -.96)).normalized(); lato = Vector((.86, .45, 0)).normalized(); pieghe = (4, 16, 22)
    pr = [(sp, go, .145, .115), (go, po, .115, .088), (po, tuple(c), .088, .075)] + [(tuple(c + lato * .052 * i - av * k), .068) for i in (-1, 0, 1) for k in (.03, -.035)]
    pr = [q if len(q) == 4 else (q[0], (q[1],) * 3) for q in pr]
    dita(pr, c + av * .075, av, lato, giu, pieghe, (.085, .07, .05), .0425, .082)
    a = c + lato * .09 - av * .03; b = c + lato * .165 + av * .035; e = b + av * .065 + giu * .03; pr += [(tuple(a), tuple(b), .045, .042), (tuple(b), tuple(e), .042, .037)]
    fuso('BraccioUmano', pr, 'PelleViola', .0105, 4)


def braccio_robot():
    """Il destro: acciaio, pistoni d'ottone, avambraccio con le sei fiches nella vetrina."""
    M = Mesh('BraccioRobot'); Z = Vector((0, 0, 1))
    Sp, Go, Po = Vector((.47, 1.80, .31)), Vector((.72, 1.50, .41)), Vector((.765, 2.0, .44))
    if SEDUTO:                                             # gomito piantato sul bracciolo
        Go, Po = Vector((.84, 1.515, .42)), Vector((.865, 2.01, .45))
    M.cyl((.28, 1.79, .0), tuple(Sp), .12, 'Ferro', n=24)
    d = Vector((.45, .1, 1)).normalized()                  # spalla: ralla con le sfere
    for a, b, r, c in ((-.07, .01, .15, 'Ferro'), (.0, .035, .165, 'AcciaioLiscio'), (.03, .05, .118, 'Ferro'), (.045, .072, .088, 'AcciaioLiscio'), (.07, .084, .045, 'OroLiscio')):
        M.cyl(tuple(Sp + d * a), tuple(Sp + d * b), r, c, n=40)
    u = d.cross(Vector((0, 1, 0))).normalized(); w = d.cross(u)
    for i in range(10):
        a = i * TAU / 10; M.ball(tuple(Sp + d * .04 + (u * m.cos(a) + w * m.sin(a)) * .14), .02, 'AcciaioLiscio', 10, 7)
    # braccio: trave, due fianchi bordati d'oro, due pistoni
    A = Assi(Sp, Go - Sp, Z + Vector((.35, 0, 0))); L = (Go - Sp).length
    M.cyl(tuple(A.p(.05, 0, -.03)), tuple(A.p(L, 0, -.02)), .052, 'Ferro', n=20)
    for q in (-1, 1):
        poly = [(.06, q * .06), (.08, q * .115), (L * .55, q * .118), (L + .01, q * .07), (L + .01, q * .035), (L * .5, q * .07)]
        lastra(M, A, poly, -.055, .035, 'AcciaioLiscio', .007); M.tube([tuple(A.p(*p, .034)) for p in poly[1:4]], .006, 'OroLiscio', 6)
        M.cyl(tuple(A.p(.07, q * .03, .05)), tuple(A.p(.20, q * .03, .055)), .0255, 'OroLiscio', n=18); M.cyl(tuple(A.p(.19, q * .03, .055)), tuple(A.p(.205, q * .03, .055)), .029, 'OroLiscio', n=18); M.cyl(tuple(A.p(.2, q * .03, .055)), tuple(A.p(L - .02, q * .03, .05)), .0135, 'AcciaioLiscio', n=14); M.cyl(tuple(A.p(L - .06, q * .03, .05)), tuple(A.p(L - .03, q * .03, .05)), .021, 'OroLiscio', n=14)
    posa(M); M = Mesh('Avambraccio')
    # gomito
    for a, b, r, c in ((-.09, .09, .078, 'Ferro'), (-.105, -.075, .088, 'AcciaioLiscio'), (.07, .1, .088, 'AcciaioLiscio'), (.098, .112, .058, 'OroLiscio'), (.11, .122, .04, 'AcciaioLiscio')):
        M.cyl(tuple(Go + Z * a), tuple(Go + Z * b), r, c, n=32)
    for i in range(3):                                     # cavi dal gomito
        k = (i - 1) * .03; M.tube([tuple(Vector(p)) for p in curva([tuple(Vector(q) + Go - Vector((.72, 1.50, .41))) for q in ((.62 + k, 1.60, .32), (.68 + k, 1.44 - k * .4, .33), (.78 + k * .5, 1.42, .36), (.82 + k * .3, 1.54, .38), (.795 + k * .4, 1.66, .40))], 8)], .0135, 'Black', 8)
    # avambraccio: guscio, cornice d'oro, nicchia scura con le fiches
    F = Assi(Go, Po - Go, Z); H = (Po - Go).length
    M.cyl(tuple(F.p(.03, 0, 0)), tuple(F.p(H + .02, 0, 0)), .06, 'Ferro', n=22)
    guscio = [(.07, -.085), (.03, -.05), (.03, .05), (.07, .085), (.13, .128), (.30, .132), (H - .07, .092), (H - .05, .075), (H - .05, -.075), (H - .07, -.092), (.30, -.132), (.13, -.128)]
    lastra(M, F, guscio, -.09, .07, 'AcciaioLiscio', .02); M.tube([tuple(F.p(*p, .062)) for p in guscio + guscio[:1]], .0085, 'OroLiscio', 7)
    lastra(M, F, [(p[0], p[1] * .8) for p in guscio], -.115, -.085, 'Ferro', .012)
    nic = [(.115, -.108), (.115, .108), (.30, .112), (H - .09, .085), (H - .09, -.085), (.30, -.112)]
    lastra(M, F, nic, .066, .076, 'Black', .003); M.tube([tuple(F.p(*p, .078)) for p in nic + nic[:1]], .0065, 'OroLiscio', 7)
    for uu, lw in ((.116, .108), (.243, .11), (H - .093, .083)):
        lastra(M, F, [(uu - .007, -lw), (uu - .007, lw), (uu + .007, lw), (uu + .007, -lw)], .07, .1, 'AcciaioLiscio', .003)
    for i, c in enumerate(COLORI):
        r, k = divmod(i, 3); fiche(M, tuple(F.p(.312 - .131 * r, (1 - k) * (.066 if r == 0 else .072), .092)), tuple(F.n + F.u * .12), .0335 if r == 0 else .036, c, .02, gira=i * .4)
    for uu, ww in ((.085, .07), (.085, -.07), (.14, .119), (.14, -.119)):
        M.cyl(tuple(F.p(uu, ww, .066)), tuple(F.p(uu, ww, .077)), .0085, 'Ferro', n=6)
    # polso e pugno chiuso, dorso in vista
    for a, b, r, c in ((-.055, -.02, .086, 'AcciaioLiscio'), (-.022, -.008, .09, 'OroLiscio'), (-.01, .05, .048, 'Ferro'), (.01, .022, .06, 'AcciaioLiscio'), (.035, .05, .064, 'AcciaioLiscio')):
        M.cyl(tuple(F.p(H + a, 0, 0)), tuple(F.p(H + b, 0, 0)), r, c, n=30)
    for i in range(6):
        a = i * TAU / 6; M.cyl(tuple(F.p(H - .02, .068 * m.cos(a), .068 * m.sin(a))), tuple(F.p(H + .06, .05 * m.cos(a), .05 * m.sin(a))), .0075, 'AcciaioLiscio', n=8)
    K = Assi(tuple(F.p(H + .05, 0, 0)), F.u + Vector((.06, 0, 0)), Z)
    lastra(M, K, [(0, -.05), (0, .05), (.05, .085), (.135, .105), (.15, -.105), (.05, -.085)], -.05, .035, 'AcciaioLiscio', .012); lastra(M, K, [(.02, -.035), (.02, .035), (.1, .055), (.1, -.055)], .03, .046, 'AcciaioLiscio', .006)
    fiche_c = tuple(K.p(.064, 0, .046)); M.cyl(fiche_c, tuple(K.p(.064, 0, .054)), .018, 'OroLiscio', n=24)
    for uu, ww in ((.02, .045), (.02, -.045), (.118, .085), (.122, -.085)):
        M.cyl(tuple(K.p(uu, ww, .033)), tuple(K.p(uu, ww, .041)), .007, 'Ferro', n=6)
    for i in range(3):
        ww = (1 - i) * .071; p = K.p(.150, ww, .0); ang = 0; ls = (.088, .068, .05); largo = .031
        for g, (piega, l) in enumerate(zip((22, 88, 82), ls)):
            ang += m.radians(piega); dd = K.u * m.cos(ang) - K.n * m.sin(ang); nn = K.n * m.cos(ang) + K.u * m.sin(ang)
            M.cyl(tuple(p - K.w * .035), tuple(p + K.w * .035), .030 - .002 * g, 'Ferro', n=20); M.cyl(tuple(p - K.w * .0365), tuple(p + K.w * .0365), .014, 'AcciaioLiscio', n=14)
            B = Assi(tuple(p), dd, nn); lastra(M, B, [(.018, -largo), (.018, largo), (l - .012, largo), (l - .012, -largo)], -.026, .032, 'AcciaioLiscio', .006); p = p + dd * l
        M.ball(tuple(p), .027, 'Ferro', 14, 9)
    p = K.p(.045, .085, -.01)                              # pollice, dal lato di fuori... si chiude davanti alle dita
    for a, b, r in ((K.p(.045, .085, -.02), K.p(.115, .125, -.06), .031), (K.p(.115, .125, -.06), K.p(.155, .085, -.115), .028)):
        M.ball(tuple(a), r * 1.15, 'Ferro', 16, 10); M.cyl(tuple(a.lerp(b, .15)), tuple(b), r, 'AcciaioLiscio', r * .9, 12); M.ball(tuple(b), r * .95, 'Ferro', 14, 9)
    o = posa(M)
    from mathutils import Matrix
    c = Vector(to_blender(tuple(Go))); o.data.transform(Matrix.Translation(c) @ Matrix.Scale(1.28, 4) @ Matrix.Translation(-c))


def curva(P, n):
    """Spezzata morbida che passa per i punti (Catmull-Rom)."""
    P = [Vector(p) for p in P]; P = [P[0] * 2 - P[1]] + P + [P[-1] * 2 - P[-2]]; o = []
    for a, b, c, d in zip(P, P[1:], P[2:], P[3:]):
        for i in range(n):
            t = i / n; o.append(tuple(((b * 2) + (c - a) * t + (a * 2 - b * 5 + c * 4 - d) * t * t + (b * 3 - a - c * 3 + d) * t ** 3) * .5))
    return o + [tuple(P[-2])]


def testa():
    """La testa dei nostri omini: pera larga alla mascella, nasone tondo, orecchie a sventola. Ghigno d'oro, occhiali e sigaro."""
    ye = 2.40
    _, T = fuso('Testa', [((0, 2.235, .0), (.295, .165, .245)), ((0, 2.32, .0), (.285, .17, .24)), ((0, 2.43, -.01), (.25, .17, .222)), ((0, 2.54, -.015), (.215, .14, .195)), ((0, 2.12, -.02), (0, 1.98, -.03), .165, .15),
                          ((0, 2.40, .2), (0, 2.345, .285), .05, .06), ((0, 2.335, .305), (.083, .077, .08))] + [q for s in (-1, 1) for q in (((s * .285, 2.36, -.01), (.05, .085, .062)), ((s * .25, 2.34, -.01), (.05, .06, .05)))], 'PelleViola', .0115, 4)
    M = Mesh('Volto')
    def sopra(x, y, k=.0):
        return tuple(tocca(T, (x, y, 2), (0, 0, -1))[0] + Vector((0, 0, k)))
    # ghigno storto: una fila sola di dentoni d'oro
    def boc(t):
        return -.125 + .27 * t, 2.178 + .05 * t ** 2.2 + .016 * (1 - t) ** 3, .031 * m.sin(m.pi * min(1, .12 + t * .8)) ** .55
    def riga(q, k, a=0., b=1., n=18):
        return [sopra(boc(a + (b - a) * i / n)[0], boc(a + (b - a) * i / n)[1] + q * boc(a + (b - a) * i / n)[2], k) for i in range(n + 1)]
    velo(M, [riga(q, .0005) for q in (-1, 0, 1)], .004, 'Black')
    for i in range(6):
        velo(M, [riga(q, .003, .07 + i * .145, .07 + (i + 1) * .145 - .014, 3) for q in (-.8, 0, .8)], .009, 'OroLiscio')
    for q in (1.25, -1.25):
        M.tube(riga(q, .0), .0115, 'PelleViolaScura', 8)
    M.tube([sopra(.152 + .016 * m.sin(i / 8 * m.pi), 2.20 + .065 * i / 8, -.002) for i in range(9)], .0075, 'PelleViolaScura', 7)
    # sigaro grosso all'angolo della bocca
    a = Vector(sopra(-.098, 2.182)) - Vector((0, 0, .03)); d = Vector((-.4, -.06, 1)).normalized(); M.cyl(tuple(a), tuple(a + d * .2), .026, 'Sigaro', .031, 20); M.cyl(tuple(a + d * .075), tuple(a + d * .11), .0325, 'OroLiscio', n=20); M.cyl(tuple(a + d * .199), tuple(a + d * .212), .029, 'Brace', .027, 18); M.cyl(tuple(a + d * .211), tuple(a + d * .226), .0255, 'Ferro', .019, 16)
    # occhiali grossi, come quelli delle guardie ma d'oro
    zf = lambda x: .292 - 1.25 * max(0, abs(x) - .05) ** 2
    for s in (-1, 1):
        giro = [(s * (.118 + .092 * m.copysign(abs(c) ** .55, c)), ye + .018 + .062 * m.copysign(abs(q) ** .6, q)) for c, q in ((m.cos(t), m.sin(t)) for t in (TAU * i / 32 for i in range(32)))]
        v = [(x, y, zf(x)) for x, y in giro]; n = len(v); M.add(v + [(x, y, z - .016) for x, y, z in v] + [(s * .118, ye + .018, zf(.118) + .012)], [(i, (i + 1) % n, 2 * n) for i in range(n)] + [tuple(range(2 * n - 1, n - 1, -1))] + [((i + 1) % n, i, n + i, n + (i + 1) % n) for i in range(n)], 'Lente', True)
        M.tube(v + [v[0]], .0125, 'OroLiscio', 9); M.tube([(s * .206, ye + .04, zf(.206)), (s * .262, ye + .04, .13), (s * .288, ye + .025, -.01)], .0105, 'OroLiscio', 8)
        # sopracciglio: un salsicciotto, come gli altri
        p = [sopra(s * x, y, .0) for x, y in ((.045, 2.488), (.1, 2.512), (.165, 2.505 if s > 0 else 2.497))]
        for a, b in zip(p, p[1:]):
            M.cyl(a, b, .016, 'PelleViolaScura', n=10); M.ball(a, .016, 'PelleViolaScura', 10, 7); M.ball(b, .016, 'PelleViolaScura', 10, 7)
    M.tube([(-.034, ye + .035, zf(0)), (0, ye + .045, zf(0) + .008), (.034, ye + .035, zf(0))], .0125, 'OroLiscio', 9)
    M.tube([sopra(.205 + .022 * i / 6, 2.315 - .085 * i / 6, -.001) for i in range(7)], .007, 'Cicatrice', 7); M.tube([sopra(.195 + .045 * i / 3, 2.268 + .014 * i / 3, -.001) for i in range(4)], .006, 'Cicatrice', 7)
    posa(M)
    # corona storta: poche punte grosse, picche e pietre tonde
    C = Mesh('Corona'); n = 80; R0 = .236
    def sul(a, r, y):
        return (r * m.sin(a), y, r * m.cos(a))
    def alta(a):
        t = (a / TAU * 5 + .5) % 1; return .105 + .085 * abs(2 * t - 1) ** 1.6
    L = [[sul(TAU * i / n, r, y) for i in range(n)] for r, y in ((R0, 0), (R0 + .008, .07))] + [[sul(TAU * i / n, R0 + .024 + .12 * (alta(TAU * i / n) - .105), alta(TAU * i / n)) for i in range(n)], [sul(TAU * i / n, R0 + .002 + .12 * (alta(TAU * i / n) - .105), alta(TAU * i / n)) for i in range(n)], [sul(TAU * i / n, R0 - .022, 0) for i in range(n)]]
    C.add([p for r in L for p in r], [(j * n + i, j * n + (i + 1) % n, ((j + 1) % 5) * n + (i + 1) % n, ((j + 1) % 5) * n + i) for j in range(5) for i in range(n)], 'OroLiscio', True)
    for y, r in ((.008, R0 + .004), (.092, R0 + .016)):
        C.tube([sul(TAU * i / 48, r, y) for i in range(49)], .0155, 'OroLiscio', 9)
    for i in range(5):
        a = TAU * i / 5; A = Assi(sul(a, R0 + .03, alta(a) + .05), Vector((m.sin(a) * .14, 1, m.cos(a) * .14)), (m.sin(a), 0, m.cos(a))); A.c -= A.n * .018; picca(C, A, .07, 'OroLiscio', .036); C.ball(tuple(A.p(.088, 0, .018)), .021, 'OroLiscio', 14, 9)
    for i in range(10):
        a = TAU * i / 10; c = Vector(sul(a, R0 + .012, .05)); nn = Vector((m.sin(a), .04, m.cos(a))); g = i % 2 == 0; C.ball(tuple(c + nn * .004), .029 if g else .018, ('Rosso', 'Blue', 'Green', 'Ocra', 'Turchese')[(i * 3) % 5], 16, 10)
    for i in range(7):
        a = TAU * i / 7; C.ball((.1 * m.sin(a), .13, .1 * m.cos(a)), (.12, .085, .12), 'Mantello', 20, 12)
    C.ball((0, .17, 0), (.13, .075, .13), 'Mantello', 20, 12)
    o = posa(C)
    from mathutils import Matrix
    o.data.transform(Matrix.Translation(to_blender((-.012, 2.535, -.012))) @ Matrix.Rotation(m.radians(8), 4, 'Y') @ Matrix.Rotation(m.radians(5), 4, 'X'))


def mantello():
    """Velluto fino ai polpacci, bordo d'oro, ricami e picche agli angoli."""
    M = Mesh('Mantello')
    def pt(t, u):                                          # t dall'alto in basso, u da un lembo all'altro passando dietro
        b = m.radians(112 - 76 * t ** 1.1); a = b + (TAU - 2 * b) * u; y = 1.84 - (.90 if SEDUTO else 1.42) * t; lar = .50 + (.16 if SEDUTO else .42) * t ** 1.25; pro = .24 + (.13 if SEDUTO else .26) * t; f = .034 * t * m.sin(u * TAU * 7 + 1.2)
        orlo = .07 * t ** 4 * m.cos(u * TAU * 3); return Vector(((lar + f) * m.sin(a), y + orlo, -.07 + (pro + f) * m.cos(a)))
    K, N = 30, 110; g = [[tuple(pt(j / K, i / N)) for i in range(N + 1)] for j in range(K + 1)]; velo(M, g, .012, 'Mantello')
    def nor(t, u):
        e = .006; n = (pt(t, min(1, u + e)) - pt(t, max(0, u - e))).cross(pt(min(1, t + e), u) - pt(max(0, t - e), u)).normalized(); return n if n.dot(pt(t, u) - Vector((0, pt(t, u)[1], -.07))) > 0 else -n
    def su(t, u, k=.014):
        return tuple(pt(t, u) + nor(t, u) * k)
    jt = [i / 40 for i in range(41)]
    for e in (0, 1):
        q = lambda d: d if e == 0 else 1 - d
        velo(M, [[su(t, q(d), .0135) for t in jt] for d in (.001, .02)], .006 if e else -.006, 'OroLiscio'); velo(M, [[su(t, q(d), -.004) for t in jt] for d in (.001, .02)], -.006 if e else .006, 'OroLiscio')
        M.tube([su(t, q(.021)) for t in jt[2:]], .009, 'OroLiscio', 7)
        c, n = pt(.80, q(.085)), nor(.80, q(.085)); picca(M, Assi(tuple(c + n * .016), (0, 1, 0), n), .105, 'OroLiscio', .022)
    uu = [i / 160 for i in range(161)]
    for k in (.0135, -.002):
        velo(M, [[su(t, u, k) for u in uu] for t in (.955, .999)], .006 if k > 0 else -.006, 'OroLiscio')
    M.tube([su(.952, u) for u in uu], .009, 'OroLiscio', 7)
    posa(M)


def pelliccia():
    """Collo di pelo a ciuffoni morbidi, tutto d'un pezzo: gonfio sulle spalle, aperto davanti, lungo dietro."""
    R = random.Random(5)
    prof = [(1.99, .20, .16), (2.04, .29, .235), (2.01, .45, .31), (1.91, .60, .36), (1.77, .68, .38), (1.62, .70, .37), (1.50, .69, .35)]
    def pt(t, u):
        b = m.radians(38 + 8 * m.sin(m.pi * t)); a = b + (TAU - 2 * b) * u; w = t * (len(prof) - 1); k = min(len(prof) - 2, int(w)); w -= k; y, x, z = (p + (q - p) * w for p, q in zip(prof[k], prof[k + 1])); c = m.cos(a)
        return Vector((x * m.sin(a), y - (.10 * t * t * max(0, -c)) + .1 * t * t * max(0, c), -.06 + z * c))
    for nome, mat, righe, lung, r in (('PelliccaSotto', 'PeloScuro', 6, .2, .047), ('Pelliccia', 'PeloRosso', 7, .165, .046)):
        pr = []
        for j in range(righe):
            t = (j + (.5 if mat == 'PeloScuro' else 0)) / (righe - .4); col = int(15 + 15 * min(1, t * 1.7)) + j % 2
            for i in range(col + 1):
                u = min(1, max(0, (i + R.uniform(-.22, .22)) / col)); p = pt(min(1, t), u); e = .012
                du = pt(min(1, t), min(1, u + e)) - pt(min(1, t), max(0, u - e)); dv = pt(min(1, t + e), u) - pt(max(0, t - e), u); n = du.cross(dv)
                if n.dot(p - Vector((0, 1.7, -.06))) < 0:
                    n = -n
                n.normalize(); d = (dv.normalized() + n * .22 + du.normalized() * R.uniform(-.2, .2)).normalized(); l = lung * R.uniform(.85, 1.2); q = p + n * (.012 if mat == 'PeloRosso' else -.012)
                f = q + d * l * .55 + n * .022; pr += [(tuple(q - d * .05), tuple(f), r, r * .8), (tuple(f), tuple(q + d * l), r * .8, .011)]
        fuso(nome, pr, mat, .0125, 2)


def unisci(nomi, nome, sposta):
    """Piu' pezzi in un modello solo, spostato e pronto per il gioco."""
    o = [bpy.data.objects[n] for n in nomi]
    for q in bpy.data.objects:
        q.select_set(q in o)
    bpy.context.view_layer.objects.active = o[0]; bpy.ops.object.join(); o = o[0]; o.name = nome
    from mathutils import Matrix
    o.data.transform(Matrix.Translation(to_blender(tuple(sposta)))); o.data.update(); return o


def figura(seduto):
    """Corpo e testa: in piedi con l'origine a terra, seduto con l'origine sotto il trono e la testa sul suo perno."""
    global SEDUTO
    SEDUTO = seduto; PEZZI.clear(); corpo(); braccio_umano(); braccio_robot(); testa(); mantello(); pelliccia(); capo = ('Testa', 'Volto', 'Corona'); resto = [o.name for o in PEZZI if o.name not in capo]
    return unisci(resto, 'BossCorpo' if seduto else 'GiganteFiches', GIU if seduto else (0, 0, 0)), unisci(capo, 'BossTesta' if seduto else 'GiganteTesta', -COLLO if seduto else (0, 0, 0))


def main():
    """-- gioco: modelli, materiali nuovi e volto per HUSTLE; senza, la statua in piedi in Tools/Blender/Modelli."""
    from fiches import export
    gioco = 'gioco' in sys.argv; preview.clear(); a, b = figura(gioco)
    for o in (a, b):
        o.data.calc_loop_triangles(); print('TRI', o.name, len(o.data.loop_triangles))
    if gioco:
        b.location = to_blender(tuple(COLLO + GIU)); preview.stage((38, 24), 3.2, (.85, .85, .95), 1.0, 24, (256, 256)); bpy.context.scene.render.film_transparent = True
        preview.shot(surfaces.OUT / 'Icons/face_principale.png', (-.5, 2.28, 2.9), (0, 2.21, .1), 23); bpy.context.scene.render.film_transparent = False
        for o in [o for o in bpy.data.objects if o.type in ('LIGHT', 'CAMERA')]:
            bpy.data.objects.remove(o)
        b.location = (0, 0, 0)
        tr = trono(); tr.name = 'TronoGrande'; fuori = surfaces.OUT / 'Models'
        for o in (a, b, tr):
            export(o, fuori / (o.name + '.fbx'))
        tutti = dict(surfaces.MATS); surfaces.MATS = {k: tutti[k] for k in NUOVI}; surfaces.materials(); surfaces.MATS = tutti
        b.location = to_blender(tuple(COLLO + GIU))
    else:
        OUT.mkdir(exist_ok=True); export(unisci([a.name, b.name], 'GiganteFiches', (0, 0, 0)), OUT / 'GiganteFiches.fbx')
    preview.stage((40, 24), 3.1, (.85, .85, .95), .95, 24, (900, 1100)); OUT.mkdir(exist_ok=True); bpy.ops.wm.save_as_mainfile(filepath=str(OUT / ('GiganteSeduto.blend' if gioco else 'GiganteFiches.blend')), compress=True)


if __name__ == '__main__':
    main()
