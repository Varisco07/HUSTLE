"""Arredi di mestiere: un bancone diverso per ogni negozio e i mobili che erano rimasti vecchi. Il davanti guarda -z.

Stesso nome e stesso ingombro di quelli che sostituiscono. I banconi stanno tutti nello spazio di Counter: 2.44 x .6, piano a 1.06.
"""
import math as m, random
import numpy as np
from props import prop, Mesh, ALL
from kit import TAU, rounded
from negozi import slab, bezel, plate
from moderni import scocca, piedi, maniglia, spia, flacone, cesta, spesa, lavatrice, _gomma
from gioco import patch


# ---------------------------------------------------------------- pezzi comuni
def cassa(M, x, y, z, tone='Grafite'):
    """Registratore: schermo per chi sta dietro, display per chi compra."""
    with M.at(x, y, z):
        M.box((0, .02, 0), (.3, .035, .26), tone, .01); M.box((0, .12, .02), (.05, .2, .05), tone, .01); M.box((0, .28, 0), (.42, .28, .035), tone, .015, tilt=(10, 0))
        with M.at(yaw=180):
            M.box((0, .28, -.02), (.38, .24, .006), 'Screen', .002, tilt=(-10, 0))
        M.box((0, .17, -.045), (.2, .08, .03), 'Black', .006)


def vetro(M, x0, y0, x1, y1, z0, z1, t=.012, edge='Steel'):
    """Teca: lastre sottili con gli spigoli di metallo."""
    M.box(((x0 + x1) / 2, (y0 + y1) / 2, z0), (x1 - x0, y1 - y0, t), 'Pane'); M.box(((x0 + x1) / 2, y1, (z0 + z1) / 2), (x1 - x0, t, z1 - z0), 'Pane')
    for x in (x0, x1):
        M.box((x, (y0 + y1) / 2, (z0 + z1) / 2), (t, y1 - y0, z1 - z0), 'Pane')
        M.cyl((x, y0, z0), (x, y1, z0), .012, edge, n=8); M.cyl((x, y1, z0), (x, y1, z1), .012, edge, n=8); M.cyl((x, y0, z1), (x, y1, z1), .012, edge, n=8)
    M.cyl((x0, y1, z0), (x1, y1, z0), .012, edge, n=8); M.cyl((x0, y1, z1), (x1, y1, z1), .012, edge, n=8)


def base(M, body, front, top, edge=None, h=.96, toe='Black'):
    """Corpo del bancone: zoccolo rientrato, fianchi, fronte rivestito, piano sporgente."""
    M.box((0, .05, .02), (2.36, .1, .52), toe, .01); scocca(M, -1.22, .1, 1.22, h, -.3, .3, body, .03)
    if front:
        slab(M, -1.17, .15, 1.17, h - .05, -.325, -.29, front, .02, .006)
    M.prism(rounded(-1.3, -.38, 1.3, .36, .05, 5), h, h + .07, top)
    if edge:
        M.tube([(x, h + .035, z) for x, z in [(1.28, .2), (1.3, -.3), (1.24, -.385), (-1.24, -.385), (-1.3, -.3), (-1.28, .2)]], .016, edge, 6)
    M.solid((0, .5, 0), (2.44, 1, .6))


def doghe(M, x0, x1, y0, y1, z, mat, n, gap=.012):
    w = (x1 - x0) / n
    for i in range(n):
        M.box((x0 + w * (i + .5), (y0 + y1) / 2, z), (w - gap, y1 - y0, .03), mat, .006)


# ---------------------------------------------------------------- banconi
@prop
def BancoMercato():
    """Minimarket: nastro, cassa, cestini impilati, espositore di gomme."""
    M = Mesh('BancoMercato'); base(M, 'Avorio', 'Verde', 'Grafite')
    for i in range(3):
        M.box((0, .3 + i * .22, -.332), (2.3, .03, .01), 'Avorio', .003)
    M.box((-.35, 1.045, -.03), (1.35, .035, .46), 'Rubber', .01); M.cyl((-1.02, 1.045, -.25), (-1.02, 1.045, .19), .03, 'Steel', n=12); M.cyl((.32, 1.045, -.25), (.32, 1.045, .19), .03, 'Steel', n=12)
    spesa(M, 'Rosso', -.75, 1.065, -.05); spesa(M, 'Biscotti', -.45, 1.065, .02, yaw=20); M.box((-.1, 1.075, -.03), (.05, .03, .36), 'Rosso', .008)
    cassa(M, .72, 1.03, .06); M.box((1.08, 1.1, -.1), (.16, .14, .1), 'Black', .02, tilt=(-25, 0)); M.box((1.08, 1.125, -.15), (.11, .06, .01), 'Screen', tilt=(-25, 0))
    for i in range(4):
        with M.at(1.02, .11 + i * .05, -.56, 90):
            M.loft([[(x, y, z) for x, z in rounded(-.2 * k, -.14 * k, .2 * k, .14 * k, .04, 3)] for y, k in ((0, .82), (.2, 1))], 'Rosso')
    return M


@prop
def BancoPegni():
    """Banco dei pegni: legno scuro, grata d'ottone con lo sportello, bilancina."""
    M = Mesh('BancoPegni'); base(M, 'Noce', None, 'Noce', 'Ottone')
    for x in (-.78, 0, .78):
        bezel(M, (x - .34, .2, x + .34, .86), (x - .27, .27, x + .27, .79), -.33, -.29, 'Noce', .02, .015); M.box((x, .53, -.3), (.54, .52, .02), 'Verde', .01)
    for x in (-1.24, -.42, .42, 1.24):
        M.cyl((x, 1.03, -.3), (x, 2.05, -.3), .022, 'Ottone', n=10); M.ball((x, 2.08, -.3), .04, 'Ottone', 12, 8)
    for y in (1.35, 1.98):
        for a, b in ((-1.24, -.42), (.42, 1.24)):
            M.cyl((a, y, -.3), (b, y, -.3), .016, 'Ottone', n=8)
    M.cyl((-.42, 1.98, -.3), (.42, 1.98, -.3), .016, 'Ottone', n=8); M.tube([(.4 * m.cos(a), 1.6 + .36 * m.sin(a), -.3) for a in np.linspace(0, m.pi, 15)], .014, 'Ottone', 6)
    for i in range(8):
        for s in (-1, 1):
            x = s * (.52 + i * .09); M.cyl((x, 1.04, -.3), (x, 1.98, -.3), .008, 'Ottone', n=6)
    M.box((.85, 1.05, .05), (.3, .04, .2), 'Noce', .01); M.cyl((.85, 1.06, .05), (.85, 1.34, .05), .01, 'Ottone', n=8); M.cyl((.69, 1.33, .05), (1.01, 1.33, .05), .008, 'Ottone', n=6)
    for s in (-1, 1):
        M.cyl((.85 + s * .15, 1.33, .05), (.85 + s * .15, 1.2, .05), .003, 'Ottone', n=4); M.lathe((.85 + s * .15, 1.17, .05), [(.001, 0), (.05, .01), (.065, .03), (.06, .03)], 'Ottone', 14)
    cassa(M, -.85, 1.03, .1); M.box((0, 1.045, -.08), (.5, .02, .34), 'FeltRed', .006); M.lathe((.1, 1.055, -.08), [(.04, 0), (.045, .02), (.03, .03)], 'OroLiscio', 16); M.lathe((-.1, 1.055, -.1), [(.03, 0), (.03, .012), (.02, .012)], 'OroLiscio', 14)
    return M


@prop
def BancoModa():
    """Boutique: marmo chiaro, fascia d'ottone, vasetto, specchietto e sacchetti."""
    M = Mesh('BancoModa'); base(M, 'Marble', None, 'Marble', 'Ottone')
    doghe(M, -1.17, 1.17, .16, .86, -.31, 'Pink', 26, .02); M.box((0, .9, -.325), (2.36, .03, .03), 'Ottone', .008); M.box((0, .13, -.325), (2.36, .03, .03), 'Ottone', .008)
    cassa(M, .7, 1.03, .08, 'Avorio'); M.lathe((-.95, 1.03, .05), [(.06, 0), (.075, .08), (.045, .17), (.05, .2)], 'Ciliegia', 18)
    for i in range(7):
        a = i * 2.4; M.tube([(-.95, 1.2, .05), (-.95 + .06 * m.cos(a), 1.34, .05 + .06 * m.sin(a)), (-.95 + .13 * m.cos(a), 1.42 + .03 * (i % 3), .05 + .13 * m.sin(a))], .006, 'Vine', 5); M.ball((-.95 + .13 * m.cos(a), 1.44 + .03 * (i % 3), .05 + .13 * m.sin(a)), .045, ('Rose', 'White', 'Pink')[i % 3], 10, 7)
    for x, c, k in ((-.35, 'Ciliegia', 1), (-.1, 'Avorio', .8), (.12, 'Pink', .65)):
        M.loft([[(x + u * k, 1.03 + y * k, .02 + v * k) for u, v in rounded(-.11 * q, -.05 * q, .11 * q, .05 * q, .01, 2)] for y, q in ((0, .94), (.27, 1))], c); M.tube([(x + .05 * k * m.cos(a), 1.03 + .27 * k + .08 * k * m.sin(a), -.02) for a in np.linspace(0, m.pi, 9)], .005, 'Ottone', 5)
    return M


@prop
def BancoLavanderia():
    """Lavanderia: fronte a onde bianco e turchese, pila di panni piegati, campanello."""
    M = Mesh('BancoLavanderia'); base(M, 'Avorio', 'Turchese', 'Avorio')
    for s in range(3):
        q = [(x, .3 + s * .2 + .05 * m.sin(x * 5 + s)) for x in np.linspace(-1.14, 1.14, 40)]; M.prism(q + [(x, y + .06) for x, y in q[::-1]], -.34, -.32, 'Avorio', 'z')
    cassa(M, .75, 1.03, .06); M.lathe((.2, 1.03, -.15), [(.06, 0), (.06, .015), (.05, .02), (.035, .05), (.001, .06)], 'Ottone', 18); M.ball((.2, 1.098, -.15), .01, 'Ottone', 8, 6)
    for k, x in enumerate((-.95, -.55)):
        for i, c in enumerate((('FabricBlue', 'White', 'FabricRed', 'White'), ('FabricCream', 'FabricGreen', 'White'))[k]):
            M.soft((x, 1.065 + i * .062, .0), (.32 - .01 * i, .062, .26), c, .35, 22, 8)
    flacone(M, -.15, 1.03, .1, 'Verde', .8)
    return M


@prop
def BancoPalestra():
    """Palestra: grafite e rosso, bilancieri incisi, asciugamani arrotolati, borracce."""
    M = Mesh('BancoPalestra'); base(M, 'Grafite', 'Rosso', 'Grafite')
    M.prism([(-1.17, .15), (-.3, .15), (.25, .91), (-1.17, .91)], -.345, -.325, 'Grafite', 'z')
    M.cyl((-.95, .53, -.36), (-.35, .53, -.36), .018, 'Steel', n=10)
    for x, r in ((-.98, .1), (-.92, .15), (-.38, .15), (-.32, .1)):
        M.cyl((x - .025, .53, -.37), (x + .025, .53, -.37), r, 'Avorio', n=26)
    cassa(M, .78, 1.03, .06)
    for i in range(7):
        y, x = (1.085, -1.0 + i * .12) if i < 4 else (1.185, -.94 + (i - 4) * .12); M.cyl((x, y, -.14), (x, y, .16), .055, ('White', 'Turchese')[i % 2], n=16); M.cyl((x, y, -.142), (x, y, -.139), .03, 'Avorio', n=12)
    for i, c in enumerate(('Rosso', 'Verde', 'Ocra')):
        M.lathe((-.3 + i * .14, 1.03, -.05), [(.042, 0), (.045, .02), (.045, .15), (.03, .19), (.03, .21)], c, 16); M.lathe((-.3 + i * .14, 1.24, -.05), [(.032, 0), (.032, .03), (.012, .035), (.012, .06)], 'Black', 12)
    return M


@prop
def BancoOfficina():
    """Officina: lamiera blu a cassetti, gomma nera sul piano, morsa e chiavi."""
    M = Mesh('BancoOfficina'); base(M, 'Petrolio', None, 'Rubber')
    for c in range(3):
        for r in range(3):
            x, y = -.78 + c * .78, .27 + r * .235; M.box((x, y, -.31), (.73, .205, .035), 'Ocra' if c == 1 and r == 2 else 'Blue', .012); M.box((x, y + .05, -.345), (.42, .025, .03), 'Steel', .008)
    M.box((-.85, 1.06, -.05), (.24, .05, .2), 'Iron', .01); M.box((-.85, 1.13, -.12), (.2, .11, .05), 'Iron', .012); M.box((-.85, 1.13, .03), (.2, .11, .05), 'Iron', .012); M.cyl((-.85, 1.1, -.3), (-.85, 1.1, .02), .014, 'Steel', n=8); M.cyl((-.93, 1.1, -.29), (-.77, 1.1, -.29), .009, 'Steel', n=6)
    cassa(M, .78, 1.03, .08)
    for i in range(4):
        x = -.45 + i * .11; M.box((x, 1.04, -.02), (.03, .012, .24 - i * .03), 'Steel', .004); M.cyl((x, 1.035, -.15 + i * .015), (x, 1.05, -.15 + i * .015), .03, 'Steel', n=6)
    M.lathe((.25, 1.03, .05), [(.06, 0), (.065, .16), (.02, .2), (.018, .26), (.004, .34)], 'Rosso', 14)
    return M


@prop
def BancoPizza():
    """Pizzeria: mattoncini, piano di marmo, pala, pizze pronte e cartoni impilati."""
    M = Mesh('BancoPizza'); base(M, 'Brick', None, 'Marble')
    for r in range(6):
        for i in range(11):
            x = -1.17 + (i + .5) * 2.34 / 10 - (r % 2) * .117
            if abs(x) < 1.13:
                M.box((x, .19 + r * .125, -.305), (.215, .105, .03), 'Brick' if (i + r) % 3 else 'BrickPale', .01)
    M.box((0, .93, -.33), (2.44, .05, .05), 'Noce', .012)
    for i in range(6):
        M.box((.95, 1.05 + i * .042, .02), (.36, .038, .36), 'Avorio' if i % 2 else 'Cardboard', .006)
    cassa(M, .42, 1.03, .1)
    for x in (-.95, -.5):
        M.cyl((x, 1.03, -.05), (x, 1.045, -.05), .2, 'Steel', n=26); M.cyl((x, 1.045, -.05), (x, 1.062, -.05), .175, 'Crust', n=26); M.cyl((x, 1.062, -.05), (x, 1.068, -.05), .15, 'Red', n=24)
        for k in range(8):
            a = k * 2.4; M.cyl((x + .1 * m.cos(a) * (.4 + .1 * k), 1.068, -.05 + .1 * m.sin(a) * (.4 + .1 * k)), (x + .1 * m.cos(a) * (.4 + .1 * k), 1.074, -.05 + .1 * m.sin(a) * (.4 + .1 * k)), .024, 'White' if k % 3 else 'Vine', n=8)
    vetro(M, -1.22, 1.03, -.24, 1.32, -.3, .2)
    return M


@prop
def BancoLotto():
    """Tabaccheria: legno e giallo, gratta e vinci sotto vetro, espositore di accendini."""
    M = Mesh('BancoLotto'); base(M, 'Noce', 'Ocra', 'Noce')
    M.box((0, .53, -.335), (2.2, .3, .012), 'Noce', .01)
    for i in range(6):
        M.cyl((-.9 + i * .36, .53, -.34), (-.9 + i * .36, .53, -.36), .11, ('Avorio', 'Rosso', 'Verde')[i % 3], n=24); M.cyl((-.9 + i * .36, .53, -.36), (-.9 + i * .36, .53, -.366), .07, 'White', n=20)
    for i in range(6):
        for j in range(2):
            M.box((-.98 + i * .2, 1.04, -.2 + j * .2), (.16, .01, .16), ('Rosso', 'Turchese', 'Ocra', 'Verde', 'Pink', 'Blue')[(i + j * 2) % 6], .003); M.box((-.98 + i * .2, 1.047, -.17 + j * .2), (.11, .004, .05), 'Steel')
    M.box((-.48, 1.056, -.1), (1.24, .01, .44), 'Pane'); cassa(M, .55, 1.03, .1)
    for i in range(3):
        for k in range(5):
            M.box((.9 + k * .05, 1.07 + i * .06, .1 - .08 * (2 - i)), (.03, .08, .018), ('Red', 'Blue', 'Yellow', 'Green', 'Purple')[(k + i) % 5], .004)
        M.box((1.0, 1.04 + i * .05, .1 - .08 * (2 - i)), (.28, .05 + i * .02, .06), 'Grafite', .006)
    return M


@prop
def BancoRobi():
    """Robivecchi: porta vecchia su due bauli, lampada, teiera, libri."""
    M = Mesh('BancoRobi')
    for s, c in ((-1, 'Leather'), (1, 'Petrolio')):
        M.box((s * .72, .27, 0), (.94, .54, .58), c, .03); M.loft([[(s * .72 - .47, .54 + .15 * m.sin(a), .29 * m.cos(a)) for a in np.linspace(0, m.pi, 11)], [(s * .72 + .47, .54 + .15 * m.sin(a), .29 * m.cos(a)) for a in np.linspace(0, m.pi, 11)]], c)
        for x in (-.36, 0, .36):
            M.box((s * .72 + x, .28, -.295), (.05, .5, .012), 'WoodPale', .004)
        M.box((s * .72, .52, -.3), (.11, .11, .025), 'Ottone', .012)
    M.box((-.72, .8, 0), (.74, .3, .46), 'WoodPale', .02); M.box((.72, .8, 0), (.74, .3, .46), 'WoodPale', .02)
    M.prism(rounded(-1.3, -.36, 1.3, .36, .03, 4), .95, 1.03, 'Teal')
    for x in (-.65, .65):
        M.box((x, 1.032, 0), (1.0, .012, .5), 'Petrolio', .01)
    cassa(M, .1, 1.03, .12, 'Noce')
    M.lathe((-.95, 1.03, .05), [(.1, 0), (.1, .02), (.03, .04), (.025, .3)], 'Ottone', 18); M.lathe((-.95, 1.3, .05), [(.2, 0), (.11, .2), (.1, .2)], 'FabricCream', 20); M.ball((-.95, 1.37, .05), .05, 'Bulb', 10, 7)
    for i, (c, w) in enumerate((('Rosso', .28), ('Verde', .25), ('Ocra', .22))):
        M.box((.62 + .01 * i, 1.055 + i * .045, -.02), (w, .042, .2), c, .006); M.box((.63 + .01 * i, 1.055 + i * .045, -.025), (w - .015, .03, .2), 'Paper', .003)
    M.ball((1.05, 1.13, 0), (.1, .09, .1), 'Ciliegia', 18, 12); M.tube([(1.14, 1.12, 0), (1.2, 1.15, 0), (1.22, 1.2, 0)], .014, 'Ciliegia', 7); M.tube([(.96, 1.17, 0), (.9, 1.17, 0), (.9, 1.09, 0), (.96, 1.08, 0)], .01, 'Ciliegia', 6); M.ball((1.05, 1.225, 0), .02, 'Ottone', 10, 7)
    M.solid((0, .5, 0), (2.44, 1, .6)); return M


@prop
def BancoFarmacia():
    """Farmacia: bianco curvo, croce verde luminosa, schermo di vetro, scatoline."""
    M = Mesh('BancoFarmacia'); base(M, 'White', None, 'White', 'Verde')
    slab(M, -1.17, .15, 1.17, .91, -.325, -.29, 'Avorio', .05, .01)
    M.box((0, .53, -.34), (.46, .16, .03), 'NeonGreen', .01); M.box((0, .53, -.34), (.16, .46, .03), 'NeonGreen', .01)
    for s in (-1, 1):
        for i in range(3):
            M.box((s * .8, .36 + i * .17, -.332), (.5, .03, .015), 'Verde', .006)
    for a, b in ((-1.15, -.3), (.3, 1.15)):
        M.box(((a + b) / 2, 1.42, -.28), (b - a, .6, .015), 'Pane', .004)
        for x in (a, b):
            M.box((x, 1.06, -.28), (.05, .06, .05), 'Steel', .01)
    cassa(M, .72, 1.03, .1, 'Avorio')
    for i in range(7):
        M.box((-1.02 + (i % 4) * .13, 1.065 + (i // 4) * .07, .06), (.11, .066, .08), ('White', 'Verde', 'Turchese')[i % 3], .005); M.box((-1.02 + (i % 4) * .13, 1.065 + (i // 4) * .07, .018), (.08, .016, .004), ('Rosso', 'White', 'White')[i % 3])
    M.lathe((-.15, 1.03, .08), [(.055, 0), (.03, .04), (.05, .07), (.075, .15), (.066, .15), (.04, .08)], 'Marble', 18); M.cyl((-.14, 1.12, .08), (-.06, 1.27, .03), .014, 'Marble', .02, 10)
    return M


# ---------------------------------------------------------------- minimarket, gastronomia, pizzeria
@prop
def BreadShelf():
    """Scaffale del pane: struttura grafite, ceste inclinate, pane vero di quattro forme."""
    M = Mesh('BreadShelf')
    for s in (-1, 1):
        M.box((s * .9, .95, 0), (.06, 1.9, .4), 'Grafite', .012)
    M.box((0, 1.87, 0), (1.86, .07, .44), 'Verde', .02); M.box((0, .07, 0), (1.76, .14, .38), 'Grafite', .01); M.box((0, .95, .19), (1.76, 1.75, .02), 'WoodPale')
    r = random.Random(4)
    for k in range(4):
        y = .3 + k * .4
        M.box((0, y, .0), (1.74, .03, .36), 'WoodPale', .006, tilt=(-14, 0)); M.box((0, y - .01, -.19), (1.74, .1, .025), 'WoodPale', .008)
        for i in range(7):
            x = -.74 + i * .247; z = -.02 + r.uniform(-.015, .015)
            if k == 0:      # pagnotte tonde, con la croce
                M.ball((x, y + .1, z), (.115, .085, .115), 'Crust', 16, 10, .04, i); M.box((x, y + .178, z), (.14, .012, .018), 'Bread', .004); M.box((x, y + .178, z), (.018, .012, .14), 'Bread', .004)
            elif k == 1:    # filoni coi tagli
                M.ball((x, y + .085, z), (.085, .07, .165), 'Crust', 16, 10, .03, i)
                for q in (-.07, 0, .07):
                    M.box((x, y + .148 - abs(q) * .18, z + q), (.1, .014, .02), 'Bread', .004)
            elif k == 2:    # cornetti
                M.tube([(x + .085 * m.cos(a), y + .075 + .015 * m.sin(a), z + .07 * m.sin(a) - .02) for a in np.linspace(.1, m.pi - .1, 9)], .045, 'Crust', 9)
                for a in (.7, 1.57, 2.44):
                    M.ball((x + .085 * m.cos(a), y + .09, z + .07 * m.sin(a) - .02), (.05, .05, .038), 'Bread' if a == 1.57 else 'Crust', 10, 7)
            else:           # baguette in piedi nella cesta
                if i < 6:
                    M.cyl((x + .1, y + .02, z + .06), (x + .07, y + .3, z - .02), .042, 'Crust', .032, 10); M.ball((x + .07, y + .3, z - .02), (.032, .04, .032), 'Crust', 10, 7)
                    for q in (.3, .55, .8):
                        M.box((x + .1 - .03 * q, y + .02 + .28 * q, z + .06 - .08 * q - .034), (.05, .018, .014), 'Bread', .004)
    M.solid((0, .95, 0), (1.86, 1.9, .42)); return M


@prop
def DeliCase():
    """Banco salumi: vetro curvo, ripiani illuminati, prosciutti, formaggi a spicchi."""
    M = Mesh('DeliCase'); scocca(M, -1.2, .08, 1.2, .82, -.36, .38, 'Avorio', .05); slab(M, -1.13, .16, 1.13, .7, -.375, -.34, 'Ciliegia', .04, .006); M.box((0, .05, .02), (2.3, .1, .62), 'Black', .01)
    M.box((0, .84, .0), (2.36, .04, .72), 'Steel', .008); M.box((0, 1.36, .24), (2.4, .06, .3), 'Avorio', .02); M.box((0, 1.325, .1), (2.2, .015, .04), 'Bulb')
    prof = [(-.36, .86), (-.37, 1.0), (-.33, 1.16), (-.22, 1.28), (-.04, 1.34), (.1, 1.35)]
    M.sheet([[(x, y, z) for x in (-1.17, 1.17)] for z, y in prof], 'Pane'); M.sheet([[(x, y, z) for x in (-1.17, 1.17)] for z, y in prof], 'Pane', flip=True)
    for s in (-1, 1):
        M.prism(prof + [(.38, 1.35), (.38, .86)], s * 1.17, s * 1.2, 'Avorio', 'x')
    for i in range(3):                                      # formaggi
        x = -.95 + i * .3; M.cyl((x, .86, -.1), (x, .97, -.1), .13, ('Yellow', 'Cream', 'Ocra')[i], n=26)
        M.prism([(0, 0), (.14, -.05), (.14, .05)], .972, 1.05, ('Yellow', 'Cream', 'Ocra')[i], 'y') if i == 9 else M.box((x + .02, .99, -.1), (.1, .05, .05), ('Yellow', 'Cream', 'Ocra')[i], .004)
    for i in range(4):                                      # salami in fila
        x = .05 + i * .1; M.cyl((x, .91, -.25), (x, .91, .1), .042, 'Ciliegia' if i % 2 else 'Rosso', n=14); M.cyl((x, .91, -.254), (x, .91, -.25), .038, 'Pink', n=14); M.ball((x, .91, .1), .042, 'Ciliegia' if i % 2 else 'Rosso', 12, 8)
    M.ball((.78, .97, -.06), (.2, .11, .14), 'Pink', 20, 12, .05, 3); M.cyl((.93, .97, -.06), (1.08, .99, -.06), .022, 'Cream', n=8)
    for i in range(6):
        M.box((-1.0 + i * .4, .885, -.31), (.1, .05, .008), 'White', .004, tilt=(-15, 0))
    M.box((.95, 1.43, .24), (.3, .09, .22), 'Steel', .015); M.box((.95, 1.49, .24), (.26, .012, .2), 'Chrome', .004)
    M.solid((0, .7, 0), (2.4, 1.39, .8)); return M


@prop
def PizzaOven():
    """Forno a legna: cupola di mosaico rosso, bocca accesa, legna sotto, cappa."""
    M = Mesh('PizzaOven'); M.box((0, .05, 0), (2.0, .1, 1.7), 'Grafite', .01)
    for s in (-1, 1):
        M.box((s * .82, .5, 0), (.42, .8, 1.66), 'Avorio', .03)
    M.box((0, .5, .55), (1.3, .8, .5), 'Avorio', .02); M.box((0, .14, -.2), (1.24, .06, 1.1), 'Grafite'); M.box((0, .95, 0), (2.1, .12, 1.78), 'Grafite', .03)
    r = random.Random(8)
    for i in range(13):
        row = 0 if i < 6 else 1 if i < 11 else 2; x = (-.5 + i * .2, -.4 + (i - 6) * .2, -.1 + (i - 11) * .2)[row]; y = .26 + row * .17
        M.cyl((x, y, -.72), (x, y, .2), .088, 'Bark', n=9); M.cyl((x, y, -.725), (x, y, -.72), .078, 'WoodPale', n=9)
    prof = [(.9, 0), (.92, .15), (.88, .42), (.74, .72), (.48, .95), (.2, 1.04), (.001, 1.05)]; M.lathe((0, 1.0, .06), prof, 'Rosso', 30)
    for j, (rr, y) in enumerate(((.915, .1), (.9, .28), (.85, .48), (.75, .68), (.6, .85))):      # tessere chiare
        for i in range(22):
            a = (i + .5 * (j % 2)) * TAU / 22
            if m.sin(a) > -.62 or abs(m.cos(a)) > .62:
                M.ball((rr * m.cos(a), 1.0 + y, .06 + rr * m.sin(a)), (.05, .05, .05), ('Ocra', 'Avorio', 'Ciliegia')[(i + j) % 3], 6, 4)
    M.box((0, 1.3, -.72), (.98, .62, .36), 'Avorio', .05)
    q = [(.34, 1.02), (.34, 1.25)] + [(.34 * m.cos(a), 1.25 + .26 * m.sin(a)) for a in np.linspace(.2, m.pi - .2, 9)] + [(-.34, 1.25), (-.34, 1.02)]; M.prism(q, -.915, -.895, 'Black', 'z'); M.prism([(x * .84, 1.02 + (y - 1.02) * .78) for x, y in q], -.925, -.912, 'NeonGold', 'z')
    for i, (x, h) in enumerate(((-.14, .14), (-.03, .22), (.09, .17), (.17, .1))):
        M.loft([[(x + u * k, 1.03 + y * h, -.94 + v * k) for u, v in ((.05, 0), (0, .012), (-.05, 0), (0, -.012))] for y, k in ((0, .7), (.35, 1), (.75, .5), (1, .05))], 'NeonRed' if i % 2 else 'NeonGold')
    M.tube([(x * 1.1, 1.0 + (y - 1.0) * 1.08, -.9) for x, y in q], .035, 'Grafite', 7); M.box((0, 1.02, -.98), (.9, .04, .22), 'Marble', .01)
    M.cyl((0, 1.98, .06), (0, 2.16, .06), .24, 'Grafite', .17, 18); M.cyl((0, 2.16, .06), (0, 3.5, .06), .15, 'Steel', n=18); M.cyl((0, 2.6, .06), (0, 2.65, .06), .165, 'Grafite', n=18)
    M.cyl((.98, .08, -.8), (.9, 1.75, -.9), .018, 'WoodPale', n=8); M.cyl((.895, 1.72, -.9), (.89, 2.1, -.92), .15, 'Steel', n=4) if False else M.box((.89, 1.92, -.915), (.3, .36, .012), 'Steel', .005)
    M.solid((0, .5, 0), (2.1, 1, 1.75)); M.solid((0, 1.5, .1), (1.7, 1.1, 1.5)); return M


@prop
def PizzaTable():
    """Tavolo da pizzeria: tovaglia a quadri vera, due sedie imbottite, pizza, candela nella bottiglia."""
    M = Mesh('PizzaTable'); M.lathe((0, 0, 0), [(.3, 0), (.3, .03), (.06, .07), (.05, .68), (.14, .72)], 'Grafite', 22)
    R = .62; M.lathe((0, .72, 0), [(R, 0), (R, .035), (.001, .036)], 'White', 40)
    n = 24
    for i in range(n):                                       # falda della tovaglia che cade a onde
        a, b = i * TAU / n, (i + 1) * TAU / n; f = lambda q, y: ((R + .012 + y * .05 * m.sin(q * 8)) * m.cos(q), .757 - y * .22, (R + .012 + y * .05 * m.sin(q * 8)) * m.sin(q))
        for k in range(3):
            y0, y1 = k / 3, (k + 1) / 3; v = [f(a, y0), f((a + b) / 2, y0), f(b, y0), f(b, y1), f((a + b) / 2, y1), f(a, y1)]
            w = [(x * .985, y_, z * .985) for x, y_, z in v]; M.add(v + w, [(0, 1, 4, 5), (1, 2, 3, 4), (11, 10, 7, 6), (10, 9, 8, 7), (0, 6, 7, 1), (1, 7, 8, 2), (5, 4, 10, 11), (4, 3, 9, 10), (0, 5, 11, 6), (2, 8, 9, 3)], 'Rosso' if (i + k) % 2 else 'White', True)
    c = .155
    for i in range(-4, 4):
        for j in range(-4, 4):
            if (i + j) % 2 == 0:
                q = [(i * c, j * c), ((i + 1) * c, j * c), ((i + 1) * c, (j + 1) * c), (i * c, (j + 1) * c)]
                if all(m.hypot(*p) < R for p in q):
                    M.prism(q, .7565, .7595, 'Rosso')
    M.cyl((0, .76, .08), (0, .772, .08), .23, 'White', n=30); M.cyl((0, .772, .08), (0, .79, .08), .2, 'Crust', n=30); M.cyl((0, .79, .08), (0, .795, .08), .175, 'Red', n=28)
    for k in range(11):
        a, q = k * 2.4, .04 + .012 * k; M.cyl((q * m.cos(a), .795, .08 + q * m.sin(a)), (q * m.cos(a), .801, .08 + q * m.sin(a)), .026, 'White' if k % 3 else 'Vine', n=9)
    M.lathe((.3, .76, -.28), [(.035, 0), (.04, .01), (.04, .13), (.014, .19), (.014, .25)], 'VetroVerde', 14); M.cyl((.3, 1.0, -.28), (.3, 1.07, -.28), .011, 'White', n=8); M.ball((.3, 1.085, -.28), (.009, .018, .009), 'Bulb', 8, 6)
    for s in (-1, 1):
        with M.at(0, 0, s * .88, 0 if s < 0 else 180):       # sedia, guarda il tavolo
            for x in (-.18, .18):
                M.cyl((x * 1.1, 0, -.2), (x, .45, -.16), .018, 'Noce', n=8); M.cyl((x * 1.1, 0, .2), (x, .45, .17), .018, 'Noce', n=8); M.tube([(x, .44, -.17), (x * .98, .7, -.21), (x * .9, .92, -.25)], .017, 'Noce', 7)
            M.soft((0, .475, 0), (.44, .075, .42), 'Rosso', .4, 22, 9); M.soft((0, .8, -.24), (.36, .2, .05), 'Rosso', .5, 20, 9)
    M.solid((0, .4, 0), (1.0, .8, 1.0)); return M


@prop
def WineRack():
    """Cantinetta: rombi di legno scuro, bottiglie coricate col tappo verso chi guarda, luce calda."""
    M = Mesh('WineRack'); M.box((0, 1.05, .16), (2.0, 2.04, .03), 'Noce')
    for s in (-1, 1):
        M.box((s * 1.0, 1.05, 0), (.06, 2.1, .36), 'Noce', .012)
    for y in (.05, 2.07):
        M.box((0, y, 0), (2.06, .07, .4), 'Noce', .015)
    M.box((0, 2.02, -.12), (1.9, .015, .03), 'Bulb')
    st = .325
    for s in (-1, 1):                                        # assi in diagonale
        for k in range(-3, 10):
            pts = []
            for t in np.linspace(-3, 6, 200):
                x, y = -.97 + (k + t) * st, .085 + (t if s > 0 else 6 - t) * st
                if -.97 <= x <= .97 and .09 <= y <= 2.03:
                    pts.append((x, y))
            if len(pts) > 6:
                (a, b), (c, d) = pts[0], pts[-1]; L = m.hypot(c - a, d - b); M.box(((a + c) / 2, (b + d) / 2, 0), (L, .022, .3), 'Noce', .004, tilt=(0, m.degrees(m.atan2(d - b, c - a))))
    r = random.Random(3); i = 0
    for row in range(11):
        for c in range(6):
            x, y = -.97 + st * (c + .5 * (row % 2)) + st * .5, .085 + st * .5 * (row + 1)
            if abs(x) > .85 or y > 1.9 or r.random() < .16:
                continue
            i += 1; g = ('VetroVerde', 'VetroBottiglia', 'VetroBruno', 'VetroVino')[i % 4]; y -= .045
            M.cyl((x, y, .13), (x, y, -.1), .062, g, n=14); M.cyl((x, y, -.1), (x, y, -.145), .062, g, .024, 14); M.cyl((x, y, -.145), (x, y, -.235), .022, g, n=10); M.cyl((x, y, -.19), (x, y, -.243), .028, ('Ciliegia', 'Ottone', 'Grafite')[i % 3], n=9)
    M.solid((0, 1.05, 0), (2.06, 2.1, .42)); return M


# ---------------------------------------------------------------- gioielli, moda, barbiere
def anello(M, x, y, z, stone):
    M.tube([(x + .02 * m.cos(a), y + .02 + .02 * m.sin(a), z) for a in np.linspace(0, TAU, 15)], .0045, 'OroLiscio', 6); M.ball((x, y + .046, z), (.011, .009, .011), stone, 6, 4)


@prop
def Showcase():
    """Vetrina dei gioielli: velluto a gradini, collane sui busti, anelli, luce bianca e cristallo."""
    M = Mesh('Showcase'); M.box((0, .05, 0), (1.56, .1, .56), 'Black', .01); scocca(M, -.84, .1, .84, .78, -.33, .33, 'Notte', .04)
    for x in (-.55, 0, .55):
        bezel(M, (x - .25, .18, x + .25, .7), (x - .225, .205, x + .225, .675), -.342, -.325, 'Ottone', .02, .016)
    M.box((0, .8, 0), (1.72, .05, .7), 'Ottone', .015)
    for k, (y, z) in enumerate(((.83, -.16), (.88, .0), (.93, .16))):
        M.box((0, y, z), (1.56, .05 + k * .05, .17), 'Velluto', .008)
    for i, x in enumerate((-.5, 0, .5)):                     # busti con collana
        M.lathe((x, .98, .15), [(.05, 0), (.03, .02), (.075, .05), (.085, .11), (.05, .17), (.03, .2), (.032, .235), (.001, .24)], 'White', 18)
        for k in range(13):
            a = m.pi * (k / 12) + m.pi; M.ball((x + .062 * m.cos(a), 1.13 + .055 * m.sin(a), .15 - .066 - .018 * m.sin(-a)), .0085, 'OroLiscio', 6, 4)
        M.ball((x, 1.062, .058), (.016, .02, .01), ('Ciliegia', 'NeonCyan', 'NeonGreen')[i], 6, 4)
    for i in range(6):
        x = -.62 + i * .25; M.cyl((x, .905, 0), (x, .925, 0), .035, 'White', .028, 12); anello(M, x, .925, 0, ('NeonCyan', 'Ciliegia', 'NeonGreen')[i % 3])
    for i in range(5):
        x = -.56 + i * .28; M.soft((x, .872, -.17), (.12, .04, .09), 'White', .5, 14, 7); M.tube([(x + .04 * m.cos(a), .898 + .006 * m.sin(a * 3), -.17 + .032 * m.sin(a)) for a in np.linspace(0, TAU, 17)], .006, 'OroLiscio' if i % 2 else 'Chrome', 6)
    vetro(M, -.84, .825, .84, 1.27, -.33, .33, edge='Ottone'); M.box((0, 1.245, -.29), (1.6, .014, .025), 'Bulb')
    M.solid((0, .63, 0), (1.72, 1.27, .7)); return M


@prop
def ClothesRack():
    """Stender: tubo nero su ruote, ripiano per le scarpe, capi con spalle, bottoni e pieghe."""
    M = Mesh('ClothesRack')
    for s in (-1, 1):
        M.tube([(s * .88, .07, -.3), (s * .88, .07, .3)], .018, 'Grafite', 8); M.tube([(s * .88, .07, 0), (s * .88, 1.5, 0), (s * .84, 1.6, 0), (s * .76, 1.63, 0), (0, 1.63, 0)], .018, 'Grafite', 9)
        for z in (-.28, .28):
            M.ball((s * .88, .035, z), .035, 'Black', 12, 8)
    M.box((0, .2, 0), (1.74, .025, .34), 'WoodPale', .006)
    for i, c in enumerate(('Rosso', 'White', 'Blue')):
        for s in (-1, 1):
            M.soft((-.55 + i * .5 + s * .05, .25, -.02), (.085, .08, .24), c, .6, 14, 8); M.soft((-.55 + i * .5 + s * .05, .222, -.02), (.09, .025, .25), 'White', .5, 14, 6)
    tone = ('Ciliegia', 'FabricCream', 'Verde', 'FabricBlue', 'Ocra', 'Grafite', 'Rosso', 'White', 'Petrolio'); r = random.Random(2)
    for i, c in enumerate(tone):
        x = -.66 + i * .165; L = (.62, .78, .55)[i % 3]; M.tube([(x, 1.63, 0), (x, 1.66, 0), (x, 1.645, .025), (x, 1.6, .01), (x, 1.57, 0)], .005, 'Steel', 5); M.tube([(x, 1.5, -.2), (x, 1.57, 0), (x, 1.5, .2)], .011, 'WoodPale', 6)
        ring = lambda y, w, d: [(x + d * m.cos(a) * (1 + .18 * m.sin(a * 5 + i)), y, w * m.copysign(abs(m.sin(a)) ** .8, m.sin(a))) for a in np.linspace(0, TAU, 19)[:-1]]
        M.loft([ring(1.56, .07, .025), ring(1.52, .17, .04), ring(1.42, .225, .05), ring(1.25, .2, .052), ring(1.53 - L * .8, .205, .058), ring(1.53 - L, .215, .06)], c)
        for s in (-1, 1):
            M.tube([(x, 1.47, s * .19), (x + .012, 1.3, s * .255), (x + .008, 1.1, s * .25)], .042, c, 8)
        for k in range(3):
            M.ball((x - .054, 1.4 - k * .13, 0), .01, 'Ottone', 6, 4)
    M.solid((0, .8, 0), (1.83, 1.6, .5)); return M


@prop
def Mannequin():
    """Manichino a figura intera su base tonda: giacca con revers, camicia, cravatta, pantaloni."""
    M = Mesh('Mannequin'); M.lathe((0, 0, 0), [(.3, 0), (.3, .02), (.28, .03)], 'Grafite', 28)
    for s in (-1, 1):
        M.tube([(s * .075, .06, .0), (s * .08, .45, .0), (s * .085, .86, .0)], .07, 'Grafite', 12); M.soft((s * .08, .06, -.04), (.1, .08, .24), 'Black', .6, 16, 8)
    oval = lambda y, w, d: [(w * m.cos(a), y, d * m.sin(a)) for a in np.linspace(0, TAU, 25)[:-1]]
    M.loft([oval(.72, .17, .12), oval(.82, .185, .13), oval(1.05, .155, .11), oval(1.25, .19, .125), oval(1.4, .2, .115), oval(1.48, .13, .08), oval(1.5, .06, .05)], 'Ciliegia')
    M.prism([(-.06, 1.47), (.06, 1.47), (0, 1.1)], -.137, -.1, 'White', 'z'); M.prism([(-.02, 1.45), (.02, 1.45), (.026, 1.2), (0, 1.15), (-.026, 1.2)], -.146, -.12, 'Notte', 'z')
    for s in (-1, 1):
        M.prism([(s * .05, 1.49), (s * .125, 1.42), (s * .1, 1.32), (s * .012, 1.09)], -.152, -.118, 'Vino', 'z'); M.tube([(s * .19, 1.4, 0), (s * .25, 1.15, -.01), (s * .235, .9, -.05)], .052, 'Ciliegia', 10); M.ball((s * .233, .86, -.055), (.03, .045, .035), 'White', 10, 7); M.box((s * .1, .93, -.128), (.1, .018, .02), 'Vino', .005)
    for y in (1.04, .95):
        M.ball((.012, y, -.122), .012, 'Ottone', 8, 5)
    M.cyl((0, 1.47, 0), (0, 1.58, 0), .045, 'White', n=14); M.ball((0, 1.72, 0), (.09, .145, .11), 'White', 20, 14); M.solid((0, .9, 0), (.5, 1.8, .4)); return M


@prop
def ShoeWall():
    """Parete delle scarpe: nicchie illuminate, sneaker, mocassini e tacchi su mensole di legno chiaro."""
    M = Mesh('ShoeWall'); M.box((0, 1.05, .14), (2.2, 1.9, .07), 'Grafite', .015); M.box((0, 1.05, .1), (2.08, 1.78, .02), 'Avorio')
    for s in (-1, 1):
        M.box((s * 1.07, 1.05, 0), (.06, 1.9, .34), 'Grafite', .01)
    for y in (.13, 1.97):
        M.box((0, y, 0), (2.2, .06, .34), 'Grafite', .01)
    tone = ('Rosso', 'White', 'Blue', 'Ocra', 'Verde', 'Grafite', 'Ciliegia', 'Turchese')
    for k in range(4):
        y = .32 + k * .43; M.box((0, y, -.02), (2.06, .035, .28), 'WoodPale', .008); M.box((0, y + .385, .06), (1.95, .012, .025), 'Bulb')
        for i in range(5):
            c = tone[(i * 3 + k * 2) % 8]
            for s in (-1, 1):
                x = -.82 + i * .41 + s * .062; yy = y + .018
                if k % 2 == 0:      # sneaker
                    M.soft((x, yy + .018, -.03), (.088, .036, .25), 'White', .5, 16, 7); M.soft((x, yy + .06, -.04), (.08, .07, .23), c, .65, 16, 9); M.soft((x, yy + .105, .03), (.076, .08, .1), c, .7, 14, 8); M.box((x, yy + .09, -.07), (.05, .01, .07), 'White' if c != 'White' else 'Rosso', .003, tilt=(16, 0))
                elif i % 2:         # mocassino
                    M.soft((x, yy + .012, -.03), (.082, .022, .25), 'Black', .5, 16, 6); M.soft((x, yy + .05, -.04), (.078, .065, .235), c, .7, 16, 9); M.box((x, yy + .085, -.06), (.062, .01, .03), 'Ottone', .003)
                else:               # tacco
                    M.soft((x, yy + .03, -.1), (.07, .04, .13), c, .7, 14, 8); M.tube([(x, yy + .035, -.06), (x, yy + .075, .01), (x, yy + .1, .05)], .03, c, 8); M.cyl((x, yy + .1, .055), (x, yy, .065), .012, c, .006, 7)
    M.solid((0, 1, .05), (2.2, 2, .36)); return M


@prop
def DisplayTable():
    """Tavolo da esposizione: piano bianco su cavalletti neri, maglie piegate, cappelli, cinture arrotolate."""
    M = Mesh('DisplayTable'); M.prism(rounded(-.95, -.5, .95, .5, .06, 5), .74, .79, 'Avorio'); M.prism(rounded(-.88, -.43, .88, .43, .05, 5), .2, .23, 'WoodPale')
    for s in (-1, 1):
        for z in (-.4, .4):
            M.box((s * .85, .37, z), (.045, .74, .045), 'Grafite', .008)
        M.box((s * .85, .72, 0), (.045, .04, .84), 'Grafite', .008)
    for i, cs in enumerate((('Ciliegia', 'White', 'Ocra'), ('Verde', 'FabricCream', 'Verde', 'FabricCream'), ('FabricBlue', 'White', 'FabricBlue'))):
        for k, c in enumerate(cs):
            M.soft((-.62 + i * .42, .822 + k * .058, .15), (.34, .058, .3), c, .35, 20, 8)
        M.box((-.62 + i * .42, .795 + len(cs) * .058, .03), (.09, .012, .05), 'White', .003)
    for x, c in ((.66, 'Ocra'), (.66, 'Notte')):
        z = .2 if c == 'Ocra' else -.2; M.lathe((x, .79, z), [(.19, 0), (.19, .012), (.11, .018), (.11, .1), (.095, .115), (.001, .12)], c, 24); M.lathe((x, .81, z), [(.113, 0), (.113, .03), (.1, .03)], 'Rosso', 24)
    for i, c in enumerate(('Leather', 'Black', 'Noce')):
        M.tube([((-.6 + i * .32) + (.04 + .0035 * k) * m.cos(k * .7), .805, -.25 + (.04 + .0035 * k) * m.sin(k * .7)) for k in range(20)], .014, c, 5); M.box((-.53 + i * .32, .81, -.25), (.03, .035, .05), 'Ottone', .006)
    for i in range(3):
        M.box((-.55 + i * .55, .32, 0), (.4, .17, .5), ('Ciliegia', 'Avorio', 'Verde')[i], .01); M.box((-.55 + i * .55, .41, 0), (.42, .03, .52), 'White', .008)
    M.solid((0, .4, 0), (1.9, .8, 1.0)); return M


@prop
def MirrorStand():
    """Specchio a figura intera: arco, cornice sottile nera, luce attorno, piede a cavalletto."""
    M = Mesh('MirrorStand'); arc = lambda w, h, y0: [(-w, y0), (w, y0), (w, h - w)] + [(w * m.cos(a), h - w + w * m.sin(a)) for a in np.linspace(.15, m.pi - .15, 15)] + [(-w, h - w)]
    M.prism(arc(.47, 2.1, .08), -.02, .03, 'Grafite', 'z'); M.prism(arc(.43, 2.06, .12), -.03, -.018, 'Bulb', 'z'); M.prism(arc(.405, 2.035, .145), -.038, -.026, 'Chrome', 'z')
    for s in (-1, 1):
        M.cyl((s * .3, 1.2, .03), (s * .34, .01, .32), .016, 'Grafite', n=8)
    M.box((0, .05, 0), (.95, .08, .1), 'Grafite', .02); M.cyl((-.34, .06, .31), (.34, .06, .31), .012, 'Grafite', n=8); M.solid((0, 1, .1), (.95, 2.1, .4)); return M


@prop
def BarberChair():
    """Poltrona da barbiere: pelle ciliegia trapuntata, cromature, poggiapiedi, leva."""
    M = Mesh('BarberChair'); M.lathe((0, 0, .03), [(.33, 0), (.33, .03), (.27, .06), (.09, .09), (.07, .12), (.07, .4), (.13, .44)], 'Chrome', 30)
    M.soft((0, .52, -.02), (.58, .17, .56), 'Ciliegia', .4, 28, 12); M.box((0, .44, -.02), (.5, .05, .46), 'Grafite', .02)
    with M.at():
        for i in range(5):                                   # schienale a cannoli verticali, inclinato
            x = -.2 + i * .1; M.tube([(x, .58, .24), (x, .8, .29), (x, 1.06, .35), (x, 1.14, .37)], .062, 'Ciliegia', 12)
        M.tube([(-.27, .56, .26), (-.28, .8, .32), (-.26, 1.14, .4), (-.15, 1.22, .42), (.15, 1.22, .42), (.26, 1.14, .4), (.28, .8, .32), (.27, .56, .26)], .03, 'Grafite', 8)
    for s in (-1, 1):
        M.cyl((s * .06, 1.2, .41), (s * .06, 1.34, .44), .012, 'Chrome', n=8); M.tube([(s * .31, .5, .2), (s * .34, .74, .2), (s * .34, .78, .1), (s * .34, .78, -.2), (s * .33, .7, -.26), (s * .31, .5, -.24)], .018, 'Chrome', 8); M.soft((s * .34, .81, -.05), (.09, .06, .36), 'Ciliegia', .5, 18, 8)
        M.cyl((s * .17, .46, -.26), (s * .17, .2, -.48), .016, 'Chrome', n=8)
    M.soft((0, 1.42, .42), (.3, .17, .11), 'Ciliegia', .45, 20, 10); M.box((0, .18, -.5), (.44, .03, .2), 'Chrome', .01, tilt=(-14, 0))
    for i in range(4):
        M.box((0, .202, -.56 + i * .04), (.38, .012, .014), 'Black', .003, tilt=(-14, 0))
    M.cyl((.08, .3, .06), (.38, .36, .12), .012, 'Chrome', n=8); M.ball((.39, .362, .122), .025, 'Black', 10, 7); M.solid((0, .6, 0), (.7, 1.2, .8)); return M


@prop
def BarberMirror():
    """Postazione: specchio tondo retroilluminato, mensola grafite, lavabo, flaconi, rasoio, pennello."""
    M = Mesh('BarberMirror'); M.box((0, 1.15, .24), (1.5, 1.95, .05), 'WoodPale', .01)
    for i in range(12):
        M.box((-.69 + i * .125, 1.15, .21), (.1, 1.93, .02), 'WoodPale', .006)
    M.cyl((0, 1.55, .195), (0, 1.55, .17), .55, 'Grafite', n=44); M.tube([(.5 * m.cos(a), 1.55 + .5 * m.sin(a), .16) for a in np.linspace(0, TAU, 45)], .017, 'Bulb', 7); M.cyl((0, 1.55, .17), (0, 1.55, .158), .48, 'Chrome', n=44)
    M.prism(rounded(-.74, -.36, .74, .2, .05, 5), .84, .9, 'Grafite'); M.box((0, .52, .06), (1.36, .62, .26), 'Avorio', .02)
    for s in (-1, 1):
        M.box((s * .33, .52, -.08), (.62, .54, .025), 'Avorio', .012); M.cyl((s * .33 - .1, .7, -.11), (s * .33 + .1, .7, -.11), .009, 'Ottone', n=7)
    M.lathe((-.02, .9, -.08), [(.02, .01), (.14, .02), (.2, .09), (.22, .1), (.2, .1)], 'White', 30); M.tube([(-.02, .9, .12), (-.02, 1.12, .12), (-.02, 1.16, .07), (-.02, 1.14, .0), (-.02, 1.1, -.01)], .013, 'Chrome', 8)
    for i, c in enumerate(('Turchese', 'Rosso', 'Ocra', 'Verde')):
        M.lathe((.36 + i * .095, .9, .06 + .03 * (i % 2)), [(.033, 0), (.036, .01), (.036, .12), (.012, .15), (.012, .18)], c, 12); M.cyl((.36 + i * .095, 1.08, .06 + .03 * (i % 2)), (.36 + i * .095, 1.105, .06 + .03 * (i % 2)), .016, 'Grafite', n=9)
    M.lathe((-.5, .9, .02), [(.045, 0), (.05, .1), (.045, .1)], 'VetroAcqua', 14)
    for i, a in enumerate((-.3, .1, .4)):
        M.cyl((-.5, .92, .02), (-.5 + .07 * a * 2, 1.12, .02 + .02 * i), .007, ('Grafite', 'Rosso', 'Steel')[i], n=6)
    M.lathe((-.34, .9, -.16), [(.022, 0), (.016, .05), (.022, .06)], 'Ottone', 12); M.ball((-.34, .985, -.16), (.03, .035, .03), 'FabricCream', 12, 8); M.solid((0, .5, .05), (1.5, 1, .55)); return M


# ---------------------------------------------------------------- robivecchi, magazzino, lotto, ingresso
@prop
def OldStuff():
    """Cianfrusaglie vere: baule aperto, grammofono con la tromba attaccata, radio, mappamondo."""
    M = Mesh('OldStuff')
    with M.at(0, 0, 0):
        M.box((0, .22, 0), (.84, .44, .52), 'Leather', .025)
        for x in (-.3, .3):
            M.box((x, .22, -.005), (.06, .45, .535), 'WoodPale', .01)
        M.box((0, .4, -.27), (.1, .1, .03), 'Ottone', .012); M.box((0, .455, 0), (.84, .03, .52), 'Leather', .01)
        # grammofono
        M.box((-.12, .57, 0), (.42, .2, .4), 'Noce', .02); M.box((-.12, .675, 0), (.45, .02, .43), 'Noce', .008); M.cyl((-.12, .686, -.02), (-.12, .7, -.02), .15, 'Black', n=28); M.cyl((-.12, .7, -.02), (-.12, .703, -.02), .05, 'Rosso', n=18)
        M.cyl((-.34, .57, 0), (-.42, .57, 0), .01, 'Ottone', n=7); M.cyl((-.42, .57, 0), (-.42, .5, 0), .01, 'Ottone', n=7); M.ball((-.42, .49, 0), .018, 'Noce', 9, 6)
        # braccio e tromba: un pezzo solo, dal perno fino alla bocca
        M.cyl((.03, .68, .14), (.03, .78, .14), .022, 'Ottone', n=10); M.tube([(.03, .77, .14), (-.02, .8, .06), (-.06, .74, -.03), (-.06, .712, -.04)], .012, 'Ottone', 7)
        M.tube([(.03, .77, .14), (.03, .92, .17), (.01, 1.02, .15), (-.03, 1.07, .09)], .022, 'Ottone', 9)
        ax = np.array((-.06, 1.1, .05)) - np.array((.01, 1.02, .15)); ax /= np.linalg.norm(ax); u = np.cross(ax, (0, 1, 0)); u /= np.linalg.norm(u); w = np.cross(ax, u); o = np.array((-.03, 1.07, .09)); n = 24
        R = [[tuple(o + ax * t + (u * m.cos(a) + w * m.sin(a)) * r * (1 + .07 * k * m.cos(a * 8))) for a in np.linspace(0, TAU, n + 1)[:-1]] for t, r, k in ((-.03, .02, 0), (.05, .03, 0), (.14, .06, .3), (.22, .12, .8), (.28, .2, 1), (.3, .25, 1))]; inn = [[tuple(np.array(p) - ax * .006 + (o + ax * .15 - np.array(p)) * .03) for p in q] for q in R[::-1]]
        M.loft(R + inn[:-1], 'Ottone')
    with M.at(.84, 0, .02, -12):
        M.box((0, .25, 0), (.56, .5, .42), 'Noce', .05); M.box((-.07, .29, -.215), (.34, .28, .02), 'FabricCream', .03)
        for i in range(6):
            M.box((-.07, .19 + i * .04, -.228), (.3, .01, .006), 'Ottone')
        for y in (.17, .28, .39):
            M.cyl((.2, y, -.21), (.2, y, -.24), .028, 'Avorio', n=14)
        for s in (-1, 1):
            M.cyl((s * .2, 0, 0), (s * .2, .01, 0), .02, 'Black', n=8)
        # mappamondo sulla radio
        M.lathe((0, .5, 0), [(.1, 0), (.1, .015), (.02, .03), (.015, .09)], 'Ottone', 18); M.tube([(.17 * m.cos(a), .75 + .17 * m.sin(a), 0) for a in np.linspace(-1.5, 1.7, 15)], .008, 'Ottone', 6); M.ball((0, .75, 0), .15, 'Blue', 24, 16)
        for i, (a, b, k) in enumerate(((.3, .4, .07), (1.9, .1, .08), (3.4, .5, .06), (4.6, -.3, .07), (5.4, .25, .06))):
            d = np.array((m.cos(a) * m.cos(b), m.sin(b), m.sin(a) * m.cos(b))); M.ball(tuple(np.array((0, .75, 0)) + d * .125), (k, k * .8, k), 'Verde', 9, 6, .3, i)
    M.solid((.35, .4, 0), (1.7, .8, .55)); return M


@prop
def BoxStack():
    """Scatoloni di cartone: nastro, freccia di verso, etichetta; uno e' aperto."""
    M = Mesh('BoxStack')
    def box(x, y, z, w, h, d, yaw, tape='Ocra'):
        with M.at(x, y, z, yaw):
            M.box((0, h / 2, 0), (w, h, d), 'Cardboard', .008); M.box((0, h + .001, 0), (.055, .006, d + .004), tape); M.box((0, h - .05, -d / 2 - .002), (.055, .1, .006), tape); M.box((0, h - .05, d / 2 + .002), (.055, .1, .006), tape)
            M.box((w * .24, h * .4, -d / 2 - .003), (w * .3, h * .26, .005), 'White', .002)
            for i in range(3):
                M.box((w * .24, h * .33 + i * h * .07, -d / 2 - .007), (w * (.22 - .05 * (i % 2)), .007, .003), 'Grafite')
            for q in (-.3, -.2):
                X = w * q; M.prism([(X - .012, h * .25), (X + .012, h * .25), (X + .012, h * .42), (X + .03, h * .42), (X, h * .55), (X - .03, h * .42), (X - .012, h * .42)], -d / 2 - .007, -d / 2 - .002, 'CardboardDark', 'z')
    box(0, 0, 0, .64, .42, .52, 0); box(.66, 0, .02, .56, .36, .46, 9, 'Rosso'); box(.05, .42, .01, .5, .36, .42, -11)
    with M.at(.64, .362, .01, -5):                           # aperto, con le falde e la carta dentro
        w, h, d = .44, .28, .38
        for s in (-1, 1):
            M.box((s * (w / 2 - .006), h / 2, 0), (.012, h, d), 'Cardboard'); M.box((0, h / 2, s * (d / 2 - .006)), (w, h, .012), 'Cardboard')
            M.box((s * (w / 2 + .07), h + .04, 0), (.17, .01, d), 'CardboardDark', .002, tilt=(0, s * 32)); M.box((0, h + .035, s * (d / 2 + .075)), (w, .01, .17), 'CardboardDark', .002, tilt=(-s * 30, 0))
        M.box((0, h * .7, 0), (w - .02, .02, d - .02), 'Paper')
        for i in range(7):
            a = i * 2.4; M.ball((.12 * m.cos(a), h * .75, .1 * m.sin(a)), (.09, .05, .08), 'Paper', 8, 6, .5, i)
    M.solid((.3, .4, 0), (1.26, .8, .56)); return M


@prop
def LottoWheel():
    """Banco dell'urna: fronte giallo a raggi, montanti cromati, binario delle palline numerate."""
    M = Mesh('LottoWheel'); scocca(M, -.6, .08, .6, .92, -.34, .34, 'Avorio', .06); M.box((0, .05, 0), (1.05, .1, .56), 'Black', .01); slab(M, -.53, .16, .53, .84, -.355, -.32, 'Ocra', .05, .006)
    for i in range(12):                                      # raggiera attorno al quadrifoglio
        a = i * TAU / 12; p = lambda r, q: (max(-.5, min(.5, r * m.cos(q))), max(.19, min(.81, .5 + r * m.sin(q)))); M.prism([p(.16, a - .05), p(.7, a - .11), p(.7, a + .11), p(.16, a + .05)], -.365, -.345, 'Avorio', 'z')
    M.cyl((0, .5, -.35), (0, .5, -.375), .17, 'Verde', n=32)
    for k in range(4):
        a = k * m.pi / 2 + m.pi / 4; M.cyl((.062 * m.cos(a), .5 + .062 * m.sin(a), -.37), (.062 * m.cos(a), .5 + .062 * m.sin(a), -.385), .05, 'Avorio', n=18)
    M.prism(rounded(-.65, -.38, .65, .38, .06, 5), .92, .98, 'Grafite')
    for s in (-1, 1):
        M.tube([(s * .58, .96, 0), (s * .58, 1.3, 0), (s * .52, 1.36, 0)], .03, 'Chrome', 10); M.cyl((s * .52, 1.36, 0), (s * .44, 1.36, 0), .035, 'Chrome', n=14); M.lathe((s * .58, .98, 0), [(.07, 0), (.07, .02), (.035, .04)], 'Chrome', 16)
    M.cyl((.55, 1.36, 0), (.68, 1.36, 0), .018, 'Chrome', n=9); M.cyl((.68, 1.36, 0), (.68, 1.2, -.05), .016, 'Chrome', n=9); M.cyl((.66, 1.2, -.05), (.76, 1.2, -.05), .024, 'Rosso', n=12)
    M.box((0, 1.0, -.26), (.66, .04, .1), 'Steel', .01)
    for i, c in enumerate(('Rosso', 'White', 'Verde', 'Ocra', 'Blue')):
        M.ball((-.24 + i * .12, 1.06, -.26), .05, c, 16, 11); M.cyl((-.24 + i * .12, 1.06, -.302), (-.24 + i * .12, 1.06, -.313), .024, 'White', n=14)
    M.solid((0, .5, 0), (1.3, 1, .76)); return M


@prop
def CoatStand():
    """Appendiabiti: palo a tre piedi, pioli a raggiera, cappotto, borsa e berretto."""
    M = Mesh('CoatStand'); M.cyl((0, .1, 0), (0, 1.84, 0), .024, 'Grafite', n=12); M.ball((0, 1.85, 0), .035, 'Ottone', 12, 8)
    for i in range(3):
        a = i * TAU / 3 + .3; M.tube([(0, .28, 0), (.16 * m.cos(a), .1, .16 * m.sin(a)), (.29 * m.cos(a), .018, .29 * m.sin(a))], .018, 'Grafite', 8)
    for i in range(5):
        a = i * TAU / 5; M.cyl((0, 1.66, 0), (.19 * m.cos(a), 1.75, .19 * m.sin(a)), .013, 'Grafite', n=8); M.ball((.19 * m.cos(a), 1.75, .19 * m.sin(a)), .025, 'Ottone', 10, 7)
    ring = lambda y, w, d: [(.17 + d * m.cos(a) * (1 + .16 * m.sin(a * 5)), y, w * m.sin(a)) for a in np.linspace(0, TAU, 21)[:-1]]
    M.loft([ring(1.72, .03, .02), ring(1.64, .13, .05), ring(1.5, .17, .065), ring(1.2, .155, .07), ring(.85, .19, .08)], 'Petrolio')
    for s in (-1, 1):
        M.tube([(.17, 1.58, s * .14), (.2, 1.35, s * .2), (.19, 1.12, s * .2)], .045, 'Petrolio', 9)
    for k in range(3):
        M.ball((.24, 1.45 - k * .15, -.02), .014, 'Ottone', 7, 5)
    M.lathe((-.155, 1.72, .11), [(.15, 0), (.15, .012), (.1, .02), (.1, .09), (.085, .11), (.001, .115)], 'Ocra', 22); M.lathe((-.155, 1.74, .11), [(.103, 0), (.103, .025), (.09, .025)], 'Grafite', 22)
    M.tube([(-.16, 1.74, -.1), (-.18, 1.5, -.11), (-.2, 1.35, -.12)], .008, 'Leather', 5); M.soft((-.2, 1.23, -.12), (.1, .24, .26), 'Leather', .45, 18, 10); M.solid((0, .9, 0), (.4, 1.8, .4)); return M


# ---------------------------------------------------------------- il magazzino delle fiches
def valigetta(M, x, y, z, yaw=0, k=1., tone='Grafite', piena=True):
    """Valigetta rigida coricata: gusci, costole, chiusure, maniglia. Piena: gettone in rilievo e sigillo."""
    with M.at(x, y, z, yaw, k):
        for a, b in ((0, .075), (.08, .155)):
            M.loft([[(u, h, v) for u, v in rounded(-.19 + e, -.15 + e, .19 - e, .15 - e, .03, 4)] for h, e in ((a, .012), (a + .012, 0), (b - .012, 0), (b, .012))], tone)
        M.box((0, .0775, 0), (.372, .012, .292), 'Ottone' if piena else 'Steel', .003)
        for s in (-1, 1):
            M.box((s * .11, .078, -.152), (.035, .05, .014), 'Ottone' if piena else 'Steel', .004); M.box((s * .09, .158, 0), (.022, .006, .24), 'Black', .002)
        M.tube([(-.05, .078, -.15), (-.045, .078, -.185), (.045, .078, -.185), (.05, .078, -.15)], .009, 'Black', 7)
        if piena:
            M.cyl((0, .155, 0), (0, .163, 0), .062, 'Rosso', n=24); M.cyl((0, .163, 0), (0, .167, 0), .038, 'Avorio', n=20)
            for i in range(6):
                a = i * TAU / 6; M.box((.05 * m.cos(a), .1645, .05 * m.sin(a)), (.014, .006, .014), 'Avorio', .002)


@prop
def ValigettaPiena():
    M = Mesh('ValigettaPiena'); valigetta(M, 0, 0, 0, k=1.05); return M


@prop
def ValigetteVuote():
    """Quattro vuote, infilate in piedi una accanto all'altra."""
    M = Mesh('ValigetteVuote')
    for i in range(4):
        x = -.156 + i * .104; c = ('Steel', 'AcciaioLiscio')[i % 2]
        M.loft([[(x + e, .006 + .29 * (v + .5), u) for v, u in [(q[1] / .3, q[0]) for q in rounded(-.15 + k, -.15 + k, .15 - k, .15 - k, .03, 4)]] for e, k in ((-.045, .01), (-.035, 0), (.035, 0), (.045, .01))], c)
        M.box((x, .15, -.151), (.012, .25, .006), 'Black'); M.tube([(x, .2, -.15), (x, .2, -.18), (x, .1, -.18), (x, .1, -.15)], .008, 'Black', 6)
    return M


@prop
def BobinePosate():
    """Due bobine di filo coricate, una rossa e una verde."""
    M = Mesh('BobinePosate')
    for i, c in enumerate(('Rosso', 'Verde')):
        y = .01 + i * .145
        M.cyl((0, y, 0), (0, y + .014, 0), .17, 'Grafite', n=30); M.cyl((0, y + .12, 0), (0, y + .134, 0), .17, 'Grafite', n=30)
        M.lathe((0, y + .014, 0), [(.15, 0), (.153, .02), (.149, .035), (.153, .055), (.149, .075), (.152, .09), (.15, .106)], c, 30); M.cyl((0, y + .134, 0), (0, y + .137, 0), .05, 'Black', n=18)
        for k in range(5):
            a = k * TAU / 5; M.cyl((.1 * m.cos(a), y + .134, .1 * m.sin(a)), (.1 * m.cos(a), y + .136, .1 * m.sin(a)), .022, 'Black', n=10)
    return M


@prop
def BancoValigette():
    """Banco per imbustare: piano di gomma, valigetta aperta a meta', contafiches, torrette, lampada, cassetto."""
    M = Mesh('BancoValigette')
    for x in (-.88, .88):
        for z in (-.34, .34):
            M.box((x, .43, z), (.06, .86, .06), 'Grafite', .01)
    M.box((0, .22, 0), (1.76, .03, .66), 'Steel', .006); M.prism(rounded(-.95, -.42, .95, .42, .04, 4), .86, .91, 'Avorio'); M.prism(rounded(-.88, -.36, .88, .36, .03, 4), .908, .918, 'Verde'); M.box((0, .77, 0), (1.7, .14, .7), 'Grafite', .02); M.box((.45, .77, -.355), (.6, .1, .02), 'Avorio', .01); M.box((.45, .77, -.372), (.2, .02, .02), 'Ottone', .006)
    for i in range(3):
        valigetta(M, -.55 + .02 * i, .235 + i * .165, .05, 4 * i, 1, 'Steel', False)
    for i in range(2):
        valigetta(M, .2, .235 + i * .165, .02, -5 * i, 1, 'Grafite', True)
    # valigetta aperta
    with M.at(-.3, .918, -.02):
        M.loft([[(u, h, v) for u, v in rounded(-.22 + e, -.17 + e, .22 - e, .17 - e, .03, 4)] for h, e in ((0, .012), (.012, 0), (.07, 0))], 'Grafite', caps=True); M.box((0, .066, 0), (.4, .012, .3), 'Velluto', .004)
        M.box((0, .2, .205), (.44, .3, .05), 'Grafite', .02, tilt=(-14, 0)); M.box((0, .2, .175), (.39, .25, .012), 'Velluto', .004, tilt=(-14, 0))
        for r in range(2):
            for c in range(5):
                if r * 5 + c < 8:
                    t = ('Rosso', 'Verde', 'Blue', 'Avorio', 'Ocra')[c]; z = -.07 + r * .14
                    for k in range(3):
                        M.cyl((-.155 + c * .078, .072 + k * .012, z), (-.155 + c * .078, .083 + k * .012, z), .034, t, n=16)
    # contafiches
    with M.at(.28, .918, .08):
        M.box((0, .09, 0), (.3, .18, .26), 'Avorio', .03); M.box((0, .135, -.132), (.16, .05, .006), 'Screen', .004); M.box((0, .05, -.15), (.2, .03, .06), 'Grafite', .008); M.lathe((0, .18, .02), [(.05, 0), (.11, .09), (.105, .09), (.045, .01)], 'Grafite', 22)
        for i in range(6):
            a = i * 1.1; M.cyl((.05 * m.cos(a), .235 + .006 * i, .02 + .05 * m.sin(a)), (.05 * m.cos(a) + .01, .245 + .006 * i, .02 + .05 * m.sin(a)), .032, ('Rosso', 'Verde', 'Blue')[i % 3], n=14)
    for i, (x, z, n, c) in enumerate(((.58, -.12, 9, 'Rosso'), (.67, -.1, 6, 'Verde'), (.6, -.02, 11, 'Blue'), (.7, .0, 4, 'Ocra'), (.58, .1, 7, 'Avorio'))):
        for k in range(n):
            M.cyl((x + .002 * (k % 2), .918 + k * .013, z), (x + .002 * (k % 2), .93 + k * .013, z), .037, c if k % 4 else 'Avorio', n=16)
    M.cyl((-.78, .918, .24), (-.78, .935, .24), .08, 'Grafite', n=20); M.tube([(-.78, .93, .24), (-.82, 1.2, .28), (-.74, 1.38, .2), (-.66, 1.36, .12)], .012, 'Grafite', 7); M.lathe((-.64, 1.27, .1), [(.1, 0), (.06, .07), (.03, .1)], 'Grafite', 20); M.ball((-.64, 1.275, .1), .04, 'Bulb', 10, 7)
    M.solid((0, .46, 0), (1.9, .92, .84)); return M


# ---------------------------------------------------------------- per riempire gli angoli, ognuno al posto suo
@prop
def PareteAttrezzi():
    """Officina: pannello forato con le sagome degli attrezzi, mensola di barattoli, neon sopra."""
    M = Mesh('PareteAttrezzi'); M.box((0, 1.65, 0), (2.4, 1.3, .05), 'Petrolio', .012); bezel(M, (-1.22, .98, 1.22, 2.32), (-1.17, 1.03, 1.17, 2.27), -.045, .02, 'Grafite', .03, .02); z = -.05
    for i in range(5):                                       # chiavi a scalare
        x, L = -1.0 + i * .12, .46 - i * .05; M.box((x, 2.1 - L / 2, z), (.026, L, .016), 'Steel', .004); M.cyl((x, 2.1, z - .01), (x, 2.1, z + .01), .038, 'Steel', n=6); M.tube([(x + .036 * m.cos(a), 2.1 - L - .03 + .036 * m.sin(a), z) for a in np.linspace(-1, 4.1, 11)], .011, 'Steel', 6)
    M.cyl((-.2, 1.62, z), (-.2, 2.08, z), .017, 'WoodPale', n=9); M.box((-.2, 2.1, z), (.2, .075, .06), 'Grafite', .012)
    M.box((.08, 1.95, z), (.34, .15, .012), 'Steel', .004); M.box((-.13 + .08, 1.97, z), (.1, .14, .035), 'Ocra', .02)
    for i, c in enumerate(('Rosso', 'Ocra', 'Verde', 'Blue')):
        x = .42 + i * .1; M.cyl((x, 1.95, z), (x, 2.12, z), .022, c, n=10); M.cyl((x, 1.72, z), (x, 1.95, z), .007, 'Steel', n=6)
    M.tube([(.92 + .14 * m.cos(a), 1.93 + .14 * m.sin(a), z - .012 * (i % 3)) for i, a in enumerate(np.linspace(0, TAU * 3, 46))], .016, 'Rosso', 6)
    for s in (-1, 1):
        M.tube([(-.55 + s * .02, 1.5, z), (-.55 + s * .07, 1.35, z), (-.55 + s * .04, 1.2, z)], .016, 'Rosso', 7); M.box((-.55 + s * .018, 1.56, z), (.025, .1, .025), 'Steel', .006)
    M.box((.35, 1.28, -.11), (1.4, .03, .2), 'WoodPale', .006)
    for i in range(7):
        M.lathe((-.24 + i * .2, 1.295, -.11), [(.062, 0), (.065, .01), (.065, .13), (.06, .14)], ('Rosso', 'Steel', 'Ocra', 'Grafite', 'Blue', 'Steel', 'Verde')[i], 16); M.cyl((-.24 + i * .2, 1.435, -.11), (-.24 + i * .2, 1.445, -.11), .058, 'Steel', n=16)
    M.box((0, 2.42, -.08), (1.5, .06, .14), 'Grafite', .012); M.cyl((-.7, 2.39, -.1), (.7, 2.39, -.1), .02, 'Bulb', n=8); return M


@prop
def ScaffaleGomme():
    """Officina: rastrelliera con due file di gomme in piedi e una di cerchi."""
    M = Mesh('ScaffaleGomme')
    for x in (-1.05, 0, 1.05):
        for z in (-.24, .24):
            M.box((x, 1.0, z), (.05, 2.0, .05), 'Ocra', .008)
    for y in (.16, .92, 1.66):
        for z in (-.16, .16):
            M.cyl((-1.05, y, z), (1.05, y, z), .024, 'Ocra', n=9)
    r = random.Random(5)
    for k, y in enumerate((.16, .92)):
        for i in range(7):
            x = -.9 + i * .3
            if r.random() < .12:
                continue
            cy = y + .31; prof = [(.19, -.085), (.27, -.1), (.315, -.08), (.325, 0), (.315, .08), (.27, .1), (.19, .085), (.17, 0)]; n = 26; M.add([(x + h, cy + q * m.cos(j * TAU / n), q * m.sin(j * TAU / n)) for q, h in prof for j in range(n)], [(a * n + j, a * n + (j + 1) % n, ((a + 1) % 8) * n + (j + 1) % n, ((a + 1) % 8) * n + j) for a in range(8) for j in range(n)], 'Rubber', True)
    for i in range(5):
        x = -.84 + i * .42; c = ('Chrome', 'OroLiscio', 'Steel')[i % 3]; M.cyl((x, 1.91, -.11), (x, 1.91, .11), .2, 'Steel', n=24); M.cyl((x, 1.91, -.12), (x, 1.91, -.11), .165, 'Black', n=24)
        for q in range(5):
            a = q * TAU / 5 + i; M.cyl((x, 1.91, -.125), (x + .17 * m.cos(a), 1.91 + .17 * m.sin(a), -.12), .018, c, n=6)
        M.cyl((x, 1.91, -.145), (x, 1.91, -.12), .035, c, n=12)
    M.solid((0, 1, 0), (2.15, 2, .6)); return M


@prop
def PaloBarbiere():
    """L'insegna del mestiere: cilindro di vetro con le strisce a spirale, cappucci cromati, luce sopra."""
    M = Mesh('PaloBarbiere'); M.box((0, 1.85, .2), (.1, .9, .04), 'Chrome', .01)
    for y in (1.5, 2.2):
        M.cyl((0, y, .2), (0, y, .02), .018, 'Chrome', n=9)
    n, k = 30, 22; tone = ('White', 'Rosso', 'White', 'Blue')
    for c in range(4):
        v, f = [], []
        for j in range(k + 1):
            for i in range(n // 4 + 1):
                a = (i + c * n / 4) * TAU / n + j * .32; v.append((.105 * m.cos(a), 1.48 + j * .74 / k, .105 * m.sin(a)))
        w = n // 4 + 1 if False else len(v) // (k + 1)
        M.sheet([v[j * w:(j + 1) * w] for j in range(k + 1)], tone[c]); M.sheet([v[j * w:(j + 1) * w] for j in range(k + 1)], tone[c], flip=True)
    for y, s in ((1.48, -1), (2.22, 1)):
        M.lathe((0, y if s > 0 else y - .12, 0), [(.125, 0), (.14, .03), (.14, .09), (.1, .12)] if s > 0 else [(.06, 0), (.13, .04), (.14, .09), (.125, .12)], 'Chrome', 24)
    M.ball((0, 2.43, 0), .12, 'Bulb', 18, 12); M.ball((0, 1.34, 0), .04, 'Chrome', 12, 8); return M


@prop
def SpecchieraPalestra():
    """Palestra: parete di specchi alta due metri con la sbarra, corrimano e zoccolo."""
    M = Mesh('SpecchieraPalestra')
    for i in range(3):
        x = -1.3 + i * 1.3; M.box((x, 1.3, 0), (1.28, 2.1, .03), 'AcciaioLiscio', .006); bezel(M, (x - .645, .245, x + .645, 2.355), (x - .615, .275, x + .615, 2.325), -.028, .01, 'Grafite', .012, .01)
    M.box((0, 2.42, -.04), (3.9, .07, .1), 'Grafite', .015); M.cyl((-1.9, 2.37, -.07), (1.9, 2.37, -.07), .018, 'Bulb', n=7); M.box((0, .15, -.01), (3.9, .2, .05), 'Rosso', .01)
    for s in (-1.7, 0, 1.7):
        M.cyl((s, 1.0, 0), (s, 1.0, -.2), .016, 'Steel', n=8)
    M.cyl((-1.85, 1.0, -.2), (1.85, 1.0, -.2), .024, 'WoodPale', n=12); return M


@prop
def Tappetini():
    """Palestra: due materassini stesi, palla grande, tappetini arrotolati nella cesta, elastici."""
    M = Mesh('Tappetini')
    for i, c in enumerate(('Turchese', 'Rosso')):
        M.prism(rounded(-1.0 + i * .8, -.92, -.3 + i * .8, .92, .05, 4), 0, .035, c)
        for z in (-.7, .7):
            M.box((-.65 + i * .8, .037, z), (.62, .006, .03), 'Avorio')
    M.ball((.82, .32, -.5), .32, 'Blue', 28, 18)
    for a in np.linspace(-1.1, 1.1, 6):
        M.tube([(.82 + .322 * m.cos(a) * m.cos(b), .32 + .322 * m.sin(a), -.5 + .322 * m.cos(a) * m.sin(b)) for b in np.linspace(0, TAU, 27)], .005, 'Petrolio', 5)
    M.lathe((.8, 0, .55), [(.2, 0), (.24, .02), (.27, .4), (.25, .4), (.22, .03)], 'Wicker', 22)
    for i, c in enumerate(('Verde', 'Ocra', 'Ciliegia', 'Turchese')):
        a = i * TAU / 4; M.cyl((.8 + .1 * m.cos(a), .04, .55 + .1 * m.sin(a)), (.8 + .14 * m.cos(a), .74, .55 + .14 * m.sin(a)), .06, c, n=14)
    M.solid((.82, .3, -.5), (.55, .6, .55)); M.solid((.8, .3, .55), (.5, .6, .5)); return M


@prop
def PedanaAuto():
    """Auto Sprint: pedana bassa con l'anello luminoso sotto l'auto in vetrina."""
    M = Mesh('PedanaAuto'); M.lathe((0, 0, 0), [(2.62, 0), (2.62, .02), (2.56, .035), (.01, .036)], 'Grafite', 56); M.tube([(2.6 * m.cos(a), .028, 2.6 * m.sin(a)) for a in np.linspace(0, TAU, 65)], .018, 'NeonCyan', 6)
    for i in range(24):
        a, b = i * TAU / 24, (i + 1) * TAU / 24; q = [(r * m.cos(t), r * m.sin(t)) for r, t in ((2.2, a), (2.42, a), (2.42, b), (2.2, b))]; M.prism(q, .0365, .039, 'Avorio' if i % 2 else 'Black')
    return M


@prop
def Bilancia():
    """La bilancia pesapersone della farmacia: pedana, colonna smaltata, quadrante tondo."""
    M = Mesh('Bilancia'); M.prism(rounded(-.24, -.34, .24, .24, .05, 5), 0, .09, 'Grafite'); M.prism(rounded(-.2, -.3, .2, .08, .04, 5), .09, .1, 'Rubber')
    for i in range(6):
        M.box((0, .103, -.25 + i * .06), (.34, .008, .02), 'Black', .002)
    M.loft([[(x, y, z + .17) for x, z in rounded(-w, -d, w, d, .03, 3)] for y, w, d in ((.09, .11, .08), (.3, .075, .055), (1.1, .065, .05), (1.25, .09, .06))], 'Avorio'); M.box((0, .7, .112), (.05, .7, .01), 'Verde', .003)
    M.cyl((0, 1.5, .11), (0, 1.5, .24), .27, 'Avorio', n=40); M.tube([(.255 * m.cos(a), 1.5 + .255 * m.sin(a), .1) for a in np.linspace(0, TAU, 41)], .022, 'Chrome', 8); M.cyl((0, 1.5, .108), (0, 1.5, .102), .235, 'White', n=40)
    for i in range(24):
        a = i * TAU / 24; L = .035 if i % 6 == 0 else .02; M.box((.21 * m.sin(a), 1.5 + .21 * m.cos(a), .099), (.008, L, .005), 'Rosso' if i % 6 == 0 else 'Grafite', .001, tilt=(0, -m.degrees(a)))
    M.cyl((0, 1.5, .097), (.1, 1.63, .097), .007, 'Rosso', .003, 6); M.cyl((0, 1.5, .1), (0, 1.5, .09), .022, 'Chrome', n=14); M.box((0, 1.28, .08), (.09, .05, .04), 'Chrome', .01); M.box((0, 1.285, .057), (.03, .006, .004), 'Black')
    for x, y in ((0, .03), (0, -.03)):
        M.box((0, 1.4, .1), (.09 if x == 0 and y > 0 else .03, .03 if y > 0 else .09, .006), 'NeonGreen', .002)
    M.solid((0, .8, 0), (.5, 1.6, .6)); return M


@prop
def ValigettaVuota():
    """Una sola, aperta e vuota: serve alla bottega e alla barra degli oggetti."""
    M = Mesh('ValigettaVuota')
    M.loft([[(u, h, v) for u, v in rounded(-.2 + e, -.16 + e, .2 - e, .16 - e, .03, 4)] for h, e in ((0, .012), (.012, 0), (.07, 0))], 'AcciaioLiscio'); M.box((0, .067, 0), (.37, .012, .29), 'Velluto', .004)
    M.box((0, .2, .2), (.4, .3, .05), 'AcciaioLiscio', .02, tilt=(-16, 0)); M.box((0, .2, .168), (.35, .25, .012), 'Velluto', .004, tilt=(-16, 0)); M.tube([(-.05, .04, -.16), (-.045, .04, -.2), (.045, .04, -.2), (.05, .04, -.16)], .01, 'Black', 7)
    for s in (-1, 1):
        M.box((s * .12, .05, -.163), (.035, .035, .012), 'Ottone', .004)
    return M
