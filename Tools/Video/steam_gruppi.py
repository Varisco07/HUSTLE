"""Gruppi di personaggi su fondo trasparente per le immagini Steam.  python steam_gruppi.py duo|banda|testa uscita.png larghezza altezza [campioni]"""
from amici_scene import *
quale, uscita, w, h = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4])
togli()
sky('FFDDB0', 'B86A50', .55)
lamp(-2.2, 3.2, -3.4, 420, 'FFF0D8', .6), lamp(2.6, 2.6, -3.0, 260, 'FFD0A0', .6), lamp(0, 3.6, 2.6, 620, 'FF9040', .5)
c, tutti = Camera(), []


def chi(x, z, k, yaw=180, y=0, posa='Stand', over=None, **q):
    a = Omino(x, y, z, yaw, posa, chi=k, phase=x * 2 + 1)
    a.over = over or {}
    for n, v in q.items():
        setattr(a, n, v)
    a.update(0)
    tutti.append(a)
    return a


def tavolo(z=-.45):
    b = Prop('Cartone')
    b.set(T(0, 0, z))
    bpy.context.view_layer.update()
    top = suolo(0, z, 1.6)
    for i in range(3):
        su = .20 if i == 1 else 0
        Prop('Bicchiere').set(T((i - 1) * .27, top + su, z - .02) @ E(-18 if su else 0, 0, 8 if su else 0) @ _sc(1.75))
    Prop('PallinaRossa').set(T(0, top, z - .05) @ _sc(1.7))


from troupe import S as _sc
MANI = {0: (-44, -38, 12, 0), 1: (-58, -44, -20, 0)}
if quale == 'testa':
    chi(0, 0, IO, turn=10, nod=2, brow=.8)
    c.look((0, 1.30, -2.1), (0, 1.24, 0), 24)
else:
    tavolo()
    chi(0, .18, IO, over=MANI, nod=2, brow=.7)
    chi(.0, 1.55, 'barone', y=.72, over={0: (-36, -84, -58, -14), 1: (-36, -84, 58, 14)}, nod=10, brow=-.6)
    if quale == 'duo':
        chi(-.78, .75, 'bruni', yaw=168, posa='Cross', turn=-14, brow=-.6)
        chi(.80, .75, LEO, yaw=196, turn=14, brow=1.0, over={1: (-120, -50, 0, 14)})
        c.look((.0, 1.42, -5.4), (0, 1.40, 0), 23.5)
    else:
        chi(-.80, .50, MAX, yaw=168, posa='Cross', turn=-8), chi(.80, .50, ZOE, yaw=194, posa='Cross', turn=8)
        chi(-1.50, .30, LEO, yaw=160, turn=-14, brow=1.0, over={1: (-76, -70, -10, 8)}), chi(1.50, .30, 'bruni', yaw=200, posa='Cross', turn=14, brow=-.6)
        chi(-1.15, 1.25, 'tano', y=.34, yaw=172, posa='Cross'), chi(1.18, 1.25, 'nives', y=.34, yaw=190)
        chi(-2.18, .55, 'gino', yaw=155, posa='Wave'), chi(2.18, .55, 'rosa', yaw=205, posa='Cross')
        chi(-1.95, 1.35, 'croupiera', y=.28, yaw=165), chi(1.98, 1.35, 'poliziotto', y=.28, yaw=197, posa='Cross')
        chi(2.82, .75, 'ottavio', yaw=212), chi(-2.82, .75, 'socio_lungo' if False else 'palo', yaw=150)
        c.look((0, 1.5, -7.6), (0, 1.22, 0), 20.5)
c.o.data.sensor_fit = 'VERTICAL'
engine((w, h), int(sys.argv[5]) if len(sys.argv) > 5 else 24, threads=2, exposure=.4)
r = bpy.context.scene.render
r.film_transparent, r.image_settings.file_format, r.image_settings.color_mode = True, 'PNG', 'RGBA'
r.filepath = uscita
bpy.ops.render.render(write_still=True)
