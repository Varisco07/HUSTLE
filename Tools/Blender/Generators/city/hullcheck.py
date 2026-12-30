"""Il suolo di collisione guarda in alto e coincide con la quota usata dal gioco (terrain.base = City.Ground)."""
import json, pathlib, random, sys
import numpy as np
import terrain as T
P = pathlib.Path(__file__).resolve().parents[4]
L = json.loads((P / 'Assets/Resources/City/Layout.json').read_text())
tri = []
for h in L['hulls']:
    v, t = np.array(h['v']).reshape(-1, 3), np.array(h['t']).reshape(-1, 3)
    n = np.cross(v[t[:, 1]] - v[t[:, 0]], v[t[:, 2]] - v[t[:, 0]])
    k = n[:, 1] > 1e-9
    tri.append((v[t[k, 0]], v[t[k, 1]], v[t[k, 2]]))
    print('in su', round(n[k, 1].sum() / 2), 'in giu', round(-n[~k, 1].sum() / 2), 'triangoli', len(t))
A, B, C = (np.concatenate([q[i] for q in tri]) for i in range(3))


def top(x, z):
    d = (B[:, 0] - A[:, 0]) * (C[:, 2] - A[:, 2]) - (C[:, 0] - A[:, 0]) * (B[:, 2] - A[:, 2])
    d = np.where(abs(d) < 1e-9, 1e-9, d)
    u = ((x - A[:, 0]) * (C[:, 2] - A[:, 2]) - (C[:, 0] - A[:, 0]) * (z - A[:, 2])) / d
    w = ((B[:, 0] - A[:, 0]) * (z - A[:, 2]) - (x - A[:, 0]) * (B[:, 2] - A[:, 2])) / d
    k = (u >= -1e-4) & (w >= -1e-4) & (u + w <= 1.0001)
    return (A[k, 1] + u[k] * (B[k, 1] - A[k, 1]) + w[k] * (C[k, 1] - A[k, 1])).max() if k.any() else None


r = random.Random(4)
empty = wrong = n = 0
for _ in range(2500):
    x, z = r.uniform(-64, 326), r.uniform(-50, 102)
    if T.WATER.buffer(1).contains(T.Point(x, z)) or 73 < x < 128 and z > 47 and abs(z - 66) > 5.5 or abs(x) < 6 and -27 < z < 18:
        continue
    walk = x > T.EAST or T.padded(x, z) or 70 < x < 140.3 and 4.5 < abs(z - 22) < 6.1 or 74 < x < 127.4 and 4.55 < abs(z - 66) < 5.9
    y, e = top(x, z), T.base(x, z) + (T.WALK if walk else 0)
    n += 1
    if y is None:
        if x > 72 or z > 27:
            empty += 1; print('VUOTO', round(x, 1), round(z, 1))
    elif abs(y - e) > .3:
        wrong += 1; print('QUOTA', round(x, 1), round(z, 1), round(float(y), 2), round(e, 2))
print('punti', n, 'vuoti', empty, 'quote diverse', wrong)
sys.exit(empty + wrong > 0)
