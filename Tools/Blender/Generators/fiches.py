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


def vent(M, x, y, z, w, n, tone='Black', axis='z', gap=.035):
    """Feritoie: poche righe scure, mai un pannello intero."""
    for i in range(n):
        M.box((x, y + i * gap, z), (w, .012, .01) if axis == 'z' else (.01, .012, w), tone, .003)


def PortaBoss():
    """L'arco di pietra sul molo senza le ante: dentro e' buio, e qualcuno guarda."""
    M = Mesh('PortaBoss'); from kit import arch
    M.prism(arch(0, 0, 2.3, 2.55, 14), -.2, -.17, 'Black', 'z')
    return M


def anta(name, s):
    """Un'anta della porta, col cardine nell'origine: s = 1 si stende verso destra, -1 verso sinistra."""
    M = Mesh(name)
    for k in range(4):
        x = .14 + k * .26; h = 1.4 + m.sqrt(max(.02, 1.12 ** 2 - x * x)); M.box((s * (1.12 - x), h / 2 + .02, 0), (.25, h - .04, .05), 'FrameBlue', .012)
    for y in (.5, 1.4):
        M.box((s * .57, y, -.04), (1.0, .1, .03), 'Iron', .01)
    M.ball((s * 1.02, 1.08, -.06), .04, 'Gold', 10, 7); return M


def AntaBoss():
    return anta('AntaBoss', 1)


def AntaBossB():
    return anta('AntaBossB', -1)


def LabStanza():
    """La stanza del Principale: volta chiara, fascia verde, cemento liscio, luci lineari. In fondo una pedana col tappeto rosso."""
    M = Mesh('LabStanza'); hw = W / 2; side = 2.35
    def arc(z, k=0.):
        a = [(-hw - k, 0), (-hw - k, side)]
        a += [(-(hw + k) * m.cos(t), side + (TOP - side + k) * m.sin(t)) for t in (i * m.pi / 20 for i in range(1, 20))]
        return [(x, y, z) for x, y in a + [(hw + k, side), (hw + k, 0)]]
    n = len(arc(0)); rows = [arc(D * j / 8) for j in range(9)]
    M.sheet([[r[i] for i in range(n)] for r in rows], 'Gesso', True, flip=True)
    for z, flip in ((0, True), (D, False)):
        p = arc(z); v = p + [(0, 1.5, z)]; f = [(i, i + 1, n) for i in range(n - 1)] + [(n - 1, 0, n)]
        M.add(v, [tuple(reversed(q)) for q in f] if not flip else f, 'Gesso', orient=False)
    M.sheet([[(-hw + W * i / 9, 0, D * j / 8) for i in range(10)] for j in range(9)], 'Cemento', False)
    for s in (-1, 1):
        M.box((s * (hw - .02), .55, D / 2), (.05, 1.1, D), 'Petrolio'); M.box((s * (hw - .04), 1.12, D / 2), (.08, .05, D), 'Grafite', .01); M.box((s * (hw - .04), .06, D / 2), (.08, .12, D), 'Grafite', .01)
        M.box((s * (hw + 1.0) / 2, .55, .02), (hw - 1.0, 1.1, .05), 'Petrolio'); M.box((s * (hw + 1.0) / 2, 1.12, .04), (hw - 1.0, .05, .08), 'Grafite', .01)
    M.box((0, .55, D - .02), (W, 1.1, .05), 'Petrolio'); M.box((0, 1.12, D - .04), (W, .05, .08), 'Grafite', .01)
    for z in (.12, D / 3, D * 2 / 3, D - .12):     # costoloni
        a, b = arc(z - .12, -.02), arc(z - .12, -.16); c, d = arc(z + .12, -.02), arc(z + .12, -.16)
        M.sheet([b, d], 'Avorio', True, flip=True); M.sheet([a, b], 'Avorio', False, flip=True); M.sheet([d, c], 'Avorio', False, flip=True)
    for s in (-1, 1):                              # portone d'uscita
        for k in range(4):
            M.box((s * (.13 + k * .245), 1.08, .07), (.235, 2.14, .06), 'FrameBlue', .012)
        for y in (.5, 1.6):
            M.box((s * .5, y, .11), (.92, .1, .03), 'Iron', .01)
        M.box((s * 1.09, 1.15, .07), (.16, 2.3, .16), 'Grafite', .02); M.cyl((s * .1, .95, .15), (s * .1, 1.2, .15), .014, 'Chrome', n=8)
    M.box((0, 2.36, .07), (2.34, .18, .18), 'Grafite', .02); M.box((0, 2.62, .06), (.8, .24, .05), 'Petrolio', .02); M.text('USCITA', (0, 2.62, .095), .15, 'Avorio', .02, yaw=180)
    for x, z in ((-2.3, 2.7), (2.3, 2.7), (-2.3, 5.4), (2.3, 5.4)):        # lampade lineari
        h = side + (TOP - side) * m.sqrt(1 - (x / hw) ** 2)
        for q in (-.6, .6):
            M.cyl((x, 2.5, z + q), (x, h - .02, z + q), .008, 'Black', n=5)
        M.box((x, 2.46, z), (.16, .08, 1.7), 'Grafite', .015); M.box((x, 2.415, z), (.11, .02, 1.6), 'Bulb', .006)
    for x in (-hw + .1, hw - .1):                  # una canalina sola per lato
        M.cyl((x, 2.1, .3), (x, 2.1, D - .3), .03, 'Steel', n=10)
        for z in (1.0, 3.4, 5.8):
            M.box((x, 2.1, z), (.09, .12, .12), 'Steel', .015)
    # pedana e tappeto del Principale, lo stemma alle spalle
    M.box((0, .09, D - 1.05), (2.9, .18, 2.0), 'Noce', .03); M.box((0, .19, D - 1.05), (2.5, .02, 1.7), 'Velluto', .008); M.box((0, .012, 3.9), (1.5, .02, 3.9), 'Velluto', .008)
    for s in (-1, 1):
        M.box((s * .7, .024, 3.9), (.05, .006, 3.9), 'Ottone')
    with M.at(0, 2.72, D - .03, 0, 1.35):
        M.prism([(.36 * m.cos(a), .36 * m.sin(a)) for a in (i * TAU / 40 for i in range(40))], -.03, 0, 'Grafite', 'z'); M.prism([(.325 * m.cos(a), .325 * m.sin(a)) for a in (i * TAU / 40 for i in range(40))], -.036, -.03, 'Petrolio', 'z'); cups(M, -.05, -.036, .95)
    return M


def Trono():
    """Il trono del Principale: schienale alto trapuntato, braccioli tondi, oro dove non serve."""
    M = Mesh('Trono')
    M.box((0, .2, .05), (1.0, .2, .86), 'Noce', .05); M.box((0, .38, .0), (.84, .2, .78), 'Velluto', .07)
    M.box((0, 1.12, .42), (.98, 1.6, .2), 'Noce', .08); M.box((0, 1.12, .31), (.8, 1.38, .1), 'Velluto', .05)
    for i in range(3):
        for j in range(4):
            M.ball((-.25 + i * .25, .68 + j * .3, .255), .026, 'Gold', 10, 7)
    for s in (-1, 1):
        M.box((s * .5, .56, .02), (.16, .34, .8), 'Noce', .05); M.cyl((s * .5, .77, -.4), (s * .5, .77, .36), .1, 'Velluto', n=18); M.ball((s * .5, .77, -.41), (.1, .1, .03), 'Gold', 16, 10)
        M.ball((s * .44, 1.98, .42), .085, 'Gold', 14, 10)
        for z in (-.3, .42):
            M.lathe((s * .42, 0, z), [(.05, 0), (.075, .05), (.05, .11)], 'Gold', 14)
    M.lathe((0, 1.9, .42), [(.17, 0), (.19, .02), (.15, .05), (.16, .09), (.02, .11)], 'Gold', 20)
    for k in range(5):
        a = -.13 + k * .065; M.prism([(a - .03, 1.98), (a + .03, 1.98), (a, 2.1 + (.05 if k == 2 else 0))], .4, .44, 'Gold', 'z')
    return M


# ---- le insegne del Principale: fuori dal guardaroba, si montano solo su di lui (Laboratorio.cs, Crown1)
def pelle(M, grid, mat, heart, out=True):
    """Un velo di stoffa o metallo col dritto verso l'esterno rispetto a heart (o verso l'interno)."""
    import numpy as np
    from kit import to_blender
    g = np.array([[to_blender(p) for p in r] for r in grid]); a, b, c = g[:-1, :-1], g[:-1, 1:], g[1:, :-1]
    k = (np.cross(b - a, c - a) * (a - np.array(to_blender(heart)))).sum()
    M.sheet(grid, mat, True, flip=(k < 0) == out)


def pelo(M, pts, r, seed=1, mat='Snow'):
    """Bordo di pelliccia: ciuffi fitti e disuguali lungo una linea."""
    import random
    q = random.Random(seed)
    for i, p in enumerate(pts):
        k = r * q.uniform(.82, 1.16); M.ball(tuple(c + q.uniform(-.2, .2) * r for c in p), (k, k * q.uniform(.9, 1.15), k), mat, 9, 6, .2, i)


def lungo(pts, n):
    """n punti a distanza uguale lungo una spezzata."""
    L = [0]
    for a, b in zip(pts, pts[1:]):
        L.append(L[-1] + m.dist(a, b))
    out = []
    for i in range(n):
        t = L[-1] * i / (n - 1); k = min(max(j for j in range(len(L)) if L[j] <= t + 1e-9), len(pts) - 2); u = (t - L[k]) / (L[k + 1] - L[k]); out.append(tuple(a + (b - a) * u for a, b in zip(pts[k], pts[k + 1])))
    return out


def ReCappuccio():
    """Cappuccio bianco profondo, a punta, foderato di scuro e bordato di pelliccia."""
    M = Mesh('ReCappuccio'); n = 40
    def ring(z, k, grow=0.):
        r = []
        for i in range(n + 1):
            a = m.tau * i / n; s, c = m.sin(a), m.cos(a); w = 1 + .022 * m.sin(7 * a + 9 * z) * (1 if s < .5 else .3)
            x = (.285 + grow) * k * w * c; y = 1.49 + ((.33 + grow) if s > 0 else (.27 + grow)) * k * w * s + .07 * max(0, s) ** 8 * (.4 + .6 * m.sin(m.pi * min(1, max(0, (.3 - z) / .5))))
            r.append((x, y, z + .035 * max(0, s) - .03 * max(0, -s)))
        return r
    prof = [(.235, .80), (.2, .845), (.13, .9), (.05, .95), (-.04, .96), (-.12, .9), (-.2, .76), (-.26, .54), (-.295, .28), (-.305, .02)]
    pelle(M, [ring(z, k) for z, k in prof], 'Avorio', (0, 1.5, 0)); pelle(M, [ring(z - .004, k * .93) for z, k in prof], 'Grafite', (0, 1.5, 0), False)
    pelo(M, lungo(ring(.232, .8), 64)[:-1], .028, 4)
    M.tube([(x * .955, 1.49 + (y - 1.49) * .955, z - .012) for x, y, z in ring(.24, .8)], .011, 'Gold', 8)
    return M


def ReMaschera():
    """Maschera d'acciaio: fronte alta, feritoie, crinale del naso, griglia sulla bocca. Il diadema d'oro la chiude in alto."""
    M = Mesh('ReMaschera')
    def face(u, v, k=0.):
        """u da -1 a 1 attraverso il viso, v da 0 (mento) a 1 (fronte)."""
        w = .178 * (.66 + .34 * m.sin(m.pi * min(1, .16 + .62 * v)) ** .8); a = u * 1.12
        z = .03 + .162 * m.cos(a) + .012 * m.sin(m.pi * v) + .034 * max(0, 1 - abs(u) * 5.5) * m.sin(m.pi * min(1, max(0, (v - .2) / .5)))
        z -= .018 * m.exp(-((v - .60) / .06) ** 2) * m.exp(-((abs(u) - .42) / .26) ** 2)
        return (w * m.sin(a) / m.sin(1.12), 1.262 + .36 * v, z + k)
    N, K = 36, 30
    pelle(M, [[face(-1 + 2 * i / N, j / K) for i in range(N + 1)] for j in range(K + 1)], 'Steel', (0, 1.45, 0))
    for s in (-1, 1):
        # feritoie buie con dentro un filo di luce, sotto un sopracciglio d'acciaio
        M.tube([face(s * (.17 + .055 * i), .592 + .006 * i, .004) for i in range(9)], .0125, 'Black', 8)
        M.tube([face(s * (.27 + .05 * i), .594 + .005 * i, .0135) for i in range(5)], .0042, 'NeonGold', 6)
        M.tube([face(s * (.07 + .088 * i), .645 + .022 * m.sin(i * .36), .004) for i in range(10)], .0125, 'Chrome', 8)
        M.tube([face(s * (.98 - .03 * m.sin(m.pi * j / 12)), .04 + .9 * j / 12, .002) for j in range(13)], .009, 'Gold', 8)
        # solco dallo zigomo alla mascella, e i chiodi
        M.tube([face(s * (.78 - .4 * (i / 8) ** 1.4), .5 - .34 * i / 8, .001) for i in range(9)], .005, 'Grafite', 6)
        for v in (.2, .42, .76):
            M.ball(face(s * .87, v, .002), .0085, 'Gold', 8, 6)
        for i in range(3):
            M.tube([face(s * (.07 + .11 * i), .13 + .01 * i, .002), face(s * (.07 + .115 * i), .27 - .015 * i, .002)], .0062, 'Black', 6)
    M.tube([face(0, v / 20, .003) for v in range(13, 21)], .008, 'Gold', 8)
    M.tube([face(-.9 + 1.8 * i / 16, .035, .003) for i in range(17)], .009, 'Gold', 8)
    # diadema: fascia e cinque punte, quella di mezzo con la pietra
    M.tube([face(-.97 + 1.94 * i / 20, .93, .006) for i in range(21)], .0165, 'Gold', 8)
    for i, h in ((-2, .05), (-1, .07), (0, .105), (1, .07), (2, .05)):
        p = face(i * .36, .94, .006); M.cyl(p, (p[0] * 1.05, p[1] + h, p[2] + .012), .019, 'Gold', .002, 8); M.ball((p[0] * 1.05, p[1] + h, p[2] + .012), .008, 'Gold', 8, 6)
    p = face(0, .935, .02); M.ball(p, (.019, .025, .013), 'Velluto', 14, 9)
    return M


def ReCorazza():
    """Pettorale chiaro inciso, con nervature, gorgiera e cinturone d'oro."""
    M = Mesh('ReCorazza'); A = 1.42
    def skin(u, y, k=0.):
        t = (y - .66) / .54; a = u * A; fold = .014 * max(0, 1 - abs(abs(u) - .34) / .3) * m.sin(m.pi * min(1, max(0, (t - .42) / .5)))
        return ((.262 + .035 * m.sin(m.pi * t * .8) + k) * m.sin(a), y, (.208 + .03 * m.sin(m.pi * min(1, t * .9 + .08)) + fold + k) * m.cos(a))
    N, K = 32, 18
    pelle(M, [[skin(-1 + 2 * i / N, .66 + .54 * j / K) for i in range(N + 1)] for j in range(K + 1)], 'Marble', (0, .9, 0))
    for y in (.78, .845, .91):       # lamine sull'addome
        M.tube([skin(-.62 + 1.24 * i / 16, y - .03 * m.cos(m.pi * (i / 16 - .5)), .002) for i in range(17)], .0085, 'Stone', 6)
    M.tube([skin(0, .74 + .42 * i / 10, .002) for i in range(11)], .008, 'Gold', 6)
    for s in (-1, 1):
        M.tube([skin(s * (.06 + .62 * i / 12), 1.0 - .035 * m.sin(m.pi * i / 12) + .06 * (i / 12) ** 2, .003) for i in range(13)], .009, 'Gold', 6)
    M.lathe((0, 0, .005), [(.262, .655), (.272, .67), (.272, .725), (.262, .74)], 'Grafite', 32); M.lathe((0, 0, .005), [(.266, .675), (.278, .683), (.278, .712), (.266, .72)], 'Gold', 32)
    M.box((0, .698, .275), (.14, .095, .03), 'Gold', .012); M.ball((0, .698, .292), (.032, .032, .012), 'Velluto', 14, 8)
    M.lathe((0, 0, .0), [(.17, 1.14), (.15, 1.2), (.145, 1.27), (.155, 1.285)], 'Steel', 28)
    return M


def ReMantello():
    """Mantello di panno bianco pesante: copre le spalle, passa sopra i braccioli e si allarga fino a terra. Pelliccia e fibbia tonda."""
    M = Mesh('ReMantello'); K, N = 30, 40
    # quota, mezza larghezza, quanto sporge davanti, dove finisce il lembo: prima le spalle, poi i braccioli, poi giu' fino a terra
    prof = lungo([(1.26, .14, .15, .10), (1.21, .26, .2, .14), (1.14, .36, .25, .19), (1.06, .46, .31, .24), (1.01, .6, .4, .29), (.94, .7, .47, .33), (.74, .735, .5, .35), (.45, .79, .55, .37), (.25, .88, .62, .39), (.165, 1.0, .74, .41), (.15, 1.12, .88, .42)], K)
    for s in (-1, 1):
        def cloth(t, u, k=0.):
            """t dal collo a terra, u da dietro al lembo davanti."""
            i = min(K - 2, int(t * (K - 1))); w = t * (K - 1) - i; y, X, Z, e = (p + (q - p) * w for p, q in zip(prof[i], prof[i + 1]))
            f = max(0, t - .22) / .78; wave = .042 * f * m.sin(u * 23 + 1.2 * t) + .02 * f * m.sin(u * 41 + 2.2); X += wave - k; Z += wave - k
            a0 = m.pi - min(1, t * 2.6) * 1.05; a1 = m.asin(min(1, (e / X) ** 1.5)); a = a0 + (a1 - a0) * u; q = lambda v: m.copysign(abs(v) ** (2 / 3), v)
            return (s * X * q(m.sin(a)), y - k * .8 * (1 - f) + .012 * f * m.sin(u * 31), (Z if m.cos(a) > 0 else .34) * q(m.cos(a)))
        c = (s * .3, .5, .05)
        pelle(M, [[cloth(i / (K - 1), j / (N - 1)) for j in range(N)] for i in range(K)], 'Avorio', c); pelle(M, [[cloth(i / (K - 1), j / (N - 1), .016) for j in range(N)] for i in range(K)], 'Velluto', c, False)
        pelo(M, lungo([cloth(i / 40, 1) for i in range(3, 41)], 74), .03, 7 + s)
        M.tube([cloth(.9, .04 + .93 * j / 40, -.004) for j in range(41)], .009, 'Gold', 6)
        # la stella del Principale ricamata in oro sul davanti del panno
        at = lambda r, a: cloth(.60 + r * m.cos(a), .80 + r * .95 * m.sin(a), -.004)
        for r in (.105, .068):
            M.tube([at(r, m.tau * i / 32) for i in range(33)], .0065, 'Ottone', 6)
        for i in range(8):
            M.tube([at(.13 * j / 5, m.tau * i / 8) for j in range(6)], .0055, 'Ottone', 6)
        # cordone dalla fibbia alla spalla
        M.tube([(s * (.07 + .2 * i / 10), 1.12 + .075 * i / 10 - .028 * m.sin(m.pi * i / 10), .285 - .07 * (i / 10) ** 2) for i in range(11)], .013, 'Gold', 8)
    # schiena: dal collo alla seduta, contro il velluto del trono
    pelle(M, [[(-.44 + .88 * j / 12, 1.24 - .6 * i / 8 - .3 * (abs(j / 6 - 1)) ** 2.5 * (1 - i / 8) * .6, -.19 - .14 * min(1, i / 3)) for j in range(13)] for i in range(9)], 'Avorio', (0, .9, 0))
    # collo di pelliccia in due giri
    for r, rz, y, n, b in ((.235, .2, 1.235, 40, .05), (.33, .245, 1.16, 52, .046)):
        pelo(M, [(r * m.sin(a), y + .02 * m.cos(a) * -1, rz * m.cos(a) - .01) for a in (m.tau * i / n for i in range(n)) if not (m.cos(a) > .9)], b, int(r * 100))
    # fibbia: disco d'oro, smalto, stella a otto punte
    with M.at(0, 0, .268):
        for r, d, t in ((.088, .03, 'Gold'), (.07, .036, 'Petrolio')):
            M.cyl((0, 1.115, 0), (0, 1.115, d), r, t, n=28)
        star = [((.058 if i % 2 == 0 else .024) * m.sin(m.tau * i / 16), 1.115 + (.058 if i % 2 == 0 else .024) * m.cos(m.tau * i / 16)) for i in range(16)]; M.prism(star, .03, .044, 'Gold', 'z'); M.ball((0, 1.115, .046), (.014, .014, .008), 'Velluto', 12, 7)
        for i in range(12):
            a = m.tau * i / 12; M.ball((.079 * m.sin(a), 1.115 + .079 * m.cos(a), .03), .0065, 'Chrome', 7, 5)
    return M


def ReBracciale():
    """Avambraccio corazzato, due fasce d'oro. Gomito sull'asse, origine a terra."""
    M = Mesh('ReBracciale'); M.lathe((0, 0, 0), [(.083, .58), (.092, .6), (.094, .7), (.102, .8), (.108, .85), (.1, .87)], 'Marble', 22)
    for y, r in ((.605, .094), (.83, .107)):
        M.lathe((0, 0, 0), [(r, y - .014), (r + .009, y - .007), (r + .009, y + .007), (r, y + .014)], 'Gold', 22)
    M.ball((0, .885, -.05), (.07, .07, .06), 'Steel', 14, 9); return M


def ReSchiniere():
    """Schiniere con ginocchiera a punta."""
    M = Mesh('ReSchiniere'); M.lathe((0, 0, 0), [(.088, .09), (.098, .11), (.1, .22), (.108, .32), (.104, .37)], 'Marble', 22)
    for y, r in ((.115, .099), (.3, .107)):
        M.lathe((0, 0, 0), [(r, y - .014), (r + .009, y - .007), (r + .009, y + .007), (r, y + .014)], 'Gold', 22)
    M.ball((0, .385, .03), (.1, .1, .1), 'Steel', 18, 11); M.ball((0, .39, .125), (.03, .04, .016), 'Gold', 12, 8)
    M.tube([(0, .13 + .17 * i / 6, .104 + .008 * m.sin(m.pi * i / 6)) for i in range(7)], .009, 'Gold', 6); return M


INSEGNE = (ReCappuccio, ReMaschera, ReCorazza, ReMantello, ReBracciale, ReSchiniere)


def Stampante():
    """Stampante 3D chiusa: corpo grafite con sportello di vetro, mobiletto avorio, bobina sul fianco. Alta 1,75."""
    M = Mesh('Stampante')
    M.box((0, .36, 0), (1.04, .62, .82), 'Avorio', .025, solid=True); M.box((0, .7, 0), (1.1, .05, .88), 'Grafite', .014)
    for s in (-1, 1):
        M.box((s * .262, .37, -.416), (.49, .54, .02), 'Avorio', .01); M.cyl((s * .05, .36, -.45), (s * .05, .56, -.45), .011, 'Grafite', n=8)
        for z in (-.33, .33):
            M.lathe((s * .44, 0, z), [(.05, 0), (.05, .02), (.025, .05)], 'Black', 12)
    # scocca: fondo, tetto, fianchi e retro, aperta davanti
    M.box((0, .75, 0), (1.06, .06, .84), 'Grafite', .012); M.box((0, 1.69, 0), (1.06, .13, .84), 'Grafite', .03); M.box((0, 1.2, .4), (1.06, .9, .04), 'Grafite')
    for s in (-1, 1):
        M.box((s * .51, 1.2, 0), (.05, .9, .84), 'Grafite', .01); M.box((s * .48, 1.2, -.4), (.1, .94, .05), 'Grafite', .012)
    M.box((0, 1.2, -.415), (.86, .8, .012), 'Pane'); M.cyl((.38, 1.05, -.45), (.38, 1.35, -.45), .012, 'Steel', n=8)
    M.box((0, 1.6, -.3), (.8, .02, .04), 'Bulb', .005); M.text('FILO', (-.34, 1.69, -.43), .085, 'Avorio', .012)
    M.box((.31, 1.69, -.43), (.26, .1, .02), 'Petrolio', .012); M.ball((.13, 1.69, -.425), .016, 'NeonGreen', 8, 6)
    M.box((0, .79, 0), (.76, .02, .62), 'Steel', .006); M.box((0, .803, 0), (.7, .01, .56), 'Black', .003)
    vent(M, .537, .9, .05, .4, 4, axis='x')
    M.cyl((-.62, 1.3, 0), (-.5, 1.3, 0), .02, 'Black', n=10); M.tube([(-.58, 1.47, 0), (-.56, 1.66, .05), (-.48, 1.78, .1), (-.2, 1.79, .1), (0, 1.74, .05)], .009, 'Avorio', 6)
    return M


def StampanteTesta():
    """Trave che corre avanti e indietro. Origine al centro del piano."""
    M = Mesh('StampanteTesta'); M.box((0, .16, 0), (.9, .04, .035), 'Steel', .006); M.box((0, .2, 0), (.9, .014, .02), 'Grafite', .003)
    for s in (-1, 1):
        M.box((s * .44, .17, 0), (.05, .1, .1), 'Grafite', .012)
    return M


def StampanteUgello():
    M = Mesh('StampanteUgello')
    M.box((0, .17, -.035), (.12, .15, .08), 'Rosso', .016); vent(M, .0, .16, -.077, .06, 3, gap=.02); M.box((0, .08, -.03), (.05, .04, .05), 'Grafite', .006); M.cyl((0, .012, -.03), (0, .062, -.03), .003, 'Ottone', r2=.018, n=12)
    for s in (-1, 1):
        M.tube([(s * .025, .24, -.02), (s * .03, .36, .02), (s * .03, .52, .16)], .007, 'Avorio', 6)
    return M


def Bobina():
    """Bobina: flange scure a raggi, filo chiaro. Asse lungo x."""
    M = Mesh('Bobina')
    for s in (-1, 1):
        M.tube([(s * .05, .165 * m.cos(a), .165 * m.sin(a)) for a in (k * TAU / 32 for k in range(33))], .012, 'Grafite', 6); M.cyl((s * .045, 0, 0), (s * .056, 0, 0), .062, 'Grafite', n=22); M.cyl((s * .056, 0, 0), (s * .059, 0, 0), .05, 'Petrolio', n=22)
        for k in range(6):
            a = k * TAU / 6; M.cyl((s * .05, .05 * m.cos(a), .05 * m.sin(a)), (s * .05, .16 * m.cos(a), .16 * m.sin(a)), .01, 'Grafite', n=6)
    M.cyl((-.045, 0, 0), (.045, 0, 0), .14, 'Avorio', n=28)
    for i in range(6):
        M.tube([(-.038 + i * .0152, .142 * m.cos(a), .142 * m.sin(a)) for a in (k * TAU / 24 for k in range(25))], .005, 'Avorio', 5)
    return M


def FichesGrezze():
    """Venti pile di fiches appena stampate, grigie."""
    M = Mesh('FichesGrezze')
    for i in range(5):
        for j in range(4):
            for k in range(6):
                M.cyl((-.24 + i * .12, k * .011, -.18 + j * .12), (-.24 + i * .12, k * .011 + .009, -.18 + j * .12), .046, 'Steel', n=14)
    return M


def Coloratrice():
    """Macchina del colore: tramoggia col coperchio, camera col vetro e i rulli, tre serbatoi, nastro d'uscita. Larga 1,9."""
    M = Mesh('Coloratrice')
    M.box((0, .46, 0), (1.8, .62, .8), 'Avorio', .03, solid=True); M.box((0, .8, 0), (1.88, .06, .88), 'Grafite', .014)
    for s in (-1, 1):
        M.box((s * .44, .46, -.408), (.8, .5, .02), 'Avorio', .01); M.cyl((s * .09, .4, -.44), (s * .09, .6, -.44), .012, 'Grafite', n=8)
        for z in (-.3, .3):
            M.cyl((s * .74 - .025, .07, z), (s * .74 + .025, .07, z), .07, 'Black', n=16); M.box((s * .74, .13, z), (.07, .04, .07), 'Steel', .008)
    # tramoggia in un pezzo solo, parete fuori e dentro, chiusa da un piano: le fiches ci stanno appoggiate
    M.loft([[(-.66 + a * q, y, b * q) for a, b in ((-.27, -.27), (.27, -.27), (.27, .27), (-.27, .27))] for y, q in ((.94, .5), (1.12, .56), (1.42, 1), (1.5, 1.02), (1.5, .92), (1.42, .9), (1.3, .74))], 'Avorio', False)
    M.box((-.66, 1.305, 0), (.395, .012, .395), 'Grafite')
    M.box((-.66, .88, 0), (.4, .14, .46), 'Grafite', .02); M.box((-.43, .95, 0), (.16, .16, .3), 'Grafite', .02); M.box((-.66, 1.7, .305), (.56, .42, .03), 'Avorio', .012, tilt=(-12, 0))
    for s in (-1, 1):
        M.cyl((-.66 + s * .17 - .05, 1.505, .275), (-.66 + s * .17 + .05, 1.505, .275), .02, 'Grafite', n=12)
    M.box((.08, 1.03, .03), (.94, .42, .58), 'Avorio', .05); M.box((.02, 1.03, -.268), (.66, .27, .02), 'Grafite', .03); M.box((.02, 1.03, -.281), (.6, .21, .01), 'Glass', .02); M.cyl((-.2, 1.05, -.282), (.24, 1.05, -.282), .05, 'Rosso', n=18)
    for s in (-.215, .255):
        M.box((s, 1.05, -.285), (.03, .13, .07), 'Grafite', .008)
    M.box((.49, 1.03, -.268), (.13, .3, .02), 'Grafite', .012); M.cyl((.49, 1.11, -.276), (.49, 1.11, -.3), .028, 'NeonGreen', n=16); M.cyl((.49, 1.0, -.276), (.49, 1.0, -.285), .042, 'Ocra', n=18); M.cyl((.49, 1.0, -.285), (.49, 1.0, -.315), .03, 'Rosso', n=16)
    M.cyl((-.2, 1.44, .2), (.46, 1.44, .2), .022, 'Grafite', n=10)
    for s in (-.2, .46):
        M.cyl((s, 1.22, .2), (s, 1.44, .2), .022, 'Grafite', n=10)
    M.box((.13, 1.285, .05), (.66, .1, .25), 'Grafite', .02)   # il collettore su cui poggiano i serbatoi
    for i, c in enumerate(('Rosso', 'Petrolio', 'Avorio')):
        x = -.08 + i * .21
        M.cyl((x, 1.36, .05), (x, 1.62, .05), .085, c, n=22); M.cyl((x, 1.62, .05), (x, 1.72, .05), .084, 'VetroAcqua', n=22); M.cyl((x, 1.72, .05), (x, 1.76, .05), .09, 'Grafite', n=22); M.cyl((x, 1.33, .05), (x, 1.36, .05), .09, 'Grafite', n=22)
    M.box((.76, .88, -.02), (.42, .07, .36), 'Grafite', .014); M.box((.76, .92, -.02), (.4, .012, .28), 'Black'); M.cyl((.97, .9, -.17), (.97, .9, .13), .035, 'Steel', n=14)
    M.box((.66, 1.04, .1), (.06, .2, .4), 'Avorio', .02); M.cyl((.42, 1.24, .2), (.42, 1.36, .2), .03, 'NeonGreen', n=14)
    M.text('TINTA', (-.36, .62, -.42), .1, 'Petrolio', .01)
    return M


def FichesPronte():
    """Un vassoio di pile finite, coi colori del casino'."""
    M = Mesh('FichesPronte')
    for i in range(4):
        for j in range(3):
            c = (('Rosso', 'Avorio'), ('Petrolio', 'Avorio'), ('Ocra', 'Avorio'), ('Grafite', 'Avorio'))[(i + j) % 4]
            for k in range(7):
                M.cyl((-.15 + i * .1, k * .0115, -.1 + j * .1), (-.15 + i * .1, k * .0115 + .0105, -.1 + j * .1), .045, c[0], n=12)
                for q in range(3):
                    a = (q + k * .31 + i) * TAU / 3; M.box((-.15 + i * .1 + .0435 * m.cos(a), k * .0115 + .005, -.1 + j * .1 + .0435 * m.sin(a)), (.012, .0108, .012), c[1])
            M.prism([(-.15 + i * .1 + .03 * m.cos(t), -.1 + j * .1 + .03 * m.sin(t)) for t in (q * TAU / 10 for q in range(10))], .08, .0815, c[1])
    return M


def Scaffale():
    """Scaffale di metallo: montanti grafite con gli angoli rossi, ripiani grigi. Largo 1,9, alto 2."""
    M = Mesh('ScaffaleFiches')
    for s in (-1, 1):
        for z in (-.19, .19):
            M.box((s * .91, 1.0, z), (.07, 1.96, .05), 'Grafite', .006)
            for y in (.08, 1.94):
                M.box((s * .91, y, z), (.09, .12, .07), 'Rosso', .012)
            for k in range(9):
                M.box((s * .91, .3 + k * .18, z + m.copysign(.027, z)), (.016, .05, .004), 'Black')
        M.cyl((s * .91, .3, -.17), (s * .91, .9, .17), .01, 'Grafite', n=6)
    for a, b in ((-.88, .88), (.88, -.88)):
        M.cyl((a, .3, .2), (b, 1.7, .2), .009, 'Grafite', n=6)
    for y in (.18, .68, 1.18, 1.68):
        M.box((0, y, 0), (1.8, .04, .42), 'Steel', .006)
    M.box((0, 1.96, -.22), (.7, .14, .02), 'Avorio', .015); M.text('SCORTE', (0, 1.96, -.235), .09, 'Grafite', .01); M.solid((0, 1, 0), (1.9, 2, .5))
    return M


def riciclo(M, x, y, z, k, tone):
    """Tre frecce che si inseguono, piatte."""
    for i in range(3):
        a = m.pi / 2 + i * TAU / 3; p = lambda r, t: (x + k * r * m.cos(a + t), y + k * r * m.sin(a + t))
        M.prism([p(1, -.95), p(1, .1), p(.62, .1), p(.62, -.95)], z - .008, z, tone, 'z'); M.prism([p(1.3, .08), p(.8, .62), p(.38, .08)], z - .008, z, tone, 'z')


def Bidone():
    """Bidone degli scarti: avorio col bordo grafite, aperto, pedale rosso."""
    M = Mesh('BidoneScarti')
    f = lambda w, d: [(-w / 2, -d / 2), (w / 2, -d / 2), (w / 2, d / 2), (-w / 2, d / 2)]
    M.loft([[(a, y, b) for a, b in f(w, d)] for y, w, d in ((.06, .5, .44), (.78, .6, .54))], 'Avorio', False, caps=False); M.loft([[(a, y, b) for a, b in reversed(f(w, d))] for y, w, d in ((.06, .47, .41), (.78, .57, .51))], 'Grafite', False, caps=False)
    M.box((0, .05, 0), (.54, .1, .48), 'Grafite', .02)
    for s in (-1, 1):
        M.box((s * .3, .79, 0), (.045, .05, .58), 'Grafite', .012); M.box((0, .79, s * .27), (.6, .05, .045), 'Grafite', .012)
    M.box((0, 1.05, .32), (.6, .5, .04), 'Rosso', .02, tilt=(-10, 0)); M.box((0, .07, -.28), (.2, .035, .1), 'Rosso', .012); riciclo(M, 0, .52, -.262, .075, 'Petrolio'); M.text('SCARTI', (0, .36, -.262), .07, 'Grafite', .01); M.solid((0, .42, 0), (.62, .84, .58))
    return M


def Scarti():
    """Il mucchio: fili aggrovigliati, supporti, fiches storte."""
    M = Mesh('MucchioScarti'); r = random.Random(4)
    M.ball((0, 0, 0), (.25, .1, .22), 'Steel', 20, 9, .12, 3)
    for i in range(40):
        a, q = r.uniform(0, TAU), .2 * m.sqrt(r.random()); x, z = q * m.cos(a), q * m.sin(a); y = .09 * m.sqrt(max(0, 1 - (q / .25) ** 2)) + .01; c = ('Avorio', 'Rosso', 'Ocra', 'FrameBlue')[i % 4]
        if i % 3 == 0:
            M.tube([(x + .04 * m.cos(t) * (1 - t / 22), y + t * .005, z + .04 * m.sin(t)) for t in (k * .7 for k in range(16))], .005, c, 5)
        elif i % 3 == 1:
            M.cyl((x, y, z), (x + r.uniform(-.01, .01), y + .011, z + r.uniform(-.006, .006)), .04, 'Steel', n=12)
        else:
            M.box((x, y + .01, z), (.09, .008, .012), 'Avorio', .002, tilt=(r.uniform(-40, 40), r.uniform(-40, 40)))
    return M


def Cassone():
    """Cassone verde a quattro ruote, due coperchi chiari."""
    M = Mesh('CassoneScarti')
    M.loft([[(a * s, y, b * q) for a, b in ((-.75, -.48), (.75, -.48), (.75, .48), (-.75, .48))] for y, s, q in ((.16, .88, .84), (.92, 1, 1))], 'Petrolio', False); M.box((0, .95, 0), (1.62, .08, 1.08), 'Petrolio', .025)
    for s in (-1, 1):
        M.box((s * .39, 1.05, .02), (.76, .06, .98), 'Avorio', .025, tilt=(6, 0)); M.cyl((s * .39 - .1, 1.05, -.42), (s * .39 + .1, 1.05, -.42), .014, 'Grafite', n=8)
        M.cyl((s * .83, .72, -.2), (s * .83, .72, .2), .018, 'Grafite', n=8); M.box((s * .5, .55, -.462), (.07, .66, .04), 'Petrolio', .012, tilt=(-5, 0))
        for z in (-.34, .34):
            M.cyl((s * .6 - .035, .09, z), (s * .6 + .035, .09, z), .09, 'Black', n=18); M.cyl((s * .6 - .04, .09, z), (s * .6 + .04, .09, z), .035, 'Steel', n=12)
    riciclo(M, 0, .68, -.49, .1, 'Avorio'); M.text('SCARTI', (0, .44, -.475), .12, 'Avorio', .02); M.solid((0, .55, 0), (1.6, 1.1, 1.05))
    return M


def fiche_valigetta():
    """La valigetta aperta: guscio grafite, angoli di metallo, cinque file di fiches nella spugna."""
    M = Mesh('fiches')
    M.box((0, .2, 0), (1.9, .36, 1.2), 'Grafite', .08); M.box((0, .375, 0), (1.72, .03, 1.02), 'Black', .01)
    with M.at(0, .38, .6):
        M.box((0, .58, .12), (1.9, 1.16, .16), 'Grafite', .08); M.box((0, .58, .035), (1.7, .96, .02), 'Black', .02)
    for s in (-1, 1):
        for z in (-.55, .55):
            M.box((s * .9, .2, z), (.14, .38, .14), 'Steel', .04)
        for y in (.44, 1.5):
            M.box((s * .9, y, .72), (.14, .14, .18), 'Steel', .04)
        M.box((s * .6, .28, -.62), (.16, .18, .05), 'Steel', .02); M.box((s * .6, .24, -.65), (.1, .08, .03), 'Rosso', .012)
    for i, (c, e) in enumerate((('Rosso', 'Avorio'), ('Petrolio', 'Avorio'), ('Ocra', 'Avorio'), ('FrameBlue', 'Avorio'), ('Avorio', 'Rosso'))):
        x = -.68 + i * .34
        for k in range(13):
            z = -.44 + k * .07; M.cyl((x, .46, z), (x, .46, z + .062), .13, c, n=18)
            for q in range(3):
                a = (q + k * .37) * TAU / 6; M.box((x + .125 * m.cos(a), .46 + .125 * m.sin(a), z + .031), (.045, .045, .064), e)
    with M.at(0, .98, .62, 0, 1.15):
        cups(M, -.03, 0, 1.5)
    M.tube([(-.24, .2, -.61), (-.22, .2, -.78), (.22, .2, -.78), (.24, .2, -.61)], .045, 'Black', 8)
    return M


def sacco_scarti():
    M = Mesh('scarti')
    M.lathe((0, 0, 0), [(.02, 0), (.46, .02), (.62, .22), (.62, .55), (.45, .86), (.17, 1.04), (.14, 1.1), (.3, 1.24), (.25, 1.27), (.02, 1.16)], 'Black', 26)
    M.lathe((0, 1.05, 0), [(.15, 0), (.19, .03), (.15, .07)], 'Rosso', 18); riciclo(M, 0, .5, -.64, .17, 'Avorio')
    return M


def CassaMacchina():
    """Macchina imballata: cassa di legno con le regge, da portare al magazzino."""
    M = Mesh('CassaMacchina'); M.box((0, .5, 0), (1.0, .8, .8), 'WoodPale', .012)
    for y in (.16, .5, .84):
        M.box((0, y, 0), (1.04, .09, .84), 'Wood', .01)
    for s in (-1, 1):
        M.box((s * .34, .52, 0), (.05, .86, .87), 'Grafite', .006); M.box((s * .4, .05, 0), (.12, .1, .8), 'Wood', .01)
    M.box((0, .67, -.43), (.5, .2, .01), 'Avorio'); M.text('FRAGILE', (0, .67, -.437), .12, 'Rosso', .004); M.solid((0, .48, 0), (1.04, .96, .84))
    return M


MODELS = (CassaMacchina, PortaBoss, AntaBoss, AntaBossB, Trono, LabStanza, Stampante, StampanteTesta, StampanteUgello, Bobina, FichesGrezze, Coloratrice, FichesPronte, Scaffale, Bidone, Scarti, Cassone, *INSEGNE)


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
        icon(fiche_valigetta(), 'fiches'); icon(sacco_scarti(), 'scarti'); icon(Stampante(), 'Stampante', (256, 192)); icon(Coloratrice(), 'Coloratrice', (256, 192)); icon(Bobina(), 'Bobina', (192, 192), 60); icon(Scaffale(), 'ScaffaleFiches', (256, 192)); icon(LabStanza(), 'x') if False else None
    if '--shots' in sys.argv:
        F = pathlib.Path(sys.argv[sys.argv.index('--shots') + 1]); preview.clear()
        def put(f, x, y, z, yaw=0, k=1):
            o = f().build(surfaces.blender); preview.place(o, x, y, z, yaw); o.scale = (k, k, k); return o
        put(LabStanza, 0, 0, 0)
        for i in range(4):
            z = 1.5 + i * 1.62; put(Stampante, -3.82, 0, z, -90); put(Bobina, -3.82, 1.3, z - .58, -90)
            put(StampanteTesta, -3.82, .8, z, -90); put(StampanteUgello, -3.82, .8, z + .1, -90); put(FichesGrezze, -3.82, .808, z, -90)
        put(Trono, 0, .2, 7.15); put(Coloratrice, 3.84, 0, 2.0, 90); put(FichesPronte, 3.84, .93, 1.25, 90, .7)
        for z in (4.35, 6.35):
            put(Scaffale, 4.2, 0, z, 90)
            for y in (.2, .7, 1.2):
                for i in range(4): put(FichesPronte, 4.18, y, z - .66 + i * .44, 90)
        put(Bidone, -2.6, 0, 7.5); put(Scarti, -2.6, .6, 7.5)
        for x, z in ((-2.3, 2.7), (2.3, 2.7), (-2.3, 5.4), (2.3, 5.4)):
            l = bpy.data.lights.new('l', 'POINT'); l.energy = 70; l.color = (1, .9, .76); l.shadow_soft_size = .3; o = bpy.data.objects.new('l', l); bpy.context.scene.collection.objects.link(o); o.location = kit.to_blender((x, 2.3, z))
        preview.stage((42, 35), 0, (.5, .5, .6), .5, 10, (900, 506))
        for n, a, b, v in (('lab1', (0, 1.65, .5), (0, 1.2, 6), 66), ('lab2', (-1.6, 1.65, 3.2), (-3.7, 1.0, 2.9), 62), ('lab3', (1.4, 1.65, 3.4), (3.8, 1.0, 2.9), 66)):
            if sys.argv[-1] in (n, str(F)):
                preview.shot(F / f'{n}.png', a, b, v)
