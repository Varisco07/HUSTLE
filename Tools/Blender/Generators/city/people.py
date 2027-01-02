"""Mani articolate viste in prima persona e scultura a voxel usata anche da folk.py."""
import math as m
import random
import bpy
import numpy as np
from mathutils import Vector
from kit import Mesh, to_blender, rounded, TAU

# dito: base, direzione (gradi dal +z verso +x), falangi, raggi
FINGERS = {
    # manone alla Tutto Cappotto: quattro dita tonde e il pollice
    'index': ((-.0372, .001, .084), -6, (.038, .024, .0205), (.0127, .0119, .0109)),
    'middle': ((-.0122, .003, .090), -1.5, (.042, .0265, .0215), (.0131, .0123, .0112)),
    'ring': ((.0128, .002, .087), 3, (.039, .025, .0205), (.0127, .0119, .0108)),
    'little': ((.0368, -.001, .078), 7, (.031, .0195, .0175), (.0114, .0106, .0097)),
    'thumb': ((-.029, -.006, .020), -48, (.040, .031, .024), (.0168, .0152, .0136)),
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
    M.ball((0, 0, .05), (.053, .024, .054), 'Skin', 20, 12)
    M.ball((0, .001, .012), (.037, .025, .038), 'Skin', 18, 10)
    M.ball((-.022, -.008, .035), (.021, .0165, .034), 'Skin', 16, 10)
    M.ball((.025, -.007, .035), (.016, .0145, .036), 'Skin', 16, 10)
    M.ball((0, -.002, .078), (.054, .0205, .026), 'Skin', 18, 10)
    M.loft([[(.03 * a * m.cos(i * TAU / 18), .0225 * a * m.sin(i * TAU / 18), z) for i in range(18)] for a, z in ((.7, -.034), (1.05, -.022), (1.15, .015))], 'Skin')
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
            M.cyl(p[0] + [0, .006, 0], (p[0][0] * .45, .015, .03), .006, 'Skin', .004, 8)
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
    'Rest': dict(index=(16, 20, 12, 0), middle=(20, 24, 14, 0), ring=(25, 27, 16, 0), little=(27, 28, 17, -2), thumb=(8, 10, 10, 10)),
    'Grip': dict(index=(38, 34, 20, -13), middle=(44, 36, 20, -3), ring=(43, 36, 22, 2), little=(41, 36, 22, 4), thumb=(34, 20, 16, 6)),
    # impugnatura vera attorno a una lattina: dita avvolte, pollice opposto
    'Hold': dict(index=(44, 56, 34, -5), middle=(48, 58, 36, -1), ring=(50, 58, 36, 3), little=(50, 56, 36, 8), thumb=(52, 26, 24, -4)),
    # pugno chiuso attorno a un manico sottile
    'Fist': dict(index=(66, 88, 52, -3), middle=(68, 90, 54, 0), ring=(70, 90, 54, 2), little=(70, 88, 54, 6), thumb=(60, 38, 40, -6)),
    # chiave fra pollice e fianco dell'indice; panino: dita larghe da un lato, pollice dall'altro
    'Lateral': dict(index=(46, 70, 40, 0), middle=(62, 80, 46, 0), ring=(66, 82, 48, 1), little=(68, 82, 48, 3), thumb=(20, 22, 26, 12)),
    'Wide': dict(index=(26, 36, 24, -7), middle=(30, 38, 26, -2), ring=(32, 38, 26, 4), little=(32, 36, 26, 11), thumb=(34, 16, 12, 2)),
    'Point': dict(index=(6, 6, 4, 0), middle=(66, 82, 44, 0), ring=(70, 84, 46, 0), little=(70, 82, 46, 0), thumb=(38, 30, 26, 12)),
    'Open': dict(index=(3, 4, 2, -7), middle=(2, 3, 2, -2), ring=(3, 4, 2, 4), little=(5, 5, 3, 11), thumb=(-4, 4, 2, 2)),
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


def folk_hand(path):
    """La stessa mano per tutta la gente, leggera e piu' tozza, gia' nelle misure del braccio steso: polso a .665, pollice avanti (+z), palmo verso il corpo (-x)."""
    import struct
    M, owner = hand_mesh('Hand', 1600, fat=1.16); keep = M.slots.index('Skin'); tri = [t for f, k in zip(M.f, M.mat) if k == keep for t in [(f[0], f[i], f[i + 1]) for i in range(1, len(f) - 1)]]; used = sorted({i for t in tri for i in t}); ix = {v: k for k, v in enumerate(used)}
    keys = ['Rest', 'Grip', 'Point', 'Pinch', 'Hold', 'Fist', 'Lateral', 'Wide', 'Open']; S = 1.46; V = [np.array(pose(M.v, owner, POSES[k]), float)[used] for k in keys]; V = [np.stack([v[:, 1] * S * .96, .665 - v[:, 2] * S, -v[:, 0] * S], 1) for v in V]; tri = [tuple(ix[i] for i in t) for t in tri]
    a, b, c = (V[0][[t[i] for t in tri]] - V[0].mean(0) for i in range(3))
    if np.sum(a * np.cross(b, c)) < 0:
        tri = [t[::-1] for t in tri]
    with open(path, 'wb') as f:
        f.write(struct.pack('<iiii', len(used), len(keys), len(tri) * 3, 0))
        for v in V:
            f.write(v.astype('<f4').tobytes())
        f.write(np.array(tri, '<i4').tobytes())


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


def forearm_bare(mats):
    """Braccio nudo per chi porta le maniche corte."""
    M = Mesh('ForearmBare')
    M.loft([[(r * 1.04 * m.cos(i * TAU / 26), r * .94 * m.sin(i * TAU / 26), z) for i in range(26)] for r, z in ((.03, .004), (.0385, -.004), (.0405, -.03), (.0415, -.09), (.047, -.18), (.0525, -.29), (.055, -.42), (.053, -.55), (.02, -.565))], 'Skin')
    return M.build(mats)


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
