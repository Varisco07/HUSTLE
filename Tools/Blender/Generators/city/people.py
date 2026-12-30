"""Mani articolate del banco e pezzi aggiuntivi per il cast."""
import math as m
import random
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


def hand_mesh(name, tris, poses=True, rest=None, fat=1.2):
    M = Mesh('raw')
    # palmo: ellissoidi sovrapposti, eminenza tenare, dorso
    M.ball((0, 0, .05), (.047, .019, .052), 'Skin', 20, 12)
    M.ball((0, .001, .012), (.031, .0205, .036), 'Skin', 18, 10)
    M.ball((-.022, -.008, .035), (.021, .0165, .034), 'Skin', 16, 10)
    M.ball((.025, -.007, .035), (.016, .0145, .036), 'Skin', 16, 10)
    M.ball((0, -.002, .078), (.047, .0155, .024), 'Skin', 18, 10)
    M.loft([[(.03 * a * m.cos(i * TAU / 18), .0225 * a * m.sin(i * TAU / 18), z) for i in range(18)] for a, z in ((.62, -.034), (.96, -.022), (1.04, .015))], 'Skin')
    for f in FINGERS:
        p, d, ax, r = chain(f)
        r = [q * fat for q in r]
        rr = [r[0] * 1.06, r[0], r[1], r[2] * .98]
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
        r = [q * fat for q in r]
        c = p[3] - d * .002 + up * r[2] * .93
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
        near = smooth(1 - (dist[f][sel] - r[0] * 1.5) / .012)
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
    # impugnatura vera attorno a una lattina: dita avvolte, pollice opposto
    'Hold': dict(index=(44, 56, 34, -5), middle=(48, 58, 36, -1), ring=(50, 58, 36, 3), little=(50, 56, 36, 8), thumb=(52, 26, 24, -4)),
    # pugno chiuso attorno a un manico sottile
    'Fist': dict(index=(66, 88, 52, -3), middle=(68, 90, 54, 0), ring=(70, 90, 54, 2), little=(70, 88, 54, 6), thumb=(60, 38, 40, -6)),
    # chiave fra pollice e fianco dell'indice; panino: dita larghe da un lato, pollice dall'altro
    'Lateral': dict(index=(46, 70, 40, 0), middle=(62, 80, 46, 0), ring=(66, 82, 48, 1), little=(68, 82, 48, 3), thumb=(20, 22, 26, 12)),
    'Wide': dict(index=(26, 36, 24, -7), middle=(30, 38, 26, -2), ring=(32, 38, 26, 4), little=(32, 36, 26, 11), thumb=(34, 16, 12, 2)),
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


def raw_hand(path):
    """Mano in formato proprio: triangoli e una serie di punti per posa. Il gioco miscela le pose da solo."""
    M, owner = hand_mesh('Hand', 5200)
    keys = ['Rest', 'Grip', 'Point', 'Pinch', 'Hold', 'Fist', 'Lateral', 'Wide']
    v0 = np.array(M.v, float)
    tri = {}
    for f, k in zip(M.f, M.mat):
        for i in range(1, len(f) - 1):
            tri.setdefault(M.slots[k], []).append((f[0], f[i], f[i + 1]))
    # Unity mostra la faccia con cross(b-a, c-a) uscente: la pelle si decide dal volume
    a, b, c = (v0[[t[i] for t in tri['Skin']]] for i in range(3))
    if np.sum(a * np.cross(b, c)) < 0:
        tri['Skin'] = [t[::-1] for t in tri['Skin']]
    import struct
    with open(path, 'wb') as f:
        f.write(struct.pack('<iiii', len(v0), len(keys), len(tri['Skin']) * 3, len(tri['Nail']) * 3))
        for k in keys:
            f.write(np.array(pose(M.v, owner, POSES[k]), '<f4').tobytes())
        for s in ('Skin', 'Nail'):
            f.write(np.array(tri[s], '<i4').tobytes())


def forearm(mats):
    """Manica con polsino a coste e pieghe, dal polso verso -z."""
    M = Mesh('Forearm')
    rings = []
    for j in range(34):
        t = j / 33
        z = -.03 - t * .52
        r = .041 + .02 * t
        ring = []
        for i in range(28):
            a = i * TAU / 28
            fold = .0035 * m.sin(t * 46 + 2.1 * m.sin(a + t * 5)) * m.exp(-t * 2.2) + .002 * m.sin(3 * a + t * 17)
            ring.append(((r + fold) * 1.05 * m.cos(a), (r + fold) * .95 * m.sin(a) - .001, z))
        rings.append(ring)
    M.loft(rings, 'Sleeve')
    rib = []
    for r, z in ((.033, -.0), (.0395, -.002), (.042, -.012), (.0425, -.03), (.0405, -.046), (.036, -.05)):
        rib.append([((r + .0011 * (i % 2)) * 1.05 * m.cos(i * TAU / 64), (r + .0011 * (i % 2)) * .95 * m.sin(i * TAU / 64), z) for i in range(64)])
    M.loft(rib, 'Sleeve', caps=False)
    return M.build(mats)


# ---------------------------------------------------------------- omini 0.7: testa grande, mani piene, scarpe grosse
# quote condivise con Puppet.cs: anca .66, spalla 1.12, gomito .885, collo 1.24
def ring(w, d, y, z=0, n=36, e=.8):
    c = lambda t: m.copysign(abs(t) ** e, t)
    return [(w * c(m.cos(i * TAU / n)), y, z + d * c(m.sin(i * TAU / n))) for i in range(n)]


def fine(rows, k=4):
    """Infittisce una sagoma (y, w, d, z) con Catmull-Rom."""
    P = [np.array(q, float) for q in rows]
    out = []
    for i in range(len(P) - 1):
        a, b, c, d = P[max(i - 1, 0)], P[i], P[i + 1], P[min(i + 2, len(P) - 1)]
        for j in range(k):
            u = j / k
            q = .5 * (2 * b + (c - a) * u + (2 * a - 5 * b + 4 * c - d) * u * u + (3 * b - a - 3 * c + d) * u ** 3)
            q[0] = b[0] + (c[0] - b[0]) * u
            out.append(tuple(q))
    return out + [tuple(P[-1])]


def dome(y, e=.8):
    return e + (1 - e) * min(1, max(0, (y - 1.56) / .16))


def stack(M, rows, mat, k=4, n=36, e=.8, caps=True):
    M.loft([ring(w, d, y, z, n, dome(y, e)) for y, w, d, z in fine(rows, k)], mat, caps=caps)


HEAD = [(1.225, .1, .09, .0), (1.24, .165, .15, .004), (1.275, .213, .195, .008), (1.34, .243, .222, .01), (1.43, .252, .23, .008), (1.53, .249, .228, .002), (1.62, .238, .22, -.004), (1.7, .205, .195, -.008), (1.76, .15, .147, -.01), (1.795, .085, .085, -.01), (1.806, .03, .03, -.01)]
BODY = [(.575, .185, .15, 0), (.6, .21, .17, 0), (.7, .217, .176, .002), (.82, .22, .18, .004), (.95, .222, .178, .004), (1.05, .216, .166, 0), (1.12, .195, .15, -.004), (1.175, .158, .13, -.008), (1.235, .11, .105, -.008)]


_smooth = {}


def at(rows, y):
    """(w, d, z) della sagoma alla quota y."""
    f = _smooth.get(id(rows)) if rows is HEAD or rows is BODY else None
    if f is None:
        f = fine(rows)
        if rows is HEAD or rows is BODY:
            _smooth[id(rows)] = f
    for a, b in zip(f, f[1:]):
        if a[0] <= y <= b[0]:
            u = (y - a[0]) / ((b[0] - a[0]) or 1)
            return tuple(a[i] + (b[i] - a[i]) * u for i in (1, 2, 3))
    return f[-1][1:] if y > f[-1][0] else f[0][1:]


def front(x, y, off=0., rows=BODY, e=.8, back=False):
    """Punto sulla superficie frontale del busto (o della testa)."""
    w, d, z = at(rows, y)
    w, d = w + off, d + off
    u = min(.999, abs(x) / w)
    q = d * (1 - u ** (2 / e)) ** (e / 2)
    return (x, y, z - q if back else z + q)


def panel(M, left, right, y0, y1, off, mat, rows=BODY, n=9, k=10, back=False):
    """Pannello appoggiato al busto fra due bordi x(y), con spessore."""
    f = lambda q, y: q(y) if callable(q) else q
    g = []
    for j in range(k + 1):
        y = y0 + (y1 - y0) * j / k
        a, b = f(left, y), f(right, y)
        g.append([front(a + (b - a) * i / n, y, off if 0 < i < n and 0 < j < k else off * .55, rows, back=back) for i in range(n + 1)])
    M.sheet(g, mat, True, flip=not back)
    edge = [g[0], g[-1], [r[0] for r in g], [r[-1] for r in g]]
    for r in edge:
        w = [(p[0] * .985, p[1], p[2] * .97) for p in r]
        M.sheet([r, w], mat, True); M.sheet([r, w], mat, True, flip=True)


def wrap(M, y0, y1, off, mat, gap=0., rows=BODY, n=40, k=10, lip=.016, puff=None):
    """Capo che gira attorno al busto, aperto davanti di 2*gap(y)."""
    f = lambda y: gap(y) if callable(gap) else gap
    g = []
    for j in range(k + 1):
        y = y0 + (y1 - y0) * j / k
        w, d, z = at(rows, y)
        o = off + (puff(y) if puff else 0)
        w, d = w + o, d + o
        e = .8
        c = lambda t: m.copysign(abs(t) ** e, t)
        a0 = m.asin(min(.98, (max(0, f(y)) / w) ** (1 / e)))
        row = []
        for i in range(n + 1):
            t = a0 + (TAU - 2 * a0) * i / n
            row.append((w * c(m.sin(t)), y, z + d * c(m.cos(t))))
        g.append(row)
    M.sheet(g, mat, True, flip=True); M.sheet([[(x * .96, y, z * .96) for x, y, z in r] for r in g], mat, True)
    if lip:
        M.tube(g[0], lip, mat, 7)
        if gap:
            M.tube([r[0] for r in g], lip * .8, mat, 7); M.tube([r[-1] for r in g], lip * .8, mat, 7)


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


def fuse(M, mat, tris, voxel=.0085, soft=7):
    """Scolpisce in un pezzo solo tutto cio' che usa un materiale: niente palline o tubi in vista."""
    if mat not in M.slots:
        return
    s = M.slots.index(mat)
    pick = [i for i, q in enumerate(M.mat) if q == s]
    used = sorted({v for i in pick for v in M.f[i]})
    ix = {v: k for k, v in enumerate(used)}

    def raw(G):
        G.add([M.v[v] for v in used], [tuple(ix[v] for v in M.f[i]) for i in pick], mat, True, orient=False)
    O = organic(M.name, raw, tris, voxel, soft, mat)
    keep = [i for i in range(len(M.f)) if M.mat[i] != s]
    M.f, M.smooth, M.uv, M.mat = [M.f[i] for i in keep], [M.smooth[i] for i in keep], [M.uv[i] for i in keep], [M.mat[i] for i in keep]
    alive = sorted({v for f in M.f for v in f})
    ix = {v: k for k, v in enumerate(alive)}
    M.v = [M.v[v] for v in alive]
    M.f = [tuple(ix[v] for v in f) for f in M.f]
    M.add(O.v, O.f, mat, True, orient=False)


def drape(M, end, spread=.02, wave=0., open_=56, thick=.05):
    """Chioma: volume chiuso che incornicia il viso e, sotto le spalle, resta dietro la schiena."""
    rings = []
    n = 14
    for j in range(n + 1):
        y = 1.73 - (1.73 - end) * j / n
        w, d, z = at(HEAD, max(1.44, min(1.77, y)))
        low = min(1, max(0, (1.27 - y) / .12))
        q = spread * m.sin(m.pi * min(1, j / n)) + wave * m.sin(j * 1.35)
        W, D, a0 = (w + .035 + q) * (1 - low) + .19 * low, (d + .036 + q) * (1 - low) + (at(BODY, max(.8, min(1.2, y)))[1] + .075) * low, open_ + (112 - open_) * low
        e = .85
        c = lambda v: m.copysign(abs(v) ** e, v)
        A = np.radians(np.linspace(a0, 360 - a0, 26))
        out = [(W * c(m.sin(a)), y, z - .012 + D * c(m.cos(a))) for a in A]
        inn = [(max(.02, W - thick) * c(m.sin(a)), y, z - .012 + max(.02, D - thick) * c(m.cos(a))) for a in A[::-1]]
        rings.append(out + inn)
    M.loft(rings, 'Hair')


def cap(M, y0, grow, mat, top=1.0, z=0., cut=None):
    """Calotta sopra la testa da y0 in su, scostata di grow."""
    rows = [(y, w, d, q) for y, w, d, q in fine(HEAD, 5) if y >= y0]
    M.loft([ring(w + grow, d + grow, y + (y - y0) * (top - 1) + grow * min(1, max(0, (y - 1.6) / .15)), q + z, 40, dome(y)) for y, w, d, q in rows], mat)


# ---------------------------------------------------------------- capelli a ciocche
HAIRLINE = [(0, 51), (30, 52), (50, 57), (62, 72), (70, 88), (78, 80), (92, 68), (108, 84), (125, 100), (180, 106)]  # azimut dal volto, angolo dalla sommita'


def polar(th, a):
    th, a = m.radians(th), m.radians(a)
    return np.array((m.sin(th) * m.sin(a), m.cos(th), m.sin(th) * m.cos(a)))


def aim(d):
    """Angolo dalla sommita' e azimut di una direzione."""
    d = d / np.linalg.norm(d)
    return m.degrees(m.acos(max(-1, min(1, d[1])))), m.degrees(m.atan2(d[0], d[2]))


def hem(a):
    a = abs((a + 180) % 360 - 180)
    return float(np.interp(a, [q[0] for q in HAIRLINE], [q[1] for q in HAIRLINE]))


def scalp(d, off=0.):
    """Punto della testa lungo una direzione dal suo centro, scostato verso l'esterno."""
    d = np.array(d, float); d /= np.linalg.norm(d)
    lo, hi = .02, .5
    for _ in range(16):
        k = (lo + hi) / 2; x, y, z = d * k + (0, 1.5, 0)
        if y > 1.806 or y < 1.23:
            hi = k; continue
        w, e, c = at(HEAD, y)
        if (abs(x) / w) ** 2.5 + (abs(z - c) / e) ** 2.5 < 1:
            lo = k
        else:
            hi = k
    return d * (lo + off) + (0, 1.5, 0)


def strand(M, pts, w, t, tip=.12, root=.55, mat='Hair', n=8):
    """Ciocca affusolata: sezione a lente adagiata sulla testa, larga in mezzo e appuntita in fondo."""
    P = [np.array(q, float) for q in pts]
    rings = []
    for i, q in enumerate(P):
        u = i / (len(P) - 1)
        d = P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]; d /= np.linalg.norm(d) or 1
        o = q - (0, min(q[1], 1.5), 0); o /= np.linalg.norm(o) or 1
        s = np.cross(d, o); s /= np.linalg.norm(s) or 1
        o = np.cross(s, d)
        k = (root + (1 - root) * min(1, u * 3.2)) * (tip + (1 - tip) * (1 - max(0, (u - .45) / .55) ** 2))
        rings.append([tuple(q + s * w * k * m.cos(a) + o * t * (k * .6 + .4 * min(1, k * 1.6)) * m.sin(a)) for a in [h * TAU / n for h in range(n + 1)]])
    M.loft(rings, mat)


def comb(M, n, w, t, off, tilt=24, sweep=0., start=6, lift=.02, end=1., only=None, phase=0., k=8, seed=1):
    """Ciocche che partono dalla rosa dei capelli, dietro la sommita', e scendono fino all'attaccatura."""
    r = random.Random(seed); c, s = m.cos(m.radians(tilt)), m.sin(m.radians(tilt))
    turn = lambda d: np.array((d[0], d[1] * c + d[2] * s, d[2] * c - d[1] * s))
    for i in range(n):
        a0 = (i + phase) * 360 / n + r.uniform(-3, 3)
        far = start
        while far < 150:
            th, a = aim(turn(polar(far, a0 + sweep * (far / 90))))
            if th > hem(a) * end:
                break
            far += 2
        th, a = aim(turn(polar(far, a0)))
        if only and not only(a):
            continue
        far += r.uniform(-4, 3)
        strand(M, [scalp(turn(polar(start + (far - start) * u, a0 + sweep * ((start + (far - start) * u) / 90))), off + lift * m.sin(m.pi * min(1, u * 1.08)) ) for u in np.linspace(0, 1, k)], w * r.uniform(.88, 1.12), t)


def parted(M, n, w, t, off, px=0., to=78, back=26, seed=2, k=8):
    """Capelli divisi dalla riga: ogni ciocca nasce sulla riga e scende di lato, scivolando un po' indietro."""
    r = random.Random(seed)
    for s in (-1, 1):
        for i in range(n):
            f = 50 - i * 112 / (n - 1)
            pts = []
            for u in np.linspace(0, 1, k):
                b = m.radians(f - back * u ** 1.3 * (1 if f > -20 else .3)); e = m.radians(px * 90 + s * (1 + (to + r.uniform(-1, 1)) * u))
                pts.append(scalp((m.sin(e), m.cos(e) * m.cos(b), m.cos(e) * m.sin(b)), off + .012 * m.sin(m.pi * min(1, u * 1.1)) + (.006 if i % 2 else 0)))
            strand(M, pts, w * r.uniform(.9, 1.1), t, .5)


def gather(M, knot, n, w, t, off):
    """Capelli tirati verso un nodo dietro la testa."""
    K = polar(*knot)
    for i in range(n):
        a = i * 360 / n + 3
        A = polar(hem(a) - 1.5, a); g = m.acos(max(-1, min(1, float(A @ K))))
        strand(M, [scalp((A * m.sin((1 - u) * g) + K * m.sin(u * g)) / m.sin(g), off + .008 * m.sin(m.pi * u)) for u in np.linspace(0, .97, 9)], w, t, .45, .7)


def mane(u, y, off=0., open_=56, spread=.006):
    """Superficie di una chioma sciolta: u da 0 a 1 gira dietro la testa, y scende."""
    w, d, z = at(HEAD, max(1.44, min(1.77, y)))
    low = min(1, max(0, (1.36 - y) / .26)); low = low * low * (3 - 2 * low)
    snug = min(1, max(0, (1.74 - y) / .2)); snug = snug * snug * (3 - 2 * snug)
    W = (w + .006 + (.022 + spread) * snug + off) * (1 - low) + (.222 + off) * low + .034 * m.exp(-((y - 1.455) / .1) ** 2)   # le orecchie restano sotto
    D = (d + .006 + (.014 + spread) * snug + off) * (1 - low) + (at(BODY, max(.8, min(1.2, y)))[1] + .085 + off) * low
    a0 = open_ + (112 - open_) * low; a = m.radians(a0 + (360 - 2 * a0) * u)
    c = lambda v: m.copysign(abs(v) ** .85, v)
    return np.array((W * c(m.sin(a)), y, z - .012 + D * c(m.cos(a))))


def loose(M, end, n, w, t, open_=56, wave=0., curl=0., top=1.7, seed=3):
    """Lunghezze: un fondo pieno e due strati di ciocche con le punte sfalsate."""
    r = random.Random(seed)
    rows = []
    for y in np.linspace(top - .02, end + .06, 15):
        a = [tuple(mane(u, y, -.004, open_ + 2)) for u in np.linspace(0, 1, 27)]; b = [tuple(mane(u, y, -.044, open_ + 2)) for u in np.linspace(1, 0, 27)]
        rows.append(a + b)
    M.loft(rows, 'Hair')
    for lay in (0, 1):
        for i in range(n):
            u0 = min(1, max(0, (i + (.5 if lay else 0)) / (n - 1)))
            e = end + r.uniform(-.03, .04) + (.05 if lay else 0)
            pts = []
            for q in np.linspace(0, 1, 13):
                y = top + (e - top) * q
                p = mane(min(1, max(0, u0 + wave * m.sin(q * 9 + i * .5) * .035)), y, .006 + .014 * lay + .01 * wave * m.sin(q * 9 + i), open_)
                if curl:
                    k = curl * max(0, q - .72) / .28; p = p * (1 - .22 * k, 1, 1 - .22 * k)
                pts.append(p)
            strand(M, pts, w * r.uniform(.88, 1.12), t, .16, .8)


def spring(M, base, axis, length, rad, thick, turns, n=5, k=13, seed=0):
    """Ricciolo a molla."""
    A = np.array(axis, float); A /= np.linalg.norm(A)
    U = np.cross(A, (.3, .1, .95)); U /= np.linalg.norm(U); W_ = np.cross(A, U)
    M.tube([tuple(np.array(base) + A * length * u + rad * (1 - .45 * u) * (U * m.cos(turns * TAU * u + seed) + W_ * m.sin(turns * TAU * u + seed))) for u in np.linspace(0, 1, k)], thick, 'Hair', n)


def under(M, grow=.01, y0=1.56):
    """Fondo aderente sotto le ciocche: segue l'attaccatura, cosi' la pelle non traspare."""
    A = np.linspace(0, 360, 48, endpoint=False)
    v = [tuple(scalp((0, 1, 0), o)) for o in (grow, -.03)]
    Q = [.15, .3, .45, .6, .75, .88, 1.]
    for o in (grow, -.03):
        for q in Q:
            v += [tuple(scalp(polar((hem(a) - 1.5) * q, a), o)) for a in A]
    n, k, f = 48, len(Q), []
    ix = lambda side, row, c: 2 + side * k * n + row * n + c % n
    for c in range(n):
        for side in (0, 1):
            q = [(side, ix(side, 0, c), ix(side, 0, c + 1))] + [(ix(side, h, c), ix(side, h + 1, c), ix(side, h + 1, c + 1), ix(side, h, c + 1)) for h in range(k - 1)]
            f += [e if side == 0 else e[::-1] for e in q]
        f.append((ix(0, k - 1, c), ix(1, k - 1, c), ix(1, k - 1, c + 1), ix(0, k - 1, c + 1)))
    M.add(v, f, 'Hair', True)


def locks(M, pts, r, seed=0):
    """Ciocche corte che spuntano da sotto un cappello."""
    g = random.Random(seed + len(pts))
    for i, (x, y, z) in enumerate(pts):
        n = m.hypot(x, z) or 1; o = (x / n, z / n); l = r * g.uniform(2.3, 3.4)
        strand(M, [(x + o[0] * (.004 + .012 * m.sin(u * 2.6)), y + r * 1.3 - l * u, z + o[1] * (.004 + .012 * m.sin(u * 2.6))) for u in np.linspace(0, 1, 6)], r * 1.05, r * .5, .15, .9, n=7)


def around(y, a0, a1, n, grow=.01):
    """Punti sulla testa a quota y, angolo 0 = fronte."""
    w, d, z = at(HEAD, y)
    c = lambda t: m.copysign(abs(t) ** .8, t)
    return [((w + grow) * c(m.sin(m.radians(a0 + (a1 - a0) * i / max(1, n - 1)))), y, z + (d + grow) * c(m.cos(m.radians(a0 + (a1 - a0) * i / max(1, n - 1))))) for i in range(n)]


def extras(mats):
    """Tutti i pezzi del guardaroba. Fronte verso +z."""
    out = []

    def new(n):
        q = Mesh(n)
        out.append(q)
        return q
    # ------------------------------------------------ volto
    F = new('Face')
    stack(F, HEAD, 'Skin', 5, 44)
    for s in (-1, 1):
        F.ball((s * .262, 1.455, -.012), (.05, .072, .058), 'Skin', 20, 14)
        F.ball((s * .294, 1.455, .004), (.017, .043, .034), 'Lip', 14, 10)
        g = []
        for q, o in ((1.0, -.004), (.985, .004), (.9, .0085), (.6, .012), (.3, .013), (.02, .013)):
            g.append([front(s * .088 + .068 * q * m.cos(i * TAU / 32), 1.5 + .072 * q * m.sin(i * TAU / 32), o, HEAD) for i in range(33)])
        F.sheet(g, 'Eye', True); F.sheet(g, 'Eye', True, flip=True)
    F.cyl((0, 1.18, -.01), (0, 1.25, 0), .1, 'Skin', n=26)
    F.ball((0, 1.438, .238), (.03, .024, .026), 'Skin', 16, 10)
    P = new('Pupils')

    def spot(M, x, y, rx, ry, off, mat):
        g = [[front(x + rx * q * m.cos(i * TAU / 26), y + ry * q * m.sin(i * TAU / 26), off + o, HEAD) for i in range(27)] for q, o in ((1, 0), (.92, .003), (.5, .0045), (.02, .0045))]
        M.sheet(g, mat, True); M.sheet(g, mat, True, flip=True)
    for s in (-1, 1):
        spot(P, s * .075, 1.5, .034, .046, .0135, 'Ink'); spot(P, s * .075 - .012, 1.521, .0095, .0125, .0178, 'Shine')
    B = new('Blink')
    for s in (-1, 1):
        g = []
        for j in range(9):
            v = -1 + j / 4
            row = []
            for i in range(11):
                u = -1 + i / 5
                k = m.sqrt(max(0, 1 - v * v))
                row.append(front(s * .09 + .075 * u * k, 1.505 + .081 * v, .019, HEAD))
            g.append(row)
        B.sheet(g, 'Skin', True, flip=True); B.sheet(g, 'Skin', True)
        B.tube([front(s * .09 + .062 * (i / 5 - 1), 1.482 - .012 * (1 - (i / 5 - 1) ** 2), .024, HEAD) for i in range(11)], .005, 'Ink', 5)
    for s in (-1, 1):
        W = new('Brow' + str(s))
        x = -s
        pts = [front(x * (.02 + .138 * u), 1.565 + .03 * u - .02 * u * u, .014, HEAD) for u in (0, .25, .5, .75, 1)]
        # due pennellate affusolate, non mattoncini
        strand(W, [front(x * (.018 + .14 * u), 1.561 + .032 * u - .02 * u * u, .012, HEAD) for u in np.linspace(0, 1, 9)], .0235, .0165, .3, .85)
    L = new('Mouth')
    L.tube([front(-.045 + .09 * i / 10, 1.362 + .007 * m.sin(m.pi * i / 10), .003, HEAD) for i in range(11)], .0052, 'Lip', 7)
    # ------------------------------------------------ capelli e copricapi
    M = new('Crop')
    under(M)
    # lati corti e aderenti, sopra una massa mossa in avanti e di lato
    comb(M, 30, .034, .013, .008, 24, 10, 34, .004, 1., lambda a: abs(a) > 52, seed=4)
    comb(M, 20, .05, .022, .018, 24, 34, 5, .022, .95, seed=5); comb(M, 13, .056, .026, .036, 24, 46, 8, .024, .86, lambda a: abs(a) < 118, .5, seed=6)
    M = new('Curly')
    under(M, .014)
    r = random.Random(8)
    for i in range(84):
        y = 1 - 1.42 * (i + .5) / 84; a = i * 137.508; th = m.degrees(m.acos(y))
        if th < hem(a) + 5:
            d = polar(th, a); q = scalp(d, .016); spring(M, q, d * (1, .4, 1) + (0, -.55 if th > 40 else .25, 0), r.uniform(.07, .1), .026, .0185, 1.8, 7, 15, i)
    M = new('Balding')
    M.ball((0, 1.7, -.2), (.02, .01, .01), 'Skin', 6, 4)
    M = new('Thinning')
    r = random.Random(3)
    for lay in (0, 1):
        for i in range(17 - lay):
            a = 76 + (i + .5 * lay) * 208 / 16; h = hem(a)
            strand(M, [scalp(polar(h - 30 + lay * 9 + (31 - lay * 7) * u, a + 8 * u), .008 + .007 * lay + .008 * m.sin(m.pi * u)) for u in np.linspace(0, 1, 7)], .034, .014, .2, .5)
    M = new('LongHair')
    under(M, .012); parted(M, 12, .042, .02, .022, 0, 92, 18); loose(M, .97, 15, .036, .019)
    M = new('Bun')
    under(M); gather(M, (38, 180), 34, .031, .014, .011)
    c = np.array(scalp(polar(38, 180), .075))
    M.ball(tuple(c), (.072, .068, .072), 'Hair', 18, 12)
    for i in range(3):   # il nodo: tre ciocche avvolte
        q = [tuple(c + np.array(((.078 - .012 * m.sin(u * 3 + i)) * m.cos(u * TAU + i * 2.1), (-.03 + .03 * i) + .022 * m.sin(u * TAU * 1.5 + i), (.078 - .012 * m.sin(u * 3 + i)) * m.sin(u * TAU + i * 2.1)))) for u in np.linspace(0, 1.05, 22)]
        M.tube(q, .029, 'Hair', 8)
    M.lathe(tuple(c - (0, .085, -.02)), [(.055, 0), (.064, .012), (.055, .026)], 'Lip', 18)
    M = new('Ponytail')
    under(M); gather(M, (52, 180), 34, .031, .014, .011)
    c = np.array(scalp(polar(52, 180), .03)); r = random.Random(5)
    for i in range(13):
        a = i * 2.4; q = .03 * (i / 13) ** .5; e = r.uniform(.4, .5)
        strand(M, [tuple(c + np.array((q * m.cos(a) * (1 + 1.5 * m.sin(m.pi * min(1, u * 1.15))) + .02 * m.sin(u * 5), .02 + .05 * m.sin(u * 2.2) - e * u ** 1.25, -.02 + q * m.sin(a) * (1 + 1.3 * m.sin(m.pi * u)) - .1 * m.sin(min(1, u * 1.5) * m.pi * .62)))) for u in np.linspace(0, 1, 12)], .031, .022, .12, .75)
    M.tube([tuple(c + np.array((.043 * m.cos(a), .03 + .02 * m.sin(a), -.018 + .036 * m.sin(a)))) for a in np.linspace(0, TAU, 19)], .015, 'Lip', 8)
    for s in (-1, 1):   # due ciocche libere accanto al viso
        strand(M, [front(s * (.03 + .19 * u ** .6), 1.675 - .27 * u ** 1.6, .016 + .02 * m.sin(u * 3), HEAD) for u in np.linspace(0, 1, 9)], .017, .011, .1, .6)
    M = new('Bob')
    under(M, .012); parted(M, 12, .042, .02, .022, 0, 90, 10); loose(M, 1.27, 17, .034, .02, 60, 0, 1)
    for i in range(11):   # frangia piena, piu' corta al centro
        x = -.19 + i * .038
        strand(M, [front(x * (.35 + .65 * u), 1.765 - (.165 + .05 * abs(x) / .19) * u, .012 + .02 * m.sin(u * 2.6), HEAD) for u in np.linspace(0, 1, 8)], .03, .017, .3, .6)
    M = new('Waves')
    under(M, .012); parted(M, 12, .044, .021, .024, .12, 90, 18, 7); loose(M, 1.0, 14, .042, .023, 58, 1., 0, 1.7, 9)
    M = new('Afro')
    M.ball((0, 1.68, -.04), (.325, .255, .295), 'Hair', 30, 20)
    for i in range(150):
        y = 1 - 1.5 * (i + .5) / 150; a = i * 2.39996; q = m.sqrt(max(0, 1 - y * y)); d = np.array((q * m.cos(a), y, q * m.sin(a))); c = np.array((0, 1.68, -.04)) + d * (.32, .25, .29)
        if not (c[2] > .1 and c[1] < 1.64):
            spring(M, c, d, .045, .031, .019, 1.2, 7, 11, i * 1.7)
    M.loft([ring(.262, .25, 1.63, .0, 40, .85), ring(.266, .256, 1.655, .0, 40, .85), ring(.258, .25, 1.68, 0, 40, .85)], 'Cloth', caps=False)
    M = new('Braid')
    under(M); parted(M, 11, .036, .016, .014, 0, 80, 8, 4)
    for i in range(3):   # treccia vera a tre capi, che passa davanti alla spalla
        q = []
        for u in np.linspace(0, 1, 40):
            y = 1.47 - .52 * u; k = 1 - .45 * u; f = u * TAU * 3.6 + i * TAU / 3
            x, z = (.262 - .13 * min(1, u * 2.2), .06 + .1 * min(1, u * 2.4)) if y > 1.2 else (front(.137 - .02 * u, y, .042)[0], front(.137 - .02 * u, y, .042)[2])
            q.append((x + .026 * k * m.sin(f), y, z + .015 * k * m.sin(2 * f)))
        M.tube(q, .0215, 'Hair', 7)
    M.lathe((.112, .925, front(.112, .93, .03)[2]), [(.02, 0), (.028, .015), (.02, .03)], 'Lip', 12)
    M = new('Lashes')
    for s in (-1, 1):
        M.tube([front(s * .088 + .071 * m.cos(a), 1.5 + .075 * m.sin(a), .011, HEAD) for a in np.linspace(.15 if s > 0 else m.pi - .15, m.pi * .8 if s > 0 else m.pi * .2, 12)], .0085, 'Ink', 7)
        for a, L_ in ((.12, .036), (.42, .034), (.74, .028)):
            a_ = a if s > 0 else m.pi - a
            p0, p1 = [front(s * .088 + (.071 + q) * m.cos(a_), 1.5 + (.075 + q) * m.sin(a_) + q * .4, .012 + q * .35, HEAD) for q in (0, L_)]
            M.cyl(p0, p1, .008, 'Ink', .0025, 7)
    M = new('LipsF')
    for s in (-1, 1):
        M.ball(front(s * .017, 1.367, .001, HEAD), (.023, .0105, .012), 'Rouge', 12, 8)
    M.ball(front(0, 1.353, .002, HEAD), (.031, .0125, .013), 'Rouge', 14, 8)
    M = new('Hoops')
    for s in (-1, 1):
        M.tube([(s * .3, 1.345 + .038 * m.cos(a), .0 + .038 * m.sin(a)) for a in np.linspace(0, TAU, 19)], .0075, 'GoldTrim', 6)
    M = new('SkinTorso')
    stack(M, [(y, w * .97, d * .97, z) for y, w, d, z in BODY], 'Skin', 4, 40)
    M = new('Dress')
    rows = [ring(w, d, y, z, 40, .86) for y, w, d, z in fine([(.36, .345, .34, 0), (.45, .325, .31, 0), (.58, .272, .245, 0), (.7, .222, .182, 0), (.82, .212, .172, .002), (.95, .224, .182, .004), (1.06, .222, .173, 0), (1.12, .2, .156, -.004)], 4)]
    for j, q in enumerate(rows):
        k = max(0, 1 - j / 9)
        rows[j] = [(x * (1 + .05 * k * m.cos(i * TAU / 40 * 10)), y, z * (1 + .05 * k * m.cos(i * TAU / 40 * 10))) for i, (x, y, z) in enumerate(q)]
    M.loft(rows, 'Cloth'); M.loft([ring(.222, .182, .775, .002, 40, .86), ring(.222, .182, .82, .002, 40, .86)], 'Trim', caps=False)
    for s in (-1, 1):
        for bk in (False, True):
            panel(M, s * .115 - .028, s * .115 + .028, 1.08, 1.18, .012, 'Cloth', n=2, k=5, back=bk)
    M = new('Mohawk')
    under(M, .004)
    r = random.Random(2)
    for lay in (-1, 1, 0):
        for i in range(12):
            f = 56 - i * 13; d = np.array((lay * .16, m.cos(m.radians(f)), m.sin(m.radians(f)))); q = scalp(d, 0); l = (.13 + .085 * m.sin(m.pi * (i + .8) / 12.6)) * (.72 if lay else 1) * r.uniform(.92, 1.08)
            strand(M, [tuple(q + d * (1, 1, 1) / np.linalg.norm(d) * l * u + np.array((lay * -.02 * u, 0, -.055 * u * u))) for u in np.linspace(0, 1, 7)], .036, .024, .06, 1.)
    M = new('Beanie')
    cap(M, 1.62, .026, 'Trim', 1.1, -.006); locks(M, around(1.545, 98, 262, 13, -.004), .026)
    M.loft([ring(*(lambda q: (q[0] + g, q[1] + g))(at(HEAD, y)), y, -.004) for y, g in ((1.6, .012), (1.61, .032), (1.655, .036), (1.685, .032), (1.69, .02))], 'Trim')
    M = new('Cap')
    cap(M, 1.62, .022, 'Trim', 1.06, -.006); locks(M, around(1.545, 98, 262, 13, -.004), .026)
    M.loft([ring(*(lambda q: (q[0] + g, q[1] + g))(at(HEAD, y)), y, -.004) for y, g in ((1.6, .01), (1.607, .026), (1.64, .026), (1.646, .012))], 'Trim')
    # visiera girata all'indietro, con l'asola sulla fronte
    g = [[(x * .2, 1.6 + .02 * (1 - x * x) - .035 * k, -.2 - .15 * k * m.sqrt(max(0, 1 - (x * .82) ** 2))) for x in np.linspace(-1, 1, 13)] for k in np.linspace(0, 1, 5)]
    M.sheet(g, 'Trim', True); M.sheet([[(x, y - .014, z) for x, y, z in q] for q in g], 'Trim', True, flip=True)
    M.tube([front(.075 * m.cos(a), 1.632 + .062 * m.sin(a), .03, HEAD) for a in np.linspace(0, m.pi, 11)], .011, 'Ink', 7)
    M.tube([front(-.075 + .15 * i / 6, 1.632, .03, HEAD) for i in range(7)], .012, 'Trim', 7)
    M.ball((0, 1.8, -.01), (.022, .012, .022), 'Trim', 12, 7)
    M = new('FlatCap')
    M.loft([ring(w, d, y, z, 40, .92) for y, w, d, z in fine([(1.605, .255, .24, 0), (1.63, .285, .285, .012), (1.68, .305, .31, .02), (1.75, .29, .29, .005), (1.81, .21, .21, -.02), (1.832, .09, .09, -.03)], 4)], 'Trim')
    g = [[(x * .2, 1.632 - .045 * k - .02 * x * x, .2 + .13 * k * m.sqrt(max(0, 1 - (x * .85) ** 2))) for x in np.linspace(-1, 1, 13)] for k in np.linspace(0, 1, 5)]
    M.sheet(g, 'Trim', True, flip=True); M.sheet([[(x, y - .02, z) for x, y, z in q] for q in g], 'Trim', True); M.tube([(x, y - .01, z) for x, y, z in g[-1]], .013, 'Trim', 7)
    M.ball((0, 1.838, -.03), (.022, .012, .022), 'Trim', 12, 7); crop0 = locks(M, around(1.555, 74, 286, 18, .004), .03)

    def brim(M, y, r0, r1, sag, mat, z=0., curl=0.):
        rows = []
        for r_, h in ((r0, 0), ((r0 + r1) / 2, sag * .45), (r1, sag)):
            rows.append([(r_ * m.cos(i * TAU / 44), y + h + curl * (m.cos(i * TAU / 44) ** 2) * (r_ - r0) / (r1 - r0), z + r_ * 1.04 * m.sin(i * TAU / 44)) for i in range(45)])
        M.sheet(rows, mat, True); M.sheet(rows, mat, True, flip=True); M.sheet([[(a, b - .016, c) for a, b, c in q] for q in rows], mat, True, flip=True); M.tube([(a, b - .008, c) for a, b, c in rows[-1]], .012, mat, 7)
    M = new('Fedora')
    brim(M, 1.645, .235, .385, -.02, 'Hat', 0, .05)
    M.loft([ring(w, d, y, z, 40, .95) for y, w, d, z in fine([(1.64, .252, .25, 0), (1.72, .245, .245, 0), (1.8, .23, .235, 0), (1.85, .2, .21, 0), (1.862, .12, .15, 0), (1.835, .04, .09, 0)], 4)], 'Hat')
    M.loft([ring(.256, .254, 1.65, 0, 40, .95), ring(.256, .254, 1.71, 0, 40, .95)], 'Ink', caps=False); locks(M, around(1.56, 72, 288, 18, .004), .03)
    M = new('Bucket')
    M.loft([ring(w, d, y, z, 40, .95) for y, w, d, z in fine([(1.63, .258, .25, 0), (1.74, .238, .235, 0), (1.825, .21, .205, 0), (1.842, .1, .1, 0)], 4)], 'Hat')
    brim(M, 1.645, .245, .36, -.085, 'Hat'); M.loft([ring(.259, .253, 1.655, 0, 40, .95), ring(.253, .248, 1.695, 0, 40, .95)], 'Ink', caps=False); locks(M, around(1.55, 82, 278, 16, .0), .026)
    M = new('TopHat')
    brim(M, 1.665, .22, .335, .0, 'Ink', 0, .03)
    M.loft([ring(.232, .23, 1.66, 0, 40, .97), ring(.225, .222, 1.82, 0, 40, .97), ring(.245, .242, 2.0, 0, 40, .97), ring(.23, .228, 2.012, 0, 40, .97)], 'Ink')
    M.loft([ring(.236, .234, 1.672, 0, 40, .97), ring(.231, .229, 1.73, 0, 40, .97)], 'Lip', caps=False); locks(M, around(1.56, 72, 288, 18, .004), .03)
    M = new('HardHat')
    M.loft([ring(w, d, y, z, 44, .97) for y, w, d, z in fine([(1.61, .272, .27, 0), (1.68, .272, .272, 0), (1.76, .235, .24, 0), (1.815, .16, .165, 0), (1.835, .06, .06, 0)], 5)], 'Hard')
    M.tube([(0, 1.62 + .225 * m.sin(a), .278 * m.cos(a)) for a in np.linspace(.05, m.pi - .05, 17)], .024, 'Hard', 8)
    for s in (-1, 1):
        M.tube([(s * .1 * m.sin(a) ** .3, 1.62 + .205 * m.sin(a), .262 * m.cos(a)) for a in np.linspace(.12, m.pi - .12, 15)], .014, 'Hard', 7)
    brim(M, 1.622, .262, .305, -.012, 'Hard'); g = [[(x * .2, 1.618 - .02 * k, .24 + .12 * k * m.sqrt(max(0, 1 - (x * .85) ** 2))) for x in np.linspace(-1, 1, 13)] for k in np.linspace(0, 1, 4)]
    M.sheet(g, 'Hard', True, flip=True); M.sheet([[(x, y - .014, z) for x, y, z in q] for q in g], 'Hard', True); locks(M, around(1.555, 74, 286, 16, .002), .028)
    M = new('CookCap')
    M.loft([ring(w, d, y, z, 40, .92) for y, w, d, z in fine([(1.6, .258, .242, 0), (1.66, .268, .25, 0), (1.75, .262, .245, -.01), (1.83, .19, .18, -.02), (1.85, .07, .07, -.02)], 4)], 'Sole')
    M.loft([ring(.262, .246, 1.597, 0), ring(.268, .252, 1.655, 0)], 'Sole', caps=False); locks(M, around(1.545, 74, 286, 18, .004), .03)
    M = new('Headphones')
    cap(M, 1.62, .024, 'Hair', 1.03, -.006); locks(M, around(1.5, 88, 272, 15, .016), .045); locks(M, around(1.58, 70, 290, 19, .016), .044)
    for i in range(9):
        q = front(-.17 + i * .0425, 1.625 - .02 * (i % 2), .014, HEAD); M.ball((q[0], q[1] + .015, q[2]), (.034, .05, .026), 'Hair', 12, 9)
    M.tube([(.3 * m.cos(a), 1.5 + .335 * m.sin(a), -.01) for a in np.linspace(.02, m.pi - .02, 23)], .024, 'Cloth', 10)
    for s in (-1, 1):
        M.cyl((s * .25, 1.47, -.01), (s * .325, 1.47, -.01), .09, 'Cloth', .078, 26); M.cyl((s * .24, 1.47, -.01), (s * .262, 1.47, -.01), .1, 'Ink', n=26); M.cyl((s * .322, 1.47, -.01), (s * .332, 1.47, -.01), .05, 'Trim', n=22)
    M = new('HoodUp')
    rows = []
    for y, w, d, z in fine([(1.17, .2, .2, -.02), (1.27, .285, .275, -.02), (1.42, .325, .31, -.025), (1.58, .325, .312, -.03), (1.72, .27, .265, -.045), (1.8, .16, .165, -.06), (1.83, .05, .06, -.07)], 4):
        a0 = 48 * max(0, 1 - ((y - 1.45) / .24) ** 2) ** .5
        rows.append([(w * m.copysign(abs(m.sin(t)) ** .86, m.sin(t)), y, z + d * m.copysign(abs(m.cos(t)) ** .86, m.cos(t))) for t in np.radians(np.linspace(a0, 360 - a0, 40))])
    M.sheet(rows, 'Cloth', True, flip=True); M.sheet([[(x * .93, y, z * .93) for x, y, z in q] for q in rows], 'Ink', True)
    w_ = [q for q in rows if abs(q[0][1] - 1.45) < .245]
    M.tube([q[0] for q in w_], .024, 'Cloth', 8); M.tube([q[-1] for q in w_], .024, 'Cloth', 8)
    g = [[front(x, y, .016, HEAD) for x in np.linspace(-.236, .236, 17)] for y in np.linspace(1.25, 1.445, 9)]
    M.sheet(g, 'Ink', True, flip=True)
    M = new('PoliceCap')
    M.loft([ring(w, d, y, z, 44, .95) for y, w, d, z in fine([(1.63, .255, .245, 0), (1.69, .262, .255, 0), (1.735, .33, .325, .01), (1.775, .345, .338, .012), (1.82, .3, .295, 0), (1.842, .1, .1, 0)], 4)], 'Navy')
    M.loft([ring(.26, .25, 1.632, 0, 44, .95), ring(.265, .258, 1.69, 0, 44, .95)], 'Ink', caps=False)
    g = [[(x * .215, 1.642 - .055 * k - .012 * x * x, .195 + .14 * k * m.sqrt(max(0, 1 - (x * .85) ** 2))) for x in np.linspace(-1, 1, 13)] for k in np.linspace(0, 1, 5)]
    M.sheet(g, 'Ink', True, flip=True); M.sheet([[(x, y - .014, z) for x, y, z in q] for q in g], 'Ink', True); M.tube([(x, y - .007, z) for x, y, z in g[-1]], .01, 'Ink', 7)
    M.cyl((0, 1.75, .325), (0, 1.752, .35), .042, 'GoldTrim', .038, 8); M.ball((0, 1.752, .352), (.02, .024, .008), 'Shine', 10, 7); locks(M, around(1.555, 74, 286, 16, .002), .028)
    # ------------------------------------------------ volto: accessori
    M = new('Glasses')
    for s in (-1, 1):
        M.tube([front(s * .095 + .079 * m.copysign(abs(m.cos(a)) ** .7, m.cos(a)), 1.503 + .07 * m.copysign(abs(m.sin(a)) ** .7, m.sin(a)), .034, HEAD) for a in np.linspace(0, TAU, 29)], .0115, 'Ink', 7)
        M.tube([front(s * .172, 1.525, .03, HEAD), (s * .245, 1.525, .1), (s * .272, 1.515, -.01)], .011, 'Ink', 7)
    M.tube([front(x, 1.513, .036, HEAD) for x in (-.018, 0, .018)], .011, 'Ink', 7)
    M = new('Shades')
    for s in (-1, 1):
        g = []
        for q, o in ((1, .026), (.94, .044), (.5, .05), (.02, .05)):
            g.append([front(s * .097 + .086 * q * m.copysign(abs(m.cos(a)) ** .55, m.cos(a)), 1.5 + .062 * q * m.copysign(abs(m.sin(a)) ** .55, m.sin(a)), o, HEAD) for a in np.linspace(0, TAU, 33)])
        M.sheet(g, 'Lens', True); M.sheet(g, 'Lens', True, flip=True); M.tube(g[0], .013, 'Ink', 7)
        M.tube([front(s * .178, 1.525, .03, HEAD), (s * .248, 1.525, .1), (s * .274, 1.515, -.01)], .014, 'Ink', 7)
    M.box((0, 1.525, front(0, 1.525, .036, HEAD)[2]), (.04, .022, .02), 'Ink', .006)
    M = new('Moustache')
    for s in (-1, 1):
        for i, (x, y, w, h) in enumerate(((.026, 1.402, .034, .023), (.06, 1.397, .032, .021), (.092, 1.385, .026, .016), (.115, 1.372, .016, .011))):
            q = front(s * x, y, .012, HEAD); M.ball(q, (w, h, .018), 'Hair', 14, 9)
    M = new('Beard')
    for y in (1.232, 1.262, 1.295, 1.33, 1.365, 1.4):
        for x in np.linspace(-.232, .232, 17):
            if y >= 1.33 and abs(x) < .062 and y < 1.39 or y > 1.38 and abs(x) > .1 and abs(x) < .15:
                continue
            w = at(HEAD, max(1.24, y))[0]
            if abs(x) < w * .995:
                c = front(x, max(1.24, y), .006 + .012 * (1 - abs(y - 1.27) / .16), HEAD); M.ball((c[0], y - .012 * (y < 1.25), c[2]), (.03, .029, .026), 'Hair', 10, 7)
    for s in (-1, 1):
        for y in np.linspace(1.36, 1.6, 9):
            locks(M, around(y, s * 60, s * 78, 3, .002), .026)
        for x in (.0, .03, .06, .085):
            M.ball(front(s * x, 1.408 - x * .16, .014, HEAD), (.03, .021, .02), 'Hair', 11, 8)
    M.tube([front(-.036 + .072 * i / 8, 1.358 + .007 * m.sin(m.pi * i / 8), .008, HEAD) for i in range(9)], .007, 'Lip', 7)
    M = new('Cigar')
    a, b = front(.05, 1.36, .0, HEAD), (.125, 1.335, .375)
    M.cyl(a, b, .017, 'Leather', .0175, 14); M.cyl((.108, 1.3405, .342), b, .0185, 'Sole', n=14); M.ball(b, .016, 'Ember', 10, 7)
    M = new('Chain')
    pts = []
    for i in range(23):
        u = -1 + i / 11
        x = .115 * m.sin(u * m.pi / 2); y = 1.205 - .13 * (1 - u * u) ** .75
        pts.append(front(x, y, .016))
    for i, q in enumerate(pts):
        M.ball(q, (.0135, .0135, .011), 'GoldTrim', 9, 6)
    M.cyl((pts[11][0], pts[11][1] - .028, pts[11][2]), (pts[11][0], pts[11][1] - .028, pts[11][2] + .012), .026, 'GoldTrim', n=18)
    M = new('Bag')
    M.tube([front(-.13 + .3 * i / 14, 1.17 - .42 * i / 14, .022) for i in range(15)], .016, 'Ink', 7); M.tube([front(-.13 + .3 * i / 14, 1.17 - .42 * i / 14, .02, back=True) for i in range(15)], .016, 'Ink', 7)
    with M.at(0, 0, 0):
        q = front(.05, .92, .03); M.ball((q[0], q[1], q[2] + .02), (.12, .075, .045), 'Ink', 20, 12); M.tube([(q[0] - .08, q[1] + .02, q[2] + .062), (q[0] + .08, q[1] + .02, q[2] + .062)], .004, 'Sole', 5)
    M = new('BagOut')
    for bk in (False, True):
        M.tube([front(-.13 + .3 * i / 14, 1.17 - .42 * i / 14, .062 if not bk else .058, back=bk) for i in range(15)], .016, 'Ink', 7)
    q = front(.05, .92, .07); M.ball((q[0], q[1], q[2] + .02), (.12, .075, .045), 'Ink', 20, 12); M.tube([(q[0] - .08, q[1] + .02, q[2] + .062), (q[0] + .08, q[1] + .02, q[2] + .062)], .004, 'Sole', 5)
    M = new('Belly')
    M.ball((0, .84, .07), (.21, .2, .165), 'Cloth', 28, 18)
    # ------------------------------------------------ busti
    waist = [(.545, .175, .145, 0), (.57, .2, .165, 0), (.63, .207, .168, 0), (.68, .206, .166, 0)]

    def belt(M, y=.665, buckle='GoldTrim'):
        M.loft([ring(*(lambda q: (q[0] + .006, q[1] + .006))(at(BODY, y + h)), y + h, .002) for h in (-.03, .024)], 'Ink', caps=False)
        q = front(0, y, .012); M.box((0, y - .003, q[2]), (.085, .06, .022), buckle, .008); M.box((0, y - .003, q[2] + .006), (.05, .03, .016), 'Ink', .004)
    M = new('Torso')
    stack(M, BODY, 'Cloth', 4, 40); stack(M, waist, 'Pants', 2, 36)
    M.loft([ring(*(lambda q: (q[0] + g, q[1] + g))(at(BODY, y)), y, .002) for y, g in ((.578, .0), (.586, .012), (.635, .012), (.643, .002))], 'Cloth')
    M.loft([ring(.122, .11, 1.205, -.006), ring(.134, .122, 1.215, -.006), ring(.128, .118, 1.25, -.006), ring(.112, .104, 1.252, -.006)], 'Cloth', caps=False)
    slim = [(y, w * (.955 if y > .69 else .985), d * (.955 if y > .69 else .985), z) for y, w, d, z in BODY]
    M = new('TorsoSlim')
    stack(M, slim, 'Cloth', 4, 40); stack(M, waist, 'Pants', 2, 36); M.loft([ring(.118, .108, 1.2, -.006), ring(.13, .118, 1.215, -.006), ring(.124, .115, 1.25, -.006), ring(.11, .102, 1.252, -.006)], 'Cloth', caps=False)
    M = new('Base')
    stack(M, slim, 'Under', 4, 40); stack(M, waist, 'Pants', 2, 36)
    stack(M, [(.6, .213, .173, 0), (.66, .216, .177, 0), (.69, .216, .177, 0)], 'Pants', 2, 40); belt(M)
    for s in (-1, 1):
        M.prism([(s * .008, 1.205), (s * .06, 1.25), (s * .105, 1.235), (s * .075, 1.165)], .085, .125, 'Under', 'z')
    M = new('BaseSkin')
    stack(M, [(y, w * .985, d * .985, z) for y, w, d, z in BODY], 'Skin', 4, 40); stack(M, waist, 'Pants', 2, 36); stack(M, [(.6, .213, .173, 0), (.66, .216, .177, 0), (.69, .216, .177, 0)], 'Pants', 2, 40)
    neck = lambda y: 0 if y < 1.075 else .115 * ((y - 1.075) / .12) ** .45
    for bk in (False, True):
        for s in (-1, 1):
            side = lambda y, s=s: s * (.2 if y < .98 else max(neck(y) + .028, .2 - .62 * max(0, y - .98)))
            panel(M, (lambda y, s=s: s * (neck(y) if not bk else neck(y) * .6)) if s > 0 else side, side if s > 0 else (lambda y, s=s: s * (neck(y) if not bk else neck(y) * .6)), .68, 1.195, .007, 'Under', n=8, k=16, back=bk)
    wrap(M, .68, .97, .0065, 'Under', 0, lip=0); belt(M)
    M.box((-.12, .665, .165), (.07, .1, .05), 'Ink', .012)
    # ------------------------------------------------ capi
    M = new('Hood')
    pts = []
    for a in np.linspace(0, TAU, 33):
        pts.append((.158 * m.sin(a), 1.215 + .03 * m.cos(a) * -1 - .015 * (m.cos(a) > .8), -.03 + .145 * m.cos(a)))
    M.tube(pts, .043, 'Cloth', 12); M.ball((0, 1.18, -.165), (.165, .11, .075), 'Cloth', 24, 14)
    for s in (-1, 1):
        q = [front(s * .045, 1.18 - i * .03, .018) for i in range(6)]; M.tube(q, .0065, 'Trim', 6); M.ball(q[-1], (.009, .014, .009), 'Trim', 8, 6)
    panel(M, lambda y: -.13 + max(0, y - .74) * .5, lambda y: .13 - max(0, y - .74) * .5, .665, .83, .018, 'Cloth', n=10, k=6)
    M = new('Suit')
    v = lambda y: max(.0, (y - .9) * .32) if y > .9 else max(0, (.78 - y) * .16)
    wrap(M, .52, 1.2, .024, 'Cloth', lambda y: v(max(.576, y)), k=18, lip=.01, rows=[(.5, .2, .165, 0)] + BODY)
    for s in (-1, 1):
        inner = lambda y, s=s: s * v(y)
        outer = lambda y, s=s: s * (v(y) + .078 * m.sin(m.pi * min(1, max(0, (y - .9) / .29)) ** .8 * .62) + .004)
        panel(M, inner if s > 0 else outer, outer if s > 0 else inner, .905, 1.19, .037, 'Lapel', n=5, k=9)
        M.box(front(s * .13, .7, .03), (.1, .018, .014), 'Lapel', .004)
        q = front(0.0, .87 - .09 * (s > 0), .034); M.cyl((.012, q[1], q[2] - .008), (.012, q[1], q[2] + .004), .012, 'Ink', n=12)
    q = front(-.13, 1.05, .034); M.prism([(q[0] - .03, 1.05), (q[0] + .03, 1.05), (q[0] + .012, 1.082), (q[0] - .012, 1.076)], q[2] - .01, q[2] + .004, 'GoldTrim', 'z')
    M = new('Tie')
    panel(M, lambda y: -(.016 + .03 * (1.17 - y) * 1.4 if y > .84 else .03 * (y - .8) / .04), lambda y: .016 + .03 * (1.17 - y) * 1.4 if y > .84 else .03 * (y - .8) / .04, .8, 1.17, .013, 'Ink', n=4, k=12)
    M.ball((0, 1.178, .128), (.026, .024, .018), 'Ink', 12, 8)
    M = new('Waistcoat')
    vest = lambda y: max(0, (y - .93) * .42)
    wrap(M, .6, 1.17, .013, 'Cloth', vest, k=16, lip=.007)
    for i in range(4):
        q = front(.0, .68 + i * .07, .02); M.cyl((0, q[1], q[2] - .004), (0, q[1], q[2] + .006), .0105, 'GoldTrim', n=12)
    for s in (-1, 1):
        M.ball((s * .036, 1.19, .135), (.036, .026, .016), 'Ink', 12, 8); M.box(front(s * .12, .82, .017), (.07, .012, .01), 'Trim', .003)
    M.ball((0, 1.19, .142), (.014, .015, .013), 'Ink', 10, 7)
    M = new('Jacket')
    open_ = lambda y: .06 + .05 * max(0, y - .9)
    wrap(M, .6, 1.2, .03, 'Cloth', open_, k=16, lip=.014)
    wrap(M, .575, .64, .036, 'Trim', .06, k=4, lip=.01)
    for i, a in enumerate(np.linspace(-150, 150, 26)):
        x, z = .165 * m.sin(m.radians(a + 180)), -.01 + .15 * m.cos(m.radians(a + 180)); M.ball((x, 1.215 + .012 * m.sin(i * 3), z), .043, 'Fur', 11, 8, .1, i)
    for s in (-1, 1):
        for i in range(6):
            M.ball(front(s * (.112 - i * .005), 1.185 - i * .034, .034), .037 - i * .002, 'Fur', 11, 8, .1, i)
        M.box(front(s * .15, .75, .036), (.02, .11, .014), 'Trim', .004)
    M = new('Puffer')
    wrap(M, .625, 1.185, .02, 'Vest', lambda y: .05 + .03 * max(0, y - 1), k=40, lip=.014, puff=lambda y: .02 * abs(m.sin((y - .625) / .56 * m.pi * 6)) ** .6)
    M = new('HiVis')
    wrap(M, .6, 1.19, .016, 'Hi', lambda y: max(.004, (y - 1.02) * .5), k=16, lip=.007)
    for y in (.7, .84):
        wrap(M, y, y + .05, .022, 'Reflex', .004, k=2, lip=0)
    for s in (-1, 1):
        for bk in (False, True):
            panel(M, s * .105 - .022, s * .105 + .022, .89, 1.16, .023, 'Reflex', n=2, k=6, back=bk)
    M = new('Tactical')
    wrap(M, .68, 1.13, .035, 'Ink', .002, k=12, lip=.012)
    for y in (.72, .84, .96):
        for x in (-.14, -.047, .047, .14):
            q = front(x, y + .045, .042); M.box(q, (.083, .1, .035), 'Vest', .014)
    for s in (-1, 1):
        for bk in (False, True):
            panel(M, s * .12 - .035, s * .12 + .035, 1.1, 1.19, .03, 'Ink', n=2, k=5, back=bk)
    M.box(front(.12, 1.085, .045), (.05, .035, .012), 'GoldTrim', .004)
    M = new('Uniform')
    belt(M, .665, 'Steel1')
    panel(M, -.013, .013, .69, 1.17, .008, 'Cloth', n=2, k=8)
    for s in (-1, 1):
        M.prism([(s * .008, 1.2), (s * .055, 1.252), (s * .115, 1.235), (s * .085, 1.155)], .09, .137, 'Cloth', 'z')
        q = front(s * .11, 1.0, .012); M.box(q, (.085, .09, .016), 'Cloth', .006); M.box((q[0], q[1] + .035, q[2] + .006), (.09, .028, .014), 'Cloth', .005)
        for a in (.15, .2):
            M.box((s * a, .66, .13 - (a - .15) * 1.6), (.06, .085, .055), 'Ink', .012)
    q = front(.11, 1.075, .014); M.box(q, (.06, .034, .012), 'GoldTrim', .005); q = front(-.11, 1.085, .012); M.cyl((q[0], q[1], q[2] - .01), (q[0], q[1], q[2] + .008), .026, 'GoldTrim', .022, 8)
    M = new('Apron')
    panel(M, lambda y: -(.185 if y < .95 else .185 - (y - .95) * .52), lambda y: .185 if y < .95 else .185 - (y - .95) * .52, .58, 1.13, .03, 'Sole', n=12, k=14)
    g = [[(x * .186, y, .206 + .05 * (.6 - y) / .26 + .008 * m.sin(x * 5 + y * 9) * (.6 - y) * 5 - .085 * abs(x) ** 3) for x in np.linspace(-1, 1, 13)] for y in np.linspace(.36, .6, 7)]
    M.sheet(g, 'Sole', True, flip=True); M.sheet([[(x, y, z - .012) for x, y, z in q] for q in g], 'Sole', True)
    for s in (-1, 1):
        M.tube([front(s * .09, 1.12, .032), front(s * .1, 1.19, .03), (s * .1, 1.235, .0), (s * .05, 1.24, -.1)], .012, 'Sole', 7)
    for x, y, w in ((.02, .8, .05), (-.05, .88, .035), (.07, .72, .03), (-.02, .69, .04)):
        g = [front(x + w * m.cos(a) * (1 + .3 * m.sin(3 * a)), y + w * 1.2 * m.sin(a), .0345) for a in np.linspace(0, TAU, 14)[:-1]]; M.add(g, [tuple(range(13)), tuple(reversed(range(13)))], 'Stain', False, orient=False)
    M = new('Skirt')
    M.loft([[(x * (1 + .045 * m.cos(i * TAU / 36 * 9)), y, z * (1 + .045 * m.cos(i * TAU / 36 * 9))) for i, (x, y, z) in enumerate(ring(w, d, y))] for w, d, y in ((.335, .33, .4), (.3, .285, .48), (.25, .22, .56), (.222, .185, .6), (.19, .155, .64))], 'Skirt')
    M = new('Shirt')
    panel(M, -.02, .02, .6, 1.19, .009, 'Cloth', n=2, k=10)
    for i in range(6):
        q = front(0, .65 + i * .09, .016); M.cyl((0, q[1], q[2] - .004), (0, q[1], q[2] + .003), .009, 'Sole', n=10)
    for s in (-1, 1):
        M.prism([(s * .008, 1.2), (s * .06, 1.255), (s * .118, 1.238), (s * .085, 1.155)], .09, .137, 'Cloth', 'z')
    M.box(front(-.11, 1.0, .01), (.085, .095, .014), 'Cloth', .006)
    M = new('OpenShirt')
    wrap(M, .56, 1.195, .022, 'Cloth', lambda y: .035 + max(0, y - .95) * .22, k=16, lip=.009, rows=[(.54, .2, .165, 0)] + BODY)
    rr = __import__('random').Random(4)
    for i in range(46):
        y, a = rr.uniform(.6, 1.12), rr.uniform(35, 325)
        w, d, z = at(BODY, y); c = lambda t: m.copysign(abs(t) ** .8, t)
        p0 = np.array((( w + .0275) * c(m.sin(m.radians(a))), y, z + (d + .0275) * c(m.cos(m.radians(a)))))
        nx = np.array((p0[0] / w, 0, p0[2] / d)); nx /= np.linalg.norm(nx); tx = np.array((nx[2], 0, -nx[0])); th = rr.uniform(0, 6); L_ = rr.uniform(.022, .04)
        for h in (0, 1.2, 2.4):
            u = tx * m.cos(th + h) + np.array((0, 1, 0)) * m.sin(th + h); v_ = np.cross(nx, u)
            f = [tuple(p0 + nx * .003), tuple(p0 + u * L_ * .6 + v_ * L_ * .3), tuple(p0 + u * L_ * 1.3), tuple(p0 + u * L_ * .6 - v_ * L_ * .3)]; M.add(f, [(0, 1, 2, 3), (3, 2, 1, 0)], 'Leaf1', False, orient=False)
    for s in (-1, 1):
        M.prism([(s * .04, 1.17), (s * .075, 1.255), (s * .14, 1.235), (s * .11, 1.13)], .1, .155, 'Cloth', 'z')
    M = new('Track')
    panel(M, -.005, .005, .6, 1.2, .009, 'Sole', n=2, k=10)
    M.loft([ring(.128, .115, 1.2, -.006), ring(.142, .13, 1.212, -.006), ring(.134, .124, 1.272, -.004), ring(.118, .11, 1.274, -.004)], 'Cloth', caps=False)
    # ------------------------------------------------ braccia: perno spalla 1.12, gomito .885

    def upper(M, mat, short=None):
        rows = [(.84, .066, .07, 0), (.87, .083, .087, 0), (.95, .09, .095, 0), (1.04, .096, .102, 0), (1.1, .09, .1, -.003), (1.15, .066, .082, -.006), (1.178, .03, .04, -.006)]
        stack(M, rows, mat, 4, 28, .92)
        if short:
            stack(M, [(.965, .098, .102, 0), (.975, .11, .115, 0), (1.045, .108, .115, 0), (1.105, .1, .11, -.003), (1.158, .075, .09, -.006), (1.188, .032, .04, -.006)], short, 4, 28, .92)
    M = new('Upper'); upper(M, 'Cloth')
    M = new('UpperWhite'); upper(M, 'Under')
    M = new('UpperShort'); upper(M, 'Skin', 'Cloth')
    M = new('UpperSkin'); upper(M, 'Skin')
    M = new('Tattoo')
    for k in range(4):
        q, a0 = [], -.7 + k * .5
        for i in range(17):
            y = .87 + i * .0135; a = a0 + .42 * m.sin(i * .75 + k * 1.7); rw = .0865 + .008 * min(1, max(0, (y - .87) / .1))
            q.append((rw * m.cos(a), y, rw * 1.05 * m.sin(a)))
        M.tube(q, .008 - .001 * (k % 2), 'Tatt', 5)
        for i in (3, 9, 14):
            M.ball(tuple(c * (1.0 if j == 1 else 1.0) for j, c in enumerate(q[i])), (.013, .018, .016), 'Tatt', 9, 6)
    M = new('Patch')
    M.cyl((.108, 1.1, .02), (.122, 1.1, .02), .03, 'Steel1', .027, 16); M.cyl((.12, 1.1, .02), (.126, 1.1, .02), .017, 'Navy', n=12)
    M = new('ArmStripe')
    for dz in (-.034, 0, .034):
        M.tube([(at([(a_, b_, c_, 0) for a_, b_, c_ in ((.84, .07, .075), (.87, .083, .087), (.95, .09, .095), (1.04, .096, .102), (1.1, .09, .1), (1.15, .066, .082), (1.178, .03, .04))], y)[0] * m.cos(dz / .1) + .001, y, .1 * m.sin(dz / .1)) for y in np.linspace(.86, 1.15, 10)], .0068, 'Stripe', 5)

    def hand(M):
        M.ball((.0, .625, .012), (.054, .066, .07), 'Skin', 20, 14)
        M.ball((.006, .575, .012), (.045, .045, .068), 'Skin', 18, 12)
        for i, z in enumerate((.062, .026, -.01, -.043)):
            L_ = (.0, .008, .004, -.008)[i]
            M.cyl((-.012, .585, z), (.0, .53 - L_, z * .96), .0245, 'Skin', .0235, 14); M.ball((.0, .53 - L_, z * .96), .0238, 'Skin', 14, 10)
            M.cyl((.0, .53 - L_, z * .96), (.036, .528 - L_, z * .94), .0228, 'Skin', .021, 14); M.ball((.036, .528 - L_, z * .94), .0212, 'Skin', 14, 10)
        M.cyl((.012, .635, .06), (.04, .585, .092), .027, 'Skin', .025, 14); M.ball((.04, .585, .092), .0255, 'Skin', 14, 10); M.cyl((.04, .585, .092), (.052, .55, .088), .0245, 'Skin', .021, 14); M.ball((.052, .55, .088), .0215, 'Skin', 14, 10)
        M.cyl((0, .62, .005), (0, .72, .0), .05, 'Skin', .058, 20)
    H = organic('Fore', hand, 1500, .0062, 3)

    def sleeve(M, mat, cuff):
        stack(M, [(.7, .062, .068, .002), (.715, .082, .088, .002), (.76, .09, .096, .002), (.83, .088, .094, 0), (.9, .084, .09, 0), (.94, .05, .055, 0)], mat, 4, 28, .92)
        M.loft([ring(.058, .064, .682, .003, 28, .92), ring(.072, .078, .684, .003, 28, .92), ring(.075, .081, .72, .003, 28, .92), ring(.066, .072, .725, .003, 28, .92)], cuff)
    copy = lambda n: (lambda q: (setattr(q, 'v', list(H.v)), setattr(q, 'f', list(H.f)), q)[-1])(Mesh(n))

    def clone(n):
        q = new(n)
        q.add(H.v, H.f, 'Skin', True, orient=False)
        return q
    M = clone('Fore'); sleeve(M, 'Cloth', 'Cloth')
    M = clone('ForeWhite'); sleeve(M, 'Under', 'Under')
    M = clone('ForeSuit'); sleeve(M, 'Cloth', 'Under')
    M = clone('ForeBare'); stack(M, [(.66, .052, .058, .003), (.7, .058, .064, .002), (.78, .075, .08, .0), (.86, .08, .085, 0), (.92, .072, .078, 0), (.94, .04, .045, 0)], 'Skin', 4, 28, .92)
    M = clone('ForeGlove'); stack(M, [(.7, .058, .064, .002), (.78, .075, .08, .0), (.86, .08, .085, 0), (.92, .072, .078, 0), (.94, .04, .045, 0)], 'Skin', 4, 28, .92)
    M.loft([ring(.07, .075, .665, .003, 28), ring(.082, .088, .67, .003, 28), ring(.09, .096, .75, .003, 28), ring(.075, .08, .755, .003, 28)], 'Leather')
    M.mat = [M.slot('Leather') if i < len(H.f) else q for i, q in enumerate(M.mat)]
    M = new('ForeStripe')
    for dz in (-.034, 0, .034):
        M.tube([(-.087, y, dz) for y in np.linspace(.73, .92, 6)], .0065, 'Stripe', 5)
    # ------------------------------------------------ gambe: perno anca .66, ginocchio .37
    M = new('Thigh')
    stack(M, [(.33, .07, .08, 0), (.36, .1, .11, 0), (.45, .112, .124, 0), (.56, .118, .136, 0), (.64, .116, .138, 0), (.7, .08, .1, 0)], 'Pants', 4, 28, .88)
    M = new('Shin')
    stack(M, [(.095, .09, .1, .0), (.115, .117, .128, .004), (.16, .118, .128, .002), (.24, .108, .118, 0), (.34, .106, .116, 0), (.4, .09, .1, 0), (.43, .04, .05, 0)], 'Pants', 4, 28, .88)
    M.tube(ring(.116, .126, .135, .004, 28, .88) + ring(.116, .126, .135, .004, 28, .88)[:1], .012, 'Pants', 7)
    # scarpa: suola spessa, puntale, lingua. Pezzo a parte, col perno alla caviglia
    M = new('Foot')
    sole = lambda k, y: [(x * k, y, z) for x, z in [(.112 * m.copysign(abs(m.cos(a)) ** .72, m.cos(a)), .062 + (.185 if m.sin(a) > 0 else .16) * m.copysign(abs(m.sin(a)) ** .8, m.sin(a))) for a in np.linspace(0, TAU, 40, endpoint=False)]]
    M.loft([sole(.94, .0), sole(1.03, .008), sole(1.035, .042), sole(1.0, .05)], 'Sole')
    body = []
    for j in range(9):
        u = j / 8
        body.append([(x * (1 - .42 * u ** 2.2), .048 + .115 * m.sin(u * m.pi / 2), -.03 + (z + .03) * (1 - (.62 if z > 0 else .25) * u ** 1.7)) for x, _, z in sole(.985, 0)])
    M.loft(body, 'Shoe')
    M.tube([(.105 * m.cos(a), .052 + .072 * m.sin(m.pi * i / 12) ** .7, .165 + .012 * m.sin(m.pi * i / 12)) for i, a in enumerate(np.linspace(m.pi, 0, 13))], .0055, 'Seam', 5)
    for i in range(3):
        M.box((0, .152 - i * .016, .1 + i * .032), (.085, .012, .018), 'Sole', .005, tilt=(-28, 0))
    M = new('ThighStripe')
    for dz in (-.036, 0, .036):
        M.tube([(.1165 + .004 * m.sin((y - .33) * 8), y, dz) for y in np.linspace(.38, .64, 7)], .0065, 'Stripe', 5)
    M = new('ShinStripe')
    for dz in (-.036, 0, .036):
        M.tube([(.1105 + .008 * max(0, (.2 - y) / .1), y, dz) for y in np.linspace(.13, .39, 7)], .0065, 'Stripe', 5)
    M = new('Cane')
    M.cyl((0, 0, 0), (0, .82, 0), .017, 'Leather', n=10); M.tube([(0, .8, 0), (0, .87, .01), (0, .9, .05), (0, .88, .1)], .02, 'Leather', 9)
    M = new('Earring')
    M.tube([(.3, 1.375 + .035 * m.cos(a), .0 + .035 * m.sin(a)) for a in np.linspace(0, TAU, 19)], .007, 'Steel1', 6)
    for q in out:
        fuse(q, 'Hair', 6400 if q.name in ('Curly', 'Afro', 'LongHair', 'Waves', 'Bob', 'Braid') else 1300 if q.name in ('Moustache', 'Beard') else 4200, .0046 if q.name in ('Curly', 'Afro') else .0052, 1 if q.name in ('Curly', 'Afro') else 2) if not q.name.startswith('Brow') else None
        fuse(q, 'Fur', 700, .009, 5)
        # volto, orecchie, naso e collo sono una pelle sola; cosi' mani e avambracci nudi
        if q.name == 'Face':
            fuse(q, 'Skin', 3000, .0085, 4)
        elif q.name in ('ForeBare', 'ForeGlove'):
            fuse(q, 'Skin', 1700, .0062, 4)
    return [q.build(mats) for q in out]


# ---------------------------------------------------------------- vestizione, gemella di Puppet.cs, per ritratti e provini
SKINS = ['F0A875', 'B9734A', 'F6BE93', 'D08A5C', 'FBCDA6', '7A4A32', 'FFD9BC', '98603F']
HAIRPART = ['Beanie', 'Cap', 'Crop', 'LongHair', 'Bun', 'Curly', 'Balding', 'Fedora', 'Mohawk', 'Ponytail', 'TopHat', 'FlatCap', 'HardHat', 'Headphones', 'Bucket', 'HoodUp', 'CookCap', 'Thinning', 'Bob', 'Waves', 'Afro', 'Braid', 'PoliceCap']
FIXED = dict(Eye='FFFFFF', Ink='1B191D', Shine='FFFFFF', Sole='EFE8DE', Leather='7A4B2C', GoldTrim='E8AE36', Ember='FF6A2A', Steel1='9AA0A8', Navy='27325C', Lens='15161C', Fur='E8D9B8', Hard='FFC21E', Hi='FF7A1C', Reflex='E8ECE4', Stain='C9775A', Tatt='6A4A40', Vest='2A292E', Leaf1='B98545', Seam='C9C0B4', Rouge='C4434A')


def parts(style, extra, hair, face, girl=False):
    """(pezzi del busto, braccio alto, avambraccio)."""
    b = {0: ['Torso', 'Hood'], 1: ['Torso'], 2: ['Base', 'Suit', 'Tie'], 3: ['Base', 'Apron'], 4: ['Torso', 'Skirt'], 5: ['Torso', 'Hood', 'Skirt'], 6: ['Torso', 'Shirt'], 7: ['Base', 'Jacket'], 8: ['Torso', 'Track'], 9: ['TorsoSlim', 'Hood', 'Puffer'], 10: ['BaseSkin'], 11: ['TorsoSlim', 'HiVis'], 12: ['Base', 'Waistcoat'], 13: ['Base', 'OpenShirt'], 14: ['Torso', 'Uniform'], 15: ['TorsoSlim', 'Uniform', 'HiVis'], 16: ['TorsoSlim', 'Uniform', 'Tactical'], 17: ['SkinTorso', 'Dress']}[style]
    up = {2: 'Upper', 3: 'UpperShort', 10: 'UpperSkin', 11: 'UpperShort', 12: 'UpperWhite', 13: 'UpperShort', 14: 'UpperShort', 15: 'UpperShort', 16: 'UpperShort', 17: 'UpperSkin'}.get(style, 'Upper')
    fo = {2: 'ForeSuit', 3: 'ForeBare', 10: 'ForeBare', 11: 'ForeGlove', 12: 'ForeWhite', 13: 'ForeBare', 14: 'ForeBare', 15: 'ForeBare', 16: 'ForeBare', 17: 'ForeBare'}.get(style, 'Fore')
    b = list(b)
    if extra == 4:
        b.append('Chain')
    if extra == 3:
        b.append('BagOut' if style in (2, 7, 9, 11, 13) else 'Bag')
    return b, up, fo
