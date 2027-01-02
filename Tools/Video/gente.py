"""Gli omini dalla 0.17 in poi: guardaroba di Outfit.cs, proporzioni e giunture di Puppet.cs."""
import re
import numpy as np
from troupe import *

_L = (ROOT / 'Assets/Scripts/Look.cs').read_text()
_O = (ROOT / 'Assets/Scripts/Outfit.cs').read_text()


def _lista(testo, nome):
    """Legge le tabelle dal codice del gioco, cosi' restano sempre le sue."""
    m_ = re.search(r'\b%s=(?:new\[\])?\{(.*?)\}' % nome, testo, re.S)
    return [a if a or b == '' else float(b.replace('f', '')) for a, b in re.findall(r'"([^"]*)"|(\d*\.?\d+f?)', m_[1])]


SKINS, SHADES, TOPS, BOTTOMS, SHOES = (_lista(_L, n) for n in ('Skins', 'Shades', 'Tops', 'Bottoms', 'Shoes'))
HEIGHTS = [float(v.replace('f', '')) for v in re.search(r'Heights=\{(.*?)\}', _L)[1].split(',')]
WIDTHS = [float(v.replace('f', '')) for v in re.search(r'Widths=\{(.*?)\}', _L)[1].split(',')]
CAPS, BADGES, TOOLS, COLLARS = (_lista(_O, n) for n in ('Caps', 'Badges', 'Tools', 'collars'))
WEAR = [re.findall(r'"([^"]+)"', b) for b in re.findall(r'new\[\]\{([^{}]*)\}', re.search(r'wear=\{(.*?)\}\};', _O, re.S)[1] + '}')]
COLLAR = [int(v) for v in re.search(r'int\[\] collar=\{(.*?)\}', _O)[1].split(',')]
DRESS, LONG, LIVERY, POLICE, TRAFFIC, TACTICAL, BADGE, MAID, KERCHIEF = 14, 15, 16, 17, 18, 19, 30, 31, 32
BLUE = '26324A'
VUOTO = dict(skin=0, hair=0, shade=0, top=0, pants=0, style=0, extra=0, face=0, shoe=0, sex=0, neck=0, tone=0, cloth=0, nose=0, skull=0, lid=0, size=0, girth=0, walk=0, glove=0, badge=0, tool=0)
RUOLI = dict(
    rosa=dict(sex=1, skin=4, hair=4, shade=3, top=4, cloth=2, style=7, neck=6, tone=9, extra=1, shoe=3, skull=3, lid=2, size=1, girth=5),
    gino=dict(skin=0, hair=11, shade=1, top=11, cloth=1, tone=11, pants=5, style=2, neck=3, extra=5, face=4, shoe=0, nose=4, skull=1, lid=3, size=5, girth=1),
    bruni=dict(sex=1, skin=3, hair=18, shade=4, top=5, style=7, neck=3, extra=1, shoe=2, nose=2, skull=1, lid=3, size=4, girth=2),
    nives=dict(sex=1, skin=4, hair=18, shade=6, top=4, style=7, neck=7, tone=6, extra=8, shoe=3, nose=2, lid=4, size=5, glove=1),
    tano=dict(skin=4, hair=6, top=0, style=7, neck=4, extra=2, shoe=2, nose=5, skull=2, size=7, girth=7, glove=1),
    barone=dict(skin=0, hair=10, shade=3, top=8, style=7, neck=7, tone=18, extra=5, shoe=2, nose=2, skull=2, lid=4, size=6, girth=7, glove=1, badge=9),
    ottavio=dict(skin=0, hair=16, shade=3, top=17, style=3, neck=6, tone=13, pants=6, shoe=0, face=3, nose=0, lid=0, size=2, girth=5),
    palo=dict(top=0, pants=0, style=0, hair=15, size=2, lid=1),
    poliziotto=dict(skin=2, style=17, top=9, pants=6, shoe=2, hair=30, face=3, neck=5, girth=6, nose=5, lid=3, size=5), poliziotta=dict(sex=1, skin=3, style=17, top=9, pants=6, shoe=2, hair=30, neck=5, girth=0, nose=2, lid=3),
    croupier=dict(skin=0, style=12, top=8, pants=0, shoe=2, hair=22, shade=1, neck=5, lid=4, face=4, nose=2), croupiera=dict(sex=1, skin=3, style=12, top=11, tone=11, pants=0, shoe=2, hair=4, shade=0, neck=5, lid=3, nose=3),
    # i quattro soci hanno la faccia di chi gioca: cambiano solo vestiti e capelli
    io=dict(hair=6, top=1, pants=1, style=1), io_felpa=dict(hair=0, top=14, pants=1, style=0, tone=1, shoe=0), socio_verde=dict(skin=5, hair=20, shade=0, top=11, pants=4, style=6, neck=8, tone=11, shoe=3), socia_blu=dict(sex=1, skin=2, hair=9, shade=5, top=3, pants=0, style=9, shoe=0),
    socio_lungo=dict(skin=3, hair=7, shade=0, top=10, tone=9, style=7, neck=6, shoe=1), capo=dict(hair=22, shade=0, top=2, style=7, neck=7, tone=2, shoe=2, extra=4))


def caso(r, **k):
    """Un passante, con le regole di Look.Any semplificate."""
    g = r.random() < .5
    of = r.choice
    l = dict(VUOTO, sex=int(g), skin=r.randrange(8), shade=of([0, 0, 1, 1, 2, 4, 5, 6]), top=r.randrange(18), pants=r.randrange(10), shoe=of([0, 0, 1, 2, 2, 3, 4, 6]),
             hair=of([3, 4, 5, 9, 18, 19, 20, 21, 22, 25, 28, 0, 29] if g else [0, 1, 2, 5, 6, 7, 8, 11, 14, 17, 20, 22, 23, 26, 29]), style=of([0, 1, 4, 5, 6, 7, 7, 8, 14, 14, 13] if g else [0, 1, 2, 6, 6, 7, 7, 7, 8, 9, 13, 10]),
             extra=of([0, 0, 0, 1, 2, 7, 9 if g else 5, 8 if g else 4, 6]), face=0 if g else of([0, 0, 0, 1, 2, 3, 4]), nose=r.randrange(7), skull=r.randrange(5), lid=of([0, 0, 1, 2, 3, 3, 4]), size=of([0, 1, 2, 3, 3, 4, 5] if g else [0, 2, 3, 4, 5, 6, 7]), girth=of([0, 1, 2, 3, 3, 4, 5] if g else [0, 1, 3, 4, 5, 6, 7]),
             neck=of([0, 0, 0, 0, 3, 4, 6, 6, 8, 7 if g else 5]), tone=0 if r.random() < .34 else 1 + r.randrange(18), cloth=of([0, 0, 0, 0, 1, 2, 2, 3, 4]))
    if l['style'] == 2:
        l.update(shoe=2, neck=0, cloth=of([0, 0, 1, 2]), pants={0: 0, 9: 6, 6: 3}.get(l['top'], 0), hair=of([2, 7, 17, 22, 26]))
    if l['hair'] == 15 or l['style'] in (1, 10) or l['style'] == 13 and l['neck'] in (3, 7):
        l['neck'] = 0
    if l['extra'] == 5 and l['neck'] in (6, 7):
        l['extra'] = 0
    l.update(k)
    return l


def _neck(l):
    return 0 if l['hair'] == 15 else l['neck'] if l['neck'] > 0 else COLLAR[l['style']]


PICCOLI = (3, 0, 6, 3, 6, 0, 3)                                             # a lei solo i nasi piccoli (0.53)


def _cranio(l):
    return 0 if l['sex'] == 1 and l['skull'] in (2, 3) else l['skull']


_QUOTE, _LARGO, _FONDO = (.1, .5, .64, .74, .86, .97, 1.07, 1.14, 1.22), (1.06, 1.06, 1.06, .94, .72, .77, .81, .82, .76), (1, 1, 1.02, .92, .74, .82, .84, .84, .8)


def lei(P):
    """Busto femminile, la stessa piega di Puppet.Her. P: punti Unity, righe."""
    P = np.array(P, float)
    x, z = P[:, 0] * np.interp(P[:, 1], _QUOTE, _LARGO), P[:, 2] * np.interp(P[:, 1], _QUOTE, _FONDO)
    a, b = (P[:, 1] - .985) / .075, (np.abs(P[:, 0]) - .07) / .07
    z = z + np.where(P[:, 2] > .03, .042 * np.exp(-a * a - b * b), 0)
    return np.stack([x, P[:, 1], z], 1)


def kit(l):
    k, st, neck, sk, el = [], l['style'], _neck(l), _cranio(l), l['sex'] == 1
    fino = .86 if el else 1
    S_ = lambda n: k.append((n, 'spine', 1, 0, 1))
    H = lambda n: k.append((n, 'head', 1, 0, 1))
    for n in WEAR[st]:
        coda = n.startswith('Tail') or n in ('Skirt', 'DressSkirt')
        k.append((n, 'body' if coda else 'spine', 1, int(coda), 1))
    if l['hair'] != 15:
        S_('Throat')
    if COLLARS[neck]:
        k.append((COLLARS[neck], 'spine', 1, 0, 1 if neck in (2, 10) or el else {3: 1.24, 2: 1.2}.get(sk, 1)))
    if l['girth'] >= 6 and st not in (7, LONG, 11, 9):
        S_('Belly')
    if st == 8:
        for i in (0, 1):
            k += [('Stripe', f'arm{i}', i * 2 - 1, 0, 1), ('ForeStripe', f'elbow{i}', i * 2 - 1, 0, 1)]
    e = l['extra']
    if e in (3, 4, 8, 10, 12):
        S_({3: 'Bag', 4: 'Chain', 8: 'Pearls', 10: 'Backpack', 12: 'Flower'}[e])
    elif e:
        H({1: 'Glasses', 2: 'Shades', 5: 'Cigar', 6: 'Aviator', 7: 'Square', 9: 'Earrings', 11: 'Monocle'}[e])
    if l['badge']:
        S_('Chain' if BADGES[l['badge']] == 'Medal' else BADGES[l['badge']])
    H(f"Head{1 if sk in (2, 3) else 2 if sk == 4 else 0}{PICCOLI[l['nose']] if el else l['nose']}")
    if CAPS[l['hair']]:
        H(CAPS[l['hair']])
    if l['hair'] == 13:
        H('Crop')
    if l['sex'] == 0 and l['face'] and l['hair'] != 15 and not (l['face'] == 2 and neck in (4, 5, 6, 7, 8, 9)):
        H({1: 'Moustache', 2: 'Beard', 3: 'Walrus', 4: 'Pencil'}[l['face']])
    if el:
        H('Lashes')
    if el and (l['skin'] + l['top']) % 2 == 0:
        H('Cheeks')
    altro = (l['lid'] + 2) % 5 if l['nose'] and (l['top'] + l['shade'] + l['skin']) % 4 == 0 else l['lid']
    k += [(f"Lid{l['lid']}", 'head', 1, 0, 1), (f'Lid{altro}', 'head', -1, 0, 1)]
    nudo, gambe = st in (1, 10, 11, 13), st in (4, 5, DRESS)
    up = 'UpperSkin' if st == 10 else 'UpperShort' if nudo else 'UpperUnder' if st == 12 else 'Upper'
    fo = 'ForeBare' if nudo else 'ForeUnder' if st == 12 else 'ForeSuit' if st == 2 else 'ForeCuff' if st in (7, LONG, LIVERY) else 'Fore'
    for i in (0, 1):
        s = i * 2 - 1
        k += [(up, f'arm{i}', s, 0, fino), (fo, f'elbow{i}', s, 0, fino), ('ThighSkin' if gambe else 'ThighSlim' if st in (7, LONG) else 'Thigh', f'hip{i}', s, 0, fino), ('ShinSkin' if gambe else 'Shin', f'knee{i}', s, 0, fino), ('Foot', f'foot{i}', s, 0, fino)]
        if st in (7, LONG, DRESS):
            k.append(('Lap', f'hip{i}', s, 2, 1))
        if st in (4, 5):
            k.append(('LapSkirt', f'hip{i}', s, 2, 1))
        if st >= POLICE:
            k.append(('Patch', f'arm{i}', s, 0, 1))
    if l['tool']:
        k.append((TOOLS[l['tool']], 'elbow0', -1, 0, 1))
    return k


def _mix(h, k):
    return ''.join('%02X' % max(0, min(255, int(int(h[i:i + 2], 16) * k))) for i in (0, 2, 4))


def _light(h):
    return sum(int(h[i:i + 2], 16) for i in (0, 2, 4)) > 400


def tinta(k, l):
    st, neck = l['style'], _neck(l)
    top, skin = BLUE if st >= POLICE else TOPS[l['top']], SKINS[l['skin']]
    acc = lambda own: TOPS[l['tone'] - 1] if l['tone'] else own
    if k == 'Skin':
        return skin
    if k == 'Lid':
        return _mix(skin, .8)
    if k == 'Palm':
        return TOPS[l['glove'] - 1] if l['glove'] else 'E9DFC8' if st == LIVERY else skin
    if k == 'Hair':
        return SHADES[l['shade']]
    if k == 'Cloth':
        return top
    if k == 'Collar':
        if st == 2 and neck == 2 or st == 12 and neck == 5:
            return 'E9DFC8'
        if neck in (6, 7, 8, 9) or l['hair'] == KERCHIEF:
            return acc({7: '74502F', 9: 'E9DFC8'}.get(neck, '9E2B25'))
        if l['neck'] and neck in (4, 5) and l['tone']:
            return acc(top)
        return _mix(top, .86) if neck == 10 else top
    if k == 'Trim':
        return _mix(top, .7) if st in (0, 1) else acc('5A3A26' if _light(top) else _mix(top, .45) if st == 7 else '1B181D')
    if k == 'Pants':
        return BLUE if st >= POLICE else BOTTOMS[l['pants']]
    if k == 'Skirt':
        return BOTTOMS[l['pants']]
    if k == 'Shoe':
        return SHOES[l['shoe']]
    if k == 'Under':
        return '26324A' if _light(top) and st == 2 else 'E9DFC8'
    if k == 'Hat':
        h = l['hair']
        return {BADGE: BLUE, 16: 'F2EDE2', 12: 'D2A02E', 29: 'D8C28C', 10: '1E1B20'}.get(h) or (acc('9E2B25') if h == 27 else acc('5A3A26' if h == 7 else _mix('7A5A3C' if _light(top) else top, .8)))
    if k == 'Band':
        return '9E2B25' if l['hair'] == BADGE else 'C8902E' if l['hair'] in (10, 26) else '5E1F2C' if _light(top) else '9E2B25' if st == 2 else 'C8642C' if l['extra'] == 10 else '5E1F2C'
    if k == 'Apron':
        return acc('3F6B45')
    if k == 'Hi':
        return 'B9C81E' if st == TRAFFIC else 'D2701E'
    return dict(Eye='F3EDE0', Ink='17120F', GoldTrim='D8A840', Steel1='8C9094', Lens='101216', Amber='7A4A1C', Leather='74502F', Black='1B181D', Ember='D8362A', Pale='E9DFC8', Reflex='E8ECE4', Navy=BLUE, Leaf1='3F6B45', Rouge='C97B86', Petal='9E2B25').get(k, '292729')


def disegno(k, l):
    neck = _neck(l)
    if k == 'Cloth' or k == 'Collar' and neck not in (4, 6, 7, 9) and tinta('Collar', l) == tinta('Cloth', l):
        if l['style'] >= POLICE:
            return 0
        if l['cloth'] == 0 and l['style'] == 13:
            return 3
        return 0 if l['cloth'] == 4 and l['style'] not in (0, 1, 5, 10, 13) else l['cloth']
    return 1 if k == 'Pants' and l['style'] == 2 and l['cloth'] == 1 else 0


def stoffa(hexa, k=0, secondo=None):
    if not k:
        return paint(hexa)
    nome = f'X{hexa}_{secondo}_{k}'
    if nome in bpy.data.materials:
        return bpy.data.materials[nome]
    n = 64
    y, x = np.mgrid[0:n, 0:n] / n
    if k == 1:
        w = ((x * 2 % 1) < .1) * 1.
    elif k == 2:
        w = (x < .42) * .45 + (y < .42) * .45
    elif k == 4:
        w = (y < .3) * 1.
    else:
        du, dv = (x * 2 + np.where(y < .5, 0, .5)) % 1 - .5, y * 2 % 1 - .5
        w = (du * du + dv * dv < .055) * 1.
    rgb = lambda h: np.array([int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)])
    px = rgb(hexa) + (rgb(secondo) - rgb(hexa)) * w[..., None]
    im = bpy.data.images.new(nome, n, n)
    im.pixels = np.dstack([px, np.ones((n, n))]).astype(np.float32).ravel()
    im.pack()
    mt = bpy.data.materials.new(nome)
    mt.use_nodes = True
    nd, ln = mt.node_tree.nodes, mt.node_tree.links
    uv, mp, tx = nd.new('ShaderNodeUVMap'), nd.new('ShaderNodeMapping'), nd.new('ShaderNodeTexImage')
    tx.image = im
    s = {1: 5.5, 4: 12}.get(k, 6)
    mp.inputs['Scale'].default_value = (s, s, 1)
    ln.new(uv.outputs[0], mp.inputs[0]), ln.new(mp.outputs[0], tx.inputs[0]), ln.new(tx.outputs[0], nd['Principled BSDF'].inputs['Base Color'])
    nd['Principled BSDF'].inputs['Roughness'].default_value = .8
    mt.cycles.emission_sampling = 'NONE'
    return mt


OCCHI, FRONTE, SPALLA = (0, 1.496, .15), (0, 1.572, .13), .2


class Omino(Actor):
    """Stessa interfaccia di Actor, corpo nuovo. chi: nome in RUOLI oppure dizionario."""
    cade = 0

    def __init__(self, x=0, y=.14, z=0, yaw=0, pose='Stand', speed=0, phase=None, chi='io', **altro):
        l = dict(VUOTO, **(RUOLI[chi] if isinstance(chi, str) else chi))
        l.update(altro)
        self.l, self.x, self.y, self.z, self.yaw, self.pose, self.speed, self.size = l, x, y, z, yaw, pose, speed, 1
        self.phase = random.random() * 9 if phase is None else phase
        self.nod = self.turn = self.lean = self.gape = self.brow = self.hop = 0
        self.over = {}
        self.pieces = []
        src = {o.name.split('.')[0]: o for o in source('Extras').objects}
        chiaro = '34548C' if _light(BLUE if l['style'] >= POLICE else TOPS[l['top']]) else 'E9DFC8'
        secondo = TOPS[l['tone'] - 1] if l['tone'] and l['tone'] - 1 != l['top'] else chiaro
        passo = dict(body=(0, 0, 0), spine=(0, -HIP, 0), head=(0, -NECK, 0), arm=(0, -1.12, 0), elbow=(0, -ELBOW, 0), hip=(0, -HIP, 0), knee=(0, -KNEE, 0), foot=(0, -ANKLE, 0))
        self.quando = {}

        def metti(chiave, osso, off, mir=1, quando=0, largo=1):
            o = src[chiave]
            q = o.copy()
            q.data = o.data.copy()
            bpy.context.scene.collection.objects.link(q)
            if l['sex'] and osso in ('spine', 'body'):
                M_ = CI @ base(o)
                A_, Z_ = np.array(M_), np.array(M_.inverted())
                P_ = np.array([v.co for v in q.data.vertices])
                P_ = lei(P_ @ A_[:3, :3].T + A_[:3, 3]) @ Z_[:3, :3].T + Z_[:3, 3]
                q.data.vertices.foreach_set('co', P_.astype(np.float32).ravel())
                q.data.update()
            for i, mt in enumerate(q.data.materials):
                k = mt.name.split('.')[0]
                q.data.materials[i] = stoffa(tinta(k, l), disegno(k, l), secondo)
            self.pieces.append((q, osso, off @ S(mir * largo, 1, largo), base(o)))
            self.quando[q.name] = quando
        for chiave, osso, mir, quando, largo in kit(l):
            metti(chiave, osso, T(*passo[osso.rstrip('01')]), mir, quando, largo)
        metti('Pupils', 'eyes', T(-OCCHI[0], -OCCHI[1], -OCCHI[2]))
        metti('Blink', 'lids', T(0, -NECK, 0))
        self.ciglia = l['hair'] not in (0, 1, 6, 7, 10, 11, 12, 14, 15, 16, 25, 26, 27, 28, 29, 30)
        for i in (0, 1):
            s = i * 2 - 1
            if self.ciglia:
                metti('Brow', f'brow{i}', T(s * .057, -FRONTE[1], -FRONTE[2]), -s)
        self.alto, self.largo = HEIGHTS[l['size']], WIDTHS[l['girth']] * (.96 if l['sex'] else 1)
        self.cranio = {1: (.88, 1.13, .92), 3: (1.16, .95, 1.08)}.get(_cranio(l), (1, 1, 1))
        self.update(0)

    def update(self, t):
        sin, cos = m.sin, m.cos
        ph, p = self.phase + self.speed * t * 4.7, self.pose
        tt = t + self.phase
        mv = min(1, self.speed / 1.2)
        corto = .66 if self.l['style'] in (7, LONG, DRESS) else .74 if self.l['style'] in (3, 4, 5) else 1
        sw = sin(ph)
        sit = 1 if p in ('Sit', 'Drive') else 0
        bob = .06 * abs(sin(tt * 9)) if p == 'Cheer' else 0
        a, w = self.alto, self.largo
        root = T(self.x, self.y + self.hop, self.z) @ E(0, self.yaw)
        if self.cade:                                     # a gambe all'aria, attorno al bacino
            root = root @ T(0, .62, 0) @ E(-self.cade, 0, 0) @ T(0, -.62, 0)
        corpo = root @ T(0, (-.2 * sit + .02 * abs(cos(ph)) * mv + .003 * sin(tt * 2.2) + bob) * a, .05 * sit) @ S(w, a, lerp(w, 1, .25))
        run = max(0, self.speed - 1.6) * 5
        spine = corpo @ T(0, HIP, 0) @ E(3 * mv + run + (9 if p == 'Use' else 0) - 4 * sit + self.lean, -sw * 5 * mv, sw * 1.6 * mv)
        near = lerp(w, 1, .45)
        c = self.cranio
        hs = S(c[0] * near / w, c[1] / lerp(a, 1, .4), c[2] * near / lerp(w, 1, .25))
        head = spine @ T(0, NECK - HIP, 0) @ E((14 if p == 'Use' else 0) - run * .7 + sin(tt * .7) * 3 + self.nod, sin(tt * .43) * 7 + sw * 3 * mv + self.turn, 0) @ hs
        b = dict(body=corpo, spine=spine, head=head, eyes=head @ T(0, OCCHI[1] - NECK, OCCHI[2]))
        b['lids'] = head if (tt * .37) % 1 > .965 else None
        for i in (0, 1):
            s = i * 2 - 1
            q = sw * s
            b[f'brow{i}'] = head @ T(-s * .057, FRONTE[1] - NECK + self.brow * .035, FRONTE[2]) @ E(0, 0, s * -14 * min(0, self.brow) + s * 9 * max(0, self.brow))
            hip = corpo @ T(s * .112, HIP, 0) @ E(lerp(-q * (29 + run * 1.2) * mv * corto, -86, sit), 0, s * (1.5 + 7 * sit))
            b[f'hip{i}'] = hip
            b[f'knee{i}'] = hip @ T(0, KNEE - HIP, 0) @ E(lerp(max(0, cos(ph + (m.pi if s > 0 else 0))) * (48 + run * 2) * mv * corto + 3, 84, sit), 0, 0)
            b[f'foot{i}'] = b[f'knee{i}'] @ T(0, ANKLE - KNEE, 0) @ E(lerp(max(0, cos(ph + (m.pi if s > 0 else 0))) * -14 * mv + q * 10 * mv, 0, sit), 0, 0)
            up, bend, out, turn, twist = q * (24 + run * 1.6) * mv, -14 - (10 + run * 4) * mv, s * (6 + 3 * abs(sw) * mv), 0, 0
            if p == 'Use':
                up, bend = -48 - 10 * sin(tt * 2.6 + i * 1.7), -46 - 12 * sin(tt * 3.1 + i)
            elif p == 'Bar':
                up, bend = (-35 - 24 * max(0, sin(tt * .8)), -64 - 42 * max(0, sin(tt * .8))) if i else (-26, -52)
            elif p == 'Sit':
                up, bend = -34, -38
            elif p == 'Cross':
                up, bend, twist, out = (-26, -84, -s * 66, s * 9) if i else (-36, -92, -s * 66, s * 9)
            elif p == 'Deal':
                up, bend, turn = -40 - 8 * sin(tt * 3 + i * 2), -52 - 14 * max(0, sin(tt * 2.2 + i * 2.4)), -s * 10 * sin(tt * 2.2)
            elif p == 'Cheer':
                up, bend = -150 - 14 * sin(tt * 9), -22
            elif p == 'Wave' and i:
                up, bend = -150, -30 - 25 * sin(tt * 8)
            elif p == 'Shock':
                up, bend, twist, out = -112, -116, -s * 26, s * 24
            up, bend, turn, out = self.over.get(i, (up, bend, turn, out))
            arm = spine @ T(SPALLA * s, 1.12 - HIP, 0) @ E(up, turn, out)
            b[f'arm{i}'] = arm
            b[f'elbow{i}'] = arm @ T(0, ELBOW - 1.12, 0) @ E(bend, twist, 0)
        self.bones = b
        for o, bone, off, bs in self.pieces:
            q = self.quando[o.name]
            via = b[bone] is None or q == 1 and sit or q == 2 and not sit
            o.hide_render = via
            if not via:
                o.matrix_world = C @ b[bone] @ off @ CI @ bs
