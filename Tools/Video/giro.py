"""Il giro di tutta la mappa (0.44) in un'unica ripresa: cascata, baia, ponte, Palace, galleria, Royal, luna park, skatepark, cinema, faro.

python giro.py citta.blend cartella [parte/parti] [larghezza] [campioni] [fotogrammi]
python giro.py citta.blend controllo
"""
import volo
from zio_scene import *
from volo import controllo
import trailer

FPS = 24
V = .73         # tutti i tempi qui sotto si stringono di tanto
_R = [(0, (91, 38, -104)), (1.5, (91, 29, -76)), (2.5, (92, 10, -52)), (3.5, (94.5, 1.6, -28)), (4.5, (98, .7, -5)), (5.2, (105.5, .4, 11)), (5.75, (108, .4, 23)), (6.2, (104.5, 2.6, 31)), (6.8, (94, 9, 35.5)), (7.5, (80, 16, 40)), (8.3, (60, 20, 46)), (9.3, (32, 22, 50)), (10.3, (8, 19, 52)), (11.1, (-14, 22, 58)),
      (12.0, (-38, 26, 72)), (12.9, (-46, 25, 90)), (13.8, (-30, 27, 106)), (14.9, (4, 29, 112)), (16.0, (36, 24, 108)), (16.9, (56, 17, 96)), (17.7, (61, 11.5, 78)), (18.3, (70, 8.2, 67)), (19.1, (92, 7.8, 66)), (20.0, (118, 8.2, 67)), (20.8, (142, 9.5, 69.5)),
      (21.6, (160, 14, 64)), (22.5, (177, 17, 54)), (23.5, (190, 23, 58)), (24.3, (214, 27, 68)), (25.0, (242, 27, 77)), (25.8, (265, 26, 82)), (26.5, (279, 25, 66)), (27.1, (276, 25, 47)), (28.0, (264, 23, 24)), (29.0, (266, 17, -6)), (29.9, (274, 11.5, -28)), (30.6, (268, 10.5, -42)),
      (31.4, (250, 13, -36)), (32.2, (232, 15, -22)), (33.1, (208, 17, -20)), (34.1, (178, 20, -10)), (35.2, (142, 21, -8)), (36.3, (106, 19, -22)), (37.2, (76, 17, -40)), (38.0, (54, 20, -62)), (38.9, (22, 28, -66)), (40.0, (-26, 44, -48)), (41.6, (-92, 74, -14)), (43.6, (-142, 104, 12)), (45.2, (-150, 108, 15))]
ROTTA = [(t * V, p) for t, p in _R]
DUR = ROTTA[-1][0]
volo.ROTTA, volo.DUR = ROTTA, DUR
rotta = volo.rotta
# da guardare: istante (prima della stretta), punto, quanto dura lo sguardo
SGUARDI = [(0.9, (95, 0, -20), 1.6), (9.6, (0, 15, 77), 1.7), (12.2, (-53, 8, 89), .9), (15.3, (46, 10, 98), 1.0), (21.5, (194, 13, 78), 1.2), (23.1, (205, 15, 45), 1.0), (25.2, (280, 8, 74), .9), (27.0, (281, 13, 24), 1.1), (29.5, (272, 3, -47), 1.1), (31.7, (228, 5, -13), 1.1), (37.0, (50, 10, -52), 1.2)]
NOMI = [(.2, 2.6, 'THE WATERFALL'), (3.4, 6.2, 'THE BAY'), (8.6, 11.8, 'FORTUNA PALACE'), (12.3, 14.0, 'THE PLANE'), (15.4, 17.2, 'OBSERVATORY'), (18.2, 20.9, 'MOUNTAIN TUNNEL'), (20.9, 22.2, 'CASINO ROYAL'), (22.3, 24.0, 'FUNFAIR'), (24.9, 26.2, 'STONE CIRCLE'), (26.4, 28.2, 'HOT AIR BALLOON'), (29.4, 31.2, 'SKATEPARK'), (31.6, 33.4, 'OPEN-AIR CINEMA'), (34.6, 36.4, 'THE HARBOUR'), (36.9, 39.0, 'LIGHTHOUSE')]
GALLERIA = (18.3 * V, 20.7 * V)


def sguardo(t):
    """Guarda avanti e un po' sotto; vicino a un luogo ci gira gli occhi sopra."""
    p, q = rotta(t), rotta(min(DUR, t + .5))
    d = [b - a for a, b in zip(p, q)]
    n = m.sqrt(sum(v * v for v in d)) + 1e-6
    quota = max(0, p[1] - 6) * .34
    if GALLERIA[0] - .3 < t < GALLERIA[1]:
        quota = 0
    av = tuple(a + v / n * 16 for a, v in zip(p, d))
    av = (av[0], av[1] - quota - .6, av[2])
    for t0, punto, largo in SGUARDI:
        k = max(0, 1 - abs(t - t0 * V) / (largo * V))
        av = lerp(av, punto, .72 * smooth(k))
    k = smooth((t - 39.2 * V) / (2.6 * V))            # salendo si volta a guardare tutta la citta'
    return lerp(av, (70, -14, 22), k)


def rollio(t):
    a, b, c = rotta(t - .25), rotta(t), rotta(t + .25)
    y1, y2 = m.atan2(b[0] - a[0], b[2] - a[2]), m.atan2(c[0] - b[0], c[2] - b[2])
    d = (y2 - y1 + m.pi) % m.tau - m.pi
    return -max(-30, min(30, m.degrees(d) * 1.5)) * (1 - smooth((t - 38.5 * V) / 1.5))


def campo(t):
    return 76 + 8 * smooth((t - 2) / 1) - 22 * smooth((t - 40 * V) / (3 * V))


class Giro:
    dur = DUR

    def __init__(self):
        sgombra()
        self.luci = [(o, CI @ o.location) for o in bpy.context.scene.objects if o.type == 'LIGHT']
        sky('4A9AE8', 'FBE6C4', 1.0, sun=(44, 24), power=3.9, tint='FFE8C4')
        self.w = bpy.context.scene.world
        self.sole = next(o for o in bpy.context.scene.objects if o.name.startswith('sole'))
        neon(3.0)
        self.ramp = next(n for n in self.w.node_tree.nodes if n.type == 'VALTORGB').color_ramp
        self.gal = [lamp(x, 9.6, 66.5, 190, 'FFC070', .4) for x in range(78, 138, 9)]
        self.ruota = Ruota()
        r = random.Random(44)
        self.gente = []

        def folla(cx, cz, n, raggio, da=14, posa=('Cheer', 'Wave', 'Stand', 'Cheer')):
            for i in range(n):
                a = i * m.tau / n + r.uniform(-.3, .3)
                x, z = cx + raggio * m.sin(a), cz + raggio * m.cos(a)
                self.gente.append(Omino(x, suolo(x, z, da), z, m.degrees(a) + 180, r.choice(posa), chi=caso(r), phase=r.random() * 9))
        folla(0, 58, 9, 4.2), folla(193, 52, 9, 5.0), folla(273, -38, 7, 3.0), folla(211, -4, 8, 4.5), folla(133, -4, 7, 3.0), folla(195, -30, 5, 3.0), folla(0, -12, 7, 2.6, 2.5)
        # traffico sul ponte e sul corso
        libera(102, 22, 36, *AUTO)
        self.q = [suolo(60 + k * 2, 21.5, 15) for k in range(46)]
        self.auto = [(Prop(n), x, z, v) for n, x, z, v in (('CarTaxi', 64, 20.2, 9), ('CarSport', 92, 20.3, 13), ('Van', 118, 20.2, 8), ('CarCity', 76, 23.6, -9), ('CarClassic', 104, 23.7, -8), ('Apetta', 136, 23.6, -7))]
        self.cam = Camera()
        o = self.cam.o
        o.data.clip_end = 2500
        o.rotation_mode = 'QUATERNION'
        prima = None
        for f in range(-2, round(DUR * FPS) + 4):
            t = f / FPS
            o.data.angle = m.radians(campo(t))
            o.location = to_blender(rotta(t))
            q = (Vector(to_blender(sguardo(t))) - o.location).to_track_quat('-Z', 'Y')
            q = (q.to_matrix() @ Matrix.Rotation(m.radians(rollio(t)), 3, 'Z')).to_quaternion()
            if prima and prima.dot(q) < 0:
                q.negate()
            prima = q.copy()
            o.rotation_quaternion = q
            o.keyframe_insert('location', frame=f + 10), o.keyframe_insert('rotation_quaternion', frame=f + 10), o.data.keyframe_insert('lens', frame=f + 10)

    def frame(self, f):
        t = f / FPS
        bpy.context.scene.frame_set(f + 10)
        c = rotta(t)
        # mattina fino alla galleria, poi tramonto sempre piu' caldo
        k = 0 if t < 19.4 * V else .55 + .45 * smooth((t - 22 * V) / (18 * V))
        for e, a, b in ((0, 'FBE6C4', 'FF9A58'), (1, '4A9AE8', '5A50A8')):
            ca, cb = surfaces.linear(a), surfaces.linear(b)
            self.ramp.elements[e].color = (*[lerp(ca[i], cb[i], k) for i in range(3)], 1)
        ca, cb = surfaces.linear('FFE8C4'), surfaces.linear('FFA868')
        self.sole.data.color = [lerp(ca[i], cb[i], k) for i in range(3)]
        self.sole.data.energy = lerp(3.9, 4.0, k)
        self.w.node_tree.nodes['Background'].inputs[1].default_value = lerp(1.0, 1.45, k)
        h, a = m.radians(lerp(44, 27, k)), m.radians(lerp(24, 70, k))
        self.sole.rotation_euler = Vector(to_blender((m.sin(a) * m.cos(h), -m.sin(h), m.cos(a) * m.cos(h)))).to_track_quat('-Z', 'Y').to_euler()
        for o, p in self.luci:
            o.hide_render = k == 0 or m.hypot(p.x - c[0], p.z - c[2]) > 34
        for l in self.gal:
            l.hide_render = not GALLERIA[0] - .8 < t < GALLERIA[1] + .5
        self.ruota.gira(t * 10)
        for p in self.gente:
            vicino = m.hypot(p.x - c[0], p.z - c[2]) < 75
            if vicino:
                p.hop = .1 * abs(m.sin(m.pi * t * 2 + p.phase)) if p.pose == 'Cheer' else 0
                p.update(t)
            elif not f % 24 or not hasattr(p, 'via'):
                for q in p.pieces:
                    q[0].hide_render = True
            p.via = not vicino
        for p, x, z, v in self.auto:
            X = x + v * (t - 3.5)
            p.show(62 < X < 146 and t < 9)
            k_ = min(max((X - 60) / 2, 0), 43.9)
            p.set(T(X, lerp(self.q[int(k_)], self.q[int(k_) + 1], k_ % 1), z) @ E(0, 90 if v > 0 else 270))


if __name__ == '__main__':
    blend, out = sys.argv[1:3]
    random.seed(1)
    bpy.ops.wm.open_mainfile(filepath=blend)
    if out == 'controllo':
        controllo(1.0)
        sys.exit()
    g = Giro()
    part, parts = map(int, (sys.argv[3] if len(sys.argv) > 3 else '0/1').split('/'))
    wide, samples = int(sys.argv[4]) if len(sys.argv) > 4 else 720, int(sys.argv[5]) if len(sys.argv) > 5 else 4
    only = [int(float(q) * V * FPS) for q in sys.argv[6].split(',')] if len(sys.argv) > 6 else None       # tempi come in _R
    out = pathlib.Path(out)
    out.mkdir(parents=True, exist_ok=True)
    engine((wide, wide * 16 // 9), samples, threads=2, exposure=.35)
    s = bpy.context.scene
    s.render.use_motion_blur, s.render.motion_blur_shutter = True, .32
    for f in only or range(part, round(DUR * FPS), parts):
        path = out / f'{f:04d}.jpg'
        if not path.exists():
            g.frame(f)
            s.render.filepath = str(path)
            bpy.ops.render.render(write_still=True)
