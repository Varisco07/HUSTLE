"""Ingombro, triangoli e materiali di uno o piu' FBX, in coordinate Unity. blender --background --factory-startup --python ispeziona_fbx.py -- a.fbx b.fbx"""
import bpy, sys, os
from mathutils import Vector
for path in sys.argv[sys.argv.index('--') + 1:]:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.fbx(filepath=os.path.abspath(path))
    low, high, tris, mats = [1e9] * 3, [-1e9] * 3, 0, set()
    for o in bpy.context.scene.objects:
        if o.type != 'MESH':
            continue
        for v in o.data.vertices:
            w = o.matrix_world @ Vector(v.co)
            for i, c in enumerate((-w.x, w.z, -w.y)):
                low[i] = min(low[i], c)
                high[i] = max(high[i], c)
        tris += sum(len(p.vertices) - 2 for p in o.data.polygons)
        mats |= {m.name for m in o.data.materials if m}
    if not tris:
        raise SystemExit(path + ': nessuna mesh')
    print(os.path.basename(path), '| x %.2f..%.2f  y %.2f..%.2f  z %.2f..%.2f' % (low[0], high[0], low[1], high[1], low[2], high[2]), '| triangoli', tris, '| materiali', ', '.join(sorted(mats)))
