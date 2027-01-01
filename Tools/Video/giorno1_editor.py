"""Day 1, la parte nell'editor: Blender vero (4.0, con finestra) ripreso fotogramma per fotogramma.

xvfb-run -s "-screen 0 1310x1920x24" blender --factory-startup --window-geometry 0 0 1310 1920 -P giorno1_editor.py -- cartella [secondi,secondi]
Il personaggio e' quello del gioco, montato un pezzo alla volta; il naso ha un cursore vero (chiave di forma).
"""
import json, os, pathlib, subprocess, sys
ARG = sys.argv[sys.argv.index('--') + 1:]
sys.argv = ['x']
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import bpy
from mathutils import Euler
from gente import *

OUT = pathlib.Path(ARG[0])
OUT.mkdir(parents=True, exist_ok=True)
FPS, DA, A = 24, 3.70, 17.30
TUTTO = json.loads((pathlib.Path(__file__).parent / 'Voce/giorno1/tempi.json').read_text())
W = {}
for b in TUTTO:
    for p, q in b['parole']:
        W.setdefault((b['n'], p.strip('.,!?').lower()), q)
IO = dict(hair=0, top=14, pants=1, style=0, tone=1, shoe=0, size=2)
GRIGIO = (.62, .62, .62, 1)


def molla(t, f=3.2, d=7):
    """Da 0 a 1 con rimbalzo."""
    return 0 if t <= 0 else 1 - m.exp(-d * t) * m.cos(2 * m.pi * f * t)


def passo(t, a, b):
    return smooth((t - a) / (b - a))


# ---- interfaccia
class NASO_PT(bpy.types.Panel):
    bl_space_type, bl_region_type, bl_category, bl_label, bl_order = 'VIEW_3D', 'UI', 'Tool', 'Character', 0

    def draw(self, c):
        col = self.layout.column(align=True)
        for p in ('p_head', 'p_ears', 'p_nose', 'p_brain'):
            col.prop(c.scene, p, slider=True)


for p, n, v in (('p_head', 'Head size', .5), ('p_ears', 'Ear size', .5), ('p_nose', 'Nose size', .12), ('p_brain', 'Brain size', .0)):
    setattr(bpy.types.Scene, p, bpy.props.FloatProperty(name=n, min=0, max=1, default=v))
for q_ in ('VIEW3D_PT_active_tool', 'VIEW3D_PT_active_tool_duplicate', 'VIEW3D_PT_tools_object_options', 'WORKSPACE_PT_main', 'WORKSPACE_PT_addons', 'VIEW3D_PT_view3d_lock', 'VIEW3D_PT_view3d_properties', 'VIEW3D_PT_view3d_cursor', 'VIEW3D_PT_collections', 'VIEW3D_PT_tools_object_options_transform', 'WORKSPACE_PT_custom_props', 'VIEW3D_PT_grease_pencil'):
    if hasattr(bpy.types, q_):
        bpy.utils.unregister_class(getattr(bpy.types, q_))
bpy.utils.register_class(NASO_PT)
pf = bpy.context.preferences
pf.view.show_splash, pf.view.ui_scale, pf.view.show_tooltips = False, 1.8, False
pf.view.show_navigate_ui = True

# ---- scena
s = bpy.context.scene
s.render.fps = FPS
cubo = bpy.data.objects['Cube']
k = Omino(0, 0, 0, 0, 'Stand', chi=IO, phase=1.1)
pezzi = []
for o, osso, off, bs in k.pieces:
    n = o.name.split('.')[0]
    gruppo = 'occhi' if n in ('Pupils', 'Lid0', 'Blink') else 'testa' if n.startswith('Head') else 'cuffia' if n == 'Beanie' else 'cappuccio' if n in ('HoodDown', 'Zip') else 'gambe' if osso[:3] in ('hip', 'kne', 'foo') else 'braccia' if osso[:3] in ('arm', 'elb') else 'corpo'
    for i, mt in enumerate(o.data.materials):
        h = mt.name[1:7]
        mt.diffuse_color = (*surfaces.linear(h)[:3], 1)
        mt.roughness = .6
    pezzi.append((o, osso, off, bs, gruppo, n))
testa = next(o for o, *_, n in pezzi if n.startswith('Head'))
# naso: chiave di forma che lo gonfia in avanti e in giu'
testa.shape_key_add(name='Basis')
sk = testa.shape_key_add(name='Nose size')
sk.slider_max = 10
Mw = C @ k.bones['head'] @ next(x[2] for x in pezzi if x[0] is testa) @ CI @ next(x[3] for x in pezzi if x[0] is testa)
Mi = Mw.inverted()
cen = Vector((0, -.150, 1.275))
for i, v in enumerate(testa.data.vertices):
    p = Mw @ v.co
    w = smooth((-.150 - p.y) / .03) * smooth((.062 - abs(p.x)) / .02) * smooth((1.325 - p.z) / .03) * smooth((p.z - 1.185) / .02)
    if w > 0:
        d = p - cen
        sk.data[i].co = Mi @ (p + w * Vector((d.x * .95, d.y * 2.5 - .004, d.z * .72 - .006)))
# trucco per la prova di tutto grigio
grigio = bpy.data.materials.new('Clay')
grigio.diffuse_color = GRIGIO
colori = {o.name: [mt for mt in o.data.materials] for o, *_ in pezzi}


def tinta_(o, colore):
    for i, mt in enumerate(colori[o.name]):
        o.data.materials[i] = mt if colore else grigio


GREZZO, STACCA = {}, [0]
NASCE = dict(testa=W['l3', 'head'], occhi=W['l3', 'head'] + .16, corpo=W['l3', 'body'], braccia=W['l3', 'body'] + .14, gambe=W['l3', 'legs'] - .12, cappuccio=W['l5', 'hoodie'] + .0, cuffia=W['l5', 'beanie'] + .02)
T_NO, T_GROSSO, T_PERF = W['l4', 'nah'], W['l4', 'bigger'], W['l4b', 'perfect']
T_COL, T_ANIMA, T_QUASI = W['l5', 'hoodie'], W['l6', 'animate'], W['l6b', 'almost']
T_CUBO, T_TESTA = W['l2', 'cube'], W['l3', 'head']


def finestra():
    w = bpy.context.window_manager.windows[0]
    a = next(q for q in w.screen.areas if q.type == 'VIEW_3D')
    return w, a, a.spaces[0], next(r for r in a.regions if r.type == 'WINDOW')


def vista(sp, giro, alto, dist, cx, cy, cz, lente=60):
    r = sp.region_3d
    r.view_perspective = 'PERSP'
    sp.lens = lente
    r.view_location = (cx, cy, cz)
    r.view_rotation = Euler((m.radians(90 - alto), 0, m.radians(giro))).to_quaternion()
    r.view_distance = dist


def seleziona(*ob):
    for o in s.objects:
        if o.select_get():
            o.select_set(False)
    for o in ob:
        if not o.hide_get():
            o.select_set(True)
            bpy.context.view_layer.objects.active = o


modo = [None]


def modifica(o, si):
    """Entra ed esce dalla modifica mesh, quella vera coi vertici."""
    w, a, sp, r = finestra()
    if modo[0] == (o.name if si else None):
        return
    with bpy.context.temp_override(window=w, area=a, region=r):
        if bpy.context.mode != 'OBJECT':
            bpy.ops.object.mode_set(mode='OBJECT')
        if si:
            seleziona(o)
            bpy.ops.object.mode_set(mode='EDIT')
            bpy.ops.mesh.select_all(action='SELECT')
    modo[0] = o.name if si else None


def stato(t):
    w, a, sp, r = finestra()
    c = s.frame_start
    # ------ il cubo
    vivo = t < T_TESTA - .02
    cubo.hide_set(not vivo)
    if vivo:
        su = molla(t - DA - .12, 2.6, 6)
        g = molla(t - T_CUBO, 3.4, 7)
        if t < T_CUBO:
            cubo.scale = (.19 * su,) * 3 if su > 0 else (.0001,) * 3
        u = passo(t, 6.55, 7.05)
        if t >= T_CUBO:
            cubo.scale = (.19 - .03 * u + .05 * m.exp(-6 * (t - T_CUBO)) * m.sin(26 * (t - T_CUBO)),) * 2 + (.19 + .02 * u,)
        cubo.location = (0, 0, lerp(.9, 1.27, passo(t, 6.6, 7.1)))
        cubo.rotation_euler = (0, 0, 0)
    # ------ il personaggio
    anima = t >= T_ANIMA - .1
    k.over, k.cade, k.nod, k.turn, k.brow, k.lean, k.hop, k.speed = {}, 0, 0, 0, 0, 0, 0, 0
    braccia = passo(t, T_COL - .1, T_COL + .2) if False else 0
    tesi = {i: (0, -4, 0, (i * 2 - 1) * 74) for i in (0, 1)}            # posa a T, come ogni modello appena nato
    if not anima:
        k.over = tesi
        k.nod = 0
        if T_PERF - .1 < t < T_COL - .5:
            k.brow = .8
    q = t - T_ANIMA
    x, yaw = 0, 0
    if anima and t < T_QUASI + .62:                                        # l'animazione va storta
        v = passo(q, .1, .5)
        k.over = {0: (900 * v * q, -4, 40 * m.sin(q * 30), -74 + 500 * q * v), 1: (-700 * v * q, -90 * abs(m.sin(q * 21)), 0, 74)}
        k.nod, k.turn = 0, 1150 * max(0, q - .25) * v
        k.lean = 30 * m.sin(q * 17) * v
        k.hop = .12 * abs(m.sin(q * 19)) * v
        k.brow = 1
        if t > T_QUASI - .22:                                              # si blocca cosi', storto
            z = T_QUASI - .22 - T_ANIMA
            k.over = {0: (150, -100, 0, -60), 1: (-60, -120, 0, 120)}
            k.turn, k.lean, k.hop, k.nod = 180, -24, .05, 0
    elif anima:                                                            # e poi cammina davvero, da sbruffone
        k.speed = 1.15
        k.nod, k.brow, k.turn = -4, -.5, 0
    STACCA[0] = passo(t, T_QUASI - .5, T_QUASI - .22) if anima and t < T_QUASI + .62 else 0
    k.update(t)
    giu = s.p_nose
    for o, osso, off, bs, gr, n in pezzi:
        e = t - NASCE[gr]
        vis = e > 0 and k.bones[osso] is not None
        if gr == 'occhi' and n == 'Blink':
            vis = vis and k.bones['lids'] is not None and t > 9.3
        if o.hide_get() == vis:
            o.hide_set(not vis)
        if not vis:
            continue
        mw = C @ k.bones[osso] @ off @ CI @ bs
        if STACCA[0] and gr in ('testa', 'occhi', 'cuffia'):
            mw = Matrix.Translation((.1 * STACCA[0], 0, .24 * STACCA[0])) @ mw
        z = molla(e, 3.0, 7.5)
        if gr == 'cuffia':                                                 # cade dall'alto
            giu_ = max(0, 1 - e / .16) ** 1
            mw = Matrix.Translation((0, 0, .5 * giu_)) @ mw
            sq = 1 - .35 * m.exp(-9 * max(0, e - .16)) * m.cos(30 * max(0, e - .16)) if e > .16 else 1.15
            cz = mw.to_translation() * 0 + Vector((0, 0, 1.27))
            mw = Matrix.Translation(cz) @ Matrix.Diagonal((2 - sq, 2 - sq, sq, 1)) @ Matrix.Translation(-cz) @ mw
        elif z != 1 and e < 1.2 and not anima:
            ce = dict(testa=(0, 0, 1.27), occhi=(0, -.12, 1.33), corpo=(0, 0, .8), cappuccio=(0, 0, 1.0), braccia=(0, 0, 1.0), gambe=(0, 0, .6))[gr]
            ce = Vector(ce)
            mw = Matrix.Translation(ce) @ Matrix.Scale(max(.001, z), 4) @ Matrix.Translation(-ce) @ mw
        if n == 'Beanie' and False:
            pass
        o.matrix_world = mw
        col = t >= T_COL or (gr in ('testa', 'occhi') and t > W['l3', 'nose'] + .0)
        if GREZZO.get(o.name) != col:
            GREZZO[o.name] = col
            tinta_(o, col)
    # ------ il naso: un cursore vero
    naso = .12
    if t > W['l3', 'nose']:
        naso = .12 + .16 * molla(t - W['l3', 'nose'], 3, 7)
    if t > T_NO + .28:
        u = passo(t, T_NO + .28, T_GROSSO + .05) * .30 + passo(t, T_GROSSO + .08, T_GROSSO + .42) * .42
        naso = .28 + u
    if t > T_PERF + .35:
        naso = 1.0 - .68 * passo(t, T_PERF + .4, T_PERF + .75) if False else naso
    s.p_nose = min(1, naso)
    sk.slider_max = 10
    sc = max(0, naso - .12) * 2.7
    sk.value = sc if t < T_COL - .25 else lerp(sc, .62, passo(t, T_COL - .3, T_COL + .05))
    if t > T_COL:
        s.p_nose = .32
    # ------ modalita' modifica, per mezzo secondo alla volta
    if T_CUBO + .28 < t < T_TESTA - .30:
        modifica(cubo, True)
    elif T_TESTA + .05 < t < W['l3', 'body'] - .04:
        modifica(testa, True)
    else:
        modifica(testa, False)
    # ------ selezione: il contorno arancione
    if modo[0] is None:
        att, solo = [], False
        if vivo:
            att = [cubo] if t > T_CUBO - .55 else []
        elif t < T_COL - .1:
            if t > W['l3', 'nose'] - .05:
                att, solo = [testa], True
            else:
                att = [o for o, *_, gr, n in pezzi if 0 < t - NASCE[gr] < .34]
        elif t < T_ANIMA - .2:
            att = [o for o, *_, gr, n in pezzi if gr in ('cappuccio', 'cuffia') and 0 < t - NASCE[gr] < .4]
        seleziona(*att)
        if solo:                                                           # senza oggetto attivo il pannello mostra solo i cursori
            bpy.context.view_layer.objects.active = None
    # ------ ombreggiatura
    sh = sp.shading
    sh.type, sh.light, sh.color_type = 'SOLID', 'STUDIO', 'MATERIAL'
    sh.show_cavity, sh.cavity_type, sh.show_shadows, sh.shadow_intensity = True, 'BOTH', t > T_COL, .35
    sh.show_specular_highlight = True
    # ------ pannello laterale
    sp.show_region_ui = T_NO - .25 < t < T_COL - .25
    # ------ inquadratura, mossa a mano: parte, frena, riparte
    tr = 2.2 * m.sin(t * 1.7) + 1.1 * m.sin(t * 3.9 + 1)
    K = [  # secondo, giro, alto, distanza, x, y, z
        (DA, 75, 26, 3.4, 0, 0, .9), (DA + .7, 46, 20, 2.3, 0, 0, .9), (T_CUBO - .3, 36, 18, 2.7, 0, 0, .9), (T_CUBO + .25, 30, 16, 1.9, 0, 0, .95),
        (T_TESTA - .15, 24, 12, 1.7, 0, 0, 1.22), (T_TESTA + .25, 20, 8, 1.55, 0, 0, 1.22), (W['l3', 'body'] + .15, -12, 9, 2.9, 0, 0, .92), (W['l3', 'legs'], -26, 7, 3.9, 0, 0, .70),
        (W['l3', 'nose'] - .12, -30, 6, 3.8, 0, 0, .72), (W['l3', 'nose'] + .12, -34, 5, 1.35, -.02, -.05, 1.25), (T_NO + .2, -48, 4, 1.75, -.05, -.3, 1.22), (T_PERF - .15, -62, 3, 2.9, -.05, -.62, 1.16), (T_PERF + .25, -50, 3, 3.1, -.05, -.62, 1.16),
        (T_COL - .1, -12, 8, 3.3, 0, 0, .95), (W['l5', 'beanie'], 10, 8, 2.9, 0, 0, 1.02), (W['l5', 'beanie'] + .5, 16, 6, 2.7, 0, 0, 1.05), (T_ANIMA - .15, 4, 7, 3.3, 0, 0, .84), (T_QUASI - .1, -14, 8, 3.5, 0, 0, .90), (T_QUASI + .1, -20, 6, 2.9, 0, 0, 1.0), (T_QUASI + .5, -22, 6, 2.8, 0, 0, 1.0),
        (T_QUASI + .8, -38, 8, 3.2, 0, 0, .86), (A, -14, 9, 2.9, 0, 0, .88)]
    for p_, d_ in zip(K, K[1:]):
        if p_[0] <= t <= d_[0]:
            u = smooth((t - p_[0]) / (d_[0] - p_[0]))
            v = [lerp(x0, x1, u) for x0, x1 in zip(p_[1:], d_[1:])]
            break
    else:
        v = K[-1][1:] if t > K[0][0] else K[0][1:]
    vista(sp, v[0] + tr, v[1] + .5 * tr, v[2] * .66, *v[3:])
    # ------ barra del tempo
    s.frame_start, s.frame_end = 1, 48
    s.frame_current = 1 + int((q * 24) % 48) if anima else 1


n_ = [0]
ISTANTI = [float(q) for q in ARG[1].split(',')] if len(ARG) > 1 else None
TOT = [round(q * FPS) for q in ISTANTI] if ISTANTI else list(range(round(DA * FPS), round(A * FPS) + 1))


def prepara():
    w, a, sp, r = finestra()
    for o in list(bpy.data.objects):
        if o.type in ('LIGHT', 'CAMERA'):
            bpy.data.objects.remove(o)
    sp.overlay.show_cursor = False
    sp.overlay.show_object_origins = False
    sp.overlay.show_relationship_lines = False
    sp.overlay.show_text = True
    # chiavi vere nella barra del tempo
    vuoto = bpy.data.objects.new('HUSTLE_guy', None)
    s.collection.objects.link(vuoto)
    for f in (1, 7, 13, 19, 25, 31, 37, 43, 48):
        vuoto.location.x = .0001 * f
        vuoto.keyframe_insert('location', frame=f)
    vuoto.empty_display_size = .001


def giro():
    if n_[0] == 0:
        prepara()
    if n_[0] >= len(TOT) + 1:
        os._exit(0)
    f = TOT[max(0, n_[0] - 1)]                                             # il primo giro serve a scaldare
    w, a, sp, r = finestra()
    try:
        stato(f / FPS)
        for _ in range(3 if sp.show_region_ui or n_[0] < 2 or ISTANTI else 1):
            with bpy.context.temp_override(window=w):
                bpy.ops.wm.redraw_timer(type='DRAW_WIN_SWAP', iterations=1)
        if n_[0]:
            subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'x11grab', '-draw_mouse', '0', '-video_size', '1310x1920', '-i', os.environ['DISPLAY'], '-frames:v', '1', '-q:v', '2', str(OUT / f'{f:04d}.jpg')], check=True)
    except Exception:
        import traceback
        traceback.print_exc()
        sys.stdout.flush(), sys.stderr.flush()
        os._exit(3)
    n_[0] += 1
    return .001


bpy.app.timers.register(giro, first_interval=1.5)
