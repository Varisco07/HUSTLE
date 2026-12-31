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
        if e in seen or not -72 < e[0] * q < 358 or not -60 < e[1] * q < 112 or T.LAND.contains(T.Point(e[0] * q, e[1] * q)) is False or hit(e[0] * q, e[1] * q, .3):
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
for f in d['finds']:   # ogni luogo da scoprire si raggiunge a piedi
    k = int(f['reach'] / q); x, z = round(f['x'] / q), round(f['z'] / q)
    if not any((x + i, z + j) in seen and m.hypot(i, j) * q < f['reach'] - 1 for i in range(-k, k + 1) for j in range(-k, k + 1)):
        bad += 1
        print('LUOGO CHIUSO', f)
for c in d['cans']:
    x, z = round(c['x'] / q), round(c['z'] / q)
    if not any((x + i, z + j) in seen for i in range(-3, 4) for j in range(-3, 4)):
        bad += 1
        print('LATTINA', c)
DEEP = dict(market=10, cafe=10, pawn=10, fashion=10, jewel=10, cars=12, osteria=8, lotto=8, robi=8, farmacia=8, barber=9, laundry=13, garage=16, pizzeria=18, gym=17, club=22, palace=24, royal=20)
WIDE = dict(market=10, cafe=10.5, pawn=10.5, fashion=10, jewel=8, cars=17, osteria=8, lotto=8, robi=8, farmacia=8, barber=9, laundry=12, garage=14, pizzeria=15, gym=20, club=20, palace=30, royal=34)
for p in d['places']:
    if p['id'] in DEEP:
        c, s = m.cos(m.radians(p['r'])), m.sin(m.radians(p['r']))
        hs = []
        for u in (-.45, 0, .45):
            for v in (.12, .5, .95):
                a, b = u * WIDE[p['id']], v * DEEP[p['id']]
                x_, z_ = p['x'] + a * c + b * s, p['z'] - a * s + b * c
                hs.append(T.base(x_, z_))
        if max(hs) - min(hs) > .05 or abs(hs[4] - p['y']) > .05:
            bad += 1
            print('IN SALITA', p['id'], round(min(hs), 2), round(max(hs), 2), p['y'])
way = T.unary_union([T.borgo_roads, T.riva_roads]).buffer(-.3)
for i in d['items']:
    if i['m'] in ('Ground', 'Country', 'Bridge', 'Tunnel', 'Cave', 'Mountains', 'Forest', 'Waterfall', 'Clothesline', 'NoteBuoy') or 100 < i['x'] < T.QUAY and i['z'] < 47.5:
        continue
    if way.contains(T.Point(i['x'], i['z'])):
        bad += 1
        print('SULLA STRADA', i['m'], i['x'], i['z'])
    if abs(i['x']) > 6 and i['x'] < T.EAST and i['y'] - T.base(i['x'], i['z']) > .5 and i['m'] in ('Lamp1', 'Lamp2', 'ParkBench', 'Planter', 'CafeSet', 'Umbrella', 'Kiosk', 'TreeA', 'TreeB', 'TreeC', 'TrashCan'):
        bad += 1
        print('SOSPESO', i['m'], i['x'], i['z'], i['y'])
for i in d['items']:
    if 100 < i['x'] < T.QUAY and i['z'] < 47.5 and i['m'] in ('Lamp1', 'ParkBench', 'Planter', 'CafeSet', 'Umbrella', 'Kiosk', 'Palm') and (i['y'] > .3 or not T.WHARF.contains(T.Point(i['x'], i['z']))):
        bad += 1
        print('BANCHINA', i['m'], i['x'], i['z'], i['y'])
x = [a * q for a, _ in seen]; z = [b * q for _, b in seen]
if min(x) < -68 or max(x) > 350 or min(z) < -55 or max(z) > 106:
    bad += 1
    print('CONFINE APERTO')
# porte sul retro: la strada dal marciapiede alla sala dev'essere libera, e ogni posto da gioco raggiungibile a piedi con tutto montato
HALL = dict(laundry=(12, 13, 8), garage=(14, 16, 8), pizzeria=(15, 18, 8), gym=(20, 17, 7), club=(20, 22, 8))
BULK = dict(slot=(.42, .42), blackjack=(1.15, .8), baccarat=(1.3, .8), dice=(1.35, .75), roulette=(1.4, .8), wheel=(.95, .4), bar=(1.6, .6), sofa=(1, .5), desk=(.85, .75), aquarium=(.9, .4), chandelier=None)
for r in d.get('rears', []):
    for a, b in zip(r['p'], r['p'][1:]):
        n = max(2, int(m.dist((a['x'], a['z']), (b['x'], b['z'])) / .2))
        for k in range(n + 1):
            q = (a['x'] + (b['x'] - a['x']) * k / n, a['z'] + (b['z'] - a['z']) * k / n); s = hit(*q, .24, r['y'] + T.WALK)
            if s:
                bad += 1; print('RETRO CHIUSO', r['place'], [round(c, 1) for c in q], s); break
    p = next(q for q in d['places'] if q['id'] == r['place']); w, e, z0 = HALL[r['place']]; C = .35; a = m.radians(p['r']); z0 += .4
    loc = lambda X, Z: ((X - p['x']) * m.cos(a) - (Z - p['z']) * m.sin(a), (X - p['x']) * m.sin(a) + (Z - p['z']) * m.cos(a))
    W, D = m.ceil(w / C), m.ceil((e - z0) / C); wall = set(); seats = []
    for q in d['mounts']:
        if q['place'] != r['place'] or q['kind'] == 'backdoor' or BULK.get(q['kind'], (.4, .4)) is None:
            continue
        cx, cz = loc(q['x'], q['z']); t = abs(m.sin(m.radians(q['r'] - p['r']))); bx, bz = BULK.get(q['kind'], (.4, .4)); hx, hz = bx + (bz - bx) * t + .24, bz + (bx - bz) * t + .24
        wall |= {(i, j) for i in range(W) for j in range(D) if abs((i + .5) * C - w / 2 - cx) < hx and abs(z0 + (j + .5) * C - cz) < hz}
        if q['kind'] in ('slot', 'blackjack', 'baccarat', 'dice', 'roulette', 'wheel'):
            f = m.radians(q['r'] - p['r']); o = {'slot': .95, 'wheel': 1.8}.get(q['kind'], 1.35); seats.append((q['kind'], cx - o * m.sin(f), cz - o * m.cos(f)))

    def cell_(x_, z_):
        i, j = min(W - 2, max(1, int((x_ + w / 2) / C))), min(D - 2, max(0, int((z_ - z0) / C)))
        return min(((abs(u) + abs(v), i + u, j + v) for u in range(-6, 7) for v in range(-6, 7) if 0 < i + u < W - 1 and 0 <= j + v < D - 1 and (i + u, j + v) not in wall), default=(99, 0, 0))
    go = cell_(*loc(r['p'][-1]['x'], r['p'][-1]['z']))[1:]; ok, todo = {go}, [go]
    while todo:
        i, j = todo.pop()
        for u, v in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            q = (i + u, j + v)
            if 0 < q[0] < W - 1 and 0 <= q[1] < D - 1 and q not in wall and q not in ok:
                ok.add(q); todo.append(q)
    for k, x_, z_ in seats:
        far, i, j = cell_(x_, z_)
        if (i, j) not in ok or far > 3:
            bad += 1; print('POSTO IRRAGGIUNGIBILE', r['place'], k, round(x_, 1), round(z_, 1), far)
print('area', round(min(x)), round(max(x)), round(min(z)), round(max(z)), 'celle', len(seen), 'zone', len([z for z in zones if len(z) > 20]), 'problemi', bad)
sys.exit(bad > 0)
