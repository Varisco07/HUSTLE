"""Buchi visibili: da una zona guarda in ogni direzione e segnala dove si vede il vuoto sotto l'orizzonte o il retro di una faccia.
python holes.py scena.blend x0 x1 z0 z1 [passo]"""
import math as m, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import bpy
from mathutils import Vector
import terrain
from kit import to_blender
a = sys.argv[1:]; sys.argv = sys.argv[:1]
bpy.ops.wm.open_mainfile(filepath=a[0])
x0, x1, z0, z1 = map(float, a[1:5]); st = float(a[5]) if len(a) > 5 else 3
sc = bpy.context.scene; dg = bpy.context.evaluated_depsgraph_get()
SOFT = ('CarGlass', 'Pane', 'Piscina', 'AcquaVasca', 'Beam', 'Glass', 'Window', 'Water', 'Lake', 'Fall', 'Vine', 'VineDark', 'Leaf1', 'White', 'Yellow', 'Red', 'Purple', 'Pink', 'Blue')
out = {}
x = x0
while x <= x1:
    z = z0
    while z <= z1:
        y = terrain.base(x, z) + 1.75
        o = Vector(to_blender((x, y, z)))
        if not sc.ray_cast(dg, o, Vector((0, 0, -1)), distance=3)[0]:
            out.setdefault(('SENZA SUOLO', '', round(x), round(z)), 0)
        for i in range(48):
            for e in (-38, -24, -14, -7, -3, 1, 6, 14, 26, 42):
                q, t = m.radians(i * 7.5 + 1.3), m.radians(e)
                d = Vector(to_blender((m.sin(q) * m.cos(t), m.sin(t), m.cos(q) * m.cos(t))))
                h = sc.ray_cast(dg, o, d, distance=900)
                if not h[0]:
                    if e < 2:
                        k = ('VUOTO', '', round(x), round(z), i * 7.5, e); out[k] = out.get(k, 0) + 1
                    continue
                me = h[4].data; mt = me.materials[me.polygons[h[3]].material_index].name.split('.')[0] if me.materials and h[3] < len(me.polygons) else ''
                if h[2].dot(d) > .05 and mt not in SOFT:
                    p = h[1]; k = ('RETRO', me.name.split('.')[0] + '/' + mt, round(-p.x / 2) * 2, round(p.z), round(-p.y / 2) * 2); out[k] = out.get(k, 0) + 1
        z += st
    x += st
for k, n in sorted(out.items(), key=lambda q: -q[1])[:40]:
    print(*k, 'x', n)
print('FATTO', len(out))
