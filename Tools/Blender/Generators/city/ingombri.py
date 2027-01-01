"""Confronta la sagoma vera di ogni oggetto, all'altezza del corpo, col volume di collisione: dove si entra nel modello e dove si sbatte nel vuoto.

python ingombri.py [nomi...]
"""
import json, math as m, pathlib, sys
import numpy as np
nomi = sys.argv[1:]; sys.argv = sys.argv[:1]
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import props
from shapely.geometry import Polygon, box
from shapely.affinity import rotate, translate
from shapely.ops import unary_union
L = json.loads((pathlib.Path(__file__).resolve().parents[4] / 'Assets/Resources/City/Layout.json').read_text()); usati = {}
for i in L['items']:
    usati[i['m']] = usati.get(i['m'], 0) + 1
righe = []
for n in nomi or sorted(usati):
    if n not in props.ALL or n.startswith(('Meadow', 'Mountains', 'Forest', 'Tunnel', 'Bridge', 'Waterfall', 'Cave', 'Rug', 'StringLights', 'Splash')):
        continue
    M = props.ALL[n](); V = np.array(M.v); pezzi = []
    if not M.solids:
        continue
    for f in M.f:   # solo cio' che sta fra ginocchio e testa
        q = V[list(f)]
        if q[:, 1].max() < .4 or q[:, 1].min() > 1.6:
            continue
        p = Polygon(q[:, [0, 2]])
        if p.is_valid and p.area > 1e-5:
            pezzi.append(p.buffer(.01))
        else:
            from shapely.geometry import LineString
            pezzi.append(LineString(q[:, [0, 2]]).buffer(.02))
    if not pezzi:
        continue
    forma = unary_union(pezzi).buffer(.05).buffer(-.05); forma = unary_union([Polygon(g.exterior) for g in (forma.geoms if hasattr(forma, 'geoms') else [forma])])
    pieno = unary_union([translate(rotate(box(-sx / 2, -sz / 2, sx / 2, sz / 2), -r, origin=(0, 0)), x, z) for x, y, z, sx, sy, sz, r in M.solids if y + sy / 2 > .4 and y - sy / 2 < 1.6] or [box(0, 0, 0, 0)])
    dentro = forma.difference(pieno.buffer(.12)).area; vuoto = pieno.difference(forma.buffer(.15)).area
    righe.append((max(dentro, vuoto), n, round(dentro, 2), round(vuoto, 2), usati.get(n, 0)))
for q in sorted(righe, reverse=True)[:45]:
    print(f'{q[1]:16} si entra {q[2]:6}  si sbatte {q[3]:6}  copie {q[4]}')
