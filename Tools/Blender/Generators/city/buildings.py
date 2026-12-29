"""Edifici: fronte su z=0 verso -z, profondita' verso +z."""
import math as m, random
from kit import Mesh, rounded, arch, TAU

FLOOR = 3.3


def wall(M, w, h, holes, mat, t=.32, solid=False):
    """Muro lungo x centrato, spessore verso +z, con aperture (cx, y0, larghezza, altezza, arco)."""
    x = -w / 2
    for cx, y0, hw, hh, ar in sorted(holes):
        a, b = cx - hw / 2, cx + hw / 2
        if a - x > .001:
            M.box(((x + a) / 2, h / 2, t / 2), (a - x, h, t), mat, solid=solid)
        if y0 > .02:
            M.box((cx, y0 / 2, t / 2), (hw, y0, t), mat, solid=solid)
        top = y0 + hh
        if h - top > .001:
            M.box((cx, (h + top) / 2, t / 2), (hw, h - top, t), mat, solid=solid)
        if ar:
            r = min(ar, hh * .6)
            for s in (-1, 1):
                pts = [(cx + s * hw / 2, top), (cx + s * hw / 2, top - r)]
                pts += [(cx + s * hw / 2 * m.cos(i * m.pi / 12), top - r + r * m.sin(i * m.pi / 12)) for i in range(1, 7)]
                M.prism(pts, 0, t, mat, 'z')
        x = b
    if w / 2 - x > .001:
        M.box(((x + w / 2) / 2, h / 2, t / 2), (w / 2 - x, h, t), mat, solid=solid)


def window(M, cx, y0, w, h, frame, pane='Glass', trim='Stone', ar=0, shutters=None, box=None, rng=random):
    z = .16
    if ar:
        M.prism(arch(cx, y0, w, h, 10, ar), z + .02, z + .05, pane, 'z')
    else:
        M.box((cx, y0 + h / 2, z + .035), (w, h, .03), pane)
    for s in (-1, 1):
        M.box((cx + s * (w / 2 - .035), y0 + (h - ar) / 2, z), (.07, h - ar, .09), frame)
    M.box((cx, y0 + h / 2 - (.12 if ar else 0), z), (.05, h - (ar * .3), .07), frame)
    for q in (.035, h * .62 if not ar else h - ar):
        M.box((cx, y0 + q, z), (w, .06, .08), frame)
    if ar:
        n = 10
        pts = [(cx + (w / 2 + .06) * m.cos(i * m.pi / n), y0 + h - ar + (ar + .06) * m.sin(i * m.pi / n), -.03) for i in range(n + 1)]
        for a, b in zip(pts, pts[1:]):
            M.cyl(a, b, .075, trim, n=6)
        M.box((cx, y0 + h + .07, -.05), (.2, .3, .16), trim, .03)
    else:
        M.box((cx, y0 + h - .035, z), (w, .07, .09), frame)
        M.box((cx, y0 + h + .1, -.03), (w + .3, .18, .14), trim, .025)
        M.box((cx, y0 + h + .21, -.06), (w + .42, .06, .22), trim, .02)
    M.box((cx, y0 - .06, -.08), (w + .26, .1, .3), trim, .03)
    if shutters:
        for s in (-1, 1):
            hh = h - ar * .55
            x = cx + s * (w / 2 + w * .25 + .02)
            M.box((x, y0 + hh / 2, -.035), (w * .5, hh, .05), shutters, .012)
            for i in range(int(hh / .13)):
                M.box((x, y0 + .09 + i * .13, -.068), (w * .4, .035, .025), shutters, tilt=(24, 0))
    if box:
        M.box((cx, y0 + .1, -.26), (w * .92, .2, .22), 'WoodDark', .02)
        for i in range(6):
            M.ball((cx + (i - 2.5) * w * .15, y0 + .25 + rng.random() * .05, -.27), .11, rng.choice(['Leaf0', 'Leaf1', 'Pink', 'Red', 'Yellow']), 7, 5, .3, i)


def balcony(M, cx, y, w, rail='Iron', d=.95):
    M.box((cx, y - .09, -d / 2), (w, .16, d), 'Stone', .04)
    for s in (-1, 1):
        # mensola curva
        M.prism([(0, y - .17), (-d * .8, y - .17), (-d * .55, y - .27), (-.12, y - .5), (0, y - .7)], cx + s * w * .34 - .07, cx + s * w * .34 + .07, 'Stone', 'x')
    r = [(cx - w / 2 + .05, 0), (cx - w / 2 + .05, -d + .06), (cx + w / 2 - .05, -d + .06), (cx + w / 2 - .05, 0)]
    for h in (.12, .98):
        M.tube([(a, y + h, b) for a, b in r], .022, rail, 6)
    for (a, b), (c, e) in zip(r, r[1:]):
        n = max(2, int(m.hypot(c - a, e - b) / .16))
        for i in range(n):
            t = i / n
            M.cyl((a + (c - a) * t, y, b + (e - b) * t), (a + (c - a) * t, y + .98, b + (e - b) * t), .011, rail, n=5, caps=False)


def awning(M, cx, y, w, a, b, d=1.25):
    """Tenda bombata a strisce con mantovana smerlata."""
    n = max(4, round(w / .32))
    for i in range(n):
        x0, x1 = cx - w / 2 + i * w / n, cx - w / 2 + (i + 1) * w / n
        mt = a if i % 2 else b
        prof = [(0, y), (-d * .35, y - .06), (-d * .72, y - .24), (-d, y - .56), (-d, y - .6), (-d * .7, y - .28), (-d * .33, y - .1), (0, y - .05)]
        M.prism(prof, x0, x1, mt, 'x', smooth=False)
        xm = (x0 + x1) / 2
        r = (x1 - x0) / 2
        M.prism([(x1, y - .54), (x1, y - .7)] + [(xm + r * m.cos(k * m.pi / 6), y - .7 - r * .7 * m.sin(k * m.pi / 6)) for k in range(1, 6)] + [(x0, y - .7), (x0, y - .54)], -d - .015, -d + .015, mt, 'z')
    for s in (-1, 1):
        M.cyl((cx + s * w / 2, y - .56, -d), (cx + s * w / 2, y - .62, 0), .016, 'Iron', n=6)


def cornice(M, w, d, y, mat, big=1.):
    for h, e, t in ((0, .1, .14), (.14, .2, .1), (.24, .34, .12)):
        M.box((0, y + (h + t / 2) * big, d / 2), (w + 2 * e * big, t * big, d + 2 * e * big), mat, .025)
    n = int(w / .55)
    for i in range(n):
        x = -w / 2 + (i + .5) * w / n
        M.box((x, y + .06 * big, -.16 * big), (.14, .2 * big, .22 * big), mat, .02)


def door(M, cx, w, h, mat, trim='Stone', steps=2):
    M.box((cx, h / 2, .15), (w, h, .1), mat, .015)
    for i in range(2):
        for s in (-1, 1):
            M.box((cx + s * w * .23, h * (.27 + .4 * i), .09), (w * .34, h * .3, .05), mat, .02)
    M.ball((cx + w * .38, h * .47, .05), .045, 'Gold', 10, 6)
    for s in (-1, 1):
        M.box((cx + s * (w / 2 + .11), h / 2, -.05), (.2, h, .16), trim, .025)
    M.box((cx, h + .13, -.08), (w + .6, .26, .26), trim, .04)
    M.box((cx, h + .3, -.12), (w + .8, .09, .4), trim, .03)
    for i in range(steps):
        M.box((cx, .06 - i * .07, -.25 - i * .27), (w + .5, .12, .4), 'Stone', .03)


def rooftop(M, w, d, y, rng, clutter=True):
    """Terrazza con parapetto e impianti."""
    M.box((0, y + .02, d / 2), (w - .1, .08, d - .1), 'Tar')
    for s in (-1, 1):
        M.box((s * (w / 2 - .12), y + .4, d / 2), (.24, .8, d), 'Stone', .04)
    for z in (.12, d - .12):
        M.box((0, y + .4, z), (w, .8, .24), 'Stone', .04)
    if not clutter:
        return
    x = rng.uniform(-.2, .2) * w
    M.box((x, y + 1.15, d * .68), (2.4, 2.2, 2.2), 'Stone', .05)
    M.box((x, y + 2.3, d * .68), (2.7, .14, 2.5), 'Tar', .04)
    M.box((x, y + 1, d * .68 - 1.12), (.9, 1.9, .06), 'Rust', .02)
    for i in range(rng.randint(1, 3)):
        a, b = rng.uniform(-.4, .4) * w, rng.uniform(.18, .42) * d
        M.box((a, y + .5, b), (1.05, .8, .8), 'Steel', .06)
        M.cyl((a, y + .9, b), (a, y + .95, b), .33, 'Iron', n=16)
        for k in range(5):
            M.box((a - .4 + k * .2, y + .5, b - .41), (.1, .55, .02), 'Iron')
    if rng.random() < .6:
        a, b = w * .3 * rng.choice([-1, 1]), d * .78
        for i in range(4):
            c = (a + .7 * (-1) ** (i // 2), b + .7 * (-1) ** (i % 2))
            M.cyl((c[0], y, c[1]), (a + (c[0] - a) * .8, y + 1.7, b + (c[1] - b) * .8), .06, 'Iron', n=6)
        M.lathe((a, y + 1.7, b), [(.95, 0), (1, .1), (1, 1.7), (1.08, 1.72), (.1, 2.5)], 'WoodDark', 18)
        for h in (.3, .9, 1.5):
            M.lathe((a, y + 1.7 + h, b), [(1.02, 0), (1.02, .05)], 'Iron', 18)
    a = rng.uniform(-.35, .35) * w
    M.cyl((a, y, d * .5), (a, y + 2.6, d * .5), .025, 'Steel', n=6)
    for k in range(4):
        M.cyl((a - .5 + k * .08, y + 1.7 + k * .26, d * .5), (a + .5 - k * .08, y + 1.7 + k * .26, d * .5), .012, 'Steel', n=5)


def pitched(M, w, d, y, rise, mat, wallmat, over=.45, hip=False):
    """Falde con sporto, travetti e comignolo."""
    a, b = w / 2 + over, d / 2 + over
    c = d / 2
    drop = rise * over / (d / 2)
    r = w / 2 - d / 2 * .75 if hip else a
    r = max(r, .3)
    for s in (-1, 1):
        n = 8
        # falda leggermente concava, piu' morbida di un piano
        top, bot = [], []
        for i in range(n + 1):
            t = i / n
            z = c + s * b * (1 - t)
            h = y - drop + (rise + drop) * (t ** 1.12)
            hw = a + (r - a) * t if hip else a
            top.append([(-hw + 2 * hw * k / 10, h + .13, z) for k in range(11)])
            bot.append([(-hw + 2 * hw * k / 10, h, z) for k in range(11)])
        uvs = [[(p[0], (b * (1 - 0)) - abs(p[2] - c)) for p in row] for row in top]
        v = [p for g in (top, bot) for row in g for p in row]
        k = (n + 1) * 11
        f, u = [], []
        for j in range(n):
            for i in range(10):
                q = (j * 11 + i, j * 11 + i + 1, (j + 1) * 11 + i + 1, (j + 1) * 11 + i)
                f.append(q)
                u.append([(v[x][0], 1.15 * (b - abs(v[x][2] - c))) for x in q])
                f.append(tuple(reversed([x + k for x in q])))
                u.append([(v[x][0], v[x][2]) for x in reversed(q)])
        edge = [i for i in range(11)] + [(j + 1) * 11 + 10 for j in range(n)] + [n * 11 + 9 - i for i in range(10)] + [(n - 1 - j) * 11 for j in range(n - 1)]
        for p, q in zip(edge, edge[1:] + edge[:1]):
            f.append((q, p, p + k, q + k))
            u.append([(v[x][0] + v[x][2], v[x][1]) for x in (q, p, p + k, q + k)])
        M.add(v, f, mat, False, uvs=u)
        M.cyl((-a, y - drop + .02, c + s * (b + .05)), (a, y - drop + .02, c + s * (b + .05)), .075, 'Rust', n=8)
    M.cyl((-r, y + rise + .13, c), (r, y + rise + .13, c), .12, mat, n=8)
    if hip:
        for s in (-1, 1):
            M.add([(s * a, y - drop + .13, c - b), (s * a, y - drop + .13, c + b), (s * r, y + rise + .13, c), (s * a, y - drop, c - b), (s * a, y - drop, c + b), (s * r, y + rise, c)],
                  [(0, 1, 2), (5, 4, 3), (0, 3, 4, 1), (1, 4, 5, 2), (2, 5, 3, 0)], mat,
                  uvs=[[(c - b, 0), (c + b, 0), (c, 1.2 * b)], [(0, 0), (0, 0), (0, 0)]] + [[(0, 0)] * 4] * 3)
    else:
        for s in (-1, 1):
            M.prism([(0, y), (d, y), (c, y + rise)], s * (w / 2) - .16, s * (w / 2) + .16 * 0, wallmat, 'x')
            M.lathe((s * (w / 2 + .01), y + rise * .45, c), [(.001, 0), (.001, .001)], 'Iron', 6)
    x = w * .27
    M.box((x, y + rise * .9, c + d * .16), (.75, rise * 1.1 + .4, .6), 'Brick', .02)
    M.box((x, y + rise * 1.48 + .2, c + d * .16), (.9, .12, .75), 'Stone', .03)
    for s in (-1, 1):
        M.cyl((x + s * .18, y + rise * 1.48 + .2, c + d * .16), (x + s * .18, y + rise * 1.48 + .6, c + d * .16), .11, 'RoofTile', r2=.09, n=10)


def mansard(M, w, d, y, wallmat, frame, rng):
    prof = [(0, 0), (.1, .5), (.28, 1.1), (.55, 1.8), (.95, 2.45), (1.1, 2.6)]
    M.loft([[(x * (1 - 2 * e / w), y + h, d / 2 + (z - d / 2) * (1 - 2 * e / d)) for x, z in rounded(-w / 2 - .1, -.1, w / 2 + .1, d + .1, .3, 3)] for e, h in prof], 'RoofSlate')
    M.box((0, y + 2.62, d / 2), (w - 1.9, .12, d - 1.9), 'Tar', .03)
    n = max(2, int(w / 3))
    for i in range(n):
        x = -w / 2 + (i + .5) * w / n
        M.box((x, y + 1.05, .42), (1.15, 1.7, 1), wallmat, .03)
        M.prism(arch(x, y + 1.7, 1.45, .62, 8, .42), -.2, .95, 'RoofSlate', 'z')
        M.prism(arch(x, y + .35, .8, 1.25, 8, .3), -.12, -.06, 'Window' if rng.random() < .4 else 'Glass', 'z')
        M.box((x, y + .95, -.14), (.05, 1.2, .05), frame)
        M.box((x, y + 1, -.14), (.8, .05, .05), frame)
    for s in (-1, 1):
        M.box((s * w * .36, y + 3, d * .55), (.6, 1.5, 1.3), 'Brick', .03)
        for k in range(3):
            M.cyl((s * w * .36, y + 3.7, d * .55 + (k - 1) * .36), (s * w * .36, y + 4.15, d * .55 + (k - 1) * .36), .1, 'RoofTile', n=8)


def pipe(M, x, h, z=-.07):
    M.cyl((x, .1, z), (x, h, z), .055, 'Rust', n=8)
    for i in range(int(h / 1.7)):
        M.cyl((x, .6 + i * 1.7, z), (x, .68 + i * 1.7, z), .075, 'Iron', n=8)
    M.lathe((x, h - .05, z), [(.055, 0), (.16, .22), (.16, .3)], 'Rust', 8)


def upper(M, w, d, floors, base, st, rng, sides):
    """Piani superiori con volumi, finestre incassate e tetto."""
    wm, tr, fr = st['wall'], st.get('trim', 'Stone'), st['frame']
    y = base
    ar = st.get('arch', 0)
    h = floors * FLOOR
    n = max(1, round(w / 2.7))
    if n % 2 == 0 and st.get('bay'):
        n -= 1
    for side, (sw, off, yaw) in {'F': (w, (0, 0), 0), 'B': (w, (0, d), 180), 'L': (d - .64, (-w / 2, d / 2), 90), 'R': (d - .64, (w / 2, d / 2), -90)}.items():
        k = n if side in 'FB' else max(1, round(sw / 3.4))
        with M.at(off[0], y, off[1], yaw):
            if side in 'LR' and side not in sides:
                M.box((0, h / 2, .16), (sw, h, .32), wm)
                if side == 'L' and rng.random() < .6:
                    # murale scolorito
                    M.box((0, h * .55, -.006), (sw * .7, h * .45, .02), rng.choice(['Teal', 'Orange', 'Cream']))
                    M.text(rng.choice(['BIRRA\nNERA', 'GAZZOSA\n1961', 'SAPONE\nLUNA', 'CINEMA\nMODERNO']), (0, h * .55, -.03), .95, 'White', .02)
                continue
            for f in range(floors):
                holes = []
                for i in range(k):
                    cx = -sw / 2 + (i + .5) * sw / k
                    bay = side == 'F' and st.get('bay') and i == k // 2
                    if bay:
                        continue
                    tall = side == 'F' and st.get('balcony') and (i + f) % 2 == 0
                    holes.append((cx, .12 if tall else .85, 1.15, 2.3 if tall else 1.6, ar))
                with M.at(0, f * FLOOR, 0):
                    wall(M, sw, FLOOR, holes, wm)
                    for cx, y0, hw, hh, a in holes:
                        pane = 'Window' if rng.random() < .34 else 'Glass'
                        window(M, cx, y0, hw, hh, fr, pane, tr, a, st.get('shutters') if y0 > .5 else None, y0 > .5 and side == 'F' and rng.random() < .3, rng)
                        if y0 < .5:
                            balcony(M, cx, .1, 2, d=.9)
                        elif rng.random() < .12:
                            M.box((cx, y0 - .32, -.32), (.8, .5, .45), 'Steel', .05)
                            M.cyl((cx, y0 - .32, -.55), (cx, y0 - .32, -.56), .18, 'Iron', n=14)
                if f:
                    M.box((0, f * FLOOR, -.03), (sw, .16, .14), tr, .03)
    M.box((0, y + h / 2, d / 2), (w - .6, h - .1, d - .6), 'Black')
    if st.get('bay'):
        # bovindo curvo
        r = 1.35
        half = [(-r * m.cos(i * m.pi / 10), -.95 * m.sin(i * m.pi / 10)) for i in range(11)]
        M.prism(half, y + .1, y + h - .15, wm)
        for f in range(floors):
            for q in (.1, .8, 2.75):
                M.prism([(a * 1.06, b * 1.08 - .01) for a, b in half], y + f * FLOOR + q, y + f * FLOOR + q + .12, tr)
            for i in range(2, 9, 2):
                a = (i) * m.pi / 10
                px, pz = -r * m.cos(a), -.95 * m.sin(a)
                yaw = m.degrees(m.atan2(-px / r, .95 * -pz / .95 / .95)) if False else -m.degrees(m.atan2(px / r ** 2, -pz / .95 ** 2))
                with M.at(px, y + f * FLOOR + .9, pz, yaw):
                    M.box((0, .92, -.015), (.62, 1.8, .06), fr, .015)
                    M.box((0, .92, -.045), (.5, 1.66, .02), 'Window' if (f + i) % 5 == 0 else 'Glass')
                    M.box((0, .92, -.06), (.5, .045, .02), fr)
        M.loft([[(p * a, y + h - .15 + b, q * a) for p, q in half] for a, b in ((1.1, 0), (1.12, .12), (.7, .55), (.1, .8))], 'RoofSlate')
        M.loft([[(p * a, y + .1 - b, q * a) for p, q in half] for a, b in ((1, 0), (.8, .3), (.2, .7))], tr)
    for s in (-1, 1):
        if st.get('quoins'):
            for i in range(int(h / .5)):
                M.box((s * (w / 2 - (.2 if i % 2 else .28)), y + .25 + i * .5, -.02), (.4 if i % 2 else .56, .44, .1), tr, .025)
        elif s < 0:
            with M.at(0, y - .5, 0):
                pipe(M, -w / 2 + .22, h + .5)
    y += h
    roof = st['roof']
    if roof == 'flat':
        cornice(M, w, d, y, tr)
        rooftop(M, w, d, y + .3, rng)
    elif roof == 'curve':
        cornice(M, w, d, y, tr)
        rooftop(M, w, d, y + .3, rng, False)
        pts = [(w / 2, y + .3), (w / 2, y + 1.1)] + [(w / 2 * m.cos(i * m.pi / 16) * (.98 if i not in (0, 16) else 1), y + 1.1 + 1.1 * m.sin(i * m.pi / 16) ** 2) for i in range(1, 16)] + [(-w / 2, y + 1.1), (-w / 2, y + .3)]
        M.prism(pts, -.08, .22, wm, 'z')
        for a, b in zip(pts[1:-1], pts[2:-1]):
            M.cyl((*a, .05), (*b, .05), .12, tr, n=6)
        M.lathe((0, y + .95, 0), [(.01, 0), (.01, .01)], tr, 6)
        M.cyl((0, y + 1.35, -.1), (0, y + 1.35, -.18), .42, tr, n=24)
        M.cyl((0, y + 1.35, -.17), (0, y + 1.35, -.2), .33, 'Glass', n=24)
    elif roof == 'mansard':
        cornice(M, w, d, y, tr, .8)
        mansard(M, w, d, y + .28, wm, fr, rng)
    else:
        cornice(M, w, d, y, tr, .6)
        pitched(M, w, d, y + .2, d * .3, st.get('tile', 'RoofTile'), wm, hip=roof == 'hip')
    if st.get('turret'):
        s = st['turret']
        c = (s * (w / 2 - .25), 0, .25)
        M.lathe((c[0], base - .6, c[2]), [(.2, 0), (.9, .45), (1.25, .7), (1.25, h + 1.2), (1.45, h + 1.3), (1.45, h + 1.5)], wm, 20)
        M.lathe((c[0], base + h + .9, c[2]), [(1.65, 0), (1.25, .75), (.75, 1.9), (.28, 3.1), (.04, 3.7)], 'RoofSlate', 20)
        M.ball((c[0], base + h + 4.65, c[2]), .13, 'Gold')
        for f in range(floors):
            for a in range(0, 360, 45):
                with M.at(c[0] + 1.25 * m.sin(m.radians(a)), base + f * FLOOR + .9, c[2] - 1.25 * m.cos(m.radians(a)), -a):
                    M.box((0, .8, 0), (.62, 1.6, .06), fr, .015)
                    M.box((0, .8, -.03), (.48, 1.44, .03), 'Window' if (a + f) % 4 == 1 else 'Glass')
            M.lathe((c[0], base + f * FLOOR + .55, c[2]), [(1.33, 0), (1.33, .13)], tr, 20)


def house(name, w, d, floors, st, seed, sides='LR'):
    """Palazzo non accessibile: pianterreno con portone e vetrina."""
    M = Mesh(name)
    rng = random.Random(seed)
    g = 3.7
    wm, tr = st.get('base', st['wall']), st.get('trim', 'Stone')
    dw = 1.25
    dx = -w / 2 + 1.5
    shop = st.get('shop')
    if shop:
        sw = w - 3.6
        cx = w / 2 - sw / 2 - .5
        holes = [(dx, 0, dw, 2.5, 0), (cx, .55, sw, 2.05, 0)]
        wall(M, w, g, holes, wm)
        M.box((cx, 1.57, .2), (sw, 2.05, .03), 'Glass')
        n = max(2, round(sw / 1.5))
        for i in range(n + 1):
            M.box((cx - sw / 2 + i * sw / n, 1.57, .12), (.08, 2.05, .12), st['frame'], .015)
        for q in (.58, 2.05, 2.56):
            M.box((cx, q, .12), (sw, .08, .12), st['frame'], .015)
        M.box((cx, .28, -.04), (sw + .2, .5, .12), st['frame'], .03)
        M.box((cx, 3.02, -.05), (sw + .3, .52, .14), st['frame'], .03)
        M.text(shop[0], (cx, 3.0, -.14), .36, shop[1], .05)
        awning(M, cx, 2.72, sw + .2, shop[2], 'FabricCream')
    else:
        n = max(1, round((w - 3) / 2.6))
        holes = [(dx, 0, dw, 2.5, 0)] + [(dx + 1.6 + (i + .5) * (w - 3.3) / n, .95, 1.2, 1.75, 0) for i in range(n)]
        wall(M, w, g, holes, wm)
        for h in holes[1:]:
            window(M, *h[:4], st['frame'], 'Window' if rng.random() < .4 else 'Glass', tr, 0, None, True, rng)
    door(M, dx, dw, 2.5, st.get('door', 'WoodDark'), tr)
    with M.at(0, 0, d, 180):
        wall(M, w, g, [(0, 0, 1, 2.2, 0)], wm)
        M.box((0, 1.1, .15), (1, 2.2, .08), 'Rust')
    for s in (-1, 1):
        with M.at(s * w / 2, 0, d / 2, -90 * s):
            holes = [(k * 3, 1.1, 1.1, 1.5, 0) for k in (-1, 0, 1)] if ('L' if s < 0 else 'R') in sides and d > 9 else []
            wall(M, d - .64, g, holes, wm)
            for h in holes:
                window(M, *h[:4], st['frame'], 'Glass', tr)
    M.box((0, g / 2, d / 2 + .4), (w - .7, g - .1, d - 1.5), 'Black')
    M.box((0, .2, d / 2), (w + .1, .4, d + .1), 'StoneDark', .04) if not shop else None
    M.box((0, g, -.02), (w + .1, .22, .2), tr, .04)
    upper(M, w, d, floors, g, st, rng, sides)
    M.solid((0, 4, d / 2), (w, 8, d))
    return M


def shell(name, w, d, floors, st, seed, sides='LR', height=3.7, doorw=1.5, floor='Tiles', inner='Wall9', parts=(), glass=True, dx=0):
    """Locale accessibile: pianterreno cavo con varco, pavimento, soffitto e tramezzi.

    parts: tramezzi (z, x del varco, larghezza del varco).
    """
    M = Mesh(name)
    rng = random.Random(seed)
    wm, tr = st.get('base', st['wall']), st.get('trim', 'Stone')
    t = .32
    side = (w - doorw) / 2
    holes = [(dx, 0, doorw, 2.55, 0)]
    panes = []
    if glass:
        for s in (-1, 1):
            edge = s * w / 2
            a, b = sorted((dx + s * (doorw / 2 + .45), edge - s * .7))
            if b - a > 1:
                panes.append(((a + b) / 2, .6, b - a, 2.05, 0))
    wall(M, w, height, holes + panes, wm, t)
    for s in (-1, 1):
        a, b = sorted((dx + s * doorw / 2, s * w / 2))
        M.solid(((a + b) / 2, height / 2, t / 2), (b - a, height, t))
    M.solid((dx, (height + 2.55) / 2, t / 2), (doorw, height - 2.55, t))
    for cx, y0, hw, hh, _ in panes:
        # solo telaio: l'interno resta visibile dalla strada
        n = max(2, round(hw / 1.5))
        for i in range(n + 1):
            M.box((cx - hw / 2 + i * hw / n, y0 + hh / 2, .14), (.07, hh, .1), st['frame'], .012)
        for q in (0, hh * .76, hh):
            M.box((cx, y0 + q, .14), (hw, .07, .1), st['frame'], .012)
        M.box((cx, .3, -.05), (hw + .1, .5, .12), st['frame'], .03)
        M.box((cx, y0 - .02, .3), (hw + .1, .06, .5), 'WoodPale', .015)
    for s in (-1, 1):
        M.box((dx + s * (doorw / 2 + .06), 1.28, .1), (.12, 2.56, .4), st['frame'], .02)
    M.box((dx, 2.62, .1), (doorw + .24, .14, .4), st['frame'], .02)
    M.box((dx, .012, .1), (doorw, .024, .5), 'Steel')
    # interno
    M.box((0, .0, d / 2), (w - .1, .04, d - .1), floor)
    M.box((0, height - .1, d / 2), (w - .1, .2, d - .1), 'White')
    # guscio del pianterreno: mattone fuori, intonaco dentro
    for s in (-1, 1):
        M.box((s * (w / 2 - .1), height / 2, d / 2 + t / 2), (.2, height, d - t), wm)
        M.box((s * (w / 2 - .26), height / 2, d / 2 + t / 2), (.12, height, d - t), inner)
        M.box((s * (w / 2 - .33), .1, d / 2), (.04, .2, d - .7), tr, .01)
        M.solid((s * (w / 2 - .16), height / 2, d / 2), (.32, height, d))
    M.box((0, height / 2, d - .1), (w, height, .2), wm)
    M.box((0, height / 2, d - .26), (w - .5, height, .12), inner)
    M.solid((0, height / 2, d - .16), (w, height, .32))
    for z, cx, cw in parts:
        with M.at(0, 0, z):
            wall(M, w - .6, height - .2, [(cx, 0, cw, 2.3, 0)], inner, .16)
            for s in (-1, 1):
                M.box((cx + s * (cw / 2 + .05), 1.15, .08), (.1, 2.3, .22), 'WoodDark', .015)
                a, b = sorted((cx + s * cw / 2, s * w / 2))
                M.solid(((a + b) / 2, height / 2, .08), (b - a, height, .16))
            M.box((cx, 2.35, .08), (cw + .2, .1, .22), 'WoodDark', .015)
            M.solid((cx, 3, .08), (cw, 1.3, .16))
    M.box((0, height, -.02), (w + .12, .24, .22), tr, .04)
    if floors:
        upper(M, w, d, floors, height, st, rng, sides)
    M.solid((0, height + 2, d / 2), (w, 4, d))
    return M


def lamps(M, pts, y, mat='Bulb'):
    for x, z in pts:
        M.cyl((x, y, z), (x, y - .5, z), .012, 'Iron', n=5)
        M.lathe((x, y - .78, z), [(.3, 0), (.27, .08), (.1, .26), (.05, .3)], 'Iron', 16)
        M.ball((x, y - .74, z), .1, mat, 10, 6)


def signboard(M, s, y, w, mat, back='Black', z=-.12, h=.7, size=.5, cx=0):
    M.box((cx, y, z), (w, h, .16), back, .05)
    for q in (-1, 1):
        M.cyl((cx - w / 2 + .05, y + q * h / 2, z - .08), (cx + w / 2 - .05, y + q * h / 2, z - .08), .022, mat, n=6)
    M.text(s, (cx, y - .02, z - .12), size, mat, .07)


def goose_hall():
    """Sala del Golden Goose: sostituisce il podio pieno, stessi ingombri (30 x 22 x 8,6)."""
    M = Mesh('GooseHall')
    w, d, h, t = 30, 22, 8.6, .4
    out, inner, gold = 'GooseViolet', 'Wall9', 'Gold'
    for s in (-1, 1):
        M.box((s * 8.3, h / 2, t / 2), (13.4, h, t), out, .04, solid=True)
        M.box((s * 8.3, h / 2, t + .04), (13.4, h, .08), inner)
        M.box((s * (w / 2 - .2), h / 2, d / 2), (t, h, d), out, .04, solid=True)
        M.box((s * (w / 2 - .43), h / 2, d / 2), (.08, h, d - .9), inner)
        M.box((s * 1.52, 1.95, t / 2), (.18, 3.9, t + .16), gold, .04)
    M.box((0, 6.25, t / 2), (3.2, 4.7, t), out, solid=True)
    M.box((0, 4.02, .15), (3.4, .26, .8), gold, .06)
    M.box((0, h / 2, d - .2), (w, h, t), out, solid=True)
    M.box((0, h / 2, d - .43), (w - .8, h, .08), inner)
    M.box((0, 0, d / 2), (w - .6, .05, d - .6), 'Carpet')
    M.box((0, .02, 2.4), (6, .05, 4), 'Marble')
    M.box((0, h - .15, d / 2), (w - .4, .3, d - .4), 'MarbleDark', solid=True)
    for i in range(-3, 4):
        M.box((i * 4.1, h - .42, d / 2), (.32, .32, d - 1), gold, .05)
    for z in (4, 9, 14, 19):
        M.box((0, h - .4, z), (w - 1, .28, .28), gold, .05)
    for s in (-1, 1):
        for i in range(6):
            z = 2.6 + i * 3.2
            M.box((s * (w / 2 - .5), 2.9, z), (.1, 4.8, 2.3), 'FeltRed', .03)
            M.box((s * (w / 2 - .48), 2.9, z + 1.6), (.16, 5.4, .36), gold, .04)
            M.ball((s * (w / 2 - .78), 4, z + 1.6), (.13, .24, .13), 'Bulb')
        for i in range(3):
            M.box((s * (4 + i * 3.7), 2.9, d - .5), (3, 4.8, .1), 'FeltRed', .03)
    for x in (-9, 9):
        for z in (6, 14):
            M.lathe((x, 0, z), [(.6, 0), (.6, .3), (.45, .42), (.4, 1), (.38, 7.2), (.5, 7.5), (.65, 7.8), (.65, 8.4)], 'Marble', 20)
            M.solid((x, 3, z), (.8, 6, .8))
    # pensilina curva, tappeto e cordoni davanti all'ingresso
    arc = [(3.3 * m.cos(m.pi + i * m.pi / 20), -.9 + 3.1 * m.sin(m.pi + i * m.pi / 20)) for i in range(21)]
    M.prism(arc, 4.3, 4.72, out)
    M.prism([(a * 1.03, b * 1.03) for a, b in arc], 4.66, 4.8, gold)
    M.prism([(a * 1.03, b * 1.03) for a, b in arc], 4.22, 4.32, gold)
    for i in range(1, 20):
        M.ball((arc[i][0] * 1.03, 4.5, arc[i][1] * 1.04), .08, 'Bulb', 8, 5)
    for s in (-1, 1):
        M.lathe((s * 2.7, 0, -2.3), [(.3, 0), (.3, .2), (.2, .32), (.17, 3.9), (.28, 4.1), (.32, 4.25)], gold, 18)
        M.solid((s * 2.7, 2, -2.3), (.5, 4, .5))
        posts = (-4.4, -6.6, -8.8, -11)
        for z in posts:
            M.lathe((s * 2.1, 0, z), [(.2, 0), (.18, .05), (.04, .1), (.035, .9), (.08, .95), (.06, 1.04)], gold, 12)
        for a, b in zip(posts, posts[1:]):
            M.tube([(s * 2.1, .9 - .24 * m.sin(m.pi * i / 6), a + (b - a) * i / 6) for i in range(7)], .035, 'FabricRed', 6)
    M.prism([(-1.5, .4), (1.5, .4), (1.7, -12), (-1.7, -12)], .0, .03, 'FabricRed')
    return M


def retro():
    """Lavanderia di City_Slice: pareti con varco, pavimento e sala clandestina al posto dell'officina piena."""
    M = Mesh('Retro')
    M.box((7.75, .01, -.05), (9.1, .03, 8.8), 'TilesTeal')
    M.box((7.5, .01, -9.1), (8.6, .03, 9.4), 'Parquet')
    for z, t, mt in ((-4.5, .12, 'LaundryIn'), (-6, .2, 'Wall4')):
        with M.at(7.75, 0, z):
            wall(M, 9.1, 4.2, [(3.35, 0, 1.05, 2.3, 0)], mt, t, solid=True)
            for s in (-1, 1):
                M.box((3.35 + s * .57, 1.15, t / 2), (.1, 2.3, t + .08), 'WoodDark', .015)
            M.box((3.35, 2.34, t / 2), (1.26, .1, t + .08), 'WoodDark', .015)
    for x, sx in ((3.12, .24), (11.88, .24)):
        M.box((x, 2.05, -10), (sx, 4.1, 8), 'AlleyWall', solid=True)
    M.box((7.5, 2.05, -13.88), (9, 4.1, .24), 'AlleyWall', solid=True)
    for x in (3.27, 11.73):
        M.box((x, 2, -9.9), (.06, 4, 7.7), 'Wall4')
        M.box((x, .55, -9.9), (.09, 1.1, 7.7), 'WoodDark', .01)
    M.box((7.5, 2, -13.73), (8.4, 4, .06), 'Wall4')
    M.box((7.5, .55, -13.72), (8.4, 1.1, .09), 'WoodDark', .01)
    M.box((7.5, 3.98, -10), (8.7, .1, 7.9), 'WoodDark')
    for z in (-12, -10, -8):
        M.box((7.5, 3.86, z), (8.5, .18, .2), 'WoodDark', .02)
    M.tube([(3.45, 3.4, -13.4), (3.45, 3.4, -6.4)], .07, 'Rust', 8)
    lamps(M, [(5.6, -10.2), (9, -10.2), (7.3, -12.6)], 3.8)
    return M


STY = [
    dict(wall='Wall0', frame='FrameGreen', shutters='FrameGreen', roof='hip', quoins=True),
    dict(wall='Brick', frame='Frame', roof='flat', bay=True, shop=('LIBRERIA', 'Gold', 'FabricGreen'), base='Stone'),
    dict(wall='Wall2', frame='FrameBrown', shutters='FrameBrown', roof='gable', balcony=True),
    dict(wall='Wall5', frame='Frame', roof='mansard', arch=.35, balcony=True, shop=('FIORI & CO', 'Red', 'FabricRed'), quoins=True),
    dict(wall='BrickPale', frame='FrameBlue', roof='curve', arch=.4, shop=('TRATTORIA', 'Gold', 'FabricRed')),
    dict(wall='Wall4', frame='Frame', roof='mansard', turret=1, arch=.3),
    dict(wall='BrickDark', frame='Frame', roof='flat', balcony=True, shop=('BARBIERE', 'NeonRed', 'FabricBlue')),
    dict(wall='Wall3', frame='Frame', shutters='Teal', roof='hip', bay=True, tile='RoofTile'),
    dict(wall='Wall6', frame='FrameBrown', roof='curve', balcony=True, shutters='WoodDark'),
    dict(wall='Wall1', frame='Frame', shutters='FrameBlue', roof='gable', arch=.35),
    dict(wall='Wall7', frame='FrameBlue', shutters='FrameBlue', roof='gable'),
    dict(wall='Wall8', frame='Frame', roof='hip', shutters='Frame'),
]


def palazzi():
    size = [(10, 10, 3), (10, 10, 3), (9, 10, 2), (12, 11, 3), (11, 10, 2), (12, 12, 3), (10, 10, 4), (10, 11, 2), (9, 10, 3), (10, 10, 3), (8, 8, 1), (9, 8, 1)]
    return [house(f'House{i}', *size[i], st, 40 + i) for i, st in enumerate(STY)]


def locali():
    out = []
    s = shell('Fortuna', 20, 17, 1, dict(wall='BrickDark', frame='FrameBrown', roof='curve', arch=.4, trim='StoneDark'), 6, height=4.4, floor='Parquet', inner='Wall4', doorw=2.4)
    signboard(s, 'SALA FORTUNA', 3.55, 9.5, 'NeonGold', size=.8, h=1)
    for x in (-3, 3):
        s.lathe((x, 0, -.5), [(.3, 0), (.3, .3), (.16, .4), (.14, 2.6), (.25, 2.8)], 'MarbleDark', 14)
        s.ball((x, 3, -.5), .24, 'Bulb')
    lamps(s, [(a, b) for a in (-7, -2.4, 2.4, 7) for b in (3.5, 8.5, 13.5)], 4.2)
    out.append(s)
    for name, w, d, fl, st, title, neon, floor, inner, seed in (
            ('Market', 10, 10, 2, dict(wall='Wall6', frame='Green', roof='flat'), 'MINIMARKET', 'NeonGreen', 'Tiles', 'Wall9', 7),
            ('Cafe', 10.5, 10, 2, dict(wall='Wall0', frame='FrameBrown', roof='hip', shutters='FrameBrown', balcony=True), 'CAFFÈ LUNA', 'Bulb', 'Parquet', 'Wall2', 8),
            ('Pawn', 10.5, 10, 2, dict(wall='BrickPale', frame='Black', roof='flat', arch=.35), 'BANCO DEI PEGNI', 'NeonGold', 'Parquet', 'Wall8', 9),
            ('Fashion', 10, 10, 3, dict(wall='Wall7', frame='Black', roof='mansard', arch=.35, quoins=True), 'ELEGANZA', 'NeonPink', 'Marble', 'Wall9', 10),
            ('Jewel', 8, 10, 3, dict(wall='Wall5', frame='Gold', roof='curve', balcony=True), 'GIOIELLI', 'NeonCyan', 'MarbleDark', 'Wall5', 11)):
        s = shell(name, w, d, fl, st, seed, floor=floor, inner=inner, parts=[(7.6, w * .28, 1)] if name in ('Market', 'Cafe') else ())
        signboard(s, title, 3.18, min(w - 1.5, len(title) * .52 + .6), neon, size=.5)
        if name in ('Cafe', 'Market', 'Fashion'):
            c = {'Cafe': 'FabricGreen', 'Market': 'FabricRed', 'Fashion': 'FabricDark'}[name]
            for q in (-1, 1):
                awning(s, q * (w / 4 + .35), 2.8, w / 2 - 1.5, c, 'FabricCream', 1.1)
        lamps(s, [(a * w * .24, b) for a in (-1, 1) for b in (2.8, 6)], 3.5)
        out.append(s)
    # concessionaria: salone basso con pensilina curva
    s = shell('Cars', 17, 12, 0, dict(wall='White', frame='Steel', roof='flat'), 12, height=4.4, floor='TilesDark', inner='Wall9', doorw=3.6)
    s.box((0, 4.5, 6), (17.3, .3, 12.3), 'White', .1)
    prof = [(-3, 4.7), (-2.6, 5.2), (-1, 5.5), (2, 5.3), (6, 4.9), (12, 4.6), (12, 4.45), (-2.6, 4.45)]
    s.prism(prof, -9, 9, 'Red', 'x')
    s.text('AUTO SPRINT', (0, 4.98, -2.95), .85, 'White', .1)
    for x in (-8, 8):
        s.cyl((x, 0, -2.2), (x, 4.6, -2.2), .13, 'Chrome', n=14)
    lamps(s, [(a, b) for a in (-5, 0, 5) for b in (3.5, 8)], 4.2)
    out.append(s)
    # commissariato
    s = house('Police', 13, 11, 1, dict(wall='Wall9', frame='FrameBlue', roof='flat', arch=.3, quoins=True, base='StoneDark', door='FrameBlue'), 77)
    signboard(s, 'POLIZIA', 3.35, 4, 'NeonCyan', 'Blue', size=.55, cx=1)
    for x in (-3.9, -6.1):
        s.cyl((x, 2.6, -.4), (x, 2.75, -.4), .05, 'Iron')
        s.ball((x, 2.95, -.4), .2, 'Screen')
    out.append(s)
    out += [goose_hall(), retro()]
    return out
