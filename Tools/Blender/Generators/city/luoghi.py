"""Luoghi grandi rifatti da capo: cinema, rotonda, skatepark, faro, pollaio, coltivazioni, pontile. Il davanti guarda -z."""
import math as m, random
import numpy as np
from props import prop, Mesh, leaf_, fruit_, tuft_
from kit import TAU, rounded, arch
from negozi import slab, bezel, plate
from wonders import ring_, bulbs


def disc(M, r, y0, y1):
    """Volume solido tondo: quattro scatole girate, cosi' non si entra mai nei bordi."""
    for q in (0, 45, 90, 135):
        with M.at(yaw=q):
            M.solid((0, (y0 + y1) / 2, 0), (2 * r * m.cos(m.pi / 8), y1 - y0, 2 * r * m.sin(m.pi / 8)))


def star(M, x, y, z, r, mat, deep=.12):
    M.prism([(x + (r if k % 2 == 0 else r * .42) * m.sin(k * m.pi / 5), y + (r if k % 2 == 0 else r * .42) * m.cos(k * m.pi / 5)) for k in range(10)], z - deep / 2, z + deep / 2, mat, 'z')


@prop
def FilaCinema():
    """Cinque poltroncine da cinema unite: ci si siede guardando verso -z."""
    M = Mesh('FilaCinema')
    for i in range(5):
        x = (i - 2) * .62
        M.soft((x, .43, -.04), (.57, .13, .48), 'FabricRed', .4, 14, 8); M.prism([(x + u * .25, .5 + v) for u, v in ((-1, 0), (1, 0), (1, .42), (.8, .54), (.4, .6), (-.4, .6), (-.8, .54), (-1, .42))], .2, .28, 'FabricRed', 'z'); M.box((x, .8, .295), (.46, .5, .02), 'Noce', .01)
    for i in range(6):
        x = (i - 2.5) * .62
        M.box((x, .62, -.02), (.06, .05, .46), 'Noce', .015); M.box((x, .3, .02), (.045, .6, .34), 'Iron', .01); M.box((x, .015, .02), (.09, .03, .44), 'Iron')
    M.solid((0, .3, .02), (3.12, .6, .5)); M.solid((0, .8, .25), (3.12, .7, .12)); return M


@prop
def CinemaStella():
    """Arena estiva: facciata con botteghino e cabina di proiezione, gradoni, palco con lo schermo, muro di cinta."""
    M = Mesh('CinemaStella'); r = random.Random(5)
    # gradoni: si scende dall'ingresso verso lo schermo
    M.box((0, .02, 1), (13.6, .04, 15.4), 'Paving')
    for z1, y in ((1.7, .18), (-1.3, .36), (-4.2, .54)):
        z0 = -7.1; M.box((0, y - .09, (z0 + z1) / 2), (13.5, .18, z1 - z0), 'Paving'); M.box((0, y - .03, z1 - .06), (13.5, .07, .14), 'Stone', .01); M.solid((0, y / 2, (z0 + z1) / 2), (13.5, y, z1 - z0))
        for s in (-1, 1):
            M.ball((s * 1.3, y - .09, z1 + .02), (.05, .05, .03), 'Bulb', 8, 5)
    for z0, z1, y in ((-7.1, -4.2, .55), (-4.2, -1.3, .37), (-1.3, 1.7, .19), (1.7, 5.4, .05)):
        M.box((0, y, (z0 + z1) / 2), (1.7, .015, z1 - z0 - .02), 'FabricRed')
    # muro di cinta con lesene e globi
    for s in (-1, 1):
        M.box((s * 6.85, 1.4, .8), (.26, 2.8, 15.6), 'Crema'); M.box((s * 6.85, .45, .8), (.32, .9, 15.6), 'Petrolio', .01); M.box((s * 6.85, 2.86, .8), (.44, .14, 15.8), 'Noce', .03); M.box((s * 6.85, .96, .8), (.36, .07, 15.6), 'Ocra', .01); M.solid((s * 6.85, 1.4, .8), (.4, 2.8, 15.8))
        for k in range(5):
            z = -5.6 + k * 3.2; M.box((s * 6.85, 1.5, z), (.5, 3.0, .5), 'Crema', .05); M.box((s * 6.85, 3.04, z), (.6, .1, .6), 'Noce', .02); M.cyl((s * 6.85, 3.08, z), (s * 6.85, 3.22, z), .09, 'Ottone', n=12); M.ball((s * 6.85, 3.4, z), .2, 'Bulb', 16, 12)
        # locandine dentro
        for k, (t, c) in enumerate((('IL BARONE', 'Vino'), ('TRE BICCHIERI', 'Turchese'), ('NOTTE AL ROYAL', 'Corallo'))):
            z = -4 + k * 3.2; w = s * 6.7
            with M.at(w, 1.8, z, 90 * s):
                M.box((0, 0, 0), (1.15, 1.5, .05), 'Ottone', .02); M.box((0, 0, -.03), (1.0, 1.35, .02), c); star(M, 0, .2, -.045, .32, 'Ocra', .02); M.text(t, (0, -.48, -.05), .13, 'Crema', .01)
    # facciata: due corpi stondati, passaggio in mezzo, cabina sopra
    for s in (-1, 1):
        x0, x1 = sorted((s * 1.7, s * 7.1)); P = rounded(x0, -9.0, x1, -7.0, .5, 7)
        M.prism(P, 0, 3.7, 'Crema'); M.prism(rounded(x0 - .04, -9.05, x1 + .04, -6.95, .52, 7), 0, .8, 'Petrolio'); M.prism(rounded(x0 - .05, -9.06, x1 + .05, -6.94, .52, 7), .8, .9, 'Ocra'); M.prism(rounded(x0 - .1, -9.1, x1 + .1, -6.9, .54, 7), 3.7, 3.86, 'Noce'); M.solid(((x0 + x1) / 2, 1.9, -8), (5.4, 3.8, 2.0))
        for x in (s * 5.9,):   # locandina grande in cornice
            M.box((x, 2.05, -9.03), (1.5, 2.0, .08), 'Ottone', .03); M.box((x, 2.05, -9.08), (1.32, 1.82, .02), 'Vino' if s > 0 else 'Petrolio')
            if s > 0:
                M.ball((x, 2.3, -9.09), (.42, .42, .015), 'Ocra', 24, 8); M.box((x, 2.52, -9.11), (.9, .05, .015), 'Black'); M.box((x, 2.68, -9.11), (.5, .3, .015), 'Black'); M.text('LO ZIO', (x, 1.65, -9.1), .3, 'Crema', .01); M.text('CHE VISSE DUE VOLTE', (x, 1.38, -9.1), .1, 'Crema', .01)
            else:
                star(M, x, 2.35, -9.095, .5, 'Corallo', .02); M.text('PROSSIMAMENTE', (x, 1.62, -9.1), .14, 'Crema', .01); M.text('IL REGISTRO', (x, 1.4, -9.1), .17, 'Ocra', .01)
    for x, t, tone in ((-3.4, 'BIGLIETTI', 'Corallo'), (3.4, 'POPCORN', 'Ocra')):
        M.box((x, 1.75, -9.02), (2.0, 1.5, .1), 'Noce', .05); M.box((x, 1.8, -9.075), (1.75, 1.2, .02), 'Window'); M.box((x, 1.08, -9.25), (2.2, .08, .5), 'Noce', .02); M.solid((x, .6, -9.2), (2.2, 1.1, .4))
        for i in range(9):   # tenda a strisce
            u = x - 1.12 + i * .25; g = [[(u + v, y, z) for v in (0, .25)] for y, z in ((2.85, -9.05), (2.66, -9.45), (2.5, -9.72), (2.34, -9.74))]; mt = tone if i % 2 else 'Crema'; M.sheet(g, mt); M.sheet(g, mt, flip=True)
        M.text(t, (x, 3.15, -9.03), .34, 'Vino', .04)
    M.box((-3.4, 1.35, -9.09), (.5, .12, .01), 'Black'); M.cyl((3.0, 1.12, -9.25), (3.0, 1.42, -9.25), .1, 'Corallo', r2=.13, n=14)
    for i in range(14):
        M.ball((3.0 + r.uniform(-.09, .09), 1.45 + r.uniform(0, .07), -9.25 + r.uniform(-.09, .09)), .035, 'White', 7, 5)
    # scalini del passaggio
    for i, y in enumerate((.18, .36, .54)):
        z0 = -8.9 + i * .4; M.box((0, y / 2, (z0 - 7.05) / 2), (3.4, y, -7.05 - z0), 'Paving'); M.box((0, y - .03, z0 + .05), (3.4, .07, .14), 'Stone', .01); M.solid((0, y / 2, (z0 - 7.05) / 2), (3.4, y, -7.05 - z0))
    # cabina di proiezione, scritta e stella
    M.prism(rounded(-4.2, -9.1, 4.2, -6.7, .7, 8), 3.4, 6.1, 'Corallo'); M.prism(rounded(-4.3, -9.2, 4.3, -6.6, .74, 8), 6.1, 6.28, 'Noce'); M.prism(rounded(-2.8, -8.9, 2.8, -6.9, .6, 8), 6.28, 6.9, 'Crema'); M.prism(rounded(-2.9, -9.0, 2.9, -6.8, .62, 8), 6.9, 7.02, 'Noce'); M.solid((0, 5.2, -7.9), (8.4, 3.4, 2.4))
    for k in range(3):
        M.prism(rounded(-4.24, -9.14, 4.24, -6.66, .72, 8), 3.62 + k * .13, 3.69 + k * .13, 'Ocra' if k % 2 else 'Crema')
    M.text('CINEMA', (0, 5.68, -9.14), .42, 'Crema', .05); M.text('STELLA', (0, 4.72, -9.16), 1.05, 'NeonGold', .08); star(M, 0, 7.75, -8.3, .85, 'NeonGold', .16); M.cyl((0, 7.0, -8.3), (0, 7.5, -8.3), .06, 'Ottone', n=10)
    # pensilina con le lampadine
    M.prism(rounded(-4.4, -10.7, 4.4, -8.9, .6, 8), 3.0, 3.42, 'Vino'); M.prism(rounded(-4.46, -10.76, 4.46, -8.9, .62, 8), 3.42, 3.5, 'Ottone'); M.prism(rounded(-4.46, -10.76, 4.46, -8.9, .62, 8), 2.94, 3.0, 'Ottone'); M.box((0, 3.21, -10.72), (6.6, .34, .04), 'White', .01); M.text('OGGI  ·  LO ZIO CHE VISSE DUE VOLTE', (0, 3.2, -10.75), .27, 'Vino', .02)
    for i in range(19):
        M.ball((-4.0 + i * .445, 2.93, -10.55), .055, 'Bulb', 8, 6)
    M.solid((0, 3.2, -9.9), (8.8, .5, 1.7))
    # finestrella del proiettore verso la platea
    M.box((0, 4.75, -6.68), (1.1, .7, .08), 'Noce', .04); M.box((0, 4.75, -6.63), (.86, .48, .04), 'Black'); M.cyl((0, 4.75, -6.66), (0, 4.75, -6.42), .15, 'Steel', n=18); M.ball((0, 4.75, -6.42), (.12, .12, .04), 'HeadLamp', 14, 8)
    # palco, boccascena a gradini, schermo
    M.prism(rounded(-6.3, 5.5, 6.3, 8.3, .5, 7), 0, .8, 'Noce'); M.prism(rounded(-6.4, 5.4, 6.4, 8.4, .54, 7), .8, .9, 'WoodPale'); M.solid((0, .45, 6.95), (12.8, .9, 3.1)); M.solid((0, 4.4, 7.95), (12.8, 7.2, 1.0))
    for i in range(13):
        M.ball((-5.4 + i * .9, .96, 5.62), (.1, .09, .08), 'Bulb', 9, 6)
    slab(M, -6.5, .9, 6.5, 8.1, 7.9, 8.5, 'Petrolio', 1.5, .05); bezel(M, (-6.1, 1.0, 6.1, 7.7), (-5.6, 1.4, 5.6, 7.2), 7.62, 7.95, 'Corallo', 1.3, 1.0); bezel(M, (-5.65, 1.35, 5.65, 7.25), (-5.2, 1.75, 5.2, 6.8), 7.72, 7.95, 'Crema', 1.05, .7); bezel(M, (-5.25, 1.7, 5.25, 6.85), (-5.0, 1.95, 5.0, 6.6), 7.8, 7.95, 'Ottone', .75, .5)
    M.box((0, 4.28, 7.88), (10.2, 4.8, .04), 'FabricDark'); M.ball((2.6, 5.4, 7.85), (.75, .75, .02), 'Bulb', 24, 8); x = -4.9
    while x < 4.4:
        w, h = r.uniform(.5, .95), r.uniform(.6, 1.9); w = min(w, 4.95 - x); M.box((x + w / 2, 1.95 + h / 2, 7.84), (w, h, .02), 'StoneDark'); x += w
    M.ball((-1.7, 4.0, 7.82), (.5, .62, .02), 'Crema', 18, 8); M.box((-1.7, 4.5, 7.8), (1.5, .1, .02), 'Black'); M.box((-1.7, 4.83, 7.8), (.86, .62, .02), 'Black'); M.prism([(-2.7, 1.95), (-.7, 1.95), (-1.05, 3.5), (-2.35, 3.5)], 7.79, 7.82, 'Black', 'z'); M.text('LO ZIO CHE VISSE DUE VOLTE', (0, 2.25, 7.77), .34, 'NeonGold', .012)
    for s in (-1, 1):   # tende raccolte e casse
        g = [[(s * (5.75 - u * (.55 + .5 * (1 - y_)) + .0), .92 + y_ * 6.0, 7.5 + .11 * m.sin(u * 22)) for u in np.linspace(0, 1, 15)] for y_ in (0, .25, .4, .7, 1)]; M.sheet(g, 'FabricRed', True); M.sheet(g, 'FabricRed', True, flip=True); M.tube([(s * 5.85, 3.3, 7.42), (s * 5.2, 3.2, 7.32), (s * 4.75, 3.3, 7.42)], .05, 'Ottone', 8)
        M.box((s * 5.6, 1.75, 6.3), (.7, 1.7, .6), 'Noce', .06); M.cyl((s * 5.6, 1.45, 6.0), (s * 5.6, 1.45, 5.97), .24, 'Black', n=20); M.cyl((s * 5.6, 2.1, 6.0), (s * 5.6, 2.1, 5.97), .15, 'Black', n=18)
    star(M, 0, 8.3, 7.86, .6, 'NeonGold', .2)
    for z in (-3.8, -.6, 2.6):   # lucine da muro a muro
        bulbs(M, (-6.85, 3.5, z), (6.85, 3.5, z), 15, .55)
    # aiuole ai lati dell'ingresso
    for s in (-1, 1):
        M.box((s * 5.9, .25, -9.5), (1.5, .5, .6), 'Noce', .04); M.solid((s * 5.9, .3, -9.5), (1.5, .6, .6))
        for i in range(5):
            M.ball((s * 5.9 - .55 + i * .27, .6, -9.5 + .06 * (i % 2)), (.2, .19, .2), 'Leaf1', 10, 7, .15, i); M.ball((s * 5.9 - .5 + i * .27, .76, -9.6), .06, ('Red', 'Yellow', 'Pink')[i % 3], 8, 6)
    return M


@prop
def Rotonda():
    """Padiglione della musica: pedana a raggi, otto colonne, cupola verde, batteria e microfono. Qui si balla."""
    M = Mesh('Rotonda')
    for q, y in ((5.3, .18), (4.98, .36), (4.66, .54)):
        M.lathe((0, 0, 0), [(q, y - .18), (q, y - .03), (q - .03, y), (.02, y)], 'Paving', 48); disc(M, q, 0, y)
    for k in range(16):   # pista a raggi
        a, b = k * TAU / 16, (k + 1) * TAU / 16; M.sheet([[(q * m.cos(t), .555, q * m.sin(t)) for t in np.linspace(a, b, 4)] for q in (.62, 3.6)], 'Corallo' if k % 2 else 'Crema', False, flip=True)
    M.tube(ring_(3.6, .55, 48), .025, 'Ottone', 6); M.lathe((0, .545, 0), [(.64, 0), (.64, .012), (.02, .02)], 'Petrolio', 32); M.prism([((.55 if i % 2 == 0 else .22) * m.sin(i * m.pi / 5), (.55 if i % 2 == 0 else .22) * m.cos(i * m.pi / 5)) for i in range(10)], .55, .575, 'Ocra')
    for k in range(8):
        a = (k + .5) * TAU / 8; x, z = 4.2 * m.cos(a), 4.2 * m.sin(a)
        M.lathe((x, .54, z), [(.24, 0), (.24, .3), (.2, .34), (.15, .4), (.13, 1.6), (.12, 2.9), (.17, 3.0), (.24, 3.12), (.24, 3.24)], 'Crema', 18); M.lathe((x, .54, z), [(.245, 0), (.245, .3)], 'Petrolio', 18); M.lathe((x, .88, z), [(.21, 0), (.21, .05)], 'Ottone', 18); M.lathe((x, 3.5, z), [(.17, 0), (.2, .05), (.17, .1)], 'Ottone', 18); M.solid((x, 2, z), (.4, 3, .4))
        b = a + TAU / 8
        if k not in (1, 5):   # ringhiera, aperta davanti e dietro
            q = [(4.2 * m.cos(t), 4.2 * m.sin(t)) for t in (a, b)]; p = lambda t, y: (q[0][0] + (q[1][0] - q[0][0]) * t, y, q[0][1] + (q[1][1] - q[0][1]) * t)
            M.tube([p(.05, 1.42), p(.95, 1.42)], .045, 'Noce', 8); M.tube([p(.05, .7), p(.95, .7)], .025, 'Iron', 6); c = p(.5, 1)
            for i in range(1, 12):
                M.cyl(p(i / 12, .7), p(i / 12, 1.4), .014, 'Iron', n=5)
            with M.at(c[0], 0, c[2], -m.degrees(m.atan2(q[1][1] - q[0][1], q[1][0] - q[0][0]))):
                M.solid((0, 1.0, 0), (3.1, .95, .12))
    # trave tonda, mantovana smerlata, cupola a spicchi, lanterna
    M.lathe((0, 3.78, 0), [(4.0, 0), (4.62, 0), (4.62, .34), (4.0, .34)], 'Crema', 48); M.lathe((0, 3.92, 0), [(4.65, 0), (4.65, .07)], 'Ottone', 48)
    for k in range(48):
        a, b = k * TAU / 48, (k + 1) * TAU / 48; c = [(4.72 * m.cos(t), 4.72 * m.sin(t)) for t in np.linspace(a, b, 5)]; mt = 'Corallo' if k % 2 else 'Crema'
        g = [[(x, 4.16, z) for x, z in c], [(x, 3.84 - .1 * m.sin(m.pi * i / 4), z) for i, (x, z) in enumerate(c)]]; M.sheet(g, mt, True); M.sheet(g, mt, True, flip=True)
        if k % 2 == 0:
            M.ball((4.72 * m.cos(a), 3.76, 4.72 * m.sin(a)), .055, 'Bulb', 8, 6)
    dome = [(4.95, 4.1), (4.7, 4.42), (4.1, 4.95), (3.2, 5.45), (2.1, 5.85), (1.0, 6.1), (.6, 6.16)]
    for k in range(16):
        a, b = k * TAU / 16, (k + 1) * TAU / 16; M.sheet([[(q * (1 + .012 * m.sin(m.pi * u)) * m.cos(a + (b - a) * u), y, q * (1 + .012 * m.sin(m.pi * u)) * m.sin(a + (b - a) * u)) for u in np.linspace(0, 1, 5)] for q, y in dome], 'Petrolio' if k % 2 else 'Turchese', True)
    M.lathe((0, 0, 0), [(4.9, 4.09), (3.9, 4.6), (2.6, 5.2), (.02, 5.6)][::-1], 'Crema', 40); M.lathe((0, 6.12, 0), [(.66, 0), (.66, .1), (.5, .12), (.5, .62), (.7, .66), (.4, .95), (.06, 1.15)], 'Crema', 24); M.lathe((0, 6.3, 0), [(.51, 0), (.51, .38)], 'Bulb', 24); star(M, 0, 7.65, 0, .42, 'NeonGold'); M.cyl((0, 7.2, 0), (0, 7.55, 0), .04, 'Ottone', n=8)
    M.cyl((0, 5.55, 0), (0, 4.6, 0), .02, 'Black', n=6); M.lathe((0, 4.2, 0), [(.02, .42), (.3, .34), (.42, .1), (.4, .08)], 'Corallo', 24); M.ball((0, 4.26, 0), .16, 'Bulb', 14, 10)
    for s, q in ((-1, 0), (1, 180)):
        with M.at(yaw=q):
            slab(M, -1.75, 4.02, 1.75, 4.78, -4.98, -4.84, 'Vino', .3); M.text('LA ROTONDA', (0, 4.4, -5.0), .44, 'NeonGold', .04)
    # l'orchestra ha lasciato gli strumenti
    with M.at(2.5, .54, 1.5, 150):
        M.cyl((0, .32, -.2), (0, .32, .2), .3, 'Corallo', n=26); M.cyl((0, .32, -.215), (0, .32, -.2), .3, 'Crema', n=26); M.lathe((-.34, .5, .32), [(.17, 0), (.17, .16), (.02, .165)], 'Corallo', 18); M.lathe((.36, .5, .32), [(.19, 0), (.19, .2), (.02, .205)], 'Corallo', 18)
        for x, z, h in ((-.62, 0, .95), (.66, .1, 1.1)):
            M.cyl((x, 0, z), (x, h, z), .015, 'Chrome', n=6); M.lathe((x, h, z), [(.24, 0), (.03, .03), (.02, .04)], 'Ottone', 22)
        for x, z in ((-.34, .32), (.36, .32)):
            M.cyl((x, 0, z), (x, .5, z), .03, 'Chrome', n=6)
        M.cyl((0, 0, .75), (0, .45, .75), .03, 'Chrome', n=8); M.lathe((0, .45, .75), [(.19, 0), (.2, .05), (.02, .08)], 'Black', 16); M.solid((0, .5, .2), (1.5, 1, 1.4))
    M.cyl((.6, .56, 1.7), (.6, 2.0, 1.7), .015, 'Chrome', n=8); M.lathe((.6, .54, 1.7), [(.17, 0), (.17, .02), (.03, .05)], 'Iron', 18); M.ball((.6, 2.05, 1.68), (.05, .07, .05), 'Steel', 12, 9)
    return M


@prop
def Skatepark():
    """Due rampe curve una di fronte all'altra, gobba in mezzo, corrimano e muro dipinto. Sulle rampe si sale davvero: la superficie e' la collisione."""
    M = Mesh('Skatepark'); M.box((0, .02, 0), (20, .04, 11), 'Asphalt')

    def ramp(poly, z0, z1, mt, side):
        """Profilo (x, y) steso lungo z; la pelle fa anche da collisione."""
        M.skin = True; M.prism(poly, z0, z1, side, 'z'); M.skin = False
        top = [p for p in poly if p[1] > .001 or p is poly[0]]
        g = [[(x, y + .012, z) for x, y in top] for z in (z0 + .01, z1 - .01)]; M.sheet(g, mt, True, flip=top[0][0] < top[-1][0]); M.sheet(g, mt, True, flip=top[0][0] > top[-1][0])
    for s, h, z0, z1, mt in ((1, 1.5, -3.6, 4.2, 'WoodPale'), (-1, 1.15, -3.6, 4.2, 'Ocra')):
        top_a = m.radians(56); q = h / (1 - m.cos(top_a)); run = q * m.sin(top_a); lip = 8.4; n = 14
        arc = [(s * (lip - run + q * m.sin(top_a * i / n)), .04 + q * (1 - m.cos(top_a * i / n))) for i in range(n + 1)]
        ramp(arc + [(s * 9.9, .04 + h), (s * 9.9, .0), (arc[0][0], .0)], z0, z1, mt, 'Noce'); M.cyl((s * lip, h + .05, z0), (s * lip, h + .05, z1), .04, 'Steel', n=10)
        for z in np.arange(z0 + .5, z1, 1.3):   # viti e giunti dei pannelli
            M.box((s * 9.92, h / 2, z), (.03, h - .1, .1), 'WoodDark')
        for y in (h + .55, h + 1.0):
            M.tube([(s * 9.8, y, z0 + .1), (s * 9.8, y, z1 - .1)], .03, 'Corallo', 8)
        for z in np.linspace(z0 + .1, z1 - .1, 5):
            M.cyl((s * 9.8, h, z), (s * 9.8, h + 1.0, z), .03, 'Corallo', n=7)
        M.solid((s * 9.85, h + .5, (z0 + z1) / 2), (.12, 1.1, z1 - z0))
    # gobba: salita, piano, discesa
    ramp([(-2.6, .04), (-1.0, .62), (1.0, .62), (2.6, .04), (2.6, 0), (-2.6, 0)], -1.7, 1.3, 'Turchese', 'Petrolio')
    for x in (-1.0, 1.0):
        M.cyl((x, .64, -1.7), (x, .64, 1.3), .025, 'Steel', n=8)
    # corrimano basso su cui si puo' atterrare
    M.box((0, .4, -3.7), (4.4, .07, .12), 'Steel', .02); M.solid((0, .2, -3.7), (4.4, .47, .16))
    for x in (-1.9, 0, 1.9):
        M.cyl((x, 0, -3.7), (x, .38, -3.7), .03, 'Steel', n=8)
    # muro dipinto, lungo il fondo
    with M.at(0, 0, 5.1):
        M.box((0, 1.25, 0), (14, 2.5, .3), 'Crema', .04); M.box((0, 2.56, 0), (14.2, .12, .44), 'Noce', .03); M.solid((0, 1.3, 0), (14.2, 2.6, .4))
        for q in (0, 180):
            with M.at(yaw=q):
                T = np.linspace(0, 1, 30); hill = lambda t, k: .35 + k * .32 + .7 * m.sin(t * 5 + .4) * (1 - .2 * k)
                for k, mt in enumerate(('Petrolio', 'Turchese', 'Ocra', 'Corallo')):
                    M.sheet([[(-6.95 + 13.9 * t, max(.05, min(2.45, .5 + hill(t, k + 1))), -.158 - k * .001) for t in T], [(-6.95 + 13.9 * t, max(.05, min(2.45, .5 + hill(t, k))), -.158 - k * .001) for t in T]], mt, False, flip=True)
                M.text('SALTA', (-1.6, 1.6, -.19), 1.35, 'Vino', .03); M.text('O SPOSTATI', (2.9, 1.2, -.19), .55, 'Petrolio', .03); star(M, 5.6, 1.75, -.18, .48, 'Vino', .02); star(M, -5.6, 1.75, -.18, .48, 'Petrolio', .02)
    for x in (-6.4, 6.4):   # panchette da cui guardare
        M.box((x, .42, -4.7), (2.0, .08, .45), 'Noce', .02); M.solid((x, .23, -4.7), (2, .46, .45))
        for q in (-.7, .7):
            M.box((x + q, .2, -4.7), (.1, .4, .38), 'Stone', .02)
    return M


def portal(M, z, w, h, y0, tone, deep=1.0):
    """Portone vero: vano di pietra che esce dal muro tondo, anta a doghe, oblo', maniglia, lampada, gradino."""
    M.prism(arch(0, y0, w + .62, h + .36, 12), z, z + deep, 'Stone', 'z'); M.prism(arch(0, y0, w + .3, h + .2, 12), z - .05, z, 'StoneDark', 'z'); M.prism(arch(0, y0, w, h, 12), z - .1, z - .04, tone, 'z')
    for i in range(1, 5):
        x = -w / 2 + w * i / 5; M.box((x, y0 + h * .4, z - .102), (.02, h * .78, .008), 'Fondo')
    for y in (.3, h * .62):
        M.box((-w * .16, y0 + y, z - .11), (w * .6, .09, .02), 'Iron', .008)
    M.cyl((0, y0 + h * .76, z - .125), (0, y0 + h * .76, z - .09), .17, 'Ottone', n=20); M.cyl((0, y0 + h * .76, z - .13), (0, y0 + h * .76, z - .12), .13, 'Window', n=20); M.ball((w * .36, y0 + h * .44, z - .15), .045, 'Ottone', 12, 8)
    M.tube([(0, y0 + h + .5, z + .05), (0, y0 + h + .62, z - .14), (0, y0 + h + .5, z - .24)], .02, 'Iron', 6); M.lathe((0, y0 + h + .3, z - .24), [(.13, 0), (.05, .15), (.02, .19)], 'Petrolio', 14); M.ball((0, y0 + h + .28, z - .24), .07, 'Bulb', 10, 8)
    M.solid((0, y0 + (h + .3) / 2, z + deep / 2 - .03), (w + .62, h + .3, deep + .12))


@prop
def Faro():
    M = Mesh('Faro')
    M.lathe((0, 0, 0), [(3.3, 0), (3.3, .16), (3.27, .18), (2.95, .18), (2.95, .34), (2.92, .36), (.02, .36)], 'Stone', 40); disc(M, 3.3, 0, .18); disc(M, 2.95, 0, .36)
    prof = [(2.05, .36), (1.9, 2.6), (1.78, 4.5), (1.66, 6.4), (1.55, 8.3), (1.45, 10.2), (1.36, 12)]
    for i in range(6):
        M.lathe((0, 0, 0), [prof[i], prof[i + 1]], 'White' if i % 2 else 'Red', 40)
    M.lathe((0, .36, 0), [(2.2, 0), (2.2, .18), (2.08, .24)], 'StoneDark', 40); disc(M, 2.2, .3, 12)
    M.lathe((0, 12, 0), [(1.4, 0), (2.1, .15), (2.1, .3), (1.1, .32)], 'Iron', 36); M.tube(ring_(2.02, 13.1, 34), .035, 'White', 6); M.tube(ring_(2.02, 12.7, 34), .025, 'White', 6)
    for i in range(16):
        a = i * TAU / 16; M.cyl((2.02 * m.cos(a), 12.3, 2.02 * m.sin(a)), (2.02 * m.cos(a), 13.1, 2.02 * m.sin(a)), .025, 'White', n=6)
    M.lathe((0, 12.3, 0), [(1.0, 0), (1.0, 1.7)], 'Pane', 24); M.lathe((0, 12.3, 0), [(.5, 0), (.4, .35), (.12, .4)], 'Iron', 18)
    for i in range(8):
        a = i * TAU / 8; M.cyl((1.0 * m.cos(a), 12.3, 1.0 * m.sin(a)), (1.0 * m.cos(a), 14, 1.0 * m.sin(a)), .035, 'Iron', n=6)
    M.lathe((0, 14, 0), [(1.3, 0), (1.15, .25), (.5, .9), (.08, 1.2), (.05, 2.1)], 'Red', 28)
    portal(M, -2.55, 1.2, 2.2, .36, 'Petrolio', .9)
    for i, y in enumerate((4.2, 6.9, 9.6)):
        q = float(np.interp(y, [p[1] for p in prof], [p[0] for p in prof]))   # finestre: cornice di pietra, vetro incassato, davanzale
        with M.at(yaw=(0, 130, 250)[i]):
            M.box((0, y, -q + .04), (.72, 1.06, .2), 'Stone', .05); M.box((0, y, -q - .05), (.5, .84, .06), 'Window', .02); M.box((0, y, -q - .085), (.04, .84, .03), 'WoodDark'); M.box((0, y + .06, -q - .085), (.5, .04, .03), 'WoodDark'); M.box((0, y - .56, -q - .04), (.84, .09, .3), 'Stone', .03)
    return M


@prop
def LampadaFaro():
    """La lanterna che gira in cima al faro: due lenti opposte. Origine al centro della lampada."""
    M = Mesh('LampadaFaro'); M.cyl((0, -.4, 0), (0, .4, 0), .16, 'Iron', n=14)
    for s in (-1, 1):
        for q, w in ((.36, .0), (.27, .05), (.17, .09)):
            M.cyl((0, 0, s * (.2 + w)), (0, 0, s * (.26 + w)), q, 'HeadLamp', n=24)
        M.tube([(.38 * m.cos(a), .38 * m.sin(a), s * .24) for a in np.linspace(0, TAU, 25)], .025, 'Ottone', 6)
    return M


@prop
def RaggioFaro():
    """Il fascio di luce del faro, due lame opposte lungo z. Solo di notte."""
    M = Mesh('RaggioFaro'); n = 16
    for s in (-1, 1):
        rg = lambda d, q: [(q * m.cos(i * TAU / n), q * .7 * m.sin(i * TAU / n) - d * .05, s * d) for i in range(n + 1)]
        for f in (False, True):
            M.sheet([rg(.5, .34), rg(28, 2.8)], 'Beam', True, flip=f)
    return M


@prop
def Windmill():
    M = Mesh('Windmill')
    M.lathe((0, 0, 0), [(3.0, 0), (3.0, .16), (2.97, .18), (.02, .18)], 'Stone', 36); disc(M, 3.0, 0, .18)
    M.lathe((0, .18, 0), [(2.62, 0), (2.6, .7), (2.5, .76)], 'Stone', 32); M.lathe((0, 0, 0), [(2.55, .3), (2.5, .9), (1.78, 7.5), (1.88, 7.8)], 'Wall9', 32); disc(M, 2.62, .1, 7.5)
    M.lathe((0, 7.8, 0), [(2.05, 0), (1.95, .12), (1.6, 1.0), (.7, 1.9), (.05, 2.1)], 'RoofTile', 28); M.lathe((0, 7.62, 0), [(1.95, 0), (2.1, .06), (2.1, .16), (1.9, .2)], 'Noce', 28)
    portal(M, -3.0, 1.2, 2.1, .18, 'FrameBlue', .9)
    for y, a in ((3.9, 0), (5.9, 0), (3.2, 95), (5.0, 200), (3.6, 268)):
        q = float(np.interp(y, (.9, 7.5), (2.5, 1.78)))
        with M.at(yaw=a):
            M.box((0, y, -q + .06), (.86, 1.1, .3), 'Stone', .04); M.box((0, y, -q - .08), (.6, .84, .06), 'Window', .02); M.box((0, y, -q - .115), (.05, .84, .03), 'FrameBlue'); M.box((0, y, -q - .115), (.6, .05, .03), 'FrameBlue'); M.box((0, y - .58, -q - .06), (1.0, .1, .34), 'Stone', .02)
    M.cyl((0, 8.15, -1.0), (0, 8.15, -2.55), .16, 'WoodDark', n=12); return M


@prop
def PaleMulino():
    """Le quattro pale del mulino, telaio e tela. Origine sul mozzo: girano attorno a z."""
    M = Mesh('PaleMulino'); M.cyl((0, 0, -.22), (0, 0, .2), .26, 'WoodDark', n=16); M.ball((0, 0, -.24), (.2, .2, .1), 'Ottone', 14, 8)
    for i in range(4):
        a = m.radians(20 + i * 90); c, s = m.cos(a), m.sin(a); P = lambda u, v, z=0.: (u * c - v * s, u * s + v * c, z)
        M.cyl(P(0, 0), P(5.2, 0), .075, 'Noce', .045, 8); M.cyl(P(1.0, 1.0, .1), P(5.1, 1.0, .1), .03, 'Noce', n=6)
        for k in range(9):
            M.cyl(P(1.0 + k * .51, 0), P(1.0 + k * .51, 1.0, .1), .022, 'Noce', n=5)
        g = [[P(1.05 + 4.0 * u, .06 + .9 * v, .1 * v - .03 + .06 * m.sin(m.pi * v) * m.sin(m.pi * u)) for u in np.linspace(0, 1, 9)] for v in np.linspace(0, 1, 5)]
        M.sheet(g, 'FabricCream', True); M.sheet(g, 'FabricCream', True, flip=True)
        q = [[P(3.4 + .5 * u, .06 + .9 * v, .1 * v - .045 + .06 * m.sin(m.pi * v)) for u in (0, 1)] for v in np.linspace(0, 1, 5)]; M.sheet(q, 'Corallo', True); M.sheet(q, 'Corallo', True, flip=True)
    return M


# ---------------------------------------------------------------- molo
@prop
def PierHead():
    """Attacco del pontile alla banchina: pedana larga che entra sul lastricato, lamiera d'invito, due bitte. Si unisce al pontile a z=0, la terra e' a -z."""
    M = Mesh('PierHead')
    for i in range(7):
        M.box((0, .1, -.25 - i * .5), (4.2, .08, .46), 'WoodPale' if i % 3 else 'Wood', .01)
    M.box((0, 0, -1.75), (4.1, .14, 3.4), 'WoodDark'); M.add([(-2.05, .14, -3.5), (2.05, .14, -3.5), (2.05, -.1, -4.0), (-2.05, -.1, -4.0), (-2.05, -.1, -3.5), (2.05, -.1, -3.5)], [(0, 1, 2, 3), (0, 3, 4), (1, 5, 2), (3, 2, 5, 4), (0, 4, 5, 1)], 'Steel')
    for s in (-1, 1):
        M.lathe((s * 1.8, .14, -.5), [(.17, 0), (.13, .06), (.1, .3), (.17, .36), (.17, .42), (.02, .46)], 'Iron', 16); M.cyl((s * 1.8, -1.2, -.2), (s * 1.8, .1, -.2), .1, 'WoodDark', n=9); M.solid((s * 1.8, .35, -.5), (.34, .5, .34))
        M.cyl((s * 1.95, -.1, -3.2), (s * 1.95, 2.6, -3.2), .05, 'Petrolio', n=10); M.lathe((s * 1.95, 2.55, -3.2), [(.05, 0), (.13, .06), (.13, .26), (.18, .28), (.02, .42)], 'Petrolio', 14); M.lathe((s * 1.95, 2.62, -3.2), [(.135, 0), (.135, .18)], 'Bulb', 14); M.solid((s * 1.95, 1.2, -3.2), (.2, 2.6, .2))
    M.box((-1.95, 1.75, -3.27), (.9, .3, .05), 'Crema', .02); M.text('MOLO', (-1.95, 1.75, -3.31), .2, 'Petrolio', .01)
    M.solid((0, 0, -1.75), (4.2, .28, 3.5)); M.solid((0, -.05, -3.7), (4.2, .24, .5)); return M


@prop
def Warehouse():
    """Magazzino all'ingrosso del porto: lamiera ondulata, portoni scorrevoli, finestre alte, pensilina."""
    M = Mesh('Warehouse'); M.box((0, .25, 5), (14.3, .5, 10.3), 'Stone', .03)
    def wall(p0, p1, y0, y1, mat):   # lamiera ondulata
        L = m.dist(p0, p1); n = int(L / .16); u = ((p1[0] - p0[0]) / L, (p1[1] - p0[1]) / L); o = (u[1], -u[0])
        pts = [(p0[0] + u[0] * L * i / n + o[0] * .035 * (i % 2), p0[1] + u[1] * L * i / n + o[1] * .035 * (i % 2)) for i in range(n + 1)]
        M.sheet([[(x, y, z) for x, z in pts] for y in (y0, y1)], mat, False); M.sheet([[(x, y, z) for x, z in pts] for y in (y0, y1)], mat, False, flip=True)
    for a, b in (((-7, 0), (7, 0)), ((7, 0), (7, 10)), ((7, 10), (-7, 10)), ((-7, 10), (-7, 0))):
        wall(a, b, .5, 1.5, 'Petrolio'); wall(a, b, 1.5, 6.0, 'Crema')
    M.prism([(-7.4, 5.9), (0, 8.2), (7.4, 5.9), (7.4, 6.12), (0, 8.42), (-7.4, 6.12)], -.6, 10.5, 'Rust', 'z'); M.prism([(-7, 6), (0, 8.18), (7, 6)], .02, 9.98, 'Crema', 'z')
    for z in (0, 10):
        s = -1 if z == 0 else 1; M.cyl((0, 7.1, z), (0, 7.1, z + s * .1), .5, 'Petrolio', n=24); M.cyl((0, 7.1, z), (0, 7.1, z + s * .13), .4, 'Window', n=24)
    for x in (-3.4, 3.4):   # portoni con croce di legno
        M.box((x, 2.1, -.12), (4.2, 3.9, .14), 'Noce', .03); M.box((x, 2.1, -.2), (3.8, 3.5, .04), 'Corallo')
        for s in (-1, 1):
            M.box((x, 2.1, -.23), (5.0, .22, .05), 'Crema', tilt=(0, 42 * s)); M.box((x + s * 1.9, 2.1, -.23), (.24, 3.6, .06), 'Crema')
        for y in (.4, 3.8):
            M.box((x, y, -.235), (4.0, .24, .06), 'Crema')
        M.box((x - m.copysign(1.5, x), 2.0, -.255), (.07, .5, .1), 'Iron', .02)
    M.box((0, 4.18, -.2), (13.2, .12, .2), 'Iron', .02)
    slab(M, -4.4, 4.45, 4.4, 5.65, -.34, -.05, 'Vino', .3); M.text('MAGAZZINO', (0, 5.05, -.38), .85, 'NeonGold', .06)
    for s in (-1, 1):   # finestre alte sui fianchi e grondaie
        for z in (2, 5, 8):
            M.box((s * 7.04, 4.3, z), (.12, 1.1, 1.9), 'Petrolio', .02); M.box((s * 7.08, 4.3, z), (.1, .9, 1.7), 'Window')
            for k in (-.4, .4):
                M.box((s * 7.12, 4.3, z + k), (.06, .9, .06), 'Petrolio')
        M.tube([(s * 7.2, 5.8, -.2), (s * 7.2, 5.6, .1), (s * 7.12, .5, .1)], .06, 'Iron', 8); M.tube([(s * 5.9, 4.0, -.1), (s * 5.9, 4.25, -.5), (s * 5.9, 4.05, -.7)], .03, 'Iron', 6); M.lathe((s * 5.9, 3.85, -.7), [(.24, 0), (.1, .18), (.03, .24)], 'Petrolio', 16); M.ball((s * 5.9, 3.86, -.7), .09, 'Bulb', 10, 7)
    M.solid((0, 3, 5), (14.2, 6, 10.2)); return M


# ---------------------------------------------------------------- pollaio e orti
def hen(M, x, y, z, yaw, tone, s=1., cock=False):
    with M.at(x, y, z, yaw, s):
        M.ball((0, .25, .02), (.135, .14, .2), tone, 14, 10); M.ball((0, .3, -.13), (.09, .13, .1), tone, 12, 9); M.lathe((0, .34, -.17), [(.075, 0), (.055, .09), (.06, .14), (.05, .19), (.01, .22)], tone, 12)
        for q in (-1, 1):
            M.ball((q * .125, .27, .03), (.035, .09, .13), 'Rust' if tone != 'Rust' else 'Bark', 10, 7); M.ball((q * .045, .5, -.21), .011, 'Black', 6, 5); M.cyl((q * .05, 0, 0), (q * .05, .14, .01), .011, 'Yellow', n=5)
            for k in (-1, 0, 1):
                M.cyl((q * .05, .008, 0), (q * .05 + k * .03, .008, -.06), .008, 'Yellow', n=4)
        M.lathe((0, .49, -.225), [(.02, 0), (.001, .001)], 'Yellow', 6); M.prism([(-.018, .465), (.018, .465), (0, .485)], -.29, -.22, 'Yellow', 'z')
        for k in range(3):
            M.ball((0, .565 + (.012 if k == 1 else 0), -.2 + k * .035), (.012, .028, .02), 'Red', 7, 5)
        M.ball((0, .44, -.23), (.012, .03, .018), 'Red', 7, 5)
        for k in range(5 if cock else 3):   # coda a ventaglio
            a = .5 + k * (.22 if cock else .3); l = .36 if cock else .2; M.tube([(0, .3, .16), (0, .3 + l * .7 * m.sin(a + .4), .18 + l * .5), (0, .3 + l * m.sin(a), .18 + l * (.95 if cock else .8) * m.cos(a) + .06)], .022, ('Petrolio', 'Vino', 'Petrolio', 'Ocra', 'Petrolio')[k] if cock else tone, 6)


@prop
def Pollaio():
    """Pollaio di campagna: casetta sui trampoli con nidi e scaletta, recinto di rete col cancelletto, mangiatoia, galline, pulcini e un gallo sul tetto."""
    M = Mesh('Pollaio'); r = random.Random(3)
    M.box((.1, .03, 0), (5.2, .06, 3.5), 'Soil', .02)
    with M.at(-1.5, 0, .3):   # casetta
        for x in (-.85, .85):
            for z in (-.6, .6):
                M.box((x, .35, z), (.12, .7, .12), 'Noce', .02)
        M.box((0, .68, 0), (2.0, .1, 1.5), 'Noce', .02)
        for i in range(12):   # doghe verticali
            x = -.92 + i * .167
            for z in (-.7, .7):
                M.box((x, 1.28, z), (.158, 1.12, .05), 'Corallo' if i % 3 else 'Red', .01)
        for i in range(9):
            for x in (-.95, .95):
                M.box((x, 1.28, -.62 + i * .155), (.05, 1.12, .147), 'Corallo' if i % 3 else 'Red', .01)
        for x in (-.96, .96):
            for z in (-.71, .71):
                M.box((x, 1.28, z), (.11, 1.16, .11), 'Crema', .015)
        M.prism([(-.72, 1.82), (.72, 1.82), (0, 2.44)], -.93, .93, 'Corallo', 'x')
        for s in (-1, 1):   # tetto a file di tegole
            for k in range(5):
                M.box((0, 1.82 + k * .145, s * (.86 - k * .186)), (2.34, .05, .27), 'RoofTile', .012, tilt=(40 * s, 0))
        M.cyl((-1.18, 2.5, 0), (1.18, 2.5, 0), .06, 'RoofTile', n=10)
        M.cyl((-.35, 1.22, -.72), (-.35, 1.22, -.75), .27, 'Crema', n=22); M.cyl((-.35, 1.22, -.74), (-.35, 1.22, -.76), .21, 'Black', n=22); M.box((.45, 1.4, -.73), (.5, .42, .05), 'Crema', .02); M.box((.45, 1.4, -.76), (.38, .3, .02), 'Window'); M.box((.45, 1.4, -.77), (.03, .3, .02), 'Crema'); M.text('OVE FRESCHE'.replace('OVE', 'UOVA'), (0, 1.98, -.79 + .06), .12, 'Crema', .01)
        with M.at(-.35, 0, -.76):   # scaletta
            n = 8
            M.add([(-.2, .74, 0), (.2, .74, 0), (.2, .02, -1.0), (-.2, .02, -1.0), (-.2, .69, 0), (.2, .69, 0), (.2, -.02, -1.0), (-.2, -.02, -1.0)], [(0, 1, 2, 3), (7, 6, 5, 4), (0, 3, 7, 4), (1, 5, 6, 2), (0, 4, 5, 1), (3, 2, 6, 7)], 'WoodPale')
            for i in range(1, n):
                M.box((0, .74 - .72 * i / n + .025, -i / n), (.38, .03, .04), 'Noce')
        with M.at(-1.0, .78, 0):   # cassetta dei nidi, col coperchio alzato e le uova
            M.box((-.2, .16, 0), (.4, .32, 1.2), 'Crema', .02); M.box((-.2, .33, 0), (.34, .05, 1.1), 'Hay'); M.box((-.12, .56, 0), (.05, .44, 1.24), 'Petrolio', .015, tilt=(0, 14))
            for x, z in ((-.24, -.35), (-.15, -.28), (-.2, .05), (-.26, .12), (-.18, .4)):
                M.ball((x, .39, z), (.035, .045, .035), 'Crema' if z < 0 else 'Peach', 9, 7)
        M.solid((0, 1.3, 0), (2.3, 2.4, 1.6))
        hen(M, .45, 2.53, 0, 60, 'Rust', 1.1, True)
    # recinto di rete
    x0, x1, z0, z1 = -.3, 2.62, -1.65, 1.65
    for a, b, c, d in ((x0, z0, x1, z0), (x1, z0, x1, z1), (x1, z1, x0, z1)):
        L = m.hypot(c - a, d - b); n = max(2, round(L / 1.0))
        for i in range(n + 1):
            u = i / n; M.box((a + (c - a) * u, .62, b + (d - b) * u), (.09, 1.24, .09), 'Noce', .015); M.ball((a + (c - a) * u, 1.27, b + (d - b) * u), .06, 'Ottone', 8, 6)
        for y in (.12, 1.16):
            M.box(((a + c) / 2, y, (b + d) / 2), (abs(c - a) + .05, .06, abs(d - b) + .05), 'WoodPale', .01)
        k = int(L / .17); w = 1.0
        for s in (-1, 1):   # rete a rombi
            for i in range(-5, k + 1):
                u0, u1 = i * .17, i * .17 + w; y0, y1 = (.14, 1.14) if s > 0 else (1.14, .14); t0, t1 = max(0, -u0 / w), min(1, (L - u0) / w)
                if t1 > t0 + .05:
                    p = [((a + (c - a) * (u0 + w * t) / L), y0 + (y1 - y0) * t, b + (d - b) * (u0 + w * t) / L) for t in (t0, t1)]; M.cyl(p[0], p[1], .006, 'Steel', n=3, caps=False) if False else M.tube(p, .006, 'Steel', 3)
        M.solid(((a + c) / 2, .62, (b + d) / 2), (abs(c - a) + .1, 1.24, abs(d - b) + .1))
    M.box((.55, .62, z0 - .06), (.8, 1.0, .04), 'WoodPale', .01); M.box((.55, .62, z0 - .09), (1.1, .08, .03), 'Noce', tilt=(0, 40)); M.ball((.85, .7, z0 - .12), .03, 'Iron', 8, 6); M.box((1.9, .85, z0 - .07), (.7, .34, .04), 'Crema', .02); M.text('NON DARE\nDA MANGIARE\nAL GALLO', (1.9, .85, z0 - .1), .075, 'Vino', .006)
    # mangiatoia, acqua, balla di fieno
    M.prism([(-.14, .22), (.14, .22), (.07, .08), (-.07, .08)], -.5, .5, 'Steel', 'x') if False else None
    with M.at(1.7, .06, .9, 12):
        M.box((0, .1, 0), (1.1, .04, .26), 'Noce'); M.box((0, .16, .13), (1.1, .14, .03), 'Noce'); M.box((0, .16, -.13), (1.1, .14, .03), 'Noce'); M.box((0, .15, 0), (1.04, .06, .22), 'Ocra')
    M.lathe((2.2, .06, -.9), [(.2, 0), (.2, .06), (.13, .07), (.13, .26), (.03, .32)], 'Steel', 16); M.box((.15, .3, 1.2), (.7, .46, .5), 'Hay', .05); M.tube([(-.02, .06, 1.2), (-.02, .535, .94), (-.02, .535, 1.46)], .012, 'Rust', 4)
    for x, z, a, t in ((.75, -.6, 40, 'White'), (1.45, .35, 200, 'Rust'), (1.95, -.35, 300, 'White'), (.6, .55, 120, 'Crema'), (1.2, -1.1, 330, 'Bark')):
        hen(M, x, .06, z, a, t)
    for i in range(4):
        x, z = .95 + i * .13, -.25 + .1 * (i % 2); M.ball((x, .12, z), (.05, .05, .06), 'Yellow', 9, 7); M.ball((x, .19, z - .03), .034, 'Yellow', 8, 6); M.ball((x, .185, z - .065), (.01, .008, .02), 'Orange', 5, 4)
    return M


def bed(M, x, z, w, d, h=.3):
    """Cassone di legno pieno di terra."""
    M.box((x, h / 2 + .02, z), (w - .06, h - .02, d - .06), 'Soil', .02)
    for s in (-1, 1):
        for k in range(2):
            M.box((x, .08 + k * .15, z + s * d / 2), (w, .14, .05), 'Noce' if k else 'WoodPale', .01); M.box((x + s * w / 2, .08 + k * .15, z), (.05, .14, d), 'Noce' if k else 'WoodPale', .01)
        for q in (-1, 1):
            M.box((x + s * w / 2, .2, z + q * d / 2), (.09, .4, .09), 'Noce', .015)


def rosette(M, x, y, z, s, r, inner='Vine', outer='Greens'):
    """Cavolo o insalata: giri di foglie attorno al cuore."""
    M.ball((x, y + s * .42, z), (s * .42, s * .38, s * .42), inner, 10, 8, .12, int(x * 50) % 9)
    for ring, (n, l, up) in enumerate(((5, .75, .75), (7, 1.05, .42))):
        for k in range(n):
            a = k * TAU / n + ring * .4 + r.uniform(-.1, .1); leaf_(M, (x + .12 * s * m.cos(a), y + .04, z + .12 * s * m.sin(a)), a, s * l, s * .42, s * up, outer if ring else inner)


@prop
def Orto():
    """Orto di quartiere: tre cassoni, insalate, pomodori legati alle canne, carote e basilico; lo spaventapasseri veglia."""
    M = Mesh('Orto'); r = random.Random(4); M.box((0, .015, 0), (4.8, .03, 3.6), 'Path')
    bed(M, 0, -1.2, 4.4, .95); bed(M, -.55, .05, 3.3, .85); bed(M, 0, 1.25, 4.4, .85)
    for i in range(7):
        for j in (-1, 1):
            rosette(M, -1.9 + i * .63, .29, -1.2 + j * .22, .2 * r.uniform(.85, 1.1), r, 'Vine' if (i + j) % 3 else 'Vino', 'Greens' if (i + j) % 3 else 'Purple')
    for i in range(6):   # pomodori
        x = -1.95 + i * .56; M.cyl((x, .3, .05), (x, 1.75, .05), .014, 'Hay', n=5)
        for k in range(12):
            a = k * 2.4 + i; leaf_(M, (x, .42 + k * .1, .05), a, .32 - k * .012, .1, .05)
        for k in range(5):
            a = k * 2.2 + i * .7; fruit_(M, (x + .1 * m.cos(a), .58 + k * .2, .05 + .1 * m.sin(a)), 'pomodoro', .048 if k < 3 else .036, r)
    M.tube([(-2.1, 1.6, .05), (1.0, 1.6, .05)], .012, 'Hay', 5)
    for i in range(11):   # carote: ciuffo e spalla arancione che spunta
        x = -1.95 + i * .39
        if i < 7:
            for q in (-.18, .18):
                M.lathe((x, .27, 1.25 + q), [(.035, 0), (.045, .03), (.02, .06)], 'Orange', 9); tuft_(M, x, .32, 1.25 + q, r, .26, 7, 'Greens')
        else:
            M.ball((x, .42, 1.25), (.17, .16, .2), 'Vine', 12, 9, .2, i)
    with M.at(1.75, 0, .05):   # spaventapasseri
        M.cyl((0, 0, 0), (0, 1.75, 0), .035, 'Noce', n=8); M.cyl((-.62, 1.3, 0), (.62, 1.3, 0), .03, 'Noce', n=8); M.prism([(-.3, .7), (.3, .7), (.24, 1.42), (-.24, 1.42)], -.1, .1, 'FabricBlue', 'z')
        for s in (-1, 1):
            M.box((s * .42, 1.3, 0), (.42, .17, .16), 'FabricBlue', .04)
            for k in range(4):
                M.cyl((s * .62, 1.3, 0), (s * .78, 1.3 + (k - 1.5) * .06, .03 * (k % 2)), .012, 'Hay', n=4)
        M.box((.08, 1.0, -.11), (.16, .16, .01), 'Corallo', tilt=(0, 12)); M.ball((0, 1.63, 0), (.17, .19, .17), 'FabricCream', 16, 12); M.lathe((0, 1.72, 0), [(.34, 0), (.34, .02), (.17, .05), (.14, .22), (.02, .26)], 'Hay', 20)
        for s in (-1, 1):
            M.ball((s * .06, 1.66, -.165), .02, 'Black', 7, 5)
        M.solid((0, .9, 0), (.4, 1.8, .4))
    M.lathe((2.1, .03, -.45), [(.13, 0), (.14, .24), (.11, .26)], 'Turchese', 16); M.tube([(2.0, .1, -.45), (1.82, .3, -.45)], .022, 'Turchese', 6); M.tube([(2.1, .28, -.45), (2.2, .42, -.45), (2.24, .12, -.45)], .015, 'Turchese', 6)
    for z in (-1.2, 1.25):
        M.solid((0, .3, z), (4.45, .6, .95))
    M.solid((-.55, .5, .05), (3.35, 1.0, .85)); return M


@prop
def OrtoZucche():
    """Campo delle zucche: solchi mossi, tralci, zucche di ogni misura, e dietro una fila di granturco."""
    M = Mesh('OrtoZucche'); r = random.Random(11); M.box((0, .03, 0), (4.8, .06, 3.6), 'Soil', .02)
    for j in range(3):
        z = -1.2 + j * .85; M.loft([[(-2.3 + 4.6 * u, .04 + (.13 + .02 * m.sin(u * 20 + j)) * m.sin(a), z + .26 * m.cos(a) + .05 * m.sin(u * 7 + j)) for a in np.linspace(0, m.pi, 6)] for u in np.linspace(0, 1, 15)], 'Soil')
        p = [(-2.2 + 4.4 * u, .19 + .03 * m.sin(u * 30), z + .14 * m.sin(u * 11 + j)) for u in np.linspace(0, 1, 19)]; M.tube(p, .018, 'Greens', 6)
        for k, q in enumerate(p[::1]):
            a = k * 2.4 + j; leaf_(M, q, a, .3, .13, .12); leaf_(M, q, a + 2.6, .24, .11, .16)
    for x, z, s in ((-1.7, -1.35, .27), (-.7, -1.1, .2), (.5, -1.4, .33), (1.75, -1.2, .22), (-1.2, -.45, .22), (.1, -.25, .3), (1.3, -.5, .25), (-1.9, .42, .19), (-.4, .6, .24), (.9, .45, .2), (2.0, .3, .28)):
        n = 10; pts = [[(x + (s * m.sin(b) * (1 + .09 * abs(m.cos(n * a / 2))) if 0 < i < 8 else .001) * m.cos(a), .1 + s * .74 * (1 - m.cos(b)) * .5 * 1.5 + (.0 if i else .02), z + (s * m.sin(b) * (1 + .09 * abs(m.cos(n * a / 2))) if 0 < i < 8 else .001) * m.sin(a)) for a in np.linspace(0, TAU, 31)] for i, b in enumerate(np.linspace(0, m.pi, 9))]
        M.sheet(pts, 'Orange' if s > .21 else 'Ocra', True); M.tube([(x, .1 + s * 1.05, z), (x + .02, .1 + s * 1.28, z), (x + .07, .1 + s * 1.36, z + .02)], .028, 'Stem', 7)
    for i in range(8):   # granturco
        x, z, h = -2.0 + i * .57, 1.4 + .08 * (i % 2), 1.85 + .2 * m.sin(i * 1.7); M.cyl((x, .05, z), (x + .03, h, z), .028, 'Vine', .015, 7)
        for k in range(7):
            a = k * 2.5 + i; y = .35 + k * .21; pt = [(x + l * m.cos(a), y + .22 * m.sin(l * 4.6) - .25 * l * l, z + l * m.sin(a)) for l in np.linspace(0, .62, 6)]; w = (.03, .05, .05, .04, .025, .004); u = (-m.sin(a), m.cos(a)); g = [[(p[0] + s_ * u[0] * q, p[1] + (.02 if s_ else 0), p[2] + s_ * u[1] * q) for s_ in (-1, 0, 1)] for p, q in zip(pt, w)]; M.sheet(g, 'Vine', True); M.sheet(g, 'Vine', True, flip=True)
        for k in (0, 1):
            a = i * 2 + k * 3; q = (x + .07 * m.cos(a), .85 + k * .3, z + .07 * m.sin(a)); M.lathe(q, [(.02, 0), (.045, .06), (.045, .2), (.015, .3)], 'Ocra', 9); M.lathe((q[0], q[1] - .02, q[2]), [(.02, 0), (.056, .06), (.05, .15)], 'Greens', 9)
        tuft_(M, x + .03, h - .02, z, r, .2, 6, 'Hay')
    M.lathe((2.1, .06, 1.0), [(.22, 0), (.27, .22), (.28, .26), (.25, .25), (.2, .1)], 'Wicker', 18); M.ball((2.05, .3, 1.0), .11, 'Orange', 12, 8); M.ball((2.2, .29, 1.05), .09, 'Ocra', 12, 8)
    M.solid((0, .3, 0), (4.6, .6, 3.4)); M.solid((0, 1, 1.42), (4.4, 1.9, .4)); return M


@prop
def OrtoGirasoli():
    """Girasoli a perdita d'occhio, si fa per dire: tre file piu' alte di una persona, steccato basso, casetta per gli uccelli."""
    M = Mesh('OrtoGirasoli'); r = random.Random(21); M.box((0, .04, 0), (4.6, .08, 3.4), 'Soil', .02)
    for j in range(3):
        for i in range(8):
            x, z, h = -1.95 + i * .55 + .2 * (j % 2) + r.uniform(-.06, .06), -.95 + j * .9 + r.uniform(-.06, .06), 1.3 + j * .28 + r.uniform(-.12, .14); lean = r.uniform(-.05, .05)
            M.tube([(x, .05, z), (x + lean, h * .6, z), (x + lean, h, z), (x + lean, h + .05, z - .1)], .024, 'Vine', 7)
            for k in range(5):
                leaf_(M, (x + lean * k / 5, .3 + k * h * .15, z), k * 2.4 + i, .3 - k * .02, .12, .08)
            q = .17 * r.uniform(.9, 1.15); cx, cy, cz = x + lean, h + .06, z - .13
            M.ball((cx, cy, cz), (q * .62, q * .62, .035), 'Bark', 16, 8); M.ball((cx, cy, cz - .025), (q * .36, q * .36, .02), 'Caffe', 12, 6)
            for k in range(15):
                a = k * TAU / 15; u, v = m.cos(a), m.sin(a); w = .034; p = [(cx + u * q * .55 - v * w, cy + v * q * .55 + u * w, cz - .005), (cx + u * q * .55 + v * w, cy + v * q * .55 - u * w, cz - .005), (cx + u * q * 1.0 + v * w * .8, cy + v * q - u * w * .8, cz - .03), (cx + u * q * 1.32, cy + v * q * 1.32, cz - .02), (cx + u * q * 1.0 - v * w * .8, cy + v * q + u * w * .8, cz - .03)]
                M.add(p, [(0, 1, 2, 3, 4), (4, 3, 2, 1, 0)], 'Ocra' if k % 3 else 'Yellow', False, orient=False)
    for s in (-1, 1):   # steccato
        for i in range(15):
            x = -2.3 + i * .33
            if s > 0 or abs(x) > .5:
                M.prism([(x - .05, .02), (x + .05, .02), (x + .05, .5), (x, .58), (x - .05, .5)], s * 1.75 - .015, s * 1.75 + .015, 'Crema', 'z')
        for x0, x1 in (((-2.35, 2.35),) if s > 0 else ((-2.35, -.5), (.5, 2.35))):
            M.box(((x0 + x1) / 2, .36, s * 1.72), (x1 - x0, .05, .03), 'Crema')
        M.solid((0 if s > 0 else -1.42, .3, s * 1.75), (4.7 if s > 0 else 1.85, .6, .08))
    M.solid((1.42, .3, -1.75), (1.85, .6, .08)); M.cyl((2.1, 0, -1.4), (2.1, 1.7, -1.4), .035, 'Noce', n=8); M.box((2.1, 1.85, -1.4), (.26, .3, .26), 'Turchese', .02); M.cyl((2.1, 1.87, -1.53), (2.1, 1.87, -1.54), .05, 'Black', n=12)
    for s in (-1, 1):
        M.box((2.1 + s * .09, 2.05, -1.4), (.26, .03, .36), 'Corallo', .01, tilt=(0, -38 * s))
    M.solid((0, .8, 0), (4.3, 1.6, 2.4)); return M


@prop
def OrtoFagioli():
    """Tre capanne di canne coi fagioli rampicanti, cipolle in fila sulla paglia, bordo di sassi."""
    M = Mesh('OrtoFagioli'); r = random.Random(31); M.box((0, .04, 0), (4.3, .08, 3.1), 'Soil', .02)
    for i in range(40):   # sassi tutt'attorno
        u = i / 40 * 15.2
        x, z = (-2.25 + u, -1.65) if u < 4.5 else (2.25, -1.65 + u - 4.5) if u < 7.6 else (2.25 - (u - 7.6), 1.45 + .1) if u < 12.1 else (-2.25, 1.55 - (u - 12.1)); q = r.uniform(.13, .2); M.ball((x, .07, z), (q, q * .75, q * .9), ('Rock', 'RockWarm', 'Stone')[i % 3], 8, 6, .22, i)
    for c in (-1.4, 0, 1.4):
        for k in range(6):
            a = k * TAU / 6 + .3; p0 = np.array((c + .52 * m.cos(a), .05, .55 + .52 * m.sin(a))); p1 = np.array((c - .1 * m.cos(a), 2.25, .55 - .1 * m.sin(a))); M.cyl(tuple(p0), tuple(p1), .015, 'Hay', n=5)
            tw = [tuple(p0 + (p1 - p0) * t + np.array((.05 * m.cos(t * 26), 0, .05 * m.sin(t * 26)))) for t in np.linspace(0, .86, 20)]; M.tube(tw, .011, 'Vine', 5)
            for i in range(1, 20):
                b = i * 2.4 + k; leaf_(M, tw[i], b, .17 - .003 * i, .075, .03)
                if i % 4 == 2:
                    q = tw[i]; M.tube([(q[0], q[1], q[2]), (q[0] + .05 * m.cos(b), q[1] - .09, q[2] + .05 * m.sin(b)), (q[0] + .05 * m.cos(b), q[1] - .2, q[2] + .05 * m.sin(b))], .014, 'Greens' if k % 2 else 'Vino', 5)
                if i % 5 == 4:
                    M.ball((tw[i][0] + .06 * m.cos(b), tw[i][1] + .03, tw[i][2] + .06 * m.sin(b)), .028, 'Red' if c else 'White', 7, 5)
        M.tube([(c + .1 * m.cos(a), 2.08, .55 + .1 * m.sin(a)) for a in np.linspace(0, TAU, 13)], .015, 'Rust', 5); M.solid((c, 1, .55), (1.05, 2, 1.05))
    M.box((0, .09, -.85), (4.1, .05, 1.1), 'Path', .02)
    for j in range(2):
        for i in range(12):
            x, z = -1.9 + i * .345, -1.1 + j * .5; M.ball((x, .15, z), (.075, .07, .075), 'Vino' if j else 'Peach', 11, 8); tuft_(M, x, .2, z, r, .3, 5, 'Vine')
    M.solid((0, .12, 0), (4.4, .24, 3.2)); return M
