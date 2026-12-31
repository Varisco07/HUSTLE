"""La festa in piazza e il quartiere che cambia: luminarie, strumenti della banda, banco della tombola, stendardi, cartelli del Barone. Il davanti guarda -z."""
import math as m
import numpy as np
from props import prop, Mesh
from kit import TAU, rounded, arch


def cups(M, y, z, k=1.):
    """Lo stemma della banda: tre bicchieri capovolti e la pallina."""
    for x, h in ((-.17, 0), (0, .07), (.17, 0)):
        M.prism([((x + a) * k, y + (b + h) * k) for a, b in ((-.075, 0), (.075, 0), (.052, .17), (-.052, .17))], z - .008, z, 'Crema', 'z')
        M.prism([((x + a) * k, y + (b + h) * k) for a, b in ((-.071, .04), (.071, .04), (.066, .075), (-.066, .075))], z - .012, z, 'Corallo', 'z')
    M.ball((0, y - .07 * k, z - .01), (.045 * k, .045 * k, .015), 'Rosso', 12, 8)


def bow_(R, a, b, y0, k=1., n=20):
    return [(R * m.cos(t), y0 + R * k * m.sin(t), 0) for t in np.linspace(a, b, n)]


@prop
def Luminaria():
    """Arco delle feste di paese: legno bianco, archi, rosoni e centinaia di lampadine. Ci si passa sotto."""
    M = Mesh('Luminaria')
    for s in (-1, 1):
        for x in (3.3, 3.95):
            M.box((s * x, 2.1, 0), (.09, 4.2, .09), 'Crema', .01)
        for i in range(6):   # tralicci coi fiori di luce
            y = .5 + i * .68; M.tube([(s * 3.3, y - .3, 0), (s * 3.95, y + .3, 0)], .02, 'Crema', 5); M.tube([(s * 3.95, y - .3, 0), (s * 3.3, y + .3, 0)], .02, 'Crema', 5)
            M.lathe((s * 3.625, y, -.05), [(.0, 0)] + [(.02, 0)], 'Crema', 6)
            for k in range(8):
                a = k * TAU / 8; M.ball((s * 3.625 + .17 * m.cos(a), y + .17 * m.sin(a), -.055), .032, ('NeonRed', 'NeonGold')[k % 2], 7, 5)
            M.ball((s * 3.625, y, -.06), .05, 'NeonGreen', 8, 6)
        M.box((s * 3.62, .06, 0), (1.0, .12, .5), 'Petrolio', .02); M.solid((s * 3.62, 1.5, 0), (.8, 3, .2))
        for i in range(17):
            for x in (3.24, 4.01):
                M.ball((s * x, .3 + i * .24, -.03), .028, 'Bulb', 6, 5)
    for R, n, c in ((3.95, 46, 'Bulb'), (3.3, 38, 'NeonGold')):
        M.tube(bow_(R, 0, m.pi, 4.2, .62, 32), .045, 'Crema', 6)
        for i in range(n + 1):
            t = m.pi * i / n; M.ball((R * m.cos(t), 4.2 + R * .62 * m.sin(t), -.06), .032, c, 6, 5)
    for i in range(9):       # rosoni nella fascia dell'arco
        t = m.pi * (i + .5) / 9; x, y = 3.62 * m.cos(t), 4.2 + 3.62 * .62 * m.sin(t)
        for k in range(6):
            a = k * TAU / 6; M.ball((x + .16 * m.cos(a), y + .16 * m.sin(a), -.06), .036, ('NeonRed', 'NeonCyan', 'NeonGreen')[i % 3], 7, 5)
        M.ball((x, y, -.07), .055, 'NeonGold', 8, 6)
    # corona in cima e raggiera sotto l'arco
    for k in range(11):
        t = m.pi * k / 10; a, b = (.42 * m.cos(t), 6.72 + .42 * m.sin(t)), ((.95 if k % 2 == 0 else .7) * m.cos(t), 6.72 + (.95 if k % 2 == 0 else .7) * m.sin(t))
        M.tube([(*a, 0), (*b, 0)], .022, 'Crema', 5); M.ball((*b, -.03), .05, 'NeonGold' if k % 2 == 0 else 'NeonRed', 8, 6)
    M.tube(bow_(.42, 0, m.pi, 6.72, 1, 14), .025, 'Crema', 5)
    M.tube([(-3.3, 4.2, 0), (3.3, 4.2, 0)], .035, 'Crema', 6)
    for i in range(27):
        x = -3.2 + i * 6.4 / 26; y = 4.2 - .22 * abs(m.sin(i * m.pi / 4.333)); M.ball((x, y - .05, -.03), .03, ('Bulb', 'NeonCyan')[i % 2], 6, 5)
    for k in range(1, 12):
        t = m.pi * k / 12; M.tube([(1.0 * m.cos(t), 4.2 + .62 * m.sin(t), 0), (3.25 * m.cos(t), 4.2 + 3.25 * .62 * m.sin(t), 0)], .016, 'Crema', 5)
        for q in (.45, .7):
            r = 1.0 + 2.25 * q; M.ball((r * m.cos(t), 4.2 + r * .62 * m.sin(t), -.03), .03, 'Bulb', 6, 5)
    M.text('FESTA', (0, 4.47, -.05), .42, 'NeonGold', .04); M.text('FESTA', (0, 4.47, .05), .42, 'NeonGold', .04, yaw=180); return M


def wire(name, L, sag, n):
    """Filo di lampadine e bandierine lungo x, con la pancia in mezzo."""
    M = Mesh(name); at = lambda u: (-L / 2 + L * u, -sag * 4 * u * (1 - u), 0)
    M.tube([at(i / 24) for i in range(25)], .012, 'Black', 4); tone = ('Corallo', 'Crema', 'Petrolio', 'Ocra')
    for i in range(n):
        x, y, _ = at((i + .5) / n)
        if i % 2 == 0:
            M.cyl((x, y, 0), (x, y - .07, 0), .018, 'Black', n=6); M.ball((x, y - .13, 0), .06, ('Bulb', 'NeonGold')[i // 2 % 2], 9, 7)
        else:
            for f in (False, True):
                M.sheet([[(x - .11, y, .003 if f else -.003), (x + .11, y, .003 if f else -.003)], [(x - .012, y - .3, .003 if f else -.003), (x + .012, y - .3, .003 if f else -.003)]], tone[i // 2 % 4], False, flip=f)
    return M


@prop
def FiloLuci():
    return wire('FiloLuci', 9, .55, 29)


@prop
def FiloCorto():
    return wire('FiloCorto', 5, .3, 17)


@prop
def Tromba():
    """Tromba tenuta davanti alla bocca: bocchino nell'origine, campana verso +z."""
    M = Mesh('Tromba'); M.lathe((0, 0, 0), [(.02, 0), (.02, .001)], 'Ottone', 8)
    M.tube([(0, 0, 0), (0, 0, .34)], .011, 'Ottone', 8); M.ball((0, 0, 0), (.022, .022, .012), 'Ottone', 10, 6)
    M.tube([(0, 0, .12), (0, -.03, .1), (0, -.085, .12), (0, -.09, .2), (0, -.085, .3), (0, -.03, .34), (0, 0, .33)], .011, 'Ottone', 8)
    for i in range(3):
        z = .17 + i * .04; M.cyl((0, -.11, z), (0, .035, z), .016, 'Ottone', n=10); M.cyl((0, .035, z), (0, .065, z), .006, 'Chrome', n=6); M.cyl((0, .065, z), (0, .072, z), .014, 'Crema', n=10)
    prof = [(.011, .33), (.014, .4), (.022, .46), (.04, .5), (.07, .525), (.082, .53)]
    ring = [[(r * m.cos(a), r * m.sin(a), z) for a in np.linspace(0, TAU, 21)] for r, z in prof]; M.sheet(ring, 'Ottone', flip=True); M.sheet([[(x * .95, y * .95, z + .003) for x, y, z in q] for q in ring], 'Ocra'); return M


@prop
def Contrabbasso():
    """Contrabbasso in piedi: si suona da dietro, la faccia guarda -z."""
    M = Mesh('Contrabbasso'); half = [(0, .16), (.2, .17), (.29, .28), (.29, .42), (.19, .56), (.17, .66), (.23, .8), (.21, .94), (.09, 1.03), (.035, 1.06)]
    P = half + [(-x, y) for x, y in half[::-1] if x > 0]; M.prism(P, -.09, .09, 'Noce', 'z'); M.prism([(x * .93, .6 + (y - .6) * .95) for x, y in P], -.1, -.088, 'WoodPale', 'z')
    for s in (-1, 1):
        M.tube([(s * .115, .74, -.103), (s * .09, .7, -.104), (s * .115, .62, -.104), (s * .14, .54, -.104), (s * .115, .5, -.103)], .008, 'Black', 5)
    M.box((0, 1.28, -.03), (.045, .56, .05), 'WoodDark', .01); M.box((0, 1.1, -.075), (.055, .86, .02), 'Black', .005); M.lathe((0, 1.56, -.03), [(.02, 0), (.05, .03), (.05, .09), (.0, .13)], 'Noce', 12)
    for s in (-1, 1):
        for y in (1.48, 1.55):
            M.cyl((s * .02, y, -.03), (s * .085, y, -.03), .01, 'Ottone', n=6); M.ball((s * .095, y, -.03), (.012, .02, .02), 'Ottone', 8, 5)
    M.box((0, .5, -.13), (.13, .11, .015), 'WoodPale', .004); M.prism([(-.045, .22), (.045, .22), (.03, .42), (-.03, .42)], -.125, -.105, 'Black', 'z'); M.cyl((0, 0, 0), (0, .17, 0), .009, 'Chrome', n=6)
    for i in range(4):
        x = -.021 + i * .014; M.tube([(x, .4, -.128), (x, .555, -.145), (x * .8, 1.5, -.088)], .0022, 'Chrome', 4)
    return M


@prop
def BancoTombola():
    """Banco della tombola: tabellone coi novanta numeri, paniere, cartelle e fagioli."""
    M = Mesh('BancoTombola')
    M.prism(rounded(-1.15, -.42, 1.15, .42, .1, 5), .78, .84, 'Noce'); M.prism(rounded(-1.12, -.39, 1.12, .39, .09, 5), .84, .85, 'FabricRed')
    n = 24
    for i in range(n):       # tovaglia a pieghe
        a, b = -1.13 + 2.26 * i / n, -1.13 + 2.26 * (i + 1) / n; z = -.41 - .02 * (i % 2); mt = 'FabricRed' if i % 2 else 'Crema'
        g = [[(a, .82, z), (b, .82, -.41 - .02 * ((i + 1) % 2))], [(a, .2, z - .02), (b, .2, -.43 - .02 * ((i + 1) % 2))]]
        M.sheet(g, mt, False, flip=True); M.sheet([[(x, y, q + .004) for x, y, q in l] for l in g], mt, False)
        if i % 2 == 0:
            M.ball(((a + b) / 2, .19, z - .02), .025, 'Ottone', 6, 5)
    for x, z in ((-1.02, -.3), (1.02, -.3), (-1.02, .3), (1.02, .3)):
        M.box((x, .4, z), (.08, .8, .08), 'WoodDark', .01)
    # tabellone dietro, inclinato: decine a colori alterni
    for x in (-1.0, 1.0):
        M.box((x, 1.45, .4), (.07, 1.35, .07), 'WoodDark', .01)
    M.box((0, 1.72, .4), (2.2, 1.28, .05), 'Petrolio', .02); M.box((0, 1.72, .37), (2.1, 1.18, .02), 'Crema')
    for k in range(90):
        c, r = k % 10, k // 10; x, y = -.945 + c * .21, 2.21 - r * .1225
        M.box((x, y, .358), (.19, .108, .006), ('Ocra', 'Corallo')[(c // 5 + r // 3) % 2]); M.text(str(k + 1), (x, y, .352), .085, 'Vino' if (c // 5 + r // 3) % 2 == 0 else 'Crema', .004)
    M.prism([(-1.12, 2.36), (1.12, 2.36), (.85, 2.6), (0, 2.72), (-.85, 2.6)], .34, .44, 'Vino', 'z'); M.text('TOMBOLA', (0, 2.49, .33), .24, 'NeonGold', .03)
    for i in range(13):
        M.ball((-1.08 + i * .18, 2.35, .33), .03, 'Bulb', 7, 5)
    # paniere di vimini coi numeri
    for i in range(7):
        q = .13 + .012 * i; M.tube([((q) * m.cos(a), .87 + i * .028, -.05 + q * m.sin(a)) for a in np.linspace(0, TAU, 25)], .015, 'WoodPale' if i % 2 else 'Ocra', 5)
    M.tube([(.2 * m.cos(a), 1.04 + .24 * m.sin(a), -.05) for a in np.linspace(0, m.pi, 14)], .014, 'WoodPale', 6); M.lathe((0, .86, -.05), [(.0, .15), (.18, .13)], 'WoodDark', 16)
    for i in range(9):
        a = i * 2.4; q = .13 * m.sqrt(i / 9); M.cyl((q * m.cos(a), .99, -.05 + q * m.sin(a)), (q * m.cos(a), 1.015, -.05 + q * m.sin(a)), .026, 'Crema', n=12)
    for x, z, q in ((-.7, -.15, 8), (-.42, .08, -12), (.55, -.12, -7), (.85, .06, 14)):
        with M.at(x, .853, z, q):
            M.box((0, .004, 0), (.27, .008, .12), 'Crema'); [M.box((-.104 + c * .026, .009, -.036 + r * .036), (.02, .002, .028), 'Corallo') for r in range(3) for c in range(9) if (c * 2 + r) % 9 < 5]
    for i in range(14):
        M.ball((.28 + .05 * m.cos(i * 2.4) * m.sqrt(i / 5), .86, .14 + .05 * m.sin(i * 2.4) * m.sqrt(i / 5)), (.014, .009, .01), 'Crema', 6, 4)
    M.solid((0, .42, 0), (2.3, .84, .86)); M.solid((0, 1.7, .4), (2.2, 1.8, .1)); return M


@prop
def Stendardo():
    """Due drappi della banda appesi al lampione: l'origine e' il palo."""
    M = Mesh('Stendardo'); M.lathe((0, 2.72, 0), [(.1, 0), (.1, .1), (.075, .1)], 'Ottone', 14)
    for s in (-1, 1):
        M.cyl((s * .07, 2.77, 0), (s * .74, 2.77, 0), .016, 'Ottone', n=8); M.ball((s * .76, 2.77, 0), .035, 'Ottone', 10, 7)
        poly = [(-.27, 0), (.27, 0), (.27, -.72), (0, -.88), (-.27, -.72)]
        for f, z in ((-1, -.006), (1, .006)):
            with M.at(s * .41, 2.75, 0, 0 if f < 0 else 180):
                M.prism(poly, -.006, 0, 'Vino', 'z'); M.prism([(x * .9, y * .97 - .02) for x, y in poly], -.009, -.005, 'Ocra', 'z'); M.prism([(x * .82, y * .94 - .035) for x, y in poly], -.012, -.008, 'Vino', 'z')
                cups(M, -.5, -.014, .8)
                for k in range(5):
                    M.box((-.16 + k * .08, -.14 + .03 * m.sin(k * m.pi / 4), -.013), (.045, .045, .004), 'Ocra')
        for x in (-.2, 0, .2):
            M.cyl((s * .41 + x, 2.735, 0), (s * .41 + x, 2.8, 0), .025, 'Ottone', n=8)
    return M


@prop
def CartelloBarone():
    """Cavalletto nero e oro: il locale e' in vendita, ma si passa dal Barone."""
    M = Mesh('CartelloBarone')
    for f in (0, 180):
        with M.at(0, 0, 0, f):
            with M.at(0, 0, -.1):
                M.box((0, .62, 0), (.74, 1.14, .035), 'WoodDark', .012); M.box((0, .64, -.02), (.66, 1.02, .012), 'Black'); M.box((0, .64, -.026), (.6, .96, .006), 'Ottone'); M.box((0, .64, -.03), (.575, .935, .006), 'Black')
                M.prism([(-.15, .9), (.15, .9), (.15, .925), (.1, .925), (.115, 1.07), (-.115, 1.07), (-.1, .925), (-.15, .925)], -.042, -.034, 'Ottone', 'z'); M.prism([(-.1, .93), (.1, .93), (.102, .955), (-.102, .955)], -.045, -.036, 'Vino', 'z')
                M.text('VENDESI', (0, .77, -.04), .12, 'Crema', .008); M.box((0, .66, -.037), (.42, .008, .004), 'Ottone'); M.text('si tratta con', (0, .57, -.04), .062, 'Crema', .006); M.text('IL BARONE', (0, .45, -.04), .095, 'Ottone', .008); M.text('e solo con lui', (0, .31, -.04), .06, 'Crema', .006)
    M.box((0, 1.2, 0), (.8, .04, .28), 'Ottone', .012); M.box((0, .03, 0), (.86, .06, .34), 'WoodDark', .012); M.solid((0, .6, 0), (.74, 1.2, .3)); return M
