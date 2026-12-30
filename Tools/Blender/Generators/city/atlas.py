"""Mappa illustrata disegnata dalla planimetria: carta grande e minimappa usano la stessa immagine."""
import json, math as m, pathlib, random, re
from PIL import Image, ImageDraw, ImageFilter, ImageFont
import plan, surfaces

S = 4            # pixel per metro
X0, Z0, X1, Z1 = -84, -70, 360, 334
Q = 2            # sovracampionamento
P = surfaces.P
SIZE = dict(Laundry=(12, 13), Garage=(14, 16), Pizzeria=(15, 18), Gym=(20, 17), Club=(20, 22), Palace=(30, 24), Market=(10, 10), Cafe=(10.5, 10), Pawn=(10.5, 10), Fashion=(10, 10), Jewel=(8, 10), Cars=(17, 12), CasinoRoyal=(34, 20), Cave=(8, 13), Police=(13, 11), Warehouse=(14, 10), Barn=(8, 8),
            House0=(10, 10), House1=(10, 10), House2=(9, 10), House3=(12, 11), House4=(11, 10), House5=(12, 12), House6=(10, 10), House7=(10, 11), House8=(9, 10), House9=(10, 10), House10=(8, 8), House11=(9, 8), House12=(8, 8), House13=(8, 8), House14=(8, 8), House15=(8, 8), GasStation=(9, 6), Container=(2.4, 6))
VENUE = ('Laundry', 'Garage', 'Pizzeria', 'Gym', 'Club', 'Palace')
SHOP = ('Market', 'Cafe', 'Pawn', 'Fashion', 'Jewel', 'Cars', 'Cave', 'Warehouse')


def draw(d):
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
    for i in range(520):
        side = r.random()
        x, z = (r.uniform(X0, X1), r.choice((r.uniform(Z0, z0 - 1), r.uniform(z1 + 1, Z1)))) if side < .5 else (r.choice((r.uniform(X0, x0 - 1), r.uniform(x1 + 1, X1))), r.uniform(Z0, Z1))
        s = r.uniform(4, 9)
        a, b, c = px(x - s, z - s * .5), px(x, z + s * .8), px(x + s, z - s * .5)
        g.polygon([a, b, c], fill='#7E8C80'); g.polygon([b, c, px(x + s * .1, z - s * .5)], fill='#66756C')
        g.polygon([b, px(x - s * .28, z + s * .42), px(x, z + s * .3), px(x + s * .28, z + s * .42)], fill='#EEF1EC')
    # campi
    for a, c, b, e, col, row in ((78, -48, 118, 6, '#D8C67C', '#CBB768'), (124, -48, 160, 6, '#A8855E', '#7C9A58'), (166, -48, 206, 6, '#D8C67C', '#CBB768'), (80, 242, 126, 300, '#A8855E', '#7C9A58'), (132, 242, 170, 300, '#D8C67C', '#CBB768'), (176, 242, 206, 300, '#CFC27E', '#C2B26A'), (-60, 118, -14, 160, '#D8C67C', '#CBB768'), (-8, 118, 32, 160, '#A8855E', '#7C9A58')):
        rect(a, c, b, e, col, 3)
        for i in range(int((e - c) / 4)):
            rect(a + 2, c + 1.6 + i * 4, b - 2, c + 2.9 + i * 4, row, .5)
    g.polygon([px(*q) for q in plan.lake(6)], fill='#E3D3A0')
    g.polygon([px(*q) for q in plan.SHORE], fill='#5FB0C4')
    g.polygon([px(*q) for q in plan.lake(-7)], fill='#4B9DB6'); g.polygon([px(*q) for q in plan.lake(-20)], fill='#418FAB')
    for i in range(34):
        x, z = r.uniform(110, 272), r.uniform(66, 186)
        if (x - 176) ** 2 + (z - 128) ** 2 > 400:
            a = px(x, z); g.arc([a[0], a[1], a[0] + 5 * k, a[1] + 2 * k], 200, 340, fill='#7CC3D3', width=k // 2)
    # strade: bordo scuro, asfalto chiaro
    a, c, b, e = plan.RING
    segs = [((plan.XL, plan.ZS), (plan.XR, plan.ZS)), ((plan.XL, plan.ZM), (236, plan.ZM)), ((plan.XL, plan.ZN), (plan.XR, plan.ZN)), ((plan.XL, plan.ZS), (plan.XL, plan.ZN)), ((0, plan.ZM), (0, plan.ZN)), ((plan.XR, plan.ZS), (plan.XR, 230)), ((44, 230), (236, 230)), ((316, 22), (316, 230))]
    for T in plan.TOWNS.values():
        (p, q, s), (u, v) = T['x'], T['z']
        segs += [((p, u), (s, u)), ((p, v), (s, v)), ((p, u), (p, v)), ((q, u), (q, v)), ((s, u), (s, v))]
    for a, c, b, e in plan.PADS:
        rect(a, c, b, e, '#D9D2C0', 2.4)
    for a, c, b, e in ((-35.5, 44.5, -8.5, 57.5), (-25.5, -11, -14, 3.2), (14, -11, 25.5, 3.2)):
        rect(a, c, b, e, '#93B873', 1.5)
    for w, col in ((11, '#8D8676'), (8.6, '#FFF6DF')):
        for (a, c), (b, e) in segs:
            rect(min(a, b) - w / 2, min(c, e) - w / 2, max(a, b) + w / 2, max(c, e) + w / 2, col, 1.4)
    for (a, c), (b, e) in segs:
        n = int(max(abs(b - a), abs(e - c)) / 5)
        for i in range(1, n):
            t = i / n
            x, z = a + (b - a) * t, c + (e - c) * t
            rect(x - (1.1 if a != b else .18), z - (1.1 if c != e else .18), x + (1.1 if a != b else .18), z + (1.1 if c != e else .18), '#E2BE6A')
    rect(-3.3, -25.5, 3.3, 17.5, '#EFE4C8')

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
