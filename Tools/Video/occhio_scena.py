"""Tre bicchieri onesti in primo piano, cinque cose che cambiano intorno.

python occhio_scena.py citta.blend cartella larghezza campioni (inizio:fine:passo | f,f,f)
"""
from zio_scene import *
from occhio import MESCOLA, SCAMBI
TO = json.loads((pathlib.Path(__file__).parent / 'Voce/occhio/tempi.json').read_text())
M0, M1, SU, FINE = TO['mescola'], TO['ferma'], TO['alza'], TO['fine']
PASSO = .245
# quando cambia ogni cosa: cappello, felpa, passante, furgone; il cielo scivola per tutto il tempo
CAPPELLO, PASSANTE, FELPA, FURGONE = (M0 + q for q in (.75, 1.55, 2.4, 3.2))


def nascondi(a, via):
    if via:
        for o, *_ in a.pieces:
            o.hide_render = True


class Occhio(Z):
    fov = 40
    cam_ = ((0, 1.80, -2.05), (0, 1.13, .55))

    def prepara(self):
        sky(**GIORNO)
        neon()
        sgombra()
        libera(0, 9, 11, *AUTO)
        b = Prop('Cartone')
        self.top = max((CI @ (o.matrix_world @ Vector(c))).y for o, _ in b.parts for c in o.bound_box)
        self.cup, self.die = [Prop('Cup') for _ in range(3)], Prop('Die')
        self.luce = lamp(-.9, 2.4, -1.7, 55, 'FFF0D8', .5)
        self.k = [Omino(0, 0, .62, 180, 'Deal', chi=dict(IO, **q), phase=1.1) for q in ({}, dict(hair=7, tone=3), dict(hair=7, tone=3, top=3))]
        r = random.Random(4)
        self.p = [Omino(-.74, 0, 2.0, 172, 'Stand', chi=caso(r, sex=1, style=7, neck=6, size=2), phase=5), Omino(-.74, 0, 2.0, 172, 'Stand', chi='barone', phase=5)]
        prima = set(bpy.context.scene.objects)
        furgone(1.45, 8.6, 282)
        self.f = [o for o in bpy.context.scene.objects if o not in prima]
        w = bpy.context.scene.world.node_tree.nodes
        self.ramp = next(n for n in w if n.type == 'VALTORGB').color_ramp
        self.sole = next(o for o in bpy.context.scene.objects if o.name.startswith('sole'))
        self.m0 = self.sole.data.energy
        self.gente = []

    def anima(self, t):
        # cielo: da mezzogiorno al tramonto
        k = smooth((t - M0) / (M1 - M0))
        for e, a, b in ((0, 'FBE9C8', 'FF9A5C'), (1, '3F93E6', '5A4AA0')):
            ca, cb = surfaces.linear(a), surfaces.linear(b)
            self.ramp.elements[e].color = (*[lerp(ca[i], cb[i], k) for i in range(3)], 1)
        ca, cb = surfaces.linear('FFE8C4'), surfaces.linear('FF9858')
        self.sole.data.color = [lerp(ca[i], cb[i], k) for i in range(3)]
        self.sole.data.energy = lerp(self.m0, self.m0 * .62, k)
        # bicchieri
        pos, su, acc = [0, 1, 2], [0, 0, 0], M0
        xy = [((i - 1) * PASSO, 0.) for i in pos]
        slot = [0, 1, 2]                               # quale bicchiere sta in ogni posto
        for d, (i, j) in zip(MESCOLA, SCAMBI):
            if t >= acc + d:
                slot[i], slot[j] = slot[j], slot[i]
            elif t >= acc:
                u = smooth((t - acc) / d)
                a, b = slot[i], slot[j]
                xa, xb = (i - 1) * PASSO, (j - 1) * PASSO
                z = .13 * m.sin(u * m.pi) * (1.25 if j - i == 2 else 1)
                xy[a], xy[b] = (lerp(xa, xb, u), z), (lerp(xb, xa, u), -z)
                for q, c in enumerate(slot):
                    if c not in (a, b):
                        xy[c] = ((q - 1) * PASSO, 0)
                break
            acc += d
        else:
            pass
        if not (M0 <= t < M1):
            for q, c in enumerate(slot):
                xy[c] = ((q - 1) * PASSO, 0)
        giu = 1 - smooth((t - (M0 - .42)) / .30)
        su[1] = max(giu, smooth((t - SU) / .16))
        for i in range(3):
            self.cup[i].set(T(xy[i][0], self.top + .21 * su[i], xy[i][1] + .06 * su[i]) @ E(-22 * su[i]))
        self.die.set(T(xy[1][0], self.top + .028, xy[1][1]) @ E(0, 25) @ S(1.35))
        # chi mescola
        att = 0 if t < CAPPELLO else 1 if t < FELPA else 2
        mv = 1 if M0 <= t < M1 else 0
        for i, a in enumerate(self.k):
            a.over = {q: (-34 + 11 * mv * m.sin(t * 14 + q * 2.5), -40, (1 - 2 * q) * -13, 0) for q in (0, 1)}
            fermo = smooth((t - M1) / .2)
            a.lean, a.nod = 5 - 5 * fermo, 9 - 9 * fermo
            a.brow = 1.2 * smooth((t - TO['battute'][4]['t']) / .2)
            a.turn = 7 * m.sin(t * 5) * mv
            a.update(t)
            nascondi(a, i != att)
        for i, a in enumerate(self.p):
            a.update(t)
            nascondi(a, i != (t >= PASSANTE))
        for o in self.f:
            o.hide_render = t < FURGONE


if __name__ == '__main__':
    blend, out, wide, samples, quali = sys.argv[1], pathlib.Path(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]), sys.argv[5]
    out.mkdir(parents=True, exist_ok=True)
    tot = int(FINE * FPS) + 1
    ff = range(*(int(a) for a in quali.split(':')[:1]), tot, int(quali.split(':')[2])) if ':' in quali else [int(float(q) * FPS) for q in quali.split(',')]
    random.seed(1)
    bpy.ops.wm.open_mainfile(filepath=blend)
    s = Occhio(FINE)
    engine((wide, wide * 16 // 9), samples, threads=2, exposure=.5)
    for f in ff:
        path = out / f'{f:04d}.jpg'
        if not path.exists():
            s.frame(f)
            bpy.context.scene.render.filepath = str(path)
            bpy.ops.render.render(write_still=True)
