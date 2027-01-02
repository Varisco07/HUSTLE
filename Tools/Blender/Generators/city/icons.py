"""Icone dell'inventario: piccoli modelli fotografati su fondo trasparente."""
import math as m, random
import bpy
import numpy as np
import preview, surfaces
import props  # noqa: F401  carica prima tutti i modelli, cosi' le etichette sono pronte
from kit import Mesh, TAU, rounded


def cups():
    """Tre bicchieri smaltati e la pallina: gli stessi del banco, in grande."""
    import props
    M = Mesh('cups')
    for x, z in ((-.62, .25), (.62, .25), (0, -.45)):
        paste_(M, props.ALL['Bicchiere'](), (x, 0, z), 10)
    paste_(M, props.ALL['PallinaRossa'](), (.95, 0, -.75), 10)
    return M


def paste_(M, N, at, s=1.):
    """Copia un modello gia' fatto dentro un altro."""
    for k, mt in enumerate(N.slots):
        f = [i for i in range(len(N.f)) if N.mat[i] == k]; used = sorted({a for i in f for a in N.f[i]}); ix = {a: b for b, a in enumerate(used)}
        with M.at(*at, 0, s):
            uv = [N.uv[i] for i in f]; M.add([N.v[a] for a in used], [tuple(ix[a] for a in N.f[i]) for i in f], mt, [N.smooth[i] for i in f], orient=False, uvs=uv if all(uv) else None)


def coffee():
    """Caffe' da asporto Tosto, coperchio marrone."""
    from negozi import label
    M = Mesh('coffee'); R = lambda y: .42 + .17 * y / 1.36
    M.lathe((0, 0, 0), [(.41, 0), (R(.04), .03), (R(1.36), 1.36)], 'Crema', 34)
    for lo, hi, mt in ((0, .4, 'Vino'), (.4, .75, 'Rosso'), (.75, 1, 'Ocra')):   # onde in basso, tutt'attorno
        T = [k * TAU / 48 for k in range(49)]; M.sheet([[(q * m.cos(a), y, q * m.sin(a)) for a, y, q in ((a, .02 + (.2 + .12 * m.sin(2 * a)) * k, R(.02 + (.2 + .12 * m.sin(2 * a)) * k) + .004) for a in T)] for k in (lo, hi)], mt, True)
    M.lathe((0, 1.34, 0), [(.6, 0), (.65, .02), (.65, .1), (.6, .13), (.565, .15), (.54, .3), (.5, .32), (.47, .28), (.02, .27)], 'Caffe', 34)
    for q in (0, 180):
        with M.at(yaw=q):
            label(M, 's_Tosto', (0, .74, 0), .62, .86, R(.74) + .008, cone=-.125)
    return M


def crowbar():
    M = Mesh('crowbar'); pts = [(-.95, .1), (-.8, .22), (.5, 1.5), (.7, 1.64), (.9, 1.6), (1.03, 1.42), (1.06, 1.2)]
    M.tube([(x, y, 0) for x, y in pts], .1, 'Vino', 6)
    for a, b, mt in ((.02, .1, 'Crema'), (.1, .18, 'Orange'), (.18, .26, 'Ocra')):
        M.tube([(-.8 + 1.3 * u, .22 + 1.28 * u, 0) for u in (.62 + a, .62 + b)], .106, mt, 6)
    M.prism([(-1.2, -.1), (-1.12, -.16), (-.86, .08), (-.76, .26), (-.9, .2)], -.14, .14, 'Steel', 'z')
    for s in (-1, 1):
        M.prism([(.95, 1.24), (1.16, 1.24), (1.2, .92), (1.13, .86)], s * .08 - .045, s * .08 + .045, 'Steel', 'z')
    return M


def cutter():
    M = Mesh('cutter'); D = np.array((m.cos(m.radians(38)), m.sin(m.radians(38)))); P = lambda t, o=0.: (-.7 + D[0] * t - D[1] * o, .3 + D[1] * t + D[0] * o, 0)
    for a, b, q0, q1 in ((.62, .8, .13, .15), (.8, 1.2, .15, .2), (1.2, 1.7, .2, .22), (1.7, 1.95, .22, .17), (1.95, 2.03, .17, .06)):
        M.cyl(P(a), P(b), q0, 'Noce', q1, 20)
    for a, b, mt in ((.9, 1.02, 'Ocra'), (1.02, 1.14, 'Orange')):
        M.cyl(P(a), P(b), .175 + (a - .9) * .12, mt, .19 + (a - .9) * .12, 20)
    M.cyl(P(.42), P(.64), .15, 'Ottone', n=20); q = [P(-.06, -.12), P(.0, .14), P(.44, .1), (P(.44, -.1))]; M.prism([(x, y) for x, y, _ in q], -.1, .1, 'Ottone', 'z')
    c = P(.02, -.08); M.cyl((c[0], c[1], -.05), (c[0], c[1], .05), .16, 'Chrome', n=28); M.cyl((c[0], c[1], -.12), (c[0], c[1], .12), .035, 'Steel', n=12); e = P(.24); M.cyl((e[0], e[1], -.105), (e[0], e[1], -.12), .05, 'Steel', n=14)
    return M


def loot():
    M = Mesh('loot'); n = 40
    prof = [(.02, 0), (.72, .02), (.86, .16), (.9, .42), (.8, .74), (.56, 1.0), (.34, 1.14), (.26, 1.2), (.3, 1.28), (.46, 1.44), (.5, 1.52), (.4, 1.5), (.2, 1.34), (.02, 1.3)]
    g = [[(q * (1 + (.05 if .5 < y < 1.3 else .02 if y <= .5 else .12) * m.cos(9 * a + y * 3)) * m.cos(a), y + (.05 * m.sin(5 * a) if y > 1.35 else 0), .9 * q * (1 + (.05 if .5 < y < 1.3 else .02 if y <= .5 else .12) * m.cos(9 * a + y * 3)) * m.sin(a)) for a in [k * TAU / n for k in range(n + 1)]] for q, y in prof]
    M.sheet(g, 'Vino', True); M.sheet([[(x * .965, y + .014, z * .965) for x, y, z in q] for q in g[7:]], 'Vino', True, flip=True)
    for k, mt in enumerate(('Crema', 'Orange', 'Ocra')):   # onda sul sacco
        p = [(x, .06 + .5 * u ** 1.6 - k * .085 + .16, -.9 * .93 * m.sqrt(max(0, 1 - (x / .92) ** 2)) * (1 - .1 * u)) for u, x in [(i / 9, -.12 + .82 * i / 9) for i in range(10)]]; M.tube(p, .042, mt, 6)
    M.tube([(.31 * m.cos(a), 1.2, .29 * m.sin(a)) for a in [k * TAU / 24 for k in range(25)]], .045, 'Hay', 8); M.tube([(.02, 1.2, -.31), (.1, 1.0, -.5), (.08, .82, -.66)], .035, 'Hay', 7); M.tube([(.0, 1.2, -.31), (-.1, 1.02, -.5), (-.14, .88, -.62)], .035, 'Hay', 7)
    for c in ((.08, .8, -.67), (-.14, .86, -.63)):
        M.ball(c, .055, 'Hay', 10, 7)
    return M


def key():
    from negozi import label
    M = Mesh('key'); M.tube([(.34 * m.cos(a), 1.55 + .34 * m.sin(a), 0) for a in [k * TAU / 28 for k in range(29)]], .04, 'Ottone', 8)
    for i, yaw in enumerate((-34, -16, 4)):   # tre chiavi a ventaglio
        a = m.radians(yaw); c, s = m.cos(a), m.sin(a); T = lambda x, y: (-.12 + x * c - y * s, 1.25 + x * s + y * c); z = -.05 + i * .06; O = [T(.19 * m.cos(q), -.12 + .19 * m.sin(q)) for q in [k * TAU / 20 for k in range(20)]]
        M.prism(O, z - .02, z + .02, 'Ottone', 'z'); M.prism([T(*p) for p in ((-.055, -.28), (.055, -.28), (.055, -.55), (.09, -.6), (.05, -.66), (.09, -.74), (.05, -.82), (.05, -.98), (0, -1.05), (-.055, -.98))], z - .018, z + .018, 'Ottone', 'z')
    E = [(.52 + .3 * m.cos(a), .82 + .42 * m.sin(a)) for a in [k * TAU / 32 for k in range(32)]]; M.prism(E, -.05, .05, 'Ottone', 'z'); label(M, 'a_sette', (.52, .82, -.053), .57, .8); M.tube([(.3, 1.3, 0), (.42, 1.28, 0), (.5, 1.18, 0)], .03, 'Ottone', 7)
    return M


def cash():
    M = Mesh('cash')
    for k in range(3):
        with M.at((k - 1) * .06, k * .24, 0, (k - 1) * 7):
            M.box((0, .11, 0), (1.9, .2, .95), 'Green', .03)
            M.box((0, .11, 0), (.36, .21, .97), 'Cream', .01)
    M.box((0, .725, 0), (1.5, .012, .62), 'Leaf1', .004)
    M.cyl((0, .73, 0), (0, .745, 0), .22, 'Cream', n=28)
    return M


def trophy():
    M = Mesh('trophy')
    M.lathe((0, 0, 0), [(.5, 0), (.5, .16), (.36, .2), (.12, .34), (.1, .62), (.3, .74), (.56, 1.1), (.62, 1.62), (.55, 1.62), (.48, 1.12), (.05, .8)], 'Gold', 36)
    for s in (-1, 1):
        M.tube([(s * (.58 + .3 * m.sin(i * m.pi / 8)), 1.5 - i * .075, 0) for i in range(9)], .05, 'Gold', 8)
    M.text('1', (0, 1.28, -.6), .5, 'Red', .05)
    M.box((0, .02, 0), (1.1, .12, 1.1), 'WoodDark', .03)
    return M


def news():
    M = Mesh('news')
    for i in range(3):
        M.box((.03 * i, i * .05, .02 * i), (1.5, .05, 1.9), 'White', .01)
    M.box((.06, .14, .72), (1.2, .012, .24), 'Black')
    M.box((-.24, .14, .2), (.6, .012, .6), 'Red')
    for i in range(5):
        M.box((.4, .14, .42 - i * .13), (.5, .01, .05), 'StoneDark')
        M.box((.06, .14, -.3 - i * .13), (1.2, .01, .05), 'StoneDark')
    return M


def crown():
    M = Mesh('crown')
    M.lathe((0, 0, 0), [(.66, 0), (.72, .05), (.72, .28), (.66, .33)], 'Gold', 36)
    for i in range(8):
        a = i * TAU / 8
        x, z = .69 * m.cos(a), .69 * m.sin(a)
        M.cyl((x, .3, z), (x * 1.14, .95, z * 1.14), .15, 'Gold', .02, 8)
        M.ball((x * 1.15, .98, z * 1.15), .075, ['Red', 'Blue'][i % 2], 12, 8)
        M.ball((x * 1.06, .17, z * 1.06), .06, ['Green', 'Red'][i % 2], 10, 7)
    M.ball((0, .32, 0), (.6, .36, .6), 'FeltRed', 22, 12)
    return M


THINGS = ['SlotMachine', 'BancoValigette', 'ValigettaVuota', 'AreaVip', 'BlackjackTable', 'RouletteTable', 'BaccaratTable', 'Bar', 'Palm', 'Sofa', 'Chandelier', 'Jukebox', 'Statue', 'Aquarium', 'Parcel2', 'DiceTable', 'PokerTable', 'FortuneWheel', 'SlotCrate', 'Scooter', 'Skateboard', 'Van', 'Fridge', 'Mannequin', 'Showcase', 'Mattress', 'Bed', 'Stove', 'Safe', 'CarCity', 'CarClassic', 'CarSport', 'CarSpider', 'CarLimo', 'Apetta']


def cornetto():
    M = Mesh('cornetto')
    for i in range(9):
        a = m.radians(-20 + i * 27.5); q = 1 - abs(i - 4) / 5.2
        M.ball((.72 * m.cos(a), .55 + .06 * q, .72 * m.sin(a) - .3), (.2 + .17 * q, .16 + .2 * q, .2 + .17 * q), 'Orange' if i % 2 else 'WoodPale', 16, 11)
    M.lathe((0, 0, 0), [(1.05, 0), (1.15, .1), (1.1, .12)], 'White', 36)
    return M


def spritz():
    M = Mesh('spritz'); M.lathe((0, 0, 0), [(.46, 0), (.45, .04), (.1, .08), (.06, .14), (.06, .5), (.1, .58)], 'Pane', 34); M.lathe((0, .56, 0), [(.1, 0), (.36, .12), (.54, .34), (.57, .56), (.5, .84), (.44, 1.0)], 'Pane', 36); M.lathe((0, .6, 0), [(.08, 0), (.33, .1), (.5, .3), (.54, .52), (.51, .62), (.02, .62)], 'TuboArancio', 34)
    for x, y, z, a in ((-.17, 1.16, -.16, 20), (.16, 1.2, -.02, 50), (-.04, 1.14, .2, 75)):
        with M.at(x, y, z, a):
            M.box((0, 0, 0), (.28, .26, .28), 'VetroChiaro', .05, tilt=(14, 10))
    with M.at(.42, 1.5, -.08, 0):   # fetta d'arancia sul bordo
        M.cyl((0, 0, -.035), (0, 0, .035), .3, 'Orange', n=30); M.cyl((0, 0, -.04), (0, 0, .04), .27, 'Crema', n=30)
        for k in range(8):
            a0 = k * TAU / 8 + .06; M.prism([(.03 * m.cos(a0 + .33), .03 * m.sin(a0 + .33))] + [(.245 * m.cos(a0 + q * .67), .245 * m.sin(a0 + q * .67)) for q in (0, .33, .66, 1)], -.044, .044, 'Citrus', 'z')
    M.cyl((-.12, .9, 0), (-.34, 1.95, .1), .035, 'Vino', n=8)
    return M


def energy():
    """Lattina Scossa."""
    from negozi import label
    M = Mesh('energy'); M.lathe((0, 0, 0), [(.4, 0), (.5, .1), (.5, 1.42), (.42, 1.6)], 'Orange', 38); M.lathe((0, 0, 0), [(.41, -.004), (.46, .04)], 'Chrome', 38); M.lathe((0, 1.58, 0), [(.44, 0), (.44, .06), (.39, .07), (.38, .03), (.02, .03)], 'Chrome', 38); M.tube([(.1 * m.cos(a), 1.625, -.08 + .13 * m.sin(a)) for a in [k * TAU / 16 for k in range(17)]], .018, 'Chrome', 6)
    for q in (0, 180):
        with M.at(yaw=q):
            label(M, 'm_scossa', (0, .78, 0), .93, 1.44, .506)
    return M


def panino():
    """Panino imbottito nella carta."""
    from negozi import label
    M = Mesh('panino'); r = random.Random(4)
    M.soft((.12, .2, 0), (1.9, .36, 1.0), 'Bread', .5); M.soft((.12, .92, 0), (1.9, .62, 1.02), 'Crust', .62)
    for x in (.35, .65, .95):
        M.tube([(x - .1, 1.2, -.18), (x, 1.235, 0), (x + .1, 1.2, .18)], .03, 'Bread', 6)
    for y, w, mt, amp in ((.42, .1, 'Greens', .07), (.6, .07, 'Pink', .05), (.68, .06, 'Corallo', .04)):   # insalata, prosciutto
        T = [k * TAU / 60 for k in range(61)]; M.sheet([[(.14 + (.97 + amp * m.sin(9 * a)) * m.cos(a), y + d + amp * .8 * m.sin(13 * a), (.52 + amp * m.sin(9 * a)) * m.sin(a)) for a in T] for d in (0, w)], mt, True); M.sheet([[(.14 + (.96 + amp * m.sin(9 * a)) * m.cos(a), y + d + amp * .8 * m.sin(13 * a), (.51 + amp * m.sin(9 * a)) * m.sin(a)) for a in T] for d in (0, w)], mt, True, flip=True)
    for x in (.45, .85):
        M.cyl((x, .5, -.16), (x, .55, -.16), .36, 'Tomato', n=24)
    M.prism([(.2, -.56), (1.04, -.5), (.98, .4), (.2, .5)], .57, .6, 'Yellow')
    W = [[(x, .58 + q * .62 * m.sin(a) * (1 + .03 * m.sin(6 * a)), q * .62 * m.cos(a) * (1 + .03 * m.sin(6 * a))) for a in [k * TAU / 30 for k in range(31)]] for x, q in ((-1.13, .02), (-1.12, .3), (-1.0, .72), (-.8, .96), (-.3, 1.03), (.12, 1.07), (.22, 1.09))]
    M.sheet(W, 'Crema', True); M.sheet([[(x, .58 + (y - .58) * .985, z * .985) for x, y, z in q] for q in W], 'Crema', True, flip=True); label(M, 'm_panino', (-.4, .58, -.672), 1.0, .76)
    return M


def gomme():
    from negozi import label
    M = Mesh('gomme'); M.box((0, .5, 0), (1.9, .62, .34), 'Petrolio', .05); label(M, 'm_menta', (0, .5, -.1735), 1.82, .57)
    with M.at(yaw=180):
        label(M, 'm_menta', (0, .5, -.1735), 1.82, .57)
    for i in range(3):
        M.box((.62, .84 + i * .0, -.09 + i * .09), (.5, .22 + i * .05, .06), 'Chrome', .015); M.box((.62, .94 + i * .025, -.09 + i * .09), (.44, .1, .05), 'Snow', .01)
    return M


def gratta():
    M = Mesh('gratta')
    M.box((0, .75, 0), (1.9, 1.25, .06), 'Yellow', .04); M.box((0, .55, -.04), (1.6, .55, .02), 'Steel'); M.text('GRATTA!', (0, 1.12, -.05), .32, 'Red', .02)
    for i in range(3):
        M.cyl((-.52 + i * .52, .55, -.05), (-.52 + i * .52, .55, -.07), .2, 'Gold', n=24); M.text('$', (-.52 + i * .52, .55, -.08), .28, 'Red', .015)
    return M


def fiori():
    M = Mesh('fiori')
    M.lathe((0, 0, 0), [(.12, 0), (.5, 1.05), (.44, 1.05)], 'FabricCream', 22); M.lathe((0, .42, 0), [(.29, 0), (.33, .1)], 'Red', 20)
    for i in range(11):
        a, q = i * 2.4, .46 * (i / 11) ** .5; c = (q * m.cos(a), 1.2 + .3 * (1 - i / 11), q * m.sin(a))
        for k in range(6):
            b = k * TAU / 6; M.ball((c[0] + .1 * m.cos(b), c[1] + .1 * m.sin(b), c[2] - .1), (.085, .085, .05), ['Red', 'Pink', 'Yellow', 'White'][i % 4], 10, 7)
        M.ball((c[0], c[1], c[2] - .14), .06, 'Orange', 10, 7)
    return M


def kit():
    """Valigetta del pronto soccorso, maniglia e chiusure d'ottone."""
    from negozi import label, slab
    M = Mesh('kit'); slab(M, -.95, 0, .95, 1.24, -.3, .3, 'Petrolio', .22, .05); M.add([], [], 'Petrolio') if False else None
    with M.at(yaw=180):
        slab(M, -.95, 0, .95, 1.24, -.302, .2, 'Petrolio', .22, .05); label(M, 'a_soccorso', (0, .62, -.309), 1.56, 1.02); slab(M, -.8, .09, .8, 1.15, -.305, -.29, 'Crema', .16, .004)
    slab(M, -.8, .09, .8, 1.15, -.305, -.29, 'Crema', .16, .004); label(M, 'a_soccorso', (0, .62, -.3085), 1.58, 1.04); M.box((0, .62, 0), (1.86, 1.25, .03), 'Fondo', .012)
    for x in (-.36, .36):
        M.box((x, 1.25, 0), (.2, .07, .3), 'Ottone', .02); M.cyl((x, 1.27, 0), (x, 1.4, 0), .045, 'Ottone', n=12)
    M.tube([(-.36, 1.36, 0), (-.35, 1.5, 0), (-.26, 1.58, 0), (.26, 1.58, 0), (.35, 1.5, 0), (.36, 1.36, 0)], .075, 'Petrolio', 12)
    return M


def camomilla():
    M = Mesh('camomilla')
    M.lathe((0, 0, 0), [(.3, 0), (.5, .16), (.58, .72), (.53, .72)], 'White', 34); M.cyl((0, .64, 0), (0, .66, 0), .53, 'Yellow', n=32); M.tube([(.54, .56, 0), (.85, .56, 0), (.85, .24, 0), (.48, .2, 0)], .065, 'White', 10); M.lathe((0, -.1, 0), [(.9, 0), (1.0, .1), (.95, .11)], 'White', 36)
    for k in range(8):
        b = k * TAU / 8; M.ball((.18 * m.cos(b), .7, -.0 + .18 * m.sin(b)), (.1, .03, .1), 'White', 10, 6)
    M.ball((0, .72, 0), (.1, .05, .1), 'Orange', 12, 8)
    return M


def mazzo():
    M = Mesh('mazzo')
    for i in range(5):
        with M.at(-.5 + i * .25, .1 + .03 * abs(i - 2), -i * .04, 0):
            M.box((0, .7, 0), (.78, 1.15, .03), 'White', .04, tilt=(0, (2 - i) * 11)); M.text('AKQJ7'[i], (-.24 + (2 - i) * -.02, 1.02 - .06 * (2 - i), -.03), .36, 'Red' if i % 2 == 0 else 'Black', .02)
    return M


def magnet():
    M = Mesh('magnet')
    M.box((-.35, .4, 0), (.75, .75, .75), 'White', .12)
    for a, b in ((-.17, -.17), (.17, .17), (0, 0), (-.17, .17), (.17, -.17)):
        M.ball((-.35 + a, .4 + b, -.38), (.065, .065, .02), 'Black', 12, 8)
    M.tube([(.45, .25, -.1), (.45, .75, -.1), (.55, 1.05, -.1), (.85, 1.15, -.1), (1.12, 1.0, -.1), (1.2, .72, -.1), (1.2, .25, -.1)], .13, 'Red', 14)
    for x in (.45, 1.2):
        M.cyl((x, .1, -.1), (x, .3, -.1), .14, 'Chrome', n=18)
    return M


def horn():
    M = Mesh('horn')
    p = [(.1 + .5 * m.sin(t * 1.6) - .25, 1.6 - 1.45 * t, 0) for t in [i / 14 for i in range(15)]]
    for i, (a, b) in enumerate(zip(p, p[1:])):
        M.cyl(a, b, .3 * (1 - i / 15) ** .8, 'Red', .3 * (1 - (i + 1) / 15) ** .8 + .004, 22); M.ball(b, .3 * (1 - (i + 1) / 15) ** .8 + .004, 'Red', 18, 10)
    M.lathe((p[0][0], 1.55, 0), [(.33, 0), (.35, .1), (.3, .2), (.05, .24)], 'Gold', 24); M.tube([(p[0][0] + .12 * m.cos(a), 1.9 + .12 * m.sin(a), 0) for a in [i * TAU / 14 for i in range(15)]], .035, 'Gold', 8)
    return M


def pasta():
    M = Mesh('pasta')
    M.lathe((0, 0, 0), [(.6, 0), (.95, .18), (1.1, .26), (1.05, .28)], 'White', 38); r = random.Random(3)
    for i in range(26):
        a = r.uniform(0, 6.3); M.tube([(.62 * m.cos(a + t * 1.5) * (1 - t * .5), .28 + .25 * m.sin(t * 3), .62 * m.sin(a + t * 1.5) * (1 - t * .5)) for t in [k / 6 for k in range(7)]], .045, 'Yellow', 7)
    M.ball((0, .56, 0), (.42, .16, .4), 'Red', 20, 12, .1); M.ball((.1, .72, -.1), (.12, .04, .16), 'Vine', 10, 6)
    return M


def orologio():
    M = Mesh('orologio')
    M.lathe((0, .95, 0), [(.01, -.01)], 'Gold') if False else None
    for s in (-1, 1):
        M.loft([[(x * w, .95 + s * y, .1 * m.sin(a) + z) for a, x in [(k * TAU / 16, .3 * m.cos(k * TAU / 16)) for k in range(16)]] for y, w, z in ((.35, 1, 0), (.6, .92, .05), (.85, .8, .16), (.98, .7, .24))], 'Leather')
    M.cyl((0, .95, .12), (0, .95, -.14), .5, 'Gold', .47, 44); M.cyl((0, .95, -.14), (0, .95, -.155), .4, 'White', n=40); M.cyl((.5, .95, 0), (.6, .95, 0), .07, 'Gold', n=16)
    for i in range(12):
        a = i * TAU / 12
        M.box((.33 * m.sin(a), .95 + .33 * m.cos(a), -.16), (.03, .03, .01) if i % 3 else (.05, .05, .012), 'Gold')
    M.cyl((0, .95, -.165), (.13, 1.12, -.165), .018, 'Black', n=8); M.cyl((0, .95, -.165), (-.08, 1.22, -.165), .013, 'Black', n=8); M.ball((0, .95, -.165), .03, 'Red', 12, 8)
    return M


def anello():
    M = Mesh('anello')
    M.tube([(.5 * m.cos(a), .62 + .5 * m.sin(a), 0) for a in [i * TAU / 48 for i in range(49)]], .1, 'Gold', 14)
    M.prism([(.36 * m.cos(a), .36 * m.sin(a)) for a in [i * TAU / 30 for i in range(30)]], 1.12, 1.24, 'Gold'); M.lathe((0, 1.24, 0), [(.3, 0), (.32, .06), (.18, .17), (.02, .19)], 'Red', 8)
    return M


def gemelli():
    M = Mesh('gemelli')
    for x, y in ((-.42, .5), (.42, .95)):
        M.cyl((x, y, -.12), (x, y, .04), .34, 'Gold', .31, 36); M.cyl((x, y, -.13), (x, y, -.12), .27, 'Black', n=34); M.cyl((x, y, .04), (x, y, .4), .05, 'Gold', n=12); M.cyl((x - .16, y, .4), (x + .16, y, .4), .06, 'Gold', n=12)
        M.text('A' if x < 0 else 'K', (x, y, -.14), .34, 'Gold', .02)
    return M


def collana():
    M = Mesh('collana')
    for i in range(23):
        a = m.pi + m.pi * i / 22
        q = .085 + .05 * m.sin(m.pi * i / 22)
        M.ball((.72 * m.cos(a), 1.42 + 1.05 * m.sin(a), 0), q, 'White', 18, 12)
    M.ball((0, .2, -.02), (.12, .16, .12), 'NeonCyan', 18, 12); M.lathe((0, .33, -.02), [(.05, 0), (.1, .03), (.03, .07)], 'Gold', 16)
    return M


def dente():
    M = Mesh('dente')
    M.loft([[(w * m.cos(a) * (1 + .1 * m.cos(2 * a)), y, w * .8 * m.sin(a)) for a in [k * TAU / 28 for k in range(28)]] for y, w in ((.75, .42), (.95, .5), (1.2, .5), (1.38, .44), (1.45, .3), (1.42, .05))], 'Gold')
    for s in (-1, 1):
        M.loft([[(s * (.2 + .06 * t) + (.2 * (1 - t) + .05) * m.cos(a), .82 - .72 * t, (.24 * (1 - t) + .05) * m.sin(a)) for a in [k * TAU / 18 for k in range(18)]] for t in (0, .3, .6, .85, 1)], 'Gold')
    return M


def spilla():
    M = Mesh('spilla')
    pts = [(-.7, .3), (-.8, 1.1), (-.42, .72), (0, 1.35), (.42, .72), (.8, 1.1), (.7, .3)]
    M.prism(pts, -.07, .07, 'Gold', 'z')
    M.box((0, .28, 0), (1.5, .16, .22), 'Gold', .06)
    for x, y in ((-.8, 1.14), (0, 1.4), (.8, 1.14)):
        M.ball((x, y, 0), .1, 'Red', 18, 12)
    for x in (-.45, 0, .45):
        M.ball((x, .3, -.13), .06, 'NeonCyan', 12, 8)
    return M


def grip(out):
    """Mano che regge il telefono, in tre strati da colorare: manica, dorso dietro, dita davanti. 100 pixel = 1 unita'."""
    from people import organic
    from kit import to_blender

    def limb(G, pts, rr):
        for (a, b), (q, w) in zip(zip(pts, pts[1:]), zip(rr, rr[1:])):
            G.cyl(a, b, q, 'Skin', w, 18)
        for p, q in zip(pts, rr):
            G.ball(p, q, 'Skin', 18, 12)

    def back(G):
        G.ball((3.9, 1.5, .75), (1.25, 1.75, .5), 'Skin', 26, 16); G.ball((4.75, 1.1, .4), (.75, 1.25, .55), 'Skin', 24, 14)
        limb(G, [(4.7, .5, .7), (5.5, -1.0, .9), (6.4, -2.6, 1.1)], [.95, .8, .85])
        for i in range(4):
            limb(G, [(3.2, 1.35 + i * .8, .8), (1.6, 1.55 + i * .84, .85), (.2, 1.62 + i * .87, .62)], [.47, .46, .43] if i else [.42, .41, .38])

    def front(G):
        for i in range(4):
            y = 1.62 + i * .87; k = .86 if i == 0 else 1; out = (-.4, -.52, -.55, -.48)[i]
            limb(G, [(-.1, y, .6), (out, y + .03, .3), (out, y + .05, -.05), (out + .3, y + .06, -.26)], [.41 * k, .4 * k, .375 * k, .32 * k])
        limb(G, [(5.15, 1.3, .3), (5.0, 2.2, -.05), (4.8, 3.0, -.2), (4.62, 3.7, -.2)], [.72, .6, .5, .41])
    s = bpy.context.scene
    for name, build in (('mano_dietro', back), ('mano_davanti', front), ('mano_manica', None)):
        preview.clear()
        surfaces.MATS['Mano'] = ('F1ECE8', None, 1, .22, 0, 0)
        if build:
            O = organic(name, build, 5200, .045, 5, 'Mano')
            M = Mesh(name)
            M.add(O.v, O.f, 'Mano', True, orient=False)
            if name == 'mano_davanti':
                # unghia del pollice
                M.ball((4.56, 3.76, -.47), (.15, .22, .05), 'Mano', 20, 12)
        else:
            M = Mesh(name)
            M.loft([[(x + w * m.cos(a) * .87, y + w * m.cos(a) * .47, z + w * m.sin(a)) for a in [k * TAU / 40 for k in range(40)]] for x, y, z, w in ((5.55, -1.1, .9, 1.02), (5.6, -1.2, .9, 1.12), (5.95, -1.85, 1, 1.1), (6.0, -1.95, 1, 1.02), (6.6, -3.0, 1.1, 1.1), (7.4, -4.4, 1.2, 1.25))], 'Mano')
        M.build(surfaces.blender)
        preview.stage((38, 62), 2.0, (.9, .92, 1), .62, 28, (920, 920))
        s.render.film_transparent = True
        c = bpy.data.cameras.new('orto'); c.type, c.ortho_scale = 'ORTHO', 9.2
        o = bpy.data.objects.new('orto', c); s.collection.objects.link(o)
        o.location = to_blender((3.4, 1.4, -20)); o.rotation_euler = (m.pi / 2, 0, m.pi)
        s.camera = o; s.render.filepath = str(out / f'{name}.png'); s.render.image_settings.color_mode = 'RGBA'
        bpy.ops.render.render(write_still=True)
        surfaces.icon_meta(out / f'{name}.png')


def filato():
    M = Mesh('filato'); M.cyl((0, 0, 0), (0, 1.3, 0), .035, 'WoodPale', n=10); r = random.Random(2)
    M.ball((0, 1.62, 0), (.63, .6, .63), 'Pink', 28, 18, .1, 3)
    for i in range(26):   # nuvole avvolte a spirale
        t = i / 25; a = i * 2.4; q = .52 * m.sin(m.pi * (.12 + .78 * t)); M.ball((q * m.cos(a), 1.12 + 1.0 * t, q * m.sin(a)), (.3, .2, .3), 'Pink', 14, 10, .16, i)
    return M


def mela():
    M = Mesh('mela'); M.cyl((0, 1.1, 0), (.08, 2.0, 0), .055, 'WoodPale', n=10)
    M.lathe((0, .06, 0), [(.02, .02), (.34, .0), (.52, .2), (.6, .52), (.56, .84), (.4, 1.04), (.2, 1.06), (.07, .96), (.02, .94)], 'Rosso', 36); T = [k * TAU / 60 for k in range(61)]
    M.sheet([[(q * m.cos(a), y, q * m.sin(a)) for a, y, q in ((a, .22 + (.1 * m.sin(7 * a) if k == 0 else .3), .555 if k == 0 else .608) for a in T)] for k in (0, 1)], 'Apple', True); M.lathe((0, 0, 0), [(.42, 0), (.44, .04), (.36, .1)], 'Apple', 34)
    return M


def cornetto_():
    """Cornetto sul tovagliolo di carta."""
    M = Mesh('cornetto_'); v = [(-1.0, .02, -.1), (0, .02, -.85), (1.05, .03, -.15), (.05, .02, .6)]
    M.prism([(x, z) for x, _, z in v], .0, .03, 'Crema')
    for lo, hi, mt in ((.0, .5, 'Ocra'), (.55, 1.0, 'Rosso')):
        M.add([(.1 + .7 * lo, .032, -.76 + .5 * lo), (.1 + .7 * hi * .98, .032, -.76 + .5 * hi * .98), (.1 + .7 * hi - .3, .032, -.56 + .5 * hi), (.1 + .7 * lo - .3, .032, -.56 + .5 * lo)], [(0, 1, 2, 3), (3, 2, 1, 0)], mt, False, orient=False)
    n = 13
    for i in range(n):   # spicchi che si accavallano, piu' grossi al centro
        u = i / (n - 1); a = m.radians(-28 + 236 * u); q = 1 - abs(u - .5) * 1.55; M.ball((.68 * m.cos(a), .2 + .17 * q, .52 * m.sin(a) - .12), (.17 + .15 * q, .14 + .24 * q, .17 + .15 * q), 'Crust' if i % 2 else 'Bread', 16, 11)
    return M


def tazza():
    """Tazza di camomilla Notte, piattino e bustina."""
    from negozi import label
    M = Mesh('tazza'); M.lathe((0, 0, 0), [(.42, 0), (.74, .08), (.86, .13), (.84, .155), (.4, .07)], 'Petrolio', 38); M.tube([(.85 * m.cos(a), .14, .85 * m.sin(a)) for a in [k * TAU / 44 for k in range(45)]], .025, 'Crema', 8)
    M.lathe((0, .06, 0), [(.32, 0), (.46, .08), (.58, .34), (.6, .7), (.565, .71), (.55, .5), (.02, .48)], 'Petrolio', 38); M.tube([(.583 * m.cos(a), .775, .583 * m.sin(a)) for a in [k * TAU / 40 for k in range(41)]], .034, 'Crema', 9); M.lathe((0, .1, 0), [(.5, .06), (.555, .2)], 'Ocra', 38); M.lathe((0, .1, 0), [(.556, .2), (.572, .26)], 'Rosso', 38)
    M.cyl((0, .7, 0), (0, .715, 0), .555, 'Citrus', n=36); M.tube([(.58, .66, 0), (.82, .68, 0), (.93, .5, 0), (.84, .3, 0), (.55, .26, 0)], .065, 'Petrolio', 10)
    label(M, 'm_notte', (-.05, .52, 0), .66, .4, .598, cone=-.05); M.tube([(.3, .78, -.45), (.4, .74, -.53), (.44, .4, -.56)], .012, 'Crema', 5)
    with M.at(.44, .28, -.575, -30):
        M.box((0, 0, 0), (.22, .25, .02), 'Crema', .008); M.ball((0, 0, -.014), (.03, .03, .01), 'Ocra', 10, 6)
        for k in range(8):
            a = k * TAU / 8; M.ball((.058 * m.cos(a), .058 * m.sin(a), -.012), (.026, .026, .006), 'White', 8, 5)
    return M


def pomodoro():
    """Pomodoro passato: una ammaccatura e la calotta verde a stella."""
    M = Mesh('pomodoro'); r = random.Random(4); n = 40; prof = [(.02, .03), (.3, .0), (.62, .16), (.84, .46), (.86, .78), (.68, 1.04), (.36, 1.14), (.12, 1.06), (.02, 1.02)]
    M.loft([[(q * (1 + .045 * abs(m.cos(2.5 * a))) * m.cos(a), y - .05 * (m.cos(a - 1) > .8), q * (1 + .045 * abs(m.cos(2.5 * a))) * m.sin(a)) for a in [k * TAU / n for k in range(n)]] for q, y in prof], 'Tomato')
    for i in range(5):
        a = i * TAU / 5 + .3; c, s = m.cos(a), m.sin(a); M.tube([(.03 * c, 1.1, .03 * s), (.24 * c, 1.17, .24 * s), (.46 * c, 1.1, .46 * s), (.6 * c, 1.15, .6 * s)], .05, 'Leaf1', 7)
    M.cyl((0, 1.06, 0), (.07, 1.36, .03), .055, 'Stem', .07, 9); M.ball((.66, .62, -.48), (.17, .2, .16), 'Rosso', 14, 9)
    return M


def torta():
    """Torta di panna nel piattino di stagnola, fatta per la faccia di qualcuno."""
    M = Mesh('torta'); M.lathe((0, 0, 0), [(.02, .0), (.66, .0), (.96, .3), (1.04, .31), (1.02, .345), (.9, .32), (.62, .06)], 'Steel', 40)
    M.lathe((0, 0, 0), [(.9, .26), (.97, .33), (.9, .42), (.02, .46)], 'Crust', 40)
    for k in range(11):
        a = k * TAU / 11; c, s = m.cos(a), m.sin(a); M.ball((.72 * c, .5, .72 * s), (.23, .17, .23), 'White', 14, 9); M.ball((.72 * c, .64, .72 * s), (.12, .13, .12), 'White', 11, 7)
    M.ball((0, .5, 0), (.6, .26, .6), 'White', 26, 14)
    for k in range(6):
        a = k * TAU / 6 + .4; M.ball((.34 * m.cos(a), .74, .34 * m.sin(a)), (.19, .13, .19), 'White', 12, 8)
    M.ball((0, .86, 0), (.2, .17, .2), 'White', 14, 9); M.ball((0, 1.07, 0), .16, 'Apple', 18, 12); M.tube([(0, 1.2, 0), (.03, 1.36, .02), (.13, 1.5, .03)], .016, 'Leaf1', 6)
    return M


def _arco(t, w, k=0):
    """Sezione della banana: cinque spigoli morbidi lungo un arco."""
    a = -1.02 + 2.04 * t; cx, cy = 1.15 * m.sin(a), 1.25 - 1.15 * m.cos(a)
    out = []
    for i in range(15):
        b = i * TAU / 15; q = w * (1 + .07 * m.cos(5 * b)); u = q * m.cos(b); out.append((cx + u * m.sin(a) * -1, cy + u * m.cos(a), q * m.sin(b)))
    return out


def banana():
    M = Mesh('banana'); n = 15
    M.loft([_arco(i / n, .2 * m.sin(m.pi * (.1 + .8 * i / n)) ** .55 * (.55 if i in (0, n) else 1)) for i in range(n + 1)], 'Lemon')
    a = -1.02; p = (1.15 * m.sin(a), 1.25 - 1.15 * m.cos(a), 0); M.cyl((p[0] + .02, p[1] - .02, 0), (p[0] - .09, p[1] + .25, 0), .085, 'Ocra', .065, 10); M.cyl((p[0] - .09, p[1] + .25, 0), (p[0] - .1, p[1] + .29, 0), .07, 'Caffe', n=10)
    a = 1.02; p = (1.15 * m.sin(a), 1.25 - 1.15 * m.cos(a), 0); M.ball((p[0] + .02, p[1] + .03, 0), (.07, .08, .07), 'Caffe', 10, 7)
    for t_, b in ((.34, .6), (.52, -.5), (.66, .3)):
        a = -1.02 + 2.04 * t_; M.ball((1.15 * m.sin(a) + .02, 1.25 - 1.15 * m.cos(a) + .05, -.19), (.05, .035, .012), 'Caffe', 8, 5)
    return M


def buccia():
    """La buccia per terra: quattro falde e il picciolo in su. Si scivola."""
    M = Mesh('buccia')
    for i in range(4):
        a = i * TAU / 4 + .35 + .12 * (i % 2); c, s = m.cos(a), m.sin(a); L = .95 + .16 * (i % 3); rows = []
        for j in range(8):
            t = j / 7; d = .1 + L * t; y = .46 * (1 - t) ** 2.2 + .035 + .05 * m.sin(t * 5); w = .2 * m.sin(m.pi * (.22 + .74 * t)) ** .7
            rows.append([(d * c - u * w * s, y - .05 * u * u, d * s + u * w * c) for u in (-1, -.5, 0, .5, 1)])
        M.sheet(rows, 'Lemon', True, True); M.sheet([[(x, y - .03, z) for x, y, z in q] for q in rows], 'Crema', True)
    M.cyl((0, .36, 0), (.05, .74, .02), .1, 'Ocra', .07, 9); M.cyl((.05, .74, .02), (.055, .79, .02), .075, 'Caffe', n=9)
    return M


def _schizzo(name, mt, mt2, seed):
    """Macchia spiaccicata: corpo tondo, lingue che finiscono a goccia, schizzi staccati."""
    M = Mesh(name); r = random.Random(seed); arms = [(i * TAU / 9 + r.uniform(-.2, .2), r.uniform(.12, .5), r.uniform(.1, .17)) for i in range(9)]

    def blob(k, h0, h1, c, n=140):
        def at(f, h):
            out = []
            for i in range(n):
                a = i * TAU / n; q = .56
                for b, l, w in arms:
                    d = (a - b + m.pi) % TAU - m.pi; q += l * m.exp(-(d / w) ** 2)
                out.append((q * k * f * m.cos(a), h, q * k * f * m.sin(a)))
            return out
        M.loft([at(1, h0), at(.97, (h0 + h1) / 2), at(.88, h1), at(.6, h1 + .012)], c)
    blob(1, 0, .06, mt); blob(.66, .06, .1, mt2); M.ball((.02, .1, -.03), (.26, .07, .24), mt, 18, 10)
    for b, l, w in arms:
        if l > .22:
            M.ball(((.56 + l) * .93 * m.cos(b), .045, (.56 + l) * .93 * m.sin(b)), (.1, .05, .1), mt, 14, 8)
        if r.random() < .75:
            d = .62 + l + r.uniform(.14, .34); q = r.uniform(.04, .085); M.ball((d * m.cos(b + .05), .025, d * m.sin(b + .05)), (q, .035, q), mt, 12, 7)
    for i in range(7):   # semi del pomodoro, fiocchi di panna
        a, d = r.uniform(0, TAU), r.uniform(.12, .42); M.ball((d * m.cos(a), .125, d * m.sin(a)), (.035, .02, .024), 'Crema' if mt == 'Tomato' else 'White', 9, 6)
    return M


def spruzzo():
    return _schizzo('spruzzo', 'Tomato', 'Apple', 3)


def panna():
    return _schizzo('panna', 'White', 'White', 8)


def carrello():
    """Carrello di sala: bicchieri a sinistra, pile di fiches a destra. Misure in metri."""
    M = Mesh('carrello')
    for x in (-.56, .56):
        for z in (-.24, .24):
            M.cyl((x, .1, z), (x, .9, z), .018, 'Ottone', n=12); M.ball((x, .92, z), .03, 'Ottone', 12, 8); M.cyl((x - .014, .05, z), (x + .014, .05, z), .05, 'Black', n=16)
    for y in (.3, .82):
        M.box((0, y, 0), (1.2, .035, .56), 'Noce', .012); M.tube([(-.58, y + .07, -.26), (.58, y + .07, -.26), (.58, y + .07, .26), (-.58, y + .07, .26), (-.58, y + .07, -.26)], .009, 'Ottone', 6)
    M.tube([(.56, .88, -.24), (.74, .93, -.2), (.74, .93, .2), (.56, .88, .24)], .016, 'Ottone', 8)
    for i in range(4):
        for j in range(3):
            x, z = -.5 + i * .125, -.16 + j * .16; M.lathe((x, .84, z), [(.03, 0), (.034, .01), (.008, .02), (.008, .07), (.04, .11), (.046, .17), (.042, .17), (.034, .115), (.0, .1)], 'VetroChiaro', 14); M.cyl((x, .935, z), (x, .965, z), .034, ['Corallo', 'Ambra', 'VetroVerde'][(i + j) % 3], .041, 12)
    for i, (c, h) in enumerate((('Rosso', 9), ('Petrolio', 7), ('Ocra', 11), ('Black', 6), ('Petrolio', 10), ('Rosso', 5))):
        x, z = .14 + i % 3 * .15, -.1 + i // 3 * .2
        for k in range(h):
            M.cyl((x + .002 * (k % 3), .84 + k * .0125, z), (x + .002 * (k % 3), .851 + k * .0125, z), .05, c if k % 4 else 'Crema', n=20)
    for i, c in enumerate(('VetroBottiglia', 'VetroBruno', 'VetroVino', 'VetroPetrolio')):
        M.lathe((-.42 + i * .17, .32, .02), [(.0, 0), (.05, 0), (.052, .17), (.02, .23), (.018, .3), (.024, .31), (.0, .315)], c, 16)
    M.box((.38, .41, 0), (.3, .18, .34), 'Vino', .02); M.box((.38, .5, 0), (.31, .02, .35), 'Ottone', .008)
    return M


# tutto cio' che si compra e si tiene: nome dell'oggetto nel gioco -> modello
FOOD = dict(giornale='news', gratta='gratta', fiori='fiori', kit='kit', deck='mazzo', magnet='magnet', horn='horn', orologio='orologio', anello='anello', gemelli='gemelli', collana='collana', dente='dente', spilla='spilla', crowbar='crowbar', cutter='cutter', loot='loot', key='key', cups='cups', filato='filato', mela='mela', coffee='coffee', cornetto='cornetto_', spritz='spritz', energy='energy', panino='panino', gomme='gomme', camomilla='tazza', telefono='telefono', pomodoro='pomodoro', torta='torta', banana='banana', buccia='buccia', spruzzo='spruzzo', panna='panna', carrello='carrello')


def telefono():
    M = Mesh('phone')
    M.box((0, .95, 0), (.95, 1.8, .13), 'Black', .1); M.box((0, .95, -.07), (.84, 1.66, .02), 'Blue', .03)
    for i in range(3):
        for j in range(4):
            M.box((-.27 + i * .27, .45 + j * .3, -.09), (.19, .19, .02), ['Red', 'Yellow', 'Green', 'Orange', 'Cream'][(i + j * 2) % 5], .03)
    M.box((0, 1.68, -.085), (.3, .06, .02), 'Black', .02)
    return M


import moderni  # noqa: E402
for _n, _f in dict(coffee=moderni.caffe, energy=moderni.lattina, gomme=moderni.menta, loot=moderni.borsa, kit=moderni.cassetta, crowbar=moderni.piede, key=moderni.chiavi, telefono=moderni.telefonino, tazza=moderni.tazzina, camomilla=moderni.tazzina, panino=moderni.paninetto, cutter=moderni.taglia).items():
    _f.__name__ = _n; globals()[_n] = _f      # il file dell'icona prende il nome da qui


def moods(d):
    """La guardia secondo il sospetto: dorme, sbircia, guarda, fissa, vi ha visti."""
    base = [k for k in d['kit'] if k[0][:3] != 'Lid' and k[0] != 'Cheeks']
    for i, (lid_, gaze, up, tilt) in enumerate(((None, 0, -.012, -10), (.5, .021, -.004, -4), (.38, 0, .012, 0), (.24, 0, -.004, 20), (.1, 0, .004, 27))):
        lids = [['Blink', 'head', 1]] if lid_ is None else [[{.5: 'Lid4', .38: 'Lid0', .24: 'Lid2', .1: 'Lid1'}[lid_], 'head', s] for s in (1, -1)]
        yield dict(d, n=f'mood{i}', kit=base + lids, gaze=gaze, up=up, tilt=tilt)


def portraits(out, only=None):
    """Ritratti: gli stessi pezzi e colori scelti da Outfit.cs, scritti in ritratti.json dallo strumento di anteprima."""
    import folk, json, pathlib
    from mathutils import Matrix, Vector
    import math
    s = bpy.context.scene
    preview.clear()
    surfaces.blender('Black')       # prima del guardaroba, che ne creerebbe uno vuoto con lo stesso nome
    ex = {o.name: o for o in folk.extras(lambda n: bpy.data.materials.get(n) or bpy.data.materials.new(n))}
    cast = json.loads((pathlib.Path(__file__).parent / 'ritratti.json').read_text())
    cast += moods(next(d for d in cast if d['n'] == 'guardia'))
    for d in cast:
        if only and not d['n'].startswith(only):
            continue
        keep, hs = [], d['hs']
        kit = [k for k in d['kit'] if not k[1].startswith(('knee', 'foot', 'hip', 'body'))] + ([] if d['n'] == 'mood0' else [['Pupils', 'head', 1]]) + ([['Brow', 'head', 1], ['Brow', 'head', -1]] if d['brow'] else [])
        for n, j, mir, *w in kit:
            q = ex[n].copy(); q.data = q.data.copy(); q.hide_render = False
            s.collection.objects.link(q)
            dx = .2 * mir if j[:3] in ('arm', 'elb') else 0
            head = Matrix.Translation((0, 0, 1.24)) @ Matrix.Diagonal((hs[0], hs[2], hs[1], 1)) @ Matrix.Translation((0, 0, -1.24)) if j == 'head' else Matrix.Identity(4)
            q.matrix_world = head @ Matrix.Translation((-dx, 0, 0)) @ Matrix.Diagonal((mir * (w[0] if w else 1), w[0] if w else 1, 1, 1)) @ ex[n].matrix_world
            if n == 'Pupils' and d.get('gaze'):
                q.matrix_world = Matrix.Translation((d['gaze'], 0, 0)) @ q.matrix_world
            if n == 'Brow' and 'tilt' in d:
                c = Matrix.Translation(q.matrix_world @ (sum((v.co for v in q.data.vertices), Vector()) / len(q.data.vertices)))
                q.matrix_world = Matrix.Translation((0, 0, d['up'])) @ c @ Matrix.Rotation(math.radians(d['tilt'] * mir), 4, 'Y') @ c.inverted() @ q.matrix_world
            for i, mt in enumerate(q.data.materials):
                h = d['col'][mt.name.split('.')[0]][0]
                surfaces.MATS['X' + h] = (h, None, 1, .2, 0, 0)
                q.data.materials[i] = surfaces.blender('X' + h)
            keep.append(q)
        for o in ex.values():
            o.hide_render = True
        preview.stage((38, 160), 3.2, (.85, .85, .95), 1.0, 18, (256, 256))
        s.render.film_transparent = True
        top = 1.24 + .4 * hs[1]
        near = d['n'].startswith('mood')
        preview.shot(out / f"face_{d['n']}.png", (-.3, 1.62, 2.7) if near else (-.55, top - .06, 2.7), (0, 1.585, 0) if near else (0, top - .12, 0), 10.6 if near else 18)
        surfaces.icon_meta(out / f"face_{d['n']}.png")
        for q in keep + [o for o in bpy.data.objects if o.type in ('LIGHT', 'CAMERA')]:
            bpy.data.objects.remove(q)


def thing(name):
    import props
    return props.ALL[name](False) if name == 'Stove' else props.ALL[name]()      # la stufa senza la lampada appesa, se no si vede piccola


def render(out):
    grip(out)
    out.mkdir(parents=True, exist_ok=True)
    s = bpy.context.scene
    for f, yaw in ((pomodoro, 0), (torta, 0), (banana, 0), (filato, 0), (mela, 0), (cups, 0), (coffee, 0), (crowbar, 0), (cutter, 0), (loot, 0), (key, -14), (cash, 22), (trophy, 0), (news, 0), (crown, 10), (telefono, -18), (cornetto, 0), (spritz, 0), (energy, 0), (panino, 24), (gomme, 14), (gratta, 8), (fiori, 0), (kit, 20), (camomilla, 12), (mazzo, 0), (magnet, 12), (horn, 0), (pasta, 0), (orologio, 14), (anello, 24), (gemelli, 14), (collana, 0), (dente, 16), (spilla, 0)):
        preview.clear()
        M = f()
        o = M.build(surfaces.blender)
        o.rotation_euler[2] = m.radians(yaw)
        preview.stage((42, 35), 3.4, (.8, .85, .95), 1.1, 24, (192, 192))
        s.render.film_transparent = True
        ys = [p[1] for p in M.v]
        c = (min(ys) + max(ys)) / 2
        r = max(max(ys) - c, max(abs(p[0]) for p in M.v), .8)
        preview.shot(out / f'{f.__name__}.png', (0, c + r * (4.6 if f in (news, pasta, cornetto) else 1.7), -r * (3.4 if f in (news, pasta, cornetto) else 5.4)), (0, c, 0), 24)
        surfaces.icon_meta(out / f'{f.__name__}.png')
    portraits(out)
    # miniature del catalogo: gli stessi modelli che compaiono in sala
    for n in THINGS:
        preview.clear()
        M = thing(n)
        car = n.startswith('Car') or n in ('Van', 'Apetta')
        M.build(surfaces.blender)
        if car:
            import props
            k = {'CarCity': (.33, .76, 1.08, -1.08), 'CarClassic': (.42, .8, 1.16, -1.16), 'CarSport': (.36, .82, 1.2, -1.2), 'Van': (.37, .84, 1.42, -1.5), 'CarSpider': (.35, .8, 1.24, -1.22), 'CarLimo': (.36, .82, 2.05, -2.02), 'Apetta': (.27, .62, 1.02, -.92)}[n]
            for i in range(4):
                w = props.ALL[{'CarCity': 'WheelCity', 'CarSport': 'WheelSport', 'CarSpider': 'WheelWire', 'CarClassic': 'WheelOff', 'Van': 'WheelVan', 'Apetta': 'WheelVan', 'CarLimo': 'WheelLux'}.get(n, 'Wheel')]().build(surfaces.blender)
                preview.place(w, (i % 2 * 2 - 1) * (.03 if n == 'Apetta' and i < 2 else k[1]), k[0], k[2] if i < 2 else k[3])
                w.scale = (1.35, k[0], k[0])
        preview.stage((42, 35), 3.4, (.8, .85, .95), 1.1, 20, (256, 192))
        s.render.film_transparent = True
        v = M.v
        c = [(min(p[i] for p in v) + max(p[i] for p in v)) / 2 for i in range(3)]
        r = max(max(p[1] for p in v) - c[1], max(m.hypot(p[0] - c[0], p[2] - c[2]) for p in v) * .82)
        a = m.radians(150 if car else 24)
        d = r * 5.2
        preview.shot(out / f'{n}.png', (c[0] - d * m.sin(a), c[1] + d * .3, c[2] - d * m.cos(a)), c, 24)
        surfaces.icon_meta(out / f'{n}.png')
    s.render.film_transparent = False
