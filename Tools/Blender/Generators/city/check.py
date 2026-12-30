"""Verifica la planimetria: percorsi liberi, mete raggiungibili, interazioni accessibili."""
import collections, json, math as m, pathlib, sys
P = pathlib.Path(__file__).resolve().parents[4]
d = json.loads((P / 'Assets/Resources/City/Layout.json').read_text())
N, S = d['nodes'], d['solids']
body = [s for s in S if s['sz'] == .3 and 70 < s['x'] < 135 or s['y'] + s['sy'] / 2 > .5 and s['y'] - s['sy'] / 2 < 1.6 and not (70 < s['x'] < 132 and s['sz'] in (12.2, 1.6))]
cell = collections.defaultdict(list)
for s in body:
    a = m.radians(s['r'])
    ex = abs(s['sx'] / 2 * m.cos(a)) + abs(s['sz'] / 2 * m.sin(a)) + .4
    ez = abs(s['sx'] / 2 * m.sin(a)) + abs(s['sz'] / 2 * m.cos(a)) + .4
    for i in range(int((s['x'] - ex) // 4), int((s['x'] + ex) // 4) + 1):
        for j in range(int((s['z'] - ez) // 4), int((s['z'] + ez) // 4) + 1):
            cell[i, j].append((s, m.cos(a), m.sin(a)))


def hit(x, z, r):
    for s, c, k in cell.get((int(x // 4), int(z // 4)), ()):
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
        s = hit(x, z, .22)
        if s:
            bad += 1
            print('OSTACOLO', [round(q, 1) for q in (a['x'], a['z'], b['x'], b['z'])], 'a', round(x, 1), round(z, 1), 'solido', [round(s[q], 1) for q in ('x', 'z', 'sx', 'sz')])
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
        if e in seen or not -72 < e[0] * q < 272 or not -60 < e[1] * q < 112 or hit(e[0] * q, e[1] * q, .3):
            continue
        seen.add(e); todo.append(e)
for a in d['acts']:
    if a['y'] > 3:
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
wet = sum(1 for a, b in seen if 76 < a * q < 126 and b * q < 14 and not any(abs(b * q - z) < 1.6 for z in (-12, -20)))
if wet:
    bad += 1
    print('SI CAMMINA SULL\'ACQUA', wet)
x = [a * q for a, _ in seen]; z = [b * q for _, b in seen]
if min(x) < -68 or max(x) > 266 or min(z) < -55 or max(z) > 106:
    bad += 1
    print('CONFINE APERTO')
print('area', round(min(x)), round(max(x)), round(min(z)), round(max(z)), 'celle', len(seen), 'zone', len([z for z in zones if len(z) > 20]), 'problemi', bad)
sys.exit(bad > 0)
