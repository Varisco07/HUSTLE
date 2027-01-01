"""Sedici stampe da appendere nei locali e nella grotta: stessi inchiostri delle tavole. Uscita: city/etichette/manifesti.webp (4 x 4).
I personaggi sono i ritratti di singoli.py (s_*.png); gli oggetti sono le miniature del gioco."""
import math, random, os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageChops
S = '/tmp/claude-0/s/551829093411/scratchpad/'; R = '/home/user/HUSTLE/Assets/Resources/'
W, H, K = 768, 1024, 2
INK, CREAM, GOLD, ORANGE, WINE = (27, 18, 21), (246, 232, 204), (236, 176, 58), (214, 104, 42), (150, 40, 38)
F = lambda n, s: ImageFont.truetype(R + n + '.ttf', int(s * K))


def fit(d, t, font, size, wide):
    while d.textlength(t, font=F(font, size)) > wide * K: size -= 2
    return size


def say(d, t, x, y, size, fill, font='Locandina', wide=700, shade=INK, off=5):
    size = fit(d, t, font, size, wide); f = F(font, size)
    if shade:
        for i in range(off * K, 0, -1): d.text((x * K + i, y * K + i), t, font=f, fill=shade, anchor='mm')
    d.text((x * K, y * K), t, font=f, fill=fill, anchor='mm')


def rays(d, cx, cy, a, n=18):
    for i in range(n):
        u = (i * 2 + .5) * math.pi / n; v = u + math.pi / n; L = 2200 * K
        d.polygon([(cx * K, cy * K), (cx * K + L * math.cos(u), cy * K + L * math.sin(u)), (cx * K + L * math.cos(v), cy * K + L * math.sin(v))], fill=a)


def sun(d, cx, cy, r, tones):
    for k, c in enumerate(tones): q = r * (1 - k * .15); d.ellipse(((cx - q) * K, (cy - q) * K, (cx + q) * K, (cy + q) * K), fill=c)


def town(d, base, lo, hi, col, win, seed):
    q = random.Random(seed); x = -20
    while x < W:
        w, h = q.randint(54, 110), q.randint(lo, hi); y = base - h; d.rectangle((x * K, y * K, (x + w) * K, H * K), fill=col)
        if q.random() < .5: d.polygon([((x - 6) * K, y * K), ((x + w / 2) * K, (y - w * .34) * K), ((x + w + 6) * K, y * K)], fill=col)
        else: d.rectangle(((x + w * .68) * K, (y - 22) * K, (x + w * .8) * K, y * K), fill=col)
        for j in range(int(h / 34)):
            for i in range(int(w / 24)):
                if q.random() < .45: d.rounded_rectangle(((x + 9 + i * 24) * K, (y + 12 + j * 34) * K, (x + 19 + i * 24) * K, (y + 29 + j * 34) * K), 3 * K, fill=win)
        x += w + q.randint(-3, 6)


def stick(im, src, cx, foot, tall, shade=(110, 34, 38), crop=True):
    """Figura col contorno d'inchiostro e l'ombra fuori registro."""
    g = Image.open(src).convert('RGBA')
    if crop: g = g.crop(g.getchannel('A').point(lambda v: 255 if v > 40 else 0).getbbox())
    k = tall * K / g.height; g = g.resize((max(1, int(g.width * k)), int(g.height * k)), Image.LANCZOS); x, y = int(cx * K - g.width / 2), int(foot * K - g.height); a = Image.new('L', im.size, 0); a.paste(g.getchannel('A'), (x, y))
    line = a.point(lambda v: 255 if v > 90 else 0).filter(ImageFilter.MaxFilter(13)).filter(ImageFilter.GaussianBlur(1.5)); im.paste(shade, (0, 0), ImageChops.offset(line, 9 * K, 7 * K)); im.paste(INK, (0, 0), line)
    q = np.asarray(g.convert('RGB'), float); q = (q - 128) * 1.12 + 132; q = q * .62 + np.round(q / 16) * 16 * .38; b = Image.fromarray(q.clip(0, 255).astype('uint8')); im.paste(b, (x, y), g.getchannel('A'))


def print_(im, seed, sepia=False):
    """Carta: retino nelle ombre, grana fine, angoli consumati."""
    im = im.resize((W, H), Image.LANCZOS); A = np.asarray(im, float); rr = np.random.default_rng(seed); yy, xx = np.mgrid[0:H, 0:W]
    blot = np.asarray(Image.fromarray((rr.random((12, 9)) * 255).astype('uint8')).resize((W, H), Image.BICUBIC), float) / 255; A *= (.93 + .13 * blot)[..., None]
    L = A.mean(2); A -= ((((xx + yy) % 8 - 3.5) ** 2 + ((xx - yy) % 8 - 3.5) ** 2 < 9 * np.clip(1.0 - L / 150, 0, 1)) * 9)[..., None]
    if sepia: L = A.mean(2, keepdims=True); A = (L - 120) * .92 + 132; A = A * np.array((1.08, .93, .72))
    return Image.fromarray(A.clip(0, 255).astype('uint8'))


def board(bg): im = Image.new('RGB', (W * K, H * K), bg); return im, ImageDraw.Draw(im)


def frame(d, c, q=22, t=5): d.rectangle((q * K, q * K, (W - q) * K, (H - q) * K), outline=c, width=t * K)


P = lambda n: S + f's_{n}.png'; I = lambda n: R + f'City/Icons/{n}.png'


def stella():
    im, d = board((38, 36, 76)); rays(d, 500, 330, (50, 48, 96)); d.ellipse((330 * K, 160 * K, 670 * K, 500 * K), fill=(246, 234, 202)); town(d, 780, 90, 260, (22, 19, 42), (246, 200, 104), 3)
    d.rectangle((0, 800 * K, W * K, H * K), fill=(18, 15, 32)); stick(im, P('zio'), 500, 840, 560); d = ImageDraw.Draw(im); say(d, 'CINEMA STELLA', W / 2, 74, 50, GOLD); say(d, 'LO ZIO CHE', W / 2, 872, 92, CREAM); say(d, 'VISSE DUE VOLTE', W / 2, 950, 80, CREAM); return im


def pugni():
    im, d = board((166, 40, 34)); rays(d, 384, 520, (186, 58, 42)); sun(d, 384, 500, 300, (WINE, ORANGE, GOLD)); stick(im, P('tano'), 384, 850, 640); d = ImageDraw.Draw(im)
    d.rectangle((0, 800 * K, W * K, 905 * K), fill=INK); say(d, 'PUGILATO', W / 2, 92, 150, CREAM); say(d, 'TANO IL PUNTUALE', W / 2, 852, 78, GOLD); say(d, 'contro chi capita', W / 2, 950, 48, CREAM, 'VoceForte', off=3); return im


def riva():
    im, d = board((238, 138, 78)); rays(d, 384, 470, (246, 160, 92)); sun(d, 384, 430, 210, (WINE, (214, 84, 52), (240, 128, 62), (250, 190, 90))); town(d, 620, 50, 170, (92, 42, 64), (250, 200, 112), 12); d.rectangle((0, 620 * K, W * K, H * K), fill=(38, 92, 104))
    q = random.Random(2)
    for _ in range(150): x, y = q.randint(-20, W), q.randint(630, 850); l = q.randint(14, 90); d.rounded_rectangle((x * K, y * K, (x + l) * K, (y + 4) * K), 2 * K, fill=q.choice(((250, 176, 92), (66, 128, 136), (66, 128, 136), (226, 120, 72))))
    arc = lambda u, o=0: (((-40 + 850 * u)) * K, (600 + o - 330 * 4 * u * (1 - u)) * K)
    for i in range(1, 20): a = arc(i / 20); d.line((a[0], a[1], a[0], 600 * K), fill=(150, 32, 34), width=5 * K)
    d.line([arc(i / 60) for i in range(61)], fill=(190, 44, 38), width=22 * K, joint='curve'); d.rectangle((0, 592 * K, W * K, 616 * K), fill=(190, 44, 38)); d.rectangle((0, 846 * K, W * K, H * K), fill=(30, 52, 62)); say(d, "RIVA D'ORO", W / 2, 912, 128, CREAM); say(d, 'dove i soldi vanno in vacanza', W / 2, 984, 36, GOLD, 'VoceForte', off=2); return im


def borgo():
    im, d = board((246, 176, 100)); rays(d, 384, 560, (252, 198, 120)); town(d, 720, 90, 250, (168, 78, 66), (252, 210, 130), 5); town(d, 780, 60, 180, (110, 48, 54), (252, 214, 130), 8); d.rectangle((0, 780 * K, W * K, H * K), fill=(50, 27, 35)); r = random.Random(6)
    for g, c in ((1., (78, 42, 48)), (1.13, (50, 27, 35)), (1.28, (30, 17, 24))):
        m = Image.new('L', im.size, 0); ImageDraw.Draw(m).polygon([((384 + 330 * g * (1 + r.uniform(-.05, .05)) * math.cos(a)) * K, (500 + 420 * g * (1 + r.uniform(-.05, .05)) * math.sin(a)) * K) for a in [i * math.tau / 36 for i in range(36)]], fill=255); im.paste(c, (0, 0), ImageChops.invert(m))
    d = ImageDraw.Draw(im); d.rectangle((0, 826 * K, W * K, H * K), fill=(30, 17, 24)); say(d, 'BORGO GROTTA', W / 2, 900, 110, CREAM); say(d, 'si parte sempre dal fondo', W / 2, 974, 38, GOLD, 'VoceForte', off=2); return im


def royal():
    im, d = board((58, 26, 72)); rays(d, 384, 420, (76, 36, 92)); sun(d, 384, 430, 320, ((120, 30, 52), (154, 40, 54), GOLD)); stick(im, P('barone'), 384, 900, 780); d = ImageDraw.Draw(im); d.rectangle((0, 842 * K, W * K, H * K), fill=INK); say(d, 'CASINÒ ROYAL', W / 2, 902, 104, GOLD); say(d, 'Si accomodi. Il conto arriva dopo.', W / 2, 976, 38, CREAM, 'VoceForte', off=2)
    for i in range(26): d.ellipse(((18 + i * 29) * K, 838 * K, (28 + i * 29) * K, 848 * K), fill=(255, 226, 150))
    return im


def nives():
    im, d = board((34, 100, 98)); rays(d, 384, 430, (44, 118, 114)); sun(d, 384, 410, 270, (WINE, ORANGE, GOLD, CREAM)); stick(im, P('nives'), 384, 870, 690); d = ImageDraw.Draw(im); d.rectangle((0, 806 * K, W * K, H * K), fill=(16, 42, 44)); say(d, 'NIVES', W / 2, 872, 132, CREAM); say(d, 'LA MANO PIÙ VELOCE DELLA COSTA', W / 2, 966, 46, GOLD); return im


def caffe():
    im, d = board((96, 44, 28)); rays(d, 384, 560, (116, 56, 34)); sun(d, 384, 530, 300, (ORANGE, GOLD, CREAM)); stick(im, I('coffee'), 384, 800, 560); d = ImageDraw.Draw(im); say(d, 'TOSTO', W / 2, 130, 210, CREAM); say(d, 'IL CAFFÈ CHE TI TIENE SVEGLIO', W / 2, 880, 54, GOLD); say(d, 'anche quando preferiresti di no', W / 2, 948, 36, CREAM, 'VoceForte', off=2); return im


def festa():
    im, d = board((28, 30, 74)); town(d, 800, 60, 200, (16, 16, 40), (246, 200, 104), 15); r = random.Random(9)
    for cx, cy, c in ((170, 250, GOLD), (600, 200, (238, 86, 76)), (400, 330, (92, 214, 220)), (640, 440, (110, 226, 140)), (120, 470, (240, 110, 160))):
        for k in range(22):
            a = k * math.tau / 22; L = 92 if k % 2 else 66; d.line(((cx + 20 * math.cos(a)) * K, (cy + 20 * math.sin(a)) * K, (cx + L * math.cos(a)) * K, (cy + L * math.sin(a)) * K), fill=c, width=5 * K); d.ellipse(((cx + L * math.cos(a) - 6) * K, (cy + L * math.sin(a) - 6) * K, (cx + L * math.cos(a) + 6) * K, (cy + L * math.sin(a) + 6) * K), fill=c)
    stick(im, P('tuok'), 384, 860, 600); d = ImageDraw.Draw(im); d.rectangle((0, 816 * K, W * K, H * K), fill=WINE); say(d, 'SI BALLA', W / 2, 92, 140, CREAM); say(d, 'ALLA ROTONDA', W / 2, 880, 110, GOLD); say(d, 'banda, tombola e fuochi alle 23', W / 2, 966, 38, CREAM, 'VoceForte', off=2); return im


def tombola():
    im, d = board((244, 226, 186))
    for i in range(6):
        for j in range(8):
            x, y = i * 128, 150 + j * 82; d.rectangle((x * K, y * K, (x + 126) * K, (y + 80) * K), fill=((236, 176, 58), (222, 96, 62), (250, 240, 214))[(i * 2 + j * 5) % 3]); say(d, str((i * 17 + j * 29) % 90 + 1), x + 63, y + 40, 44, INK, 'VoceForte', shade=None)
    stick(im, P('rosa'), 384, 880, 690); d = ImageDraw.Draw(im); d.rectangle((0, 0, W * K, 150 * K), fill=WINE); d.rectangle((0, 822 * K, W * K, H * K), fill=INK); say(d, 'TOMBOLA!', W / 2, 78, 128, CREAM); say(d, 'ESTRAE ZIA ROSA', W / 2, 884, 92, GOLD); say(d, 'chi bara lava i piatti', W / 2, 966, 40, CREAM, 'VoceForte', off=2); return im


def auto():
    im, d = board((236, 176, 72)); rays(d, 384, 560, (246, 196, 92)); sun(d, 384, 500, 300, (WINE, (190, 60, 44), ORANGE)); d.rectangle((0, 700 * K, W * K, H * K), fill=(52, 30, 38)); stick(im, P('car'), 384, 770, 330); d = ImageDraw.Draw(im)
    for i in range(5): d.polygon([((40 + i * 170) * K, 800 * K), ((130 + i * 170) * K, 800 * K), ((112 + i * 170) * K, 818 * K), ((22 + i * 170) * K, 818 * K)], fill=CREAM)
    say(d, 'AUTO SPRINT', W / 2, 110, 132, CREAM); say(d, 'PRIMA COMPRI', W / 2, 876, 84, GOLD); say(d, 'POI IMPARI', W / 2, 956, 84, CREAM); return im


def pizza():
    im, d = board((34, 84, 62)); rays(d, 384, 500, (44, 100, 74)); d.ellipse((94 * K, 210 * K, 674 * K, 790 * K), fill=INK); d.ellipse((104 * K, 220 * K, 664 * K, 780 * K), fill=(206, 140, 66)); d.ellipse((140 * K, 256 * K, 628 * K, 744 * K), fill=(204, 62, 40)); r = random.Random(3)
    for k in range(13):
        a, q = k * 2.4, 205 * math.sqrt((k + .5) / 13); x, y = 384 + q * math.cos(a), 500 + q * math.sin(a); s = r.randint(38, 56); d.ellipse(((x - s) * K, (y - s * .8) * K, (x + s) * K, (y + s * .8) * K), fill=(250, 238, 208))
    for k in range(8):
        a, q = k * 2.4 + 1, 190 * math.sqrt((k + .6) / 8); x, y = 384 + q * math.cos(a), 500 + q * math.sin(a); b = r.uniform(0, 3)
        for s in (-.5, .5):   # due foglie per ciuffo, col nervo chiaro
            u = b + s * 1.6; L = 62; tip = (x + L * math.cos(u), y + L * math.sin(u)); nx, ny = -math.sin(u) * 19, math.cos(u) * 19
            d.polygon([((x + (tip[0] - x) * k + nx * math.sin(k * math.pi) * z) * K, (y + (tip[1] - y) * k + ny * math.sin(k * math.pi) * z) * K) for z, ks in ((1, range(0, 13)), (-1, range(12, -1, -1))) for k in [q2 / 12 for q2 in ks]], fill=(36, 118, 58)); d.line((x * K, y * K, tip[0] * K, tip[1] * K), fill=(96, 168, 92), width=3 * K)
    say(d, 'DA ALFIO', W / 2, 112, 148, CREAM); say(d, 'PIZZA DAL 1951', W / 2, 872, 84, GOLD); say(d, 'il tavolo in fondo è riservato', W / 2, 956, 40, CREAM, 'VoceForte', off=2); return im


def barba():
    im, d = board((238, 226, 198))
    for i in range(-10, 20): d.polygon([(i * 110 * K, 0), ((i * 110 + 55) * K, 0), ((i * 110 + 55 + 500) * K, H * K), ((i * 110 + 500) * K, H * K)], fill=((170, 42, 40), (40, 74, 112))[i % 2])
    sun(d, 384, 470, 300, (INK, CREAM, GOLD)); stick(im, P('gino'), 384, 860, 690); d = ImageDraw.Draw(im); d.rectangle((0, 806 * K, W * K, H * K), fill=(28, 44, 70)); d.rectangle((0, 0, W * K, 150 * K), fill=(28, 44, 70)); say(d, 'TAGLIO E BAFFI', W / 2, 78, 104, CREAM); say(d, 'I SEGRETI RESTANO QUI', W / 2, 880, 68, GOLD); say(d, 'insieme ai capelli', W / 2, 956, 42, CREAM, 'VoceForte', off=2); return im


def scossa():
    im, d = board((226, 92, 40)); rays(d, 384, 540, (242, 126, 52)); d.polygon([(x * K, y * K) for x, y in ((470, 170), (210, 560), (360, 560), (290, 850), (580, 440), (420, 440), (540, 170))], fill=(252, 214, 92)); stick(im, I('energy'), 384, 810, 560); d = ImageDraw.Draw(im); say(d, 'SCOSSA', W / 2, 110, 186, CREAM); say(d, 'DORMIRE È PER I RICCHI', W / 2, 890, 70, CREAM); return im


def menta():
    im, d = board((54, 142, 112)); rays(d, 384, 520, (72, 164, 130)); sun(d, 384, 500, 280, ((28, 96, 78), CREAM)); stick(im, I('gomme'), 384, 680, 330); d = ImageDraw.Draw(im); say(d, 'MENTA', W / 2, 130, 190, CREAM); say(d, 'MANI FERME', W / 2, 850, 100, GOLD); say(d, 'e alito onesto', W / 2, 934, 46, CREAM, 'VoceForte', off=2); return im


def famiglia():
    im, d = board((206, 190, 160)); town(d, 720, 90, 260, (160, 144, 118), (214, 198, 168), 5); d.rectangle((0, 740 * K, W * K, H * K), fill=(140, 124, 100)); stick(im, P('famiglia'), 384, 850, 400, (150, 134, 110)); d = ImageDraw.Draw(im); d.rectangle((0, 880 * K, W * K, H * K), fill=(240, 232, 214)); frame(d, (240, 232, 214), 0, 44); say(d, 'Estate. Tutti interi.', W / 2, 944, 58, (70, 54, 48), 'Voce', shade=None); return im


def zietto():
    im, d = board((196, 180, 150)); d.ellipse((430 * K, 120 * K, 650 * K, 340 * K), fill=(222, 208, 180)); town(d, 760, 90, 240, (150, 134, 110), (206, 190, 160), 22); d.rectangle((0, 760 * K, W * K, H * K), fill=(132, 116, 94)); stick(im, P('zio'), 300, 850, 610, (150, 134, 110)); stick(im, I('cups'), 560, 850, 190, (150, 134, 110)); d = ImageDraw.Draw(im); d.rectangle((0, 880 * K, W * K, H * K), fill=(240, 232, 214)); frame(d, (240, 232, 214), 0, 44); say(d, 'Ottavio, la sera prima', W / 2, 944, 56, (70, 54, 48), 'Voce', shade=None); return im


TUTTE = (stella, pugni, riva, borgo, royal, nives, caffe, festa, tombola, auto, pizza, barba, scossa, menta, famiglia, zietto)
if __name__ == '__main__':
    o = Image.new('RGB', (W * 4, H * 4))
    for i, f in enumerate(TUTTE):
        im = f(); d = ImageDraw.Draw(im)
        if i < 14: frame(d, CREAM, 0, 14)
        o.paste(print_(im, i, i > 13), (i % 4 * W, i // 4 * H))
    o.save('/home/user/HUSTLE/Tools/Blender/Generators/city/etichette/manifesti.webp', quality=90); o.resize((1536, 2048), Image.LANCZOS).save(S + 'f.png')
