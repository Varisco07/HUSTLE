"""Arredi fissi delle sale da gioco: riempiono lo spazio fra un tavolo e l'altro. Compresi nel locale, non si comprano."""
import math as m, random
import numpy as np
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


@prop
def SalaAcquario():
    """Colonna acquario da terra a soffitto: cilindro di vetro fra due anelli d'ottone. I pesci li muove il gioco."""
    from props import vasca_
    M = Mesh('SalaAcquario'); r = random.Random(12)
    M.box((0, .07, 0), (1.3, .14, 1.3), 'MarbleDark', .03); M.lathe((0, .14, 0), [(.6, 0), (.61, .05), (.56, .1), (.56, .4), (.6, .46), (.6, .52), (.02, .52)], 'Petrolio', 40); M.lathe((0, .6, 0), [(.6, 0), (.625, .03), (.6, .06)], 'Ottone', 40)
    M.lathe((0, .66, 0), [(.56, 0), (.56, .07), (.3, .1), (.02, .09)], 'Sand', 32)
    M.lathe((0, .66, 0), [(.575, 0), (.575, 2.7)], 'AcquaVasca', 48)
    M.lathe((0, 3.36, 0), [(.6, 0), (.625, .03), (.6, .06), (.5, .1), (.5, .8), (.54, .84), (.54, .95), (.02, .95)], 'Petrolio', 40); M.lathe((0, 3.34, 0), [(.6, 0), (.63, .03), (.6, .06)], 'Ottone', 40); M.lathe((0, 3.33, 0), [(.02, 0), (.54, .0), (.54, .02)], 'Bulb', 32)
    vasca_(M, r, [(q * m.cos(a), q * m.sin(a)) for q, a in ((.05, 0), (.34, .5), (.4, 1.6), (.3, 2.6), (.42, 3.6), (.36, 4.6), (.42, 5.5), (.2, 1.0), (.18, 3.1))], .72, 1.25, 0)
    return M


def pesce_(name, L, H, W, body, fin, bands=()):
    """Pesciolino girato verso +z: corpo, coda, pinne, occhi e fasce."""
    M = Mesh(name); n = 12; Z = np.linspace(-.5, .5, 9)
    P = [(z * L, max(.06, m.cos(z * m.pi * .93) ** .7)) for z in Z]
    M.loft([[(W / 2 * k * m.cos(a), H / 2 * k * m.sin(a), z) for a in np.linspace(0, TAU, n, endpoint=False)] for z, k in P], body)
    for z, t in bands:
        k = m.cos(z * m.pi * .93) ** .7 * 1.04; M.loft([[(W / 2 * k * m.cos(a), H / 2 * k * m.sin(a), z * L + d) for a in np.linspace(0, TAU, n, endpoint=False)] for d in (-.008, .008)], t)
    M.prism([(-.44 * L, 0), (-.72 * L, H * .42), (-.64 * L, 0), (-.72 * L, -H * .42)], -.003, .003, fin, 'x')
    M.prism([(.16 * L, H * .44), (-.1 * L, H * .72), (-.3 * L, H * .34)], -.003, .003, fin, 'x'); M.prism([(.05 * L, -H * .44), (-.16 * L, -H * .68), (-.28 * L, -H * .34)], -.003, .003, fin, 'x')
    for s in (-1, 1):
        M.ball((s * W * .33, H * .12, .32 * L), .0085, 'White', 7, 5); M.ball((s * W * .4, H * .12, .335 * L), .005, 'Black', 6, 4)
    return M


@prop
def Pesce0():
    return pesce_('Pesce0', .17, .08, .045, 'Orange', 'Orange', ((.2, 'White'), (-.1, 'White')))


@prop
def Pesce1():
    return pesce_('Pesce1', .19, .1, .04, 'Blue', 'Yellow', ((.05, 'Grafite'),))


@prop
def Pesce2():
    return pesce_('Pesce2', .14, .13, .035, 'Yellow', 'White', ((.18, 'Grafite'), (-.14, 'Grafite')))


@prop
def SalaLuna():
    """La luna rossa del club: falce al neon su un disco scuro con le stelle. Da parete, guarda -z."""
    M = Mesh('SalaLuna'); M.cyl((0, 0, .07), (0, 0, .02), .95, 'Grafite', n=48); M.tube([(.95 * m.cos(a), .95 * m.sin(a), .02) for a in np.linspace(0, TAU, 49)], .028, 'Ottone', 8)
    out = [(.72 * m.cos(a), .72 * m.sin(a)) for a in np.linspace(m.radians(50), m.radians(310), 30)]
    c, q = .3, None; x0, y0 = out[0]; q = m.hypot(x0 - c, y0); b0 = m.atan2(y0, x0 - c)
    inn = [(c + q * m.cos(b), q * m.sin(b)) for b in np.linspace(-b0, b0 - TAU, 30)]
    M.sheet([[(x, y, -.012) for x, y in out], [(x, y, -.012) for x, y in inn[::-1]]], 'TailLamp', False); M.sheet([[(x, y, -.012) for x, y in out], [(x, y, -.012) for x, y in inn[::-1]]], 'TailLamp', False, flip=True)
    M.tube([(x, y, -.015) for x, y in out + inn + out[:1]], .022, 'TailLamp', 6)
    for x, y, s in ((.35, .32, .13), (.55, -.12, .09), (.25, -.3, .07)):
        M.prism([(x + s * (1 if k % 2 == 0 else .42) * m.sin(k * m.pi / 5), y + s * (1 if k % 2 == 0 else .42) * m.cos(k * m.pi / 5)) for k in range(10)], -.02, .02, 'NeonGold', 'z')
    return M


@prop
def SalaSpecchi():
    """Palla a specchi appesa al soffitto: l'origine e' il centro."""
    M = Mesh('SalaSpecchi'); R = .34; M.cyl((0, R, 0), (0, 1.5, 0), .012, 'Chrome', n=6); M.cyl((0, R - .02, 0), (0, R + .06, 0), .06, 'Chrome', n=14)
    for j in range(11):
        a0, a1 = -m.pi / 2 + m.pi * j / 11, -m.pi / 2 + m.pi * (j + 1) / 11; n = max(6, round(24 * m.cos((a0 + a1) / 2)))
        for i in range(n):
            b0, b1 = i * TAU / n + .012, (i + 1) * TAU / n - .012
            M.add([(R * m.cos(a) * m.cos(b), R * m.sin(a), R * m.cos(a) * m.sin(b)) for a, b in ((a0 + .012, b0), (a0 + .012, b1), (a1 - .012, b1), (a1 - .012, b0))], [(0, 1, 2, 3)], ('Chrome', 'Chrome', 'VetroChiaro', 'Turchese')[(i * 7 + j * 3) % 4], False, orient=False); M.add([(R * m.cos(a) * m.cos(b), R * m.sin(a), R * m.cos(a) * m.sin(b)) for a, b in ((a0 + .012, b0), (a0 + .012, b1), (a1 - .012, b1), (a1 - .012, b0))], [(3, 2, 1, 0)], 'Chrome', False, orient=False)
    M.ball((0, 0, 0), R * .97, 'Grafite', 20, 12)
    return M


@prop
def SalaDadi():
    """Scultura: due dadi grandi in bilico su una pila di fiches, sul piedistallo di marmo."""
    M = Mesh('SalaDadi'); M.box((0, .3, 0), (.7, .6, .7), 'MarbleDark', .03); M.box((0, .61, 0), (.76, .04, .76), 'Ottone', .012)
    for i, t in enumerate(('Rosso', 'Petrolio', 'Ocra', 'Rosso')):
        M.cyl((0, .63 + i * .07, 0), (0, .695 + i * .07, 0), .3, t, n=30)
        for k in range(8):
            with M.at(0, .6625 + i * .07, 0, k * 45 + i * 11):
                M.box((0, 0, .292), (.07, .067, .025), 'Crema')
    def dado(x, y, z, s, yaw, t, dot):
        with M.at(x, y, z, yaw):
            M.box((0, 0, 0), (s, s, s), t, s * .13); h = s / 2 + .002; e = s * .26
            for u, v in ((-e, -e), (e, e), (0, 0), (-e, e), (e, -e)):
                M.cyl((u, v, -h + .004), (u, v, -h - .004), s * .085, dot, n=12)
            for u, v in ((-e, -e), (e, e), (-e, e), (e, -e)):
                M.cyl((h - .004, u, v), (h + .004, u, v), s * .085, dot, n=12); M.cyl((-h + .004, u, v), (-h - .004, u, v), s * .085, dot, n=12)
            for u, v in ((-e, -e), (e, e), (0, 0)):
                M.cyl((u, h - .004, v), (u, h + .004, v), s * .085, dot, n=12); M.cyl((u, v, h - .004), (u, v, h + .004), s * .085, dot, n=12)
    dado(0, 1.11, 0, .4, 24, 'Rosso', 'Crema'); dado(.02, 1.455, -.01, .29, -18, 'Crema', 'Grafite')
    return M


@prop
def SalaVaso():
    """Vaso alto d'ottone coi rami fioriti."""
    M = Mesh('SalaVaso'); r = random.Random(21); M.lathe((0, 0, 0), [(.2, 0), (.22, .03), (.14, .1), (.24, .42), (.27, .62), (.17, .86), (.21, .95), (.17, .95), (.1, .8)], 'Petrolio', 28); M.lathe((0, .58, 0), [(.272, 0), (.283, .025), (.268, .05)], 'Ottone', 28); M.lathe((0, .93, 0), [(.208, 0), (.22, .015), (.2, .03)], 'Ottone', 28)
    for k in range(11):
        a = k * 2.4; q = r.uniform(.12, .34); h = r.uniform(1.5, 2.05); p = [(0, .85, 0), (q * .4 * m.cos(a), .85 + (h - .85) * .5, q * .4 * m.sin(a)), (q * m.cos(a), h, q * m.sin(a))]; M.tube(p, .011, 'Bark', 5)
        for j in range(5):
            t = .45 + j * .135; x, y, z = p[2][0] * t ** 1.3, .85 + (h - .85) * t, p[2][2] * t ** 1.3; M.ball((x + r.uniform(-.05, .05), y, z + r.uniform(-.05, .05)), r.uniform(.035, .055), r.choice(('Blossom', 'BlossomB', 'Rose')), 7, 5, .15, j)
        M.ball((p[1][0], p[1][1] - .1, p[1][2]), (.1, .03, .07), 'Leaf1', 8, 5, .1, k)
    return M

