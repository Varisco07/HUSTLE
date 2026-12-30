"""Grafica stampata sugli oggetti da gioco: mazzo, ruota, panno della roulette, rulli delle slot. Si lancia da solo: python felts.py"""
import math as m, pathlib, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import surfaces

FONT = surfaces.P / 'Assets/Resources'
face = lambda n, k: ImageFont.truetype(str(FONT / (n + '.ttf')), k)
INK, RED, IVORY, GOLD = (30, 28, 36), (190, 34, 38), (250, 245, 232), (222, 170, 70)
WHEEL = [0, 32, 15, 19, 4, 21, 2, 25, 17, 34, 6, 27, 13, 36, 11, 30, 8, 23, 10, 5, 24, 16, 33, 1, 20, 14, 31, 9, 22, 18, 29, 7, 28, 12, 35, 3, 26]
REDS = {1, 3, 5, 7, 9, 12, 14, 16, 18, 19, 21, 23, 25, 27, 30, 32, 34, 36}


def suit(k, n, tone):
    """0 cuori, 1 quadri, 2 fiori, 3 picche; stesso ordine del gioco."""
    im = Image.new('L', (400, 400), 0)
    g = ImageDraw.Draw(im)
    c = lambda x, y, r: g.ellipse((x - r, y - r, x + r, y + r), fill=255)
    if k == 0:
        c(122, 130, 90); c(278, 130, 90); g.polygon([(44, 176), (356, 176), (200, 380)], fill=255); g.rectangle((120, 120, 280, 190), fill=255)
    elif k == 1:
        g.polygon([(200, 14), (340, 200), (200, 386), (60, 200)], fill=255)
    elif k == 2:
        c(200, 104, 84); c(108, 226, 84); c(292, 226, 84); g.polygon([(180, 180), (220, 180), (262, 388), (138, 388)], fill=255); c(200, 190, 40)
    else:
        c(122, 244, 84); c(278, 244, 84); g.polygon([(46, 208), (354, 208), (200, 12)], fill=255); g.polygon([(182, 220), (218, 220), (262, 388), (138, 388)], fill=255); g.rectangle((130, 206, 270, 280), fill=255)
    im = im.resize((n, n), Image.LANCZOS)
    o = Image.new('RGBA', (n, n), tone + (0,))
    o.putalpha(im)
    return o


def words(im, xy, s, font, fill, turn=0, anchor='mm'):
    if not turn:
        ImageDraw.Draw(im).text(xy, s, font=font, fill=fill, anchor=anchor)
        return
    b = font.getbbox(s, anchor='mm')
    n = int(max(b[2] - b[0], b[3] - b[1]) * 1.5) + 8
    t = Image.new('RGBA', (n, n), (0, 0, 0, 0))
    ImageDraw.Draw(t).text((n / 2, n / 2), s, font=font, fill=fill, anchor='mm')
    t = t.rotate(turn, Image.BICUBIC)
    im.paste(t, (int(xy[0] - n / 2), int(xy[1] - n / 2)), t)


WHO = {11: ('face_gino', 'IL LESTO'), 12: ('face_rosa', 'LA ZIA'), 13: ('face_nives', 'IL BANCO')}
PIPS = {2: [(0, 0), (0, 1)], 3: [(0, 0), (0, .5), (0, 1)], 4: [(-1, 0), (1, 0), (-1, 1), (1, 1)], 5: [(-1, 0), (1, 0), (0, .5), (-1, 1), (1, 1)], 6: [(-1, 0), (1, 0), (-1, .5), (1, .5), (-1, 1), (1, 1)],
        7: [(-1, 0), (1, 0), (0, .25), (-1, .5), (1, .5), (-1, 1), (1, 1)], 8: [(-1, 0), (1, 0), (0, .25), (-1, .5), (1, .5), (0, .75), (-1, 1), (1, 1)], 9: [(-1, 0), (1, 0), (-1, .333), (1, .333), (0, .5), (-1, .667), (1, .667), (-1, 1), (1, 1)],
        10: [(-1, 0), (1, 0), (0, .167), (-1, .333), (1, .333), (-1, .667), (1, .667), (0, .833), (-1, 1), (1, 1)]}


def deck():
    """Atlante 13x5: quattro semi e, nell'ultima riga, il dorso."""
    w, h = 250, 350
    A = Image.new('RGBA', (w * 13, h * 5), IVORY + (255,))
    big = face('Titolo', 74)
    for s in range(4):
        tone = RED if s < 2 else INK
        for r in range(1, 14):
            c = Image.new('RGBA', (w, h), IVORY + (255,))
            g = ImageDraw.Draw(c)
            lab = {1: 'A', 11: 'J', 12: 'Q', 13: 'K'}.get(r, str(r))
            corner = Image.new('RGBA', (70, 126), (0, 0, 0, 0))
            f = big if len(lab) == 1 else face('Titolo', 60)
            ImageDraw.Draw(corner).text((35, 36), lab, font=f, fill=tone + (255,), anchor='mm')
            corner.alpha_composite(suit(s, 44, tone), (13, 74))
            if r > 10:
                g.rounded_rectangle((58, 40, w - 58, h - 40), 14, fill=(236, 214, 170), outline=tone, width=4)
                p = surfaces.OUT / 'Icons' / (WHO[r][0] + '.png')
                if p.exists():
                    q = Image.open(p).convert('RGBA').resize((146, 146), Image.LANCZOS)
                    half = Image.new('RGBA', (w, h), (0, 0, 0, 0))
                    half.alpha_composite(q.crop((0, 0, 146, 131)), (52, 44))
                    c.alpha_composite(half)
                    c.alpha_composite(half.rotate(180))
                g.line((58, h - 40 - 262 * .36, w - 58, 40 + 262 * .36), fill=GOLD, width=9)
                g.rounded_rectangle((58, 40, w - 58, h - 40), 14, outline=tone, width=4)
            elif r == 1:
                c.alpha_composite(suit(s, 150, tone), (50, 100))
                if s == 3:
                    words(c, (w / 2, 178), 'HUSTLE', face('Titolo', 25), GOLD + (255,))
            else:
                n = 54
                for x, y in PIPS[r]:
                    t = suit(s, n, tone)
                    c.alpha_composite(t if y <= .5 else t.rotate(180), (int(w / 2 + x * 42 - n / 2), int(48 + y * (h - 96 - n))))
            c.alpha_composite(corner, (2, 6))
            c.alpha_composite(corner.rotate(180), (w - 72, h - 132))
            A.paste(c, ((r - 1) * w, s * h))
    b = Image.new('RGBA', (w, h), IVORY + (255,))
    g = ImageDraw.Draw(b)
    g.rounded_rectangle((14, 14, w - 14, h - 14), 12, fill=(112, 22, 36))
    for i in range(-14, 28):
        g.line((i * 22, 14, i * 22 + 330, 344), fill=(140, 36, 48), width=3)
        g.line((i * 22, 344, i * 22 + 330, 14), fill=(140, 36, 48), width=3)
    g.rounded_rectangle((14, 14, w - 14, h - 14), 12, outline=GOLD, width=5)
    g.rectangle((0, 0, w, 13), fill=IVORY); g.rectangle((0, h - 13, w, h), fill=IVORY); g.rectangle((0, 0, 13, h), fill=IVORY); g.rectangle((w - 13, 0, w, h), fill=IVORY)
    g.ellipse((w / 2 - 66, h / 2 - 66, w / 2 + 66, h / 2 + 66), fill=(74, 14, 26), outline=GOLD, width=6)
    b.alpha_composite(suit(3, 84, GOLD), (int(w / 2 - 42), int(h / 2 - 44)))
    for i in range(13):
        A.paste(b, (i * w, 4 * h))
    return A.convert('RGB')


def rotor():
    """Vista dall'alto: caselle con i numeri verso l'esterno."""
    n = 1024
    im = Image.new('RGBA', (n, n), (70, 38, 22, 255))
    g = ImageDraw.Draw(im)
    c = n / 2
    ring = lambda r, f: g.ellipse((c - r * c, c - r * c, c + r * c, c + r * c), fill=f)
    ring(1, GOLD); ring(.985, (30, 26, 28))
    for i, k in enumerate(WHEEL):
        a = -90 + (i - .5) * 360 / 37
        g.pieslice((c * .03, c * .03, n - c * .03, n - c * .03), a, a + 360 / 37, fill=(28, 120, 72) if k == 0 else RED if k in REDS else (26, 24, 30), outline=GOLD, width=3)
    ring(.6, GOLD); ring(.588, (92, 52, 28))
    for q in range(12, 0, -1):
        ring(.58 * q / 12, (92 + (12 - q) * 5, 52 + (12 - q) * 4, 28 + (12 - q) * 2))
    f = face('TestoForte', 54)
    for i, k in enumerate(WHEEL):
        a = m.radians(i * 360 / 37)
        words(im, (c + .87 * c * m.sin(a), c - .87 * c * m.cos(a)), str(k), f, (255, 255, 255, 255), -i * 360 / 37 or .001)
    return im.convert('RGB')


def cloth():
    """Panno della roulette: x -0.36..1.46, z -0.39..0.39; misure uguali a quelle di Casino.cs."""
    k = 1100
    W, H = int(1.82 * k), int(.78 * k)
    im = Image.new('RGBA', (W, H), (18, 104, 62, 255))
    g = ImageDraw.Draw(im)
    X = lambda x: (x + .36) * k
    Y = lambda z: (.39 - z) * k

    def cell(x0, z0, x1, z1, fill, s, size, tint=(255, 250, 238, 255)):
        g.rectangle((X(x0), Y(z1), X(x1), Y(z0)), fill=fill, outline=(238, 226, 190), width=5)
        if s:
            words(im, ((X(x0) + X(x1)) / 2, (Y(z0) + Y(z1)) / 2), s, face('Titolo', size), tint)
    felt = (18, 104, 62)
    g.pieslice((X(-.34), Y(.36), X(-.06), Y(-.15)), 90, 270, fill=(28, 120, 72), outline=(238, 226, 190), width=5)
    words(im, (X(-.262), Y(.105)), '0', face('Titolo', 120), (255, 250, 238, 255))
    for i in range(12):
        for q in range(3):
            v = i * 3 + q + 1
            z = -.15 + q * .17
            cell(-.2 + i * .135, z, -.2 + (i + 1) * .135, z + .17, RED if v in REDS else (24, 22, 28), str(v), 92)
    for i, s in enumerate(('1ª DOZZINA', '2ª DOZZINA', '3ª DOZZINA')):
        cell(-.2 + i * .54, -.26, -.2 + (i + 1) * .54, -.15, felt, s, 58)
    for i, s in enumerate(('PARI', '', '', 'DISPARI')):
        cell(-.2 + i * .405, -.37, -.2 + (i + 1) * .405, -.26, felt, s, 58)
    for i, c in ((1, RED), (2, (24, 22, 28))):
        x, z = -.2 + (i + .5) * .405, -.315
        g.polygon([(X(x - .11), Y(z)), (X(x), Y(z + .043)), (X(x + .11), Y(z)), (X(x), Y(z - .043))], fill=c, outline=(238, 226, 190))
    return im.convert('RGB')


def reels():
    n = 256
    im = Image.new('RGBA', (n, n * 6), (250, 245, 230, 255))
    g = ImageDraw.Draw(im)
    for i in range(6):
        g.line((0, i * n, n, i * n), fill=(214, 200, 170), width=4)
    words(im, (n / 2 + 5, n / 2 + 6), '7', face('Titolo', 250), (96, 12, 18, 255)); words(im, (n / 2, n / 2), '7', face('Titolo', 250), (226, 36, 40, 255))
    g.rounded_rectangle((14, n + 74, n - 14, 2 * n - 74), 18, fill=(28, 26, 34), outline=GOLD, width=8); words(im, (n / 2, n * 1.5), 'BAR', face('Titolo', 88), GOLD + (255,))
    words(im, (n / 2 + 4, n * 2.5 + 5), '$', face('Titolo', 220), (14, 62, 36, 255)); words(im, (n / 2, n * 2.5), '$', face('Titolo', 220), (34, 140, 82, 255))
    for i, (s, t) in enumerate(((0, (214, 44, 60)), (2, (36, 116, 74)), (3, (44, 48, 92)))):
        im.alpha_composite(suit(s, 176, t), (40, n * (3 + i) + 40))
    return im.convert('RGB')


def draw():
    out = surfaces.OUT / 'Icons'
    for n, f in dict(g_carte=deck, g_ruota=rotor, g_panno=cloth, g_rulli=reels).items():
        f().save(out / (n + '.png'), optimize=True)
        surfaces.icon_meta(out / (n + '.png'))
        q = out / (n + '.png.meta')
        q.write_text(q.read_text().replace('maxTextureSize: 2048', 'maxTextureSize: 4096').replace('aniso: 1', 'aniso: 8'))


if __name__ == '__main__':
    draw()
