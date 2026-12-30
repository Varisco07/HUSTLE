"""Mani articolate del banco e pezzi aggiuntivi per il cast."""
import math as m
import bpy
import numpy as np
from mathutils import Vector
from kit import Mesh, to_blender, rounded, TAU

# dito: base, direzione (gradi dal +z verso +x), falangi, raggi
FINGERS = {
    'index': ((-.0315, .002, .088), -5, (.041, .025, .021), (.0098, .0088, .0078)),
    'middle': ((-.0105, .004, .092), -1, (.045, .028, .022), (.0101, .009, .008)),
    'ring': ((.0105, .003, .088), 3, (.041, .026, .021), (.0096, .0086, .0077)),
    'little': ((.0295, -.001, .079), 9, (.032, .02, .018), (.0085, .0076, .0068)),
    'thumb': ((-.027, -.006, .022), -48, (.040, .032, .025), (.0135, .0115, .0098)),
}


def chain(f):
    base, yaw, seg, rad = FINGERS[f]
    d = np.array([m.sin(m.radians(yaw)), -.12 if f == 'thumb' else 0, m.cos(m.radians(yaw))])
    d /= np.linalg.norm(d)
    p = [np.array(base)]
    for s in seg:
        p.append(p[-1] + d * s)
    # asse di flessione: per il pollice inclinato verso il palmo
    ax = np.cross([0, 1, 0], d)
    if f == 'thumb':
        ax = np.cross([-.62, .78, 0], d)
    return p, d, ax / np.linalg.norm(ax), rad


def hand_mesh(name, tris, poses=True, rest=None):
    M = Mesh('raw')
    # palmo: ellissoidi sovrapposti, eminenza tenare, dorso
    M.ball((0, 0, .05), (.043, .0155, .05), 'Skin', 20, 12)
    M.ball((0, .001, .012), (.028, .0175, .034), 'Skin', 18, 10)
    M.ball((-.022, -.008, .035), (.021, .0165, .034), 'Skin', 16, 10)
    M.ball((.025, -.007, .035), (.016, .0145, .036), 'Skin', 16, 10)
    M.ball((0, -.002, .078), (.042, .0125, .021), 'Skin', 18, 10)
    M.loft([[(.026 * a * m.cos(i * TAU / 18), .019 * a * m.sin(i * TAU / 18), z) for i in range(18)] for a, z in ((.62, -.034), (.96, -.022), (1.04, .015))], 'Skin')
    for f in FINGERS:
        p, d, ax, r = chain(f)
        rr = [r[0] * 1.06, r[0], r[1], r[2] * .93]
        for i in range(3):
            M.cyl(p[i], p[i + 1], rr[i], 'Skin', rr[i + 1], 14)
        for i in range(3):
            M.ball(tuple(p[i] + np.array([0, .0012, 0])), rr[i] * 1.075, 'Skin', 14, 9)
        M.ball(tuple(p[3]), (rr[3] * 1.0,) * 3, 'Skin', 14, 9)
        if f != 'thumb':
            # tendine sul dorso
            M.cyl(p[0] + [0, .006, 0], (p[0][0] * .45, .0125, .025), .0045, 'Skin', .003, 8)
    o = M.build(lambda n: bpy.data.materials.get('grezzo') or bpy.data.materials.new('grezzo'))
    md = o.modifiers.new('v', 'REMESH')
    md.mode, md.voxel_size = 'VOXEL', .0016
    sm = o.modifiers.new('s', 'SMOOTH')
    sm.factor, sm.iterations = .5, 9
    dc = o.modifiers.new('d', 'DECIMATE')
    dg = bpy.context.evaluated_depsgraph_get()
    dc.ratio = 1
    n = len(o.evaluated_get(dg).data.polygons) * 2
    dc.ratio = min(1, tris / n)
    dg.update()
    me = bpy.data.meshes.new_from_object(o.evaluated_get(dg))
    v = np.array([(-q.co.x, q.co.z, -q.co.y) for q in me.vertices])
    f = [tuple(q.vertices) for q in me.polygons]
    bpy.data.objects.remove(o)
    out = Mesh(name)
    out.add([tuple(q) for q in v], f, 'Skin', True, orient=False)
    owner = {}
    # unghie
    for q in FINGERS:
        p, d, ax, r = chain(q)
        up = -np.cross(ax, d)
        up = up if up[1] > 0 else -up
        side = np.cross(up, d)
        a = len(out.v)
        c = p[3] - d * .002 + up * r[2] * .90
        g = []
        for j in range(6):
            u = j / 5
            row = []
            for i in range(7):
                w = (i - 3) / 3
                k = r[2] * .72 * m.sqrt(max(.05, 1 - max(0, u * 2 - 1.15) ** 2 * 1.1))
                row.append(tuple(c + d * (u - .5) * .0125 + side * w * k - up * (w * w * .0022 + (u - .4) ** 2 * .0016) + up * .0009))
            g.append(row)
        out.sheet(g, 'Nail', True)
        out.sheet(g, 'Nail', True, flip=True)
        owner[q] = (a, len(out.v))
    return out, owner


def smooth(x):
    x = np.clip(x, 0, 1)
    return x * x * (3 - 2 * x)


def rot(v, c, ax, ang):
    k = v - c
    a = m.radians(ang)
    return c + k * m.cos(a) + np.cross(ax, k) * m.sin(a) + np.outer(k @ ax, ax) * (1 - m.cos(a))


def pose(v, owner, angles):
    """angles: dito -> (flessione x3, apertura)."""
    v = np.array(v, float)
    dist = {}
    arc = {}
    for f in FINGERS:
        p, d, ax, r = chain(f)
        s = (v - p[0]) @ d
        L = np.linalg.norm(p[3] - p[0])
        q = p[0] + np.outer(np.clip(s, 0, L), d)
        dist[f] = np.linalg.norm(v - q, axis=1)
        arc[f] = s
    names = list(FINGERS)
    who = np.argmin(np.stack([dist[f] for f in names]), 0)
    for i, f in enumerate(names):
        if f in owner:
            who[owner[f][0]:owner[f][1]] = i
    out = v.copy()
    for i, f in enumerate(names):
        if f not in angles:
            continue
        p, d, ax, r = chain(f)
        sel = who == i
        x = v[sel]
        s = arc[f][sel]
        seg = FINGERS[f][2]
        at = [0, seg[0], seg[0] + seg[1]]
        near = smooth(1 - (dist[f][sel] - r[0] * 1.25) / .012)
        for j in (2, 1, 0):
            w = smooth((s - at[j]) / (.020 if j == 0 else .013) + .5) * near
            x = x + (rot(x, p[j], ax, angles[f][j]) - x) * w[:, None]
        w = smooth(s / .022 + .5) * near
        x = x + (rot(x, p[0], np.array([0, 1., 0]), angles[f][3]) - x) * w[:, None]
        out[sel] = x
    return out


POSES = {
    'Rest': dict(index=(16, 20, 12, 0), middle=(20, 24, 14, 0), ring=(25, 27, 16, 0), little=(29, 28, 16, 2), thumb=(8, 10, 10, 10)),
    'Grip': dict(index=(38, 34, 20, -13), middle=(44, 36, 20, -3), ring=(43, 36, 22, 7), little=(38, 36, 22, 18), thumb=(34, 20, 16, 6)),
    'Point': dict(index=(6, 6, 4, 0), middle=(66, 82, 44, 0), ring=(70, 84, 46, 0), little=(70, 82, 46, 0), thumb=(38, 30, 26, 12)),
    'Pinch': dict(index=(46, 48, 24, 4), middle=(38, 46, 24, 0), ring=(30, 34, 20, 0), little=(24, 28, 16, 2), thumb=(34, 24, 20, 14)),
}


def bank_hand(mats):
    """Mano destra, polso nell'origine, dita verso +z, quattro forme."""
    M, owner = hand_mesh('Hand', 7200)
    o = M.build(mats)
    o.shape_key_add(name='Basis')
    for k, a in POSES.items():
        sk = o.shape_key_add(name=k, from_mix=False)
        sk.value = 0
        for i, p in enumerate(pose(M.v, owner, a)):
            sk.data[i].co = to_blender(p)
    return o


def forearm(mats):
    """Manica con polsino a coste e pieghe, dal polso verso -z."""
    M = Mesh('Forearm')
    rings = []
    for j in range(34):
        t = j / 33
        z = -.03 - t * .52
        r = .036 + .017 * t
        ring = []
        for i in range(28):
            a = i * TAU / 28
            fold = .0035 * m.sin(t * 46 + 2.1 * m.sin(a + t * 5)) * m.exp(-t * 2.2) + .002 * m.sin(3 * a + t * 17)
            ring.append(((r + fold) * 1.05 * m.cos(a), (r + fold) * .95 * m.sin(a) - .001, z))
        rings.append(ring)
    M.loft(rings, 'Sleeve')
    rib = []
    for r, z in ((.028, -.0), (.034, -.002), (.0365, -.012), (.037, -.03), (.035, -.046), (.031, -.05)):
        rib.append([((r + .0011 * (i % 2)) * 1.05 * m.cos(i * TAU / 64), (r + .0011 * (i % 2)) * .95 * m.sin(i * TAU / 64), z) for i in range(64)])
    M.loft(rib, 'Sleeve', caps=False)
    return M.build(mats)


def ring(w, d, y, z=0, n=26, e=.82):
    c = lambda t: m.copysign(abs(t) ** e, t)
    return [(w * c(m.cos(i * TAU / n)), y, z + d * c(m.sin(i * TAU / n))) for i in range(n)]


def organic(name, build, tris, voxel=.0065, soft=5, mat='Skin'):
    """Fonde volumi semplici in una superficie unica e morbida."""
    M = Mesh('grezzo')
    build(M)
    o = M.build(lambda n: bpy.data.materials.get('grezzo') or bpy.data.materials.new('grezzo'))
    a = o.modifiers.new('v', 'REMESH')
    a.mode, a.voxel_size = 'VOXEL', voxel
    b = o.modifiers.new('s', 'SMOOTH')
    b.factor, b.iterations = .5, soft
    c = o.modifiers.new('d', 'DECIMATE')
    dg = bpy.context.evaluated_depsgraph_get()
    c.ratio = 1
    c.ratio = min(1, tris / max(1, len(o.evaluated_get(dg).data.polygons) * 2))
    dg.update()
    me = bpy.data.meshes.new_from_object(o.evaluated_get(dg))
    bpy.data.objects.remove(o)
    out = Mesh(name)
    out.add([(-q.co.x, q.co.z, -q.co.y) for q in me.vertices], [tuple(q.vertices) for q in me.polygons], mat, True, orient=False)
    return out


def body(mats):
    """Volto, busto e spalle della 0.5: stesse quote e perni di Cast03."""
    out = []

    def face(M):
        M.ball((0, 1.68, -.006), (.172, .165, .17), 'Skin', 28, 18)
        M.ball((0, 1.56, .012), (.15, .13, .148), 'Skin', 26, 16)
        M.ball((0, 1.462, .042), (.098, .06, .092), 'Skin', 22, 14)
        M.cyl((0, 1.34, -.02), (0, 1.5, -.012), .078, 'Skin', .076, 20)
        for s in (-1, 1):
            M.ball((s * .078, 1.55, .088), (.056, .046, .05), 'Skin', 18, 12)
            M.ball((s * .172, 1.6, -.008), (.026, .05, .036), 'Skin', 14, 10)
            M.ball((s * .07, 1.672, .122), (.064, .022, .04), 'Skin', 16, 10)
            M.ball((s * .02, 1.545, .176), (.017, .014, .016), 'Skin', 12, 8)
        M.cyl((0, 1.65, .15), (0, 1.565, .182), .019, 'Skin', .026, 14)
        M.ball((0, 1.557, .184), (.028, .025, .026), 'Skin', 16, 10)
        M.ball((0, 1.452, .118), (.038, .025, .026), 'Skin', 14, 9)
    F = organic('Face', face, 2600, .0058, 6)
    for s in (-1, 1):
        F.ball((s * .069, 1.626, .127), (.044, .041, .038), 'Eye', 18, 12)
        # palpebra superiore: calotta appena piu' larga dell'occhio
        g = []
        for j in range(6):
            v = m.radians(22 + j * 13)
            g.append([(s * .069 + .0475 * m.cos(v) * m.sin(m.radians(-84 + i * 14)), 1.626 + .0445 * m.sin(v), .127 + .0415 * m.cos(v) * m.cos(m.radians(-84 + i * 14))) for i in range(13)])
        F.sheet(g, 'Skin', True)
        F.sheet(g, 'Skin', True, flip=True)
        F.tube([(s * .069 + .048 * m.cos(m.radians(22)) * m.sin(m.radians(-80 + i * 16)), 1.6425, .127 + .042 * m.cos(m.radians(22)) * m.cos(m.radians(-80 + i * 16))) for i in range(11)], .0028, 'Ink', 5)
        F.ball((s * .186, 1.598, -.002), (.007, .026, .017), 'Lip', 8, 6)
    out.append(F)
    P = Mesh('Pupils')
    for s in (-1, 1):
        P.ball((s * .066, 1.625, .1585), (.0205, .0225, .0085), 'Iris', 16, 9)
        P.ball((s * .066, 1.625, .164), (.0112, .0128, .0052), 'Ink', 12, 7)
        P.ball((s * .066 + .007, 1.634, .1672), (.0042, .0046, .0024), 'Shine', 8, 5)
    out.append(P)
    B = Mesh('Blink')
    for s in (-1, 1):
        B.ball((s * .069, 1.626, .1285), (.0485, .0445, .0415), 'Skin', 18, 12)
        B.tube([(s * .069 + .046 * m.sin(m.radians(-70 + i * 14)), 1.612, .1295 + .0415 * m.cos(m.radians(-70 + i * 14))) for i in range(11)], .003, 'Ink', 5)
    out.append(B)
    for s in (-1, 1):
        W = Mesh('Brow' + str(s))
        # in Cast03 il lato e' specchiato rispetto a x
        x = -s
        pts = [(x * .026, 1.679, .166), (x * .052, 1.692, .163), (x * .082, 1.694, .152), (x * .112, 1.682, .132)]
        for (a, b), r in zip(zip(pts, pts[1:]), ((.0085, .0105), (.0105, .0085), (.0085, .003))):
            W.cyl(a, b, r[0], 'Ink', r[1], 9)
        for q in pts[1:3]:
            W.ball(q, .0098, 'Ink', 9, 6)
        out.append(W)
    L = Mesh('Mouth')
    lip = []
    for i in range(15):
        u = -1 + i / 7
        k = .0058 * m.sqrt(max(.02, 1 - u * u)) + .0008
        c = (u * .046, 1.491 + .007 * u * u, .1575 - .024 * u * u)
        lip.append([(c[0], c[1] + k * m.sin(q * TAU / 10), c[2] + k * m.cos(q * TAU / 10)) for q in range(10)])
    L.loft(lip, 'Lip')
    out.append(L)

    def torso(M):
        M.loft([ring(.198, .142, .83), ring(.207, .152, .9), ring(.2, .146, 1.0), ring(.212, .155, 1.12), ring(.232, .165, 1.23), ring(.236, .158, 1.3), ring(.19, .128, 1.365), ring(.1, .092, 1.41)], 'Cloth')
        for s in (-1, 1):
            M.ball((s * .222, 1.292, 0), (.078, .082, .09), 'Cloth', 18, 12)
            M.ball((s * .092, 1.215, .096), (.096, .076, .062), 'Cloth', 18, 12)
            M.cyl((s * .06, 1.385, -.012), (s * .205, 1.315, -.008), .058, 'Cloth', .07, 14)
    T = organic('Torso', torso, 1700, .011, 7, 'Cloth')
    T.loft([ring(.2, .146, .795), ring(.214, .158, .802), ring(.216, .16, .85), ring(.207, .152, .862)], 'Trim')
    T.loft([ring(.104, .096, 1.388, -.004), ring(.112, .104, 1.396, -.004), ring(.104, .098, 1.424, -.006), ring(.088, .084, 1.42, -.006)], 'Trim', caps=False)
    T.ball((0, .845, 0), (.2, .135, .144), 'Pants', 24, 14)
    T.loft([ring(.2, .146, .846), ring(.205, .15, .872)], 'Ink')
    out.append(T)

    def upper(M):
        M.ball((0, 1.29, 0), (.088, .086, .092), 'Cloth', 18, 12)
        M.loft([ring(.07, .073, 1.0), ring(.079, .083, 1.06), ring(.084, .09, 1.2), ring(.087, .092, 1.29)], 'Cloth')
        M.ball((0, 1.02, 0), (.072, .06, .075), 'Cloth', 16, 10)
    out.append(organic('Upper', upper, 520, .011, 5, 'Cloth'))
    return [q.build(mats) for q in out]


def extras(mats):
    """Fronte verso +z, stesse quote di Cast03."""
    out = []

    def new(n):
        q = Mesh(n)
        out.append(q)
        return q
    M = new('LongHair')
    M.ball((0, 1.752, -.022), (.194, .132, .19), 'Hair', 24, 14)
    M.loft([ring(.192, .1, 1.76, -.075), ring(.2, .1, 1.62, -.09), ring(.195, .092, 1.46, -.1), ring(.17, .075, 1.34, -.115), ring(.1, .04, 1.29, -.12)], 'Hair')
    for s in (-1, 1):
        M.ball((s * .172, 1.6, .025), (.034, .15, .06), 'Hair', 14, 12)
        M.ball((s * .085, 1.785, .125), (.105, .05, .06), 'Hair', 14, 9)
    M = new('Bun')
    M.ball((0, 1.75, -.018), (.19, .122, .188), 'Hair', 24, 14)
    M.ball((0, 1.87, -.11), (.082, .078, .082), 'Hair', 16, 11, .08)
    for s in (-1, 1):
        M.ball((s * .08, 1.772, .12), (.1, .045, .06), 'Hair', 14, 9)
    M = new('Curly')
    for i in range(46):
        t = i / 46
        a = i * 2.39996
        y = 1 - t * 1.15
        q = m.sqrt(max(0, 1 - y * y))
        p = (.185 * q * m.cos(a), 1.715 + .145 * y, -.012 + .18 * q * m.sin(a))
        if p[2] > .06 and p[1] < 1.72:
            continue
        M.ball(p, .054, 'Hair', 9, 6, .12, i)
    M = new('Balding')
    for i in range(22):
        a = m.pi * (.98 + 1.04 * i / 21)
        M.ball((.17 * m.cos(a), 1.665 + .02 * m.sin(i), -.01 + .165 * m.sin(a)), (.035, .062, .035), 'Hair', 9, 7, .1, i)
    M = new('Glasses')
    for s in (-1, 1):
        c = (s * .071, 1.622, .19)
        M.tube([(c[0] + .05 * m.cos(i * TAU / 20), c[1] + .042 * m.sin(i * TAU / 20), c[2] - .012 * abs(m.cos(i * TAU / 20))) for i in range(21)], .0055, 'Ink', 6)
        M.tube([(s * .122, 1.63, .178), (s * .176, 1.635, .09), (s * .18, 1.62, -.01)], .005, 'Ink', 6)
    M.tube([(-.022, 1.628, .194), (0, 1.636, .2), (.022, 1.628, .194)], .005, 'Ink', 6)
    M = new('Shades')
    for s in (-1, 1):
        M.ball((s * .068, 1.622, .185), (.056, .038, .014), 'Ink', 16, 10)
        M.tube([(s * .12, 1.635, .175), (s * .18, 1.635, .06), (s * .182, 1.62, -.01)], .006, 'Ink', 6)
    M.cyl((-.03, 1.642, .195), (.03, 1.642, .195), .006, 'Ink', n=6)
    M = new('Beard')
    M.loft([[(x * 1.03, y, z * 1.04 + .012) for x, y, z in ring(w, d, y0, z0)] for w, d, y0, z0 in ((.05, .06, 1.375, .07), (.105, .1, 1.40, .06), (.146, .142, 1.46, .035), (.158, .15, 1.51, .018), (.166, .12, 1.55, .0))], 'Hair')
    for s in (-1, 1):
        M.ball((s * .035, 1.525, .178), (.045, .016, .018), 'Hair', 12, 7)
    M = new('Moustache')
    for s in (-1, 1):
        M.ball((s * .034, 1.521, .177), (.045, .017, .02), 'Hair', 12, 8)
        M.ball((s * .076, 1.514, .163), (.022, .011, .014), 'Hair', 10, 6)
    M = new('Fedora')
    M.loft([ring(.2, .2, 1.735), ring(.31, .33, 1.728), ring(.318, .338, 1.738), ring(.2, .205, 1.752)], 'Cloth')
    M.loft([ring(.196, .2, 1.74), ring(.188, .195, 1.83), ring(.165, .18, 1.895), ring(.1, .14, 1.91), ring(.03, .1, 1.885)], 'Cloth')
    M.loft([ring(.2, .205, 1.748), ring(.197, .202, 1.79)], 'Ink')
    M = new('PoliceCap')
    M.loft([ring(.188, .186, 1.72), ring(.19, .19, 1.775), ring(.235, .235, 1.83), ring(.22, .22, 1.862), ring(.05, .05, 1.875)], 'Cloth')
    M.loft([ring(.193, .191, 1.72), ring(.194, .194, 1.762)], 'Ink')
    M.ball((0, 1.725, .175), (.15, .012, .1), 'Ink', 18, 7)
    M.ball((0, 1.81, .216), (.03, .034, .012), 'Sole', 12, 8)
    M = new('Suit')
    for s in (-1, 1):
        M.prism([(s * .012, 1.02), (s * .1, 1.3), (s * .135, 1.27), (s * .098, 1.24), (s * .11, 1.215), (s * .03, .99)], .158, .176, 'Cloth', 'z')
    M.prism([(-.07, 1.35), (.07, 1.35), (.015, 1.03), (-.015, 1.03)], .148, .163, 'Eye', 'z')
    M.prism([(-.017, 1.31), (.017, 1.31), (.026, 1.1), (0, 1.055), (-.026, 1.1)], .16, .17, 'Lip', 'z')
    for y in (.93, .99):
        M.cyl((0, y, .165), (0, y, .172), .011, 'Ink', n=10)
    M.loft([ring(.222, .162, .76), ring(.224, .168, .9), ring(.22, .165, .98)], 'Cloth')
    M = new('Apron')
    M.loft([ring(.226, .17, .6), ring(.224, .17, .9), ring(.215, .162, .97)], 'Sole')
    M.box((0, 1.1, .162), (.27, .3, .016), 'Sole', .007)
    M = new('Skirt')
    M.loft([[(x * (1 + .05 * m.cos(i * TAU / 26 * 9)), y, z * (1 + .05 * m.cos(i * TAU / 26 * 9))) for i, (x, y, z) in enumerate(ring(w, d, y0))] for w, d, y0 in ((.3, .27, .48), (.265, .225, .64), (.222, .17, .8), (.212, .158, .93))], 'Trim')
    M = new('Bag')
    M.tube([(-.19, 1.36, .05), (.02, 1.16, .172), (.2, .93, .13)], .011, 'Leather', 6)
    M.tube([(-.19, 1.36, -.05), (.02, 1.16, -.168), (.2, .93, -.1)], .011, 'Leather', 6)
    M.ball((.275, .84, .0), (.06, .11, .14), 'Leather', 16, 10)
    M = new('Belly')
    M.ball((0, 1.0, .055), (.232, .2, .185), 'Cloth', 24, 16)
    M = new('Thigh')
    M.loft([ring(.05, .06, .435), ring(.078, .09, .46), ring(.09, .108, .56), ring(.103, .134, .77), ring(.1, .12, .86), ring(.05, .06, .9)], 'Pants')
    M = new('Shin')
    M.loft([ring(.05, .06, .53), ring(.078, .09, .5), ring(.08, .1, .4), ring(.074, .09, .2), ring(.08, .092, .15), ring(.076, .086, .115)], 'Pants')
    M.loft([ring(.078, .09, .16, .0), ring(.088, .145, .108, .045), ring(.093, .158, .08, .05), ring(.09, .154, .02, .05)][::-1], 'Trim')
    M.loft([ring(.086, .15, .003, .05), ring(.096, .163, .012, .05), ring(.096, .163, .04, .05), ring(.088, .156, .048, .05)], 'Sole')
    for i in range(3):
        M.box((0, .118 + i * .012, .12 - i * .03), (.07, .008, .012), 'Sole', .003)
    # --- guardaroba 0.5
    M = new('Shirt')
    for s in (-1, 1):
        M.prism([(s * .012, 1.4), (s * .1, 1.405), (s * .088, 1.33), (s * .03, 1.345)], .098, .152, 'Sole', 'z')
    M.box((0, 1.12, .163), (.042, .5, .012), 'Sole', .004, tilt=(3, 0))
    for i in range(5):
        M.cyl((0, .93 + i * .092, .166), (0, .93 + i * .092, .176), .0085, 'Ink', n=10)
    M.box((-.1, 1.2, .163), (.085, .095, .02), 'Cloth', .006)
    M = new('Jacket')
    for s in (-1, 1):
        M.prism([(s * .03, .86), (s * .036, 1.3), (s * .11, 1.39), (s * .16, 1.33), (s * .15, 1.2), (s * .19, .86)], .15, .178, 'Cloth', 'z')
        M.tube([(s * .032, .865, .18), (s * .037, 1.29, .18), (s * .1, 1.395, .15)], .006, 'Sole', 6)
        M.prism([(s * .04, 1.3), (s * .115, 1.41), (s * .165, 1.36), (s * .09, 1.255)], .15, .19, 'Trim', 'z')
        M.box((s * .125, 1.0, .18), (.075, .012, .008), 'Sole', .002)
    M.box((0, 1.1, .15), (.09, .5, .02), 'Sole', .006)
    M = new('Stripes')
    for i, (w, d) in enumerate(((.2065, .152), (.206, .151), (.217, .16), (.232, .17))):
        M.loft([ring(w + .005, d + .005, .93 + i * .085), ring(w + .006, d + .006, .965 + i * .085)], 'Sole')
    M = new('Chain')
    M.tube([(.095 * m.cos(m.radians(200 + i * 14)), 1.385 - .17 * m.sin(m.pi * i / 10), .06 + .118 * m.sin(m.pi * i / 10)) for i in range(11)], .0085, 'GoldTrim', 7)
    M.cyl((0, 1.2, .172), (0, 1.2, .186), .032, 'GoldTrim', n=20)
    M = new('Cigar')
    M.cyl((.03, 1.487, .165), (.075, 1.478, .275), .0095, 'Leather', n=10)
    M.cyl((.075, 1.478, .275), (.078, 1.4775, .282), .0098, 'Ember', n=10)
    M = new('Mohawk')
    for i in range(9):
        a = m.radians(20 + i * 17)
        M.ball((0, 1.7 + .155 * m.sin(a), -.01 + .165 * m.cos(a)), (.026, .085 + .02 * m.sin(a), .042), 'Hair', 10, 8, .08, i)
    M.ball((0, 1.73, -.012), (.176, .13, .176), 'Hair', 22, 12)
    M = new('Ponytail')
    M.ball((0, 1.75, -.018), (.186, .12, .186), 'Hair', 24, 14)
    for s in (-1, 1):
        M.ball((s * .075, 1.782, .112), (.1, .042, .06), 'Hair', 14, 9)
    for i in range(7):
        M.ball((.012 * m.sin(i), 1.79 - i * .062, -.2 - .04 * m.sin(i * .55)), (.052 - i * .0045, .055, .05 - i * .004), 'Hair', 12, 8, .06, i)
    M.lathe((0, 1.76, -.19), [(.045, 0), (.05, .02), (.045, .04)], 'Lip', 14)
    M = new('TopHat')
    M.loft([ring(.2, .2, 1.742), ring(.285, .3, 1.734), ring(.292, .307, 1.744), ring(.2, .2, 1.756)], 'Ink')
    M.loft([ring(.192, .194, 1.745), ring(.186, .188, 1.9), ring(.202, .204, 2.05), ring(.19, .192, 2.062)], 'Ink')
    M.loft([ring(.197, .199, 1.754), ring(.195, .197, 1.8)], 'Lip')
    objs = [q.build(mats) for q in out] + body(mats)
    # avambraccio con mano a riposo: gomito a 1.031, polso circa .76
    H, owner = hand_mesh('Fore', 1500)
    v = pose(H.v, owner, POSES['Rest'])
    # dita verso il basso, palmo verso la coscia
    q = [(-(p[1]) * 1.12, .775 - p[2] * 1.12, .062 + -p[0] * 1.12) for p in v]
    H.v = [(a, b, c) for a, b, c in q]
    H.f = [tuple(reversed(k)) for k in H.f] if True else H.f
    H.loft([ring(.057, .061, .775, .062), ring(.063, .069, .782, .062), ring(.064, .07, .815, .06), ring(.074, .078, .83, .058), ring(.082, .084, .99, 0), ring(.073, .074, 1.052, 0), ring(.045, .05, 1.075, 0)], 'Cloth')
    objs.append(H.build(mats))
    return objs
