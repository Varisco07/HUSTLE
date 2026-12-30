"""Pezzi staccati dentro un modello: ogni isola deve toccare un'altra isola o il suolo. python loose.py scena.blend [parte parti]"""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import bpy
import numpy as np
from mathutils.bvhtree import BVHTree
a = sys.argv[1:]; sys.argv = sys.argv[:1]
bpy.ops.wm.open_mainfile(filepath=a[0])
part, parts = (int(a[1]), int(a[2])) if len(a) > 2 else (0, 1)
SKIP = ('Meadow', 'Mountains', 'Forest', 'StringLights')
names = sorted(c.name for c in bpy.data.collections if not c.name.startswith(SKIP))
for n in names[part::parts]:
    V, F = {}, []
    for o in bpy.data.collections[n].objects:
        if o.type == 'MESH':
            k = [V.setdefault(tuple(round(c, 4) for c in o.matrix_world @ v.co), len(V)) for v in o.data.vertices]
            F += [[k[i] for i in p.vertices] for p in o.data.polygons]
    P = list(range(len(V)))

    def root(i):
        while P[i] != i:
            P[i] = P[P[i]]; i = P[i]
        return i
    for f in F:
        for i in f[1:]:
            P[root(i)] = root(f[0])
    pts = np.array(list(V)); isle = {}
    for f in F:
        isle.setdefault(root(f[0]), []).append(f)
    if len(isle) < 2:
        continue
    keys = list(isle); idx = [np.unique(np.concatenate(isle[k])) for k in keys]
    lo = np.array([pts[i].min(0) for i in idx]); hi = np.array([pts[i].max(0) for i in idx])
    floor = pts[:, 2].min(); T = {}

    def tree(k):
        if k not in T:
            m = {int(v): j for j, v in enumerate(idx[k])}
            T[k] = BVHTree.FromPolygons([tuple(p) for p in pts[idx[k]]], [[m[i] for i in f] for f in isle[keys[k]]])
        return T[k]
    out = []
    for k in range(len(keys)):
        if lo[k][2] < floor + .04:
            continue
        near = np.where(((lo < hi[k] + .05) & (hi > lo[k] - .05)).all(1))[0]
        ok = False
        for q in near:
            if q == k:
                continue
            # dentro il volume dell'altro, incrociato con lui, o a meno di tre centimetri
            if tree(k).overlap(tree(q)):
                ok = True; break
            s = pts[idx[k]][:: max(1, len(idx[k]) // 12)]; t = pts[idx[q]][:: max(1, len(idx[q]) // 12)]
            if any(tree(q).find_nearest(tuple(p), .035)[0] is not None for p in s) or any(tree(k).find_nearest(tuple(p), .035)[0] is not None for p in t):
                ok = True; break
            if (lo[q] < lo[k] + .001).all() and (hi[q] > hi[k] - .001).all():
                ok = True; break
        if not ok and (hi[k] - lo[k]).max() > .05:
            c = (lo[k] + hi[k]) / 2; out.append((round(-float(c[0]), 2), round(float(c[2]), 2), round(-float(c[1]), 2), round(float((hi[k] - lo[k]).max()), 2)))
    if out:
        print('STACCATI', n, len(out), out[:4], flush=True)
print('FATTO')
