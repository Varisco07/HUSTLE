"""Oggetti compenetrati: quanto un arredo entra dentro un altro. python overlap.py scena.blend [parte parti]"""
import json, math as m, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import bpy
import numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree
from kit import to_blender
a = sys.argv[1:]; sys.argv = sys.argv[:1]
bpy.ops.wm.open_mainfile(filepath=a[0])
part, parts = (int(a[1]), int(a[2])) if len(a) > 2 else (0, 1)
d = json.loads((pathlib.Path(__file__).resolve().parents[4] / 'Assets/Resources/City/Layout.json').read_text())
FLAT = ('Meadow', 'Ground', 'Country', 'Mountains', 'Forest', 'Tunnel', 'Bridge', 'Raccordi', 'Waterfall', 'Cave', 'Rug', 'Splash', 'StringLights', 'Clothesline', 'Ivy', 'Bougain')
mesh, tree, sm = {}, {}, {}


def data(n):
    if n not in mesh:
        V, F = [], []
        for o in bpy.data.collections[n].objects:
            if o.type == 'MESH':
                k = len(V); V += [o.matrix_world @ v.co for v in o.data.vertices]; F += [tuple(k + i for i in p.vertices) for p in o.data.polygons]
        mesh[n] = np.array([tuple(v) for v in V]); tree[n] = BVHTree.FromPolygons(V, F)
        sm[n] = mesh[n][np.random.default_rng(1).permutation(len(V))[:260]]
    return mesh[n]


items = [dict(i, k='item') for i in d['items'] + d['parked'] if i['m'] in bpy.data.collections]
items += [dict(m=k['model'], x=k['x'], y=k['y'], z=k['z'], r=k['r'], s=1, k=k['place'] + '.' + k['kind']) for k in d['mounts'] if k['model'] in bpy.data.collections]
pose = [Matrix.Translation(to_blender((i['x'], i['y'], i['z']))) @ Matrix.Rotation(m.radians(-i['r']), 4, 'Z') @ Matrix.Scale(i.get('s', 1), 4) for i in items]
box = []
for i, p in zip(items, pose):
    v = data(i['m']); c = np.array([p @ Vector((x, y, z)) for x in (v[:, 0].min(), v[:, 0].max()) for y in (v[:, 1].min(), v[:, 1].max()) for z in (v[:, 2].min(), v[:, 2].max())])
    box.append((c.min(0), c.max(0)))
lo, hi = np.array([b[0] for b in box]), np.array([b[1] for b in box])
inv = [p.inverted() for p in pose]
out = []
for k, i in enumerate(items):
    if k % parts != part or i['m'].startswith(FLAT):
        continue
    for q in np.where(((lo < hi[k] - .03) & (hi > lo[k] + .03)).all(1))[0]:
        j = items[q]
        if q == k or j['m'].startswith(FLAT):
            continue
        # mobili alternativi dello stesso locale non sono mai insieme
        if i['k'] != 'item' and j['k'] != 'item' and i['k'].split('.')[0] == j['k'].split('.')[0] and ('backdoor' in i['k'] + j['k'] or 'bed' in i['k'] and 'bed' in j['k']):
            continue
        X = inv[q] @ pose[k]; s = j.get('s', 1); depth = n = 0
        for p in sm[i['m']]:
            w = X @ Vector(p); r = tree[j['m']].find_nearest(w)
            if r[0] is not None and (w - r[0]).dot(r[1]) < 0 and r[3] * s > .03:
                # dentro davvero: uscendo in tre direzioni si incontra sempre una faccia vista da dietro
                if all((lambda h: h[0] is not None and h[1].dot(Vector(u)) > 0)(tree[j['m']].ray_cast(w, Vector(u))) for u in ((.3, .1, .95), (.9, .3, .2), (-.7, .6, .1))):
                    n += 1; depth = max(depth, r[3] * s)
        if n >= 3 and depth > .05:
            out.append((round(depth, 2), i['m'], j['m'], round(i['x'], 1), round(i['y'], 1), round(i['z'], 1), n, i['k']))
for o in sorted(out, reverse=True):
    print('DENTRO', *o, flush=True)
print('FATTO', len(out))
