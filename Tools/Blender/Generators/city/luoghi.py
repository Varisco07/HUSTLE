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
    """Un prato tondo in mezzo alla piazzetta: cordolo basso, erba, quattro ciuffi di fiori. Ogni quattro giorni ci suona la banda."""
    M = Mesh('Rotonda'); r = random.Random(12)
    M.lathe((0, 0, 0), [(5.3, 0), (5.3, .1), (5.24, .13), (5.02, .13), (4.98, .1), (4.98, .04)], 'Curb', 56); M.lathe((0, .05, 0), [(5.0, 0), (.02, .025)], 'Grass', 48); disc(M, 5.3, 0, .1)
    for k in range(4):
        a = (k + .5) * TAU / 4; cx, cz = 4.1 * m.cos(a), 4.1 * m.sin(a)
        for i in range(16):
            x, z = cx + r.uniform(-.62, .62), cz + r.uniform(-.62, .62); h = r.uniform(.2, .36); M.cyl((x, .06, z), (x + r.uniform(-.03, .03), .06 + h, z), .009, 'Leaf2', n=4)
            M.ball((x, .07 + h, z), (.05, .035, .05), ('Pink', 'Yellow', 'White', 'Corallo')[(i + k) % 4], 8, 5)
        for i in range(12):
            x, z = cx + r.uniform(-.8, .8), cz + r.uniform(-.8, .8); M.prism([(x - .02, .06), (x + .02, .06), (x + r.uniform(-.06, .06), .06 + r.uniform(.12, .24))], z, z + .006, 'Leaf2', 'z')
    return M


@prop
def Batteria():
    """La batteria della banda: si monta solo la sera della festa."""
    M = Mesh('Batteria')
    M.cyl((0, .32, -.2), (0, .32, .2), .3, 'Corallo', n=26); M.cyl((0, .32, -.215), (0, .32, -.2), .3, 'Crema', n=26)
    for x in (-.34, .36):
        M.lathe((x, .5, .32), [(.17, 0), (.17, .16), (.02, .165)], 'Corallo', 20); M.cyl((x, 0, .32), (x, .5, .32), .03, 'Chrome', n=6)
    for x, z, h in ((-.62, 0, .95), (.66, .1, 1.1)):
        M.cyl((x, 0, z), (x, h, z), .015, 'Chrome', n=6); M.lathe((x, h, z), [(.24, 0), (.03, .03), (.02, .04)], 'Ottone', 22)
    M.cyl((0, 0, .75), (0, .45, .75), .03, 'Chrome', n=8); M.lathe((0, .45, .75), [(.19, 0), (.2, .05), (.02, .08)], 'Black', 16)
    return M


@prop
def PaloFesta():
    """Il palo da cui partono i fili di luci, al centro del prato, solo nelle sere di festa."""
    M = Mesh('PaloFesta'); M.cyl((0, 0, 0), (0, 4.5, 0), .07, 'Crema', n=12); M.lathe((0, 0, 0), [(.34, 0), (.34, .1), (.1, .16)], 'Iron', 20); M.ball((0, 4.58, 0), .14, 'NeonGold', 14, 10)
    for y, c in ((1.2, 'Corallo'), (2.2, 'Petrolio'), (3.2, 'Ocra')):
        M.lathe((0, y, 0), [(.075, 0), (.076, .3)], c, 12)
    return M


@prop
def Skatepark():
    """Due rampe curve una di fronte all'altra, gobba in mezzo, corrimano e muro dipinto. Sulle rampe si sale davvero: la superficie e' la collisione."""
    M = Mesh('Skatepark'); M.box((0, .02, 0), (22.6, .04, 11), 'Asphalt')

    def ramp(poly, z0, z1, mt, side):
        """Profilo (x, y) steso lungo z; la pelle fa anche da collisione."""
        M.skin = True; M.prism(poly, z0, z1, side, 'z'); M.skin = False
        top = [p for p in poly if p[1] > .001 or p is poly[0]]
        g = [[(x, y + .012, z) for x, y in top] for z in (z0 + .01, z1 - .01)]; M.sheet(g, mt, True, flip=top[0][0] < top[-1][0]); M.sheet(g, mt, True, flip=top[0][0] > top[-1][0])
    for s, h, z0, z1, mt in ((1, 1.5, -3.6, 4.2, 'WoodPale'), (-1, 1.15, -3.6, 4.2, 'Ocra')):
        top_a = m.radians(56); q = h / (1 - m.cos(top_a)); run = q * m.sin(top_a); lip = 8.4; n = 14
        arc = [(s * (lip - run + q * m.sin(top_a * i / n)), .04 + q * (1 - m.cos(top_a * i / n))) for i in range(n + 1)]
        ramp(arc + [(s * 11.2, .04 + h), (s * 11.2, .0), (arc[0][0], .0)], z0, z1, mt, 'Noce'); M.cyl((s * lip, h + .05, z0), (s * lip, h + .05, z1), .04, 'Steel', n=10)
        for z in np.arange(z0 + .5, z1, 1.3):   # viti e giunti dei pannelli
            M.box((s * 11.22, h / 2, z), (.03, h - .1, .1), 'WoodDark')
        for y in (h + .55, h + 1.0):
            M.tube([(s * 11.1, y, z0 + .1), (s * 11.1, y, z1 - .1)], .03, 'Corallo', 8)
        for z in np.linspace(z0 + .1, z1 - .1, 5):
            M.cyl((s * 11.1, h, z), (s * 11.1, h + 1.0, z), .03, 'Corallo', n=7)
        M.solid((s * 11.15, h + .5, (z0 + z1) / 2), (.12, 1.1, z1 - z0))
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
    """Il vecchio magazzino del molo: capannone di mattoni in cui si entra davvero, dal portone scorrevole. A sinistra lo sportello dell'ingrosso."""
    M = Mesh('Warehouse'); W, D, H, t = 7., 10., 5.6, .25; gw, gh = 2.15, 3.7
    # ---- pareti cave: mattoni fuori, intonaco scuro dentro
    def wall(x0, x1, y0, y1, z0, z1, skin, side):
        """Pannello con due pelli: side dice da che parte sta l'interno (asse, verso)."""
        ax, sg = side; c = [(x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2]; q = [x1 - x0, y1 - y0, z1 - z0]; k = 0 if ax == 'x' else 2
        a, b = list(c), list(c); qa, qb = list(q), list(q); qa[k] = q[k] * .6; qb[k] = q[k] * .4; a[k] = c[k] - sg * q[k] * .2; b[k] = c[k] + sg * q[k] * .3
        M.box(tuple(a), tuple(qa), skin); M.box(tuple(b), tuple(qb), 'BrickPale')
    for s_ in (-1, 1):
        x0, x1 = sorted((s_ * W, s_ * (W - t)))
        wall(x0, x1, 0, H, 0, D, 'Brick', ('x', -s_))
        x0, x1 = sorted((s_ * gw, s_ * (W - t))); wall(x0, x1, 0, H, 0, t, 'Brick', ('z', 1))
    wall(-gw, gw, gh, H, 0, t, 'Brick', ('z', 1)); wall(-W + t, W - t, 0, H, D - t, D, 'Brick', ('z', -1))
    gable = [(-W, H - .02), (W, H - .02), (0, H + 2.3)]
    M.prism(gable, .0, t, 'Brick', 'z'); M.prism(gable, D - t, D, 'Brick', 'z')
    # ---- zoccolo, lesene, cordoli
    for s_ in (-1, 1):
        M.box((s_ * (W + .05), .3, D / 2), (.16, .6, D + .2), 'StoneDark', .02); M.box((s_ * (gw + W + .1) / 2, .3, -.05), (W - gw - .1, .6, .16), 'StoneDark', .02)
        M.box((s_ * (W + .06), H - .12, D / 2), (.2, .24, D + .24), 'Stone', .03)
        for z in (.12, 2.55, 5, 7.45, 9.88):
            M.box((s_ * (W + .08), H / 2, z), (.2, H, .46), 'BrickDark', .02)
        for x in (gw + .42, W - .14):
            M.box((s_ * x, H / 2, -.08), (.44 if x > 4 else .36, H, .2), 'BrickDark', .02)
        for z in (1.35, 3.78, 6.22, 8.65):       # finestroni a riquadri, di ferro
            M.box((s_ * (W + .035), 3.55, z), (.1, 1.9, 1.5), 'Window'); M.box((s_ * (W - t - .02), 3.55, z), (.05, 1.9, 1.5), 'Window')
            M.box((s_ * (W + .1), 2.53, z), (.24, .12, 1.74), 'Stone', .02); M.box((s_ * (W + .07), 4.58, z), (.16, .18, 1.74), 'Stone', .02)
            for sd in (W + .09, W - t - .05):
                for k in range(4):
                    M.box((s_ * sd, 3.55, z - .75 + k * .5), (.05, 1.9, .045), 'Iron')
                for k in range(4):
                    M.box((s_ * sd, 2.62 + k * .62, z), (.05, .045, 1.5), 'Iron')
        M.cyl((s_ * (W + .2), .1, 9.5), (s_ * (W + .2), H - .1, 9.5), .07, 'Iron', n=10)
    M.box((0, .3, D + .05), (W * 2 + .1, .6, .16), 'StoneDark', .02); M.box((0, H - .12, -.07), (W * 2 + .2, .24, .2), 'Stone', .03); M.box((0, H - .12, D + .07), (W * 2 + .2, .24, .2), 'Stone', .03)
    # ---- tetto a falde, assi sotto e lamiera sopra, col lucernario al colmo
    M.prism([(-W - .45, H - .1), (0, H + 2.3), (W + .45, H - .1), (W + .45, H + .0), (0, H + 2.42), (-W - .45, H + .0)], -.4, D + .4, 'WoodDark', 'z')
    M.prism([(-W - .5, H + .0), (0, H + 2.42), (W + .5, H + .0), (W + .5, H + .1), (0, H + 2.54), (-W - .5, H + .1)], -.45, D + .45, 'Rust', 'z')
    n = m.hypot(W + .5, 2.44)
    for s_ in (-1, 1):
        for i in range(19):                      # grecature della lamiera
            z = -.3 + i * .59; M.cyl((s_ * (W + .46), H + .11, z), (s_ * .95, H + .11 + 2.44 * (W - .45) / (W + .5), z), .045, 'Rust', n=6)
        M.box((s_ * (W + .56), H + .02, D / 2), (.16, .14, D + .9), 'Iron', .03)
        M.box((s_ * .86, H + 2.66, D / 2), (.08, .62, 6.4), 'Window'); M.box((s_ * .88, H + 2.38, D / 2), (.14, .1, 6.5), 'Iron', .02)
        for k in range(8):
            M.box((s_ * .9, H + 2.66, 1.95 + k * .87), (.06, .62, .06), 'Iron')
    M.prism([(-1.15, H + 2.95), (0, H + 3.3), (1.15, H + 2.95), (1.15, H + 3.05), (0, H + 3.42), (-1.15, H + 3.05)], 1.6, D - 1.6, 'Rust', 'z')
    for z in (1.78, D - 1.78):
        M.prism([(-.86, H + 2.2), (.86, H + 2.2), (.86, H + 2.98), (0, H + 3.3), (-.86, H + 2.98)], z - .04, z + .04, 'Rust', 'z')
    # ---- portone: architrave, rotaia, paracarri; le ante le muove il gioco
    M.box((0, gh + .2, -.06), (gw * 2 + .9, .4, .22), 'Stone', .03)
    M.box((0, gh + .02, -.3), (gw * 4 + .5, .1, .1), 'Iron', .01)
    for x in np.linspace(-gw * 2, gw * 2, 7):
        M.box((x, gh + .1, -.2), (.08, .2, .24), 'Iron', .01)
    for s_ in (-1, 1):
        M.box((s_ * (gw + .02), gh / 2, .12), (.1, gh, .3), 'Iron', .015); M.lathe((s_ * (gw + .32), 0, -.62), [(.17, 0), (.17, .1), (.12, .16), (.11, .72), (.06, .82), (.01, .84)], 'Ocra', 16); M.lathe((s_ * (gw + .32), .38, -.62), [(.125, 0), (.125, .14)], 'Black', 16)
    # insegna dipinta, con le lampade a collo d'oca
    M.box((0, 4.78, -.16), (7.4, .92, .1), 'Petrolio', .03); M.box((0, 4.78, -.2), (7.1, .7, .04), 'Crema', .02); M.text('MAGAZZINO', (0, 4.76, -.235), .62, 'Petrolio', .03)
    M.box((0, H + 1.0, -.03), (1.3, 1.3, .1), 'Stone', .05); M.lathe((0, 0, 0), [(.001, 0), (.001, .001)], 'Stone', 6); M.text('1931', (0, H + 1.0, -.1), .42, 'BrickDark', .03)
    for x in (-2.6, 0, 2.6):
        M.tube([(x, 5.34, -.12), (x, 5.62, -.4), (x, 5.58, -.72), (x, 5.44, -.78)], .025, 'Iron', 7); M.lathe((x, 5.26, -.78), [(.2, 0), (.15, .1), (.05, .18), (.02, .22)], 'Iron', 16); M.ball((x, 5.28, -.78), .08, 'Bulb', 12, 8)
    # ---- sportello dell'ingrosso, a sinistra: banco, serranda a mezz'asta, tendone a righe
    x = -5.35
    M.box((x, 1.75, -.03), (1.9, 1.5, .1), 'Black', .01); M.box((x, 2.3, -.1), (1.84, .44, .05), 'Steel', .01)
    for k in range(5):
        M.box((x, 2.12 + k * .09, -.135), (1.82, .03, .03), 'Iron')
    M.box((x, .98, -.2), (2.1, .1, .46), 'Noce', .02); M.box((x, .5, -.1), (1.9, .9, .12), 'WoodDark', .02)
    for s_ in (-1, 1):
        M.box((x + s_ * 1.0, 1.75, -.08), (.12, 1.7, .16), 'Petrolio', .02)
    M.box((x + .5, 1.13, -.24), (.36, .2, .26), 'Cardboard', .01); M.box((x - .55, 1.08, -.22), (.3, .09, .22), 'Paper', .01); M.lathe((x - .2, 1.03, -.3), [(.05, 0), (.055, .03), (.02, .06), (.008, .075)], 'Ottone', 14)
    for i in range(8):
        M.prism([(-.06, 2.78), (-1.0, 2.44), (-1.0, 2.38), (-.06, 2.7)], x - 1.12 + i * .28, x - .84 + i * .28, 'Crema' if i % 2 else 'Ocra', 'x')
    M.box((x, 2.98, -.12), (1.9, .34, .06), 'Petrolio', .02); M.text('INGROSSO', (x, 2.97, -.16), .24, 'NeonGold', .02)
    # ---- destra: quadro elettrico, tubi, cartello
    M.box((4.35, 1.5, -.1), (.6, .8, .18), 'Steel', .02); M.box((4.35, 1.5, -.2), (.5, .7, .02), 'Grafite', .01); M.cyl((4.35, 1.9, -.1), (4.35, H - .3, -.1), .03, 'Iron', n=8)
    M.box((5.5, 1.95, -.04), (1.1, .74, .05), 'Ocra', .02); M.text('MOLO 7', (5.5, 2.06, -.07), .2, 'Black', .01); M.text('CARICO E SCARICO', (5.5, 1.8, -.07), .1, 'Black', .01)
    # ---- dentro: cemento lucido, capriate, neon, strisce
    M.box((0, -.03, D / 2), (W * 2 - .1, .09, D - .1), 'Cemento')
    for z in (.5, 2.55, 5, 7.45, 9.5):
        M.box((0, H - .22, z), (W * 2 - .5, .2, .16), 'Iron', .01)
        for s_ in (-1, 1):
            M.cyl((s_ * (W - .3), H - .15, z), (0, H + 2.15, z), .07, 'Iron', n=8); M.box((s_ * (W - t - .09), H / 2, z), (.18, H, .2), 'Iron', .015)
            for q in (.3, .62):
                M.cyl((s_ * W * q, H - .15, z), (s_ * W * q, H + 2.2 * (1 - q) - .05, z), .035, 'Iron', n=6); M.cyl((s_ * W * q, H - .15, z), (s_ * W * (q - .3), H + 2.2 * (1.3 - q) - .05, z), .03, 'Iron', n=6)
    for s_ in (-1, 1):
        M.box((s_ * (W - t - .03), .55, D / 2), (.05, 1.1, D - .5), 'Petrolio', .01); M.box((s_ * (W - t - .035), 1.12, D / 2), (.06, .05, D - .5), 'Ocra')
        for z in (2.4, 5, 7.6):
            for q in (-.7, .7):
                M.cyl((s_ * 2.9, 4.05, z + q), (s_ * 2.9, H - .2, z + q), .009, 'Black', n=5)
            M.box((s_ * 2.9, 4.0, z), (.2, .1, 1.9), 'Grafite', .015); M.box((s_ * 2.9, 3.945, z), (.14, .025, 1.8), 'Bulb', .006)
        for q in range(9):                       # corsia del portone, strisce gialle
            M.box((s_ * 2.15, .018, .5 + q * .2), (.09, .008, .12), 'Ocra')
    M.box((0, .55, D - t - .03), (W * 2 - .6, 1.1, .05), 'Petrolio', .01); M.box((0, 1.12, D - t - .035), (W * 2 - .6, .05, .06), 'Ocra')
    for x in (-3.3, 0, 3.3):                     # in fondo, finestre con qualche asse
        M.box((x, 3.3, D - t - .02), (1.9, 1.5, .05), 'Window')
        for k in range(5):
            M.box((x - .95 + k * .475, 3.3, D - t - .05), (.045, 1.5, .05), 'Iron')
        for k in range(3):
            M.box((x, 2.55 + k * .75, D - t - .05), (1.95, .05, .05), 'Iron')
    M.box((-1.2, 2.3, D - t - .08), (2.1, .2, .04), 'WoodDark', .008, tilt=(0, 7)) if False else None
    for s_ in (-1, 1):
        M.solid((s_ * (W - t / 2), H / 2, D / 2), (t, H, D)); M.solid((s_ * (gw + W) / 2, H / 2, t / 2), (W - gw, H, t))
    M.solid((0, H / 2, D - t / 2), (W * 2, H, t)); M.solid((0, (gh + H) / 2, t / 2), (gw * 2, H - gh, t)); M.solid((0, H + 1.2, D / 2), (W * 2, .3, D))
    M.solid((-5.35, .55, -.2), (2.1, 1.1, .46))
    for s_ in (-1, 1):
        M.solid((s_ * (gw + .32), .42, -.62), (.34, .84, .34))
    return M


@prop
def PortoneMagazzino():
    """Un'anta del portone: doghe, telaio a zeta di ferro, ruote sulla rotaia. Origine in mezzo, in basso; la maniglia sta verso +x."""
    M = Mesh('PortoneMagazzino'); w, h = 2.2, 3.66
    for i in range(9):
        M.box((-w / 2 + .125 + i * .2444, h / 2, 0), (.232, h, .07), 'Petrolio' if i % 2 else 'TilesTeal', .012)
    for f in (-1, 1):
        for y in (.16, h / 2, h - .16):
            M.box((0, y, f * .05), (w, .2, .05), 'Iron', .012)
        for s_ in (-1, 1):
            M.box((s_ * (w / 2 - .09), h / 2, f * .05), (.18, h, .05), 'Iron', .012)
        for y0, y1 in ((.26, h / 2 - .1), (h / 2 + .1, h - .26)):
            M.prism([(-.92, y0), (-.74, y0), (.92, y1), (.74, y1)], f * .05 - .02, f * .05 + .02, 'Iron', 'z')
        M.cyl((w / 2 - .3, 1.0, f * .12), (w / 2 - .3, 1.5, f * .12), .022, 'Ottone', n=10)
        for y in (1.02, 1.48):
            M.cyl((w / 2 - .3, y, f * .05), (w / 2 - .3, y, f * .12), .018, 'Ottone', n=8)
    for s_ in (-1, 1):
        M.box((s_ * .7, h + .06, 0), (.1, .24, .05), 'Iron', .01); M.cyl((s_ * .7, h + .12, -.04), (s_ * .7, h + .12, .04), .085, 'Steel', n=16)
    M.solid((0, h / 2, 0), (w, h, .12)); return M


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


# ---------------------------------------------------------------- concessionaria: moto in mostra e parete delle corse
def casco(M, x, y, z, tone, yaw=0):
    with M.at(x, y, z, yaw):
        M.ball((0, .14, 0), (.15, .15, .17), tone, 20, 14); M.ball((0, .13, -.045), (.128, .07, .14), 'Black', 18, 10); M.box((0, .27, .02), (.05, .03, .24), 'Crema', .012); M.lathe((0, 0, 0), [(.12, 0), (.13, .03), (.1, .05)], 'Black', 18)


@prop
def PedanaMoto():
    """Pedana tonda da salone: bordo cromato, lampadine tutt'attorno, piano a scacchi. Sopra ci va la moto, a quota 0,2."""
    M = Mesh('PedanaMoto')
    M.lathe((0, 0, 0), [(1.34, 0), (1.34, .05), (1.28, .07), (1.28, .15), (1.32, .16), (1.32, .19), (1.27, .2), (.01, .2)], 'Chrome', 56)
    M.lathe((0, .2, 0), [(1.24, 0), (1.24, .004), (.01, .004)], 'Avorio', 56)
    for i in range(-5, 6):
        for j in range(-5, 6):
            if (i + j) % 2 and m.hypot(i * .22, j * .22) < 1.08:
                M.box((i * .22, .2055, j * .22), (.22, .003, .22), 'Black')
    for k in range(28):
        a = k * TAU / 28; M.ball((1.3 * m.cos(a), .11, 1.3 * m.sin(a)), .028, 'Bulb', 10, 7)
    M.solid((0, .1, 0), (1.9, .2, 1.9)); return M


@prop
def PareteCorse():
    """Parete del salone, larga 5: fascia a scacchi, neon AUTO SPRINT, mensole con caschi e coppe, cerchioni appesi. Si appoggia al muro dietro."""
    M = Mesh('PareteCorse'); w = 5.
    M.box((0, 1.72, .02), (w, .5, .04), 'Corallo', .01)
    for i in range(25):
        for k in range(2):
            M.box((-w / 2 + .1 + i * .2, 1.3 + k * .1, .015), (.2, .1, .05), 'Black' if (i + k) % 2 else 'Avorio')
    M.box((0, 1.72, -.01), (3.9, .36, .03), 'Black', .02); M.text('AUTO SPRINT', (0, 1.72, -.045), .34, 'NeonGold', .03)
    M.box((0, 2.56, -.14), (3.5, .05, .32), 'Noce', .012)
    for s in (-1, 1):
        M.prism([(0, 2.53), (0, 2.28), (-.03, 2.28), (-.26, 2.53)], s * 1.5 - .02, s * 1.5 + .02, 'Ottone', 'x')
    for k, tone in enumerate(('Corallo', 'Petrolio', 'Ocra')):
        casco(M, -1.35 + k * .46, 2.585, -.15, tone, -14 + 12 * k)
    for k, h in enumerate((.3, .42, .34)):      # coppe
        x = .42 + k * .42
        M.lathe((x, 2.585, -.15), [(.075, 0), (.075, .05), (.025, .07), (.022, h * .45), (.06, h * .55), (.1, h * .8), (.108, h), (.095, h), (.08, h * .8), (.01, h * .55)], 'Gold', 22); M.box((x, 2.6, -.15), (.17, .05, .17), 'Black', .008)
        for s in (-1, 1):
            M.tube([(x + s * .1, 2.585 + h * .9, -.15), (x + s * .16, 2.585 + h * .82, -.15), (x + s * .13, 2.585 + h * .6, -.15), (x + s * .06, 2.585 + h * .56, -.15)], .01, 'Gold', 6)
    for s in (-1, 1):                            # cerchioni appesi ai lati
        c = (s * 2.14, 2.42, -.06)
        for k in range(36):
            a0, a1 = k * TAU / 36, (k + 1) * TAU / 36
            for r0, r1, mt in ((.33, .24, 'Rubber'), (.24, .2, 'Chrome')):
                M.prism([(c[0] + r0 * m.cos(a0), c[1] + r0 * m.sin(a0)), (c[0] + r0 * m.cos(a1), c[1] + r0 * m.sin(a1)), (c[0] + r1 * m.cos(a1), c[1] + r1 * m.sin(a1)), (c[0] + r1 * m.cos(a0), c[1] + r1 * m.sin(a0))], c[2] - .07, c[2] + .07, mt, 'z', convex=True) if False else M.prism([(c[0] + r0 * m.cos(a0), c[1] + r0 * m.sin(a0)), (c[0] + r0 * m.cos(a1), c[1] + r0 * m.sin(a1)), (c[0] + r1 * m.cos(a1), c[1] + r1 * m.sin(a1)), (c[0] + r1 * m.cos(a0), c[1] + r1 * m.sin(a0))], c[2] - .07, c[2] + .07, mt, 'z')
        for k in range(5):
            a = k * TAU / 5 + .3; M.cyl((c[0], c[1], c[2] - .03), (c[0] + .21 * m.cos(a), c[1] + .21 * m.sin(a), c[2] - .02), .024, 'Chrome', n=8)
        M.ball((c[0], c[1], c[2] - .05), (.05, .05, .03), 'Corallo', 14, 8)
    M.solid((0, 2, 0), (w, 1.4, .1)); return M


@prop
def PompaVecchia():
    """Pompa di benzina d'epoca, da esposizione: corpo rosso, quadrante, globo di vetro acceso."""
    M = Mesh('PompaVecchia')
    M.lathe((0, 0, 0), [(.3, 0), (.3, .08), (.25, .1), (.24, .5), (.22, .54), (.22, 1.3), (.25, 1.34), (.25, 1.42), (.12, 1.5), (.07, 1.54), (.01, 1.54)], 'Corallo', 30)
    for y in (.1, .52, 1.32):
        M.lathe((0, y, 0), [(.255, 0), (.262, .02), (.255, .04)], 'Chrome', 30)
    M.box((0, 1.0, -.2), (.28, .4, .06), 'Avorio', .02); M.cyl((0, 1.07, -.22), (0, 1.07, -.245), .09, 'Crema', n=24); M.box((.02, 1.09, -.25), (.07, .012, .006), 'Black'); M.text('SUPER', (0, .87, -.235), .075, 'Corallo', .006)
    M.ball((0, 1.72, 0), (.19, .2, .1), 'Bulb', 22, 14); M.text('OIL', (0, 1.72, -.1), .12, 'Corallo', .01); M.lathe((0, 1.51, 0), [(.09, 0), (.08, .05), (.1, .06)], 'Chrome', 20)
    M.tube([(.22, 1.1, 0), (.36, 1.0, -.04), (.4, .62, -.08), (.34, .3, -.1), (.27, .5, -.1), (.27, .86, -.06)], .022, 'Black', 8); M.cyl((.27, .84, -.06), (.25, 1.02, -.06), .028, 'Ottone', n=10)
    M.solid((0, .85, 0), (.56, 1.7, .56)); return M


@prop
def LeggioAuto():
    """Leggio con la scheda del mezzo in vendita."""
    M = Mesh('LeggioAuto'); M.lathe((0, 0, 0), [(.17, 0), (.17, .02), (.03, .05), (.018, .08), (.018, .98), (.01, 1.0)], 'Chrome', 20)
    M.box((0, 1.05, -.02), (.34, .46, .03), 'Black', .015, tilt=(28, 0)); M.box((0, 1.06, -.04), (.29, .4, .012), 'Crema', .006, tilt=(28, 0)); M.solid((0, .6, 0), (.3, 1.2, .3)); return M
