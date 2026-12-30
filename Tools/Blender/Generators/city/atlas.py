"""Mappa illustrata disegnata dalla planimetria: carta grande e minimappa usano la stessa immagine."""
import json, math as m, pathlib, random, re
from PIL import Image, ImageDraw, ImageFilter, ImageFont
import numpy as np
import plan, surfaces, terrain

S = 5            # pixel per metro
X0, Z0, X1, Z1 = -84, -70, 366, 122
Q = 2            # sovracampionamento
P = surfaces.P
SIZE = dict(Laundry=(12, 13), Garage=(14, 16), Pizzeria=(15, 18), Gym=(20, 17), Club=(20, 22), Palace=(30, 24), Market=(10, 10), Cafe=(10.5, 10), Pawn=(10.5, 10), Fashion=(10, 10), Jewel=(8, 10), Cars=(17, 12), CasinoRoyal=(34, 20), Cave=(8, 13), Police=(13, 11), Warehouse=(14, 10), Barn=(8, 8),
            House0=(10, 10), House1=(10, 10), House2=(9, 10), House3=(12, 11), House4=(11, 10), House5=(12, 12), House6=(10, 10), House7=(10, 11), House8=(9, 10), House9=(10, 10), House10=(8, 8), House11=(9, 8), Osteria=(8, 8), Lotto=(8, 8), Robi=(8, 8), Farmacia=(8, 8), Barber=(9, 9), House12=(8, 8), House13=(8, 8), House14=(8, 8), House15=(8, 8), GasStation=(9, 6), Container=(2.4, 6))
VENUE = ('Laundry', 'Garage', 'Pizzeria', 'Gym', 'Club', 'Palace')
SHOP = ('Market', 'Cafe', 'Pawn', 'Fashion', 'Jewel', 'Cars', 'Cave', 'Warehouse', 'Osteria', 'Lotto', 'Robi', 'Farmacia', 'Barber')


def draw(d):
    hills = np.array([[terrain.hill(terrain.EAST + i * 1.5, -54 + j * 1.5) for j in range(int(160 / 1.5))] for i in range(int((350 - terrain.EAST) / 1.5))])
    W, H = (X1 - X0) * S * Q, (Z1 - Z0) * S * Q
    k = S * Q
    px = lambda x, z: ((x - X0) * k, H - (z - Z0) * k)
    r = random.Random(2)
    im = Image.new('RGB', (W, H), '#4F6B53')
    g = ImageDraw.Draw(im)
    rect = lambda a, c, b, e, col, rad=0: g.rounded_rectangle([px(a, e)[0], px(a, e)[1], px(b, c)[0], px(b, c)[1]], rad * k, fill=col)
    # montagne: fasce frastagliate verso il bordo
    x0, z0, x1, z1 = __import__('props').BOUND
    rect(x0, z0, x1, z1, '#A9C08A', 14)
    for i in range(330):
        side = r.random()
        x, z = (r.uniform(X0, X1), r.choice((r.uniform(Z0, z0 - 1), r.uniform(z1 + 1, Z1)))) if side < .5 else (r.choice((r.uniform(X0, x0 - 1), r.uniform(x1 + 1, X1))), r.uniform(Z0, Z1))
        s = r.uniform(4, 9)
        a, b, c = px(x - s, z - s * .5), px(x, z + s * .8), px(x + s, z - s * .5)
        g.polygon([a, b, c], fill='#7E8C80'); g.polygon([b, c, px(x + s * .1, z - s * .5)], fill='#66756C')
        g.polygon([b, px(x - s * .28, z + s * .42), px(x, z + s * .3), px(x + s * .28, z + s * .42)], fill='#EEF1EC')
    poly = lambda q, col: g.polygon([px(x, z) for x, z in q.exterior.coords], fill=col)
    T = terrain
    # collina: curve di livello
    for y, col in ((5.6, '#9DBB7D'), (8, '#A9C487'), (10.5, '#B5CD92'), (13, '#C1D69E'), (16, '#CFE0AE')):
        for i in range(int((350 - T.EAST) / 1.5)):
            for j in range(int(160 / 1.5)):
                x, z = T.EAST + i * 1.5, -54 + j * 1.5
                if hills[i, j] > y:
                    rect(x - .8, z - .8, x + .8, z + .8, col)
    for p, kind, y in T.PADS:
        poly(p, '#D9D2C0' if kind or y else '#C9BFA9')
    for q in T.GREEN:
        poly(q, '#93B873')
    poly(T.WATER.buffer(1.2), '#8D8676'); poly(T.WATER, '#5FB0C4')
    for b, col in ((4, '#4B9DB6'), (10, '#418FAB')):
        for q in T.parts(T.WATER.buffer(-b)):
            poly(q, col)
    poly(T.MOLE, '#C9BFA9')
    for i in range(46):
        a = (r.uniform(64, 126), r.uniform(-52, 44))
        if T.WATER.buffer(-4).contains(T.Point(a)):
            a = px(*a); g.arc([a[0], a[1], a[0] + 5 * k, a[1] + 2 * k], 200, 340, fill='#8CCEDC', width=k // 2)
    for i in range(7):
        g.line([px(T.FALL - 3 + i, -56 - i % 2), px(T.FALL - 3 + i, -72)], fill='#F2FAFB', width=k)
    # strade: bordo scuro, asfalto chiaro, mezzeria
    def way(c, w, col):
        c = [px(x, z) for x, z in c]
        g.line(c, fill=col, width=int(w * k), joint='curve')
        for a in (c[0], c[-1]):
            s = w * k / 2; g.ellipse([a[0] - s, a[1] - s, a[0] + s, a[1] + s], fill=col)
    # sentieri della collina
    for c, w in ((T.LANE, 4.4), (T.FOOT, 2.2)):
        way(c, w + 1.2, '#8D8676'); way(c, w, '#F1E3C2')
    for w, col in ((11, '#8D8676'), (8.6, '#FFF6DF')):
        for n, L in T.line.items():
            way(list(L.segmentize(2).coords), w, col)
    for L in T.line.values():
        for i in range(int(L.length / 5)):
            a, b = L.interpolate(i * 5 + 1.4), L.interpolate(i * 5 + 3.6)
            g.line([px(a.x, a.y), px(b.x, b.y)], fill='#E2BE6A', width=int(.4 * k))
    rect(-3.3, -25.5, 3.3, 17.5, '#EFE4C8')
    # muri fra parte alta e bassa, scalinate
    for lot, y, at, oth in T.LOTS:
        if y > oth:
            x0, _, x1, _ = lot.bounds
            rect(x0, at - .5, x1, at + .5, '#7A7263')
            for i in range(int((x1 - x0) / 2)):
                rect(x0 + i * 2, at - 1.4, x0 + i * 2 + .5, at, '#7A7263')
    for q, a, b, h in T.STAIRS.values():
        x0, z0, x1, z1 = q.bounds
        for i in range(int((z1 - z0) / .9)):
            rect(x0, z0 + i * .9, x1, z0 + i * .9 + .5, '#FFF6DF' if i % 2 else '#A99E88')
    # ponte rosso e roccia sopra la galleria
    for z in (15.6, 28.4):
        rect(71, z - .9, 140, z + .9, '#C8443A', .8)
    rect(74, 48, 128, 118, '#8C9A80', 4)
    for i in range(70):
        x, z, s = r.uniform(77, 125), r.uniform(50, 112), r.uniform(3, 6)
        a, b, c = px(x - s, z - s * .5), px(x, z + s * .8), px(x + s, z - s * .5)
        g.polygon([a, b, c], fill='#8F9C8E'); g.polygon([b, c, px(x + s * .1, z - s * .5)], fill='#73817A')
    for i in range(9):
        rect(77 + i * 5.6, 63.4, 80 + i * 5.6, 64.1, '#FFF6DF', .3); rect(77 + i * 5.6, 67.9, 80 + i * 5.6, 68.6, '#FFF6DF', .3)

    def slab(i, w, dd, grow=0, off=(0, 0)):
        q = m.radians(i['r']); co, si = m.cos(q), m.sin(q)
        return [px(i['x'] + off[0] + x * co + z * si, i['z'] + off[1] - x * si + z * co) for x, z in ((-w / 2 - grow, -grow), (w / 2 + grow, -grow), (w / 2 + grow, dd + grow), (-w / 2 - grow, dd + grow))]
    # ombre, poi tetti
    sh = Image.new('L', (W, H), 0); q = ImageDraw.Draw(sh)
    for i in d['items']:
        if i['m'] in SIZE:
            q.polygon(slab(i, *SIZE[i['m']], .4, (1.6, -1.6)), fill=120)
        elif i['m'].startswith(('Tree', 'Pine', 'Cypress')):
            a = px(i['x'] + 1, i['z'] - 1); s = 2.1 * k * i['s']; q.ellipse([a[0] - s, a[1] - s, a[0] + s, a[1] + s], fill=100)
    sh = sh.filter(ImageFilter.GaussianBlur(k * .5)); im.paste(Image.new('RGB', (W, H), '#2B3340'), (0, 0), sh); g = ImageDraw.Draw(im)
    roofs = ['#C98B6B', '#B97A62', '#D3A07A', '#A98C78', '#C4A183']
    for n, i in enumerate(d['items']):
        nme = i['m']
        if nme in SIZE:
            w, dd = SIZE[nme]
            col = '#F2B544' if nme in VENUE else '#E07A5F' if nme in SHOP else '#8E5BB5' if nme == 'CasinoRoyal' else '#5B86C4' if nme == 'Police' else roofs[n % 5]
            g.polygon(slab(i, w, dd, .35), fill='#5A4A4A'); g.polygon(slab(i, w, dd), fill=col)
            s = slab(i, w, dd); mid = lambda a, b: ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
            c = tuple(max(0, int(int(col[j:j + 2], 16) * .86)) for j in (1, 3, 5))
            g.polygon([mid(s[0], s[1]), s[1], s[2], mid(s[2], s[3])], fill=c)
        elif nme == 'Hill':
            for t, col in ((12, '#8FAE74'), (8, '#9CBB80'), (4, '#ABC98E')):
                a = px(i['x'], i['z']); s = t * k * i['s']; g.ellipse([a[0] - s, a[1] - s, a[0] + s, a[1] + s], fill=col)
        elif nme in ('Fountain', 'BellTower', 'Windmill', 'FerrisWheel', 'Lighthouse', 'Crane'):
            a = px(i['x'], i['z']); s = dict(Fountain=2.6, BellTower=3, Windmill=4, FerrisWheel=6, Lighthouse=8, Crane=3.4)[nme] * k
            if nme == 'Lighthouse':
                g.ellipse([a[0] - s * 1.3, a[1] - s, a[0] + s * 1.3, a[1] + s], fill='#E3D3A0'); g.ellipse([a[0] - s, a[1] - s * .75, a[0] + s, a[1] + s * .75], fill='#93B873'); s *= .35
            g.ellipse([a[0] - s, a[1] - s, a[0] + s, a[1] + s], fill='#5A4A4A'); s *= .8
            g.ellipse([a[0] - s, a[1] - s, a[0] + s, a[1] + s], fill=dict(Fountain='#6FC0D2', BellTower='#E9DCC0', Windmill='#F4EEE0', FerrisWheel='#EF9FB5', Lighthouse='#E4574B', Crane='#F0C040')[nme])
        elif nme == 'Pier':
            g.polygon(slab(i, 3, 10), fill='#A57C52')
    for i in d['items']:
        if i['m'].startswith(('Tree', 'Pine', 'Cypress')):
            a = px(i['x'], i['z']); s = (1.7 if i['m'][0] == 'T' else 1.3) * k * i['s']
            g.ellipse([a[0] - s, a[1] - s, a[0] + s, a[1] + s], fill='#5E8F5C' if i['m'][0] == 'T' else '#47755A'); g.ellipse([a[0] - s * .6, a[1] - s * .75, a[0] + s * .35, a[1] + s * .2], fill='#7BAA6C' if i['m'][0] == 'T' else '#5D8C68')
    im = im.resize((W // Q, H // Q), Image.LANCZOS)
    f = surfaces.OUT / 'Map.png'
    im.save(f, optimize=True)
    t = (P / 'Assets/TutorialInfo/Icons/URP.png.meta').read_text()
    t = re.sub(r'guid: \w+', 'guid: ' + surfaces.guid('Map.png'), t).replace('isReadable: 0', 'isReadable: 1').replace('nPOTScale: 1', 'nPOTScale: 0').replace('filterMode: 0', 'filterMode: 1')
    f.with_name('Map.png.meta').write_text(re.sub(r'textureCompression: \d', 'textureCompression: 0', re.sub(r'maxTextureSize: \d+', 'maxTextureSize: 4096', t)))
    return im.size
