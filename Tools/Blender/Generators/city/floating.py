"""Oggetti sospesi o affondati: misura ogni arredo rispetto a cio' che ha sotto o accanto. python floating.py scena.blend [parte parti]"""
import json, math as m, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from kit import to_blender
import terrain
a = sys.argv[1:]; sys.argv = sys.argv[:1]
bpy.ops.wm.open_mainfile(filepath=a[0])
part, parts = (int(a[1]), int(a[2])) if len(a) > 2 else (0, 1)
d = json.loads((pathlib.Path(__file__).resolve().parents[4] / 'Assets/Resources/City/Layout.json').read_text())
SKIP = ('Meadow', 'StringLights', 'Ground', 'Country', 'Mountains', 'Forest', 'Tunnel', 'Bridge', 'Raccordi', 'Waterfall', 'Cave')
mesh, tree = {}, {}


def data(n):
    if n not in mesh:
        V, F = [], []
        for o in bpy.data.collections[n].objects:
            if o.type == 'MESH':
                k = len(V); V += [tuple(o.matrix_world @ v.co) for v in o.data.vertices]; F += [tuple(k + i for i in p.vertices) for p in o.data.polygons]
        mesh[n] = np.array(V); tree[n] = BVHTree.FromPolygons(V, F)
    return mesh[n]


items = [i for i in d['items'] if i['m'] in bpy.data.collections]
from mathutils import Matrix
pose = [Matrix.Translation(to_blender((i['x'], i['y'], i['z']))) @ Matrix.Rotation(m.radians(-i['r']), 4, 'Z') @ Matrix.Scale(i['s'], 4) for i in items]
inv = [p.inverted() for p in pose]
size = [float(np.abs(data(i['m'])).max()) * i['s'] * 1.5 for i in items]
bad = 0
for k, i in enumerate(items):
    if i['m'].startswith(SKIP) or k % parts != part:
        continue
    V = data(i['m'])
    low = V[V[:, 2] < V[:, 2].min() + .06]
    pick = np.vstack([low[:: max(1, len(low) // 14)], V[:: max(1, len(V) // 50)]])
    near = [q for q in range(len(items)) if q != k and not items[q]['m'].startswith(('Meadow', 'StringLights')) and (size[q] > 40 or m.dist((i['x'], i['z']), (items[q]['x'], items[q]['z'])) < size[q] + size[k] + .3)]
    # chi tocca o affonda nel terreno e' a posto
    q0 = [pose[k] @ Vector(p) for p in low[:: max(1, len(low) // 14)]]
    if any(q.z <= terrain.base(-q.x, -q.y) + .16 or -5.3 < -q.x < 5.3 and q.z < .2 or q.z < -1.4 for q in q0):
        continue
    best = 9.
    for p in pick:
        w = pose[k] @ Vector(p)
        for q in near:
            r = tree[items[q]['m']].find_nearest(inv[q] @ w, (best + .02) / items[q]['s'])
            if r[3] is not None:
                best = min(best, r[3] * items[q]['s'])
        if best < .03:
            break
    if best > .06:
        bad += 1; print('SOSPESO', i['m'], round(i['x'], 1), round(i['y'], 2), round(i['z'], 1), 'distacco', round(best, 2), flush=True)
print('FATTO', bad)
