"""Compone la citta' dal Layout.json e dagli FBX esportati, poi scatta i provini.

python shots.py assemble /percorso/citta.blend
python shots.py /percorso/citta.blend nome [nome...]
"""
import json, math as m, os, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import bpy
from mathutils import Vector
import preview, surfaces, terrain
from kit import to_blender

P = surfaces.P
OUT = P / 'Tools/Blender/Previews/City'
VIEWS = {'u_rot': ((217.8, 3.4, -5), (211.2, .2, -12), 70, 0), 'u_porta': ((134.5, 1.8, 8.5), (140, 1.6, 7), 66, 0), 'u_prato': ((280, 3, -24), (288, .6, -14), 78, 0), 'u_magaz': ((131, 1.9, -14), (118.2, 3.4, -24.6), 66, 0), 'u_appr': ((101, 2.4, 29), (101, 4.6, 38), 60, 0), 'u_skate': ((270, 4.5, -57), (273, .6, -46), 80, 0), 'u_panca': ((-20, 2, 51), (-24, .6, 56), 66, 0),
         'w_cort1': ((-22, 4.5, -12), (-22, 1, 4), 78, 0), 'w_cort2': ((20, 4.6, -9), (20, .5, 6), 78, 0), 'w_retro': ((-60, 3.4, 20), (-66, 1.5, 36), 78, 0), 'w_porto': ((200, 4, -10), (228, 1, -22), 78, 0), 'w_uscita': ((112, 7, 64.4), (134, 5.6, 65), 74, 0),
         'y_borgo': ((-1, 118, 18), (0, 0, 20), 62, 0), 'y_riva': ((214, 118, 18), (214, 0, 20), 62, 0), 'y_gall1': ((62, 6.2, 72), (76, 7.5, 70), 74, 0), 'y_gall2': ((139, 7, 60), (126, 7.5, 63), 78, 0), 'y_gall3': ((139, 7, 73), (126, 7.5, 70), 78, 0), 'y_start': ((0, 1.7, -39), (0, 1.8, -28), 80, 0), 'y_retro1': ((-20, 3, 7), (-34, 3, 0), 78, 0), 'y_retro2': ((22, 3, 6), (36, 3, 2), 78, 0),
         'i_lotto': ((0.6, 1.7, -7.4), (-5.5, 2.9, -8), 70, 0), 'i_ost': ((0.6, 1.7, 2.6), (-5.5, 2.9, 2), 70, 0), 'i_farm': ((-.6, 1.7, -9.6), (5.5, 2.9, -10), 70, 0), 'i_robi': ((-.6, 1.7, .4), (5.5, 2.9, 0), 70, 0), 'i_cafe': ((-12, 1.8, 22.5), (-12, 3, 13.6), 74, 0), 'i_pegni': ((10, 1.8, 22.5), (10, 3, 13.6), 74, 0),
         'z_vic1': ((0, 1.65, -17), (-2, 2.2, 0), 74, 0), 'z_vic2': ((0, 1.65, 13), (2, 2.2, -4), 74, 0), 'z_vic3': ((0, 1.7, 26), (-10, 2.6, 13), 74, 0), 'z_vic4': ((0, 1.7, 27), (12, 2.6, 13), 74, 0), 'z_vic5': ((-1, 1.65, -3), (6, 3, 0.5), 74, 0), 'z_grotta': ((0, 1.65, -36), (0, 2.4, -20), 74, 0),
         'n_prato': ((-18, 5.9, 49.5), (-30, 4.6, 58), 74, 0), 'n_appr': ((101, 6.6, 27), (101, 5, 40), 60, 0), 'n_belv': ((180, 6.8, 6), (188, 5.6, -6), 74, 0), 'k_ruota': ((198.4, 6.8, 41.5), (203.4, 5.6, 45), 74, 0), 'n_tunnel': ((84, 5.9, 63.5), (112, 6.4, 67), 70, 1),
         'm_parco': ((-7, 1.8, 37), (-12, 2.6, 47), 74, 0), 'm_parco2': ((-6, 5.8, 50), (-11, 3, 42), 74, 0), 'm_belv': ((184.5, 1.8, -17), (191, 2.6, -6), 74, 0), 'm_belv2': ((185, 6.8, -2), (190.5, 3.4, -9), 74, 0),
         'm_canale': ((133.6, 1.8, 41), (139.6, 2.4, 32), 74, 0), 'm_canale2': ((143, 6.8, 33), (138, 3.4, 30), 74, 0), 'm_quay': ((137.4, 1.8, -20), (140.4, 1.2, -9), 74, 0), 'm_quay2': ((137, 1.8, 44), (139, 3, 52), 74, 0), 't_ovest': ((66, 6, 65), (80, 7.4, 66), 66, 0),
         'c_piazza': ((193.6, 6.9, 33), (193.6, 7.4, 50), 80, 0), 'c_alto': ((176, 26, 28), (196, 6, 47), 66, 0), 'c_merc': ((194.5, 6.85, 50.5), (190.5, 6.3, 57), 74, 0), 'c_royal': ((200.5, 6.9, 63), (190, 7, 42), 80, 0),
         'z0': ((-45.242, 1.7600000000000002, -10.489), (-45.952000000000005, 1.8399999999999999, -8.652000000000001), 74, 0), 'z1': ((-31.6, 1.7600000000000002, 37.62), (-31.59, 1.8399999999999999, 37.629999999999995), 74, 0), 'z2': ((37.1, 1.7600000000000002, -8.0), (37.91, 1.8399999999999999, -7.99), 74, 0), 'z3': ((50.099, 5.747, 59.901), (50.108999999999995, 5.756, 58.223), 74, 0), 'z4': ((154.1, 4.666, -0.274), (154.10999999999999, 3.8529999999999998, -6.264), 74, 0), 'z5': ((228.27, 2.9400000000000004, -11.868), (226.00799999999998, 2.05, -19.121), 74, 0), 'z6': ((241.863, 6.76, 41.806), (240.553, 6.84, 44.562999999999995), 74, 0), 'z7': ((161.5, 6.76, 72.1), (187.41, 6.84, 72.10900000000001), 74, 0),
         'r_grotta': ((104, 5.2, 25.5), (101, 1.2, 40), 62, 0), 'r_archi': ((133.4, 1.75, 5), (140, 1.6, 8.5), 70, 0), 'r_giostra': ((190.2, 6.8, -4), (192.6, 6.7, 8), 74, 0),
         'r_scala': ((-10.6, 2.6, 39.4), (-6.5, 3.6, 46), 70, 0), 'r_cascata': ((86, 3.2, -30), (87, 5, -62), 62, 0), 'r_cascata2': ((100, 1.7, -40), (88, 4, -60), 66, 0), 'r_baia': ((118, 6.6, 20), (92, 6, 47), 74, 0), 'r_terrazza': ((190, 6.8, -3), (190, 7.4, 14), 78, 0), 'r_terrazza2': ((190, 6.8, 20), (190, 7, 4), 78, 0), 'r_molo': ((133, 1.7, -14), (138, 1.2, 0), 74, 0), 'r_cielo': ((30, 2, 22), (60, 14, 30), 80, 0),
         'q_club': ((179, 6.6, 36), (180, 8, 34), 80, 0), 'q_rupe': ((72.4, 3.9, 44), (84, 3.4, 47), 78, 0), 'q_rupe2': ((66, 6, 58), (76, 8, 56), 82, 0), 'q_auto': ((-15.5, 1.7, 21.5), (-12, 1, 24), 50, 0), 'q_lotto': ((-9.6, 1.75, -7.4), (-11.4, 1.1, -5.6), 62, 0), 'q_est': ((141, 6.6, 58), (127, 8, 72), 78, 0), 'q_ponteR': ((146, 6.5, 24), (120, 4.4, 21), 60, 0), 'q_edicola': ((132.6, 1.7, 42), (136, 1.4, 42), 62, 0), 'q_vicolo': ((0, 1.7, -7), (0, 1.5, 3), 62, 0), 'q_royal': ((188.6, 6.9, 84.6), (189, 6.2, 90), 74, 0),
         'n_club': ((157, 6.8, 40), (163, 7.6, 46), 74, 0), 'n_ponte': ((118, 5.6, 21), (142, 6.6, 23), 66, 0), 'n_bus': ((-24, 1.75, 22), (-19.6, 1.4, 17), 56, 0), 'n_jewel': ((32, 1.75, 31.2), (32, 1.1, 37), 84, 0), 'n_gym': ((18, 1.75, 31.4), (19, 1.2, 36), 84, 0), 'n_scoglio': ((104, 1, 30), (96, 4, 48), 70, 0), 'n_scala': ((197, 1.75, -14), (190, 3, -8), 62, 0), 'n_van': ((175, 1.7, 22), (182, 1.2, 30), 60, 0), 'n_retro': ((20, 1.75, -4), (18.4, 2.4, 4), 66, 0), 'n_ruota': ((131, 1.75, -4), (137, 7, 8.6), 76, 0),
         'volo_borgo': ((-70, 62, -62), (10, 0, 36), 56, 0), 'volo_riva': ((92, 62, -74), (196, 0, 22), 60, 0), 'volo_collina': ((214, 50, -30), (292, 8, 36), 56, 0), 'cascata': ((97, 2.6, -30), (90, 4, -62), 60, 0), 'gru': ((131, 1.8, -12), (121, 8, -27), 74, 0), 'yacht': ((131, 3, 18), (117, .6, 12), 52, 0), 'corso2': ((-34, 1.75, 21), (-10, 3, 20), 66, 0), 'viale2': ((1.5, 1.75, 30), (0, 9, 80), 66, 0), 'grotta': ((4, 1.75, -24), (0, 2.6, -40), 66, 0), 'grotta_in': ((0, 1.75, -41), (0, 1.5, -50), 80, 0), 'avenue': ((152, 6.8, 20), (190, 7.5, 27), 66, 0), 'belvedere': ((199, 8.6, 10), (150, 1, -40), 66, 0), 'porto2': ((160, 1.75, -32), (188, 4, -20), 66, 0), 'passeggiata': ((134, 1.75, 45), (134, 3, 10), 66, 0), 'colle2': ((276, 8.4, 6), (292, 17, 30), 64, 0), 'parco2': ((-6, 5.8, 63), (-26, 4.4, 52), 66, 0), 'scale': ((-11, 1.75, 35), (-13, 5, 52), 66, 0),
         'i_market': ((-29, 1.75, 11.6), (-31.6, 1.2, 7), 84, 0), 'i_cafe': ((-9.6, 1.75, 11.8), (-11.6, 1.2, 7), 84, 0), 'i_pawn': ((10.7, 1.75, 11.8), (10.9, 1.2, 6), 84, 0), 'i_fashion': ((30.6, 1.75, 11.8), (30.8, 1.2, 6), 84, 0), 'i_osteria': ((-7, 1.75, .6), (-12, 1.1, 0), 84, 0), 'i_laundry': ((-28, 1.75, 31.6), (-31, 1.1, 36), 84, 0),
           # occhio, mira, campo, sole/notte
    'banco': ((0, 1.39, -1.1), (0, 1.17, -.1), 55, 0), 'aerea': ((-95, 74, -70), (4, 0, 34), 50, 0), 'porto': ((226, 9, 60), (276, 2, 24), 62, 0), 'riva': ((214, 7, 190), (276, 7, 238), 62, 0), 'colle': ((4, 3.4, 226), (24, 6, 262), 66, 0), 'palace': ((293, 5, 212), (293, 7.6, 246), 60, 1), 'strada': ((130, 2.6, 21), (232, 4, 24), 58, 0), 'lago': ((70, 26, 20), (190, 0, 140), 62, 0), 'palace1': ((281, 6.4, 262), (302, 5.2, 246), 74, 0), 'officina': ((250, 1.75, 5.2), (259, .9, -1), 74, 0), 'vicolo': ((-1.2, 1.75, -8.6), (.4, 2.9, 12), 64, 0),
    'corso': ((-41, 1.75, 17), (0, 3, 25), 62, 0), 'royal': ((-5.6, 1.75, 50), (0, 7, 80), 60, 0),
    'parco': ((-9, 1.8, 58.5), (-24, 1.5, 50), 62, 0), 'caverna': ((0, 1.75, -40.5), (0, 1.3, -50), 70, 0),
    'covo': ((4.2, 1.75, -34.3), (0, 3, -40), 62, 0), 'fortuna': ((-1, 1.8, 22), (18, 3, 32), 62, 0),
    'royal_sala': ((0, 1.9, 82), (0, 2.3, 95), 72, 0), 'lavanderia': ((-30, 1.75, 31.3), (-30, 1.2, 38), 75, 0),
    'notte': ((-5.6, 1.75, 29), (0, 6, 80), 62, 1), 'notte_corso': ((38, 1.75, 16.4), (5, 3, 27), 62, 1),
    'est': ((49.5, 1.75, 20), (47, 3, 60), 62, 0), 'concess': ((8, 1.75, 63.5), (19, 2, 57), 62, 0), 'market': ((-31, 1.75, 12.7), (-31.3, 1.2, 6), 78, 0)}


def load(name):
    if name in bpy.data.collections:
        return bpy.data.collections[name]
    before = set(bpy.data.objects)
    path = surfaces.OUT / 'Models' / f'{name}.fbx'
    old = not path.exists()
    bpy.ops.import_scene.fbx(filepath=str(P / 'Assets/Art/Models' / f'{name}.fbx' if old else path))
    c = bpy.data.collections.new(name)
    for o in set(bpy.data.objects) - before:
        for u in o.users_collection:
            u.objects.unlink(o)
        c.objects.link(o)
        if old:
            continue
        for s in o.material_slots:
            s.material = surfaces.blender(s.material.name.split('.')[0])
    return c


def put(name, x, y, z, r=0, s=1, tint=''):
    c = load(name)
    o = bpy.data.objects.new(name, None)
    o.instance_type, o.instance_collection = 'COLLECTION', c
    o.location, o.rotation_euler, o.scale = to_blender((x, y, z)), (0, 0, m.radians(-r)), (s, s, s)
    bpy.context.scene.collection.objects.link(o)


def hands():
    """Stessa posa di HandPair.Drive: presa sul bicchiere a destra, sinistra a riposo."""
    from mathutils import Euler, Matrix, Vector
    hold = {'Grip': (0, -.047, .079), 'Rest': (0, 0, 0)}
    for side, key, target, pitch in ((1, 'Grip', (.28, .899, 0), 21), (-1, 'Rest', (-.27, .822, -.3), 8)):
        sh = (.46 * side, .9, -1.08)
        yaw = m.degrees(m.atan2(target[0] - sh[0], target[2] - sh[2])) * .55
        a, b = m.radians(pitch), m.radians(yaw)

        def turn(v):
            x, y, z = v
            y, z = y * m.cos(a) - z * m.sin(a), y * m.sin(a) + z * m.cos(a)
            return (x * m.cos(b) + z * m.sin(b), y, -x * m.sin(b) + z * m.cos(b))
        g = turn([q * 1.12 * (side if i == 0 else 1) for i, q in enumerate(hold[key])])
        w = [target[i] - g[i] for i in range(3)]
        arm = [w[i] - sh[i] for i in range(3)]
        far = m.sqrt(sum(q * q for q in arm))
        for name in ('Hand', 'Forearm'):
            if name == 'Forearm':
                a, b = -m.asin(arm[1] / far), m.atan2(arm[0], arm[2])
            c = load(name)
            bpy.context.view_layer.update()
            if name + '_m' not in globals():
                globals()[name + '_m'] = [Matrix.LocRotScale(q.location, q.rotation_euler, q.scale) for q in c.objects]
            for i, o in enumerate(list(c.objects)):
                base = globals()[name + '_m'][i]
                o = o.copy()
                o.data = o.data.copy()
                bpy.context.scene.collection.objects.link(o)
                if o.data.shape_keys:
                    o.data.shape_keys.key_blocks[key].value = 1
                X = [to_blender(turn(v)) for v in ((1, 0, 0), (0, 1, 0), (0, 0, 1))]
                R = Matrix([[X[0][i], X[1][i], X[2][i]] for i in range(3)])
                U = Matrix(((-1, 0, 0), (0, 0, 1), (0, -1, 0)))
                k = side if name == 'Hand' else 1
                o.matrix_world = Matrix.Translation(to_blender(w)) @ (R @ Matrix.Diagonal((1.12 * k, 1.12, max(1.12, far / .5) if name == 'Forearm' else 1.12)) @ U).to_4x4() @ base


if sys.argv[1] == 'assemble':
    preview.clear()
    for n in surfaces.MATS:
        surfaces.blender(n).use_fake_user = True
    d = json.loads((surfaces.OUT / 'Layout.json').read_text())
    for i in d['items'] + d['parked']:
        put(i['m'], i['x'], i['y'], i['z'], i['r'], i.get('s', 1))
    for i in d['mounts']:
        if i['model']:
            put(i['model'], i['x'], i['y'] + (4.3 if i['model'] == 'Chandelier' else 0), i['z'], i['r'])
    for i, l in enumerate(d['loops']):
        for k, n in enumerate(('CarSedan', 'CarTaxi', 'CarClassic')[:2]):
            a, b = l['p'][(k * 37 + i * 11) % len(l['p'])], l['p'][(k * 37 + i * 11 + 1) % len(l['p'])]
            put(n, a['x'], terrain.base(a['x'], a['z']), a['z'], m.degrees(m.atan2(b['x'] - a['x'], b['z'] - a['z'])))
    for i in d['items']:
        if i['m'] == 'FerrisWheel':
            put('FerrisRim', i['x'], i['y'] + 14.2 * i['s'], i['z'], i['r'], i['s'])
            for k in range(12):
                a, q = m.radians(k * 30 + 8), m.radians(i['r'])
                u = 11 * i['s'] * m.cos(a)
                put('FerrisCabin', i['x'] + u * m.cos(q), i['y'] + (14.2 + 11 * m.sin(a)) * i['s'], i['z'] - u * m.sin(q), i['r'], i['s'])
        elif i['m'] == 'Washer':
            q = m.radians(i['r'])
            put('Drum', i['x'] - .27 * m.sin(q), i['y'] + .59, i['z'] - .27 * m.cos(q), i['r'])
    # moduli del vicolo gia' in scena
    for i in (-1, 1):
        for j in range(-2, 3):
            put('Walk', i * 4.15, 0, j * 5, -90 * i)
    put('Table', 0, 0, 0)
    put('Table', 0, 0, 14.6)
    for k in range(3):
        put('Cup', .28 * (k - 1), .781, 0)
    hands()
    from kit import Mesh
    g = Mesh('Vicolo')
    g.box((0, -.1, 0), (12, .2, 26), 'Asphalt')
    g.build(surfaces.blender)
    for i, l in enumerate(d['lights']):
        q = bpy.data.lights.new('l', 'POINT')
        q.energy, q.color, q.shadow_soft_size = l['power'] * (9 if l['night'] else 7), surfaces.linear(l['color']), .2
        o = bpy.data.objects.new('night' if l['night'] else 'room', q)
        o.location = to_blender((l['x'], l['y'], l['z']))
        bpy.context.scene.collection.objects.link(o)
    use, one = {}, {}
    for i in d['items'] + d['parked'] + [q for q in ({'m': k['model']} for k in d['mounts']) if q['m']]:
        if i['m'] not in one:
            one[i['m']] = sum(len(p.vertices) - 2 for o in bpy.data.collections[i['m']].objects if o.type == 'MESH' for p in o.data.polygons)
        use[i['m']] = use.get(i['m'], 0) + one[i['m']]
    print('TRIANGOLI', sum(use.values()), [(k, v, one[k]) for k, v in sorted(use.items(), key=lambda q: -q[1])[:26]])
    bpy.ops.wm.save_as_mainfile(filepath=sys.argv[2], compress=False)
    sys.exit(0)
bpy.ops.wm.open_mainfile(filepath=sys.argv[1])
OUT.mkdir(parents=True, exist_ok=True)
for n in sys.argv[2:]:
    e, t, f, night = VIEWS[n]
    for o in list(bpy.data.objects):
        if o.name.startswith('sun'):
            bpy.data.objects.remove(o)
        elif o.name.startswith('night'):
            o.hide_render = not night
    # BOZZA=raggio: provini rapidi, si disegna solo cio' che sta entro quella distanza
    draft = float(os.environ.get('BOZZA', 0))
    if draft:
        eye = Vector(to_blender(e))
        for o in bpy.data.objects:
            if o.type in ('EMPTY', 'MESH') and not o.name.startswith(('Ground', 'Country', 'Tunnel', 'Mountains')):
                o.hide_render = (o.matrix_world.translation - eye).length > draft and o.matrix_world.translation.length > .1
        preview.stage((33, 38), 3.4, samples=5, size=(720, 405))
    elif night:
        preview.stage((30, 40), .12, (.05, .07, .16), .55, 12, (960, 540))
    else:
        preview.stage((33, 38), 3.4, samples=9, size=(960, 540))
    preview.shot(OUT / f'{n}.png', e, t, f)
