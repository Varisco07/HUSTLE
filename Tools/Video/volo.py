"""Volo di drone in un'unica ripresa: dal cartone nel vicolo all'insegna del Palace, dal tramonto alla notte.

python volo.py citta.blend cartella [parte/parti] [larghezza] [campioni] [fotogrammi]
python volo.py citta.blend controllo     controlla che la rotta non tocchi niente
"""
import trailer
from trailer import *
from finale import ELE
from nuovo import suolo, neon, GY, GZ
from kit import Mesh

FPS = 24
# secondi, posizione. Il drone parte piano, sfreccia, rallenta dove c'e' da guardare
ROTTA = [(0.0, (.05, 1.42, -1.42)), (.9, (.02, 1.40, -1.18)), (1.5, (-.75, 2.0, -.35)), (1.95, (-1.25, 2.9, 2.2)), (2.6, (-.4, 3.5, 11)), (3.15, (1.6, 4.2, 18.5)), (3.7, (12, 4.4, 21.6)), (4.3, (31, 4.3, 22)), (4.95, (57, 5.2, 22)), (5.5, (80, 9.6, 21.2)),
         (6.1, (104, 9.8, 21)), (6.7, (127, 10.0, 21.6)), (7.3, (149, 9.4, 23)), (7.85, (170, 9.0, 25.5)), (8.35, (185, 8.6, 29.5)), (8.85, (192.6, 8.2, 37)), (9.45, (194.6, 8.3, 46.5)), (10.0, (194, 8.9, 57)), (10.45, (189, 9.6, 65)),
         (10.95, (174, 9.8, 69.5)), (11.45, (155, 9.2, 70.5)), (11.95, (136, 8.2, 69.6)), (12.45, (115, 7.4, 67)), (12.95, (93, 7.4, 66)), (13.4, (72, 7.6, 66)), (13.85, (52, 9.0, 66)), (14.3, (33, 10.5, 64.5)), (14.8, (15, 13, 57)), (15.35, (3.5, 17.6, 56.5)), (15.9, (-3.6, 21.1, 67.6)),
         (16.4, (-2.6, 21.5, 71.6)), (17.0, (2.4, 21.5, 71.7)), (17.55, (1.6, 21.1, 65)), (18.3, (0, 19.9, 52.5)), (19.6, (0, 19.5, 49.2))]
DUR = ROTTA[-1][0]
BUIO = 12.5         # in galleria il tramonto diventa notte


def rotta(t):
    """Catmull-Rom centripeta sui tempi."""
    K = ROTTA
    t = min(max(t, 0), DUR)
    i = max(j for j in range(len(K) - 1) if K[j][0] <= t)
    P = [K[max(0, min(len(K) - 1, i + j))] for j in (-1, 0, 1, 2)]
    h = P[2][0] - P[1][0]
    u = (t - P[1][0]) / h
    out = []
    for c in range(3):
        a, b, d, e = (p[1][c] for p in P)
        m1 = (d - a) / max(1e-3, P[2][0] - P[0][0]) * h
        m2 = (e - b) / max(1e-3, P[3][0] - P[1][0]) * h
        out.append((2 * u ** 3 - 3 * u * u + 1) * b + (u ** 3 - 2 * u * u + u) * m1 + (3 * u * u - 2 * u ** 3) * d + (u ** 3 - u * u) * m2)
    return tuple(out)


def sguardo(t):
    """Davanti a se', mescolato ai punti da guardare all'inizio e alla fine."""
    p, q = rotta(t), rotta(t + .42)
    d = [b - a for a, b in zip(p, q)]
    n = m.sqrt(sum(v * v for v in d)) + 1e-6
    av = tuple(a + v / n * 12 for a, v in zip(p, d))
    av = (av[0], av[1] - 1.3, av[2])
    k = 1 - smooth((t - .75) / .95)
    av = lerp(av, (.0, .93, .38), k)
    k = smooth((t - 14.5) / 1.2)
    lato = p[0] * (1 - smooth((t - 17.0) / .8)) * .86 * smooth((t - 15.5) / .5)
    av = lerp(av, (lato, lerp(GY + 17.1, GY + 15.4, smooth((t - 17.1) / 1.1)), GZ - .4), k)
    return av


def rollio(t):
    a, b, c = rotta(t - .22), rotta(t), rotta(t + .22)
    y1, y2 = m.atan2(b[0] - a[0], b[2] - a[2]), m.atan2(c[0] - b[0], c[2] - b[2])
    v = m.hypot(c[0] - a[0], c[2] - a[2]) / .44
    d = (y2 - y1 + m.pi) % m.tau - m.pi
    return -max(-32, min(32, m.degrees(d) * min(1, v / 14) * 1.5)) * smooth((t - 1.6) / .5) * (1 - smooth((t - 14.9) / .7))


class Volo:
    dur = DUR

    def __init__(self):
        drop(['Table', 'Cup', 'Die', 'Cartone', 'CarrettoTelo'], 0, 0, 3)
        for o in list(bpy.context.scene.objects):
            n = o.name.split('.')[0]
            if n in ('Hand', 'Forearm'):
                bpy.data.objects.remove(o)
        self.lampioni = [(o, CI @ o.location) for o in bpy.context.scene.objects if o.type == 'LIGHT']
        # due cieli: quello della sera e quello della notte
        sky('4C6FA8', 'FFA060', 1.05, sun=(24, 240), power=5.6, tint='FFA460')
        self.giorno = bpy.context.scene.world
        self.sole = next(o for o in bpy.context.scene.objects if o.name.startswith('sole'))
        sky('101A4C', '6A4A8C', 1.7)
        self.notte = bpy.context.scene.world
        neon(3.0)
        self.boss_luci = [lamp(-2, 22.6, 70.6, 420, 'FFD8B0', .6), lamp(5, 22, 71.6, 180, '7A9CFF', .6), lamp(0, 23, 81.6, 520, 'FFB860', .8), lamp(0, 9.5, 70, 520, 'FFB860', .8), lamp(-2.2, 23.2, 71.8, 260, 'FFE0C0', .6), lamp(2.4, 23.2, 71.8, 260, 'FFE0C0', .6)]
        lamp(-.9, 2.1, -1.5, 95, 'FFD4A8', .5)
        self.galleria = [lamp(x, 9.4, 66.5, 160, 'FFC070', .4) for x in range(82, 132, 8)]
        self.faro = lamp(0, 0, 0, 0, 'FFD8A8', 1.2)       # luce che segue il drone di notte
        # il banchetto sul cartone
        self.box = Prop('Cartone')
        self.top = max((CI @ (o.matrix_world @ Vector(c))).y for o, _ in self.box.parts for c in o.bound_box)
        self.cup = [Prop('Cup') for _ in range(3)]
        self.die = Prop('Die')
        self.SW, self.X, self.TRICK = trailer.Gioco.SW, (-.2, 0, .2), 5
        self.boss = Actor(0, 0, .62, 180, 'Deal', phase=.4, **AMICI[2])
        self.gente = [self.boss, Actor(1.1, 0, -.1, 300, 'Stand', phase=2, skin=2, hair=0, shade=1, top=7, style=0, face=1, pants=1), Actor(1.5, 0, .75, 262, 'Stand', phase=4, sex=1, skin=5, hair=20, shade=4, top=12, pants=6, style=8)]
        r = random.Random(41)

        def folla(posti, y=None):
            for x, z, yaw, p, v in posti:
                self.gente.append(Actor(x, suolo(x, z, 9) if y is None else y, z, yaw, p, speed=v, phase=r.random() * 9, **anyone(r)))
        folla([(-3.6, 6, 10, 'Stand', 1.1), (3.4, 9.5, 185, 'Stand', 1.1), (2.2, 14.5, 200, 'Wave', 0), (-2.6, 13.4, 160, 'Cheer', 0), (14, 27.6, 95, 'Stand', 1.2), (22, 16.6, 270, 'Stand', 1.2), (35, 27.6, 95, 'Stand', 1.2), (44, 16.6, 275, 'Wave', 0)])
        folla([(191.0, 41.5, 215, 'Cheer', 0), (197.6, 42.2, 235, 'Cheer', 0), (190.2, 46.8, 200, 'Wave', 0), (198.0, 48.6, 220, 'Cheer', 0), (192.6, 51.4, 185, 'Cheer', 0), (196.4, 52.4, 200, 'Wave', 0), (189.8, 37.0, 215, 'Cheer', 0), (196.6, 37.4, 215, 'Cheer', 0), (186.8, 43.2, 120, 'Stand', 0), (194.4, 60.6, 190, 'Cheer', 0)], 5.14)
        for i, x in enumerate((-3.0, -1.0, 1.05, 3.05)):
            self.gente.append(Actor(x, GY + 16.38, GZ - .4, 180 + (10, 4, -4, -10)[i], 'Sit', phase=i * 1.9, **ELE[i]))
        self.soci = self.gente[-4:]
        # inseguimento sul ponte, sotto il drone
        via_ = [o for o in bpy.context.scene.objects if o.name.split('.')[0].startswith(('Car', 'Bus', 'Van'))]
        for o in via_:
            p = CI @ o.location
            if 62 < p.x < 172 and 12 < p.z < 32 or 70 < p.x < 140 and 58 < p.z < 74:
                bpy.data.objects.remove(o)
        self.strada = [suolo(60 + k * 2, 20.2, 14) for k in range(58)]
        self.fuga = Prop('CarSport')
        self.volanti = [Prop('CarPolice') for _ in range(3)]
        self.lam = [(lamp(0, 0, 0, 0, 'FF1A1A', .15), lamp(0, 0, 0, 0, '1A40FF', .15)) for _ in range(3)]
        self.auto = [(Prop('CarTaxi'), 98, 64.2, 90, 13), (Prop('CarSedan'), 122, 68.0, 270, 12)]
        self.qg = [suolo(76 + k * 2, 66, 9.2) for k in range(32)]
        r = random.Random(77)
        self.pioggia = [(Prop('Note'), r.uniform(-7, 7), r.uniform(0, 9), r.uniform(-7, 4), r.uniform(1.2, 2.0), r.uniform(0, 9)) for _ in range(110)]
        # camera animata per intero: cosi' Cycles puo' calcolare la scia
        self.cam = Camera()
        o = self.cam.o
        o.rotation_mode = 'QUATERNION'
        prima = None
        for f in range(-2, round(DUR * FPS) + 4):
            t = f / FPS
            o.data.angle = m.radians(self.campo(t))
            o.location = to_blender(rotta(t))
            q = (Vector(to_blender(sguardo(t))) - o.location).to_track_quat('-Z', 'Y')
            q = (q.to_matrix() @ Matrix.Rotation(m.radians(rollio(t)), 3, 'Z')).to_quaternion()
            if prima and prima.dot(q) < 0:
                q.negate()
            prima = q.copy()
            o.rotation_quaternion = q
            o.keyframe_insert('location', frame=f + 10), o.keyframe_insert('rotation_quaternion', frame=f + 10), o.data.keyframe_insert('lens', frame=f + 10)

    cups = trailer.Gioco.cups

    @staticmethod
    def campo(t):
        """Grandangolo quando corre."""
        return lerp(62, 86, smooth((t - 1.2) / 1.2)) - 26 * smooth((t - 15.2) / 1.4)

    def y(self, x, q, x0):
        k = min(max((x - x0) / 2, 0), len(q) - 2.001)
        return lerp(q[int(k)], q[int(k) + 1], k % 1)

    def frame(self, f):
        s = bpy.context.scene
        t = f / FPS
        s.frame_set(f + 10)
        c = rotta(t)
        notte = t > BUIO
        s.world = self.notte if notte else self.giorno
        self.sole.hide_render = notte
        calo = 1 - .55 * smooth((t - 6) / 6)
        self.sole.data.energy = 5.6 * calo
        self.giorno.node_tree.nodes['Background'].inputs[1].default_value = 1.05 * (1 - .25 * smooth((t - 6) / 6))
        for o, p in self.lampioni:
            o.hide_render = m.hypot(p.x - c[0], p.z - c[2]) > 38
        for l in self.boss_luci:
            l.hide_render = t < 13.2
        for l in self.galleria:
            l.hide_render = not 10.5 < t < 14
        av = rotta(t + .3)
        self.faro.location = to_blender((av[0], av[1] + 2.2, av[2]))
        self.faro.data.energy = 1500 * smooth((t - 13.0) / .3) * (1 - .93 * smooth((t - 15.2) / .6))
        p, lift, die, act, dx = self.cups(1.05 + t * 1.15)
        for i in range(3):
            self.cup[i].set(T(p[i][0], self.top, p[i][2] * .8))
        d = dx or tuple(p[die])
        self.die.set(T(d[0], self.top + .02, d[2] * .8))
        k = smooth((t - 1.05) / .4)
        self.boss.over = {i: (-30 + 8 * m.sin(t * 11 + i * 2.5), -40, (1 - 2 * i) * -14, 0) for i in (0, 1)}
        self.boss.lean, self.boss.nod, self.boss.brow = 9 - 9 * k, 12 - 40 * k, 1.2 * k
        for a in self.gente:
            if m.hypot(a.x - c[0], a.z - c[2]) < 60:
                a.gape = .5 if a.pose in ('Cheer', 'Wave') else a.gape
                a.update(t)
        g = self.soci
        g[1].over = {0: (-150 - 9 * m.sin(t * 6), -22, 0, -10), 1: (-34, -38, 0, 0)}
        g[2].over = {0: (-34, -38, 0, 0), 1: (-150 - 9 * m.sin(t * 6), -22, 0, 10)}
        corsa = 3.9 < t < 9
        x = 97 + 19 * (t - 5.6)
        for q, dx_, z in [(self.fuga, 6, 20.2)] + list(zip(self.volanti, (-3, -9.5, -16), (21.6, 19.6, 21.4))):
            X = x + dx_ + (6 if q is self.fuga else 0)
            q.show(corsa)
            if corsa:
                q.set(T(X, self.y(X, self.strada, 60), z + .25 * m.sin(t * 3 + dx_)) @ E(0, 90 + 2.5 * m.cos(t * 3 + dx_)))
        for i, (a_, b_) in enumerate(self.lam):
            X, Z = x + (-3, -9.5, -16)[i], (21.6, 19.6, 21.4)[i]
            on = (t * 6 + i * .4) % 1 < .5
            for j, l in enumerate((a_, b_)):
                l.location = to_blender((X, self.y(X, self.strada, 60) + 1.95, Z + (.45 if j else -.45)))
                l.data.energy = 1100 if corsa and on == bool(j) else 0
        for q, x0, z, yaw, v in self.auto:
            X = x0 + (v if yaw == 90 else -v) * (t - 12.4)
            q.show(11 < t < 14 and 78 < X < 134)
            q.set(T(X, self.y(X, self.qg, 76), z) @ E(0, yaw))
        for n, x, y, z, v, ph in self.pioggia:
            n.show(t > 14)
            if t > 14:
                n.set(T(x + .4 * m.sin(t * 2 + ph), 17.2 + (y - v * t) % 9, 72.6 + z + .3 * m.cos(t * 1.7 + ph)) @ E(t * 170 + ph * 40, ph * 90, 40 * m.sin(t * 3 + ph)) @ S(1.7))


def controllo(raggio=.55):
    """Lancia raggi dalla rotta: segnala urti e passaggi troppo stretti."""
    dg = bpy.context.evaluated_depsgraph_get()
    s = bpy.context.scene
    n, stretti = int(DUR * 60), []
    for i in range(n):
        a, b = Vector(to_blender(rotta(i / 60))), Vector(to_blender(rotta((i + 1) / 60)))
        d = b - a
        if d.length > 1e-5:
            ok, p, _, _, o, _ = s.ray_cast(dg, a, d.normalized(), distance=d.length + .25)
            if ok:
                stretti.append((round(i / 60, 2), 'URTO', o.name))
                continue
        for k in range(10):
            v = Vector((m.cos(k * m.tau / 10), m.sin(k * m.tau / 10), 0)) if k < 8 else Vector((0, 0, 1 if k == 8 else -1))
            ok, p, _, _, o, _ = s.ray_cast(dg, a, v, distance=raggio)
            if ok:
                stretti.append((round(i / 60, 2), round((p - a).length, 2), o.name))
                break
    visti = {}
    for t, d, n in stretti:
        visti.setdefault((n, d == 'URTO'), []).append(t)
    for (n, u), ts in visti.items():
        print('CONTROLLO', 'URTO ' if u else 'stretto', n, ts[0], '-', ts[-1], len(ts))
    print('CONTROLLO finito', len(stretti))


if __name__ == '__main__':
    blend, out = sys.argv[1:3]
    random.seed(1)
    bpy.ops.wm.open_mainfile(filepath=blend)
    v = Volo()
    if out == 'controllo':
        v.frame(200)
        bpy.context.view_layer.update()
        controllo()
        sys.exit()
    part, parts = map(int, (sys.argv[3] if len(sys.argv) > 3 else '0/1').split('/'))
    wide, samples = int(sys.argv[4]) if len(sys.argv) > 4 else 720, int(sys.argv[5]) if len(sys.argv) > 5 else 4
    only = [int(q) for q in sys.argv[6].split(',')] if len(sys.argv) > 6 else None
    out = pathlib.Path(out)
    out.mkdir(parents=True, exist_ok=True)
    engine((wide, wide * 16 // 9), samples, threads=2)
    s = bpy.context.scene
    s.render.use_motion_blur, s.render.motion_blur_shutter = True, .42
    for f in only or range(part, round(DUR * FPS), parts):
        path = out / f'{f:04d}.jpg'
        if path.exists():
            continue
        v.frame(f)
        # a tutta velocita' la scia copre il dettaglio: li' bastano meno pixel
        s.render.resolution_percentage = 100 if f < 30 or f > 366 else 82
        s.render.filepath = str(path)
        bpy.ops.render.render(write_still=True)
