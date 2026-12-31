"""Immagine profilo: il ragazzino coi bicchieri davanti al sole a tre cerchi.  python profilo.py a|b|c|d uscita.png [lato]"""
from gente import *
from PIL import Image, ImageDraw, ImageFilter
IO = dict(hair=0, top=14, pants=1, style=0, tone=1, shoe=0, size=2)
quale, uscita = sys.argv[1], pathlib.Path(sys.argv[2])
lato = int(sys.argv[3]) if len(sys.argv) > 3 else 540
for o in list(bpy.context.scene.objects):
    bpy.data.objects.remove(o)
sky('FFE0B8', 'C87850', .55)
lamp(-1.3, 2.3, -1.9, 95, 'FFF0D8', .5), lamp(1.7, 1.5, -1.0, 40, 'FF9A60', .5), lamp(-1.2, 2.0, 1.5, 150, 'FFD060', .25), lamp(1.3, 2.0, 1.5, 150, 'FF6A90', .25)
k = Omino(0, 0, 0, 180, 'Stand', chi=dict(IO, hair=2) if quale in 'cd' else IO, phase=1.1)
c = Camera()
if quale == 'a':            # mescola i tre bicchieri, sguardo in camera
    k.over = {0: (-52, -62, 20, -4), 1: (-52, -62, -20, 4)}
    k.nod, k.brow, k.turn = 5, .7, -4
    for i, (x, z) in enumerate(((-.21, -.52), (0, -.58), (.21, -.52))):
        Prop('Cup').set(T(x, .86, z) @ S(1.25))
    c.look((.10, 1.36, -2.3), (0, 1.14, 0), 25)
elif quale == 'b':          # alza un bicchiere e mostra il dado
    k.over = {1: (-62, -96, -26, 4), 0: (-44, -84, 26, -2)}
    k.nod, k.brow, k.turn = 3, 1.0, 6
    k.update(0)
    for lato_, nome, su in (('elbow1', 'Cup', 0), ('elbow0', 'Die', 0)):
        p = k.bones[lato_] @ Vector((0, -.30, .05))
        Prop(nome).set(T(p.x, p.y + (.0 if nome == 'Cup' else .03), p.z - .03) @ E(0, 25, 12 if nome == 'Cup' else 20) @ S(1.7 if nome == 'Cup' else 3.2))
    c.look((.0, 1.30, -2.3), (0, 1.17, 0), 25)
else:                       # il bicchiere per cappello
    k.nod, k.brow, k.turn = 1, .9, 14
    k.update(0)
    h = k.bones['head']
    Prop('Cup').set(h @ T(-.005, .385, .012) @ E(3, 0, 8) @ S(2.55))
    lamp(-.7, 1.6, -1.8, 42, 'FFF4E4', .4)
    c.look((.0, 1.36, -2.3), (.0, 1.415, 0), 24.5)
k.update(0)
engine((lato, lato), 48 if lato > 700 else 20, threads=2 if lato < 700 else 4, exposure=.35)
r = bpy.context.scene.render
r.film_transparent, r.image_settings.file_format, r.image_settings.color_mode = True, 'PNG', 'RGBA'
tmp = uscita.with_name('_' + uscita.stem + '.png')
r.filepath = str(tmp)
bpy.ops.render.render(write_still=True)
n = lato * 2
CALDO = (74, 20, 40), (142, 34, 44), (214, 92, 38), (240, 168, 48), (255, 214, 110)
FREDDO = (14, 58, 66), (20, 84, 92), (32, 118, 122), (72, 160, 154), (240, 226, 190)
TINTE = FREDDO if quale == 'd' else CALDO
bg = Image.new('RGB', (n, n), TINTE[0])
d = ImageDraw.Draw(bg)
for q, col in zip((1.0, .82, .64, .46), TINTE[1:]):
    R = n * q / 2
    d.ellipse((n / 2 - R, n / 2 - R, n / 2 + R, n / 2 + R), fill=col)
bg = bg.resize((lato, lato), Image.LANCZOS)
im = Image.open(tmp).convert('RGBA')
al = im.split()[3]
bordo = al.filter(ImageFilter.MaxFilter(max(3, int(lato * .011) | 1))).filter(ImageFilter.GaussianBlur(lato / 900))
om = Image.new('L', (lato, lato), 0)
om.paste(bordo, (0, int(lato * .02)))
bg.paste((40, 10, 24), (0, 0), om.filter(ImageFilter.GaussianBlur(lato * .02)).point(lambda v: int(v * .5)))
bg.paste((30, 14, 22), (0, 0), bordo)
bg.paste(im, (0, 0), im)
bg.save(uscita)
tmp.unlink()
