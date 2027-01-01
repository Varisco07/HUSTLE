"""Oggetti dei negozi rifatti sulle tavole disegnate: prodotti con una marca, vetrine, cartellini. Il davanti guarda -z."""
import math as m, random
import numpy as np
from props import prop, Mesh, carve, stool
from kit import TAU, rounded
import etichette


def label(M, name, p, w, h=None, R=None, tilt=0, cone=0):
    """Etichetta ritagliata sul suo bordo. R: raggio del recipiente su cui si avvolge; senza, resta piatta. cone: quanto il raggio si stringe salendo."""
    rim, px, ratio = etichette.contour(name, (32 if w > .3 else 20) if R else 56 if w > .3 else 28); h = h or w / ratio; n = len(rim); c, s = m.cos(m.radians(tilt)), m.sin(m.radians(tilt))
    rings = (0., .2, .4, .6, .8, 1.) if R and w > .3 else (0., .55, 1.) if R else (0., 1.); pts, uv = [], []
    for k in rings:
        for u, v in (rim if k else [(0, 0)]):
            x, y = u * k * w / 2, v * k * h / 2; x, y = x * c - y * s, x * s + y * c
            pts.append((p[0] + (R - cone * y) * m.sin(x / R), p[1] + y, p[2] - (R - cone * y) * m.cos(x / R)) if R else (p[0] + x, p[1] + y, p[2])); uv.append(px((u * k, v * k)))
    f = [(0, 1 + i, 1 + (i + 1) % n) for i in range(n)]
    for j in range(len(rings) - 2):
        a, b = 1 + j * n, 1 + (j + 1) * n; f += [(a + i, b + i, b + (i + 1) % n, a + (i + 1) % n) for i in range(n)]
    M.add(pts, f, etichette.paint_of(name), bool(R), orient=False, uvs=[[uv[i] for i in q] for q in f])


def card(M, box, p, w, h):
    """Cartellino piatto preso da un riquadro della tavola."""
    q = [(p[0] - w / 2, p[1] - h / 2, p[2]), (p[0] + w / 2, p[1] - h / 2, p[2]), (p[0] + w / 2, p[1] + h / 2, p[2]), (p[0] - w / 2, p[1] + h / 2, p[2])]
    M.add(q, [(0, 1, 2, 3)], etichette.paint_of(box) if isinstance(box, str) else 'Etichette', False, orient=False, uvs=[etichette.corners(box)])


def tag(M, name, x, y, z, w=.1):
    """Cartellino del prezzo: targhetta con lo spessore, stampata davanti."""
    h = w / etichette.contour(name)[2]; slab(M, x - w / 2, y - h / 2, x + w / 2, y + h / 2, z - .008, z + .004, 'Crema', h * .3, .003); label(M, name, (x, y, z - .0095), w * .985, h * .97)


def slab(M, x0, y0, x1, y1, za, zb, mat, r=.03, edge=.008):
    """Lastra con angoli tondi e bordo davanti addolcito."""
    ring = lambda z, k: [(x, y, z) for x, y in rounded(x0 + k, y0 + k, x1 - k, y1 - k, max(.002, r - k), 5)]
    M.loft([ring(za, edge), ring(za + edge * .3, edge * .3), ring(za + edge, 0), ring(zb, 0)], mat)


def bezel(M, outer, inner, za, zb, mat, r=.04, ri=.03):
    """Cornice: anello fra due rettangoli tondi, con spessore."""
    a, b = rounded(*outer, r, 5), rounded(*inner, ri, 5); n = len(a); k = .006
    o2 = rounded(outer[0] + k, outer[1] + k, outer[2] - k, outer[3] - k, r - k, 5); i2 = rounded(inner[0] - k, inner[1] - k, inner[2] + k, inner[3] + k, ri + k, 5)
    v = [(x, y, zb) for x, y in a] + [(x, y, za + k) for x, y in a] + [(x, y, za) for x, y in o2] + [(x, y, za) for x, y in i2] + [(x, y, za + k) for x, y in b] + [(x, y, zb) for x, y in b]
    f = [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(5) for i in range(n)] + [(5 * n + i, 5 * n + (i + 1) % n, (i + 1) % n, i) for i in range(n)]
    M.add(v, f, mat, True)


# marca: recipiente, colore, larghezza dell'etichetta
DRINKS = dict(Spicchio=('can', 'Orange', .088), Lano=('jar', 'VetroPetrolio', .074), Brio=('can', 'Vino', .088), Moro=('jar', 'VetroBruno', .076), Onda=('can', 'Crema', .088), Cili=('jar', 'VetroVino', .076))


def drink(M, name, x, y, z, s=1., back=False):
    """Una bibita della citta': lattina o bottiglietta, sempre con la sua etichetta. back: seconda fila, si intravede soltanto."""
    kind, mat, w = DRINKS[name]
    if back:
        with M.at(x, y, z, s=s):
            M.lathe((0, 0, 0), [(.042, 0), (.042, .12), (.033, .134)] if kind == 'can' else [(.042, 0), (.042, .088), (.024, .118), (.026, .142)], mat, 8)
        return
    with M.at(x, y, z, s=s):
        if kind == 'can':
            M.lathe((0, 0, 0), [(.034, 0), (.0425, .009), (.0425, .122), (.036, .134)], mat, 14); M.lathe((0, .134, 0), [(.037, 0), (.037, .007), (.031, .007), (.031, .003)], 'Chrome', 14); label(M, name, (0, .066, 0), w, .098, .0438)
        else:
            M.lathe((0, 0, 0), [(.035, 0), (.0425, .009), (.0425, .088), (.036, .106), (.024, .118), (.024, .128)], mat, 14); M.lathe((0, .126, 0), [(.029, 0), (.029, .012), (.022, .019)], 'Ottone', 12); label(M, name, (0, .052, 0), w, .066, .0438)


@prop
def Vending():
    """Distributore di bibite: insegna, cinque ripiani con sei marche, molle, cartellini, gettoniera, tastiera, sportello."""
    M = Mesh('Vending'); r = random.Random(12); zf = -.375
    # corpo scavato: vano delle bibite e bocca di prelievo sono buchi veri
    body = Mesh('corpo'); ring = lambda z, k: [(x, y, z) for x, y in rounded(-.47 + k, .1 + k, .47 - k, 1.92 - k, .07 - k * .6, 6)]
    body.loft([ring(zf, .02), ring(zf + .006, .008), ring(zf + .02, 0), ring(.355, 0), ring(.375, .016)], 'Corallo')
    def hole(x0, y0, x1, y1, deep):
        q = Mesh('vano'); q.loft([[(x, y, z) for x, y in rounded(x0, y0, x1, y1, .03, 5)] for z in (zf - .1, zf + deep)], 'Interior'); return q, 'm'
    carve(M, body, [hole(-.411, .614, .255, 1.636, .36), hole(-.248, .346, .226, .497, .2)], 'Corallo')
    M.box((0, .075, 0), (.86, .06, .66), 'Petrolio', .015)
    for a in (-1, 1):
        for b in (-1, 1):
            M.box((a * .36, .03, b * .25), (.15, .06, .15), 'Petrolio', .012)
    # insegna
    slab(M, -.416, 1.692, .416, 1.874, zf - .022, zf + .02, 'Crema', .05); label(M, 'BIBITE', (0, 1.783, zf - .0245), .80, .165)
    bezel(M, (-.439, .584, .283, 1.666), (-.411, .614, .255, 1.636), zf - .024, zf + .012, 'Crema', .05, .03)
    M.add([(-.42, .6, zf + .004), (.262, .6, zf + .004), (.262, 1.65, zf + .004), (-.42, 1.65, zf + .004)], [(0, 1, 2, 3)], 'Pane', False, orient=False)
    M.box((-.078, 1.625, zf + .06), (.6, .012, .05), 'Bulb')
    # ripiani: ogni fila ha un ordine suo e qualche posto venduto
    names = list(DRINKS)
    for j in range(5):
        y = .652 + j * .192; row = names[:]; r.shuffle(row); gone = {(4, 1), (2, 5), (1, 2)}
        M.box((-.078, y - .012, zf + .17), (.655, .016, .26), 'Crema'); M.box((-.078, y - .006, zf + .035), (.655, .036, .02), 'Crema', .005)
        for i, n in enumerate(row):
            x = -.353 + i * .11
            for deep in ((.225,) if (j, i) in gone else (.11, .225)):
                drink(M, n, x, y - .003, zf + deep, 1.02, deep > .2 and (j, i) not in gone)
            M.tube([(x + .038 * m.sin(a), y + .02 - .024 * m.cos(a), zf + .06) for a in np.linspace(0, TAU, 13)], .0036, 'Chrome', 4)
        tag(M, 'f_p4', -.24, y - .004, zf + .024); tag(M, 'f_p4', .09, y - .004, zf + .024)
    # colonna dei comandi
    slab(M, .296, .614, .444, 1.65, zf - .022, zf + .01, 'Petrolio', .035); q = zf - .024
    slab(M, .322, 1.42, .418, 1.575, q - .01, q + .01, 'Steel', .014, .004); M.box((.37, 1.498, q - .011), (.014, .085, .006), 'Black', .004)
    for a in (-1, 1):
        for b in (-1, 1):
            M.ball((.37 + a * .036, 1.498 + b * .064, q - .01), (.006, .006, .004), 'Chrome', 8, 5)
    M.cyl((.392, 1.345, q + .01), (.392, 1.345, q - .032), .017, 'Chrome', n=12); M.box((.362, 1.337, q - .034), (.085, .022, .018), 'Steel', .008, tilt=(0, 14))
    for i in range(12):
        x, y = .3275 + i % 3 * .0425, 1.225 - i // 3 * .052; slab(M, x - .017, y - .021, x + .017, y + .021, q - .012, q + .008, 'Crema', .008, .004); card(M, etichette.key_box(i), (x, y, q - .0135), .024, .03)
    M.cyl((.37, .965, q + .01), (.37, .965, q - .02), .031, 'Orange', r2=.026, n=20)
    bezel(M, (.322, .755, .418, .875), (.334, .767, .406, .86), q - .03, q + .01, 'Steel', .014, .01); M.box((.37, .814, q - .006), (.078, .1, .006), 'Black'); M.box((.37, .785, q - .024), (.074, .036, .006), 'Steel', .002, tilt=(16, 0))
    # sportello, adesivi, feritoie, onda sui fianchi
    bezel(M, (-.284, .31, .262, .533), (-.248, .346, .226, .497), zf - .026, zf + .012, 'Crema', .05, .025); M.box((-.011, .425, zf + .03), (.47, .135, .008), 'Fondo', .003, tilt=(-14, 0))
    label(M, 'Aranciata', (-.352, .272, zf - .0015), .168, None, tilt=5); label(M, 'Limonata', (.352, .27, zf - .0015), .172, None, tilt=-4)
    for s in (-1, 1):
        for k in range(4):
            M.box((s * .4695, .33 + k * .062, .2), (.006, .022, .17), 'Fondo', .002)
        wave = lambda t: .98 + .56 * (3 * t * t - 2 * t * t * t); T = np.linspace(0, 1, 15)
        for lo, hi, mt in ((0, .09, 'Crema'), (.09, .19, 'Yellow'), (.19, .26, 'Crema')):
            g = [[(s * .4722, wave(t) - k * (1 + .5 * t), -.352 + t * .704) for t in T] for k in (lo, hi)]; M.sheet(g, mt, False, flip=s > 0)
    M.solid((0, .96, 0), (.96, 1.92, .76)); return M


# bottiglie del frigo: contenitore, colori, tappo, etichetta e sua larghezza, altezza a cui sta
COLD = dict(Latte=('milk', 'White', 'Red', .092, .085), Onda=('pet', 'VetroAcqua', 'Chrome', .094, .10), Spicchio=('juice', 'Citrus', 'Chrome', .08, .075), Lano=('neck', 'VetroVerde', 'Ottone', .072, .068), Cili=('neck', 'VetroVino', 'Ottone', .072, .068), Moro=('neck', 'VetroBruno', 'Ottone', .078, .068), Brio=('tall', 'Vino', 'Chrome', .092, .088))
SHAPE = dict(milk=[(.042, 0), (.05, .01), (.05, .145), (.044, .17), (.029, .2), (.028, .222)], juice=[(.042, 0), (.05, .01), (.05, .135), (.042, .165), (.029, .196)], neck=[(.036, 0), (.043, .01), (.043, .118), (.036, .142), (.02, .178), (.018, .222)],
             pet=[(.04, 0), (.049, .012), (.049, .045), (.049, .155), (.045, .163), (.049, .171), (.045, .18), (.048, .188), (.036, .212), (.02, .232), (.02, .245)], tall=[(.04, 0), (.048, .01), (.048, .165), (.04, .178)])


def bottle(M, name, x, y, z, s=1., back=False):
    """Una bottiglia fresca. back: seconda fila, solo la sagoma."""
    kind, mat, cap, w, at = COLD[name]; prof = SHAPE[kind]; R = max(q[0] for q in prof); top, rt = prof[-1][1], prof[-1][0]
    with M.at(x, y, z, s=s):
        if back:
            M.lathe((0, 0, 0), [(R, 0), (R, top * .62), (rt, top + .015)], mat, 8); return
        M.lathe((0, 0, 0), prof, mat, 14)
        if kind == 'juice':   # il succo si ferma sotto il collo
            M.lathe((0, .196, 0), [(.029, 0), (.028, .026)], 'VetroAcqua', 14); top += .026
        if kind == 'tall':
            M.lathe((0, top, 0), [(.041, 0), (.041, .008), (.034, .008), (.034, .004)], 'Chrome', 14)
        else:
            M.lathe((0, top - .002, 0), [(rt + .005, 0), (rt + .005, .013), (rt, .02)], cap, 12)
        label(M, 'f_' + name, (0, at, 0), w, None, R + .0013)


@prop
def Fridge():
    """Frigo a vetro: insegna, maniglione, tubo acceso, quattro ripiani di bottiglie diverse, brina agli angoli, griglia del motore."""
    M = Mesh('Fridge'); zf = -.35; r = random.Random(5)
    body = Mesh('corpo'); ring = lambda z, k: [(x, y, z) for x, y in rounded(-.42 + k, .055 + k, .42 - k, 2.0 - k, .075 - k * .6, 6)]
    body.loft([ring(zf, .02), ring(zf + .006, .008), ring(zf + .02, 0), ring(.33, 0), ring(.35, .016)], 'Petrolio')
    q = Mesh('vano'); q.loft([[(x, y, z) for x, y in rounded(-.322, .333, .332, 1.694, .04, 5)] for z in (zf - .1, zf + .5)], 'Interior'); carve(M, body, [(q, 'm')], 'Petrolio')
    for a in (-1, 1):
        for b in (-1, 1):
            M.box((a * .33, .03, b * .25), (.11, .07, .11), 'Petrolio', .014)
    slab(M, -.372, 1.776, .372, 1.952, zf - .022, zf + .02, 'Crema', .07); label(M, 'f_FRESCO', (0, 1.864, zf - .0245), .73, .15)
    # porta: cornice, vetro, maniglia, cerniere
    bezel(M, (-.386, .28, .39, 1.752), (-.322, .333, .332, 1.694), zf - .03, zf + .012, 'Crema', .06, .04)
    M.add([(-.33, .32, zf - .004), (.34, .32, zf - .004), (.34, 1.705, zf - .004), (-.33, 1.705, zf - .004)], [(0, 1, 2, 3)], 'Pane', False, orient=False)
    M.tube([(-.366, .82, zf - .028), (-.366, .826, zf - .062), (-.366, .85, zf - .078), (-.366, 1.19, zf - .078), (-.366, 1.214, zf - .062), (-.366, 1.22, zf - .028)], .022, 'Orange', 10)
    for y in (.47, 1.62):
        M.box((.396, y, zf - .012), (.034, .1, .04), 'Steel', .008); M.cyl((.412, y - .054, zf - .03), (.412, y + .054, zf - .03), .009, 'Chrome', n=8)
    M.cyl((-.2, 1.665, zf + .07), (.21, 1.665, zf + .07), .011, 'Bulb', n=10); M.box((.005, 1.682, zf + .07), (.46, .012, .035), 'Steel', .004)
    rows = (('f_p4', 1.32, ('Latte', 'Latte', 'Latte', None, 'Onda', 'Onda')), ('f_p2', .985, ('Spicchio', 'Spicchio', 'Lano', None, 'Latte', 'Spicchio')), ('f_p3', .672, ('Brio', 'Brio', None, 'Cili', 'Lano', 'Brio')), ('f_p5', .352, ('Moro', 'Moro', None, None, 'Onda', 'Onda')))
    for price, y, row in rows:
        M.box((.005, y - .01, zf + .24), (.65, .016, .4), 'Crema'); M.box((.005, y - .012, zf + .045), (.65, .026, .016), 'Crema', .004)
        M.tube([(-.31, y, zf + .045), (-.31, y + .036, zf + .045), (.32, y + .036, zf + .045), (.32, y, zf + .045)], .0045, 'Crema', 5)
        for i in range(1, 9):
            M.cyl((-.31 + i * .07, y, zf + .045), (-.31 + i * .07, y + .036, zf + .045), .003, 'Crema', n=5)
        for i, n in enumerate(row):
            x = -.25 + i * .102
            if n:
                bottle(M, n, x, y - .002, zf + .115 + r.uniform(-.006, .01), 1.0); bottle(M, n, x, y - .002, zf + .23, 1.0, True)
        tag(M, price, .005, y + .004, zf + .036, .1)
    # brina: aghi corti che partono dagli angoli del vetro
    for cx, cy, a0 in ((-.32, 1.692, -90), (.33, 1.692, 180), (-.32, .335, 0), (.33, .335, 90)):
        for k in range(17):
            a = m.radians(a0 + 3 + k * 5.2); l = r.uniform(.035, .1) * (1.25 if k in (0, 1, 15, 16) else .8); u, v = m.cos(a), m.sin(a); w = .0042
            M.add([(cx - v * w, cy + u * w, zf - .0055), (cx + v * w, cy - u * w, zf - .0055), (cx + u * l, cy + v * l, zf - .0055)], [(0, 1, 2)], 'Snow', False, orient=False); M.add([(cx - v * w, cy + u * w, zf - .0055), (cx + v * w, cy - u * w, zf - .0055), (cx + u * l, cy + v * l, zf - .0055)], [(2, 1, 0)], 'Snow', False, orient=False)
    # griglia del motore e onda sui fianchi
    slab(M, -.35, .088, .354, .257, zf - .02, zf + .02, 'Crema', .035)
    for k in range(3):
        M.box((.002, .122 + k * .05, zf - .021), (.61, .022, .006), 'Fondo', .009)
    for s in (-1, 1):
        wave = lambda t: .98 + .5 * (3 * t * t - 2 * t * t * t); T = np.linspace(0, 1, 15)
        for lo, hi, mt in ((0, .09, 'Crema'), (.09, .19, 'Yellow'), (.19, .26, 'Crema')):
            g = [[(s * .4222, wave(t) - k * (1 + .5 * t), -.328 + t * .656) for t in T] for k in (lo, hi)]; M.sheet(g, mt, False, flip=s > 0)
    M.solid((0, 1.0, 0), (.86, 2.0, .72)); return M


# liquori: sagoma, vetro, larghezza dell'etichetta, a che altezza sta, scala
SPIRIT = dict(Colle=('wine', 'VetroBottiglia', .098, .115), Erbe=('flask', 'VetroBruno', .1, .09), Vetta=('tall', 'VetroChiaro', .092, .135), Sera=('round', 'VetroVino', .1, .115), Spicchio=('round', 'Citrus', .1, .115),
              Cili=('round', 'Vino', .1, .115), Radice=('flask', 'Interior', .1, .09), Olmo=('wine', 'VetroOliva', .092, .11), Alba=('flask', 'VetroAcqua', .102, .085), Vela=('round', 'Ambra', .098, .11))
GLASS = dict(wine=[(.052, 0), (.06, .012), (.06, .2), (.045, .235), (.022, .265), (.02, .335)], flask=[(.058, 0), (.066, .012), (.066, .15), (.052, .178), (.024, .195), (.022, .245)],
             tall=[(.048, 0), (.056, .012), (.056, .2), (.042, .23), (.02, .25), (.018, .36)], round=[(.052, 0), (.06, .012), (.06, .185), (.046, .222), (.024, .24), (.022, .3)])


def spirit(M, name, x, y, z, s=1.):
    """Bottiglia da bar col tappo di sughero e la sua etichetta."""
    kind, mat, w, at = SPIRIT[name]; prof = GLASS[kind]; top, rt = prof[-1][1], prof[-1][0]; R = max(q[0] for q in prof)
    with M.at(x, y, z, s=s):
        M.lathe((0, 0, 0), prof, mat, 16); M.lathe((0, top - .012, 0), [(rt + .005, 0), (rt + .005, .012)], mat, 14)
        if kind == 'wine':
            M.lathe((0, top - .06, 0), [(rt + .003, 0), (rt + .003, .058)], 'Vino' if name == 'Colle' else 'VetroOliva', 14)
        M.lathe((0, top, 0), [(rt - .002, 0), (rt + .005, .006), (rt + .005, .034), (rt, .038)], 'Sughero', 12); label(M, 'b_' + name, (0, at, 0), w, None, R + .0013)


def tumbler(M, x, y, z, s=1.):
    M.lathe((x, y, z), [(.03 * s, 0), (.036 * s, .085 * s), (.033 * s, .085 * s), (.028 * s, .012 * s)], 'Pane', 12)


def pile(M, x, y, z, s=1.):
    """Bicchieri capovolti a piramide."""
    for i, j in ((-.5, 0), (.5, 0), (0, 1)):
        M.lathe((x + i * .078 * s, y + j * .087 * s, z), [(.037 * s, 0), (.031 * s, .085 * s)], 'Pane', 12)


def espresso(M):
    """Macchina del caffe' smaltata: manometro, gruppo, lancia del vapore, tazzine al caldo."""
    M.soft((0, .235, .02), (.6, .4, .36), 'Corallo', .2); M.soft((0, .39, -.03), (.62, .16, .38), 'Corallo', .35); M.box((0, .045, -.12), (.56, .06, .34), 'Crema', .02); M.box((0, .078, -.14), (.5, .008, .24), 'Steel')
    M.cyl((.02, .39, -.215), (.02, .39, -.232), .05, 'Chrome', n=20); M.cyl((.02, .39, -.232), (.02, .39, -.235), .042, 'White', n=20); M.box((.03, .4, -.2365), (.005, .036, .002), 'Red', tilt=(0, -40))
    for x in (-.2, -.13):
        M.cyl((x, .39, -.215), (x, .39, -.232), .018, 'Crema', n=12)
    M.cyl((0, .31, -.12), (0, .25, -.12), .05, 'Chrome', n=16); M.cyl((0, .25, -.12), (0, .225, -.12), .042, 'Steel', n=16); M.tube([(0, .24, -.16), (.02, .232, -.27), (.03, .225, -.32)], .017, 'Black', 8)
    M.tube([(.31, .38, -.1), (.36, .37, -.12), (.375, .26, -.14), (.37, .12, -.15)], .011, 'Chrome', 8); M.ball((.31, .38, -.1), .022, 'Chrome', 10, 7)
    for i in range(4):
        for j in range(2):
            M.lathe((-.2 + i * .125, .464, -.06 + j * .13), [(.03, 0), (.043, .012), (.046, .062), (.04, .062), (.034, .02)], 'White', 12)
    for a in (-1, 1):
        M.box((a * .24, .012, 0), (.06, .026, .26), 'Black', .006)


@prop
def Bar():
    """Bancone e bottigliera: noce, graniglia e ottone. Fra i due resta il corridoio di chi serve."""
    M = Mesh('Bar')
    M.prism(rounded(-1.95, -.3, 1.95, .34, .24, 7), 0, .1, 'WoodDark'); M.prism(rounded(-2.02, -.36, 2.02, .36, .3, 9), .1, 1.0, 'Noce')
    for i in range(31):
        M.box((-1.725 + i * .115, .55, -.365), (.1, .84, .034), 'Noce', .012)
    top = rounded(-2.13, -.5, 2.13, .43, .38, 10); ring = lambda k, y: [(x * (1 - k / 2.13), y, (z + .035) * (1 - k / .465) - .035) for x, z in top]
    M.loft([ring(.02, .995), ring(0, 1.012), ring(0, 1.07), ring(.018, 1.085)], 'Graniglia')
    # l'onda, dipinta sulle doghe
    T = np.linspace(0, 1, 26); base_ = lambda t: .45 + .02 * t + .2 * (3 * t * t - 2 * t * t * t); tall = lambda t: .012 + .34 * (3 * t * t - 2 * t * t * t) ** .8
    for lo, hi, mt in ((0, .4, 'Yellow'), (.4, .74, 'Petrolio'), (.74, 1., 'Crema')):
        M.sheet([[(-.55 + t * 2.0, base_(t) - tall(t) * .35 + tall(t) * k, -.3845) for t in T] for k in (hi, lo)], mt, False, flip=True)
    # poggiapiedi d'ottone con le sue fascette
    M.tube([(-2.05, .2, -.1), (-2.0, .2, -.36), (-1.8, .2, -.53), (1.8, .2, -.53), (2.0, .2, -.36), (2.05, .2, -.1)], .03, 'Ottone', 12)
    for x in (-1.5, -.5, .5, 1.5):
        M.box((x, .2, -.46), (.05, .085, .19), 'Ottone', .016)
    # bottigliera: cornice stondata, fondo verde, due ripiani illuminati
    outer, inner = (-2.0, .9, 2.0, 2.56), (-1.86, .97, 1.86, 2.45); a, b = rounded(*outer, .34, 9), rounded(*inner, .24, 9); n = len(a)
    ring = lambda q, k, z: [(x * (1 - k / 2), 1.73 + (y - 1.73) * (1 - k / .83), z) for x, y in q]
    seq = [ring(a, 0, 1.68), ring(a, 0, 1.17), ring(a, .02, 1.15), ring(b, -.012, 1.15), ring(b, 0, 1.165), ring(b, 0, 1.6)]
    M.add([p for q in seq for p in q], [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(5) for i in range(n)], 'Noce', True)
    M.prism([(x, y) for x, y in rounded(-1.9, .93, 1.9, 2.49, .26, 9)], 1.59, 1.67, 'Petrolio', 'z')
    M.box((0, .46, 1.4), (3.9, .9, .5), 'Noce', .03); M.box((0, .93, 1.37), (4.04, .06, .6), 'Noce', .02)
    for i in range(5):
        slab(M, -1.86 + i * .76, .1, -1.18 + i * .76, .84, 1.135, 1.16, 'Petrolio', .04); M.ball((-1.25 + i * .76, .5, 1.125), .022, 'Ottone', 10, 7)
    names = [['Colle', 'Erbe', 'Vetta', None, 'Sera', 'Spicchio', 'Colle', 'Radice', None, 'Olmo', 'Vetta', 'Erbe', 'Alba', 'Vela'], ['Cili', None, 'Radice', 'Olmo', 'Alba', 'Vela', 'Sera', None, 'Spicchio', 'Colle', 'Erbe', 'Cili', None, 'Vetta']]
    for k, y in enumerate((1.5, 1.99)):
        w = 3.72 if k == 0 else 3.7
        M.box((0, y - .022, 1.4), (w, .044, .38), 'Noce', .01); M.tube([(-w / 2 + .05, y, 1.235), (-w / 2 + .05, y + .055, 1.235), (w / 2 - .05, y + .055, 1.235), (w / 2 - .05, y, 1.235)], .009, 'Ottone', 8)
        for i in range(1, 5):
            M.cyl((-w / 2 + .05 + i * (w - .1) / 5, y, 1.235), (-w / 2 + .05 + i * (w - .1) / 5, y + .055, 1.235), .006, 'Ottone', n=6)
        for i, q in enumerate(names[k]):
            x = -1.66 + i * .2555
            if q:
                spirit(M, q, x, y, 1.36, 1.12)
            else:
                pile(M, x, y, 1.36, 1.1)
        for x in (-1.2, 0, 1.2):
            M.box((x, y + (.445 if k == 0 else .437), 1.25), (.75, .014, .03), 'Bulb', .004)
    # calici appesi
    for x in (-.24, -.12, 0, .12, .24):
        M.lathe((x, 2.235, 1.3), [(.03, 0), (.042, .05), (.03, .1), (.006, .12), (.006, .17), (.034, .176)], 'Pane', 12)
    M.tube([(-.32, 2.412, 1.3), (.32, 2.412, 1.3)], .007, 'Ottone', 6)
    with M.at(-1.3, .96, 1.36):
        espresso(M)
    for x in (-.55, -.3, .95):
        pile(M, x, .96, 1.36, 1.1)
    # sul banco: tovaglioli, bicchieri, sottobicchieri, tazzine
    with M.at(.98, 1.085, .02, 8):
        M.box((0, .1, 0), (.17, .2, .15), 'Petrolio', .025); bezel(M, (-.082, .015, .082, .19), (-.06, .035, .06, .168), -.09, -.07, 'Chrome', .03, .02); M.box((0, .1, -.076), (.115, .13, .006), 'White'); M.box((0, .206, 0), (.12, .018, .1), 'White', .006)
    for x, z, on in ((-1.0, -.16, 0), (.0, -.2, 1), (.36, -.14, 1), (.62, -.22, 0)):
        M.cyl((x, 1.085, z), (x, 1.091, z), .062, 'Crema', n=24)
        rim, px, _ = etichette.contour('b_stella', 24); q = [(x, 1.0918, z)] + [(x + u * .061, 1.0918, z + v * .061) for u, v in rim]; uv = [px((0, 0))] + [px(e) for e in rim]
        M.add(q, [(0, 1 + i, 1 + (i + 1) % 24) for i in range(24)], 'Etichette', False, orient=False, uvs=[[uv[0], uv[1 + i], uv[1 + (i + 1) % 24]] for i in range(24)])
        if on:
            tumbler(M, x, 1.092, z, 1.25)
    for i in range(2):
        x = -1.55 + i * .3; M.lathe((x, 1.085, -.12), [(.062, 0), (.066, .008), (.03, .012)], 'White', 18); M.lathe((x, 1.095, -.12), [(.026, 0), (.04, .05), (.035, .05), (.024, .012)], 'White', 16)
    for i in range(3):
        stool(M, -1 + i * 1, -.86)
    M.solid((0, .6, -.03), (4.2, 1.2, .9)); M.solid((0, 1.1, 1.4), (4.04, 2.2, .6)); return M


def plate(M, poly, za, zb, mat, edge=.012):
    """Solido da una sagoma vista di fronte, con i bordi addolciti davanti e dietro."""
    cx, cy = np.mean(poly, 0); w = max(abs(x - cx) for x, _ in poly); ring = lambda z, k: [(cx + (x - cx) * (1 - k / w), cy + (y - cy) * (1 - k / w), z) for x, y in poly]
    M.loft([ring(za, edge), ring(za + edge * .35, edge * .3), ring(za + edge, 0), ring(zb - edge, 0), ring(zb, edge)], mat)


def bag(M, w, h, d, mat, pinch=.2):
    """Busta: fondo pieno, pancia, cima schiacciata e saldata."""
    ring = lambda y, a, b, q: [(x, y, z) for x, z in rounded(-w * a / 2, -d * b / 2, w * a / 2, d * b / 2, min(w * a, d * b) * q, 3)]
    M.loft([ring(0, .9, .84, .2), ring(.012, .98, .96, .24), ring(h * .4, 1, 1, .26), ring(h * .8, .98, .84, .3), ring(h * .93, .97, pinch, .4), ring(h, .97, pinch * .8, .4)], mat)


# spesa: larghezza che occupa sul ripiano, cartellino
FOOD = dict(Grano=(.118, 's_p4'), Biscotti=(.15, 's_p3'), Rosso=(.124, 's_p3'), Tosto=(.142, 's_p5'), Ulivo=(.112, 's_p7'), Lindo=(.205, 's_p7'))


def food(M, name, x, y, z, back=False, yaw=0, s=1.):
    """Un prodotto della spesa, il davanti verso -z. back: seconda fila, senza grafica."""
    with M.at(x, y, z, yaw, s):
        if back:   # si intravede appena: basta la sagoma
            w, h, mat, cap = dict(Grano=(.106, .3, 'Ocra', None), Biscotti=(.134, .23, 'Crema', None), Tosto=(.126, .205, 'Caffe', None), Rosso=(.1, .19, 'Rosso', None), Ulivo=(.086, .2, 'VetroBottiglia', 'Ottone'), Lindo=(.17, .2, 'Turchese', 'Corallo'))[name]
            M.box((0, h / 2, 0), (w, h, .07), mat, 0)
            if cap:
                M.cyl((0, h, 0), (0, h + (.1 if name == 'Ulivo' else .05), 0), .018 if name == 'Ulivo' else .027, cap, n=8)
            return
        if name == 'Grano':      # pacco di pasta: scatola alta, tetto a spiovente
            slab(M, -.054, 0, .054, .27, -.035, .035, 'Ocra', .006, .004); M.prism([(-.035, .268), (.035, .268), (.004, .3), (-.004, .3)], -.053, .053, 'Ocra', 'x'); M.box((0, .305, 0), (.106, .02, .008), 'Ocra')
            label(M, 's_Grano', (0, .137, -.0362), .106, .262)
        elif name == 'Biscotti':
            bag(M, .14, .235, .075, 'Crema'); label(M, 's_Biscotti', (0, .101, -.039), .126, .182)
        elif name == 'Tosto':    # caffe' sottovuoto, piega in cima
            slab(M, -.064, 0, .064, .2, -.038, .038, 'Caffe', .012, .008); M.box((0, .203, 0), (.12, .012, .05), 'Caffe', .004); M.box((0, .211, -.004), (.118, .008, .03), 'Ocra', .003); label(M, 's_Tosto', (0, .1, -.0392), .122, .19)
        elif name == 'Rosso':    # barattolo di pelati con i due cerchi di latta
            M.lathe((0, 0, 0), [(.052, 0), (.057, .004), (.057, .012), (.054, .016)], 'Chrome', 14); M.lathe((0, .014, 0), [(.054, 0), (.054, .17)], 'Rosso', 16); M.lathe((0, .182, 0), [(.054, 0), (.057, .003), (.057, .012), (.052, .014), (.05, .008)], 'Chrome', 14)
            label(M, 's_Rosso', (0, .099, 0), .112, .165, .0553)
        elif name == 'Ulivo':
            M.prism(rounded(-.044, -.044, .044, .044, .018, 3), 0, .19, 'VetroBottiglia'); M.loft([[(x, y, q) for x, q in rounded(-a, -a, a, a, a * k, 3)] for y, a, k in ((.19, .044, .41), (.212, .036, .7), (.228, .019, .98), (.272, .017, .98))], 'VetroBottiglia')
            M.lathe((0, .27, 0), [(.021, 0), (.021, .03), (.018, .034)], 'Ottone', 12); label(M, 's_Ulivo', (0, .097, -.0452), .082, .13)
        else:                    # detersivo: tanica con il manico vero
            p = [(-.092, .012), (-.08, 0), (.08, 0), (.092, .012), (.094, .055), (.062, .075), (.058, .15), (.066, .176), (.05, .205), (.026, .222), (-.03, .222), (-.062, .2), (-.086, .15), (-.094, .08)]
            plate(M, p, -.045, .045, 'Turchese', .01); M.tube([(.05, .192, 0), (.082, .176, 0), (.094, .14, 0), (.096, .09, 0), (.088, .05, 0)], .0145, 'Turchese', 6); M.lathe((-.002, .22, 0), [(.027, 0), (.028, .006), (.028, .036), (.024, .042)], 'Corallo', 12)
            label(M, 's_Lindo', (-.017, .098, -.0462), .118, .155)


def row(M, items, y, z, side, x0, deep=.1, tags=0., second=True):
    """Fila di prodotti da sinistra a destra di chi guarda; None = posto vuoto. Un cartellino per ogni gruppo."""
    x, group = x0, []; put = lambda q: (q if side < 0 else -q); yaw = 0 if side < 0 else 180
    def close():
        if group and tags:
            with M.at(put((group[0][1] + group[-1][1]) / 2), 0, 0, yaw):
                tag(M, FOOD[group[0][0]][1], 0, y - .012, tags, .1)
        group.clear()
    for n in items:
        if n is None:
            close(); x += .1; continue
        if group and group[-1][0] != n:
            close()
        w = FOOD[n][0]; q = x + w / 2; food(M, n, put(q), y, z, yaw=yaw)
        if second:
            food(M, n, put(q), y, z - side * deep, True, yaw)
        group.append((n, q)); x += w + .012
    close()


def flank(M, x, z0, z1, y0, y1, bands):
    """Archi di colore sul fianco, che salgono dal davanti e si allargano verso il fondo."""
    s = 1 if x > 0 else -1; T = np.linspace(0, 1, 15); up = lambda t: y0 + (y1 - y0) * m.sin(t * m.pi / 2) ** .8; tall = lambda t: .02 + .42 * t
    for lo, hi, mt in bands:
        M.sheet([[(x, up(t) - tall(t) * k, z0 + t * (z1 - z0)) for t in T] for k in (lo, hi)], mt, False, flip=s > 0)


@prop
def Shelf():
    """Gondola da negozio a due facce: cornice smaltata, fondo verde, ripiani di legno, prodotti con la loro marca."""
    M = Mesh('Shelf'); a, b = rounded(-1.02, .1, 1.02, 1.88, .15, 7), rounded(-.965, .15, .965, 1.825, .1, 7); n = len(a); shrink = lambda q, k: [(x * (1 - k / 1.0), .99 + (y - .99) * (1 - k / .87)) for x, y in q]
    seq = [(shrink(a, .012), -.36), (a, -.345), (a, .345), (shrink(a, .012), .36), (shrink(b, -.012), .36), (b, .345), (b, -.345), (shrink(b, -.012), -.36)]
    M.add([(x, y, z) for q, z in seq for x, y in q], [(j * n + i, j * n + (i + 1) % n, (j + 1) % 8 * n + (i + 1) % n, (j + 1) % 8 * n + i) for j in range(8) for i in range(n)], 'Crema', True)
    M.box((0, .99, 0), (1.95, 1.7, .03), 'Petrolio')
    for x in (-.88, .88):
        for z in (-.27, .27):
            M.cyl((x, .03, z), (x, .115, z), .05, 'Crema', n=14); M.cyl((x, 0, z), (x, .035, z), .055, 'Fondo', n=14)
    fronte = (['Lindo'] * 4 + [None] + ['Lindo'] * 3 + [None], ['Ulivo'] * 5 + [None] + ['Grano'] * 5 + ['Ulivo'] * 3, ['Rosso'] * 5 + [None, None] + ['Tosto'] * 5, ['Grano'] * 6 + ['Biscotti'] * 6)
    retro = (['Lindo'] * 3 + [None] + ['Rosso'] * 4 + [None] + ['Ulivo'] * 3, ['Biscotti'] * 5 + [None] + ['Tosto'] * 5, ['Grano'] * 5 + [None] + ['Ulivo'] * 3 + ['Grano'] * 4, ['Tosto'] * 4 + [None] + ['Rosso'] * 4 + [None] + ['Biscotti'] * 3)
    for k, y in enumerate((.225, .635, 1.035, 1.435)):
        for q, plan in ((-1, fronte), (1, retro)):
            M.box((0, y - .012, q * .185), (1.93, .024, .34), 'Noce'); M.box((0, y - .022, q * .345), (1.945, .064, .026), 'Noce', .008); row(M, plan[k], y, q * .275, q, -.92, tags=-.36)
    for s in (-1, 1):
        flank(M, s * 1.0215, -.33, .33, .4, 1.62, ((0, .42, 'Yellow'), (.42, .55, 'Crema'), (.55, 1., 'Orange')))
        for y in (.24, .99, 1.72):
            for z in (-.3, .3):
                M.ball((s * 1.02, y, z), (.005, .011, .011), 'Chrome', 8, 5)
    M.solid((0, .95, 0), (2.04, 1.88, .72)); return M


@prop
def WallShelf():
    """Mensole a muro: tre assi stondate su staffe di ferro, con ringhierina d'ottone e prodotti di marca."""
    M = Mesh('WallShelf')
    for s in (-.7, .7):
        M.box((s, .42, .05), (.05, 1.3, .14), 'WoodDark', .01)
    for y, items in ((0, ['Lindo'] * 3 + [None] + ['Ulivo'] * 3 + [None] + ['Rosso'] * 2), (.5, ['Tosto'] * 4 + [None, None] + ['Rosso'] * 4), (1.0, ['Ulivo'] * 3 + [None] + ['Tosto'] * 3 + [None] + ['Biscotti'] * 3)):
        M.box((0, y, -.16), (1.7, .045, .32), 'Noce', .015); M.tube([(-.84, y + .02, -.3), (-.84, y + .06, -.3), (.84, y + .06, -.3), (.84, y + .02, -.3)], .007, 'Ottone', 8)
        for s in (-.7, .7):
            M.tube([(s, y - .02, -.27), (s, y - .1, -.2), (s, y - .19, -.06), (s, y - .21, -.012)], .014, 'Iron', 8); M.cyl((s, y - .24, -.012), (s, y - .0, -.012), .014, 'Iron', n=8)
        row(M, items, y + .023, -.2, -1, -.78, second=False)
    return M


def whirl(M, cx, cy, prof, mat, n=36):
    """Profilo (raggio, z) fatto girare attorno all'asse che guarda chi sta davanti: oblo', ghiere, manopole."""
    v = [(cx + r * m.sin(i * TAU / n), cy + r * m.cos(i * TAU / n), z) for r, z in prof for i in range(n)]
    M.add(v, [(j * n + i, (j + 1) * n + i, (j + 1) * n + (i + 1) % n, j * n + (i + 1) % n) for j in range(len(prof) - 1) for i in range(n)], mat, True, orient=False)


@prop
def Washer():
    """Lavatrice a gettoni: cassetto, manopola, gettoniera, istruzioni, oblo' bombato con acqua e schiuma. Il bucato (Drum) gira dietro il vetro, a .59 da terra."""
    M = Mesh('Washer'); zf = -.35; cy = .59; r = random.Random(9)
    body = Mesh('corpo'); ring = lambda z, k: [(x, y, z) for x, y in rounded(-.38 + k, .085 + k, .38 - k, 1.36 - k, .04 - k * .5, 5)]
    body.loft([ring(zf, .014), ring(zf + .005, .005), ring(zf + .015, 0), ring(.355, 0), ring(.37, .012)], 'Crema'); hole = Mesh('vano'); hole.cyl((0, cy, zf - .1), (0, cy, -.06), .25, 'Interior', n=36); carve(M, body, [(hole, 'm')], 'Crema')
    lid = lambda y, k: [(x, y, z) for x, z in rounded(-.4 + k, -.38 + k, .4 - k, .39 - k, .06 - k * .3, 6)]; M.loft([lid(1.31, .012), lid(1.318, 0), lid(1.375, 0), lid(1.398, .006), lid(1.414, .02), lid(1.422, .042), lid(1.425, .07)], 'Petrolio'); M.box((0, 1.092, zf - .001), (.75, .005, .004), 'Ocra')
    for x in (-.28, .28):
        for z in (-.25, .27):
            M.cyl((x, .03, z), (x, .1, z), .044, 'Fondo', n=14); M.cyl((x, 0, z), (x, .034, z), .05, 'Black', n=14)
    # cassetto del detersivo, manopola, gettoniera
    slab(M, -.345, 1.112, -.112, 1.3, zf - .016, zf + .01, 'Crema', .022); card(M, etichette.TRATTO['misurino'], (-.228, 1.244, zf - .0175), .118, .087); slab(M, -.31, 1.13, -.147, 1.178, zf - .021, zf, 'Orange', .014, .005)
    card(M, etichette.TRATTO['ghiera'], (.017, 1.222, zf - .0015), .222, .142); whirl(M, .017, 1.178, [(0, zf - .045), (.05, zf - .045), (.058, zf - .038), (.063, zf - .008), (.063, zf)][::-1], 'Crema', 28); M.box((.024, 1.196, zf - .046), (.018, .05, .012), 'Orange', .005, tilt=(0, -22))
    q = zf - .014; slab(M, .148, 1.112, .35, 1.306, q, zf + .01, 'Steel', .016, .005)
    for x in (.164, .334):
        for y in (1.128, 1.29):
            M.ball((x, y, q), (.007, .007, .004), 'Chrome', 8, 5)
    M.box((.213, 1.24, q), (.011, .075, .006), 'Black', .003); label(M, 'l_p4', (.288, 1.246, q - .0015), .074); M.cyl((.213, 1.16, q + .004), (.213, 1.16, q - .008), .02, 'Chrome', n=16); M.box((.213, 1.157, q - .009), (.006, .018, .003), 'Black'); M.ball((.213, 1.165, q - .008), (.006, .006, .003), 'Black', 8, 5)
    M.cyl((.29, 1.16, q + .004), (.29, 1.16, q - .02), .026, 'Orange', r2=.022, n=18); label(M, 'l_guida', (0, 1.005, zf - .0015), .5)
    # oblo': guarnizione verde, ghiera d'acciaio, vetro bombato
    whirl(M, 0, cy, [(.325, zf + .01), (.325, zf - .022), (.312, zf - .042), (.29, zf - .05), (.268, zf - .046), (.256, zf - .036)], 'Petrolio'); whirl(M, 0, cy, [(.259, zf - .03), (.257, zf - .046), (.248, zf - .052), (.238, zf - .046), (.236, zf - .01), (.24, zf + .03)], 'Steel')
    whirl(M, 0, cy, [(.238, zf - .034), (.2, zf - .056), (.13, zf - .074), (.05, zf - .082), (0, zf - .083)], 'Pane')
    slab(M, .246, cy - .07, .312, cy + .07, zf - .08, zf - .03, 'Crema', .022, .012); M.cyl((-.318, cy - .13, zf - .04), (-.318, cy + .13, zf - .04), .011, 'Steel', n=10)
    for y in (-.1, .1):
        M.box((-.306, cy + y, zf - .042), (.062, .075, .03), 'Steel', .008)
        for k in (-.02, .02):
            M.ball((-.306 + k * .7, cy + y + k, zf - .058), (.005, .005, .003), 'Chrome', 8, 5)
    # acqua e schiuma, ferme in basso mentre i panni girano
    a0 = m.acos(.66); T = [-a0 + 2 * a0 * i / 12 for i in range(13)]; M.add([(.246 * m.sin(a), cy - .246 * m.cos(a), zf + .012) for a in T], [tuple(range(13))], 'VetroAcqua', False)
    for i in range(24):
        x = -.185 + .37 * ((i * 7) % 24) / 23; deep = m.sqrt(max(0, .222 ** 2 - x * x)); y = cy - min(deep, .165 + r.uniform(-.012, .03)); b = r.uniform(.016, .031); M.ball((x, y, zf + r.uniform(-.004, .012)), (b, b, b), 'White', 9, 6)
    for x, y, b in ((-.16, -.02, .015), (-.185, -.06, .009), (.1, .13, .014), (.135, .085, .017), (.07, .16, .008), (.165, .05, .008), (.06, -.1, .011)):
        M.ball((x, cy + y, zf - .005), (b, b, b), 'VetroChiaro', 9, 6)
    for s in (-1, 1):
        for k in (0, 1):
            M.box((s * .165, .155 + k * .038, zf - .001), (.15, .013, .004), 'Fondo', .0018)
        flank(M, s * .3812, -.335, .35, .72, 1.27, ((0, .36, 'Yellow'), (.36, .5, 'Crema'), (.5, 1., 'Orange')))
        for z in (-.3, .32):
            M.ball((s * .38, .13, z), (.005, .01, .01), 'Chrome', 8, 5)
    M.solid((0, .71, 0), (.78, 1.42, .76)); return M


@prop
def Drum():
    """Bucato dentro l'oblo': perno al centro, gira attorno a z. Panni stropicciati e un calzino a righe."""
    M = Mesh('Drum'); r = random.Random(4)
    for i, (x, y, sx, sy, c) in enumerate(((-.09, .02, .11, .085, 'FabricRed'), (.075, .055, .1, .07, 'Ocra'), (.06, -.085, .1, .07, 'Turchese'), (-.075, -.095, .085, .055, 'Corallo'), (-.03, .115, .09, .055, 'Crema'))):
        M.ball((x, y, .02 * m.sin(i * 1.7)), (sx, sy, .06), c, 16, 10, .2, i + 3)
        for k in range(3):   # pieghe: cordoni morbidi sopra il panno
            a = i * 1.3 + k * .75; u, v = m.cos(a), m.sin(a); p = [(x - v * (k - 1) * .034 + u * t * sx * .8, y + u * (k - 1) * .03 + v * t * sy * .7, -.05 + .035 * t * t + .008 * m.sin(5 * t + k)) for t in np.linspace(-1, 1, 7)]; M.tube(p, .0155, c, 7)
    s = [(.125, .03, -.075), (.12, -.005, -.078), (.108, -.035, -.078), (.08, -.055, -.076), (.05, -.066, -.072)]
    M.tube(s, .026, 'White', 10); M.ball((.045, -.068, -.072), (.03, .026, .026), 'White', 10, 7)
    for y in (.016, -.004):
        M.tube([(.1235, y + .005, -.0755), (.122, y - .005, -.0765)], .0275, 'Red', 10)
    return M


@prop
def GumStand():
    """Distributore di palline: boccia piena, corpo a cono, gettoniera con la farfalla da girare, sportellino."""
    M = Mesh('GumStand'); r = random.Random(3); k = .156; R = lambda y: .293 - (y - .158) * k
    M.lathe((0, 0, 0), [(.312, 0), (.318, .01), (.318, .036), (.3, .042)], 'Black', 32); M.lathe((0, .036, 0), [(.3, 0), (.322, .008), (.322, .05), (.314, .058), (.316, .066), (.314, .1), (.3, .122), (.285, .128)], 'Crema', 36)
    M.lathe((0, .15, 0), [(R(.15), 0), (R(.43), .28), (R(.72), .57)], 'Vino', 36); M.lathe((0, .712, 0), [(.2, 0), (.216, .008), (.219, .03), (.214, .052), (.195, .06)], 'Crema', 36)
    # palline: strato fitto contro il vetro, qualcuna appoggiata in cima
    tones = ['Rosso', 'Yellow', 'Turchese', 'Crema', 'Orange', 'Pink', 'VetroOliva']; cy = .997
    for i in range(92):
        y = 1 - 2 * (i + .5) / 92; q = m.sqrt(1 - y * y); a = i * 2.39996
        if y < .5 and cy + .243 * y > .79:
            M.ball((.243 * q * m.cos(a), cy + .243 * y + r.uniform(-.006, .006), .243 * q * m.sin(a)), (.046, .046, .046), tones[(i * 5 + i // 7) % 7], 11, 8)
    M.ball((0, cy - .055, 0), (.2, .15, .2), 'Fondo', 16, 10)
    for i in range(9):
        a = i * 2.4; q = .056 * m.sqrt(i); M.ball((q * m.cos(a), 1.115 + .03 * (1 - q / .17), q * m.sin(a)), (.046, .046, .046), tones[(i * 3) % 7], 11, 8)
    b = [(.3 * m.cos(t), .3 * m.sin(t)) for t in np.linspace(-.86, .86, 15)]; M.lathe((0, cy, 0), b, 'Pane', 32)
    # coperchio con la serratura
    M.lathe((0, 1.215, 0), [(.19, 0), (.21, .004), (.212, .016), (.204, .024), (.186, .04), (.15, .066), (.1, .088), (.04, .1), (0, .102)], 'Vino', 36); M.ball((0, 1.318, -.05), (.05, .052, .05), 'Vino', 18, 12)
    M.cyl((0, 1.322, -.08), (0, 1.322, -.106), .037, 'Ottone', r2=.034, n=22); M.ball((0, 1.328, -.106), (.0085, .0085, .003), 'Black', 10, 6); M.box((0, 1.315, -.1065), (.007, .02, .003), 'Black')
    label(M, 'g_gettone', (0, .632, 0), .35, .147, R(.632) + .002, cone=k)
    # gettoniera: si costruisce dritta, poi si inclina come il cono
    first = len(M.v); zf = -R(.42) - .014
    slab(M, -.153, .282, .153, .552, zf, zf + .09, 'Steel', .025, .006); q = zf
    for x in (-.127, .127):
        for y in (.308, .526):
            M.ball((x, y, q), (.013, .013, .008), 'Chrome', 12, 7); M.box((x, y, q - .0075), (.015, .003, .002), 'Iron', tilt=(0, 35))
    M.box((0, .497, q), (.024, .082, .004), 'Black', .0018)
    side = [(x, .015 + .02 * (x / .095) ** 2) for x in np.linspace(-.095, .095, 11)]; cap = [(.095 + .035 * m.cos(a), .035 * m.sin(a)) for a in np.linspace(1.3, -1.3, 7)]
    wing = side + cap + [(x, -y) for x, y in side[::-1]] + [(-x, -y) for x, y in cap]; M.cyl((0, .407, q + .004), (0, .407, q - .03), .034, 'Chrome', n=20)
    plate(M, [(x, .407 + y) for x, y in wing], q - .055, q - .022, 'Chrome', .007); M.cyl((0, .407, q - .05), (0, .407, q - .066), .029, 'Steel', r2=.025, n=20)
    for x0, x1 in ((-.09, -.048), (-.045, .045), (.048, .09)):
        M.cyl((x0, .287, q - .012), (x1, .287, q - .012), .013, 'Chrome', n=12)
    flap = [(-.1, .275), (-.108, .2), (-.092, .158), (-.055, .138), (.055, .138), (.092, .158), (.108, .2), (.1, .275)]
    plate(M, flap, q - .026, q - .004, 'Steel', .006); M.tube([(x, y, q - .026) for x, y in flap], .009, 'Chrome', 8); M.soft((0, .143, q - .034), (.11, .034, .036), 'Chrome', .4)
    M.v[first:] = [(p[0], p[1], p[2] + (p[1] - .42) * k) for p in M.v[first:]]
    for s in (-1, 1):   # archi di colore avvolti sul cono
        T = np.linspace(0, 1, 16); up = lambda t: .21 + .4 * m.sin(t * m.pi / 2) ** .85; tall = lambda t: .004 + .27 * t
        for lo, hi, mt in ((0, .34, 'Orange'), (.34, .62, 'Crema'), (.62, 1., 'Rosso')):
            g = [[(s * (R(y) + .002) * m.sin(a), y, -(R(y) + .002) * m.cos(a)) for a, y in ((.82 + 1.15 * t, up(t) - tall(t) * e) for t in T)] for e in (lo, hi)]; M.sheet(g, mt, True, flip=s > 0)
    M.solid((0, .69, 0), (.6, 1.38, .6)); return M
