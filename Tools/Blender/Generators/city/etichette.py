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
# terza tavola: le grafiche moderne disegnate per i nuovi oggetti, tre colonne e tre righe; sotto, insegne e cartellini scritti qui
TAVOLE3 = (
    ('n_lavatrice', dict(ONDA=(741, 31, 1515, 244), programmi=(737, 263, 1170, 727), carico=(744, 750, 1521, 1001))),
    ('n_bibite', dict(BIBITE=(177, 88, 1360, 403), Scossa=(5, 450, 506, 703), Onda=(522, 450, 1018, 702), Arancia=(1033, 450, 1531, 702), Limpida=(4, 740, 506, 996), Nera=(522, 737, 1018, 998), Menta=(1033, 737, 1532, 998))),
    ('n_spesa', dict(Pasta=(10, 107, 315, 511), Penne=(319, 93, 614, 517), Tonno=(616, 98, 916, 518), Fagioli=(917, 98, 1212, 520), Biscotti=(1214, 98, 1529, 511), Frollini=(8, 549, 314, 978), Patatine=(316, 553, 616, 972), Chips=(617, 546, 918, 984), Sapone=(921, 553, 1219, 972), Detersivo=(1222, 550, 1529, 974))),
    ('n_bar', dict(Naturale=(19, 162, 240, 510), Frizzante=(243, 162, 459, 510), Limonata=(466, 160, 678, 512), Aranciata=(684, 160, 897, 510), Uva=(910, 158, 1111, 510), Bionda=(15, 540, 235, 871), Rossa=(240, 540, 452, 871), Ipa=(461, 540, 669, 872), Spritz=(673, 539, 890, 875), Aperitivo=(898, 540, 1112, 874))),
    ('n_bancomat', dict(carta=(775, 20, 1142, 253), versa=(1158, 20, 1527, 253), preleva=(780, 267, 1149, 501), grazie=(1160, 267, 1530, 501), BANCOMAT=(786, 524, 1182, 626), tasti=(789, 649, 985, 728), onde=(1395, 641, 1515, 728))),
    ('n_slot', dict(FORTUNA=(69, 15, 1002, 278), GIRA=(1060, 24, 1502, 271), ciliegia=(39, 315, 386, 651), limone=(432, 328, 750, 640), arancia=(813, 317, 1115, 661), campana=(1166, 308, 1499, 649), quadrifoglio=(45, 695, 354, 1013), ferro=(414, 696, 734, 1016), diamante=(775, 712, 1136, 1010), sette=(1178, 703, 1495, 1013))),
    ('n_blackjack', dict(panno=(67, 12, 1468, 638), titolo=(424, 122, 1108, 312), dorso=(636, 654, 899, 1007))),
    ('n_cabinati', dict(i0=(48, 38, 498, 170), i1=(546, 39, 990, 170), i2=(1038, 39, 1490, 170), f0=(69, 199, 433, 681), f1=(568, 199, 939, 681), f2=(1062, 199, 1439, 681), s0=(51, 717, 487, 986), s1=(550, 718, 986, 986), s2=(1049, 718, 1485, 987))),
    ('n_cibo', dict(tosto=(44, 31, 510, 646), scossa=(562, 16, 899, 639), notte=(958, 128, 1505, 617), menta=(26, 713, 711, 1005), panino=(770, 678, 1510, 1009))),
)
BOX3 = {'n_' + k + '': tuple(round(q * K2 + (i % 3 * 1365 if j % 2 == 0 else i // 3 * 910)) for j, q in enumerate(r)) for i, (_, d) in enumerate(TAVOLE3) for k, r in d.items()}
GRAFITE, AVORIO, VERDE, ROSSO, OCRA, BLU = (42, 45, 54), (244, 236, 220), (16, 92, 78), (200, 50, 36), (242, 184, 40), (34, 82, 150)
# insegne scritte: testo, fondo, inchiostro, larghezza e altezza sulla tavola
SCRITTE = {k: (t, f, c, w, h) for k, t, f, c, w, h in (
    ('FRESCO', 'FRESCO', VERDE, AVORIO, 900, 190), ('FARMACIA', 'FARMACIA', AVORIO, GRAFITE, 900, 190), ('ATTREZZI', 'ATTREZZI', ROSSO, AVORIO, 640, 130),
    ('ARIA', 'ARIA', VERDE, AVORIO, 400, 170), ('FRUTTA', 'FRUTTA', AVORIO, GRAFITE, 760, 190), ('FORMAGGI', 'FORMAGGI', AVORIO, GRAFITE, 900, 190), ('FIORI', 'FIORI', AVORIO, GRAFITE, 640, 190), ('GOMME', 'GOMME', AVORIO, GRAFITE, 480, 150), ('CARAMELLE', 'CARAMELLE', ROSSO, AVORIO, 640, 130),
    ('POSTA', 'POSTA', ROSSO, AVORIO, 480, 150), ('FERMATA', 'FERMATA', BLU, AVORIO, 640, 150), ('RITIRO', 'RITIRO', GRAFITE, AVORIO, 480, 130), ('DETERSIVO', 'DETERSIVO', VERDE, AVORIO, 640, 130), ('ASCIUGA', 'ASCIUGA', VERDE, AVORIO, 540, 130),
    ('HUSTLE', 'HUSTLE', AVORIO, GRAFITE, 900, 230),
    ('p1', '$1', AVORIO, GRAFITE, 170, 100), ('p2', '$2', AVORIO, GRAFITE, 170, 100), ('p3', '$3', AVORIO, GRAFITE, 170, 100), ('p4', '$4', AVORIO, GRAFITE, 170, 100), ('p5', '$5', AVORIO, GRAFITE, 170, 100), ('p6', '$6', AVORIO, GRAFITE, 170, 100), ('p7', '$7', AVORIO, GRAFITE, 170, 100),
    ('nero4', '$4', GRAFITE, AVORIO, 200, 130), ('nero5', '$5', GRAFITE, AVORIO, 200, 130), ('nero9', '$9', GRAFITE, AVORIO, 200, 130), ('blu4', '$4', BLU, AVORIO, 220, 140), ('orario', 'LINEA 7', AVORIO, GRAFITE, 500, 130), ('PALLINA', "DOV'È LA\nPALLINA?", AVORIO, GRAFITE, 1000, 560),
    *((f't{c}', c, AVORIO, GRAFITE, 110, 100) for c in '0123456789'), ('tno', '×', ROSSO, AVORIO, 110, 100), ('tok', '=', VERDE, AVORIO, 110, 100))}


LINGUE = ('en', 'es', 'fr', 'pt', 'de')
# le scritte nelle altre lingue, nell'ordine di LINGUE; chi manca e' un nome e resta uguale ovunque
TRADOTTE = dict(FARMACIA=('PHARMACY', 'FARMACIA', 'PHARMACIE', 'FARMÁCIA', 'APOTHEKE'), ATTREZZI=('TOOLS', 'HERRAMIENTAS', 'OUTILS', 'FERRAMENTAS', 'WERKZEUG'), ARIA=('AIR', 'AIRE', 'AIR', 'AR', 'LUFT'), FRUTTA=('FRUIT', 'FRUTA', 'FRUITS', 'FRUTAS', 'OBST'), FORMAGGI=('CHEESE', 'QUESOS', 'FROMAGES', 'QUEIJOS', 'KÄSE'),
                FIORI=('FLOWERS', 'FLORES', 'FLEURS', 'FLORES', 'BLUMEN'), GOMME=('GUM', 'CHICLES', 'CHEWING-GUM', 'CHICLETES', 'KAUGUMMI'), CARAMELLE=('CANDY', 'CARAMELOS', 'BONBONS', 'BALAS', 'BONBONS'), POSTA=('MAIL', 'CORREOS', 'POSTE', 'CORREIO', 'POST'), FERMATA=('BUS STOP', 'PARADA', 'ARRÊT', 'PARADA', 'HALTESTELLE'),
                RITIRO=('PICK UP', 'RECOGIDA', 'RETRAIT', 'RETIRADA', 'AUSGABE'), DETERSIVO=('DETERGENT', 'DETERGENTE', 'LESSIVE', 'DETERGENTE', 'WASCHMITTEL'), ASCIUGA=('DRYER', 'SECADORA', 'SÈCHE-LINGE', 'SECADORA', 'TROCKNER'), orario=('LINE 7', 'LÍNEA 7', 'LIGNE 7', 'LINHA 7', 'LINIE 7'),
                PALLINA=("WHERE'S\nTHE BALL?", '¿DÓNDE ESTÁ\nLA BOLITA?', 'OÙ EST\nLA BILLE ?', 'ONDE ESTÁ\nA BOLINHA?', 'WO IST\nDIE KUGEL?'))
_I, _C, _S = (32, 34, 40), (252, 244, 228), (250, 250, 248)      # inchiostri dei disegni: scuro, crema, bianco
# parole disegnate: tavola, riquadro sul disegno, inchiostro, traduzioni; l'inchiostro si toglie e si riscrive, il resto del disegno resta
DISEGNATE = (
    ('n_spesa', (640, 228, 892, 316), _I, ('TUNA', 'ATÚN', 'THON', 'ATUM', 'THUNFISCH')), ('n_spesa', (940, 212, 1192, 304), _I, ('BEANS', 'ALUBIAS', 'HARICOTS', 'FEIJÃO', 'BOHNEN')), ('n_spesa', (1236, 222, 1507, 308), _I, ('COOKIES', 'GALLETAS', 'BISCUITS', 'BISCOITOS', 'KEKSE')),
    ('n_spesa', (32, 674, 292, 760), _I, ('SHORTBREAD', 'PASTAS', 'SABLÉS', 'AMANTEIGADOS', 'BUTTERKEKSE')), ('n_spesa', (338, 678, 596, 768), _I, ('CRISPS', 'PATATAS', 'CROQUANTES', 'BATATINHAS', 'KNUSPER')), ('n_spesa', (944, 672, 1196, 762), _I, ('SOAP', 'JABÓN', 'SAVON', 'SABONETE', 'SEIFE')), ('n_spesa', (1242, 656, 1509, 758), _I, ('DETERGENT', 'DETERGENTE', 'LESSIVE', 'DETERGENTE', 'WASCHMITTEL')),
    ('n_bar', (42, 280, 220, 388), _I, ('STILL\nWATER', 'AGUA\nNATURAL', 'EAU\nPLATE', 'ÁGUA\nNATURAL', 'STILLES\nWASSER')), ('n_bar', (264, 280, 440, 388), _I, ('SPARKLING\nWATER', 'AGUA\nCON GAS', 'EAU\nGAZEUSE', 'ÁGUA\nCOM GÁS', 'SPRUDEL\nWASSER')), ('n_bar', (486, 334, 658, 384), _I, ('LEMONADE', 'LIMONADA', 'LIMONADE', 'LIMONADA', 'LIMONADE')), ('n_bar', (704, 334, 878, 384), _I, ('ORANGEADE', 'NARANJADA', 'ORANGEADE', 'LARANJADA', 'ORANGEADE')),
    ('n_bar', (942, 312, 1082, 412), _I, ('GRAPE\nJUICE', 'ZUMO\nDE UVA', 'JUS DE\nRAISIN', 'SUCO\nDE UVA', 'TRAUBEN\nSAFT')), ('n_bar', (42, 672, 210, 772), _I, ('PALE\nALE', 'CERVEZA\nRUBIA', 'BIÈRE\nBLONDE', 'CERVEJA\nLOIRA', 'HELLES\nBIER')), ('n_bar', (274, 672, 422, 772), _I, ('RED\nALE', 'CERVEZA\nROJA', 'BIÈRE\nROUSSE', 'CERVEJA\nRUIVA', 'ROTES\nBIER')), ('n_bar', (496, 672, 636, 772), _I, ('IPA\nBEER', 'CERVEZA\nIPA', 'BIÈRE\nIPA', 'CERVEJA\nIPA', 'IPA\nBIER')),
    ('n_bar', (922, 684, 1090, 780), _I, ('ITALIAN\nAPERITIF', 'APERITIVO\nITALIANO', 'APÉRITIF\nITALIEN', 'APERITIVO\nITALIANO', 'ITALIEN\nAPERITIF')),
    ('n_bibite', (40, 570, 344, 616), _C, ('ENERGY', 'ENERGÉTICA', 'ÉNERGIE', 'ENERGÉTICO', 'ENERGIE')), ('n_bibite', (560, 568, 766, 618), _C, ('WATER', 'AGUA', 'EAU', 'ÁGUA', 'WASSER')), ('n_bibite', (1066, 484, 1384, 552), _C, ('ORANGE', 'NARANJA', 'ORANGE', 'LARANJA', 'ORANGE')), ('n_bibite', (1066, 556, 1290, 630), _C, ('ZEST', 'VIVA', 'VIVE', 'VIVA', 'PUR')), ('n_bibite', (40, 852, 314, 904), (50, 46, 40), ('LEMONADE', 'LIMONADA', 'LIMONADE', 'LIMONADA', 'LIMONADE')),
    ('n_bibite', (1060, 784, 1376, 864), _C, ('MINT', 'MENTA', 'MENTHE', 'MENTA', 'MINZE')), ('n_bibite', (424, 166, 1130, 340), (38, 38, 48), ('DRINKS', 'BEBIDAS', 'BOISSONS', 'BEBIDAS', 'GETRÄNKE')),
    ('n_bancomat', (866, 54, 1050, 130), _S, ('INSERT\nCARD', 'INSERTE\nTARJETA', 'INSÉREZ\nCARTE', 'INSIRA\nCARTÃO', 'KARTE\nEINFÜHREN')), ('n_bancomat', (830, 548, 1140, 598), _S, ('ATM', 'CAJERO', 'BANQUE', 'CAIXA', 'BANKOMAT')),
    ('n_cabinati', (210, 60, 480, 138), _C, ('ROCKET', 'COHETE', 'FUSÉE', 'FOGUETE', 'RAKETE')), ('n_cabinati', (690, 48, 924, 158), _C, ('GRAND\nRACE', 'GRAN\nCARRERA', 'GRAND\nPRIX', 'GRANDE\nCORRIDA', 'GROSSER\nPREIS')), ('n_cabinati', (1182, 58, 1470, 122), _C, ('FISHERMAN', 'PESCADOR', 'PÊCHEUR', 'PESCADOR', 'FISCHER')),
    ('n_slot', (1134, 98, 1430, 196), _C, ('SPIN', 'GIRA', 'TOURNE', 'GIRA', 'DREHEN')),
)
CANCELLATE = (('n_cibo', (144, 756, 512, 856), (10, 80, 68)),)     # sulle icone le parole non si traducono: restano le foglie


def _posa():
    """Le scritte in fila, riga dopo riga, nella fascia libera in fondo alla tavola."""
    x, y, hi = 8, 2744, 0
    for k, (_, _, _, w, h) in sorted(SCRITTE.items(), key=lambda q: (-q[1][4], q[0])):
        if x + w > SIDE2 - 8:
            x, y, hi = 8, y + hi + 10, 0
        BOX3['i_' + k] = (x, y, x + w, y + h); x += w + 10; hi = max(hi, h)
    assert y + hi < SIDE2, y + hi


_posa()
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


def lettere(size):
    return ImageFont.truetype(str(FONT), size)


def scrivi(d, a, t, c, pieno=.86, alto=.7):
    """Una o due righe centrate nel riquadro, grandi quanto ci stanno."""
    if any(q in t for q in 'ÄÖÜÉÈÊÓÁÃÇÍ') and '\n' not in t: alto = min(alto, .58)   # posto per gli accenti
    righe = t.split('\n'); w, h = a[2] - a[0], a[3] - a[1]; n = int(h * 1.3 / len(righe)); passo = h * alto / len(righe)
    while n > 6:
        f = lettere(n); b = [f.getbbox(q, anchor='ls') for q in righe]; cap = -f.getbbox('H', anchor='ls')[1]
        if max(q[2] - q[0] for q in b) <= w * pieno and cap <= passo * (.98 if len(righe) == 1 else .86): break
        n -= 1
    y = (a[1] + a[3]) / 2 - passo * (len(righe) - 1) / 2 + cap / 2
    for q, r in zip(b, righe):
        d.text(((a[0] + a[2]) / 2 - (q[0] + q[2]) / 2, y), r, font=f, fill=c, anchor='ls'); y += passo


def togli(q, a, ink):
    """Cancella l'inchiostro nel riquadro: al suo posto il colore di fondo."""
    from scipy import ndimage
    p = np.asarray(q.crop(a)).astype(np.int16); k = np.abs(p - np.array(ink)).sum(-1) < 190; k = ndimage.binary_dilation(k, iterations=4); fondo = np.median(p[~k], 0); p[k] = fondo; q.paste(Image.fromarray(p.astype(np.uint8)), a[:2])


def pieno(q):
    """Il bianco dentro un disegno non e' sfondo: si scurisce appena, cosi' non viene riempito col colore vicino."""
    from scipy import ndimage
    p = np.asarray(q).copy(); l, _ = ndimage.label(p.min(-1) > 240); fuori = set(np.unique(np.concatenate([l[0], l[-1], l[:, 0], l[:, -1]]))) | {0}; k = ~np.isin(l, list(fuori)); p[k] = np.minimum(p[k], (240, 239, 234)); return Image.fromarray(p)


@functools.lru_cache(1)
def sheet3(lingua=''):
    im = Image.new('RGB', (SIDE2, SIDE2), 'white'); d = ImageDraw.Draw(im)
    for i, (n, _) in enumerate(TAVOLE3):
        q = scan(n)
        if n == 'n_bar':   # il listino non si usa: i prezzi li dice il gioco
            ImageDraw.Draw(q).rectangle((1118, 150, 1536, 880), fill='white')
        for m_, a, ink in CANCELLATE:
            if m_ == n: togli(q, a, ink)
        for m_, a, ink, t in DISEGNATE:
            if lingua and m_ == n:
                togli(q, a, ink); scrivi(ImageDraw.Draw(q), a, t[LINGUE.index(lingua)], ink, .96, .86)
        im.paste(pieno(q).resize((1365, 910), Image.LANCZOS), (i % 3 * 1365, i // 3 * 910))
    for k, (t, f, c, w, h) in SCRITTE.items():
        a = BOX3['i_' + k]; d.rectangle((a[0], a[1], a[2] - 1, a[3] - 1), fill=f); scrivi(d, a, TRADOTTE[k][LINGUE.index(lingua)] if lingua and k in TRADOTTE else t, c)
    return np.asarray(im)


def tavola(two):
    return sheet3() if two == 3 else sheet2() if two else sheet()


def quale(name):
    """Su quale delle tre tavole sta una grafica."""
    return 3 if name in BOX3 else 2 if name in BOX2 else 0


@functools.lru_cache(3)
def inked(two=False):
    return (255 - tavola(two).astype(np.int16)).max(-1) > (12 if two == 3 else 22)


def texture(size=2048, two=False, lingua=''):
    """Il bianco attorno prende il colore dell'etichetta vicina, cosi' da lontano i bordi non sbavano."""
    a = (sheet3(lingua) if two == 3 else tavola(two)).astype(np.float32); k = inked(two).copy()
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
    two = quale(name); side = SIDE2 if two else SIDE; x0, y0, x1, y1 = (BOX3 if two == 3 else BOX2 if two else BOX)[name]; k = inked(two); ys, xs = np.nonzero(k[y0:y1, x0:x1]); x0, x1, y0, y1 = x0 + xs.min(), x0 + xs.max(), y0 + ys.min(), y0 + ys.max()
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
        side, box = (SIDE2, BOX3[box]) if box in BOX3 else (SIDE2, BOX2[box]) if box in BOX2 else (SIDE, BOX[box])
    x0, y0, x1, y1 = box; return [(x / side, 1 - y / side) for x, y in ((x0 + 2, y1 - 2), (x1 - 2, y1 - 2), (x1 - 2, y0 + 2), (x0 + 2, y0 + 2))]


def paint_of(name):
    """Materiale che porta la grafica."""
    return ('Etichette', '', 'Etichette2', 'Etichette3')[quale(name)]
