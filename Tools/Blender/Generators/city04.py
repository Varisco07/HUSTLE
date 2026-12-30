"""HUSTLE 0.4 | Genera modelli, texture, materiali e planimetria della citta'.

python city04.py --fast     senza rifare le icone
python city04.py            solo cio' che e' cambiato
python city04.py --shots    aggiunge i provini in Tools/Blender/Previews/City
Funziona con `pip install bpy==5.3.1` o con blender --background --python city04.py --
"""
import hashlib, json, pathlib, sys
H = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(H / 'city'))
import bpy
import buildings, icons, kit, people, plan, preview, props, surfaces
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
new = dict(surf=digest('surfaces.py'), build=digest('kit.py', 'buildings.py'), prop=digest('kit.py', 'props.py', 'plan.py'), people=digest('kit.py', 'people.py'), icons=digest('kit.py', 'icons.py'), solids=old.get('solids', {}))
surfaces.folder_metas()
if old.get('surf') != new['surf'] or not (surfaces.OUT / 'Mats/Wall0.mat').exists():
    surfaces.textures()
    surfaces.materials()
S = new['solids']
tris = {}


def faces_up(name):
    """Unity scarta le facce viste da dietro: suolo e montagne devono guardare in alto."""
    for o in bpy.data.objects:
        for i, s in enumerate(o.data.materials):
            q = [p.normal.z * p.area for p in o.data.polygons if p.material_index == i]
            if s.name in ('Asphalt', 'Soil', 'Alpine', 'Snow') or name == 'Mountains':
                assert sum(q) > 0, (name, s.name, 'facce rovesciate')



AIR = ('Clothesline', 'Ivy', 'Posters', 'Graffiti', 'Beam', 'Beacon', 'Arrow', 'Cloud', 'Rug', 'PaintingA', 'PaintingB', 'WallShelf', 'WallClock', 'OpenSign', 'StringLights', 'Chandelier', 'Coin', 'Bill', 'Can', 'Pigeon', 'PigeonWing', 'Wheel', 'Card', 'CardAce', 'CardQueen', 'Door', 'DanceFloor', 'PunchBag', 'ParkingLot', 'Umbrella', 'NoteBuoy', 'Yacht', 'FishingBoat', 'Boat', 'Mountains', 'Forest', 'Ground', 'Country', 'Skateboard', 'Parcel2', 'CarClassic', 'CarSport', 'CarCity', 'CarSedan', 'CarTaxi', 'CarPolice', 'Pickup', 'Van', 'Bus', 'Scooter')


def bake(M):
    preview.clear()
    o = M.build(surfaces.blender)
    if M.name in ('Ground', 'Country', 'Cave', 'Mountains'):
        faces_up(M.name)
    S[M.name] = [[round(q, 4) for q in s] for s in M.solids]
    if not M.solids and M.name not in AIR:
        # nessun volume dichiarato: un cilindro squadrato attorno alla parte che si tocca davvero
        v = [p for p in M.v if .25 < p[1] < 1.25]
        if v:
            a, b, c, e = min(p[0] for p in v), max(p[0] for p in v), min(p[2] for p in v), max(p[2] for p in v)
            if max(b - a, e - c) < 6:
                S[M.name] = [[round((a + b) / 2, 3), .7, round((c + e) / 2, 3), round(max(.12, b - a), 3), 1.4, round(max(.12, e - c), 3), 0]]
    export([o], OUT / f'{M.name}.fbx')
    surfaces.model_meta(OUT / f'{M.name}.fbx')
    tris[M.name] = sum(len(f) - 2 for f in M.f)
    if M.name not in ('Mountains', 'Forest', 'Ground', 'Beam', 'Country', 'Bridge', 'Tunnel'):
        assert max(o.dimensions) < 60, (M.name, o.dimensions)


if old.get('build') != new['build']:
    for M in buildings.palazzi() + buildings.locali():
        bake(M)
if old.get('build') != new['build']:
    preview.clear()
    export([q.build(surfaces.blender) for q in buildings.letters()], OUT / 'Letters.fbx')
    surfaces.model_meta(OUT / 'Letters.fbx')
cache.write_text(json.dumps({**old, 'surf': new['surf'], 'build': new['build'], 'solids': S}))
if old.get('prop') != new['prop']:
    for f in list(props.ALL.values()):
        bake(f())
    bake(plan.ground())
    bake(plan.country())
cache.write_text(json.dumps({**old, 'surf': new['surf'], 'build': new['build'], 'solids': S}))
if old.get('people') != new['people']:
    preview.clear()
    export([people.bank_hand(surfaces.blender)], OUT / 'Hand.fbx')
    surfaces.model_meta(OUT / 'Hand.fbx')
    preview.clear()
    export([people.forearm(surfaces.blender)], OUT / 'Forearm.fbx')
    surfaces.model_meta(OUT / 'Forearm.fbx')
    preview.clear()
    for n, c in dict(people.FIXED, Under='EFE8DE', Shoe='EFE8DE', Hat='3A3A40', Lapel='394249', Stripe='26252B', Skirt='26252B', Cloth='394249', Trim='26252B', Pants='394352', Hair='4A3020', Lip='C97E52').items():
        surfaces.mat(n, c)
    export(people.extras(surfaces.blender), OUT / 'Extras.fbx')
    surfaces.model_meta(OUT / 'Extras.fbx')
if '--fast' in sys.argv:
    new['icons'] = old.get('icons')  # le icone si rifanno a parte
elif old.get('icons') != new['icons']:
    icons.render(surfaces.OUT / 'Icons')
L = plan.compose(S)
data = dict(items=L.items, solids=L.solids, nodes=L.nodes, links=[dict(a=a, b=b) for a, b in L.edges], places=L.places, acts=L.acts, spots=L.spots, lights=L.lights, mounts=L.mounts, cans=L.cans, parked=L.parked, loops=plan.lanes(), pads=[dict(x0=a, z0=c, x1=b, z1=d) for a, c, b, d in plan.PADS], signals=[{k: round(v, 3) if isinstance(v, float) else v for k, v in s.items()} for s in plan.signals()])
(surfaces.OUT / 'Layout.json').write_text(json.dumps(data, separators=(',', ':')))
(surfaces.OUT / 'Layout.json.meta').write_text('fileFormatVersion: 2\nguid: %s\nTextScriptImporter:\n  externalObjects: {}\n  userData: \n  assetBundleName: \n  assetBundleVariant: \n' % surfaces.guid('Layout.json'))
cache.write_text(json.dumps(new))
import atlas
atlas.draw(data)
print('CITY items', len(L.items), 'solids', len(L.solids), 'nodes', len(L.nodes), 'spots', len(L.spots), 'tris', sum(tris.values()))
