"""Terreno: confronta cio' che si vede con cio' che si calpesta. Trova buchi, gradini, superfici doppie, erba fuori dal prato.
python surface.py scena.blend x0 x1 [z0 z1]"""
import math as m, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
import terrain
from shapely.geometry import Point
a = sys.argv[1:]; sys.argv = sys.argv[:1]
bpy.ops.wm.open_mainfile(filepath=a[0])
x0, x1, z0, z1 = [float(q) for q in a[1:]] if len(a) > 4 else (*map(float, a[1:3]), -55, 100)
V, F, mat, own = [], [], [], []
for n in ('Ground', 'Country', 'Tunnel', 'Bridge', 'Cave'):
    for o in bpy.data.collections[n].objects:
        if o.type != 'MESH':
            continue
        off = Vector((0, 0, 0))
        k = len(V); V += [o.matrix_world @ v.co for v in o.data.vertices]
        names = [s.name.split('.')[0] for s in o.material_slots]
        for p in o.data.polygons:
            c = o.matrix_world @ p.center
            if x0 - 3 < -c.x < x1 + 3 and z0 - 3 < -c.y < z1 + 3 or p.area > 9:
                F.append(tuple(k + i for i in p.vertices)); mat.append(names[p.material_index]); own.append(n)
T = BVHTree.FromPolygons(V, F)
step = .5
out = {}
x = x0
while x < x1:
    z = z0
    while z < z1:
        P = Point(x + .013, z + .017)
        if not terrain.WATER.contains(P) and not (abs(x) < 5.3 and -26 < z < 18) and not (abs(x) < 7 and z < -38):
            want = terrain.base(P.x, P.y) + (terrain.WALK if terrain.padded(P.x, P.y) and P.x < terrain.EAST else terrain.WALK if P.x > terrain.EAST else 0)
            hit, y = [], want + 1.1
            for _ in range(6):
                r = T.ray_cast(Vector((-P.x, -P.y, y)), Vector((0, 0, -1)), 3)
                if r[0] is None:
                    break
                hit.append((r[0].z, mat[r[2]], r[1].z)); y = r[0].z - .0004
            up = [h for h in hit if h[2] > .2]
            if not up:
                out.setdefault('BUCO', []).append((x, z, 0))
            else:
                e = up[0][0] - want
                if abs(e) > .07 and up[0][1] not in ('Stone', 'StoneDark', 'Curb'):
                    out.setdefault('SCARTO ' + up[0][1], []).append((x, z, round(e, 2)))
                if len(up) > 1 and up[0][1] != up[1][1] and up[0][0] - up[1][0] < .0035:
                    out.setdefault('DOPPIO ' + up[0][1] + '/' + up[1][1], []).append((x, z, round(up[0][0] - up[1][0], 4)))
        z += step
    x += step
for k, L in out.items():
    group = []
    for o in L:
        g = next((g for g in group if any(m.dist(o[:2], q[:2]) < 1.3 for q in g[-40:])), None)
        g.append(o) if g else group.append([o])
    for g in sorted(group, key=len, reverse=True)[:12]:
        if len(g) > 1:
            print(k, len(g), 'x', min(q[0] for q in g), max(q[0] for q in g), 'z', min(q[1] for q in g), max(q[1] for q in g), 'quota', min(q[2] for q in g), max(q[2] for q in g), flush=True)
print('FATTO')
