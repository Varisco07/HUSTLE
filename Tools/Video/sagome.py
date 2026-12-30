"""Sagome trasparenti per il video a ritmo: personaggi che ballano (8 fasi per battito), oggetti e mano.

python sagome.py cartella parte/parti
"""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from trailer import *

BALLI = {
    'rosso': (AMICI[0], 'su'), 'gialla': (AMICI[1], 'onda'), 'cilindro': (AMICI[2], 'su'), 'viola': (AMICI[3], 'onda'),
    'rosa': (dict(sex=1, skin=2, hair=4, shade=3, top=12, pants=2, style=5, extra=1, shoe=1), 'onda'), 'gino': (dict(skin=0, hair=11, shade=1, top=5, pants=2, style=7, face=1, shoe=1), 'su'),
    'dj': (dict(skin=5, hair=13, shade=0, top=4, style=0, extra=2), 'onda'), 'nives': (dict(sex=1, skin=4, hair=3, shade=0, top=0, pants=0, style=12, shoe=2), 'su'),
    'barone': (dict(skin=0, hair=7, shade=1, top=13, pants=4, style=2, face=1, shoe=1), 'onda'), 'agente': (dict(sex=1, skin=3, hair=22, shade=1, top=9, pants=6, style=15, shoe=2), 'corsa'),
    'agente2': (dict(skin=1, hair=22, shade=1, top=9, pants=6, style=17, shoe=2, face=1), 'corsa'), 'cliente': (dict(skin=2, hair=0, shade=1, top=7, style=0, face=1, pants=1), 'su')}
COSE = ['Barrel', 'Crates', 'Stove', 'Lamp1', 'TrashCan', 'CafeSet', 'Washer', 'ClothesRack', 'SlotMachine', 'Jukebox', 'PokerTable', 'Safe', 'CarPolice', 'Palm', 'Statue', 'FortuneWheel', 'CarSport', 'PhoneBox']


def pulisci():
    for o in list(bpy.context.scene.objects):
        bpy.data.objects.remove(o)


def set_luci():
    sky('AAB4D0', '8890B0', .7)
    lamp(-1.8, 3.2, -2.6, 260, 'FFF0D8', .6), lamp(2.0, 2.4, -2.0, 90, 'B8C8FF', .6), lamp(.6, 3.0, 2.2, 260, 'FFE0A0', .4)


def scatta(path, size, samples=10):
    engine(size, samples)
    s = bpy.context.scene
    s.render.film_transparent = True
    s.render.image_settings.file_format = 'PNG'
    s.render.image_settings.color_mode = 'RGBA'
    s.render.filepath = str(path)
    bpy.ops.render.render(write_still=True)


def main():
    out = pathlib.Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    k, n = map(int, sys.argv[2].split('/'))
    jobs = [('p', x) for x in BALLI] + [('c', x) for x in COSE] + [('m', 'mano')]
    for kind, name in jobs[k::n]:
        pulisci(), set_luci()
        cam = Camera()
        if kind == 'p':
            look, ballo = BALLI[name]
            a = Actor(0, 0, 0, 180, phase=.4, **look)
            for f in range(8):
                u = f / 8
                w = m.sin(m.tau * u)
                a.hop, a.lean, a.turn, a.nod, a.gape, a.brow = .13 * abs(m.sin(m.pi * u)), 0, 14 * w, 5 * abs(w), .7, .6
                a.yaw = 180 + 9 * w
                if ballo == 'su':
                    a.over = {0: (-158 + 16 * w, -20, 0, -12), 1: (-158 - 16 * w, -20, 0, 12)}
                elif ballo == 'onda':
                    a.over = {0: (-150 if w > 0 else -40, -28 - 30 * abs(w), 0, -20), 1: (-150 if w <= 0 else -40, -28 - 30 * abs(w), 0, 20)}
                else:
                    a.speed, a.phase, a.over, a.hop, a.yaw = 3.0, m.tau * u, {}, .05 * abs(w), 180
                    a.brow, a.gape = -.4, .5
                a.update(0)
                cam.look((0, 1.35, -7), (0, 1.12, 0), 21.5)
                scatta(out / f'{name}_{f}.png', (400, 480), 8)
        elif kind == 'c':
            p = Prop(name)
            pts = [(CI @ (o.matrix_world @ Vector(c))) for o, _ in p.parts for c in o.bound_box]
            lo, hi = [min(q[i] for q in pts) for i in range(3)], [max(q[i] for q in pts) for i in range(3)]
            car = name.startswith('Car')
            p.set(E(0, 152 if car else 0))
            h = max(hi[1], (hi[0] - lo[0]) * 1.0, (hi[2] - lo[2]) * .92 if car else 0)
            cam.look((0, h * .75, -8 * max(1, h / 2)), (0, hi[1] / 2, 0), 2 * m.degrees(m.atan(h * .60 / (8 * max(1, h / 2)))))
            scatta(out / f'{name}.png', (520, 520), 12)
        else:
            # mano sinistra vista dal giocatore, palmo sul tavolo
            h, fo = Prop('Hand', own=True), Prop('Forearm')
            for o, _ in h.parts:
                if o.data.shape_keys:
                    for q in o.data.shape_keys.key_blocks:
                        if q.name == 'Rest':
                            q.value = 1
            h.set(E(6, 6) @ S(-1.12, 1.12, 1.12))
            fo.set(E(-4, 4) @ S(1.12, 1.12, 1.9))
            lamp(-.3, .9, .3, 9, 'FFF0D8', .2)
            cam.look((0, .85, -.42), (0, 0, -.02), 44)
            scatta(out / 'mano.png', (1240, 1520), 32)


if __name__ == "__main__":
    main()
