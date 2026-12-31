"""Le grafiche dei prodotti: le tavole disegnate diventano una texture sola, e ogni etichetta si ritaglia seguendo il suo bordo."""
import functools
import math as m
import pathlib
import numpy as np
from PIL import Image, ImageDraw, ImageFont
QUI = pathlib.Path(__file__).resolve().parent
FONT = QUI.parents[3] / 'Assets/Resources/VoceForte.ttf'
SIDE = 3072          # lato della tavola unica, in pixel dei disegni originali; la texture esce a 2048
# file, righe usate, dove si posa (x, y), prefisso, riquadri sulla tavola originale
TAVOLE = (
    ('bibite', 1024, 0, 0, '', dict(Spicchio=(45, 10, 498, 296), Lano=(536, 8, 998, 306), Brio=(1034, 10, 1490, 296), Moro=(46, 306, 496, 598), Onda=(532, 314, 1004, 584), Cili=(1036, 308, 1490, 590),
                                   BIBITE=(36, 626, 874, 830), Aranciata=(902, 590, 1182, 858), Limonata=(1198, 588, 1482, 850))),
    ('frigo', 840, 0, 1280, 'f_', dict(Latte=(128, 204, 426, 444), Onda=(456, 204, 760, 444), Spicchio=(794, 200, 1068, 446), Lano=(1092, 200, 1410, 456), Brio=(250, 458, 556, 710), Cili=(606, 454, 918, 718), Moro=(956, 454, 1272, 720),
                                      FRESCO=(174, 4, 1358, 190), p4=(152, 722, 428, 834), p2=(478, 722, 744, 834), p3=(790, 722, 1058, 834), p5=(1112, 722, 1384, 834))),
    ('bar', 1015, 1536, 0, 'b_', dict(Colle=(46, 50, 320, 384), Erbe=(346, 60, 616, 380), Vetta=(626, 18, 906, 394), Sera=(914, 60, 1182, 382), Spicchio=(1210, 60, 1492, 382), Cili=(42, 414, 318, 736), Radice=(336, 414, 612, 736),
                                     Olmo=(630, 418, 896, 736), Alba=(912, 416, 1192, 736), Vela=(1212, 418, 1494, 736), stella=(78, 762, 322, 1010))),
    ('spesa', 820, 1536, 1024, 's_', dict(Grano=(240, 10, 448, 356), Biscotti=(642, 10, 894, 356), Rosso=(1058, 10, 1298, 356), Tosto=(234, 370, 464, 682), Ulivo=(648, 370, 888, 682), Lindo=(1052, 370, 1302, 682),
                                         p2=(106, 694, 326, 818), p3=(390, 694, 606, 818), p4=(660, 694, 878, 818), p5=(930, 694, 1148, 818), p7=(1210, 694, 1430, 818))),
    ('lavatrice', 700, 0, 2120, 'l_', dict(p4=(1080, 58, 1424, 298), guida=(164, 332, 1372, 700))),
    ('palline', 250, 1536, 2680, 'g_', dict(gettone=(120, 18, 648, 246))),
)
BOX = {p + k: (a + x, b + y, c + x, d + y) for _, _, x, y, p, q in TAVOLE for k, (a, b, c, d) in q.items()}
KEYS = '123456789*0#'
TRATTO = dict(misurino=(130, 2160, 470, 2410), ghiera=(540, 2130, 985, 2415))   # disegni al tratto: stampati direttamente sullo smalto crema
SMALTO = (237, 214, 162)


def key_box(i):
    return (20 + i * 100, 1024 + 120, 110 + i * 100, 1024 + 210)


@functools.lru_cache(1)
def sheet():
    """Tavola completa: grafiche e tasti della tastiera."""
    im = Image.new('RGB', (SIDE, SIDE), 'white'); d = ImageDraw.Draw(im); key = ImageFont.truetype(str(FONT), 64)
    for n, h, x, y, _, _ in TAVOLE:
        q = Image.open(QUI / f'etichette/{n}.webp').convert('RGB'); im.paste(q.crop((0, 0, q.width, h)), (x, y))
    for a in TRATTO.values():
        im.paste(Image.fromarray((np.asarray(im.crop(a)) / 255. * SMALTO).astype(np.uint8)), a[:2])
    for i, t in enumerate(KEYS):
        a = key_box(i); d.rectangle(a, fill=(244, 232, 204)); d.text(((a[0] + a[2]) / 2, (a[1] + a[3]) / 2), t, font=key, fill=(58, 34, 28), anchor='mm')
    return np.asarray(im)


@functools.lru_cache(1)
def inked():
    return (255 - sheet().astype(np.int16)).max(-1) > 22


def texture(size=2048):
    """Il bianco attorno prende il colore dell'etichetta vicina, cosi' da lontano i bordi non sbavano."""
    a, k = sheet().astype(np.float32), inked().copy()
    for _ in range(9):
        s = np.zeros_like(a); n = np.zeros(k.shape, np.float32)
        for q in ((0, 1), (0, -1), (1, 0), (-1, 0)):
            b = np.roll(k, q, (0, 1)); s += np.roll(a, q, (0, 1)) * b[..., None]; n += b
        new = ~k & (n > 0); a[new] = s[new] / n[new][:, None]; k = k | new
    a[~k] = (238, 220, 182)
    return Image.fromarray(a.clip(0, 255).astype(np.uint8)).resize((size, size), Image.LANCZOS)


@functools.lru_cache(None)
def contour(name, n=28):
    """Bordo dell'etichetta come punti (x, y) da -1 a 1, funzione verso la texture, proporzione. Il raggio si misura sull'immagine."""
    x0, y0, x1, y1 = BOX[name]; k = inked(); ys, xs = np.nonzero(k[y0:y1, x0:x1]); x0, x1, y0, y1 = x0 + xs.min(), x0 + xs.max(), y0 + ys.min(), y0 + ys.max()
    cx, cy, w, h = (x0 + x1) / 2, (y0 + y1) / 2, (x1 - x0) / 2, (y1 - y0) / 2; out = []
    for i in range(n):
        a = m.tau * i / n; u, v = m.cos(a), m.sin(a); r = .3; miss = 0
        # dal centro verso fuori: ci si ferma al primo vero stacco, cosi' un'altra grafica nel riquadro non conta
        top = r
        while r < 1.5 and miss < 5:
            x, y = int(cx + u * w * r), int(cy - v * h * r)
            if x0 <= x <= x1 and y0 <= y <= y1 and k[y, x]:
                top = r; miss = 0
            else:
                miss += 1
            r += .01
        top -= 5 / m.hypot(w * u, h * v); out.append((u * top, v * top))
    return out, (lambda p: ((cx + p[0] * w) / SIDE, 1 - (cy - p[1] * h) / SIDE)), w / h


def corners(box):
    x0, y0, x1, y1 = box; return [(x / SIDE, 1 - y / SIDE) for x, y in ((x0 + 2, y1 - 2), (x1 - 2, y1 - 2), (x1 - 2, y0 + 2), (x0 + 2, y0 + 2))]
