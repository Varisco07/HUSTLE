import sys, math as m, random
sys.path.insert(0, '/home/user/HUSTLE/Tools/Blender/Generators/city')
import bpy, numpy as np
from kit import Mesh, to_blender
from people import organic
TAU = m.tau
COL = dict(skinA='C98A62', skinB='D9A27C', skinC='A86B45', nose='C4694E', lid='A56A4C', lidB='B57F5E', white='EDE6D6', pupil='15100E', hair='241813', hairB='5B3A22', grey='8E8A84',
  mouth='4A1F1A', shirt='E4D9C0', red='9E2B25', mustard='C8902E', olive='5D6136', brown='5A3A26', camel='B58A56', navy='26324A', teal='2E5F5E', wine='5E1F2C', trousers='3A3530', beige='A89878', shoe='1E1815', gold='D8A840',
  ivory='E8DDC4', dot='2A1512', wood='B98A56', woodD='7E5632', steel='8C9094', ball='D8362A', black='17141A', plaid='7A4A2E')
def mat(n):
    k = 'om_' + n; q = bpy.data.materials.get(k)
    if q: return q
    q = bpy.data.materials.new(k); q.use_nodes = True; h = COL[n]; c = [(int(h[i:i + 2], 16) / 255) ** 2.2 for i in (0, 2, 4)]; t = q.node_tree; b = t.nodes['Principled BSDF']
    # pennellate larghe: ombre dipinte, niente plastica
    N = t.nodes.new('ShaderNodeTexNoise'); N.inputs['Scale'].default_value = 5; N.inputs['Detail'].default_value = 3
    R = t.nodes.new('ShaderNodeValToRGB'); R.color_ramp.elements[0].position = .35; R.color_ramp.elements[1].position = .65
    k = 0.06 if n in ('white', 'pupil', 'gold') else .22
    R.color_ramp.elements[0].color = [x * (1 - k) for x in c] + [1]; R.color_ramp.elements[1].color = [min(1, x * (1 + k * .6)) for x in c] + [1]
    T = t.nodes.new('ShaderNodeTexCoord'); t.links.new(T.outputs['Object'], N.inputs['Vector']); t.links.new(N.outputs['Fac'], R.inputs['Fac']); t.links.new(R.outputs['Color'], b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = .3 if n in ('white', 'pupil', 'gold', 'shoe', 'ball', 'steel') else .78; b.inputs['Metallic'].default_value = .8 if n in ('gold', 'steel') else 0
    return q
def ring(x, y, z, rx, rz, e=1., n=22):
    f = lambda v: m.copysign(abs(v) ** e, v)
    return [(x + rx * f(m.cos(k * TAU / n)), y, z + rz * f(m.sin(k * TAU / n))) for k in range(n + 1)]
def col(G, rows, mt='x', e=1.):
    """Volume chiuso da sezioni (x,y,z,rx,rz)."""
    a, b = rows[0], rows[-1]
    G.loft([ring(a[0], a[1], a[2], .001, .001, e)] + [ring(*q, e) for q in rows] + [ring(b[0], b[1], b[2], .001, .001, e)], mt)
def part(P, name, mt, build, tris=1500, vox=.011, soft=4):
    P.append(organic(name, build, tris, vox, soft, mt))
def simple(P, build):
    M = Mesh('semplice'); build(M); P.append(M)
def limb(G, pts, r):
    for i in range(len(pts) - 1):
        n = 6
        for k in range(n + 1):
            t = k / n; G.ball(tuple(pts[i][j] * (1 - t) + pts[i + 1][j] * t for j in range(3)), r[i] * (1 - t) + r[i + 1] * t, 'x', 14, 9)
def hand(G, p, s=1, d=(0, -1, 0), side=1, fwd=(0, 0, -1), curl=.35):
    """Mano grossa a quattro dita, leggibile da lontano."""
    d, f = np.array(d, float), np.array(fwd, float); d /= np.linalg.norm(d); f = f - d * f.dot(d); f /= np.linalg.norm(f); c = np.cross(d, f); p = np.array(p, float)
    for t in (0, .5, 1):
        for q in (-.6, 0, .6): G.ball(tuple(p + d * .075 * t * s + f * q * .045 * s), .034 * s, 'x', 12, 8)
    for i, q in enumerate((-1, 0, 1)):
        a = p + d * .09 * s + f * q * .042 * s; b = a + d * .055 * s + f * q * .008 * s; e = b + (d * (1 - curl) - c * side * curl) * .05 * s
        limb(G, [tuple(a), tuple(b), tuple(e)], (.023 * s, .022 * s, .019 * s))
    a = p + f * .05 * s; b = a + (f * .7 + d * .5) * .055 * s; limb(G, [tuple(a), tuple(b), tuple(b + d * .045 * s)], (.025 * s, .023 * s, .02 * s))
def eye(P, x, y, z, r, lidmat, low=.35, up=.0, look=(0, 0), tilt=0., oval=1.15, pr=.36):
    """Bulbo oculare con palpebra pesante e borsa sotto."""
    def b(M):
        M.ball((x, y, z), (r, r * oval, r * .8), 'white', 22, 14)
        M.ball((x + look[0] * r, y + look[1] * r, z - r * .7), (r * pr, r * pr * 1.15, r * .2), 'pupil', 14, 9)
        # calotta: superficie leggermente piu' grande, tagliata all'altezza voluta
        for lo, hi, k in ((1 - 2 * low, 1.0, 1), (-1.0, -1 + 2 * up, -1)):
            if hi - lo < .02: continue
            g = []
            for i in range(9):
                h = lo + (hi - lo) * i / 8; w = m.sqrt(max(0, 1 - h * h)); g.append([(x + 1.09 * r * w * m.cos(a), y + 1.09 * r * oval * h + tilt * r * m.cos(a) * w * (1 - i / 8), z + 1.12 * .8 * r * w * m.sin(a)) for a in [q * TAU / 26 for q in range(27)]])
            M.loft(g if k > 0 else g, lidmat); M.tube(g[0 if k > 0 else -1], r * .075, lidmat, 6)
    simple(P, b)
def shoes(G, x, z=0, l=.15, w=.062, h=.05, turn=0.):
    for t in range(7):
        q = t / 6; G.ball((x + turn * q * l, h * (1 - .25 * q), z + .05 - q * (l + .05)), (w * (.82 + .3 * m.sin(q * 2.6)), h * (1.05 - .2 * q), w), 'x', 14, 9)

# ------------------------------------------------------------------ 1. TESTA DI BICCHIERE
def bicchiere(lift=0., K=1., H=1., coat='mustard', lap='brown', skin='skinA', lidc='lid', hair='hair', who='', nose=1., legs='trousers', low=(.42, .3), brow=1, stripe='red'):
    P = []; Y = 1.2 + lift
    # corpo a pera, piccolo, su gambe storte
    part(P, 'gambe', legs, lambda G: [limb(G, [(s * .09, .72, 0), (s * .14, .4, -.02), (s * .1, .09, 0)], (.095, .07, .062)) for s in (-1, 1)] + [G.ball((0, .73, 0), (.19, .13, .15), 'x')])
    part(P, 'scarpe', 'shoe', lambda G: [shoes(G, s * .1, 0, .17, .065, .052, s * .3) for s in (-1, 1)], 700)
    part(P, 'giacca', coat, lambda G: (col(G, [(0, .66, 0, .235, .185), (0, .8, 0, .245, .195), (0, .98, .005, .205, .16), (0, 1.1, .01, .16, .125), (0, 1.15, .01, .09, .08)]), [limb(G, [(s * .16, 1.07, .01), (s * .31, .87, .03), (s * .3, .67, -.05)], (.075, .062, .066)) for s in (-1, 1)]), 2600)
    part(P, 'mani', skin, lambda G: [hand(G, (s * .3, .62, -.065), 1.35, (0, -1, -.1), s) for s in (-1, 1)] + [limb(G, [(0, 1.1, .01), (0, 1.24, 0)], (.06, .055))], 1900)
    def tr(M):
        M.prism([(-.035, .8), (.035, .8), (.085, 1.09), (0, 1.12), (-.085, 1.09)], -.196, -.12, 'shirt', 'z')
        for s in (-1, 1): M.prism([(s * .01, .8), (s * .125, 1.0), (s * .1, 1.1), (s * .055, 1.12)][::s], -.21, -.15, lap, 'z')
        M.prism([(-.02, 1.09), (.02, 1.09), (.032, .86), (0, .82), (-.032, .86)], -.206, -.18, 'wine', 'z')
        for y in (.72, .79): M.ball((.05, y, -.205), .012, 'gold', 8, 6)
    simple(P, tr)
    # testa: un bicchiere capovolto di carne, bordo in basso, fondo piatto in alto
    R = [(0, y_ * H, r_ * K) for _, y_, r_ in [(0, .0, .262), (0, .035, .272), (0, .07, .262), (0, .078, .238), (0, .2, .225), (0, .34, .207), (0, .48, .188), (0, .53, .176), (0, .545, .15)]]
    def head(G):
        col(G, [(0, Y + y, 0, r, r * .94) for _, y, r in R])
        for s in (-1, 1): G.ball((s * .222 * K, Y + .24 * H, .01), (.04, .062, .035), 'x', 14, 10)
        for k in range(5): G.ball((0, Y + .225 * H - k * .012 * nose, -.21 * K - k * .016 * nose), ((.045 + .006 * k) * nose, .042 * nose, .05), 'x', 14, 10)
    part(P, 'testa', skin, head, 3600, .010, 3)
    simple(P, lambda M: [M.tube([(r * m.cos(a), Y + y, .94 * r * m.sin(a)) for a in np.linspace(0, TAU, 41)], .0085, stripe, 6) for y, r in ((.028, .2745 * K), (.052, .2735 * K))])   # le righe del bicchiere, dipinte
    eye(P, -.083 * K, Y + .335 * H, -.158 * K, .066, lidc, low[0], .08, (.22, -.12), .12); eye(P, .083 * K, Y + .335 * H, -.158 * K, .066, lidc, low[1], .08, (-.05, -.12), -.12)
    def face(M):
        M.tube([(-.085 * K, Y + .122 * H, -.212 * K), (-.02, Y + .108 * H, -.232 * K), (.05, Y + .113 * H, -.23 * K), (.1 * K, Y + .14 * H, -.203 * K)], .009, 'mouth', 7)
        for s in (-1, 1): M.tube([(s * .15, Y + .1 + .335 * H + (.018 if s > 0 else 0), -.15 * K), (s * .09, Y + .112 + .335 * H + (.03 if s > 0 else 0), -.187 * K), (s * .025, Y + .095 + .335 * H, -.2 * K)], .017 * brow, hair, 7)
        T = Y + .545 * H
        if who == '':       # riporto unto, appiccicato sul fondo
            for i in range(11):
                x = -.15 + i * .03; w = m.sqrt(max(.001, .17 ** 2 - x * x)); M.tube([(x * .95 + .03, T - .035, w * .98), (x, T + .012, w * .6), (x - .015, T + .016, 0), (x - .02, T + .01, -w * .75), (x - .02, T - .03, -w * 1.0)], .017, hair, 6)
        elif who == 'zia':  # crocchia, orecchini, occhiali
            M.ball((0, T + .1, .02), (.115, .1, .11), hair, 24, 16, .06, 3); M.lathe((0, T - .05, 0), [(.19 * K, 0), (.2 * K, .02), (.17 * K, .06), (.09, .09), (.001, .09)], hair, 28)
            for s in (-1, 1):
                M.tube([(s * .085 * K + .078 * m.cos(a), Y + .335 * H + .078 * m.sin(a), -.232 * K) for a in np.linspace(0, TAU, 25)], .009, 'wine', 6); M.ball((s * .255 * K, Y + .15 * H, 0), .024, 'gold', 12, 8)
            M.tube([(-.07, Y + .118 * H, -.236 * K), (0, Y + .126 * H, -.246 * K), (.07, Y + .118 * H, -.236 * K)], .015, 'ball', 7)
        elif who == 'sbirro':
            M.lathe((0, T - .045, 0), [(.21 * K, 0), (.215 * K, .055), (.27 * K, .1), (.26 * K, .135), (.1, .15), (.001, .15)], 'navy', 34); M.loft([[(q * m.cos(a), T - .045 + yy, q * m.sin(a)) for a in np.linspace(-2.6, -.54, 14)] for q, yy in ((.2 * K, .01), (.31 * K, -.03), (.305 * K, -.045), (.2 * K, -.01))], 'black'); M.ball((0, T + .055, -.24 * K), (.03, .035, .012), 'gold', 12, 8)
            for s in (-1, 1): M.tube([(0, Y + .165 * H, -.24 * K), (s * .06, Y + .16 * H, -.238 * K), (s * .11, Y + .12 * H, -.21 * K)], .02, hair, 7)
        elif who == 'barone':   # calice: corona dorata sul fondo, sigaro
            M.lathe((0, T - .03, 0), [(.205 * K, 0), (.215 * K, .012), (.2 * K, .03), (.185 * K, .09), (.19 * K, .1), (.17 * K, .105), (.001, .1)], 'gold', 36)
            M.cyl((.06, Y + .11 * H, -.225 * K), (.12, Y + .1 * H, -.4 * K), .022, 'brown', n=12); M.ball((.12, Y + .1 * H, -.402 * K), .021, 'ball', 10, 7)
        elif who == 'pischello':  # cappellino girato
            M.lathe((0, T - .075, 0), [(.198 * K, 0), (.205 * K, .03), (.185 * K, .09), (.12, .125), (.001, .13)], 'ball', 30); M.loft([[(q * m.cos(a), T - .07 + yy, q * m.sin(a)) for a in np.linspace(.55, 2.6, 14)] for q, yy in ((.19 * K, .012), (.31 * K, -.02), (.305 * K, -.035), (.19 * K, -.005))], 'ball')
        if lift > .1:
            M.ball((0, 1.245 + .055, 0), .06, 'ball', 24, 16); M.lathe((0, 1.17, .01), [(.001, 0), (.1, .005), (.1, .02), (.06, .028), (.001, .03)], coat, 22)
    simple(P, face)
    return P

# ------------------------------------------------------------------ 2. IL NASONE
def nasone():
    P = []
    part(P, 'gambe', 'beige', lambda G: [limb(G, [(s * .07, .86, .03), (s * .085, .47, -.03), (s * .08, .1, .03)], (.085, .058, .05)) for s in (-1, 1)] + [col(G, [(s * .085, .1, .02, .085, .1), (s * .083, .22, .01, .062, .07)]) for s in (-1, 1)])
    part(P, 'scarpe', 'shoe', lambda G: [shoes(G, s * .085, .02, .2, .056, .045, s * .2) for s in (-1, 1)], 700)
    part(P, 'camicia', 'red', lambda G: (col(G, [(0, .82, .03, .14, .125), (0, .95, -.0, .165, .15), (0, 1.12, .02, .155, .125), (0, 1.3, .06, .17, .115), (0, 1.38, .06, .11, .08)]), [limb(G, [(s * .15, 1.32, .06), (s * .235, 1.08, .09), (s * .22, .93, .02)], (.062, .052, .058)) for s in (-1, 1)]), 2400)
    part(P, 'braccia', 'skinB', lambda G: ([limb(G, [(s * .22, .96, .02), (s * .215, .72, -.06)], (.036, .032)) for s in (-1, 1)], [hand(G, (s * .215, .7, -.065), 1.3, (0, -1, -.15), s) for s in (-1, 1)], limb(G, [(0, 1.3, .06), (0, 1.52, -.05)], (.062, .058))), 2400)
    Y = 1.5
    def head(G):   # uovo pendente in avanti: fronte stretta, mascella molle
        col(G, [(0, Y - .02, -.05, .1, .1), (0, Y + .05, -.055, .135, .135), (0, Y + .15, -.05, .13, .135), (0, Y + .27, -.035, .105, .12), (0, Y + .36, -.02, .085, .1), (0, Y + .4, -.01, .05, .06)])
        limb(G, [(0, Y + .255, -.15), (0, Y + .2, -.25), (0, Y + .11, -.315), (0, Y + .075, -.29)], (.03, .05, .066, .05))
        for s in (-1, 1): G.ball((s * .045, Y + .09, -.265), (.036, .032, .042), 'x', 12, 8); G.ball((s * .14, Y + .16, -.02), (.028, .06, .042), 'x', 12, 8)
    part(P, 'testa', 'skinB', head, 3600, .0085, 3)
    eye(P, -.056, Y + .232, -.138, .045, 'lidB', .5, .1, (.1, -.2), .15, 1.1, .4); eye(P, .056, Y + .232, -.138, .045, 'lidB', .5, .1, (.1, -.2), -.15, 1.1, .4)
    part(P, 'baffi', 'hair', lambda G: [limb(G, [(0, Y + .042, -.2), (s * .06, Y + .035, -.2), (s * .125, Y - .015, -.15)], (.026, .032, .014)) for s in (-1, 1)] + [limb(G, [(s * .015, Y + .302, -.155), (s * .06, Y + .315, -.148), (s * .1, Y + .285, -.11)], (.016, .019, .01)) for s in (-1, 1)] + [G.ball((0, Y + .36, .035), (.105, .085, .1), 'x'), G.ball((0, Y + .22, .065), (.125, .15, .085), 'x')], 1600, .008, 2)
    def ex(M):
        for s in (-1, 1): M.prism([(s * .0, 1.24), (s * .02, 1.4), (s * .15, 1.33)][::s], -.085, -.06, 'red', 'z')
        M.tube([(-.06, 1.36, -.05), (-.03, 1.25, -.1), (0, 1.22, -.112), (.03, 1.25, -.1), (.06, 1.36, -.05)], .006, 'gold', 6); M.ball((0, 1.205, -.115), .016, 'gold', 10, 7)
        M.lathe((0, .855, .025), [(.148, 0), (.155, .005), (.155, .045), (.148, .05)], 'shoe', 26); M.box((0, .88, -.128), (.06, .045, .015), 'gold', .006)
        M.cyl((.075, Y + .005, -.2), (.15, Y - .015, -.3), .009, 'white', n=8); M.ball((.15, Y - .015, -.3), .011, 'ball', 8, 6)
    simple(P, ex)
    return P

# ------------------------------------------------------------------ 3. COLLO ALTO
def collo(h=.5):
    P = []; Y = 1.02 + h
    part(P, 'gambe', 'plaid', lambda G: [limb(G, [(s * .085, .6, 0), (s * .1, .33, -.01), (s * .1, .09, 0)], (.1, .085, .095)) for s in (-1, 1)])
    part(P, 'scarpe', 'ivory', lambda G: [shoes(G, s * .105, 0, .15, .07, .05, s * .25) for s in (-1, 1)], 700)
    def body(G):
        col(G, [(0, .52, 0, .21, .165), (0, .62, 0, .225, .18), (0, .8, 0, .2, .155), (0, .95, 0, .155, .125), (0, 1.02, 0, .105, .1), (0, 1.0 + h * .5, .0, .096, .092), (0, Y, 0, .108, .104), (0, Y + .07, 0, .125, .12)])
        for k in range(int(h / .055) + 1): col(G, [(0, 1.0 + k * .055 - .013, 0, .1, .096), (0, 1.0 + k * .055, 0, .116, .111), (0, 1.0 + k * .055 + .013, 0, .1, .096)])
        for s in (-1, 1): limb(G, [(s * .15, .93, 0), (s * .3, .72, .02), (s * .29, .5, -.05)], (.07, .062, .07))
    part(P, 'maglione', 'teal', body, 4200, .0095, 2)
    part(P, 'mani', 'skinC', lambda G: [hand(G, (s * .29, .46, -.06), 1.25, (0, -1, -.1), s) for s in (-1, 1)], 1400)
    def head(G):   # testa a fagiolo che spunta a meta' dal collo
        col(G, [(0, Y, 0, .1, .1), (0, Y + .08, 0, .125, .12), (0, Y + .18, 0, .14, .13), (0, Y + .27, .0, .125, .12), (0, Y + .33, .0, .08, .08)])
        G.ball((0, Y + .115, -.135), (.036, .03, .035), 'x', 12, 8)
        for s in (-1, 1): G.ball((s * .143, Y + .15, .0), (.025, .04, .03), 'x', 12, 8)
    part(P, 'testa', 'skinC', head, 2200, .009, 3)
    eye(P, -.062, Y + .2, -.105, .06, 'lid', .16, .05, (-.3, .05), 0, 1.15, .3); eye(P, .062, Y + .2, -.105, .06, 'lid', .16, .05, (-.3, .05), 0, 1.15, .3)
    part(P, 'cuffia', 'mustard', lambda G: (col(G, [(0, Y + .275, 0, .142, .134), (0, Y + .295, 0, .145, .137), (0, Y + .32, 0, .128, .12), (0, Y + .39, .02, .09, .09), (0, Y + .42, .03, .04, .04)]), G.ball((0, Y + .445, .035), .034, 'x')), 1000, .009, 2)
    part(P, 'bordo', 'teal', lambda G: col(G, [(0, Y + .035, 0, .128, .124), (0, Y + .06, 0, .142, .137), (0, Y + .09, 0, .13, .126)]), 700, .009, 2)
    return P

# ------------------------------------------------------------------ 4. OMINO DEL BILIARDINO
def biliardino():
    P = []
    def body(G):
        col(G, [(0, .0, 0, .15, .15), (0, .05, 0, .16, .155), (0, .1, 0, .145, .13), (0, .4, .02, .125, .095)], e=.6)
        col(G, [(0, .38, .02, .125, .095), (0, .62, .02, .15, .1)], e=.6)
    part(P, 'zoccolo', 'ivory', body, 1300, .011, 2)
    part(P, 'maglia', 'red', lambda G: (col(G, [(0, .6, .02, .165, .115), (0, .8, .02, .185, .13), (0, 1.05, .02, .22, .135), (0, 1.15, .02, .18, .115)], e=.65), [limb(G, [(s * .2, 1.09, .02), (s * .26, .95, .02)], (.075, .07)) for s in (-1, 1)]), 1500, .011, 2)
    part(P, 'braccia', 'wood', lambda G: [limb(G, [(s * .26, .95, .02), (s * .285, .72, -.02), (s * .28, .62, -.06)], (.05, .044, .055)) for s in (-1, 1)] + [limb(G, [(0, 1.1, .02), (0, 1.24, .01)], (.075, .075))], 1100, .011, 2)
    def head(G):
        col(G, [(0, 1.2, 0, .125, .125), (0, 1.24, 0, .165, .16), (0, 1.4, 0, .175, .168), (0, 1.54, 0, .165, .16), (0, 1.6, .0, .11, .11)], e=.8); G.box((0, 1.4, -.175), (.055, .1, .07), 'x', .02)
    part(P, 'testa', 'wood', head, 2000, .010, 2)
    part(P, 'capelli', 'hair', lambda G: (col(G, [(0, 1.525, .012, .18, .176), (0, 1.57, .01, .172, .168), (0, 1.62, .01, .115, .115)], e=.8), G.box((0, 1.45, .13), (.3, .2, .1), 'x', .03), [G.box((s * .172, 1.43, .02), (.03, .17, .08), 'x', .01) for s in (-1, 1)]), 1000, .010, 2)
    def ex(M):
        M.cyl((-.62, .93, .02), (.62, .93, .02), .032, 'steel', n=18)
        for s in (-1, 1):
            M.cyl((s * .285, .93, .02), (s * .34, .93, .02), .062, 'black', n=18); M.cyl((s * .62, .93, .02), (s * .56, .93, .02), .045, 'black', n=16)
            M.ball((s * .07, 1.46, -.163), (.042, .034, .012), 'white', 16, 10); M.ball((s * .07 + .012, 1.455, -.174), (.017, .021, .006), 'pupil', 12, 8)   # occhi dipinti, un po' storti
            M.tube([(s * .115, 1.51 + (.012 if s > 0 else 0), -.158), (s * .03, 1.5, -.169)], .009, 'hair', 6)
        M.tube([(-.055, 1.305, -.166), (0, 1.295, -.17), (.07, 1.315, -.164)], .007, 'mouth', 6)
        r = random.Random(3)   # vernice saltata
        for i in range(16):
            a, y = r.uniform(3.5, 5.9), r.uniform(.66, 1.05); k = .165 + (y - .6) * .1; M.ball((k * m.cos(a), y, .02 + .125 * m.sin(a)), (r.uniform(.012, .03), r.uniform(.01, .025), .012), 'woodD', 8, 6)
        M.box((0, .0, 0), (.02, .02, .02), 'black'); M.box((0, .92, -.115), (.03, .16, .02), 'ivory', .004)
    simple(P, ex)
    return P

# ------------------------------------------------------------------ 5. TUTTO CAPPOTTO
def cappotto():
    P = []
    part(P, 'scarpe', 'shoe', lambda G: [shoes(G, s * .1, -.03, .19, .068, .055, s * .35) for s in (-1, 1)], 700)
    part(P, 'gambe', 'trousers', lambda G: [limb(G, [(s * .09, .3, 0), (s * .1, .08, 0)], (.055, .05)) for s in (-1, 1)], 400)
    def coat(G):
        col(G, [(0, .17, 0, .3, .255), (0, .22, 0, .305, .26), (0, .55, 0, .26, .215), (0, .9, .01, .235, .185), (0, 1.15, .02, .245, .175), (0, 1.27, .02, .2, .15), (0, 1.36, .02, .17, .15)])
        for s in (-1, 1): limb(G, [(s * .2, 1.2, .02), (s * .315, .92, .01), (s * .25, .72, -.14)], (.088, .082, .085))
    part(P, 'cappotto', 'camel', coat, 3400, .012, 3)
    def bav(G):   # bavero alzato, fin sopra la bocca
        for k in range(90):
            a = -1.57 + .42 + k * (TAU - .84) / 89; h = .2 + .07 * m.cos(a - 1.57); q = .185 + .03
            for t in range(5): G.ball((q * (1 + .1 * t / 4) * m.cos(a), 1.3 + h * t / 4, .02 + q * .88 * (1 + .1 * t / 4) * m.sin(a)), .021, 'x', 8, 6)
    part(P, 'bavero', 'camel', bav, 1500, .011, 2)
    def head(G):
        col(G, [(0, 1.3, 0, .1, .1), (0, 1.4, 0, .145, .14), (0, 1.55, 0, .15, .145), (0, 1.66, 0, .13, .13), (0, 1.7, 0, .09, .09)])
        limb(G, [(0, 1.545, -.14), (0, 1.5, -.19), (0, 1.47, -.195)], (.028, .044, .034))
    part(P, 'testa', 'skinB', head, 1800, .010, 3)
    part(P, 'mani', 'skinB', lambda G: [hand(G, (s * .235, .69, -.18), 1.35, (-s * .55, -.55, -.5), s, (0, .5, -1)) for s in (-1, 1)], 1700)
    eye(P, -.06, 1.575, -.115, .052, 'lidB', .38, .06, (.35, 0), .1, 1.1, .36); eye(P, .06, 1.575, -.115, .052, 'lidB', .38, .06, (.35, 0), -.1, 1.1, .36)
    def hat(G):
        G.lathe((0, 1.625, 0), [(.001, 0), (.27, -.012), (.285, .004), (.27, .02), (.165, .022), (.162, .1), (.145, .17), (.1, .185), (.001, .15)], 'x', 40)
    part(P, 'cappello', 'brown', hat, 1700, .010, 2)
    def ex(M):
        M.tube([(.166 * m.cos(a), 1.662, .166 * m.sin(a)) for a in np.linspace(0, TAU, 37)], .017, 'wine', 6)
        for y in (.55, .75, .95):
            for s in (-1, 1): M.lathe((s * .07, y, 0), [(.001, 0)], 'brown', 4) if False else M.ball((s * .07, y, -.185 - (.95 - y) * .085), (.022, .022, .01), 'brown', 12, 8)
        M.tube([(0, 1.22, -.165), (0, .95, -.187), (0, .55, -.222), (0, .2, -.262)], .007, 'brown', 5)
    simple(P, ex)
    return P

# ------------------------------------------------------------------ 6. TESTA DI DADO
def dado():
    P = []; Y = 1.43
    part(P, 'gambe', 'navy', lambda G: [limb(G, [(s * .075, .74, 0), (s * .09, .4, -.01), (s * .085, .09, 0)], (.08, .058, .055)) for s in (-1, 1)] + [G.ball((0, .76, 0), (.145, .1, .11), 'x')])
    part(P, 'scarpe', 'wine', lambda G: [shoes(G, s * .088, 0, .17, .06, .048, s * .25) for s in (-1, 1)], 700)
    part(P, 'gilet', 'navy', lambda G: col(G, [(0, .74, 0, .15, .115), (0, .9, 0, .145, .115), (0, 1.05, .01, .165, .12), (0, 1.16, .015, .12, .095)]), 1200)
    part(P, 'camicia', 'shirt', lambda G: ([limb(G, [(s * .15, 1.12, .015), (s * .255, .92, .02), (s * .215, .74, -.1)], (.062, .056, .06)) for s in (-1, 1)], limb(G, [(0, 1.13, .01), (0, 1.22, .01)], (.075, .066))), 1500)
    part(P, 'mani', 'ivory', lambda G: [hand(G, (s * .205, .71, -.125), 1.35, (-s * .1, -1, -.35), s) for s in (-1, 1)], 1700)
    part(P, 'dado', 'ivory', lambda G: (G.box((0, Y, 0), (.4, .4, .38), 'x', .07), G.ball((0, Y - .035, -.2), (.034, .03, .04), 'x')), 2200, .010, 4)
    eye(P, -.09, Y + .055, -.165, .06, 'beige', .4, .05, (.15, -.05), .22, 1.1, .4); eye(P, .09, Y + .055, -.165, .06, 'beige', .4, .05, (.15, -.05), -.22, 1.1, .4)
    def ex(M):
        dot = lambda c, ax: M.ball(c, tuple(.034 if i != ax else .012 for i in range(3)), 'dot', 16, 10)
        for s in (-1, 1):
            for a, b in ((-1, -1), (0, 0), (1, 1)): dot((s * .197, Y + a * .1, b * .095), 0)
            dot((s * .1, Y + .197, 0), 1)
        M.tube([(-.08, Y - .115, -.186), (0, Y - .125, -.19), (.09, Y - .095, -.186)], .008, 'mouth', 7)
        for s in (-1, 1): M.ball((s * .05, 1.2, -.075), (.05, .034, .022), 'red', 14, 9)
        M.ball((0, 1.2, -.085), .02, 'red', 10, 8)
        for y in (.86, .95, 1.04): M.ball((0, y, -.118), .012, 'gold', 8, 6)
    simple(P, ex)
    return P

def place(P, x=0, y=0, z=0, yaw=0, s=1):
    for M in P:
        o = M.build(mat); o.location = to_blender((x, y, z)); o.rotation_euler = (0, 0, m.radians(-yaw)); o.scale = (s,) * 3
FAM = dict(tu=dict(), zia=dict(who='zia', K=1.12, H=.86, coat='wine', lap='wine', skin='skinB', lidc='lidB', hair='grey', nose=.75, low=(.22, .22), legs='plaid', stripe='wine', brow=.6),
           sbirro=dict(who='sbirro', K=.88, H=1.22, coat='navy', lap='navy', skin='skinB', lidc='lidB', hair='hairB', nose=1.15, low=(.5, .5), legs='navy', stripe='navy'),
           barone=dict(who='barone', K=1.3, H=1.18, coat='black', lap='wine', skin='skinA', hair='grey', nose=1.25, low=(.48, .55), legs='black', stripe='gold', brow=1.4),
           pischello=dict(who='pischello', K=.92, H=.8, coat='olive', lap='olive', skin='skinC', nose=.8, low=(.1, .1), legs='beige', stripe='shirt', brow=.8))
ALL = dict(**{'f_' + k: (lambda q=q: bicchiere(**q)) for k, q in FAM.items()}, bicchiere=bicchiere, bicchiere2=lambda: bicchiere(.34), nasone=nasone, collo=collo, collo2=lambda: collo(.0), biliardino=biliardino, cappotto=cappotto, dado=dado)
if __name__ == '__main__':
    import preview
    OUT = '/tmp/claude-0/s/551829093411/scratchpad/omini/'
    if sys.argv[1] == 'citta':   # nella citta' vera, luce piu' cupa
        import terrain; from mathutils import Vector
        out, eye_, tgt, fov = sys.argv[2], eval(sys.argv[3]), eval(sys.argv[4]), float(sys.argv[5])
        bpy.ops.wm.open_mainfile(filepath='/tmp/claude-0/s/551829093411/scratchpad/c.blend')
        for o in list(bpy.data.objects):
            if o.name.startswith('sun'): bpy.data.objects.remove(o)
            elif o.type in ('EMPTY', 'MESH') and not o.name.startswith(('Ground', 'Country', 'Mountains', 'Tunnel')): o.hide_render = (o.matrix_world.translation - Vector(to_blender(eye_))).length > 42 and o.matrix_world.translation.length > .1
        for q in sys.argv[6:]:
            n, x, z, yaw = q.split(':'); x, z = float(x), float(z); place(ALL[n](), x, terrain.base(x, z) + .02, z, float(yaw))
        preview.stage((13, 62), 3.6, (.30, .36, .46), .55, 7, (1120, 630)); bpy.context.scene.view_settings.exposure = .25
        preview.shot(OUT + out + '.png', eye_, tgt, fov); sys.exit()
    for n in sys.argv[1:]:
        preview.clear(); P = ALL[n](); place(P, 0, 0, 0, 14)
        g = Mesh('g'); COL.update(fondo='6A5C50', muro='7C8478'); g.box((0, -.05, 0), (60, .1, 60), 'fondo'); g.box((0, 5, 5), (60, 10, .2), 'muro'); g.build(mat)
        preview.stage((36, 28), 3.0, (.42, .46, .55), .75, 12, (560, 800)); preview.shot(OUT + n + '.png', (0, 1.25, -4.1), (0, 1.0, 0), 34)
        print(n, sum(len(f) - 2 for M in P for f in M.f))
