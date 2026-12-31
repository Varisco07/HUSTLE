"""Erba fuori posto: per ogni filo cerca il terreno sotto la base. Uso: python weeds.py [da a]. Serve una scena montata da shots.py assemble? No: legge gli FBX."""
import bpy, json, sys, collections
import numpy as np
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
P = Path(__file__).resolve().parents[4]
M = P / 'Assets/Resources/City/Models'
a, b = (int(q) for q in sys.argv[1:3]) if len(sys.argv) > 2 else (0, 99)
L = json.loads((P / 'Assets/Resources/City/Layout.json').read_text())


def read(name):
    old = set(bpy.data.objects); bpy.ops.import_scene.fbx(filepath=str(M / f'{name}.fbx'))
    V, F, T, base = [], [], [], 0
    for o in set(bpy.data.objects) - old:
        if o.type == 'MESH':
            n = len(o.data.vertices); v = np.empty(n * 3); o.data.vertices.foreach_get('co', v)
            R = np.array(o.matrix_world); V.append(v.reshape(-1, 3) @ R[:3, :3].T + R[:3, 3])
            for p in o.data.polygons:
                F.append([base + i for i in p.vertices]); T.append(o.material_slots[p.material_index].material.name.split('.')[0])
            base += n
        bpy.data.objects.remove(o)
    return np.concatenate(V), F, T


bpy.ops.wm.read_factory_settings(use_empty=True)
# tutto cio' che fa da suolo, nella posizione vera
V, F, T, base = [], [], [], 0
for i in L['items']:
    if i['m'] in ('Ground', 'Country', 'Bridge', 'Tunnel', 'Mountains') or i['m'].startswith(('Quay', 'Pier')):
        v, f, t = read(i['m'])
        assert i['r'] == 0 and i['s'] == 1 or i['m'].startswith(('Quay', 'Pier')), i
        if i['r'] == 0 and i['s'] == 1:
            v = v + np.array((-i['x'], -i['z'], i['y'])) ; V.append(v); F += [[base + q for q in p] for p in f]; T += [(i['m'], q) for q in t]; base += len(v)
tree = BVHTree.FromPolygons([Vector(q) for q in np.concatenate(V)], F)
seen = collections.Counter(); spots = {}
for k in range(a, b):
    if not (M / f'Meadow{k}.fbx').exists():
        continue
    v, f, t = read(f'Meadow{k}')
    root = np.arange(len(v))
    def find(q):
        while root[q] != q:
            root[q] = root[root[q]]; q = root[q]
        return q
    for p in f:
        for q in p[1:]:
            root[find(p[0])] = find(q)
    g = np.array([find(q) for q in range(len(v))]); order = np.lexsort((v[:, 2], g)); first = order[np.r_[True, g[order][1:] != g[order][:-1]]]
    for q in v[first]:
        hit, n, j, d = tree.ray_cast(Vector((q[0], q[1], q[2] + .25)), Vector((0, 0, -1)), 60)
        if hit is None:
            why = 'niente sotto'
        else:
            gap = q[2] - hit.z; mat = T[j][1]
            why = f'sospesa su {mat}' if gap > .12 else f'su {mat}' if mat not in ('Grass', 'Meadow', 'Lawn', 'Hill', 'Country', 'Prato', 'Soil', 'GrassDark') else 'bene'
        seen[why] += 1
        if why != 'bene':
            spots.setdefault((why, k), []).append((round(-q[0]), round(-q[1]), round(q[2], 1)))
print('ERBA', dict(seen))
for (why, k), l in sorted(spots.items(), key=lambda q: -len(q[1]))[:14]:
    print('  ', why, 'Meadow%d' % k, len(l), l[:3])
