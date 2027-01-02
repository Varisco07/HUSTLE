"""Edifici: fronte su z=0 verso -z, profondita' verso +z."""
import numpy as np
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


def window(M, cx, y0, w, h, frame, pane='Glass', trim='Stone', ar=0, shutters=None, box=None, rng=random, leaf=.5):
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
            x = cx + s * (w / 2 + w * leaf / 2 + .02)
            M.box((x, y0 + hh / 2, -.035), (w * leaf, hh, .05), shutters, .012)
            for i in range(int(hh / .13)):
                M.box((x, y0 + .09 + i * .13, -.068), (w * (leaf - .1), .035, .025), shutters, tilt=(24, 0))
    if box:
        # due fioriture per palazzo, alternate: il seme viene dal nome, la scelta dei colori di prima resta per non spostare il resto
        import giardino
        rng.choice(['Pink', 'Red', 'Yellow', 'White']); M.boxes = getattr(M, 'boxes', 0) + 1; q = sum(map(ord, M.name)) % 4
        f0, s0 = len(M.f), len(M.slots)
        with M.at(cx, y0 - .01, 0):
            giardino.fioriera(M, w * .93, giardino.STILI[(q + (M.boxes % 2) * (1 + q % 2)) % 4], random.Random(M.boxes * 7 + q))
        giardino.tinta(M, f0, s0)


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
                    edge = .6 if st.get('quoins') and st.get('shutters') else 0   # le persiane non finiscono sulle pietre d'angolo
                    cx = -sw / 2 + edge + (i + .5) * (sw - 2 * edge) / k
                    bay = side == 'F' and st.get('bay') and i == k // 2
                    if bay:
                        continue
                    tall = side == 'F' and st.get('balcony') and (i + f) % 2 == 0
                    holes.append((cx, .12 if tall else .85, 1.15, 2.3 if tall else 1.6, ar))
                with M.at(0, f * FLOOR, 0):
                    wall(M, sw, FLOOR, holes, wm)
                    for cx, y0, hw, hh, a in holes:
                        pane = 'Window' if rng.random() < .34 else 'Glass'
                        window(M, cx, y0, hw, hh, fr, pane, tr, a, st.get('shutters') if y0 > .5 else None, y0 > .5 and side == 'F' and rng.random() < .3, rng, min(.5, ((sw - 1.2) / k / 1.15 - 1) / 2 - .03) if st.get('quoins') and st.get('shutters') else .5)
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
        M.loft([[(p * a, y + .1 - b, q * a) for p, q in half] for a, b in (((1, 0), (.96, .07)) if st.get('short') else ((1, 0), (.8, .3), (.2, .7)))], tr)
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
        door(M, 0, 1, 2.2, 'WoodDark', tr, 1)
        M.cyl((0, 2.75, -.05), (0, 2.75, -.28), .03, 'Iron', n=8); M.lathe((0, 2.52, -.28), [(.13, 0), (.1, .1), (.03, .2)], 'Iron', 14); M.ball((0, 2.53, -.28), .06, 'Bulb', 10, 7)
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
    M.box((0, -.9, d / 2), (w - .04, 1.8, d - .04), 'StoneDark')
    return M


def shell(name, w, d, floors, st, seed, sides='LR', height=3.7, doorw=1.5, floor='Tiles', inner='Wall9', parts=(), glass=True, dx=0, panel='WoodDark', rear=None, blind=()):
    """Locale accessibile: pianterreno cavo con varco, pavimento, soffitto e tramezzi.

    blind: finestre del fianco da non fare (lato, indice), dove la strada in salita le coprirebbe.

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
        M.box((cx, y0 + hh / 2, .15), (hw, hh, .012), 'Pane')
        M.box((cx, .3, -.05), (hw + .1, .5, .12), st['frame'], .03)
        M.box((cx, y0 - .02, .3), (hw + .1, .06, .5), 'WoodPale', .015)
    for s in (-1, 1):
        M.box((dx + s * (doorw / 2 + .06), 1.28, .1), (.12, 2.56, .4), st['frame'], .02)
    M.box((dx, 2.62, .1), (doorw + .24, .14, .4), st['frame'], .02)
    M.box((dx, .012, .1), (doorw, .024, .5), 'Steel')
    # interno
    M.box((0, .0, d / 2), (w - .1, .04, d - .1), floor)
    M.box((0, height - .1, d / 2), (w - .1, .2, d - .1), 'White')
    # porta sul retro: varco vero nel muro, a destra (R) o in fondo (B)
    RW, RH = 1.4, 2.4

    def pierced(put, a, b, at):
        """Muro da a a b alto fino al soffitto, con il varco centrato in at."""
        if at is None:
            put((a + b) / 2, height / 2, b - a, height); return
        for p, q in ((a, at - RW / 2), (at + RW / 2, b)):
            if q - p > .02:
                put((p + q) / 2, height / 2, q - p, height)
        put(at, (height + RH) / 2, RW, height - RH)
    gate = lambda side: rear[1] if rear and rear[0] == side else None
    # guscio del pianterreno: mattone fuori, intonaco dentro
    for s in (-1, 1):
        at = gate('R') if s > 0 else None
        pierced(lambda c, y, l, h: M.box((s * (w / 2 - .1), y, c), (.2, h, l), wm), t, d, at)
        pierced(lambda c, y, l, h: M.box((s * (w / 2 - .26), y, c), (.12, h, l), inner), t, d, at)
        pierced(lambda c, y, l, h: M.solid((s * (w / 2 - .16), y, c), (.32, h, l)), 0, d, at)
        for p, q in (((.35, d - .35),) if at is None else ((.35, at - RW / 2), (at + RW / 2, d - .35))):
            M.box((s * (w / 2 - .33), .1, (p + q) / 2), (.04, .2, q - p), tr, .01)
    # fianchi e retro: zoccolo, lesene, finestre cieche con persiane e lampade a muro, non pareti vuote
    lat = st.get('shutters') or 'WoodDark'
    n = max(1, round((d - 1.6) / 3.4))
    for s in (-1, 1):
        with M.at(s * w / 2, 0, d / 2 + t / 2, -90 * s):
            # nel riferimento del fianco destro x cresce verso il fondo
            g_ = None if s < 0 or gate('R') is None else gate('R') - (d / 2 + t / 2)
            for p, q in (((-(d - t) / 2, (d - t) / 2),) if g_ is None else ((-(d - t) / 2, g_ - RW / 2 - .1), (g_ + RW / 2 + .1, (d - t) / 2))):
                M.box(((p + q) / 2, .3, -.03), (q - p, .6, .1), tr, .02)
            M.box((0, height - .3, -.03), (d - t, .16, .1), tr, .02)
            for i in range(n + 1):
                if g_ is None or abs(-(d - .9) / 2 + i * (d - .9) / n - g_) > RW / 2 + .3:
                    M.box((-(d - .9) / 2 + i * (d - .9) / n, height / 2, -.03), (.34, height - .1, .1), tr, .02)
            for i in range(n):
                x = -(d - .9) / 2 + (i + .5) * (d - .9) / n
                if (s, i) in blind:
                    continue
                if g_ is not None and abs(x - g_) < RW / 2 + .8:
                    continue
                M.box((x, 1.95, -.02), (1.3, 1.7, .06), tr, .02)
                for q in (-1, 1):
                    M.box((x + q * .29, 1.95, -.065), (.54, 1.5, .05), lat, .012)
                    for k in range(9):
                        M.box((x + q * .29, 1.32 + k * .155, -.1), (.44, .05, .02), lat)
                M.box((x, 2.86, -.1), (1.5, .1, .24), tr, .02); M.box((x, 1.06, -.1), (1.44, .08, .22), tr, .02)
    pierced(lambda c, y, l, h: M.box((c, y, d - .1), (l, h, .2), wm), -w / 2, w / 2, gate('B'))
    pierced(lambda c, y, l, h: M.box((c, y, d - .26), (l, h, .12), inner), -w / 2 + .25, w / 2 - .25, gate('B'))
    pierced(lambda c, y, l, h: M.solid((c, y, d - .16), (l, h, .32)), -w / 2, w / 2, gate('B'))
    if rear:
        with (M.at(w / 2, 0, rear[1], -90) if rear[0] == 'R' else M.at(rear[1], 0, d, 180)):
            # telaio, gradino, lampada e tettoia: chi sa, sa
            for s in (-1, 1):
                M.box((s * (RW / 2 + .06), RH / 2, .1), (.14, RH, .46), 'Iron', .02)
            M.box((0, RH + .06, .1), (RW + .26, .14, .46), 'Iron', .02); M.box((0, .015, .1), (RW, .03, .5), 'Steel')
            M.prism([(-.0, 0), (-.95, -.22), (-.95, -.28), (0, -.08)], -RW / 2 - .3, RW / 2 + .3, 'FeltRed', 'x') if False else M.box((0, RH + .34, -.42), (RW + .7, .06, .95), 'FeltRed', .015, tilt=(-12, 0))
            for s in (-1, 1):
                M.cyl((s * (RW / 2 + .25), RH + .3, -.8), (s * (RW / 2 + .25), RH + .05, 0), .02, 'Iron', n=6)
            M.cyl((0, RH + .22, -.02), (0, RH + .22, -.12), .09, 'Iron', n=12); M.ball((0, RH + .18, -.16), .075, 'NeonRed', 14, 10)
            M.box((0, .02, -.75), (1.3, .03, .8), 'Rubber', .01)
    for z, cx, cw in parts:
        with M.at(0, 0, z):
            wall(M, w - .6, height - .2, [(cx, 0, cw, 2.3, 0)], inner, .16)
            for s in (-1, 1):
                M.box((cx + s * (cw / 2 + .05), 1.15, .08), (.1, 2.3, .22), 'WoodDark', .015)
                a, b = sorted((cx + s * cw / 2, s * w / 2))
                M.solid(((a + b) / 2, height / 2, .08), (b - a, height, .16))
            M.box((cx, 2.35, .08), (cw + .2, .1, .22), 'WoodDark', .015)
            M.solid((cx, 3, .08), (cw, 1.3, .16))
    # boiserie, cimasa e cornice: lo stesso disegno in ogni locale, cambia solo il colore
    end = parts[0][0] if parts else d - .32
    if panel:
        X = w / 2 - .32
        for s in (-1, 1):
            skin_ = lambda x, y, z, a, b, c, mt, q=0: M.box((s * (X - x), y, z), (a, b, c), mt, q)
            L_ = end - .5
            skin_(.02, .5, .42 + L_ / 2, .04, 1.0, L_, panel); skin_(.035, 1.02, .42 + L_ / 2, .07, .06, L_, panel, .018); skin_(.03, .09, .42 + L_ / 2, .06, .18, L_, panel, .015)
            n = max(2, round(L_ / .8))
            for i in range(n):
                skin_(.045, .56, .42 + (i + .5) * L_ / n, .018, .66, L_ / n - .2, panel, .008)
            skin_(.05, height - .27, .42 + L_ / 2, .1, .14, L_, 'Cream', .03)
        gaps = [(-w / 2 + .34, w / 2 - .34)]
        if parts:
            _, cx, cw = parts[0]
            gaps = [(-w / 2 + .34, cx - cw / 2 - .12), (cx + cw / 2 + .12, w / 2 - .34)]
        for a, b in gaps:
            if b - a < .3:
                continue
            c, L_ = (a + b) / 2, b - a
            M.box((c, .5, end - .02), (L_, 1.0, .04), panel); M.box((c, 1.02, end - .035), (L_, .06, .07), panel, .018); M.box((c, .09, end - .03), (L_, .18, .06), panel, .015)
            n = max(1, round(L_ / .8))
            for i in range(n):
                M.box((a + (i + .5) * L_ / n, .56, end - .045), (L_ / n - .2, .66, .018), panel, .008)
        M.box((0, height - .27, end - .05), (w - .7, .14, .1), 'Cream', .03)
    M.box((0, height, -.02), (w + .12, .24, .22), tr, .04)
    if floors:
        upper(M, w, d, floors, height, st, rng, sides)
    M.solid((0, height + 2, d / 2), (w, 4, d))
    return M


# ogni mestiere ha la sua luce: la forma cambia, il punto luce resta dov'era
LAMPADE = dict(Garage='tubi', Cars='tubi', Gym='tubi', Market='pannello', Farmacia='pannello', Laundry='pannello', Cafe='globo', Pizzeria='globo', Osteria='globo', Fashion='stoffa', Robi='vetro', Barber='smalto', Pawn='ottone', Lotto='ottone', Jewel='anello')


def lamps(M, pts, y, mat='Bulb'):
    kind = LAMPADE.get(M.name, 'cono')
    for x, z in pts:
        if kind == 'tubi':          # plafoniera industriale appesa a due cavi
            for s in (-1, 1):
                M.cyl((x + s * .6, y, z), (x + s * .6, y - .42, z), .008, 'Iron', n=5); M.cyl((x + s * .74, y - .56, z - .07), (x + s * .74, y - .56, z + .07), .01, 'Black', n=5)
            M.prism([(-.17, -.52), (.17, -.52), (.1, -.42), (-.1, -.42)], x - .8, x + .8, 'White', 'x') if False else M.box((x, y - .46, z), (1.6, .07, .3), 'White', .02)
            for s in (-1, 1):
                M.cyl((x - .74, y - .53, z + s * .075), (x + .74, y - .53, z + s * .075), .026, mat, n=8)
        elif kind == 'pannello':    # disco a filo di soffitto
            M.cyl((x, y, z), (x, y - .09, z), .42, 'White', n=28); M.cyl((x, y - .09, z), (x, y - .105, z), .37, mat, n=28)
        elif kind == 'globo':       # tre globi di vetro a quote diverse
            for k, (a, h) in enumerate(((.0, .55), (2.1, .78), (4.2, .66))):
                u, v = x + .2 * m.cos(a), z + .2 * m.sin(a); M.cyl((x, y, z), (x, y - .05, z), .2, 'Ottone', n=18) if k == 0 else None
                M.cyl((u, y - .02, v), (u, y - h, v), .007, 'Black', n=5); M.cyl((u, y - h, v), (u, y - h - .05, v), .035, 'Ottone', n=10); M.ball((u, y - h - .14, v), .115, mat, 14, 9)
        elif kind == 'stoffa':      # paralume a tamburo
            M.cyl((x, y, z), (x, y - .45, z), .01, 'Ottone', n=5); M.lathe((x, y - .8, z), [(.34, 0), (.34, .3), (.33, .3), (.33, .01)], 'FabricCream', 26); M.cyl((x, y - .79, z), (x, y - .78, z), .31, mat, n=24)
            for h in (0, .29):
                M.lathe((x, y - .8 + h, z), [(.345, 0), (.345, .02)], 'Ottone', 26)
        elif kind == 'vetro':       # vetro verde da biliardo
            M.cyl((x, y, z), (x, y - .5, z), .012, 'Ottone', n=6); M.lathe((x, y - .76, z), [(.28, 0), (.25, .1), (.13, .2), (.05, .25)], 'VetroVerde', 22); M.lathe((x, y - .77, z), [(.285, 0), (.285, .02)], 'Ottone', 22); M.ball((x, y - .72, z), .09, mat, 10, 7)
        elif kind == 'smalto':      # cono smaltato rosso
            M.cyl((x, y, z), (x, y - .45, z), .01, 'Black', n=5); M.lathe((x, y - .78, z), [(.3, 0), (.06, .28), (.04, .34)], 'Rosso', 24); M.lathe((x, y - .782, z), [(.29, .004), (.06, .26)], 'White', 24); M.ball((x, y - .72, z), .085, mat, 10, 7)
        elif kind == 'ottone':      # campana d'ottone
            M.cyl((x, y, z), (x, y - .48, z), .012, 'Ottone', n=6); M.lathe((x, y - .78, z), [(.27, 0), (.28, .03), (.25, .14), (.15, .25), (.05, .31)], 'Ottone', 24); M.ball((x, y - .73, z), .09, mat, 10, 7)
        elif kind == 'anello':      # anello luminoso sottile
            for k in range(3):
                a = k * TAU / 3; M.cyl((x, y, z), (x + .34 * m.cos(a), y - .6, z + .34 * m.sin(a)), .004, 'Ottone', n=4)
            M.tube([(x + .36 * m.cos(a), y - .62, z + .36 * m.sin(a)) for a in np.linspace(0, TAU, 33)], .028, mat, 7); M.tube([(x + .36 * m.cos(a), y - .588, z + .36 * m.sin(a)) for a in np.linspace(0, TAU, 33)], .02, 'Ottone', 6)
        else:
            M.cyl((x, y, z), (x, y - .5, z), .012, 'Iron', n=5); M.lathe((x, y - .78, z), [(.3, 0), (.27, .08), (.1, .26), (.05, .3)], 'Iron', 16); M.ball((x, y - .74, z), .1, mat, 10, 6)


def bandierine(M, a, b, n, sag=.35, tones=('Rosso', 'Avorio', 'Blue', 'Ocra')):
    """Filo di bandierine a triangolo fra due punti."""
    P = [tuple(a[k] + (b[k] - a[k]) * u - (sag * 4 * u * (1 - u) if k == 1 else 0) for k in range(3)) for u in np.linspace(0, 1, n + 1)]; M.tube(P, .008, 'Black', 4)
    for i in range(n):
        p, q = np.array(P[i]), np.array(P[i + 1]); c = (p + q) / 2; u = (q - p) * .36; v = [tuple(c - u), tuple(c + u), tuple(c + np.array((0, -.3, 0)))]; w = [tuple(np.array(k) + np.array((0, 0, .004))) for k in v]
        M.add(v + w, [(0, 1, 2), (5, 4, 3), (0, 3, 4, 1), (1, 4, 5, 2), (2, 5, 3, 0)], tones[i % len(tones)], False)


def signboard(M, s, y, w, mat, back='Black', z=-.12, h=.7, size=.5, cx=0):
    M.box((cx, y, z), (w, h, .16), back, .05)
    for q in (-1, 1):
        M.cyl((cx - w / 2 + .05, y + q * h / 2, z - .08), (cx + w / 2 - .05, y + q * h / 2, z - .08), .022, mat, n=6)
    M.text(s, (cx, y - .02, z - .12), size, mat, .07)


def casino_royal():
    """Casino' rivale: facciata curva, colonnato, cupola e torri luminose."""
    M = Mesh('CasinoRoyal')
    w, d, h = 34, 20, 7.5
    t = .5
    cream, gold = 'Wall9', 'Gold'
    # corpo cavo
    for s in (-1, 1):
        a, b = sorted((s * 2.2, s * w / 2))
        M.box(((a + b) / 2, h / 2, t / 2), (b - a, h, t), cream, solid=True)
        M.box((s * (w / 2 - .25), h / 2, d / 2), (t, h, d), cream, solid=True)
    M.box((0, 5.6, t / 2), (4.4, h - 3.7, t), cream, solid=True)
    M.box((0, h / 2, d - .25), (w, h, t), cream, solid=True)
    M.box((0, 0, d / 2), (w - .2, .06, d - .2), 'Carpet')
    M.box((0, .02, 2.6), (6, .06, 4.4), 'Marble')
    M.box((0, h - .1, d / 2), (w - .2, .3, d - .2), 'MarbleDark', solid=True)
    for i in range(-3, 4):
        M.box((i * 4.6, h - .35, d / 2), (.35, .35, d - 1), gold, .05)
    for z in (5, 10, 15):
        M.box((0, h - .33, z), (w - 1, .3, .3), gold, .05)
    # boiserie e luci a parete
    for s in (-1, 1):
        for i in range(6):
            z = 1.9 + i * 3.1
            M.box((s * (w / 2 - .56), 2.6, z), (.1, 4.4, 2.3), 'FeltRed', .03)
            M.box((s * (w / 2 - .54), 2.6, z + 1.52), (.16, 5, .36), gold, .04)
            M.ball((s * (w / 2 - .85), 3.6, z + 1.52), (.13, .22, .13), 'Bulb')
        for i in range(4):
            M.box((s * (3.4 + i * 3.9), 2.6, d - .56), (3.1, 4.4, .1), 'FeltRed', .03)
    # colonne interne
    for x in (-9, 9):
        for z in (6, 13):
            M.lathe((x, 0, z), [(.6, 0), (.6, .3), (.45, .42), (.4, 1), (.38, 6.2), (.5, 6.5), (.65, 6.8), (.65, 7.4)], 'Marble', 20)
            M.solid((x, 3, z), (.8, 6, .8))
    # facciata: lesene, arconi e finestre
    for s in (-1, 1):
        for i in range(4):
            x = s * (4.2 + i * 3.6)
            M.prism(arch(x, .9, 2.2, 5, 12), -.05, .1, 'Window', 'z')
            for k in range(13):
                a, b = k * m.pi / 12, (k + 1) * m.pi / 12
                if k < 12:
                    M.cyl((x + 1.2 * m.cos(a), 4.8 + 1.2 * m.sin(a), -.1), (x + 1.2 * m.cos(b), 4.8 + 1.2 * m.sin(b), -.1), .09, gold, n=6)
            for q in (-1, 0, 1):
                M.box((x + q * 1.1, 2.9 if q else 3.4, -.08), (.1, 4 if q else 5, .1), gold)
            for q in (.9, 2.9, 4.8):
                M.box((x, q, -.08), (2.2, .09, .1), gold)
        for i in range(5):
            x = s * (2.5 + i * 3.6)
            M.box((x, h / 2, -.16), (.75, h, .36), 'Marble', .06)
            M.box((x, h - .3, -.22), (1, .5, .5), gold, .06)
            M.box((x, .3, -.22), (1, .6, .5), 'MarbleDark', .06)
    # portico semicircolare
    arc = [(8 * m.cos(m.pi + i * m.pi / 24), 4.6 * m.sin(m.pi + i * m.pi / 24)) for i in range(25)]
    M.prism(arc, 5.2, 6.1, cream)
    M.prism([(a * 1.03, b * 1.04) for a, b in arc], 6.05, 6.25, gold)
    M.prism([(a * 1.03, b * 1.04) for a, b in arc], 5.1, 5.22, gold)
    M.prism([(a * .96, b * .95) for a, b in arc], 5.06, 5.12, 'FeltRed')
    for i in range(1, 24):
        a, b = arc[i]
        M.ball((a * 1.04, 5.65, b * 1.05), .1, 'Bulb', 8, 5)
        M.ball((a * .75, 5.03, b * .75), .07, 'Bulb', 8, 5)
    for i in (2, 6, 9, 15, 18, 22):
        a, b = arc[i][0] * .93, arc[i][1] * .9
        M.lathe((a, 0, b), [(.55, 0), (.55, .25), (.4, .4), (.34, .8), (.3, 4.4), (.42, 4.7), (.55, 5.1)], 'Marble', 18)
        M.solid((a, 2.5, b), (.7, 5, .7))
    M.prism([(-2, .3), (2, .3), (2.4, -8.6), (-2.4, -8.6)], .0, .025, 'FabricRed')
    for s in (-1, 1):
        for z in (-5.4, -6.9, -8.4):
            M.lathe((s * 2.6, 0, z), [(.22, 0), (.2, .05), (.04, .1), (.035, .9), (.08, .95), (.06, 1.04)], gold, 12)
        for a, b in ((-5.4, -6.9), (-6.9, -8.4)):
            M.tube([(s * 2.6, .9 - .22 * m.sin(m.pi * i / 6), a + (b - a) * i / 6) for i in range(7)], .035, 'FabricRed', 6)
    # insegna
    M.box((0, 8.2, -.6), (15, 2.5, .5), 'Black', .2)
    M.text('ROYAL', (0, 8.25, -.92), 2.1, 'NeonGold', .18)
    pts = rounded(-7.4, 7.05, 7.4, 9.35, .5, 4)
    for i in range(len(pts)):
        a, b = pts[i], pts[(i + 1) % len(pts)]
        M.cyl((*a, -.88), (*b, -.88), .05, 'NeonPink', n=6)
    for i in range(30):
        M.ball((-7.1 + i * .49, 9.55, -.62), .08, 'Bulb', 7, 5)
    # attico, cornicione e cupola
    cornice(M, w, d, h, 'Marble', 1.3)
    M.box((0, 9.3, 9), (18, 3, 12), cream, .15)
    cy = [(5.4, 0), (5.4, 1.4), (5.8, 1.5), (5.8, 1.8), (5.3, 1.9), (5.1, 3.2), (4.3, 4.7), (2.9, 5.9), (1.1, 6.6), (.5, 6.7)]
    M.lathe((0, 10.8, 9), cy[:5], cream, 40)
    M.lathe((0, 10.8, 9), cy[4:], gold, 40)
    M.lathe((0, 17.5, 9), [(.8, 0), (.8, 1), (1, 1.1), (.05, 2.2), (.03, 3.4)], 'Marble', 16)
    for i in range(16):
        a = i * TAU / 16
        M.box((5.42 * m.cos(a), 11.5, 9 + 5.42 * m.sin(a)), (.5, .95, .5), 'Window', .05)
        M.tube([(q * m.cos(a) * 1.01, 10.8 + e, 9 + q * m.sin(a) * 1.01) for q, e in cy[4:9]], .07, 'Marble', 6)
    for s in (-1, 1):
        x = s * (w / 2 - 2.2)
        M.lathe((x, 0, 1.6), [(2.6, 0), (2.6, .5), (2.3, .7), (2.3, 11), (2.7, 11.3), (2.7, 11.8), (2.2, 12), (2.2, 13.6), (2.6, 13.9), (2.45, 14.2)], cream, 28)
        M.lathe((x, 14.2, 1.6), [(2.5, 0), (2.3, .9), (1.4, 2), (.3, 2.9), (.05, 4)], gold, 28)
        M.solid((x, 5, 1.6), (4.6, 10, 4.6))
        for i in range(12):
            a = i * TAU / 12
            for q, l in ((1.4, 2.2), (4.6, 2.2), (7.8, 2.2)):
                with M.at(x + 2.3 * m.sin(a), q, 1.6 - 2.3 * m.cos(a), -m.degrees(a)):
                    M.prism(arch(0, 0, .8, l, 8), -.05, .02, 'Window' if (i + int(q)) % 3 else 'Glass', 'z')
                    M.box((0, -.08, -.08), (1, .12, .2), gold, .02)
            M.box((x + 2.25 * m.sin(a), 12.8, 1.6 - 2.25 * m.cos(a)), (.35, .9, .35), 'Window')
        for q in (4.2, 7.4, 10.6):
            M.lathe((x, q, 1.6), [(2.4, 0), (2.42, .14), (2.4, .2)], gold, 28)
        M.tube([(x + 2.75 * m.cos(i * TAU / 24), 11.55, 1.6 + 2.75 * m.sin(i * TAU / 24)) for i in range(25)], .05, 'NeonPink', 6)
    # insegna a bandiera
    # insegna a bandiera: due bracci di ferro la tengono alla torre, si legge da entrambi i lati
    sx = -w / 2 + 6.0
    M.box((sx, 11.4, 1.0), (1.5, 5, .45), 'Black', .15)
    for i, c in enumerate('CASINO'):
        M.text(c, (sx, 13.35 - i * .78, .73), .78, 'NeonCyan', .08); M.text(c, (sx, 13.35 - i * .78, 1.27), .78, 'NeonCyan', .08, yaw=180)
    for y in (9.8, 12.9):
        M.cyl((-w / 2 + 3.6, y, 1.25), (sx, y, 1.05), .09, 'Iron', n=10); M.tube([(-w / 2 + 4.3, y - .9, 1.25), (sx - .5, y - .06, 1.06)], .05, 'Iron', 7)
    return M


STY = [
    dict(wall='Wall0', frame='FrameGreen', shutters='FrameGreen', roof='hip', quoins=True),
    dict(wall='Brick', frame='Frame', roof='flat', bay=True, base='Stone'),
    dict(wall='Wall2', frame='FrameBrown', shutters='FrameBrown', roof='gable', balcony=True),
    dict(wall='Wall5', frame='Frame', roof='mansard', arch=.35, balcony=True, quoins=True),
    dict(wall='BrickPale', frame='FrameBlue', roof='curve', arch=.4),
    dict(wall='Wall4', frame='Frame', roof='mansard', turret=1, arch=.3),
    dict(wall='BrickDark', frame='Frame', roof='flat', balcony=True),
    dict(wall='Wall3', frame='Frame', shutters='Teal', roof='hip', bay=True, tile='RoofTile'),
    dict(wall='Wall6', frame='FrameBrown', roof='curve', balcony=True, shutters='WoodDark'),
    dict(wall='Wall1', frame='Frame', shutters='FrameBlue', roof='gable', arch=.35),
    dict(wall='Wall7', frame='FrameBlue', shutters='FrameBlue', roof='gable'),
    dict(wall='Wall8', frame='Frame', roof='hip', shutters='Frame'),
    # i quattro del vicolo: stretti, vissuti, con bottega
    dict(wall='Wall1', frame='FrameGreen', shutters='FrameGreen', roof='gable', balcony=True, base='Stone'),
    dict(wall='BrickDark', frame='Frame', roof='flat', bay=True, arch=.35),
    dict(wall='Wall3', frame='FrameBrown', shutters='WoodDark', roof='mansard', arch=.3, quoins=True),
    dict(wall='BrickPale', frame='FrameGreen', roof='curve', balcony=True),
]


def palazzi():
    size = [(10, 10, 3), (10, 10, 3), (9, 10, 2), (12, 11, 3), (11, 10, 2), (12, 12, 3), (10, 10, 4), (10, 11, 2), (9, 10, 3), (10, 10, 3), (8, 8, 1), (9, 8, 1), (8, 8, 2), (8, 8, 2), (8, 8, 2), (8, 8, 2)]
    return [house(f'House{i}', *size[i], st, 40 + i) for i, st in enumerate(STY)]


def back(M, w, z0, z1, n, h=3.7, neon='NeonPink', rear=None):
    """Rivestimento del retro: colori propri del locale, zoccolo al neon, lampade basse."""
    d = z1 - z0
    M.box((0, .025, (z0 + z1) / 2), (w - .7, .03, d - .3), f'HallFloor{n}')
    def panel(put, a, b, at, y, t):
        for p, q in (((a, b),) if at is None else ((a, at - .78), (at + .78, b))):
            if q > p:
                put((p + q) / 2, y, q - p, t)
    top = lambda put, at: at is not None and put(at, (h - .25 + 2.48) / 2, 1.56, h - .25 - 2.48)
    for s in (-1, 1):
        at = rear[1] if rear and rear[0] == 'R' and s > 0 else None
        f = lambda c, y, l, t: M.box((s * (w / 2 - .345), y, c), (.05, t, l), f'HallWall{n}'); panel(f, z0 + .15, z1 - .15, at, h / 2 - .1, h - .3); top(f, at)
        panel(lambda c, y, l, t: M.box((s * (w / 2 - .39), y, c), (.04, t, l), 'WoodDark', .01), z0 + .25, z1 - .25, at, .42, .8)
        M.box((s * (w / 2 - .42), h - .34, (z0 + z1) / 2), (.05, .06, d - .8), neon)
    at = rear[1] if rear and rear[0] == 'B' else None
    f = lambda c, y, l, t: M.box((c, y, z1 - .34), (l, t, .05), f'HallWall{n}'); panel(f, -w / 2 + .35, w / 2 - .35, at, h / 2 - .1, h - .3); top(f, at)
    M.box((0, h - .34, z1 - .4), (w - 1, .06, .05), neon)


def venues():
    """Attivita' di copertura: facciata pulita davanti, retro sempre piu' grande."""
    out = []
    s = shell('Laundry', 12, 13, 1, dict(wall='Wall3', frame='Frame', roof='flat', shutters='Teal'), 5, floor='TilesTeal', inner='In7', parts=[(8, 4.3, 1.05)], panel='Teal', rear=('R', 11.0), blind=((-1, 0), (-1, 1)))
    signboard(s, 'LAVANDERIA', 3.2, 6.4, 'NeonCyan', size=.6)
    s.cyl((4.6, 4.3, -.55), (4.6, 4.3, -.7), .75, 'White', n=28)
    s.cyl((4.6, 4.3, -.7), (4.6, 4.3, -.74), .52, 'NeonCyan', n=28)
    back(s, 12, 8.2, 13, 0, neon='NeonCyan', rear=('R', 11.0))
    lamps(s, [(-3, 3), (3, 3), (-3, 6), (3, 6), (-2.5, 10.4), (2, 10.4)], 3.5)
    out.append(s)
    s = shell('Garage', 14, 16, 0, dict(wall='BrickDark', frame='Yellow', roof='flat', base='BrickDark', trim='StoneDark'), 21, floor='TilesDark', inner='In0', parts=[(8, 5.2, 1.05)], height=4.4, doorw=3.4, panel='Blue', rear=('B', -4.4))
    s.box((0, 4.55, 8), (14.4, .3, 16.4), 'Tar', .05)
    for k in range(5):
        s.prism([(-7.1, 0), (-7.1 + .0, 1.5), (-4.3, 0)], 1 + k * 3, 3.6 + k * 3, 'Rust', 'z') if False else s.box((0, 4.95, 1.8 + k * 3), (13.6, .55, 1.2), 'Window' if k % 2 else 'Steel', .06)
    signboard(s, 'OFFICINA', 3.7, 7, 'NeonGold', 'Black', size=.75, h=.95)
    s.lathe((5.8, 4.7, -.4), [(.3, 0), (.75, 0), (.8, .12), (.75, .24), (.3, .24)], 'Rubber', 24)
    # serranda arrotolata, strisce di pericolo, chiave al neon, gomme a muro e bandierine
    s.box((0, 2.82, -.16), (3.9, .42, .36), 'Steel', .05)
    for k in range(4):
        s.box((0, 2.56 - k * .075, .0), (3.3, .06, .05), 'Steel' if k % 2 else 'AcciaioLiscio', .01)
    for q in (-1, 1):
        for k in range(9):
            s.box((q * 1.86, .15 + k * .27, -.1), (.2, .135, .1), 'Ocra' if k % 2 else 'Black', .006)
        s.tube([(q * 6.3 + .0, 3.3, -.16), (q * 6.3, 4.05, -.16)], .03, 'NeonCyan', 7); s.tube([(q * 6.3 + .17 * m.cos(a), 4.2 + .17 * m.sin(a), -.16) for a in np.linspace(2.1, 2.1 + 5.2, 15)], .03, 'NeonCyan', 7); s.tube([(q * 6.3 + .13 * m.cos(a), 3.18 + .13 * m.sin(a), -.16) for a in np.linspace(0, TAU, 17)], .03, 'NeonCyan', 7)
        bandierine(s, (q * .2, 4.5, -.3), (q * 6.9, 4.5, -.3), 12, .3)
    for k in range(3):
        s.cyl((-6.55, .42, -.06 - k * .16), (-6.55, .42, -.21 - k * .16), .4, 'Rubber', n=24); s.cyl((-6.55, .42, -.215 - k * .16), (-6.55, .42, -.22 - k * .16), .2, 'Steel', n=18)
    back(s, 14, 8.2, 16, 1, 4.4, 'NeonGold', ('B', -4.4))
    lamps(s, [(-3.5, 4), (3.5, 4), (-3.5, 11), (3, 11), (0, 14)], 4.2)
    out.append(s)
    s = shell('Pizzeria', 15, 18, 1, dict(wall='Wall0', frame='FrameGreen', roof='hip', shutters='FrameGreen', balcony=True, arch=.3, base='Stone'), 22, floor='Tiles', inner='In1', parts=[(8, 5.6, 1.05)], panel='FrameGreen', rear=('B', 0))
    signboard(s, 'PIZZERIA DA ALFIO', 3.2, 8.8, 'NeonRed', size=.62)
    for q in (-1, 1):
        awning(s, q * 4.1, 2.8, 5.4, 'FabricRed', 'FabricCream', 1.2)
    back(s, 15, 8.2, 18, 2, neon='NeonRed', rear=('B', 0))
    lamps(s, [(-4, 3), (0, 3), (4, 3), (-4, 11), (0, 11), (4, 11), (-4, 15), (3, 15)], 3.5)
    out.append(s)
    s = shell('Gym', 20, 17, 1, dict(wall='BrickPale', frame='Black', roof='curve', arch=.4, trim='StoneDark'), 23, height=4.6, floor='Parquet', inner='In0', parts=[(7, 8, 1.05)], doorw=2.4, panel='FabricRed', rear=('R', 13.4), blind=((-1, 0), (-1, 1), (-1, 2), (-1, 3)))
    signboard(s, 'PALESTRA DEL CORSO', 3.75, 10, 'NeonRed', size=.72, h=.95)
    for x in (-8.6, 8.6):
        s.ball((x, 3.5, -.45), (.42, .5, .36), 'Red', 18, 12); s.cyl((x, 3.0, -.45), (x, 2.8, -.45), .3, 'White', n=16)
    back(s, 20, 7.2, 17, 3, 4.6, 'NeonGreen', ('R', 13.4))
    lamps(s, [(-6, 3.5), (0, 3.5), (6, 3.5), (-6, 10), (0, 10), (6, 10), (-6, 14), (0, 14), (6, 14)], 4.4)
    out.append(s)
    s = shell('Club', 20, 22, 1, dict(wall='Purple', frame='Gold', roof='flat', base='MarbleDark', trim='StoneDark'), 24, height=4.8, floor='MarbleDark', inner='Black', parts=[(8, 8, 1.05)], doorw=2.4, panel=None, rear=('B', 8.6))
    signboard(s, 'CLUB LUNA ROSSA', 3.9, 10.4, 'NeonPink', size=.82, h=1.1)
    s.cyl((0, 8.4, -.5), (0, 8.4, -.75), 1.6, 'NeonRed', n=40); s.cyl((.65, 8.65, -.5), (.65, 8.65, -.8), 1.35, 'Purple', n=40)
    for x in (-9.4, 9.4):
        for k in range(3):
            s.box((x, 1.9 + k * 0, -.2 - k * .1), (.5 - k * .14, 3.6, .1), ['Black', 'NeonPink', 'NeonCyan'][k], .02)
    # primo piano vestito: lesene scure coi tubi al neon, losanghe, cornice luminosa
    for k in range(7):
        x = max(-9.85, min(9.85, -10 + k * 10 / 3)); s.box((x, 6.55, -.06), (.3, 3.3, .14), 'Notte', .02)
        for q, c in ((-.07, 'NeonPink'), (.07, 'NeonCyan')):
            s.cyl((x + q, 5.1, -.15), (x + q, 7.95, -.15), .018, c, n=6)
    for k in range(6):
        x = -10 + (k + .5) * 10 / 3
        for dy, c in ((8.18, 'NeonPink'),):
            s.tube([(x - 1.35, dy, -.12), (x, dy - .0, -.12), (x + 1.35, dy, -.12)], .02, c, 5)
        q = [(x, 5.42), (x + .5, 5.16), (x, 4.9), (x - .5, 5.16)]; s.prism(q, -.1, -.02, 'Notte', 'z'); s.tube([(a, b, -.12) for a, b in q + q[:1]], .016, 'NeonGold', 5)
    s.box((0, .02, -2), (2.2, .03, 4), 'FeltRed')
    for x in (-1.4, 1.4):
        for z in (-3.7, -2.2, -.8):
            s.lathe((x, 0, z), [(.18, 0), (.03, .06), (.03, .9), (.07, .95)], 'Gold', 12)
        s.tube([(x, .86 - .14 * abs(m.sin(i * m.pi / 6)), -3.7 + i * .24) for i in range(13)], .022, 'Red', 6)
    back(s, 20, 8.2, 22, 4, 4.8, 'NeonPink', ('B', 8.6))
    lamps(s, [(-6, 11), (0, 11), (6, 11), (-6, 15), (0, 15), (6, 15), (-6, 19), (6, 19)], 4.6)
    out.append(s)
    out.append(palace())
    return out


PALACE = dict(w=30, d=24, h=4.6, x=13.1, z0=5, z1=11.9)


def palace():
    """Il casino' dei giocatori: tre piani percorribili, scale vere, insegna col nome scelto."""
    M = Mesh('Palace')
    w, d, h, sx, z0, z1 = (PALACE[k] for k in ('w', 'd', 'h', 'x', 'z0', 'z1'))
    rng = random.Random(3)
    for k in range(3):
        with M.at(0, k * h, 0):
            holes = [(0, 0, 3.6, 3, 0)] if k == 0 else [(0, .7, 4.2, 3.1, .35)]
            holes += [(x, .7, 2.6, 3.1, .35) for x in (-12.2, -8.4, -4.6, 4.6, 8.4, 12.2)]
            wall(M, w, h, holes, 'Wall9', .34)
            for cx, y0, hw, hh, _ in holes[1 if k == 0 else 0:]:
                M.box((cx, y0 + hh / 2, .18), (hw, hh, .02), 'Pane')
                for q in (-1, 0, 1):
                    M.box((cx + q * hw / 2, y0 + hh / 2, .16), (.08, hh, .12), 'Gold', .01)
                M.box((cx, y0 + 2.2, .16), (hw, .07, .12), 'Gold', .01)
                M.box((cx, y0 - .08, -.05), (hw + .3, .14, .4), 'Marble', .03)
            for s in (-1, 1):
                M.box((s * (w / 2 - .14), h / 2, d / 2), (.28, h, d), 'Wall9')
                M.box((s * (w / 2 - .31), h / 2, d / 2), (.06, h - .3, d - .6), 'HallWall5')
                M.box((s * (w / 2 - .36), .5, d / 2), (.05, 1, d - .8), 'MarbleDark', .01)
                M.box((s * (w / 2 - .4), h - .5, d / 2), (.06, .07, d - 1), 'NeonGold')
            M.box((0, h / 2, d - .14), (w, h, .28), 'Wall9')
            M.box((0, h / 2, d - .31), (w - .6, h - .3, .06), 'HallWall5')
            M.box((0, h - .5, d - .4), (w - 1, .07, .06), 'NeonGold')
            M.box((0, h - .02, -.12), (w + .3, .3, .4), 'Marble', .06)
            M.box((0, h - .26, -.2), (w, .06, .06), 'NeonGold')
            for x in (-14.4, -10.3, -6.5, -2.7, 2.7, 6.5, 10.3, 14.4):
                M.cyl((x, .1, -.3), (x, h - .2, -.3), .2, 'Marble', .17, 16)
                M.lathe((x, h - .5, -.3), [(.18, 0), (.32, .22), (.34, .3)], 'Gold', 16)
                M.lathe((x, 0, -.3), [(.32, 0), (.3, .14), (.2, .22)], 'Gold', 16)
        for x, z in ((-7, 7), (0, 7), (7, 7), (-7, 16), (0, 16), (7, 16)):
            M.lathe((x, k * h + h - .42, z), [(.55, 0), (.5, .16), (.1, .2)], 'Gold', 18); M.ball((x, k * h + h - .42, z), (.42, .1, .42), 'Bulb', 16, 6)
    M.box((0, .02, d / 2), (w - .4, .05, d - .4), 'Marble')
    M.box((0, .05, d / 2 - 2), (3.4, .03, d - 8), 'FeltRed')
    M.box((0, 3 * h - .1, d / 2), (w - .3, .2, d - .3), 'White')
    # solai con il vano scala
    for k, s in ((1, 1), (2, -1)):
        y = k * h
        hole = (sx - 1.35, z0 + 1.5, w / 2 - .3, z1)
        rest = [(-(w / 2 - .3), .3, w / 2 - .3, hole[1]), (-(w / 2 - .3), hole[3], w / 2 - .3, d - .3), (-(w / 2 - .3), hole[1], hole[0], hole[3])]
        for a, c, b, e in rest:
            if s < 0:
                a, b = -b, -a
            M.box(((a + b) / 2, y - .15, (c + e) / 2), (b - a, .24, e - c), 'White')
            M.box(((a + b) / 2, y - .02, (c + e) / 2), (b - a, .04, e - c), 'HallFloor5')
            M.solid(((a + b) / 2, y - .13, (c + e) / 2), (b - a, .26, e - c))
        # rampa
        n = 23
        for i in range(n):
            t, r = (i + 1) * h / n, (z1 - z0) / n
            z = z0 + (i + .5) * r
            M.box((s * sx, y - h + t - .06, z), (2.4, .12, r + .03), 'Marble', .01)
            M.box((s * sx, y - h + t + .004, z), (1.6, .012, r + .03), 'FeltRed')
            M.box((s * sx, y - h + t - .03, z - r / 2 - .01), (2.4, .03, .02), 'Gold')
            M.solid((s * sx, y - h + t / 2, z), (2.5, t, r))
        for x in (-1.2, 1.2):
            M.cyl((s * sx + x, y - h + .95, z0 + .1), (s * sx + x, y + .95, z1), .045, 'Gold', n=9)
            for i in range(0, n, 3):
                t = (i + 1) * h / n
                M.cyl((s * sx + x, y - h + t, z0 + (i + .5) * (z1 - z0) / n), (s * sx + x, y - h + t + .85, z0 + (i + .5) * (z1 - z0) / n), .022, 'Gold', n=6)
        x = s * (sx - 1.4)
        M.box((x, y + .5, (hole[1] + z1) / 2), (.08, .95, z1 - hole[1]), 'Pane'); M.cyl((x, y + 1, hole[1]), (x, y + 1, z1), .045, 'Gold', n=9)
        M.solid((x, y + .55, (hole[1] + z1) / 2), (.14, 1.1, z1 - hole[1]))
        M.cyl((x, y + 1, hole[1]), (s * (w / 2 - .35), y + 1, hole[1]), .045, 'Gold', n=9); M.box((s * sx, y + .5, hole[1]), (2.6, .95, .08), 'Pane')
        M.solid((s * sx, y + .55, hole[1]), (3, 1.1, .14))
    # involucro
    for s in (-1, 1):
        M.solid((s * (w / 2 - .17), 1.5 * h, d / 2), (.36, 3 * h, d))
        M.solid((s * (w / 4 + .9), 1.5 * h, .17), (w / 2 - 1.8, 3 * h, .36))
    M.solid((0, 1.5 * h, d - .17), (w, 3 * h, .36)); M.solid((0, 1.5 * h + 1.5, .17), (3.6, 3 * h - 3, .36))
    M.solid((0, 3 * h + .3, d / 2), (w, .8, d))
    # attico, dadi giganti, portale
    y = 3 * h
    M.box((0, y + .2, d / 2), (w + .5, .4, d + .5), 'Marble', .08)
    for s in (-1, 1):
        for q in range(9):
            M.cyl((s * (w / 2), y + .4, 1 + q * 2.75), (s * (w / 2), y + 1.2, 1 + q * 2.75), .05, 'Gold', n=6)
        M.cyl((s * w / 2, y + 1.2, 0), (s * w / 2, y + 1.2, d), .05, 'Gold', n=6)
        with M.at(s * 9, y + 2.6, 9, s * 28):
            M.box((0, 0, 0), (4, 4, 4), 'Red' if s > 0 else 'White', .5)
            c = 'White' if s > 0 else 'Black'
            for a, b in ((-1, -1), (1, 1), (0, 0), (-1, 1), (1, -1)):
                M.ball((a * 1.05, b * 1.05, -2.0), (.36, .36, .07), c, 14, 6)
            for b in (-1, 0, 1):
                M.ball((-2.0 * 1, b * 1.0, -b * 1.0), (.07, .36, .36), c, 14, 6); M.ball((2.0, b * 1.0, b), (.07, .36, .36), c, 14, 6)
    M.lathe((0, y + .4, 12), [(5.2, 0), (5.3, .4), (5, 1.2), (4.1, 3), (2.4, 4.5), (.3, 5.2), (.12, 6.4)], 'Gold', 44)
    M.lathe((0, y + .35, 12), [(5.5, 0), (5.5, .5), (5.2, .5)], 'Marble', 44)
    M.box((0, y + 1.75, -.35), (15.5, 2.5, .35), 'Black', .1)
    for q in (.42, 3.08):
        M.cyl((-7.8, y + q, -.55), (7.8, y + q, -.55), .06, 'NeonGold', n=8)
    for i in range(26):
        for q in (.6, 2.9):
            M.ball((-7.5 + i * .6, y + q, -.55), .07, 'Bulb', 7, 5)
    M.prism([(-3.4, -4.2), (3.4, -4.2), (4, -.2), (-4, -.2)], 3.3, 3.7, 'Red')
    M.prism([(-3.5, -4.3), (3.5, -4.3), (4.1, -.2), (-4.1, -.2)], 3.68, 3.78, 'Gold')
    for i in range(9):
        M.ball((-3.2 + i * .8, 3.27, -4.15), .08, 'Bulb', 7, 5)
    for s in (-1, 1):
        M.cyl((s * 3, 0, -3.9), (s * 3, 3.3, -3.9), .16, 'Gold', n=14); M.solid((s * 3, 1.6, -3.9), (.36, 3.2, .36))
    M.box((0, .03, -2.4), (3, .04, 4.6), 'FeltRed')
    return M


def letters():
    """Alfabeto per l'insegna: un oggetto per carattere, base a y=0."""
    out = []
    for c in 'ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789':
        M = Mesh('L_' + c)
        M.text(c, (0, 0, 0), 1.9, 'NeonGold', .16)
        out.append(M)
    return out


PANEL = dict(Osteria='Wood', Lotto='FrameBlue', Robi='WoodDark', Farmacia='Cream', Barber='Cream', Market='FrameGreen', Cafe='WoodDark', Pawn='WoodDark', Fashion='Cream', Jewel='Cream')


def locali():
    out = venues()
    # botteghe: tutte con interno vero
    for name, w, d, fl, st, title, neon, floor, inner, seed, cloth in (
            ('Osteria', 8, 8, 2, dict(wall='Wall1', frame='FrameGreen', shutters='FrameGreen', roof='gable', balcony=True, base='Stone'), 'OSTERIA', 'NeonGold', 'Parquet', 'In5', 31, 'FabricRed'),
            ('Lotto', 8, 8, 2, dict(wall='BrickDark', frame='Frame', roof='flat', bay=True, short=True, arch=.35), 'LOTTO', 'NeonGold', 'Tiles', 'In0', 32, 'FabricGreen'),
            ('Robi', 8, 8, 2, dict(wall='Wall3', frame='FrameBrown', shutters='WoodDark', roof='mansard', arch=.3, quoins=True), 'ROBIVECCHI', 'Bulb', 'Parquet', 'In6', 33, 'FabricBlue'),
            ('Farmacia', 8, 8, 2, dict(wall='BrickPale', frame='FrameGreen', roof='curve', balcony=True), 'FARMACIA', 'NeonGreen', 'Marble', 'In7', 34, 'FabricCream'),
            ('Barber', 9, 9, 1, dict(wall='Wall7', frame='Frame', roof='flat', shutters='FrameBlue'), 'BARBIERE', 'NeonRed', 'TilesDark', 'In8', 35, 'FabricBlue')):
        s = shell(name, w, d, fl, st, seed, floor=floor, inner=inner, doorw=1.5, dx=0, panel=PANEL[name])
        # l'insegna sta fra le mensole dei balconi, mai dietro
        signboard(s, title, 3.18, min(3.7 if st.get('balcony') else w - 1.2, len(title) * .52 + .6), neon, size=.5)
        for q in (-1, 1):
            awning(s, q * (w / 4 + .35), 2.8, w / 2 - 1.4, cloth, 'FabricCream', 1.0)
        lamps(s, [(-w * .22, 2.6), (w * .22, 2.6), (0, 5.6)], 3.5)
        out.append(s)
    for name, w, d, fl, st, title, neon, floor, inner, seed in (
            ('Market', 10, 10, 2, dict(wall='Wall6', frame='Green', roof='flat'), 'MINIMARKET', 'NeonGreen', 'Tiles', 'In0', 7),
            ('Cafe', 10.5, 10, 2, dict(wall='Wall0', frame='FrameBrown', roof='hip', shutters='FrameBrown', balcony=True), 'CAFFÈ LUNA', 'Bulb', 'Parquet', 'In1', 8),
            ('Pawn', 10.5, 10, 2, dict(wall='BrickPale', frame='Black', roof='flat', arch=.35), 'BANCO DEI PEGNI', 'NeonGold', 'Parquet', 'In2', 9),
            ('Fashion', 10, 10, 3, dict(wall='Wall7', frame='Black', roof='mansard', arch=.35, quoins=True), 'ELEGANZA', 'NeonPink', 'Marble', 'In3', 10),
            ('Jewel', 8, 10, 3, dict(wall='Wall5', frame='Gold', roof='curve', balcony=True), 'GIOIELLI', 'NeonCyan', 'MarbleDark', 'In4', 11)):
        s = shell(name, w, d, fl, st, seed, floor=floor, inner=inner, parts=[(7.6, w * .28, 1)] if name in ('Market', 'Cafe') else (), panel=PANEL[name])
        signboard(s, title, 3.18, min(w - 1.5, len(title) * .52 + .6), neon, size=.5)
        if name in ('Cafe', 'Market', 'Fashion'):
            c = {'Cafe': 'FabricGreen', 'Market': 'FabricRed', 'Fashion': 'FabricDark'}[name]
            for q in (-1, 1):
                awning(s, q * (w / 4 + .35), 2.8, w / 2 - 1.5, c, 'FabricCream', 1.1)
        lamps(s, [(a * w * .24, b) for a in (-1, 1) for b in (2.8, 6)], 3.5)
        out.append(s)
    # concessionaria: salone basso con pensilina curva
    s = shell('Cars', 17, 12, 0, dict(wall='White', frame='Steel', roof='flat'), 12, height=4.4, floor='TilesDark', inner='In0', doorw=3.6, panel=None)
    s.box((0, .0475, 6), (16.6, .015, 11.6), 'TilesDark')   # piastrelle sopra il lastricato della strada in salita
    s.box((0, 4.5, 6), (17.3, .3, 12.3), 'White', .1)
    prof = [(-3, 4.7), (-2.6, 5.2), (-1, 5.5), (2, 5.3), (6, 4.9), (12, 4.6), (12, 4.45), (-2.6, 4.45)]
    s.prism(prof, -9, 9, 'Red', 'x')
    s.text('AUTO SPRINT', (0, 4.98, -2.95), .85, 'White', .1)
    for x in (-8, 8):
        s.cyl((x, 0, -2.2), (x, 4.6, -2.2), .13, 'Chrome', n=14); s.lathe((x, 0, -2.2), [(.3, 0), (.3, .08), (.16, .2)], 'Grafite', 20)
    # fascia a scacchi da traguardo, filo di neon sotto la pensilina, bandierine e saette ai lati dell'ingresso
    for i in range(44):
        for k in range(2):
            s.box((-8.38 + i * .39, 3.62 + k * .2, -.02), (.39, .2, .05), 'Black' if (i + k) % 2 else 'White')
    s.cyl((-8.6, 4.4, -2.62), (8.6, 4.4, -2.62), .035, 'NeonRed', n=7); s.cyl((-8.6, 3.5, -.06), (8.6, 3.5, -.06), .025, 'NeonCyan', n=7)
    for q in (-1, 1):
        bandierine(s, (q * .1, 4.38, -2.3), (q * 8, 4.38, -2.3), 14, .42); s.prism([(q * 2.5, 3.2), (q * 2.1, 3.2), (q * 2.35, 1.9), (q * 2.12, 1.9), (q * 2.5, .5), (q * 2.44, 1.55), (q * 2.68, 1.55)], -.1, -.02, 'Rosso', 'z')
    lamps(s, [(a, b) for a in (-5, 0, 5) for b in (3.5, 8)], 4.2)
    out.append(s)
    # commissariato
    s = house('Police', 13, 11, 1, dict(wall='Wall9', frame='FrameBlue', roof='flat', arch=.3, quoins=True, base='StoneDark', door='FrameBlue'), 77)
    signboard(s, 'POLIZIA', 3.35, 4, 'NeonCyan', 'Blue', size=.55, cx=1)
    for x in (-3.9, -6.1):
        s.cyl((x, 2.6, -.4), (x, 2.75, -.4), .05, 'Iron')
        s.ball((x, 2.95, -.4), .2, 'Screen')
    out.append(s)
    out.append(casino_royal())
    return out
