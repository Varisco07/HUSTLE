"""I giardinetti dietro le case: barbecue, tavoli, sdraio, amaca, dondolo, braciere, gazebo, siepi, staccionate, nani. Il davanti guarda -z."""
import math as m
import random
import numpy as np
from props import prop, Mesh
from kit import TAU


@prop
def Barbecue():
    """Bollitore rosso su tre gambe, coperchio appoggiato di lato, salsicce vere e il tavolino degli attrezzi."""
    M = Mesh('Barbecue')
    for k in range(3):
        a = k * TAU / 3 + .5; M.tube([(.2 * m.cos(a), .72, .2 * m.sin(a)), (.42 * m.cos(a), .02, .42 * m.sin(a))], .022, 'Steel', 8)
    M.lathe((0, .2, 0), [(.0, 0), (.3, .0), (.3, .02), (.0, .02)], 'Steel', 20)
    M.lathe((0, .62, 0), [(.0, 0), (.16, .02), (.32, .12), (.4, .28), (.41, .3), (.37, .3), (.3, .15), (.0, .08)], 'Corallo', 32)
    M.lathe((0, .8, 0), [(.0, 0), (.34, 0), (.34, .02), (.0, .03)], 'Black', 24)
    r = random.Random(3)
    for i in range(16):
        a, q = r.uniform(0, TAU), .3 * r.random() ** .5; M.ball((q * m.cos(a), .83, q * m.sin(a)), .035, 'NeonRed' if i % 3 == 0 else 'StoneDark', 7, 5)
    for i in range(11):
        x = -.34 + i * .068; w = m.sqrt(max(0, .37 ** 2 - x * x)); M.cyl((x, .915, -w), (x, .915, w), .006, 'Steel', n=5)
    for x, z, a in ((-.15, -.1, 20), (-.02, .05, 35), (.12, -.12, 10), (.02, -.22, 60)):
        q = m.radians(a); d = (.09 * m.cos(q), .09 * m.sin(q)); M.tube([(x - d[0], .945, z - d[1]), (x, .955, z), (x + d[0], .945, z + d[1])], .026, 'Rust', 8)
    with M.at(.2, .94, .14, 15):
        M.box((0, .02, 0), (.17, .035, .13), 'Caffe', .015)
    with M.at(-.43, .78, .16, 0):   # coperchio agganciato al bordo
        M.lathe((0, 0, 0), [(.0, .2), (.18, .17), (.3, .07), (.33, 0), (.31, 0), (.16, .14), (.0, .17)], 'Corallo', 26) if False else None
    M.lathe((-.62, .36, .1), [(.0, .2), (.2, .17), (.35, .07), (.4, 0), (.38, 0), (.18, .14), (.0, .17)], 'Corallo', 30); M.cyl((-.62, .36, .1), (-.62, .0, .1), .2, 'Noce', n=14); M.tube([(-.68, .55, .1), (-.66, .62, .1), (-.58, .62, .1), (-.56, .55, .1)], .014, 'Noce', 6)
    M.box((.86, .78, .05), (.72, .05, .5), 'Noce', .015)
    for x in (.56, 1.16):
        for z in (-.14, .24):
            M.box((x, .38, z), (.05, .76, .05), 'Noce', .01)
    M.box((.86, .3, .05), (.66, .03, .44), 'Noce', .01)
    M.lathe((.72, .805, .1), [(.0, 0), (.13, .01), (.15, .03), (.0, .02)], 'Crema', 20)
    for x in (.68, .76):
        M.tube([(x, .85, .04), (x + .01, .86, .1), (x, .85, .17)], .022, 'Rust', 7)
    for x, c in ((.98, 'Rosso'), (1.07, 'Ocra')):
        M.lathe((x, .805, .16), [(.0, 0), (.032, 0), (.034, .12), (.012, .16), (.008, .2), (.0, .2)], c, 12)
    M.tube([(1.02, .815, -.12), (.84, .815, -.1)], .01, 'Steel', 6); M.box((.8, .815, -.095), (.1, .012, .07), 'Steel', .004)
    M.box((.62, .38, .05), (.24, .14, .3), 'Crema', .03)   # sacco della carbonella
    M.solid((0, .5, .05), (.95, 1.0, .9)); M.solid((.86, .4, .05), (.75, .82, .55)); return M


@prop
def TavoloPicnic():
    """Tavolo di legno con le panche, tovaglia a quadri, brocca e piatti."""
    M = Mesh('TavoloPicnic')
    for i in range(6):
        M.box((0, .74, -.36 + i * .145), (1.9, .045, .135), 'WoodPale', .01)
    for s in (-1, 1):
        for j in (-.075, .075):
            M.box((0, .44, s * .78 + j), (1.9, .045, .14), 'WoodPale', .01)
        for e in (-1, 1):
            M.tube([(s * .7, .0, e * .74), (s * .7, .72, e * .2)], .04, 'Noce', 6)
        M.box((s * .7, .4, 0), (.07, .08, 1.75), 'Noce', .01); M.box((s * .7, .69, 0), (.07, .07, .8), 'Noce', .01)
    n = 9
    for i in range(n):
        for j in range(7):
            M.box((-.56 + i * .14, .768, -.42 + j * .14), (.14, .008, .14), 'Corallo' if (i + j) % 2 else 'Crema')
    for i in range(n):
        for s in (-1, 1):
            M.box((-.56 + i * .14, .68, s * .492), (.14, .17, .008), 'Crema' if i % 2 else 'Corallo')
    for x, z in ((-.35, -.22), (.35, -.22), (-.35, .22), (.35, .22)):
        M.lathe((x, .774, z), [(.0, .005), (.08, .005), (.12, .02), (.122, .026), (.0, .014)], 'White', 22); M.lathe((x + .17, .774, z), [(.0, 0), (.03, 0), (.036, .1), (.032, .1), (.026, .01)], 'VetroChiaro', 12)
    M.lathe((0, .774, 0), [(.0, 0), (.07, 0), (.085, .09), (.055, .2), (.062, .25), (.055, .25), (.045, .2), (.0, .02)], 'VetroAcqua', 20); M.cyl((0, .79, 0), (0, .9, 0), .066, 'Citrus', .072, 16)
    M.ball((-.1, .82, .02), .045, 'Tomato', 12, 8); M.ball((-.16, .815, -.06), .042, 'Apple', 12, 8)
    M.solid((0, .38, 0), (1.9, .76, 1.8)); return M


@prop
def Sdraio():
    """Sdraio di tela a righe col telaio di legno."""
    M = Mesh('Sdraio')
    for s in (-1, 1):
        M.tube([(s * .32, .02, .62), (s * .32, .34, -.42)], .022, 'Noce', 7); M.tube([(s * .29, .02, -.5), (s * .29, .98, .5)], .022, 'Noce', 7)
        M.box((s * .34, .5, .0), (.05, .035, .5), 'Noce', .01)
    for z, y in ((.62, .02), (-.5, .02), (.5, .98), (-.42, .34)):
        M.cyl((-.32, y, z), (.32, y, z), .018, 'Noce', n=8)
    pts = [(-.41, .35), (-.25, .25), (-.05, .24), (.12, .36), (.28, .6), (.42, .84), (.49, .97)]
    for i in range(6):
        x0, x1 = -.27 + i * .09, -.27 + (i + 1) * .09; g = [[(x, y, z) for z, y in pts] for x in (x0, x1)]; c = 'Crema' if i % 2 else 'Turchese'; M.sheet(g, c, True); M.sheet(g, c, True, True)
    M.solid((0, .3, .05), (.72, .6, 1.15)); return M


@prop
def Amaca():
    """Amaca fra due pali storti, con le frange e un cuscino."""
    M = Mesh('Amaca')
    for s in (-1, 1):
        M.tube([(s * 1.75, 0, 0), (s * 1.95, 1.0, 0), (s * 2.05, 2.0, 0)], .07, 'Bark', 10); M.ball((s * 2.05, 2.02, 0), .085, 'Noce', 12, 8)
        for k in range(7):
            M.tube([(s * 1.98, 1.55, 0), (s * 1.15, .78 + .02 * abs(k - 3), (k - 3) * .13)], .006, 'Crema', 4)
    n = 17; W = np.linspace(-.46, .46, 9); g = []
    for i in range(n):
        t = -1 + 2 * i / (n - 1); g.append([(t * 1.18, .5 + .34 * t * t + .55 * w * w * (1 - .3 * t * t), w * (1 - .12 * t * t)) for w in W])
    for j in range(8):
        h = [[row[j], row[j + 1]] for row in g]; c = ('Corallo', 'Crema', 'Ocra', 'Crema')[j % 4]; M.sheet(h, c, True); M.sheet(h, c, True, True)
    for i in range(0, n, 1):
        for w in (0, -1):
            x, y, z = g[i][w]; M.tube([(x, y, z), (x, y - .13, z * 1.04)], .008, 'Crema', 4)
    M.ball((-.82, .82, 0), (.16, .09, .26), 'Turchese', 16, 10)
    for s in (-1, 1):
        M.solid((s * 1.95, 1, 0), (.25, 2, .25))
    M.solid((0, .4, 0), (2.3, .8, .8)); return M


@prop
def Dondolo():
    """Dondolo da giardino a tre posti col tettuccio a onde."""
    M = Mesh('Dondolo')
    for s in (-1, 1):
        for z in (-.55, .55):
            M.tube([(s * 1.05, 0, z), (s * 1.0, 1.95, 0)], .03, 'Petrolio', 8)
        M.cyl((s * 1.07, .03, -.62), (s * 1.07, .03, .62), .03, 'Petrolio', n=8)
        for z in (-.2, .28):
            M.cyl((s * .84, .62, z), (s * .9, 1.93, 0), .01, 'Steel', n=5)
    M.cyl((-1.03, 1.95, 0), (1.03, 1.95, 0), .032, 'Petrolio', n=8)
    M.box((0, .46, 0), (1.72, .05, .58), 'Petrolio', .02); M.box((0, .74, .33), (1.72, .5, .05), 'Petrolio', .02, tilt=(-12, 0))
    for i in range(3):
        M.soft((-.56 + i * .56, .54, -.01), (.54, .13, .54), 'Crema' if i % 2 else 'Corallo', .4, 20, 10); M.soft((-.56 + i * .56, .8, .28), (.54, .46, .13), 'Crema' if i % 2 else 'Corallo', .4, 20, 10)
    T = np.linspace(-1.2, 1.2, 13)
    for k in range(12):
        a, b = T[k], T[k + 1]; c = 'Crema' if k % 2 else 'Corallo'; g = [[(x, y, z) for z, y in ((-.8, 1.9), (-.4, 2.08), (0, 2.14), (.4, 2.08), (.8, 1.9))] for x in (a, b)]; M.sheet(g, c, True); M.sheet(g, c, True, True)
        for z in (-.8, .8):
            M.prism([(a, 1.9), ((a + b) / 2, 1.76), (b, 1.9)], z - .006, z + .006, c, 'z')
    for s in (-1, 1):
        M.cyl((s * 1.0, 2.0, -.75), (s * 1.0, 2.0, .75), .02, 'Petrolio', n=7)
    M.solid((0, .5, .1), (1.9, 1.0, .9))
    for s in (-1, 1):
        M.solid((s * 1.05, 1, 0), (.1, 2, 1.1))
    return M


@prop
def Braciere():
    """Fuoco in un cerchio di pietre, con tre ceppi per sedersi e la pila di legna."""
    M = Mesh('Braciere'); r = random.Random(9); M.lathe((0, .005, 0), [(.0, .0), (1.5, .0), (1.46, .012), (.0, .014)], 'Path', 34)
    for i in range(13):
        a = i * TAU / 13; M.ball((.5 * m.cos(a), .1, .5 * m.sin(a)), (.13, .11 + .03 * r.random(), .12), 'Stone' if i % 3 else 'StoneDark', 10, 7, .1, i)
    M.lathe((0, .03, 0), [(.0, .03), (.4, .0)], 'Black', 18)
    for i in range(5):
        a = i * TAU / 5; M.tube([(.34 * m.cos(a), .07, .34 * m.sin(a)), (.03 * m.cos(a + .5), .4, .03 * m.sin(a + .5))], .038, 'Bark', 7)
    for i, (h, q, c) in enumerate(((.62, .15, 'Orange'), (.46, .1, 'Yellow'), (.5, .09, 'Orange'), (.42, .08, 'NeonRed'))):
        a = i * 2.1; x, z = (.09 * m.cos(a), .09 * m.sin(a)) if i else (0, 0); M.lathe((x, .12, z), [(.02, 0), (q, .1), (q * .8, .2), (q * .35, h * .75), (.0, h)], c, 12)
    for k in range(3):
        a = k * TAU / 3 + .9; x, z = 1.2 * m.cos(a), 1.2 * m.sin(a); M.cyl((x, 0, z), (x, .42, z), .21, 'Bark', .2, 16); M.cyl((x, .42, z), (x, .435, z), .185, 'WoodPale', n=16); M.solid((x, .21, z), (.4, .44, .4))
    for i, (x, y) in enumerate(((-.16, .08), (0, .08), (.16, .08), (-.08, .21), (.08, .21), (0, .34))):
        M.cyl((1.75 + x, y, -.25), (1.75 + x, y, .25), .07, 'Bark', n=10)
        for s in (-.252, .252):
            M.cyl((1.75 + x, y, s), (1.75 + x, y, s + (.004 if s > 0 else -.004)), .058, 'WoodPale', n=10)
    M.solid((0, .15, 0), (1.05, .36, 1.05)); M.solid((1.75, .2, 0), (.5, .42, .55)); return M


@prop
def Gazebo():
    """Gazebo esagonale di legno bianco, tetto verde, tavolino e due poltroncine."""
    M = Mesh('Gazebo'); n = 6; R = 1.9; P = [(R * m.cos(k * TAU / n + TAU / 12), R * m.sin(k * TAU / n + TAU / 12)) for k in range(n)]
    M.prism([(1.1 * x, 1.1 * z) for x, z in P], .0, .12, 'WoodPale')
    for k, (x, z) in enumerate(P):
        M.box((x, 1.3, z), (.11, 2.4, .11), 'Crema', .015); M.ball((x, 2.52, z), .08, 'Crema', 10, 7); M.solid((x, 1.3, z), (.16, 2.5, .16))
        a, b = P[k], P[(k + 1) % n]; M.tube([(a[0], 2.42, a[1]), (b[0], 2.42, b[1])], .05, 'Crema', 6)
        for s, (p, q) in ((1, (a, b)), (-1, (b, a))):
            M.tube([(p[0], 2.0, p[1]), (p[0] + (q[0] - p[0]) * .24, 2.36, p[1] + (q[1] - p[1]) * .24)], .025, 'Crema', 5)
        if k not in (4, 1):   # due passaggi, davanti e dietro
            for y in (.35, .85):
                M.tube([(a[0], y, a[1]), (b[0], y, b[1])], .03, 'Crema', 5)
            for t in (.2, .4, .6, .8):
                X, Z = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t; M.cyl((X, .35, Z), (X, .85, Z), .016, 'Crema', n=6)
            with M.at((a[0] + b[0]) / 2, 0, (a[1] + b[1]) / 2, m.degrees(m.atan2(b[0] - a[0], b[1] - a[1]))):
                M.solid((0, .5, 0), (.1, .9, R))
        v = [(1.24 * a[0], 2.44, 1.24 * a[1]), (1.24 * b[0], 2.44, 1.24 * b[1]), (.1 * b[0], 3.35, .1 * b[1]), (.1 * a[0], 3.35, .1 * a[1])]
        M.add(v, [(0, 1, 2, 3)], 'Turchese' if k % 2 else 'Petrolio', False, orient=False); M.add(v, [(3, 2, 1, 0)], 'WoodPale', False, orient=False)
    M.ball((0, 3.42, 0), .13, 'Ottone', 14, 10); M.cyl((0, 3.5, 0), (0, 3.78, 0), .02, 'Ottone', n=7)
    M.cyl((0, .12, 0), (0, .78, 0), .04, 'Crema', n=10); M.lathe((0, .78, 0), [(.0, 0), (.46, 0), (.47, .03), (.0, .035)], 'Crema', 28); M.lathe((0, .815, 0), [(.05, 0), (.07, .1), (.05, .14), (.0, .14)], 'Turchese', 14)
    for i in range(6):
        a = i * TAU / 6; M.ball((.05 * m.cos(a), 1.0 + .02 * (i % 2), .05 * m.sin(a)), .04, ('Pink', 'Yellow', 'White')[i % 3], 9, 6)
    for s in (-1, 1):
        with M.at(0, .12, s * .88, 0 if s > 0 else 180):
            M.lathe((0, .42, 0), [(.0, 0), (.25, 0), (.26, .05), (.0, .06)], 'Corallo', 22)
            for k in range(4):
                a = k * TAU / 4 + .78; M.tube([(.2 * m.cos(a), .42, .2 * m.sin(a)), (.24 * m.cos(a), 0, .24 * m.sin(a))], .016, 'Crema', 6)
            M.tube([(.24 * m.cos(a), .46 + .36 * m.sin(a * 1.0) ** .5 if 0 < a < m.pi else .46, .24 * m.sin(a)) for a in np.linspace(0, m.pi, 13)], .018, 'Crema', 6)
    M.solid((0, .5, 0), (.9, 1.0, .9)); return M


@prop
def Siepe():
    """Siepe potata, quattro metri, con qualche fiore e il muretto basso."""
    M = Mesh('Siepe'); r = random.Random(4); M.box((0, .09, 0), (4.2, .18, .62), 'Stone', .03)
    M.soft((0, .68, 0), (4.1, 1.06, .56), 'Leaf2', .2, 46, 22)
    for i in range(46):
        x, y, s = r.uniform(-1.95, 1.95), r.uniform(.3, 1.14), r.choice((-1, 1)); M.ball((x, y, s * .25), (.15, .12, .07), 'Leaf0' if i % 3 else 'Leaf1', 8, 5, .2, i)
    for i in range(20):
        x, y, s = r.uniform(-1.9, 1.9), r.uniform(.45, 1.12), r.choice((-1, 1)); M.ball((x, y, s * .315), (.045, .045, .03), ('Pink', 'White', 'Pink', 'Yellow')[i % 4], 8, 5)
    M.solid((0, .6, 0), (4.2, 1.2, .6)); return M


@prop
def Staccionata():
    """Staccionata bianca a punta, quattro metri."""
    M = Mesh('Staccionata')
    for y in (.3, .74):
        M.box((0, y, .03), (4.1, .07, .035), 'Crema', .008)
    for i in range(20):
        x = -1.95 + i * .205; h = .98 + .05 * m.cos(i * 1.3); M.prism([(x - .055, .04), (x + .055, .04), (x + .055, h - .08), (x, h), (x - .055, h - .08)], -.018, .012, 'White', 'z')
    for x in (-2.05, 0, 2.05):
        M.box((x, .55, .05), (.09, 1.1, .09), 'Crema', .01); M.ball((x, 1.14, .05), .06, 'Crema', 10, 7)
    M.solid((0, .6, .02), (4.2, 1.2, .16)); return M


@prop
def Nano():
    """Nano da giardino, con la faccia di chi ha visto passare tutti: in mano tiene tre bicchieri."""
    M = Mesh('Nano'); M.lathe((0, 0, 0), [(.0, 0), (.2, 0), (.21, .05), (.0, .06)], 'Stone', 20)
    for s in (-1, 1):
        M.ball((s * .07, .1, -.05), (.065, .05, .1), 'Noce', 10, 7)
    M.lathe((0, .1, 0), [(.0, 0), (.13, .0), (.17, .1), (.16, .24), (.1, .36), (.0, .38)], 'Turchese', 22); M.tube([(.165 * m.cos(a), .24, .165 * m.sin(a)) for a in np.linspace(0, TAU, 25)], .018, 'Noce', 6); M.box((0, .24, -.172), (.05, .05, .02), 'Ottone', .005)
    M.ball((0, .53, 0), (.11, .11, .105), 'Peach', 18, 12); M.ball((0, .53, -.11), (.035, .03, .035), 'Corallo', 10, 7)
    for s in (-1, 1):
        M.ball((s * .042, .565, -.092), (.02, .024, .014), 'White', 9, 6); M.ball((s * .042, .562, -.104), (.009, .012, .006), 'Black', 7, 5); M.tube([(s * .018, .592, -.103), (s * .066, .6, -.09)], .01, 'White', 5)
    M.lathe((0, .28, -.05), [(.0, 0), (.06, .06), (.11, .16), (.115, .24), (.0, .26)], 'White', 16); M.lathe((0, .6, 0), [(.125, 0), (.13, .03), (.09, .14), (.05, .28), (.015, .42), (.0, .44)], 'Rosso', 20)
    for s in (-1, 1):
        M.tube([(s * .15, .4, 0), (s * .2, .3, -.06), (s * .11, .27, -.16)], .035, 'Turchese', 8); M.ball((s * .1, .27, -.17), .035, 'Peach', 9, 6)
    for i, x in enumerate((-.06, .0, .06)):
        M.lathe((x, .29 + .0 * i, -.19), [(.0, .07), (.02, .07), (.028, 0), (.022, 0), (.0, .06)], 'Rosso', 10)
    M.solid((0, .35, 0), (.36, .7, .36)); return M


@prop
def LuciGiardino():
    """Filo di lampadine fra tre pali di legno, a triangolo sopra il tavolo."""
    M = Mesh('LuciGiardino'); P = [(-2.6, 1.7), (2.6, 1.7), (0, -2.3)]
    for x, z in P:
        M.cyl((x, 0, z), (x, 2.75, z), .05, 'Noce', .038, 9); M.lathe((x, 0, z), [(.17, 0), (.17, .22), (.13, .24), (.0, .24)], 'Corallo', 14); M.ball((x, 2.77, z), .055, 'Ottone', 10, 7); M.solid((x, 1.3, z), (.3, 2.6, .3))
    for a, b in zip(P, P[1:] + P[:1]):
        L = m.dist(a, b); n = int(L / .46); pts = [(a[0] + (b[0] - a[0]) * i / n, 2.7 - .42 * (1 - (2 * i / n - 1) ** 2), a[1] + (b[1] - a[1]) * i / n) for i in range(n + 1)]; M.tube(pts, .008, 'Black', 4)
        for i, (x, y, z) in enumerate(pts[1:-1]):
            M.cyl((x, y - .055, z), (x, y, z), .014, 'Black', n=6); M.ball((x, y - .09, z), (.04, .05, .04), 'Bulb', 10, 7)
    return M


@prop
def Vialetto():
    """Lastre irregolari posate nell'erba, cinque metri."""
    M = Mesh('Vialetto'); r = random.Random(6)
    for i in range(9):
        z = -2.3 + i * .575; x = .16 * m.sin(i * 1.4); n = 7; a0 = r.uniform(0, TAU); M.prism([(x + (.3 + .05 * r.random()) * m.cos(a0 + k * TAU / n), z + .235 * m.sin(a0 + k * TAU / n)) for k in range(n)], .0, .03, 'Stone' if i % 3 else 'StoneDark')
    return M
