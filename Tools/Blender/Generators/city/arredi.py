"""Arredi fissi delle sale da gioco: riempiono lo spazio fra un tavolo e l'altro. Compresi nel locale, non si comprano."""
import math as m, random
from props import prop, Mesh
from kit import TAU


def seme(M, k, x, y, z, s, tone):
    """Un seme delle carte piatto, rivolto a -z: 0 cuori, 1 quadri, 2 fiori, 3 picche."""
    if k == 1:
        M.prism([(x, y - s), (x + s * .72, y), (x, y + s), (x - s * .72, y)], z - .012, z, tone, 'z'); return
    if k == 2:
        for a, b in ((0, .42), (-.42, -.12), (.42, -.12)):
            M.cyl((x + a * s, y + b * s, z - .012), (x + a * s, y + b * s, z), .4 * s, tone, n=18)
    else:
        q = -1 if k == 0 else 1; p = [(x, y + q * s)]
        for i in range(13):
            a = m.pi * i / 12; p.append((x + s * .72 * m.cos(a) * (1 if q < 0 else -1), y - q * (.1 + .62 * m.sin(a) * (1 - .32 * m.exp(-((i - 6) / 1.3) ** 2))) * s))
        M.prism(p, z - .012, z, tone, 'z')
    if k > 1:
        M.prism([(x - .07 * s, y - .1 * s), (x + .07 * s, y - .1 * s), (x + .28 * s, y - s), (x - .28 * s, y - s)], z - .012, z, tone, 'z')


def bicchiere(M, x, y, z, tone):
    M.lathe((x, y, z), [(.03, 0), (.006, .008), (.006, .07), (.045, .13), (.05, .16)], 'Chrome', 12); M.cyl((x, y + .1, z), (x, y + .14, z), .035, tone, n=12)


@prop
def SalaTavolino():
    """Tavolino alto con due sgabelli e da bere."""
    M = Mesh('SalaTavolino')
    M.lathe((0, 0, 0), [(.3, 0), (.3, .03), (.06, .07), (.05, .98), (.14, 1.03)], 'Ottone', 24); M.cyl((0, 1.03, 0), (0, 1.08, 0), .4, 'Noce', n=32); M.cyl((0, 1.08, 0), (0, 1.088, 0), .36, 'Velluto', n=32)
    M.lathe((0, 1.088, 0), [(.05, 0), (.06, .05), (.045, .06)], 'Ottone', 14); M.ball((0, 1.16, 0), .035, 'Bulb', 10, 7)
    bicchiere(M, -.2, 1.088, .06, 'Rosso'); bicchiere(M, .2, 1.088, -.08, 'Ocra')
    for s in (-1, 1):
        x = s * .82; M.lathe((x, 0, .0), [(.22, 0), (.22, .025), (.035, .06), (.035, .7)], 'Ottone', 20); M.cyl((x, .7, 0), (x, .8, 0), .2, 'Velluto', n=24); M.cyl((x, .69, 0), (x, .71, 0), .205, 'Ottone', n=24)
    return M


@prop
def SalaSepare():
    """Divanetto a ferro di cavallo col tavolino basso in mezzo. Lo schienale sta verso +z."""
    M = Mesh('SalaSepare')
    M.box((0, .1, .36), (2.7, .2, .86), 'Noce', .03); M.soft((0, .32, .34), (2.56, .26, .78), 'Velluto', .3)
    for i in range(6):
        M.soft((-1.1 + i * .44, .86, .72), (.45, .86, .2), 'Velluto', .4)
    M.box((0, 1.3, .76), (2.74, .07, .22), 'Noce', .02); M.box((0, 1.345, .76), (2.74, .02, .24), 'Ottone', .006)
    for s in (-1, 1):
        M.box((s * 1.18, .1, -.38), (.56, .2, .7), 'Noce', .03); M.soft((s * 1.16, .32, -.36), (.5, .26, .74), 'Velluto', .3)
        for k in range(2):
            M.soft((s * 1.4, .8, -.5 + k * .62), (.18, .76, .62), 'Velluto', .4)
        M.box((s * 1.42, 1.2, -.1), (.2, .06, 1.5), 'Noce', .02)
    M.lathe((0, 0, -.35), [(.26, 0), (.26, .03), (.05, .07), (.05, .5)], 'Ottone', 22); M.cyl((0, .5, -.35), (0, .55, -.35), .42, 'Noce', n=32); M.cyl((0, .55, -.35), (0, .556, -.35), .38, 'MarbleDark', n=32)
    bicchiere(M, -.18, .556, -.28, 'Ocra'); bicchiere(M, .16, .556, -.42, 'Rosso'); M.lathe((.04, .556, -.2), [(.05, 0), (.05, .14), (.02, .2), (.018, .28)], 'Petrolio', 14)
    return M


@prop
def SalaCordone():
    """Due paletti d'ottone e il cordone di velluto."""
    M = Mesh('SalaCordone')
    for s in (-1, 1):
        M.lathe((s * .9, 0, 0), [(.17, 0), (.17, .03), (.03, .07), (.028, .9), (.06, .93), (.06, .98), (.01, 1.02)], 'Gold', 20)
    M.tube([(-.88 + 1.76 * i / 12, .9 - .24 * m.sin(m.pi * i / 12), 0) for i in range(13)], .032, 'Velluto', 9); return M


@prop
def SalaColonna():
    """Colonna di marmo con capitello d'oro e luce alla base."""
    M = Mesh('SalaColonna')
    M.box((0, .09, 0), (.86, .18, .86), 'MarbleDark', .03); M.lathe((0, .18, 0), [(.37, 0), (.38, .06), (.31, .14), (.29, .2), (.27, 3.6), (.3, 3.66)], 'Marble', 30)
    M.lathe((0, .36, 0), [(.3, 0), (.315, .02), (.3, .04)], 'Bulb', 30); M.lathe((0, 3.82, 0), [(.29, 0), (.33, .05), (.31, .1), (.44, .36), (.46, .42)], 'Gold', 30); M.box((0, 4.32, 0), (.94, .16, .94), 'Marble', .03)
    return M


@prop
def SalaTappeto():
    """Tappeto da sala: bordo d'oro, semi agli angoli."""
    M = Mesh('SalaTappeto')
    M.box((0, .012, 0), (4.5, .018, 3.7), 'Velluto', .006)
    for a, b, w, d in ((0, 1.66, 4.2, .05), (0, -1.66, 4.2, .05), (2.08, 0, .05, 3.36), (-2.08, 0, .05, 3.36), (0, 1.5, 3.9, .02), (0, -1.5, 3.9, .02), (1.94, 0, .02, 3.0), (-1.94, 0, .02, 3.0)):
        M.box((a, .0225, b), (w, .006, d), 'Ottone')
    for i, (x, z) in enumerate(((-1.6, -1.2), (1.6, -1.2), (-1.6, 1.2), (1.6, 1.2))):
        M.prism([(x, z - .2), (x + .15, z), (x, z + .2), (x - .15, z)], .021, .026, 'Ottone')
    return M


@prop
def SalaNeon():
    """I quattro semi al neon su un pannello scuro, da appendere: guarda -z."""
    M = Mesh('SalaNeon'); M.box((0, 0, .03), (2.9, .86, .06), 'Grafite', .02)
    for y in (-.4, .4):
        M.box((0, y, -.005), (2.8, .025, .02), 'NeonGold')
    for k in range(4):
        seme(M, k, -1.02 + k * .68, .0, -.012, .26, 'NeonRed' if k < 2 else 'NeonCyan')
    return M


@prop
def SalaBottiglie():
    """Scaffale retroilluminato dietro al bancone: tre ripiani di bottiglie. Guarda -z, l'origine e' a terra."""
    M = Mesh('SalaBottiglie'); r = random.Random(8); M.box((0, 1.66, .05), (3.0, 1.5, .06), 'Noce', .02); M.box((0, 1.66, .015), (2.84, 1.34, .02), 'Window')
    for s in (-1, 1):
        M.box((s * 1.48, 1.66, -.06), (.06, 1.54, .24), 'Noce', .015)
    M.box((0, 2.42, -.06), (3.06, .07, .28), 'Noce', .02); M.box((0, 2.37, -.15), (2.8, .02, .03), 'Bulb')
    for j in range(3):
        y = .96 + j * .46; M.box((0, y, -.06), (2.9, .035, .22), 'Noce', .008); M.box((0, y, -.172), (2.9, .03, .012), 'Ottone')
        for i in range(15):
            x = -1.34 + i * .19 + r.uniform(-.02, .02); h = r.uniform(.17, .24); c = r.choice(('Petrolio', 'Rosso', 'Ocra', 'Bark', 'VetroAcqua', 'Leaf2')); w = r.uniform(.034, .046)
            M.lathe((x, y + .018, -.07), [(w, 0), (w, h * .62), (.015, h * .82), (.014, h * 1.2)], c, 12); M.cyl((x, y + .018 + h * 1.2, -.07), (x, y + .035 + h * 1.2, -.07), .017, 'Ottone', n=10); M.cyl((x, y + .018 + h * .18, -.07), (x, y + .018 + h * .46, -.07), w + .002, 'Avorio', n=12)
    return M


@prop
def SalaLampada():
    """Applique a ventaglio, da parete: guarda -z."""
    M = Mesh('SalaLampada'); M.box((0, 0, .01), (.12, .3, .03), 'Ottone', .01)
    M.loft([[(r * m.cos(a), y, -r * .6 * m.sin(a)) for a in (m.pi * i / 10 for i in range(11))] for y, r in ((-.02, .05), (.1, .13), (.2, .17))], 'Bulb', False); M.tube([(.17 * m.cos(a), .2, -.102 * m.sin(a)) for a in (m.pi * i / 10 for i in range(11))], .012, 'Ottone', 6); return M


@prop
def SalaCassa():
    """La cassa: banco di noce, grata d'ottone, due sportelli. Si serve da -z, il cassiere sta a +z."""
    M = Mesh('SalaCassa'); M.box((0, .52, 0), (2.9, 1.04, .62), 'Noce', .03, solid=True); M.box((0, 1.07, -.03), (3.02, .07, .76), 'MarbleDark', .02)
    for i in range(4):
        M.box((-1.06 + i * .71, .54, -.318), (.6, .74, .02), 'Velluto', .01)
    for i in range(23):
        x = -1.38 + i * .1255
        if abs(abs(x) - .7) > .25:
            M.cyl((x, 1.1, 0), (x, 2.1, 0), .012, 'Gold', n=8)
    for y in (1.45, 2.1):
        for a, b in ((-1.42, -.95), (-.45, .45), (.95, 1.42)) if y < 2 else ((-1.42, 1.42),):
            M.box(((a + b) / 2, y, 0), (b - a, .035, .035), 'Gold', .006)
    for s in (-1, 1):
        M.box((s * .7, 1.62, 0), (.5, .03, .03), 'Gold'); M.box((s * 1.44, 1.62, 0), (.07, 1.08, .09), 'Noce', .01)
        for k in range(4):
            M.cyl((s * .7 - .15 + k * .1, 1.105, -.2), (s * .7 - .15 + k * .1, 1.105 + .012 * (4 + k * 2), -.2), .04, ('Rosso', 'Petrolio', 'Ocra', 'Avorio')[k], n=16)
    M.box((0, 2.34, 0), (3.02, .4, .16), 'Noce', .03); M.text('CASSA', (0, 2.34, -.09), .3, 'NeonGold', .03); return M
