"""Il laboratorio delle fiches: stanza, stampanti, macchina del colore, scarti, scaffale, valigetta.

python fiches.py            modelli e icone
python fiches.py --shots F  aggiunge i provini nella cartella F
Fa solo questi pezzi: la citta' e la sua planimetria non si toccano. Il davanti guarda -z.
"""
import math as m, pathlib, random, sys
H = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(H / 'city'))
import bpy
import kit, preview, props, surfaces
from kit import Mesh, TAU
from festa import cups

OUT = surfaces.OUT / 'Models'
W, D, TOP = 9.0, 8.0, 3.7      # stanza: larga, profonda, alta al colmo
R = random.Random(7)


def chip(M, x, y, z, r=.02, h=.0034, tone='Corallo', edge='Crema', spots=6, turn=0, n=18):
    """Una fiche: disco, sei tacche chiare sul bordo, anello in faccia."""
    M.cyl((x, y, z), (x, y + h, z), r, tone, n=n)
    for i in range(spots):
        a = turn + i * TAU / spots; w = TAU / spots * .2
        p = [(x + q * m.cos(b), z + q * m.sin(b)) for q, b in ((r * 1.012, a - w), (r * 1.012, a + w), (r * .74, a + w), (r * .74, a - w))]
        M.prism(p, y - .0002, y + h * 1.06, edge)


def pile(M, x, z, n, y=0, r=.02, tone='Corallo', edge='Crema', seed=0):
    q = random.Random(seed)
    for i in range(n):
        chip(M, x + q.uniform(-.0011, .0011), y + i * .0036, z + q.uniform(-.0011, .0011), r, tone=tone, edge=edge, turn=q.uniform(0, 1), n=14)


def LabStanza():
    """Magazzino dei pescatori riadattato: volta di mattoni, pavimento di graniglia, muri a calce fino a mezza altezza."""
    M = Mesh('LabStanza'); hw = W / 2; side = 2.35
    def arc(z, k=0.):
        a = [(-hw - k, 0), (-hw - k, side)]
        a += [(-(hw + k) * m.cos(t), side + (TOP - side + k) * m.sin(t)) for t in (i * m.pi / 20 for i in range(1, 20))]
        return [(x, y, z) for x, y in a + [(hw + k, side), (hw + k, 0)]]
    # pareti e volta, viste da dentro
    n = len(arc(0))
    rows = [arc(D * j / 8) for j in range(9)]
    walls = [[r[i] for i in (0, 1)] for r in rows]; M.sheet(walls, 'Brick', False, flip=True)
    M.sheet([[r[i] for i in (n - 2, n - 1)] for r in rows], 'Brick', False, flip=True)
    M.sheet([r[1:n - 1] for r in rows], 'BrickPale', True, flip=True)
    for z, flip in ((0, True), (D, False)):
        p = arc(z); c = (0, 1.5, z); v = p + [c]; f = [(i, i + 1, n) for i in range(n - 1)] + [(n - 1, 0, n)]
        M.add(v, [tuple(reversed(q)) for q in f] if not flip else f, 'Brick', orient=False)
    M.sheet([[(-hw + W * i / 9, 0, D * j / 8) for i in range(10)] for j in range(9)], 'Graniglia', False)
    # boiserie a calce, cordolo e battiscopa
    for s in (-1, 1):
        M.box((s * (hw - .02), .6, D / 2), (.05, 1.2, D), 'Petrolio', .0); M.box((s * (hw - .05), 1.22, D / 2), (.1, .07, D), 'Crema', .01); M.box((s * (hw - .05), .07, D / 2), (.1, .14, D), 'Noce', .01)
    M.box((0, .6, D - .02), (W, 1.2, .05), 'Petrolio'); M.box((0, 1.22, D - .05), (W, .07, .1), 'Crema', .01); M.box((0, .07, D - .05), (W, .14, .1), 'Noce', .01)
    for s in (-1, 1):
        M.box((s * (hw + 1.0) / 2, .6, .02), (hw - 1.0, 1.2, .05), 'Petrolio'); M.box((s * (hw + 1.0) / 2, 1.22, .05), (hw - 1.0, .07, .1), 'Crema', .01)
    # archi di rinforzo in pietra e catene di ferro
    for z in (.12, D / 3, D * 2 / 3, D - .12):
        a, b = arc(z - .13, -.02), arc(z - .13, -.2); c, d = arc(z + .13, -.02), arc(z + .13, -.2)
        M.sheet([b, d], 'Stone', True, flip=True); M.sheet([a, b], 'Stone', False, flip=True); M.sheet([d, c], 'Stone', False, flip=True)
    for z in (D / 3, D * 2 / 3):
        M.cyl((-hw + .2, 2.52, z), (hw - .2, 2.52, z), .018, 'Iron', n=8)
        for s in (-1, 1):
            M.box((s * (hw - .24), 2.52, z), (.05, .26, .26), 'Iron', .02)
    # portone di uscita, lo stesso blu che si vede dal molo
    for s in (-1, 1):
        for k in range(4):
            x = s * (.13 + k * .245); M.box((x, 1.08, .07), (.235, 2.14, .06), 'FrameBlue', .012)
        for y in (.5, 1.6):
            M.box((s * .5, y, .11), (.92, .1, .03), 'Iron', .01)
        M.box((s * 1.09, 1.15, .07), (.16, 2.3, .16), 'Stone', .02); M.ball((s * .1, 1.08, .14), .04, 'Ottone', 10, 7)
    M.box((0, 2.36, .07), (2.34, .2, .18), 'Stone', .03)
    M.text('USCITA', (0, 2.62, .1), .2, 'NeonGreen', .04, yaw=180); M.box((0, 2.62, .06), (1.0, .32, .05), 'Black', .03)
    # lampade a campana sopra i banchi
    for x, z in ((-2.3, 2.7), (2.3, 2.7), (-2.3, 5.6), (2.3, 5.6)):
        h = side + (TOP - side) * m.sqrt(1 - (x / hw) ** 2)
        M.cyl((x, 2.45, z), (x, h - .02, z), .012, 'Black', n=6); M.lathe((x, 2.2, z), [(.24, 0), (.235, .015), (.2, .08), (.08, .2), (.05, .27)], 'Rosso', 26); M.lathe((x, 2.205, z), [(.005, .05), (.09, .03), (.1, .07), (.03, .12)], 'Bulb', 16)
    # tubi e canaline lungo il muro di fondo
    for y, c in ((2.02, 'Ottone'), (2.12, 'Steel')):
        M.cyl((-hw + .1, y, D - .09), (hw - .1, y, D - .09), .028, c, n=10)
        for i in range(7):
            M.box((-3.9 + i * 1.3, y, D - .07), (.06, .09, .09), 'Iron', .01)
    # stemma della banda sul muro di fondo
    with M.at(0, 2.66, D - .03, 0, 1.5):
        M.lathe((0, 0, 0), [(.0, 0)], 'Vino', 6) if False else None
        M.prism([(.36 * m.cos(a), .36 * m.sin(a)) for a in (i * TAU / 40 for i in range(40))], -.03, 0, 'Vino', 'z'); M.prism([(.325 * m.cos(a), .325 * m.sin(a)) for a in (i * TAU / 40 for i in range(40))], -.036, -.03, 'Petrolio', 'z'); cups(M, -.05, -.036, .95)
    # zerbino, tappeto consumato, prese
    M.box((0, .012, .75), (1.5, .02, .75), 'FabricDark', .008)
    return M


def Stampante():
    """Stampante 3D a portale: mobile verniciato, telaio aperto, piano di vetro, quadrante. Alta 1,75."""
    M = Mesh('Stampante')
    M.box((0, .36, 0), (1.06, .66, .84), 'Petrolio', .035, solid=True); M.box((0, .03, 0), (.98, .06, .76), 'Black', .01); M.box((0, .7, 0), (1.12, .05, .9), 'Crema', .018)
    for s in (-1, 1):
        M.box((s * .265, .36, -.425), (.49, .54, .025), 'Petrolio', .012); M.box((s * .06, .42, -.45), (.02, .16, .025), 'Ottone', .006)
    for s in (-1, 1):                                   # telaio
        for z in (-.36, .36):
            M.box((s * .5, 1.18, z), (.055, .94, .055), 'Ottone', .01)
        M.box((s * .5, 1.66, 0), (.055, .055, .78), 'Ottone', .01); M.cyl((s * .44, .73, .3), (s * .44, 1.63, .3), .013, 'Chrome', n=10); M.cyl((s * .44, .73, -.3), (s * .44, 1.63, -.3), .013, 'Chrome', n=10)
    for z in (-.36, .36):
        M.box((0, 1.66, z), (1.05, .055, .055), 'Ottone', .01)
    M.box((0, 1.74, -.36), (.62, .12, .05), 'Rosso', .015); M.text('FICHES', (0, 1.74, -.39), .085, 'Crema', .012)
    M.box((0, .755, 0), (.74, .03, .62), 'Steel', .008); M.box((0, .776, 0), (.7, .012, .58), 'Black', .004)     # piano caldo
    for s in (-1, 1):
        M.cyl((s * .3, .735, -.36), (s * .3, .735, .36), .012, 'Chrome', n=8)
    M.box((.33, .87, -.43), (.3, .2, .05), 'Crema', .02, tilt=(-16, 0)); M.box((.33, .88, -.458), (.2, .1, .008), 'Screen', .003, tilt=(-16, 0)); M.cyl((.45, .815, -.45), (.45, .808, -.475), .018, 'Rosso', n=12)
    M.box((0, 1.1, .4), (.94, .7, .02), 'Glass', .004)                                                    # schermo dietro
    M.cyl((-.62, 1.3, 0), (-.5, 1.3, 0), .02, 'Iron', n=10)                                            # perno della bobina
    M.tube([(-.58, 1.47, 0), (-.5, 1.8, 0), (-.2, 1.9, 0), (.0, 1.74, 0)], .006, 'Crema', 6)
    return M


def StampanteTesta():
    """Trave e ugello che corrono sul pezzo. Origine al centro del piano."""
    M = Mesh('StampanteTesta')
    M.box((0, .16, 0), (.9, .035, .035), 'Steel', .006); M.cyl((-.45, .2, 0), (.45, .2, 0), .009, 'Chrome', n=8)
    for s in (-1, 1):
        M.box((s * .44, .17, 0), (.06, .09, .1), 'Black', .01)
    return M


def StampanteUgello():
    M = Mesh('StampanteUgello')
    M.box((0, .17, -.035), (.11, .12, .07), 'Rosso', .014); M.cyl((0, .17, -.072), (0, .17, -.08), .035, 'Black', n=16); M.box((0, .085, -.03), (.05, .05, .05), 'Ottone', .006); M.cyl((0, .012, -.03), (0, .062, -.03), .003, 'Ottone', r2=.018, n=12)
    return M


def Bobina():
    """Bobina di filo: flange e filo avvolto. Asse lungo x."""
    M = Mesh('Bobina')
    with M.at(0, 0, 0):
        for s in (-1, 1):
            M.cyl((s * .045, 0, 0), (s * .055, 0, 0), .17, 'Black', n=28)
        M.cyl((-.045, 0, 0), (.045, 0, 0), .145, 'Crema', n=28)
        for i in range(5):
            M.tube([(-.036 + i * .018, .147 * m.cos(a), .147 * m.sin(a)) for a in (k * TAU / 24 for k in range(25))], .0055, 'Crema', 5)
    return M


def FichesGrezze():
    """Vassoio di fiches appena stampate, ancora grigie: venti pile da dodici."""
    M = Mesh('FichesGrezze')
    for i in range(5):
        for j in range(4):
            pile(M, -.24 + i * .12, -.18 + j * .12, 9, 0, .05, 'Steel', 'Steel', i * 7 + j) if False else [M.cyl((-.24 + i * .12, k * .011, -.18 + j * .12), (-.24 + i * .12, k * .011 + .009, -.18 + j * .12), .046, 'Graniglia', n=14) for k in range(6)]
    return M


def Coloratrice():
    """Macchina del colore: tramoggia, tre boccioni di vernice, rullo, nastro con le fiches che escono finite. Larga 1,9."""
    M = Mesh('Coloratrice')
    M.box((0, .42, 0), (1.9, .78, .86), 'Vino', .05, solid=True); M.box((0, .04, 0), (1.78, .08, .76), 'Black', .01); M.box((0, .83, 0), (1.96, .05, .92), 'Crema', .018)
    for i in range(3):
        M.box((-.6 + i * .6, .42, -.44), (.5, .56, .025), 'Vino', .012); M.cyl((-.6 + i * .6, .5, -.455), (-.6 + i * .6, .5, -.475), .05, 'Ottone', n=18)
    # tramoggia a sinistra
    M.loft([[(-.66 + a * s, y, b * s) for a, b in ((-.26, -.26), (.26, -.26), (.26, .26), (-.26, .26))] for y, s in ((1.02, .42), (1.18, .48), (1.5, 1.05), (1.56, 1.08))], 'Ottone', False, caps=False)
    M.loft([[(-.66 + a * s, y, b * s) for a, b in ((-.26, .26), (.26, .26), (.26, -.26), (-.26, -.26))] for y, s in ((1.02, .4), (1.18, .46), (1.5, 1.02), (1.56, 1.05))], 'Ottone', False, caps=False)
    M.box((-.66, .94, 0), (.34, .2, .4), 'Petrolio', .03)
    # cofano del rullo, con finestra
    M.box((.1, 1.06, .04), (.92, .46, .56), 'Petrolio', .05); M.box((.1, 1.06, -.25), (.66, .26, .012), 'Glass', .02); M.box((.1, 1.06, -.246), (.74, .34, .012), 'Ottone', .03)
    for i, c in enumerate(('Rosso', 'Ocra', 'Crema')):           # boccioni capovolti
        x = -.18 + i * .28
        M.lathe((x, 1.3, .06), [(.035, 0), (.04, .05), (.105, .11), (.11, .16), (.11, .4), (.1, .43), (.01, .44)], c, 22); M.cyl((x, 1.27, .06), (x, 1.34, .06), .045, 'Ottone', n=14); M.lathe((x, 1.3, .06), [(.114, .2), (.117, .21), (.117, .3), (.114, .31)], 'Black', 22)
    # nastro di uscita a destra
    M.box((.74, .9, -.02), (.44, .05, .36), 'Black', .012)
    for i in range(5):
        M.cyl((.56 + i * .09, .925, -.19), (.56 + i * .09, .925, .15), .014, 'Steel', n=10)
    M.cyl((-.02, .97, -.475), (-.02, .97, -.5), .0, 'Rosso') if False else None
    for i, c in enumerate(('NeonGreen', 'NeonGold', 'NeonRed')):
        M.ball((-.9 + .07 * i, .92, -.4), .022, c, 10, 7)
    M.text('COLORE', (.1, 1.24, -.262), .07, 'Crema', .012)
    return M


def FichesPronte():
    """Un blocco di pile finite, coi colori del casino'."""
    M = Mesh('FichesPronte')
    for i in range(4):
        for j in range(3):
            c = (('Corallo', 'Crema'), ('Petrolio', 'Ocra'), ('Vino', 'Crema'))[j]
            for k in range(7):
                M.cyl((-.15 + i * .1, k * .0115, -.1 + j * .1), (-.15 + i * .1, k * .0115 + .0105, -.1 + j * .1), .045, c[1] if (k + i) % 4 == 0 else c[0], n=11)
            M.prism([(-.15 + i * .1 + .028 * m.cos(t), -.1 + j * .1 + .028 * m.sin(t)) for t in (q * TAU / 9 for q in range(9))], .08, .0815, c[1])
    return M


def Scaffale():
    """Scaffale delle scorte con ripiani vuoti: le fiches compaiono sopra man mano. Largo 1,9, alto 2."""
    M = Mesh('ScaffaleFiches')
    for s in (-1, 1):
        for z in (-.19, .19):
            M.box((s * .92, 1.0, z), (.06, 2.0, .05), 'Noce', .008)
        M.box((s * .92, 1.0, 0), (.03, 1.9, .34), 'Noce', .004)
    for y in (.18, .68, 1.18, 1.68):
        M.box((0, y, 0), (1.84, .045, .44), 'WoodPale', .008); M.box((0, y + .035, -.215), (1.8, .05, .02), 'Noce', .005)
    M.box((0, 2.02, 0), (1.98, .05, .5), 'Noce', .012); M.box((0, 1.0, .2), (1.82, 1.9, .02), 'Petrolio', .0); M.solid((0, 1, 0), (1.9, 2, .5))
    M.box((0, 1.93, -.24), (.9, .14, .02), 'Ottone', .01); M.text('SCORTE', (0, 1.93, -.255), .09, 'Black', .01)
    return M


def BancoLab():
    """Banco da lavoro col terminale degli ordini, bobine di scorta, calibro e progetti. Largo 1,7."""
    M = Mesh('BancoLab')
    M.box((0, .84, 0), (1.74, .07, .76), 'Noce', .018)
    for s in (-1, 1):
        for z in (-.3, .3):
            M.box((s * .78, .4, z), (.08, .8, .08), 'Noce', .01)
    M.box((.48, .5, .02), (.56, .6, .62), 'Petrolio', .02)
    for i in range(3):
        M.box((.48, .3 + i * .2, -.3), (.5, .17, .02), 'Petrolio', .01); M.box((.48, .3 + i * .2, -.32), (.14, .02, .025), 'Ottone', .006)
    M.box((0, .2, .1), (1.5, .04, .5), 'Noce', .006); M.solid((0, .45, 0), (1.74, .9, .76))
    # terminale bombato
    M.box((-.36, 1.14, .1), (.5, .42, .4), 'Crema', .06); M.box((-.36, 1.16, -.105), (.38, .28, .02), 'Black', .03); M.box((-.36, 1.16, -.117), (.33, .23, .006), 'Screen', .02); M.box((-.36, .9, .06), (.3, .06, .3), 'Crema', .02)
    M.box((-.36, .89, -.24), (.46, .03, .17), 'Crema', .012, tilt=(-5, 0))
    for r in range(3):
        for c in range(10):
            M.box((-.555 + c * .043, .912 + r * .004, -.29 + r * .045), (.034, .014, .034), 'Black' if (r + c) % 7 else 'Rosso', .004)
    for i in range(3):                                            # bobine di scorta sotto
        with M.at(-.5 + i * .2, .4, .1):
            for s in (-1, 1):
                M.cyl((s * .045, 0, 0), (s * .055, 0, 0), .16, 'Black', n=24)
            M.cyl((-.045, 0, 0), (.045, 0, 0), .135, ('Crema', 'Corallo', 'Ocra')[i], n=24)
    M.box((.42, .882, -.08), (.5, .008, .36), 'Paper', tilt=(0, 0)); M.prism([(.42 + .1 * m.cos(a), -.08 + .1 * m.sin(a)) for a in (i * TAU / 30 for i in range(30))], .886, .889, 'Petrolio'); M.prism([(.42 + .07 * m.cos(a), -.08 + .07 * m.sin(a)) for a in (i * TAU / 30 for i in range(30))], .889, .892, 'Paper')
    M.cyl((.58, .895, -.2), (.74, .895, -.06), .007, 'Ocra', n=8)
    chip(M, .2, .876, .18, .05, .012); chip(M, .27, .876, .24, .05, .012, 'Petrolio', 'Ocra'); chip(M, .22, .888, .2, .05, .012, 'Vino')
    M.cyl((.7, .875, .24), (.7, .9, .24), .09, 'Black', n=20); M.tube([(.7, .9, .24), (.72, 1.2, .2), (.6, 1.36, .05)], .011, 'Ottone', 8); M.lathe((.58, 1.27, .03), [(.1, 0), (.095, .02), (.03, .1)], 'Rosso', 20); M.ball((.58, 1.275, .03), .035, 'Bulb', 10, 7)
    return M


def Bidone():
    """Bidone degli scarti, aperto in alto."""
    M = Mesh('BidoneScarti')
    M.lathe((0, 0, 0), [(.01, .02), (.3, .02), (.31, .0), (.34, .78), (.36, .8), (.34, .82), (.315, .8), (.29, .06), (.01, .05)], 'Steel', 30)
    for y in (.24, .52):
        M.lathe((0, y, 0), [(.318 + .025 * y, 0), (.33 + .025 * y, .012), (.318 + .025 * y, .024)], 'Steel', 30)
    for s in (-1, 1):
        M.tube([(s * .345, .6, -.07), (s * .41, .62, -.06), (s * .41, .62, .06), (s * .345, .6, .07)], .012, 'Iron', 7)
    M.box((0, .45, -.335), (.3, .2, .012), 'Ocra', .01); M.text('SCARTI', (0, .45, -.345), .075, 'Black', .008); M.solid((0, .42, 0), (.66, .84, .66))
    return M


def Scarti():
    """Il mucchio: riccioli di filo, fiches storte, supporti spezzati. Origine sul fondo del mucchio."""
    M = Mesh('MucchioScarti'); r = random.Random(4)
    M.ball((0, 0, 0), (.29, .1, .29), 'Graniglia', 20, 9, .12, 3)
    for i in range(34):
        a, q = r.uniform(0, TAU), .25 * m.sqrt(r.random()); x, z = q * m.cos(a), q * m.sin(a); y = .09 * m.sqrt(max(0, 1 - (q / .29) ** 2)) + .01
        if i % 3 == 0:
            p = [(x + .035 * m.cos(t) * (1 - t / 22), y + t * .004, z + .035 * m.sin(t)) for t in (k * .7 for k in range(16))]; M.tube(p, .004, ('Crema', 'Corallo')[i % 2], 5)
        elif i % 3 == 1:
            M.cyl((x, y, z), (x + r.uniform(-.01, .01), y + .011, z + r.uniform(-.006, .006)), .04, 'Graniglia', n=12)
        else:
            M.box((x, y + .01, z), (.08, .008, .012), 'Crema', .002, tilt=(r.uniform(-40, 40), r.uniform(-40, 40)))
    return M


def Cassone():
    """Cassone di ferro sul molo, per i sacchi degli scarti."""
    M = Mesh('CassoneScarti')
    M.loft([[(a * s, y, b * q) for a, b in ((-.75, -.48), (.75, -.48), (.75, .48), (-.75, .48))] for y, s, q in ((.14, .88, .86), (.95, 1, 1), (1.0, 1.02, 1.04))], 'Green', False)
    M.box((0, 1.0, 0), (1.62, .06, 1.06), 'Iron', .015); M.box((0, 1.08, .02), (1.54, .07, .98), 'Black', .03, tilt=(3, 0))
    for i in range(4):
        M.box((-.54 + i * .36, .56, -.475), (.06, .74, .05), 'Green', .01, tilt=(-4, 0))
    for s in (-1, 1):
        M.box((s * .8, .78, 0), (.1, .08, .5), 'Iron', .015)
        for z in (-.34, .34):
            M.cyl((s * .6 - .04, .07, z), (s * .6 + .04, .07, z), .07, 'Black', n=14)
    M.box((0, .72, -.5), (.56, .2, .012), 'Crema', .01); M.text('SCARTI', (0, .72, -.512), .11, 'Green', .01); M.solid((0, .55, 0), (1.6, 1.1, 1.05))
    return M


def fiche_valigetta():
    """La valigetta aperta: velluto rosso e cinque file di fiches."""
    M = Mesh('fiches')
    M.box((0, .2, 0), (1.9, .36, 1.2), 'Noce', .07); M.box((0, .37, 0), (1.74, .04, 1.04), 'Vino', .01)
    with M.at(0, .38, .6):
        M.box((0, .58, .12), (1.9, 1.16, .16), 'Noce', .07); M.box((0, .58, .035), (1.72, .98, .02), 'Vino', .02)
    for i, (c, e) in enumerate((('Corallo', 'Crema'), ('Petrolio', 'Ocra'), ('Crema', 'Vino'), ('Ocra', 'Vino'), ('Vino', 'Crema'))):
        z = -.38 + i * .185
        for k in range(20):
            x = -.76 + k * .08
            M.cyl((x, .45, z), (x + .07, .45, z), .085, c if k % 4 else e, n=18)
    with M.at(0, .98, .62):
        with M.at(0, 0, 0, 0, 1.15):
            cups(M, -.03, 0, 1.5)
    for s in (-1, 1):
        M.box((s * .6, .28, -.62), (.16, .16, .05), 'Ottone', .02)
    M.tube([(-.2, .2, -.61), (-.18, .2, -.76), (.18, .2, -.76), (.2, .2, -.61)], .035, 'Black', 8)
    return M


def sacco_scarti():
    M = Mesh('scarti')
    M.lathe((0, 0, 0), [(.02, 0), (.46, .02), (.62, .22), (.62, .55), (.45, .86), (.17, 1.04), (.14, 1.1), (.3, 1.24), (.25, 1.27), (.02, 1.16)], 'Black', 26)
    M.lathe((0, 1.05, 0), [(.15, 0), (.19, .03), (.15, .07)], 'Ocra', 18); r = random.Random(3)
    for i in range(7):
        a = r.uniform(3.4, 6); M.cyl((.55 * m.cos(a), .2 + .1 * i, .55 * m.sin(a) - .03), (.58 * m.cos(a), .2 + .1 * i, .58 * m.sin(a) - .05), .07, ('Crema', 'Corallo')[i % 2], n=14)
    M.box((0, .5, -.6), (.44, .28, .03), 'Crema', .02); M.text('SCARTI', (0, .5, -.62), .11, 'Black', .01)
    return M


MODELS = (LabStanza, Stampante, StampanteTesta, StampanteUgello, Bobina, FichesGrezze, Coloratrice, FichesPronte, Scaffale, BancoLab, Bidone, Scarti, Cassone)


def export(o, path):
    for q in bpy.data.objects:
        q.select_set(q is o)
    bpy.context.view_layer.objects.active = o
    bpy.ops.export_scene.fbx(filepath=str(path), use_selection=True, bake_space_transform=True, add_leaf_bones=False, bake_anim=False, mesh_smooth_type='OFF', use_mesh_modifiers=False, use_triangles=True)


def icon(M, name, size=(192, 192), angle=24, front=False):
    s = bpy.context.scene; preview.clear(); M.build(surfaces.blender); preview.stage((42, 35), 3.4, (.8, .85, .95), 1.1, 24, size); s.render.film_transparent = True
    v = M.v; c = [(min(p[i] for p in v) + max(p[i] for p in v)) / 2 for i in range(3)]; r = max(max(p[1] for p in v) - c[1], max(m.hypot(p[0] - c[0], p[2] - c[2]) for p in v) * .84); a = m.radians(angle); d = r * 5.2
    preview.shot(surfaces.OUT / 'Icons' / f'{name}.png', (c[0] - d * m.sin(a), c[1] + d * .42, c[2] - d * m.cos(a)), c, 24); surfaces.icon_meta(surfaces.OUT / 'Icons' / f'{name}.png'); s.render.film_transparent = False


if __name__ == '__main__':
    for f in MODELS if '--shots' not in sys.argv else ():
        M = f(); preview.clear(); o = M.build(surfaces.blender); export(o, OUT / f'{M.name}.fbx'); surfaces.model_meta(OUT / f'{M.name}.fbx'); print(M.name, sum(len(q) - 2 for q in M.f))
    for f, n in () if '--shots' in sys.argv else ((fiche_valigetta, 'fiches'), (sacco_scarti, 'scarti')):
        M = f(); M.name = 'Food_' + n; preview.clear(); o = M.build(surfaces.blender); export(o, OUT / f'Food_{n}.fbx'); surfaces.model_meta(OUT / f'Food_{n}.fbx'); print(M.name, sum(len(q) - 2 for q in M.f))
    if '--shots' not in sys.argv:
        icon(fiche_valigetta(), 'fiches'); icon(sacco_scarti(), 'scarti'); icon(Stampante(), 'Stampante', (256, 192)); icon(Coloratrice(), 'Coloratrice', (256, 192)); icon(Bobina(), 'Bobina', (192, 192), 60); icon(LabStanza(), 'x') if False else None
    if '--shots' in sys.argv:
        F = pathlib.Path(sys.argv[sys.argv.index('--shots') + 1]); preview.clear()
        def put(f, x, y, z, yaw=0, k=1):
            o = f().build(surfaces.blender); preview.place(o, x, y, z, yaw); o.scale = (k, k, k); return o
        put(LabStanza, 0, 0, 0)
        for i in range(4):
            z = 1.5 + i * 1.62; put(Stampante, -3.72, 0, z, -90); put(Bobina, -3.72, 1.3, z - .58, -90)
            put(StampanteTesta, -3.72, .84, z, -90); put(StampanteUgello, -3.72, .84, z + .1, -90); put(FichesGrezze, -3.72, .785, z, -90)
        put(Coloratrice, 3.78, 0, 2.2, 90); put(FichesPronte, 3.78, .93, 1.45, 90, .7); put(BancoLab, 3.9, 0, 4.9, 90)
        for x in (-1.05, .95):
            put(Scaffale, x, 0, 7.62)
            for y in (.205, .705, 1.205):
                for i in range(4): put(FichesPronte, x - .66 + i * .44, y, 7.6)
        put(Bidone, 2.9, 0, 7.3); put(Scarti, 2.9, .55, 7.3)
        for x, z in ((-2.3, 2.7), (2.3, 2.7), (-2.3, 5.6), (2.3, 5.6)):
            l = bpy.data.lights.new('l', 'POINT'); l.energy = 60; l.color = (1, .8, .55); l.shadow_soft_size = .12; o = bpy.data.objects.new('l', l); bpy.context.scene.collection.objects.link(o); o.location = kit.to_blender((x, 2.1, z))
        preview.stage((42, 35), 0, (.5, .5, .6), .5, 10, (900, 506))
        for n, a, b, v in (('lab1', (0, 1.65, .5), (0, 1.2, 6), 66), ('lab2', (-1.6, 1.65, 3.2), (-3.7, 1.0, 2.9), 62), ('lab3', (1.4, 1.65, 3.4), (3.8, 1.0, 2.9), 66)):
            if sys.argv[-1] in (n, str(F)):
                preview.shot(F / f'{n}.png', a, b, v)
