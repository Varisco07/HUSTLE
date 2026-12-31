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
# seconda tavola: tre colonne e quattro righe di disegni 1536x1024, ridotti a K2
SIDE2, K2 = 4096, 1365 / 1536
_n = lambda p, y0, y1, w, xs: {f'n{i}': (x - 5, y0, x + w, y1) for i, x in enumerate(xs)}
TAVOLE2 = (
    ('blackjack', 'c_', dict(panno=(20, 30, 1516, 656), f1=(14, 694, 259, 950), f5=(259, 690, 505, 944), f25=(505, 690, 752, 944), f100=(752, 690, 999, 944), f500=(999, 690, 1252, 948), dorso=(1254, 608, 1514, 990))),
    ('slot', 'o_', dict(FORTUNA=(14, 28, 636, 416), GIRA=(636, 62, 950, 384), tabella=(960, 8, 1512, 408), ciliegia=(54, 434, 354, 716), limone=(408, 434, 734, 716), arancia=(810, 430, 1098, 724), campana=(1172, 426, 1494, 722),
                        quadrifoglio=(56, 736, 348, 1024), ferro=(420, 736, 718, 1024), diamante=(780, 756, 1118, 1022), sette=(1166, 744, 1494, 1024))),
    ('roulette', 'r_', dict(sole=(10, 200, 606, 814), panno=(606, 220, 1524, 782))),
    ('bicchieri', 't_', dict(cartello=(72, 60, 754, 536), vincite=(812, 88, 1468, 530), bicchiere=(148, 570, 582, 984), fragile=(652, 650, 1432, 928))),
    ('attrezzi', 'a_', dict(soccorso=(28, 274, 684, 756), croce=(728, 342, 1066, 678), sette=(1102, 244, 1494, 780))),
    ('cibo', 'm_', dict(panino=(32, 114, 614, 578), tosto=(656, 68, 1056, 590), scossa=(1134, 58, 1474, 594), notte=(130, 632, 634, 972), menta=(738, 676, 1430, 948))),
    ('jukebox', 'j_', dict(musica=(52, 24, 968, 452), disco=(1022, 24, 1452, 468), s0=(26, 502, 478, 652), s1=(490, 502, 932, 652), s2=(24, 668, 476, 818), s3=(488, 668, 932, 818), s4=(24, 834, 476, 986), s5=(488, 834, 932, 986), griglia=(950, 488, 1512, 988))),
    ('bancomat', 'k_', dict(BANCOMAT=(20, 60, 1512, 378), carta=(38, 420, 486, 784), contanti=(494, 420, 954, 784), schermo=(962, 404, 1494, 794), **_n('n', 822, 1004, 148, (24, 181, 334, 482, 629, 780, 929, 1075, 1223, 1373)))),
    ('benzina', 'z_', dict(BENZINA=(32, 8, 902, 328), Super=(40, 342, 566, 674), Diesel=(574, 340, 1108, 674), p4=(1130, 352, 1482, 512), p3=(1130, 520, 1484, 682), aperto=(286, 686, 1228, 870), **_n('n', 874, 1016, 130, (55, 202, 347, 496, 640, 785, 928, 1072, 1217, 1362)))),
    ('cabinati', 'x_', dict(i0=(16, 38, 514, 258), i1=(514, 38, 1012, 258), i2=(1012, 38, 1518, 258), f0=(16, 272, 512, 626), f1=(516, 272, 1012, 626), f2=(1020, 272, 1518, 626), s0=(18, 646, 504, 990), s1=(520, 646, 1010, 990), s2=(1026, 646, 1518, 990))),
    ('edicola', 'e_', dict(Motori=(20, 20, 240, 340), Mare=(265, 20, 485, 340), Gol=(510, 20, 730, 340), Suono=(755, 20, 975, 340), Casa=(1000, 20, 1220, 340), Stelle=(1245, 20, 1465, 340), Borgo=(22, 372, 348, 656), Riva=(384, 372, 708, 656), c_Borgo=(762, 372, 1018, 628), c_Riva=(1052, 372, 1308, 628), EDICOLA=(50, 694, 1240, 876))),
    ('farmacia', 'h_', dict(Pillole=(274, 8, 492, 314), Sole=(658, 8, 876, 314), Sciroppo=(996, 30, 1290, 310), Cerotti=(270, 332, 496, 644), Garza=(626, 340, 908, 636), croce=(1000, 358, 1274, 618), p3=(240, 668, 526, 806), p4=(624, 668, 912, 806), p5=(1008, 668, 1294, 806))),
)
BOX2 = {p + k: tuple(round(q * K2 + (i % 3 * 1365 if j % 2 == 0 else i // 3 * 910)) for j, q in enumerate(r)) for i, (_, p, d) in enumerate(TAVOLE2) for k, r in d.items()}
REEL = ('sette', 'diamante', 'campana', 'ciliegia', 'quadrifoglio', 'limone')      # simboli sui rulli, nell'ordine del gioco
PAGHE = ('120', '45', '20', '11', '8', '8')   # uguali a Games.Slot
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


def scan(n):
    return Image.open(QUI / f'etichette/{n}.webp').convert('RGB')


def cutout(im):
    """Toglie il bianco attorno e dentro un disegno: resta trasparente."""
    a = np.asarray(im.convert('RGB')).astype(np.int16); al = np.clip((255 - a.min(-1) - 8) * 12, 0, 255).astype(np.uint8)
    o = im.convert('RGBA'); o.putalpha(Image.fromarray(al)); return o


@functools.lru_cache(1)
def sheet2():
    im = Image.new('RGB', (SIDE2, SIDE2), 'white')
    for i, (n, _, _) in enumerate(TAVOLE2):
        q = scan(n)
        if n == 'blackjack':   # le caselle si disegnano sul tavolo, dove il gioco posa davvero le puntate
            r = np.random.default_rng(3); a = np.asarray(q).copy(); z = a[336:506, 276:1262]; a[336:506, 276:1262] = np.clip(np.array((8, 66, 60)) + r.normal(0, 5, z.shape[:2])[..., None], 0, 255); q = Image.fromarray(a.astype(np.uint8))
        elif n == 'slot':      # tabella dei premi: simboli e quanto pagano
            q = q.copy(); d = ImageDraw.Draw(q); f = ImageFont.truetype(str(FONT), 44); d.rectangle((988, 98, 1486, 348), fill=(4, 70, 63))
            for k, s in enumerate(REEL):
                y = 120 + k * 41.5; w = cutout(scan(n).crop(dict(TAVOLE2[1][2])[s])); w.thumbnail((40, 38), Image.LANCZOS)
                for c in range(3):
                    q.paste(w, (int(1050 + c * 52 - w.width / 2), int(y - w.height / 2)), w)
                d.text((1440, y), '×' + PAGHE[k], font=f, fill=(250, 232, 190), anchor='rm')
                for c in range(5):
                    d.ellipse((1236 + c * 20 - 3, y - 3, 1236 + c * 20 + 3, y + 3), fill=(236, 176, 58))
        im.paste(q.resize((1365, 910), Image.LANCZOS), (i % 3 * 1365, i // 3 * 910))
    return np.asarray(im)


@functools.lru_cache(2)
def inked(two=False):
    return (255 - (sheet2() if two else sheet()).astype(np.int16)).max(-1) > 22


def texture(size=2048, two=False):
    """Il bianco attorno prende il colore dell'etichetta vicina, cosi' da lontano i bordi non sbavano."""
    a, k = (sheet2() if two else sheet()).astype(np.float32), inked(two).copy()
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
    two = name in BOX2; side = SIDE2 if two else SIDE; x0, y0, x1, y1 = (BOX2 if two else BOX)[name]; k = inked(two); ys, xs = np.nonzero(k[y0:y1, x0:x1]); x0, x1, y0, y1 = x0 + xs.min(), x0 + xs.max(), y0 + ys.min(), y0 + ys.max()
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
    return out, (lambda p: ((cx + p[0] * w) / side, 1 - (cy - p[1] * h) / side)), w / h


def corners(box):
    side = SIDE
    if isinstance(box, str):
        side, box = (SIDE2, BOX2[box]) if box in BOX2 else (SIDE, BOX[box])
    x0, y0, x1, y1 = box; return [(x / side, 1 - y / side) for x, y in ((x0 + 2, y1 - 2), (x1 - 2, y1 - 2), (x1 - 2, y0 + 2), (x0 + 2, y0 + 2))]


def paint_of(name):
    """Materiale che porta la grafica."""
    return 'Etichette2' if name in BOX2 else 'Etichette'
