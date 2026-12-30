"""Cerca i punti da cui si puo' cadere senza trovare un muro o una ringhiera. python drops.py"""
import json, math as m, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import terrain
from shapely.geometry import Point, box
from shapely.strtree import STRtree
L = json.loads((pathlib.Path(__file__).resolve().parents[4] / 'Assets/Resources/City/Layout.json').read_text())
S = [s for s in L['solids'] if s['sy'] > .3]
rect = []
for s in S:
    a = m.radians(s['r']); c, k = m.cos(a), m.sin(a)
    from shapely.geometry import Polygon
    rect.append(Polygon([(s['x'] + u * c + v * k, s['z'] - u * k + v * c) for u, v in ((-s['sx'] / 2, -s['sz'] / 2), (s['sx'] / 2, -s['sz'] / 2), (s['sx'] / 2, s['sz'] / 2), (-s['sx'] / 2, s['sz'] / 2))]))
T = STRtree(rect)
STEP = .5
H = {}


def h(i, j):
    if (i, j) not in H:
        x, z = i * STEP, j * STEP
        H[i, j] = -1.5 if terrain.WATER.contains(Point(x, z)) else terrain.base(x, z)
    return H[i, j]


def guarded(x, z, y):
    q = Point(x, z).buffer(.62)
    return any(rect[k].intersects(q) and S[k]['y'] + S[k]['sy'] / 2 > y + .55 and S[k]['y'] - S[k]['sy'] / 2 < y + .9 for k in T.query(q))


out = []
x0, x1 = (int(a) for a in sys.argv[1:3]) if len(sys.argv) > 2 else (-60, 284)
for i in range(int(x0 / STEP), int(x1 / STEP)):
    for j in range(int(-54 / STEP), int(100 / STEP)):
        for a, b in ((1, 0), (0, 1)):
            p, q = h(i, j), h(i + a, j + b)
            if abs(p - q) > .55:
                x, z = (i + a / 2) * STEP, (j + b / 2) * STEP
                if not guarded(x, z, max(p, q)):
                    out.append((x, z, max(p, q), abs(p - q)))
group = []
for o in out:
    g = next((g for g in group if any(m.dist(o[:2], k[:2]) < 1.3 for k in g)), None)
    g.append(o) if g else group.append([o])
for g in sorted(group, key=len, reverse=True):
    xs, zs = [o[0] for o in g], [o[1] for o in g]
    print('VUOTO', len(g), 'x', min(xs), max(xs), 'z', min(zs), max(zs), 'salto', round(max(o[3] for o in g), 2))
print('tratti senza protezione', len(group))
