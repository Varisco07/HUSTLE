"""Luoghi da scoprire: ognuno esiste una volta sola. In fondo, le cose dei cortili, poche copie per tipo. Il davanti guarda -z."""
import math as m, random
import numpy as np
from props import prop, Mesh, superellipse, tree, ALL
from kit import TAU, rounded, arch


def ring_(r, y, n=40, rz=None, a0=0, arc=TAU):
    return [(r * m.cos(a0 + arc * k / n), y, (rz or r) * m.sin(a0 + arc * k / n)) for k in range(n + 1)]


def bulbs(M, a, b, n, sag=.5, r=.055):
    pts = [tuple(np.array(a) + (np.array(b) - np.array(a)) * i / n - np.array((0, sag * m.sin(m.pi * i / n), 0))) for i in range(n + 1)]
    M.tube(pts, .012, 'Black', 4)
    for q in pts[1:-1]:
        M.ball((q[0], q[1] - .07, q[2]), r, 'Bulb', 8, 6)


@prop
def Bocciofila():
    """Campo da bocce: sabbia rigata, sponde alte in testa, lampadine sopra, pergola con due panchine, segnapunti e rastrelliera. Il lato lungo e' z, la pergola sta a +x."""
    from props import ALL as A_, paste
    M = Mesh('Bocciofila'); r = random.Random(3); W, D = 1.75, 5.1
    M.box((0, .02, 0), (2 * W + .9, .04, 2 * D + .9), 'Stone', .01); M.box((0, .045, 0), (2 * W, .05, 2 * D), 'Sand')
    for z in (-3.6, -2.2, 2.2, 3.6):   # righe di tiro
        M.box((0, .073, z), (2 * W - .1, .006, .05), 'White')
    for k in range(9):   # solchi del rastrello
        M.box((-1.4 + k * .35, .0715, 0), (.02, .003, 4.1), 'Crema')
    for s in (-1, 1):
        M.box((s * (W + .07), .17, 0), (.14, .34, 2 * D + .28), 'Noce', .025); M.box((s * (W + .07), .352, 0), (.2, .035, 2 * D + .34), 'WoodPale', .012); M.solid((s * (W + .07), .18, 0), (.18, .36, 2 * D + .3))
        M.box((0, .3, s * (D + .07)), (2 * W + .28, .6, .14), 'Noce', .025); M.box((0, .612, s * (D + .07)), (2 * W + .34, .035, .2), 'WoodPale', .012); M.solid((0, .31, s * (D + .07)), (2 * W + .28, .62, .18))
        for k in range(5):   # cuscini di gomma in testa
            M.box((-1.36 + k * .68, .33, s * (D - .02)), (.62, .36, .05), 'Petrolio' if k % 2 else 'Corallo', .02)
    def boccia(x, y, z, t):
        M.ball((x, y, z), .105, t, 18, 12)
        for q in (-.03, .03):
            M.tube([(x + .1055 * m.cos(a) * .958, y + q, z + .1055 * m.sin(a) * .958) for a in np.linspace(0, TAU, 17)], .005, 'Crema', 4)
    M.ball((.12, .12, 2.75), .05, 'White', 14, 10)
    for x, z, t in ((.32, 2.45, 'Rosso'), (-.3, 2.62, 'Petrolio'), (.05, 3.15, 'Petrolio'), (-.75, 3.3, 'Rosso'), (.9, 1.7, 'Rosso'), (-.5, 1.2, 'Petrolio')):
        boccia(x, .175, z, t)
    # quattro pali e le lampadine che attraversano il campo
    P = [(-2.15, -5.0), (-2.15, 5.0), (2.15, 5.0), (2.15, -5.0)]
    for x, z in P:
        M.cyl((x, 0, z), (x, 3.3, z), .05, 'Noce', .04, 10); M.ball((x, 3.34, z), .08, 'Ottone', 12, 8); M.lathe((x, 0, z), [(.13, 0), (.13, .1), (.06, .16)], 'Stone', 12); M.solid((x, 1.6, z), (.16, 3.2, .16))
    for a, b in ((0, 2), (1, 3), (0, 1), (2, 3)):
        bulbs(M, (P[a][0], 3.22, P[a][1]), (P[b][0], 3.22, P[b][1]), 12, .45)
    # pergola: travi, rampicante, due panchine rivolte al campo, insegna
    with M.at(3.3, 0, 0, 90):
        for x in (-2.35, 0, 2.35):
            for z, h in ((-.62, 2.55), (.95, 2.55)):
                M.box((x, h / 2, z), (.12, h, .12), 'Noce', .015); M.box((x, .09, z), (.2, .18, .2), 'Stone', .02); M.solid((x, 1.25, z), (.14, 2.5, .14))
            M.box((x, 2.66, .16), (.1, .14, 2.2), 'Noce', .015)
        for z in (-.62, .95):
            M.box((0, 2.55, z), (5.2, .12, .1), 'Noce', .015)
        for k in range(11):
            M.box((-2.4 + k * .48, 2.76, .16), (.06, .07, 2.3), 'WoodPale', .01)
        for k in range(46):   # foglie e grappoli
            x, z = r.uniform(-2.5, 2.5), r.uniform(-.8, 1.2); M.ball((x, 2.82 + r.uniform(-.05, .06), z), (r.uniform(.14, .26), .07, r.uniform(.13, .22)), r.choice(('Leaf0', 'Leaf1', 'Leaf2')), 8, 5, .2, k)
        for k in range(9):
            x, z = r.uniform(-2.2, 2.2), r.uniform(-.4, .9)
            for j in range(7):
                M.ball((x + r.uniform(-.05, .05) * (1 - j / 8), 2.62 - j * .035, z + r.uniform(-.05, .05) * (1 - j / 8)), .034, 'Grape' if k % 2 else 'GrapeB', 7, 5)
        for x in (-1.1, 1.1):
            paste(M, A_['ParkBench'](), (x, 0, .42)); M.solid((x, .4, .42), (1.6, .8, .6))
        M.box((0, 2.3, -.7), (2.5, .36, .05), 'Petrolio', .03); M.box((0, 2.3, -.69), (2.6, .46, .04), 'Ottone', .03); M.text('BOCCIOFILA', (0, 2.3, -.735), .25, 'Crema', .02)
        for x in (-.55, .55):
            M.cyl((x, 2.46, -.69), (x, 2.52, -.66), .012, 'Iron', n=6)
    # segnapunti: due facce, si legge da tutte e due le parti
    with M.at(-2.35, 0, -2.2):
        for z in (-.6, .6):
            M.box((0, .85, z), (.08, 1.7, .08), 'Noce', .012)
        M.box((0, 1.3, 0), (.07, .86, 1.16), 'Grafite', .015); M.box((0, 1.76, 0), (.14, .07, 1.36), 'Noce', .015); M.box((0, .86, 0), (.12, .05, 1.3), 'Noce', .012); M.solid((0, .9, 0), (.2, 1.8, 1.3))
        for s, y in ((-1, 90), (1, -90)):
            M.text('NOI   VOI', (s * .042, 1.58, 0), .15, 'Crema', .01, yaw=y); M.text('21    7', (s * .042, 1.24, 0), .4, 'Ocra', .012, yaw=y); M.box((s * .037, 1.25, 0), (.006, .5, .02), 'Crema')
    # rastrelliera con le bocce di scorta, e il rastrello appoggiato
    with M.at(-2.4, 0, 1.6):
        for z in (-.55, .55):
            M.box((0, .32, z), (.3, .64, .05), 'Noce', .012)
        for y in (.24, .52):
            M.box((0, y, 0), (.3, .03, 1.1), 'WoodPale', .008)
            for k in range(4):
                boccia(0, y + .12, -.38 + k * .25, 'Rosso' if (k + (y > .4)) % 2 else 'Petrolio')
        M.solid((0, .35, 0), (.32, .7, 1.2)); M.cyl((.12, .02, .75), (-.02, 1.75, .66), .018, 'WoodPale', n=8); M.box((.12, .05, .75), (.05, .05, .6), 'Noce', .01)
    for x, z in ((-2.4, 3.9), (-2.4, -4.2), (3.0, 3.3), (3.0, -3.3)):   # fioriere
        M.box((x, .2, z), (.5, .4, 1.1), 'Corallo', .04); M.box((x, .39, z), (.42, .04, 1.02), 'Soil'); M.solid((x, .25, z), (.5, .5, 1.1))
        for k in range(12):
            a, b = x + r.uniform(-.17, .17), z + r.uniform(-.45, .45); M.ball((a, .47, b), (.1, .09, .1), r.choice(('Leaf0', 'Leaf1')), 8, 5, .2, k)
            M.ball((a + .03, .58 + r.uniform(0, .08), b), .045, r.choice(('Rose', 'Yellow', 'White', 'Lilac')), 7, 5)
    return M


@prop
def Serra():
    M = Mesh('Serra')
    w, d = 2.5, 3.8
    M.box((0, .3, 0), (2 * w, .6, 2 * d), 'BrickPale', .03); M.box((0, .32, 0), (2 * w - .3, .62, 2 * d - .3), 'Soil')
    prof = [(w, .6), (w, 2.0), (w * .92, 2.6), (w * .7, 3.1), (w * .36, 3.4), (0, 3.5)]; prof = prof + [(-x, y) for x, y in prof[-2::-1]]
    for i in range(7):
        z = -d + i * 2 * d / 6; M.tube([(x, y, z) for x, y in prof], .04, 'White', 7)
    for x, y in prof[1:-1]:
        M.cyl((x, y, -d), (x, y, d), .022, 'White', n=6)
    M.sheet([[(x * .99, y - .01, z) for z in np.linspace(-d, d, 5)] for x, y in prof], 'Pane', False); M.sheet([[(x * .99, y - .01, z) for z in np.linspace(-d, d, 5)] for x, y in prof], 'Pane', False, flip=True)
    M.ball((0, 3.62, 0), .13, 'Gold', 12, 9); r = random.Random(12)
    for i in range(34):
        x, z, h = r.uniform(-1.9, 1.9), r.uniform(-3.3, 3.3), r.uniform(.5, 1.6)
        for k in range(5):
            a = k * TAU / 5 + r.random(); M.tube([(x, .6, z), (x + .12 * m.cos(a), .6 + h * .7, z + .12 * m.sin(a)), (x + .42 * m.cos(a), .6 + h, z + .42 * m.sin(a))], .035, r.choice(('Greens', 'Vine', 'Leaf3')), 5)
        if i % 3 == 0:
            M.ball((x, .62 + h, z), r.uniform(.1, .17), r.choice(('Tulip', 'Rose', 'Lilac', 'Citrus')), 12, 8)
    M.box((0, 2.95, -d - .06), (1.9, .34, .06), 'WoodDark', .02); M.text('SERRA DI ADA', (0, 2.95, -d - .1), .2, 'Cream', .015); M.solid((0, 1.6, 0), (2 * w, 3.2, 2 * d))
    return M


@prop
def BarcaSecca():
    """Il peschereccio dello zio, tirato in secca e mai piu' ripartito."""
    M = Mesh('BarcaSecca')
    st = [(-6.6, .5, 2.2, 3.3), (-6, 1.5, 1.4, 3.1), (-4, 2.05, 1.0, 2.9), (0, 2.15, .95, 2.8), (3, 1.8, 1.0, 3.0), (5.2, 1.0, 1.3, 3.5), (6.8, .12, 2.6, 4.1)]
    def hull(k, top=0):
        return [[(w * k * m.sin(a) ** .7 * (1 if c > 0 else -1) if True else 0, y0 + (y1 - y0) * (1 - abs(m.cos(a))) , z) for c, a in [(1, .02 + 1.55 * i / 8) for i in range(9)][::-1] + [(-1, .02 + 1.55 * i / 8) for i in range(9)]] for z, w, y0, y1 in st]
    M.loft(hull(1), 'Blue', True, caps=False); M.loft([q[::-1] for q in hull(.95)], 'WoodPale', True, caps=False)
    for s in (-1, 1):
        M.tube([(s * w, y1 + .02, z) for z, w, y0, y1 in st], .07, 'WoodDark', 8); M.tube([(s * w * .9, y0 + (y1 - y0) * .42, z) for z, w, y0, y1 in st], .05, 'White', 6)
        for z in (-3.6, 0, 3.4):
            M.tube([(s * 2.7, 0, z), (s * 1.55, 1.9, z)], .1, 'WoodDark', 8); M.solid((s * 2.3, .8, z), (.6, 1.6, .3))
        M.text('ROSA', (s * 1.62, 2.72, 4.3), .42, 'Cream', .02, yaw=-90 * s + 13 * s)
    for z in (-4, -.5, 3):
        M.box((0, .45, z), (2.2, .9, .3), 'WoodDark', .03)
    M.box((0, 2.3, -.4), (3.5, .1, 9), 'Wood'); M.box((0, 3.4, -2.4), (2.2, 2.1, 2.6), 'White', .08); M.box((0, 4.52, -2.4), (2.6, .14, 3.1), 'Red', .04)
    for s in (-1, 1):
        M.box((s * 1.11, 3.75, -2.4), (.03, .7, 1.8), 'Glass', .01)
    M.box((0, 3.75, -1.08), (1.6, .7, .03), 'Glass', .01); M.cyl((0, 4.5, -2.6), (0, 8.2, -2.6), .07, 'WoodDark', n=10); M.tube([(0, 8, -2.6), (0, 4.2, 6.4)], .015, 'Iron', 4); M.tube([(0, 8, -2.6), (0, 3.2, -6.4)], .015, 'Iron', 4)
    M.prism([(-6.2, 6.9), (-2.7, 7.9), (-2.7, 7.0)], -.02, .02, 'FabricRed', 'x')
    r = random.Random(9)
    for i in range(14):
        M.tube([(r.uniform(-1.5, 1.5), 2.42, r.uniform(1, 4)) for _ in range(4)], .02, 'Hay', 4)
    M.tube([(1.9, 2.9, 2), (2.5, 1.4, 2.2), (2.6, .05, 2.6), (3.2, .05, 3.2)], .04, 'Rust', 6); M.solid((0, 1.9, 0), (3.6, 2.6, 11.4)); M.solid((0, 2.6, 5.9), (1.2, 2, 1.6)); M.solid((0, 1.9, -5.95), (2.0, 2.6, .8))
    return M


def face(M, v, F, out, mat, smooth=False, both=False):
    """Facce aperte rivolte verso out."""
    n = np.cross(np.subtract(v[F[0][1]], v[F[0][0]]), np.subtract(v[F[0][2]], v[F[0][0]]))
    if np.dot(n, out) > 0: F = [tuple(reversed(f)) for f in F]
    M.add(v, F + ([tuple(reversed(f)) for f in F] if both else []), mat, smooth, orient=False)


@prop
def Mongolfiera():
    """Pallone da casino': spicchi rossi e crema, fascia coi quattro semi, cesta intrecciata aperta. Ormeggi e scaletta restano a terra, in MongolfieraPali."""
    M = Mesh('Mongolfiera'); N = 24; U = 4
    P = [(.72, 3.95), (.98, 4.35), (1.5, 5.05), (2.15, 5.9), (2.8, 6.85), (3.25, 7.75), (3.52, 8.6), (3.62, 9.5), (3.5, 10.35), (3.15, 11.15), (2.6, 11.8), (1.85, 12.3), (.95, 12.6), (.0, 12.7)]
    ys = np.array([p[1] for p in P]); rs = np.array([p[0] for p in P]); L = np.concatenate([[0], np.cumsum(np.hypot(np.diff(rs), np.diff(ys)))])
    def prof(s):   # curva morbida per lunghezza d'arco
        i = int(np.clip(np.searchsorted(L, s) - 1, 0, len(L) - 2)); t = (s - L[i]) / (L[i + 1] - L[i])
        def c(a):
            g = lambda j: a[int(np.clip(j, 0, len(a) - 1))]; p0, p1, p2, p3 = (2 * g(0) - g(1) if i == 0 else g(i - 1)), g(i), g(i + 1), (g(i + 2) if i + 2 < len(a) else 2 * g(i + 1) - g(i)); return .5 * (2 * p1 + (p2 - p0) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (3 * p1 - p0 - 3 * p2 + p3) * t ** 3)
        return max(0., c(rs)), c(ys)
    S0, S1 = L[6] - .35, L[8] + .35   # la fascia di mezzo
    bul = lambda s: .05 if s < S0 - .1 or s > S1 + .1 else .004
    def surf(a, s, off=0.):
        r, y = prof(s); r2, y2 = prof(min(L[-1], s + .05)); r1, y1 = prof(max(0, s - .05)); nr, ny = y2 - y1, -(r2 - r1); q = m.hypot(nr, ny) or 1; u = (a * N / TAU) % 1; r = r * (1 + bul(s) * (m.sin(m.pi * u) - .5)) + off * nr / q; return (r * m.cos(a), y + off * ny / q, r * m.sin(a))
    def strip(ss, k0, k1, mat, twist=0., inner=False, u=U):
        for k in range(k0, k1):
            g = [[surf((k + j / u) * TAU / N + twist * (s - ss[0]), s) for j in range(u + 1)] for s in ss]; M.sheet(g, mat(k) if callable(mat) else mat, True)
            if inner: M.sheet(g, 'FabricDark', True, flip=True)
    low = list(np.linspace(0, S0 - .14, 12)); up = list(np.linspace(S1 + .14, L[-1] - 1.25, 9))
    strip(low, 0, N, lambda k: ('Rosso', 'Crema')[k // 2 % 2], inner=True); strip(up, 0, N, lambda k: ('Rosso', 'Crema')[k // 2 % 2]); strip(list(np.linspace(L[-1] - 1.25, L[-1] - .01, 6)), 0, N, 'Petrolio')
    strip([S0 - .14, S0], 0, N, 'Ocra'); strip([S1, S1 + .14], 0, N, 'Ocra'); strip(list(np.linspace(S0, S1, 7)), 0, N, 'Petrolio')
    M.tube([surf(a, L[-1] - 1.25, .02) for a in np.linspace(0, TAU, 73)], .035, 'Ocra', 6)
    def patch(out, a0, s0, off, mat):   # figura appoggiata alla tela
        R = prof(s0)[0]; K = 5; n = len(out); pt = lambda x, y: surf(a0 - x / R, s0 + y, off); g = [[pt(x * k / K, y * k / K) for x, y in out + out[:1]] for k in range(0, K + 1)]; c = np.array(pt(0, 0)); nn = (m.cos(a0), .0, m.sin(a0)); v = [p for r_ in g for p in r_]; w = n + 1
        F = [(w + i, w + i + 1, 0) for i in range(n)] + [(j * w + i, j * w + i + 1, (j + 1) * w + i + 1, (j + 1) * w + i) for j in range(1, K) for i in range(n)]
        for f in F:
            face(M, [v[i] for i in f], [tuple(range(len(f)))], nn, mat, True)
    circ = lambda r, n=36: [(r * m.cos(i * TAU / n), r * m.sin(i * TAU / n)) for i in range(n)]
    heart = [(.0345 * 16 * m.sin(t) ** 3, .0345 * (13 * m.cos(t) - 5 * m.cos(2 * t) - 2 * m.cos(3 * t) - m.cos(4 * t)) + .04) for t in np.linspace(0, TAU, 40, endpoint=False)]
    quad = []
    for i in range(4):
        a, b = [(0, .68), (-.48, 0), (0, -.68), (.48, 0)][i], [(-.48, 0), (0, -.68), (.48, 0), (0, .68)][i]; quad += [((a[0] + (b[0] - a[0]) * t) * (1 - .22 * m.sin(m.pi * t)), (a[1] + (b[1] - a[1]) * t) * (1 - .22 * m.sin(m.pi * t))) for t in np.linspace(0, 1, 8, endpoint=False)]
    gambo = [(-.06, .1), (-.07, -.2), (-.24, -.58), (.24, -.58), (.07, -.2), (.06, .1)]; spade = [(x, -y * .92 + .1) for x, y in heart][::-1]
    for i in range(8):
        a0 = (i * 3 + 1.5) * TAU / N; s0 = (S0 + S1) / 2
        patch(circ(.98), a0, s0, .025, 'Ocra'); patch(circ(.9), a0, s0, .04, 'Crema'); k = i % 4
        if k == 0: patch(heart, a0, s0 - .02, .085, 'Rosso')
        elif k == 2: patch(quad, a0, s0, .085, 'Rosso')
        else:
            patch([(x, y + .22) for x, y in gambo], a0, s0 - .22, .085, 'Black')
            if k == 1: patch(spade, a0, s0 + .06, .095, 'Black')
            else:
                for x, y in ((0, .3), (-.27, -.1), (.27, -.1)): patch(circ(.26, 22), a0 - x / prof(s0)[0], s0 + y, .095, 'Black')
                patch(circ(.14, 12), a0, s0 + .04, .085, 'Black')
    for k in range(N):   # bandierine sotto la fascia, una per spicchio
        a = (k + .5) * TAU / N; h = .5 * TAU / N * .92; R = prof(S0)[0]
        g = [surf(a - h, S0 - .13, .05), surf(a - h / 2, S0 - .13, .05), surf(a, S0 - .13, .05), surf(a + h / 2, S0 - .13, .05), surf(a + h, S0 - .13, .05), surf(a + h * .55, S0 - .38, .055), surf(a, S0 - .62, .06), surf(a - h * .55, S0 - .38, .055)]
        face(M, g, [(0, 1, 7), (1, 2, 6, 7), (2, 3, 5, 6), (3, 4, 5)], (m.cos(a), 0, m.sin(a)), ('Ocra', 'Petrolio')[k % 2], both=True); M.ball(surf(a, S0 - .65, .07), .045, 'Ottone', 7, 5)
    for k in range(0, N, 2):   # cuciture
        M.tube([surf(k * TAU / N, s, .012) for s in low[::2] + [S0 - .14]], .013, 'Caffe', 4); M.tube([surf(k * TAU / N, s, .012) for s in up[::2]], .013, 'Caffe', 4)
    M.ball((0, 12.72, 0), (.22, .16, .22), 'Ottone', 14, 8); M.cyl((0, 12.8, 0), (0, 13.25, 0), .02, 'Ottone', n=6); face(M, [(0, 13.25, 0), (0, 13.0, 0), (.5, 13.1, 0)], [(0, 1, 2)], (0, 0, 1), 'Rosso', both=True)
    # gonna alla bocca e anello
    n = 48; R0 = prof(0)[0]
    g = [[(r * (1 + .035 * m.sin(i * TAU / 4)) * m.cos(i * TAU / n), y, r * (1 + .035 * m.sin(i * TAU / 4)) * m.sin(i * TAU / n)) for i in range(n + 1)] for r, y in ((.86, 3.5), (.78, 3.72), (R0, 3.96))]; M.sheet(g, 'Petrolio'); M.sheet(g, 'FabricDark', flip=True)
    M.tube([(.87 * m.cos(a), 3.5, .87 * m.sin(a)) for a in np.linspace(0, TAU, 41)], .028, 'Ottone', 6); M.tube([(R0 * m.cos(a), 3.95, R0 * m.sin(a)) for a in np.linspace(0, TAU, 41)], .03, 'Ocra', 6)
    # cesta intrecciata, aperta
    def ring(h, k=1.): return [(x, h, q) for x, q in rounded(-.78 * k, -.78 * k, .78 * k, .78 * k, .26 * k, 5)]
    def along(h, k, n):
        c = ring(h, k); c = c + c[:1]; d = np.concatenate([[0], np.cumsum([m.dist(a, b) for a, b in zip(c, c[1:])])]); return [tuple(np.array([np.interp(t, d, [p[j] for p in c]) for j in range(3)])) for t in np.linspace(0, d[-1], n, endpoint=False)]
    nc, nr = 56, 11
    rows = [[(x * (1 + (.018 if (i // 2 + j) % 2 else -.006)), y, z * (1 + (.018 if (i // 2 + j) % 2 else -.006))) for i, (x, y, z) in enumerate(along(y, .92 + .08 * (y / 1.15), nc))] for j, y in enumerate(np.linspace(.16, 1.16, nr))]
    for j in range(nr - 1):   # due strisce: chiara e scura, sopra e sotto
        for i in range(nc):
            q = [rows[j][i], rows[j][(i + 1) % nc], rows[j + 1][(i + 1) % nc], rows[j + 1][i]]; c = np.mean(q, 0); face(M, q, [(0, 1, 2, 3)], (c[0], 0, c[2]), 'WoodPale' if (i // 2 + j) % 2 else 'Wicker')
    for y in (.17, .5, .84): M.tube([tuple(p) for p in along(y, .945 + .08 * y / 1.15, 40)] + [tuple(along(y, .945 + .08 * y / 1.15, 40)[0])], .024, 'HayDark', 5)
    inn = [ring(1.16, .93)[::-1], ring(.2, .86)[::-1]]; g = [r_ + r_[:1] for r_ in inn]; v = [p for r_ in g for p in r_]; w = len(g[0])
    for i in range(w - 1):
        q = [v[i], v[i + 1], v[w + i + 1], v[w + i]]; c = np.mean(q, 0); face(M, q, [(0, 1, 2, 3)], (-c[0], 0, -c[2]), 'Wicker')
    M.prism([(p[0], p[2]) for p in ring(0, .9)], .06, .22, 'WoodDark'); lip = ring(1.19, .97); M.tube(lip + lip[:1], .075, 'Leather', 8); base = ring(.1, .95); M.tube(base + base[:1], .06, 'Leather', 6)
    for s in (-1, 1): M.box((s * .45, .03, 0), (.12, .06, 1.5), 'Noce', .015)
    for a in (0, 90, 180, 270):
        with M.at(yaw=a):   # maniglie di corda
            M.tube([(.2 * m.cos(t), .95 + .2 * m.sin(t), -.84 + .05 * m.sin(t)) for t in np.linspace(m.pi, TAU, 11)], .018, 'FabricCream', 6)
    def sacco(x, z, t):
        d = np.array((x, 0, z)) / m.hypot(x, z); q = np.array((x, 0, z)) + d * .13; M.tube([(x, 1.22, z), tuple(q + (0, 1.1, 0)), tuple(q + (0, .9, 0))], .012, 'Hay', 5); M.lathe((q[0], .5, q[2]), [(.02, 0), (.105, .02), (.125, .12), (.11, .25), (.05, .34), (.035, .36), (.065, .42)], t, 12); M.tube([(q[0] + .045 * m.cos(a), .86, q[2] + .045 * m.sin(a)) for a in np.linspace(0, TAU, 11)], .012, 'Rosso', 4)
    for x, z in ((-.79, -.5), (.79, -.5), (-.79, .5), (.79, .5), (-.5, .79), (.5, .79)): sacco(x, z, 'FabricCream')
    # telaio, bruciatore, fiamma
    for x in (-.62, .62):
        for z in (-.62, .62):
            M.cyl((x, 1.15, z), (x * .62, 2.5, z * .62), .032, 'Leather', n=8); M.tube([(x * .62, 2.5, z * .62), (x * .86, 3.5, z * .86)], .014, 'Iron', 5); M.ball((x * .62, 2.5, z * .62), .045, 'Ottone', 8, 6)
    q = .62 * .62; [M.cyl(a_, b_, .03, 'Iron', n=8) for a_, b_ in (((-q, 2.5, -q), (q, 2.5, -q)), ((q, 2.5, -q), (q, 2.5, q)), ((q, 2.5, q), (-q, 2.5, q)), ((-q, 2.5, q), (-q, 2.5, -q)))]; M.box((0, 2.48, 0), (.08, .05, 2 * q), 'Iron', .01)
    for x in (-.13, .13):
        M.cyl((x, 2.46, 0), (x, 2.78, 0), .1, 'Steel', n=14); M.tube([(x + .115 * m.cos(a), 2.52 + .02 * a / 2, .115 * m.sin(a)) for a in np.linspace(0, TAU * 3, 40)], .013, 'Ottone', 4)
        M.lathe((x, 2.78, 0), [(.05, 0), (.085, .09), (.075, .2), (.04, .42), (.004, .62)], 'TuboArancio', 12); M.lathe((x, 2.78, 0), [(.094, 0), (.094, .02), (.06, .06)], 'NeonCyan', 12)
    for x, z in ((-.42, .42), (.42, .42)): M.cyl((x, .22, z), (x, 1.02, z), .14, 'Steel', n=14); M.cyl((x, 1.02, z), (x, 1.1, z), .06, 'Ottone', n=8)
    M.solid((0, .7, 0), (1.7, 1.4, 1.7))
    return M


@prop
def MongolfieraPali():
    """Quello che resta a terra quando la mongolfiera vola: quattro picchetti con la cima arrotolata e la scaletta."""
    M = Mesh('MongolfieraPali')
    for a in (.5, 2.15, 3.75, 5.4):
        x, z = 3.3 * m.cos(a), 3.3 * m.sin(a); M.cyl((x, -.05, z), (x * 1.02, .46, z * 1.02), .05, 'Noce', n=8); M.tube([(x + .065 * m.cos(t), .27 + .012 * t / 2, z + .065 * m.sin(t)) for t in np.linspace(0, TAU * 3, 30)], .014, 'FabricCream', 4)
        for k in range(3):
            M.tube([((.24 - .03 * k) * m.cos(t) + x * .9, .03 + k * .035, (.24 - .03 * k) * m.sin(t) + z * .9) for t in np.linspace(0, TAU, 15)], .018, 'FabricCream', 5)
    for i in range(3): M.box((0, .14 + .19 * i, -1.5 + .2 * i), (.72, .05, .24), 'WoodPale', .012)
    for s in (-1, 1): M.box((s * .34, .28, -1.3), (.05, .07, .72), 'Noce', .01, tilt=(-43, 0)); M.box((s * .34, .28, -1.03), (.05, .56, .05), 'Noce', .01)
    return M


@prop
def Domino():
    """Pietre da domino alte come case basse, in cerchio. Nessuno sa chi le ha messe."""
    M = Mesh('Domino')
    pips = {1: [(0, 0)], 2: [(-1, -1), (1, 1)], 3: [(-1, -1), (0, 0), (1, 1)], 4: [(-1, -1), (1, 1), (-1, 1), (1, -1)], 5: [(-1, -1), (1, 1), (-1, 1), (1, -1), (0, 0)], 6: [(-1, -1), (1, 1), (-1, 1), (1, -1), (-1, 0), (1, 0)], 0: []}
    r = random.Random(21)
    for k in range(9):
        a = k * TAU / 9; fallen = k == 4
        with M.at(5.1 * m.cos(a), 0, 5.1 * m.sin(a), 90 - m.degrees(a) + r.uniform(-6, 6)):
            up, dn = r.randint(0, 6), r.randint(1, 6)
            if fallen:
                M.box((0, .26, -.9), (1.6, .5, 3.2), 'Cream', .12); M.solid((0, .26, -.9), (1.6, .5, 3.2)); continue
            M.box((0, 1.55, 0), (1.6, 3.3, .52), 'Cream', .13, tilt=(r.uniform(-4, 4), r.uniform(-3, 3))); M.solid((0, 1.5, 0), (1.6, 3, .6))
            for f in (-1, 1):
                M.box((0, 1.55, f * .27), (1.2, .05, .02), 'Black')
                for q, y in ((up, 2.38), (dn, .8)):
                    for px, py in pips[q]:
                        M.ball((px * .42, y + py * .42, f * .265), (.13, .13, .035), 'Black', 14, 6)
    M.lathe((0, 0, 0), [(1.5, 0), (1.5, .16), (1.35, .24), (.02, .26)], 'Stone', 30); M.box((0, .72, 0), (.95, .95, .95), 'Red', .16)
    for q in ((0, 1.2, 0), (-.25, 1.2, .25), (.25, 1.2, -.25), (0, .72, -.48), (.24, .95, .48), (-.24, .5, .48)):
        M.ball(q, .09, 'White', 12, 8)
    M.solid((0, .6, 0), (1.5, 1.2, 1.5))
    return M


@prop
def Tram():
    """Il vecchio tram della linea 5: adesso serve colazioni."""
    M = Mesh('Tram')
    M.loft([superellipse(b, .55, 3.05, z, 28, .3) for z, b in ((-5.4, .95), (-5.1, 1.18), (-4.6, 1.25), (4.6, 1.25), (5.1, 1.18), (5.4, .95))], 'Green')
    M.loft([superellipse(b + .012, 1.55, 3.06, z * 1.002, 28, .28) for z, b in ((-5.4, .95), (-5.1, 1.18), (-4.6, 1.25), (4.6, 1.25), (5.1, 1.18), (5.4, .95))], 'Cream'); M.box((0, 3.12, 0), (1.7, .2, 8.6), 'Green', .08)
    for s in (-1, 1):
        for i in range(8):
            M.box((s * 1.25, 2.12, -4.0 + i * 1.14), (.05, .85, .95), 'Window' if i % 3 else 'Glass', .025)
        M.tube([(s * 1.27, 1.5, z) for z in (-4.7, 0, 4.7)], .025, 'Gold', 6); M.text('LINEA 5   COLAZIONI A TUTTE LE ORE', (s * 1.275, 1.12, 0), .3, 'Gold', .015, yaw=-90 * s)
        for z in (-3.4, -2.2, 2.2, 3.4):
            M.cyl((s * .55, .42, z), (s * .8, .42, z), .42, 'Iron', n=22)
        M.box((s * .72, .06, 0), (.1, .12, 13), 'Rust', .02)
    for q in (-1, 1):
        M.box((0, 2.15, q * 5.41), (1.5, .8, .05), 'Glass', .02); M.ball((0, 1.05, q * 5.42), (.17, .17, .08), 'HeadLamp', 18, 10); M.box((0, 2.83, q * 5.36), (.9, .26, .1), 'Black', .02); M.text('5 BAR', (0, 2.83, q * 5.43), .19, 'NeonGold', .02, yaw=0 if q < 0 else 180)
    for i in range(7):
        M.box((0, .04, -6 + i * 2), (2.4, .08, .28), 'WoodDark', .02)
    M.tube([(0, 3.2, 0), (0, 3.9, -.8), (0, 4.6, .2)], .03, 'Iron', 6); M.cyl((-.7, 4.6, .2), (.7, 4.6, .2), .03, 'Iron', n=6)
    # tenda e tavolini sul fianco
    g = [[(x, y, z) for z in np.linspace(-3.4, 3.4, 13)] for x, y in ((1.28, 2.75), (2.1, 2.62), (3.2, 2.3))]
    for k in range(12):
        c = [[row[k], row[k + 1]] for row in g]; mt = 'FabricRed' if k % 2 else 'FabricCream'; M.sheet(c, mt); M.sheet(c, mt, flip=True)
    for z in (-3.3, 3.3):
        M.cyl((3.15, 0, z), (3.15, 2.32, z), .035, 'White', n=8)
    for z in (-2, 0, 2):
        with M.at(2.5, 0, z):
            M.cyl((0, 0, 0), (0, .74, 0), .035, 'Iron', n=8); M.cyl((0, .74, 0), (0, .78, 0), .38, 'Marble', n=26); M.solid((0, .4, 0), (.7, .8, .7)); M.lathe((.1, .78, .05), [(.03, 0), (.05, .02), (.055, .08)], 'White', 12)
            for s in (-1, 1):
                M.cyl((0, 0, s * .62), (0, .44, s * .62), .03, 'Iron', n=6); M.cyl((0, .44, s * .62), (0, .5, s * .62), .19, 'Red', n=18)
    M.solid((0, 1.7, 0), (2.5, 3.4, 10.8))
    return M


@prop
def Aereo():
    """Un biposto da acrobazie piantato nel prato dal 1968. Il pilota sta benissimo, dicono."""
    M = Mesh('Aereo')
    with M.at(0, 0, 0, 0):
        k = m.radians(17); R = lambda x, y, z: (x, y * m.cos(k) + z * m.sin(k) + 1.55, z * m.cos(k) - y * m.sin(k))
        st = [(4.2, .42, .45), (3.6, .72, .72), (2.4, .82, .85), (.5, .78, .95), (-2, .5, .62), (-4.6, .16, .26)]
        M.loft([[R(w * m.cos(a), h * m.sin(a), -z) for a in [q * TAU / 22 for q in range(22)]] for z, w, h in st], 'Yellow'); M.loft([[R(w * 1.02 * m.cos(a), h * 1.02 * m.sin(a), -z) for a in [q * TAU / 22 for q in range(22)]] for z, w, h in ((4.25, .4, .43), (3.55, .73, .73))], 'Red')
        def wing(y, z, w, c, t, mt):
            P = lambda s: [(s, y + t * m.sin(q) * (.5 + .5 * m.cos(q / 2)), z + c * m.cos(q)) for q in [i * TAU / 14 for i in range(14)]]
            M.loft([[R(*p) for p in P(s)] for s in np.linspace(-w, w, 7)], mt)
        wing(-.45, -1.7, 5.4, .8, .1, 'Red'); wing(1.35, -1.9, 5.8, .85, .1, 'Red'); wing(.1, 4.3, 1.7, .5, .06, 'Red')
        for s in (-1, 1):
            for x in (1.4, 4.4):
                M.tube([R(s * x, -.4, -1.7), R(s * x, 1.3, -1.9)], .04, 'WoodDark', 6)
            M.tube([R(s * 1.4, -.4, -1.7), R(s * 4.4, 1.3, -1.9)], .012, 'Iron', 4); M.tube([R(s * 1.4, 1.3, -1.9), R(s * 4.4, -.4, -1.7)], .012, 'Iron', 4); M.ball(R(s * 3.6, 1.46, -1.9), (.5, .03, .5), 'Cream', 20, 6)
        M.prism([(3.8, .1), (4.9, .1), (5.0, 1.5), (4.4, 1.55)], -.05, .05, 'Red', 'x'); M.box(R(0, .95, .4), (.7, .35, .06), 'Pane', .02); M.ball(R(0, 0, -4.35), .2, 'Steel', 14, 10)
        for q in (0, 1):
            a = .5 + q * m.pi; M.tube([R(0, 0, -4.4), R(.6 * m.cos(a), .6 * m.sin(a), -4.42), R(1.15 * m.cos(a + .2), 1.15 * m.sin(a + .2), -4.3 + .3 * q)], .07, 'Wood', 8)
    r = random.Random(4)
    for i in range(18):
        a = r.uniform(0, TAU); M.ball((1.3 * m.cos(a), .02, -3.9 + 1.0 * m.sin(a)), (r.uniform(.2, .45), r.uniform(.1, .28), r.uniform(.2, .45)), 'Soil', 10, 7, .15, i)
    M.solid((0, 1.2, -1.2), (1.6, 2.4, 6.2)); M.solid((0, 1.2, -1.7), (10.8, 1.2, 1.7)); M.solid((0, 1.5, 3.3), (.7, 1.8, 2.8))
    return M


@prop
def Osservatorio():
    M = Mesh('Osservatorio')
    M.lathe((0, 0, 0), [(3.1, 0), (3.1, .4), (2.8, .5), (2.8, 3.2), (3.0, 3.3), (3.0, 3.5)], 'Cream', 40)
    for i in range(33):   # cupola con la fessura aperta
        if i in (15, 16, 17):
            continue
        a0, a1 = i * TAU / 33 - m.pi / 2 - 16.5 * TAU / 33, (i + 1) * TAU / 33 - m.pi / 2 - 16.5 * TAU / 33
        g = [[(2.9 * m.cos(b) * m.cos(a), 3.5 + 2.75 * m.sin(b), 2.9 * m.cos(b) * m.sin(a)) for a in (a0, a1)] for b in np.linspace(0, m.pi / 2 - .02, 9)]
        M.sheet(g, 'Steel' if i % 2 else 'Teal'); M.sheet(g, 'Steel' if i % 2 else 'Teal', flip=True)
    M.cyl((0, 3.9, .4), (0, 6.0, -3.1), .42, 'White', n=24); M.cyl((0, 5.9, -2.95), (0, 6.15, -3.35), .48, 'Black', n=24); M.cyl((.5, 4.2, .2), (.5, 5.0, -1.1), .1, 'Ottone', n=12); M.lathe((0, 3.3, 0), [(.9, 0), (.8, .5), (.3, .9)], 'Iron', 18)
    M.box((0, 1.25, -2.78), (1.1, 2.3, .12), 'WoodDark', .03); M.box((0, 2.75, -2.9), (3.0, .5, .1), 'FabricDark', .03); M.text('OSSERVATORIO', (0, 2.75, -2.97), .3, 'NeonGold', .02)
    for a in (40, 90, 140, 220, 270, 320):
        with M.at(2.79 * m.sin(m.radians(a)) * -1, 0, 2.79 * m.cos(m.radians(a)) * -1, a):
            M.ball((0, 1.9, -.02), (.34, .34, .06), 'Window', 20, 8)
    r = random.Random(2)
    for i in range(26):
        a, y = r.uniform(0, TAU), r.uniform(.8, 3); M.ball((2.82 * m.cos(a), y, 2.82 * m.sin(a)), .035, 'NeonGold', 7, 5)
    for q in range(0, 180, 45):
        with M.at(yaw=q):
            M.solid((0, 1.7, 0), (6.2, 3.4, 2.5))
    return M


MAZE = ("#############", "#...#.......#", "#.#.#.#####.#", "#.#...#...#.#", "#.#####.#.#.#", "S.......#...E", "#.###.#######", "#.#...#.....#", "#.#.###.###.#", "#...#.....#.#", "#############")


@prop
def Labirinto():
    """Siepi alte due metri: si entra da un lato e si esce dall'altro, se va bene."""
    M = Mesh('Labirinto'); c = 1.55; W, H = len(MAZE[0]), len(MAZE); r = random.Random(6)
    for j, row in enumerate(MAZE):
        run = 0
        while run < W:
            if row[run] != '#':
                run += 1; continue
            end = run
            while end + 1 < W and row[end + 1] == '#':
                end += 1
            if end > run or not ((j > 0 and MAZE[j - 1][run] == '#') or (j < H - 1 and MAZE[j + 1][run] == '#')):
                x0, x1 = (run - W / 2) * c, (end + 1 - W / 2) * c; block(M, (x0 + x1) / 2, (j - H / 2 + .5) * c, x1 - x0 - c * .45, c * .55, r)
            run = end + 1
    for i in range(W):
        run = 0
        while run < H:
            if MAZE[run][i] != '#':
                run += 1; continue
            end = run
            while end + 1 < H and MAZE[end + 1][i] == '#':
                end += 1
            if end > run:
                z0, z1 = (run - H / 2) * c, (end + 1 - H / 2) * c; block(M, (i - W / 2 + .5) * c, (z0 + z1) / 2, c * .55, z1 - z0 - c * .45, r)
            run = end + 1
    x = (4 - W / 2 + .5) * c
    for s, t in ((-1, 'ENTRI'), (1, 'ESCI')):
        with M.at(s * (W / 2 * c + .15), 0, .0, 90 * s + 180):
            for q in (-1, 1):
                M.cyl((q * .85, 0, 0), (q * .85, 2.7, 0), .06, 'WoodDark', n=8)
            M.box((0, 2.6, 0), (2.1, .5, .08), 'WoodDark', .03); M.text(t, (0, 2.6, -.07), .32, 'Cream', .02)
    return M


def block(M, x, z, w, d, r):
    """Siepe potata: pareti mosse, spigoli morbidi e foglie vere che sporgono, non un cubo verde."""
    M.solid((x, 1.0, z), (w, 2.0, d)); H = 2.02
    nx, ny, nz = max(2, round(w / .3)), 7, max(2, round(d / .3))

    def skin(u, v, k):
        """k: 0 -z, 1 +x, 2 +z, 3 -x, 4 cima. La posizione dipende solo dal punto, cosi' le facce combaciano."""
        a, b, c = {0: (u, v, 0), 1: (1, v, u), 2: (1 - u, v, 1), 3: (0, v, 1 - u), 4: (u, 1, v)}[k]
        px, py, pz = x + (a - .5) * w, b * H, z + (c - .5) * d
        n = .035 * (m.sin(px * 5.1 + py * 3.3) + m.sin(pz * 4.7 - py * 2.9) + m.sin((px + pz) * 9.3 + py * 7.7))
        e = .1 * max(0, (py - H + .28) / .28) ** 2   # la cima si stringe appena
        sx, sz = (a - .5) * 2, (c - .5) * 2
        return (px + sx * (n - e), py + (n * .8 if b == 1 else 0), pz + sz * (n - e))
    V, ix, Q = [], {}, []
    for k in range(6):
        A, B = (nx if k in (0, 2, 4, 5) else nz), (nz if k > 3 else ny); g = []
        for j in range(B + 1):
            for i in range(A + 1):
                q = (x + (i / A - .5) * w, 0., z + (j / B - .5) * d) if k == 5 else skin(i / A, j / B, k)
                if k < 4 and j == 0:
                    q = (q[0], 0., q[2])
                if k == 5 and (i in (0, A) or j in (0, B)):
                    q = skin(i / A, 0, 0) if j == 0 else skin(1 - i / A, 0, 2) if j == B else skin(1 - j / B, 0, 3) if i == 0 else skin(j / B, 0, 1); q = (q[0], 0., q[2])
                key = tuple(round(c, 3) for c in q)
                if key not in ix:
                    ix[key] = len(V); V.append(q)
                g.append(ix[key])
        Q += [(g[j * (A + 1) + i], g[j * (A + 1) + i + 1], g[(j + 1) * (A + 1) + i + 1], g[(j + 1) * (A + 1) + i]) for j in range(B) for i in range(A)]
    M.add(V, Q, 'Leaf0', True)
    # ciuffi di foglie: piccoli rombi piegati verso fuori
    for q in range(int((w + d) * 2 * 2.0 * 6 + w * d * 18)):
        k = 4 if r.random() < w * d / (w * d + 4 * (w + d)) else (r.randrange(2) * 2 if r.random() < w / (w + d) else 1 + 2 * r.randrange(2))
        u, v = r.random(), .06 + .92 * r.random() ** .8
        p = np.array(skin(u, v, k)); o = np.array({0: (0, .3, -1), 1: (1, .3, 0), 2: (0, .3, 1), 3: (-1, .3, 0), 4: (0, 1, 0)}[k], float); s = r.uniform(.05, .09)
        t = np.cross(o, (r.uniform(-1, 1), r.uniform(-1, 1), r.uniform(-1, 1))); t /= np.linalg.norm(t) + 1e-6; b = np.cross(o, t)
        c = [p - t * s * .5, p + b * s * .42 + o * .025, p + t * s + o * r.uniform(.03, .06), p - b * s * .42 + o * .025]
        if np.dot(np.cross(c[1] - c[0], c[3] - c[0]), o) < 0:
            c = c[::-1]
        M.add([tuple(e) for e in c], [(0, 1, 2, 3)], ('Greens', 'Leaf2', 'Vine', 'Leaf0')[q % 4], False, orient=False)


# ---------------------------------------------------------------- cortili: poche copie, tutte diverse
@prop
def Grigliata():
    M = Mesh('Grigliata')
    M.box((-1.4, .5, .5), (1.1, 1.0, .8), 'Brick', .03); M.box((-1.4, 1.05, .5), (1.2, .1, .9), 'Stone', .02); M.box((-1.4, 1.75, .75), (1.0, 1.4, .3), 'Brick', .02); M.box((-1.4, 2.7, .75), (.42, .8, .3), 'Brick', .02)
    for i in range(9):
        M.cyl((-1.85 + i * .11, 1.16, .15), (-1.85 + i * .11, 1.16, .6), .01, 'Steel', n=5)
    for x in (-1.65, -1.4, -1.15):
        M.tube([(x, 1.2, .22), (x + .04, 1.21, .35), (x, 1.2, .5)], .035, 'Rust', 7)
    M.box((.9, .74, 0), (1.8, .07, .8), 'Wood', .02)
    for s in (-1, 1):
        M.box((.9, .44, s * .68), (1.8, .06, .28), 'Wood', .02)
        M.tube([(.9 + s * .7, 0, -.75), (.9 + s * .7, .72, -.2), (.9 + s * .7, .72, .2), (.9 + s * .7, 0, .75)], .035, 'WoodDark', 6)
    M.cyl((.9, .78, 0), (.9, 2.4, 0), .025, 'White', n=8); n = 8
    for i in range(n):
        a0, a1 = i * TAU / n, (i + 1) * TAU / n; g = [[(.9 + r * m.cos(a), y, r * m.sin(a)) for a in (a0, a1)] for r, y in ((.02, 2.45), (1.35, 2.05))]; mt = 'Orange' if i % 2 else 'FabricCream'; M.sheet(g, mt); M.sheet(g, mt, flip=True)
    for x, z, t in ((.4, .1, 'Green'), (1.3, -.15, 'Rust'), (.8, .2, 'Green')):
        M.cyl((x, .78, z), (x, .98, z), .03, t, .015, 10)
    M.solid((-1.4, .8, .6), (1.2, 1.6, .9)); M.solid((.9, .4, 0), (1.8, .8, 1.6)); return M


@prop
def Piscinetta():
    """Piscina gonfiabile: ci si entra scavalcando il bordo, l'acqua arriva alle caviglie. Papera, palla e la sdraio accanto."""
    from props import ALL as A_, paste
    M = Mesh('Piscinetta')
    for y, t in ((.115, 'Turchese'), (.31, 'Crema')):
        M.tube(ring_(1.5, y, 40), .115, t, 12)
    M.lathe((0, 0, 0), [(1.44, .02), (.02, .03)], 'TilesTeal', 36)
    for k in range(7):   # pesciolini stampati sul fondo
        a = k * TAU / 7; M.cyl((.8 * m.cos(a), .03, .8 * m.sin(a)), (.8 * m.cos(a), .036, .8 * m.sin(a)), .13, 'Crema' if k % 2 else 'Ocra', n=16)
    M.lathe((0, 0, 0), [(1.43, .3), (.9, .303), (.02, .3)], 'Piscina', 40)
    for q, a0, arc in ((1.1, .3, 1.1), (.78, 2.2, 1.3), (1.18, 3.6, .9), (.5, 4.6, 1.2), (1.24, 5.3, .6)):   # increspature
        M.tube(ring_(q, .305, 12, None, a0, arc), .007, 'Foam', 4)
    M.ball((.85, .42, .62), .18, 'Rosso', 18, 12); M.ball((.85, .42, .62), (.183, .05, .183), 'Crema', 18, 8)
    with M.at(-.8, .32, -.7, 30):
        M.ball((0, .05, 0), (.17, .11, .22), 'Yellow', 14, 10); M.ball((0, .2, -.13), .1, 'Yellow', 12, 9); M.box((0, .19, -.25), (.08, .03, .08), 'Orange', .01)
        for s in (-1, 1):
            M.ball((s * .05, .23, -.205), .014, 'Black', 7, 5)
    paste(M, A_['Sdraio'](), (2.35, 0, .1), 60)
    with M.at(2.35, 0, .1, 60):
        M.solid((0, .3, .05), (.72, .6, 1.15))
    for k in range(12):   # solo il bordo fa ostacolo, e basso: un passo e si e' dentro
        with M.at(yaw=k * 30):
            M.solid((0, .13, 1.5), (.82, .26, .16))
    return M


@prop
def PingPong():
    M = Mesh('PingPong')
    M.box((0, .76, 0), (1.52, .05, 2.74), 'Teal', .01)
    for x in (-.74, 0, .74):
        M.box((x, .79, 0), (.02, .004, 2.72), 'White')
    for z in (-1.35, 1.35):
        M.box((0, .79, z), (1.5, .004, .02), 'White')
    M.box((0, .87, 0), (1.72, .15, .01), 'White')
    for x in (-.6, .6):
        for z in (-1.0, 1.0):
            M.box((x, .37, z), (.07, .74, .07), 'Iron', .01)
    M.solid((0, .4, 0), (1.5, .8, 2.7)); return M


@prop
def Mattoni():
    """L'auto che qualcuno finira' di aggiustare. Domani."""
    M = Mesh('Mattoni')
    M.loft([superellipse(w, y0, y1, z, 22, .4) for z, w, y0, y1 in ((-1.95, .6, .55, .85), (-1.75, .8, .42, .95), (-.6, .86, .38, 1.0), (.9, .86, .38, 1.02), (1.7, .8, .42, .98), (1.95, .6, .55, .85))], 'Rust'); M.loft([superellipse(w, .95, y1, z, 20, .45) for z, w, y1 in ((-.75, .7, 1.05), (-.25, .72, 1.45), (.75, .72, 1.45), (1.35, .68, 1.06))], 'FabricBlue')
    for s in (-1, 1):
        for z in (-1.25, 1.2):
            for k in range(3):
                M.box((s * .62, .07 + k * .12, z), (.26, .11, .14), 'Brick', .01)
        M.box((s * .73, 1.24, .25), (.02, .28, .8), 'Black', .01); M.ball((s * .55, .72, -1.92), (.11, .11, .04), 'Black' if s > 0 else 'HeadLamp', 14, 8)
    M.box((0, 1.25, -1.5), (1.25, .04, .8), 'Orange', .02, tilt=(-52, 0)); M.box((0, .9, -1.35), (.6, .3, .5), 'Iron', .04)
    with M.at(1.5, 0, -1.2, 25):
        M.box((0, .16, 0), (.5, .3, .26), 'Red', .03); M.tube([(-.12, .32, 0), (0, .42, 0), (.12, .32, 0)], .015, 'Steel', 6)
    with M.at(-1.5, 0, 1.0):
        for k in range(3):
            M.lathe((.03 * k, .1 + k * .19, 0), [(.2, -.09), (.33, -.08), (.35, 0), (.33, .08), (.2, .09)], 'Rubber', 22)
    M.solid((0, .7, 0), (1.75, 1.4, 3.9)); return M


@prop
def Amaca():
    M = Mesh('Amaca')
    for s in (-1, 1):
        M.tube([(0, 0, s * 1.5), (0, 1.0, s * 1.75), (0, 1.75, s * 1.75)], .06, 'WoodDark', 8); M.box((0, .05, s * 1.3), (1.1, .09, .12), 'WoodDark', .02); M.solid((0, .9, s * 1.7), (.25, 1.8, .25))
        for k in range(7):
            M.tube([(0, 1.65, s * 1.72), ((k - 3) * .13, 1.05, s * 1.0)], .008, 'Hay', 4)
    M.box((0, .05, 0), (.12, .09, 2.9), 'WoodDark', .02); n = 9
    for k in range(6):
        g = [[(-.42 + .84 * (k + i) / 6, .62 + .43 * (z / 1.0) ** 2 + .16 * ((k + i) / 3 - 1) ** 2, z) for i in (0, 1)] for z in np.linspace(-1, 1, n)]; mt = ('Orange', 'FabricCream', 'Teal')[k % 3]; M.sheet(g, mt); M.sheet(g, mt, flip=True)
    M.soft((0, .92, .72), (.5, .14, .3), 'White', .6, 16, 8, tilt=20); M.box((.75, .22, .2), (.36, .44, .36), 'WoodPale', .02); M.lathe((.75, .44, .2), [(.03, 0), (.035, .13), (.03, .14)], 'Citrus', 12); return M


@prop
def Nani():
    """Sei nani da giardino che giocano a carte. Il settimo e' andato a prendere le birre."""
    M = Mesh('Nani')
    M.lathe((0, 0, 0), [(.42, 0), (.38, .05), (.12, .08), (.1, .3), (.5, .34), (.5, .4), (.02, .4)], 'Stone', 24); r = random.Random(7)
    for i in range(6):
        a = i * TAU / 6; hat = ('Red', 'Teal', 'Yellow', 'Purple', 'Orange', 'Green')[i]
        with M.at(.95 * m.cos(a), 0, .95 * m.sin(a), 90 - m.degrees(a)):
            M.lathe((0, 0, 0), [(.17, 0), (.21, .08), (.19, .3), (.12, .4)], ('Blue', 'Green', 'Rust', 'Teal', 'Purple', 'Red')[i], 16); M.ball((0, .47, 0), (.12, .12, .115), 'Skin', 14, 10); M.ball((0, .4, -.07), (.12, .14, .08), 'White', 12, 9); M.ball((0, .47, -.13), .035, 'Rose', 9, 7); M.lathe((0, .52, 0), [(.15, 0), (.1, .14), (.02, .36)], hat, 16)
            M.box((0, .27, -.21), (.15, .11, .01), 'Cream', .003, tilt=(-25, 0))
        M.box((.22 * m.cos(a), .41, .22 * m.sin(a)), (.09, .006, .12), 'Cream' if i % 2 else 'Red')
    for i in range(9):
        a, q = r.uniform(0, TAU), r.uniform(1.25, 1.6); h = r.uniform(.1, .2); M.cyl((q * m.cos(a), 0, q * m.sin(a)), (q * m.cos(a), h, q * m.sin(a)), .035, 'Cream', n=8); M.ball((q * m.cos(a), h, q * m.sin(a)), (.11, .07, .11), 'Red', 12, 7)
    M.solid((0, .25, 0), (1.9, .5, 1.9)); return M
