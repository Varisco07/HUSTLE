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
import buildings, folk, icons, kit, people, plan, preview, props, surfaces, terrain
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
new = dict(surf=digest('surfaces.py', 'etichette.py'), build=digest('kit.py', 'buildings.py'), prop=digest('kit.py', 'props.py', 'terrain.py'), people=digest('kit.py', 'people.py', 'folk.py'), icons=digest('kit.py', 'icons.py'), solids=old.get('solids', {}), hulls=old.get('hulls', {}))
surfaces.folder_metas()
if old.get('surf') != new['surf'] or not (surfaces.OUT / 'Mats/Wall0.mat').exists():
    surfaces.textures()
    surfaces.materials()
S, HULL = new['solids'], new['hulls']
tris = {}


def faces_up(name):
    """Unity scarta le facce viste da dietro: suolo e montagne devono guardare in alto."""
    for o in bpy.data.objects:
        for i, s in enumerate(o.data.materials):
            q = [p.normal.z * p.area for p in o.data.polygons if p.material_index == i]
            if s.name in ('Asphalt', 'Soil', 'Alpine', 'Snow') or name == 'Mountains':
                assert sum(q) > (-1 if name == 'Country' else 0), (name, s.name, 'facce rovesciate')



AIR = ('DiscoFaro', 'DiscoInsegna', 'DiscoBarra', 'DiscoPalla', 'ShowPiume', 'ShowFrange', 'ShowBracciale', 'ShowPiumeOro', 'ShowCorona', 'ShowVentaglio', 'ShowTacco', 'FisarFianco', 'FisarMantice') + tuple(f'Meadow{i}' for i in range(131)) + tuple('Wheel' + q for q in ('', 'City', 'Sport', 'Wire', 'Off', 'Van', 'Lux', 'Bus')) + ('CanFlat', 'CanBent', 'Cicca', 'Pacchetto', 'Cartone', 'FairCan', 'Fiche1', 'Fiche5', 'Fiche25', 'Fiche100', 'Fiche500', 'Bicchiere', 'PallinaRossa', 'PaleMulino', 'LampadaFaro', 'RaggioFaro', 'CloudB', 'CloudC', 'QuayArch', 'QuayArchB', 'QuayArchC', 'FairMallet', 'FairPuck', 'Bougainvillea', 'LottoDrum', 'RouletteHub', 'Chip', 'Dado', 'SlotLever', 'Stall', 'Drum', 'FerrisRim', 'FerrisCabin', *('Food_' + k for k in icons.FOOD), 'Waterfall', 'Splash', 'TreeBed', 'Stoop', 'Bush', 'Clothesline', 'Ivy', 'Posters', 'Graffiti', 'Beam', 'Beacon', 'Arrow', 'Cloud', 'Rug', 'PaintingA', 'PaintingB', 'WallShelf', 'WallClock', 'OpenSign', 'StringLights', 'Chandelier', 'Coin', 'Bill', 'Can', 'Pigeon', 'PigeonWing', 'Wheel', 'Card', 'CardAce', 'CardQueen', 'Door', 'DanceFloor', 'PunchBag', 'ParkingLot', 'Umbrella', 'NoteBuoy', 'Yacht', 'FishingBoat', 'Boat', 'Mountains', 'Forest', 'Ground', 'Country', 'Skateboard', 'Parcel2', 'CarClassic', 'CarSport', 'CarCity', 'CarSedan', 'CarTaxi', 'CarPolice', 'Pickup', 'Van', 'Bus', 'Scooter')


STAGE = ('Ground', 'Country', 'Cave', 'Mountains', 'Forest', 'Tunnel', 'Bridge', 'Waterfall', 'CasinoRoyal', 'Palace', 'FerrisWheel', 'Windmill', 'Beam', 'Crane')


def bake(M):
    preview.clear()
    o = M.build(surfaces.blender)
    if M.name in ('Ground', 'Country', 'Cave', 'Mountains'):
        faces_up(M.name)
    S[M.name] = [[round(q, 4) for q in s] for s in M.solids]
    if M.hull:
        used = sorted({i for f in M.hull for i in f})
        ix, pts, vs = {}, {}, []
        for i in used:
            k = tuple(round(c, 3) for c in M.v[i])
            if k not in pts:
                pts[k] = len(vs); vs.append(k)
            ix[i] = pts[k]
        extra = []
        for q, f in M.ghosts:
            b = len(vs); vs += [tuple(p) for p in q]
            extra += [b + i for k in range(1, len(f) - 1) for i in (f[0], f[k + 1], f[k])]
        # Unity: il lato solido e' quello con cross(b-a, c-a) uscente, opposto a Blender
        HULL[M.name] = dict(v=[c for p in vs for c in p], t=[ix[i] for f in M.hull for k in range(1, len(f) - 1) for i in (f[0], f[k + 1], f[k])] + extra)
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
    # controfigura leggera per la distanza: stessa sagoma, un quinto dei triangoli
    far = OUT / f'{M.name}_far.fbx'
    if tris[M.name] > 5000 and M.name not in STAGE and not M.name.startswith(('Meadow', 'Food_')) and not M.name.endswith('Table') and (M.name.startswith('Wheel') or M.name not in AIR):
        md = o.modifiers.new('d', 'DECIMATE'); md.ratio = .34 if M.name.startswith(('House', 'Osteria', 'Lotto', 'Robi', 'Farmacia', 'Market', 'Cafe', 'Pawn', 'Fashion', 'Jewel', 'Cars', 'Gym', 'Club', 'Barber', 'Garage', 'Pizzeria', 'Laundry')) else .17
        g = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(o.evaluated_get(g)); me.name = M.name + '_far'
        q = bpy.data.objects.new(M.name + '_far', me); q.matrix_world = o.matrix_world; bpy.context.scene.collection.objects.link(q)
        export([q], far); surfaces.model_meta(far)
    elif far.exists():
        far.unlink(); far.with_name(far.name + '.meta').unlink(missing_ok=True)
    if M.name not in ('Mountains', 'Forest', 'Ground', 'Beam', 'Country', 'Bridge', 'Tunnel', 'Waterfall', 'Raccordi'):
        assert max(o.dimensions) < (80 if M.name.startswith('Meadow') else 60), (M.name, o.dimensions)


if old.get('build') != new['build']:
    for M in buildings.palazzi() + buildings.locali():
        bake(M)
if old.get('build') != new['build']:
    preview.clear()
    export([q.build(surfaces.blender) for q in buildings.letters()], OUT / 'Letters.fbx')
    surfaces.model_meta(OUT / 'Letters.fbx')
cache.write_text(json.dumps({**old, 'surf': new['surf'], 'build': new['build'], 'solids': S, 'hulls': HULL}))
# ogni arredo si rifa' solo se cambia la sua funzione, un aiuto comune o la primitiva
import inspect
shared = digest('kit.py') + ''.join(inspect.getsource(v) for k, v in sorted(vars(props).items()) if inspect.isfunction(v) and k not in props.ALL and v.__module__ == 'props')
# i luoghi e i pezzi degli angoli hanno aiutanti propri: se cambia uno di quelli si rifanno anche loro
helpers = {n: ''.join(inspect.getsource(v) + (repr(getattr(sys.modules[n], 'MAZE', '')) if k == 'block' else '') for k, v in sorted(vars(sys.modules[n]).items()) if inspect.isfunction(v) and k not in props.ALL and v.__module__ == n) for n in ('wonders', 'angoli', 'negozi', 'luoghi', 'gioco', 'festa', 'interni', 'arredi', 'giardino', 'disco')}
new['each'] = {k: hashlib.sha256((shared + helpers.get(f.__module__, '') + inspect.getsource(f) + (digest('terrain.py') if k in ('Bridge', 'Tunnel', 'Mountains', 'Forest', 'Waterfall') else '')).encode()).hexdigest() for k, f in props.ALL.items()}
for k, f in props.ALL.items():
    if old.get('each', {}).get(k) != new['each'][k]:
        bake(f())
        done = {**old.get('each', {}), k: new['each'][k]}
        old['each'] = done
        cache.write_text(json.dumps({**old, 'surf': new['surf'], 'build': new['build'], 'solids': S, 'hulls': HULL}))
# cibi e telefono da tenere in mano: gli stessi delle icone
new['food'] = digest('kit.py', 'icons.py', 'negozi.py')
if old.get('food') != new['food']:
    for k in icons.FOOD:
        M = getattr(icons, icons.FOOD[k])()
        M.name = 'Food_' + k
        bake(M)
if old.get('prop') != new['prop']:
    bake(plan.ground())
    bake(plan.country())
cache.write_text(json.dumps({**old, 'surf': new['surf'], 'build': new['build'], 'prop': new['prop'], 'each': new['each'], 'food': new['food'], 'solids': S, 'hulls': HULL}))
if old.get('people') != new['people']:
    preview.clear()
    export([people.bank_hand(surfaces.blender)], OUT / 'Hand.fbx')
    surfaces.model_meta(OUT / 'Hand.fbx')
    people.raw_hand(OUT.parent / 'Hand.bytes'); people.folk_hand(OUT.parent / 'ManoGente.bytes'); (OUT.parent / 'Hand.bytes.meta').write_text((surfaces.OUT / 'Layout.json.meta').read_text().replace(surfaces.guid('Layout.json'), surfaces.guid('Hand.bytes')))
    preview.clear()
    export([people.forearm(surfaces.blender)], OUT / 'Forearm.fbx')
    surfaces.model_meta(OUT / 'Forearm.fbx')
    preview.clear()
    export([people.forearm_bare(surfaces.blender)], OUT / 'ForearmBare.fbx')
    surfaces.model_meta(OUT / 'ForearmBare.fbx')
    preview.clear()
    for n, c in dict(folk.FIXED, **folk.DYED).items():
        surfaces.mat(n, c)
    export(folk.extras(surfaces.blender), OUT / 'Extras.fbx')
    surfaces.model_meta(OUT / 'Extras.fbx')
import felts
felts.draw()
if '--fast' in sys.argv:
    new['icons'] = old.get('icons')  # le icone si rifanno a parte
elif old.get('icons') != new['icons']:
    icons.render(surfaces.OUT / 'Icons')
L = plan.compose(S)
plan.wonders(L)
plan.corners(L)
plan.species(L)
plan.backs(L)
plan.retouch(L)
plan.litter(L)
plan.tunnel_lights(L)
# prati: dipendono da quello che e' stato piazzato, quindi si seminano per ultimi
for M in plan.meadows(L):
    k = hashlib.sha256((repr([[round(c, 3) for c in p] for p in M.v[::7]]) + str(len(M.f))).encode()).hexdigest()
    if old.get('mead', {}).get(M.name) != k:
        bake(M)
    new.setdefault('mead', {})[M.name] = k
def posed(h, i):
    """Superficie che fa da collisione, portata dove sta l'oggetto."""
    import math; a = math.radians(i['r']); c, k = math.cos(a), math.sin(a); v = h['v']; out = []
    for n in range(0, len(v), 3):
        x, y, z = (q * i['s'] for q in v[n:n + 3]); out += [round(i['x'] + x * c + z * k, 3), round(i['y'] + y, 3), round(i['z'] - x * k + z * c, 3)]
    return dict(v=out, t=h['t'])


data = dict(items=L.items, solids=L.solids, nodes=L.nodes, links=[dict(a=a, b=b) for a, b in L.edges], places=L.places, acts=L.acts, spots=L.spots, lights=L.lights, mounts=L.mounts, cans=L.cans, finds=L.finds, rears=L.rears, parked=L.parked, loops=plan.lanes(), lane=[round(float(c), 2) for p in plan.terrain.LANE for c in p], pads=[dict(k=k, y=y, p=[round(c, 2) for q in g.exterior.coords[:-1] for c in q], h=[round(c, 2) for r in g.interiors for q in r.coords[:-1] for c in q]) for g, k, y in plan.PADS], stairs=[dict(x0=g.bounds[0], z0=g.bounds[1], x1=g.bounds[2], z1=g.bounds[3], a=a, b=b, h=h) for g, a, b, h in terrain.STAIRS.values()], hulls=[HULL[k] for k in ('Ground', 'Country', 'Bridge', 'Tunnel')] + [posed(HULL[i['m']], i) for i in L.items if i['m'] == 'Skatepark'], signals=[{k: round(v, 3) if isinstance(v, float) else v for k, v in s.items()} for s in plan.signals()])
from shapely.geometry import box
_sea = terrain.WATER.union(box(96, 38.6, 106, 57)).difference(terrain.unary_union([box(80, 38.6, 95.8, 60), box(106.2, 38.6, 122, 60), box(74, 43.5, 82, 60), box(120, 43.5, 128, 60), terrain.MOLE] + [box(x - 1.8, 15.8, x + 1.8, 28.2) for x in (86, 114)]))
_sea = max(terrain.parts(_sea), key=lambda g: g.area).simplify(.15)
data['water'] = [round(c, 2) for q in _sea.exterior.coords[:-1] for c in q]
data['piers'] = [round(c, 2) for h in _sea.interiors for c in h.bounds]
(surfaces.OUT / 'Layout.json').write_text(json.dumps(data, separators=(',', ':')))
(surfaces.OUT / 'Layout.json.meta').write_text('fileFormatVersion: 2\nguid: %s\nTextScriptImporter:\n  externalObjects: {}\n  userData: \n  assetBundleName: \n  assetBundleVariant: \n' % surfaces.guid('Layout.json'))
cache.write_text(json.dumps(new))
import atlas
atlas.draw(data)
print('CITY items', len(L.items), 'solids', len(L.solids), 'nodes', len(L.nodes), 'spots', len(L.spots), 'tris', sum(tris.values()))
