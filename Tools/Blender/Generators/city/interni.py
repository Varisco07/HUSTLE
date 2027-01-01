"""Cose per gli interni: stampe incorniciate, tappeti diversi per ogni locale, la parete e l'angolo caffe' della grotta. Il davanti guarda -z."""
import math as m, random
import numpy as np
import props
from props import Mesh, prop
from kit import TAU, rounded
from negozi import slab

STAMPE = ('Stella', 'Pugni', 'Riva', 'Borgo', 'Royal', 'Nives', 'Caffe', 'Festa', 'Tombola', 'Auto', 'Pizza', 'Barba', 'Scossa', 'Menta', 'Famiglia', 'Zietto')


def stampa(M, n, x, y, z, w, tilt=0):
    """Una stampa piatta larga w, centrata in (x, y); tilt: quanto pende, in gradi."""
    i = STAMPE.index(n); c, r = i % 4, i // 4; h = w * 4 / 3; k = .0012; u0, u1, v1, v0 = c / 4 + k, (c + 1) / 4 - k, 1 - r / 4 - k, 1 - (r + 1) / 4 + k
    C, S_ = m.cos(m.radians(tilt)), m.sin(m.radians(tilt)); q = [(x + a * w / 2 * C - b * h / 2 * S_, y + a * w / 2 * S_ + b * h / 2 * C, z) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    M.add(q, [(0, 1, 2, 3)], 'Manifesti', False, orient=False, uvs=[[(u0, v0), (u1, v0), (u1, v1), (u0, v1)]])


def quadro(n, legno, w=.78):
    M = Mesh('Quadro' + n); h = w * 4 / 3; a, b = w / 2 + .055, h / 2 + .055
    M.box((0, 0, .065), (w * .7, h * .7, .1), 'WoodDark')   # attacco al muro
    for s in (-1, 1):
        M.box((0, s * (h / 2 + .02), -.035), (2 * a, .07, .05), legno, .012); M.box((s * (w / 2 + .02), 0, -.035), (.07, 2 * b - .1, .05), legno, .012)
    M.box((0, 0, -.018), (w + .02, h + .02, .012), 'Cream'); stampa(M, n, 0, 0, -.0255, w); M.ball((0, b + .06, -.01), .016, 'Ottone', 8, 6); M.tube([(-.16, b - .01, -.012), (0, b + .06, -.012), (.16, b - .01, -.012)], .004, 'Black', 4)
    return M


for n_, l_ in zip(STAMPE[:14], ('Ottone', 'WoodDark', 'Crema', 'Noce', 'Ottone', 'Ottone', 'Noce', 'Crema', 'Noce', 'Chrome', 'WoodPale', 'WoodDark', 'Chrome', 'WoodPale')):
    props.ALL['Quadro' + n_] = (lambda n=n_, l=l_: quadro(n, l))


def strato(M, pts, y, mat):
    M.prism(pts, y, y + .005, mat)


def giro(r, n=48, k=0, w=0):
    """Tondo, o smerlato con k petali profondi w."""
    return [((r + w * abs(m.sin(k * a / 2)) if k else r) * m.cos(a), (r + w * abs(m.sin(k * a / 2)) if k else r) * m.sin(a)) for a in (i * TAU / n for i in range(n))]


@prop
def TappetoSole():
    """Tondo: il sole a tre cerchi della citta'."""
    M = Mesh('TappetoSole')
    for r, y, c in ((1.45, 0, 'Vino'), (1.3, .004, 'Corallo'), (1.08, .008, 'Ocra'), (.84, .012, 'Crema')):
        strato(M, giro(r, 56), y, c)
    for i in range(12):
        a = i * TAU / 12; strato(M, [(.8 * m.cos(a + t), .8 * m.sin(a + t)) for t in (-.09, .09)] + [(.3 * m.cos(a + .05), .3 * m.sin(a + .05)), (.3 * m.cos(a - .05), .3 * m.sin(a - .05))], .016, 'Corallo')
    strato(M, giro(.26, 28), .016, 'Vino'); return M


@prop
def TappetoOnde():
    """Passatoia a onde, come le cabine e le lavatrici."""
    M = Mesh('TappetoOnde'); strato(M, rounded(-1.5, -.95, 1.5, .95, .16, 6), 0, 'Petrolio'); strato(M, rounded(-1.42, -.87, 1.42, .87, .13, 6), .004, 'Crema')
    for j, c in enumerate(('Turchese', 'Ocra', 'Corallo', 'Turchese', 'Petrolio')):
        y = -.66 + j * .31; f = lambda x: y + .085 * m.sin(x * 4.2 + j * .9); xs = np.linspace(-1.32, 1.32, 34); strato(M, [(x, f(x) - .062) for x in xs] + [(x, f(x) + .062) for x in xs[::-1]], .008, c)
    return M


@prop
def TappetoCarte():
    """Quattro semi su losanghe: viene da un tavolo del Royal."""
    M = Mesh('TappetoCarte'); strato(M, rounded(-1.6, -1.1, 1.6, 1.1, .1, 4), 0, 'Ottone'); strato(M, rounded(-1.52, -1.02, 1.52, 1.02, .08, 4), .004, 'Petrolio')
    strato(M, rounded(-1.38, -.88, 1.38, .88, .06, 4), .008, 'Ottone'); strato(M, rounded(-1.35, -.85, 1.35, .85, .05, 4), .011, 'Petrolio')
    for i, x in enumerate((-.96, -.32, .32, .96)):
        red = i % 2 == 0; strato(M, [(x + .29 * m.cos(a) * 1.0, .66 * m.sin(a)) for a in (k * TAU / 4 for k in range(4))], .015, 'Crema' if red else 'Vino'); c = 'Vino' if red else 'Crema'; y = .019
        if i == 0:      # cuori
            strato(M, [(x + .0085 * 16 * m.sin(t) ** 3, .0085 * (13 * m.cos(t) - 5 * m.cos(2 * t) - 2 * m.cos(3 * t) - m.cos(4 * t))) for t in np.linspace(0, TAU, 30, endpoint=False)], y, c)
        elif i == 1:    # picche
            strato(M, [(x + .0085 * 16 * m.sin(t) ** 3, -.0085 * (13 * m.cos(t) - 5 * m.cos(2 * t) - 2 * m.cos(3 * t) - m.cos(4 * t)) + .02) for t in np.linspace(0, TAU, 30, endpoint=False)], y, c); strato(M, [(x - .06, -.17), (x + .06, -.17), (x, -.02)], y, c)
        elif i == 2:    # quadri
            strato(M, [(x - .11, 0), (x, -.17), (x + .11, 0), (x, .17)], y, c)
        else:           # fiori
            for a, b in ((-.07, -.02), (.07, -.02), (0, .09)):
                strato(M, [(x + a + .07 * m.cos(t), b + .07 * m.sin(t)) for t in np.linspace(0, TAU, 16, endpoint=False)], y + .001 * (a > 0), c)
            strato(M, [(x - .06, -.17), (x + .06, -.17), (x, 0)], y + .002, c)
    for s in (-1, 1):
        for i in range(17):
            M.box((s * 1.65, .006, -1.0 + i * .125), (.11, .008, .035), 'Crema')
    return M


@prop
def TappetoFiore():
    """Tondo smerlato, rosa e crema: da sartoria."""
    M = Mesh('TappetoFiore')
    for r, k, w, y, c in ((1.22, 12, .2, 0, 'Vino'), (1.14, 12, .18, .004, 'Crema'), (.86, 12, .15, .008, 'Pink'), (.56, 8, .13, .012, 'Crema'), (.3, 6, .08, .016, 'Corallo')):
        strato(M, giro(r, 96, k, w), y, c)
    return M


@prop
def TappetoScacchi():
    """Scacchiera da barbiere con la fascia rossa."""
    M = Mesh('TappetoScacchi'); strato(M, rounded(-1.55, -1.05, 1.55, 1.05, .05, 3), 0, 'Vino'); strato(M, rounded(-1.4, -.9, 1.4, .9, .03, 3), .004, 'Crema')
    for i in range(14):
        for j in range(9):
            if (i + j) % 2:
                strato(M, [(-1.4 + i * .2, -.9 + j * .2), (-1.2 + i * .2, -.9 + j * .2), (-1.2 + i * .2, -.7 + j * .2), (-1.4 + i * .2, -.7 + j * .2)], .008, 'Black')
    return M


@prop
def TappetoReale():
    """Ventagli deco, blu e oro: gioielleria e saloni."""
    M = Mesh('TappetoReale'); strato(M, rounded(-1.65, -1.15, 1.65, 1.15, .05, 3), 0, 'Ottone'); strato(M, rounded(-1.58, -1.08, 1.58, 1.08, .04, 3), .004, 'FabricBlue')
    for j in range(4):
        for i in range(5 if j % 2 == 0 else 4):
            x, z = -1.2 + i * .6 + (.3 if j % 2 else 0), .5 - j * .47 + .25
            for r, c in ((.28, 'Ottone'), (.245, 'FabricBlue'), (.19, 'Ottone'), (.16, 'FabricBlue'), (.1, 'Ottone')):
                y = .008 + (.28 - r) * .05 + (3 - j) * .0005; strato(M, [(x + r * m.cos(a), z - .25 + r * m.sin(a)) for a in np.linspace(0, m.pi, 15)], y, c)
    return M


@prop
def PareteZio():
    """La parete dello zio: foto, manifesti, carte inchiodate e il filo rosso che tiene insieme tutto. Assi vecchie su due travi."""
    M = Mesh('PareteZio'); r = random.Random(7)
    for x in (-1.45, 1.45):
        M.box((x, 1.05, .06), (.13, 2.1, .1), 'WoodDark', .02)
    for i in range(7):       # assi storte, di toni diversi
        y = .62 + i * .215; M.box((r.uniform(-.03, .03), y, 0), (3.25 + r.uniform(-.12, .1), .2, .04), ('WoodPale', 'Wood', 'Noce')[i % 3], .012, tilt=(0, r.uniform(-.5, .5)))
        for x in (-1.45, 1.45):
            M.ball((x, y, -.022), .012, 'Iron', 6, 5)
    z = -.027
    stampa(M, 'Zietto', -.02, 1.38, z - .004, .5, 2); stampa(M, 'Famiglia', -1.12, 1.52, z - .002, .42, -4); stampa(M, 'Royal', 1.08, 1.42, z - .002, .5, 3); stampa(M, 'Borgo', -.62, .98, z - .003, .32, 5); stampa(M, 'Festa', .56, 1.0, z - .003, .32, -6); stampa(M, 'Pugni', -1.28, .9, z - .001, .3, 2)
    pins = [(-.02, 1.69), (-1.1, 1.78), (1.06, 1.74), (-.6, 1.17), (.54, 1.19), (-1.28, 1.08)]
    for a, b in ((1, 0), (0, 2), (3, 0), (0, 4), (4, 2), (5, 3)):
        p, q = pins[a], pins[b]; M.tube([(p[0], p[1], z - .02), ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2 - .03, z - .022), (q[0], q[1], z - .02)], .004, 'Rosso', 5)
    for x, y in pins:
        M.cyl((x, y, z - .002), (x, y, z - .02), .005, 'Chrome', n=6); M.ball((x, y, z - .026), .016, 'Ocra', 9, 7)
    # mano di carte a ventaglio, coltellino, banconota portafortuna
    for i in range(4):
        a = -24 + i * 15
        with M.at(.98 + i * .035, .86, z - .004 - i * .003):
            M.box((.0, .09, 0), (.1, .15, .003), 'Crema', tilt=(0, -a)); M.ball((m.sin(m.radians(a)) * .09, .09 * m.cos(m.radians(a)), -.003), (.018, .018, .002), ('Rosso', 'Black')[i % 2], 8, 6)
    M.box((.05, .74, z - .003), (.26, .12, .003), 'Petrolio', tilt=(0, 3)); M.lathe((0, 0, 0), [(.001, 0), (.001, .001)], 'Crema', 6)
    with M.at(.05, .74, z - .006):
        M.prism([(.04 * m.cos(a), .04 * m.sin(a)) for a in np.linspace(0, TAU, 18, endpoint=False)], -.002, 0, 'Crema', 'z')
    # lampada a braccio che la illumina
    M.tube([(1.45, 2.1, .02), (1.45, 2.24, -.1), (1.2, 2.3, -.42), (.9, 2.24, -.55)], .014, 'Iron', 7); M.lathe((.88, 2.1, -.56), [(.13, 0), (.12, .04), (.05, .13), (.03, .17)], 'Petrolio', 20); M.ball((.88, 2.12, -.56), .055, 'Bulb', 12, 8)
    M.solid((0, 1.1, .03), (3.3, 2.2, .2)); return M


@prop
def AngoloCaffe():
    """L'angolo di Zia Rosa: cassa rovesciata, fornelletto con la moka, due tazzine, lo sgabello e la radio a transistor."""
    M = Mesh('AngoloCaffe')
    for y in (.1, .3, .5):   # cassa di assi
        for s in (-1, 1):
            M.box((0, y, s * .27), (.94, .15, .025), 'WoodPale', .008); M.box((s * .46, y, 0), (.025, .15, .54), 'WoodPale', .008)
    M.box((0, .61, 0), (1.04, .035, .62), 'Wood', .012); M.prism([(-.44, -.29), (.36, -.31), (.42, .24), (-.38, .28)], .628, .633, 'Corallo')
    for i in range(6):
        for j in range(4):
            if (i + j) % 2: M.box((-.34 + i * .135, .6345, -.2 + j * .135), (.13, .002, .13), 'Crema')
    # fornelletto e moka
    M.lathe((-.2, .634, .02), [(.13, 0), (.13, .03), (.1, .05), (.1, .065)], 'Petrolio', 22); M.box((-.2, .705, .02), (.2, .008, .014), 'Iron'); M.lathe((-.2, .69, .02), [(.05, 0), (.055, .008), (.03, .01)], 'NeonGold', 14)
    k = [(.07, 0), (.068, .03), (.045, .085), (.05, .09), (.072, .17), (.06, .185), (.012, .2)]; M.lathe((-.2, .715, .02), k, 'Chrome', 8); M.ball((-.2, .925, .02), .016, 'Black', 8, 6); M.tube([(-.135, .88, .02), (-.08, .875, .02), (-.075, .8, .02)], .011, 'Black', 6)
    for x, z in ((.06, -.14), (.24, -.05)):
        M.lathe((x, .636, z), [(.055, 0), (.06, .006), (.02, .007)], 'Crema', 18); M.lathe((x, .643, z), [(.02, 0), (.034, .012), (.038, .045), (.033, .045), (.03, .036), (.001, .034)], 'Crema', 18); M.lathe((x, .676, z), [(.001, 0), (.031, .001)], 'WoodDark', 16)
    # radio a transistor
    with M.at(.34, .636, .14, -18):
        slab(M, -.13, 0, .13, .16, -.035, .035, 'Corallo', .025); M.box((-.045, .08, -.037), (.12, .11, .006), 'Crema', .004)
        for i in range(5): M.box((-.09 + i * .0225, .08, -.041), (.008, .09, .003), 'WoodDark')
        M.cyl((.075, .11, -.034), (.075, .11, -.046), .026, 'Ottone', n=16); M.box((.075, .045, -.037), (.07, .03, .005), 'Bulb'); M.tube([(.11, .16, .01), (.17, .42, .02)], .003, 'Chrome', 4)
    # sgabello
    with M.at(.12, 0, -.72):
        M.lathe((0, .4, 0), [(.17, 0), (.175, .015), (.17, .05), (.05, .055)], 'Noce', 22)
        for i in range(3):
            a = i * TAU / 3 + .4; M.cyl((.1 * m.cos(a), .4, .1 * m.sin(a)), (.17 * m.cos(a), 0, .17 * m.sin(a)), .018, 'WoodDark', n=8)
    M.solid((0, .32, 0), (1.04, .64, .62)); return M
