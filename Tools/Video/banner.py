"""Banner per i profili (3:1): la banda di HUSTLE davanti ai cerchi.  python banner.py uscita.png [larghezza]
Il centro resta leggibile anche se il sito taglia sopra e sotto; in basso a sinistra c'e' posto per la foto."""
from gente import *
from montaggio import cartello, incolla, GIALLO, BIANCO
from PIL import Image, ImageDraw, ImageFilter
uscita = pathlib.Path(sys.argv[1])
w = int(sys.argv[2]) if len(sys.argv) > 2 else 960
h = w // 3
for o in list(bpy.context.scene.objects):
    bpy.data.objects.remove(o)
sky('FFE0B8', 'C87850', .55)
lamp(-2, 2.8, -3.2, 330, 'FFF0D8', .6), lamp(2.4, 2.4, -3.0, 260, 'FFE4C8', .6), lamp(0, 3, 2.4, 420, 'FFC060', .4)
for i, (x, z, chi, posa) in enumerate(((.30, .0, 'rosa', 'Cross'), (.84, .3, 'gino', 'Wave'), (1.38, .3, 'tano', 'Cross'), (1.94, .0, 'barone', 'Stand'), (2.52, .3, 'nives', 'Stand'), (3.02, .0, 'ottavio', 'Stand'))):
    a = Omino(x, 0, z, 180 + (1.7 - x) * 5, posa, chi=chi, phase=i * 1.7)
    a.brow = (0, .8, 0, -.4, 0, .8, 0)[i]
    a.update(0)
c = Camera()
c.look((.1, 1.38, -6.2), (.1, 1.18, 0), 21)
c.o.data.sensor_fit = 'VERTICAL'
engine((w, h), 32, threads=4, exposure=.35)
r = bpy.context.scene.render
r.film_transparent, r.image_settings.file_format, r.image_settings.color_mode = True, 'PNG', 'RGBA'
tmp = uscita.with_name('_' + uscita.stem + '.png')
r.filepath = str(tmp)
bpy.ops.render.render(write_still=True)
bg = Image.new('RGB', (w * 2, h * 2), (14, 58, 66))
d = ImageDraw.Draw(bg)
cx, cy = w * 1.36, h * 1.05
for q, col in ((2.5, (17, 70, 78)), (1.95, (20, 84, 92)), (1.45, (32, 118, 122)), (1.0, (72, 160, 154)), (.6, (240, 226, 190))):
    d.ellipse((cx - h * q, cy - h * q, cx + h * q, cy + h * q), fill=col)
bg = bg.resize((w, h), Image.LANCZOS)
im = Image.open(tmp).convert('RGBA')
b = im.split()[3].filter(ImageFilter.MaxFilter(max(3, int(w * .003) | 1))).filter(ImageFilter.GaussianBlur(w / 1900))
bg.paste((10, 30, 36), (0, 0), b.filter(ImageFilter.GaussianBlur(w * .008)).point(lambda v: int(v * .5)))
bg.paste((30, 14, 22), (0, 0), b), bg.paste(im, (0, 0), im)
k = w / 1920
incolla(bg, cartello([('HUSTLE', GIALLO)], 172, False), 440 * k, 262 * k, k)
incolla(bg, cartello([('1-4 PLAYER CO-OP  |  SOON ON PC', BIANCO)], 40, False), 440 * k, 384 * k, k)
bg.save(uscita)
tmp.unlink()
