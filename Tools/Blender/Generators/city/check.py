"""Verifica la planimetria: percorsi liberi, mete raggiungibili, interazioni accessibili."""
import collections, json, math as m, pathlib, sys
P = pathlib.Path(__file__).resolve().parents[4]
d = json.loads((P / 'Assets/Resources/City/Layout.json').read_text())
N, S = d['nodes'], d['solids']
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import terrain as T
import functools
level = functools.lru_cache(None)(lambda x, z: T.base(x, z) + (T.WALK if T.padded(x, z) else 0))
body = [s for s in S]
cell = collections.defaultdict(list)
for s in body:
    a = m.radians(s['r'])
    ex = abs(s['sx'] / 2 * m.cos(a)) + abs(s['sz'] / 2 * m.sin(a)) + .4
    ez = abs(s['sx'] / 2 * m.sin(a)) + abs(s['sz'] / 2 * m.cos(a)) + .4
    for i in range(int((s['x'] - ex) // 4), int((s['x'] + ex) // 4) + 1):
        for j in range(int((s['z'] - ez) // 4), int((s['z'] + ez) // 4) + 1):
            cell[i, j].append((s, m.cos(a), m.sin(a)))


def hit(x, z, r, y0=None):
    y0 = level(round(x * 2) / 2, round(z * 2) / 2) if y0 is None else y0
    for s, c, k in cell.get((int(x // 4), int(z // 4)), ()):
        if s['y'] + s['sy'] / 2 < y0 + .5 or s['y'] - s['sy'] / 2 > y0 + 1.6:
            continue
        dx, dz = x - s['x'], z - s['z']
        if abs(dx * c - dz * k) < s['sx'] / 2 + r and abs(dx * k + dz * c) < s['sz'] / 2 + r:
            return s
    return None


bad = 0
ends = {s['node'] for s in d['spots']}
near = {i: [] for i in range(len(N))}
for l in d['links']:
    a, b = N[l['a']], N[l['b']]
    near[l['a']].append(l['b']); near[l['b']].append(l['a'])
    L = m.hypot(a['x'] - b['x'], a['z'] - b['z'])
    n = max(1, int(L / .2))
    for k in range(n + 1):
        t = k / n
        if l['b'] in ends and (1 - t) * L < .7 or l['a'] in ends and t * L < .7:
            continue
        x, z = a['x'] + (b['x'] - a['x']) * t, a['z'] + (b['z'] - a['z']) * t
        s = hit(x, z, .22, a['y'] + (b['y'] - a['y']) * t)
        if s:
            bad += 1
            print('OSTACOLO', [round(q, 1) for q in (a['x'], a['z'], b['x'], b['z'])], 'a', round(x, 1), round(z, 1), 'solido', [round(s[q], 1) for q in ('x', 'z', 'sx', 'sz')])
            break
# pareti della superficie di collisione: nessun percorso le attraversa
walls = []
for h in d['hulls']:
    v, t_ = h['v'], h['t']
    for i in range(0, len(t_), 3):
        p = [v[k * 3:k * 3 + 3] for k in t_[i:i + 3]]
        lo, hi = min(q[1] for q in p), max(q[1] for q in p)
        nx, nz = (p[1][1] - p[0][1]) * (p[2][2] - p[0][2]) - (p[1][2] - p[0][2]) * (p[2][1] - p[0][1]), (p[1][0] - p[0][0]) * (p[2][1] - p[0][1]) - (p[1][1] - p[0][1]) * (p[2][0] - p[0][0])
        ny = (p[1][2] - p[0][2]) * (p[2][0] - p[0][0]) - (p[1][0] - p[0][0]) * (p[2][2] - p[0][2])
        if hi - lo > .45 and abs(ny) < .2 * m.hypot(nx, nz):
            a, b = max(((q, r) for q in p for r in p), key=lambda e: m.dist((e[0][0], e[0][2]), (e[1][0], e[1][2])))
            walls.append((a[0], a[2], b[0], b[2], lo, hi))
turn = lambda ax, az, bx, bz, cx, cz: (bx - ax) * (cz - az) - (bz - az) * (cx - ax)
for l in d['links']:
    a, b = N[l['a']], N[l['b']]
    y0, y1 = min(a['y'], b['y']), max(a['y'], b['y'])
    for x0, z0, x1, z1, lo, hi in walls:
        if max(x0, x1) < min(a['x'], b['x']) or min(x0, x1) > max(a['x'], b['x']) or max(z0, z1) < min(a['z'], b['z']) or min(z0, z1) > max(a['z'], b['z']):
            continue
        s, e = turn(a['x'], a['z'], b['x'], b['z'], x0, z0), turn(a['x'], a['z'], b['x'], b['z'], x1, z1)
        f, g = turn(x0, z0, x1, z1, a['x'], a['z']), turn(x0, z0, x1, z1, b['x'], b['z'])
        if s * e < 0 and f * g < 0:
            y = a['y'] + (b['y'] - a['y']) * f / (f - g)
            if hi > y + .4 and lo < y + 1.5:
                bad += 1
                print('MURO', [round(q, 1) for q in (a['x'], a['z'], b['x'], b['z'], y, lo, hi)])
                break
# ogni cittadina ha i suoi percorsi: nessun nodo isolato
seen, zones = set(), []
for i in range(len(N)):
    if i in seen:
        continue
    z, todo = {i}, [i]
    while todo:
        for j in near[todo.pop()]:
            if j not in z:
                z.add(j); todo.append(j)
    seen |= z
    zones.append(z)
for z in zones:
    if len(z) < 20 and not all(any(s['node'] == i and s['kind'] == 'clerk' for s in d['spots']) for i in z):
        bad += 1
        print('ISOLATO', [(N[i]['x'], N[i]['z']) for i in z][:4])
# il giocatore puo' camminare dalla caverna a ogni interazione, su griglia da 30 cm
q = .3
start = (0, round(-46 / q))
seen, todo = {start}, [start]
while todo:
    c = todo.pop()
    for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        e = (c[0] + a, c[1] + b)
        if e in seen or not -72 < e[0] * q < 340 or not -60 < e[1] * q < 112 or T.LAND.contains(T.Point(e[0] * q, e[1] * q)) is False or hit(e[0] * q, e[1] * q, .3):
            continue
        seen.add(e); todo.append(e)
for a in d['acts']:
    if a['y'] - level(a['x'], a['z']) > 2.4:
        continue
    k = int(a['reach'] / q) + 1
    x, z = round(a['x'] / q), round(a['z'] / q)
    if not any((x + i, z + j) in seen and m.hypot(i, j) * q < a['reach'] - .1 for i in range(-k, k + 1) for j in range(-k, k + 1)):
        bad += 1
        print('IRRAGGIUNGIBILE', a)
for c in d['cans']:
    x, z = round(c['x'] / q), round(c['z'] / q)
    if not any((x + i, z + j) in seen for i in range(-3, 4) for j in range(-3, 4)):
        bad += 1
        print('LATTINA', c)
x = [a * q for a, _ in seen]; z = [b * q for _, b in seen]
if min(x) < -68 or max(x) > 332 or min(z) < -55 or max(z) > 106:
    bad += 1
    print('CONFINE APERTO')
print('area', round(min(x)), round(max(x)), round(min(z)), round(max(z)), 'celle', len(seen), 'zone', len([z for z in zones if len(z) > 20]), 'problemi', bad)
sys.exit(bad > 0)
