"""Il paese dei baveri: un omino a pezzi intercambiabili. Regola: la bocca non si vede mai."""
import sys, math as m, random
sys.path.insert(0, '/tmp/claude-0/s/551829093411/scratchpad')
import omini as O
from omini import *
COL.update(p1='F0C6A4', p2='D9A27C', p3='C08058', p4='9A6240', p5='6E432B', p6='4A2C1D', l1='CF9C7C', l2='B57F5E', l3='9A5F40', l4='784A30', l5='523120', l6='371F14',
  biondo='C79A4A', rosso='8E3F1E', bianco='D8D4CA', carbone='2A2730', panna='E9DFC8', verde='3F6B45', bottiglia='1F4036', lilla='8A6FA0', rosa='C97B86', arancio='C8642C', cielo='6E9DB8', cachi='9A8452', ghiaccio='C9D2D4', tabacco='74502F', prugna='4C2440', lente='101216', ambra='7A4A1C', melanz='38243F')
base_mat = O.mat
def mat(n):
    if '|' not in n: return base_mat(n)
    k = 'om_' + n; q = bpy.data.materials.get(k)
    if q: return q
    a, b, kind = n.split('|'); q = base_mat(a).copy(); q.name = k; t = q.node_tree; bs = t.nodes['Principled BSDF']; src = bs.inputs['Base Color'].links[0].from_socket
    h = COL[b]; c = [(int(h[i:i + 2], 16) / 255) ** 2.2 for i in (0, 2, 4)] + [1]; tc = t.nodes.new('ShaderNodeTexCoord')
    def wave(ax, s, lim):
        w = t.nodes.new('ShaderNodeTexWave'); w.bands_direction = ax; w.inputs['Scale'].default_value = s; t.links.new(tc.outputs['Object'], w.inputs['Vector']); g = t.nodes.new('ShaderNodeMath'); g.operation = 'GREATER_THAN'; g.inputs[1].default_value = lim; t.links.new(w.outputs['Fac'], g.inputs[0]); return g.outputs[0]
    if kind == 'pois':
        v = t.nodes.new('ShaderNodeTexVoronoi'); v.inputs['Scale'].default_value = 11; v.inputs['Randomness'].default_value = .25; t.links.new(tc.outputs['Object'], v.inputs['Vector']); g = t.nodes.new('ShaderNodeMath'); g.operation = 'LESS_THAN'; g.inputs[1].default_value = .24; t.links.new(v.outputs['Distance'], g.inputs[0]); f = g.outputs[0]
    elif kind == 'righe': f = wave('X', 5.5, .93)
    elif kind == 'marina': f = wave('Z', 4.2, .55)
    else:
        s = t.nodes.new('ShaderNodeMath'); s.operation = 'ADD'; t.links.new(wave('X', 3.4, .62), s.inputs[0]); t.links.new(wave('Z', 3.4, .62), s.inputs[1]); d = t.nodes.new('ShaderNodeMath'); d.operation = 'MULTIPLY'; d.inputs[1].default_value = .42; t.links.new(s.outputs[0], d.inputs[0]); f = d.outputs[0]
    x = t.nodes.new('ShaderNodeMix'); x.data_type = 'RGBA'; t.links.new(f, x.inputs[0]); t.links.new(src, x.inputs[6]); x.inputs[7].default_value = c; t.links.new(x.outputs[2], bs.inputs['Base Color'])
    return q
O.mat = mat

HEADS = dict(uovo=[(1.3, .1, .1), (1.4, .145, .14), (1.55, .15, .145), (1.66, .13, .13), (1.7, .09, .09)], alto=[(1.3, .09, .09), (1.42, .122, .125), (1.6, .125, .13), (1.76, .115, .118), (1.81, .075, .08)],
  pera=[(1.3, .13, .12), (1.38, .18, .165), (1.48, .172, .16), (1.6, .132, .132), (1.68, .085, .09)], largo=[(1.3, .12, .11), (1.38, .17, .15), (1.52, .185, .16), (1.62, .165, .145), (1.66, .11, .1)], fungo=[(1.3, .09, .09), (1.42, .12, .12), (1.56, .165, .155), (1.68, .165, .155), (1.75, .105, .1)])
def hr(H, y, k=0):
    ys = [q[0] for q in H]; return float(np.interp(y, ys, [q[1 + k] for q in H]))
def shell(G, H, y0, y1, gap, grow=.02, r=.02, dz=0., front=None):
    """Guscio attorno alla testa, aperto davanti: capelli, cappucci, foulard."""
    top = H[-1][0]
    for i in range(int((y1 - y0) / .02) + 1):
        y = y0 + i * .02; g = gap(y) if callable(gap) else gap; k = m.sqrt(max(0, 1 - max(0, (y - top + .05) / max(.02, y1 - top + .055)) ** 2)) if y > top - .05 else 1
        a, b = (hr(H, min(y, top - .05)) + grow) * k, (hr(H, min(y, top - .05), 1) + grow) * k; n = max(6, int(44 * max(a, .04) / .16))
        for j in range(n + 1):
            t = -m.pi / 2 + g + (TAU - 2 * g) * j / n; G.ball((a * m.cos(t), y, b * m.sin(t) + dz), r, 'x', 7, 5)
def coatrow(hem, w0=.3, fat=0.):
    ys, R = [.17, .55, .9, 1.15, 1.27, 1.36], [(w0, w0 * .85), (.26 + (w0 - .3) * .4, .215), (.235, .185), (.245, .175), (.2, .15), (.165, .145)]
    f = lambda y: (float(np.interp(y, ys, [q[0] for q in R])) + fat * m.exp(-((y - .72) / .28) ** 2), float(np.interp(y, ys, [q[1] for q in R])) + 1.25 * fat * m.exp(-((y - .72) / .28) ** 2))
    return f
def person(skin=2, H='uovo', nose='goccia', eyes=(.38, .38), eye_r=.052, gap=.06, look=(.35, 0), pr=.36, tilt=.1, brow=None, hair=None, haircol='hair', hat=None, hatcol='brown', band='wine', glasses=None, stache=None, beard=None,
           coat='camel', hem=.17, wide=.3, fat=0., trim='brown', front='doppio', collar='bavero', collarcol=None, arms=('sotto', 'sotto'), legs='trousers', shoe='shoe', skirt=None, under='panna', gloves=None, extra=(), ears=True, sleeve=None, bag=None, cheeks=False, short=False):
    P = []; sk, ld = 'p%d' % skin, 'l%d' % skin; H = HEADS[H]; top = H[-1][0]; cc = collarcol or coat; C = coatrow(hem, wide, fat); ex = Mesh('extra'); add = ex
    fz = lambda y, x=0: -C(y)[1] * m.sqrt(max(.05, 1 - (x / C(y)[0]) ** 2))
    # gambe e scarpe
    long_ = hem < .4
    lw = .055 if long_ or skirt else .078
    part(P, 'gambe', sk if skirt else legs, lambda G: [limb(G, [(s * .1, max(hem + .13, .34), 0), (s * .115, .36, -.01), (s * .105, .08, 0)], (lw * 1.15, lw, lw * .95)) for s in (-1, 1)], 700)
    part(P, 'scarpe', shoe, lambda G: [shoes(G, s * .105, -.03, .19, .068, .055, s * .35) for s in (-1, 1)], 800)
    if False:
        for s in (-1, 1): add.prism([(s * .105 + .078 * m.cos(a) + s * .35 * .1, -.105 + .15 * m.sin(a)) for a in np.linspace(0, TAU, 25)[:-1]], 0, .028, 'ghiaccio')
    # corpo
    A = dict(sotto=((.315, .92, .01), (.25, .72, -.14), (.235, .69, -.18), (-.55, -.55, -.5), (0, .5, -1)), giu=((.33, .94, .02), (.345, .7, -.03), (.347, .665, -.035), (-.05, -1, -.12), (0, 0, -1)),
             tasca=((.35, .93, .03), (.265, .74, -.1), None, None, None), offri=((.33, .93, -.02), (.3, .97, -.25), (.295, .975, -.285), (-.12, .12, -1), (.9, .1, 0)), saluta=((.42, 1.13, 0), (.43, 1.4, -.05), (.43, 1.44, -.055), (.08, 1, 0), (-1, 0, 0)),
             petto=((.32, .95, -.04), (.13, .98, -.235), (.1, .985, -.25), (-1, .12, -.1), (0, 1, 0)), anca=((.43, .95, .06), (.275, .76, -.05), (.262, .74, -.075), (-.75, -.45, -.5), (0, .3, -1)), regge=((.33, .9, -.02), (.29, .9, -.24), (.285, .9, -.265), (-.05, .05, -1), (.05, 1, 0)))
    AR = {s: tuple(tuple(v * (s if i == 0 else 1) for i, v in enumerate(q)) if q else None for q in A[arms[0 if s < 0 else 1]]) for s in (-1, 1)}
    push = fat * .8
    def ar(G):
        if short:
            for s in (-1, 1): limb(G, [(s * .2, 1.19, .02), (.55 * s * .2 + .45 * AR[s][0][0], .52 * 1.2 + .48 * AR[s][0][1], .5 * AR[s][0][2])], (.088, .09))
            return
        for s in (-1, 1): limb(G, [(s * .2, 1.2, .02), (AR[s][0][0] + s * push, *AR[s][0][1:]), (AR[s][1][0], AR[s][1][1], AR[s][1][2] - push)], (.088, .08, .083))
    bare = collar in ('nudo', 'camicia')
    if short: part(P, 'avambracci', sk, lambda G: [limb(G, [(s * .27, 1.06, .015), (AR[s][0][0] + s * push, *AR[s][0][1:]), (AR[s][1][0], AR[s][1][1], AR[s][1][2] - push)], (.055, .056, .05)) for s in (-1, 1)], 1100)
    if bare: part(P, 'gola', sk, lambda G: col(G, [(0, 1.2, .01, .1, .09), (0, 1.27, .008, .088, .084), (0, 1.36, 0, .088, .086)]), 500)
    def body(G):
        ys = [hem, hem + .05] + [y for y in (.4, .55, .7, .85, 1.0, 1.15, 1.27, 1.36) if y > hem + .1 and (y < 1.3 or not bare)]
        col(G, [(0, y, .0 if y < .9 else .015, C(y)[0] * (.985 if y == hem else 1), C(y)[1] * (.985 if y == hem else 1)) for y in ys])
        if not sleeve: ar(G)
    part(P, 'corpo', coat, body, 3400, .012, 3)
    if sleeve: part(P, 'maniche', sleeve, ar, 1500, .011, 3)
    if hem > .55 and not skirt: part(P, 'bacino', legs, lambda G: (col(G, [(0, hem - .1, 0, .17, .14), (0, hem + .05, 0, .21, .17)]), [limb(G, [(s * .1, hem - .02, 0), (s * .112, .36, -.01)], (.11, .085)) for s in (-1, 1)]), 900)
    if skirt: part(P, 'gonna', skirt, lambda G: col(G, [(0, .36, 0, .27, .235), (0, .4, 0, .275, .24), (0, max(hem, .5) + .1, 0, .225, .19)]), 900)
    part(P, 'mani', gloves or sk, lambda G: [hand(G, (AR[s][2][0], AR[s][2][1], AR[s][2][2] - push), 1.35, AR[s][3], s, AR[s][4]) for s in (-1, 1) if AR[s][2]], 1700)
    for s in (-1, 1):   # polsino
        if AR[s][2] and sleeve is None and trim and not short:
            a, b = np.array(AR[s][0]), np.array(AR[s][1]); a[0] += s * push; b[2] -= push; d = (b - a) / np.linalg.norm(b - a); c = b + d * .02; add.cyl(tuple(c), tuple(c + d * .035), .088, trim, .086, 22)
    # testa
    def head(G):
        col(G, [(0, y, 0, a, b) for y, a, b in H])
        z = -hr(H, 1.52, 1)
        N = dict(goccia=([(0, 1.545, z + .005), (0, 1.5, z - .045), (0, 1.47, z - .05)], (.028, .044, .034)), patata=([(0, 1.52, z), (0, 1.505, z - .04)], (.045, .062)), becco=([(0, 1.6, z + .015), (0, 1.56, z - .045), (0, 1.49, z - .06), (0, 1.455, z - .045)], (.024, .036, .034, .02)),
                 bottone=([(0, 1.505, z), (0, 1.51, z - .02)], (.03, .031)), lungo=([(0, 1.55, z + .01), (0, 1.52, z - .07), (0, 1.5, z - .125)], (.026, .032, .038)), schiacciato=([(-.045, 1.495, z - .005), (0, 1.515, z - .03), (.045, 1.495, z - .005)], (.032, .042, .032)), insu=([(0, 1.53, z), (0, 1.5, z - .035), (0, 1.53, z - .08)], (.026, .034, .03)))[nose]
        limb(G, *N)
        if ears:
            for s in (-1, 1): G.ball((s * (hr(H, 1.53) + .012), 1.53, .01), (.024, .045, .032), 'x', 12, 8)
    part(P, 'testa', sk, head, 2100, .0095, 3)
    ey = 1.575; ez = -hr(H, ey, 1) * m.sqrt(max(.2, 1 - (gap / hr(H, ey)) ** 2)) + eye_r * .3
    for s, l in zip((-1, 1), eyes): eye(P, s * gap, ey, ez, eye_r, ld, l, .06, look, -s * tilt, 1.1, pr)
    ef = ez - eye_r * .85
    if brow:
        th, up, inn = brow
        for s in (-1, 1): add.tube([(s * (gap + .05), ey + eye_r * 1.25 + up, ef + .03), (s * gap, ey + eye_r * 1.25 + up + .012, ef + .008), (s * (gap - .045), ey + eye_r * 1.25 + up + inn, ef + .012)], th, haircol, 7)
    if cheeks:
        for s in (-1, 1): add.ball((s * (gap + .035), 1.5, -hr(H, 1.5, 1) * .8), (.026, .018, .02), 'rosa', 10, 7)
    # capelli
    def hr_(G):
        r = random.Random(7); line = top - .1
        if hair in ('riga', 'coda', 'crocchia', 'ciuffo', 'mullet'):
            shell(G, H, 1.5 if hair != 'mullet' else 1.36, top + .045, lambda y: 1.72 - 1.0 * min(1, max(0, (y - line + .02) / .1)), .016, .021)
        if hair == 'riga': limb(G, [(-.09, top - .0, -.09), (.0, top + .03, -.1), (.1, top - .03, -.085)], (.03, .038, .026))
        if hair == 'ciuffo': limb(G, [(-.09, top, -.08), (0, top + .06, -.1), (.09, top + .02, -.08)], (.045, .062, .045))
        if hair == 'coda': limb(G, [(0, top - .02, .15), (0, top - .02, .23), (.02, 1.45, .27), (0, 1.3, .24)], (.035, .055, .05, .018))
        if hair == 'crocchia': G.ball((0, top + .085, .03), (.085, .075, .085), 'x', 18, 12)
        if hair == 'mullet': [limb(G, [(q, 1.42, .14), (q * 1.3, 1.24, .19)], (.05, .02)) for q in (-.09, -.03, .03, .09)]
        if hair == 'caschetto': shell(G, H, 1.36, top + .05, lambda y: .95 - .85 * min(1, max(0, (y - line - .005) / .03)), .03, .026)
        if hair == 'corona': shell(G, H, 1.47, 1.58, 1.35, .014, .026)
        if hair in ('ricci', 'afro'):
            R, q = (.042, .03) if hair == 'ricci' else (.075, .06)
            for i in range(150):
                y = 1.5 + (top + .02 - 1.5) * (i / 150) ** .75; a = i * 2.4; k = m.sqrt(max(.02, 1 - max(0, (y - top + .07) / .1) ** 2)); f = m.sin(a)
                if f < -.35 and y < line + .03: continue
                G.ball(((hr(H, min(y, top - .05)) + q) * k * m.cos(a), y + q * .6, (hr(H, min(y, top - .05), 1) + q) * k * f), R * r.uniform(.8, 1.15), 'x', 8, 6)
        if hair == 'cresta': [G.ball((0, top - .02 + .05 * m.sin(i / 11 * 3.1) + .02 - (.0 if i < 8 else (i - 8) * .035), -.1 + i * .024), (.024, .075, .03), 'x', 10, 7) for i in range(12)]
        if hair == 'sparati': [limb(G, [(.11 * m.cos(a) * q, top - .02, .11 * m.sin(a) * q), (.2 * m.cos(a) * q, top + .11 * (1.2 - q * .5), .2 * m.sin(a) * q)], (.045, .008)) for q, n in ((.35, 4), (1, 11)) for a in [k * TAU / n for k in range(n)]]
    if hair: part(P, 'capelli', haircol, hr_, 1700, .0095, 2)
    if stache or beard:
        def st(G):
            z = -hr(H, 1.46, 1) - (.012 if collar in ('bavero',) else .034)
            if stache == 'manubrio': [limb(G, [(0, 1.474, z), (s * .05, 1.46, z + .006), (s * .1, 1.472, z + .025), (s * .135, 1.512, z + .035)], (.02, .024, .016, .006)) for s in (-1, 1)]
            if stache == 'tricheco': [limb(G, [(0, 1.47, z), (s * .055, 1.452, z + .006), (s * .095, 1.41, z + .02)], (.03, .034, .02)) for s in (-1, 1)]
            if stache == 'baffetto': limb(G, [(-.045, 1.474, z + .012), (0, 1.482, z + .006), (.045, 1.474, z + .012)], (.009, .011, .009))
            if beard: [G.ball(((hr(H, y) + .012) * m.cos(a), y, (hr(H, y, 1) + .014) * m.sin(a)), .024, 'x', 7, 5) for y in np.arange(1.36, 1.5, .02) for a in np.linspace(-m.pi - .1, .1, 30) if y < 1.45 or abs(m.cos(a)) > .75]
        part(P, 'baffi', haircol, st, 900, .008, 2)
    if glasses:
        lens = dict(tondi='', neri='lente', goccia='ambra', quadri='')[glasses]; R = eye_r * 1.28
        for s in (-1, 1):
            shp = [(R * m.copysign(abs(m.cos(a)) ** (.5 if glasses in ('quadri', 'neri') else 1), m.cos(a)) * (1.1 if glasses != 'tondi' else 1), R * m.copysign(abs(m.sin(a)) ** (.5 if glasses in ('quadri', 'neri') else 1), m.sin(a)) * (.82 if glasses == 'neri' else 1)) for a in np.linspace(0, TAU, 29)]
            pts = [(s * gap + x * (1.0 if glasses != 'goccia' else 1 + .1 * (y < 0)), ey + y, ef - .012 + abs(s * gap + x) * .12) for x, y in shp]; add.tube(pts, .007, 'gold' if glasses in ('goccia', 'tondi') else 'black', 6)
            if lens: add.box((s * gap, ey, ef - .012 + gap * .12), (R * 1.95, R * (1.45 if glasses == 'neri' else 1.7), .02), lens, .009)
            add.tube([(s * (gap + R * 1.05), ey + .01, ef), (s * (hr(H, ey) + .018), ey + .01, ef + .06), (s * (hr(H, ey) + .014), ey, .01)], .006, 'gold' if glasses in ('goccia', 'tondi') else 'black', 5)
        add.tube([(-.025, ey + .01, ef - .015), (0, ey + .018, ef - .02), (.025, ey + .01, ef - .015)], .007, 'gold' if glasses in ('goccia', 'tondi') else 'black', 5)
    # bavero e compagnia: la firma
    def co(G):
        if collar == 'bavero':
            for k in range(84):
                a = -1.57 + .42 + k * (TAU - .84) / 83; h = .2 + .07 * m.cos(a - 1.57); q = max(.215, hr(H, 1.42) + .05)
                for t in range(5): G.ball((q * (1 + .1 * t / 4) * m.cos(a), 1.3 + h * t / 4, .02 + q * .88 * (1 + .1 * t / 4) * m.sin(a)), .021, 'x', 7, 5)
        w = max(.15, hr(H, 1.4) + .012)
        if collar == 'dolcevita': [col(G, [(0, y - .014, .01, w, w * .95), (0, y, .01, w + .018, w * .95 + .018), (0, y + .014, .01, w, w * .95)]) for y in np.arange(1.3, 1.47, .028)]; 
        if collar == 'dritto': col(G, [(0, 1.3, .01, w + .02, w * .95 + .02), (0, 1.46, .0, w + .012, w * .95 + .014)])
        if collar == 'sciarpa':
            for k, (y, q) in enumerate(((1.32, .05), (1.385, .045), (1.44, .035))): limb(G, [((w + q) * m.cos(a), y + .018 * m.sin(a * 2 + k), .01 + (w + q) * .95 * m.sin(a)) for a in np.linspace(0, TAU, 20)], [.045] * 20)
            limb(G, [(.1, 1.34, fz(1.2) - .04), (.12, 1.15, fz(1.15) - .035), (.13, .88, fz(.88) - .035)], (.045, .05, .055))
        if collar == 'pelliccia':
            r = random.Random(4)
            for k in range(120): a = k * 2.4; h = k / 120; q = w + .06 + .05 * m.sin(h * 3.1); G.ball((q * m.cos(a), 1.28 + h * .2, .01 + q * .95 * m.sin(a)), r.uniform(.035, .055), 'x', 8, 6)
        if collar == 'bandana':
            col(G, [(0, 1.33, .01, w + .02, w * .95 + .015), (0, 1.47, .0, w + .008, w * .95 + .012)]); [limb(G, [(q, 1.36, -w - .01), (q * .3, 1.22, fz(1.22) - .025)], (.03, .012)) for q in (-.09, -.04, 0, .04, .09)]
        if collar == 'gorgiera':
            for k in range(26): a = k * TAU / 26; G.ball(((w + .06) * m.cos(a), 1.385 + .03 * (k % 2), .01 + (w + .06) * m.sin(a)), (.05, .035, .05), 'x', 10, 7)
            col(G, [(0, 1.32, .01, w + .05, w + .04), (0, 1.45, .0, w + .025, w + .02)])
        if collar == 'cappuccio':
            col(G, [(0, 1.3, .01, w + .03, w + .02), (0, 1.45, .0, w + .015, w + .015)]); shell(G, H, 1.36, top + .1, lambda y: .95 if y < top - .06 else .95 - .5 * min(1, (y - top + .06) / .12), .06, .026, .02)
        if collar == 'foulard':
            col(G, [(0, 1.33, .01, w + .02, w * .95 + .02), (0, 1.455, .0, w + .008, w * .95 + .012)]); shell(G, H, 1.36, top + .05, lambda y: .95 if y < top - .1 else .95 - .75 * min(1, (y - top + .1) / .08), .025, .022); limb(G, [(0, 1.36, -w - .02), (-.06, 1.27, fz(1.25) - .03)], (.035, .02)); limb(G, [(0, 1.36, -w - .02), (.07, 1.28, fz(1.25) - .03)], (.035, .02))
    if not bare: part(P, 'collo', cc, co, 1900, .0105, 2)
    if collar == 'camicia':
        for s in (-1, 1):
            for z0, z1, pts in ((-.135, -.112, [(s * .012, 1.235), (s * .1, 1.31), (s * .125, 1.245), (s * .07, 1.175)]),): add.prism(pts[::-s] if s < 0 else pts, z0 - .025, z1 - .02, cc, 'z')
        add.loft([ring(0, y, .008, q, q * .95) for y, q in ((1.24, .118), (1.31, .108), (1.312, .098), (1.25, .1))], cc, caps=False)
    # davanti
    yy = [y for y in (.55, .75, .95) if y > hem + .08]
    if front in ('doppio', 'singolo', 'zip', 'cerniera'): add.tube([(0, y, fz(y) + (.012 if y > .9 else -.002)) for y in np.linspace(hem + .03, 1.22, 9)], .007, trim if front != 'zip' else 'steel', 5)
    if front == 'doppio': [add.ball((s * .07, y, fz(y, .07) + .004), (.022, .022, .012), trim, 12, 8) for y in yy for s in (-1, 1)]
    if front == 'singolo': [add.ball((.03, y, fz(y) + .003), (.018, .018, .012), trim, 12, 8) for y in np.arange(hem + .12, 1.2, .14)]
    if front in ('frac', 'gilet'):
        def sheet(pts, mt, o):   # pezza cucita sulla curva del busto
            add.prism(pts, -.0, .001, mt, 'z') if False else None
        for (x0, x1, a, b, mt, o) in ((-.085, .085, .86, 1.26, under, .012),):
            g = [[(x0 * k + (x1 - x0) * k * j / 6, y, fz(y, x0 * k + (x1 - x0) * k * j / 6) - o + (.015 if y > .9 else 0)) for j in range(7)] for y, k in [(a + (b - a) * i / 8, .25 + .95 * i / 8) for i in range(9)]]; add.sheet(g, mt); add.sheet(g, mt, True, flip=True)
        for s in (-1, 1):
            g = [[(s * (.02 + .085 * t + q * (.035 + .045 * m.sin(t * 2.6))), .84 + .42 * t, fz(.84 + .42 * t, s * (.02 + .085 * t + q * .06)) - .018 + (.015 if .84 + .42 * t > .9 else 0)) for q in (0, .5, 1)] for t in np.linspace(0, 1, 9)]; add.sheet(g, trim); add.sheet(g, trim, True, flip=True)
        [add.ball((0, y, fz(y) - .012), (.012, .012, .008), 'gold' if front == 'gilet' else 'black', 10, 7) for y in (.94, 1.02, 1.1)]
        [add.ball((.04, y, fz(y) - .0), (.016, .016, .01), 'gold', 10, 7) for y in (.62, .74) if y > hem + .04]
    if 'papillon' in extra:
        zc = fz(1.27) - .035
        for s in (-1, 1): add.ball((s * .055, 1.285, zc), (.055, .036, .024), band, 14, 9)
        add.ball((0, 1.285, zc - .01), .021, band, 10, 8)
    if 'cravatta' in extra: add.prism([(-.018, 1.27), (.018, 1.27), (.038, .9), (0, .85), (-.038, .9)], fz(1.05) - .03, fz(1.05) - .01, band, 'z')
    if 'grembiule' in extra:
        for y0, y1, w0, w1 in ((max(hem - .06, .28), .82, .2, .19), (.82, 1.16, .12, .1)):
            g = [[((w0 + (w1 - w0) * i / 8) * q, y0 + (y1 - y0) * i / 8, fz(y0 + (y1 - y0) * i / 8, (w0 + (w1 - w0) * i / 8) * q) - .016 + (.015 if y0 + (y1 - y0) * i / 8 > .9 else 0)) for q in np.linspace(-1, 1, 11)] for i in range(9)]; add.sheet(g, under); add.sheet(g, under, True, flip=True)
        add.tube([(C(.82)[0] * 1.03 * m.cos(a), .82, C(.82)[1] * 1.06 * m.sin(a)) for a in np.linspace(0, TAU, 41)], .013, under, 6)
        for s in (-1, 1): add.tube([(s * .1, 1.15, fz(1.15) - .0), (s * .13, 1.27, -.13), (s * .15, 1.33, -.02)], .012, under, 6)
    if 'cinta' in extra:
        y = max(.8, hem + .1); add.lathe((0, y - .03, 0), [(1.0, 0), (1.0, .06)], trim, 4) if False else None
        rr = [[(C(q)[0] * 1.035 * m.cos(a), q, C(q)[1] * 1.045 * m.sin(a)) for a in np.linspace(0, TAU, 45)] for q in (y - .032, y + .032)]; add.loft(rr, trim, caps=False); add.box((0, y, fz(y) - .018), (.08, .078, .018), 'gold', .008)
    if 'stella' in extra: add.prism([((.036 if i % 2 == 0 else .016) * m.cos(1.57 + i * TAU / 10) + .11, (.036 if i % 2 == 0 else .016) * m.sin(1.57 + i * TAU / 10) + 1.1) for i in range(10)], fz(1.1, .11) - .02, fz(1.1, .11) + .02, 'gold', 'z')
    if 'spalline' in extra: [add.ball((s * .235, 1.27, .02), (.065, .022, .06), 'gold', 14, 9) for s in (-1, 1)]
    if 'righe' in extra:
        for s in (-1, 1):
            a, b, c = np.array((s * .2, 1.2, .02)), np.array(AR[s][0]), np.array(AR[s][1])
            for o in (-.022, .022): add.tube([tuple(a + (s * .055, .062, o)), tuple(b + (s * .083, .015, o)), tuple(c + (s * .083, 0, o))], .009, trim, 5)
    if 'collana' in extra: add.tube([(.13 * m.sin(a), 1.25 - .13 * m.cos(a) * (abs(a) < 1.6), fz(1.15) - .02 + .06 * abs(m.sin(a)) ** 3) for a in np.linspace(-1.5, 1.5, 21)], .011, 'gold', 7); 
    if 'medaglia' in extra: add.cyl((0, 1.1, fz(1.1) - .02), (0, 1.1, fz(1.1) - .034), .035, 'gold', n=20)
    if 'perle' in extra: [add.ball((.15 * m.sin(a), 1.26 - .11 * m.cos(a), fz(1.17) - .02 + .07 * abs(m.sin(a)) ** 3), .019, 'panna', 9, 7) for a in np.linspace(-1.4, 1.4, 15)]
    if 'orecchini' in extra: [add.ball((s * (hr(H, 1.48) + .03), 1.465, .01), .022, 'gold', 10, 8) for s in (-1, 1)]
    if 'targhetta' in extra: add.box((-.11, 1.1, fz(1.1, .11) - .008), (.085, .035, .012), 'gold', .004)
    if 'fiore' in extra: [add.ball((-.12 + .02 * m.cos(a), 1.13 + .02 * m.sin(a), fz(1.13, .12) - .012), (.017, .017, .012), 'red', 9, 6) for a in np.linspace(0, TAU, 6)]
    if 'vassoio' in extra:
        add.lathe((.29, .95, -.37), [(.001, 0), (.19, .0), (.205, .02), (.2, .024), (.185, .01), (.001, .01)], 'steel', 32)
        for x, z, c in ((.2, -.36, 'wine'), (.36, -.31, 'arancio'), (.31, -.46, 'verde')): add.lathe((x, .96, z), [(.03, 0), (.006, .008), (.006, .05), (.03, .075), (.034, .12), (.026, .115), (.001, .08)], c, 14)
    if 'scopa' in extra:
        add.cyl((-.345, .12, -.17), (-.345, 1.5, -.17), .016, 'woodD', n=9); add.loft([[(-.345 + a * q, y, -.17 + b * .06) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1), (-1, -1))] for y, q in ((.0, .16), (.12, .11), (.2, .03))], 'cachi')
    if 'secchio' in extra: add.lathe((.33, .33, -.12), [(.001, .0), (.085, 0), (.115, .2), (.108, .2), (.08, .02)], 'cielo', 22); add.tube([(.33 + .11 * m.cos(a), .53 + .14 * m.sin(a), -.12) for a in np.linspace(0, m.pi, 13)], .006, 'steel', 5)
    if 'carte' in extra:
        for i in range(5): a = -.45 + i * .22; c, s_ = m.cos(a), m.sin(a); add.prism([(.27 + x * c + y * s_, 1.0 - x * s_ + y * c) for x, y in ((-.045, 0), (.045, 0), (.045, .14), (-.045, .14))], -.4 - i * .004, -.402 - i * .004, 'panna' if i % 2 else 'ball', 'z')
    if 'cassetta' in extra: add.box((.35, .47, -.05), (.12, .17, .3), 'ball', .02); add.tube([(.35, .55, -.13), (.35, .63, -.1), (.35, .63, 0), (.35, .55, .03)], .012, 'black', 6)
    if 'valigia' in extra: add.box((.35, .45, -.04), (.11, .26, .4), 'tabacco', .025); add.box((.35, .6, -.04), (.03, .04, .13), 'black', .012); [add.box((.35, .52, z), (.118, .04, .03), 'gold', .005) for z in (-.16, .08)]
    if 'sacca' in extra: add.tube([(-.2, 1.28, .0), (-.1, 1.17, fz(1.17, .1) - .03), (0, 1.05, fz(1.05) - .03), (.12, .9, fz(.9, .12) - .03), (.22, .77, fz(.77, .2) - .03), (.31, .66, -.04)], .018, 'tabacco', 7); add.box((.32, .55, .0), (.13, .24, .3), 'tabacco', .04); add.box((.39, .6, 0), (.02, .13, .27), 'brown', .01)
    if 'bastone' in extra: add.cyl((-.345, .0, -.2), (-.345, .66, -.1), .014, 'black', n=10); add.ball((-.345, .665, -.1), .03, 'gold', 14, 10)
    if 'sigaro' in extra: add.cyl((.05, 1.485, -hr(H, 1.45, 1) + .02), (.12, 1.475, -hr(H, 1.45, 1) - .25), .02, 'tabacco', n=10); add.ball((.12, 1.475, -hr(H, 1.45, 1) - .252), .019, 'ball', 9, 7)
    if 'metro' in extra: add.tube([(-.1, .82, fz(.82) - .02), (-.11, 1.1, fz(1.1) - .015), (-.17, 1.3, -.1), (0, 1.34, .2), (.17, 1.3, -.1), (.11, 1.1, fz(1.1) - .015), (.1, .75, fz(.75) - .02)], .011, 'mustard', 6)
    # cappelli
    a_, b_ = hr(H, top - .08) + .012, hr(H, top - .08, 1) + .014; ty = max(top - .075, 1.634)
    def ha(G):
        E_ = lambda rows, z=0.: col(G, [(0, ty + y, z, a_ + g if g > -.09 else max(.01, a_ + g), b_ + g) for y, g in rows])
        if hat in ('fedora', 'paglia'): G.lathe((0, ty, 0), [(.001, 0), (a_ + .12, -.012), (a_ + .135, .004), (a_ + .12, .02), (a_ + .015, .022), (a_ + .012, .1), (a_ - .005, .17), (a_ - .05, .185), (.001, .15)], 'x', 40)
        if hat == 'bombetta': G.lathe((0, ty, 0), [(.001, 0), (a_ + .06, -.0), (a_ + .075, .02), (a_ + .06, .025), (a_ + .012, .022), (a_ + .016, .1), (a_ - .012, .17), (a_ - .07, .215), (.001, .23)], 'x', 40)
        if hat == 'cilindro': G.lathe((0, ty, 0), [(.001, 0), (a_ + .07, .0), (a_ + .085, .015), (a_ + .07, .024), (a_ + .008, .024), (a_ + .0, .2), (a_ + .02, .33), (.001, .335)], 'x', 40)
        if hat == 'coppola': G.ball((0, ty + .05, -.015), (a_ + .045, .062, b_ + .06), 'x', 26, 14); G.ball((0, ty + .012, -b_ - .035), (a_ * .8, .016, .065), 'x', 20, 9)
        if hat == 'basco': G.ball((.035, ty + .055, .0), (a_ + .06, .05, b_ + .055), 'x', 26, 14); G.ball((.035, ty + .11, 0), .016, 'x', 8, 6)
        if hat == 'cuffia': E_([(-.03, .015), (.02, .018), (.03, .006), (.11, -.03), (.15, -.09)]); G.ball((0, ty + .175, .01), .036, 'x', 12, 8)
        if hat == 'visiera': E_([(-.01, .006), (.05, .006), (.1, -.035), (.125, -.09)]); G.ball((0, ty + .012, -b_ - .045), (a_ * .82, .015, .085), 'x', 20, 9)
        if hat == 'cuoco': E_([(-.01, .008), (.08, .008)]); [G.ball((.085 * m.cos(a), ty + .16, .085 * m.sin(a)), (.085, .09, .085), 'x', 14, 9) for a in np.linspace(0, TAU, 8)]; G.ball((0, ty + .19, 0), (.12, .09, .12), 'x')
        if hat == 'polizia': col(G, [(0, ty, 0, a_ + .008, b_ + .008), (0, ty + .06, 0, a_ + .01, b_ + .01), (0, ty + .115, -.01, a_ + .07, b_ + .075), (0, ty + .15, -.0, a_ + .055, b_ + .06), (0, ty + .165, .01, a_ - .03, b_ - .03)])
        if hat == 'colbacco': r = random.Random(2); [G.ball(((a_ + .02) * m.cos(k * 2.4) * (1 if k < 90 else .6), ty - .02 + min(k, 90) / 90 * .13, (b_ + .02) * m.sin(k * 2.4) * (1 if k < 90 else .6)), r.uniform(.03, .045), 'x', 8, 6) for k in range(110)]; G.ball((0, ty + .09, 0), (a_, .06, b_), 'x')
        if hat == 'tamburello': E_([(-.0, .006), (.1, .0)])
        if hat == 'casco': E_([(-.0, .02), (.05, .024), (.11, -.01), (.16, -.08)]); G.lathe((0, ty, 0), [(.001, 0), (a_ + .05, -.006), (a_ + .055, .008), (.001, .02)], 'x', 30); limb(G, [(0, ty + .08, -b_ - .01), (0, ty + .165, 0), (0, ty + .08, b_ + .01)], (.02, .022, .02))
        if hat == 'fascia': E_([(-.005, .012), (.045, .014)])
        if hat == 'crestina': [G.ball((.12 * m.cos(a), ty + .085 + .03 * m.sin(a), -b_ * .55 + .0), (.03, .045, .02), 'x', 10, 7) for a in np.linspace(.15, m.pi - .15, 8)]
    if hat:
        part(P, 'cappello', hatcol, ha, 1600, .0095, 2)
        ringh = lambda y, g, r, mt: add.tube([((a_ + g) * m.cos(a), ty + y, (b_ + g) * m.sin(a)) for a in np.linspace(0, TAU, 37)], r, mt, 6)
        if hat in ('fedora', 'paglia', 'bombetta', 'cilindro'): add.tube([((a_ + .012) * m.cos(a), ty + .038, (a_ + .012) * m.sin(a)) for a in np.linspace(0, TAU, 37)], .016, band, 6)
        if hat == 'tamburello': ringh(.012, .008, .008, 'gold'); ringh(.09, .004, .008, 'gold')
        if hat in ('polizia', 'postino'):
            ringh(.03, .012, .012, band); v = [[(q * m.cos(a), ty + yy, q * 1.0 * m.sin(a)) for a in np.linspace(-2.55, -.6, 15)] for q, yy in ((b_ + .005, .012), (b_ + .1, -.03), (b_ + .096, -.04), (b_ + .004, -.006))]; add.loft(v, 'black'); add.ball((0, ty + .085, -b_ - .055), (.032, .038, .014), 'gold', 14, 9)
    # secondo giro di accessori
    if 'zaino' in extra:
        add.box((0, 1.0, .29), (.36, .46, .2), band, .06); add.box((0, .9, .4), (.24, .2, .06), band, .025)
        for s in (-1, 1): add.tube([(s * .15, 1.3, .06), (s * .16, 1.22, -.12), (s * .165, 1.05, fz(1.05, .165) - .02), (s * .2, .85, fz(.85, .2) - .01), (s * .25, .8, .06)], .022, band, 7)
    if 'cuffie' in extra:
        q = hr(H, 1.55) + .035; add.tube([(q * m.cos(a), 1.56 + (top - 1.5) * m.sin(a), .0) for a in np.linspace(0, m.pi, 21)], .017, 'black', 7); [add.cyl((s * (q - .02), 1.55, 0), (s * (q + .035), 1.55, 0), .06, band, n=20) for s in (-1, 1)]
    if 'spesa' in extra:
        add.box((.35, .36, -.04), (.16, .3, .22), 'camel', .012); [add.cyl((.33, .48, -.02 - .08 * q), (.34, .62, -.03 - .1 * q), .02, 'Xx' if False else 'camel', n=8) for q in (0, 1)]; add.ball((.35, .52, .02), .05, 'red', 12, 8); add.ball((.36, .53, -.07), .055, 'verde', 12, 8); add.tube([(.35, .5, .05), (.35, .63, .0), (.35, .63, -.07), (.35, .5, -.13)], .008, 'brown', 5)
    if 'foto' in extra:
        zc = fz(.98) - .06; add.box((0, .98, zc), (.17, .11, .07), 'carbone', .015); add.cyl((0, .98, zc - .03), (0, .98, zc - .09), .042, 'black', n=20); add.cyl((0, .98, zc - .09), (0, .98, zc - .092), .032, 'cielo', n=18); [add.tube([(s * .085, 1.0, zc), (s * .13, 1.2, fz(1.2) - .02), (s * .13, 1.33, -.03)], .01, 'brown', 5) for s in (-1, 1)]
    if 'pala' in extra:
        add.cyl((-.345, .05, -.2), (-.345, 1.35, -.2), .015, 'woodD', n=9); add.lathe((-.345, 0, -.2), [(.001, 0)], 'wood', 4) if False else add.prism([(-.345 + .14 * m.cos(a), 1.5 + .17 * m.sin(a)) for a in np.linspace(0, TAU, 25)[:-1]], -.21, -.192, 'wood', 'z')
        add.prism([(-.345 + .118 * m.cos(a), 1.51 + .118 * m.sin(a)) for a in np.linspace(0, TAU, 25)[:-1]], -.232, -.21, 'mustard', 'z'); add.prism([(-.345 + .1 * m.cos(a), 1.51 + .1 * m.sin(a)) for a in np.linspace(0, TAU, 25)[:-1]], -.238, -.23, 'red', 'z'); [add.ball((-.345 + .06 * m.cos(a), 1.51 + .06 * m.sin(a), -.24), (.022, .02, .008), 'panna', 8, 6) for a in np.linspace(0, TAU, 6)]
    if 'mazzo' in extra:
        r_ = random.Random(5)
        for i in range(16):
            a = i * 2.4; q = .1 * (i / 16) ** .5; p_ = (-.29 + q * m.cos(a), 1.2 + r_.uniform(-.03, .04), -.33 + q * m.sin(a)); add.cyl((-.29, .84, -.31), p_, .006, 'verde', n=5); add.ball(p_, (.034, .028, .034), ('red', 'mustard', 'rosa', 'panna', 'lilla')[i % 5], 9, 7)
        add.loft([ring(-.29, y, -.31, q, q) for y, q in ((.86, .025), (.98, .055), (1.13, .115))], 'panna', caps=False); add.loft([ring(-.29, y, -.31, q, q)[::-1] for y, q in ((.86, .024), (.98, .054), (1.13, .114))], 'panna', caps=False)
    if 'asciugamano' in extra:
        for s in (-1, 1): add.box((s * .13, 1.06, fz(1.06, .13) - .02), (.1, .36, .03), under, .012)
        add.tube([(s * .15, 1.24, -.12 + 0) if False else (.17 * m.cos(a), 1.3, .17 * m.sin(a)) for s in (1,) for a in np.linspace(-.9, m.pi + .9, 21)], .04, under, 8)
    if 'croce' in extra: add.box((.11, 1.08, fz(1.08, .11) - .012), (.085, .028, .016), 'verde', .004); add.box((.11, 1.08, fz(1.08, .11) - .012), (.028, .085, .016), 'verde', .004)
    if 'biglietti' in extra: [add.box((.3 + .012 * i, 1.03 + .004 * i, -.4 - .01 * i), (.1, .16, .004), c, .001, tilt=(0, 0)) for i, c in enumerate(('panna', 'mustard', 'panna'))]
    if 'caffe' in extra: add.lathe((.295, 1.0, -.37), [(.001, 0), (.032, 0), (.042, .12), (.045, .125), (.03, .135), (.001, .135)], 'panna', 18); add.lathe((.295, 1.03, -.37), [(.037, 0), (.041, .055)], 'brown', 18)
    if 'giornale' in extra: add.box((.35, .62, -.06), (.05, .09, .36), 'panna', .02); add.box((.378, .63, -.06), (.004, .05, .28), 'grey', .001)
    if 'lentino' in extra: add.cyl((gap, ey, ef - .02), (gap, ey, ef - .085), .036, 'black', n=20, r2=.046); add.cyl((gap, ey, ef - .085), (gap, ey, ef - .088), .036, 'cielo', n=18)
    if 'forbici' in extra: [add.box((-.12 + q * .035, 1.06, fz(1.06, .12) - .022), (.012, .13, .01), 'steel', .003) for q in (-1, 0)]; add.box((-.13, 1.0, fz(1.0, .13) - .014), (.13, .1, .02), trim, .008); add.box((-.09, 1.07, fz(1.06, .1) - .02), (.02, .13, .008), 'arancio', .002)
    if 'chiavi' in extra: add.tube([(.29 + .035 * m.cos(a), .93 - .035, -.36 + .035 * m.sin(a)) for a in np.linspace(0, TAU, 15)], .005, 'steel', 5); [add.box((.29 + q, .85, -.38), (.02, .09, .008), 'gold' if q else 'steel', .003) for q in (-.025, 0, .025)]
    if 'pallone' in extra: add.ball((.3, 1.09, -.36), .11, 'panna', 22, 14); [add.ball((.3 + .1 * m.cos(a) * m.cos(b), 1.09 + .1 * m.sin(b), -.36 + .1 * m.sin(a) * m.cos(b)), .03, 'black', 9, 7) for a, b in ((-1.5, .1), (-.3, .3), (-2.6, .4), (-1.0, -.7), (-2.1, -.7), (-1.5, 1.0))]
    if 'chitarra' in extra:
        g = lambda x, y, r, z0, z1, c: add.prism([(x + r * m.cos(a), y + r * m.sin(a)) for a in np.linspace(0, TAU, 25)[:-1]], z0, z1, c, 'z')
        z = -.42; g(-.12, .75, .15, z, z + .08, 'arancio'); g(.02, .84, .11, z, z + .08, 'arancio'); g(-.03, .81, .045, z - .003, z, 'black'); add.box((.27, 1.0, z - .002), (.42, .045, .03), 'brown', .006, tilt=(0, 0)) if False else add.tube([(-.02, .82, z - .012), (.42, 1.1, z - .012)], .022, 'brown', 6); add.box((.45, 1.12, z), (.1, .08, .03), 'black', .01)
    if 'medicale' in extra: add.tube([(-.1, 1.0, fz(1.0) - .025), (-.12, 1.2, fz(1.2) - .02), (-.13, 1.32, .02), (.13, 1.32, .02), (.12, 1.2, fz(1.2) - .02), (.08, .92, fz(.92) - .025)], .011, 'black', 6); add.cyl((.08, .91, fz(.91) - .02), (.08, .91, fz(.91) - .04), .028, 'steel', n=16)
    if 'bretelle' in extra: [add.tube([(s * .1, hem + .02, fz(hem + .02) - .005), (s * .115, .95, fz(.95) - .012), (s * .13, 1.2, fz(1.2) + .0), (s * .14, 1.27, -.06)], .014, trim, 5) for s in (-1, 1)]
    if 'tasche' in extra: [add.box((s * .12, .72 if hem < .6 else hem + .14, fz(.72 if hem < .6 else hem + .14, .12) - .006), (.13, .11, .016), trim, .008) for s in (-1, 1)]
    if 'numero' in extra: add.text('7', (-.0, .98, fz(.98) - .02), .22, trim, .006)
    if 'jeans' in extra: [add.box((s * .11, 1.06, fz(1.06, .11) - .008), (.11, .1, .014), trim, .006) for s in (-1, 1)]
    P.append(ex)
    return P

CAST = [
 # 1
 ('Poliziotto', 1.0, 1.08, dict(skin=2, H='pera', nose='patata', eyes=(.48, .48), brow=(.014, 0, .01), haircol='hair', stache='tricheco', hat='polizia', hatcol='navy', band='red', coat='navy', hem=.5, fat=.07, trim='black', front='singolo', collar='dritto', legs='navy', arms=('anca', 'anca'), extra=('cinta', 'stella', 'spalline'))),
 ('Ispettrice', 1.0, .92, dict(skin=4, H='alto', nose='becco', eyes=(.42, .3), brow=(.009, 0, -.02), hair='caschetto', haircol='carbone', coat='tabacco', hem=.2, trim='brown', front='doppio', collar='bavero', look=(-.3, 0), arms=('tasca', 'sotto'), glasses='tondi', extra=('cinta',))),
 ('Cameriere', 1.02, .86, dict(skin=1, H='alto', nose='insu', eyes=(.52, .52), brow=(.007, .012, .015), hair='riga', haircol='hair', stache='baffetto', coat='carbone', hem=.62, front='frac', trim='black', collar='dritto', collarcol='panna', legs='carbone', gloves='panna', arms=('petto', 'regge'), look=(0, -.1), extra=('papillon', 'vassoio'), band='black')),
 ('Cameriera', .93, .95, dict(skin=3, H='uovo', nose='bottone', eyes=(.2, .2), eye_r=.058, brow=(.007, .01, .01), hair='crocchia', haircol='rosso', hat='crestina', hatcol='panna', coat='wine', hem=.6, front='', trim='panna', skirt='wine', collar='gorgiera', collarcol='panna', arms=('anca', 'giu'), extra=('grembiule', 'orecchini'), look=(-.2, .05), cheeks=True)),
 ('Croupier', 1.03, .9, dict(skin=2, H='alto', nose='lungo', eyes=(.5, .4), brow=(.008, 0, .02), hair='riga', haircol='carbone', coat='wine', sleeve='panna', hem=.62, front='gilet', trim='black', under='panna', collar='dritto', collarcol='panna', legs='carbone', arms=('sotto', 'offri'), band='black', extra=('papillon', 'carte'))),
 ('Croupier', .97, .97, dict(skin=5, H='uovo', nose='schiacciato', eyes=(.36, .36), brow=(.01, .008, 0), hair='afro', haircol='carbone', coat='bottiglia', sleeve='panna', hem=.6, front='gilet', trim='gold', under='panna', collar='dolcevita', collarcol='panna', legs='carbone', arms=('saluta', 'sotto'), glasses='goccia', extra=('orecchini', 'targhetta'))),
 # 2
 ('Inserviente', .95, 1.0, dict(skin=3, H='uovo', nose='patata', eyes=(.55, .55), brow=(.013, -.004, -.015), haircol='grey', hair='corona', stache='tricheco', hat='visiera', hatcol='cielo', coat='cielo', hem=.42, front='zip', trim='navy', collar='bavero', legs='cielo', shoe='tabacco', arms=('regge', 'tasca'), look=(0, -.2), extra=('scopa', 'targhetta'))),
 ('Donna delle pulizie', .84, 1.12, dict(skin=2, H='pera', nose='goccia', eyes=(.3, .42), brow=(.01, 0, .02), coat='rosa|panna|pois', hem=.3, wide=.32, fat=.05, front='singolo', trim='wine', collar='foulard', collarcol='verde|panna|pois', shoe='verde', gloves='mustard', arms=('anca', 'giu'), extra=('grembiule', 'secchio'), under='panna', ears=False)),
 ('Cuoco', .96, 1.22, dict(skin=1, H='largo', nose='patata', eyes=(.25, .25), brow=(.013, .006, .01), haircol='rosso', stache='manubrio', hat='cuoco', hatcol='panna', coat='panna', hem=.36, fat=.09, trim='wine', front='doppio', collar='bandana', collarcol='red', legs='carbone|panna|righe', arms=('sotto', 'sotto'), cheeks=True)),
 ('Barista', .98, 1.0, dict(skin=4, H='fungo', nose='becco', eyes=(.33, .33), brow=(.013, 0, .0), hair='ricci', haircol='hair', beard=True, coat='olive|panna|quadri', hem=.58, front='singolo', trim='brown', collar='sciarpa', collarcol='mustard', legs='navy', shoe='tabacco', under='tabacco', arms=('tasca', 'saluta'), extra=('grembiule',))),
 ('Buttafuori', 1.13, 1.3, dict(skin=1, H='pera', nose='schiacciato', eyes=(.5, .5), eye_r=.05, brow=(.014, .012, -.02), haircol='carbone', coat='carbone', hem=.45, wide=.3, front='doppio', trim='black', collar='dolcevita', collarcol='black', glasses='neri', arms=('sotto', 'sotto'), extra=('orecchini',))),
 ('Fattorino', .88, .86, dict(skin=1, H='uovo', nose='insu', eyes=(.08, .08), eye_r=.06, pr=.3, brow=(.009, .016, .008), hair='riga', haircol='biondo', hat='tamburello', hatcol='red', coat='red', hem=.66, front='doppio', trim='gold', collar='dritto', legs='red', arms=('saluta', 'giu'), extra=('spalline', 'valigia'), look=(0, .1), cheeks=True)),
 # 3
 ('Il Barone', 1.08, 1.3, dict(skin=2, H='pera', nose='becco', eyes=(.55, .48), brow=(.015, .004, -.012), haircol='bianco', hair='corona', coat='prugna', hem=.17, wide=.33, fat=.08, front='singolo', trim='gold', collar='pelliccia', collarcol='bianco', hat='cilindro', hatcol='black', band='gold', gloves='carbone', arms=('giu', 'sotto'), extra=('collana', 'medaglia', 'bastone', 'sigaro'), look=(0, -.1))),
 ('Zia', .8, 1.15, dict(skin=1, H='largo', nose='goccia', eyes=(.2, .3), eye_r=.056, brow=(.008, .012, 0), hair='crocchia', haircol='bianco', glasses='tondi', coat='lilla|panna|quadri', hem=.2, wide=.33, fat=.04, front='singolo', trim='wine', collar='sciarpa', collarcol='wine', arms=('sotto', 'sotto'), extra=('orecchini',), cheeks=True, shoe='wine')),
 ('Pischello', .84, .88, dict(skin=4, H='fungo', nose='bottone', eyes=(.1, .1), eye_r=.06, pr=.3, brow=(.012, .01, .0), haircol='hair', coat='mustard', hem=.6, front='zip', trim='ghiaccio', collar='cappuccio', legs='navy', shoe='panna', arms=('tasca', 'tasca'), extra=('righe',), look=(-.35, .1), ears=False)),
 ('Truffatore', 1.05, .88, dict(skin=3, H='alto', nose='lungo', eyes=(.45, .25), brow=(.009, .008, .022), hair='mullet', haircol='hair', stache='baffetto', coat='verde|panna|righe', hem=.4, front='frac', trim='mustard', under='ball', collar='bavero', legs='verde|panna|righe', shoe='panna', arms=('offri', 'tasca'), extra=('fiore', 'collana'), look=(.4, 0))),
 ('Signora in pelliccia', 1.0, 1.02, dict(skin=2, H='uovo', nose='becco', eyes=(.52, .52), brow=(.006, .022, -.012), hair='caschetto', haircol='biondo', coat='melanz', hem=.24, wide=.27, front='', trim='tabacco', collar='pelliccia', collarcol='tabacco', gloves='black', arms=('petto', 'anca'), extra=('perle', 'orecchini'), look=(.1, -.15), shoe='ball')),
 ('Tuta', 1.02, .98, dict(skin=1, H='uovo', nose='schiacciato', eyes=(.4, .4), brow=(.013, 0, -.014), hair='cresta', haircol='carbone', coat='teal', hem=.62, front='zip', trim='panna', collar='dritto', legs='teal', shoe='panna', arms=('anca', 'giu'), extra=('righe', 'collana'))),
 # 4
 ('Postino', .97, .95, dict(skin=5, H='alto', nose='goccia', eyes=(.2, .2), brow=(.01, .01, .012), haircol='hair', stache='manubrio', hat='polizia', hatcol='bottiglia', band='mustard', coat='bottiglia', hem=.5, front='singolo', trim='mustard', collar='sciarpa', collarcol='mustard', legs='cachi', shoe='tabacco', arms=('saluta', 'tasca'), extra=('sacca',))),
 ('Meccanico', 1.0, 1.08, dict(skin=3, H='largo', nose='patata', eyes=(.42, .42), brow=(.015, 0, .0), haircol='hair', beard=True, hat='cuffia', hatcol='verde', coat='navy', hem=.55, fat=.04, front='zip', trim='arancio', collar='dolcevita', collarcol='grey', legs='navy', shoe='tabacco', gloves='tabacco', arms=('tasca', 'giu'), extra=('cassetta', 'targhetta'))),
 ('Pescatore', .96, 1.1, dict(skin=2, H='pera', nose='patata', eyes=(.55, .3), brow=(.015, .006, .0), haircol='bianco', beard=True, hat='coppola', hatcol='navy', coat='mustard', hem=.3, wide=.32, front='doppio', trim='navy', collar='bavero', legs='navy', shoe='verde', arms=('sotto', 'tasca'))),
 ('Pittrice', .95, .9, dict(skin=6, H='fungo', nose='bottone', eyes=(.28, .28), eye_r=.058, brow=(.008, .012, .012), hair='caschetto', haircol='carbone', hat='basco', hatcol='red', coat='panna|navy|marina', hem=.45, front='', trim='navy', collar='sciarpa', collarcol='red', legs='navy', shoe='wine', arms=('petto', 'giu'), extra=('orecchini',), look=(-.3, .1))),
 ('Riccone', .93, 1.2, dict(skin=3, H='largo', nose='insu', eyes=(.4, .4), brow=(.007, .02, .015), haircol='rosso', stache='manubrio', hat='bombetta', hatcol='carbone', band='mustard', coat='grey|panna|quadri', hem=.38, fat=.09, front='frac', trim='carbone', under='mustard', collar='dritto', collarcol='panna', band_='x', legs='carbone', arms=('tasca', 'regge'), extra=('cravatta', 'fiore'))),
 ('Tu', 1.0, 1.0, dict(skin=2, hat='fedora', brow=None)),
]
for c in CAST: c[3].pop('band_', None)
def put(i, x, y, z, yaw):
    n, h, w, k = CAST[i]
    for M in person(**k):
        o = M.build(mat); o.location = to_blender((x, y, z)); o.rotation_euler = (0, 0, m.radians(-yaw)); o.scale = (w, w, h)
if __name__ == '__main__':
    import preview
    D = '/tmp/claude-0/s/551829093411/scratchpad/cast/'
    if sys.argv[1] == 'riga':
        for r in sys.argv[2:]:
            r = int(r); preview.clear(); ids = range(r * 6, min(len(CAST), r * 6 + 6))
            for j, i in enumerate(ids): put(i, (j - 2.5) * 1.02, 0, 0, 10 if j % 2 else -10)
            g = Mesh('g'); COL.update(fondo='6A5C50', muro='7C8478'); g.box((0, -.05, 0), (60, .1, 60), 'fondo'); g.box((0, 5, 4), (60, 10, .2), 'muro'); g.build(mat)
            preview.stage((36, 24), 3.0, (.42, .46, .55), .85, 9, (1920, 760)); preview.shot(D + 'r%d.png' % r, (0, 1.3, -9), (0, .98, 0), 15.5); print('FATTO', r)
    else:
        import terrain; from mathutils import Vector
        out, eye_, tgt, fov = sys.argv[2], eval(sys.argv[3]), eval(sys.argv[4]), float(sys.argv[5])
        bpy.ops.wm.open_mainfile(filepath='/tmp/claude-0/s/551829093411/scratchpad/c.blend')
        for o in list(bpy.data.objects):
            if o.name.startswith('sun'): bpy.data.objects.remove(o)
            elif o.type in ('EMPTY', 'MESH') and not o.name.startswith(('Ground', 'Country', 'Mountains', 'Tunnel')): o.hide_render = (o.matrix_world.translation - Vector(to_blender(eye_))).length > 42 and o.matrix_world.translation.length > .1
        for q in sys.argv[6:]:
            i, x, z, yaw = q.split(':'); x, z = float(x), float(z); put(int(i), x, terrain.base(x, z) + .02, z, float(yaw))
        preview.stage((30, 25), 3.4, (.42, .5, .62), .85, 8, (1120, 630)); bpy.context.scene.view_settings.exposure = .5
        preview.shot(D + out + '.png', eye_, tgt, fov); print('FATTO')
