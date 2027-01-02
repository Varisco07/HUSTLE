"""La discoteca del Club Luna Rossa: pista, palco del DJ, fari, insegna e area VIP. Il davanti guarda -z.

Le luci si muovono nel gioco (Discoteca.cs): le mattonelle della pista si accendono per colore (NeonPink, NeonCyan, NeonGold, NeonRed),
le barre della parete e i fari sono pezzi a parte. Le persone stanno ai posti scritti in Floor.cs.
"""
import math as m
import numpy as np
from props import prop, Mesh
from kit import TAU, rounded
from negozi import slab


def anello(M, x, y, z, r, mat, t=.016, n=36):
    M.tube([(x + r * m.cos(a), y, z + r * m.sin(a)) for a in np.linspace(0, TAU, n + 1)], t, mat, 6)


@prop
def DanceFloor():
    """Pista 7 x 4,1: telaio grafite, filo d'ottone, ventotto lastre di vetro color pastello."""
    M = Mesh('DanceFloor'); M.box((0, .025, 0), (7.1, .05, 4.16), 'Grafite', .014); M.tube([(x, .05, z) for x, z in ((-3.52, -2.05), (3.52, -2.05), (3.52, 2.05), (-3.52, 2.05), (-3.52, -2.05))], .012, 'Ottone', 6)
    tone = ('NeonPink', 'NeonCyan', 'NeonGold', 'NeonRed')
    for i in range(7):
        for j in range(4): M.box((-3 + i, .052, -1.5 + j), (.96, .014, .96), tone[(i + 2 * j + (i // 3) * (j % 2)) % 4], .004)
    return M


@prop
def DjBooth():
    """Palco del DJ: pedana stondata col bordo acceso, console coi piatti, torri di casse, arco al neon con HUSTLE, traliccio sopra."""
    M = Mesh('DjBooth'); o = [(-3.0, 1.08), (-3.0, -.3)] + [(-2.5 + .5 * m.cos(a), -.3 + .5 * m.sin(a)) for a in np.linspace(m.pi, m.pi * 1.5, 8)][1:] + [(2.5 + .5 * m.cos(a), -.3 + .5 * m.sin(a)) for a in np.linspace(-m.pi / 2, 0, 8)] + [(3.0, 1.08)]
    M.prism(o, .0, .12, 'Grafite'); M.tube([(x * 1.003, .075, z - .012) for x, z in o], .018, 'NeonPink', 6); M.tube([(x, .122, z) for x, z in o], .008, 'Ottone', 5)
    with M.at(0, .12, 0):
        # console: corpo sfaccettato; davanti corrono le barre accese (pezzi a parte)
        f = [(-1.5, .1), (-1.2, -.38), (1.2, -.38), (1.5, .1), (1.42, .22), (-1.42, .22)]
        M.prism(f, .0, 1.0, 'Grafite'); M.prism([(x * 1.03, z * 1.06 - .005) for x, z in f], 1.0, 1.05, 'Lucido'); M.tube([(x * 1.03, 1.0, z * 1.06 - .014) for x, z in f[:4]], .012, 'NeonCyan', 6)
        M.box((0, .5, -.383), (2.2, .86, .012), 'Black', .004); M.tube([(x, y, -.392) for x, y in ((-1.1, .07), (1.1, .07), (1.1, .93), (-1.1, .93), (-1.1, .07))], .008, 'Ottone', 5)
        for s in (-1, 1):
            M.box((s * .74, 1.075, -.06), (.56, .05, .46), 'Steel', .012); M.cyl((s * .76, 1.1, -.06), (s * .76, 1.115, -.06), .19, 'Chrome', n=32); M.cyl((s * .76, 1.115, -.06), (s * .76, 1.122, -.06), .18, 'Black', n=32); M.cyl((s * .76, 1.122, -.06), (s * .76, 1.125, -.06), .06, 'NeonPink' if s < 0 else 'NeonGold', n=20)
            M.tube([(s * .76 + .22, 1.13, .1), (s * .76 + .2, 1.15, -.04), (s * .76 + .1, 1.135, -.12)], .007, 'Chrome', 6)
        M.box((0, 1.08, -.06), (.56, .06, .44), 'Black', .012)
        for i in range(4):
            for j in range(3): M.cyl((-.18 + i * .12, 1.11, -.2 + j * .09), (-.18 + i * .12, 1.135, -.2 + j * .09), .017, 'Chrome', n=10)
            M.box((-.18 + i * .12, 1.12, .09), (.03, .02, .05), ('NeonPink', 'NeonCyan', 'NeonGold', 'NeonGreen')[i], .004)
        # torri di casse: tre coni dal piu' piccolo al piu' grande, anello chiaro
        for s in (-1, 1):
            x = s * 2.25; M.box((x, .98, .34), (.82, 1.96, .7), 'Black', .035); slab(M, x - .36, .06, x + .36, 1.9, -.03, 0, 'Grafite', .05)
            for y, r, c in ((.46, .29, 'NeonPink'), (1.1, .2, 'Avorio'), (1.56, .12, 'Avorio')):
                M.cyl((x, y, -.03), (x, y, -.055), r, 'Rubber', r * .94, 28)
                with M.at(x, y, -.056): M.loft([[(q * m.cos(a), q * m.sin(a), d) for a in np.linspace(0, TAU, 26, endpoint=False)] for q, d in ((r * .9, 0), (r * .8, -.012), (r * .36, .012), (r * .3, -.016), (r * .02, -.03))], 'Grafite', caps=False)
                M.tube([(x + r * m.cos(a), y + r * m.sin(a), -.06) for a in np.linspace(0, TAU, 29)], .014, c, 6)
    # parete: arco a tre colori, nome al neon, doghe d'ottone attorno alle barre di luce
    for r, c in ((1.16, 'NeonCyan'), (1.0, 'NeonPink'), (.84, 'NeonCyan')): M.tube([(r * m.cos(a), 2.3 + r * m.sin(a), 1.04) for a in np.linspace(.12, m.pi - .12, 33)], .026, c, 7)
    M.text('HUSTLE', (0, 2.42, 1.035), .46, 'NeonPink', .03)
    for s in (-1, 1):
        for k in (0, 1, 7, 8): M.box((s * (1.46 + k * .2), 2.82, 1.06), (.05, 1.12, .05), 'Ottone', .008)
        M.box((s * 2.26, 2.82, 1.085), (1.12, 1.12, .02), 'Black', .005)
    for y, z in ((3.72, .1), (3.72, .38), (3.96, .24)): M.cyl((-3.1, y, z), (3.1, y, z), .022, 'Grafite', n=8)
    for i in range(12):
        a, b, c = (-3.1 + q * 6.2 / 12 for q in (i, i + .5, i + 1))
        for z in (.1, .38): M.cyl((a, 3.72, z), (b, 3.96, .24), .01, 'Grafite', n=5); M.cyl((b, 3.96, .24), (c, 3.72, z), .01, 'Grafite', n=5)
    for s in (-1, 1): M.cyl((s * 2.7, 3.96, .24), (s * 2.7, 4.65, .24), .014, 'Grafite', n=6)
    M.solid((0, .06, .15), (6.0, .12, 1.9)); M.solid((0, .6, -.05), (3.0, 1.2, .6))
    for s in (-1, 1): M.solid((s * 2.25, 1.05, .34), (.82, 2.1, .76))
    return M


@prop
def DiscoBarra():
    """Una barra della parete del DJ, alta uno: nel gioco si allunga a tempo. L'origine e' alla base."""
    M = Mesh('DiscoBarra')
    for k in range(12): M.box((0, (k + .5) / 12, 0), (.27, .062, .02), 'NeonPink' if k < 5 else 'NeonRed' if k < 8 else 'NeonGold', .002)
    return M


@prop
def DiscoFaro():
    """Testa mobile: gira attorno all'origine, il fascio scende verso -y."""
    M = Mesh('DiscoFaro'); M.ball((0, 0, 0), .1, 'Grafite', 18, 12); M.lathe((0, -.27, 0), [(.1, 0), (.115, .02), (.1, .16), (.06, .25)], 'Grafite', 20); M.cyl((0, -.262, 0), (0, -.276, 0), .088, 'NeonCyan', n=22)
    for s in (-1, 1): M.box((s * .125, .02, 0), (.025, .16, .07), 'Black', .006)
    n = 24; M.add([(r * m.cos(i * TAU / n), y, r * m.sin(i * TAU / n)) for r, y in ((.085, -.28), (.52, -3.7)) for i in range(n)], [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)], 'Beam', True)
    return M


@prop
def DiscoInsegna():
    """Insegna del locale sulla parete: mezzaluna rossa e nome al neon su un pannello scuro."""
    M = Mesh('DiscoInsegna'); slab(M, -1.95, -.44, 1.95, .44, -.02, .05, 'Grafite', .12); o = rounded(-1.9, -.39, 1.9, .39, .1, 6); M.tube([(x, y, -.03) for x, y in o + o[:1]], .013, 'NeonGold', 6)
    k = 27; O = [(-1.42 + .28 * m.cos(t), .28 * m.sin(t)) for t in np.linspace(.8, TAU - .8, k)]; I = [(-1.31 + .215 * m.cos(t), .215 * m.sin(t)) for t in np.linspace(1.2, TAU - 1.2, k)]   # mezzaluna: due archi cuciti
    M.add([(x, y, z) for z in (-.045, -.02) for x, y in O + I], [f for i in range(k - 1) for f in ((i, i + 1, k + i + 1, k + i), (i, i + 1, 2 * k + i + 1, 2 * k + i), (k + i, k + i + 1, 3 * k + i + 1, 3 * k + i))], 'NeonRed')
    M.add([(x, y, -.046) for x, y in O + I], [(k + i, k + i + 1, i + 1, i) for i in range(k - 1)], 'NeonRed', orient=False); M.add([(x, y, -.046) for x, y in O + I], [(i, i + 1, k + i + 1, k + i) for i in range(k - 1)], 'NeonRed', orient=False)
    M.text('LUNA ROSSA', (.3, 0, -.045), .4, 'NeonPink', .03)
    return M


@prop
def AreaVip():
    """Area VIP: tappeto col bordo acceso, due podi, quinta imbottita con l'arco, divano, tavolini con lo champagne, cordoni. Il pubblico sta a +z."""
    M = Mesh('AreaVip'); M.prism(rounded(-2.3, -1.65, 1.85, 2.15, .4, 7), .004, .022, 'Velluto')
    for k, t, c in ((.07, .016, 'Ottone'), (.15, .01, 'NeonPink')):
        p = rounded(-2.3 + k, -1.65 + k, 1.85 - k, 2.15 - k, .36, 7); M.tube([(x, .024, z) for x, z in p + p[:1]], t, c, 6)
    for s in (-1, 1):   # podi a due gradoni accesi
        x, z = s * .95, -.75; M.cyl((x, .02, z), (x, .16, z), .56, 'Grafite', n=40); M.cyl((x, .16, z), (x, .6, z), .47, 'Lucido', n=40); M.cyl((x, .6, z), (x, .62, z), .5, 'Avorio', n=40)
        anello(M, x, .165, z, .56, 'NeonGold', n=28); anello(M, x, .575, z, .495, 'NeonPink', n=28); anello(M, x, .05, z, .575, 'NeonPink', .012, 28)
        for k in range(12):
            a = k * TAU / 12; M.box((x + .472 * m.cos(a), .37, z + .472 * m.sin(a)), (.022, .36, .022), 'Ottone', .005)
    # quinta: velluto trapuntato coi bottoni d'ottone, sotto il davanzale della vetrina
    M.box((0, .64, -1.53), (3.36, 1.24, .06), 'Noce', .015); M.box((0, 1.28, -1.52), (3.42, .05, .1), 'Ottone', .01)
    for i in range(8):
        for j in range(3): M.soft((-1.435 + i * .41, .27 + j * .38, -1.49), (.43, .4, .14), 'Velluto', .62, 12, 7)
    for i in range(7):
        for j in range(2): M.ball((-1.23 + i * .41, .46 + j * .38, -1.445), .02, 'Ottone', 8, 5)
    # doppio arco al neon e insegna con le lampadine
    for r, c, t in ((1.72, 'Grafite', .05), (1.655, 'NeonPink', .022), (1.5, 'NeonGold', .018)):
        M.tube([(r * m.cos(a), .02 + 1.5 * r * max(0, m.sin(a)) ** .9, -1.5) for a in np.linspace(0, m.pi, 37)], t, c, 8)
    slab(M, -.72, 1.72, .72, 2.4, -1.47, -1.53, 'Grafite', .08)
    for i in range(11):
        for y in (1.76, 2.36): M.ball((-.64 + i * .128, y, -1.45), .02, 'Bulb', 6, 4)
    M.text('VIP', (0, 2.06, -1.56), .46, 'NeonGold', .03)
    with M.at(0, 2.06, -1.5, 180): M.text('VIP', (0, 0, -.05), .46, 'NeonGold', .03)
    M.prism([(-.24, 2.43), (-.3, 2.68), (-.13, 2.56), (0, 2.74), (.13, 2.56), (.3, 2.68), (.24, 2.43)], -1.52, -1.48, 'NeonGold', 'z')
    # anello di luce sopra al tappeto
    for r, c in ((.95, 'Ottone'), (.91, 'NeonPink')): anello(M, 0, 3.25, .45, r, c, .024 if c == 'Ottone' else .016, 44)
    for k in range(3):
        a = k * TAU / 3 + .5; M.cyl((.95 * m.cos(a), 3.25, .45 + .95 * m.sin(a)), (0, 4.6, .45), .007, 'Ottone', n=5)
    for k in range(22):
        a = k * TAU / 22; h = .16 + .07 * (k % 2); M.cyl((.93 * m.cos(a), 3.23, .45 + .93 * m.sin(a)), (.93 * m.cos(a), 3.23 - h, .45 + .93 * m.sin(a)), .013, 'VetroChiaro', .003, 6)
    # divano lungo il lato del bar: guarda verso il centro
    with M.at(-1.82, 0, .55, -90):
        M.box((0, .09, .02), (1.95, .12, .7), 'Grafite', .02); M.tube([(-.95, .04, -.34), (.95, .04, -.34)], .012, 'NeonPink', 6); M.soft((0, .27, .02), (2.1, .28, .82), 'Velluto', .3, 20, 10)
        for s in (-1, 1): M.soft((s * .47, .45, -.07), (.95, .2, .68), 'Velluto', .36, 20, 10); M.soft((s * 1.0, .5, -.02), (.2, .44, .78), 'Velluto', .45, 16, 10); M.soft((s * .7, .66, .1), (.34, .32, .13), 'Ocra', .5, 16, 10, tilt=-16)
        for i in range(8): M.soft((-.84 + i * .24, .68, .31), (.255, .62, .22), 'Velluto', .5, 14, 8)
        M.box((0, 1.0, .33), (1.9, .03, .12), 'Ottone', .01)
    # tavolini: uno al divano, uno verso il divano a muro
    for x, z in ((-1.12, .55), (1.3, .62)):
        M.lathe((x, .02, z), [(.17, 0), (.17, .025), (.03, .05), (.03, .44)], 'Ottone', 20); M.cyl((x, .46, z), (x, .49, z), .27, 'MarbleDark', n=30); anello(M, x, .475, z, .272, 'Ottone', .012, 28)
        M.lathe((x - .05, .49, z), [(.07, 0), (.1, .17), (.105, .18), (.088, .18), (.07, .03)], 'Chrome', 18); M.lathe((x - .04, .54, z + .01), [(.04, 0), (.04, .16), (.016, .23), (.016, .3)], 'VetroBottiglia', 12); M.cyl((x - .04, .8, z + .01), (x - .04, .85, z + .01), .018, 'Gold', n=10)
        for dx, dz in ((.14, -.1), (.15, .1)): M.lathe((x + dx, .49, z + dz), [(.028, 0), (.006, .008), (.006, .08), (.024, .1), (.024, .19)], 'VetroChiaro', 10); M.cyl((x + dx, .59, z + dz), (x + dx, .66, z + dz), .019, 'Ambra', n=8)
    # cordoni ai lati dell'entrata
    for s, x0, x1 in ((-1, -2.1, -.95), (1, .75, 1.68)):
        for x in (x0, x1): M.lathe((x, .02, 2.0), [(.15, 0), (.15, .02), (.03, .05), (.025, .9), (.045, .93), (.045, .97), (.01, 1.0)], 'Ottone', 16)
        M.tube([(x0 + (x1 - x0) * t, .88 - .2 * m.sin(m.pi * t), 2.0) for t in np.linspace(0, 1, 11)], .025, 'Rosso', 8)
    return M


@prop
def DiscoPalla():
    """Palla a specchi grande, asta fino al soffitto: l'origine e' il centro."""
    M = Mesh('DiscoPalla'); R = .5; M.cyl((0, R, 0), (0, 1.6, 0), .022, 'Grafite', n=8); M.cyl((0, 1.55, 0), (0, 1.6, 0), .09, 'Grafite', n=18); M.cyl((0, R - .03, 0), (0, R + .07, 0), .08, 'Chrome', n=16); M.ball((0, 0, 0), R * .975, 'Grafite', 20, 12)
    for j in range(13):
        a0, a1 = -m.pi / 2 + m.pi * j / 13, -m.pi / 2 + m.pi * (j + 1) / 13; n = max(6, round(26 * m.cos((a0 + a1) / 2)))
        for i in range(n):
            b0, b1 = i * TAU / n + .012, (i + 1) * TAU / n - .012; M.add([(R * m.cos(a) * m.cos(b), R * m.sin(a), R * m.cos(a) * m.sin(b)) for a, b in ((a0 + .01, b0), (a0 + .01, b1), (a1 - .01, b1), (a1 - .01, b0))], [(0, 1, 2, 3)], ('Chrome', 'VetroChiaro', 'Pink', 'Chrome', 'Lilac')[(i * 3 + j * 2) % 5])
    return M


def cocktail(M, x, y, z, kind):
    """0: spritz nel calice con la fetta d'arancia; 1: bicchiere alto verde menta con la cannuccia."""
    if kind == 0:
        M.lathe((x, y, z), [(.05, 0), (.008, .01), (.008, .09), (.05, .13), (.062, .19), (.05, .24)], 'VetroChiaro', 16); M.lathe((x, y, z), [(.01, .1), (.053, .135), (.064, .19), (.058, .215)], 'Orange', 16); M.cyl((x + .055, y + .25, z - .006), (x + .055, y + .25, z + .006), .034, 'Citrus', n=16)
    else:
        M.cyl((x, y, z), (x, y + .2, z), .046, 'VetroChiaro', .052, 16); M.cyl((x, y + .012, z), (x, y + .175, z), .049, 'Greens', .054, 16); M.cyl((x, y + .1, z), (x + .05, y + .29, z), .006, 'Pink', n=6); M.ball((x - .03, y + .2, z), (.026, .014, .02), 'Vine', 8, 5)


@prop
def DiscoDivano():
    """Separe' curvo di velluto a canne, zoccolo d'ottone, tavolino tondo coi cocktail. Aperto verso -z."""
    M = Mesh('DiscoDivano'); n = 12; A = np.linspace(-.3, m.pi + .3, n + 1)
    arc = lambda r, k=33: [(r * m.cos(a), r * m.sin(a)) for a in np.linspace(-.3, m.pi + .3, k)]
    for r0, r1, y0, y1, c in ((.82, 1.36, .0, .1, 'Ottone'), (.8, 1.38, .1, .36, 'Velluto'), (1.24, 1.4, .36, 1.02, 'Velluto'), (1.22, 1.41, 1.02, 1.05, 'Ottone')):
        I, O = arc(r0), arc(r1); k = len(I); v = [(x, y, z) for y in (y0, y1) for x, z in I + O]; q = 2 * k
        M.add(v, [f for i in range(k - 1) for f in ((i, i + 1, q + i + 1, q + i), (k + i, k + i + 1, q + k + i + 1, q + k + i), (q + i, q + i + 1, q + k + i + 1, q + k + i), (i, i + 1, k + i + 1, k + i))] + [(0, k, q + k, q), (k - 1, 2 * k - 1, q + 2 * k - 1, q + k - 1)], c)
    for i in range(n):
        a = (A[i] + A[i + 1]) / 2; w = (A[1] - A[0])
        with M.at(0, 0, 0, 90 - m.degrees(a)): M.soft((0, .44, 1.03), (w * 1.06, .2, .5), 'Velluto', .36, 14, 8); M.soft((0, .75, 1.22), (w * 1.24, .6, .15), 'Velluto', .5, 14, 8)
    M.lathe((0, 0, 0), [(.26, 0), (.26, .025), (.05, .05), (.045, .66)], 'Ottone', 24); M.cyl((0, .66, 0), (0, .7, 0), .36, 'MarbleDark', n=36); anello(M, 0, .68, 0, .362, 'Ottone', .016, 32)
    cocktail(M, -.13, .7, .02, 0); cocktail(M, .13, .7, -.07, 1); cocktail(M, .05, .7, .17, 0); M.solid((0, .35, 0), (.6, .7, .6)); return M


@prop
def DiscoPanca():
    """Panca a muro di velluto a canne, lunga 3,2, zoccolo d'ottone. Lo schienale sta verso +z."""
    M = Mesh('DiscoPanca'); M.box((0, .05, .03), (3.16, .1, .62), 'Ottone', .01); M.box((0, .23, .0), (3.2, .26, .72), 'Velluto', .03); M.box((0, .7, .3), (3.2, .7, .12), 'Velluto', .03); M.box((0, 1.07, .29), (3.24, .03, .16), 'Ottone', .008)
    for i in range(4): M.soft((-1.2 + i * .8, .44, -.05), (.81, .2, .66), 'Velluto', .32, 18, 8)
    for i in range(13): M.soft((-1.476 + i * .246, .76, .2), (.256, .62, .16), 'Velluto', .5, 14, 8)
    M.solid((0, .45, 0), (3.2, .9, .76)); return M


# ---------------------------------------------------------------- costumi dei due artisti sui podi: misure di folk.py, origine a terra
def piuma(M, x, y, z, lean, h, w, mat):
    """Una piuma di struzzo: calamo curvo e barba piatta che si allarga e ricade in punta."""
    P = [(x + lean * h * t, y + h * (t - .32 * max(0, t - .6) ** 1.3 * 2), z - .16 * h * t - .34 * h * max(0, t - .55) ** 1.5) for t in np.linspace(0, 1, 9)]; W = [.18, .6, .86, 1, 1, .95, .82, .58, .12]
    c, s = m.cos(m.atan(lean)), m.sin(m.atan(lean)); M.loft([[(a + w * q * m.cos(b) * c, e - w * q * m.cos(b) * s, d + .012 * m.sin(b)) for b in np.linspace(0, TAU, 10, endpoint=False)] for (a, e, d), q in zip(P, W)], mat); M.tube([(a, e, d + .012) for a, e, d in P[:7]], .004, 'Ottone', 4)


@prop
def ShowPiume():
    """Diadema di scena: fascia d'ottone coi brillanti e cinque piume."""
    M = Mesh('ShowPiume'); R, D = .176, .172; B = [(R * m.cos(a), 1.655 + .03 * m.sin(a), -.01 + D * m.sin(a)) for a in np.linspace(-.25, m.pi + .25, 25)]; M.tube(B, .012, 'Ottone', 7)
    for k, q in enumerate(B[3:-3:2]): M.ball((q[0] * 1.05, q[1] + .004, q[2] * 1.06), .013 if k != 4 else .02, 'VetroChiaro' if k % 2 else 'NeonPink', 8, 6)
    for l, h, w, c in ((-.62, .25, .046, 'Rose'), (.62, .25, .046, 'Rose'), (-.3, .32, .052, 'Pink'), (.3, .32, .052, 'Pink'), (0, .38, .056, 'Avorio')): piuma(M, l * .12, 1.74, .03 - abs(l) * .03, l, h, w, c)
    M.ball((0, 1.735, .09), (.03, .036, .016), 'NeonPink', 12, 8); return M


@prop
def ShowFrange():
    """Frange dorate dell'orlo: due giri sfalsati, girano col vestito."""
    M = Mesh('ShowFrange')
    for y, rx, rz, h, n, o in ((.545, .284, .223, .09, 34, 0), (.445, .307, .25, .085, 38, .5)):
        M.tube([(rx * m.cos(a), y, rz * m.sin(a)) for a in np.linspace(0, TAU, 37)], .009, 'Ottone', 5)
        for i in range(n):
            a = (i + o) * TAU / n; M.cyl((rx * m.cos(a), y, rz * m.sin(a)), (rx * 1.06 * m.cos(a), y - h * (.86 + .14 * (i % 2)), rz * 1.06 * m.sin(a)), .0085, 'OroLiscio' if i % 3 else 'Ottone', .005, 5)
    return M


@prop
def ShowBracciale():
    """Polsino di brillanti: l'origine sta sotto al gomito, come l'avambraccio."""
    M = Mesh('ShowBracciale'); M.lathe((0, .655, 0), [(.05, 0), (.056, .008), (.056, .052), (.05, .06)], 'Ottone', 18)
    for i in range(10): M.ball((.058 * m.cos(i * TAU / 10), .685, .058 * m.sin(i * TAU / 10)), .011, 'VetroChiaro' if i % 2 else 'NeonPink', 7, 5)
    return M


@prop
def PalcoVip():
    """Palcoscenico del piano VIP al Palace: palco largo, passerella tonda in punta, sipario, arco di lampadine e insegna. Davanti e' -z."""
    M = Mesh('PalcoVip'); H = .5; tip = [(1.35 * m.cos(a), -6.6 + 1.35 * m.sin(a)) for a in np.linspace(-m.pi * .86, -m.pi * .14, 19)]
    o = [(-4.5, 2.4), (-4.5, -1.0), (-4.2, -1.3), (-1.1, -1.3), (-1.1, -5.9)] + tip + [(1.1, -5.9), (1.1, -1.3), (4.2, -1.3), (4.5, -1.0), (4.5, 2.4)]
    M.prism(o, 0, H - .05, 'Grafite'); M.prism([(x * 1.012, z * 1.006) for x, z in o], H - .05, H, 'Lucido')
    for y, r, c in ((.08, .022, 'NeonPink'), (H - .09, .016, 'NeonGold')): M.tube([(x * 1.01, y, z * 1.006 - .012) for x, z in o], r, c, 6)
    for i in range(7): M.box((0, H + .004, -6.4 + i * .8), (1.5, .008, .5), ('NeonPink', 'NeonCyan')[i % 2], .002)
    M.cyl((0, H, 0), (0, H + .006, 0), .95, 'Ottone', n=40); M.cyl((0, H + .004, 0), (0, H + .01, 0), .88, 'Petrolio', n=40)
    # sipario di velluto, a pieghe, con mantovana a festoni e cordoni
    for s in (-1, 1):
        g = [[(s * (1.5 + 3.3 * u), y, 2.24 + .085 * m.sin(u * 62) * (1 - .25 * y / 4)) for u in np.linspace(0, 1, 89)] for y in (H, 1.7, 2.9, 4.05)]; M.sheet(g, 'Velluto', True); M.sheet(g, 'Velluto', True, flip=True)
        M.tube([(s * (1.5 + 3.3 * u), 1.62 - .16 * m.sin(u * m.pi), 2.11) for u in np.linspace(0, 1, 15)], .028, 'Ottone', 6); M.ball((s * 1.55, 1.5, 2.1), (.07, .12, .07), 'Ottone', 10, 8)
    M.box((0, 2.3, 2.34), (3.3, 3.6, .04), 'Petrolio', .005)
    for i in range(6):
        c = -4.05 + i * 1.62; g = [[(c + .81 * u, 4.1 - q * (.24 + .36 * (1 - u * u)), 2.06 + .03 * m.sin(u * 22)) for u in np.linspace(-1, 1, 17)] for q in (0, .5, 1)]; M.sheet(g, 'Rosso', True); M.sheet(g, 'Rosso', True, flip=True); M.tube([(c + .81 * u, 4.1 - .24 - .36 * (1 - u * u), 2.04) for u in np.linspace(-1, 1, 15)], .022, 'Ottone', 5)
    # arco di lampadine e insegna
    arc = lambda r, n: [(r * m.cos(a), 1.75 + r * m.sin(a), 2.22) for a in np.linspace(-.25, m.pi + .25, n)]
    for r, c in ((1.5, 'NeonPink'), (1.32, 'NeonGold')): M.tube(arc(r, 41), .028, c, 6)
    for q in arc(1.41, 23): M.ball((q[0], q[1], 2.19), .036, 'Bulb', 8, 6)
    M.text('VIP', (0, 2.3, 2.16), .62, 'NeonGold', .04); M.text('FORTUNA', (0, 1.72, 2.16), .3, 'NeonPink', .03)
    for s in (-1, 1):
        for i in range(3): w = .9 - .3 * i; M.box((s * (4.5 + w / 2), .08 + .16 * i, 1.0), (w, .16, 1.2), 'Lucido', .01); M.box((s * (4.5 + w - .01), .145 + .16 * i, 1.0), (.03, .02, 1.16), 'NeonGold')
    # americana con i ganci dei fari
    for z in (-1.2, -.94): M.cyl((-4.4, 4.02, z), (4.4, 4.02, z), .022, 'Grafite', n=8)
    for i in range(23): M.cyl((-4.4 + i * .4, 4.02, -1.2 if i % 2 else -.94), (-4.0 + i * .4, 4.02, -.94 if i % 2 else -1.2), .01, 'Grafite', n=5) if i < 22 else None
    for x in (-3.6, 0, 3.6): M.cyl((x, 4.02, -1.07), (x, 4.3, -1.07), .014, 'Grafite', n=6)
    return M


@prop
def PodioVip():
    """Podio tondo per un'artista sola."""
    M = Mesh('PodioVip'); M.lathe((0, 0, 0), [(.95, 0), (.95, .1), (.8, .14), (.8, .42), (.88, .46), (.88, .5), (.01, .5)], 'Lucido', 36)
    for y, r, c in ((.11, .96, 'NeonPink'), (.45, .9, 'NeonGold')): M.tube([(r * m.cos(a), y, r * m.sin(a)) for a in np.linspace(0, TAU, 41)], .02, c, 6)
    for i in range(18): a = i * TAU / 18; M.ball((.81 * m.cos(a), .28, .81 * m.sin(a)), .03, 'Bulb', 7, 5)
    M.cyl((0, .5, 0), (0, .506, 0), .74, 'Petrolio', n=36); return M


@prop
def ShowPiumeOro():
    """Diadema alto: piume avorio e oro, pietra verde."""
    M = Mesh('ShowPiumeOro'); R, D = .176, .172; M.tube([(R * m.cos(a), 1.655 + .03 * m.sin(a), -.01 + D * m.sin(a)) for a in np.linspace(-.25, m.pi + .25, 25)], .014, 'Ottone', 7)
    for l, h, w, c in ((-.75, .22, .042, 'Yellow'), (.75, .22, .042, 'Yellow'), (-.45, .33, .05, 'Avorio'), (.45, .33, .05, 'Avorio'), (-.15, .42, .054, 'Yellow'), (.15, .42, .054, 'Avorio')): piuma(M, l * .12, 1.74, .03 - abs(l) * .03, l, h, w, c)
    M.ball((0, 1.735, .09), (.034, .04, .018), 'NeonGreen', 12, 8); return M


@prop
def ShowCorona():
    """Tiara a raggi: sottile, di brillanti."""
    M = Mesh('ShowCorona'); R, D = .178, .174; P = [(R * m.cos(a), 1.65 + .035 * m.sin(a), -.01 + D * m.sin(a)) for a in np.linspace(-.1, m.pi + .1, 25)]; M.tube(P, .012, 'Ottone', 7)
    for k in range(4, 21, 2):
        x, y, z = P[k]; h = .07 + .15 * m.exp(-((k - 12) / 4.2) ** 2); M.cyl((x, y, z), (x * 1.25, y + h, z * 1.02), .008, 'Ottone', .003, 6); M.ball((x * 1.25, y + h, z * 1.02), .016 if k != 12 else .028, 'VetroChiaro' if k % 4 else 'NeonCyan', 8, 6)
    return M


@prop
def ShowVentaglio():
    """Ventaglio di piume: nasce dalla mano e si apre oltre le dita. Origine come l'avambraccio."""
    M = Mesh('ShowVentaglio'); T = Mesh('t')
    for i in range(7): l = (i - 3) * .36; piuma(T, l * .02, 0, 0, l, .42 - .018 * abs(i - 3), .05, ('Rose', 'Pink', 'Avorio', 'Pink')[abs(i - 3)])
    for s, name in enumerate(T.slots):
        f = [q for q, c in zip(T.f, T.mat) if c == s]; u = sorted({v for q in f for v in q}); ix = {v: k for k, v in enumerate(u)}; M.add([(T.v[v][0], .56 - T.v[v][1], T.v[v][2] + .04) for v in u], [tuple(ix[v] for v in q) for q in f], name)
    M.ball((0, .56, .04), .035, 'Ottone', 10, 8); return M


@prop
def ShowTacco():
    """Sandalo alto: plateau davanti, tacco sottile dietro, cinturino di brillanti. Sta sotto al piede di cinque centimetri."""
    M = Mesh('ShowTacco'); M.prism([(.058 * m.cos(a), .075 + .085 * m.sin(a)) for a in np.linspace(0, TAU, 21)[:-1]], -.05, .004, 'Ottone'); M.cyl((0, -.05, -.035), (0, .004, -.03), .014, 'Ottone', .034, 10)
    M.tube([(.064 * m.cos(a), .135, -.005 + .066 * m.sin(a)) for a in np.linspace(0, TAU, 19)], .011, 'Ottone', 6)
    for i in range(8): a = i * TAU / 8; M.ball((.072 * m.cos(a), .135, -.005 + .074 * m.sin(a)), .01, 'VetroChiaro', 6, 5)
    return M
