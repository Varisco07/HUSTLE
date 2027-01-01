"""Troupe del trailer: personaggi, mani e luci con la stessa ossatura del gioco (Puppet.cs, Hands.cs).

Le posizioni sono in coordinate Unity (x destra, y alto, z avanti, metri).
"""
import math as m, pathlib, random, sys
import bpy
from mathutils import Matrix, Vector
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'Tools/Blender/Generators/city'))
import surfaces
from kit import to_blender

C = Matrix(((-1, 0, 0, 0), (0, 0, -1, 0), (0, 1, 0, 0), (0, 0, 0, 1)))
CI = C.inverted()
SKINS = ['F0A875', 'B9734A', 'F6BE93', 'D08A5C', 'FBCDA6', '7A4A32', 'FFD9BC', '98603F']
LIPS = ['C97E52', '8F5334', 'D79A70', 'A5683F', 'DDA680', '55301F', 'E0B498', '74452B']
SHADES = ['231F22', '4A2E20', '8A5230', 'B9AFA4', '1B1A1E', '8E3B2A', 'D9A95C', '7C4F9A', '3E7F8C']
TOPS = ['29282C', 'E6DDD2', 'C2282E', '2A56C0', '8B3FC8', '5B3826', 'A9A7A8', '4FA39B', '7A2230', '2B2D38', 'E0A63C', '3F6B4A', 'C2436A', 'EFE6D8']
PANTS = ['26252B', '6A7690', '4A3A30', '8D8A88', 'E6DDD2', '4A5A44', '2B2D38', '6A3D4A']
SHOES = ['EFE8DE', '6A3E26', '1E1C20', 'C2282E', '2A56C0', 'E0A63C']
CAPS = ['Beanie', 'Cap', 'Crop', 'LongHair', 'Bun', 'Curly', 'Balding', 'Fedora', 'Mohawk', 'Ponytail', 'TopHat', 'FlatCap', 'HardHat', 'Headphones', 'Bucket', 'HoodUp', 'CookCap', 'Thinning', 'Bob', 'Waves', 'Afro', 'Braid', 'PoliceCap']
WEAR = [['Torso', 'Hood'], ['Torso'], ['Base', 'Suit', 'Tie'], ['Base', 'Apron'], ['Torso', 'Skirt'], ['Torso', 'Hood', 'Skirt'], ['Torso', 'Shirt'], ['Base', 'Jacket'], ['Torso', 'Track'], ['Torso', 'Hood', 'Puffer'], ['BaseSkin'], ['Torso', 'HiVis'], ['Base', 'Waistcoat'], ['Base', 'OpenShirt'], ['SkinTorso', 'Dress'], ['Torso', 'Uniform'], ['Torso', 'Uniform', 'HiVis'], ['Torso', 'Uniform', 'Tactical']]
UPPER = ['Upper', 'Upper', 'Upper', 'UpperShort', 'Upper', 'Upper', 'Upper', 'Upper', 'Upper', 'Upper', 'UpperSkin', 'UpperShort', 'UpperWhite', 'UpperShort', 'UpperSkin', 'UpperShort', 'UpperShort', 'UpperShort']
FORE = ['Fore', 'Fore', 'ForeSuit', 'ForeBare', 'Fore', 'Fore', 'Fore', 'Fore', 'Fore', 'Fore', 'ForeBare', 'ForeGlove', 'ForeWhite', 'ForeBare', 'ForeBare', 'ForeBare', 'ForeBare', 'ForeBare']
FIXED = dict(Eye='FFFFFF', Shine='FFFFFF', Ink='1B191D', Sole='EFE8DE', Leather='7A4B2C', GoldTrim='E8AE36', Ember='FF6A2A', Steel1='9AA0A8', Navy='27325C', Lens='15161C', Fur='E8D9B8', Hard='FFC21E', Reflex='E8ECE4', Stain='C9775A', Tatt='6A4A40', Vest='2A292E', Leaf1='B98545', Seam='C9C0B4', Rouge='C4434A')
HIP, NECK, ELBOW, KNEE, ANKLE = .66, 1.24, .885, .37, .095


def T(x, y, z):
    return Matrix.Translation((x, y, z))


def E(x=0, y=0, z=0):
    """Quaternion.Euler di Unity: prima z, poi x, poi y."""
    return Matrix.Rotation(m.radians(y), 4, 'Y') @ Matrix.Rotation(m.radians(x), 4, 'X') @ Matrix.Rotation(m.radians(z), 4, 'Z')


def S(x, y=None, z=None):
    return Matrix.Diagonal((x, x if y is None else y, x if z is None else z, 1))


def smooth(x):
    x = min(1, max(0, x))
    return x * x * (3 - 2 * x)


def lerp(a, b, t):
    return a + (b - a) * t if not isinstance(a, (tuple, list)) else tuple(p + (q - p) * t for p, q in zip(a, b))


def paint(hexa, glow=0):
    key = f'X{hexa}{glow or ""}'
    surfaces.MATS[key] = (hexa, None, 1, .8 if hexa == '15161C' else .25, 0, glow)
    return surfaces.blender(key)


def source(name):
    """FBX del gioco importato una volta, fuori scena."""
    key = 'src_' + name
    if key not in bpy.data.collections:
        before, grezzi = set(bpy.data.objects), set(bpy.data.materials)
        path = surfaces.OUT / 'Models' / f'{name}.fbx'
        old = not path.exists()
        bpy.ops.import_scene.fbx(filepath=str(ROOT / 'Assets/Art/Models' / f'{name}.fbx' if old else path))
        bpy.context.view_layer.update()
        if name != 'Extras' and not old:                  # i materiali grezzi dell'FBX non devono rubare il nome a quelli del gioco
            for mt in set(bpy.data.materials) - grezzi:
                mt.name = mt.name.split('.')[0] + '.fbx'
        c = bpy.data.collections.new(key)
        for o in set(bpy.data.objects) - before:
            for u in o.users_collection:
                u.objects.unlink(o)
            c.objects.link(o)
            o['base'] = [v for r in o.matrix_world for v in r]
            if name != 'Extras' and not old:
                for s in o.material_slots:
                    s.material = surfaces.blender(s.material.name.split('.')[0])
    return bpy.data.collections[key]


def base(o):
    b = list(o['base'])
    return Matrix([b[i:i + 4] for i in range(0, 16, 4)])


class Prop:
    """Copia mobile di un modello del gioco."""
    def __init__(self, name, x=0, y=0, z=0, r=0, s=1, own=False):
        self.parts = []
        for o in source(name).objects:
            if o.type != 'MESH':
                continue
            q = o.copy()
            if own:
                q.data = o.data.copy()
            bpy.context.scene.collection.objects.link(q)
            self.parts.append((q, base(o)))
        self.set(T(x, y, z) @ E(0, r) @ S(s))

    def set(self, mat):
        for o, b in self.parts:
            o.matrix_world = C @ mat @ CI @ b

    def show(self, on):
        for o, _ in self.parts:
            o.hide_render = not on

    def dye(self, mt):
        for o, _ in self.parts:
            o.data = o.data.copy()
            for i in range(len(o.data.materials)):
                o.data.materials[i] = mt


class Actor:
    def __init__(self, x=0, y=.14, z=0, yaw=0, pose='Stand', speed=0, phase=None, size=1, **look):
        l = dict(skin=0, hair=2, shade=0, top=0, pants=0, style=0, extra=0, face=0, shoe=0, sex=0)
        l.update(look)
        self.l, self.x, self.y, self.z, self.yaw, self.pose, self.speed, self.size = l, x, y, z, yaw, pose, speed, size
        self.phase = random.random() * 9 if phase is None else phase
        self.nod = self.turn = self.lean = 0
        self.gape, self.brow, self.over, self.hop = 0, 0, {}, 0
        self.pieces = []
        src = {o.name.split('.')[0]: o for o in source('Extras').objects}
        low, sty, girl = T(0, -HIP, 0), l['style'], l['sex'] == 1

        def put(key, bone, off, mirror=1):
            o = src[key]
            q = o.copy()
            q.data = o.data.copy()
            bpy.context.scene.collection.objects.link(q)
            for i, mt in enumerate(q.data.materials):
                q.data.materials[i] = paint(self.dye(mt.name.split('.')[0]))
            self.pieces.append((q, bone, off @ S(mirror, 1, 1), base(o)))
        for k in WEAR[sty]:
            put('TorsoSlim' if k == 'Torso' and sty in (9, 11) and 'TorsoSlim' in src else k, 'spine', low)
        if l['extra'] == 4 and sty != 9:
            put('Chain', 'spine', low)
        if l['extra'] == 3:
            put('Bag', 'spine', low)
        neck = T(0, -NECK, 0)
        for k in ['Face', CAPS[l['hair']]] + {1: ['Glasses'], 2: ['Shades'], 5: ['Cigar']}.get(l['extra'], []) + ({1: ['Moustache'], 2: ['Beard']}.get(l['face'], []) if not girl else ['Lashes']) + (['Hoops'] if girl and l['hair'] != 22 else []):
            put(k, 'head', neck)
        put('Pupils', 'eyes', T(0, -1.5, -.23))
        put('Blink', 'lids', neck)
        if girl or l['face'] != 2:
            put('LipsF' if girl else 'Mouth', 'mouth', T(0, -1.362, -.23))
        for i in (0, 1):
            s = i * 2 - 1
            put(f'Brow{s}', f'brow{i}', T(s * .089, -1.572, -.21))
            put('Thigh', f'hip{i}', low, s)
            put('Shin', f'knee{i}', T(0, -KNEE, 0), s)
            if 'Foot' in src:      # dalla 0.9 la caviglia si piega
                put('Foot', f'foot{i}', T(0, -ANKLE, 0), s)
            put(UPPER[sty], f'arm{i}', T(0, -1.12, 0), s)
            put(FORE[sty], f'elbow{i}', T(0, -ELBOW, 0), -s)
            if sty == 8:
                put('ArmStripe', f'arm{i}', T(0, -1.12, 0), s)
                put('ForeStripe', f'elbow{i}', T(0, -ELBOW, 0), -s)
                put('ThighStripe', f'hip{i}', low, s)
                put('ShinStripe', f'knee{i}', T(0, -KNEE, 0), s)
        self.update(0)

    def dye(self, k):
        l = self.l
        top, sty = TOPS[l['top']], l['style']
        pale = sum(surfaces.linear(top)) > 1.2
        return dict(FIXED, Skin=SKINS[l['skin']], Lip=LIPS[l['skin']], Hair=SHADES[l['shade']], Cloth='27325C' if sty >= 15 else top, Lapel=top,
                    Pants='27325C' if sty >= 15 else PANTS[l['pants']], Skirt=PANTS[l['pants']], Shoe=SHOES[l['shoe']], Hi='C6F01E' if sty == 16 else 'FF7A1C',
                    Under=top if sty == 10 else 'C8B08C' if sty == 7 else '26252B' if sty == 2 and pale else 'EFE8DE', Hat='EFE6D8' if pale else '3A3A40',
                    Trim='6A4A34' if sty == 7 else '26252B', Stripe='26252B' if pale else 'EFE8DE').get(k, '292729')

    def update(self, t):
        """Stesse formule di Puppet.Update, senza smorzamento."""
        sin, cos = m.sin, m.cos
        ph, p = self.phase + self.speed * t * 4.7, self.pose
        tt = t + self.phase
        mv = min(1, self.speed / 1.2)
        sw = sin(ph)
        sit = 1 if p in ('Sit', 'Drive') else 0
        bob = .06 * abs(sin(tt * 9)) if p == 'Cheer' else 0
        root = T(self.x, self.y + self.hop, self.z) @ E(0, self.yaw) @ S(self.size)
        body = root @ T(0, -.2 * sit + .02 * abs(cos(ph)) * mv + .003 * sin(tt * 2.2) + bob, .05 * sit)
        run = max(0, self.speed - 1.6) * 5
        spine = body @ T(0, HIP, 0) @ E(3 * mv + run + (9 if p == 'Use' else 0) - 4 * sit + self.lean, -sw * 5 * mv, sw * 1.6 * mv)
        head = spine @ T(0, NECK - HIP, 0) @ E((14 if p == 'Use' else 0) - run * .7 + sin(tt * .7) * 3 + self.nod, sin(tt * .43) * 7 + sw * 3 * mv + self.turn, 0)
        b = dict(spine=spine, head=head, eyes=head @ T(0, 1.5 - NECK, .23))
        blink = (tt * .37) % 1 > .965
        b['lids'] = head if blink else None
        b['mouth'] = head @ T(0, 1.362 - NECK, .23) @ (S(1.2, 3.2, 1) if p == 'Cheer' else S(1 + self.gape * .1, 1 + self.gape * 4, 1))
        for i in (0, 1):
            s = i * 2 - 1
            q = sw * s
            b[f'brow{i}'] = head @ T(-s * .089, 1.572 - NECK + self.brow * .03, .21) @ (S(.92, .6, 1) if self.l['sex'] else S(1))
            hip = body @ T(s * .112, HIP, 0) @ E(lerp(-q * (29 + run * 1.2) * mv, -86, sit), 0, s * (1.5 + 7 * sit))
            b[f'hip{i}'] = hip
            b[f'knee{i}'] = hip @ T(0, KNEE - HIP, 0) @ E(lerp(max(0, cos(ph + (m.pi if s > 0 else 0))) * (48 + run * 2) * mv + 3, 84, sit), 0, 0)
            giu = lerp(max(0, cos(ph + (m.pi if s > 0 else 0))) * -14 * mv + q * 10 * mv, 0, sit)
            b[f'foot{i}'] = b[f'knee{i}'] @ T(0, ANKLE - KNEE, 0) @ E(giu, 0, 0)
            up, bend, out, turn, twist = q * (24 + run * 1.6) * mv, -14 - (10 + run * 4) * mv, s * (6 + 3 * abs(sw) * mv), 0, 0
            if p == 'Use':
                up, bend = -48 - 10 * sin(tt * 2.6 + i * 1.7), -46 - 12 * sin(tt * 3.1 + i)
            elif p == 'Bar':
                up, bend = (-35 - 24 * max(0, sin(tt * .8)), -64 - 42 * max(0, sin(tt * .8))) if i else (-26, -52)
            elif p == 'Sit':
                up, bend = -34, -38
            elif p == 'Cross':
                up, bend, twist, out = (-26, -80, -s * 66, s * 9) if i else (-34, -88, -s * 66, s * 9)
            elif p == 'Deal':
                up, bend, turn = -40 - 8 * sin(tt * 3 + i * 2), -52 - 14 * max(0, sin(tt * 2.2 + i * 2.4)), -s * 10 * sin(tt * 2.2)
            elif p == 'Cheer':
                up, bend = -150 - 14 * sin(tt * 9), -22
            elif p == 'Wave' and i:
                up, bend = -150, -30 - 25 * sin(tt * 8)
            elif p == 'Shock':
                up, bend, twist, out = -118, -112, -s * 30, s * 26
            up, bend, turn, out = self.over.get(i, (up, bend, turn, out))
            arm = spine @ T(.235 * s, 1.12 - HIP, 0) @ E(up, turn, out)
            b[f'arm{i}'] = arm
            b[f'elbow{i}'] = arm @ T(0, ELBOW - 1.12, 0) @ E(bend, twist, 0)
        self.bones = b
        for o, bone, off, bs in self.pieces:
            o.hide_render = b[bone] is None
            if b[bone] is not None:
                o.matrix_world = C @ b[bone] @ off @ CI @ bs


class Hands:
    """Le due mani del banco, posa identica a HandPair.Drive."""
    HOLD = dict(Rest=(0, 0, 0), Grip=(0, -.047, .079), Point=(-.034, -.004, .172), Pinch=(-.036, -.046, .108))
    PITCH = dict(Rest=8, Grip=21, Point=20, Pinch=24)

    def __init__(self):
        self.hand = [Prop('Hand', own=True) for _ in (0, 1)]
        self.fore = [Prop('Forearm') for _ in (0, 1)]
        self.w = [dict(Rest=1, Grip=0, Point=0, Pinch=0) for _ in (0, 1)]

    def drive(self, i, target, grip, blend=1):
        s = i * 2 - 1
        sh = Vector((.46 * s, .9, -1.08))
        target = Vector(target)
        d = target - sh
        look = E(self.PITCH[grip], m.degrees(m.atan2(d.x, d.z)) * .55, s * (-9 if grip == 'Rest' else -4))
        h = Vector(self.HOLD[grip]) * 1.12
        h.x *= s
        wrist = target - look.to_3x3() @ h
        self.hand[i].set(T(*wrist) @ look @ S(1.12 * s, 1.12, 1.12))
        for o, _ in self.hand[i].parts:
            if o.data.shape_keys:
                for k in o.data.shape_keys.key_blocks:
                    if k.name in self.w[i]:
                        k.value = 1 if k.name == grip else 0
        arm = wrist - sh
        far = arm.length
        rot = E(-m.degrees(m.asin(arm.y / far)), m.degrees(m.atan2(arm.x, arm.z)))
        self.fore[i].set(T(*wrist) @ rot @ S(1.12, 1.12, max(1.12, far / .5)))


# ------------------------------------------------------------------ luci, camera, resa
def lamp(x, y, z, power, color='FFD9A0', size=.3, kind='POINT', aim=None, angle=60):
    q = bpy.data.lights.new('lamp', kind)
    q.energy, q.color = power, surfaces.linear(color)[:3]
    if kind == 'AREA':
        q.size = size
    else:
        q.shadow_soft_size = size
    if kind == 'SPOT':
        q.spot_size, q.spot_blend = m.radians(angle), .4
    o = bpy.data.objects.new('lamp', q)
    bpy.context.scene.collection.objects.link(o)
    o.location = to_blender((x, y, z))
    if aim:
        o.rotation_euler = (Vector(to_blender(aim)) - o.location).to_track_quat('-Z', 'Y').to_euler()
    return o


def sky(top, low, strength=1, sun=None, power=3, tint='FFC890'):
    s = bpy.context.scene
    w = bpy.data.worlds.new('cielo')
    s.world = w
    w.use_nodes = True
    n, l = w.node_tree.nodes, w.node_tree.links
    bg = n['Background']
    tc, sep, ramp = n.new('ShaderNodeTexCoord'), n.new('ShaderNodeSeparateXYZ'), n.new('ShaderNodeValToRGB')
    l.new(tc.outputs['Generated'], sep.inputs[0])
    l.new(sep.outputs[2], ramp.inputs[0])
    l.new(ramp.outputs[0], bg.inputs[0])
    ramp.color_ramp.elements[0].color = (*surfaces.linear(low)[:3], 1)
    ramp.color_ramp.elements[1].color = (*surfaces.linear(top)[:3], 1)
    ramp.color_ramp.elements[1].position = .55
    bg.inputs[1].default_value = strength
    if sun:
        q = bpy.data.lights.new('sole', 'SUN')
        q.energy, q.angle, q.color = power, .03, surfaces.linear(tint)[:3]
        o = bpy.data.objects.new('sole', q)
        s.collection.objects.link(o)
        h, a = m.radians(sun[0]), m.radians(sun[1])
        o.rotation_euler = Vector(to_blender((m.sin(a) * m.cos(h), -m.sin(h), m.cos(a) * m.cos(h)))).to_track_quat('-Z', 'Y').to_euler()


class Camera:
    def __init__(self):
        c = bpy.data.cameras.new('regia')
        c.sensor_fit, c.clip_start, c.clip_end = 'VERTICAL', .02, 1500
        self.o = bpy.data.objects.new('regia', c)
        bpy.context.scene.collection.objects.link(self.o)
        bpy.context.scene.camera = self.o

    def look(self, eye, target, fov=60, roll=0, shake=0, t=0):
        if shake:
            eye = tuple(e + shake * (m.sin(t * 41 + i * 2.1) + m.sin(t * 67 + i * 5)) * .5 for i, e in enumerate(eye))
        self.o.data.angle = m.radians(fov)
        self.o.location = to_blender(eye)
        q = (Vector(to_blender(target)) - self.o.location).to_track_quat('-Z', 'Y')
        self.o.rotation_euler = (q.to_matrix() @ Matrix.Rotation(m.radians(roll), 3, 'Z')).to_euler()


def cull(x, z, far=95, lights=26, night=True):
    """Toglie dalla scena cio' che la camera non puo' vedere."""
    keep = ('Mountains', 'Ground', 'Forest', 'Country', 'Hill')
    for o in list(bpy.context.scene.objects):
        p = CI @ o.location
        d = m.hypot(p.x - x, p.z - z)
        if o.type == 'LIGHT':
            if d > lights or (o.name.startswith('night') and not night):
                bpy.data.objects.remove(o)
        elif o.instance_type == 'COLLECTION' and d > far and not o.name.startswith(keep):
            bpy.data.objects.remove(o)


def drop(names, x, z, r):
    for o in list(bpy.context.scene.objects):
        p = CI @ o.location
        if o.name.split('.')[0] in names and m.hypot(p.x - x, p.z - z) < r:
            bpy.data.objects.remove(o)


def engine(size, samples, threads=1, exposure=0):
    s = bpy.context.scene
    s.render.engine = 'CYCLES'
    s.cycles.samples, s.cycles.use_denoising = samples, True
    s.cycles.max_bounces, s.cycles.diffuse_bounces, s.cycles.glossy_bounces = 3, 2, 2
    s.cycles.sample_clamp_indirect, s.cycles.sample_clamp_direct = 3, 12
    s.cycles.caustics_reflective = s.cycles.caustics_refractive = False
    s.cycles.use_adaptive_sampling = False
    # CPU senza scheda grafica: neon e finestre brillano ma non si campionano, il secondo rimbalzo e' occlusione
    s.cycles.use_light_tree = False
    for mt in bpy.data.materials:
        mt.cycles.emission_sampling = 'NONE'
    s.cycles.use_fast_gi, s.cycles.fast_gi_method = True, 'REPLACE'
    s.render.use_simplify, s.cycles.ao_bounces_render = True, 1
    s.world.light_settings.distance = 3
    s.cycles.denoising_quality, s.cycles.denoising_prefilter = 'FAST', 'FAST'
    s.render.use_persistent_data = True
    s.render.threads_mode, s.render.threads = 'FIXED', threads
    s.render.resolution_x, s.render.resolution_y = size
    s.render.resolution_percentage = 100
    s.render.image_settings.file_format = 'JPEG'
    s.render.image_settings.quality = 96
    s.view_settings.view_transform = 'Khronos PBR Neutral'
    s.view_settings.exposure = exposure


def text3d(body, size, mt, depth=.06, font=None):
    cu = bpy.data.curves.new('scritta', 'FONT')
    cu.body, cu.size, cu.extrude, cu.align_x, cu.align_y = body, size, depth, 'CENTER', 'CENTER'
    if font:
        cu.font = bpy.data.fonts.load(str(font), check_existing=True)
    o = bpy.data.objects.new('scritta', cu)
    cu.materials.append(mt)
    bpy.context.scene.collection.objects.link(o)
    return o


def place_text(o, x, y, z, yaw=0, s=1):
    """Leggibile da chi guarda verso +z (yaw 0)."""
    o.location = to_blender((x, y, z))
    o.rotation_euler = (m.pi / 2, 0, m.pi - m.radians(yaw))
    o.scale = (s, s, s)
