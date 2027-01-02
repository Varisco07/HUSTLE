"""Day 2, la parte nell'editor: Blender vero (4.0, con finestra) ripreso fotogramma per fotogramma.

xvfb-run -s "-screen 0 1310x1920x24" blender --factory-startup --window-geometry 0 0 1310 1920 -P giorno2_editor.py -- cartella [secondi,secondi]
Il pupazzo di ieri, a pezzi, diventa un corpo solo (pelle.py); poi la fiche nasce da un cilindro.
"""
import json, os, pathlib, subprocess, sys
ARG = sys.argv[sys.argv.index('--') + 1:]
sys.argv = ['x', '--', 'x', 'x', 'x']
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import bpy
from mathutils import Euler
from pelle import *
from giorno1_citta import naso_grande

OUT = pathlib.Path(ARG[0])
OUT.mkdir(parents=True, exist_ok=True)
FPS = 30
TUTTO = json.loads((pathlib.Path(__file__).parent / 'Voce/giorno2/tempi.json').read_text())
W = {}
for b in TUTTO:
    for p, q in b['parole']:
        W.setdefault((b['n'], p.strip('.,!?').lower()), q)
IO = dict(hair=0, top=14, pants=1, style=0, tone=1, shoe=0, size=2)
DA, A = W['l2', 'yesterday'] - .08, W['l4', 'now'] - .06
DA2, A2 = W['l5', 'next'] - .05, W['l6', 'but'] - .05
for q_ in ('VIEW3D_PT_active_tool', 'VIEW3D_PT_active_tool_duplicate', 'WORKSPACE_PT_main', 'WORKSPACE_PT_addons'):
    if hasattr(bpy.types, q_):
        bpy.utils.unregister_class(getattr(bpy.types, q_))
pf = bpy.context.preferences
pf.view.show_splash, pf.view.ui_scale, pf.view.show_tooltips, pf.view.show_navigate_ui = False, 1.8, False, True


def molla(t, f=3.2, d=7):
    return 0 if t <= 0 else 1 - m.exp(-d * t) * m.cos(2 * m.pi * f * t)


def passo(t, a, b):
    return smooth((t - a) / (b - a))


s = bpy.context.scene
s.render.fps = FPS
for o in list(bpy.data.objects):
    bpy.data.objects.remove(o)
vecchio = Omino(0, 0, 0, 0, 'Stand', chi=IO, phase=1.1)
naso_grande(vecchio)
for o, *_ in vecchio.pieces:
    for mt in o.data.materials:
        mt.roughness = .6
nuovo_ = Pelle(0, 0, 0, 0, 'Stand', chi=IO, phase=1.1)
naso_grande(nuovo_)
for o, *_ in nuovo_.pieces:
    for mt in o.data.materials:
        mt.roughness = .6
creta = bpy.data.materials.new('Clay')
creta.diffuse_color = (.62, .62, .62, 1)
COL = {o.name: list(o.data.materials) for k in (vecchio, nuovo_) for o, *_ in k.pieces}
STATO = {}
CORPO = [o for o, *_ in nuovo_.pieces if o.name.startswith(('Pelle', 'Mano'))]
BR = {i: [x[0] for x in vecchio.pieces if x[1] in (f'arm{i}', f'elbow{i}')] for i in (0, 1)}
cil = bpy.data.objects.new('Cylinder', None)
bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=.39, depth=.1, location=(0, 0, .05))
cil = bpy.context.object
cil.data.materials.append(creta)
COLORI = ('Fiche500', 'Fiche100', 'Fiche25', 'Fiche5', 'Fiche1')
PILE = []
for i, n in enumerate(COLORI):
    for j in range(8):
        PILE.append((Prop(n), (i - 2) * .88, j))
DAVANTI = Prop('Fiche5')
TUTTE = [o for p, *_ in PILE for o, _ in p.parts] + [o for o, _ in DAVANTI.parts]

T_INC, T_SU, T_RIC, T_ONE, T_NO = W['l2', 'glued'], W['l2', 'arms'], W['l3', 'rebuilt'], W['l3', 'one'], W['l3', 'no']
T_CH = W['l5', 'chips']


def finestra():
    w = bpy.context.window_manager.windows[0]
    a = next(q for q in w.screen.areas if q.type == 'VIEW_3D')
    return w, a, a.spaces[0]


def mostra(o, si):
    if o.hide_get() == si:
        o.hide_set(not si)


def tinta_(o, colore):
    if STATO.get(o.name) != colore:
        STATO[o.name] = colore
        for i, mt in enumerate(COL[o.name]):
            o.data.materials[i] = mt if colore else creta


def seleziona(*ob):
    for o in s.objects:
        if o.select_get():
            o.select_set(False)
    for o in ob:
        if not o.hide_get():
            o.select_set(True)
            bpy.context.view_layer.objects.active = o


def stato(t):
    w, a, sp = finestra()
    uno = t < A + .01
    v, n = vecchio, nuovo_
    fuso = t >= T_ONE - .02
    # ---- ieri: il pupazzo a pezzi alza le braccia e una gli casca
    e = t - T_INC - .05
    su = molla(t - T_SU + .1, 2.2, 7)
    v.over = {i: (-12 * su, -14 - 20 * su, 0, (i * 2 - 1) * (8 + 112 * su)) for i in (0, 1)}
    v.brow = 1 if e > 0 else -.2
    v.nod, v.turn = 8 * passo(e, .05, .3), -34 * passo(e, .05, .3)
    v.update(t)
    es = passo(t, W['l3', 'so'] - .25, W['l3', 'so'] + .15) * (1 - passo(t, T_ONE - .30, T_ONE - .02))     # esploso, poi si ricompone
    for o, osso, *_ in v.pieces:
        mostra(o, uno and not fuso and not (osso == 'lids'))
        tinta_(o, t < W['l3', 'so'] - .15)
        if not uno or fuso:
            continue
        mw = o.matrix_world
        if o in BR[0] and e > 0 and es < 1:                                 # il braccio cade e rimbalza
            g = 1 - passo(t, W['l3', 'so'] - .25, W['l3', 'so'] + .1)
            c = Vector((.45, 0, 1.0))
            h = max(-.90, -4.9 * e * e) if e < .43 else -.90 + .10 * abs(m.sin((e - .43) * 12)) * m.exp(-5 * (e - .43))
            mw = Matrix.Translation(Vector((.10 * min(1, e * 2), -.05, h)) * g) @ Matrix.Translation(c) @ Matrix.Rotation(-min(1.5, 3.6 * e) * g, 4, 'Y') @ Matrix.Translation(-c) @ mw
        if es > 0:
            c = mw @ (sum((Vector(q) for q in o.bound_box), Vector()) / 8)
            d = c - Vector((0, 0, .85))
            mw = Matrix.Translation(Vector((d.x * .75, d.y * 1.2, d.z * .55)) * es) @ mw
        o.matrix_world = mw
    # ---- oggi: un corpo solo
    q = t - T_NO
    al = molla(t - T_NO + .14, 2.4, 6)
    aspetta = passo(t, T_ONE - .02, T_ONE + .3)
    n.over = {i: (-150 * al * (.9 if i else 1) + 10 * m.sin(t * 9 + i) * al, -14 - 26 * al * (1 + .4 * m.sin(t * 9 + i * 2)), 0, (i * 2 - 1) * (78 - 52 * al)) for i in (0, 1)}
    n.dita = {0: 'piatta', 1: 'piatta'}
    n.polso = {i: (-6, 0, 24 * m.sin(t * 9 + i - .8) * al) for i in (0, 1)}
    n.lean, n.nod, n.brow = -6 * al, -8 * al, al
    n.turn = 0
    n.update(t)
    z = molla(t - T_ONE, 2.8, 8)
    for o, osso, *_ in n.pieces:
        mostra(o, uno and fuso and osso != 'lids')
        tinta_(o, t > T_NO - .05)
        if uno and fuso and z != 1:
            o.matrix_world = Matrix.Translation((0, 0, .8)) @ Matrix.Diagonal((2 - z if z < 1 else 1 / z, 1, z, 1)).lerp(Matrix.Identity(4), .55) @ Matrix.Translation((0, 0, -.8)) @ o.matrix_world
        if o in CORPO:
            o.show_wire = o.show_all_edges = T_ONE < t < T_NO - .05
    # ---- la fiche nasce da un cilindro
    d2 = t - DA2
    nata = W['l5', 'needs']
    mostra(cil, not uno and t < nata)
    if not uno and t < nata:
        q = molla(d2 - .02, 3, 7)
        cil.scale = (max(.01, q),) * 2 + (max(.01, q) * (1 + .8 * (1 - passo(t, DA2 + .2, nata - .05))),)
    k = 10
    vis = not uno and t >= nata
    sq = molla(t - nata, 3.4, 8)
    sposta = passo(t, T_CH - .12, T_CH + .1)
    DAVANTI.set(T(0, .02 + .9 * 4 * .25 * m.sin(m.pi * sposta) * .5, 0) @ E(360 * sposta, 0, 0) @ S(k * max(.01, sq)))
    for p, x, j in PILE:
        e = t - T_CH + .02 - .035 * j - .05 * abs(x)
        giu = max(0, 1 - e / .10)
        p.set(T(x, .012 + j * .105 + 1.6 * giu, .0) @ E(0, 37 * j + 20 * x, 0) @ S(k) if e > 0 and vis else T(0, 0, 0) @ S(.0001))
    for p, x, j in PILE:
        for o, _ in p.parts:
            mostra(o, vis and t - T_CH + .02 - .035 * j - .05 * abs(x) > 0)
    for o, _ in DAVANTI.parts:
        mostra(o, vis and sposta < .5)
    # ---- selezione
    if uno:
        seleziona(*([o for o, *_ in v.pieces] if .02 < es and not fuso else BR[0] if e > 0 and t < W['l3', 'so'] - .25 and not fuso else CORPO if fuso and t < T_NO - .05 else []))
    else:
        seleziona(*([cil] if t < nata else [o for o, _ in DAVANTI.parts] if t < T_CH - .1 else []))
    # ---- aspetto della finestra
    sh = sp.shading
    sh.type, sh.light, sh.color_type = 'SOLID', 'STUDIO', 'MATERIAL' if uno else 'TEXTURE'
    sh.show_cavity, sh.cavity_type, sh.show_shadows, sh.shadow_intensity = True, 'BOTH', True, .35
    sp.show_region_ui = False
    tr = 2.0 * m.sin(t * 1.7) + 1.0 * m.sin(t * 3.9 + 1)
    K = [(DA, 10, 8, 3.6, 0, 0, .95), (T_SU, 14, 6, 2.9, .05, 0, 1.0), (T_INC - .05, 20, 5, 1.9, .16, 0, 1.12), (T_INC + .25, 22, 9, 2.5, .15, 0, .85), (W['l3', 'so'] - .2, 16, 8, 3.4, .05, 0, .78),
         (T_RIC + .1, -18, 9, 4.1, 0, 0, .86), (T_ONE, -34, 7, 2.9, 0, 0, .95), (T_ONE + .45, -8, 5, 2.3, 0, 0, 1.0), (T_NO - .1, 26, 6, 2.5, 0, 0, 1.0), (T_NO + .3, 12, 3, 3.1, 0, 0, 1.08), (A, -12, 4, 2.8, 0, 0, 1.1)] if uno else \
        [(DA2, -10, 34, 2.9, 0, 0, .1), (nata, 14, 46, 2.2, 0, 0, .05), (T_CH - .15, 22, 40, 2.1, 0, 0, .05), (T_CH + .35, 4, 20, 6.4, 0, 0, .35), (A2, -14, 15, 5.9, 0, 0, .38)]
    for p_, d_ in zip(K, K[1:]):
        if p_[0] <= t <= d_[0]:
            u = smooth((t - p_[0]) / (d_[0] - p_[0]))
            vv = [lerp(x0, x1, u) for x0, x1 in zip(p_[1:], d_[1:])]
            break
    else:
        vv = K[-1][1:] if t > K[0][0] else K[0][1:]
    r = sp.region_3d
    r.view_perspective, sp.lens = 'PERSP', 60
    r.view_location = vv[3:]
    r.view_rotation = Euler((m.radians(90 - vv[1] - .5 * tr), 0, m.radians(vv[0] + tr))).to_quaternion()
    r.view_distance = vv[2] * .68
    s.frame_start, s.frame_end = 1, 60
    s.frame_current = 1 + int((t * 30) % 60)


n_ = [0]
ISTANTI = [float(q) for q in ARG[1].split(',')] if len(ARG) > 1 else None
TOT = [round(q * FPS) for q in ISTANTI] if ISTANTI else list(range(round(DA * FPS), round(A * FPS))) + list(range(round(DA2 * FPS), round(A2 * FPS)))


def giro():
    w, a, sp = finestra()
    if n_[0] == 0:
        sp.overlay.show_cursor = sp.overlay.show_object_origins = sp.overlay.show_relationship_lines = False
        sp.overlay.show_text = True
    if n_[0] >= len(TOT) + 1:
        os._exit(0)
    f = TOT[max(0, n_[0] - 1)]
    try:
        stato(f / FPS)
        for _ in range(3 if n_[0] < 2 or ISTANTI else 1):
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
