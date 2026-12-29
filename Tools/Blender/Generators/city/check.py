"""Verifica la planimetria: percorsi liberi, mete raggiungibili, interazioni accessibili."""
import json, math as m, pathlib, sys
P = pathlib.Path(__file__).resolve().parents[4]
d = json.loads((P / 'Assets/Resources/City/Layout.json').read_text())
N, S = d['nodes'], d['solids']
body = [s for s in S if s['y'] + s['sy'] / 2 > .5 and s['y'] - s['sy'] / 2 < 1.6]

body += [dict(y=1, sy=2, r=0, **s) for s in d['scene']]


def hit(x, z, r):
    for s in body:
        a = m.radians(s['r'])
        dx, dz = x - s['x'], z - s['z']
        u, v = dx * m.cos(a) - dz * m.sin(a), dx * m.sin(a) + dz * m.cos(a)
        if abs(u) < s['sx'] / 2 + r and abs(v) < s['sz'] / 2 + r:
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
            print('OSTACOLO', l, round(x, 1), round(z, 1), s)
            break
seen, todo = {0}, [0]
while todo:
    for j in near[todo.pop()]:
        if j not in seen:
            seen.add(j); todo.append(j)
for i in range(len(N)):
    clerk = any(s['node'] == i and s['kind'] == 'clerk' for s in d['spots'])
    if i not in seen and not clerk:
        bad += 1
        print('ISOLATO', i, N[i], [s for s in d['spots'] if s['node'] == i])
# il giocatore puo' camminare dalla caverna a ogni interazione, su griglia da 25 cm
q = .25
start = (0, round(-54.5 / q))
seen, todo = {start}, [start]
while todo:
    c = todo.pop()
    for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        e = (c[0] + a, c[1] + b)
        if e in seen or abs(e[0] * q) > 70 or not -70 < e[1] * q < 122 or hit(e[0] * q, e[1] * q, .3):
            continue
        seen.add(e); todo.append(e)
for a in d['acts']:
    if not any((x * q - a['x']) ** 2 + (z * q - a['z']) ** 2 < (a['reach'] - .1) ** 2 for x, z in seen):
        bad += 1
        print('IRRAGGIUNGIBILE', a)
for c in d['cans']:
    if not any((x * q - c['x']) ** 2 + (z * q - c['z']) ** 2 < 1.4 for x, z in seen):
        bad += 1
        print('LATTINA', c)
x = [a * q for a, _ in seen]; z = [b * q for _, b in seen]
print('area', min(x), max(x), min(z), max(z), 'celle', len(seen), 'problemi', bad)
if max(map(abs, x)) > 66 or min(z) < -62 or max(z) > 116:
    bad += 1
    print('CONFINE APERTO')
sys.exit(bad > 0)
