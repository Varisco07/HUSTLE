"""Oggetti moderni rifatti dai disegni approvati: scocche avorio e grafite, pannelli verdi e rossi, grafiche vere. Il davanti guarda -z.

Stesso nome, stesso ingombro e stesso appoggio dei modelli che sostituiscono: la planimetria non cambia.
Le misure che il gioco usa (oblo', rulli, ruota, schermi, piani dei tavoli) stanno in Life.cs, Felt.cs, Sala.cs e Street.cs.
"""
import math as m, random
import numpy as np
from props import prop, Mesh, carve, flat_text
from kit import TAU, rounded
from negozi import label, slab, bezel, plate, whirl, bag
from gioco import patch, decal, blob
import etichette


# ---------------------------------------------------------------- pezzi comuni
def scocca(M, x0, y0, x1, y1, za, zb, mat, r=.05, holes=(), inside='Interior'):
    """Scocca stondata vista di fronte, con i bordi morbidi davanti e dietro. holes: vani veri (x0, y0, x1, y1, profondita')."""
    ring = lambda z, k: [(x, y, z) for x, y in rounded(x0 + k, y0 + k, x1 - k, y1 - k, max(.004, r - k * .6), 5)]
    body = Mesh('corpo') if holes else M; body.loft([ring(za, .018), ring(za + .005, .007), ring(za + .018, 0), ring(zb - .018, 0), ring(zb, .014)], mat)
    if holes:
        cut = []
        for a, b, c, d, deep in holes:
            q = Mesh('vano'); q.loft([[(x, y, z) for x, y in rounded(a, b, c, d, .03, 4)] for z in (za - .1, za + deep)], 'Interior'); cut.append((q, 'm'))
        carve(M, body, cut, mat)


def viti(M, pts, z, r=.008, mat='Steel'):
    for x, y in pts:
        M.ball((x, y, z), (r, r, r * .5), mat, 7, 4)


def angoli(x0, y0, x1, y1, k=.03):
    return [(x, y) for x in (x0 + k, x1 - k) for y in (y0 + k, y1 - k)]


def piedi(M, xs, zs, r=.045, h=.06):
    for x in xs:
        for z in zs:
            M.lathe((x, 0, z), [(r, 0), (r, h * .5), (r * .6, h)], 'Black', 12)


def griglia(M, x, y, z, w, n, gap=.032, mat='Black', axis='z', h=.014):
    """Feritoie: poche righe scure."""
    for i in range(n):
        M.box((x, y + i * gap, z), (w, h, .006) if axis == 'z' else (.006, h, w), mat, .002)


def spia(M, x, y, z, mat='NeonGreen', r=.011):
    M.cyl((x, y, z + .004), (x, y, z - .004), r * 1.5, 'Black', n=12); M.ball((x, y, z - .004), (r, r, r * .6), mat, 9, 6)


def tasto(M, x, y, z, w, h, mat, d=.012):
    slab(M, x - w / 2, y - h / 2, x + w / 2, y + h / 2, z - d, z + .002, mat, min(w, h) * .25, .003)


def prezzo(M, n, x, y, z, w=.085):
    """Cartellino: targhetta avorio con la banda gialla."""
    M.box((x - w * .45, y, z - .004), (w * .1, w * .5, .018), 'Ocra'); M.box((x + w * .05, y, z), (w * .9, w * .5, .012), 'Avorio'); patch(M, f'i_p{n}', (x + w * .05, y, z - .0125), w * .86, w * .48, .004)


def maniglia(M, x0, y0, x1, y1, z, mat='Grafite', r=.014, out=.045):
    d = (x1 - x0, y1 - y0); M.tube([(x0, y0, z), (x0 + d[0] * .06, y0 + d[1] * .06, z - out), (x1 - d[0] * .06, y1 - d[1] * .06, z - out), (x1, y1, z)], r, mat, 8)


def fianchi(M, x, y0, y1, z, w, n=4):
    for s in (-1, 1):
        griglia(M, s * x, y0, z, w, n, (y1 - y0) / max(1, n - 1), axis='x')


def sgabello(M, x, z, seat='Avorio', yaw=None):
    """Sgabello da tavolo: disco grafite, pistone, seduta imbottita con lo schienalino. Guarda il centro del tavolo."""
    yaw = m.degrees(m.atan2(-x, -z)) if yaw is None else yaw
    with M.at(x, 0, z, yaw):
        M.lathe((0, 0, 0), [(.21, 0), (.21, .02), (.06, .04), (.045, .3), (.03, .32), (.03, .68)], 'Grafite', 20); M.tube([(.15 * m.cos(a), .25, .15 * m.sin(a)) for a in np.linspace(0, TAU, 17)], .011, 'Steel', 6)
        for a in (0, 2.1, 4.2):
            M.cyl((0, .25, 0), (.15 * m.cos(a), .25, .15 * m.sin(a)), .009, 'Steel', n=6)
        M.lathe((0, .68, 0), [(.15, 0), (.19, .02), (.19, .04)], 'Grafite', 22); M.lathe((0, .715, 0), [(.19, 0), (.207, .025), (.2, .07), (.15, .095), (.01, .1)], seat, 24)


# ---------------------------------------------------------------- lavanderia
def lavatrice(M, cy, sign, tone):
    """Fronte di una macchina larga .76: guarnizione grafite, ghiera, maniglia colorata."""
    zf = -.35
    whirl(M, 0, cy, [(.325, zf + .01), (.325, zf - .022), (.312, zf - .04), (.28, zf - .046), (.262, zf - .04), (.25, zf - .02)], 'Grafite'); whirl(M, 0, cy, [(.252, zf - .03), (.25, zf - .042), (.243, zf - .046), (.236, zf - .04), (.235, zf - .01), (.24, zf + .03)], 'Steel')
    viti(M, [(.294 * m.cos(a), cy + .294 * m.sin(a)) for a in (m.pi / 4 + i * m.pi / 2 for i in range(4))], zf - .046)
    M.tube([(.275, cy - .105, zf - .035), (.285, cy - .1, zf - .08), (.29, cy, zf - .088), (.285, cy + .1, zf - .08), (.275, cy + .105, zf - .035)], .024, tone, 9)
    for y in (-.1, .1):
        M.box((-.318, cy + y, zf - .025), (.07, .07, .035), 'Steel', .008)


@prop
def Washer():
    """Lavatrice a gettoni ONDA: testata grafite col prezzo, cassetto, gettoniera, oblo' bombato. Il bucato (Drum) gira dietro il vetro, a .59 da terra."""
    M = Mesh('Washer'); zf = -.35; cy = .59; r = random.Random(9)
    body = Mesh('corpo'); ring = lambda z, k: [(x, y, z) for x, y in rounded(-.38 + k, .14 + k, .38 - k, 1.14 - k, .035 - k * .5, 5)]
    body.loft([ring(zf, .014), ring(zf + .005, .005), ring(zf + .015, 0), ring(.355, 0), ring(.37, .012)], 'Avorio'); hole = Mesh('vano'); hole.cyl((0, cy, zf - .1), (0, cy, -.06), .25, 'Interior', n=36); carve(M, body, [(hole, 'm')], 'Avorio')
    M.box((0, .095, .005), (.78, .1, .74), 'Grafite', .015); piedi(M, (-.3, .3), (-.27, .28), .045, .06); griglia(M, .2, .075, zf - .016, .22, 3, .022)
    scocca(M, -.395, 1.13, .395, 1.42, zf - .025, .375, 'Grafite', .04); q = zf - .026
    griglia(M, -.285, 1.2, q, .13, 5, .034); patch(M, 'n_ONDA', (-.055, 1.275, q - .0015), .29, .085, .018)
    slab(M, .115, 1.222, .245, 1.33, q - .006, q + .01, 'Black', .014, .003); patch(M, 'i_blu4', (.18, 1.276, q - .0078), .108, .078, .008)
    spia(M, .283, 1.32, q, r=.009); tasto(M, .283, 1.255, q, .042, .05, 'Rosso'); whirl(M, .345, 1.276, [(.036, q), (.036, q - .012), (.027, q - .03), (0, q - .032)], 'Avorio', 20); M.box((.345, 1.288, q - .033), (.006, .022, .004), 'Black')
    viti(M, angoli(-.395, 1.13, .395, 1.42, .025), q)
    # cassetto e gettoniera
    slab(M, -.35, .98, -.12, 1.1, zf - .012, zf + .01, 'Avorio', .02, .004); slab(M, -.3, 1.0, -.17, 1.03, zf - .018, zf, 'Verde', .012, .004)
    slab(M, .18, .955, .35, 1.1, zf - .014, zf + .01, 'Steel', .014, .004); M.box((.235, 1.03, zf - .015), (.012, .07, .006), 'Black', .002); M.cyl((.3, .995, zf), (.3, .995, zf - .022), .016, 'Chrome', n=14); spia(M, .3, 1.055, zf - .014, r=.007)
    lavatrice(M, cy, 'n_ONDA', 'Rosso'); whirl(M, 0, cy, [(.238, zf - .034), (.2, zf - .052), (.13, zf - .068), (.05, zf - .076), (0, zf - .077)], 'Pane')
    a0 = m.acos(.66); M.add([(.246 * m.sin(a), cy - .246 * m.cos(a), zf + .012) for a in (-a0 + 2 * a0 * i / 12 for i in range(13))], [tuple(range(13))], 'VetroAcqua', False)
    for i in range(24):
        x = -.185 + .37 * ((i * 7) % 24) / 23; deep = m.sqrt(max(0, .222 ** 2 - x * x)); y = cy - min(deep, .165 + r.uniform(-.012, .03)); b = r.uniform(.016, .031); M.ball((x, y, zf + r.uniform(-.004, .012)), (b, b, b), 'White', 9, 6)
    viti(M, angoli(-.38, .14, .38, 1.14, .035), zf)
    for s in (-1, 1):
        for y in (.35, .62, .89):
            M.box((s * .381, y, 0), (.008, .17, .5), 'Avorio', .003)
    M.box((.2, .6, .372), (.3, .4, .01), 'Steel', .003); M.tube([(-.2, .3, .375), (-.2, .9, .4), (-.2, 1.3, .39)], .022, 'Steel', 8)
    M.solid((0, .71, 0), (.78, 1.42, .76)); return M


@prop
def Asciugatrice():
    """Due asciugatrici in colonna, alte 1,95."""
    M = Mesh('Asciugatrice'); zf = -.35
    for k in range(2):
        y0 = .1 + k * .92; scocca(M, -.38, y0, .38, y0 + .9, zf, .37, 'Avorio', .035); cy = y0 + .4
        slab(M, -.37, y0 + .745, .37, y0 + .885, zf - .018, zf + .01, 'Grafite', .025, .004); patch(M, 'i_ASCIUGA', (-.16, y0 + .815, zf - .0195), .3, .072, .012); tasto(M, .1, y0 + .815, zf - .018, .05, .05, 'Verde'); tasto(M, .17, y0 + .815, zf - .018, .05, .05, 'Rosso'); spia(M, .24, y0 + .815, zf - .018, 'Ocra' if k else 'NeonGreen'); M.cyl((.31, y0 + .815, zf - .018), (.31, y0 + .815, zf - .034), .022, 'Steel', n=14)
        whirl(M, 0, cy, [(.24, zf - .012), (0, zf - .012)], 'Interior', 30); whirl(M, 0, cy, [(.235, zf - .034), (.13, zf - .06), (0, zf - .068)], 'Pane', 30); lavatrice(M, cy, '', 'Verde')
        for j, c in enumerate(('FabricBlue', 'FabricRed', 'Ocra')):
            M.ball((-.1 + j * .09, cy - .12 + .04 * (j % 2), zf - .016), (.09, .07, .014), c, 10, 6, .2, j + k * 3)
    M.box((0, .07, 0), (.74, .07, .7), 'Grafite', .01); piedi(M, (-.3, .3), (-.27, .27), .045, .05); M.solid((0, .97, 0), (.78, 1.94, .74)); return M


@prop
def Detersivo():
    """Distributore di detersivo: tre flaconi dietro il vetro, tre tasti, la bocca."""
    M = Mesh('Detersivo'); zf = -.22
    scocca(M, -.32, .08, .32, 1.5, zf, .22, 'Avorio', .05, [(-.25, .78, .25, 1.22, .2), (-.15, .28, .15, .42, .16)]); M.box((0, .11, 0), (.66, .1, .46), 'Grafite', .02); piedi(M, (-.24, .24), (-.14, .14), .04, .07)
    patch(M, 'i_DETERSIVO', (0, 1.35, zf - .0015), .54, .13, .02); bezel(M, (-.28, .75, .28, 1.25), (-.25, .78, .25, 1.22), zf - .014, zf + .01, 'Grafite', .04, .03)
    for i, c in enumerate(('Turchese', 'Blue', 'Ocra')):
        x = -.16 + i * .16; flacone(M, x, .785, zf + .1, c, .9); tasto(M, x, .62, zf, .09, .07, ('Verde', 'Blue', 'Ocra')[i]); M.box((x, .69, zf - .003), (.07, .014, .004), 'Black')
    bezel(M, (-.18, .25, .18, .45), (-.15, .28, .15, .42), zf - .014, zf + .01, 'Grafite', .03, .02); viti(M, angoli(-.32, .16, .32, 1.5, .04), zf); M.solid((0, .76, 0), (.66, 1.52, .46)); return M


def flacone(M, x, y, z, c, s=1.):
    """Flacone col tappo: corpo, spalla, manico, etichetta."""
    with M.at(x, y, z, s=s):
        p = [(-.06, 0), (.06, 0), (.066, .02), (.066, .15), (.04, .2), (.026, .22), (-.026, .22), (-.05, .2), (-.066, .15), (-.066, .02)]; plate(M, p, -.042, .042, c, .01); M.lathe((0, .215, 0), [(.026, 0), (.03, .006), (.03, .05), (.024, .056)], 'White' if c != 'White' else 'Verde', 12); label(M, 'n_Detersivo', (0, .095, -.0435), .092, .125)


def cesta(M, x, y, z, s=1., panni=('FabricBlue', 'FabricCream', 'FabricRed')):
    """Cesta di plastica traforata, piena di panni."""
    with M.at(x, y, z, s=s):
        q = lambda w, d, h: [(a, h, b) for a, b in rounded(-w, -d, w, d, .05, 4)]; M.loft([q(.19, .14, 0), q(.23, .17, .26)], 'Avorio', False, caps=False); M.loft([q(.22, .16, .255)[::-1], q(.18, .13, .01)[::-1]], 'Avorio', False); M.tube([p for p in q(.235, .175, .262)] + [q(.235, .175, .262)[0]], .014, 'Avorio', 7)
        for k in range(5):
            for h in (.08, .15):
                for sz in (-1, 1):
                    M.box((-.13 + k * .065, h, sz * (.147 + h * .11)), (.03, .035, .006), 'Fondo', .002)
        for i in range(6):
            M.ball((.12 * m.cos(i * 2.1), .27 + .03 * (i % 2), .08 * m.sin(i * 2.1)), (.1, .06, .085), panni[i % len(panni)], 10, 7, .25, i)


@prop
def CarrelloBucato():
    """Carrello della lavanderia: telaio, cestone di filo, quattro ruote, panni."""
    M = Mesh('CarrelloBucato'); L = [(-.34, -.22), (.34, -.22), (.34, .22), (-.34, .22)]
    for y, k in ((.34, .9), (.55, .96), (.76, 1.02)):
        M.tube([(x * k, y, z * k) for x, z in L + L[:1]], .011, 'Steel', 6)
    for a, b in zip(L, L[1:] + L[:1]):
        for i in range(6):
            x, z = a[0] + (b[0] - a[0]) * i / 6, a[1] + (b[1] - a[1]) * i / 6; M.cyl((x * .9, .34, z * .9), (x * 1.02, .76, z * 1.02), .006, 'Steel', n=5)
    M.box((0, .335, 0), (.62, .02, .4), 'Grafite'); M.box((0, .15, 0), (.6, .025, .38), 'Grafite', .01)
    for x, z in L:
        M.cyl((x * .88, .12, z * .88), (x * .9, .34, z * .9), .013, 'Steel', n=8); M.box((x * .88, .1, z * .88), (.05, .05, .03), 'Steel', .006); M.cyl((x * .88 - .016, .05, z * .88), (x * .88 + .016, .05, z * .88), .05, 'Black', n=14)
    M.tube([(.34, .74, -.2), (.44, .9, -.2), (.44, .9, .2), (.34, .74, .2)], .018, 'Verde', 8)
    for i in range(9):
        M.ball((.22 * m.cos(i * 2.3), .72 + .07 * (i % 3), .12 * m.sin(i * 2.3)), (.14, .08, .11), ('FabricRed', 'FabricBlue', 'FabricCream')[i % 3], 10, 7, .25, i)
    M.solid((0, .45, 0), (.76, .9, .5)); return M


@prop
def LaundryBench():
    """Panca d'attesa: tre sedute blu su una trave grafite, con la cesta dei panni in quella di destra."""
    M = Mesh('LaundryBench'); M.box((0, .33, .02), (1.66, .06, .08), 'Grafite', .012)
    for s in (-1, 1):
        M.box((s * .6, .17, .02), (.06, .32, .07), 'Grafite', .01); M.box((s * .6, .025, 0), (.08, .05, .44), 'Grafite', .015); M.box((s * .87, .58, -.02), (.05, .05, .36), 'Avorio', .02); M.box((s * .87, .45, .1), (.045, .27, .06), 'Avorio', .015)
    for i in range(3):
        x = -.56 + i * .56; g = [[(x + u * (.25 - .03 * (v > .5)), y, z) for u in np.linspace(-1, 1, 7)] for v, (y, z) in ((0, (.415, -.23)), (.2, (.445, -.2)), (.45, (.432, .0)), (.6, (.45, .13)), (.7, (.53, .185)), (.85, (.72, .215)), (1, (.86, .225)))]
        M.sheet(g, 'FabricBlue', True); M.sheet([[(a, b - .012, c + .012) for a, b, c in q] for q in g], 'FabricBlue', True, flip=True); M.tube([g[0][0]] + [q[0] for q in g[1:]] + g[-1][1:] + [q[-1] for q in g[::-1][1:]], .011, 'FabricBlue', 6); M.box((x, .38, .0), (.2, .07, .2), 'Grafite', .01)
    cesta(M, .56, .445, -.02, .82); M.solid((0, .3, 0), (1.8, .6, .42)); return M


# ---------------------------------------------------------------- bibite e frigo
BIBITE = dict(Scossa=('can', 'Red'), Onda=('pet', 'VetroAcqua'), Arancia=('can', 'Orange'), Limpida=('can', 'Yellow'), Nera=('pet', 'Caffe'), Menta=('can', 'Verde'))


def bibita(M, name, x, y, z, s=1., back=False):
    """Lattina o bottiglietta con la sua marca. back: seconda fila, si intravede."""
    kind, mat = BIBITE[name]
    with M.at(x, y, z, s=s):
        if back:
            M.lathe((0, 0, 0), [(.041, 0), (.041, .12), (.03, .135)], mat, 7); return
        if kind == 'can':
            M.lathe((0, 0, 0), [(.034, 0), (.042, .009), (.042, .122), (.035, .134)], mat, 12); M.lathe((0, .133, 0), [(.036, 0), (.036, .006), (.03, .006), (.03, .002)], 'Chrome', 12); label(M, 'n_' + name, (0, .068, 0), .092, .062, .0436)
        else:
            M.lathe((0, 0, 0), [(.036, 0), (.041, .01), (.041, .09), (.034, .112), (.016, .13), (.016, .138)], mat, 12); M.lathe((0, .136, 0), [(.018, 0), (.018, .014), (.014, .016)], 'Blue' if name == 'Onda' else 'Rosso', 10); label(M, 'n_' + name, (0, .058, 0), .09, .055, .0422)


@prop
def Vending():
    """Distributore BIBITE: fronte avorio, vetrina luminosa con cinque file di marche, tastiera, lettore, bocca di ritiro."""
    M = Mesh('Vending'); r = random.Random(12); zf = -.375
    scocca(M, -.47, .1, .47, 1.92, zf + .03, .375, 'Grafite', .05, [(-.411, .614, .195, 1.646, .33), (-.35, .3, .15, .46, .2)])
    bezel(M, (-.465, .11, .465, 1.915), (-.411, .3, .195, 1.7), zf, zf + .05, 'Avorio', .07, .01); slab(M, -.42, .455, .2, .6, zf + .002, zf + .04, 'Avorio', .004, .002)
    for a, b in ((-.42, -.345), (.145, .2)):
        slab(M, a, .29, b, .47, zf + .002, zf + .04, 'Avorio', .004, .002)
    M.box((0, .075, 0), (.84, .06, .66), 'Grafite', .015); piedi(M, (-.36, .36), (-.25, .25), .05, .06)
    slab(M, -.411, .575, .195, .62, zf + .004, zf + .05, 'Grafite', .004, .002); slab(M, -.411, 1.64, .195, 1.72, zf + .004, zf + .05, 'Grafite', .004, .002)
    label(M, 'n_BIBITE', (-.108, 1.79, zf - .002), .6, .145)
    M.add([(-.411, .6, zf + .01), (.195, .6, zf + .01), (.195, 1.66, zf + .01), (-.411, 1.66, zf + .01)], [(0, 1, 2, 3)], 'Pane', False, orient=False); M.box((-.108, 1.632, zf + .08), (.54, .012, .05), 'Bulb')
    names = list(BIBITE)
    for j in range(5):
        y = .65 + j * .192; row = names[j % 6:] + names[:j % 6]; gone = {(4, 1), (2, 5), (1, 2)}
        M.box((-.108, y - .012, zf + .18), (.6, .016, .26), 'Grafite'); M.box((-.108, y - .004, zf + .045), (.6, .038, .012), 'Black', .003)
        for i, n in enumerate(row):
            x = -.363 + i * .102
            if (j, i) not in gone:
                bibita(M, n, x, y - .003, zf + .115, 1.05)
            bibita(M, n, x, y - .003, zf + .225, 1.05, True); patch(M, 'i_nero4', (x, y - .004, zf + .0378), .046, .03, .003)
        M.tube([(-.4, y + .035, zf + .055), (.184, y + .035, zf + .055)], .003, 'Steel', 5)
    # colonna dei comandi: schermino, tastiera, lettore
    slab(M, .235, 1.33, .425, 1.56, zf - .008, zf + .01, 'Grafite', .02, .004); M.box((.33, 1.47, zf - .009), (.15, .12, .004), 'Verde', .002); patch(M, 'i_nero4', (.33, 1.47, zf - .0125), .1, .065, .004); spia(M, .33, 1.365, zf - .008)
    slab(M, .235, 1.03, .425, 1.3, zf - .008, zf + .01, 'Grafite', .02, .004)
    for i, k in enumerate(('1', '2', '3', '4', '5', '6', '7', '8', '9', 'no', '0', 'ok')):
        x, y = .28 + i % 3 * .05, 1.255 - i // 3 * .058; tasto(M, x, y, zf - .007, .042, .046, 'Avorio' if len(k) == 1 else 'Rosso' if k == 'no' else 'Verde', .008); patch(M, 'i_t' + k, (x, y, zf - .0165), .034, .034, .004)
    slab(M, .245, .8, .415, .98, zf - .014, zf + .01, 'Black', .03, .006); M.box((.33, .945, zf - .015), (.09, .012, .004), 'NeonGreen', .002); patch(M, 'n_onde', (.33, .875, zf - .0155), .11, .08, .01); M.box((.33, .68, zf - .003), (.12, .012, .006), 'Black'); M.box((.33, .65, zf - .003), (.12, .012, .006), 'Black')
    bezel(M, (-.39, .26, .19, .55), (-.35, .3, .15, .46), zf - .016, zf + .05, 'Grafite', .05, .025); patch(M, 'i_RITIRO', (-.1, .505, zf - .0172), .24, .06, .01); M.box((-.1, .38, zf + .06), (.5, .16, .008), 'Black', .003, tilt=(-14, 0)); viti(M, [(-.44, .14), (.44, .14), (.44, 1.88), (-.44, 1.88)], zf, .009)
    fianchi(M, .4705, .32, .5, .15, .22, 6); M.solid((0, .96, 0), (.96, 1.92, .76)); return M


def latte(M, x, y, z):
    M.lathe((x, y, z), [(.04, 0), (.048, .01), (.048, .14), (.026, .185), (.024, .2)], 'White', 12); M.lathe((x, y + .2, z), [(.028, 0), (.028, .022), (.022, .026)], 'Blue', 10); M.lathe((x, y, z), [(.0488, .05), (.0488, .1)], 'Blue', 12)


def cartone(M, x, y, z, c='Citrus'):
    M.box((x, y + .085, z), (.082, .17, .08), c, .004); M.prism([(z - .04, y + .17), (z + .04, y + .17), (z, y + .21)], x - .041, x + .041, c, 'x'); M.box((x, y + .218, z), (.082, .022, .008), 'White'); label(M, 'n_Arancia' if c == 'Citrus' else 'n_Onda', (x, y + .09, z - .0415), .07, None)


def birra(M, name, x, y, z, s=1.):
    """Bottiglia da bar: nome dell'etichetta, vetro intonato."""
    mat, cap = dict(Naturale=('VetroAcqua', 'Verde'), Frizzante=('VetroAcqua', 'Rosso'), Limonata=('Lemon', 'Ocra'), Aranciata=('Citrus', 'Rosso'), Uva=('Grape', 'Verde'), Bionda=('VetroVerde', 'Ocra'), Rossa=('VetroBruno', 'Rosso'), Ipa=('VetroBottiglia', 'Verde'), Spritz=('Ambra', 'Ocra'), Aperitivo=('Vino', 'Rosso'))[name]
    with M.at(x, y, z, s=s):
        M.lathe((0, 0, 0), [(.042, 0), (.049, .01), (.049, .15), (.036, .19), (.018, .225), (.018, .275)], mat, 14); M.lathe((0, .272, 0), [(.022, 0), (.022, .016), (.016, .02)], cap, 10); label(M, 'n_' + name, (0, .082, 0), .074, .118, .0503)


@prop
def Fridge():
    """Frigo FRESCO: scocca avorio, porta grafite col vetro, tre ripiani e il fondo di bottiglie, griglia del motore."""
    M = Mesh('Fridge'); zf = -.35
    scocca(M, -.42, .05, .42, 2.0, zf + .03, .35, 'Avorio', .06, [(-.322, .353, .322, 1.694, .5)])
    slab(M, -.4, 1.775, .4, 1.975, zf - .012, zf + .05, 'Avorio', .05, .01); patch(M, 'i_FRESCO', (0, 1.875, zf - .0135), .7, .148, .025); viti(M, angoli(-.4, 1.775, .4, 1.975, .03), zf - .012)
    bezel(M, (-.4, .3, .4, 1.755), (-.322, .353, .322, 1.694), zf - .02, zf + .05, 'Grafite', .04, .03); M.add([(-.33, .34, zf + .004), (.33, .34, zf + .004), (.33, 1.705, zf + .004), (-.33, 1.705, zf + .004)], [(0, 1, 2, 3)], 'Pane', False, orient=False)
    maniglia(M, -.362, .85, -.362, 1.2, zf - .02, 'Black', .018, .055); M.box((0, 1.682, zf + .1), (.52, .012, .04), 'Bulb', .004)
    for y in (.45, 1.6):
        M.box((.405, y, zf + .005), (.03, .1, .045), 'Steel', .008)
    rows = ((1.3, 3, 'latte latte latte succo succo succo'), (.985, 2, 'Naturale Naturale Frizzante Frizzante Aranciata Limonata'), (.672, 5, 'Bionda Bionda Ipa Ipa Rossa Rossa'), (.37, 4, 'succo succo latte latte Uva Uva'))
    for y, p, row in rows:
        M.box((0, y - .01, zf + .25), (.64, .014, .4), 'Steel'); M.box((0, y - .006, zf + .05), (.64, .034, .012), 'Avorio', .003)
        for i, n in enumerate(row.split()):
            x = -.255 + i * .102
            for d in (.125, .24):
                latte(M, x, y, zf + d) if n == 'latte' and d < .2 else cartone(M, x, y, zf + d) if n == 'succo' and d < .2 else birra(M, n, x, y, zf + d, .92) if d < .2 else M.lathe((x, y, zf + d), [(.045, 0), (.045, .14), (.02, .2)], dict(latte='White', succo='Citrus', Naturale='VetroAcqua', Frizzante='VetroAcqua', Aranciata='Citrus', Limonata='Lemon', Uva='Grape', Bionda='VetroVerde', Ipa='VetroBottiglia', Rossa='VetroBruno')[n], 7)
        prezzo(M, p, -.15, y - .006, zf + .0425); prezzo(M, p, .15, y - .006, zf + .0425)
    slab(M, -.4, .09, .4, .28, zf - .012, zf + .05, 'Grafite', .03, .006); griglia(M, -.08, .125, zf - .013, .5, 5, .03); M.box((.29, .18, zf - .014), (.045, .065, .012), 'Rosso', .006); spia(M, .24, .19, zf - .012, r=.008)
    piedi(M, (-.33, .33), (-.25, .27), .045, .06); fianchi(M, .4205, .35, .6, .1, .24, 6); M.solid((0, 1.0, 0), (.86, 2.0, .72)); return M


# ---------------------------------------------------------------- spesa
SPESA = dict(Pasta=(.118, 2), Penne=(.118, 2), Tonno=(.112, 3), Fagioli=(.112, 3), Biscotti=(.142, 3), Frollini=(.142, 2), Patatine=(.15, 2), Chips=(.15, 2), Sapone=(.13, 3), Detersivo=(.145, 3))


def spesa(M, name, x, y, z, back=False, yaw=0, s=1.):
    """Un prodotto col suo disegno, il davanti verso -z."""
    with M.at(x, y, z, yaw, s):
        e = 'n_' + name
        if name in ('Pasta', 'Penne'):
            c = 'Verde' if name == 'Pasta' else 'Rosso'
            if back: M.box((0, .115, 0), (.105, .23, .06), c); return
            bag(M, .112, .25, .07, c); label(M, e, (0, .112, -.0365), .098, .168)
        elif name in ('Tonno', 'Fagioli'):
            c = 'FrameBlue' if name == 'Tonno' else 'Verde'
            if back: M.cyl((0, 0, 0), (0, .15, 0), .05, c, n=8); return
            M.lathe((0, 0, 0), [(.048, 0), (.0525, .004), (.0525, .012), (.04, .016)], 'Steel', 16); M.lathe((0, .136, 0), [(.04, 0), (.0525, .006), (.0525, .016), (.046, .018), (.044, .012), (.001, .012)], 'Steel', 16); M.lathe((0, 0, 0), [(.0506, .016), (.0506, .138)], c, 16); label(M, e, (0, .078, 0), .088, .116, .0526)
        elif name in ('Biscotti', 'Frollini'):
            c = 'Rosso' if name == 'Biscotti' else 'Ocra'
            M.box((0, .105, 0), (.132, .21, .06), c, 0 if back else .004)
            if not back: label(M, e, (0, .105, -.0312), .118, .185)
        elif name in ('Patatine', 'Chips'):
            c = 'Yellow' if name == 'Patatine' else 'Verde'
            if back: M.box((0, .1, 0), (.13, .2, .05), c); return
            bag(M, .142, .225, .075, c); label(M, e, (0, .104, -.039), .112, .16)
        elif name == 'Sapone':
            M.box((0, .075, 0), (.12, .15, .07), 'Verde', 0 if back else .004)
            if not back: patch(M, e, (0, .075, -.0405), .096, .136, .022)
        elif back: M.box((0, .11, 0), (.125, .22, .07), 'White')
        else: flacone(M, 0, 0, 0, 'White')


def fila(M, items, y, z, side, x0, deep=.1, tags=0., second=True):
    """Fila di prodotti da sinistra a destra di chi guarda; None = posto vuoto. Un cartellino per gruppo."""
    x, group = x0, []; put = lambda q: (q if side < 0 else -q); yaw = 0 if side < 0 else 180
    def close():
        if group and tags:
            with M.at(put((group[0][1] + group[-1][1]) / 2), 0, 0, yaw):
                prezzo(M, SPESA[group[0][0]][1], 0, y - .014, tags, .1)
        group.clear()
    for n in items:
        if n is None:
            close(); x += .1; continue
        if group and group[-1][0] != n:
            close()
        w = SPESA[n][0]; q = x + w / 2; spesa(M, n, put(q), y, z, yaw=yaw)
        if second:
            spesa(M, n, put(q), y, z - side * deep, True, yaw)
        group.append((n, q)); x += w + .012
    close()


@prop
def Shelf():
    """Gondola da negozio a due facce: montanti grafite forati, schiena avorio, ripiani di metallo, prodotti con la loro marca."""
    M = Mesh('Shelf'); M.box((0, .99, 0), (1.9, 1.7, .03), 'Avorio'); M.box((0, .1, 0), (1.98, .16, .7), 'Avorio', .015); M.box((0, 1.84, 0), (2.0, .08, .1), 'Avorio', .025)
    for s in (-1, 1):
        M.box((s * .985, .94, 0), (.06, 1.84, .1), 'Grafite', .012); M.box((s * .985, .06, 0), (.07, .08, .72), 'Grafite', .02); griglia(M, s * .55, .07, -.352, .3, 3, .03); griglia(M, s * .55, .07, .352, .3, 3, .03)
        for z in (-.3, .3):
            M.cyl((s * .9, 0, z), (s * .9, .04, z), .045, 'Black', n=12)
        for k in range(12):
            for z in (-.052, .052):
                M.box((s * .985, .3 + k * .125, z), (.014, .05, .004), 'Black')
    fronte = (['Detersivo'] * 5 + [None] + ['Sapone'] * 5, ['Tonno'] * 6 + [None] + ['Fagioli'] * 6, ['Biscotti'] * 4 + ['Frollini'] * 3 + [None] + ['Patatine'] * 4, ['Pasta'] * 5 + ['Penne'] * 4 + [None] + ['Chips'] * 4)
    retro = (['Sapone'] * 4 + [None] + ['Detersivo'] * 6, ['Fagioli'] * 5 + [None] + ['Tonno'] * 6, ['Chips'] * 5 + [None] + ['Biscotti'] * 5, ['Penne'] * 6 + [None] + ['Pasta'] * 6)
    for k, y in enumerate((.225, .635, 1.035, 1.435)):
        for q, plan in ((-1, fronte), (1, retro)):
            M.box((0, y - .012, q * .185), (1.9, .02, .34), 'Steel'); M.box((0, y - .014, q * .35), (1.9, .056, .018), 'Avorio', .004); fila(M, plan[k], y, q * .275, q, -.92, tags=-.3615)
            for s in (-1, 1):
                M.prism([(q * .05, y - .11), (q * .05, y - .02), (q * .34, y - .02)][::q], s * .955 - .006, s * .955 + .006, 'Grafite', 'x')
    M.solid((0, .95, 0), (2.04, 1.88, .72)); return M


@prop
def WallShelf():
    """Mensole a muro: due montanti grafite, tre ripiani avorio col cartellino, prodotti di marca."""
    M = Mesh('WallShelf')
    for s in (-.7, .7):
        M.box((s, .5, .09), (.05, 1.45, .05), 'Grafite', .008)
        for k in range(9):
            M.box((s, -.1 + k * .15, .064), (.012, .05, .004), 'Black')
    for y, items in ((0, ['Detersivo'] * 4 + [None] + ['Sapone'] * 4), (.5, ['Tonno'] * 4 + ['Fagioli'] * 3 + [None] + ['Biscotti'] * 3), (1.0, ['Pasta'] * 4 + [None] + ['Chips'] * 3 + ['Frollini'] * 2)):
        M.box((0, y, -.12), (1.7, .03, .36), 'Avorio', .008); M.box((0, y - .004, -.304), (1.7, .056, .016), 'Grafite', .004); fila(M, items, y + .016, -.2, -1, -.8, tags=-.3135, second=False)
        for s in (-.7, .7):
            M.prism([(.06, y - .16), (.06, y - .015), (-.28, y - .015)], s - .008, s + .008, 'Grafite', 'x')
    return M


def busta(M, x, y, z, s=1.):
    """Sporta di carta con i manici."""
    with M.at(x, y, z, s=s):
        M.box((0, .15, 0), (.2, .3, .1), 'Avorio', .004); M.box((0, .05, 0), (.203, .08, .103), 'Rosso', .003)
        for q in (-.03, .03):
            M.tube([(-.05, .29, q), (-.05, .36, q), (.05, .36, q), (.05, .29, q)], .006, 'Cardboard', 6)


@prop
def Counter():
    """Banco di cassa: piano avorio, fronte col pannello verde e la fascia rossa, cassa, lettore, espositore delle gomme, buste."""
    M = Mesh('Counter')
    scocca(M, -1.24, .07, 1.24, .96, -.31, .3, 'Grafite', .04); slab(M, -1.16, .14, 1.16, .9, -.325, -.3, 'Avorio', .04, .005)
    q = [(-.98, .2), (1.14, .2), (1.14, .66), (-.84, .66), (-.9, .64), (-.96, .58), (-.98, .5)]; M.prism(q, -.332, -.322, 'Verde', 'z'); M.box((.01, .17, -.329), (2.3, .05, .01), 'Rosso', .003); M.box((0, .8, -.329), (1.9, .018, .01), 'Bulb', .004); griglia(M, -.68, .38, -.3335, .34, 4, .04)
    viti(M, [(-1.13, .17), (1.13, .87), (-1.13, .87)], -.326, .01); piedi(M, (-1.08, 1.08), (-.2, .2), .05, .08)
    M.prism(rounded(-1.3, -.4, 1.3, .36, .07, 5), .985, 1.06, 'Avorio'); M.prism(rounded(-1.27, -.37, 1.27, .33, .07, 5), .95, .99, 'Grafite')
    # cassa: schermo verso chi sta dietro e display verso chi compra
    with M.at(.55, 1.06, .04):
        M.box((0, .02, 0), (.3, .035, .26), 'Grafite', .01); M.box((0, .12, .02), (.06, .2, .05), 'Grafite', .01); M.box((0, .29, 0), (.44, .3, .035), 'Grafite', .015, tilt=(10, 0))
        with M.at(yaw=180):
            M.box((0, .29, -.02), (.4, .26, .006), 'Screen', .002, tilt=(-10, 0))
        M.box((0, .17, -.045), (.2, .08, .03), 'Black', .006); patch(M, 'i_nero4', (0, .17, -.0615), .11, .06, .004)
    M.box((.14, 1.11, .06), (.16, .1, .2), 'Grafite', .015); M.box((.14, 1.17, -.01), (.09, .05, .004), 'White', tilt=(-20, 0))
    with M.at(.95, 1.06, -.1):
        M.box((0, .015, 0), (.13, .03, .13), 'Grafite', .01); M.cyl((0, .03, .01), (0, .1, .01), .018, 'Grafite', n=10); M.box((0, .17, -.01), (.1, .19, .03), 'Black', .012, tilt=(-28, 0))
        for i in range(12):
            a = m.radians(28); y = .175 - i // 3 * .026; M.box((-.026 + i % 3 * .026, y, -.028 - (.17 - y) * m.tan(a)), (.018, .014, .008), ('Avorio', 'Avorio', 'Avorio', 'Rosso')[i // 3] if i != 11 else 'Green', .003, tilt=(-28, 0))
        M.box((0, .218, -.006), (.075, .05, .006), 'Screen', .002, tilt=(-28, 0))
    # espositore
    with M.at(-.95, 1.06, -.04):
        for s in (-1, 1):
            M.prism([(-.15, 0), (.15, 0), (.15, .4), (.05, .4)], s * .2 - .006, s * .2 + .006, 'Grafite', 'x')
        for k in range(3):
            y, z = .03 + k * .09, -.1 + k * .07; M.box((0, y, z), (.39, .012, .09), 'Steel'); M.box((0, y + .02, z - .045), (.39, .035, .008), 'Avorio')
            for i in range(7):
                M.box((-.156 + i * .052, y + .035, z), (.044, .06, .06), ('Verde', 'Rosso', 'Ocra')[k], .004)
        M.box((0, .37, .09), (.4, .16, .014), 'Grafite', .006); patch(M, 'i_GOMME', (0, .41, .0815), .36, .07, .008); patch(M, 'i_CARAMELLE', (0, .335, .0815), .36, .065, .008)
    busta(M, -.5, 1.06, .1, .9); busta(M, -.5, 1.06, -.02, .8); M.solid((0, .5, 0), (2.44, 1, .6)); return M


@prop
def MedShelf():
    """Scaffale della farmacia: insegna, croce accesa, quattro ripiani di scatole e flaconi, cassettiera."""
    M = Mesh('MedShelf'); r = random.Random(8); M.box((0, 1.1, .1), (2.06, 2.1, .1), 'Grafite', .01)
    for s in (-1, 1):
        M.box((s * 1.015, 1.06, -.01), (.07, 2.1, .33), 'Avorio', .025); griglia(M, s * 1.0515, 1.5, .0, .14, 6, .04, axis='x')
    M.box((0, 2.03, -.01), (2.1, .2, .33), 'Avorio', .03); patch(M, 'i_FARMACIA', (0, 2.03, -.1765), .74, .14, .03); M.box((0, .27, -.01), (2.1, .45, .33), 'Avorio', .015); piedi(M, (-.95, .95), (-.1, .1), .05, .06)
    for s in (-1, 1):
        M.box((s * .6, 2.03, -.1775), (.24, .016, .006), 'NeonGreen', .002)
    for i in range(4):
        for y in (.155, .385):
            x = -.765 + i * .51; slab(M, x - .24, y - .1, x + .24, y + .1, -.187, -.16, 'Avorio', .015, .004); maniglia(M, x - .07, y + .03, x + .07, y + .03, -.186, 'Grafite', .01, .022)
    tones = ('Blue', 'Verde', 'Rosso', 'Ocra', 'Turchese')
    for k in range(4):
        y = .56 + k * .365; M.box((0, y - .012, -.02), (1.97, .022, .27), 'Avorio'); M.box((0, y - .012, -.16), (1.97, .05, .012), 'Avorio', .003); M.box((0, y + .325, -.13), (1.9, .01, .02), 'Bulb'); x = -.93; g = 0
        while x < .9:
            c = tones[(k * 2 + g) % 5]; kind = (k + g) % 3; n = r.randint(4, 6); x0 = x
            for i in range(n):
                if x > .9: break
                if kind == 0:     # scatole
                    M.box((x + .045, y + .05, -.08), (.084, .1, .1), 'White', .002); M.box((x + .045, y + .03, -.1312), (.085, .036, .003), c); M.box((x + .045, y + .104, -.08), (.085, .004, .1), c); x += .094
                elif kind == 1:   # flaconi
                    M.lathe((x + .035, y, -.085), [(.031, 0), (.031, .1), (.02, .115)], 'White', 10); M.lathe((x + .035, y + .113, -.085), [(.023, 0), (.023, .024)], c, 10); M.lathe((x + .035, y, -.085), [(.0316, .03), (.0316, .075)], c, 10); x += .075
                else:             # tubetti e scatole alte
                    M.box((x + .035, y + .075, -.08), (.062, .15, .08), c, .002); M.box((x + .035, y + .09, -.1212), (.063, .05, .003), 'White'); x += .073
            prezzo(M, (3, 5, 4)[kind], (x0 + x) / 2, y - .012, -.1672, .08); x += .07; g += 1
    with M.at(0, 2.4, -.02):
        for w, h, d, mt in ((.2, .6, .1, 'Grafite'), (.6, .2, .1, 'Grafite'), (.13, .52, .12, 'NeonGreen'), (.52, .13, .12, 'NeonGreen')):
            M.box((0, 0, 0), (w, h, d), mt, .02)
    M.box((0, 2.12, -.02), (.26, .06, .14), 'Grafite', .015); M.solid((0, 1.05, 0), (2.12, 2.1, .36)); return M


@prop
def Bancomat():
    """BANCOMAT: scocca avorio, nicchia grafite con schermo e tastiera, cassetto dei contanti, sportello di servizio."""
    M = Mesh('Bancomat'); zf = -.28
    M.box((0, .09, .02), (.96, .1, .72), 'Grafite', .02); piedi(M, (-.36, .36), (-.24, .28), .05, .06); scocca(M, -.44, .13, .44, 2.24, zf, .335, 'Avorio', .09, [(-.37, .86, .37, 1.93, .13)], 'Grafite')
    slab(M, -.4, 2.0, .4, 2.19, zf - .016, zf + .01, 'Avorio', .04, .006); patch(M, 'n_BANCOMAT', (0, 2.095, zf - .0175), .72, .155, .02)
    bezel(M, (-.4, .83, .4, 1.96), (-.365, .87, .365, 1.925), zf - .02, zf + .04, 'Grafite', .05, .03); M.box((0, 1.9, zf + .02), (.5, .016, .06), 'Bulb', .004); M.box((0, 1.6, zf + .1), (.74, .68, .02), 'Grafite')
    # schermo
    slab(M, -.3, 1.36, .3, 1.85, zf + .03, zf + .1, 'Black', .03, .008); patch(M, 'n_carta', (0, 1.605, zf + .0285), .58, .44, .025)
    # piano inclinato
    y0, y1, z0, z1 = 1.08, 1.34, zf - .06, zf + .06; F = lambda x, u, d=0.: (x, y0 + (y1 - y0) * u + d * .42, z0 + (z1 - z0) * u - d * .9)
    M.add([F(-.365, 0), F(.365, 0), F(.365, 1), F(-.365, 1), (-.365, y0, zf + .09), (.365, y0, zf + .09), (.365, y1, zf + .09), (-.365, y1, zf + .09)], [(0, 1, 2, 3), (1, 5, 6, 2), (4, 0, 3, 7), (4, 5, 1, 0), (3, 2, 6, 7), (5, 4, 7, 6)], 'Steel')

    def key(x, u, w, h, mt, lab=None):
        c = [F(x + a * w / 2, u + b * h / 2, d) for d in (0, .014) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; M.add(c, [(4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], mt)
        if lab: M.add([F(x + a * w * .44, u + b * h * .44, .0152) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))], [(0, 1, 2, 3)], 'Etichette3', False, orient=False, uvs=[etichette.corners(lab)])
    for k, d in enumerate('123456789 0 '):
        if d != ' ': key(-.13 + k % 3 * .07, .85 - k // 3 * .23, .06, .18, 'Avorio', 'i_t' + d)
    for k, mt in enumerate(('Rosso', 'Ocra', 'Verde')):
        key(.09, .85 - k * .23, .07, .18, mt)
    for s, l in ((-1, 'NeonGreen'), (1, 'NeonGreen')):
        key(s * .27, .6, .13, .34, 'Black'); M.box(F(s * .27, .6, .016), (.09, .008, .008), l, .002)
    bezel(M, (-.33, .87, .33, 1.06), (-.28, .91, .28, 1.02), zf - .05, zf + .06, 'Steel', .04, .025); M.box((0, .965, zf + .01), (.58, .12, .01), 'Black'); M.box((0, .965, zf - .01), (.36, .014, .02), 'Steel'); spia(M, -.31, .965, zf - .05, r=.007); spia(M, .31, .965, zf - .05, r=.007)
    slab(M, -.34, .26, .34, .78, zf - .014, zf + .01, 'Steel', .03, .005); viti(M, angoli(-.34, .26, .34, .78), zf - .015); M.cyl((.25, .52, zf - .012), (.25, .52, zf - .024), .03, 'Chrome', n=16); M.box((.25, .515, zf - .025), (.007, .024, .003), 'Black'); griglia(M, 0, .31, zf - .0145, .3, 3)
    for y in (.38, .66):
        M.box((-.345, y, zf - .016), (.05, .09, .02), 'Grafite', .006)
    viti(M, angoli(-.44, .13, .44, 2.24, .05), zf, .01); fianchi(M, .4405, 1.55, 1.8, .1, .22, 7); M.solid((0, 1.12, .02), (.96, 2.24, .72)); return M


# ---------------------------------------------------------------- sala giochi
@prop
def SlotMachine():
    """Slot FORTUNA: insegna ad arco, finestra dei rulli, plancia col grande GIRA, vaschetta, lampeggiante rosso."""
    M = Mesh('SlotMachine'); zf = -.3
    side = [(-.3, .1), (.3, .1), (.3, 2.02), (.22, 2.08), (-.2, 2.08), (-.3, 2.0), (-.3, 1.1), (-.34, 1.02), (-.34, .84), (-.3, .78)]
    for s in (-1, 1):
        M.prism(side, s * .372 - .022, s * .372 + .022, 'Avorio', 'x'); M.tube([(s * .372, y, z) for z, y in side[5:] + side[:1]], .024, 'Grafite', 8)
        M.box((s * .395, .5, .02), (.006, .6, .44), 'Avorio', .003); griglia(M, s * .396, 1.55, .05, .2, 6, .05, axis='x')
    scocca(M, -.35, .1, .35, 2.06, zf + .01, .3, 'Grafite', .03, [(-.302, 1.172, .302, 1.648, .41)])
    bezel(M, (-.35, 1.122, .35, 1.698), (-.302, 1.172, .302, 1.648), zf - .035, zf + .03, 'Grafite', .05, .035)
    for x in (-.099, .099):
        M.box((x, 1.41, zf + .035), (.014, .47, .03), 'Grafite', .005)
    for s in (-1, 1):
        M.box((s * .326, 1.41, zf - .037), (.014, .4, .008), 'NeonGold', .004)
    M.box((0, 1.637, zf + .05), (.56, .012, .03), 'Bulb')
    # insegna
    arco = [(-.35, 1.735), (.35, 1.735), (.35, 1.98)] + [(x, 1.98 + .07 * m.cos(x / .35 * m.pi / 2)) for x in np.linspace(.3, -.3, 9)] + [(-.35, 1.98)]; plate(M, arco, zf - .045, zf + .05, 'Verde', .012); label(M, 'n_FORTUNA', (0, 1.865, zf - .0475), .63, .18)
    M.tube([(-.35, 1.98, zf - .03)] + [(x, 1.985 + .07 * m.cos(x / .35 * m.pi / 2), zf - .03) for x in np.linspace(-.3, .3, 9)] + [(.35, 1.98, zf - .03)], .017, 'Bulb', 8)
    M.cyl((0, 2.06, 0), (0, 2.1, 0), .075, 'Grafite', n=20); M.lathe((0, 2.1, 0), [(.06, 0), (.06, .05), (.04, .085), (.001, .095)], 'TailLamp', 18)
    # plancia inclinata
    F = lambda x, u, d=0.: (x, .86 + .24 * u + d * .35, -.44 + .11 * u - d * .93); M.prism([(-.3, .78), (-.43, .83), (-.44, .86), (-.33, 1.1), (-.3, 1.1)], -.36, .36, 'Avorio', 'x')
    def tondo(x, u, r, mt, d0, d1, n=26):
        a, b = F(x, u, d0), F(x, u, d1); M.cyl(a, b, r, mt, n=n)
    tondo(0, .5, .1, 'Ocra', .0, .016); tondo(0, .5, .088, 'Rosso', .014, .034)
    c = etichette.corners('n_GIRA'); ins = lambda a, b, k: a + (b - a) * k; (u0, v0), (u1, v1) = c[0], c[2]; U = lambda a, b: (ins(u0, u1, a), ins(v0, v1, b)); M.add([F(-.066, .36, .036), F(.066, .36, .036), F(.066, .66, .036), F(-.066, .66, .036)], [(0, 1, 2, 3)], 'Etichette3', False, orient=False, uvs=[[U(.16, .25), U(.84, .25), U(.84, .75), U(.16, .75)]])
    for x, u, mt in ((-.24, .7, 'Steel'), (-.24, .3, 'Ocra'), (.2, .72, 'NeonGreen')):
        tondo(x, u, .024 if mt != 'NeonGreen' else .012, mt, 0, .016, 14)
    for i in range(3):
        a = F(.25, .2 + i * .16, .003); M.box(a, (.1, .008, .012), 'Black', .002)
    # vaschetta con le monete
    bezel(M, (-.3, .5, .3, .74), (-.25, .56, .25, .7), zf - .12, zf + .02, 'Steel', .05, .03); M.box((0, .63, zf + .008), (.5, .15, .004), 'Black'); M.box((0, .55, zf - .05), (.5, .02, .12), 'Steel'); r = random.Random(5)
    for i in range(22):
        x, z = r.uniform(-.2, .2), zf - r.uniform(.02, .09); M.cyl((x, .562 + .009 * (i // 7), z), (x + r.uniform(-.004, .004), .57 + .009 * (i // 7), z), .025, 'Ottone', n=10)
    griglia(M, 0, .22, zf + .006, .36, 6, .035); M.prism(rounded(-.4, -.32, .4, .31, .04, 4), .05, .12, 'Grafite'); piedi(M, (-.32, .32), (-.24, .24), .045, .05)
    M.cyl((.39, 1.15, -.05), (.425, 1.15, -.05), .075, 'Steel', .066, 20); M.solid((0, 1, 0), (.82, 2, .68)); return M


@prop
def SlotLever():
    M = Mesh('SlotLever'); M.cyl((-.02, 0, 0), (.035, 0, 0), .052, 'Grafite', .045, 20); M.cyl((.01, .02, 0), (.03, .39, -.04), .018, 'Steel', .014, 12); M.lathe((.0285, .37, -.042), [(.018, 0), (.024, .008), (.02, .018)], 'Grafite', 14); M.ball((.03, .43, -.045), .054, 'Rosso', 22, 16); return M


GETTONI = ('Rosso', 'Blue', 'Ocra', 'Verde', 'Avorio')


def rastrelliera(M, x, y, z, w, n=5):
    """Cassetto con le fiches in piedi."""
    M.box((x, y + .01, z), (w, .02, .17), 'Grafite', .004)
    for s in (-1, 1):
        M.box((x, y + .025, z + s * .08), (w, .05, .015), 'Grafite', .005); M.box((x + s * w / 2, y + .025, z), (.016, .05, .175), 'Grafite', .005)
    for g in range(n):
        u = x - w / 2 + (g + .5) * w / n
        for i in range(10):
            M.cyl((u, y + .035, z - .065 + i * .0125), (u, y + .035, z - .0545 + i * .0125), .034, GETTONI[g % 5] if i % 4 != 3 else 'White', n=12)


def sabot(M, x, y, z):
    with M.at(x, y, z):
        for s in (-1, 1):
            M.prism([(-.16, 0), (.16, 0), (.16, .15), (.1, .16), (-.16, .06)], s * .085 - .006, s * .085 + .006, 'Grafite', 'x')
        M.box((0, .08, .158), (.17, .16, .012), 'Grafite'); M.box((0, .01, 0), (.17, .012, .32), 'Grafite'); M.box((0, .05, .03), (.14, .08, .22), 'White', .004, tilt=(-14, 0)); M.add([(-.066, .075, -.095), (.066, .075, -.095), (.066, .133, .12), (-.066, .133, .12)], [(0, 1, 2, 3)], 'Etichette3', False, orient=False, uvs=[etichette.corners('n_dorso')])


def cards_table(name, felt, title):
    """Tavolo a mezzaluna: bordo imbottito grafite, panno, piedistallo avorio, rastrelliera, sabot."""
    M = Mesh(name); half = [(1.25 * m.cos(m.pi + i * m.pi / 28), 1.05 * m.sin(m.pi + i * m.pi / 28)) for i in range(29)]; shape = half + [(1.25, .25), (-1.25, .25)]
    M.prism(shape, .86, .928, 'Grafite'); black = title == 'BLACKJACK'; M.prism(blob(shape, .985), .92, .931, felt)
    path = [(-1.25, .25)] + half + [(1.25, .25)]; dense = []
    for a, b in zip(path, path[1:]):
        k = max(1, int(m.dist(a, b) / .06)); dense += [(a[0] + (b[0] - a[0]) * i / k, a[1] + (b[1] - a[1]) * i / k) for i in range(k)]
    dense.append(path[-1]); n = len(dense); M.tube([(x, .945, z) for x, z in dense], .074, 'Grafite', 12); M.tube([(x * .955, .934, z * .95 - .005) for x, z in dense], .005, 'Avorio', 5); M.box((0, .95, .262), (2.5, .07, .05), 'Grafite', .015)
    for s in (-1, 1):
        M.ball((s * 1.25, .945, .25), .074, 'Grafite', 12, 8)
    M.prism(blob(shape, .93), .74, .87, 'Avorio'); M.prism(blob(shape, .9), .72, .75, 'Rosso')
    M.loft([[(x * k, y, -.3 + (z + .3) * k * 1.0) for x, z in rounded(-.62, -.7, .62, .1, .25, 6)] for y, k in ((.1, .92), (.45, .74), (.76, .98))], 'Avorio'); M.prism(rounded(-.72, -.8, .72, .2, .25, 6), .03, .11, 'Grafite'); piedi(M, (-.5, .5), (-.6, .02), .05, .04)
    for s in (-1, 1):
        M.prism([(s * .25 - .05, .12), (s * .25 + .05, .12), (s * .3 + .05, .7), (s * .3 - .05, .7)], -.705, -.6, 'Verde', 'z') if False else None
    rastrelliera(M, 0, .932, .1, .86); sabot(M, .78, .932, .05); M.box((-.78, .94, .08), (.2, .016, .26), 'Grafite', .006)
    for x, z, sx, sz in ((-.88, .08, .015, .26), (-.68, .08, .015, .26), (-.78, .205, .2, .015)):
        M.box((x, .965, z), (sx, .05, sz), 'Grafite', .004)
    for i in range(4):
        with M.at(-.78 + .003 * i, .952 + i * .003, .075, i * 5):
            M.box((0, 0, 0), (.115, .002, .161), 'White'); decal(M, 'n_dorso', 0, .0016, 0, .113, .159) if i == 3 else None
    for i in range(5):
        a = m.pi + (i + .8) * m.pi / 5.6; x, z = .92 * m.cos(a), .82 * m.sin(a); sgabello(M, 1.62 * m.cos(a), 1.42 * m.sin(a))
        if black:
            with M.at(x, .934, z, m.degrees(m.atan2(-x / 1.25, -z / 1.05)) * .8):
                p = rounded(-.085, -.075, .085, .075, .03, 5); M.tube([(u, 0, k) for u, k in p + p[:1]], .004, 'Avorio', 6)
    if black:
        c = etichette.corners('n_titolo'); w, h = .84, .8 * 190 / 684; M.add([(-w / 2, .9335, -.24 - h), (w / 2, .9335, -.24 - h), (w / 2, .9335, -.24), (-w / 2, .9335, -.24)], [(0, 1, 2, 3)], 'Etichette3', False, orient=False, uvs=[c])
    else:
        for x, w, s_ in ((-.44, .5, 'PUNTO'), (.44, .5, 'BANCO'), (0, .3, 'PARI')):
            p = rounded(x - w / 2, -.7, x + w / 2, -.44, .05, 4); M.tube([(u, .933, q) for u, q in p + p[:1]], .004, 'Avorio', 6)
            with M.at(x, .9355, -.66):
                M.add(*flat_text(s_, .06), 'Avorio')
        with M.at(0, .9355, -.37):
            M.add(*flat_text(title, .1), 'Avorio')
    M.solid((0, .5, -.3), (2.6, 1, 1.45)); return M


@prop
def BlackjackTable():
    return cards_table('BlackjackTable', 'Panno', 'BLACKJACK')


@prop
def BaccaratTable():
    return cards_table('BaccaratTable', 'FrameBlue', 'BACCARAT')


@prop
def RouletteTable():
    """Roulette: cassone avorio con sportelli e zoccolo rosso, bordo imbottito grafite, bacino della ruota."""
    M = Mesh('RouletteTable'); cx = -1.0
    from shapely.geometry import Point, box
    shp = box(-1.45, -.62, 1.5, .62).buffer(.24, 10).union(Point(cx, 0).buffer(.8, 24)).buffer(.12, 8).buffer(-.12, 8)
    ring = lambda k: [(float(x), float(z)) for x, z in list(shp.buffer(k, 10).simplify(.004).exterior.coords)[:-1]]
    M.prism(ring(-.02), .85, .925, 'Grafite'); M.prism(ring(-.1), .92, .9365, 'Verde'); rim = ring(-.045); M.tube([(x, .94, z) for x, z in rim + rim[:1]], .062, 'Grafite', 12)
    M.prism(rounded(-1.4, -.55, 1.35, .55, .16, 6), .14, .86, 'Avorio'); M.prism(rounded(-1.42, -.57, 1.37, .57, .17, 6), .07, .15, 'Rosso'); M.prism(rounded(-1.38, -.53, 1.33, .53, .16, 6), .78, .85, 'Grafite'); piedi(M, (-1.15, -.1, 1.1), (-.38, .38), .07, .08)
    for q in (-1, 1):
        with M.at(-.02, 0, 0, 0 if q < 0 else 180):
            for s in (-1, 1):
                slab(M, s * .24 - .22, .24, s * .24 + .22, .72, -.565, -.54, 'Steel', .02, .005); maniglia(M, s * .06, .4, s * .06, .56, -.564, 'Grafite', .009, .025); griglia(M, s * .88, .34, -.553, .36, 6, .05)
    M.lathe((cx, .93, 0), [(.6, 0), (.625, .03), (.625, .1), (.605, .14), (.565, .155), (.53, .14), (.47, .1), (.42, .07), (.05, .07)], 'Grafite', 48)
    for q, y, w, mt in ((.628, 1.0, .013, 'Avorio'), (.548, 1.082, .007, 'Ocra'), (.424, 1.004, .008, 'Steel')):
        M.tube([(cx + q * m.cos(a), y, q * m.sin(a)) for a in np.linspace(0, TAU, 49)], w, mt, 7)
    for i in range(8):
        with M.at(cx, 0, 0, i * 45 + 22.5):
            g = [(0, 1.052, .452), (.016, 1.063, .488), (0, 1.076, .522), (-.016, 1.063, .488), (0, 1.075, .486)]; M.add(g, [(4, 1, 0), (4, 2, 1), (4, 3, 2), (4, 0, 3), (4, 0, 1), (4, 1, 2), (4, 2, 3), (4, 3, 0)], 'Steel', False, orient=False)
    for i in range(5):
        sgabello(M, -.5 + i * .5, -1.05, yaw=0)
    M.box((1.2, .955, .5), (.6, .035, .17), 'Grafite', .01)
    for g in range(5):
        for i in range(7):
            M.cyl((.97 + g * .115, .973 + i * .0102, .5), (.97 + g * .115, .9825 + i * .0102, .5), .037, GETTONI[g] if i != 3 else 'White', n=16)
    M.cyl((.1, .95, .56), (.75, .95, .5), .008, 'Grafite', n=8); M.box((.09, .945, .565), (.02, .02, .12), 'Steel', .004); M.solid((.03, .5, 0), (3.42, 1, 1.5)); return M


@prop
def RouletteHub():
    M = Mesh('RouletteHub'); M.lathe((0, 0, 0), [(.085, 0), (.085, .014), (.07, .024), (.05, .03), (.034, .05), (.032, .075), (.05, .09), (.05, .125), (.034, .135), (.022, .15), (.026, .165), (.02, .175)], 'Chrome', 28); M.ball((0, .2, 0), .032, 'Chrome', 18, 12)
    for i in range(4):
        a = i * TAU / 4; c, s = m.cos(a), m.sin(a); M.cyl((.04 * c, .107, .04 * s), (.15 * c, .107, .15 * s), .011, 'Steel', .008, 10); M.ball((.16 * c, .107, .16 * s), .021, 'Chrome', 14, 9)
    return M


@prop
def DiceTable():
    """Tavolo dei dadi: vasca grafite imbottita, cassone avorio, targa."""
    M = Mesh('DiceTable'); out = rounded(-1.7, -.72, 1.7, .72, .5, 8); M.prism(out, .78, .9, 'Grafite'); M.prism(rounded(-1.58, -.6, 1.58, .6, .42, 8), .895, .912, 'Verde'); k = len(out); inn = rounded(-1.63, -.65, 1.63, .65, .45, 8)
    M.add([(x, y, z) for q, y in ((out, .88), (out, 1.12), (inn, 1.12), (inn, .9)) for x, z in q], [(j * k + i, j * k + (i + 1) % k, (j + 1) * k + (i + 1) % k, (j + 1) * k + i) for j in range(3) for i in range(k)], 'Grafite', True, orient=False); M.add([(x, y, z) for q, y in ((out, .88), (out, 1.12), (inn, 1.12), (inn, .9)) for x, z in q], [(j * k + i, (j + 1) * k + i, (j + 1) * k + (i + 1) % k, j * k + (i + 1) % k) for j in range(3) for i in range(k)], 'Grafite', True, orient=False)
    M.tube([((a + c) / 2, 1.13, (b + d) / 2) for (a, b), (c, d) in zip(out + out[:1], inn + inn[:1])], .055, 'Grafite', 9); M.tube([(a * .999, .915, b * .999) for a, b in rounded(-1.5, -.52, 1.5, .52, .36, 8) + rounded(-1.5, -.52, 1.5, .52, .36, 8)[:1]], .004, 'Avorio', 5)
    M.prism(rounded(-1.35, -.5, 1.35, .5, .25, 6), .14, .8, 'Avorio'); M.prism(rounded(-1.37, -.52, 1.37, .52, .26, 6), .07, .15, 'Rosso'); piedi(M, (-1, 1), (-.34, .34), .07, .08)
    for q in (0, 180):
        with M.at(yaw=q):
            slab(M, -.34, .4, .34, .62, -.52, -.49, 'Grafite', .03, .005); patch(M, 'i_DADI', (0, .51, -.5215), .44, .16, .01)
            for s in (-1, 1): griglia(M, s * .8, .36, -.503, .36, 6, .05)
    for x in (-.95, .95):
        for z in (-.3, 0, .3): M.box((x, .915, z), (.9, .005, .012), 'Avorio')
        for i in range(5): M.box((x - .45 + i * .225, .915, 0), (.012, .005, .6), 'Avorio')
    from props import chips
    for i in range(5):
        chips(M, -1.1 + i * .55, .915, -.4 + .8 * (i % 2), i); sgabello(M, -1.3 + i * .65, -1.05, yaw=0)
    M.solid((0, .5, 0), (3.4, 1, 1.5)); return M


@prop
def PokerTable():
    """Tavolo da poker ovale: panno rosso, bordo grafite, due basi avorio."""
    from props import chips
    M = Mesh('PokerTable'); q = lambda f, e: m.copysign(abs(f(e)) ** .75, f(e)); oval = [(1.75 * q(m.cos, i * TAU / 40), .92 * q(m.sin, i * TAU / 40)) for i in range(40)]
    M.prism(oval, .72, .84, 'Grafite'); M.prism([(a * .9, b * .84) for a, b in oval], .835, .85, 'FeltRed'); M.tube([(a, .85, b) for a, b in oval + oval[:1]], .085, 'Grafite', 11); M.tube([(a * .72, .852, b * .62) for a, b in oval + oval[:1]], .005, 'Avorio', 4)
    with M.at(0, .8535, .1):
        M.add(*flat_text('POKER', .13), 'Avorio')
    for x in (-.75, .75):
        M.loft([[(x + a * k, y, b * k) for a, b in rounded(-.34, -.34, .34, .34, .12, 5)] for y, k in ((.1, 1), (.42, .74), (.74, 1.1))], 'Avorio'); M.prism(rounded(x - .42, -.42, x + .42, .42, .14, 5), .03, .11, 'Grafite')
    for i in range(6):
        a = m.pi * (1.02 + i * .19); x, z = 1.2 * m.cos(a), .55 * m.sin(a); chips(M, x, .852, z, i); sgabello(M, 2.15 * m.cos(a), 1.42 * m.sin(a))
    for i in range(3):
        chips(M, .35 + i * .1, .852, .32, i + 7)
    M.solid((0, .45, 0), (3.5, .9, 1.8)); return M


@prop
def FortuneWheel():
    """Ruota della fortuna: spicchi pieni, cerchio luminoso, base avorio con i tasti."""
    M = Mesh('FortuneWheel'); c = 1.85; M.loft([[(x * k, y, .1 + z * q) for x, z in rounded(-.85, -.45, .85, .45, .06, 4)] for y, k, q in ((.1, 1, 1), (.3, .98, .96), (.58, .7, .62))], 'Avorio', False); M.prism(rounded(-.88, -.38, .88, .58, .06, 4), .05, .13, 'Grafite'); piedi(M, (-.7, .7), (-.2, .4), .07, .06)
    M.prism([(-.24, .5), (.24, .5), (.15, c), (-.15, c)], .06, .2, 'Grafite', 'z'); M.cyl((0, c, .1), (0, c, -.02), 1.18, 'Grafite', n=48); tone = ['Rosso', 'Avorio', 'Verde', 'Ocra', 'Blue', 'Avorio', 'Orange', 'Verde']
    for i in range(16):
        a, b = i * TAU / 16, (i + 1) * TAU / 16; M.prism([(0, c)] + [(1.04 * m.cos(a + (b - a) * k / 4), c + 1.04 * m.sin(a + (b - a) * k / 4)) for k in range(5)], -.05, -.015, tone[i % 8], 'z'); M.cyl((1.0 * m.cos(a), c + 1.0 * m.sin(a), -.05), (1.0 * m.cos(a), c + 1.0 * m.sin(a), -.11), .014, 'Steel', n=6)
    M.tube([(1.1 * m.cos(a), c + 1.1 * m.sin(a), -.03) for a in np.linspace(0, TAU, 49)], .028, 'Bulb', 8); M.cyl((0, c, -.04), (0, c, -.1), .17, 'Steel', .15, 26); M.cyl((0, c, -.1), (0, c, -.13), .07, 'Grafite', n=18)
    M.box((0, c + 1.27, .02), (.3, .16, .2), 'Grafite', .03); M.prism([(-.09, c + 1.25), (.09, c + 1.25), (0, c + 1.0)], -.15, -.07, 'Rosso', 'z'); label(M, 'n_FORTUNA', (0, .24, -.349), .7, .15)
    for s in (-1, 1):
        M.tube([(s * .82, .2, -.1), (s * .96, .24, -.1), (s * .96, .24, .3), (s * .82, .2, .3)], .025, 'Grafite', 8); M.cyl((s * .56, .24, -.33), (s * .56, .25, -.38), .05, 'Rosso' if s < 0 else 'Verde', n=18)
    M.solid((0, 1.4, .05), (1.8, 2.8, .9)); return M


@prop
def Jukebox():
    """Jukebox di oggi, senza esagerare: cassa avorio dal tetto rosso, finestra con otto copertine, due altoparlanti."""
    M = Mesh('Jukebox'); zf = -.3; scocca(M, -.5, .1, .5, 1.76, zf, .3, 'Avorio', .16); M.prism([(-.5, 1.55), (.5, 1.55), (.5, 1.62)] + [(.34 + .165 * m.cos(a), 1.605 + .165 * m.sin(a)) for a in np.linspace(0, m.pi / 2, 7)] + [(-.34 - .165 * m.sin(a), 1.605 + .165 * m.cos(a)) for a in np.linspace(0, m.pi / 2, 7)], zf - .012, .308, 'Rosso', 'z')
    M.box((0, .15, 0), (1.04, .14, .66), 'Grafite', .03); piedi(M, (-.4, .4), (-.22, .22), .055, .09); griglia(M, 0, 1.63, zf - .014, .4, 3, .035)
    bezel(M, (-.43, .88, .43, 1.54), (-.38, .93, .38, 1.49), zf - .025, zf + .01, 'Grafite', .05, .03); M.box((0, 1.21, zf - .002), (.78, .58, .006), 'Black'); patch(M, 'i_MUSICA', (0, 1.44, zf - .006), .5, .072, .01)
    col = ('Rosso', 'FrameBlue', 'Verde', 'Ocra', 'Ocra', 'Turchese', 'Blue', 'Rosso')
    for i in range(8):
        x, y = -.27 + i % 4 * .18, 1.3 - i // 4 * .18; slab(M, x - .075, y - .075, x + .075, y + .075, zf - .014, zf, col[i], .012, .002); q = zf - .0155; t = 'Avorio'
        if i in (0, 5): whirl(M, x, y, [(.05, q), (0, q)], 'Black', 22); whirl(M, x, y, [(.018, q - .002), (0, q - .002)], t, 14)
        elif i in (1, 6): M.add([(x - .06, y - .05, q), (x + .06, y - .05, q), (x + .012, y + .045, q)], [(0, 1, 2)], t, False, orient=False)
        elif i in (2, 7): whirl(M, x - .02, y + .012, [(.026, q), (0, q)], t, 14); whirl(M, x + .02, y + .012, [(.026, q), (0, q)], t, 14); M.add([(x - .044, y + .004, q), (x, y - .052, q), (x + .044, y + .004, q)], [(0, 1, 2)], t, False, orient=False)
        else:
            for k in range(5): M.box((x - .044 + k * .022, y - .04 + (.02 + .018 * ((k * 3) % 4)) / 1, q), (.014, .04 + .036 * ((k * 3) % 4), .003), 'Black' if col[i] == 'Ocra' else t)
    for i in range(3): tasto(M, -.07 + i * .075, .81, zf, .062, .05, 'Ocra')
    slab(M, -.36, .78, -.16, .84, zf - .01, zf + .005, 'Grafite', .012, .003); M.box((-.26, .81, zf - .011), (.13, .01, .004), 'Black'); slab(M, .2, .77, .38, .85, zf - .01, zf + .005, 'Black', .015, .003); patch(M, 'n_onde', (.29, .81, zf - .0115), .085, .06, .006)
    for s in (-1, 1):
        whirl(M, s * .24, .5, [(.2, zf + .004), (.2, zf - .02), (.18, zf - .03), (.165, zf - .018)], 'Steel', 30); whirl(M, s * .24, .5, [(.168, zf - .018), (.09, zf - .004), (.07, zf - .006), (.055, zf - .022), (0, zf - .03)], 'Black', 30); M.box((s * .475, 1.2, zf - .012), (.022, .56, .022), 'TuboGiallo', .008); griglia(M, s * .501, 1.0, .05, .24, 6, .04, axis='x')
    viti(M, angoli(-.5, .22, .5, 1.52, .035), zf); M.solid((0, .85, 0), (1.06, 1.7, .68)); return M


def cabinet(name, i, tone, trim):
    """Cabinato. Lo schermo e' il piano x +-.235, y 1.02-1.36, inclinato: Sala.cs ci disegna sopra la partita."""
    M = Mesh(name); W = .36; side = [(-.33, .08), (.33, .08), (.33, 1.72), (.24, 1.82), (-.24, 1.82), (-.34, 1.76), (-.34, 1.56), (-.24, 1.47), (-.13, 1.36), (-.2, 1.02), (-.37, .92), (-.37, .84), (-.33, .8)]
    M.prism(blob(side, .985), -W + .02, W - .02, 'Grafite', 'x'); (u0, v0), (u1, v1) = etichette.corners(f'n_f{i}')[0], etichette.corners(f'n_f{i}')[2]; rim, px, _ = etichette.contour(f'n_f{i}', 72)
    for s in (-1, 1):
        M.prism(side, s * W - .022, s * W + .022, tone, 'x'); M.tube([(s * W, y, z) for z, y in side + side[:1]], .0145, trim, 6)
        g = [(s * (W + .0235), .88, .0)] + [(s * (W + .0235), .88 + b * .47, .02 - a * .33 * s * (1 if s > 0 else -1)) for a, b in rim]; uv = [px((0, 0))] + [px(e) for e in rim]; n = len(rim)
        M.add(g, [(0, 1 + k, 1 + (k + 1) % n) if s < 0 else (0, 1 + (k + 1) % n, 1 + k) for k in range(n)], 'Etichette3', False, orient=False, uvs=[[uv[0], uv[1 + k], uv[1 + (k + 1) % n]] if s < 0 else [uv[0], uv[1 + (k + 1) % n], uv[1 + k]] for k in range(n)])
    zf = -.33; slab(M, -.3, .14, .3, .76, zf - .012, zf + .01, 'Grafite', .03, .004); viti(M, angoli(-.3, .14, .3, .76), zf - .013); slab(M, -.2, .46, -.08, .64, zf - .024, zf, 'Steel', .015, .004); M.box((-.14, .57, zf - .025), (.01, .05, .004), 'Black', .002); tasto(M, .03, .56, zf - .012, .07, .07, 'Rosso'); griglia(M, 0, .2, zf - .0125, .4, 5); M.cyl((.22, .56, zf - .012), (.22, .56, zf - .022), .015, 'Steel', n=12)
    label(M, f'n_i{i}', (0, 1.66, -.347), .66, .185); P = lambda x, y: (x, y, -.2 + (y - 1.02) * (.07 / .34) - .006)
    M.add([P(-.33, 1.015), P(.33, 1.015), P(.33, 1.375), P(-.33, 1.375)], [(0, 1, 2, 3)], 'Black', False, orient=False); q = rounded(-.265, 1.03, .265, 1.365, .05, 6); t = rounded(-.24, 1.05, .24, 1.345, .04, 6); n = len(q); f3 = lambda L, d: [(x, y, P(x, y)[2] - d) for x, y in L]
    M.add(f3(q, .004) + f3(t, .012), [(k, (k + 1) % n, n + (k + 1) % n, n + k) for k in range(n)], 'Fondo', True, orient=False); M.add([(x, y, P(x, y)[2] - .004) for x, y in ((-.242, 1.047), (.242, 1.047), (.242, 1.348), (-.242, 1.348))], [(0, 1, 2, 3)], 'Etichette3', False, orient=False, uvs=[etichette.corners(f'n_s{i}')])
    D = lambda x, u, h=0.: (x, .92 + .1 * u + h, -.37 + .17 * u - h * .55); M.add([D(-.335, 0, .004), D(.335, 0, .004), D(.335, 1, .004), D(-.335, 1, .004)], [(0, 1, 2, 3)], 'Avorio', False, orient=False); a = D(-.17, .5)
    if i == 1:     # volante
        a = D(0, .5); C = np.array(D(0, .5, .07)); w = np.array((0, .55, .83)); M.cyl(a, tuple(C), .018, 'Grafite', n=10); M.tube([tuple(C + .1 * m.cos(e) * np.array((1, 0, 0)) + .1 * m.sin(e) * np.array((0, .86, .5))) for e in np.linspace(0, TAU, 25)], .014, 'Black', 8)
        for e in (m.pi, 0, m.pi * 1.5): M.cyl(tuple(C), tuple(C + .1 * m.cos(e) * np.array((1, 0, 0)) + .1 * m.sin(e) * np.array((0, .86, .5))), .01, 'Grafite', n=7)
    elif i == 2:   # mulinello
        M.cyl((a[0] - .05, a[1] + .05, a[2]), (a[0] + .05, a[1] + .05, a[2]), .035, 'Ocra', n=18); M.tube([(a[0] + .05, a[1] + .05, a[2]), (a[0] + .085, a[1] + .05, a[2]), (a[0] + .085, a[1] + .09, a[2] - .02)], .008, 'Steel', 7); M.ball((a[0] + .1, a[1] + .09, a[2] - .02), .016, 'Black', 10, 7)
        for s in (-1, 1): M.box((a[0] + s * .058, a[1] + .025, a[2]), (.012, .08, .06), 'Grafite', .004)
    else:
        M.lathe((a[0], a[1] - .002, a[2]), [(.045, 0), (.04, .012), (.014, .018)], 'Grafite', 20); M.cyl(a, (a[0], a[1] + .085, a[2] - .03), .009, 'Steel', n=10); M.ball((a[0], a[1] + .1, a[2] - .036), .03, 'Rosso', 18, 12)
    for k in range(4 if i == 0 else 2):
        c = D((.06 if i == 0 else .19) + k % 2 * .075, .68 - k // 2 * .4); M.cyl((c[0], c[1], c[2]), (c[0], c[1] + .018, c[2] - .01), .025, ('Blue', 'Ocra', 'Verde')[i] if k or i != 1 else 'Rosso', .022, 18)
    M.box((0, 1.465, -.25), (.6, .02, .1), 'Bulb')
    for x in (-.28, .28):
        for z in (-.26, .26): M.cyl((x, 0, z), (x, .09, z), .035, 'Black', n=12)
    M.solid((0, .92, 0), (.78, 1.84, .72)); return M


@prop
def CabinatoRazzo(): return cabinet('CabinatoRazzo', 0, 'Avorio', 'Blue')


@prop
def CabinatoCorsa(): return cabinet('CabinatoCorsa', 1, 'Avorio', 'Rosso')


@prop
def CabinatoPesca(): return cabinet('CabinatoPesca', 2, 'Avorio', 'Verde')


# ---------------------------------------------------------------- arredi
@prop
def Sofa():
    """Divano verde a canne, bordi tondi, due cuscini."""
    M = Mesh('Sofa'); c = 'FabricGreen'; M.box((0, .07, .0), (2.1, .08, .74), 'Grafite', .02); M.soft((0, .25, .02), (2.3, .3, .86), c, .3)
    for i in range(3): M.soft((-.63 + i * .63, .42, -.09), (.65, .2, .68), c, .36)
    for i in range(9): M.soft((-.88 + i * .22, .7, .3), (.235, .7, .24), c, .5)
    for s in (-1, 1):
        for k in range(3): M.soft((s * 1.05, .52, -.28 + k * .24), (.24, .5, .27), c, .5)
        M.soft((s * .72, .66, .08), (.36, .34, .14), 'FabricCream' if s < 0 else 'FabricRed', .5, tilt=-16)
        for z in (-.28, .3): M.cyl((s * .9, 0, z), (s * .9, .06, z), .035, 'Black', n=10)
    M.solid((0, .4, 0), (2.3, .9, .88)); return M


@prop
def Chandelier():
    """Lampadario ad anello: cerchio avorio e ottone, luce calda sotto, tre tiranti."""
    M = Mesh('Chandelier'); M.cyl((0, 0, 0), (0, -.06, 0), .13, 'Grafite', n=22); M.cyl((0, -.05, 0), (0, -.5, 0), .016, 'Grafite', n=8); M.lathe((0, -.56, 0), [(.03, 0), (.06, .03), (.03, .07)], 'Grafite', 14); n = 40; a = lambda i: i * TAU / n
    sec = ((.68, -1.14), (.78, -1.14), (.78, -1.02), (.68, -1.02)); M.add([(r * m.cos(a(i)), y, r * m.sin(a(i))) for r, y in sec for i in range(n)], [(j * n + i, j * n + (i + 1) % n, (j + 1) % 4 * n + (i + 1) % n, (j + 1) % 4 * n + i) for j in range(4) for i in range(n)], 'Avorio', False, orient=False)
    M.add([(r * m.cos(a(i)), y, r * m.sin(a(i))) for r, y in sec for i in range(n)], [(j * n + i, (j + 1) % 4 * n + i, (j + 1) % 4 * n + (i + 1) % n, j * n + (i + 1) % n) for j in range(4) for i in range(n)], 'Avorio', False, orient=False)
    M.tube([(.73 * m.cos(a(i)), -1.145, .73 * m.sin(a(i))) for i in range(n + 1)], .034, 'Bulb', 8); M.tube([(.78 * m.cos(a(i)), -1.025, .78 * m.sin(a(i))) for i in range(n + 1)], .012, 'Ottone', 6); M.tube([(.3 * m.cos(a(i)), -1.25, .3 * m.sin(a(i))) for i in range(0, n + 1, 2)], .028, 'Bulb', 8); M.tube([(.3 * m.cos(a(i)), -1.215, .3 * m.sin(a(i))) for i in range(0, n + 1, 2)], .022, 'Ottone', 6)
    for k in range(3):
        b = k * TAU / 3 + .3; M.cyl((.02 * m.cos(b), -.53, .02 * m.sin(b)), (.73 * m.cos(b), -1.03, .73 * m.sin(b)), .009, 'Grafite', n=6); M.cyl((.02 * m.cos(b), -.55, .02 * m.sin(b)), (.3 * m.cos(b), -1.21, .3 * m.sin(b)), .007, 'Grafite', n=6)
        with M.at(.0, -1.08, 0, k * 120 + 40): M.box((0, 0, .73), (.12, .13, .11), 'Ottone', .008)
    return M


@prop
def PlantPot():
    """Pianta a foglie larghe in un vaso avorio."""
    M = Mesh('PlantPot'); M.lathe((0, 0, 0), [(.17, 0), (.2, .0), (.2, .05)], 'Grafite', 24); M.lathe((0, .04, 0), [(.2, 0), (.29, .05), (.3, .3), (.27, .42), (.24, .42), (.25, .34)], 'Avorio', 26); M.cyl((0, .38, 0), (0, .42, 0), .24, 'Soil', n=20)
    for i in range(13):
        a, h, L = i * 2.4, .7 + .5 * ((i * 37) % 10) / 10, .32 + .03 * (i % 4); p = [(L * q ** 1.4 * m.cos(a), .41 + h * m.sin(q * 2.0) * .8, L * q ** 1.4 * m.sin(a)) for q in np.linspace(0, 1, 8)]; w = [.012, .02, .06, .1, .115, .1, .06, .004]; t = (-m.sin(a), 0, m.cos(a))
        g = [[tuple(c[k] + s * w[j] * t[k] + (-.02 if s == 0 and k == 1 else 0) for k in range(3)) for s in (-1, 0, 1)] for j, c in enumerate(p)]; M.sheet(g, 'Greens' if i % 2 else 'VineDark', True); M.sheet(g, 'VineDark', True, flip=True)
    M.solid((0, .4, 0), (.5, .8, .5)); return M


@prop
def Safe():
    """Cassaforte: cassa grafite, porta avorio con maniglia gialla e tastierino."""
    M = Mesh('Safe'); M.box((0, .55, .02), (.86, .98, .74), 'Grafite', .05, solid=True); zf = -.35; slab(M, -.37, .12, .37, .98, zf - .05, zf + .02, 'Avorio', .04, .012); q = zf - .051; patch(M, 'i_CASSAFORTE', (0, .88, q - .0015), .5, .08, .01)
    for y in (.3, .78): M.box((.385, y, zf - .03), (.05, .16, .07), 'Steel', .01)
    M.cyl((-.19, .58, q), (-.19, .58, q - .05), .06, 'Grafite', n=22); M.box((-.19, .5, q - .05), (.06, .26, .04), 'Grafite', .02); M.box((-.19, .47, q - .073), (.03, .16, .012), 'Ocra', .006)
    slab(M, .03, .36, .29, .76, q - .018, q + .005, 'Black', .03, .005); spia(M, .24, .72, q - .018)
    for i, k in enumerate(('1', '2', '3', '4', '5', '6', '7', '8', '9', 'no', '0', 'ok')):
        x, y = .09 + i % 3 * .07, .655 - i // 3 * .075; tasto(M, x, y, q - .017, .056, .058, 'Avorio' if len(k) == 1 else 'Rosso' if k == 'no' else 'Verde', .008); patch(M, 'i_t' + k, (x, y, q - .0265), .044, .042, .004)
    griglia(M, -.24, .18, q, .16, 3); viti(M, angoli(-.37, .12, .37, .98, .035), q, .01)
    for x in (-.32, .32):
        for z in (-.24, .28): M.cyl((x, 0, z), (x, .07, z), .05, 'Ocra', n=14)
    return M


@prop
def Statue():
    """Dadi d'oro: due dadi giganti in bilico sul piedistallo."""
    import props
    M = Mesh('Statue'); M.lathe((0, 0, 0), [(.5, 0), (.5, .08), (.46, .1), (.42, .5), (.46, .55), (.46, .6), (.01, .61)], 'Grafite', 36); M.tube([(.465 * m.cos(a), .575, .465 * m.sin(a)) for a in np.linspace(0, TAU, 37)], .012, 'Ottone', 7); slab(M, -.2, .26, .2, .38, -.47, -.4, 'Ottone', .012, .004)
    def dado(cy, k, yaw, tilt, cz=0.):
        R = lambda p: _gira(p, yaw, tilt, (0, cy, cz)); q = Mesh('d'); q.box((0, 0, 0), (k, k, k), 'Ottone', k * .14); h = k / 2
        faces = dict(a=((0, 0, -1), 5), b=((0, 0, 1), 2), c=((1, 0, 0), 3), d=((-1, 0, 0), 4), e=((0, 1, 0), 6), f=((0, -1, 0), 1)); P = {1: [(0, 0)], 2: [(-1, -1), (1, 1)], 3: [(-1, -1), (0, 0), (1, 1)], 4: [(-1, -1), (1, -1), (-1, 1), (1, 1)], 5: [(-1, -1), (1, -1), (-1, 1), (1, 1), (0, 0)], 6: [(-1, -1), (1, -1), (-1, 1), (1, 1), (-1, 0), (1, 0)]}
        M.add([R(p) for p in q.v], q.f, 'Ottone', True)
        for n, c in faces.values():
            n = np.array(n, float); u = np.array((n[1], n[2], n[0])); v = np.cross(n, u)
            for a, b in P[c]:
                o = n * h + (u * a + v * b) * k * .25; M.cyl(R(tuple(o - n * .01)), R(tuple(o + n * .004)), k * .085, 'Black', n=14)
    dado(1.02, .8, 24, 0); dado(1.83, .72, -14, 11, .02); M.solid((0, .9, 0), (1.0, 1.9, 1.0)); return M


def _gira(p, yaw, tilt, c):
    a, b = m.radians(yaw), m.radians(tilt); x, y, z = p; y, z = y * m.cos(b) - z * m.sin(b), y * m.sin(b) + z * m.cos(b); return (c[0] + x * m.cos(a) + z * m.sin(a), c[1] + y, c[2] - x * m.sin(a) + z * m.cos(a))


@prop
def Bar():
    """Bancone avorio col taglio rosso e bottigliera grafite illuminata. Fra i due resta il corridoio di chi serve."""
    M = Mesh('Bar'); M.prism(rounded(-1.95, -.3, 1.95, .34, .14, 6), 0, .12, 'Grafite'); M.prism(rounded(-2.02, -.36, 2.02, .36, .16, 7), .12, 1.0, 'Avorio'); top = rounded(-2.13, -.5, 2.13, .43, .2, 8); ring = lambda k, y: [(x * (1 - k / 2.13), y, (z + .035) * (1 - k / .465) - .035) for x, z in top]; M.loft([ring(.02, .995), ring(0, 1.01), ring(0, 1.07), ring(.014, 1.085)], 'Grafite')
    M.box((0, .965, -.39), (3.7, .018, .02), 'Bulb', .004); M.prism([(.95, .16), (1.82, .16), (1.82, .92), (1.5, .92)], -.372, -.355, 'Rosso', 'z'); patch(M, 'i_HUSTLE', (-1.0, .56, -.3625), 1.05, .27, .01); viti(M, [(-1.84, .18), (-1.84, .9)], -.362, .012)
    M.tube([(-2.05, .2, -.1), (-2.0, .2, -.36), (-1.8, .2, -.53), (1.8, .2, -.53), (2.0, .2, -.36), (2.05, .2, -.1)], .026, 'Steel', 10)
    for x in (-1.5, -.5, .5, 1.5): M.box((x, .2, -.46), (.04, .07, .19), 'Steel', .012)
    # bottigliera
    for s in (-1, 1): M.box((s * 1.95, 1.72, 1.42), (.1, 1.68, .5), 'Grafite', .03)
    M.box((0, 2.5, 1.4), (4.0, .12, .56), 'Grafite', .04); M.box((0, 1.72, 1.63), (3.84, 1.6, .05), 'Avorio'); M.box((0, .46, 1.4), (3.9, .9, .5), 'Grafite', .02); M.box((0, .93, 1.37), (4.04, .06, .6), 'Grafite', .02); M.box((0, 2.43, 1.22), (3.7, .018, .03), 'Bulb', .004)
    for i in range(5):
        slab(M, -1.86 + i * .76, .1, -1.18 + i * .76, .84, 1.135, 1.16, 'Avorio', .03, .005); maniglia(M, -1.26 + i * .76, .4, -1.26 + i * .76, .58, 1.137, 'Black', .01, .025)
    names = (['Naturale', 'Frizzante', 'Limonata', None, 'Aranciata', 'Uva', 'Naturale', 'Limonata', None, 'Aranciata', 'Uva', 'Frizzante', 'Naturale', 'Limonata'], ['Bionda', 'Rossa', 'Ipa', 'Spritz', 'Aperitivo', None, 'Bionda', 'Ipa', 'Rossa', None, 'Aperitivo', 'Spritz', 'Bionda', 'Ipa'])
    for k, y in enumerate((1.52, 1.99)):
        M.box((0, y - .02, 1.43), (3.8, .035, .34), 'Grafite', .008); M.box((0, y - .045, 1.28), (3.6, .014, .02), 'Bulb', .003)
        for i, q in enumerate(names[k]):
            x = -1.66 + i * .2555
            if q: birra(M, q, x, y, 1.38, 1.25)
            else:
                for j in range(3): M.lathe((x - .05 + j * .05 * (j < 2) * 2 + (.05 if j == 2 else 0) - (.0 if j < 2 else .05), y + (.085 if j == 2 else 0), 1.38), [(.037, 0), (.031, .085)], 'Pane', 12)
    with M.at(-1.25, .96, 1.34): _espresso(M)
    with M.at(-1.72, .96, 1.34):
        M.box((0, .16, 0), (.17, .32, .2), 'Verde', .03); M.lathe((0, .32, 0), [(.05, 0), (.095, .07), (.095, .16)], 'Pane', 16); M.lathe((0, .32, 0), [(.045, 0), (.088, .07), (.088, .12), (.001, .125)], 'Caffe', 14); M.cyl((0, .48, 0), (0, .5, 0), .1, 'Black', n=16); M.cyl((0, .2, -.09), (0, .15, -.13), .025, 'Steel', n=10)
    for x in (-.5, -.38, -.26, -.14):
        M.lathe((x, 1.28, 1.3), [(.03, 0), (.042, .05), (.03, .1), (.006, .12), (.006, .17), (.034, .176)], 'Pane', 12)
    M.tube([(-.58, 1.455, 1.3), (-.06, 1.455, 1.3)], .006, 'Steel', 6)
    for i in range(6): M.lathe((.2, .96 + i * .016, 1.36), [(.07, 0), (.1, .014), (.09, .014)], 'White', 18)
    with M.at(1.2, .96, 1.34): M.cyl((0, 0, 0), (0, .34, 0), .03, 'Steel', n=12); M.cyl((0, .33, 0), (0, .33, -.16), .022, 'Steel', n=10); M.cyl((0, .34, 0), (0, .48, 0), .022, 'Ocra', n=10); M.cyl((0, .33, -.15), (0, .25, -.16), .012, 'Steel', n=8)
    M.box((.85, 1.18, -.0), (.15, .19, .13), 'Grafite', .02); M.box((.85, 1.18, -.067), (.1, .11, .006), 'White')
    for x, z in ((.1, -.18), (.4, -.14)): M.cyl((x, 1.085, z), (x, 1.091, z), .062, 'Rosso', n=22); M.lathe((x, 1.092, z), [(.036, 0), (.044, .1), (.04, .1), (.034, .012)], 'Pane', 14); M.lathe((x, 1.1, z), [(.034, 0), (.039, .06), (.001, .061)], 'Ambra', 12)
    for i in range(2):
        x = -1.55 + i * .3; M.lathe((x, 1.085, -.12), [(.062, 0), (.066, .008), (.03, .012)], 'White', 18); M.lathe((x, 1.095, -.12), [(.026, 0), (.04, .05), (.035, .05), (.024, .012)], 'White', 16)
    for i in range(3): sgabello(M, -1 + i, -.86, 'FabricRed', 0)
    M.solid((0, .6, -.03), (4.2, 1.2, .9)); M.solid((0, 1.1, 1.4), (4.04, 2.2, .6)); return M


def _espresso(M):
    """Macchina del caffe' a due gruppi."""
    M.box((0, .3, .02), (.62, .26, .34), 'Avorio', .03)
    for s in (-1, 1): M.box((s * .325, .24, .0), (.03, .46, .4), 'Rosso', .012)
    M.box((0, .05, -.04), (.62, .07, .42), 'Steel', .012); M.box((0, .09, -.1), (.56, .008, .26), 'Black'); M.box((0, .14, .12), (.6, .12, .1), 'Grafite'); M.box((0, .34, -.153), (.16, .07, .008), 'Black', .004); M.box((0, .44, .02), (.64, .03, .36), 'Steel', .01)
    for s in (-1, 1):
        M.cyl((s * .15, .2, -.1), (s * .15, .17, -.1), .045, 'Steel', n=16); M.cyl((s * .15, .17, -.1), (s * .15, .145, -.1), .04, 'Grafite', n=16); M.tube([(s * .15, .155, -.13), (s * .15, .145, -.26)], .015, 'Black', 8)
        for k in range(3): M.cyl((s * (.14 + k * .055), .34, -.15), (s * (.14 + k * .055), .34, -.165), .016, 'Grafite', n=12)
        M.tube([(s * .28, .28, -.14), (s * .29, .2, -.2), (s * .285, .11, -.2)], .009, 'Chrome', 7)
    for i in range(5):
        for j in range(2): M.lathe((-.22 + i * .11, .457, -.05 + j * .13), [(.028, 0), (.04, .012), (.043, .055), (.037, .055), (.03, .02)], 'White', 11)


# ---------------------------------------------------------------- palestra
@prop
def BoxingRing():
    """Ring da pugilato: pedana grafite, tappeto blu col bordo chiaro, paracolpi rossi agli angoli, tre corde, scaletta."""
    M = Mesh('BoxingRing'); M.box((0, .27, 0), (4.6, .54, 4.6), 'Grafite', .02); M.box((0, .58, 0), (4.6, .06, 4.6), 'Avorio', .015); M.box((0, .6125, 0), (4.15, .004, 4.15), 'Blue')
    with M.at(0, .616, 0): M.add(*flat_text('HUSTLE', .5), 'Avorio')
    for q in range(4):
        with M.at(yaw=q * 90):
            for x in (-1.5, 1.5): griglia(M, x, .2, -2.303, .7, 4, .05)
            slab(M, -.55, .12, .55, .42, -2.325, -2.29, 'Rosso' if q % 2 == 0 else 'Verde', .03, .006)
            M.box((-2.16, 1.15, -2.16), (.13, 1.2, .13), 'Grafite', .02)
            with M.at(-2.03, 1.2, -2.03, 45): M.box((0, 0, 0), (.2, .95, .12), 'Rosso' if q % 2 == 0 else 'Avorio', .04)
            for k, t in enumerate(('Avorio', 'Rosso', 'Avorio')):
                y = .9 + k * .32; M.cyl((-2.1, y, -2.1), (2.1, y, -2.1), .026, t, n=8)
                for x in (-1.96, 1.96): M.cyl((x - .05, y, -2.1), (x + .05, y, -2.1), .035, 'Steel', n=8)
            for x in (-.7, .7): M.cyl((x, .9, -2.1), (x, 1.54, -2.1), .012, 'Grafite', n=6)
    M.solid((0, .305, 0), (4.6, .61, 4.6))
    for s in (-1, 1):
        M.solid((s * 2.1, 1.25, 0), (.12, 1.3, 4.3)); M.solid((0, 1.25, s * 2.1), (4.3, 1.3, .12))
    return M


def _sacco(M, y0=0.):
    M.lathe((0, y0 + .8, 0), [(.02, 0), (.17, .015), (.2, .06), (.205, .5), (.2, 1.14), (.17, 1.19), (.02, 1.2)], 'Rosso', 24)
    for y in (.88, 1.84): M.lathe((0, y0 + y, 0), [(.206, 0), (.212, .01), (.212, .05), (.206, .06)], 'Black', 24)
    M.box((0, y0 + 1.36, -.204), (.17, .17, .012), 'Avorio', .004); M.text('H', (0, y0 + 1.36, -.213), .15, 'Rosso', .006)
    for i in range(4):
        a = i * TAU / 4 + .78; M.cyl((.17 * m.cos(a), y0 + 1.97, .17 * m.sin(a)), (.015 * m.cos(a), y0 + 2.2, .015 * m.sin(a)), .01, 'Steel', n=6); M.cyl((.19 * m.cos(a), y0 + 1.9, .19 * m.sin(a)), (.17 * m.cos(a), y0 + 1.99, .17 * m.sin(a)), .014, 'Black', n=6)
    M.ball((0, y0 + 2.21, 0), .03, 'Steel', 10, 7); M.tube([(.022 * m.cos(a), y0 + 2.26 + .035 * m.sin(a), 0) for a in np.linspace(0, TAU, 13)], .008, 'Steel', 5)


def _telaio(M):
    """Cavalletto del sacco: due gambe per lato, traversa, ganasce gialle."""
    for s in (-1, 1):
        M.tube([(s * .72, .05, .0), (s * .7, 2.0, .0), (s * .6, 2.34, 0), (s * .42, 2.42, 0), (0, 2.42, 0)], .045, 'Grafite', 10); M.box((s * .72, .045, 0), (.12, .09, 1.15), 'Grafite', .025); M.tube([(s * .72, .08, -.46), (s * .712, .7, -.02)], .028, 'Grafite', 8); M.tube([(s * .72, .08, .46), (s * .712, .7, .02)], .028, 'Grafite', 8); M.box((s * .715, .78, 0), (.115, .3, .115), 'Ocra', .02)
        for z in (-.55, .55): M.box((s * .72, .05, z), (.14, .1, .08), 'Black', .02)
    M.box((0, 2.4, 0), (.14, .1, .13), 'Steel', .02); M.cyl((0, 2.36, 0), (0, 2.27, 0), .012, 'Steel', n=8)


@prop
def SaccoBox():
    """Sacco col suo cavalletto, com'e' montato in palestra."""
    M = Mesh('SaccoBox'); _sacco(M); _telaio(M); M.solid((0, 1.2, 0), (.5, 1.6, .5)); return M


@prop
def Dumbbells():
    """Rastrelliera dei pesi: tre ripiani inclinati, manubri esagonali."""
    M = Mesh('Dumbbells')
    for s in (-1, 1):
        M.prism([(-.24, .05), (.24, .05), (.12, 1.05), (-.02, 1.05)], s * .96 - .03, s * .96 + .03, 'Grafite', 'x'); M.box((s * .96, .03, 0), (.09, .06, .54), 'Black', .015); griglia(M, s * .991, .35, .0, .16, 5, .07, axis='x')
    for k, (y, z) in enumerate(((.22, -.06), (.56, -.0), (.9, .05))):
        for d in (-.1, .1): M.box((0, y + d * .2, z + d), (1.9, .03, .07), 'Grafite', .008, tilt=(-12, 0))
        M.box((0, y - .035, z - .15), (1.9, .05, .016), ('Rosso', 'Ocra', 'Verde')[k], .004); n = (5, 6, 7)[k]
        for i in range(n):
            x = -.8 + i * 1.6 / (n - 1); r = (.088, .075, .06)[k]; c = y + .035 + r; M.cyl((x, c, z - .1), (x, c, z + .1), .018, 'Chrome', n=8)
            for q in (-1, 1): M.cyl((x, c, z + q * .05), (x, c, z + q * .15), r, 'Rubber', n=6); M.cyl((x, c, z + q * .15), (x, c, z + q * .154), r * .45, 'Steel', n=12)
    M.solid((0, .5, 0), (2, 1, .5)); return M


@prop
def Panca():
    """Panca regolabile per gli allenamenti."""
    M = Mesh('Panca'); M.box((0, .07, 0), (.09, .07, 1.35), 'Grafite', .015)
    for z in (-.66, .66): M.box((0, .05, z), (.52, .07, .09), 'Grafite', .015); [M.box((s * .27, .05, z), (.06, .09, .11), 'Ocra', .02) for s in (-1, 1)]
    M.tube([(0, .1, .5), (0, .42, .12)], .032, 'Grafite', 8); M.tube([(0, .1, -.52), (0, .4, -.3)], .032, 'Grafite', 8); M.box((0, .4, -.1), (.07, .05, .75), 'Grafite', .01); M.soft((0, .47, -.32), (.3, .1, .42), 'Verde', .25)
    with M.at(0, 0, 0):
        q = m.radians(42); c, s = m.cos(q), m.sin(q); P = lambda u, v: (v * -s * 1. + .0, 0, 0); pts = [(0, .5 + u * s, .0 + u * c) for u in (0, .8)]
        ring = lambda u, w, d0, d1: [(-w, .46 + u * s + d0 * c, -.06 + u * c - d0 * s), (w, .46 + u * s + d0 * c, -.06 + u * c - d0 * s), (w, .46 + u * s + d1 * c, -.06 + u * c - d1 * s), (-w, .46 + u * s + d1 * c, -.06 + u * c - d1 * s)]
        M.loft([ring(.0, .12, .03, .07), ring(.03, .14, .02, .1), ring(.82, .15, .02, .1), ring(.86, .13, .03, .07)], 'Verde'); M.tube([(0, .44, -.02), (0, .44 + .7 * s, -.02 + .7 * c)], .026, 'Grafite', 8); M.tube([(0, .1, .34), (0, .44 + .5 * s, -.0 + .5 * c)], .022, 'Ocra', 8)
    M.solid((0, .35, 0), (.5, .7, 1.4)); return M


@prop
def Guantoni():
    """Un paio di guantoni rossi appoggiati."""
    M = Mesh('Guantoni')
    for s in (-1, 1):
        x = s * .13; M.ball((x, .28, 0), (.1, .13, .1), 'Rosso', 20, 14); M.ball((x, .2, -.01), (.09, .1, .09), 'Rosso', 18, 12); M.ball((x - s * .09, .22, -.05), (.04, .085, .045), 'Rosso', 14, 10); M.lathe((x, .0, 0), [(.07, 0), (.075, .01), (.07, .14)], 'Avorio', 20); M.lathe((x, .02, 0), [(.0765, 0), (.0765, .045)], 'Grafite', 20); M.tube([(x + .073 * m.cos(a), .135, .073 * m.sin(a)) for a in np.linspace(0, TAU, 21)], .012, 'Rosso', 6)
    return M


# ---------------------------------------------------------------- officina
@prop
def CarLift():
    """Ponte sollevatore: due colonne avorio su base verde, bracci gialli, pulsantiera."""
    M = Mesh('CarLift')
    for s in (-1, 1):
        x = s * 1.45; M.box((x, 1.62, 0), (.26, 2.75, .32), 'Avorio', .03); M.box((x, .24, 0), (.32, .4, .4), 'Verde', .03); M.box((x, .04, 0), (.6, .08, .9), 'Grafite', .02); M.box((x - s * .131, 1.6, 0), (.01, 2.4, .12), 'Grafite'); M.box((x - s * .15, 1.28, 0), (.16, .3, .26), 'Grafite', .02); griglia(M, x, 2.3, -.162, .14, 6, .04); viti(M, [(x + a * .25, .085) for a in (-1, 1)], -.38, .02)
        for z in (-1, 1): M.cyl((x - s * .16, 1.25, z * .08), (x * .45, 1.25, z * .9), .05, 'Ocra', n=10); M.cyl((x * .45, 1.22, z * .9), (x * .45, 1.32, z * .9), .09, 'Grafite', n=16)
    M.box((0, 3.02, 0), (3.1, .14, .24), 'Grafite', .03); slab(M, 1.36, 1.3, 1.54, 1.72, -.235, -.155, 'Grafite', .03, .006); M.cyl((1.45, 1.6, -.235), (1.45, 1.6, -.26), .035, 'Green', n=16); M.cyl((1.45, 1.46, -.235), (1.45, 1.46, -.265), .042, 'Rosso', n=16); M.tube([(1.45, 1.72, -.19), (1.5, 2.4, -.19), (1.5, 3.0, -.1)], .014, 'Black', 7)
    for s in (-1, 1): M.solid((s * 1.45, 1.5, 0), (.4, 3, .5))
    return M


def _gomma(M, x, y, z, flat=True, tilt=0):
    prof = [(.17, 0), (.2, -.006), (.29, .0), (.325, .03), (.33, .05), (.33, .15), (.325, .17), (.29, .2), (.2, .206), (.17, .2), (.155, .1), (.17, 0)]
    n = 24; v = []
    for r, h in prof:
        for i in range(n):
            a = i * TAU / n; p = (r * m.cos(a), h, r * m.sin(a))
            if not flat: b = m.radians(90 - tilt); p = (p[0], p[2] * m.sin(b) + .33 + (p[1] - .1) * m.cos(b), (p[1] - .1) * m.sin(b) - p[2] * m.cos(b))
            v.append((x + p[0], y + p[1], z + p[2]))
    M.add(v, [(j * n + i, (j + 1) * n + i, (j + 1) * n + (i + 1) % n, j * n + (i + 1) % n)[::-1 if flat else 1] for j in range(len(prof) - 1) for i in range(n)], 'Rubber', True, orient=False)
    for i in range(0, n * 2):
        a = i * TAU / (n * 2)
        if flat: M.box((x + .331 * m.cos(a), y + .1 + .035 * (-1) ** i, z + .331 * m.sin(a)), (.016, .05, .016), 'Rubber', 0)


@prop
def Tires():
    """Pila di gomme col battistrada, una appoggiata di lato."""
    M = Mesh('Tires')
    for x, z, n in ((0, 0, 4), (.68, .1, 3)):
        for i in range(n): _gomma(M, x + .015 * (i % 2), i * .206, z)
    _gomma(M, .32, 0, -.5, False, 14); M.solid((.3, .4, -.1), (1.3, .8, 1.1)); return M


@prop
def ToolBench():
    """Banco da lavoro: piano di legno, cassettiera, morsa rossa, pannello forato con le chiavi e la luce."""
    M = Mesh('ToolBench'); M.box((0, .87, 0), (2.4, .07, .7), 'WoodPale', .015); M.box((0, .42, .03), (2.3, .78, .58), 'Grafite', .02); piedi(M, (-1.05, 1.05), (-.2, .25), .05, .05)
    slab(M, -1.08, .1, -.06, .78, -.285, -.25, 'Verde', .02, .005); patch(M, 'i_BANCO', (-.57, .6, -.2865), .5, .15, .01); maniglia(M, -.15, .36, -.15, .54, -.283, 'Steel', .011, .03)
    for i in range(2):
        for j in range(4): x, y = .27 + i * .54, .17 + j * .17; slab(M, x - .25, y - .075, x + .25, y + .075, -.283, -.25, 'Steel', .012, .004); maniglia(M, x - .12, y + .02, x + .12, y + .02, -.282, 'Grafite', .009, .025)
    M.box((0, 1.6, .32), (2.4, 1.1, .05), 'Grafite', .01); M.box((0, 2.17, .17), (2.4, .05, .34), 'Grafite', .01); M.box((0, 2.14, .1), (1.8, .012, .08), 'Bulb')
    for i in range(7):       # chiavi in scala
        x, h = -1.02 + i * .12, .3 - i * .025; M.box((x, 1.7, .285), (.03, h, .012), 'Chrome', .004)
        for s in (-1, 1): M.cyl((x, 1.7 + s * h / 2, .278), (x, 1.7 + s * h / 2, .292), .034, 'Chrome', n=10)
    for i, c in enumerate(('Rosso', 'Ocra', 'Verde', 'Rosso')): x = .0 + i * .11; M.cyl((x, 1.62, .28), (x, 1.76, .28), .02, c, n=10); M.cyl((x, 1.48, .28), (x, 1.62, .28), .007, 'Steel', n=6)
    for i, c in enumerate(('Rosso', 'Verde')):
        for s in (-1, 1): M.tube([(.56 + i * .18 + s * .005, 1.72, .28), (.56 + i * .18 - s * .02, 1.64, .28), (.56 + i * .18 - s * .035, 1.5, .28)], .012, c, 6)
    for i in range(2):
        for j in range(2): M.box((.98 + i * .0 - j * .0 + (i - .5) * .2, 1.5 + j * .18, .23), (.17, .12, .13), ('Ocra', 'Blue')[(i + j) % 2], .015)
    with M.at(.85, .905, -.1): M.box((0, .03, 0), (.18, .06, .2), 'Rosso', .015); M.box((0, .12, .05), (.2, .14, .08), 'Rosso', .02); M.box((0, .14, -.1), (.2, .1, .06), 'Rosso', .02); M.cyl((0, .11, -.13), (0, .11, -.26), .018, 'Steel', n=10); M.cyl((-.08, .11, -.24), (.08, .11, -.24), .009, 'Chrome', n=8)
    M.box((-.85, .95, .05), (.3, .09, .2), 'Blue', .015); M.solid((0, .7, .05), (2.4, 1.4, .7)); return M


@prop
def CarrelloAttrezzi():
    """Carrello porta attrezzi rosso con le ruote."""
    M = Mesh('CarrelloAttrezzi'); M.box((0, .5, 0), (.78, .7, .46), 'Grafite', .025); M.box((0, .87, 0), (.84, .05, .52), 'Grafite', .02); patch(M, 'i_ATTREZZI', (0, .25, -.2455), .5, .1, .008); slab(M, -.36, .18, .36, .32, -.243, -.22, 'Rosso', .01, .003)
    for j in range(3): y = .4 + j * .15; slab(M, -.36, y - .065, .36, y + .065, -.245, -.22, 'Rosso', .012, .004); maniglia(M, -.28, y + .03, .28, y + .03, -.243, 'Steel', .011, .028)
    for s in (-1, 1):
        for z in (-.17, .17): M.cyl((s * .31 - .025, .07, z), (s * .31 + .025, .07, z), .07, 'Black', n=16); M.box((s * .31, .12, z), (.07, .06, .06), 'Steel', .008)
    M.tube([(.4, .8, -.18), (.5, .84, -.18), (.5, .84, .18), (.4, .8, .18)], .018, 'Steel', 8); M.box((-.2, .94, .05), (.24, .1, .18), 'Ocra', .015); M.box((.08, .94, .06), (.22, .1, .18), 'Blue', .015); M.lathe((.3, .895, .05), [(.045, 0), (.045, .12), (.018, .16)], 'White', 14); M.cyl((.3, 1.04, .05), (.3, 1.08, .05), .016, 'Rosso', n=10); M.box((.285, 1.09, .05), (.09, .05, .03), 'Rosso', .01); M.solid((0, .47, 0), (.86, .94, .54)); return M


@prop
def Compressore():
    """Compressore ARIA: serbatoio verde, motore grafite, manometro, ruote."""
    M = Mesh('Compressore'); M.cyl((-.42, .4, 0), (.42, .4, 0), .2, 'Verde', n=28)
    for s in (-1, 1): M.ball((s * .42, .4, 0), (.12, .2, .2), 'Verde', 22, 14)
    patch(M, 'i_ARIA', (0, .41, -.2035), .34, .13, .01); M.box((0, .62, 0), (.6, .05, .26), 'Grafite', .01); M.box((-.1, .76, 0), (.28, .24, .24), 'Grafite', .04); M.cyl((.05, .75, 0), (.3, .75, 0), .1, 'Grafite', n=20); griglia(M, -.1, .68, -.1225, .2, 5, .035)
    M.cyl((-.3, .78, -.1), (-.3, .78, -.13), .055, 'Steel', n=20); M.cyl((-.3, .78, -.13), (-.3, .78, -.133), .046, 'White', n=20); M.box((-.295, .79, -.1345), (.005, .04, .002), 'Rosso', tilt=(0, -30)); M.cyl((-.3, .6, -.05), (-.3, .78, -.1), .014, 'Steel', n=8); M.cyl((-.38, .72, -.05), (-.38, .78, -.05), .028, 'Rosso', n=12); M.tube([(-.3, .7, .05), (-.42, .74, .1), (-.54, .6, .1), (-.5, .4, .24), (-.2, .3, .25)], .014, 'Blue', 7)
    for z in (-.2, .2): M.cyl((.34, .11, z - .025), (.34, .11, z + .025), .11, 'Black', n=20); M.cyl((.34, .11, z - .028), (.34, .11, z + .028), .05, 'Avorio', n=14); M.cyl((-.34, 0, z * .7), (-.34, .25, z * .6), .022, 'Grafite', n=8)
    M.tube([(.42, .5, -.14), (.6, .84, -.14), (.6, .84, .14), (.42, .5, .14)], .018, 'Grafite', 8); M.solid((0, .45, 0), (1.1, .9, .5)); return M


# ---------------------------------------------------------------- mercato
def _cassetta(M, x, z, w, d, y, c):
    """Cassetta di plastica traforata aperta, un po' inclinata non serve: la frutta fa il mucchio."""
    for s in (-1, 1): M.box((x + s * (w / 2 - .01), y + .08, z), (.02, .16, d), c, .004); M.box((x, y + .08, z + s * (d / 2 - .01)), (w, .16, .02), c, .004); [M.box((x + k * w / 4, y + .09, z + s * (d / 2 + .0005)), (w / 6, .05, .003), 'Black') for k in (-1, 0, 1)]
    M.box((x, y + .01, z), (w, .02, d), c); return lambda a, b, e: (x + a, y + b, z + e)


def bancarella(name, tone, sign, goods):
    """Bancarella moderna: telaio grafite, tenda di un colore solo, banco avorio con l'insegna, cassette sotto."""
    M = Mesh(name); r = random.Random(name); M.box((0, .5, -.5), (3.1, .72, .06), 'Avorio', .015); M.box((0, .875, .02), (3.24, .07, 1.2), 'Avorio', .025); M.box((0, .83, .02), (3.16, .04, 1.14), 'Grafite', .01)
    for s in (-1, 1): M.box((s * 1.54, .5, .02), (.05, .72, 1.04), 'Avorio', .015); M.box((s * 1.56, .44, -.5), (.09, .8, .09), 'Grafite', .012); griglia(M, s * 1.24, .34, -.532, .3, 4, .045)
    patch(M, f'i_{sign}', (0, .58, -.5315), 1.5, .34, .02); M.box((0, .33, -.533), (1.5, .03, .01), tone, .003)
    for s in (-1, 1):
        for z, h in ((-.56, 2.2), (1.2, 2.62)): M.box((s * 1.6, h / 2, z), (.075, h, .075), 'Grafite', .012); M.box((s * 1.6, .04, z), (.16, .08, .16), 'Black', .02)
        M.tube([(s * 1.6, 2.2, -.56), (s * 1.6, 2.6, 1.2)], .035, 'Grafite', 7); M.tube([(s * 1.6, 1.85, -.55), (s * 1.6, 2.27, -.2)], .022, 'Grafite', 7)
    prof = [(2.68, 1.42), (2.74, 1.25), (2.56, .4), (2.34, -.5), (2.2, -.92), (2.15, -.98), (1.98, -.99)]; X = np.linspace(-1.86, 1.86, 13); g = [[(x, y - .012 * (1 - m.cos((x + 1.86) * 6.75)), z) for x in X] for y, z in prof]; M.sheet(g, tone, True, flip=True); M.sheet([[(x, y - .01, z) for x, y, z in q] for q in g], tone, True)
    M.cyl((-1.86, 2.17, -.95), (1.86, 2.17, -.95), .022, 'Grafite', n=8); M.box((0, 2.24, -.3), (2.6, .04, .1), 'Grafite', .01); M.box((0, 2.215, -.3), (2.4, .014, .06), 'Bulb')
    for s in (-1, 1): M.cyl((s * 1.1, 2.26, -.3), (s * 1.1, 2.355, -.3), .01, 'Grafite', n=5)
    M.box((0, .15, .84), (2.9, .3, .56), 'WoodPale', .02); M.box((0, .31, .84), (2.96, .03, .6), 'Wood', .01)
    for i, c in enumerate(('Ocra', 'Verde', 'Grafite')): _cassetta(M, -.95 + i * .6, -.82, .46, .32, 0, c)
    with M.at(.1, .91, -.26):   # bilancia
        M.box((0, .04, 0), (.3, .08, .26), 'Grafite', .02); M.box((0, .05, -.13), (.24, .05, .012), 'Black'); M.box((-.03, .05, -.1365), (.12, .03, .004), 'NeonGreen'); M.cyl((0, .08, 0), (0, .11, 0), .03, 'Steel', n=10); M.box((0, .12, 0), (.34, .015, .28), 'Steel', .005)
    goods(M, r); M.solid((0, .6, .02), (3.24, 1.2, 1.24)); M.solid((0, 1.2, 1.18), (3.2, 2.4, .2)); return M


def _prezzo(M, x, y, z, k):
    M.cyl((x, y - .16, z), (x, y, z), .006, 'Grafite', n=5); M.box((x, y + .05, z), (.17, .12, .012), 'Ocra', .012); patch(M, f'i_nero{k}', (x, y + .05, z - .0125), .15, .1, .01)


@prop
def StallFruit():
    from props import heap_
    def goods(M, r):
        low, high = ('mela', 'arancia', 'pomodoro', 'limone'), ('uva', 'melanzana', 'insalata', 'peperone')
        for i, x in enumerate((-1.26, -.7, .7, 1.26)):
            heap_(M, _cassetta(M, x, -.28, .52, .46, .915, 'Grafite'), r, .46, .4, (.046, .05, .046, .042)[i], low[i]); heap_(M, _cassetta(M, x, .22, .52, .44, 1.04, 'Verde'), r, .46, .4, (.075, .07, .1, .06)[i], high[i])
            if i in (0, 2, 3): _prezzo(M, x, 1.4, .0, 4)
        M.box((-.98, .97, .22), (1.1, .1, .4), 'Grafite', .01); M.box((.98, .97, .22), (1.1, .1, .4), 'Grafite', .01)
    return bancarella('StallFruit', 'Rosso', 'FRUTTA', goods)


@prop
def StallCheese():
    def goods(M, r):
        for x, y, rad, h, mt in ((-1.2, .91, .26, .17, 'Yellow'), (-1.2, 1.08, .23, .15, 'Hay'), (-.62, .91, .22, .16, 'HayDark'), (-.62, 1.07, .19, .13, 'Cream'), (.66, .91, .2, .14, 'Cream'), (.66, 1.05, .17, .12, 'Yellow')): M.lathe((x, y, .2), [(rad - .025, 0), (rad, .025), (rad, h - .025), (rad - .025, h), (.001, h)], mt, 30)
        for x in (-1.3, -.95, -.6):    # spicchi coi buchi
            M.prism([(x, -.4), (x + .26, -.4), (x + .13, -.16)], .912, 1.04, 'Yellow')
            for k in range(4): M.ball((x + .05 + k * .055, .95 + .035 * (k % 2), -.401), (.014, .014, .004), 'HayDark', 8, 5)
        for i in range(4): M.lathe((.5 + i % 2 * .2, .912, -.38 + i // 2 * .18), [(.08, 0), (.09, .01), (.09, .07), (.08, .08), (.001, .08)], 'White', 18)
        M.box((1.22, 1.16, .2), (.62, .5, .36), 'Grafite', .02); M.box((1.22, 1.16, .02), (.54, .42, .01), 'Interior')
        for j in range(2):
            for i in range(3): M.lathe((1.05 + i * .17, .96 + j * .2, .06), [(.065, 0), (.07, .01), (.07, .07), (.06, .08), (.001, .08)], ('Cream', 'Yellow')[(i + j) % 2], 16)
        M.box((1.2, .925, -.34), (.5, .025, .26), 'WoodPale', .01); [M.ball((1.06 + i * .13, .99, -.34), (.06, .05, .11), 'Crust', 14, 9) for i in range(3)]
        _prezzo(M, -1.2, 1.42, -.04, 5); _prezzo(M, .66, 1.36, -.02, 5); _prezzo(M, -.62, 1.36, -.02, 5)
    return bancarella('StallCheese', 'Ocra', 'FORMAGGI', goods)


@prop
def StallFlower():
    from props import bouquet_
    def goods(M, r):
        tones = ['Pink', 'Yellow', 'White', 'Red', 'Purple', 'Orange']
        for j, (y, z) in enumerate(((.91, -.33), (1.1, .1))):
            if j: [M.box((s * 1.02, y - .1, z), (1.16, .19, .34), 'Grafite', .01) for s in (-1, 1)]
            for i, x in enumerate((-1.38, -1.0, -.64, .64, 1.0, 1.38)): M.lathe((x, y, z), [(.1, 0), (.125, .2), (.135, .21), (.115, .21), (.09, .03)], 'Steel', 18); bouquet_(M, x, y + .16, z, tones[(i * 2 + j) % 6], r, 9, .15, .24)
        _prezzo(M, -1.2, 1.56, -.1, 9); _prezzo(M, .84, 1.56, -.1, 9)
    return bancarella('StallFlower', 'Verde', 'FIORI', goods)


# ---------------------------------------------------------------- strada
@prop
def ParkBench():
    """Panchina: doghe chiare e fianchi di ghisa grafite."""
    M = Mesh('ParkBench')
    for s in (-1, 1):
        x = s * .72; M.prism([(-.3, 0), (-.2, 0), (-.16, .38), (.14, .38), (.22, 0), (.32, 0), (.24, .44), (.37, .93), (.3, .95), (.16, .47), (-.22, .45)], x - .03, x + .03, 'Grafite', 'x'); M.tube([(x, .44, -.2), (x, .62, -.24), (x, .66, -.18), (x, .66, .2), (x, .6, .25)], .026, 'Grafite', 8)
    for i in range(4): M.box((0, .455, -.21 + i * .12), (1.6, .04, .1), 'WoodPale', .014)
    for i in range(3): M.box((0, .6 + i * .13, .21 + i * .036), (1.6, .1, .035), 'WoodPale', .014, tilt=(-16, 0))
    M.solid((0, .4, 0), (1.6, .8, .6)); return M


@prop
def TrashCan():
    """Cestino avorio con il coperchio grafite e la bocca."""
    M = Mesh('TrashCan'); scocca(M, -.27, .1, .27, .88, -.24, .24, 'Avorio', .04); M.box((0, .17, 0), (.57, .16, .51), 'Verde', .03); piedi(M, (-.2, .2), (-.17, .17), .035, .1)
    M.box((0, .97, 0), (.58, .22, .52), 'Grafite', .06); slab(M, -.19, .915, .19, 1.01, -.268, -.2, 'Black', .04, .004)
    M.ball((.01, .67, -.242), (.025, .025, .005), 'Verde', 12, 8); M.tube([(0, .63, -.243), (.015, .52, -.243), (-.02, .4, -.243)], .016, 'Verde', 6); M.tube([(.015, .52, -.243), (.05, .4, -.243)], .015, 'Verde', 6); M.tube([(0, .61, -.243), (.07, .56, -.243), (.1, .58, -.243)], .012, 'Verde', 6); M.prism([(.09, .4), (.17, .4), (.185, .51), (.075, .51)], -.246, -.238, 'Verde', 'z'); return M


@prop
def Mailbox():
    """Cassetta POSTA rossa, tetto inclinato, su due piedi."""
    M = Mesh('Mailbox'); M.prism([(-.22, .3), (.22, .3), (.22, 1.2), (.14, 1.25), (-.16, 1.21), (-.23, 1.14)], -.25, .25, 'Rosso', 'x'); M.prism([(-.27, 1.1), (-.18, 1.235), (.16, 1.275), (.24, 1.22), (.24, 1.19), (.15, 1.24), (-.16, 1.2), (-.24, 1.1)], -.262, .262, 'Rosso', 'x')
    for s in (-1, 1): M.box((s * .17, .16, 0), (.06, .32, .3), 'Grafite', .012); M.box((s * .17, .02, 0), (.1, .04, .38), 'Grafite', .012)
    slab(M, -.17, 1.0, .17, 1.07, -.245, -.2, 'Black', .012, .003); patch(M, 'i_POSTA', (0, .84, -.236), .38, .12, .01); M.box((0, .63, -.223), (.2, .13, .008), 'Avorio', .006); M.tube([(-.09, .685, -.229), (0, .62, -.229), (.09, .685, -.229)], .006, 'Rosso', 5); viti(M, [(-.21, .34), (.21, .34), (-.21, 1.08), (.21, 1.08)], -.222); return M


@prop
def Hydrant():
    """Idrante rosso coi tappi e la catenella."""
    M = Mesh('Hydrant'); M.lathe((0, 0, 0), [(.17, 0), (.17, .05), (.12, .07), (.12, .12), (.115, .48), (.15, .49), (.15, .54), (.125, .6), (.09, .67), (.035, .71), (.035, .76), (.001, .77)], 'Rosso', 20); M.cyl((0, .72, 0), (0, .8, 0), .03, 'Steel', n=6)
    for i in range(6): a = i * TAU / 6; M.ball((.145 * m.cos(a), .06, .145 * m.sin(a)), (.016, .014, .016), 'Steel', 7, 4); M.ball((.135 * m.cos(a), .545, .135 * m.sin(a)), (.014, .012, .014), 'Steel', 7, 4)
    for s in (-1, 1): M.cyl((s * .08, .38, 0), (s * .19, .38, 0), .055, 'Rosso', n=16); M.cyl((s * .185, .38, 0), (s * .23, .38, 0), .066, 'Steel', n=8); M.tube([(s * .2, .32, -.02), (s * .17, .24, -.05), (s * .115, .28, -.03)], .006, 'Steel', 5)
    M.cyl((0, .36, -.08), (0, .36, -.165), .07, 'Rosso', n=16); M.cyl((0, .36, -.16), (0, .36, -.19), .08, 'Steel', n=8); return M


@prop
def Lamp1():
    """Lampione del centro a due bracci: palo grafite con la fascia verde, due teste piatte di luce calda."""
    M = Mesh('Lamp1'); M.lathe((0, 0, 0), [(.24, 0), (.24, .07), (.13, .1), (.11, .6), (.08, .66), (.06, 3.3), (.06, 3.42), (.03, 3.46)], 'Grafite', 16); M.lathe((0, .62, 0), [(.085, 0), (.098, .02), (.096, .3), (.08, .33)], 'Verde', 16)
    for s in (-1, 1): M.tube([(0, 3.1, 0), (s * .14, 3.4, 0), (s * .36, 3.53, 0), (s * .62, 3.54, 0)], .03, 'Grafite', 8); M.box((s * .78, 3.52, 0), (.52, .09, .3), 'Grafite', .035); M.box((s * .78, 3.462, 0), (.44, .03, .23), 'Bulb', .01)
    M.solid((0, 1.5, 0), (.2, 3, .2)); return M


@prop
def Lamp2():
    """Lampione stradale alto a un braccio."""
    M = Mesh('Lamp2'); M.lathe((0, 0, 0), [(.17, 0), (.17, .06), (.13, .09), (.12, .8), (.075, .88), (.055, 5.7)], 'Grafite', 14); M.lathe((0, .84, 0), [(.085, 0), (.1, .02), (.096, .34), (.07, .38)], 'Verde', 14); M.tube([(0, 5.5, 0), (0, 5.95, -.25), (0, 6.1, -.8), (0, 6.1, -1.5)], .045, 'Grafite', 8); M.box((0, 6.08, -1.75), (.34, .11, .8), 'Grafite', .05); M.box((0, 6.015, -1.75), (.26, .03, .64), 'Bulb', .01); M.solid((0, 1.5, 0), (.2, 3, .2)); return M


@prop
def BusStop():
    """Pensilina: tetto avorio con la luce, telaio grafite, vetri, pannello FERMATA, panchina di doghe, palina."""
    M = Mesh('BusStop')
    for s in (-1, 1):
        for z in (-.5, .62): M.box((s * 1.7, 1.18, z), (.09, 2.36, .09), 'Grafite', .015); M.box((s * 1.7, .03, z), (.18, .06, .18), 'Black', .015)
        M.box((s * 1.7, 1.3, .06), (.014, 1.6, 1.0), 'Pane'); M.box((s * 1.7, .48, .06), (.05, .06, 1.04), 'Grafite'); M.box((s * 1.7, 2.12, .06), (.05, .06, 1.04), 'Grafite')
    M.box((-.55, 1.3, .62), (2.2, 1.6, .014), 'Pane'); [M.box((0, y, .62), (3.36, .06, .05), 'Grafite') for y in (.48, 2.12)]
    M.box((1.12, 1.3, .62), (1.06, 1.62, .1), 'Grafite', .03); M.box((1.12, 1.3, .562), (.94, 1.48, .012), 'Avorio'); M.box((1.12, 1.9, .5535), (.94, .28, .008), 'FrameBlue'); patch(M, 'i_FERMATA', (1.12, 1.9, .548), .8, .2, .01); patch(M, 'i_orario', (1.12, 1.66, .5535), .84, .13, .01)
    for i in range(7): M.box((.84, 1.5 - i * .12, .553), (.28, .03, .004), 'Ocra' if i == 0 else 'Steel'); M.box((1.32, 1.5 - i * .12, .553), (.42, .03, .004), 'Ocra' if i == 0 else 'Steel')
    prof = [(-.95, 2.36), (-.9, 2.44), (-.5, 2.53), (.4, 2.56), (.85, 2.52), (.88, 2.44), (.4, 2.42), (-.5, 2.38), (-.9, 2.33)]; M.prism(prof, -1.95, 1.95, 'Avorio', 'x'); M.box((0, 2.385, -.2), (2.4, .02, .2), 'Bulb', .004)
    for i in range(4): M.box((-.5, .46, .22 + i * .095), (1.9, .035, .08), 'WoodPale', .01)
    for s in (-1.2, .2): M.tube([(s, 0, .36), (s, .43, .36)], .03, 'Grafite', 8); M.box((s, .435, .36), (.05, .03, .38), 'Grafite', .008)
    M.box((-2.15, 1.35, -.45), (.06, 2.7, .06), 'Grafite', .012); M.box((-2.15, 2.5, -.45), (.46, .46, .05), 'FrameBlue', .05); M.text('7', (-2.15, 2.5, -.48), .36, 'White', .012)
    with M.at(-2.15, 2.5, -.45, 180): M.text('7', (0, 0, -.03), .36, 'White', .012)
    M.solid((0, 1.2, .62), (3.5, 2.4, .12)); [M.solid((s * 1.7, 1.2, .06), (.1, 2.4, 1.1)) for s in (-1, 1)]; M.solid((-.5, .25, .36), (1.9, .5, .36)); return M


@prop
def Umbrella():
    """Ombrellone avorio, mantovana verde, base di cemento."""
    M = Mesh('Umbrella'); M.cyl((0, 0, 0), (0, 2.62, 0), .028, 'Grafite', n=10); M.lathe((0, 0, 0), [(.3, 0), (.3, .05), (.26, .08), (.06, .1), (.045, .3)], 'Grafite', 22); M.ball((0, 2.64, 0), .035, 'Grafite', 10, 7); n = 8
    for i in range(n):
        a, b = i * TAU / n, (i + 1) * TAU / n; P = lambda r, y, u: ((1 - u) * r * m.cos(a) + u * r * m.cos(b), y, (1 - u) * r * m.sin(a) + u * r * m.sin(b)); U = (0, .25, .5, .75, 1)
        g = [[P(r, y - .05 * (1 - abs(2 * u - 1)) * r / 1.35, u) for u in U] for r, y in ((.02, 2.6), (.5, 2.5), (.95, 2.32), (1.35, 2.1))]; M.sheet(g, 'FabricCream', True, flip=True); M.sheet([[(x, y - .012, z) for x, y, z in q] for q in g], 'FabricCream', True)
        e = [g[-1], [(x * .995, y - .15, z * .995) for x, y, z in g[-1]]]; M.sheet(e, 'FabricGreen', False, flip=True); M.sheet([[(x * .99, y, z * .99) for x, y, z in q] for q in e], 'FabricGreen', False); M.cyl((0, 2.52, 0), (1.3 * m.cos(a), 2.08, 1.3 * m.sin(a)), .01, 'Grafite', n=5); M.cyl((0, 2.0, 0), (.7 * m.cos(a), 2.36, .7 * m.sin(a)), .008, 'Grafite', n=5)
    return M


@prop
def Planter():
    """Fioriera avorio squadrata col bordo grafite, cespuglio e fiori gialli."""
    from people import organic
    M = Mesh('Planter'); f = lambda w, y: [(x, y, z) for x, z in rounded(-w, -w, w, w, .05, 4)]; M.loft([f(.34, .06), f(.4, .55)], 'Avorio'); M.prism(rounded(-.43, -.43, .43, .43, .06, 4), .53, .59, 'Grafite'); piedi(M, (-.24, .24), (-.24, .24), .05, .07); viti(M, [(-.3, .47), (.3, .47)], -.394, .012)
    def body(G):
        for i in range(9): a = i * TAU / 8; q = 0 if i == 8 else .22; G.ball((q * m.cos(a), .74 + (.12 if i == 8 else .03 * (i % 2)), q * m.sin(a)), (.23, .2, .23), 'Leaf0', 14, 10, .08, i)
    O = organic('Planter', body, 420, .045, 4, 'Leaf0'); M.add(O.v, O.f, 'Leaf0', True, orient=False)
    for i in range(14):
        a, e = i * 2.4, .05 + 1.2 * (i % 5) / 5; p = (.375 * m.cos(a) * m.cos(e), .74 + .27 * m.sin(e), .375 * m.sin(a) * m.cos(e)); c = ('Ocra', 'Ocra', 'White')[i % 3]
        for k in range(5): b = k * TAU / 5; M.ball((p[0] + .03 * m.cos(b), p[1] + .02, p[2] + .03 * m.sin(b)), (.025, .018, .025), c, 7, 5)
        M.ball((p[0], p[1] + .033, p[2]), .013, 'Orange', 6, 5)
    M.solid((0, .4, 0), (.7, .8, .7)); return M


@prop
def CafeSet():
    """Tavolino tondo avorio con due sedie verdi, tazzine e un vasetto."""
    M = Mesh('CafeSet'); M.lathe((0, 0, 0), [(.25, 0), (.25, .03), (.05, .06), (.04, .68), (.14, .715)], 'Grafite', 20); M.lathe((0, .715, 0), [(.36, 0), (.385, .008), (.385, .028), (.37, .034), (.001, .034)], 'Avorio', 34)
    for x, z in ((.16, .1), (-.17, -.08)): M.lathe((x, .75, z), [(.06, 0), (.068, .008), (.02, .01)], 'White', 18); M.lathe((x, .757, z), [(.026, 0), (.042, .05), (.038, .05), (.028, .01)], 'White', 16); M.cyl((x, .795, z), (x, .798, z), .036, 'Caffe', n=14)
    M.lathe((.0, .75, -.0), [(.035, 0), (.045, .07), (.04, .07)], 'Ocra', 14); [M.ball((.02 * m.cos(i * 2.1), .85 + .015 * (i % 2), .02 * m.sin(i * 2.1)), (.035, .035, .035), 'Greens', 8, 6, .2, i) for i in range(4)]
    for yaw in (90, 270):
        with M.at(yaw=yaw):
            z = .72; M.soft((0, .455, z), (.42, .07, .4), 'FabricGreen', .3); g = [[(.2 * u * (1 - .12 * v), .5 + .47 * v, z + .17 + .05 * v - .05 * (u * u)) for u in np.linspace(-1, 1, 7)] for v in np.linspace(0, 1, 6)]; M.sheet(g, 'FabricGreen', True); M.sheet([[(x, y, k + .03) for x, y, k in q] for q in g], 'FabricGreen', True, flip=True); M.tube([q[0] for q in g] + g[-1][1:-1] + [q[-1] for q in g[::-1]], .018, 'FabricGreen', 7)
            for s in (-1, 1): [M.cyl((s * .2, 0, z + q * .19), (s * .15, .44, z + q * .14), .015, 'Grafite', n=8) for q in (-1, 1)]
    M.solid((0, .4, 0), (.7, .8, .7)); return M


@prop
def GumStand():
    """Distributore di palline GOMME: base avorio, boccia piena, tappo blu."""
    M = Mesh('GumStand'); scocca(M, -.24, .08, .24, .72, -.24, .24, 'Avorio', .05); M.box((0, .1, 0), (.52, .1, .52), 'Grafite', .03); piedi(M, (-.18, .18), (-.18, .18), .04, .06); patch(M, 'i_GOMME', (0, .62, -.2415), .36, .11, .01); viti(M, angoli(-.24, .15, .24, .72, .03), -.24)
    slab(M, -.12, .36, .12, .55, -.258, -.23, 'Steel', .02, .005); M.cyl((.04, .46, -.25), (.04, .46, -.285), .035, 'Grafite', n=18); M.box((.04, .46, -.292), (.085, .022, .016), 'Grafite', .006); M.box((-.065, .46, -.259), (.01, .05, .004), 'Black'); slab(M, -.09, .2, .09, .32, -.262, -.23, 'Grafite', .02, .005); M.box((0, .255, -.263), (.13, .07, .004), 'Black')
    M.lathe((0, .72, 0), [(.2, 0), (.21, .01), (.21, .05), (.18, .07)], 'Grafite', 30); M.lathe((0, .78, 0), [(.17, 0), (.24, .07), (.265, .2), (.24, .34), (.18, .4)], 'Pane', 28); tones = ['Rosso', 'Yellow', 'Turchese', 'White', 'Orange', 'Blue']; r = random.Random(3)
    for i in range(70):
        y = 1 - 2 * (i + .5) / 70; q = m.sqrt(1 - y * y); a = i * 2.39996
        if y < .45: M.ball((.205 * q * m.cos(a), .98 + .175 * y, .205 * q * m.sin(a)), (.042, .042, .042), tones[(i * 5 + i // 7) % 6], 10, 7)
    M.ball((0, .96, 0), (.16, .13, .16), 'Fondo', 14, 9)
    for i in range(8): a = i * 2.4; q = .05 * m.sqrt(i); M.ball((q * m.cos(a), 1.08, q * m.sin(a)), (.042, .042, .042), tones[(i * 3) % 6], 10, 7)
    M.lathe((0, 1.17, 0), [(.19, 0), (.2, .01), (.2, .07), (.17, .11), (.05, .125), (.001, .125)], 'Blue', 28); M.solid((0, .65, 0), (.55, 1.3, .55)); return M


# ---------------------------------------------------------------- grotta
@prop
def Mattress():
    """Materasso per terra: coperta verde, cuscino, cassetta con la candela."""
    M = Mesh('Mattress'); M.soft((0, .12, 0), (.98, .22, 2.0), 'FabricCream', .25); M.soft((0, .28, .74), (.68, .15, .38), 'White', .5); M.box((.0, .2, -.36), (1.04, .07, 1.2), 'FabricGreen', .03); M.soft((.0, .25, .2), (1.02, .08, .24), 'FabricGreen', .4); M.box((-.7, .1, .7), (.4, .2, .4), 'Avorio', .02); [M.box((-.7 + k * .1, .12, .497), (.06, .06, .006), 'Black') for k in (-1, 0, 1)]; M.lathe((-.7, .2, .7), [(.045, 0), (.045, .1), (.01, .11)], 'White', 12); M.ball((-.7, .335, .7), (.014, .03, .014), 'Bulb', 8, 6); return M


@prop
def Bed():
    """Letto di ferro avorio con la coperta rossa e due cassette sotto."""
    M = Mesh('Bed'); M.solid((0, .28, 0), (1.5, .56, 2.1))
    for z, h in ((1.0, 1.12), (-1.0, .78)):
        M.tube([(-.74, 0, z), (-.74, h - .12, z), (-.64, h, z), (.64, h, z), (.74, h - .12, z), (.74, 0, z)], .035, 'Avorio', 10); M.tube([(-.74, .45, z), (.74, .45, z)], .024, 'Avorio', 8)
        for i in range(5): M.cyl((-.48 + i * .24, .45, z), (-.48 + i * .24, h, z), .016, 'Avorio', n=8)
    for s in (-1, 1): M.box((s * .72, .36, 0), (.05, .09, 1.98), 'Avorio', .012); M.soft((s * .35, .68, .68), (.6, .17, .4), 'FabricCream', .5); M.box((s * .35, .17, -.5), (.56, .28, .7), 'Grafite', .02); M.box((s * .35, .2, -.855), (.14, .05, .012), 'Avorio', .004)
    M.soft((0, .5, 0), (1.42, .24, 1.94), 'White', .18); M.box((0, .56, -.28), (1.5, .17, 1.36), 'FabricRed', .05); M.soft((0, .655, .36), (1.48, .07, .22), 'FabricCream', .4); return M


@prop
def Stove():
    """Stufetta elettrica: cassa avorio, tre resistenze accese dietro la griglia, manopola gialla, e la lampada sopra."""
    M = Mesh('Stove'); zf = -.16; scocca(M, -.3, .08, .3, .82, zf, .16, 'Avorio', .05, [(-.24, .22, .24, .74, .14)]); piedi(M, (-.22, .22), (-.1, .1), .035, .09); M.box((0, .48, -.03), (.48, .52, .01), 'Steel')
    for k in range(3): M.cyl((-.22, .32 + k * .16, -.07), (.22, .32 + k * .16, -.07), .026, 'Brace', n=12)
    for i in range(9): M.cyl((-.22 + i * .055, .23, zf - .004), (-.22 + i * .055, .73, zf - .004), .005, 'Grafite', n=5)
    M.cyl((.2, .15, zf), (.2, .15, zf - .025), .035, 'Ocra', n=18); spia(M, .11, .15, zf, 'NeonRed', .009); fianchi(M, .301, .35, .6, .0, .16, 6); M.tube([(.3, .15, .08), (.42, .03, .12), (.6, .015, .0)], .012, 'Black', 6)
    M.cyl((0, 3.6, 0), (0, 2.5, 0), .008, 'Black', n=6); M.lathe((0, 2.3, 0), [(.2, 0), (.17, .09), (.06, .18), (.03, .23)], 'Verde', 24); M.lathe((0, 2.3, 0), [(.03, .2), (.055, .17), (.165, .085), (.195, 0)], 'Avorio', 24); M.ball((0, 2.34, 0), .05, 'Bulb', 12, 8); M.solid((0, .5, 0), (.6, 1, .6)); return M


@prop
def WorkDesk():
    """Scrivania: piano chiaro, cassettiera verde, schermo, lampada a braccio, tazza, mazzette."""
    M = Mesh('WorkDesk'); M.box((0, .75, 0), (1.56, .05, .74), 'WoodPale', .015)
    for z in (-.3, .3): M.box((-.7, .37, z), (.07, .74, .07), 'Grafite', .01)
    M.box((-.7, .12, 0), (.05, .05, .6), 'Grafite', .01); M.box((0, .65, .31), (1.4, .1, .03), 'Grafite'); M.box((.5, .38, .02), (.46, .68, .64), 'Verde', .02); M.box((.5, .03, .02), (.42, .06, .6), 'Black')
    for k in range(3): y = .17 + k * .21; slab(M, .29, y - .09, .71, y + .09, -.318, -.28, 'Verde', .012, .004); maniglia(M, .41, y + .02, .59, y + .02, -.316, 'Steel', .011, .025)
    with M.at(-.1, .775, .12, 180): M.box((0, .012, 0), (.24, .02, .18), 'Grafite', .008); M.box((0, .08, .02), (.05, .14, .03), 'Grafite', .008); M.box((0, .3, 0), (.52, .34, .035), 'Grafite', .012); M.box((0, .3, -.02), (.47, .29, .006), 'Screen', .002)
    M.cyl((.6, .775, .18), (.6, .8, .18), .09, 'Grafite', n=20); M.tube([(.6, .8, .18), (.68, 1.02, .2), (.5, 1.2, .1)], .014, 'Grafite', 7); M.ball((.68, 1.02, .2), .022, 'Steel', 10, 7); M.lathe((.44, 1.06, .06), [(.1, 0), (.085, .06), (.035, .12), (.02, .15)], 'Grafite', 20); M.ball((.44, 1.08, .06), .035, 'Bulb', 10, 7)
    for i in range(6): M.box((.1 + (i % 3) * .125, .788 + (i // 3) * .026, -.18), (.11, .024, .19), 'Green', .002); M.box((.1 + (i % 3) * .125, .788 + (i // 3) * .026, -.18), (.112, .025, .04), 'Ocra')
    M.lathe((-.55, .775, -.05), [(.04, 0), (.044, .09), (.038, .09), (.036, .01)], 'Turchese', 16); M.tube([(-.51, .84, -.05), (-.475, .83, -.05), (-.48, .795, -.05), (-.51, .79, -.05)], .007, 'Turchese', 6); M.box((-.5, .785, .18), (.26, .02, .2), 'Avorio', .004, tilt=(0, 0)); M.solid((0, .4, 0), (1.56, .8, .72)); return M


@prop
def PareteZio():
    """La parete dello zio: bacheca di sughero con foto, foglietti e filo rosso, lampada a braccio."""
    from interni import stampa
    M = Mesh('PareteZio'); r = random.Random(7)
    for x in (-1.45, 1.45): M.box((x, 1.05, .06), (.08, 2.1, .08), 'Grafite', .015); M.box((x, .03, .02), (.12, .06, .4), 'Grafite', .015)
    M.box((0, 1.3, .01), (3.22, 1.5, .05), 'WoodPale', .02); M.box((0, 1.3, -.018), (3.06, 1.34, .012), 'Cardboard'); z = -.03
    stampa(M, 'Zietto', -.02, 1.38, z - .004, .5, 2); stampa(M, 'Famiglia', -1.12, 1.52, z - .002, .42, -4); stampa(M, 'Royal', 1.08, 1.42, z - .002, .5, 3); stampa(M, 'Borgo', -.62, .98, z - .003, .32, 5); stampa(M, 'Festa', .56, 1.0, z - .003, .32, -6)
    for x, y, c, t in ((-.55, 1.62, 'Ocra', 4), (.45, 1.68, 'Avorio', -5), (-1.28, .96, 'Avorio', 3), (1.3, .86, 'Ocra', -4), (-.3, .8, 'Ocra', -3), (.5, 1.42, 'Avorio', 6)):
        M.box((x, y, z - .002), (.2, .2, .004), c, tilt=(0, t)); [M.box((x, y + .05 - k * .045, z - .0055), (.13, .008, .002), 'Grafite', tilt=(0, t)) for k in range(3)]
    pins = [(-.02, 1.69), (-1.1, 1.78), (1.06, 1.74), (-.6, 1.17), (.54, 1.19), (-1.28, 1.06)]
    for a, b in ((1, 0), (0, 2), (3, 0), (0, 4), (4, 2), (5, 3)): p, q = pins[a], pins[b]; M.tube([(p[0], p[1], z - .02), ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2 - .03, z - .022), (q[0], q[1], z - .02)], .005, 'Rosso', 5)
    for x, y in pins: M.cyl((x, y, z), (x, y, z - .02), .005, 'Chrome', n=6); M.ball((x, y, z - .026), .018, 'Rosso', 9, 7)
    M.tube([(1.45, 2.06, .03), (1.45, 2.24, -.1), (1.2, 2.3, -.42), (.9, 2.24, -.55)], .014, 'Grafite', 7); M.lathe((.88, 2.1, -.56), [(.13, 0), (.12, .04), (.05, .13), (.03, .17)], 'Grafite', 20); M.ball((.88, 2.12, -.56), .055, 'Bulb', 12, 8); M.solid((0, 1.1, .03), (3.3, 2.2, .2)); return M


@prop
def AngoloCaffe():
    """L'angolo del caffe': due casse avorio, fornelletto con la moka, tazzine, radio, sgabello giallo."""
    M = Mesh('AngoloCaffe'); M.box((0, .3, 0), (1.0, .58, .58), 'Avorio', .03); M.box((0, .3, 0), (1.01, .04, .59), 'Grafite', .005); M.box((0, .61, 0), (1.04, .04, .62), 'WoodPale', .015)
    for s in (-1, 1): slab(M, s * .26 - .05, .25, s * .26 + .05, .36, -.305, -.28, 'Steel', .012, .004)
    M.box((-.2, .66, .02), (.3, .07, .26), 'Steel', .015); M.cyl((-.28, .66, -.11), (-.28, .66, -.135), .02, 'Ocra', n=14); M.lathe((-.2, .695, .02), [(.09, 0), (.09, .012), (.05, .014)], 'Grafite', 20); M.lathe((-.2, .705, .02), [(.05, 0), (.055, .008), (.03, .01)], 'Brace', 14)
    M.lathe((-.2, .72, .02), [(.07, 0), (.068, .03), (.045, .085), (.05, .09), (.072, .17), (.06, .185), (.012, .2)], 'Chrome', 8); M.ball((-.2, .93, .02), .016, 'Black', 8, 6); M.tube([(-.135, .885, .02), (-.08, .88, .02), (-.075, .805, .02)], .011, 'Black', 7)
    for x, z in ((.06, -.14), (.24, -.08)): M.lathe((x, .631, z), [(.055, 0), (.06, .006), (.02, .007)], 'White', 18); M.lathe((x, .638, z), [(.02, 0), (.034, .012), (.038, .045), (.033, .045), (.03, .036), (.001, .034)], 'Verde', 18)
    with M.at(.34, .63, .14, -18): slab(M, -.14, 0, .14, .16, -.04, .04, 'Rosso', .03); whirl(M, -.055, .08, [(.055, -.041), (.05, -.046), (.02, -.042), (0, -.046)], 'Grafite', 20); M.box((.07, .11, -.042), (.09, .04, .005), 'Bulb'); M.cyl((.07, .05, -.04), (.07, .05, -.05), .02, 'Avorio', n=14); M.tube([(.11, .16, .01), (.17, .4, .02)], .003, 'Chrome', 4)
    with M.at(.12, 0, -.72): M.lathe((0, .36, 0), [(.15, 0), (.185, .02), (.185, .07), (.15, .1), (.001, .105)], 'Ocra', 24); M.cyl((0, .1, 0), (0, .37, 0), .025, 'Grafite', n=10); [M.tube([(0, .12, 0), (.17 * m.cos(a), .05, .17 * m.sin(a)), (.19 * m.cos(a), .0, .19 * m.sin(a))], .018, 'Grafite', 7) for a in (.3, 1.87, 3.44, 5.01)]
    M.solid((0, .32, 0), (1.04, .64, .62)); return M


# ---------------------------------------------------------------- tre bicchieri e skate
@prop
def Bicchiere():
    """Bicchiere rosso di plastica capovolto. Origine sul tavolo."""
    M = Mesh('Bicchiere'); M.lathe((0, 0, 0), [(.0585, .001), (.061, .004), (.061, .012), (.057, .015), (.0545, .018), (.0415, .112), (.0405, .116), (.038, .121), (.034, .1225), (.031, .1205), (.001, .12)], 'Rosso', 32); M.lathe((0, 0, 0), [(.0555, .03), (.0562, .033), (.0548, .036)], 'Rosso', 32); return M


@prop
def PallinaRossa():
    M = Mesh('PallinaRossa'); M.ball((0, .023, 0), .023, 'Ocra', 20, 14); return M


@prop
def Cartone():
    """Il banco da strada: tavolino pieghevole di cartone con le cerniere, il foglio attaccato col nastro, il barattolo delle vincite. Il piano sta a .7805."""
    M = Mesh('Cartone'); Q = [(-.56, -.335), (.57, -.335), (.57, .335), (-.56, .335)]; M.prism(Q, .7735, .7805, 'Cardboard'); M.prism(Q, .7515, .757, 'Cardboard'); M.box((0, .765, 0), (1.1, .013, .63), 'CardboardDark')
    for a, b in (((-.555, -.329), (.56, -.329)), ((.555, .325), (-.545, .325)), ((.556, -.33), (.556, .325)), ((-.556, .33), (-.556, -.325))):
        L = m.dist(a, b); k = int(L / .013); M.tube([(a[0] + (b[0] - a[0]) * i / k, .7585 if i % 2 else .772, a[1] + (b[1] - a[1]) * i / k) for i in range(k + 1)], .0022, 'CardboardDark', 4)
    for z in (-.25, .25): M.box((0, .39, z), (.9, .72, .02), 'Cardboard', .003)
    for s in (-1, 1):
        M.prism([(-.3, .03), (.3, .03), (.25, .75), (-.25, .75)], s * .45 - .01, s * .45 + .01, 'Cardboard', 'x'); slab_ = (s * .4615, .6, 0); M.box(slab_, (.004, .06, .17), 'Black', .002)
        for y in (.2, .6): M.box((s * .43, y, -.264), (.06, .09, .008), 'Steel', .003); viti(M, [(s * .43, y - .025), (s * .43, y + .025)], -.269, .006)
        for z in (-.24, .24): M.cyl((s * .41, 0, z), (s * .41, .05, z), .03, 'Black', n=12)
    for q in (0, 180):
        with M.at(yaw=q):
            M.box((0, .38, -.263), (.62, .42, .004), 'White', tilt=(0, 2)); M.add(*_scritta("DOV'E' LA", .115, (0, .44, -.267)), 'Grafite'); M.add(*_scritta('PALLINA?', .115, (0, .32, -.267)), 'Grafite'); M.box((0, .235, -.2665), (.4, .012, .002), 'Rosso', tilt=(0, 2))
            for x, y, t in ((-.3, .57, 40), (.3, .58, -40), (-.31, .18, -40), (.3, .19, 40)): M.box((x, y, -.2665), (.11, .035, .002), 'Crema', tilt=(0, t))
    with M.at(-.475, .7805, .25): M.lathe((0, 0, 0), [(.05, 0), (.056, .006), (.056, .085), (.046, .1)], 'Pane', 22); M.lathe((0, .1, 0), [(.052, 0), (.052, .024), (.046, .028), (.002, .028)], 'Grafite', 22); M.box((0, .1285, 0), (.034, .003, .006), 'Ocra'); [M.cyl((.022 * m.cos(i * 2), .004 + .007 * (i // 3), .022 * m.sin(i * 2)), (.022 * m.cos(i * 2), .01 + .007 * (i // 3), .022 * m.sin(i * 2)), .018, 'Ottone', n=10) for i in range(9)]
    return M


def _scritta(t, size, p):
    T = Mesh('t'); T.text(t, p, size, 'Yellow', .003); return T.v, T.f


@prop
def Skateboard():
    """Skate: tavola grafite col bordo di legno, ruote gialle."""
    M = Mesh('Skateboard'); g = []
    for j in range(15):
        t = j / 14; z = -.42 + .84 * t; w = .105 * m.sqrt(max(.06, 1 - abs(2 * t - 1) ** 6)); y = .115 + .06 * max(0, abs(2 * t - 1) - .68) / .32; g.append([(x * w, y + .012 * abs(x), z) for x in (-1, -.5, 0, .5, 1)])
    M.sheet(g, 'Grafite'); M.sheet([[(x, y - .014, z) for x, y, z in r] for r in g], 'WoodPale', True, flip=True); M.tube([r[0] for r in g] + [r[-1] for r in g[::-1]] + [g[0][0]], .007, 'WoodPale', 6)
    for z in (-.27, .27):
        M.box((0, .088, z), (.16, .025, .05), 'Steel', .008)
        for x in (-.09, .09): M.cyl((x - .022, .036, z), (x + .022, .036, z), .036, 'Ocra', n=18); M.cyl((x - .024, .036, z), (x + .024, .036, z), .013, 'Steel', n=10)
        for x in (-.03, .03): M.ball((x, .117, z), (.007, .003, .007), 'Steel', 6, 4)
    return M


# ---------------------------------------------------------------- cibo e attrezzi: stesse misure di icons.py, sono anche le icone
def caffe():
    M = Mesh('coffee'); R = lambda y: .42 + .17 * y / 1.36; M.lathe((0, 0, 0), [(.41, 0), (R(.04), .03), (R(1.36), 1.36)], 'Avorio', 34); M.lathe((0, 0, 0), [(R(.0) + .006, .0), (R(.1) + .006, .1)], 'Grafite', 34); M.lathe((0, 0, 0), [(R(.46) + .006, .46), (R(.98) + .006, .98)], 'Rosso', 34)
    for q in (0, 180):
        with M.at(yaw=q): avvolgi(M, 'n_tosto', (.16, .33, .84, .9), R(.1) + .012, R(1.2) + .012, .1, 1.2)
    M.lathe((0, 1.34, 0), [(.62, 0), (.64, .03), (.64, .1), (.58, .13), (.55, .25), (.5, .28), (.02, .27)], 'Grafite', 34); M.box((0, 1.62, -.34), (.16, .03, .08), 'Black', .01); return M


def avvolgi(M, name, box, r0, r1, y0, y1, n=12):
    """Stende su un cilindro la parte centrale di un disegno che lo mostra di fronte: la deformazione del disegno torna giusta."""
    c = etichette.corners(name); (u0, v0), (u1, v1) = c[0], c[2]; a0, b0, a1, b1 = box; s0 = (a1 - a0); v, uv = [], []
    for j in range(7):
        t = j / 6; r = r0 + (r1 - r0) * t
        for i in range(n + 1):
            a = m.asin(s0 * .98) * (2 * i / n - 1); x = .5 + .5 * m.sin(a); v.append((r * m.sin(a), y0 + (y1 - y0) * t, -r * m.cos(a))); uv.append((u0 + (u1 - u0) * x, v1 + (v0 - v1) * (b1 + (b0 - b1) * t)))
    f = [(j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i) for j in range(6) for i in range(n)]; M.add(v, f, 'Etichette3', True, orient=False, uvs=[[uv[k] for k in q] for q in f])


def _avvolta(t, size, y, r):
    T = Mesh('t'); T.text(t, (0, y, 0), size, 'Yellow', .02); return [((r - z) * m.sin(x / r), b, -(r - z) * m.cos(x / r)) for x, b, z in T.v], T.f


def lattina():
    M = Mesh('energy'); M.lathe((0, 0, 0), [(.4, 0), (.5, .1), (.5, 1.42), (.42, 1.6)], 'Blue', 38); M.lathe((0, 0, 0), [(.41, -.004), (.46, .04), (.503, .1), (.503, .14)], 'Chrome', 38); M.lathe((0, 1.58, 0), [(.44, 0), (.44, .06), (.4, .07), (.38, .03), (.01, .03)], 'Chrome', 38); M.tube([(.09 * m.cos(a), 1.635, -.12 + .13 * m.sin(a)) for a in np.linspace(0, TAU, 17)], .018, 'Chrome', 6)
    for q in (0, 180):
        with M.at(yaw=q):
            avvolgi(M, 'n_scossa', (.06, .2, .94, .9), .505, .505, .16, 1.4)
    return M


def menta():
    M = Mesh('gomme'); M.box((0, .5, 0), (1.9, .62, .34), 'Avorio', .04); M.box((.03, .5, 0), (1.5, .623, .343), 'Verde', .0) if False else None
    for q in (0, 180):
        with M.at(yaw=q): label(M, 'n_menta', (0, .5, -.1735), 1.8, .58)
    for i in range(2): M.soft((.5 - i * .5, .1, -.42), (.36, .18, .24), 'White', .4)
    return M


def borsa():
    """Sacco della refurtiva: grafite, cordone verde, il simbolo del dollaro."""
    M = Mesh('loot'); n = 40; prof = [(.02, 0), (.72, .02), (.86, .16), (.9, .42), (.8, .74), (.56, 1.0), (.34, 1.14), (.26, 1.2), (.3, 1.28), (.46, 1.44), (.5, 1.52), (.4, 1.5), (.2, 1.34), (.02, 1.3)]
    g = [[(q * (1 + (.05 if .5 < y < 1.3 else .02 if y <= .5 else .12) * m.cos(9 * a + y * 3)) * m.cos(a), y + (.05 * m.sin(5 * a) if y > 1.35 else 0), .9 * q * (1 + (.05 if .5 < y < 1.3 else .02 if y <= .5 else .12) * m.cos(9 * a + y * 3)) * m.sin(a)) for a in [k * TAU / n for k in range(n + 1)]] for q, y in prof]
    M.sheet(g, 'Grafite', True); M.sheet([[(x * .965, y + .014, z * .965) for x, y, z in q] for q in g[7:]], 'Grafite', True, flip=True); M.tube([(.31 * m.cos(a), 1.2, .29 * m.sin(a)) for a in np.linspace(0, TAU, 25)], .045, 'Verde', 8)
    for s in (-1, 1): M.tube([(s * .04, 1.2, -.31), (s * .12, 1.0, -.5), (s * .1, .86, -.66)], .03, 'Verde', 7); M.cyl((s * .1, .9, -.64), (s * .1, .78, -.7), .045, 'Black', n=10)
    M.add(*_avvolta('$', .62, .46, .86), 'Avorio'); return M


def cassetta():
    """Valigetta del pronto soccorso: avorio, angoli grafite, croce rossa."""
    M = Mesh('kit'); slab(M, -.95, 0, .95, 1.24, -.3, .3, 'Avorio', .12, .04); M.box((0, .74, 0), (1.92, .03, .62), 'Grafite')
    for s in (-1, 1):
        for y in (.13, 1.11): M.box((s * .86, y, 0), (.26, .3, .66), 'Grafite', .07)
        with M.at(yaw=0 if s < 0 else 180): M.box((0, .72, -.305), (.44, .44, .02), 'Rosso', .03); M.box((0, .72, -.32), (.3, .1, .02), 'White'); M.box((0, .72, -.3205), (.1, .3, .02), 'White'); patch(M, 'i_SOCCORSO', (0, .32, -.3035), 1.15, .17, .02)
        M.box((s * .36, 1.25, 0), (.2, .07, .3), 'Grafite', .02); M.cyl((s * .36, 1.27, 0), (s * .36, 1.4, 0), .045, 'Grafite', n=12)
    M.tube([(-.36, 1.36, 0), (-.35, 1.5, 0), (-.26, 1.58, 0), (.26, 1.58, 0), (.35, 1.5, 0), (.36, 1.36, 0)], .075, 'Rosso', 12); return M


def piede():
    """Piede di porco: ferro grafite, impugnatura rossa."""
    M = Mesh('crowbar'); pts = [(-.95, .1), (-.8, .22), (.5, 1.5), (.7, 1.64), (.9, 1.6), (1.03, 1.42), (1.06, 1.2)]; M.tube([(x, y, 0) for x, y in pts], .1, 'Ferro', 6); M.tube([(-.8 + 1.3 * u, .22 + 1.28 * u, 0) for u in (.3, .7)], .125, 'Rosso', 12)
    for k in range(6): u = .33 + k * .066; M.tube([(-.8 + 1.3 * (u + d), .22 + 1.28 * (u + d), 0) for d in (0, .02)], .132, 'Black', 10)
    M.prism([(-1.2, -.1), (-1.12, -.16), (-.86, .08), (-.76, .26), (-.9, .2)], -.14, .14, 'Ferro', 'z'); [M.prism([(.95, 1.24), (1.16, 1.24), (1.2, .92), (1.13, .86)], s * .08 - .045, s * .08 + .045, 'Ferro', 'z') for s in (-1, 1)]; return M


def chiavi():
    """Mazzo di chiavi con le testine colorate e la targhetta gialla."""
    M = Mesh('key'); M.tube([(.34 * m.cos(a), 1.55 + .34 * m.sin(a), 0) for a in np.linspace(0, TAU, 29)], .04, 'Chrome', 8)
    for i, yaw in enumerate((-34, -12, 10)):
        a = m.radians(yaw); c, s = m.cos(a), m.sin(a); T = lambda x, y: (-.12 + x * c - y * s, 1.25 + x * s + y * c); z = -.06 + i * .06; M.prism([T(*p) for p in rounded(-.19, -.36, .19, .08, .09, 4)], z - .035, z + .035, ('Grafite', 'Verde', 'Rosso')[i], 'z'); M.prism([T(*p) for p in ((-.055, -.34), (.055, -.34), (.055, -.55), (.09, -.6), (.05, -.66), (.09, -.74), (.05, -.82), (.05, -.98), (0, -1.05), (-.055, -.98))], z - .018, z + .018, 'Chrome', 'z')
    M.prism([(.3, 1.02), (.36, 1.2), (.44, 1.28), (.6, 1.28), (.68, 1.2), (.68, .5), (.3, .5)], -.05, .05, 'Ocra', 'z'); M.text('CHIAVI', (.49, .78, -.055), .11, 'Grafite', .01); M.tube([(.3, 1.35, 0), (.42, 1.26, 0), (.49, 1.18, 0)], .025, 'Chrome', 6); return M


def telefonino():
    """Telefono: bordo grafite, schermo pieno con le onde verdi."""
    M = Mesh('phone'); M.box((0, .95, 0), (.95, 1.9, .12), 'Grafite', .05); M.box((0, .95, -.062), (.87, 1.8, .006), 'Verde', .002)
    for k, (y0, c) in enumerate(((1.2, 'Turchese'), (.72, 'Turchese'))):
        X = np.linspace(-.42, .42, 12); M.sheet([[(x, y0 + .12 * m.sin(x * 3 + k), -.073) for x in X], [(x, y0 - .22 + .1 * m.sin(x * 4 + k + 1), -.073) for x in X]], c, False, flip=True)
    M.cyl((0, 1.76, -.066), (0, 1.76, -.07), .03, 'Black', n=14); return M


def tazzina():
    """Camomilla NOTTE: tazza bianca, piattino, bustina gialla."""
    M = Mesh('camomilla'); M.lathe((0, 0, 0), [(.42, 0), (.74, .08), (.86, .13), (.84, .155), (.4, .07)], 'White', 38); M.lathe((0, .06, 0), [(.32, 0), (.46, .08), (.58, .34), (.6, .7), (.565, .71), (.55, .5), (.02, .48)], 'White', 38); M.cyl((0, .7, 0), (0, .715, 0), .555, 'Citrus', n=36); M.tube([(.58, .66, 0), (.82, .68, 0), (.93, .5, 0), (.84, .3, 0), (.55, .26, 0)], .065, 'White', 10)
    M.add(*_avvolta('NOTTE', .2, .54, .605), 'Grafite'); M.tube([(.605 * m.sin(a), .4, -.6 * m.cos(a)) for a in np.linspace(-.55, .55, 9)], .014, 'Verde', 5); M.tube([(.36, .78, -.42), (.46, .74, -.5), (.5, .42, -.5)], .01, 'White', 5)
    with M.at(.5, .3, -.52, -30): M.box((0, 0, 0), (.22, .25, .02), 'Ocra', .008); M.ball((0, 0, -.014), (.03, .03, .01), 'Orange', 10, 6); [M.ball((.058 * m.cos(k * TAU / 8), .058 * m.sin(k * TAU / 8), -.012), (.026, .026, .006), 'White', 8, 5) for k in range(8)]
    return M


def paninetto():
    """Panino nella carta bianca con la fascia PANINO."""
    M = Mesh('panino'); M.soft((.12, .2, 0), (1.9, .36, 1.0), 'Bread', .5); M.soft((.12, .92, 0), (1.9, .62, 1.02), 'Crust', .62); T = np.linspace(0, TAU, 61)
    for y, w, mt, amp in ((.42, .1, 'Lettuce', .07), (.6, .07, 'Pink', .05), (.68, .06, 'Tomato', .04)): M.sheet([[(.14 + (.97 + amp * m.sin(9 * a)) * m.cos(a), y + d + amp * .8 * m.sin(13 * a), (.52 + amp * m.sin(9 * a)) * m.sin(a)) for a in T] for d in (0, w)], mt, True); M.prism([(.14 + .96 * m.cos(a), .5 * m.sin(a)) for a in T[:-1]], y, y + w * .8, mt)
    for i in range(14): a = i * 2.4; M.ball((.5 + .5 * m.sqrt((i + 1) / 15) * m.cos(a), 1.2 - .05 * (i / 14), .3 * m.sqrt((i + 1) / 15) * m.sin(a)), (.035, .014, .022), 'Crema', 7, 5)
    W = [[(x, .62 + q * .62 * m.sin(a), q * .62 * m.cos(a)) for a in np.linspace(0, TAU, 31)] for x, q in ((-1.16, .02), (-1.15, .4), (-1.06, .9), (-.86, 1.18), (.2, 1.22))]; M.sheet(W, 'Avorio', True); M.sheet([[(x, .62 + (y - .62) * .985, z * .985) for x, y, z in q] for q in W], 'Avorio', True, flip=True); M.sheet([[(x, .62 + .765 * m.sin(a), .765 * m.cos(a)) for a in np.linspace(0, TAU, 31)] for x in (-.72, .08)], 'Rosso', True); M.text('PANINO', (-.32, .62, -.775), .17, 'White', .02); return M


def taglia():
    """Tagliavetro: manico grafite con la punta gialla, testa d'acciaio e rotellina."""
    M = Mesh('cutter'); D = np.array((m.cos(m.radians(38)), m.sin(m.radians(38)))); P = lambda t, o=0.: (-.7 + D[0] * t - D[1] * o, .3 + D[1] * t + D[0] * o, 0)
    for a, b, q0, q1, c in ((.62, .8, .14, .18, 'Grafite'), (.8, 1.7, .18, .19, 'Grafite'), (1.7, 1.98, .2, .2, 'Ocra'), (1.98, 2.05, .2, .1, 'Ocra')): M.cyl(P(a), P(b), q0, c, q1, 20)
    for k in range(9): M.cyl(P(.86 + k * .09), P(.9 + k * .09), .196, 'Black', n=20)
    M.cyl(P(.42), P(.64), .15, 'Steel', n=20); q = [P(-.06, -.12), P(.0, .14), P(.44, .1), P(.44, -.1)]; M.prism([(x, y) for x, y, _ in q], -.1, .1, 'Steel', 'z'); c = P(.02, -.08); M.cyl((c[0], c[1], -.05), (c[0], c[1], .05), .16, 'Ottone', n=28); M.cyl((c[0], c[1], -.12), (c[0], c[1], .12), .035, 'Steel', n=12); return M


CIBI = dict(camomilla=tazzina, panino=paninetto, cutter=taglia, coffee=caffe, energy=lattina, gomme=menta, loot=borsa, kit=cassetta, crowbar=piede, key=chiavi, telefono=telefonino)
