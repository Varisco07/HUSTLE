"""Un pezzo diverso a ogni angolo: monumenti, insegne e cose lasciate li', uno solo per tipo. Il davanti guarda -z."""
import math as m, random
import numpy as np
from props import prop, Mesh
from kit import TAU, rounded


def disc(M, y, r, h, mat, edge, n=36, x=0, z=0):
    """Fiche: disco con dodici tacche sul bordo e cerchio chiaro sopra."""
    M.lathe((x, y, z), [(.001, 0), (r - .02, 0), (r, .02), (r, h - .02), (r - .02, h), (.001, h)], mat, n)
    for i in range(6):
        a = i * TAU / 6
        with M.at(x, y, z, m.degrees(a)):
            M.box((0, h / 2, -r + .015), (r * .34, h * .98, .06), edge, .008)
            M.box((0, h + .001, -r * .84), (r * .3, .012, r * .26), edge)
    M.lathe((x, y + h, z), [(r * .6, 0), (r * .6, .01), (r * .66, .01), (r * .66, 0)], edge, n)


@prop
def Bancomat():
    """Sportello del conto comune: colonna verde con tettuccio, schermo acceso, tastiera e fessura."""
    M = Mesh('Bancomat')
    M.box((0, .06, 0), (1.0, .12, .8), 'StoneDark', .02); M.box((0, 1.05, .06), (.82, 1.9, .56), 'Green', .05)
    M.box((0, 1.05, -.235), (.68, 1.7, .06), 'Cream', .03); M.box((0, 1.42, -.265), (.5, .36, .04), 'Black', .02); M.box((0, 1.42, -.288), (.44, .3, .01), 'NeonGreen')
    M.box((0, 1.0, -.36), (.56, .05, .24), 'Steel', .012, tilt=(-14, 0))
    for i in range(12):
        M.box((-.12 + i % 3 * .08, 1.045 - (i // 3) * .012, -.29 - (i // 3) * .05), (.055, .022, .036), 'White' if i != 11 else 'Yellow', .006)
    M.box((.19, 1.05, -.33), (.09, .02, .12), 'Black', .004); M.box((0, .78, -.27), (.36, .05, .03), 'Black', .008); M.box((0, .62, -.265), (.4, .012, .02), 'Gold')
    M.prism([(-.62, 2.0), (.62, 2.0), (.62, 2.1), (-.62, 2.1)], -.52, .38, 'Green', 'z'); M.box((0, 2.26, -.1), (1.1, .32, .3), 'Green', .05); M.text('BANCA', (0, 2.26, -.262), .22, 'White', .02)
    M.box((0, 1.98, -.36), (.7, .03, .08), 'Bulb', .01)
    for s in (-1, 1):
        M.box((s * .36, .5, -.27), (.05, .5, .02), 'Gold', .008)
    M.solid((0, 1.1, .04), (.95, 2.2, .7)); return M


@prop
def Racchetta():
    M = Mesh('Racchetta')
    M.cyl((0, .085, -.008), (0, .085, .008), .078, 'Red', n=28); M.cyl((0, .085, -.0045), (0, .085, .0045), .081, 'WoodPale', n=28)
    M.box((0, -.03, 0), (.028, .1, .024), 'Wood', .007); M.box((0, .012, 0), (.05, .03, .012), 'WoodPale', .005); return M


@prop
def Pallina():
    M = Mesh('Pallina'); M.ball((0, 0, 0), .024, 'Orange', 16, 12); return M


@prop
def Pallone():
    """Pallone di cuoio, centro nell'origine: dodici pentagoni neri."""
    M = Mesh('Pallone'); M.ball((0, 0, 0), .125, 'White', 26, 18); g = (1 + 5 ** .5) / 2
    for a in (-1, 1):
        for b in (-g, g):
            for v in ((0, a, b), (a, b, 0), (b, 0, a)):
                n = np.array(v, float); n /= np.linalg.norm(n); u = np.cross(n, (.3, .8, .5)); u /= np.linalg.norm(u); w = np.cross(n, u)
                p = [n * .119 + (u * m.cos(k * TAU / 5) + w * m.sin(k * TAU / 5)) * .046 for k in range(5)]; p = [q / np.linalg.norm(q) * .1262 for q in p]
                M.add([tuple(n * .1268)] + [tuple(q) for q in p], [(0, 1 + k, 1 + (k + 1) % 5) for k in range(5)], 'Black', True)
    return M


@prop
def Direzione():
    """Scrivania del manager: registro, lampada verde, cassetta dei gettoni e poltroncina. Chi siede sta a +z e guarda -z."""
    M = Mesh('Direzione'); M.box((0, .74, 0), (1.6, .06, .72), 'WoodDark', .02); M.box((0, .772, 0), (1.3, .008, .5), 'Green'); M.box((0, .4, -.3), (1.5, .66, .04), 'Wood', .012)
    for s in (-1, 1):
        M.box((s * .6, .37, 0), (.34, .7, .62), 'Wood', .02); [M.box((s * .6, .2 + k * .22, .315), (.28, .18, .02), 'WoodDark', .008) for k in range(3)]; [M.ball((s * .6, .2 + k * .22, .335), .016, 'Ottone', 8, 6) for k in range(3)]
    # computer: schermo coi grafici verso chi siede, tastiera e topo
    M.box((.02, .79, -.2), (.26, .02, .18), 'Black', .006); M.box((.02, .88, -.2), (.05, .18, .04), 'Black', .006); M.box((.02, 1.13, -.2), (.62, .38, .035), 'Black', .012); M.box((.02, 1.13, -.18), (.57, .33, .006), 'Screen')
    for i, h in enumerate((.08, .12, .1, .17, .21, .26)):
        M.box((-.2 + i * .08, .99 + h / 2, -.175), (.045, h, .004), 'NeonGreen' if i > 2 else 'NeonCyan')
    M.box((.02, .788, .02), (.4, .016, .14), 'Steel', .005); M.box((.3, .79, .03), (.06, .022, .09), 'Black', .008)
    M.lathe((-.58, .77, -.12), [(.09, 0), (.09, .02), (.018, .04), (.018, .3)], 'Ottone', 16); M.soft((-.58, 1.1, -.12), (.34, .12, .16), 'Green', .6, 20, 10); M.box((-.58, 1.045, -.12), (.26, .012, .1), 'Bulb', .004)
    M.box((-.3, .79, .16), (.26, .02, .2), 'Cream', .006); M.box((.52, .83, -.1), (.3, .12, .2), 'Steel', .015); M.box((.52, .895, -.1), (.12, .02, .03), 'Ottone', .006)
    for i in range(7):
        M.cyl((.3 + .05 * (i % 2), .776 + .016 * (i // 2), -.2 + .06 * (i % 2)), (.3 + .05 * (i % 2), .79 + .016 * (i // 2), -.2 + .06 * (i % 2)), .028, 'Gold' if i % 3 else 'Red', n=14)
    M.box((0, .42, .66), (.5, .09, .48), 'FeltRed', .03); M.box((0, .78, .9), (.5, .62, .08), 'FeltRed', .03)
    for x in (-.2, .2):
        for z in (.46, .86):
            M.cyl((x, 0, z), (x, .4, z), .022, 'WoodDark', n=8)
    M.solid((0, .4, 0), (1.6, .8, .7)); return M


@prop
def Orologio():
    M = Mesh('Orologio')
    M.lathe((0, 0, 0), [(.36, 0), (.36, .12), (.28, .18), (.24, .5), (.14, .62), (.1, .8), (.085, 2.9), (.13, 3.0), (.09, 3.06), (.2, 3.2)], 'FrameGreen', 24)
    for q in (1.2, 2.4):
        M.lathe((0, q, 0), [(.1, 0), (.14, .03), (.1, .06)], 'Ottone', 20)
    M.box((0, 3.62, 0), (.86, .86, .86), 'FrameGreen', .08); M.lathe((0, 4.05, 0), [(.5, 0), (.34, .12), (.12, .24), (.05, .42), (.001, .5)], 'Ottone', 20)
    for k in range(4):
        with M.at(0, 3.62, 0, k * 90):
            M.cyl((0, 0, -.425), (0, 0, -.45), .36, 'Ottone', n=32); M.cyl((0, 0, -.45), (0, 0, -.458), .325, 'Cream', n=32)
            for i in range(12):
                a = i * TAU / 12; M.box((.27 * m.sin(a), .27 * m.cos(a), -.462), (.028 if i % 3 else .045, .05 if i % 3 else .045, .008), 'Black')
            M.cyl((0, 0, -.466), (.1, .1, -.466), .016, 'Black', n=6); M.cyl((0, 0, -.47), (-.06, .24, -.47), .011, 'Black', n=6); M.ball((0, 0, -.468), .025, 'Red', 8, 6)
    M.solid((0, 1.6, 0), (.6, 3.2, .6)); return M


@prop
def Fiches():
    M = Mesh('Fiches'); M.lathe((0, 0, 0), [(1.25, 0), (1.25, .2), (1.1, .28), (.001, .28)], 'StoneDark', 32); r = random.Random(4)
    for i, (a, b) in enumerate((('Red', 'Cream'), ('Black', 'Gold'), ('Teal', 'Cream'), ('Red', 'Cream'), ('Purple', 'Gold'), ('Green', 'Cream'), ('Red', 'Cream'))):
        disc(M, .28 + i * .235, .72, .23, a, b, x=r.uniform(-.06, .06), z=r.uniform(-.06, .06))
    with M.at(.84, .3, -.62, 20):
        for i in range(2):
            disc(M, i * .15, .42, .145, ('Teal', 'Black')[i], ('Cream', 'Gold')[i])
    M.solid((0, 1.0, 0), (1.9, 2, 1.9)); return M


@prop
def GattoFortuna():
    """Il gatto che saluta, alto due metri: il re delle vetrine cinesi, qui e' il santo patrono dei tavoli."""
    M = Mesh('GattoFortuna'); M.box((0, .2, 0), (1.7, .4, 1.4), 'FeltRed', .06); M.box((0, .41, 0), (1.5, .06, 1.2), 'Ottone', .02)
    M.soft((0, 1.1, .05), (1.2, 1.4, 1.0), 'Gold', .75, 30, 18); M.soft((0, 2.05, -.02), (1.16, .92, .92), 'Gold', .8, 30, 18)
    for s in (-1, 1):
        M.prism([(s * .22, 2.38), (s * .5, 2.32), (s * .46, 2.72)], -.1, .1, 'Gold', 'z', convex=True); M.prism([(s * .28, 2.4), (s * .44, 2.37), (s * .42, 2.6)], -.125, -.1, 'Red', 'z', convex=True)
        M.ball((s * .2, 2.1, -.43), (.1, .055, .05), 'Black', 14, 9); M.soft((s * .3, .56, -.44), (.42, .28, .42), 'Gold', .8, 18, 10)
        for k in range(3):
            M.cyl((s * .3, 1.94 - k * .07, -.43), (s * .66, 1.99 - k * .1, -.4), .009, 'Black', n=5)
    M.ball((0, 1.97, -.47), (.05, .035, .04), 'Red', 10, 7); M.tube([(-.1, 1.85, -.45), (-.04, 1.88, -.47), (0, 1.92, -.475), (.04, 1.88, -.47), (.1, 1.85, -.45)], .012, 'Black', 5)
    M.lathe((0, 1.62, -.0), [(.47, 0), (.5, .05), (.47, .1)], 'Red', 30); M.ball((0, 1.58, -.5), .1, 'Ottone', 14, 10)
    M.tube([(.52, 1.3, -.1), (.72, 1.75, -.16), (.7, 2.3, -.2)], .15, 'Gold', 14); M.ball((.7, 2.42, -.22), (.2, .2, .17), 'Gold', 16, 11)
    M.soft((-.28, 1.12, -.5), (.62, .86, .12), 'Cream', .7, 22, 10); M.text('$', (-.28, 1.1, -.575), .55, 'Red', .03); M.solid((0, 1.2, 0), (1.6, 2.4, 1.3)); return M


@prop
def Moka():
    """Caffettiera gigante davanti al bar: otto spicchi, manico nero, beccuccio."""
    M = Mesh('Moka'); f = lambda r, y: [(r * m.cos(i * TAU / 8 + TAU / 16), y, r * m.sin(i * TAU / 8 + TAU / 16)) for i in range(9)]
    M.lathe((0, 0, 0), [(1.0, 0), (1.0, .14), (.001, .14)], 'StoneDark', 30)
    M.loft([f(.001, .14), f(.8, .14), f(.82, .2), f(.56, 1.05), f(.6, 1.1)], 'Chrome', smooth=False); M.lathe((0, 1.08, 0), [(.6, 0), (.66, .04), (.66, .12), (.6, .16)], 'Steel', 32)
    M.loft([f(.55, 1.22), f(.72, 2.05), f(.75, 2.1), f(.7, 2.14), f(.001, 2.3)], 'Chrome', smooth=False); M.lathe((0, 2.26, 0), [(.05, 0), (.05, .06), (.13, .1), (.12, .22), (.001, .26)], 'Black', 18)
    M.tube([(.62, 1.92, 0), (1.1, 1.98, 0), (1.16, 1.7, 0), (1.02, 1.3, 0)], .075, 'Black', 10); M.prism([(-.66, 1.95), (-.98, 2.12), (-.7, 2.12)], -.12, .12, 'Chrome', 'z', convex=True)
    for i in range(3):
        a = i * 2.1; M.ball((.95 * m.cos(a + .6), .22, .95 * m.sin(a + .6)), (.13, .09, .09), 'WoodDark', 12, 8)
    M.solid((0, 1.1, 0), (1.5, 2.2, 1.5)); return M


@prop
def Guantone():
    M = Mesh('Guantone'); M.lathe((0, 0, 0), [(.95, 0), (.95, .16), (.7, .22), (.62, .9), (.74, 1.0), (.74, 1.1), (.001, 1.1)], 'Marble', 28); M.box((0, .56, -.66), (.7, .34, .03), 'Ottone', .01); M.text('K.O.', (0, .56, -.685), .22, 'Black', .01)
    M.lathe((0, 1.1, 0), [(.3, 0), (.32, .05), (.3, .42), (.34, .46)], 'White', 26); M.lathe((0, 1.24, 0), [(.315, 0), (.335, .04), (.315, .08)], 'Red', 26)
    M.soft((0, 1.96, 0), (1.05, 1.0, .82), 'Red', .8, 30, 18); M.soft((0, 2.2, -.24), (.92, .56, .62), 'Red', .8, 26, 14); M.soft((-.46, 1.86, -.2), (.4, .72, .42), 'Red', .8, 20, 12, tilt=0)
    M.tube([(-.25, 1.62, -.42), (0, 1.66, -.44), (.28, 1.62, -.4)], .02, 'White', 6); M.solid((0, 1.2, 0), (1.4, 2.4, 1.4)); return M


@prop
def Cartelli():
    """Il palo che sa dove andare: sette frecce, distanze inventate."""
    M = Mesh('Cartelli'); M.lathe((0, 0, 0), [(.4, 0), (.36, .14), (.12, .2)], 'Stone', 18); M.cyl((0, .1, 0), (0, 3.6, 0), .075, 'WoodDark', .06, 10); M.ball((0, 3.66, 0), .11, 'Red', 14, 10)
    for i, (t, c, a) in enumerate((('GROTTA 0,3', 'Teal', 12), ('PARIGI 900', 'Yellow', 200), ('MARE  QUASI', 'Blue', 95), ('ZIO  ?', 'Red', 320), ('ROYAL  ATTENTO', 'Purple', 150), ('LUNA 384.400', 'Cream', 35), ('CASA  BOH', 'Green', 260))):
        w = .3 + len(t) * .085
        with M.at(0, 3.35 - i * .31, 0, a):
            M.prism([(-.16, -.12), (w, -.12), (w + .18, 0), (w, .12), (-.16, .12)], -.115, -.085, c, 'z', convex=True); M.text(t, (w / 2 - .02, 0, -.12), .15, 'Black' if c in ('Yellow', 'Cream') else 'White', .008)
    M.solid((0, 1.6, 0), (.4, 3.2, .4)); return M


@prop
def Ancora():
    M = Mesh('Ancora'); M.box((0, .16, 0), (2.0, .32, 1.1), 'Stone', .05)
    with M.at(0, .3, 0):
        M.cyl((0, .15, 0), (0, 2.15, 0), .1, 'Iron', .08, 12); M.box((0, 1.75, 0), (1.1, .13, .13), 'WoodDark', .03); M.tube([(.19 * m.cos(a), 2.32 + .19 * m.sin(a), 0) for a in np.linspace(0, TAU, 21)], .035, 'Iron', 8)
        M.tube([(-.95, .95, 0), (-.82, .5, 0), (-.45, .16, 0), (0, .06, 0), (.45, .16, 0), (.82, .5, 0), (.95, .95, 0)], .1, 'Iron', 12)
        for s in (-1, 1):
            M.prism([(s * 1.16, .82), (s * .72, .82), (s * .97, 1.28)], -.05, .05, 'Iron', 'z', convex=True)
    M.solid((0, 1, 0), (2, 2.4, 1)); return M


@prop
def Vasca():
    """La vasca da bagno piena di fiori, con i piedini dorati."""
    M = Mesh('Vasca'); r = random.Random(12)
    f = lambda a, b, y: [(a * m.cos(t), y, b * m.sin(t)) for t in np.linspace(0, TAU, 33)]
    M.loft([f(.001, .001, .16), f(.55, .22, .16), f(.78, .34, .4), f(.86, .4, .7), f(.92, .45, .73), f(.86, .4, .74), f(.76, .32, .58), f(.001, .001, .58)], 'White')
    for x in (-.55, .55):
        for z in (-.24, .24):
            M.ball((x, .1, z), (.07, .1, .07), 'Ottone', 10, 8)
    M.tube([(.8, .74, 0), (.8, 1.05, 0), (.68, 1.1, 0), (.62, 1.0, 0)], .025, 'Ottone', 8)
    for i in range(46):
        a, q = i * 2.4, m.sqrt(i / 46) * .86; x, z = .76 * q * m.cos(a), .33 * q * m.sin(a); h = r.uniform(.85, 1.15) - .2 * q; M.cyl((x, .56, z), (x * 1.05, h, z * 1.1), .008, 'Stem', n=4); c = r.choice(('Pink', 'Yellow', 'Red', 'Lilac', 'White', 'Orange')); M.ball((x * 1.05, h, z * 1.1), (.055, .035, .055), c, 9, 6); M.ball((x * 1.05, h + .02, z * 1.1), .018, 'Yellow' if c != 'Yellow' else 'Orange', 6, 5)
        M.ball((x, .66, z), (.09, .07, .09), 'Greens', 7, 5, .2, i)
    M.solid((0, .45, 0), (1.8, .9, .9)); return M


@prop
def Edicoletta():
    """Edicola votiva di San Dado, patrono di chi deve recuperare."""
    M = Mesh('Edicoletta'); M.box((0, .5, 0), (.9, 1.0, .7), 'Stone', .04); M.box((0, 1.03, 0), (1.0, .08, .8), 'StoneDark', .02)
    M.box((0, 1.6, .28), (.8, 1.1, .1), 'Blue', .01); [M.box((s * .39, 1.6, 0), (.1, 1.1, .66), 'Cream', .02) for s in (-1, 1)]; M.prism([(-.56, 2.14), (.56, 2.14), (0, 2.6)], -.4, .4, 'RoofTile', 'z', convex=True); M.box((0, 2.12, 0), (.98, .08, .76), 'Cream', .02)
    with M.at(0, 1.42, .02, 35):
        M.box((0, 0, 0), (.36, .36, .36), 'White', .05)
        for x, y in ((-.09, .09), (.09, -.09), (0, 0)):
            M.ball((x, y, -.18), (.035, .035, .008), 'Black', 9, 6); M.ball((-.18, y, x), (.008, .035, .035), 'Black', 9, 6)
    M.tube([(.24 * m.cos(a), 1.82, .02 + .24 * m.sin(a)) for a in np.linspace(0, TAU, 25)], .016, 'Gold', 6)
    for x in (-.3, .3, -.2):
        M.cyl((x, 1.07, -.24), (x, 1.2, -.24), .028, 'Cream', n=9); M.ball((x, 1.235, -.24), (.014, .03, .014), 'Bulb', 7, 6)
    M.text('SAN DADO', (0, .62, -.355), .14, 'Ottone', .012); M.text('fa sei', (0, .44, -.355), .1, 'Ottone', .012); M.solid((0, 1.3, 0), (1, 2.6, .8)); return M


@prop
def Cannocchiale():
    M = Mesh('Cannocchiale'); M.lathe((0, 0, 0), [(.3, 0), (.28, .08), (.1, .14), (.08, 1.05), (.14, 1.1)], 'Blue', 20); M.box((0, 1.16, 0), (.2, .14, .16), 'Blue', .03)
    with M.at(0, 1.42, 0):
        M.soft((0, 0, .05), (.4, .34, .5), 'Chrome', .6, 22, 14)
        for s in (-1, 1):
            M.cyl((s * .095, .02, -.2), (s * .095, .02, -.34), .05, 'Black', .056, 14); M.cyl((s * .1, .02, .28), (s * .1, .02, .5), .085, 'Chrome', .095, 18); M.cyl((s * .1, .02, .5), (s * .1, .02, .505), .08, 'Glass', n=18)
    M.box((.13, 1.2, 0), (.04, .12, .1), 'Ottone', .01); M.box((0, .1, -.32), (.5, .16, .3), 'StoneDark', .02); M.solid((0, .85, 0), (.5, 1.7, .5)); return M


@prop
def Mascherone():
    """Fontanella col faccione: beve chi ha sete, fa una smorfia lui."""
    M = Mesh('Mascherone'); M.box((0, 1.0, .3), (1.5, 2.0, .3), 'Stone', .05); M.prism([(-.86, 2.0), (.86, 2.0), (.5, 2.34), (0, 2.5), (-.5, 2.34)], .1, .5, 'Stone', 'z', convex=True)
    M.soft((0, 1.42, .1), (.86, 1.0, .34), 'StoneDark', .75, 26, 16)
    for s in (-1, 1):
        M.ball((s * .17, 1.56, -.07), (.11, .075, .05), 'Cream', 12, 8); M.ball((s * .15, 1.55, -.115), .035, 'Black', 8, 6); M.tube([(s * .06, 1.68, -.08), (s * .17, 1.74, -.09), (s * .3, 1.66, -.03)], .035, 'Stone', 8); M.soft((s * .42, 1.5, .1), (.18, .34, .16), 'StoneDark', .8, 12, 8)
    M.ball((0, 1.4, -.12), (.085, .15, .1), 'StoneDark', 12, 9); M.ball((0, 1.16, -.06), (.13, .08, .05), 'Black', 12, 8); M.cyl((0, 1.16, -.04), (0, 1.15, -.2), .03, 'Ottone', n=9)
    M.tube([(0, 1.15, -.2), (0, 1.08, -.33), (0, .9, -.4), (0, .56, -.42)], .022, 'Water', 7)
    M.loft([[(q * m.cos(a), y, -.3 + q * .7 * m.sin(a)) for a in np.linspace(0, TAU, 29)] for q, y in ((.001, .05), (.4, .05), (.62, .5), (.68, .54), (.58, .54), (.4, .3), (.001, .3))], 'Marble'); M.cyl((0, .46, -.3), (0, .465, -.3), .5, 'Water', n=24); M.solid((0, 1.1, .1), (1.5, 2.2, 1.0)); return M


@prop
def PupazzoLatta():
    """Robot fatto col ferrovecchio: sta li' e giudica il parcheggio."""
    M = Mesh('PupazzoLatta')
    for s in (-1, 1):
        M.cyl((s * .24, 0, 0), (s * .24, .12, 0), .2, 'Rubber', n=20); M.cyl((s * .24, .1, 0), (s * .2, .82, 0), .07, 'Steel', n=10); M.tube([(s * .46, 1.5, 0), (s * .72, 1.3, -.04), (s * (.62 if s > 0 else .8), .98 if s < 0 else 1.75, -.12)], .055, 'Steel', 9); M.ball((s * (.62 if s > 0 else .8), .92 if s < 0 else 1.84, -.13), .1, 'Rust', 10, 8)
    M.cyl((0, .8, 0), (0, 1.62, 0), .36, 'Teal', n=26); [M.lathe((0, y, 0), [(.36, 0), (.38, .025), (.36, .05)], 'Rust', 26) for y in (.82, 1.18, 1.54)]; M.cyl((0, 1.2, -.355), (0, 1.2, -.385), .13, 'Cream', n=20); M.cyl((0, 1.2, -.39), (.06, 1.27, -.39), .01, 'Red', n=5)
    M.cyl((0, 1.6, 0), (0, 1.74, 0), .13, 'Steel', n=14); M.box((0, 1.92, 0), (.56, .42, .46), 'Yellow', .05); [M.cyl((s * .13, 1.96, -.23), (s * .13, 1.96, -.29), .075, 'Chrome', n=16) for s in (-1, 1)]; [M.cyl((s * .13, 1.96, -.29), (s * .13, 1.96, -.3), .05, 'Bulb', n=16) for s in (-1, 1)]
    M.lathe((0, 2.13, 0), [(.3, 0), (.001, .3)], 'Steel', 20); M.ball((0, 2.46, 0), .04, 'Red', 8, 6); M.solid((0, 1.1, 0), (.9, 2.2, .7)); return M


@prop
def Arnie():
    """Tre arnie colorate su una panca, e un apicoltore che non si vede mai."""
    M = Mesh('Arnie'); M.box((0, .3, 0), (2.5, .07, .7), 'Wood', .015)
    for x in (-1.1, 1.1):
        M.box((x, .14, 0), (.1, .28, .6), 'WoodDark', .015)
    for i, c in enumerate(('Yellow', 'Teal', 'Pink')):
        x = -.82 + i * .82
        for k in range(2 + i % 2):
            M.box((x, .48 + k * .3, 0), (.56, .28, .52), c if k % 2 == 0 else 'Cream', .015); M.box((x, .5 + k * .3, -.27), (.18, .03, .03), 'WoodDark', .006)
        M.box((x, .63 + (1 + i % 2) * .3 + .03, 0), (.64, .06, .6), 'Steel', .015); M.box((x, .38, -.28), (.3, .025, .02), 'Black')
    M.solid((0, .6, 0), (2.5, 1.2, .7)); return M


@prop
def Voliera():
    M = Mesh('Voliera'); n = 16; R = .95; M.lathe((0, 0, 0), [(1.05, 0), (1.05, .5), (.98, .56), (.001, .56)], 'Cream', 28)
    for i in range(n):
        a = i * TAU / n; M.tube([(R * m.cos(a) * k, y, R * m.sin(a) * k) for k, y in ((1, .5), (1, 1.9), (.86, 2.35), (.5, 2.7), (.05, 2.86))], .013, 'White', 5)
    for y in (1.0, 1.5, 1.9):
        M.tube([(R * m.cos(a), y, R * m.sin(a)) for a in np.linspace(0, TAU, 41)], .016, 'White', 5)
    M.ball((0, 2.92, 0), .09, 'Ottone', 12, 9); M.cyl((-.8, 1.3, 0), (.8, 1.25, .1), .025, 'Bark', n=7); M.cyl((-.3, 1.75, -.7), (.2, 1.7, .75), .025, 'Bark', n=7)
    for x, y, z, c in ((-.3, 1.4, .02, 'Yellow'), (.1, 1.38, .05, 'Teal'), (.42, 1.37, .07, 'Red'), (0, 1.84, 0, 'Lilac'), (-.12, 1.85, -.35, 'Orange')):
        M.ball((x, y, z), (.055, .07, .08), c, 12, 9); M.ball((x, y + .085, z - .035), .042, c, 10, 8); M.lathe((x, y + .082, z - .09), [(.001, 0), (.012, .006), (.001, .012)], 'Orange', 6); M.box((x, y - .02, z + .1), (.03, .012, .12), c, .004, tilt=(25, 0))
    M.solid((0, 1.3, 0), (1.9, 2.6, 1.9)); return M


@prop
def Carcassa():
    """Vecchia utilitaria senza motore: dal cofano escono i gerani."""
    M = Mesh('Carcassa'); r = random.Random(2)
    M.soft((0, .52, 0), (1.35, .56, 2.8), 'Blue', .45, 30, 14); M.soft((0, .92, .25), (1.2, .72, 1.6), 'Blue', .55, 28, 14); [M.box((s * .598, 1.0, .25), (.02, .28, .92), 'Pane', .008) for s in (-1, 1)]; [M.box((0, 1.0, .25 + s * .775), (.8, .28, .03), 'Pane', .01) for s in (-1, 1)]
    for x in (-.62, .62):
        for z in (-.88, .9):
            M.cyl((x * .82, .2, z), (x * 1.06, .2, z), .22, 'Steel', n=18); M.box((x, .09, z), (.3, .18, .26), 'Brick', .02)
    for s in (-1, 1):
        M.cyl((s * .45, .6, -1.34), (s * .45, .6, -1.43), .12, 'Chrome', n=18); M.ball((s * .45, .6, -1.42), (.095, .095, .03), 'Cream', 12, 8)
    M.box((0, .36, -1.4), (1.2, .08, .08), 'Chrome', .02); M.box((.4, .55, .5), (.6, .1, .3), 'Rust', .03)
    for i in range(34):
        a, q = i * 2.4, m.sqrt(i / 34); x, z = .5 * q * m.cos(a), -.95 + .38 * q * m.sin(a); y = .82 + .22 * (1 - q); M.ball((x, y, z), (.13, .11, .13), 'Greens' if i % 2 else 'Vine', 8, 6, .2, i); M.ball((x + r.uniform(-.06, .06), y + .11, z), .045, r.choice(('Red', 'Pink', 'White')), 8, 6)
    M.solid((0, .6, 0), (1.4, 1.2, 2.8)); return M


#: pezzo, punto della citta' attorno a cui cercargli posto, ingombro
CORNERS = (('Bancomat', 6.5, 14.8, 1.05, .85), ('Bancomat', -14, 74, 1.05, .85), ('Bancomat', 183, 17, 1.05, .85), ('Bancomat', 160, -31, 1.05, .85), ('Bancomat', 234, 30, 1.05, .85),
           ('Orologio', -38, 29, 1, 1), ('Fiches', 14, 72, 2.6, 2.6), ('GattoFortuna', 206, 80, 2, 1.7), ('Moka', 232, 33, 2.1, 2.1), ('Guantone', 28, 56, 2, 2), ('Cartelli', 48, 17, 2.2, 2.2),
           ('Ancora', 137, -30, 2.2, 1.3), ('Vasca', 40, 32, 2, 1.1), ('Edicoletta', -44, 40, 1.2, 1), ('Cannocchiale', 145, 40, .8, .9), ('Mascherone', 262, 40, 1.7, 1.4), ('PupazzoLatta', 185, -30, 1.2, 1))
