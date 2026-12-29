"""HUSTLE 0.4 | Genera modelli, texture, materiali e planimetria della citta'.

python city04.py            solo cio' che e' cambiato
python city04.py --shots    aggiunge i provini in Tools/Blender/Previews/City
Funziona con `pip install bpy==5.3.1` o con blender --background --python city04.py --
"""
import hashlib, json, pathlib, sys
H = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(H / 'city'))
import bpy
import buildings, kit, people, plan, preview, props, surfaces
from kit import to_blender

P = surfaces.P
OUT = surfaces.OUT / 'Models'
cache = P / 'Logs/city04.cache'
cache.parent.mkdir(exist_ok=True)


def digest(*names):
    return hashlib.sha256(b''.join((H / 'city' / n).read_bytes() for n in names) + bpy.app.version_string.encode()).hexdigest()


def export(objs, path):
    for o in bpy.data.objects:
        o.select_set(o in objs)
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.export_scene.fbx(filepath=str(path), use_selection=True, bake_space_transform=True, add_leaf_bones=False, bake_anim=False, mesh_smooth_type='OFF', use_mesh_modifiers=False, use_triangles=True)


old = json.loads(cache.read_text()) if cache.exists() else {}
new = dict(surf=digest('surfaces.py'), build=digest('kit.py', 'buildings.py'), prop=digest('kit.py', 'props.py', 'plan.py'), people=digest('kit.py', 'people.py'), solids=old.get('solids', {}))
surfaces.folder_metas()
if old.get('surf') != new['surf'] or not (surfaces.OUT / 'Mats/Wall0.mat').exists():
    surfaces.textures()
    surfaces.materials()
S = new['solids']
tris = {}


def bake(M):
    preview.clear()
    o = M.build(surfaces.blender)
    S[M.name] = [[round(q, 4) for q in s] for s in M.solids]
    export([o], OUT / f'{M.name}.fbx')
    surfaces.model_meta(OUT / f'{M.name}.fbx')
    tris[M.name] = sum(len(f) - 2 for f in M.f)
    if M.name not in ('Mountains', 'Forest', 'Ground'):
        assert max(o.dimensions) < 60, (M.name, o.dimensions)


if old.get('build') != new['build']:
    for M in buildings.palazzi() + buildings.locali():
        bake(M)
cache.write_text(json.dumps({**old, 'surf': new['surf'], 'build': new['build'], 'solids': S}))
if old.get('prop') != new['prop']:
    for f in list(props.ALL.values()):
        bake(f())
    bake(plan.ground())
cache.write_text(json.dumps({**old, 'surf': new['surf'], 'build': new['build'], 'solids': S}))
if old.get('people') != new['people']:
    preview.clear()
    export([people.bank_hand(surfaces.blender)], OUT / 'Hand.fbx')
    surfaces.model_meta(OUT / 'Hand.fbx')
    preview.clear()
    export([people.forearm(surfaces.blender)], OUT / 'Forearm.fbx')
    surfaces.model_meta(OUT / 'Forearm.fbx')
    preview.clear()
    for n, c in dict(Cloth='394249', Trim='24262B', Ink='231B1C', Eye='F1E3D0', Pants='394352', Sole='BDB5A1', Hair='4A3020', Lip='7F2F27').items():
        surfaces.mat(n, c)
    export(people.extras(surfaces.blender), OUT / 'Extras.fbx')
    surfaces.model_meta(OUT / 'Extras.fbx')
L = plan.compose(S)
data = dict(items=L.items, solids=L.solids, nodes=L.nodes, links=[dict(a=a, b=b) for a, b in L.edges], places=L.places, acts=L.acts, spots=L.spots, lights=L.lights, mounts=L.mounts, cans=L.cans, parked=L.parked, loops=plan.lanes(), scene=[dict(x=x, z=z, sx=a, sz=b) for x, z, a, b in L.scene])
(surfaces.OUT / 'Layout.json').write_text(json.dumps(data, separators=(',', ':')))
(surfaces.OUT / 'Layout.json.meta').write_text('fileFormatVersion: 2\nguid: %s\nTextScriptImporter:\n  externalObjects: {}\n  userData: \n  assetBundleName: \n  assetBundleVariant: \n' % surfaces.guid('Layout.json'))
cache.write_text(json.dumps(new))
print('CITY items', len(L.items), 'solids', len(L.solids), 'nodes', len(L.nodes), 'spots', len(L.spots), 'tris', sum(tris.values()))
