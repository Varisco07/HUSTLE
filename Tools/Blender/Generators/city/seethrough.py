"""Cerca buchi e gradini guardando il mondo come il giocatore.

uso: seethrough.py scena.blend parte parti
Dai punti dove si cammina lancia raggi in ogni direzione: se la prima superficie colpita mostra il retro,
in Unity non viene disegnata e si vede attraverso. Poi cammina sulle strade e segnala i salti di quota.
"""
import sys, json, math as m, collections
import bpy
from mathutils import Vector
sys.path.insert(0, __file__.rsplit('/', 1)[0])
import terrain as T, surfaces
bpy.ops.wm.open_mainfile(filepath=sys.argv[1])
k, n = int(sys.argv[2]), int(sys.argv[3])
sc = bpy.context.scene
dg = bpy.context.evaluated_depsgraph_get()
d = json.loads((surfaces.OUT / 'Layout.json').read_text())
eyes = [(p['x'], T.base(p['x'], p['z']) + 1.62, p['z']) for p in d['nodes']] + [(a['x'], T.base(a['x'], a['z']) + 1.62, a['z']) for a in d['acts']]
# lungo ogni strada e su tutto il piano, ogni 7 metri dove si cammina
for i in range(-52, 327, 7):
    for j in range(-48, 103, 7):
        try:
            y = T.base(i, j)
        except Exception:
            continue
        eyes.append((i, y + 1.62, j))
cast = lambda p, q, far=60: sc.ray_cast(dg, Vector((-p[0], -p[2], p[1])), Vector((-q[0], -q[2], q[1])), distance=far)
B = lambda v: (-v[0], v[2], -v[1])
dirs = []
N = 260
for i in range(N):
    y = 1 - 2 * (i + .5) / N
    if y > .9:
        continue
    r = m.sqrt(1 - y * y)
    dirs.append((r * m.cos(i * 2.39996), y, r * m.sin(i * 2.39996)))
hits = collections.Counter()
where = {}
for e in eyes[k::n]:
    # punto dentro un muro o sotto terra: si salta
    if not cast(e, (0, -1, 0), 4)[0]:
        continue
    back = 0
    found = []
    for q in dirs:
        ok, loc, nor, ix, ob, _ = cast(e, q)
        if ok and nor.dot(Vector((-q[0], -q[2], q[1]))) > .02:
            back += 1
            p = B(loc)
            found.append((ob.name.split('.')[0], ob.data.materials[ob.data.polygons[ix].material_index].name if ob.data.materials else '', round(p[0] / 4) * 4, round(p[1] / 4) * 4, round(p[2] / 4) * 4))
    if back > len(dirs) * .45:
        continue
    for f in found:
        hits[f] += 1
        where.setdefault(f, e)
for f, c in hits.most_common(400):
    print('VISTO', c, *f, 'da', *[round(q, 1) for q in where[f]])
way = T.unary_union([T.borgo_roads, T.riva_roads]).buffer(-.5)
x0, z0, x1, z1 = way.bounds
xs = [x0 + i * .5 for i in range(int((x1 - x0) * 2))]
for x in xs[k::n]:
    last = None
    z = z0
    while z < z1:
        if way.contains(T.Point(x, z)):
            ok, loc, nor, ix, ob, _ = cast((x, T.base(x, z) + .9, z), (0, -1, 0), 3)
            y = loc[2] if ok else None
            if y is None:
                print('VUOTO', round(x, 1), round(z, 1))
            elif ob.name.split('.')[0] in ('Ground', 'Bridge', 'Tunnel', 'Country') and last is not None and abs(y - last) > .055:
                print('GRADINO', round(x, 1), round(z, 1), round(y - last, 2), ob.name)
            last = y
        else:
            last = None
        z += .25
for z in [z0 + i * .5 for i in range(int((z1 - z0) * 2))][k::n]:
    last = None
    x = x0
    while x < x1:
        if way.contains(T.Point(x, z)) or 66 < x < 144 and abs(z - 22) < 5 or 70 < x < 131 and abs(z - 66) < 4.3:
            ok, loc, nor, ix, ob, _ = cast((x, T.base(x, z) + .9, z), (0, -1, 0), 3)
            y = loc[2] if ok else None
            if y is not None and ob.name.split('.')[0] in ('Ground', 'Bridge', 'Tunnel', 'Country') and last is not None and abs(y - last) > .055:
                print('GRADINO', round(x, 1), round(z, 1), round(y - last, 2), ob.name)
            last = y
        else:
            last = None
        x += .25
print('FATTO', len(eyes[k::n]))
