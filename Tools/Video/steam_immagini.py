"""Tutte le immagini della pagina Steam, nello stile della copertina del gioco.  python steam_immagini.py cartella_gruppi cartella_uscita"""
import math, pathlib, random, sys
import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont
ROOT = pathlib.Path(__file__).resolve().parents[2]
IN, OUT = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2])
OUT.mkdir(parents=True, exist_ok=True)
CALDO = dict(cielo=(226, 150, 52), raggio=(238, 180, 78), m1=(176, 88, 58), m2=(128, 52, 50), t1=(92, 34, 42), w1=(240, 176, 84), t2=(58, 24, 32), w2=(240, 180, 78), suolo=(38, 18, 24), archi=((150, 40, 38), (214, 104, 42), (246, 226, 186), (236, 176, 58)))


def logo(alto):
    """HUSTLE come nel gioco: panna, spessore a strisce, contorno d'inchiostro. Nessun'altra scritta."""
    k = 2
    c = alto * k
    f = ImageFont.truetype(str(ROOT / 'Assets/Resources/Locandina.ttf'), int(c * 1.0))
    passo, x, pos = int(c * .012), 0, []
    for ch in 'HUSTLE':
        b = f.getbbox(ch)
        pos.append((ch, x - b[0], (0, int(c * -.02), int(c * .03), 0, int(c * .03), int(c * -.03))[len(pos)]))
        x += b[2] - b[0] + int(c * .035)
    sp, m_ = int(c * .15), int(c * .12)
    w, h = x + sp + 2 * m_, int(c * .80) + sp + 2 * m_
    y0 = m_ - f.getbbox('H')[1] + int(c * .04)
    mas = Image.new('L', (w, h), 0)
    d = ImageDraw.Draw(mas)
    for ch, px, dy in pos:
        d.text((m_ + px, y0 + dy), ch, font=f, fill=255)
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    corpo = Image.new('L', (w, h), 0)
    for i in range(sp + 1):
        corpo = ImageChops.lighter(corpo, ImageChops.offset(mas, i, i))
    r = max(3, int(c * .022)) | 1
    fuori = corpo.filter(ImageFilter.MaxFilter(r)).filter(ImageFilter.MaxFilter(r)).filter(ImageFilter.GaussianBlur(k))
    im.paste((27, 18, 21, 255), (0, 0), fuori)
    for i in range(sp, 0, -1):                              # dal fondo: vino, arancio, ocra
        q = i / sp
        im.paste((150, 40, 38, 255) if q > .66 else (214, 104, 42, 255) if q > .33 else (240, 176, 58, 255), (0, 0), ImageChops.offset(mas, i, i))
    bordo = mas.filter(ImageFilter.MaxFilter(r)).filter(ImageFilter.GaussianBlur(k * .6))
    im.paste((27, 18, 21, 255), (0, 0), ImageChops.darker(bordo, ImageChops.lighter(corpo, bordo)))
    rr = np.random.default_rng(3)
    mac = np.asarray(Image.fromarray((rr.random((12, 40)) * 255).astype('uint8')).resize((w, h), Image.BICUBIC), float)[..., None] / 255
    pan = Image.fromarray((np.array([250, 240, 216]) - 16 * mac).clip(0, 255).astype('uint8'))
    im.paste(pan, (0, 0), mas)
    im = im.crop(im.getbbox())
    return im.resize((im.width // k, im.height // k), Image.LANCZOS)


def fondo(w, h, cx, cy, u, pal=CALDO, terra=.86):
    """Sole a raggi, archi e citta'. u e' la misura di riferimento (come l'altezza 1080 della copertina)."""
    K = 2 if w < 2000 else 1
    im = Image.new('RGB', (w * K, h * K), pal['cielo'])
    d = ImageDraw.Draw(im)
    s = u / 1080 * K
    X, Y = cx * K, cy * K
    for i in range(36):
        if i % 2:
            a, b, R = (i + .5) * math.pi / 18, (i + 1.5) * math.pi / 18, 4 * max(w, h) * K
            d.polygon([(X, Y), (X + R * math.cos(a), Y + R * math.sin(a)), (X + R * math.cos(b), Y + R * math.sin(b))], fill=pal['raggio'])
    for r, c in zip((620, 545, 470, 395), pal['archi']):
        d.ellipse((X - r * s, Y - r * s, X + r * s, Y + r * s), fill=c)
    base = terra * h * K

    def creste(su, amp, col, seme, passo):
        q, x = random.Random(seme), -10
        pts = [(-10, h * K)]
        while x < w * K + passo * s * 2:
            pts.append((x, base - (su + q.random() * amp) * s))
            x += passo * s * (.6 + q.random() * .8)
        d.polygon(pts + [(w * K + 10, h * K)], fill=col)
    creste(250, 190, pal['m1'], 2, 120), creste(190, 120, pal['m2'], 7, 90)

    def citta(su, hmin, hmax, col, luce, seme):
        q, x = random.Random(seme), -20
        while x < w * K:
            a, b = q.randint(70, 150) * s, (q.randint(hmin, hmax) + su) * s
            y = base - b
            d.rectangle((x, y, x + a, h * K), fill=col)
            k = q.random()
            if k < .5:
                d.polygon([(x - 8 * s, y), (x + a / 2, y - a * .32), (x + a + 8 * s, y)], fill=col)
            else:
                d.rectangle((x + a * .7, y - 26 * s, x + a * .82, y), fill=col)
            for j in range(int(b / (40 * s))):
                for i in range(int(a / (30 * s))):
                    if q.random() < .42:
                        d.rounded_rectangle((x + (12 + i * 30) * s, y + (16 + j * 40) * s, x + (25 + i * 30) * s, y + (38 + j * 40) * s), 4 * s, fill=luce)
            x += a + q.randint(-4, 8) * s
    citta(110, 90, 230, pal['t1'], pal['w1'], 3), citta(0, 60, 170, pal['t2'], pal['w2'], 9)
    d.rectangle((0, base, w * K, h * K), fill=pal['suolo'])
    return im.resize((w, h), Image.LANCZOS)


def gruppo(im, nome, alto, x, y, taglio=None):
    """Incolla un gruppo con contorno e ombra fuori registro. x = centro, y = bordo basso."""
    G = Image.open(IN / f'{nome}.png').convert('RGBA')
    G = G.crop(G.getbbox())
    if taglio:
        G = G.crop((int(G.width * taglio[0]), int(G.height * taglio[1]), int(G.width * taglio[2]), int(G.height * taglio[3])))
    G = G.resize((int(G.width * alto / G.height), int(alto)), Image.LANCZOS)
    px, py = int(x - G.width / 2), int(y - alto)
    W, H = im.size
    a = Image.new('L', (W, H), 0)
    a.paste(G.split()[3], (px, py))
    n = max(3, int(alto * .008)) | 1
    linea = a.point(lambda v: 255 if v > 90 else 0).filter(ImageFilter.MaxFilter(n)).filter(ImageFilter.GaussianBlur(max(.6, alto / 1400)))
    o = Image.new('L', (W, H), 0)
    o.paste(linea, (int(alto * .016), int(alto * .010)))
    im.paste((92, 26, 32), (0, 0), o.point(lambda v: int(v * .75))), im.paste((27, 18, 21), (0, 0), linea)
    g = np.asarray(G.convert('RGB'), float)
    g = ((g - 128) * 1.14 + 140) * (.55 + .45 * np.array([255, 238, 212]) / 255)
    im.paste(Image.fromarray(g.clip(0, 255).astype('uint8')), (px, py), G.split()[3])


def stampa(im, grana=4.5, vig=.30):
    W, H = im.size
    A = np.asarray(im.convert('RGB'), float)
    rr = np.random.default_rng(2)
    mac = np.asarray(Image.fromarray((rr.random((14, 24)) * 255).astype('uint8')).resize((W, H), Image.BICUBIC), float) / 255
    A = A * (.95 + .10 * mac)[..., None] + rr.normal(0, grana, (H, W, 1))
    yy, xx = np.mgrid[0:H, 0:W]
    return Image.fromarray((A * (1 - vig * np.clip(np.hypot((xx - W / 2) / (W * .62), (yy - H / 2) / (H * .72)) - .5, 0, 1))[..., None]).clip(0, 255).astype('uint8'))


def metti_logo(im, largo, x, y, rot=0):
    """Logo centrato in x,y con un alone scuro che lo stacca dal fondo."""
    L = LOGO.resize((int(largo), int(LOGO.height * largo / LOGO.width)), Image.LANCZOS)
    if rot:
        L = L.rotate(rot, Image.BICUBIC, expand=True)
    p = (int(x - L.width / 2), int(y - L.height / 2))
    o = Image.new('L', im.size, 0)
    o.paste(L.split()[3], p)
    im.paste((48, 16, 24), (0, 0), o.filter(ImageFilter.GaussianBlur(largo * .022)).point(lambda v: int(v * .65)))
    im.paste(L, p, L)


if __name__ == '__main__':
    LOGO = logo(520)
    q = LOGO.copy()
    q.thumbnail((1280, 720), Image.LANCZOS)
    tela = Image.new('RGBA', (1280, 720), (0, 0, 0, 0))
    L = LOGO.resize((1240, int(LOGO.height * 1240 / LOGO.width)), Image.LANCZOS)
    tela.paste(L, (20, (720 - L.height) // 2), L)
    tela.save(OUT / 'library_logo_1280x720.png')

    def scrivi(im, nome):
        im.save(OUT / nome)
        print(nome, im.size)
    # testata: logo a sinistra, i due rivali a destra
    for nome in ('header_capsule_920x430.png', 'library_header_920x430.png'):
        im = fondo(920, 430, 690, 300, 430)
        gruppo(im, 'duo', 470, 690, 520)
        im = stampa(im)
        metti_logo(im, 520, 272, 210, 4)
        scrivi(im, nome)
    im = fondo(462, 174, 392, 120, 200)
    gruppo(im, 'duo', 212, 398, 214)
    im = stampa(im, 3)
    metti_logo(im, 322, 166, 86, 3)
    scrivi(im, 'small_capsule_462x174.png')
    im = fondo(1232, 706, 616, 440, 760)
    gruppo(im, 'banda', 532, 616, 752)
    im = stampa(im)
    metti_logo(im, 620, 616, 118, 3)
    scrivi(im, 'main_capsule_1232x706.png')
    im = fondo(748, 896, 374, 560, 820)
    gruppo(im, 'duo', 690, 374, 930)
    im = stampa(im)
    metti_logo(im, 660, 374, 142, 4)
    scrivi(im, 'vertical_capsule_748x896.png')
    im = fondo(600, 900, 300, 570, 760)
    gruppo(im, 'duo', 660, 300, 930)
    im = stampa(im)
    metti_logo(im, 548, 300, 150, 4)
    scrivi(im, 'library_capsule_600x900.png')
    im = fondo(3840, 1240, 1920, 800, 1240)
    gruppo(im, 'banda', 1080, 1920, 1275)
    scrivi(stampa(im, 4, .36), 'library_hero_3840x1240.png')
    # sfondo pagina: molto scuro, il testo ci sta sopra
    im = stampa(fondo(1438, 810, 719, 470, 810), 4, .5)
    a = np.asarray(im, float)
    g = a.mean(2, keepdims=True)
    scrivi(Image.fromarray(((g + (a - g) * .7) * np.array([.30, .24, .30])).clip(0, 255).astype('uint8')), 'page_background_1438x810.png')
    im = fondo(736, 736, 368, 400, 760)
    gruppo(im, 'testa', 700, 368, 745)
    im = stampa(im, 3, .2)
    scrivi(im.resize((184, 184), Image.LANCZOS), 'community_icon_184x184.jpg')
    im.resize((256, 256), Image.LANCZOS).save(OUT / 'client_icon.ico', sizes=[(16, 16), (32, 32), (48, 48), (256, 256)])
