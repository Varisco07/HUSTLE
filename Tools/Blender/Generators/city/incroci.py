"""Oggetti uno dentro l'altro: confronta le sagome vere a tre altezze (caviglia, vita, testa). Trova anche i pali sottili che overlap.py non vede.
python incroci.py scena.blend [salva]
Con salva cerca per ogni oggetto spostabile il posto libero piu' vicino e lo scrive in ritocchi.json, che plan.py applica alla fine."""
import json, math as m, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import bpy
import numpy as np
from PIL import Image, ImageDraw
a = sys.argv[1:]; sys.argv = sys.argv[:1]; SALVA = 'salva' in a
bpy.ops.wm.open_mainfile(filepath=a[0])
d = json.loads((pathlib.Path(__file__).resolve().parents[4] / 'Assets/Resources/City/Layout.json').read_text())
SKIP = ('Meadow', 'Ground', 'Country', 'Mountains', 'Forest', 'Tunnel', 'Bridge', 'Raccordi', 'Waterfall', 'Cave', 'Rug', 'Splash', 'StringLights', 'Clothesline', 'Ivy', 'Bougain')
BANDS = ((.12, .5), (.7, 1.25), (1.6, 2.3)); cache = {}
# pezzi che stanno nella scena Unity del vicolo (Assets/Art/Models), non in Layout.json
VICOLO = [('Lamp', s * 3.54, z, 0) for s in (-1, 1) for z in (-10, 0, 10)] + [('Bin', 4.01, 5.05, -97), ('Bench', -3.86, 3, 90), ('Parcel', -3.83, -2.52, 90), ('Cover', -1.72, -2.9, 0), ('Cover', 1.72, 2.9, 0)]
FERMI = ('House', 'Tram', 'Skatepark', 'Pier', 'Bancomat', 'Counter', 'Bar', 'BoxingRing', 'MedShelf', 'BarberMirror', 'TreeBed', 'ParkingLot', 'FilaCinema', 'CasinoRoyal', 'Warehouse', 'Police')


CELL = .025
HOLLOW = ('House', 'Market', 'Cafe', 'Pawn', 'Fashion', 'Jewel', 'Laundry', 'Garage', 'Gym', 'Club', 'Barber', 'Pizzeria', 'Osteria', 'Lotto', 'Robi', 'Farmacia', 'Cars', 'Palace', 'CasinoRoyal', 'Cave', 'CinemaStella', 'Rotonda', 'Labirinto', 'Serra', 'Pollaio', 'Police', 'FerrisWheel', 'Domino', 'GasStation', 'Infill', 'Pergola', 'Altalena')


def shape(n):
    """Per ogni fascia: immagine di cio' che e' occupato (vuoti interni riempiti, salvo gli edifici) e i suoi punti."""
    if n in cache:
        return cache[n]
    V, F = [], []
    for o in bpy.data.collections[n].objects:
        if o.type == 'MESH':
            k = len(V); V += [tuple(o.matrix_world @ v.co) for v in o.data.vertices]; F += [[k + i for i in p.vertices] for p in o.data.polygons]
    V = np.array(V); V = np.c_[-V[:, 0], V[:, 2], -V[:, 1]]; out = []
    for lo, hi in BANDS:
        P = []
        for f in F:
            q = V[f]
            if q[:, 1].max() < lo or q[:, 1].min() > hi:
                continue
            e = []
            for u, v in zip(q, np.roll(q, -1, 0)):
                if lo <= u[1] <= hi:
                    e.append((u[0], u[2]))
                for y in (lo, hi):
                    if (u[1] - y) * (v[1] - y) < 0:
                        w = (y - u[1]) / (v[1] - u[1]); e.append((u[0] + (v[0] - u[0]) * w, u[2] + (v[2] - u[2]) * w))
            if len(e) > 1:
                P.append(e)
        if not P:
            out.append(None); continue
        A = np.array([c for e in P for c in e]); o = A.min(0) - 2 * CELL; w, h = (np.ceil((A.max(0) - o) / CELL).astype(int) + 3); im = Image.new('L', (int(w), int(h)), 0); g = ImageDraw.Draw(im)
        for e in P:
            c = [((x - o[0]) / CELL, (z - o[1]) / CELL) for x, z in e]
            g.polygon(c, fill=255, outline=255) if len(c) > 2 else g.line(c, fill=255)
        if not n.startswith(HOLLOW):
            ImageDraw.floodfill(im, (0, 0), 128); M = np.asarray(im) != 128
        else:
            M = np.asarray(im) > 0
        z, x = np.nonzero(M); out.append((o, M, np.c_[x, z] * CELL + o))
    cache[n] = out; return out


for n in {q[0] for q in VICOLO}:
    before = set(bpy.data.objects); bpy.ops.import_scene.fbx(filepath=str(pathlib.Path(__file__).resolve().parents[4] / f'Assets/Art/Models/{n}.fbx')); c = bpy.data.collections.new('Vicolo_' + n)
    for o in set(bpy.data.objects) - before:
        c.objects.link(o)
bpy.context.view_layer.update()
I = [i for i in d['items'] if i['m'] in bpy.data.collections and not i['m'].startswith(SKIP)] + [dict(p, s=1) for p in d['parked'] if p['m'] in bpy.data.collections] + [dict(m='Vicolo_' + n, x=x, y=.14, z=z, r=q, s=1) for n, x, z, q in VICOLO]
found = {}


def rot(i, s=1):
    c, k = m.cos(m.radians(i['r'])), m.sin(m.radians(i['r'])); return np.array(((c, k), (-k, c)))


R = [rot(i) for i in I]; C = np.array([(i['x'], i['z']) for i in I]); Y = np.array([i['y'] for i in I]); rad = []
for i in I:
    r = [np.abs(s[2]).max() * 1.42 for s in shape(i['m']) if s]; rad.append(max(r) * i.get('s', 1) if r else 0)
rad = np.array(rad)
for k in range(len(I)):
    for j in np.nonzero((np.hypot(*(C - C[k]).T) < rad + rad[k]) & (np.abs(Y - Y[k]) < .4))[0]:
        if j <= k:
            continue
        a, b = (k, j) if rad[k] < rad[j] else (j, k); e = []   # i punti del piu' piccolo dentro l'immagine del piu' grande
        for q in range(3):
            A, B = shape(I[a]['m'])[q], shape(I[b]['m'])[q]
            if not A or not B:
                e.append(0); continue
            sa, sb = I[a].get('s', 1), I[b].get('s', 1); w = (A[2] * sa) @ R[a].T + C[a] - C[b]; w = (w @ R[b]) / sb; c = ((w - B[0]) / CELL).round().astype(int); ok = (c >= 0).all(1) & (c[:, 0] < B[1].shape[1]) & (c[:, 1] < B[1].shape[0]); c = c[ok]; e.append(round(float(B[1][c[:, 1], c[:, 0]].sum()) * (CELL * sa) ** 2, 3))
        if max(e) > .003:
            found[k, j] = e
def hit(a, b, at):
    """Area di a, messo in at, dentro b (la peggiore delle tre fasce)."""
    w = 0
    for q in range(3):
        A, B = shape(I[a]['m'])[q], shape(I[b]['m'])[q]
        if A and B:
            sa, sb = I[a].get('s', 1), I[b].get('s', 1); c = (((((A[2] * sa) @ R[a].T + at - C[b]) @ R[b]) / sb - B[0]) / CELL).round().astype(int); ok = (c >= 0).all(1) & (c[:, 0] < B[1].shape[1]) & (c[:, 1] < B[1].shape[0]); c = c[ok]; w = max(w, float(B[1][c[:, 1], c[:, 0]].sum()) * (CELL * sa) ** 2)
    return w


if SALVA:
    import terrain
    from shapely.geometry import Point
    roads = terrain.unary_union([terrain.borgo_roads, terrain.riva_roads]); moved = []; N = {i: (n['x'], n['z']) for i, n in enumerate(d['nodes'])}
    from shapely.geometry import LineString
    lanes = STRtree_ = [LineString([N[l['a']], (N[l['b']][0] + .001, N[l['b']][1])]) for l in d['links']]; done = set()
    for (k, j), e in sorted(found.items(), key=lambda q: -max(q[1])):
        for u in sorted((k, j), key=lambda q: rad[q]):
            if u in done or I[u]['m'].startswith(HOLLOW + FERMI + ('Vicolo_', 'Car')) or max(e) < .008:
                continue
            near = [q for q in np.nonzero((np.hypot(*(C - C[u]).T) < rad + rad[u] + 1.4) & (np.abs(Y - Y[u]) < .4))[0] if q != u]; was = sum(hit(u, q, C[u]) if rad[u] <= rad[q] else hit(q, u, C[q]) for q in near); path0 = min(l.distance(Point(*C[u])) for l in lanes); best = None
            for ring in np.arange(.05, 1.45, .05):
                for g in range(24):
                    at = C[u] + ring * np.array((m.cos(g * m.tau / 24), m.sin(g * m.tau / 24)))
                    if roads.buffer(.3).contains(Point(*at)) != roads.buffer(.3).contains(Point(*C[u])) or min(l.distance(Point(*at)) for l in lanes) < min(path0, .75):
                        continue
                    old = C[u].copy(); s_ = 0
                    for q in near:
                        s_ += hit(u, q, at) if rad[u] <= rad[q] else 0
                        if rad[u] > rad[q]:
                            C[u] = at; s_ += hit(q, u, C[q]); C[u] = old
                        if s_ > .002:
                            break
                    if s_ <= .002:
                        best = at; break
                if best is not None:
                    break
            if best is not None:
                moved.append(dict(m=I[u]['m'], x=I[u]['x'], z=I[u]['z'], dx=round(float(best[0] - C[u][0]), 3), dz=round(float(best[1] - C[u][1]), 3))); C[u] = best; done.add(u); print('SPOSTO', moved[-1]); break
            print('RESTA', I[u]['m'], tuple(C[u]), round(was, 3))
    p = pathlib.Path(__file__).with_name('ritocchi.json'); old = [q for q in (json.loads(p.read_text()) if p.exists() else [])]; p.write_text('[\n' + ',\n'.join(json.dumps(q) for q in old + moved) + '\n]\n')
for (k, j), e in sorted(found.items(), key=lambda q: -max(q[1])):
    print('INCROCIO', I[k]['m'], I[j]['m'], (I[k]['x'], I[k]['z']), (I[j]['x'], I[j]['z']), *e)
print('TOTALE', len(found))
