"""Il verde fiorito della citta': fioriere alle finestre, cespugli, aiuole, e l'osservatorio. Il davanti guarda -z.

I petali sono facce vere, una sola faccia dove dietro non si vede mai: tante corolle, pochi triangoli.
"""
import math as m, random
import numpy as np
from props import prop, Mesh
from kit import TAU, rounded, arch


def face(M, v, F, out, mat, smooth=False, both=False):
    """Facce aperte rivolte verso out."""
    n = np.cross(np.subtract(v[F[0][1]], v[F[0][0]]), np.subtract(v[F[0][2]], v[F[0][0]]))
    if np.dot(n, out) > 0: F = [tuple(reversed(f)) for f in F]
    M.add(v, F + ([tuple(reversed(f)) for f in F] if both else []), mat, smooth, orient=False)


def basis(n):
    n = np.array(n, float); n /= np.linalg.norm(n); u = np.cross(n, (0, 1, 0) if abs(n[1]) < .9 else (1, 0, 0)); u /= np.linalg.norm(u); return n, u, np.cross(n, u)


def corolla(M, p, nrm, k, l, w, cup, tone, heart=None, a0=0., hr=.3):
    """Corolla: k petali larghi attorno a p, aperti verso nrm; cup = quanto si alzano le punte."""
    n, u, t = basis(nrm); p = np.array(p, float); v = [tuple(p)]; F = []
    for i in range(k):
        a = a0 + i * TAU / k; d = u * m.cos(a) + t * m.sin(a); s = -u * m.sin(a) + t * m.cos(a); b = len(v)
        v += [tuple(p + d * l * .62 - s * w + n * cup * .7), tuple(p + d * l + n * cup), tuple(p + d * l * .62 + s * w + n * cup * .7)]; F.append((0, b, b + 1, b + 2))
    face(M, v, F, n, tone, both=cup > l * .4)
    if heart: q = p + n * (l * .1); M.ball(tuple(q), l * hr, heart, 6, 4)


def head(M, p, nrm, k, l, w, cup, tone, heart=None, a0=0., hr=.3, due=False):
    corolla(M, p, nrm, k, l, w, cup, tone, None, a0)
    if heart: n_ = np.array(nrm, float) / np.linalg.norm(nrm); corolla(M, np.array(p, float) + n_ * l * .22, n_, 5, l * hr, l * hr * .72, -l * .14, heart, None, a0)
    if due: corolla(M, np.array(p, float) - np.array(nrm, float) / np.linalg.norm(nrm) * .003, -np.array(nrm, float), k, l, w, -cup, tone, None, a0)


def leaf(M, p, d, l, w, tone, fold=.25):
    """Foglia piegata sulla costa, punta che ricade."""
    d = np.array(d, float); d /= np.linalg.norm(d); s = np.cross(d, (0, 1, 0)); s = s / (np.linalg.norm(s) or 1); up = np.cross(s, d); p = np.array(p, float)
    v = [tuple(p), tuple(p + d * l * .5 - s * w + up * w * fold), tuple(p + d * l - up * l * .18), tuple(p + d * l * .5 + s * w + up * w * fold), tuple(p + d * l * .5)]
    face(M, v, [(0, 1, 4), (1, 2, 4), (4, 2, 3), (0, 4, 3)], up, tone, both=True)


def chioma(M, c, R, sy, tone, foglie, r, n=150, l=.1, base=-.55, lob=.1, ph=0., w=.42):
    """Massa a gobbe con le foglie appoggiate sopra. Restituisce la funzione che da' un punto della superficie e la sua normale."""
    def rad(d): return R * (1 + lob * (m.sin(d[0] * 4.1 + ph) * m.cos(d[2] * 3.7 - ph) + .6 * m.sin(d[1] * 5 + d[0] * 3 + ph * 2)))
    def at(d, k=1.):
        d = np.array(d, float); d /= np.linalg.norm(d); q = rad(d) * k; return np.array((c[0] + d[0] * q, c[1] + d[1] * q * sy, c[2] + d[2] * q)), d
    K, N = 9, 16; M.loft([[tuple(at((m.cos(e) * m.cos(a), m.sin(e), m.cos(e) * m.sin(a)), .95)[0]) for a in [i * TAU / N for i in range(N)]] for e in np.linspace(m.asin(base), m.pi / 2 - .02, K)], tone)
    for i in range(n):
        y = 1 - (1 - base) * (i + .5) / n; a = i * 2.39996; d = np.array((m.sqrt(1 - y * y) * m.cos(a), y, m.sqrt(1 - y * y) * m.sin(a))); p, d = at(d, .99); t = np.array((-d[2], .15, d[0])) * (1 if i % 2 else -1); lf(M, p, d * .55 + t * .6 + np.array((0, (.5, -.45, .05)[i % 3], 0)), d, l * r.uniform(.8, 1.25), l * w, foglie[i % len(foglie)])
    return at


def lf(M, p, d, out, l, w, tone):
    """Foglia a una faccia sola, rivolta in fuori: quattro triangoli."""
    d = np.array(d, float); d /= np.linalg.norm(d); s = np.cross(d, out); s = s / (np.linalg.norm(s) or 1); n = np.array(out, float); p = np.array(p, float)
    v = [tuple(p), tuple(p + d * l * .45 - s * w + n * w * .55), tuple(p + d * l - n * l * .06), tuple(p + d * l * .45 + s * w + n * w * .55), tuple(p)]; face(M, v[:4], [(0, 1, 2), (0, 2, 3)], n, tone)


def sparsi(k, lo=-.15, off=0.):
    for i in range(k):
        y = 1 - (1 - lo) * (i + .5) / k; a = i * 2.39996 + off; yield i, (m.sqrt(1 - y * y) * m.cos(a), y, m.sqrt(1 - y * y) * m.sin(a))


def ortensia_(M, p, d, R, tones, k=12):
    n, u, t = basis(d); c = np.array(p) + n * R * .45; M.ball(tuple(c), R * .8, tones[0], 7, 4)
    for i in range(k):
        y = 1 - 1.15 * (i + .5) / k; a = i * 2.39996; q = n * y + (u * m.cos(a) + t * m.sin(a)) * m.sqrt(1 - y * y); head(M, c + q * R * .86, q, 4, R * .5, R * .27, R * .05, tones[1 + i % (len(tones) - 1)], None, a)


def rosa_(M, p, d, R, tone, dentro):
    """Rosa aperta: bocciolo e due giri di petali larghi."""
    n, u, t = basis(d); p = np.array(p, float)
    for k, l, w, cup, z in ((5, 1., .62, .34, 0.), (5, .76, .5, .62, .1), (3, .46, .4, .74, .2)):
        for i in range(k):
            a = i * TAU / k + z * 6; e = u * m.cos(a) + t * m.sin(a); s = -u * m.sin(a) + t * m.cos(a); b = p + n * R * z * .4
            v = [tuple(b), tuple(b + e * R * l * .62 - s * R * w + n * R * cup * .75), tuple(b + e * R * l + n * R * cup * .8), tuple(b + e * R * l * .62 + s * R * w + n * R * cup * .75)]; face(M, v, [(0, 1, 2, 3)], n - e * .3, tone if z < .15 else dentro, both=True)


def sassi(M, pts, h, t, r, tones, chiuso=True):
    """Bordo di pietre vere, una accanto all'altra lungo i punti."""
    n = len(pts)
    for i in range(n):
        a, b = np.array(pts[i]), np.array(pts[(i + 1) % n]); c = (a + b) / 2; L = np.linalg.norm(b - a); hh = h * r.uniform(.88, 1.12)
        with M.at(c[0], 0, c[1], -m.degrees(m.atan2(b[1] - a[1], b[0] - a[0]))): M.box((0, hh / 2 - .01, 0), (L * .97, hh, t * r.uniform(.9, 1.12)), tones[int(r.random() * len(tones))], .035)


def giro(w, d, q, passo):
    P = rounded(-w / 2, -d / 2, w / 2, d / 2, q, 8); P = P + P[:1]; D = np.concatenate([[0], np.cumsum([m.dist(a, b) for a, b in zip(P, P[1:])])]); n = round(D[-1] / passo); return [(np.interp(t, D, [p[0] for p in P]), np.interp(t, D, [p[1] for p in P])) for t in np.linspace(0, D[-1], n, endpoint=False)]


def spiga(M, b, h, tone, punta, r):
    """Lupino: colonna di fiori che si stringe verso la punta."""
    b = np.array(b, float); t = b + (r.uniform(-.05, .05), h, r.uniform(-.04, .03)); d = (t - b) / h; M.tube([tuple(b), tuple(t)], .008, 'Vine', 3); n = 7
    for k in range(n): q = b + d * h * (.42 + .62 * k / n); e = .052 * (1 - .68 * k / n); M.ball(tuple(q), (e, .036, e), tone if k < 5 else punta, 6, 3)


def cesp_ortensia(M, r, tones=('FabricBlue', 'CarC', 'CarH', 'Lilac')):
    at = chioma(M, (0, .36, 0), .66, .78, 'Pine', ('Greens', 'Vine', 'Leaf2', 'Greens'), r, 330, .2, lob=.07, w=.36)
    for i, d in sparsi(18, -.05): p, n = at(d); ortensia_(M, p, n, .14 * r.uniform(.9, 1.15), tones)


def cesp_rose(M, r, tone=('Rose', 'Red', 'Pink'), dentro=('Vino', 'Vino', 'Rose')):
    at = chioma(M, (0, .36, 0), .64, .84, 'Pine', ('Greens', 'VineDark', 'Leaf2', 'Greens'), r, 560, .135, lob=.12, ph=1.)
    for i, d in sparsi(27, -.15): p, n = at(d, 1.1); k = 0 if i % 7 else 2; rosa_(M, p, n, .088 * r.uniform(.85, 1.15), tone[k], dentro[k])
    for i, d in sparsi(12, 0., 1.3): p, n = at(d, 1.1); M.ball(tuple(p + n * .02), (.02, .03, .02), 'Rose', 6, 4)


def cesp_azalea(M, r, tones=('Pink', 'Pink', 'White')):
    at = chioma(M, (0, .34, 0), .68, .74, 'Pine', ('Vine', 'Greens', 'Leaf2'), r, 380, .12, lob=.14, ph=2.2)
    for i, d in sparsi(150, -.15):
        p, n = at(d, 1.09); q = n + np.array([r.uniform(-.25, .25) for _ in range(3)]); head(M, p, q, 5, .066, .034, .018, tones[(i * 7 // 5) % 3], None, r.random())
        if i % 3 == 0: nn = q / np.linalg.norm(q); M.ball(tuple(p + nn * .014), .013, 'Ocra', 5, 3)


def aiuola(M, r):
    """Bordura all'inglese: lupini alti dietro, rose e ortensie in mezzo, margherite, petunie che scavalcano le pietre."""
    w, d = 2.5, .92; sassi(M, giro(w, d, .26, .27), .27, .15, r, ('Stone', 'RockWarm', 'Curb', 'Stone'))
    H = lambda x, z: .25 + max(0, 1 - (x / 1.24) ** 4) * (.16 + .2 * m.exp(-((z - .18) / .3) ** 2)) * max(0, 1 - (abs(z) / .5) ** 5) + .035 * m.sin(x * 5.3) * m.cos(z * 6)
    N, K = 18, 9; M.sheet([[(x, H(x, z) - .03, z) for x in np.linspace(-1.22, 1.22, N)] for z in np.linspace(-.44, .44, K)], 'Pine', True)
    for i in range(520):
        x, z = r.uniform(-1.24, 1.24), r.uniform(-.47, .47); a = r.uniform(0, TAU); n = np.array((x * .25, 1, z * 1.6 - .25)); n /= np.linalg.norm(n); lf(M, (x, H(x, z) - .02, z), (m.cos(a), .75, m.sin(a) - .3), n, r.uniform(.11, .19), .04, ('Greens', 'Vine', 'Leaf2', 'Greens')[i % 4])
    for i in range(19):   # lupini: una macchia rosa, una viola, qualche bianco
        x = -1.08 + 2.16 * i / 18 + r.uniform(-.04, .04); alto = .5 + .24 * m.sin(i * .52 + .7) ** 2 + r.uniform(-.04, .06); tone = (('Pink', 'Rose') if i < 6 else ('Lilac', 'Purple') if i < 13 else ('Pink', 'White'))[i % 2]; z = .24 + .1 * (i % 2) - .05 * (i % 3); spiga(M, (x, H(x, z) - .03, z), alto, tone, tone, r)
    for x, z, R in ((.42, .02, .165), (.74, .06, .18), (1.02, -.04, .14), (.6, -.14, .13)): q = (x, H(x, z) + .1, z); ortensia_(M, q, (0, 1, -.55), R, ('CarC', 'CarH', 'Lilac', 'CarH'), 17)
    for i, (x, z) in enumerate(((-1.0, .0), (-.8, .08), (-.86, -.13), (-.62, -.02), (-.66, -.19), (-.44, .07), (-.42, -.13), (-1.06, -.17), (-.24, -.02))): rosa_(M, (x, H(x, z) + .1 + .02 * (i % 3), z), (r.uniform(-.3, .3), 1, -.75), .105 * r.uniform(.9, 1.15), ('Rose', 'Red', 'Rose')[i % 3], 'Vino')
    for i in range(15):
        x, z = .02 + r.uniform(-.24, .3), -.16 + r.uniform(-.14, .2); p_ = (x, H(x, z) + r.uniform(.08, .17), z); M.tube([(x, H(x, z) - .02, z), p_], .005, 'Vine', 3); head(M, p_, (r.uniform(-.4, .4), 1, -.8), 9, .078, .016, .01, 'White', 'Ocra', i, .32)
    bordo_ = [(-1.3, .2), (-1.3, -.25), (-1.1, -.5), (1.1, -.5), (1.3, -.25), (1.3, .2)]; D = np.concatenate([[0], np.cumsum([m.dist(a, c) for a, c in zip(bordo_, bordo_[1:])])])
    for i in range(104):   # petunie che scavalcano le pietre davanti e sui lati, a macchie di colore
        t = (i + .5) / 104 * D[-1]; x, z = (float(np.interp(t, D, [q[j] for q in bordo_])) for j in (0, 1)); o = np.array((x / 1.3 if abs(x) > 1.1 else 0, 0, -1. if z < -.3 else -.2), float); o /= np.linalg.norm(o); onda = .35 + .65 * abs(m.sin(t * 3.1 + .6)); k = (i * .618 % 1) * onda
        q = np.array((x, .37 - .25 * k, z)) + o * (-.13 + .15 * min(1, k * 4)); tone = ('Purple', 'Pink', 'Lilac', 'White', 'Rose')[int(t * 2.1 + r.random() * .8) % 5]; n = o * (.5 + .6 * k) + np.array((r.uniform(-.25, .25), .8 - .7 * k, r.uniform(-.1, .1)))
        head(M, q, n, 5, .066, .037, .02, tone, 'Ocra' if tone in ('Purple', 'Lilac') else 'Vino', r.random(), .22)
        if i % 2: lf(M, q - o * .015, np.array((-o[2], -.3, o[0])) * (1 if i % 4 == 1 else -1) + (0, -.4, 0), o + (0, .4, 0), .12, .038, 'Vine')
    for i in range(70):   # foglie grandi che chiudono il verde dietro le petunie
        x = -1.15 + 2.3 * (i + .5) / 70; lf(M, (x, .3 + .05 * (i % 2), -.36 + .08 * (i % 3)), (r.uniform(-.6, .6), .55, -.8), (0, 1, -.7), .18, .055, ('Greens', 'Vine')[i % 2])


def aiuola_tonda(M, r):
    """Aiuola rotonda in pietra: lupini al centro, poi rose, ortensie e margherite a macchie, petunie che scendono dal bordo."""
    R = 1.1; P = [(R * m.cos(a), R * m.sin(a)) for a in np.linspace(0, TAU, 40, endpoint=False)]; M.prism(P, 0, .26, 'Stone'); M.loft([[(x * q, y, z * q) for x, z in P] for y, q in ((.23, 1.01), (.25, 1.035), (.32, 1.035), (.34, 1.02))], 'Curb', False)
    H = lambda q: .31 + .24 * max(0, 1 - (q / 1.0) ** 2); V = lambda q, a, y=0.: np.array((q * m.cos(a), H(q) + y, q * m.sin(a)))
    M.loft([[tuple(V(q, a, -.02)) for a in [i * TAU / 24 for i in range(24)]] for q in (.97, .75, .5, .2)], 'Pine')
    for i in range(520):
        q, a, g = m.sqrt(r.uniform(.0, .98)), r.uniform(0, TAU), r.uniform(0, TAU); n = np.array((m.cos(a) * q * .7, 1, m.sin(a) * q * .7)); lf(M, V(q, a, -.01), (m.cos(g) + m.cos(a) * .5, .75, m.sin(g) + m.sin(a) * .5), n / np.linalg.norm(n), r.uniform(.12, .2), .045, ('Greens', 'Vine', 'Leaf2', 'Greens')[i % 4])
    for i in range(15):   # lupini al centro, piu' alti in mezzo
        q = .32 * m.sqrt((i + .3) / 15); a = i * 2.39996; spiga(M, V(q, a, -.02), .62 - .5 * q + r.uniform(-.04, .05), ('Lilac', 'Pink', 'Purple', 'White', 'Pink')[i % 5], ('Lilac', 'Pink', 'Purple', 'White', 'Pink')[i % 5], r)
    for k in range(6):   # sei macchie attorno: rose, ortensie, margherite, e da capo
        a0 = k * TAU / 6 + .25
        if k % 3 == 0:
            for j, (dq, da) in enumerate(((.5, -.3), (.5, .28), (.68, 0), (.72, -.4), (.72, .38))): a = a0 + da; rosa_(M, V(dq, a, .1 + .02 * (j % 2)), (m.cos(a) * .7, 1, m.sin(a) * .7), .105 * r.uniform(.9, 1.12), ('Rose', 'Red')[j % 2], 'Vino')
        elif k % 3 == 1:
            for dq, da, e in ((.52, -.18, .15), (.7, .16, .16), (.55, .36, .12)): a = a0 + da; ortensia_(M, V(dq, a, .08), (m.cos(a) * .6, 1, m.sin(a) * .6), e, ('CarC', 'CarH', 'Lilac', 'CarH'), 15)
        else:
            for j in range(12): a = a0 + r.uniform(-.45, .45); q = r.uniform(.46, .8); h = r.uniform(.09, .17); M.tube([tuple(V(q, a, -.02)), tuple(V(q, a, h))], .005, 'Vine', 3); head(M, V(q, a, h), (m.cos(a) * .8 + r.uniform(-.2, .2), 1, m.sin(a) * .8 + r.uniform(-.2, .2)), 9, .078, .016, .01, 'White', 'Ocra', j, .32)
    for i in range(112):   # petunie: a macchie di colore, in alcuni punti scavalcano la pietra
        a = (i + .5) * TAU / 112; o = np.array((m.cos(a), 0, m.sin(a))); onda = max(0, m.sin(a * 5 + .4)) ** .7; k = (i * .618 % 1) * onda; q = o * (.92 + .24 * min(1, k * 3.5) + .05 * (i % 2) * (k < .05)) + (0, .4 - .2 * k, 0); tone = ('Purple', 'Pink', 'Lilac', 'White', 'Rose')[int(a * 10 / TAU + r.random() * .5) % 5]
        head(M, q, o * (.55 + .6 * k) + np.array((r.uniform(-.2, .2), .85 - .6 * k, r.uniform(-.2, .2))), 5, .066, .037, .02, tone, 'Ocra' if tone in ('Purple', 'Lilac') else 'Vino', r.random(), .22)
        if i % 2: lf(M, q - o * .015, np.array((-o[2], 0, o[0])) * (1 if i % 4 == 1 else -1) + (0, -.4, 0), o + (0, .4, 0), .12, .038, 'Vine')


@prop
def Bush():
    """Ortensie blu e lilla."""
    M = Mesh('Bush'); cesp_ortensia(M, random.Random(4)); return tinta(M)


@prop
def BushRose():
    M = Mesh('BushRose'); cesp_rose(M, random.Random(5)); return tinta(M)


@prop
def BushAzalea():
    M = Mesh('BushAzalea'); cesp_azalea(M, random.Random(6)); return tinta(M)


@prop
def FlowerBed():
    M = Mesh('FlowerBed'); aiuola(M, random.Random(4)); M.solid((0, .17, 0), (2.6, .34, 1.0)); return tinta(M)


@prop
def FlowerRound():
    M = Mesh('FlowerRound'); aiuola_tonda(M, random.Random(5)); M.solid((0, .17, 0), (2.2, .34, 2.2)); return tinta(M)


@prop
def Osservatorio():
    """Torre in pietra, cupola petrolio con la fessura aperta e il telescopio fuori."""
    M = Mesh('Osservatorio'); C = 3.62; R = 2.8
    M.lathe((0, 0, 0), [(3.25, 0), (3.25, .14), (3.12, .18), (3.12, .5), (3.0, .58), (2.86, .6)], 'Stone', 56)
    M.lathe((0, 0, 0), [(2.8, .58), (2.8, 2.95)], 'Gesso', 56)
    M.lathe((0, 0, 0), [(2.8, 2.88), (2.9, 2.94), (2.9, 3.04), (3.06, 3.14), (3.06, 3.24), (2.96, 3.3), (2.9, 3.3)], 'Stone', 56); M.lathe((0, 0, 0), [(2.9, 3.28), (2.9, 3.5), (2.6, 3.52)], 'Petrolio', 56)
    M.tube([(2.93 * m.cos(a), 3.4, 2.93 * m.sin(a)) for a in np.linspace(0, TAU, 73)], .035, 'Ottone', 6)
    for k in range(36):   # rulli sotto la cupola
        a = k * TAU / 36; M.cyl((2.86 * m.cos(a), 3.54, 2.86 * m.sin(a)), (2.96 * m.cos(a), 3.54, 2.96 * m.sin(a)), .045, 'Ottone', n=8)
    for k in range(40):   # dentelli del cornicione
        with M.at(yaw=k * 9): M.box((0, 2.99, -2.95), (.16, .1, .12), 'Stone', .01)
    # cupola: archi paralleli alla fessura, come quelle vere
    W, TH = .62, m.radians(118); rr = 2.86
    sph = lambda x, th, r: (x * r / rr, C + m.sqrt(max(0, r * r - (x * r / rr) ** 2)) * m.sin(th), -m.sqrt(max(0, r * r - (x * r / rr) ** 2)) * m.cos(th))
    X = [W, 1.1, 1.58, 2.02, 2.38, 2.64, 2.8, 2.858]; T = list(np.linspace(0, m.pi, 29))
    def skin(xs, ts, r, mat, ins=True):
        g = [[sph(x, t, r) for x in xs] for t in ts]; c = np.mean([g[len(ts) // 2][0], g[len(ts) // 2][-1]], 0) - (0, C, 0); n = np.cross(np.subtract(g[1][0], g[0][0]), np.subtract(g[0][1], g[0][0])); o = np.array(g[0][0]) - (0, C, 0); fl = np.dot(n, o) < 0
        M.sheet(g, mat, True, flip=fl)
        if ins: M.sheet([[sph(x, t, r - .05) for x in xs] for t in ts], 'FabricBlue', True, flip=not fl)
    for s in (-1, 1):
        for i in range(len(X) - 1): skin([s * X[i], s * (X[i] + X[i + 1]) / 2, s * X[i + 1]], T, rr, 'Turchese' if i % 2 else 'Petrolio')
        for i, x in enumerate(X[1:-1]): M.tube([sph(s * x, t, rr + .01) for t in T], .022, 'Ottone', 5)
        # sportelli aperti e guide
        xs = [s * (W + .05), s * .9, s * (W + .55)]; ts = list(np.linspace(.0, TH, 20)); skin(xs, ts, rr + .1, 'Crema', True)
        for x in (xs[0], xs[-1]): M.tube([sph(x, t, rr + .085) for t in ts], .04, 'Ottone', 6)
        M.tube([sph(s * W, t, rr - .01) for t in np.linspace(0, TH, 24)], .045, 'Ottone', 6)
    ts = list(np.linspace(TH, m.pi, 11)); skin([-W, -W / 2, 0, W / 2, W], ts, rr, 'Petrolio'); M.tube([sph(x, TH, rr) for x in np.linspace(-W, W, 7)], .045, 'Ottone', 6)
    M.tube([(rr * m.cos(a), C, rr * m.sin(a)) for a in np.linspace(0, TAU, 73)], .05, 'Ottone', 6)
    M.prism([(2.8 * m.cos(a), 2.8 * m.sin(a)) for a in np.linspace(0, TAU, 48, endpoint=False)], 3.42, 3.5, 'Parquet')
    r = random.Random(5); stars = []   # costellazioni in ottone sui fianchi
    for s in (-1, 1):
        for cost in ([(1.0, 60), (1.35, 70), (1.7, 66), (2.0, 78), (2.25, 64), (1.95, 52), (1.72, 66)], [(1.25, 112), (1.6, 122), (1.95, 114), (2.3, 126)], [(1.5, 30), (1.85, 24), (2.15, 36)]):
            p = [sph(s * (x + .25), m.radians(t), rr + .03) for x, t in cost]; M.tube(p, .009, 'Ottone', 4)
            for i, q in enumerate(p): M.ball(q, .05 if i % 3 == 0 else .036, 'NeonGold', 8, 6)
    q = np.array(sph(0, m.radians(128), rr)); M.cyl(tuple(q), tuple(q + (0, .75, 0)), .03, 'Ottone', n=8); M.ball(tuple(q + (0, .1, 0)), .09, 'Ottone', 10, 7)   # luna in cima
    n = 20; c = q + (0, 1.05, 0); oute = [(.32 * m.cos(a), .32 * m.sin(a)) for a in np.linspace(m.radians(50), m.radians(310), n)]; inne = [(.13 + .25 * m.cos(a), .25 * m.sin(a)) for a in np.linspace(m.radians(285), m.radians(75), n)]
    with M.at(*c): M.prism(oute + inne, -.035, .035, 'Ottone', 'z')
    # telescopio a sbalzo dalla fessura
    O = np.array((0, 4.35, .25)); d = np.array((0, .74, -.672)); d /= np.linalg.norm(d); at = lambda t, x=0, u=0: tuple(O + d * t + np.array((x, 0, 0)) + np.cross(d, (1, 0, 0)) * u)
    M.cyl(at(-.9), at(2.15), .33, 'Avorio', n=28); M.cyl(at(2.1), at(3.05), .41, 'Avorio', n=28, caps=False); M.cyl(at(3.05), at(2.45), .385, 'FabricDark', n=28, caps=False); M.cyl(at(2.8), at(2.86), .38, 'VetroPetrolio', n=28)
    n_, u_, t_ = basis(d)
    for t, rad, w in ((-.88, .345, .05), (0, .35, .05), (1.1, .345, .035), (2.1, .42, .05), (3.05, .41, .04)): c = np.array(at(t)); M.tube([tuple(c + rad * (u_ * m.cos(a) + t_ * m.sin(a))) for a in np.linspace(0, TAU, 33)], w, 'Ottone', 8)
    inside = np.array(at(3.05)); g = [[tuple(np.array(at(t)) + .39 * (u_ * m.cos(a) + t_ * m.sin(a))) for a in np.linspace(0, TAU, 29)] for t in (3.05, 2.86)]
    for i in range(28): k = [g[0][i], g[0][i + 1], g[1][i + 1], g[1][i]]; face(M, k, [(0, 1, 2, 3)], np.array(at(2.8)) - np.mean(k, 0), 'Black')
    M.cyl(at(-.9), at(-1.25), .16, 'Ottone', n=16); M.cyl(at(-1.25), at(-1.45), .09, 'Black', n=12); M.cyl(at(.2, .0, -.47), at(1.7, .0, -.47), .075, 'Ottone', n=14); M.cyl(at(1.7, 0, -.47), at(1.85, 0, -.47), .1, 'Ottone', n=14)
    for t in (.5, 1.4): M.cyl(at(t, 0, -.3), at(t, 0, -.45), .03, 'Iron', n=8)
    M.lathe((0, 3.48, .25), [(.75, 0), (.7, .08), (.42, .16), (.34, .3)], 'Iron', 20)
    for s in (-1, 1): M.box((s * .43, 4.08, .25), (.12, .85, .34), 'Iron', .04); M.cyl((s * .36, 4.35, .25), (s * .55, 4.35, .25), .15, 'Ottone', n=18)
    # lesene e finestre ad arco
    for k in range(10):
        a = 18 + k * 36
        with M.at(yaw=a): M.box((0, 1.74, -2.82), (.26, 2.3, .12), 'Stone', .02); M.box((0, .68, -2.84), (.34, .16, .16), 'Stone', .02); M.box((0, 2.82, -2.84), (.34, .14, .16), 'Stone', .02)
    for k in range(1, 10):
        if k in (1, 9): pass
        with M.at(yaw=k * 36):
            o = arch(0, 1.05, .78, 1.45, 12); M.prism(arch(0, .97, 1.0, 1.64, 12), -2.84, -2.7, 'Stone', 'z'); M.prism(o, -2.862, -2.8, 'Window', 'z')
            M.tube([(x, y, -2.865) for x, y in o], .035, 'Noce', 6); M.box((0, 1.7, -2.868), (.035, 1.36, .03), 'Noce'); M.box((0, 1.5, -2.868), (.76, .035, .03), 'Noce'); M.box((0, 2.05, -2.868), (.76, .035, .03), 'Noce'); M.box((0, .97, -2.9), (1.12, .09, .26), 'Stone', .02)
    # ingresso
    M.prism(arch(0, .6, 1.62, 2.12, 16), -2.98, -2.6, 'Stone', 'z'); M.prism(arch(0, .6, 1.28, 1.92, 16), -2.99, -2.7, 'Caffe', 'z')
    for s in (-1, 1):
        o = [(s * .015, .62), (s * .6, .62), (s * .6, 1.88)] + [(s * .6 * m.cos(t), 1.88 + .6 * m.sin(t)) for t in np.linspace(.15, m.pi / 2 - .03, 8)]; M.prism(o, -3.03, -2.97, 'Noce', 'z')
        M.box((s * .31, .98, -3.04), (.4, .5, .03), 'WoodDark', .012); M.lathe((0, 0, 0), [(.001, 0), (.0011, .0001)], 'Ottone', 3)
        M.cyl((s * .29, 1.75, -3.02), (s * .29, 1.75, -3.045), .18, 'Window', n=20); M.tube([(s * .29 + .185 * m.cos(a), 1.75 + .185 * m.sin(a), -3.045) for a in np.linspace(0, TAU, 25)], .024, 'Ottone', 6); M.box((s * .29, 1.75, -3.05), (.02, .36, .015), 'Ottone')
        M.tube([(s * .075, 1.2, -3.03), (s * .075, 1.22, -3.09), (s * .075, 1.42, -3.09), (s * .075, 1.44, -3.03)], .014, 'Ottone', 6)
        # lanterne
        M.tube([(s * 1.0, 2.1, -2.72), (s * 1.0, 2.2, -2.9), (s * 1.0, 2.14, -3.02)], .018, 'Iron', 6); M.lathe((s * 1.0, 1.78, -3.02), [(.05, 0), (.075, .03), (.095, .24), (.04, .33), (.01, .37)], 'Iron', 8); M.lathe((s * 1.0, 1.82, -3.02), [(.082, 0), (.1, .18)], 'Bulb', 8)
    for i in range(3): M.prism([(x, z) for x, z in rounded(-1.15 - .2 * (2 - i), -3.5 - .26 * (2 - i), 1.15 + .2 * (2 - i), -2.7, .12, 4)], 0 if i == 0 else .2 * i, .2 * (i + 1), 'Stone')
    for s in (-1, 1): M.cyl((s * 1.2, .6, -3.3), (s * 1.2, 1.3, -3.3), .03, 'Ottone', n=8); M.ball((s * 1.2, 1.34, -3.3), .06, 'Ottone', 10, 7); M.tube([(s * 1.2, 1.24 - .13 * m.sin(m.pi * t), -3.3 + .78 * t) for t in np.linspace(0, 1, 9)], .026, 'Rosso', 6)
    # insegna curva
    half = 31; g = [[(-3.08 * m.sin(m.radians(a)), y, -3.08 * m.cos(m.radians(a))) for a in np.linspace(-half, half, 25)] for y in (2.83, 3.2)]
    lo = [(3.1 * m.sin(m.radians(a)), -3.1 * m.cos(m.radians(a))) for a in np.linspace(-half, half, 25)]; hi = [(2.92 * m.sin(m.radians(a)), -2.92 * m.cos(m.radians(a))) for a in np.linspace(half, -half, 25)]; M.prism(lo + hi, 2.8, 3.24, 'Petrolio')
    for y in (2.8, 3.24): M.tube([(x, y, z) for x, z in lo], .025, 'Ottone', 6)
    word = 'OSSERVATORIO'; wid = dict(I=.55, R=.95, T=.9); w = [wid.get(c, 1.) for c in word]; tot = sum(w); pos = 0
    for c, k in zip(word, w):
        a = -(pos + k / 2 - tot / 2) * 4.7; pos += k
        with M.at(yaw=a): M.text(c, (0, 3.01, -3.125), .3, 'NeonGold', .03)
    # sfera armillare su colonnina
    with M.at(-2.75, 0, -3.05):
        M.lathe((0, 0, 0), [(.34, 0), (.34, .1), (.22, .16), (.16, .3), (.15, .8), (.24, .9), (.26, .98), (.02, 1.0)], 'Stone', 18); M.cyl((0, .98, 0), (0, 1.1, 0), .03, 'Ottone', n=8); c = np.array((0, 1.45, 0))
        for nn, rad in (((0, 1, 0), .36), ((1, 0, .2), .36), ((.3, .55, 1), .33), ((.5, 1, -.3), .3)): a_, u, t = basis(nn); M.tube([tuple(c + rad * (u * m.cos(a) + t * m.sin(a))) for a in np.linspace(0, TAU, 33)], .016, 'Ottone', 6)
        M.ball(tuple(c), .1, 'Blue', 14, 9); M.cyl(tuple(c - np.array((.1, .4, 0))), tuple(c + np.array((.1, .4, 0))), .01, 'Rosso', n=6)
    for s, x in ((1, 2.35),):   # aiuola di lavanda e bosso
        for k in range(5): M.ball((x + .3 * k * .8, .2, -2.55 + .45 * k), (.26, .24, .26), 'Leaf2', 12, 8, .25, k)
    for q in range(0, 180, 45):
        with M.at(yaw=q): M.solid((0, 1.7, 0), (6.2, 3.4, 2.5))
    for i in range(3): M.solid((0, .1 + .2 * i, -3.15 - .13 * (2 - i)), (2.3 + .4 * (2 - i), .2, .9 + .26 * (2 - i)))
    M.solid((-2.75, .9, -3.05), (.68, 1.8, .68))
    return M


# ------------------------------------------------------------------ una tavolozza sola
def tinta(M, da=0, slot0=0):
    """Fiori, foglie e terra prendono il colore da una sola tavolozza: decine di colori, un materiale solo da disegnare."""
    import surfaces
    names = list(M.slots); new = {}
    for i in range(da, len(M.f)):
        n = names[M.mat[i]]
        if n in surfaces.TAVOLOZZA: M.mat[i] = -1; M.uv[i] = [surfaces.cella(n)] * len(M.f[i])
    used = {k for k in M.mat if k >= 0}; keep = [k for k in range(len(names)) if k < slot0 or k in used]
    new = {k: i for i, k in enumerate(keep)}; M.slots[:] = [names[k] for k in keep]; f = M.slot('Fiori') if -1 in M.mat else 0
    M.mat[:] = [f if k < 0 else new[k] for k in M.mat]
    return M


# ------------------------------------------------------------------ fioriere alle finestre
def fioriera(M, w, stile, r):
    """Cassetta fiorita sul davanzale: y 0 e' il piano, il muro e' a z 0. Si vede da sotto e da lontano: corolle grandi e poche, niente dettagli che non arrivano agli occhi."""
    D, H, z = .24, .2, -.17
    if stile in ('gerani', 'margherite'):
        M.loft([[(x, y, z + q) for x, q in rounded(-w / 2 * k, -D / 2 * k, w / 2 * k, D / 2 * k, .035, 1)] for y, k in ((0, .93), (.15, .97), (.155, 1.02), (H, 1.03), (H, .92))], 'RoofTile', False)
        n = max(3, round(w / .28))
        for i in range(n): x0 = -w * .44 + i * w * .88 / n; M.tube([(x0 + w * .88 / n * k / 4, .135 - .045 * m.sin(m.pi * k / 4), z - D * .485) for k in range(5)], .009, 'RoofTile', 3)
    else:
        M.box((0, .1, z), (w, .2, D * .9), 'Petrolio')
        for y in (.03, H): M.box((0, y, z - D * .46), (w + .02, .03, .03), 'Crema')
        for x in (-w / 2 + .02, w / 2 - .02): M.box((x, .1, z - D * .46), (.05, .2, .035), 'Crema')
    for s in (-1, 1): x = s * w * .33; M.tube([(x, -.24, 0), (x, -.22, -.11), (x, -.12, -.24), (x, -.006, -.3)], .014, 'Iron', 4)
    alto = .1 if stile == 'petunie' else .07
    M.loft([[(x, H - .03 + k * (alto * (1 + .25 * m.sin(x * 17))) * m.sin(a), z + k * .11 * m.cos(a)) for a in [q * m.pi / 4 for q in range(5)]] for x, k in [(-w * .47 + w * .94 * i / 6, .5 if i in (0, 6) else 1) for i in range(7)]], 'Pine')
    for i in range(54):
        x, a = r.uniform(-.47, .47) * w, r.uniform(.15, m.pi); n = np.array((0, m.sin(a), m.cos(a) - .35)); lf(M, (x, H - .03 + alto * .95 * m.sin(a), z + .1 * m.cos(a)), (r.uniform(-.8, .8), r.uniform(.2, .8), m.cos(a) - .35), n, r.uniform(.08, .125), .03, 'Greens' if i % 2 else 'Vine')
    if stile == 'gerani':
        n = max(5, round(w / .135))
        for i in range(n):
            c = np.array(((i - (n - 1) / 2) * w * .88 / n + r.uniform(-.02, .02), H + (.14, .2, .12)[i % 3], z + (-.06, .03, -.1)[i % 3])); tone = ('Red', 'Red', 'Rose')[i % 3]; M.tube([(c[0], H, z), tuple(c)], .007, 'Vine', 3); M.ball(tuple(c), .047, tone, 6, 4)
            for k in range(11): y = 1 - 1.45 * (k + .5) / 11; a = k * 2.39996; d = np.array((m.sqrt(1 - y * y) * m.cos(a), y, m.sqrt(1 - y * y) * m.sin(a))); corolla(M, c + d * .05, d, 4, .037, .02, .006, tone, None, a)
    elif stile == 'petunie':
        n = round(w / .024)
        for i in range(n):
            x = ((i + .5) / n - .5) * w * .98; k = i % 3; giu = (.4 + .6 * abs(m.sin(x * 7 + 1))) * .16 * r.random()
            p, o = (((x, H + .09 + r.uniform(0, .03), z + r.uniform(-.07, .04)), (r.uniform(-.3, .3), 1, -.6)), ((x, H + .03, z - .135), (r.uniform(-.3, .3), .5, -1)), ((x, H - .03 - giu, z - .16), (r.uniform(-.35, .35), .1, -1)))[k]
            tone = ('Pink', 'Lilac', 'Rose', 'Pink', 'White')[i % 5]; corolla(M, p, o, 5, .05, .029, .018, tone, None, r.random())
            if k: o = np.array(o) / np.linalg.norm(o); corolla(M, np.array(p) + o * .012, o, 4, .014, .01, -.006, 'Ocra', None, 0)
    elif stile == 'margherite':
        n = round(w / .058)
        for i in range(n):
            x = ((i + .5) / n - .5) * w * .95; h = (.13, .2, .09, .17)[i % 4]; p = (x + r.uniform(-.015, .015), H + h, z + (-.09, .03, -.13, -.02)[i % 4]); o = np.array((r.uniform(-.35, .35), 1, -.95)); o /= np.linalg.norm(o)
            if h > .1: M.tube([(x, H, z), p], .005, 'Vine', 3)
            corolla(M, p, o, 8, .062, .016, .006, 'White', None, r.random()); corolla(M, np.array(p) + o * .014, o, 5, .021, .014, -.008, 'Ocra', None, 0)
    else:   # lavanda
        n = round(w / .034)
        for i in range(n):
            x = ((i + .5) / n - .5) * w * .92; b = np.array((x, H, z + (-.07, .05, -.01)[i % 3])); t = b + (x * .12 + r.uniform(-.03, .03), r.uniform(.14, .2), (-.1, 0, -.05)[i % 3]); d = (t - b) / np.linalg.norm(t - b); M.tube([tuple(b), tuple(t)], .004, 'Vine', 3); tone = 'Lilac' if i % 3 else 'Purple'
            M.loft([[tuple(t + d * q + np.array((e * m.cos(a), 0, e * m.sin(a)))) for a in [g * TAU / 4 for g in range(4)]] for q, e in ((-.015, .004), (.01, .02), (.055, .016), (.1, .003))], tone)
    zf = z - .145
    for x, L in ((-.37, .2), (-.02, .13), (.33, .24)):   # edera che scende davanti
        x *= w; P = [(x, H + .03, z - .08), (x, H + .02, zf)] + [(x + .025 * m.sin(k * 1.9 + x * 9), H - L * k / 3, zf - .012) for k in range(1, 4)]; M.tube(P, .005, 'Vine', 3)
        for q in P[1:]:
            for s in (-1, 1): lf(M, q, (s, -.5, -.3), (0, .25, -1), .06, .026, 'Vine')


STILI = ('gerani', 'petunie', 'margherite', 'lavanda')
