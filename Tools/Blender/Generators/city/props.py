"""Arredo urbano, natura, veicoli, interni."""
import bpy
import math as m, random
import numpy as np
from mathutils import Vector, noise
import kit
from kit import rounded, arch, TAU
from mathutils.bvhtree import BVHTree
import terrain


class Mesh(kit.Mesh):
    """Come kit.Mesh, ma nessuno spigolo vivo: anche mobili e merci hanno i bordi smussati."""
    def box(self, p, size, mat, r=.0, solid=False, tilt=(0, 0)):
        s = min(size)
        super().box(p, size, mat, max(r, min(.04, s * .17)) if s > .02 else r, solid, tilt)


ALL = {}


def prop(f):
    ALL[f.__name__] = f
    return f


# ---------------------------------------------------------------- veicoli
def superellipse(hw, y0, y1, z, n=20, e=.42):
    out = []
    for i in range(n):
        a = i * TAU / n
        c, s = m.cos(a), m.sin(a)
        out.append((hw * m.copysign(abs(c) ** e, c), (y0 + y1) / 2 + (y1 - y0) / 2 * m.copysign(abs(s) ** e, s), z))
    return out


def spline(st, k=4):
    """Infittisce le sezioni con Catmull-Rom: profili continui, niente spigoli fra le stazioni."""
    out = []
    P = [np.array(q, float) for q in st]
    for i in range(len(P) - 1):
        a, b, c, d = P[max(i - 1, 0)], P[i], P[i + 1], P[min(i + 2, len(P) - 1)]
        for j in range(k):
            u = j / k
            q = .5 * (2 * b + (c - a) * u + (2 * a - 5 * b + 4 * c - d) * u * u + (3 * b - a - 3 * c + d) * u ** 3)
            q[0] = b[0] + (c[0] - b[0]) * u
            out.append(tuple(q))
    return out + [tuple(P[-1])]


def level(st, z):
    """(mezza larghezza, basso, alto) della sagoma alla quota z."""
    for a, b in zip(st, st[1:]):
        if min(a[0], b[0]) <= z <= max(a[0], b[0]):
            u = (z - a[0]) / ((b[0] - a[0]) or 1)
            return tuple(a[i] + (b[i] - a[i]) * u for i in (1, 2, 3))
    return st[-1][1:]


def carve(M, solid, holes, paint):
    """Toglie dal volume dell'abitacolo i vani dei finestrini: restano tetto e montanti."""
    make = lambda n: bpy.data.materials.get('c_' + n) or bpy.data.materials.new('c_' + n)

    def raw(q):
        me = bpy.data.meshes.new('t')
        me.from_pydata([(-p[0], -p[2], p[1]) for p in q.v], [], q.f)
        for s in q.slots:
            me.materials.append(make(s))
        me.polygons.foreach_set('material_index', q.mat)
        o = bpy.data.objects.new('t', me)
        bpy.context.scene.collection.objects.link(o)
        return o
    body, cut = raw(solid), []
    for poly, ax in holes:
        c = Mesh('taglio')
        if ax == 'm':   # vano gia' modellato
            c = poly
        n = 0 if ax == 'm' else len(poly)
        at = (lambda p, s: (s * 3, p[0], p[1])) if ax == 'x' else (lambda p, s: (p[0], p[1], s * 4))
        if n: c.add([at(p, s) for s in (-1, 1) for p in poly], [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))] + [(i, n + i, n + (i + 1) % n, (i + 1) % n) for i in range(n)], 'Interior')
        o = raw(c)
        cut.append(o)
        md = body.modifiers.new('b', 'BOOLEAN')
        md.operation, md.object, md.solver, md.material_mode = 'DIFFERENCE', o, 'EXACT', 'TRANSFER'
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(body.evaluated_get(dg))
    v = [(-q.co.x, q.co.z, -q.co.y) for q in me.vertices]
    for mt in (paint, 'Interior'):
        f = [tuple(p.vertices) for p in me.polygons if (me.materials[p.material_index].name == 'c_' + mt if me.materials else mt == paint)]
        used = sorted({i for q in f for i in q})
        ix = {i: k for k, i in enumerate(used)}
        if f:
            M.add([v[i] for i in used], [tuple(ix[i] for i in q) for q in f], mt, mt == paint, orient=False)
    for o in [body] + cut:
        bpy.data.objects.remove(o)


def cabin(M, W, belt, roof, za, zb, doors, lo=.22, hang=None):
    """Interno vero, dal pavimento in su: moquette, sedili in pelle, plancia con strumenti, leva, pannelli porta, volante a sinistra."""
    zd = za - (.98 if za - zb > 1.2 else .49)
    zw = min(zd + .48, za - .15)
    zs, yf, X = zw - .42, lo + .05, W * .42
    M.box((0, yf, (za + zb) / 2), (2 * (W - .14), .03, za - zb - .16), 'FabricDark')
    if hang:   # sulle scoperte si vede fino in fondo: il pavimento arriva sotto le portiere
        M.box((0, yf - .012, (za + zb) / 2), (2 * (W - .075), .02, za - zb - .14), 'Interior')
    for s in (-1, 1):
        x = s * X
        # sedile: seduta, fianchetti, schienale imbottito, poggiatesta sulle sue aste
        M.soft((x, yf + .03, zs + .14), (2 * (.23), 2 * (.075), 2 * (.27)), 'Leather'); M.soft((x, yf + .07, zs + .13), (2 * (.16), 2 * (.045), 2 * (.22)), 'Seat')
        h = belt + .16 - yf
        M.soft((x, yf + h / 2, zs - .25), (2 * (.22), 2 * (h / 2), 2 * (.075)), 'Leather'); M.soft((x, yf + h / 2 + .03, zs - .2), (2 * (.15), 2 * (h / 2 - .08), 2 * (.045)), 'Seat')
        for q in (-.05, .05):
            M.cyl((x + q, yf + h - .03, zs - .27), (x + q, yf + h + .1, zs - .27), .009, 'Chrome', n=8)
        M.soft((x, yf + h + .13, zs - .27), (2 * (.12), 2 * (.075), 2 * (.045)), 'Leather')
        # pannello porta con bracciolo, maniglia e altoparlante
        w = s * (W - .125)
        M.box((w, (yf + belt) / 2 + .02, zs + .12), (.03, belt - yf - .1, .95), 'Interior', .01); M.soft((w - s * .04, belt - .16, zs + .1), (2 * (.04), 2 * (.028), 2 * (.26)), 'Leather')
        M.cyl((w - s * .012, yf + .16, zs + .42), (w - s * .024, yf + .16, zs + .42), .075, 'Black', n=20); M.box((w - s * .03, belt - .07, zs + .3), (.015, .02, .1), 'Chrome', .005)
    if doors and zb + .42 < zs - .4:
        z = zb + .36
        M.soft((0, yf + .1, z + .16), (2 * (W * .74), 2 * (.09), 2 * (.22)), 'Leather'); M.soft((0, (yf + belt) / 2 + .1, z - .08), (2 * (W * .74), 2 * ((belt - yf) / 2 + .02), 2 * (.08)), 'Leather')
        for s in (-1, 1):
            M.soft((s * X, (yf + belt) / 2 + .12, z - .02), (2 * (.17), 2 * ((belt - yf) / 2 - .06), 2 * (.04)), 'Seat')
    # plancia: cuscino superiore, fascia, strumenti con palpebra, bocchette, radio, cassettino
    M.soft((0, belt - .03, za - .3), (W * 1.62, .13, .34), 'Interior'); M.box((0, belt - .15, za - .16), (W * 1.7, .2, .2), 'Interior', .04)
    M.soft((-X, belt + .065, zw + .16), (2 * (.18), 2 * (.045), 2 * (.09)), 'Black')
    for q in (-.07, .07):
        M.cyl((-X + q, belt + .015, zw + .085), (-X + q, belt + .015, zw + .08), .052, 'White', n=22); M.box((-X + q + .012, belt + .025, zw + .077), (.006, .05, .003), 'Red')
    M.box((0, belt - .13, za - .268), (.24, .1, .012), 'Black', .006); M.box((0, belt - .115, za - .276), (.17, .032, .006), 'Screen'); M.box((X, belt - .15, za - .268), (.34, .12, .012), 'Leather', .01)
    for q in (-.62, -.17, .17, .62):
        M.box((q * W, belt - .055, za - .262), (.12, .045, .014), 'Black', .006)
    # tunnel centrale, cambio, freno a mano, pedali
    M.soft((0, yf + .07, zs + .1), (2 * (.085), 2 * (.07), 2 * (.42)), 'Interior'); M.cyl((0, yf + .12, zs + .34), (0, yf + .3, zs + .3), .012, 'Chrome', n=10); M.ball((0, yf + .32, zs + .295), .032, 'Black', 14, 10); M.cyl((.05, yf + .13, zs - .02), (.05, yf + .19, zs + .16), .014, 'Black', n=8)
    for q in (-.1, 0, .1):
        M.box((-X + q, yf + .1, za - .24), (.06, .09, .015), 'Iron', .005)
    c = (-X, belt + .05, zw)
    M.tube([(c[0] + .17 * m.cos(a), c[1] + .16 * m.sin(a), c[2] + .05 * m.sin(a)) for a in np.linspace(0, TAU, 25)], .016, 'Leather', 9)
    M.cyl(c, (c[0], c[1] - .05, zw + .16), .03, 'Black', n=12)
    for a in (0, 2.2, 4.08):
        M.cyl(c, (c[0] + .165 * m.cos(a), c[1] + .155 * m.sin(a), c[2] + .048 * m.sin(a)), .013, 'Chrome', n=7)
    M.ball(c, (.05, .045, .03), 'Black', 16, 10)
    # lo specchietto pende dal tetto; sulle scoperte (hang) dalla cornice del parabrezza, mai a mezz'aria
    y_, z_ = hang or (roof - .05, za - .5)
    M.cyl((0, y_ + .01, z_ + (.02 if hang else 0)), (0, y_ - .06, z_ - (.05 if hang else 0)), .01, 'Black', n=7); z_ -= .05 if hang else 0; M.box((0, y_ - .08, z_), (.2, .06, .022), 'Black', .012); M.box((0, y_ - .08, z_ - .013), (.18, .046, .004), 'Chrome')


def car(name, paint, L, W, belt, roof, nose, cab, wheels, r=.35, trim='Black', bumper='Black', doors=2, tail=None, extra=None, snout='scudo', eye=.125, collar='Chrome', two=None, open_=False, soft_=.4, fari='tondi', posti=0):
    """Auto tonda e gonfia, disegnata come i personaggi: guance sui passaruota, fari tondi, paraurti spesso, cromature.

    eye: raggio dei fari; snout: disegno della mascherina; collar: materiale del paraurti; two: tinta del tetto; open_: spider.

    L: (muso, coda); W: mezza larghezza; belt: quota della linea di cintura; nose: quota del cofano davanti;
    cab: (base parabrezza, tetto davanti, tetto dietro, base lunotto) in z.
    """
    M = Mesh(name)
    zf, zr = L
    fa, fb, rb, ra = cab
    lo = r * .62
    tail = tail or belt
    # scocca
    st = [(zf, W * .80, lo + .1, nose - .1), (zf - .05, W * .93, lo + .02, nose - .015), (zf - .22, W * .985, lo, nose + .02), (fa + .05, W, lo, belt - .035), (fa - .3, W, lo, belt), ((fa + ra) / 2, W, lo, belt), (ra, W, lo, tail), (zr + .2, W * .985, lo, tail - .01), (zr + .05, W * .94, lo + .02, tail - .05), (zr, W * .82, lo + .1, tail - .13)]
    shell_ = Mesh('scocca'); shell_.loft([superellipse(b, c, d, a, 44, soft_) for a, b, c, d in spline(st, 3)], paint)
    # abitacolo: rettangoli raccordati che salgono dalla cintura al tetto
    wb, wt = W * .93, W * .755
    y0, y1 = belt - .14, roof

    def rect(t, grow=0.):
        w = wb + (wt - wb) * t + grow
        a, b = fa + (fb - fa) * t + grow, ra + (rb - ra) * t - grow
        return w, a, b

    def lay(t, y, shrink=0.):
        w, a, b = rect(t, -shrink)
        c, h = (a + b) / 2, (a - b) / 2
        e = .2
        f = lambda q: m.copysign(abs(q) ** e, q)
        return [(w * f(m.cos(i * TAU / 48)), y, c + h * f(m.sin(i * TAU / 48))) for i in range(48)]
    rows = [lay(t, y0 + (y1 - y0) * t) for t in (0, .25, .5, .75, .9)] + [lay(1, y1 - .012, .015), lay(1, y1 + .028, .08), lay(1, y1 + .045, .22), lay(1, y1 + .05, .45)]
    H = y1 - y0
    solid = Mesh('solido'); solid.loft(rows, two or paint)
    skin = BVHTree.FromPolygons([Vector(v) for v in solid.v], [list(f) for f in solid.f])
    holes = []

    def pane(rim, probe, lift=.014):
        """Vetro posato davvero sulla carrozzeria: ogni punto e' proiettato sulla lamiera e rialzato."""
        c = np.mean([np.array(q) for q in rim], 0)
        n, rows = len(rim), []
        for k in (1, .8, .55, .3, .05):
            row = []
            for q in rim:
                o, d = probe(c + (np.array(q) - c) * k)
                hit = skin.ray_cast(Vector(o), Vector(d))[0]
                row.append(tuple((hit if hit else Vector(tuple(c + (np.array(q) - c) * k))) - Vector(d) * lift))
            rows.append(row)
        v = [q for r_ in rows for q in r_]
        f = [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(4) for i in range(n)] + [tuple(range(4 * n, 5 * n))]
        a, b, e = (np.array(v[i]) for i in f[n * 3 // 2][:3])
        out = np.dot(np.cross(b - a, e - a), -np.array(probe(c)[1])) > 0
        M.add(v, [g[::-1] for g in f] if out else f, 'CarGlass', True, orient=False)
        M.tube(rows[0] + rows[0][:1], .02, 'Black', 7)

    def side(s, pts, mat='Glass', off=.006):
        """Pannello sul fianco dell'abitacolo: punti (z, t)."""
        pane([(s * rect(t)[0], y0 + H * t, z) for z, t in pts], lambda q: ((s * (W + 1), q[1], q[2]), (-s, 0, 0)))
        if s > 0:
            holes.append(([(y0 + H * t, z) for z, t in pts], 'x'))

    def soft(p, k=.2):
        """Smussa i vertici di un poligono."""
        out = []
        for i in range(len(p)):
            a, b, c = np.array(p[i - 1], float), np.array(p[i], float), np.array(p[(i + 1) % len(p)], float)
            for q in (0, .33, .67, 1):
                u, v = b + (a - b) * k * .5, b + (c - b) * k * .5
                out.append(tuple((1 - q) ** 2 * u + 2 * q * (1 - q) * b + q * q * v))
        return out
    zed = lambda t, front: rect(t)[1 if front else 2]
    lo_, hi_ = .17, .87
    mid = zed(.5, True) - (.98 if doors else .0) - .12
    for s in (-1, 1) if not open_ else ():
        # finestrini: davanti e dietro, montante in tinta
        far = (mid + .05, mid + .05) if doors else (zed(lo_, False) + .14, zed(hi_, False) + .1)
        side(s, soft([(zed(lo_, True) - .13, lo_), (far[0], lo_), (far[1], hi_), (zed(hi_, True) - .09, hi_)], .16))
        if doors:
            end = zed(lo_, False) + .16, zed(hi_, False) + .12
            if posti:   # fila di finestrini uguali, montanti sottili
                W_ = (mid - .05 - end[0]) / posti
                for k in range(posti):
                    a, b = mid - .05 - W_ * k, mid - .05 - W_ * (k + 1) + .09; side(s, soft([(a, lo_), (b, lo_), (b + (end[1] - end[0] if k == posti - 1 else 0), hi_), (a, hi_)], .14))
            elif doors == 4:
                q = (mid + end[0]) / 2 - .1
                side(s, soft([(mid - .05, lo_), (q, lo_), (q, hi_), (mid - .05, hi_)], .14)); side(s, soft([(q - .08, lo_), (end[0], lo_), (end[1], hi_), (q - .08, hi_)], .2))
            else:
                side(s, soft([(mid - .05, lo_), (end[0], lo_), (end[1], hi_), (mid - .05, hi_)], .16))
        # parabrezza e lunotto sono fogli unici
    for f, sg in ((True, 1), (False, -1)) if not open_ else ((True, 1),):
        pts = soft([(-.86, .12), (.86, .12), (.83, .9), (-.83, .9)], .12)
        pane([(x * rect(t)[0], y0 + H * t, zed(t, f)) for x, t in pts], lambda q: ((q[0], q[1], q[2] + sg * 1.5), (0, 0, -sg)))
    holes.append(([(x * rect(t)[0], y0 + H * t) for x, t in soft([(-.86, .12), (.86, .12), (.83, .9), (-.83, .9)], .12)], 'z'))
    # vano dell'abitacolo: si svuotano sia la parte alta sia la scocca, fino al pavimento
    hollow = Mesh('vano'); hollow.loft([lay(max(0, q), y0 + H * q, .075) for q in (-.12, 0, .3, .6, .8)] + [lay(.93, y0 + H * .93, .1)], 'Interior')
    holes.append((hollow, 'm'))
    if not open_:
        carve(M, solid, holes, two or paint)
    else:   # cornice del parabrezza e cappotta ripiegata dietro i sedili
        fr = [(x * rect(t)[0], y0 + H * t, zed(t, True)) for x, t in ((-.9, .04), (-.9, .6), (-.86, .93), (-.6, .97), (0, .98), (.6, .97), (.86, .93), (.9, .6), (.9, .04))]
        M.tube(fr, .026, 'Chrome', 8); M.soft((0, belt + .05, zed(0, False) + .16), (W * 1.7, .2, .34), 'Leather', .6, 30, 14); M.soft((0, belt + .13, zed(0, False) + .13), (W * 1.5, .1, .2), 'FabricCream', .6, 30, 12)
    a_, b_ = zed(0, True) - .09, zed(0, False) + .1
    tub = Mesh('vasca'); tub.prism(rounded(-(W - .11), b_, W - .11, a_, .12, 4), lo + .035, belt + .3, 'Interior'); carve(M, shell_, [(tub, 'm')], paint)
    cabin(M, W, belt, roof, zed(0, True), zed(0, False), doors, lo, (y0 + H * .98, zed(.98, True)) if open_ else None)
    for q in (-1, 1):
        if open_:   # appoggiati fuori, sul vetro
            M.cyl((q * .3 - .16, y0 + H * .1, zed(.1, True) + .035), (q * .3 + .2, y0 + H * .2, zed(.2, True) + .03), .01, 'Black', n=6); continue
        M.cyl((q * .08, belt + .03, zed(.1, True) + .03), (q * .08 + .4, y0 + H * .24, zed(.24, True) + .025), .012, 'Black', n=6)
    # ruote: passaruota profondo dentro un parafango a goccia, gonfio come una guancia
    flare = trim if trim != 'Black' else paint
    for s in (-1, 1):
        for z in wheels:
            if name in ('Van', 'Gelati') and z < 0:
                continue
            q = Mesh('guancia'); q.soft((s * (W - .14), r + .1, z), (.42, r * 2.15, r * 3.35), flare, .55, 34, 18)
            c = Mesh('foro'); c.cyl((s * (W - .6), r, z), (s * (W + .5), r, z), r * 1.15, 'Black', n=30); c.box((s * W, lo - .6, z), (3, 1.2, r * 4), 'Black')
            carve(M, q, [(c, 'm')], flare)
            M.cyl((s * (W - .3), r, z), (s * (W - .02), r, z), r * 1.14, 'Black', n=28)
            M.tube([(s * (W + .055), r + r * 1.17 * m.sin(a), z + r * 1.17 * m.cos(a)) for a in np.linspace(.0, m.pi, 17)], .024, 'Black' if flare == paint else 'Steel', 7)
        # minigonna, fughe, maniglie a goccia, specchi tondi
        M.soft((s * (W - .02), lo + .07, (wheels[0] + wheels[1]) / 2), (.13, .13, wheels[0] - wheels[1] - r * 2.3), collar if collar != paint else 'Black', .5, 20, 10)
        cuts = [zed(0, True) - .1, mid]
        if doors == 4:
            cuts.append((mid + zed(lo_, False)) / 2 - .16)
        for z in cuts:
            M.box((s * (W + .002), (lo + belt) / 2 + .02, z), (.01, belt - lo - .3, .012), 'Black')
        for z in cuts[1:]:
            M.soft((s * (W + .014), belt - .17, z + .17), (.045, .04, .17), 'Chrome', .8, 14, 8)
        x_, z_ = s * (W + .1), zed(.1, True) - .2
        M.cyl((s * (W - .08), belt + .01, z_), (x_, belt + .1, z_ + .02), .014, 'Chrome', n=8); M.ball((x_, belt + .13, z_ + .02), (.085, .07, .05), 'Chrome', 18, 12); M.cyl((x_, belt + .13, z_ - .018), (x_, belt + .13, z_ - .036), .066, 'AcciaioLiscio', n=18)
        # fari tondi: conchiglia in tinta, cornice cromata, parabola e vetro
        e_ = np.array((s * W * .64, nose - .1, zf - .03)); R = eye
        if fari != 'tondi':
            luci(M, s, W, nose, zf, zr, tail, lo, fari, paint); continue
        M.cyl(tuple(e_ - (0, 0, .16)), tuple(e_ + (0, 0, .02)), R * 1.24, paint, R * 1.18, 28); M.tube([(e_[0] + R * 1.08 * m.cos(a), e_[1] + R * 1.08 * m.sin(a), e_[2] + .024) for a in np.linspace(0, TAU, 29)], .02, 'Chrome', 8)
        M.lathe((0, 0, 0), [(.001, 0), (.001, .001)], 'Chrome', 3) if False else M.cyl(tuple(e_ + (0, 0, .005)), tuple(e_ + (0, 0, .024)), R * 1.02, 'Chrome', n=28)
        M.ball(tuple(e_ + (0, 0, .022)), (R * .95, R * .95, R * .3), 'HeadLamp', 24, 12)
        M.ball((s * W * .74, lo + .27, zf - .0), (.05, .034, .03), 'Orange', 14, 9)
        if name not in ('Van', 'Gelati'):
            for k, (yy, rr) in enumerate(((tail - .2, .072), (tail - .33, .05))):
                M.cyl((s * W * .7, yy, zr + .16), (s * W * .7, yy, zr - .012), rr * 1.25, 'Chrome', n=20); M.ball((s * W * .7, yy, zr - .012), (rr, rr, rr * .45), 'TailLamp' if k == 0 else 'Orange', 16, 9)
    # mascherina: scudetto, griglia a listelli o feritoia sottile
    ny, nz = nose - .14, zf + .02
    if snout == 'scudo':
        rim = [(.12 * m.cos(a) * (1.12 if m.sin(a) > 0 else .78), .16 * m.sin(a)) for a in np.linspace(0, TAU, 27)]
        M.loft([[(x * k, ny + y * k, nz + d) for x, y in rim] for k, d in ((1.06, -.1), (1.02, .03), (.9, .05), (.01, .05))], 'Black'); M.tube([(x, ny + y, nz + .04) for x, y in rim], .015, 'Chrome', 7)
        for x in (-.06, 0, .06):
            M.cyl((x, ny - .115, nz + .052), (x, ny + .115, nz + .052), .006, 'Chrome', n=6)
        for s in (-1, 1):
            M.soft((s * W * .3, ny - .05, nz - .0), (.2, .07, .1), 'Black', .6, 20, 10); M.tube([(s * W * .3 + .1 * m.cos(a), ny - .05 + .038 * m.sin(a), nz + .035) for a in np.linspace(0, TAU, 19)], .008, 'Chrome', 6)
    elif snout == 'griglia':
        M.soft((0, ny, nz), (W * .78, .22, .14), 'Black', .5, 28, 12); M.tube([(W * .385 * m.copysign(abs(m.cos(a)) ** .5, m.cos(a)), ny + .11 * m.copysign(abs(m.sin(a)) ** .5, m.sin(a)), nz + .05) for a in np.linspace(0, TAU, 33)], .014, 'Chrome', 7)
        for i in range(9):
            M.box((-W * .3 + i * W * .075, ny, nz + .062), (.018, .17, .016), 'Chrome', .006)
    elif snout == 'presa':   # bocca larga e bassa
        M.soft((0, lo + .2, nz - .02), (W * 1.2, .2, .16), 'Black', .45, 30, 12)
        for k in range(4):
            M.box((0, lo + .14 + k * .042, nz + .055), (W * 1.05, .01, .015), 'Steel', .003)
    elif snout == 'nessuna':
        pass
    else:   # listelli orizzontali
        M.soft((0, ny, nz - .01), (W * .8, .17, .14), 'Black', .5, 28, 12)
        for k in (-.045, 0, .045):
            M.box((0, ny + k, nz + .055), (W * .74, .013, .02), 'Chrome', .005)
        M.ball((0, ny, nz + .07), (.05, .036, .014), 'Chrome', 16, 8)
    # bavero: paraurti tondo e spesso che avvolge il muso, con le sue rostrature
    for z, sg in ((zf, 1), (zr, -1)):
        P_ = [(-W * 1.0, lo + .12, z - sg * .34), (-W * .98, lo + .12, z - sg * .1), (-W * .7, lo + .11, z + sg * .055), (0, lo + .1, z + sg * .1), (W * .7, lo + .11, z + sg * .055), (W * .98, lo + .12, z - sg * .1), (W * 1.0, lo + .12, z - sg * .34)]
        sp = [tuple(q) for q in spline([(k, *q) for k, q in enumerate(P_)], 3)]
        M.tube([q[1:] for q in sp], .085, collar, 12)
        for s in (-1, 1):
            M.soft((s * W * .4, lo + .13, z + sg * .11), (.07, .2, .12), collar if collar == 'Chrome' else 'Black', .7, 16, 10)
    M.box((0, lo + .12, zf + .19), (.42, .1, .012), 'White', .006); M.box((0, lo + .32, zr - .01), (.46, .12, .03), 'White', .012); M.ball((0, lo + .42, zr - .012), (.03, .02, .03), 'Chrome', 10, 7)
    M.box((0, lo - .02, (zf + zr) / 2), (W * 1.7, .06, (zf - zr) * .9), 'Black')
    M.cyl((W * .5, lo + .0, zr + .1), (W * .5, lo - .01, zr - .13), .04, 'Chrome', n=14); M.cyl((W * .5, lo - .01, zr - .1), (W * .5, lo - .01, zr - .134), .03, 'Black', n=12)
    # filo cromato lungo la fiancata e fregio sul cofano
    for s in (-1, 1):
        M.tube([(s * (W + .004), belt - .11 + (tail - belt) * (0 if z > ra else 1), z) for z in np.linspace(zf - .55, zr + .5, 9)], .011, 'Chrome', 5)
    M.ball((0, nose + .035, zf - .3), (.018, .03, .09), 'Chrome', 12, 8)
    if extra:
        extra(M)
    return M


def luci(M, s, W, nose, zf, zr, tail, lo, kind, paint):
    """Fari non tondi: 'lame' basse e sottili per la sportiva, 'quadri' per fuoristrada e limousine."""
    if kind == 'lame':
        M.soft((s * W * .62, nose - .04, zf - .05), (.46, .1, .22), 'Black', .5, 24, 10); M.soft((s * W * .62, nose - .035, zf - .01), (.4, .05, .18), 'HeadLamp', .5, 22, 9); M.soft((s * W * .7, lo + .2, zf + .03), (.16, .05, .08), 'Orange', .5, 14, 7)
        M.soft((s * W * .52, tail - .2, zr + .02), (.62, .075, .1), 'TailLamp', .4, 24, 9); return
    for k, y in enumerate((nose - .1,)):
        x = s * W * .68; M.box((x, y, zf - .03), (.34, .24, .16), 'Black', .03); M.box((x, y, zf + .045), (.3, .2, .03), 'Chrome', .02)
        for q in (-.072, .072):
            M.soft((x + q, y, zf + .055), (.125, .15, .05), 'HeadLamp', .35, 16, 8)
    M.box((s * W * .74, lo + .3, zf + .01), (.2, .06, .05), 'Orange', .012)
    M.box((s * W * .76, tail - .24, zr + .02), (.13, .34, .1), 'Chrome', .02); M.box((s * W * .76, tail - .18, zr - .03), (.095, .17, .03), 'TailLamp', .012); M.box((s * W * .76, tail - .34, zr - .03), (.095, .09, .03), 'Orange', .012)


def sedan(name, paint, extra=None, **kw):
    return car(name, paint, (2.02, -2.08), .9, .93, 1.5, .8, (.98, .28, -.95, -1.55), (1.27, -1.27), .34, doors=4, tail=.95, extra=extra, **kw)


@prop
def CarSedan():
    return sedan('CarSedan', 'CarC')


@prop
def CarTaxi():
    def ex(M):
        M.box((0, 1.66, -.3), (.66, .2, .26), 'White', .05)
        M.text('TAXI', (0, 1.66, -.44), .16, 'Black', .02); M.text('TAXI', (0, 1.66, -.16), .16, 'Black', .02, yaw=180)
        for s in (-1, 1):
            for i in range(14):
                M.box((s * .906, .62 + (i % 2) * .07, -1.04 + i * .16), (.012, .07, .16), 'Black')
    return sedan('CarTaxi', 'CarB', ex, snout='listelli')


@prop
def CarPolice():
    def ex(M):
        M.box((0, 1.6, -.3), (1.1, .07, .28), 'Black', .02)
        M.box((-.3, 1.67, -.3), (.46, .13, .24), 'Screen', .05); M.box((.3, 1.67, -.3), (.46, .13, .24), 'TailLamp', .05)
        for s in (-1, 1):
            M.box((s * .905, .6, -.0), (.014, .2, 1.66), 'Blue'); M.text('POLIZIA', (s * .916, .6, -.05), .21, 'White', .012, yaw=90 if s < 0 else -90)
    return sedan('CarPolice', 'CarD', ex, snout='griglia', collar='Black')


@prop
def CarCity():
    return car('CarCity', 'CarA', (1.74, -1.72), .86, .94, 1.56, .82, (.92, .25, -1.22, -1.66), (1.08, -1.08), .33, bumper='CarA', doors=2, tail=.96, snout='listelli', eye=.13, two='Cream')


@prop
def CarSport():
    """Berlinetta da rally: presa d'aria sul cofano e alettone alto."""
    def ex(M):
        M.box((0, .95, 1.22), (.62, .12, .4), 'CarG', .05); M.box((0, .955, 1.41), (.5, .07, .05), 'Black', .02)
        for s in (-1, 1):
            M.prism([(-1.86, 1.0), (-1.62, 1.0), (-1.84, 1.6), (-2.02, 1.6)], s * .62 - .03, s * .62 + .03, 'CarG', 'x'); M.box((s * .93, 1.64, -1.93), (.05, .2, .42), 'CarG', .02)
            M.cyl((s * .5, .27, -1.9), (s * .5, .27, -2.02), .075, 'Chrome', n=16)
        M.box((0, 1.64, -1.93), (1.86, .05, .38), 'CarG', .022, tilt=(-8, 0)); M.box((0, .2, 1.9), (1.7, .05, .3), 'Black', .02)
    return car('CarSport', 'CarG', (1.92, -1.9), .92, .92, 1.47, .78, (.95, .18, -1.05, -1.66), (1.2, -1.2), .36, trim='CarG', bumper='CarG', doors=4, tail=.96, extra=ex, eye=.13, collar='CarG')


@prop
def CarClassic():
    """Fuoristrada squadrato: lamiera dritta, calandra verticale, bull-bar, faretti e ruota di scorta."""
    def ex(M):
        for s in (-1, 1):
            M.tube([(s * .34, .42, 1.9), (s * .36, .5, 2.08), (s * .36, .98, 2.1), (s * .3, 1.06, 2.03)], .045, 'Black', 9); M.box((s * .62, 1.93, -.35), (.05, .05, 1.7), 'Black', .015)
            M.box((s * .99, .33, -.02), (.16, .05, 1.35), 'Black', .015); M.box((s * .45, 1.15, .95), (.1, .05, .5), 'Black', .015); M.cyl((s * .88, 1.0, .98), (s * .88, 1.85, .78), .028, 'Black', n=9) if s > 0 else None
        for y in (.55, .9):
            M.tube([(-.76, y, 1.94), (-.62, y, 2.09), (.62, y, 2.09), (.76, y, 1.94)], .045, 'Black', 9)
        for i in range(5):
            M.box((0, 1.93, -1.1 + i * .38), (1.26, .04, .05), 'Black', .01)
        for x in (-.45, -.15, .15, .45):
            M.box((x, 2.0, .36), (.22, .15, .1), 'Black', .02); M.box((x, 2.0, .415), (.18, .11, .012), 'HeadLamp', .01)
        M.cyl((0, 1.05, -1.95), (0, 1.05, -2.15), .37, 'Rubber', n=30); M.cyl((0, 1.05, -2.15), (0, 1.05, -2.165), .27, 'CarF', n=26); M.cyl((0, 1.05, -2.165), (0, 1.05, -2.18), .08, 'Chrome', n=16)
        M.box((-.5, 2.0, -.7), (.4, .16, .62), 'Ocra', .03); M.cyl((.32, 2.0, -1.0), (.32, 2.0, -.35), .1, 'Olive', n=16)
    return car('CarClassic', 'CarF', (1.86, -1.9), .93, 1.14, 1.86, 1.08, (.86, .62, -1.66, -1.82), (1.18, -1.18), .44, trim='Black', bumper='Black', doors=4, tail=1.15, extra=ex, snout='griglia', collar='Black', two='Cream', soft_=.24, fari='quadri')


@prop
def Pickup():
    def ex(M):
        M.box((0, 1.0, -1.32), (1.52, .1, 1.5), 'Black', .02)
        for s in (-1, 1):
            M.box((s * .83, 1.1, -1.32), (.13, .22, 1.58), 'CarD', .05)
        M.box((0, 1.1, -2.07), (1.72, .22, .12), 'CarD', .05); M.box((0, 1.1, -.56), (1.72, .22, .1), 'CarD', .04)
    return car('Pickup', 'CarD', (2.02, -2.12), .9, 1.0, 1.66, .92, (.98, .42, -.42, -.56), (1.3, -1.32), .39, doors=0, tail=1.0, extra=ex, snout='listelli')


@prop
def Van():
    """Furgone da trasloco: portelloni aperti dietro, vano di carico vero."""
    M = car('Van', 'CarB', (2.14, .55), .95, 1.12, 1.98, 1.0, (1.42, .92, .62, .55), (1.42, -1.5), .37, doors=0, tail=1.12, snout='listelli', eye=.135)
    M.f, keep = list(M.f), None
    y0, y1, z0, z1, w = .4, 2.04, -2.3, .66, .95
    for s in (-1, 1):
        M.loft([[(s * (w + dx), y, z) for z, y in [(z0 + .02, y0), (z1, y0), (z1, y1 - .22), (z1 - .1, y1 - .06), (z1 - .3, y1), (z0 + .1, y1), (z0 + .02, y1 - .1)]] for dx in (-.07, 0)], 'CarB', smooth=False)
        M.box((s * (w + .012), 1.36, -.85), (.02, .86, 1.9), 'White', .008); M.text('TRASLOCHI', (s * (w + .03), 1.44, -.85), .3, 'Red', .012, yaw=-90 * s); M.text('di fiducia', (s * (w + .03), 1.16, -.85), .16, 'Black', .01, yaw=-90 * s)
        M.box((s * (w + .01), .62, -.85), (.03, .09, 2.1), 'Black', .012); M.box((s * (w + .01), 1.16, .42), (.03, .05, .16), 'Black', .012)
        # portelloni aperti
        with M.at(s * w, 0, z0 + .04, s * -100 + (180 if s < 0 else 0) if False else 0):
            M.box((s * .03, 1.22, -.46), (.06, 1.6, .9), 'CarB', .02); M.box((s * .064, 1.6, -.46), (.012, .5, .6), 'Glass', .01)
        M.box((s * .85, .95, z0 - .0), (.12, .3, .08), 'TailLamp', .03)
        M.cyl((s * (w - .5), .37, -1.5), (s * (w + .003), .37, -1.5), .43, 'Black', n=28)
        M.tube([(s * (w - .01), .37 + .46 * m.sin(a), -1.5 + .46 * m.cos(a)) for a in np.linspace(-.1, m.pi + .1, 17)], .06, 'CarB', 9)
    M.box((0, y1 - .02, (z0 + z1) / 2 - .05), (w * 1.86, .1, z1 - z0 - .2), 'CarB', .045); M.box((0, .43, (z0 + z1) / 2), (w * 1.9, .08, z1 - z0), 'Iron')
    M.box((0, 1.2, .62), (w * 1.9, 1.62, .42), 'CarB', .1); M.box((0, 1.2, .38), (w * 1.86, 1.55, .06), 'Steel'); M.box((0, .34, z0 - .02), (w * 1.92, .16, .2), 'Black', .05)
    return M


@prop
def CarSpider():
    """Spider scoperta: chi guida si vede tutto. La macchina di chi e' arrivato."""
    def ex(M):
        for s in (-1, 1):
            M.tube([(s * .905, .52, z) for z in (.75, 0, -.75)], .018, 'Chrome', 6)
            M.soft((s * .42, 1.03, -1.0), (.3, .16, .34), 'CarE', .7, 20, 12)
        M.cyl((0, .98, -1.52), (0, 1.0, -1.6), .1, 'Chrome', n=20)
    return car('CarSpider', 'CarE', (1.98, -1.94), .88, .9, 1.42, .78, (.72, .42, -.78, -.86), (1.24, -1.22), .35, doors=0, tail=.92, extra=ex, snout='scudo', open_=True, soft_=.46)


@prop
def CarLimo():
    """La limousine: nera e dritta, calandra a tempio, tre finestrini di fila, tetto in pelle, ottone e bandierine."""
    def ex(M):
        # calandra alta, a listelli, col frontone
        M.box((0, .78, 3.02), (.62, .46, .12), 'Chrome', .03); M.box((0, .77, 3.085), (.54, .38, .02), 'Black', .01)
        for i in range(9):
            M.box((-.24 + i * .06, .77, 3.1), (.018, .37, .016), 'Chrome', .005)
        M.prism([(-.33, 1.0), (.33, 1.0), (.24, 1.06), (-.24, 1.06)], 2.96, 3.09, 'Chrome', 'z'); M.ball((0, 1.1, 3.02), (.025, .07, .05), 'Ottone', 14, 10)
        for s in (-1, 1):
            M.cyl((s * .86, .9, 2.7), (s * .86, 1.24, 2.7), .008, 'Chrome', n=6); M.box((s * .86, 1.18, 2.59), (.006, .11, .21), 'Rosso', .002); M.ball((s * .86, 1.25, 2.7), .016, 'Ottone', 8, 6)
            M.tube([(s * .955, .5, z) for z in (1.5, 0, -1.5)], .024, 'Ottone', 6); M.box((s * .962, .83, -.1), (.012, .03, 4.3), 'Ottone', .003)
            M.cyl((s * .28, 1.66, -1.1), (s * .28, 1.67, -1.1), .0, 'Black', n=3) if False else None
            M.box((s * .952, .62, -.55), (.014, .1, .1), 'Ottone', .003)
        M.tube([(0, 1.58, -2.0), (0, 1.66, -2.2), (0, 1.7, -2.45)], .01, 'Chrome', 6)
    return car('CarLimo', 'Black', (3.0, -3.02), .95, .98, 1.6, .94, (1.62, 1.12, -2.02, -2.34), (2.12, -2.1), .37, doors=4, tail=1.0, extra=ex, snout='nessuna', eye=.13, two='Cuoio', soft_=.26, fari='quadri', posti=3)


@prop
def Gelati():
    """Furgone dei gelati: tendina, banco aperto e un cono gigante sul tetto."""
    M = car('Gelati', 'Cream', (2.14, .55), .95, 1.12, 1.98, 1.0, (1.42, .92, .62, .55), (1.42, -1.5), .37, doors=0, tail=1.12, snout='listelli', eye=.135)
    y0, y1, z0, z1, w = .4, 2.3, -2.3, .66, .95
    M.soft((0, (y0 + y1) / 2, (z0 + z1) / 2), (w * 2, y1 - y0, z1 - z0), 'Cream', .22, 40, 20); M.box((0, .75, (z0 + z1) / 2), (w * 2.02, .34, z1 - z0 - .12), 'Pink', .05)
    for s in (-1, 1):
        q = Mesh('guancia'); q.soft((s * (w - .14), .47, -1.5), (.42, .8, 1.24), 'Pink', .55, 34, 18); c = Mesh('foro'); c.cyl((s * .3, .37, -1.5), (s * 1.6, .37, -1.5), .43, 'Black', n=30); c.box((s * w, -.35, -1.5), (3, 1.2, 1.6), 'Black'); carve(M, q, [(c, 'm')], 'Pink')
        M.cyl((s * (w - .3), .37, -1.5), (s * (w + .01), .37, -1.5), .42, 'Black', n=28)
        # finestra di vendita, banchino, tenda a righe
        M.box((s * (w + .005), 1.5, -.85), (.03, .7, 1.5), 'Interior', .02); M.box((s * (w + .08), 1.13, -.85), (.22, .05, 1.6), 'WoodPale', .015)
        for i in range(8):
            z = -1.65 + i * .2; a, b = (s * (w + .02), 1.95, z), (s * (w + .5), 1.7, z)
            v = [a, (a[0], a[1], z + .2), (b[0], b[1], z + .2), b, (b[0], b[1] - .1, z + .1)]
            M.add(v, [(0, 1, 2, 3), (3, 2, 1, 0), (3, 2, 4), (4, 2, 3)], 'Pink' if i % 2 else 'White', False, orient=False)
        for k, (z, c) in enumerate(((-1.3, 'Pink'), (-1.05, 'Lemon'), (-.8, 'White'), (-.55, 'Leaf1'), (-.3, 'Plum'))):
            M.lathe((s * (w + .08), 1.155, z), [(.001, 0), (.05, 0), (.075, .1), (.06, .1), (.001, .1)], 'Chrome', 14); M.ball((s * (w + .08), 1.27, z), (.065, .055, .065), c, 14, 9)
        M.text('GELATI', (s * (w + .012), 2.13, -.85), .22, 'Red', .012, yaw=-90 * s)
        M.ball((s * .72, 1.0, z0 - .0), (.08, .11, .04), 'TailLamp', 16, 10)
    M.lathe((0, 2.26, -.9), [(.001, 0), (.06, 0), (.34, .78), (.3, .8), (.001, .78)], 'WoodPale', 26)
    for i in range(7):
        a = i * TAU / 7; M.tube([(.06 * m.cos(a), 2.28, -.9 + .06 * m.sin(a)), (.345 * m.cos(a + .5), 3.03, -.9 + .345 * m.sin(a + .5))], .012, 'Wood', 5); M.tube([(.06 * m.cos(a), 2.28, -.9 + .06 * m.sin(a)), (.345 * m.cos(a - .5), 3.03, -.9 + .345 * m.sin(a - .5))], .012, 'Wood', 5)
    M.ball((0, 3.2, -.9), (.38, .3, .38), 'Pink', 28, 18, .05, 2); M.ball((.06, 3.5, -.88), (.28, .24, .28), 'White', 26, 16, .05, 3); M.ball((.02, 3.72, -.9), .075, 'Red', 16, 11); M.tube([(.02, 3.76, -.9), (.05, 3.88, -.9), (.13, 3.93, -.9)], .01, 'Vine', 5)
    M.box((0, .43, (z0 + z1) / 2), (w * 1.9, .08, z1 - z0), 'Iron'); M.tube([(-.93, .4, z0 + .1), (-.7, .38, z0 - .06), (.7, .38, z0 - .06), (.93, .4, z0 + .1)], .08, 'Chrome', 10)
    return M


@prop
def Apetta():
    """Tre ruote, un faro solo e un cassone pieno di frutta."""
    M = Mesh('Apetta')
    # cabina tonda, aperta ai lati
    sec = lambda y, w, a, b: [((w) * m.copysign(abs(m.cos(q)) ** .55, m.cos(q)), y, (a + b) / 2 + (a - b) / 2 * m.copysign(abs(m.sin(q)) ** .55, m.sin(q))) for q in np.linspace(0, TAU, 45)[:-1]]
    solid = Mesh('s'); solid.loft([sec(.26, .5, 1.12, .1), sec(.34, .6, 1.24, .02), sec(.8, .63, 1.27, 0), sec(1.02, .62, 1.18, 0), sec(1.5, .57, .92, .02), sec(1.62, .52, .82, .08), sec(1.68, .4, .7, .18)], 'CarF')
    h = Mesh('v'); h.loft([sec(.36, .53, 1.1, .08), sec(.9, .56, 1.12, .07), sec(1.48, .5, .84, .09), sec(1.58, .42, .74, .16)], 'Interior')
    d = Mesh('d'); d.prism(rounded(-1.0, .36, 1.0, .82, .0, 1), .5, 1.44, 'Interior'); w1 = Mesh('w'); w1.prism([(-.47, 1.04), (.47, 1.04), (.42, 1.46), (-.42, 1.46)], .5, 2, 'Interior', 'z'); w2 = Mesh('w'); w2.prism([(-.36, 1.08), (.36, 1.08), (.33, 1.42), (-.33, 1.42)], -.5, .3, 'Interior', 'z')
    carve(M, solid, [(q, 'm') for q in (h, d, w1, w2)], 'CarF')
    M.add([(-.46, 1.05, 1.15), (.46, 1.05, 1.15), (.41, 1.45, .945), (-.41, 1.45, .945)], [(0, 1, 2, 3), (3, 2, 1, 0)], 'CarGlass', False, orient=False); M.tube([(-.48, 1.03, 1.16), (.48, 1.03, 1.16), (.43, 1.47, .935), (-.43, 1.47, .935), (-.48, 1.03, 1.16)], .018, 'Black', 6)
    M.cyl((.02, 1.06, 1.17), (.2, 1.34, 1.02), .008, 'Black', n=5)
    M.soft((0, .43, .24), (.94, .16, .38), 'Leather', .5, 24, 12); M.soft((0, .7, .1), (.9, .44, .1), 'Leather', .5, 24, 12)
    M.cyl((0, .4, .98), (0, .98, .76), .022, 'Chrome', n=9); M.tube([(-.3, 1.0, .68), (-.18, 1.03, .76), (0, 1.0, .78), (.18, 1.03, .76), (.3, 1.0, .68)], .018, 'Chrome', 7)
    for s in (-1, 1):
        M.cyl((s * .24, 1.015, .72), (s * .34, .99, .66), .03, 'Rubber', n=10)
        M.cyl((s * .6, 1.1, 1.05), (s * .74, 1.2, 1.05), .01, 'Chrome', n=6); M.ball((s * .76, 1.24, 1.05), (.06, .07, .02), 'Chrome', 14, 9)
        M.ball((s * .5, .74, 1.24), (.04, .04, .025), 'Orange', 12, 8)
        # cassone
        M.box((s * .66, .88, -.72), (.06, .36, 1.42), 'CarF', .02); M.tube([(s * .7, 1.08, -.03), (s * .7, 1.08, -1.42)], .02, 'Chrome', 6)
        q = Mesh('g'); q.soft((s * .62, .42, -.92), (.3, .56, .92), 'CarF', .55, 28, 14); c = Mesh('f'); c.cyl((s * .2, .27, -.92), (s * 1.4, .27, -.92), .31, 'Black', n=26); c.box((s * .6, -.3, -.92), (2, .9, 1.2), 'Black'); carve(M, q, [(c, 'm')], 'CarF')
        M.ball((s * .56, .62, -1.46), (.05, .07, .03), 'TailLamp', 12, 8)
    M.box((0, .7, -.72), (1.36, .06, 1.42), 'WoodPale', .01); M.box((0, .88, -1.42), (1.34, .36, .06), 'CarF', .02); M.box((0, .88, -.02), (1.34, .36, .05), 'CarF', .02); M.box((0, .5, -.7), (.5, .3, 1.3), 'Iron', .04)
    r = random.Random(3)
    for x, z, k in ((-.33, -.36, 'arancia'), (.33, -.36, 'pomodoro'), (-.33, -1.02, 'mela'), (.33, -1.02, 'insalata')):
        for sx in (-1, 1):
            M.box((x + sx * .27, .86, z), (.03, .24, .58), 'WoodPale', .006); M.box((x, .86, z + sx * .29), (.54, .24, .03), 'WoodPale', .006)
        for i in range(4):
            for j in range(4):
                if k == 'insalata' and (i % 2 or j % 2):
                    continue
                s_ = .055 if k != 'insalata' else .1; M.ball((x - .19 + i * .125 + (.06 if k == 'insalata' else 0), .95 + r.uniform(-.01, .02), z - .2 + j * .132 + (.06 if k == 'insalata' else 0)), s_, {'arancia': 'Citrus', 'pomodoro': 'Tomato', 'mela': 'Apple', 'insalata': 'Lettuce'}[k], 9, 6, .12 if k == 'insalata' else 0, i + j)
    # faro tondo e parafango davanti
    R = .13
    M.cyl((0, .84, 1.12), (0, .84, 1.27), R * 1.2, 'CarF', R * 1.12, 26); M.cyl((0, .84, 1.26), (0, .84, 1.275), R, 'Chrome', n=26); M.ball((0, .84, 1.274), (R * .94, R * .94, R * .3), 'HeadLamp', 22, 11); M.tube([(R * 1.05 * m.cos(a), .84 + R * 1.05 * m.sin(a), 1.275) for a in np.linspace(0, TAU, 25)], .017, 'Chrome', 6)
    M.soft((0, .4, 1.1), (.26, .34, .6), 'CarF', .7, 24, 14); M.tube([(-.6, .33, .95), (-.45, .32, 1.22), (0, .31, 1.32), (.45, .32, 1.22), (.6, .33, .95)], .05, 'Chrome', 9)
    M.box((0, .7, -1.47), (.34, .12, .02), 'White', .005)
    M.solid((0, .85, -.1), (1.3, 1.6, 2.8))
    return M


@prop
def Bus():
    """Corriera anni Sessanta: rossa sotto, crema sopra, muso tondo, mascherina e fari cromati."""
    st = [(4.62, .94, .52, 2.42), (4.52, 1.1, .38, 2.8), (4.2, 1.2, .3, 2.98), (0, 1.2, .3, 3), (-4.2, 1.2, .3, 2.98), (-4.5, 1.14, .36, 2.85), (-4.58, 1, .5, 2.42)]
    M = Mesh('Bus')
    M.loft([superellipse(b, c, d, a, 28, .28) for a, b, c, d in st], 'Red')
    M.loft([superellipse(b + .006, 1.2, d + .008, a * 1.003, 28, .24) for a, b, c, d in st], 'Cream')
    M.box((0, 3.04, -.2), (1.7, .1, 6.4), 'Cream', .045)
    for s in (-1, 1):
        for z in np.linspace(-3.1, 2.7, 7):
            M.cyl((s * .8, 3.06, z), (s * .8, 3.2, z), .014, 'Chrome', n=8)
        M.tube([(s * .8, 3.2, z) for z in (-3.2, 0, 2.8)], .02, 'Chrome', 8)
        for i in range(8):
            M.box((s * 1.2, 1.88, -3.62 + i * 1.03), (.05, .92, .9), 'Glass', .022)
            M.box((s * 1.2, 2.2, -3.62 + i * 1.03), (.062, .025, .88), 'Chrome', .008)
        # filo cromato lungo la cintura, che scende a punta sul muso
        M.tube([(s * 1.222, 1.2, z) for z in (-4.15, 0, 4.0)] + [(s * 1.13, 1.17, 4.5), (s * .92, 1.08, 4.7), (s * .45, .86, 4.76), (0, .7, 4.77)], .024, 'Chrome', 8)
        M.tube([(s * 1.222, .58, z) for z in (-2.0, 0, 2.2)], .02, 'Chrome', 8)
        for z in (2.9, -2.7):
            M.cyl((s * .9, .45, z), (s * 1.215, .45, z), .58, 'Black', n=28)
            M.tube([(s * 1.21, .45 + .6 * m.sin(a), z + .6 * m.cos(a)) for a in np.linspace(-.06, m.pi + .06, 19)], .045, 'Red', 8)
        # fari tondi con la ghiera
        M.cyl((s * .72, .84, 4.55), (s * .72, .84, 4.72), .165, 'Red', n=28); M.torus((s * .72, .84, 4.72), .15, .026, 'Chrome', 28, 8, axis='z') if hasattr(M, 'torus') else M.tube([(s * .72 + .15 * m.cos(a), .84 + .15 * m.sin(a), 4.72) for a in np.linspace(0, TAU, 25)], .026, 'Chrome', 8)
        M.ball((s * .72, .84, 4.71), (.136, .136, .05), 'HeadLamp', 22, 12)
        M.ball((s * .98, 1.1, 4.62), (.05, .05, .05), 'NeonGold', 14, 10)
        # parabrezza in due metà, tergicristalli, specchi a orecchio
        M.box((s * .43, 1.84, 4.62), (.78, .92, .06), 'Glass', .028)
        M.tube([(s * .1, 1.42, 4.665), (s * .5, 1.68, 4.665)], .012, 'Black', 6)
        M.tube([(s * 1.08, 2.3, 4.42), (s * 1.32, 2.36, 4.72), (s * 1.36, 2.2, 4.74)], .02, 'Chrome', 8); M.box((s * 1.36, 2.03, 4.74), (.17, .32, .06), 'Black', .025); M.box((s * 1.36, 2.03, 4.708), (.13, .27, .01), 'Steel', .004)
        M.ball((s * .86, .95, -4.6), (.1, .15, .05), 'TailLamp', 18, 10); M.ball((s * .86, .68, -4.6), (.07, .07, .04), 'NeonGold', 14, 8)
        M.text('BAR LUNA   il caffè che ti guarda', (s * 1.232, .8, 0), .27, 'Cream', .012, yaw=-90 * s)
    M.box((0, 1.84, 4.63), (.06, .96, .07), 'Chrome', .02)
    # mascherina a listelli e stemma
    M.box((0, .62, 4.7), (.86, .3, .05), 'Black', .02)
    for k in range(5):
        M.box((0, .52 + k * .052, 4.735), (.84, .018, .03), 'Chrome', .006)
    M.ball((0, .95, 4.72), (.12, .12, .04), 'Chrome', 22, 10); M.ball((0, .95, 4.745), (.085, .085, .03), 'Red', 20, 10)
    # tabella luminosa
    M.box((0, 2.62, 4.6), (1.56, .32, .14), 'Red', .05); M.box((0, 2.62, 4.665), (1.42, .22, .04), 'Black', .015)
    M.text('7  CENTRO', (0, 2.62, 4.69), .19, 'NeonGold', .02, yaw=180)
    M.box((0, 1.95, -4.6), (1.4, .8, .06), 'Glass', .028); M.box((0, 1.16, -4.62), (.62, .2, .04), 'Cream', .01); M.text('LE DUE RIVE', (0, 1.16, -4.645), .1, 'Black', .008)
    for q, d in ((4.78, 1), (-4.68, -1)):
        M.tube([(-1.12, .42, q - .32 * d), (-1.0, .42, q - .06 * d), (-.6, .42, q), (0, .42, q + .02 * d), (.6, .42, q), (1.0, .42, q - .06 * d), (1.12, .42, q - .32 * d)], .075, 'Chrome', 10)
        for s in (-1, 1):
            M.ball((s * .42, .45, q + .03 * d), (.055, .12, .07), 'Chrome', 14, 10)
    return M


@prop
def Scooter():
    """Motorino panciuto: scudo largo, cromature, sella da nonna."""
    M = Mesh('Scooter')
    for z in (.62, -.56):
        M.loft([[(x, .22 + r_ * m.sin(a), z + r_ * m.cos(a)) for a in np.linspace(0, TAU, 27)[:-1]] for x, r_ in ((-.03, .13), (-.052, .17), (-.052, .205), (-.03, .222), (.03, .222), (.052, .205), (.052, .17), (.03, .13), (-.03, .13))], 'Rubber', caps=False)
        for s in (-1, 1):
            M.lathe((0, 0, 0), [(.001, 0), (.001, .001)], 'Chrome', 3) if False else M.ball((s * .02, .22, z), (.025, .13, .13), 'Chrome', 20, 12)
    # coda a goccia con le due guance
    for s in (-1, 1):
        M.soft((s * .12, .47, -.52), (.26, .42, .84), 'CarF', .8, 30, 18)
        M.ball((s * .245, .47, -.5), (.012, .1, .22), 'Chrome', 16, 10); M.ball((s * .1, .62, -.95), (.035, .035, .025), 'Orange', 10, 7)
    M.soft((0, .56, -.45), (.28, .3, .84), 'CarF', .7, 26, 14); M.ball((0, .57, -.94), (.055, .045, .03), 'TailLamp', 14, 9)
    M.soft((0, .765, -.3), (.32, .15, .46), 'Leather', .6, 28, 14); M.soft((0, .79, -.66), (.28, .14, .34), 'Leather', .6, 28, 14)
    M.tube([(-.13, .8, -.8), (-.1, .92, -.93), (.1, .92, -.93), (.13, .8, -.8)], .014, 'Chrome', 7)
    M.soft((0, .27, .1), (.42, .09, .62), 'CarF', .5, 26, 10)
    for i in range(4):
        M.box((-.12 + i * .08, .322, .1), (.03, .012, .44), 'Rubber', .005)
    # scudo curvo
    g = [[(w * q, y, z - .1 * abs(q) ** 2.2) for q in np.linspace(-1, 1, 13)] for y, z, w in ((.28, .36, .2), (.4, .43, .25), (.6, .47, .27), (.78, .47, .25), (.9, .44, .19))]
    M.sheet(g, 'CarF', True); M.sheet([[(x, y, z - .018) for x, y, z in r_] for r_ in g], 'Cream', True, flip=True)
    M.tube([p for p in [r_[0] for r_ in g]] + [p for p in g[-1][1:-1]] + [r_[-1] for r_ in g[::-1]], .014, 'Chrome', 6)
    M.soft((0, .36, .63), (.2, .24, .56), 'CarF', .8, 26, 14)
    M.cyl((0, .24, .62), (0, 1.0, .42), .035, 'Chrome'); M.ball((0, .62, .5), (.035, .05, .035), 'Chrome', 14, 9)
    # testa: manubrio carenato con faro-occhio e palpebra
    M.soft((0, 1.0, .44), (.34, .19, .22), 'CarF', .8, 26, 14)
    R = .085; M.ball((0, 1.0, .545), (R, R, .035), 'HeadLamp', 20, 12); M.tube([(R * 1.06 * m.cos(a), 1.0 + R * 1.06 * m.sin(a), .545) for a in np.linspace(0, TAU, 23)], .012, 'Chrome', 6)
    M.cyl((-.3, 1.03, .4), (.3, 1.03, .4), .02, 'Chrome', n=8)
    for s in (-1, 1):
        M.cyl((s * .22, 1.03, .4), (s * .35, 1.03, .4), .031, 'Rubber', n=10); M.cyl((s * .18, 1.04, .42), (s * .27, 1.22, .4), .008, 'Chrome', n=5)
        M.ball((s * .28, 1.25, .39), (.06, .06, .018), 'Chrome', 14, 9)
    M.solid((0, .6, -.1), (.5, 1.2, 1.7))
    return M


def ring_x(x, r, n=56, f=None):
    return [(x, r * (f(i) if f else 1) * m.sin(i * TAU / n), r * (f(i) if f else 1) * m.cos(i * TAU / n)) for i in range(n)]


def hoop_(M, prof, mat, s=1, thick=.014):
    """Anello pieno da un profilo (x, raggio): spessore verso l'interno, un volume chiuso."""
    back = [(x - thick, r) for x, r in prof[::-1]]
    M.loft([ring_x(s * x, r) for x, r in prof + back + prof[:1]], mat, caps=False)


def tyre(M, band=None, chunky=False, inner=.68, w=.1):
    """Gomma vera: spalla bombata, scanalature, tasselli; band: fascia bianca sul fianco."""
    block = lambda i: 1 if i % 2 else (.96 if chunky else .994)
    prof = [(-w * .7, inner), (-w * .98, inner + .06), (-w * 1.08, .84), (-w * 1.0, .93)]
    tread = [(-w * .9, .985, block), (-w * .55, 1.0, block), (-w * .42, .975 if not chunky else .94, None), (-w * .3, 1.0, block), (w * .3, 1.0, block), (w * .42, .975 if not chunky else .94, None), (w * .55, 1.0, block), (w * .9, .985, block)]
    M.loft([ring_x(x, r) for x, r in prof] + [ring_x(x, r, f=f) for x, r, f in tread] + [ring_x(-x, r) for x, r in prof[::-1]] + [ring_x(prof[0][0], prof[0][1])], 'Rubber', caps=False)
    if band:
        for s in (-1, 1):
            hoop_(M, [(w * 1.06, .735), (w * 1.15, .78), (w * 1.16, .85), (w * 1.1, .893)], band, s, .03)


def rim_(M, mat='Chrome', depth=.03, lip=.7, back='Iron', w=.1):
    """Cerchio: canale lucido, labbro e fondo scuro."""
    for s in (-1, 1):
        hoop_(M, [(depth + .006, .57), (depth + .016, .61), (w * .8, .64), (w * 1.08, lip - .025), (w * 1.13, lip), (w * 1.02, lip + .02)], mat, s, .012)
    M.cyl((-depth, 0, 0), (depth, 0, 0), .6, back, n=36)


def hub_(M, r, x0, x1, mat, n=24):
    for s in (-1, 1):
        M.cyl((s * x0, 0, 0), (s * x1, 0, 0), r, mat, r * .82, n)


def bolts_(M, k, r, x, size=.035, mat='Chrome'):
    for s in (-1, 1):
        for i in range(k):
            a = i * TAU / k; M.cyl((s * (x - .02), r * m.sin(a), r * m.cos(a)), (s * (x + .012), r * m.sin(a), r * m.cos(a)), size, mat, n=6)


@prop
def Wheel():
    """Berlina e taxi: copriruota bombato con feritoie e fascia bianca."""
    M = Mesh('Wheel'); tyre(M, 'White'); rim_(M)
    for s in (-1, 1):
        hoop_(M, [(.143, .01), (.14, .12), (.125, .24), (.1, .3), (.112, .4), (.1, .54), (.07, .6)], 'Chrome', s, .012)
        for i in range(12):
            a = i * TAU / 12; M.ball((s * .106, .47 * m.sin(a), .47 * m.cos(a)), (.012, .035, .035), 'Black', 8, 6)
    return M


@prop
def WheelCity():
    """Utilitaria: cerchio in tinta crema, coppetta cromata piccola."""
    M = Mesh('WheelCity'); tyre(M, None, w=.092); rim_(M, 'Cream', .035, back='Cream', w=.092); hub_(M, .3, .03, .1, 'Chrome')
    for s in (-1, 1):
        for i in range(10):
            a = i * TAU / 10; M.ball((s * .038, .47 * m.sin(a), .47 * m.cos(a)), (.008, .05, .05), 'Black', 9, 6)
        M.ball((s * .1, 0, 0), (.03, .24, .24), 'Chrome', 22, 10)
    return M


@prop
def WheelSport():
    """Sprint GT: cinque razze doppie, canale profondo, disco freno e pinza rossa."""
    M = Mesh('WheelSport'); tyre(M, None, inner=.72, w=.115); rim_(M, 'Steel', .02, .745, 'Black', .115)
    for s in (-1, 1):
        M.cyl((s * .022, 0, 0), (s * .036, 0, 0), .46, 'Steel', n=32); M.box((s * .045, .36, .16), (.03, .2, .16), 'Red', .02)
        for i in range(5):
            for e in (-.13, .13):
                a = i * TAU / 5 + e; b = i * TAU / 5 + e * .35
                M.tube([(s * .085, .12 * m.sin(b), .12 * m.cos(b)), (s * .1, .4 * m.sin(a), .4 * m.cos(a)), (s * .082, .68 * m.sin(a), .68 * m.cos(a))], .036, 'Chrome', 7)
    hub_(M, .15, .04, .118, 'Chrome'); bolts_(M, 5, .1, .118, .022, 'Black')
    return M


@prop
def WheelWire():
    """Spider: raggi sottili incrociati e gallettone centrale."""
    M = Mesh('WheelWire'); tyre(M, 'White', w=.095); rim_(M, 'Chrome', .012, back='Black', w=.095)
    for s in (-1, 1):
        for i in range(24):
            a = i * TAU / 24; b = a + (.42 if i % 2 else -.42); M.cyl((s * (.09 if i % 4 < 2 else .06), .12 * m.sin(a), .12 * m.cos(a)), (s * .066, .64 * m.sin(b), .64 * m.cos(b)), .008, 'Chrome', n=4)
        for i in range(2):
            a = i * m.pi + .4; M.box((s * .14, .1 * m.sin(a), .1 * m.cos(a)), (.03, .11, .07), 'Chrome', .012)
    hub_(M, .13, .03, .135, 'Chrome'); hub_(M, .07, .12, .155, 'Chrome')
    return M


@prop
def WheelOff():
    """Fuoristrada e pickup: tasselli grossi, cerchio in lamiera a otto fori."""
    M = Mesh('WheelOff'); tyre(M, None, True, .62, .125); rim_(M, 'Steel', .05, .66, 'Steel', .125)
    for s in (-1, 1):
        for i in range(24):   # tasselli di spalla
            a = i * TAU / 24; M.box((s * .125, .95 * m.sin(a), .95 * m.cos(a)), (.03, .05, .05), 'Rubber', .008)
        for i in range(8):
            a = i * TAU / 8; M.ball((s * .054, .43 * m.sin(a), .43 * m.cos(a)), (.01, .075, .075), 'Black', 10, 7)
    hub_(M, .2, .04, .13, 'Steel'); hub_(M, .11, .12, .15, 'Black'); bolts_(M, 6, .27, .06, .03)
    return M


@prop
def WheelVan():
    """Furgoni, Apetta e volante: lamiera nera, fori ovali, borchie in vista."""
    M = Mesh('WheelVan'); tyre(M, None, False, .66, .11); rim_(M, 'Steel', .045, .69, 'Iron', .11)
    for s in (-1, 1):
        for i in range(6):
            a = i * TAU / 6; M.ball((s * .05, .44 * m.sin(a), .44 * m.cos(a)), (.01, .075, .075), 'Black', 10, 7)
        M.ball((s * .06, 0, 0), (.055, .17, .17), 'Chrome', 20, 10)
    bolts_(M, 6, .245, .055, .032)
    return M


@prop
def WheelLux():
    """Limousine: fascia bianca larga, coppa a turbina e stemma d'oro."""
    M = Mesh('WheelLux'); tyre(M, 'White', w=.105); rim_(M, 'Chrome', .05, back='Chrome', w=.105)
    for s in (-1, 1):
        for i in range(20):
            a = i * TAU / 20; M.tube([(s * .1, .22 * m.sin(a), .22 * m.cos(a)), (s * .105, .42 * m.sin(a + .1), .42 * m.cos(a + .1)), (s * .07, .6 * m.sin(a + .22), .6 * m.cos(a + .22))], .02, 'Chrome', 5)
        M.ball((s * .1, 0, 0), (.045, .22, .22), 'Chrome', 24, 12); M.ball((s * .138, 0, 0), (.014, .09, .09), 'Ottone', 16, 8)
    return M


@prop
def WheelBus():
    """Autobus: doppio cerchio da lavoro con dieci dadi."""
    M = Mesh('WheelBus'); tyre(M, None, False, .64, .12); rim_(M, 'Steel', .02, .67, 'Steel', .12)
    for s in (-1, 1):
        for i in range(10):
            a = i * TAU / 10 + .3; M.ball((s * .026, .47 * m.sin(a), .47 * m.cos(a)), (.01, .055, .055), 'Black', 9, 6)
    hub_(M, .24, .02, .1, 'Steel'); hub_(M, .13, .09, .14, 'Iron'); bolts_(M, 10, .32, .04, .03)
    return M


# ---------------------------------------------------------------- natura
def tree(name, leaf, h, spread, seed, blobs=11):
    """Tronco unico con radici svasate; chioma scolpita in un volume solo, chiara dove prende luce."""
    from people import organic
    M = Mesh(name)
    r = random.Random(seed)
    lean = [(r.uniform(-.1, .1) * i, h * .13 * i, r.uniform(-.1, .1) * i) for i in range(6)]
    st = spline([(y, x, z, w) for (x, y, z), w in zip(lean, (.34, .21, .18, .16, .15, .12))], 3)
    M.loft([[(x + w * (1 + (.32 * max(0, 1 - y / .5) * m.cos(5 * a))) * m.cos(a), y - .05, z + w * (1 + (.32 * max(0, 1 - y / .5) * m.cos(5 * a))) * m.sin(a)) for a in [k * TAU / 20 for k in range(20)]] for y, x, z, w in st], 'Bark')
    top = lean[-1]
    cs = []
    for i in range(blobs):
        a = i * 2.4
        q = (i / blobs) ** .7
        c = (top[0] + spread * .62 * m.cos(a) * m.sin(q * m.pi * .9 + .3), h * (.6 + .36 * q), top[2] + spread * .62 * m.sin(a) * m.sin(q * m.pi * .9 + .3))
        cs.append((c, spread * r.uniform(.42, .6)))
        if i < 6:
            M.cyl(lean[3 if i % 2 else 4], c, .085, 'Bark', .03, 8, False)

    def crown(G):
        for i, (c, s) in enumerate(cs):
            G.ball(c, (s, s * .84, s), leaf, 18, 12, .1, seed + i)
        G.ball((top[0], h * .74, top[2]), (spread * .7, spread * .62, spread * .7), leaf, 18, 12)
    O = organic(name, crown, 1500, .15, 5, leaf)
    light = {'Leaf0': 'Leaf1', 'Leaf2': 'Leaf0', 'Leaf3': 'Leaf4'}.get(leaf, leaf)
    y0, y1 = min(p[1] for p in O.v), max(p[1] for p in O.v)
    lit, dim = [], []
    for g in O.f:
        p = [np.array(O.v[i]) for i in g]
        cy = sum(q[1] for q in p) / len(p)
        w = noise.noise(Vector(tuple(sum(p) / len(p) * .8)))
        (lit if (cy - y0) / (y1 - y0) + .35 * w > .55 else dim).append(g)
    for mt, fs in ((light, lit), (leaf, dim)):
        used = sorted({i for g in fs for i in g})
        ix = {v: k for k, v in enumerate(used)}
        M.add([O.v[i] for i in used], [tuple(ix[i] for i in g) for g in fs], mt, True, orient=False)
    M.solid((0, 1, 0), (.42, 2, .42))
    return M


def crowned(name, build, blobs, dark, light, tris, voxel=.13, solid=.42):
    """Chioma scolpita su un tronco a scelta; la parte alta prende il colore di luce."""
    from people import organic
    M = Mesh(name)
    build(M)

    def crown(G):
        for i, (c, s) in enumerate(blobs):
            G.ball(c, s, dark, 16, 11, .12, i * 7 + len(name))
    O = organic(name, crown, tris, voxel, 4, dark)
    y0, y1 = min(p[1] for p in O.v), max(p[1] for p in O.v)
    part_ = {dark: [], light: []}
    for g in O.f:
        p = [np.array(O.v[i]) for i in g]; c = sum(p) / len(p)
        n = np.cross(p[1] - p[0], p[2] - p[0]); n = n / (np.linalg.norm(n) or 1)   # chiaro dove guarda il cielo
        part_[light if abs(n[1]) * (1 if c[1] > y0 + .3 * (y1 - y0) else 0) > .62 else dark].append(g)
    for mt, fs in part_.items():
        used = sorted({i for g in fs for i in g}); ix = {v: k for k, v in enumerate(used)}
        if fs:
            M.add([O.v[i] for i in used], [tuple(ix[i] for i in g) for g in fs], mt, True, orient=False)
    M.solid((0, 1, 0), (solid, 2, solid))
    return M


def limb(M, pts, a, b, mt='Bark', n=9):
    """Ramo o tronco che si assottiglia da a a b."""
    P = spline([(p[1], p[0], p[2], a + (b - a) * i / (len(pts) - 1)) for i, p in enumerate(pts)], 3)
    M.loft([[(x + w * m.cos(q), y, z + w * m.sin(q)) for q in [k * TAU / n for k in range(n + 1)]] for y, x, z, w in P], mt)


@prop
def TreePino():
    """Pino marittimo: tronco alto e inclinato, ombrello piatto. La riviera in un albero."""
    r = random.Random(3)

    def wood(M):
        limb(M, [(0, -.05, 0), (.05, 2, .02), (.25, 4.2, .06), (.55, 6.4, .1)], .3, .16)
        for i in range(8):
            a = i * TAU / 8 + .3; limb(M, [(.42, 5.4 + .12 * (i % 3), .08), (.5 + .9 * m.cos(a), 6.3, .1 + .9 * m.sin(a)), (.55 + 1.9 * m.cos(a), 6.95, .1 + 1.9 * m.sin(a))], .09, .035, n=7)
    B = [((.55 + q * m.cos(a), 7.15 + r.uniform(-.1, .22) - .08 * q, .1 + q * m.sin(a)), (r.uniform(.75, 1.0), r.uniform(.36, .5), r.uniform(.75, 1.0))) for q, n in ((0, 1), (1.05, 6), (2.0, 10)) for a in [k * TAU / n + q for k in range(n)]]
    return crowned('TreePino', wood, B, 'Pine', 'Leaf0', 1900)


@prop
def TreeOlivo():
    """Ulivo: due tronchi contorti e chioma argentea a cuscini staccati."""
    r = random.Random(5); B = []

    def wood(M):
        limb(M, [(0, -.05, 0), (.12, .5, .05), (-.05, 1.1, .1), (.35, 1.8, .05), (.75, 2.6, -.1)], .34, .1); limb(M, [(-.05, .3, 0), (-.28, .9, -.05), (-.2, 1.5, -.15), (-.6, 2.2, -.1), (-.9, 2.8, .15)], .24, .08); limb(M, [(.0, 1.1, .1), (.1, 1.9, .45), (.05, 2.7, .75)], .14, .05)
    for c, q in (((.95, 3.0, -.1), .85), ((-1.0, 3.1, .15), .85), ((.05, 3.0, .95), .75), ((.1, 3.5, 0), .95), ((.5, 3.3, -.7), .6), ((-.5, 3.5, -.6), .65)):
        for i in range(4):
            a = i * TAU / 4 + c[0]; B.append(((c[0] + q * .5 * m.cos(a), c[1] + r.uniform(-.12, .2), c[2] + q * .5 * m.sin(a)), (q * .55, q * .42, q * .55)))
    return crowned('TreeOlivo', wood, B, 'Olive', 'OliveB', 1900, .11)


@prop
def TreeBetulla():
    """Betulla: tre fusti bianchi macchiati, foglia chiara e leggera."""
    r = random.Random(7); B = []
    stems = (((0, 0), (.25, .1), 6.6), ((.28, .12), (.95, .35), 5.8), ((-.2, -.18), (-.7, -.5), 5.2))

    def wood(M):
        for (x, z), (u, v), h in stems:
            limb(M, [(x, -.05, z), (x + (u - x) * .3, h * .35, z + (v - z) * .3), (u, h * .72, v), (u * 1.05, h, v * 1.05)], .115, .03, 'Birch')
            for i in range(9):
                t_ = .06 + i * .085; a = i * 2.4; px, pz = x + (u - x) * min(1, t_ * 1.3), z + (v - z) * min(1, t_ * 1.3); w = .115 - .06 * t_
                M.box((px + w * .8 * m.cos(a), h * t_, pz + w * .8 * m.sin(a)), (.1, .035, .1), 'Bark', .01)
    for _, (u, v), h in stems:
        for i in range(8):
            q = i / 7; a = i * 2.4; B.append(((u + .62 * (1 - .4 * q) * m.cos(a), h * (.52 + .5 * q), v + .62 * (1 - .4 * q) * m.sin(a)), (.74 - .26 * q, .66 - .14 * q, .74 - .26 * q)))
    return crowned('TreeBetulla', wood, B, 'Leaf1', 'Birchleaf', 2100, .11, .5)


@prop
def TreeCiliegio():
    """Ciliegio in fiore: rami bassi aperti a ventaglio e nuvole rosa."""
    r = random.Random(9); B = []

    def wood(M):
        limb(M, [(0, -.05, 0), (.05, .7, .02), (0, 1.5, 0)], .24, .16)
        for i in range(6):
            a = i * TAU / 6 + .2; limb(M, [(0, 1.35, 0), (.75 * m.cos(a), 2.3, .75 * m.sin(a)), (1.6 * m.cos(a), 3.2 + .3 * (i % 2), 1.6 * m.sin(a))], .1, .035, n=7)
    for i in range(6):
        a = i * TAU / 6 + .2
        for q, y in ((.95, 2.9), (1.55, 3.4), (1.2, 3.8)):
            B.append(((q * m.cos(a + r.uniform(-.2, .2)), y + .25 * (i % 2), q * m.sin(a)), r.uniform(.5, .68)))
    B.append(((0, 4.0, 0), .85))
    return crowned('TreeCiliegio', wood, B, 'Blossom', 'BlossomB', 2000, .12)


@prop
def TreePlatano():
    """Platano da viale: tronco chiaro a chiazze, chioma larga e profonda."""
    r = random.Random(11); B = []

    def wood(M):
        limb(M, [(0, -.05, 0), (.03, 1.6, .02), (.0, 3.2, 0)], .36, .25, 'Birch', 14)
        for i in range(26):
            a, y = i * 2.4, .3 + i * .11; w = .345 - .03 * y; M.ball(((w - .045) * m.cos(a), y, (w - .045) * m.sin(a)), (.075, .17, .075), 'OliveB' if i % 3 else 'Paper', 10, 7, .2, i)
        for i in range(7):
            a = i * TAU / 7; limb(M, [(0, 3.0, 0), (.9 * m.cos(a), 4.2, .9 * m.sin(a)), (1.9 * m.cos(a), 5.5 + .5 * (i % 2), 1.9 * m.sin(a))], .15, .05, n=8)
    for q, n, y in ((0, 1, 7.4), (1.1, 5, 6.9), (1.9, 8, 5.9), (1.5, 6, 5.0)):
        for k in range(n):
            a = k * TAU / n + y; B.append(((q * m.cos(a), y + r.uniform(-.2, .25), q * m.sin(a)), r.uniform(.72, .95)))
    return crowned('TreePlatano', wood, B, 'Leaf2', 'Leaf1', 2200, .15, .7)


@prop
def TreeSalice():
    """Salice piangente: calotta e lunghi rami che scendono quasi a terra."""
    r = random.Random(13); M = Mesh('TreeSalice')
    limb(M, [(0, -.05, 0), (.12, 1.2, .05), (.05, 2.4, 0), (.2, 3.4, .1)], .3, .18)
    for i in range(7):
        a = i * TAU / 7; limb(M, [(.12, 2.7, .05), (.8 * m.cos(a), 3.9, .8 * m.sin(a)), (1.5 * m.cos(a), 4.3, 1.5 * m.sin(a))], .1, .03, n=7)
    for i in range(58):
        a = i * 2.39996; q = 1.95 * ((i + .5) / 58) ** .5; top = 4.75 - .16 * q * q; l = top - r.uniform(.7, 1.6) * (1.25 - .3 * q / 2)
        w = r.uniform(.17, .27); n_ = 7
        rows = []
        for k in range(n_ + 1):
            u = k / n_; o = q + .42 * m.sin(u * 1.5); ww = w * (.7 + .5 * m.sin(m.pi * min(1, u * 1.2))) * (1 - .75 * u ** 3)
            rows.append([(o * m.cos(a) + ww * m.cos(b) * .9, top - l * u ** 1.12 + .05 * m.sin(u * 9 + i), o * m.sin(a) + ww * m.sin(b) * .9) for b in [h * TAU / 7 for h in range(8)]])
        M.loft(rows, 'Birchleaf' if i % 3 == 0 else 'Leaf1')
    M.ball((0, 4.55, 0), (1.5, .5, 1.5), 'Leaf1', 22, 12, .08, 3); M.solid((0, 1, 0), (.5, 2, .5))
    return M


@prop
def TreeA():
    return tree('TreeA', 'Leaf0', 6, 2.1, 1)


@prop
def TreeB():
    return tree('TreeB', 'Leaf2', 7.4, 2.3, 5, 13)


@prop
def TreeC():
    return tree('TreeC', 'Leaf3', 4.6, 1.7, 9, 9)


def pine(name, h, seed):
    M = Mesh(name)
    r = random.Random(seed)
    # gli alberi grandi mostrano il tronco e ci si passa sotto: i primi rami stanno sopra la testa
    low = 2.25 if h >= 7 else h * .14
    M.cyl((0, 0, 0), (0, h * .9, 0), .2, 'Bark', .05, 8)
    if h >= 7:
        M.lathe((0, -.05, 0), [(.42, 0), (.28, .16), (.21, .5), (.2, .8)], 'Bark', 10)
        for k in range(4):
            a = k * 1.9; M.tube([(.17 * m.cos(a), 1.15 + .2 * k, .17 * m.sin(a)), (.5 * m.cos(a), 1.28 + .2 * k, .5 * m.sin(a))], .025, 'Bark', 5)
    n = 7
    for j in range(n):
        t = j / n
        y = low + (h * .92 - low) * t
        rad = h * .24 * (1 - t) + .22
        k = 14
        ring = [(rad * (1 if i % 2 else .7) * r.uniform(.9, 1.1) * m.cos(i * TAU / k + j), y - (.3 if i % 2 else .1) * (1 - t * .5), rad * (1 if i % 2 else .7) * m.sin(i * TAU / k + j)) for i in range(k)]
        mid = [(p[0] * .5, y + h * .06, p[2] * .5) for p in ring]
        tip = [(p[0] * .06, y + h * .2, p[2] * .06) for p in ring]
        M.loft([ring, mid, tip], 'Pine', False)
    return M


@prop
def PineA():
    M = pine('PineA', 7, 2); M.solid((0, 1.1, 0), (.5, 2.2, .5)); return M


@prop
def PineB():
    M = pine('PineB', 10, 6); M.solid((0, 1.1, 0), (.55, 2.2, .55)); return M


@prop
def Cypress():
    """Cipresso: fuso affusolato, un solo volume mosso da ciuffi."""
    M = Mesh('Cypress')
    M.lathe((0, -.05, 0), [(.24, 0), (.15, .25), (.13, 1.1)], 'Bark', 14)
    n, k = 26, 30
    rows = []
    for j in range(k + 1):
        t = j / k
        w = .82 * m.sin(m.pi * min(1, t ** .62)) ** .8 * (1 - .25 * t) + .01
        rows.append([(w * (1 + .13 * m.sin(5 * a + t * 9) + .1 * noise.noise(Vector((m.cos(a) * 2, t * 9, m.sin(a) * 2)))) * m.cos(a), .55 + 5.7 * t, w * (1 + .13 * m.sin(5 * a + t * 9) + .1 * noise.noise(Vector((m.cos(a) * 2, t * 9, m.sin(a) * 2)))) * m.sin(a)) for a in [i * TAU / n for i in range(n)]])
    M.loft(rows, 'Leaf2')
    M.solid((0, 1.5, 0), (.6, 3, .6))
    return M


@prop
def Bush():
    """Cespuglio fiorito, scolpito in un volume solo."""
    from people import organic
    M = Mesh('Bush')

    def body(G):
        for i in range(6):
            a = i * TAU / 5
            q = 0 if i == 5 else .4
            G.ball((q * m.cos(a), .3 + (.16 if i == 5 else 0), q * m.sin(a)), (.4, .37, .4), 'Leaf0', 14, 9, .1, i)
    O = organic('Bush', body, 420, .06, 4, 'Leaf0')
    M.add(O.v, O.f, 'Leaf0', True, orient=False)
    for i in range(12):
        a, e = i * 2.4, .35 + .5 * (i % 4) / 4
        p = (.68 * m.cos(a) * m.cos(e), .32 + .5 * m.sin(e), .68 * m.sin(a) * m.cos(e))
        for k in range(5):
            b = k * TAU / 5
            M.ball((p[0] + .045 * m.cos(b), p[1] + .03 * m.sin(b * 2), p[2] + .045 * m.sin(b)), (.035, .026, .035), ['Pink', 'White', 'Yellow'][i % 3], 7, 5)
    return M


def rock(name, seed, s, mat='Rock'):
    M = Mesh(name)
    M.ball((0, s * .28, 0), (s, s * .7, s * .82), mat, 16, 11, .3, seed)
    M.ball((s * .75, s * .1, s * .3), (s * .5, s * .38, s * .45), mat, 13, 9, .28, seed + 4)
    return M


@prop
def RockA():
    return rock('RockA', 3, 1.3)


@prop
def RockB():
    return rock('RockB', 8, .7)


@prop
def Hedge():
    M = Mesh('Hedge')
    for i in range(7):
        M.ball((-1.5 + i * .5, .46, 0), (.42, .5, .34), 'Leaf2' if i % 2 else 'Leaf0', 10, 7, .22, i)
    return M


@prop
def Cloud():
    return cloud('Cloud', 3, 5.2, 9)


@prop
def CloudB():
    return cloud('CloudB', 11, 3.6, 6)


@prop
def CloudC():
    return cloud('CloudC', 27, 7.4, 13)


def cloud(name, seed, half, lumps):
    """Cumulo: grappoli di sfere fuse in un volume solo, la parte bassa schiacciata senza tagli."""
    from people import organic
    r = random.Random(seed)

    def puff(G):
        for i in range(lumps):
            u = (i + .5) / lumps * 2 - 1
            s = half * (.2 + .24 * (1 - u * u)) * r.uniform(.85, 1.15)
            G.ball((u * half, s * .35, r.uniform(-.25, .25) * half), (s * 1.12, s, s), 'Cloud', 24, 16)
            for _ in range(3):
                q = s * r.uniform(.42, .7)
                G.ball((u * half + r.uniform(-.8, .8) * s, s * r.uniform(.6, 1.05), r.uniform(-.7, .7) * s), (q, q, q), 'Cloud', 18, 12)
    O = organic(name, puff, 5200, .17, 12, 'Cloud')
    M = Mesh(name)
    M.add([(x, y if y > 0 else y * .22, z) for x, y, z in O.v], O.f, 'Cloud', True, orient=False)
    return M


# ---------------------------------------------------------------- arredo urbano
@prop
def Lamp1():
    M = Mesh('Lamp1')
    M.lathe((0, 0, 0), [(.26, 0), (.26, .12), (.17, .2), (.13, .5), (.15, .56), (.075, .7), (.06, 3.3), (.09, 3.36), (.05, 3.45)], 'Iron', 14)
    for s in (-1, 1):
        M.tube([(0, 3.1, 0), (s * .2, 3.45, 0), (s * .5, 3.62, 0), (s * .78, 3.52, 0)], .03, 'Iron', 7)
        M.tube([(s * .08, 3, 0), (s * .3, 3.12, 0), (s * .36, 3.3, 0), (s * .26, 3.38, 0)], .018, 'Iron', 6)
        M.lathe((s * .78, 3.0, 0), [(.07, 0), (.17, .07), (.21, .34), (.19, .36)], 'Bulb', 12)
        M.lathe((s * .78, 3.36, 0), [(.26, 0), (.2, .07), (.07, .16), (.03, .24)], 'Iron', 12)
    M.solid((0, 1.5, 0), (.2, 3, .2))
    return M


@prop
def Lamp2():
    M = Mesh('Lamp2')
    M.lathe((0, 0, 0), [(.16, 0), (.14, .5), (.07, .62), (.055, 5.6)], 'Steel', 12)
    M.tube([(0, 5.5, 0), (0, 5.95, -.25), (0, 6.1, -.8), (0, 6.1, -1.5)], .045, 'Steel', 8)
    M.box((0, 6.08, -1.75), (.34, .12, .8), 'Steel', .05)
    M.box((0, 6.01, -1.75), (.24, .03, .6), 'Bulb', .01)
    M.solid((0, 1.5, 0), (.2, 3, .2))
    return M


@prop
def TrafficLight():
    M = Mesh('TrafficLight')
    M.lathe((0, 0, 0), [(.15, 0), (.13, .4), (.06, .5), (.055, 3.2)], 'Iron', 12)
    M.box((0, 3.1, -.1), (.4, 1.14, .24), 'Black', .07)
    for i, c in enumerate(('SignalGreen', 'SignalAmber', 'SignalRed')):
        y = 2.76 + i * .34
        M.ball((0, y, -.222), (.128, .128, .04), c, 22, 10)
        # visiera: solo la meta' alta, la lampada resta scoperta
        g = [[(r * m.cos(a), y + r * m.sin(a), z) for a in [m.radians(q) for q in range(5, 176, 17)]] for r, z in ((.145, -.2), (.15, -.36))]
        M.sheet(g, 'Black', True); M.sheet(g, 'Black', True, flip=True)
    return M


@prop
def ParkBench():
    M = Mesh('ParkBench')
    for s in (-1, 1):
        M.tube([(s * .7, 0, -.26), (s * .7, .42, -.24), (s * .7, .42, .18), (s * .7, .92, .33)], .03, 'Iron', 7)
        M.tube([(s * .7, .42, .16), (s * .7, 0, .3)], .03, 'Iron', 7)
        M.tube([(s * .7, .42, -.24), (s * .7, .64, -.25), (s * .7, .66, .22)], .024, 'Iron', 7)
    for i in range(4):
        M.box((0, .455, -.21 + i * .12), (1.6, .04, .1), 'Wood', .014)
    for i in range(3):
        M.box((0, .6 + i * .13, .24 + i * .038), (1.6, .1, .035), 'Wood', .014, tilt=(-16, 0))
    M.solid((0, .4, 0), (1.6, .8, .6))
    return M


@prop
def TrashCan():
    M = Mesh('TrashCan')
    M.lathe((0, 0, 0), [(.22, 0), (.27, .7), (.29, .74), (.27, .78), (.2, .8)], 'Green', 18)
    for i in range(12):
        a = i * TAU / 12
        M.cyl((.235 * m.cos(a), .04, .235 * m.sin(a)), (.28 * m.cos(a), .68, .28 * m.sin(a)), .014, 'Iron', n=5)
    M.lathe((0, .92, 0), [(.32, 0), (.27, .1), (.08, .16)], 'Iron', 18)
    for s in (-1, 1):
        M.cyl((s * .26, .76, 0), (s * .26, .93, 0), .014, 'Iron', n=6)
    return M


@prop
def Hydrant():
    M = Mesh('Hydrant')
    M.lathe((0, 0, 0), [(.18, 0), (.18, .06), (.12, .08), (.12, .5), (.16, .52), (.16, .58), (.12, .66), (.04, .74), (.04, .8)], 'Red', 16)
    for s in (-1, 1):
        M.cyl((s * .1, .4, 0), (s * .22, .4, 0), .06, 'Red', n=12)
        M.cyl((s * .2, .4, 0), (s * .24, .4, 0), .075, 'Yellow', n=8)
    return M


@prop
def Mailbox():
    M = Mesh('Mailbox')
    M.prism([(-.25, .28), (.25, .28), (.25, 1)] + [(.25 * m.cos(i * m.pi / 10), 1 + .25 * m.sin(i * m.pi / 10)) for i in range(1, 10)] + [(-.25, 1)], -.24, .24, 'Red', 'z')
    for a in (-1, 1):
        for b in (-1, 1):
            M.cyl((a * .2, 0, b * .19), (a * .2, .3, b * .19), .025, 'Iron', n=6)
    M.box((0, 1.0, -.25), (.32, .05, .03), 'Black', .01)
    M.text('POSTA', (0, .75, -.25), .12, 'White', .015)
    return M


def cover(M, x, y, z, w, h, seed, yaw=0, tilt=0):
    """Copertina di rivista: fondo, testata, figura e strilli. Mai due uguali vicine."""
    r = random.Random(seed)
    tones = ['Red', 'Blue', 'Yellow', 'Teal', 'Pink', 'Orange', 'Purple', 'White', 'Cream', 'Black', 'Green']
    a, b, c = r.sample(tones, 3)
    N = Mesh('c')
    N.box((0, 0, 0), (w, h, .012), a, .002)
    N.box((0, h * .39, -.0075), (w * .92, h * .15, .003), b)
    N.text(r.choice(['OGGI', 'VELA', 'MODA', 'AUTO', 'GOL', 'CASA', 'NOIR', 'LOTTO', 'RIVA', 'CIAK', 'POKER', 'ZIA']), (0, h * .39, -.0095), h * .13, 'White' if b in ('Black', 'Blue', 'Red', 'Purple', 'Teal', 'Green') else 'Black', .002)
    k = r.randrange(5)
    if k == 0:
        N.ball((0, h * .02, -.006), (w * .2, w * .24, .006), 'Skin', 14, 9); N.ball((0, h * .12, -.0055), (w * .24, w * .17, .006), 'Black', 14, 8); N.box((0, -h * .24, -.0075), (w * .56, h * .2, .003), c, .001)
    elif k == 1:
        N.box((0, -h * .03, -.0075), (w * .74, h * .13, .003), c, .001); N.box((-w * .02, h * .06, -.0075), (w * .4, h * .1, .003), c, .001)
        for s in (-1, 1):
            N.cyl((s * w * .22, -h * .11, -.006), (s * w * .22, -h * .11, -.011), w * .09, 'Black', n=14)
    elif k == 2:
        N.prism([(-w * .4, -h * .18), (-w * .12, h * .16), (w * .05, -h * .02), (w * .2, h * .1), (w * .4, -h * .18)], -.0095, -.005, c, 'z'); N.cyl((w * .24, h * .2, -.005), (w * .24, h * .2, -.0085), w * .08, 'Yellow', n=14)
    elif k == 3:
        N.cyl((0, 0, -.005), (0, 0, -.0095), w * .3, c, n=20); N.cyl((0, 0, -.009), (0, 0, -.012), w * .16, b, n=18)
    else:
        for i in range(4):
            N.box((-w * .27 + i * w * .18, -h * .16 + h * (.06 + .05 * i), -.0075), (w * .12, h * (.12 + .1 * i), .003), c)
    for i in range(2):
        N.box((-w * .1 + r.uniform(-.05, .05) * w, -h * (.34 + .07 * i), -.0075), (w * r.uniform(.5, .7), h * .03, .003), 'Black' if a in ('White', 'Cream', 'Yellow', 'Pink') else 'White')
    q = m.radians(tilt)
    with M.at(x, y, z, yaw):
        base = {}
        for mi, f in zip(N.mat, N.f):
            base.setdefault(mi, []).append(f)
        for mi, fs in base.items():
            used = sorted({i for f in fs for i in f})
            ix = {i: n for n, i in enumerate(used)}
            M.add([(N.v[i][0], N.v[i][1] * m.cos(q) - N.v[i][2] * m.sin(q), N.v[i][1] * m.sin(q) + N.v[i][2] * m.cos(q)) for i in used], [tuple(ix[i] for i in f) for f in fs], N.slots[mi], False, orient=False)


@prop
def BusStop():
    """Pensilina con vetri veri, panchina, tabellone e palina. Si apre verso la strada (-z)."""
    M = Mesh('BusStop')
    for s in (-1, 1):
        for z in (-.5, .62):
            M.cyl((s * 1.7, 0, z), (s * 1.7, 2.35, z), .045, 'FrameGreen', n=14); M.lathe((s * 1.7, 0, z), [(.09, 0), (.08, .05), (.05, .08)], 'Iron', 14)
        M.box((s * 1.7, 1.3, .06), (.014, 1.6, 1.0), 'Pane'); M.box((s * 1.7, .48, .06), (.04, .05, 1.04), 'FrameGreen'); M.box((s * 1.7, 2.12, .06), (.04, .05, 1.04), 'FrameGreen')
    M.box((-.55, 1.3, .62), (2.2, 1.6, .014), 'Pane')
    for y in (.48, 2.12):
        M.box((0, y, .62), (3.36, .05, .04), 'FrameGreen')
    M.box((1.12, 1.3, .62), (1.06, 1.62, .1), 'FrameGreen', .03); M.box((1.12, 1.3, .562), (.92, 1.46, .012), 'Cream'); M.text('LINEA 7', (1.12, 1.86, .55), .17, 'Red', .008); M.text('BORGO  -  RIVA', (1.12, 1.66, .55), .1, 'Black', .006)
    for i in range(6):
        M.box((1.12, 1.48 - i * .13, .553), (.7, .025, .004), 'Blue' if i % 2 else 'Black')
    # tetto curvo
    prof = [(-.95 + 1.8 * i / 14, 2.42 + .2 * m.sin(m.pi * (i + 1) / 16)) for i in range(15)]
    M.prism(prof + [(z, y - .06) for z, y in prof[::-1]], -1.95, 1.95, 'Red', 'x')
    M.box((-.5, .46, .36), (1.9, .05, .36), 'Wood', .02)
    for s in (-1.2, .2):
        M.tube([(s, 0, .2), (s, .43, .24), (s, .43, .5), (s, 0, .5)], .022, 'Iron', 8)
    M.cyl((-2.15, 0, -.45), (-2.15, 2.75, -.45), .035, 'Iron', n=12); M.cyl((-2.15, 2.6, -.5), (-2.15, 2.6, -.46), .26, 'Blue', n=30); M.cyl((-2.15, 2.6, -.46), (-2.15, 2.6, -.445), .26, 'White', n=30); M.text('7', (-2.15, 2.6, -.51), .34, 'White', .015)
    M.solid((0, 1.2, .62), (3.5, 2.4, .12))
    for s in (-1, 1):
        M.solid((s * 1.7, 1.2, .06), (.1, 2.4, 1.1))
    M.solid((-.5, .25, .36), (1.9, .5, .36))
    return M


@prop
def PhoneBox():
    M = Mesh('PhoneBox')
    M.box((0, .06, 0), (1, .12, 1), 'Red', .02)
    M.box((0, 2.42, 0), (1, .3, 1), 'Red', .06)
    M.loft([[(p[0] * a, 2.56 + b, p[1] * a) for p in rounded(-.45, -.45, .45, .45, .15, 4)] for a, b in ((1, 0), (.85, .1), (.4, .17))], 'Red')
    for a in (-1, 1):
        for b in (-1, 1):
            M.box((a * .44, 1.2, b * .44), (.1, 2.2, .1), 'Red', .02)
    for yaw in (0, 90, 180, 270):
        with M.at(yaw=yaw):
            # vetro arretrato e listelli pieni, che finiscono dentro i montanti: niente bordi che sfarfallano
            M.box((0, 1.2, -.39), (.8, 2.2, .02), 'Glass')
            for i in range(6):
                M.box((0, .4 + i * .34, -.43), (.79, .05, .06), 'Red')
            for i in (-1, 1):
                M.box((i * .14, 1.2, -.428), (.045, 2.2, .05), 'Red')
            M.text('TELEFONO', (0, 2.44, -.51), .13, 'Cream', .015)
    M.solid((0, 1.3, 0), (1, 2.6, 1))
    return M


def crate(M, x, y, z, s=.5, yaw=0, fill=None):
    with M.at(x, y, z, yaw):
        for k in range(3):
            for q in (-1, 1):
                M.box((0, .07 + k * .13, q * s * .38), (s, .1, .022), 'WoodPale', .006)
                M.box((q * s * .49, .07 + k * .13, 0), (.022, .1, s * .76), 'WoodPale', .006)
        M.box((0, .02, 0), (s, .03, s * .76), 'WoodPale')
        if fill:
            r = random.Random(int(x * 100 + z * 10))
            for i in range(4):
                for j in range(3):
                    M.ball(((i - 1.5) * s * .22, .36, (j - 1) * s * .22), s * .125, fill, 9, 6, .1, i + j)


@prop
def Crates():
    M = Mesh('Crates')
    crate(M, 0, 0, 0, .6, 8)
    crate(M, .66, 0, .05, .6, -6, 'Orange')
    crate(M, .15, .42, .02, .55, 20, 'Red')
    M.solid((.3, .4, 0), (1.3, .8, .6))
    return M


@prop
def MarketStall():
    M = Mesh('MarketStall')
    for a in (-1, 1):
        for b in (-1, 1):
            M.cyl((a * 1.3, 0, b * .6), (a * 1.3, 2.3 if b < 0 else 2.6, b * .6), .035, 'WoodDark', n=8)
    M.box((0, .8, 0), (2.7, .06, 1.3), 'WoodPale', .015)
    M.box((0, .5, -.62), (2.7, .56, .04), 'FabricGreen', .01)
    for i, c in enumerate(('Orange', 'Red', 'Leaf1', 'Yellow', 'Purple')):
        crate(M, -1.05 + i * .52, .83, -.3, .5, 0, c)
        crate(M, -1.05 + i * .52, .83, .2, .5, 0, ('Yellow', 'Leaf0', 'Red', 'Orange', 'Leaf2')[i])
    n = 9
    for i in range(n):
        x = -1.5 + i * 3 / n
        M.prism([(-1.05, 2.12), (-.5, 2.36), (.1, 2.52), (.85, 2.6), (.85, 2.64), (.1, 2.57), (-.5, 2.41), (-1.05, 2.17)], x, x + 3 / n, 'FabricRed' if i % 2 else 'FabricCream', 'x')
    M.solid((0, .6, 0), (2.7, 1.2, 1.3))
    return M


@prop
def CafeSet():
    """Tavolino da caffe' in ghisa e marmo con due sedie Thonet."""
    M = Mesh('CafeSet')
    M.lathe((0, 0, 0), [(.25, 0), (.26, .02), (.12, .05), (.045, .1), (.032, .3), (.05, .36), (.03, .42), (.03, .66), (.14, .715)], 'Iron', 22)
    M.lathe((0, .715, 0), [(.36, 0), (.385, .012), (.385, .028), (.37, .036)], 'Marble', 36); M.tube([(.388 * m.cos(a), .733, .388 * m.sin(a)) for a in np.linspace(0, TAU, 37)], .008, 'Gold', 7)
    for x, z in ((.14, .1), (-.15, -.06)):
        M.lathe((x, .752, z), [(.035, 0), (.07, .008), (.072, .012)], 'White', 20); M.lathe((x, .76, z), [(.026, 0), (.043, .05), (.045, .055), (.04, .055)], 'White', 18); M.cyl((x, .803, z), (x, .806, z), .039, 'WoodDark', n=16)
        M.tube([(x + .042, .8, z), (x + .066, .795, z), (x + .064, .775, z), (x + .036, .772, z)], .006, 'White', 7)
    for yaw in (90, 270):
        with M.at(yaw=yaw):
            z = .72
            M.lathe((0, .44, z), [(.2, 0), (.215, .015), (.2, .035)], 'WoodPale', 26)
            for a in (-1, 1):
                M.tube([(a * .19, 0, z - .16), (a * .165, .3, z - .13), (a * .15, .44, z - .12)], .015, 'WoodDark', 9)
            M.tube([(-.2, 0, z + .21), (-.175, .44, z + .15), (-.18, .7, z + .19)] + [(-.18 * m.cos(q), .78 + .2 * m.sin(q), z + .2 + .035 * m.sin(q)) for q in np.linspace(.15, m.pi - .15, 13)] + [(.18, .7, z + .19), (.175, .44, z + .15), (.2, 0, z + .21)], .016, 'WoodDark', 10)
            M.tube([(-.1, .47, z + .155), (-.105, .7, z + .19)] + [(-.105 * m.cos(q), .74 + .12 * m.sin(q), z + .195 + .02 * m.sin(q)) for q in np.linspace(.2, m.pi - .2, 9)] + [(.105, .7, z + .19), (.1, .47, z + .155)], .011, 'WoodDark', 8)
            M.tube([(.19 * m.cos(q), .2, z + .17 * m.sin(q)) for q in np.linspace(0, TAU, 25)], .01, 'WoodDark', 7)
    M.solid((0, .4, 0), (.7, .8, .7))
    return M


@prop
def Umbrella():
    M = Mesh('Umbrella')
    M.cyl((0, 0, 0), (0, 2.6, 0), .025, 'WoodPale', n=8)
    M.lathe((0, 0, 0), [(.28, 0), (.26, .07), (.06, .1)], 'StoneDark', 16)
    for i in range(12):
        a, b = i * TAU / 12, (i + 1) * TAU / 12
        c = 'FabricRed' if i % 2 else 'FabricCream'
        v = [(1.35 * m.cos(a), 2.12, 1.35 * m.sin(a)), (1.35 * m.cos(b), 2.12, 1.35 * m.sin(b)), (.7 * m.cos(b), 2.44, .7 * m.sin(b)), (.7 * m.cos(a), 2.44, .7 * m.sin(a)), (0, 2.6, 0)]
        w = [(x * .99, y - .03, z * .99) for x, y, z in v]
        d = [(1.35 * m.cos(a), 1.95, 1.35 * m.sin(a)), (1.35 * m.cos(b), 1.95, 1.35 * m.sin(b))]
        M.add(v + w, [(0, 1, 2, 3), (3, 2, 4), (8, 7, 6, 5), (9, 7, 8), (0, 5, 6, 1), (1, 6, 7, 2), (2, 7, 9, 4), (4, 9, 8, 3), (3, 8, 5, 0)], c)
        M.add([v[0], v[1], d[1], d[0]] + [(x * .98, y, z * .98) for x, y, z in (v[0], v[1], d[1], d[0])], [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)], c)
    return M


@prop
def Fountain():
    M = Mesh('Fountain')
    M.lathe((0, 0, 0), [(3.2, 0), (3.2, .14), (2.9, .2), (2.85, .55), (3.05, .62), (3.05, .72), (2.6, .72), (2.55, .3), (.1, .3)], 'Stone', 40)
    M.lathe((0, .3, 0), [(2.56, 0), (2.56, .24), (.05, .25)], 'Water', 40)
    M.lathe((0, .3, 0), [(.6, 0), (.5, .3), (.25, .5), (.22, 1.1), (.4, 1.25), (1.25, 1.5), (1.32, 1.6), (1.2, 1.6), (.2, 1.42), (.16, 2.1), (.3, 2.2), (.62, 2.4), (.66, 2.47), (.1, 2.42)], 'Marble', 32)
    M.lathe((0, 1.82, 0), [(1.18, 0), (1.18, .03), (.05, .04)], 'Water', 30)
    M.ball((0, 2.95, 0), (.18, .26, .18), 'Gold')
    for i in range(10):
        a = i * TAU / 10
        M.tube([(q * m.cos(a), y, q * m.sin(a)) for q, y in ((1.24, 1.86), (1.42, 1.8), (1.56, 1.4), (1.62, .56))], .02, 'Water', 5)
    for a in range(0, 180, 30):   # vasca tonda: ci si appoggia al bordo senza finirci dentro
        with M.at(yaw=a):
            M.solid((0, .4, 0), (6.1, .8, 1.65))
    return M


@prop
def Bollard():
    M = Mesh('Bollard')
    M.lathe((0, 0, 0), [(.1, 0), (.09, .06), (.07, .1), (.065, .72), (.09, .76), (.08, .84), (.03, .9)], 'Iron', 12)
    return M


@prop
def Planter():
    """Vaso in cotto con cespuglio tondo e fiori a corolla."""
    from people import organic
    M = Mesh('Planter')
    M.lathe((0, 0, 0), [(.25, 0), (.28, .04), (.37, .46), (.38, .49), (.44, .5), (.45, .6), (.4, .61), (.36, .54), (.04, .53)], 'RoofTile', 30)

    def body(G):
        for i in range(8):
            a = i * TAU / 7
            q = 0 if i == 7 else .2
            G.ball((q * m.cos(a), .82 + (.12 if i == 7 else .03 * (i % 2)), q * m.sin(a)), (.25, .24, .25), 'Leaf0', 14, 10, .06, i)
    O = organic('Planter', body, 420, .045, 4, 'Leaf0')
    M.add(O.v, O.f, 'Leaf0', True, orient=False)
    for i in range(14):
        a, e = i * 2.4, -.1 + 1.25 * (i % 5) / 5
        p = (.4 * m.cos(a) * m.cos(e), .84 + .33 * m.sin(e), .4 * m.sin(a) * m.cos(e))
        c = ['Red', 'Pink', 'White'][i % 3]
        for k in range(5):
            b = k * TAU / 5
            M.ball((p[0] + .032 * m.cos(b), p[1] + .02, p[2] + .032 * m.sin(b)), (.026, .02, .026), c, 7, 5)
        M.ball((p[0], p[1] + .034, p[2]), .014, 'Yellow', 6, 5)
    M.solid((0, .4, 0), (.7, .8, .7))
    return M


@prop
def Can():
    M = Mesh('Can')
    M.lathe((0, 0, 0), [(.026, 0), (.033, .008), (.033, .108), (.027, .118)], 'Red', 14)
    M.cyl((0, .118, 0), (0, .12, 0), .026, 'Chrome', n=14)
    M.lathe((0, .045, 0), [(.0335, 0), (.0335, .03)], 'White', 14)
    return M


@prop
def Pole():
    M = Mesh('Pole')
    M.cyl((0, 0, 0), (0, 8, 0), .13, 'WoodDark', .09, 10)
    for y in (7.1, 7.6):
        M.box((0, y, 0), (1.9, .1, .1), 'WoodDark', .015)
        for x in (-.8, -.3, .3, .8):
            M.lathe((x, y + .05, 0), [(.03, 0), (.05, .06), (.03, .1), (.045, .14)], 'TilesTeal', 8)
    M.solid((0, 1.5, 0), (.25, 3, .25))
    return M


@prop
def Billboard():
    M = Mesh('Billboard')
    for s in (-1, 1):
        M.cyl((s * 2, 0, .2), (s * 2, 5, .2), .12, 'Iron')
    M.box((0, 5.2, 0), (6, 3, .2), 'Cream', .05)
    M.box((0, 5.2, -.09), (5.7, 2.7, .06), 'Red')
    M.text('ROYAL CASINO', (0, 5.9, -.14), .72, 'NeonGold', .05)
    M.text('il banco non perde mai', (0, 5.1, -.14), .38, 'White', .03)
    for i in range(3):
        M.cyl((-1.2 + i * 1.2, 4.35, -.12), (-1.2 + i * 1.2, 4.35, -.17), .32, ['White', 'Yellow', 'White'][i], n=24)
        M.cyl((-1.2 + i * 1.2, 4.35, -.16), (-1.2 + i * 1.2, 4.35, -.18), .2, 'Green', n=24)
    return M


@prop
def Basket():
    M = Mesh('Basket')
    M.cyl((0, 0, .5), (0, 3.1, .5), .1, 'Iron', n=16)
    M.tube([(0, 3.05, .5), (0, 3.4, .35), (0, 3.45, .06)], .07, 'Iron', 10)
    M.box((0, 3.5, 0), (1.8, 1.15, .07), 'White', .03)
    for a, b, w, h in ((0, 3.98, 1.7, .05), (0, 3.02, 1.7, .05), (-.83, 3.5, .05, 1), (.83, 3.5, .05, 1), (0, 3.56, .6, .045), (0, 3.2, .6, .045), (-.28, 3.38, .045, .4), (.28, 3.38, .045, .4)):
        M.box((a, b, -.04), (w, h, .012), 'Red')
    M.box((0, 3.1, -.08), (.16, .1, .14), 'Orange', .02)
    M.tube([(.24 * m.cos(i * TAU / 24), 3.1, -.38 + .24 * m.sin(i * TAU / 24)) for i in range(25)], .017, 'Orange', 7)
    for i in range(12):
        a = i * TAU / 12
        for q in (-.26, .26):
            M.cyl((.235 * m.cos(a), 3.1, -.38 + .235 * m.sin(a)), (.14 * m.cos(a + q), 2.66, -.38 + .14 * m.sin(a + q)), .007, 'White', n=4)
    M.solid((0, 1.6, .5), (.24, 3.2, .24))
    return M


@prop
def Door():
    """Anta con perno a x=0."""
    M = Mesh('Door')
    w = .73
    # telaio vero: montanti, traverse, vetro incassato e pannello basso
    for x in (.055, w - .055):
        M.box((x, 1.24, 0), (.11, 2.44, .06), 'WoodDark', .012)
    for y, h in ((.12, .2), (.86, .12), (2.39, .14)):
        M.box((w / 2, y, 0), (w - .2, h, .056), 'WoodDark', .01)
    M.box((w / 2, .5, 0), (w - .2, .66, .028), 'Wood', .008); M.box((w / 2, 1.62, 0), (w - .2, 1.44, .014), 'Glass')
    for s in (-1, 1):
        M.tube([(w - .055, 1.0, s * .035), (w - .055, 1.0, s * .085), (w - .055, 1.34, s * .085), (w - .055, 1.34, s * .035)], .014, 'Gold', 8)
    return M


# ---------------------------------------------------------------- interni
@prop
def LaundryBench():
    M = Mesh('LaundryBench')
    M.box((0, .45, 0), (1.8, .07, .42), 'Wood', .02)
    for s in (-1, 1):
        M.box((s * .75, .22, 0), (.07, .44, .36), 'Steel', .015)
    M.lathe((.55, .485, 0), [(.15, 0), (.21, .26), (.23, .28)], 'WoodPale', 16)
    for i in range(5):
        M.ball((.55 + .08 * m.cos(i * 2), .78, .08 * m.sin(i * 2)), (.12, .07, .1), ['FabricRed', 'FabricCream', 'FabricBlue'][i % 3], 9, 6, .3, i)
    M.solid((0, .3, 0), (1.8, .6, .42))
    return M


PACK = ['Red', 'Cream', 'Teal', 'Yellow', 'Green', 'Orange', 'White', 'Blue']


def goods(M, r, x0, x1, y, z, deep=.2, high=.32, side=-1):
    """Una fila di scaffale: tre-sei pezzi uguali per volta, come in un negozio vero."""
    x = x0
    kind = r.randrange(9)
    while x < x1 - .1:
        kind = (kind + r.choice((1, 2))) % 9
        c, d = PACK[kind % 8], PACK[(kind * 3 + 1) % 8]
        w, h = (.1, .24, .13, .09, .12, .17, .1, .14, .11)[kind], high * (.8, .62, .5, .9, .66, .42, .74, .86, .56)[kind]
        for _ in range(r.randint(3, 5) if w < .2 else 2):
            if x + w > x1:
                break
            q = x + w / 2
            if kind in (0, 3, 6):      # bottiglia, etichetta continua
                M.lathe((q, y, z), [(w * .4, 0), (w * .44, .012), (w * .44, h * .56), (w * .17, h * .78), (w * .17, h * .95), (w * .2, h * .96), (w * .2, h)], c, 14)
                M.lathe((q, y + h * .16, z), [(w * .452, 0), (w * .452, h * .26)], 'Cream' if c != 'Cream' else d, 14)
            elif kind in (2, 4, 8):    # barattolo col coperchio
                M.lathe((q, y, z), [(w * .43, 0), (w * .46, .01), (w * .46, h * .8), (w * .42, h * .84)], c, 16)
                M.lathe((q, y + h * .84, z), [(w * .45, 0), (w * .45, h * .13), (w * .4, h * .16)], d, 16)
            else:                      # scatola stondata con fascia
                M.box((q, y + h / 2, z), (w * .94, h, deep * .86), c, .014); M.box((q, y + h * .62, z + side * deep * .435), (w * .66, h * .32, .008), 'Cream' if c != 'Cream' else d)
            x += w + .012
        x += .035


@prop
def Counter():
    """Banco di cassa: fronte a doghe con testate curve, piano in marmo, registratore."""
    M = Mesh('Counter')
    M.prism(rounded(-1.17, -.26, 1.17, .28, .2, 7), 0, .1, 'Black', smooth=False); M.prism(rounded(-1.22, -.31, 1.22, .3, .24, 8), .1, .99, 'WoodDark')
    P = rounded(-1.22, -.31, 1.22, .3, .24, 8)
    L = [np.array(p) for p in P]
    run = [(-1.0 + i * .125, -.31) for i in range(17)] + [(1.22, -.05), (1.22, .1), (-1.22, -.05), (-1.22, .1)]
    for x, z in run:
        M.cyl((x, .14, z), (x, .94, z), .03, 'Wood', n=12)
    M.prism(rounded(-1.3, -.4, 1.3, .36, .3, 9), .99, 1.045, 'MarbleDark'); M.prism(rounded(-1.27, -.37, 1.27, .33, .28, 9), 1.045, 1.06, 'MarbleDark')
    # registratore di cassa bombato
    with M.at(.68, 1.06, .02):
        M.soft((0, .1, .02), (.46, .2, .4), 'Steel', .3); M.soft((0, .27, .1), (.4, .22, .1), 'Black', .3, tilt=-14); M.box((0, .275, .042), (.33, .16, .012), 'Screen', 0, tilt=(-14, 0))
        for i in range(3):
            for j in range(4):
                M.box((-.105 + j * .07, .205 - i * .012, -.02 - i * .055), (.05, .024, .04), 'White')
    M.lathe((-.7, 1.06, -.12), [(.075, 0), (.08, .01), (.03, .03), (.015, .05), (.015, .07)], 'Gold', 18); M.lathe((-1.0, 1.06, .05), [(.06, 0), (.075, .12), (.07, .125)], 'Teal', 18)
    for i in range(5):
        M.cyl((-1.0 + .02 * m.cos(i * 1.3), 1.08, .05 + .02 * m.sin(i * 1.3)), (-1.0 + .05 * m.cos(i * 1.3), 1.27, .05 + .05 * m.sin(i * 1.3)), .007, ['Red', 'Blue', 'Yellow'][i % 3], n=7)
    M.solid((0, .5, 0), (2.44, 1, .6))
    return M


@prop
def ClothesRack():
    """Stender in ottone con abiti appesi: spalle, maniche e orlo cadono davvero."""
    M = Mesh('ClothesRack')
    M.tube([(-.88, .06, 0), (-.88, 1.5, 0), (-.85, 1.58, 0), (-.78, 1.62, 0), (.78, 1.62, 0), (.85, 1.58, 0), (.88, 1.5, 0), (.88, .06, 0)], .018, 'Gold', 10)
    for s in (-1, 1):
        M.tube([(s * .88, .06, -.3), (s * .88, .075, 0), (s * .88, .06, .3)], .02, 'Gold', 10)
        for z in (-.3, .3):
            M.ball((s * .88, .035, z), .035, 'Black', 12, 8)
    M.tube([(-.88, .28, 0), (.88, .28, 0)], .012, 'Gold', 8)
    tones = ['FabricRed', 'FabricRed', 'FabricBlue', 'FabricBlue', 'FabricDark', 'FabricCream', 'FabricCream', 'FabricGreen', 'FabricGreen', 'FabricDark']
    for i, c in enumerate(tones):
        x = -.68 + i * .15
        long_ = .82 if i % 5 == 4 else .62
        M.tube([(x, 1.64, .02), (x, 1.655, 0), (x, 1.63, -.015), (x, 1.56, 0)], .006, 'Steel', 6); M.tube([(x, 1.5, -.19), (x, 1.555, -.03), (x, 1.56, .0), (x, 1.555, .03), (x, 1.5, .19)], .009, 'Wood', 7)
        # corpo: sezioni strette nello spessore, larghe da spalla a spalla
        rows = []
        for y, w, q in ((1.55, .06, .03), (1.52, .14, .036), (1.46, .215, .045), (1.36, .2, .05), (1.2, .19, .046), (1.56 - long_ + .02, .215, .052), (1.56 - long_, .212, .044)):
            rows.append([(x + q * m.cos(a) * (1 + .14 * m.cos(5 * a) * (1.5 - y)), y, w * m.copysign(abs(m.sin(a)) ** .8, m.sin(a))) for a in [k * TAU / 22 for k in range(22)]])
        M.loft(rows[::-1], c)
        for s in (-1, 1):
            M.loft([[(x + .042 * k * m.cos(a), y + .02 * m.sin(a), s * (z + .034 * k * m.sin(a))) for a in [j * TAU / 12 for j in range(12)]] for y, z, k in ((1.49, .16, 1.0), (1.34, .235, 1.05), (1.14, .262, .9), (1.12, .264, .8))], c)
    M.solid((0, .8, 0), (1.8, 1.6, .5))
    return M


@prop
def Mannequin():
    M = Mesh('Mannequin')
    M.cyl((0, 0, 0), (0, .04, 0), .24, 'Gold', n=20)
    M.cyl((0, 0, 0), (0, .9, 0), .02, 'Gold', n=8)
    def ring(w, d, y):
        return [(w * m.cos(i * TAU / 18), y, d * m.sin(i * TAU / 18)) for i in range(18)]
    M.loft([ring(*q) for q in ((.17, .12, .72), (.2, .14, .9), (.16, .12, 1.08), (.21, .14, 1.3), (.22, .13, 1.42), (.08, .08, 1.5), (.06, .06, 1.58))], 'FabricDark')
    M.ball((0, 1.73, 0), (.1, .14, .115), 'Cream')
    for s in (-1, 1):
        M.tube([(s * .21, 1.4, 0), (s * .29, 1.12, .03), (s * .25, .86, -.08)], .055, 'FabricDark', 10)
        M.prism([(s * .015, 1.46), (s * .12, 1.4), (s * .02, 1.05)], -.155, -.13, 'FeltRed', 'z')
    M.box((0, 1.3, -.14), (.035, .3, .02), 'Gold', .005)
    return M


@prop
def Showcase():
    """Vetrina da gioielliere: base sagomata, cristallo vero, busti e anelli su velluto."""
    M = Mesh('Showcase')
    M.prism(rounded(-.78, -.27, .78, .27, .1, 5), 0, .08, 'Black'); M.prism(rounded(-.82, -.31, .82, .31, .13, 6), .08, .88, 'WoodDark'); M.prism(rounded(-.86, -.35, .86, .35, .16, 6), .88, .94, 'Gold')
    for i in range(4):
        M.box((-.57 + i * .38, .48, -.315), (.32, .6, .02), 'Wood', .02); M.ball((-.57 + i * .38 + .12, .5, -.335), .014, 'Gold', 9, 6)
    M.prism(rounded(-.8, -.29, .8, .29, .1, 5), .94, .965, 'FabricBlue')
    r = random.Random(6)
    for i in range(3):       # busti con collana
        x = -.55 + i * .55
        M.lathe((x, .965, .08), [(.055, 0), (.06, .015), (.02, .03), (.022, .06), (.075, .1), (.085, .14), (.05, .19), (.022, .215), (.024, .25)], 'FabricCream', 20)
        M.tube([(x + .062 * m.cos(a), 1.125 - .045 * max(0, -m.sin(a)), .08 + .062 * m.sin(a)) for a in np.linspace(0, TAU, 25)], .0055, 'Gold', 7); M.ball((x, 1.075, .005), .012, ['NeonCyan', 'NeonRed', 'NeonGreen'][i], 10, 7)
    for i in range(5):       # anelli e orologi davanti
        x = -.6 + i * .3
        M.soft((x, .985, -.15), (.1, .045, .09), 'FabricDark', .4, 18, 8)
        if i % 2:
            M.tube([(x, 1.02 + .034 * m.cos(a), -.15 + .034 * m.sin(a)) for a in np.linspace(0, TAU, 21)], .008, 'Leather', 7); M.cyl((x, 1.055, -.15), (x, 1.064, -.15), .02, 'Gold', n=16)
        else:
            M.tube([(x + .02 * m.cos(a), 1.022 + .02 * m.sin(a), -.15) for a in np.linspace(0, TAU, 17)], .0045, 'Gold', 7); M.ball((x, 1.047, -.15), .01, 'NeonCyan', 8, 6)
    # cristallo: quattro lati e piano, spigoli in ottone
    for s in (-1, 1):
        M.box((0, 1.11, s * .3), (1.62, .3, .008), 'Pane'); M.box((s * .81, 1.11, 0), (.008, .3, .6), 'Pane')
        M.tube([(-.81, 1.265, s * .3), (.81, 1.265, s * .3)], .009, 'Gold', 8); M.tube([(s * .81, 1.265, -.3), (s * .81, 1.265, .3)], .009, 'Gold', 8)
        for q in (-1, 1):
            M.cyl((s * .81, .95, q * .3), (s * .81, 1.27, q * .3), .009, 'Gold', n=8)
    M.box((0, 1.268, 0), (1.62, .008, .6), 'Pane')
    M.solid((0, .62, 0), (1.72, 1.26, .7))
    return M


def stool(M, x, z, seat='FabricRed'):
    """Sgabello girevole: base svasata, seduta imbottita con fascia cromata."""
    M.lathe((x, 0, z), [(.21, 0), (.215, .015), (.12, .035), (.034, .07), (.026, .16), (.026, .68)], 'Chrome', 24)
    M.tube([(x + .16 * m.cos(a), .24, z + .16 * m.sin(a)) for a in np.linspace(0, TAU, 25)], .012, 'Chrome', 8)
    for a in (0, m.pi / 2, m.pi, m.pi * 1.5):
        M.cyl((x, .24, z), (x + .16 * m.cos(a), .24, z + .16 * m.sin(a)), .009, 'Chrome', n=7)
    M.lathe((x, .68, z), [(.17, 0), (.19, .02), (.19, .045)], 'Chrome', 26); M.lathe((x, .72, z), [(.19, 0), (.205, .03), (.195, .07), (.14, .092), (.02, .098)], seat, 28)



def chips(M, x, y, z, seed=0):
    r = random.Random(seed)
    for i in range(4):
        n = r.randint(2, 7)
        c = ['Red', 'Blue', 'Green', 'Black', 'Purple'][r.randrange(5)]
        a, b = x + (i % 2) * .055, z + (i // 2) * .055
        M.cyl((a, y, b), (a, y + n * .009, b), .023, c, n=14)
        M.cyl((a, y + n * .009, b), (a, y + n * .009 + .001, b), .014, 'White', n=12)


def card(M, x, y, z, yaw=0, up=True):
    with M.at(x, y, z, yaw):
        M.box((0, .001, 0), (.063, .002, .09), 'White' if up else 'Red')
        if up:
            M.box((0, .0024, 0), (.018, .001, .024), 'Red')


def dtable(name, felt, title):
    M = Mesh(name)
    half = [(1.25 * m.cos(m.pi + i * m.pi / 20), -.0 + 1.05 * m.sin(m.pi + i * m.pi / 20)) for i in range(21)]
    M.prism([(a, b) for a, b in half] + [(1.25, .25), (-1.25, .25)], .86, .93, felt)
    M.tube([(a, .93, b) for a, b in [(-1.25, .25)] + half + [(1.25, .25)]], .06, 'Leather', 10)
    M.prism([(a * .93, b * .93) for a, b in half] + [(1.16, .2), (-1.16, .2)], .72, .87, 'WoodDark')
    for x, z in ((-.75, -.2), (.75, -.2), (0, -.6), (-.7, .15), (.7, .15)):
        M.lathe((x, 0, z), [(.09, 0), (.05, .12), (.05, .6), (.1, .74)], 'WoodDark', 12)
    M.box((0, .95, .12), (.75, .04, .13), 'Gold', .01)
    for i in range(8):
        M.cyl((-.32 + i * .09, .955, .12), (-.32 + i * .09, .985, .12), .032, ['Red', 'Blue', 'Green', 'Black'][i % 4], n=12)
    for i in range(5):
        a = m.pi + (i + .8) * m.pi / 5.6
        x, z = .92 * m.cos(a), .82 * m.sin(a)
        if felt != 'FeltRed':
            M.tube([(x + .085 * m.cos(q * TAU / 20), .932, z + .085 * m.sin(q * TAU / 20)) for q in range(21)], .0035, 'Yellow', 5)
        stool(M, 1.62 * m.cos(a), 1.42 * m.sin(a))
    # sabot, portacarte e gettoniera del croupier
    M.box((.78, .99, .06), (.2, .13, .32), 'Black', .03, tilt=(8, 0)); M.box((.78, .965, -.12), (.15, .06, .05), 'White', .01); M.box((-.78, .965, .08), (.19, .07, .26), 'Black', .02)
    if felt == 'FeltRed':
        for x, w, s_ in ((-.44, .5, 'PUNTO'), (.44, .5, 'BANCO'), (0, .3, 'PARI')):
            p = rounded(x - w / 2, -.7, x + w / 2, -.44, .05, 4)
            M.tube([(u, .932, q) for u, q in p + p[:1]], .003, 'Yellow', 5)
            with M.at(x, .932, -.66):
                M.add(*flat_text(s_, .06), 'Yellow')
    with M.at(0, .932, -.36):
        M.add(*flat_text(title, .075), 'Yellow')
    M.solid((0, .5, -.3), (2.5, 1, 1.4))
    return M


def flat_text(s, size):
    """Testo steso sul panno, leggibile da -z."""
    T = Mesh('t')
    T.text(s, (0, 0, 0), size, 'Yellow', .004)
    return [(x, -z, y) for x, y, z in T.v], T.f


@prop
def Chip():
    """Fiche: bordo a tacche, tinta scelta dal gioco."""
    M = Mesh('Chip')
    M.lathe((0, 0, 0), [(.036, 0), (.038, .0015), (.038, .0085), (.036, .01), (.001, .01)], 'CarA', 28)
    for i in range(8):
        a = i * TAU / 8
        with M.at(0, 0, 0, i * 45):
            M.box((0, .005, .0375), (.011, .0098, .003), 'White')
    M.lathe((0, .0098, 0), [(.024, 0), (.024, .0009), (.001, .0009)], 'White', 24)
    return M


@prop
def Dado():
    """Dado da casino': 1 in alto, 6 sotto, 2 davanti (-z), 5 dietro, 3 a destra, 4 a sinistra."""
    M = Mesh('Dado')
    M.box((0, 0, 0), (.09, .09, .09), 'Red', .014)
    pip = {1: [(0, 0)], 2: [(-1, 1), (1, -1)], 3: [(-1, 1), (0, 0), (1, -1)], 4: [(-1, 1), (1, 1), (-1, -1), (1, -1)], 5: [(-1, 1), (1, 1), (-1, -1), (1, -1), (0, 0)], 6: [(-1, 1), (1, 1), (-1, -1), (1, -1), (-1, 0), (1, 0)]}
    for n, u, v, w in ((1, (1, 0, 0), (0, 0, 1), (0, 1, 0)), (6, (1, 0, 0), (0, 0, 1), (0, -1, 0)), (2, (1, 0, 0), (0, 1, 0), (0, 0, -1)), (5, (1, 0, 0), (0, 1, 0), (0, 0, 1)), (3, (0, 0, 1), (0, 1, 0), (1, 0, 0)), (4, (0, 0, 1), (0, 1, 0), (-1, 0, 0))):
        for a, b in pip[n]:
            c = [(u[i] * a + v[i] * b) * .0235 + w[i] * .0445 for i in range(3)]
            M.cyl(c, [c[i] + w[i] * .0015 for i in range(3)], .0085, 'White', n=14)
    return M


@prop
def Stall():
    """Banchetto con nome: due pali, tettuccio a righe e tabella illuminata."""
    M = Mesh('Stall')
    for s in (-1, 1):
        M.cyl((s * .98, 0, .3), (s * .98, 2.62, .3), .028, 'WoodDark', n=12); M.lathe((s * .98, 0, .3), [(.13, 0), (.12, .05), (.04, .09)], 'Iron', 18); M.ball((s * .98, 2.66, .3), .05, 'Gold', 14, 9)
        M.cyl((s * .98, 2.3, .3), (s * .98, 2.52, -.32), .016, 'WoodDark', n=8)
    n = 11
    for i in range(n):
        x0, x1 = -1.08 + i * 2.16 / n, -1.08 + (i + 1) * 2.16 / n
        g = [[(x, y, z) for x in (x0, (x0 + x1) / 2, x1)] for y, z in ((2.62, .42), (2.6, .2), (2.55, -.1), (2.46, -.42))]
        mt = 'FabricRed' if i % 2 == 0 else 'FabricCream'
        M.sheet(g, mt, True); M.sheet(g, mt, True, flip=True)
        fr = [[(x0, 2.46, -.42), ((x0 + x1) / 2, 2.46, -.42), (x1, 2.46, -.42)], [(x0, 2.37, -.43), ((x0 + x1) / 2, 2.31, -.43), (x1, 2.37, -.43)]]
        M.sheet(fr, mt, True); M.sheet(fr, mt, True, flip=True)
    M.box((0, 2.14, -.4), (1.5, .28, .05), 'WoodDark', .02); M.box((0, 2.14, -.43), (1.42, .2, .012), 'Black', .006)
    for s in (-1, 1):
        M.cyl((s * .6, 2.28, -.4), (s * .6, 2.44, -.4), .008, 'Iron', n=6); M.cyl((s * .62, 2.32, -.46), (s * .62, 2.36, -.46), .03, 'Iron', n=12); M.ball((s * .62, 2.3, -.46), .032, 'Bulb', 12, 9)
    return M


@prop
def Sofa():
    """Divano imbottito: cuscini gonfi, braccioli arrotolati, piedini torniti."""
    M = Mesh('Sofa')
    M.soft((0, .27, .02), (2.0, .3, .82), 'FabricRed', .25)
    for s in (-1, 1):
        M.soft((s * .455, .46, -.06), (.92, .24, .74), 'FabricRed', .36); M.soft((s * .455, .76, .29), (.94, .62, .28), 'FabricRed', .42, tilt=-10)
        M.soft((s * 1.03, .4, .0), (.26, .56, .88), 'FabricRed', .4); M.cyl((s * 1.05, .64, -.42), (s * 1.05, .64, .42), .15, 'FabricRed', n=26); M.cyl((s * 1.05, .64, -.427), (s * 1.05, .64, -.42), .1, 'Gold', n=22)
        for z in (-.3, .32):
            M.lathe((s * .9, 0, z), [(.022, 0), (.03, .03), (.045, .12), (.05, .13)], 'WoodDark', 14)
    M.solid((0, .4, 0), (2.3, .9, .88))
    return M


@prop
def Safe():
    M = Mesh('Safe')
    M.box((0, .55, 0), (.86, 1, .76), 'Iron', .06, solid=True)
    M.box((0, .55, -.385), (.72, .86, .05), 'Steel', .03)
    M.cyl((-.1, .62, -.4), (-.1, .62, -.45), .11, 'Chrome', n=24)
    for i in range(3):
        a = i * TAU / 3
        M.cyl((.2, .5, -.43), (.2 + .1 * m.cos(a), .5 + .1 * m.sin(a), -.45), .012, 'Gold', n=7)
    return M


@prop
def Mattress():
    M = Mesh('Mattress')
    M.box((0, .1, 0), (.95, .18, 2), 'FabricCream', .07)
    M.ball((0, .25, .75), (.33, .1, .2), 'White', 14, 8, .15, 2)
    M.box((.04, .2, -.35), (1, .06, 1.15), 'FabricGreen', .025)
    M.box((-.7, .1, .7), (.4, .18, .4), 'WoodPale', .02)
    M.lathe((-.7, .19, .7), [(.04, 0), (.04, .1), (.01, .12)], 'White', 10)
    M.ball((-.7, .34, .7), (.014, .03, .014), 'Bulb', 8, 6)
    return M


@prop
def Bed():
    M = Mesh('Bed')
    M.box((0, .28, 0), (1.5, .3, 2.1), 'Wood', .05, solid=True)
    M.box((0, .75, 1.04), (1.6, 1, .1), 'WoodDark', .08)
    M.box((0, .5, 0), (1.42, .22, 1.98), 'White', .08)
    M.box((0, .6, -.3), (1.54, .12, 1.4), 'FabricBlue', .05)
    for s in (-1, 1):
        M.ball((s * .36, .68, .72), (.32, .11, .2), 'FabricCream', 14, 8, .1, 1)
    return M


@prop
def Stove():
    M = Mesh('Stove')
    M.lathe((0, 0, 0), [(.3, .05), (.32, .8), (.3, .85)], 'Rust', 18)
    M.box((0, .4, -.31), (.3, .22, .05), 'NeonGold', .02)
    M.cyl((0, .8, 0), (0, 3.6, 0), .07, 'Iron', n=10)
    for i in range(3):
        a = i * TAU / 3
        M.cyl((.22 * m.cos(a), 0, .22 * m.sin(a)), (.22 * m.cos(a), .1, .22 * m.sin(a)), .03, 'Iron', n=6)
    M.solid((0, .5, 0), (.6, 1, .6))
    return M


@prop
def WorkDesk():
    """Scrivania con cassettiera, lampada da banchiere, sedia non inclusa."""
    M = Mesh('WorkDesk')
    M.prism(rounded(-.78, -.37, .78, .37, .08, 5), .73, .775, 'Wood'); M.prism(rounded(-.6, -.3, .3, .2, .05, 4), .775, .781, 'FabricGreen')
    for s in (-1, 1):
        M.box((s * .56, .4, .02), (.38, .66, .62), 'WoodDark', .03); M.box((s * .56, .04, .02), (.34, .08, .56), 'Black')
        for k in range(3):
            M.box((s * .56, .2 + k * .2, -.295), (.32, .17, .02), 'Wood', .014); M.tube([(s * .56 - .05, .2 + k * .2, -.305), (s * .56 - .04, .2 + k * .2, -.33), (s * .56 + .04, .2 + k * .2, -.33), (s * .56 + .05, .2 + k * .2, -.305)], .007, 'Gold', 7)
    for i in range(3):
        M.box((-.42 + i * .012, .797 + i * .03, .12), (.3, .028, .21), ['Leather', 'Red', 'Blue'][i], .006)
    for i in range(6):
        M.box((.02 + (i % 3) * .115, .794 + (i // 3) * .026, -.1), (.1, .024, .18), 'Green')
    M.lathe((.55, .775, .14), [(.1, 0), (.105, .012), (.03, .03), (.012, .06), (.012, .3)], 'Gold', 22); M.loft([[(.55 + w * m.cos(a), y, .11 + d * m.sin(a)) for a in np.linspace(0, m.pi * 2, 28, endpoint=False)] for w, d, y in ((.2, .085, 1.05), (.195, .08, 1.09), (.15, .055, 1.14), (.06, .02, 1.155))], 'Green'); M.ball((.55, 1.06, .11), (.12, .02, .04), 'Bulb', 14, 8)
    M.solid((0, .4, 0), (1.56, .8, .72))
    return M


@prop
def Chandelier():
    M = Mesh('Chandelier')
    M.cyl((0, 0, 0), (0, -1, 0), .02, 'Gold')
    M.lathe((0, -1.35, 0), [(.03, 0), (.12, .1), (.05, .2), (.1, .3), (.03, .4)], 'Gold', 14)
    for k, r, y in ((8, .75, -1.15), (5, .4, -.85)):
        for i in range(k):
            a = i * TAU / k
            M.tube([(0, y - .05, 0), (r * .5 * m.cos(a), y - .18, r * .5 * m.sin(a)), (r * m.cos(a), y, r * m.sin(a))], .014, 'Gold', 5)
            M.lathe((r * m.cos(a), y, r * m.sin(a)), [(.05, 0), (.02, .02), (.018, .1)], 'White', 8)
            M.ball((r * m.cos(a), y + .14, r * m.sin(a)), (.025, .05, .025), 'Bulb', 8, 6)
            M.ball((r * m.cos(a), y - .08, r * m.sin(a)), (.02, .05, .02), 'Chrome', 6, 5)
    return M


@prop
def Coin():
    M = Mesh('Coin')
    M.cyl((-.0, -.008, 0), (0, .008, 0), .085, 'Gold', n=22)
    M.lathe((0, -.011, 0), [(.07, 0), (.088, 0), (.088, .022), (.07, .022)], 'Gold', 22)
    return M


@prop
def Bill():
    M = Mesh('Bill')
    g = [[(-.11 + i * .044, .012 * m.sin(i * 1.3), -.05 + j * .1) for i in range(6)] for j in range(2)]
    M.sheet(g, 'Green', True)
    M.sheet(g, 'Green', True, flip=True)
    return M


@prop
def Pigeon():
    """Piccione panciuto, collo cangiante, occhio tondo."""
    M = Mesh('Pigeon')
    rows = [(-.2, .012, .115, .008), (-.16, .034, .118, .02), (-.1, .062, .125, .05), (-.02, .078, .132, .07), (.05, .072, .145, .068), (.095, .05, .185, .052)]
    M.loft([[(w * m.cos(a), y + h * m.sin(a), z) for a in [i * TAU / 20 for i in range(20)]] for z, w, y, h in rows], 'Feather')
    M.loft([[(w * m.cos(a), y + .012 * m.sin(a), z + w * .95 * m.sin(a)) for a in [i * TAU / 18 for i in range(18)]] for y, w, z in ((.135, .058, .07), (.17, .05, .085), (.205, .038, .098), (.235, .034, .104))], 'FeatherNeck')
    M.ball((0, .256, .108), (.041, .04, .044), 'Feather', 20, 14)
    M.cyl((0, .25, .145), (0, .242, .186), .013, 'Orange', .003, 9); M.ball((0, .258, .15), (.012, .008, .01), 'White', 9, 6)
    M.prism([(-.03, -.17), (.03, -.17), (.062, -.3), (0, -.315), (-.062, -.3)], .105, .118, 'FeatherDark')
    for s in (-1, 1):
        M.ball((s * .034, .264, .124), (.008, .013, .013), 'Orange', 12, 8); M.ball((s * .04, .264, .126), (.004, .007, .007), 'Black', 9, 6)
        M.cyl((s * .028, .012, .012), (s * .028, .08, .0), .007, 'Orange', n=7)
        for a in (-35, 0, 35):
            M.cyl((s * .028, .008, .012), (s * .028 + .032 * m.sin(m.radians(a)), .004, .012 + .036 * m.cos(m.radians(a))), .005, 'Orange', .003, 5)
    return M


@prop
def PigeonWing():
    """Perno sul corpo, ala verso +x."""
    M = Mesh('PigeonWing')
    out = [(0, .07), (.09, .088), (.17, .06), (.25, -.01), (.23, -.06), (.15, -.1), (.06, -.12), (0, -.1)]
    M.prism(out, -.007, .007, 'Feather')
    for a, b in ((.05, .12), (.12, .19)):
        M.prism([(a, .06), (a + .035, .055), (b, -.09), (b - .035, -.1)], .007, .011, 'FeatherDark')
    M.prism([(.18, .045), (.25, -.01), (.23, -.06), (.17, -.03)], .007, .011, 'FeatherDark')
    return M


@prop
def Clothesline():
    M = Mesh('Clothesline')
    w = 12.4   # entra nei muri del vicolo da entrambe le parti
    f = lambda x: -.5 * (1 - (2 * x / w) ** 2)
    M.tube([(-w / 2 + i * w / 16, f(-w / 2 + i * w / 16), 0) for i in range(17)], .008, 'White', 5)
    r = random.Random(4)
    for i in range(9):
        x = -3.7 + i * .92
        c = ['FabricRed', 'FabricCream', 'FabricBlue', 'White', 'FabricGreen', 'Yellow'][i % 6]
        y = f(x)
        k = r.uniform(.5, .8)
        if i % 3 == 0:
            M.prism([(x - .22, y), (x - .34, y - .16), (x - .24, y - .22), (x - .2, y - .16), (x - .2, y - k), (x + .2, y - k), (x + .2, y - .16), (x + .24, y - .22), (x + .34, y - .16), (x + .22, y)], -.012, .012, c, 'z')
        elif i % 3 == 1:
            M.prism([(x - .3, y), (x + .3, y), (x + .28, y - k), (x - .3, y - k - .05)], -.01, .01, c, 'z')
        else:
            for q in (-.1, .1):
                M.prism([(x + q - .05, y), (x + q + .05, y), (x + q + .05, y - .3), (x + q + .12, y - .38), (x + q - .04, y - .4)], -.01, .01, c, 'z')
    return M


@prop
def Ivy():
    """Rampicante: foglie vere, fitte in basso e rade in alto, aderenti alla parete rivolta a -z."""
    M = Mesh('Ivy')
    r = random.Random(9)
    leaves = {}
    for i in range(6):
        x, y, a = -1.05 + i * .42, 0, 0
        top = (2.0, 3.2, 2.5, 3.6, 2.7, 1.7)[i]
        p = [(x, 0, -.02)]
        while y < top:
            a = a * .7 + r.uniform(-.5, .5)
            x += .16 * m.sin(a); y += .2
            p.append((x, y, -.02))
        M.tube(p, .012, 'Bark', 5)
        for q in p:
            dens = int(15 * (1 - q[1] / (top + .9)) + 5)
            for _ in range(dens):
                spread = .34 * (1 - .5 * q[1] / top)
                cx, cy = q[0] + r.gauss(0, spread * .6), max(.05, q[1] + r.uniform(-.16, .16))
                s, b = r.uniform(.055, .095), r.uniform(-1.1, 1.1) + m.pi
                z = -.03 - r.random() * .05
                shape = ((0, -.5, 0), (.62, .05, .012), (.36, .42, .02), (0, 1, .045), (-.36, .42, .02), (-.62, .05, .012))
                v = [(cx + s * (u * m.cos(b) - w * m.sin(b)), cy + s * (u * m.sin(b) + w * m.cos(b)), z - k * 1.2) for u, w, k in shape] + [(cx, cy, z - .018)]
                leaves.setdefault(['Leaf0', 'Leaf2', 'Vine'][r.randrange(3)], []).append(v)
    for mt, vs in leaves.items():
        pts, f = [], []
        for v in vs:
            b = len(pts); pts += v
            f += [(b + k, b + 6, b + (k + 1) % 6) for k in range(6)]
        # tutte rivolte verso chi guarda
        q = [np.array(pts[i]) for i in f[0]]
        nz = np.cross(q[1] - q[0], q[2] - q[0])[2]
        M.add(pts, f if nz < 0 else [t_[::-1] for t_ in f], mt, True, orient=False)
    return M


@prop
def Posters():
    M = Mesh('Posters')
    M.box((0, .03, .08), (2.95, 1.06, .13), 'WoodPale', .01); M.box((0, .03, .09), (3.05, 1.16, .13), 'WoodDark', .02)
    for i, (c, s, a) in enumerate((('Red', 'STASERA\nBOXE', 3), ('Cream', 'CIRCO\nORFEI', -4), ('Teal', 'GRAN\nBALLO', 2), ('Yellow', 'LOTTO\n$1000', -2))):
        with M.at(-1.05 + i * .7, .06 * (i % 2), 0):
            M.box((0, 0, 0), (.58, .84, .012), c, tilt=(0, a))
            M.text(s, (0, .12, -.012), .15, 'Black' if c in ('Cream', 'Yellow') else 'White', .006)
            M.cyl((0, -.24, -.004), (0, -.24, -.012), .11, 'White' if c == 'Red' else 'Red', n=20)
    return M


@prop
def Graffiti():
    M = Mesh('Graffiti')
    M.text('IL BANCO', (0, .3, 0), .78, 'NeonPink', .008)
    M.text('RIDE SEMPRE', (.1, -.36, 0), .5, 'Teal', .008)
    for i in range(5):
        M.cyl((-1.3 + i * .6, -.62, 0), (-1.3 + i * .6, -.85 - .1 * (i % 3), 0), .012, 'Teal', n=5)
    M.tube([(-1.75, .85, 0), (-1.45, 1.15, 0), (-1.2, .8, 0), (-.95, 1.15, 0), (-.65, .85, 0), (-1.75, .85, 0)], .03, 'Yellow', 5)
    return M


@prop
def Bicycle():
    M = Mesh('Bicycle')
    for z in (-.52, .52):
        M.tube([(0, .33 + .32 * m.sin(i * TAU / 24), z + .32 * m.cos(i * TAU / 24)) for i in range(25)], .018, 'Rubber', 7)
        for i in range(8):
            a = i * TAU / 8
            M.cyl((0, .33, z), (0, .33 + .31 * m.sin(a), z + .31 * m.cos(a)), .003, 'Chrome', n=4)
    for a, b in (((0, .33, -.52), (0, .36, -.05)), ((0, .33, -.52), (0, .78, -.18)), ((0, .36, -.05), (0, .8, -.2)), ((0, .36, -.05), (0, .74, .36)), ((0, .72, -.17), (0, .78, .35)), ((0, .33, .52), (0, .95, .33))):
        M.cyl(a, b, .018, 'Teal', n=8)
    M.ball((0, .86, -.22), (.07, .035, .13), 'Leather', 12, 7)
    M.tube([(-.26, .98, .22), (-.14, 1.0, .33), (.14, 1.0, .33), (.26, .98, .22)], .014, 'Chrome', 7)
    M.box((0, .86, .5), (.3, .2, .24), 'WoodPale', .02)
    return M


@prop
def Boat():
    """Barchetta di carta gigante: scultura del parco."""
    M = Mesh('Boat')
    M.loft([[(x * a, y, z * b) for x, z in ((1.6, 0), (.4, .5), (-.4, .5), (-1.6, 0), (-.4, -.5), (.4, -.5))] for y, a, b in ((0, .55, .5), (.75, 1, 1), (.78, .96, .92))], 'White', False)
    M.prism([(-.8, .7), (.8, .7), (0, 2.1)], -.06, .06, 'Cream', 'z')
    M.lathe((0, -.4, 0), [(1.1, 0), (1, .4)], 'StoneDark', 24)
    M.solid((0, .5, 0), (2.6, 1.4, 1))
    return M


@prop
def Beacon():
    """Segnale di missione: anello a terra e freccia sospesa."""
    M = Mesh('Beacon')
    M.lathe((0, .02, 0), [(.62, 0), (.74, 0), (.74, .05), (.62, .05), (.62, 0)], 'NeonGold', 36)
    return M


@prop
def Arrow():
    M = Mesh('Arrow')
    M.lathe((0, 0, 0), [(.01, 0), (.26, .36), (.1, .36), (.1, .74), (.01, .75)], 'NeonGold', 4)
    return M


@prop
def Beam():
    """Fascio dei proiettori, dal vertice verso +y."""
    M = Mesh('Beam')
    n = 20
    for a, b in ((0, 60),):
        ring = lambda y, r: [(r * m.cos(i * TAU / n), y, r * m.sin(i * TAU / n)) for i in range(n + 1)]
        M.sheet([ring(a, .35), ring(b, 5.2)], 'Beam', True)
        M.sheet([ring(a, .35), ring(b, 5.2)], 'Beam', True, flip=True)
    return M


@prop
def FisarFianco():
    """Un fianco della fisarmonica: cassa bombata, tastiera davanti e cinghia. L'altro fianco e' lo stesso girato."""
    M = Mesh('FisarFianco')
    M.box((.055, 0, 0), (.11, .34, .19), 'Red', .025)
    M.box((.055, 0, 0), (.116, .30, .10), 'Gold', .006)
    M.box((.06, 0, .105), (.085, .32, .035), 'Cream', .008)
    for i in range(9):
        if i % 7 not in (2, 6):
            M.box((.045, -.135 + i * .033, .124), (.05, .014, .016), 'Rubber', .003)
    M.tube([(.112, .12, -.02), (.15, .08, -.02), (.155, 0, -.02), (.15, -.08, -.02), (.112, -.12, -.02)], .012, 'Leather', 6)
    return M


@prop
def FisarMantice():
    """Mantice largo un metro: chi suona lo allarga e lo stringe."""
    M = Mesh('FisarMantice')
    n = 11
    for i in range(n):
        x = -.5 + (i + .5) / n
        M.box((x, 0, 0), (.62 / n, .30, .155), 'Rubber' if i % 2 else 'Cream', .003)
        M.box((x, 0, 0), (.9 / n, .27, .13), 'Rubber', .003)
    return M


@prop
def Custodia():
    """La custodia aperta a terra, foderata di rosso, con le prime monete."""
    M = Mesh('Custodia')
    M.box((0, .05, 0), (.52, .10, .34), 'Rubber', .02)
    M.box((0, .098, 0), (.46, .012, .28), 'Red', .004)
    M.box((0, .20, -.215), (.52, .30, .06), 'Rubber', .02, tilt=(-14, 0))
    for i in range(9):
        a = i * 2.4
        M.cyl((.13 * m.cos(a) * (.4 + i * .07), .104, .07 * m.sin(a) * (.4 + i * .07)), (.13 * m.cos(a) * (.4 + i * .07), .112, .07 * m.sin(a) * (.4 + i * .07)), .017, 'Gold', n=10)
    M.box((.08, .108, .05), (.11, .004, .05), 'Green', .001)
    return M


@prop
def Parcel2():
    M = Mesh('Parcel2')
    M.box((0, .17, 0), (.5, .34, .38), 'WoodPale', .02)
    M.box((0, .17, 0), (.07, .35, .39), 'Red', .004)
    M.box((0, .17, 0), (.51, .35, .07), 'Red', .004)
    return M


@prop
def Statue():
    M = Mesh('Statue')
    M.lathe((0, 0, 0), [(.62, 0), (.62, .16), (.5, .24), (.46, .8), (.56, .9), (.56, 1)], 'MarbleDark', 28)
    for y, s, a in ((1.3, .56, 12), (1.83, .48, 40)):
        with M.at(0, y, 0, a):
            M.box((0, 0, 0), (s, s, s), 'Gold', .07)
            k = s / 2 + .004
            for yaw, n in ((0, 5), (90, 3), (180, 2), (270, 4)):
                with M.at(yaw=yaw):
                    for x, z in {5: ((-1, -1), (1, -1), (0, 0), (-1, 1), (1, 1)), 3: ((-1, -1), (0, 0), (1, 1)), 2: ((-1, -1), (1, 1)), 4: ((-1, -1), (1, -1), (-1, 1), (1, 1))}[n]:
                        M.ball((x * s * .24, z * s * .24, -k), (s * .075, s * .075, s * .025), 'Black', 12, 7)
    M.text('IL BANCO', (0, .56, -.49), .17, 'Gold', .03)
    M.solid((0, 1, 0), (1.1, 2, 1.1))
    return M


@prop
def Aquarium():
    """Acquario su mobile: vetro vero davanti, fondale acceso, sabbia, rocce e alghe. I pesci li muove il gioco (Acquario.cs)."""
    M = Mesh('Aquarium'); r = random.Random(4)
    M.box((0, .4, 0), (2, .8, .6), 'Noce', .04, solid=True); M.box((0, .84, 0), (2.02, .08, .62), 'Ottone', .015); M.box((0, 1.74, 0), (2.02, .12, .62), 'Noce', .03); M.box((0, 1.675, 0), (1.9, .012, .5), 'Bulb')
    for s in (-1, 1):
        M.box((s * .48, .42, -.305), (.84, .56, .02), 'WoodDark', .015); M.ball((s * .12, .45, -.325), .022, 'Ottone', 10, 7)
        for z in (-.285, .285):
            M.box((s * .985, 1.28, z), (.03, .82, .03), 'Ottone', .008)
    M.box((0, 1.28, .2), (1.95, .82, .012), 'Screen')   # davanti al muro, anche quando il mobile e' appoggiato
    M.box((0, 1.28, -.285), (1.95, .82, .008), 'AcquaVasca')
    for s in (-1, 1):
        M.box((s * .985, 1.28, 0), (.008, .82, .55), 'AcquaVasca')
    vasca_(M, r, [(r.uniform(-.88, .88), r.uniform(-.2, .13)) for _ in range(13)], .88, .7, .0)
    M.box((0, .9, 0), (1.95, .05, .55), 'Sand', .01)
    return M


def vasca_(M, r, spots, y, high, calm):
    """Arredo del fondo di un acquario: rocce, alghe a ciuffi, coralli e bollicine."""
    for i, (x, z) in enumerate(spots):
        k = i % 4
        if k == 0:
            s = r.uniform(.06, .12); M.ball((x, y + .05, z), (s * 1.3, s, s), r.choice(('RockDark', 'RockWarm')), 10, 7, .25, i)
        elif k == 3:
            for j in range(5):
                a = j * 1.26; q = r.uniform(.1, .19); M.tube([(x, y + .03, z), (x + .03 * m.cos(a), y + q * .6, z + .03 * m.sin(a)), (x + .07 * m.cos(a), y + q, z + .07 * m.sin(a))], .014, r.choice(('Corallo', 'Pink')), 6)
        else:
            for j in range(4):
                h = high * r.uniform(.35, .8); a, b = x + r.uniform(-.06, .06), z + r.uniform(-.03, .03); M.tube([(a, y, b), (a + .03, y + h * .35, b), (a - .025, y + h * .7, b), (a + .015, y + h, b)], .011, r.choice(('Greens', 'Vine', 'Leaf1')), 5)
    for j in range(8):
        x, z = spots[0]; M.ball((x + r.uniform(-.03, .03), y + .12 + j * high * .11, z + r.uniform(-.03, .03)), r.uniform(.008, .016), 'White', 7, 5)


@prop
def Palm():
    M = Mesh('Palm')
    M.lathe((0, 0, 0), [(.2, 0), (.27, .4), (.24, .42), (.05, .38)], 'Gold', 16)
    M.cyl((0, .3, 0), (.04, 1.3, 0), .05, 'Bark', .035, 8)
    for i in range(9):
        a = i * 2.4
        pts = [(q * .8 * m.cos(a), 1.3 + .5 * m.sin(q * 2.4) - q * q * .35, q * .8 * m.sin(a)) for q in (0, .3, .6, 1)]
        for (p, q), w in zip(zip(pts, pts[1:]), (.05, .085, .05)):
            M.box(tuple((p[k] + q[k]) / 2 for k in range(3)), (.02, .02, .02), 'Leaf0')
            M.cyl(p, q, w, 'Leaf0', w * .7, 4)
    return M


@prop
def Barrel():
    M = Mesh('Barrel')
    M.lathe((0, 0, 0), [(.26, 0), (.32, .2), (.34, .45), (.32, .7), (.26, .9), (.24, .87), (.02, .87)], 'Wood', 20)
    for y, r in ((.15, .315), (.72, .32)):
        M.lathe((0, y, 0), [(r, 0), (r, .05)], 'Iron', 20)
    M.solid((0, .45, 0), (.6, .9, .6))
    return M


@prop
def Card():
    M = Mesh('Card')
    M.prism(rounded(-.036, -.052, .036, .052, .006, 3), -.0006, .0006, 'White')
    M.prism(rounded(-.032, -.048, .032, .048, .004, 3), -.0011, -.0005, 'Red')
    return M


def suit(name, face):
    M = Card()
    M.name = name
    if face == 'A':
        M.add([(x, .0008 + h, z) for h in (0, .0006) for x, z in ((0, .02), (.014, 0), (0, -.02), (-.014, 0))], [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)], 'Red')
    else:
        M.prism([(-.016, -.025), (.016, -.025), (.011, .004), (-.011, .004)], .0008, .0014, 'Purple')
        M.prism([(.009 * m.cos(i * TAU / 12), .012 + .01 * m.sin(i * TAU / 12)) for i in range(12)], .0008, .0014, 'Orange')
        M.prism([(-.01, .019), (.01, .019), (.012, .029), (.004, .024), (0, .031), (-.004, .024), (-.012, .029)], .0008, .0014, 'Yellow')
    for x, z, r in ((-.026, .039, 1), (.026, -.039, -1)):
        v, f = flat_text(face, .017)
        M.add([(x + a * r, .001 + b * .1, z + c * r) for a, b, c in v], f, 'Red')
    return M


@prop
def CardAce():
    return suit('CardAce', 'A')


@prop
def CardQueen():
    return suit('CardQueen', 'Q')


# ---------------------------------------------------------------- caverna e montagne
@prop
def Cave():
    """Covo scavato in uno sperone che nasce dalla montagna. Imbocco a z=0 verso -z, fondo a z=13."""
    M = Mesh('Cave')
    n, k = 26, 16

    def size(z):
        t = z / 13
        w = 2.15 + 2.1 * m.sin(min(1, t * 1.7) * m.pi / 2)
        h = 3.0 + 1.15 * m.sin(min(1, t * 1.5) * m.pi / 2)
        if t > .84:
            q = m.sqrt(max(.03, 1 - ((t - .84) / .162) ** 2))
            w, h = w * q, h * (.35 + .65 * q)
        return w, h

    def vault(z):
        w, h = size(max(0, z))
        out = []
        for i in range(n + 1):
            a = m.pi * i / n
            q = 1 + .13 * noise.noise(Vector((m.cos(a) * 1.5 + 3, m.sin(a) * 1.5, z * .35)))
            out.append((w * m.copysign(abs(m.cos(a)) ** .7, m.cos(a)) * q, max(-.02, h * m.sin(a) ** .72 * q) if 0 < i < n else -.02, z))
        return out
    g = [vault(13 * j / k) for j in range(k + 1)]
    M.sheet(g, 'CaveWall', True)
    end, c = g[-1], (0, 1.2, 13.05)
    M.add(list(end) + [c], [(i, i + 1, n + 1) for i in range(n)] + [(n, 0, n + 1)], 'CaveWall', True, orient=False)
    M.sheet([[(-4.7 + i * .94, .07, -.2 + j * .7) for i in range(11)] for j in range(20)], 'CaveFloor', False)

    # sperone: un solo volume di roccia che sale dal prato e si fonde col pendio
    def hull(z, i):
        t = min(1, max(0, z / 15))
        W, H = 7.4 + 6 * t ** .8, 5.7 + 4.2 * t
        a = m.pi * i / n
        c, s = m.cos(a), m.sin(a)
        q = 1 + .22 * noise.noise(Vector((c * 2.2 + 9, s * 2.2, z * .22))) + .09 * noise.noise(Vector((c * 6, s * 6 + 4, z * .7)))
        return (W * m.copysign(abs(c) ** .82, c) * q, -.3 if i in (0, n) else H * s ** .8 * q - .2, z + .7 * noise.noise(Vector((c * 3, s * 3, 7))))
    rows = [[hull(z, i) for i in range(n + 1)] for z in (.9, 2.2, 3.8, 5.6, 7.8, 10.2, 13, 16, 19.5, 23)]
    # la facciata scende dalla cresta all'imbocco, strombata come una bocca naturale
    lip = g[0]
    face = []
    for t, out in ((0, 0), (.1, -.42), (.3, -.5), (.55, -.15), (.8, .35)):
        face.append([tuple(lip[i][a] * (1 - t) + rows[0][i][a] * t + ((out + .5 * noise.noise(Vector((i * .5, t * 5, 3)))) if a == 2 and t else 0) for a in range(3)) for i in range(n + 1)])
    skin = face + rows
    # un manto solo, morbido: dove la roccia spiana ci cresce l'erba, e gli isolotti di una cella si riassorbono
    A = np.array(skin); J, I = len(skin) - 1, n
    N = np.cross(A[1:, 1:] - A[:-1, :-1], A[:-1, 1:] - A[1:, :-1]); up = np.abs(N[..., 1]) / np.maximum(1e-6, np.linalg.norm(N, axis=2))
    lawn = (up > .5) & (np.arange(J)[:, None] > 4)
    for _ in range(2):
        q = np.pad(lawn.astype(int), 1, mode='edge'); k_ = q[:-2, 1:-1] + q[2:, 1:-1] + q[1:-1, :-2] + q[1:-1, 2:]
        lawn = ((k_ >= 3) | lawn & (k_ >= 2)) & (np.arange(J)[:, None] > 4)
    flat = [tuple(float(c) for c in v) for v in A.reshape(-1, 3)]
    for mt, on in (('Rock', False), ('Alpine', True)):
        f = [(j * (I + 1) + i, (j + 1) * (I + 1) + i, (j + 1) * (I + 1) + i + 1, j * (I + 1) + i + 1) for j in range(J) for i in range(I) if lawn[j, i] == on]
        f = [t for q in f for t in ((q[0], q[1], q[2]), (q[0], q[2], q[3]))]; used = sorted({i for q in f for i in q}); ix = {v: k for k, v in enumerate(used)}
        M.add([flat[i] for i in used], [tuple(ix[i] for i in q) for q in f], mt, True, orient=False)
    # stalattiti a gruppi, lontane dalle travi, e massi bassi ai piedi delle pareti
    r = random.Random(17)
    for z, x in ((2.6, .9), (3.1, -.7), (5.6, -1.1), (6.2, 1.5), (7.1, .2), (9.7, -1.9), (10.3, .9), (11.0, -.4), (11.3, 1.9)):
        w, h = size(z)
        for i in range(4):
            a, b = x + r.uniform(-.4, .4), z + r.uniform(-.3, .3); top = h * max(.2, 1 - (abs(a) / w) ** 2.6) ** .5 + .12; L = r.uniform(.25, .75) * (1 if i else 1.25); q = r.uniform(.05, .1) * (1 + L)
            M.loft([[(a + q * s * m.cos(t) * (1 + .18 * m.sin(3 * t + i)), top - L * u, b + q * s * m.sin(t)) for t in (j * TAU / 9 for j in range(9))] for u, s in ((1, .06), (.82, .2), (.5, .5), (.22, .85), (0, 1.5))], 'CaveWall')
    for z in (3.2, 5.4, 7.6, 9.4, 11.4):
        w, h = size(z)
        for s in (-1, 1):
            for i in range(3):
                M.ball((s * (w - r.uniform(.02, .3)), .1, z + r.uniform(-.7, .7)), (r.uniform(.2, .42), r.uniform(.14, .34), r.uniform(.22, .5)), 'CaveWall', 8, 6, .22, int(z * 10) + i)
    # due pozze dove gocciola
    for x, z, q in ((.9, 10.3, .42), (-.7, 3.1, .3)):
        M.prism([(x + q * (1 + .22 * m.sin(3 * a + x)) * m.cos(a), z + q * .8 * (1 + .18 * m.cos(2 * a)) * m.sin(a)) for a in (i * TAU / 26 for i in range(26))], .072, .078, 'Black')
    # telaio di legno dentro l'imbocco, lanterne
    for s in (-1, 1):
        M.box((s * 1.86, 1.35, .35), (.24, 2.8, .26), 'Wood', .04, tilt=(0, s * 2)); M.cyl((s * 1.62, 2.1, .1), (s * 1.62, 2.4, .1), .02, 'Iron', n=7); M.lathe((s * 1.62, 1.82, .1), [(.08, 0), (.1, .03), (.09, .24), (.03, .3)], 'Bulb', 14)
    M.box((0, 2.78, .35), (4.3, .28, .32), 'WoodDark', .05)
    for z in (4.2, 8.6):
        w, h = size(z)
        for s in (-1, 1):
            M.box((s * (w - .42), 1.45, z), (.2, 2.9, .22), 'Wood', .04, tilt=(0, s * 3))
        M.box((0, min(3.05, h - .55), z), (w * 2 - .55, .22, .26), 'WoodDark', .04)
    M.tube([(1.5 * m.sin(i * .5), 2.84 - .13 * abs(m.sin(i * .8)), 1.6 + i * .37) for i in range(21)], .012, 'Black', 5)
    for i in range(2, 21, 3):
        M.ball((1.5 * m.sin(i * .5), 2.72 - .13 * abs(m.sin(i * .8)), 1.6 + i * .37), .065, 'Bulb', 12, 8)
    for s in (-1, 1):
        M.solid((s * 4.4, 2.6, 1.2), (4.4, 5.6, 2.6)); M.solid((s * 6.4, 2.6, 7.6), (5.0, 5.6, 12.6))
    M.solid((0, 2, 13.4), (9, 4, 1.8)); M.solid((0, 4.8, 6.5), (9, 1, 13))
    return M


def upward(v, tris, soft=1):
    """Quanto ogni vertice guarda in alto (0 parete, 1 piano), mediato coi vicini."""
    V, T = np.array(v), np.array(tris); nn = np.abs(np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]])); size = np.linalg.norm(nn, axis=1); up = np.zeros(len(V)); tot = np.full(len(V), 1e-9)
    for c in range(3):
        np.add.at(up, T[:, c], nn[:, 1]); np.add.at(tot, T[:, c], size)
    up /= tot
    for _ in range(soft):
        face = up[T].mean(1); acc, num = up.copy(), np.ones(len(V))
        for c in range(3):
            np.add.at(acc, T[:, c], face); np.add.at(num, T[:, c], 1)
        up = acc / num
    return up.tolist()


def contour(v, tris, fields, key, level):
    """Taglia i triangoli lungo la linea dove il campo vale level. I vertici nuovi sono condivisi e ricevono tutti i campi."""
    f = fields[key]; cut, out = {}, []
    def mid(a, b):
        k = (a, b) if a < b else (b, a)
        if k not in cut:
            a, b = k; u = min(.93, max(.07, (level - f[a]) / (f[b] - f[a]))); cut[k] = len(v); v.append(tuple(p + (q - p) * u for p, q in zip(v[a], v[b])))
            for n_, g in fields.items():
                g.append(level if n_ == key else g[a] + (g[b] - g[a]) * u)
        return cut[k]
    for q in tris:
        s = [f[i] > level + 1e-6 for i in q]; lo = [f[i] < level - 1e-6 for i in q]
        if not any(s) or not any(lo):
            out.append(q); continue
        r = next((r for r in range(3) if s[r] != s[(r + 1) % 3] and s[r] != s[(r + 2) % 3]))
        a, b, c = q[r], q[(r + 1) % 3], q[(r + 2) % 3]
        on = [i for i in q if abs(f[i] - level) <= 1e-6]
        if on:   # il taglio passa gia' per un vertice
            o = on[0]; r = q.index(o); b, c = q[(r + 1) % 3], q[(r + 2) % 3]; p = mid(b, c); out += [(o, b, p), (o, p, c)]; continue
        p, t = mid(a, b), mid(a, c); out += [(a, p, t), (p, b, c), (p, c, t)]
    return out


BOUND = (-66, -53, 348, 104)


def rim(d, n):
    """Punto e normale lungo un rettangolo raccordato, allontanato di d."""
    x0, z0, x1, z1 = BOUND
    r = 14
    segs = []
    for cx, cz, a in ((x1 - r, z1 - r, 0), (x0 + r, z1 - r, 90), (x0 + r, z0 + r, 180), (x1 - r, z0 + r, 270)):
        for i in range(9):
            t = m.radians(a + 90 * i / 8)
            segs.append((cx + r * m.cos(t), cz + r * m.sin(t), m.cos(t), m.sin(t)))
    out = []
    P = [np.array(s[:2]) for s in segs]
    L = [np.linalg.norm(P[(i + 1) % len(P)] - P[i]) for i in range(len(P))]
    tot = sum(L)
    for k in range(n):
        s = tot * k / n
        i = 0
        while s > L[i]:
            s -= L[i]
            i += 1
        a, b = segs[i], segs[(i + 1) % len(segs)]
        t = s / L[i]
        nx, nz = a[2] + (b[2] - a[2]) * t, a[3] + (b[3] - a[3]) * t
        q = m.hypot(nx, nz)
        out.append((a[0] + (b[0] - a[0]) * t + nx / q * d, a[1] + (b[1] - a[1]) * t + nz / q * d))
    return out


def ridge(x, z):
    h = 0
    a, f = 1, .018
    for i in range(4):
        h += a * (1 - abs(noise.noise(Vector((x * f + 40, z * f + 11, i * 7.3)))) * 2)
        a *= .42
        f *= 2.1
    return h / 1.75


# il torrente, dalle nevi alla baia: (z, quota, mezza larghezza). La gola si scava sotto, la cascata ci scorre sopra
STREAM = [(-184, 62, 1.5), (-168, 57.5, 1.6), (-152, 54, 1.7), (-138, 51.5, 1.8), (-131, 50, 1.9), (-129.6, 46, 2.0), (-128.8, 41.5, 2.1), (-126, 40.4, 2.2), (-116, 38.4, 2.0), (-106, 36, 1.9), (-99, 34, 1.9), (-97.6, 31, 2.0), (-96.8, 27.4, 2.2), (-94, 26.4, 2.3), (-88, 24, 2.1),
          (-82, 21.4, 2.0), (-76, 18.8, 2.2), (-72.4, 17.2, 2.4), (-71.2, 16.4, 2.5), (-70.5, 13.6, 2.6), (-70.1, 10.6, 2.8), (-69.4, 9.9, 3.1), (-66.6, 9.4, 3.4), (-65.4, 8.8, 3.4), (-64.7, 6.8, 3.6), (-64.3, 4.9, 3.8), (-63.4, 4.3, 4.2), (-61.4, 3.9, 4.4), (-59.8, 3.5, 4.8), (-58.0, 3.0, 5.2), (-57.0, 2.2, 5.5), (-56.4, .6, 5.8), (-56.0, -1.7, 6.1)]


def height(x, z, d):
    low = terrain.ground_near(x, z)
    if d <= 0:
        # davanti alla baia il piede del monte entra nell'acqua, da una riva all'altra
        k = min(1, max(0, (33 - abs(x - terrain.FALL + 2)) / 3)) if z < -48 else 0
        return low - .15 + (-2.7 - low) * k * k * (3 - 2 * k)
    h = low + rough(x, z, d)
    # gola della cascata: il pendio si apre e la roccia scende fin sotto la baia
    k = max(0, 1 - abs(x - terrain.FALL) / 17) if z < -50 else 0
    k = min(1, k * 1.5)
    if k:
        zz = terrain.EDGE_S - d; bed = min(float(np.interp(q, [a for a, _, _ in STREAM], [b for _, b, _ in STREAM])) for q in (zz - 1.6, zz, zz + 1.6)) - 1.0
        h += (bed - h) * k * k * (3 - 2 * k)
    # lo sperone della galleria continua nel monte: stessa cresta, spalle che si allargano salendo
    if 40 < x < 162 and z > 100:
        a, b = terrain.SPUR; side = max(0, a - x, x - b); w = 9 + d * 2.1; k = max(0, 1 - side / w); k = k * k * (3 - 2 * k)
        if k:
            top = terrain.spur(min(b - .01, max(a + .01, x)), z) + (-1.4 if d < 2 else -.5 if d < 4 else .5)
            h += max(0, top - h) * k
    return h


def rough(x, z, d):
    r = max(0, ridge(x, z))
    # parete ripida subito fuori citta', poi creste alte
    return 5.5 * min(1, d / 5) * (.65 + .5 * r) + 82 * m.pow(min(1, d / 85), 1.35) * m.pow(r, 1.35) + 7 * min(1, d / 20)


@prop
def Mountains():
    M = Mesh('Mountains')
    ds = [-1, .6, 1.5, 2.5, 3.7, 5, 6.5, 8, 10, 12.4, 14.6, 17, 20, 23, 26.5, 30, 34, 38, 42.5, 45, 51, 57, 68, 76, 80, 94, 110, 130]
    n = 700
    g = []
    for d in ds:
        row = []
        for i, (x, z) in enumerate(rim(d, n)):
            j = 0 if d < 3 else min(4, d * .1)
            x += j * noise.noise(Vector((x * .11, z * .11, d)))
            z += j * noise.noise(Vector((x * .11, z * .11, d + 50)))
            row.append((x, height(x, z, d), z))
        g.append(row)
    k = n
    v = [p for r in g for p in r]; tris = []
    for j in range(len(ds) - 1):
        for i in range(n):
            a, b, c, e = j * k + i, (j + 1) * k + i, (j + 1) * k + (i + 1) % k, j * k + (i + 1) % k
            tris += [(a, b, c), (a, c, e)] if (i + j) % 2 else [(a, b, e), (b, c, e)]
    ups = upward(v, tris, 2); wn = [noise.noise(Vector((p[0] * .06, p[2] * .06, 3))) for p in v]; D = [ds[i // k] for i in range(len(v))]
    F_ = dict(d=list(D), w=wn,
              green=[min(u - .42 - .12 * min(1, max(0, (d - 5) / 5)) - .12 * w, (40 - p[1]) / 30) for u, d, w, p in zip(ups, D, wn, v)],
              snow=[min((p[1] - 50 - 12 * w) / 30, u - .3) for u, w, p in zip(ups, wn, v)],
              lawn=[terrain.meadow_t(max(d / 22, (p[0] - terrain.EAST) / 30), p[0], p[2]) for d, p in zip(D, v)])   # stessa sfumatura della collina: dove si toccano la tinta e' la stessa
    # i confini fra roccia, erba e neve seguono la linea di livello, non i lati delle facce
    for key, at in (('snow', 0), ('green', 0), *(('lawn', q) for q in (.1, .3, .5, .7, .9))):
        tris = contour(v, tris, F_, key, at)
    kinds = []
    for q in tris:
        mid = lambda key: sum(F_[key][i] for i in q) / 3
        x, y, z = (sum(v[i][c] for i in q) / 3 for c in range(3)); w = mid('w'); t = mid('lawn')
        gorge = abs(x - terrain.FALL) < 5.5 + 3 * w and z < -54 or z < -50 and abs(x - terrain.FALL + 2) < 34 and y < 3.4 + 2 * w   # greto e scogliera sull'acqua
        kinds.append('Rock' if gorge else 'Snow' if mid('snow') > 0 else 'Rock' if mid('green') <= 0 else 'Grass' if t < .1 else 'Alpine' if t >= .9 else f'Prato{min(3, int((t - .1) * 5))}')
    # una mesh sola: roccia, erba e neve condividono i vertici, quindi niente spigoli finti fra una e l'altra
    M.add(v, tris, 'Rock', True, orient=False)
    for i, mt in enumerate(kinds):
        M.mat[i] = M.slot(mt)
    # vicino alla cascata le pareti si ripiegano: si disegnano anche da dietro
    back = [(q[::-1], mt) for q, mt in zip(tris, kinds) if min(F_['d'][i] for i in q) < 10 and all(v[i][2] < -40 and 66 < v[i][0] < 112 for i in q)]
    for mt in sorted({b for _, b in back}):
        g = [q for q, b in back if b == mt]; used = sorted({i for q in g for i in q}); ix = {i: t for t, i in enumerate(used)}
        M.add([v[i] for i in used], [tuple(ix[i] for i in q) for q in g], mt, True, orient=False)
    return M


def mountain_spots(count, seed=5):
    """Posizioni di pini e massi sui pendii."""
    r = random.Random(seed)
    out = []
    while len(out) < count:
        d = r.uniform(1.5, 42)
        ring = rim(d, 90)
        x, z = r.choice(ring)
        y = height(x, z, d)
        slope = abs(height(x, z, d + 1.5) - y)
        if y < 34 and slope < 3.2 and (abs(x) > 15 or z > 0) and (abs(x - terrain.FALL) > 13 or z > 0):
            out.append((x, y, z, r))
    return out


def pino_lontano(q):
    """Lo stesso pino visto da lontano: palchi a stella e tronco a cinque lati, misurati sull'originale."""
    M = Mesh('pino'); h = max(v[1] for v in q.v); pine = [v for f, k in zip(q.f, q.mat) if q.slots[k] == 'Pine' for v in (q.v[i] for i in f)]; low = min(v[1] for v in pine); M.cyl((0, -.1, 0), (0, h * .8, 0), .2, 'Bark', .06, 5, False); n = 5
    for k in range(n):
        y = low + (h - low) * k / n; band = [m.hypot(v[0], v[2]) for v in pine if y - .05 <= v[1] <= y + (h - low) / n]; R = max(band); ring = []
        for j in range(12):
            a = j * TAU / 12 + k * .4; w = R if j % 2 else R * .66; ring.append((w * m.cos(a), y + (.0 if j % 2 else .28), w * m.sin(a)))
        top = (0, min(h, y + (h - low) / n * 1.75), 0); v = ring + [top, (0, y + .35, 0)]; M.add(v, [(j, (j + 1) % 12, 12) for j in range(12)] + [((j + 1) % 12, j, 13) for j in range(12)], 'Pine', False)
    return M


@prop
def Forest():
    """Pini e massi dei pendii in un'unica mesh."""
    M = Mesh('Forest')
    kit = [ALL['PineA'](), ALL['PineB'](), ALL['RockA']()]; lite = [pino_lontano(q) for q in kit[:2]]; rada = 0
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree
    G = ALL['Mountains'](); rock = BVHTree.FromPolygons([Vector(q) for q in G.v], [tuple(f) for f in G.f])
    skipped = 0
    for i, (x, y, z, r) in enumerate(mountain_spots(520)):
        q = kit[2 if i % 7 == 0 else i % 2]; away = m.hypot(max(-72 - x, 0, x - 345), max(-58 - z, 0, z - 110))
        if i % 7 and away > 0:   # nessuno ci arriva vicino: stessa sagoma, un sesto del peso
            q = lite[i % 2]; rada += 1
        s = r.uniform(.75, 1.4) * (1.5 if i % 7 == 0 else 1)
        # il tronco parte dalla roccia vera, sotto il punto piu' basso della sua base; dove e' parete non ci cresce niente
        foot = [rock.ray_cast(Vector((x + a * s, 90, z + b * s)), Vector((0, -1, 0)))[0] for a, b in ((0, 0), (.4, 0), (-.4, 0), (0, .4), (0, -.4))]
        if any(h is None for h in foot) or max(h.y for h in foot) - min(h.y for h in foot) > 1.5 * s:
            skipped += 1; r.uniform(0, 360); continue
        y = min(h.y for h in foot) + .1
        with M.at(x, y - .3, z, r.uniform(0, 360), s):
            for mt in q.slots:
                k = q.slots.index(mt)
                f = [(q.f[j], q.smooth[j]) for j in range(len(q.f)) if q.mat[j] == k]
                used = sorted({a for g, _ in f for a in g})
                ix = {a: b for b, a in enumerate(used)}
                M.add([q.v[a] for a in used], [tuple(ix[a] for a in g) for g, _ in f], mt, [e for _, e in f], orient=False)
    return M


# ---------------------------------------------------------------- 0.7: attivita', casse, campagna, porto, lungolago
def crateframe(M, w, h, d, mark, tone):
    M.box((0, h / 2, 0), (w, h, d), 'WoodPale', .02)
    for x in (-1, 1):
        for z in (-1, 1):
            M.box((x * w / 2, h / 2, z * d / 2), (.09, h + .02, .09), 'Wood', .012)
        for y in (.05, h - .05):
            M.box((x * w / 2, y, 0), (.09, .1, d), 'Wood', .012)
    for z in (-1, 1):
        for y in (.05, h - .05):
            M.box((0, y, z * d / 2), (w, .1, .09), 'Wood', .012)
    M.box((0, h * .55, -d / 2 - .02), (w * .62, h * .3, .03), tone, .01)
    M.text(mark, (0, h * .55, -d / 2 - .045), min(.2, w * .24), 'White', .012)


@prop
def SlotCrate():
    """Cassa da trasloco: ci sta una slot o un tavolo smontato."""
    M = Mesh('SlotCrate')
    crateframe(M, .78, 1.05, .78, 'SLOT', 'Red')
    return M


@prop
def Skateboard():
    M = Mesh('Skateboard')
    g = []
    for j in range(15):
        t = j / 14
        z = -.42 + .84 * t
        w = .105 * m.sqrt(max(.06, 1 - abs(2 * t - 1) ** 6))
        y = .115 + .06 * max(0, abs(2 * t - 1) - .68) / .32
        g.append([(x * w, y + .012 * abs(x), z) for x in (-1, -.5, 0, .5, 1)])
    M.sheet(g, 'Black')
    M.sheet([[(x, y - .014, z) for x, y, z in r] for r in g], 'Orange', True, flip=True)
    for z in (-.27, .27):
        M.box((0, .088, z), (.16, .025, .05), 'Steel', .008)
        for x in (-.09, .09):
            M.cyl((x - .02, .036, z), (x + .02, .036, z), .036, 'Cream', n=16)
    return M


@prop
def DiceTable():
    M = Mesh('DiceTable')
    out = rounded(-1.7, -.72, 1.7, .72, .5, 8)
    M.prism(out, .78, .9, 'WoodDark')
    M.prism(rounded(-1.58, -.6, 1.58, .6, .42, 8), .895, .912, 'FeltRed')
    for a, b in zip(out, out[1:] + out[:1]):
        L = m.hypot(b[0] - a[0], b[1] - a[1])
        if L > .02:
            M.box(((a[0] + b[0]) / 2, 1.0, (a[1] + b[1]) / 2), (L + .05, .24, .07) if abs(b[0] - a[0]) > abs(b[1] - a[1]) else (.07, .24, L + .05), 'WoodDark', .01)
    M.tube([(a, 1.13, b) for a, b in out + out[:1]], .055, 'Leather', 9)
    for x in (-1.15, 1.15):
        for z in (-.4, .4):
            M.lathe((x, 0, z), [(.12, 0), (.06, .14), (.055, .6), (.13, .8)], 'WoodDark', 14)
    for x in (-.95, .95):
        M.box((x, .915, 0), (.9, .005, .02), 'Yellow'); M.box((x, .915, -.3), (.9, .005, .02), 'Yellow'); M.box((x, .915, .3), (.9, .005, .02), 'Yellow')
        for i in range(5):
            M.box((x - .45 + i * .225, .915, 0), (.015, .005, .6), 'Yellow')
    for i in range(5):
        chips(M, -1.1 + i * .55, .915, -.4 + .8 * (i % 2), i)
        stool(M, -1.3 + i * .65, -1.05)
    M.solid((0, .5, 0), (3.4, 1, 1.5))
    return M


@prop
def PokerTable():
    M = Mesh('PokerTable')
    oval = [(1.75 * m.copysign(abs(m.cos(i * TAU / 40)) ** .75, m.cos(i * TAU / 40)), .92 * m.copysign(abs(m.sin(i * TAU / 40)) ** .75, m.sin(i * TAU / 40))) for i in range(40)]
    M.prism(oval, .72, .84, 'WoodDark')
    M.prism([(a * .9, b * .84) for a, b in oval], .835, .85, 'Blue')
    M.tube([(a, .85, b) for a, b in oval + oval[:1]], .085, 'Leather', 11)
    M.tube([(a * .72, .852, b * .62) for a, b in oval + oval[:1]], .006, 'Yellow', 4)
    for x in (-.75, .75):
        M.lathe((x, 0, 0), [(.42, 0), (.4, .06), (.12, .16), (.1, .5), (.3, .72)], 'WoodDark', 20)
    for i in range(6):
        a = m.pi * (1.02 + i * .19) if i < 6 else 0
        x, z = 1.2 * m.cos(a), .55 * m.sin(a)
        chips(M, x, .852, z, i)
        stool(M, 2.15 * m.cos(a), 1.42 * m.sin(a))
    for i in range(3):
        chips(M, .35 + i * .1, .852, .22, i + 7)
    M.solid((0, .45, 0), (3.5, .9, 1.8))
    return M


@prop
def FortuneWheel():
    """Ruota verticale con spicchi e lampadine."""
    M = Mesh('FortuneWheel')
    M.box((0, .16, .1), (1.7, .32, .9), 'WoodDark', .05)
    for x in (-.62, .62):
        M.cyl((x, .3, .12), (x * .2, 1.75, .12), .07, 'Gold', .06, 12)
    c = 1.85
    n = 16
    tone = ['Red', 'Cream', 'Blue', 'Gold', 'Green', 'Cream', 'Purple', 'Orange']
    M.cyl((0, c, .1), (0, c, -.02), 1.18, 'WoodDark', n=48)
    for i in range(n):
        a, b = i * TAU / n, (i + 1) * TAU / n
        M.prism([(0, c)] + [(1.06 * m.cos(a + (b - a) * k / 4), c + 1.06 * m.sin(a + (b - a) * k / 4)) for k in range(5)], -.05, -.015, tone[i % 8], 'z')
        M.ball((1.12 * m.cos(a), c + 1.12 * m.sin(a), -.05), .035, 'Bulb', 8, 6)
        M.cyl((1.02 * m.cos(a), c + 1.02 * m.sin(a), -.05), (1.02 * m.cos(a), c + 1.02 * m.sin(a), -.12), .014, 'Gold', n=6)
    M.lathe((0, 0, 0), [(.01, 0)], 'Gold', 4) if False else M.ball((0, c, -.06), (.16, .16, .07), 'Gold', 18, 10)
    M.prism([(-.09, c + 1.36), (.09, c + 1.36), (0, c + 1.1)], -.14, -.06, 'Red', 'z')
    M.text('FORTUNA', (0, .17, -.37), .22, 'Yellow', .02)
    M.solid((0, 1.4, .05), (1.8, 2.8, .9))
    return M


# --- arredi delle facciate
@prop
def CarLift():
    M = Mesh('CarLift')
    for x in (-1.45, 1.45):
        M.box((x, 1.5, 0), (.26, 3, .34), 'Blue', .03)
        M.box((x, .04, 0), (.6, .08, .9), 'Iron', .02)
        for z in (-.9, .9):
            M.cyl((x * .92, 1.28, 0), (x * .45, 1.28, z), .06, 'Yellow', n=8)
    M.box((0, 3.02, 0), (3.1, .14, .3), 'Blue', .03)
    for i in range(6):
        M.box((-1.45, .3 + i * .16, -.18), (.27, .08, .01), 'Yellow' if i % 2 else 'Black')
    for x in (-1.45, 1.45):
        M.solid((x, 1.5, 0), (.4, 3, .5))
    return M


@prop
def Tires():
    M = Mesh('Tires')
    for x, z, n in ((0, 0, 4), (.66, .1, 3), (.3, -.58, 2)):
        for i in range(n):
            M.lathe((x + .02 * (i % 2), i * .2, z), [(.17, 0), (.29, 0), (.33, .05), (.33, .15), (.29, .2), (.17, .2), (.15, .1), (.17, 0)], 'Rubber', 20)
    M.solid((.3, .4, -.1), (1.3, .8, 1.1))
    return M


@prop
def ToolBench():
    M = Mesh('ToolBench')
    M.box((0, .86, 0), (2.4, .08, .7), 'Wood', .015)
    M.box((0, .42, .05), (2.3, .8, .55), 'Red', .03)
    for i in range(4):
        for j in range(3):
            M.box((-.84 + i * .56, .2 + j * .24, -.24), (.5, .2, .02), 'Steel', .01)
            M.cyl((-.95 + i * .56, .22 + j * .24, -.265), (-.73 + i * .56, .22 + j * .24, -.265), .012, 'Chrome', n=6)
    M.box((0, 1.7, .33), (2.4, 1.1, .05), 'WoodPale', .01)
    for i in range(8):
        x = -1 + i * .28
        M.cyl((x, 1.4, .29), (x, 1.4 + .3 + .06 * (i % 3), .29), .018, ['Steel', 'Red', 'Yellow'][i % 3], n=7)
        M.ball((x, 1.74 + .06 * (i % 3), .29), (.045, .05, .02), 'Steel', 8, 6)
    M.box((.8, .98, -.05), (.3, .18, .2), 'Blue', .03)
    M.solid((0, .7, .05), (2.4, 1.4, .7))
    return M


@prop
def PizzaOven():
    M = Mesh('PizzaOven')
    M.box((0, .5, 0), (2, 1, 1.5), 'Brick', .03)
    M.box((0, 1.02, -.08), (2.1, .08, 1.7), 'StoneDark', .02)
    M.ball((0, 1.05, .1), (.98, .95, .72), 'Wall3', 30, 16)
    M.prism(arch(0, 1.06, .74, .52, 10), -.82, -.55, 'Brick', 'z')
    M.prism(arch(0, 1.07, .56, .42, 10), -.84, -.7, 'Black', 'z')
    M.ball((0, 1.16, -.8), (.2, .1, .05), 'Orange', 12, 8)
    M.ball((.08, 1.2, -.82), (.1, .12, .04), 'NeonGold', 10, 8)
    M.cyl((0, 1.9, .2), (0, 3.5, .2), .16, 'Iron', n=14)
    for i in range(4):
        M.cyl((-.7, .2 + .13 * i, -.77), (-.2, .2 + .13 * i, -.77), .06, 'Wood', n=8)
    M.solid((0, 1, 0), (2, 2, 1.5))
    return M


@prop
def PizzaTable():
    """Tavolo tondo con tovaglia che cade, pizza, candela e due sedie impagliate."""
    M = Mesh('PizzaTable')
    M.lathe((0, 0, 0), [(.3, 0), (.28, .03), (.06, .08), (.05, .7)], 'WoodDark', 20)
    n = 48
    drop = lambda i, q: 1 + q * .06 * m.cos(i * TAU / n * 8)
    rings = [[(w * drop(i, q) * m.cos(i * TAU / n), y, w * drop(i, q) * m.sin(i * TAU / n)) for i in range(n)] for w, y, q in ((.02, .756, 0), (.3, .756, 0), (.555, .755, 0), (.585, .74, .1), (.6, .66, .6), (.615, .52, 1))]
    M.sheet([r_ + r_[:1] for r_ in rings], 'FabricRed', True); M.sheet([r_ + r_[:1] for r_ in rings], 'FabricRed', True, flip=True)
    M.lathe((0, .757, 0), [(.42, 0), (.42, .004)], 'FabricCream', 40)
    M.lathe((0, .762, -.02), [(.2, 0), (.27, .012), (.28, .018), (.26, .02)], 'White', 32); M.lathe((0, .776, -.02), [(.225, 0), (.235, .014), (.222, .026), (.2, .02)], 'Orange', 32); M.cyl((0, .78, -.02), (0, .792, -.02), .205, 'Red', n=30)
    for i in range(7):
        M.ball((.13 * m.cos(i * .9), .793, -.02 + .13 * m.sin(i * .9)), (.036, .007, .032), 'Cream', 10, 6); M.ball((.07 * m.cos(i * 2), .797, -.02 + .1 * m.sin(i * 2)), (.016, .005, .01), 'Vine', 8, 5)
    M.lathe((.3, .762, .24), [(.05, 0), (.052, .14), (.02, .2), (.02, .25)], 'Green', 14); M.cyl((.3, 1.0, .24), (.3, 1.06, .24), .014, 'Cream', n=10); M.ball((.3, 1.075, .24), (.008, .018, .008), 'Bulb', 9, 7)
    for s in (-1, 1):
        chair(M, 0, s * .98, 0 if s > 0 else 180)
    M.solid((0, .5, 0), (1.1, 1, 2.2))
    return M


def chair(M, x, z, yaw, wood='Wood'):
    """Sedia: gambe tornite, seduta impagliata, schienale curvo."""
    with M.at(x, 0, z, yaw):
        M.soft((0, .455, 0), (.44, .06, .42), 'WoodPale', .5, 24, 8)
        for s in (-1, 1):
            M.cyl((s * .19, 0, -.18), (s * .165, .45, -.15), .015, wood, .023, 10)
            M.tube([(s * .19, 0, .2), (s * .17, .45, .17), (s * .165, .72, .2), (s * .15, .96, .25)], .02, wood, 10)
        for y, q in ((.62, .19), (.78, .215), (.93, .245)):
            M.tube([(-.16, y, q), (-.08, y + .012, q + .03), (.08, y + .012, q + .03), (.16, y, q)], .022, wood, 9)
        M.tube([(-.178, .2, -.166), (.178, .2, -.166)], .011, wood, 8); M.tube([(-.18, .16, .185), (.18, .16, .185)], .011, wood, 8)


@prop
def BoxingRing():
    M = Mesh('BoxingRing')
    M.box((0, .28, 0), (4.6, .56, 4.6), 'FabricDark', .02)
    M.box((0, .58, 0), (4.6, .06, 4.6), 'Blue', .02)
    for i, (x, z) in enumerate(((-2.1, -2.1), (2.1, -2.1), (2.1, 2.1), (-2.1, 2.1))):
        M.cyl((x, .5, z), (x, 1.75, z), .06, 'Steel', n=12)
        M.cyl((x, .75, z), (x, 1.7, z), .13, ['Red', 'White', 'Blue', 'White'][i], n=12)
    for k, t in enumerate(('Red', 'White', 'Blue')):
        y = .92 + k * .3
        for a, b in (((-2.1, -2.1), (2.1, -2.1)), ((2.1, -2.1), (2.1, 2.1)), ((2.1, 2.1), (-2.1, 2.1)), ((-2.1, 2.1), (-2.1, -2.1))):
            M.cyl((a[0], y, a[1]), (b[0], y, b[1]), .025, t, n=8)
    M.solid((0, .305, 0), (4.6, .61, 4.6))   # pedana: ci si sale, le corde tengono dentro
    for s in (-1, 1):
        M.solid((s * 2.1, 1.25, 0), (.12, 1.3, 4.3)); M.solid((0, 1.25, s * 2.1), (4.3, 1.3, .12))
    return M


@prop
def PunchBag():
    M = Mesh('PunchBag')
    M.cyl((0, 3.62, 0), (0, 2.05, 0), .02, 'Iron', n=6)
    M.lathe((0, .8, 0), [(.02, 0), (.19, .04), (.21, .3), (.21, 1.05), (.17, 1.2), (.03, 1.26)], 'Red', 22)
    for y in (1.0, 1.75):
        M.lathe((0, y, 0), [(.215, 0), (.218, .05), (.215, .1)], 'Black', 22)
    M.solid((0, 1.4, 0), (.45, 1.3, .45))
    return M


@prop
def Dumbbells():
    M = Mesh('Dumbbells')
    for y in (.35, .8):
        M.box((0, y, 0), (2, .05, .4), 'Iron', .01, tilt=(-12, 0))
        for i in range(6):
            x = -.8 + i * .32
            M.cyl((x, y + .1, -.14), (x, y + .1, .14), .018, 'Chrome', n=8)
            for z in (-.13, .13):
                M.cyl((x, y + .1, z - .04), (x, y + .1, z + .04), .06 + .008 * i, 'Rubber', n=8)
    for x in (-.95, .95):
        M.box((x, .45, 0), (.06, .9, .4), 'Iron', .01)
    M.solid((0, .5, 0), (2, 1, .5))
    return M


# --- cartelli, campagna, porto, lago
def townsign(name, title, sub, tone):
    M = Mesh(name)
    for x in (-1.9, 1.9):
        M.cyl((x, 0, 0), (x, 2.75, 0), .07, 'Steel', n=10)
    M.box((0, 2.05, 0), (4.5, 1.35, .1), tone, .05)
    M.box((0, 2.05, -.04), (4.3, 1.15, .06), 'White', .04)
    M.box((0, 2.05, -.06), (4.18, 1.03, .05), tone, .03)
    M.text(title, (0, 2.2, -.1), min(.56, 5.6 / len(title)), 'White', .02)
    M.text(sub, (0, 1.72, -.1), .22, 'Yellow', .015)
    M.box((0, 2.05, .04), (4.3, 1.15, .06), 'White', .04); M.box((0, 2.05, .06), (4.18, 1.03, .05), tone, .03)
    M.text('ARRIVEDERCI', (0, 2.2, .1), .5, 'White', .02, yaw=180); M.text('e portate i soldi', (0, 1.72, .1), .22, 'Yellow', .015, yaw=180)
    M.solid((0, 1.4, 0), (4, 2.8, .2))
    return M


@prop
def SignBorgo():
    return townsign('SignBorgo', 'BORGO GROTTA', 'dove tutto comincia', 'Green')


@prop
def SignPorto():
    return townsign('SignPorto', 'PORTO RUGGINE', 'mani sporche, conti puliti', 'Blue')


@prop
def SignColle():
    return townsign('SignColle', 'COLLEFIORE', 'aria buona, lingue lunghe', 'Red')


@prop
def SignRiva():
    return townsign('SignRiva', 'RIVA D\'ORO', 'si prega di arrivare ricchi', 'Purple')


@prop
def HayBale():
    """Rotoballa: spirale di fieno sulle facce, spaghi attorno."""
    M = Mesh('HayBale')
    M.cyl((-.62, .72, 0), (.62, .72, 0), .72, 'Hay', n=36)
    for s in (-1, 1):
        M.tube([(s * .625, .72 + r * m.sin(a), r * m.cos(a)) for a, r in [(i * .42, .66 - i * .0125) for i in range(50)]], .022, 'HayDark', 5)
    for x in (-.35, 0, .35):
        M.tube([(x, .72 + .725 * m.sin(i * TAU / 30), .725 * m.cos(i * TAU / 30)) for i in range(31)], .012, 'HayDark', 5)
    M.solid((0, .7, 0), (1.3, 1.4, 1.3))
    return M


@prop
def VineRow():
    M = Mesh('VineRow')
    r = random.Random(4)
    for i in range(7):
        M.cyl((-6 + i * 2, 0, 0), (-6 + i * 2, 1.65, 0), .05, 'Wood', n=8)
    for y in (.8, 1.4):
        M.cyl((-6, y, 0), (6, y, 0), .012, 'Iron', n=5)
    for i in range(40):
        x = -5.85 + i * .3
        M.ball((x, 1.16 + r.uniform(-.14, .16), r.uniform(-.1, .1)), (r.uniform(.26, .36), r.uniform(.28, .4), r.uniform(.2, .28)), 'Vine' if i % 3 else 'VineDark', 10, 7, .25, i)
        if i % 4 == 0:
            for q in range(9):
                w = 2 - q // 4
                M.ball((x + .05 * ((q % 3) - 1), .82 - .045 * (q // 3), -.24 + .03 * (q % 2)), .036, 'Purple', 8, 6)
            M.cyl((x, 0, 0), (x + .1, .95, 0), .035, 'Bark', .025, 6)
    M.solid((0, .8, 0), (12, 1.6, .5))
    return M


@prop
def Fence():
    M = Mesh('Fence')
    for i in range(4):
        M.box((-4.5 + i * 3, .55, 0), (.14, 1.1, .14), 'Wood', .02)
    for y in (.45, .85):
        M.box((0, y, -.02), (12 - 3 + .4, .12, .05), 'WoodPale', .015)
    M.solid((0, .55, 0), (9.3, 1.1, .16))
    return M


@prop
def Barn():
    M = Mesh('Barn')
    M.box((0, 2.2, 4), (8, 4.4, 8), 'Red', .03)
    roof = [(-4.5, 4.2), (-3.4, 6.2), (0, 7.6), (3.4, 6.2), (4.5, 4.2), (4.2, 4.15), (0, 7.3), (-4.2, 4.15)]
    M.prism([(-4, 4.3), (-3.3, 6.05), (0, 7.4), (3.3, 6.05), (4, 4.3)], .02, 7.98, 'Red', 'z')
    for a, b in zip(roof[:4], roof[1:5]):
        M.prism([a, b, (b[0], b[1] + .16), (a[0], a[1] + .16)], -.4, 8.4, 'RoofSlate', 'z')
    M.box((0, 1.6, -.03), (3, 3.2, .1), 'WoodDark', .02)
    for s in (-1, 1):
        M.box((s * 1.55, 1.65, -.08), (.16, 3.4, .1), 'White')
    M.box((0, 3.35, -.08), (3.26, .16, .1), 'White')
    M.cyl((-1.4, .15, -.1), (1.4, 3.1, -.1), .07, 'White', n=4); M.cyl((1.4, .15, -.1), (-1.4, 3.1, -.1), .07, 'White', n=4)
    M.box((0, 5.6, -.03), (1.1, 1.1, .1), 'WoodDark', .02)
    M.solid((0, 3, 4), (8, 6, 8))
    return M


@prop
def Hill():
    """Collinetta erbosa da mettere lontano dalla strada."""
    M = Mesh('Hill')
    g = []
    for j in range(9):
        t = j / 8
        ring = []
        for i in range(37):
            a = i * TAU / 36
            r = 13 * (1 - t) * (1 + .12 * m.sin(3 * a + 1) + .07 * m.sin(5 * a))
            ring.append((r * m.cos(a), 5.2 * (1 - (1 - t) ** 2) ** 1.25 - .06, r * m.sin(a)))
        g.append(ring)
    M.sheet(g, 'Grass', True)
    M.solid((0, 1.8, 0), (13, 4, 13)); M.solid((0, 1, 0), (19, 2, 9)); M.solid((0, 1, 0), (9, 2, 19))
    return M


@prop
def Container():
    M = Mesh('Container')
    M.box((0, 1.3, 0), (2.4, 2.6, 6), 'CarC', .03)
    for i in range(19):
        z = -2.75 + i * .305
        for x in (-1.21, 1.21):
            M.box((x, 1.3, z), (.05, 2.3, .14), 'CarC')
    for x in (-.6, .6):
        M.cyl((x, .15, -3.04), (x, 2.45, -3.04), .03, 'Steel', n=6)
    M.box((0, 1.3, -3.01), (.03, 2.4, .04), 'Black')
    M.solid((0, 1.3, 0), (2.4, 2.6, 6))
    return M


@prop
def Crane():
    """Gru portuale su carrello: portale, ralla, cabina, torre a traliccio e braccio tirantato."""
    M = Mesh('Crane')

    def truss(a, b, w0, w1, n, r=.07):
        a, b = np.array(a, float), np.array(b, float)
        d = (b - a) / np.linalg.norm(b - a)
        u = np.cross(d, (0, 0, 1) if abs(d[2]) < .8 else (1, 0, 0)); u /= np.linalg.norm(u)
        v = np.cross(d, u)
        q = []
        for i in range(n + 1):
            t = i / n
            w = w0 + (w1 - w0) * t
            q.append([a + (b - a) * t + (u * s + v * c) * w for s, c in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
        for k in range(4):
            M.cyl(tuple(q[0][k]), tuple(q[-1][k]), r, 'Yellow', r * .8, 9)
        for i in range(n):
            for k in range(4):
                e = (k + 1) % 4
                M.cyl(tuple(q[i][k]), tuple(q[i][e]), r * .55, 'Yellow', n=6)
                M.cyl(tuple(q[i][k if i % 2 else e]), tuple(q[i + 1][e if i % 2 else k]), r * .5, 'Yellow', n=6)
        for k in range(4):
            M.cyl(tuple(q[-1][k]), tuple(q[-1][(k + 1) % 4]), r * .55, 'Yellow', n=6)
    for x in (-2.6, 2.6):
        M.box((x, .06, 0), (.16, .12, 9), 'Steel', .02)
        for z in (-2.4, 2.4):
            M.loft([[(x * (1 - .16 * t) + s * (.32 - .06 * t), .9 + 5.6 * t, z * (1 - .16 * t) + c * (.32 - .06 * t)) for s, c in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for t in (0, 1)], 'Yellow', False)
            M.box((x, .62, z), (.62, .5, 1.7), 'Iron', .1); M.solid((x, 3, z), (.8, 6, 1.6))
            for q in (-.45, .45):
                M.cyl((x - .16, .3, z + q), (x + .16, .3, z + q), .28, 'Steel', n=20)
        M.box((x * .84, 6.7, 0), (.62, .7, 5), 'Yellow', .1)
        M.cyl((x * .97, 1.6, -2.2), (x * .86, 6.3, 2.0), .11, 'Yellow', n=10)
    for z in (-2.05, 2.05):
        M.box((0, 6.7, z), (5, .7, .62), 'Yellow', .1)
    M.lathe((0, 7.0, 0), [(1.5, 0), (1.5, .3), (1.25, .34), (1.25, .7), (1.6, .74), (1.6, .95)], 'Iron', 32)
    # sala macchine, contrappeso, cabina vetrata
    M.box((0, 9.1, -1.5), (2.7, 2.2, 3.4), 'Yellow', .18); M.box((0, 10.28, -1.5), (2.9, .16, 3.6), 'Iron', .05); M.box((0, 8.9, -3.7), (2.4, 1.6, 1.0), 'StoneDark', .14)
    for i in range(5):
        M.box((1.37, 8.7 + i * .2, -1.6), (.04, .1, 1.9), 'Black')
    with M.at(1.55, 8.1, 1.2):
        M.box((0, .9, 0), (1.3, 1.9, 1.7), 'Yellow', .16); M.box((0, 1.12, .3), (1.34, .95, 1.2), 'Glass', .08); M.box((0, 1.9, 0), (1.45, .1, 1.85), 'Iron', .04)
    # torre, braccio, tiranti
    truss((-.3, 8, -.4), (-.3, 15.6, -.9), .62, .34, 6)
    tip = np.array((-.3, 16.2, 14.6)); foot = np.array((-.3, 8.6, 1.0))
    truss(tuple(foot), tuple(tip), .42, .2, 13, .065)
    for s in (-.25, .25):
        for q in (.55, 1):
            e = foot + (tip - foot) * q
            M.cyl((-.3 + s, 15.7, -.9), tuple(e + np.array((s * .6, .2, 0))), .03, 'Iron', n=7)
        M.cyl((-.3 + s, 15.7, -.9), (s, 10.3, -3), .04, 'Iron', n=7)
    M.cyl((-.55, 16.2, 14.7), (-.05, 16.2, 14.7), .32, 'Iron', n=22)
    for s in (-.12, .12):
        M.cyl((-.3 + s, 16, 14.9), (-.3 + s, 6.1, 14.9), .018, 'Iron', n=6)
    M.box((-.3, 5.8, 14.9), (.5, .75, .34), 'Red', .1); M.tube([(-.3, 5.42, 14.9), (-.3, 5.2, 14.9), (-.12, 5.05, 14.9), (-.2, 4.86, 14.9), (-.42, 4.9, 14.9)], .055, 'Steel', 10)
    M.ball((-.3, 16.7, 14.6), .13, 'NeonRed', 14, 9)
    # scaletta
    for s in (-.22, .22):
        M.cyl((-2.2 + s, .6, 2.62), (-1.9 + s, 7, 2.3), .03, 'Iron', n=7)
    for i in range(18):
        t = i / 18
        M.cyl((-2.42 + .3 * t, .7 + 6.2 * t, 2.62 - .32 * t), (-1.98 + .3 * t, .7 + 6.2 * t, 2.62 - .32 * t), .02, 'Iron', n=6)
    return M


@prop
def Pier():
    """Dieci metri di pontile, da z=0 verso +z."""
    M = Mesh('Pier')
    for i in range(20):
        M.box((0, .1, .25 + i * .5), (3, .08, .46), 'WoodPale' if i % 3 else 'Wood', .01)
    for x in (-1.4, 1.4):
        M.box((x, 0, 5), (.16, .2, 10), 'WoodDark')
        for z in (.4, 3.4, 6.4, 9.4):
            M.cyl((x * 1.05, -1.2, z), (x * 1.05, .95, z), .1, 'WoodDark', n=9)
        M.tube([(x * 1.05, .85 - .14 * abs(m.sin(i * m.pi / 6)), .4 + i * .5) for i in range(19)], .02, 'Cream', 5)
        M.solid((x * 1.08, .6, 5), (.14, 1.4, 10))
    M.solid((0, 0, 5), (3, .28, 10))
    return M


@prop
def FishingBoat():
    """Peschereccio: scafo pieno e svasato, falchetta, cabina bombata, reti e cassette."""
    M = Mesh('FishingBoat')
    g, deck, st = [], [], 22
    for j in range(st + 1):
        t = j / st
        z = -3.5 + 7.2 * t
        w = max(.03, 1.4 * max(0, 1 - max(0, (t - .45) / .55) ** 2.4) ** .75 * (.82 + .18 * min(1, t * 5)))
        up = .92 + .75 * max(0, t - .45) ** 1.7 * 2 + .1 * max(0, .2 - t) * 5
        k = -.5 + .9 * max(0, (t - .7) / .3) ** 2
        p = [(w, up), (w * .97, up * .72), (w * .86, .22), (w * .52, k * .6), (0, k)]
        rk = lambda y: z + .45 * max(0, t - .7) / .3 * y
        g.append([(-x, y, rk(y)) for x, y in p] + [(x, y, rk(y)) for x, y in p[-2::-1]])
        deck.append([(-w * .94, .46, rk(.46)), (0, .5, rk(.46)), (w * .94, .46, rk(.46))])
    M.sheet(g, 'Blue', True); M.sheet(g, 'Blue', True, flip=True); M.sheet(deck, 'WoodPale', True); M.sheet(deck, 'WoodPale', True, flip=True)
    M.add([p for p in g[0]] , [tuple(range(len(g[0]))), tuple(range(len(g[0])))[::-1]], 'Blue', orient=False)
    for k in (0, -1):
        M.tube([r_[k] for r_ in g], .07, 'White', 10); M.tube([(r_[k][0] * 1.0, r_[k][1] - .28, r_[k][2]) for r_ in g[:-1]], .035, 'Red', 8)
    M.tube([g[0][0], (0, g[0][0][1] + .02, g[0][0][2] - .06), g[0][-1]], .07, 'White', 10)
    # cabina con tetto curvo e finestre su tre lati
    M.prism(rounded(-.78, -2.05, .78, -.35, .22, 5), .48, 1.32, 'White'); M.prism(rounded(-.75, -2.02, .75, -.38, .2, 5), 1.32, 1.88, 'Glass'); M.prism(rounded(-.78, -2.05, .78, -.35, .22, 5), 1.88, 2.06, 'White')
    for x, z in ((-.74, -.4), (.74, -.4), (-.74, -2.0), (.74, -2.0), (0, -.36), (-.77, -1.2), (.77, -1.2)):
        M.box((x, 1.6, z), (.09, .6, .09), 'White', .02)
    M.loft([[(x * k, y, -1.2 + (z + 1.2) * k) for x, z in rounded(-.98, -2.3, .98, -.1, .34, 6)] for k, y in ((.96, 2.06), (1, 2.1), (.97, 2.17), (.6, 2.25), (.1, 2.28))], 'Red')
    M.cyl((0, 2.2, -1.5), (0, 4.3, -1.6), .05, 'WoodDark', .035, 12); M.tube([(0, 4.15, -1.6), (0, 2.9, 1.0), (0, 1.75, 3.6)], .012, 'Black', 6); M.cyl((0, 2.7, -1.52), (0, 3.7, .7), .035, 'WoodDark', .025, 10); M.ball((0, 4.36, -1.6), .06, 'Bulb', 12, 8)
    for i in range(3):
        M.box((-.52 + i * .52, .62, 1.0), (.44, .26, .56), 'Orange', .03); M.box((-.52 + i * .52, .72, 1.0), (.36, .08, .48), 'Teal', .02)
    for i in range(5):
        M.tube([((.5 - .06 * i) * m.cos(a), .54 + .035 * i, 2.0 + (.36 - .05 * i) * m.sin(a)) for a in np.linspace(0, TAU, 19)], .03, 'FabricGreen', 6)
    for s in (-1, 1):
        for z in (-1.8, .2, 1.8):
            M.tube([(s * 1.42, .62 + .16 * m.cos(a), z + .16 * m.sin(a)) for a in np.linspace(0, TAU, 17)], .055, 'Black', 8)
    return M


@prop
def Yacht():
    """Motoryacht: scafo svasato con prua tagliente, tuga vetrata, flybridge."""
    M = Mesh('Yacht')
    g, deck, st = [], [], 26
    for j in range(st + 1):
        t = j / st
        z = -6.4 + 13.4 * t
        w = 1.95 * max(0, 1 - max(0, (t - .42) / .58) ** 2.3) ** .8 * (.93 + .07 * min(1, t / .2))
        y1 = 1.28 + .75 * t ** 2.2
        keel = -.55 + 1.5 * max(0, (t - .62) / .38) ** 2.2
        w = max(w, .02)
        p = [(w * 1.0, y1), (w * .97, y1 - .3), (w * .86, .45), (w * .66, -.05), (w * .3, keel * .7 - .1), (0, keel)]
        rake = lambda y: z + .9 * max(0, t - .7) / .3 * (y / 1.8)
        g.append([(-x, y, rake(y)) for x, y in p] + [(x, y, rake(y)) for x, y in p[-2::-1]])
        deck.append([(-w * .97, y1 - .12, rake(y1)), (0, y1 - .06, rake(y1)), (w * .97, y1 - .12, rake(y1))])
    M.sheet(g, 'White', True); M.sheet(g, 'White', True, flip=True)
    M.sheet(deck, 'WoodPale', True, flip=True); M.sheet(deck, 'WoodPale', True)
    for k in (0, -1):
        M.tube([r_[k] for r_ in g], .055, 'Chrome', 8)
        M.tube([(r_[k][0] * .985, r_[k][1] - .34, r_[k][2]) for r_ in g[:-1]], .045, 'Navy1' if False else 'Blue', 7)
        M.tube([(r_[k][0] * .95, r_[k][1] + .5, r_[k][2]) for r_ in g[9:]], .024, 'Chrome', 7)
        for r_ in g[9::3]:
            M.cyl(r_[k], (r_[k][0] * .95, r_[k][1] + .5, r_[k][2]), .02, 'Chrome', n=7)
    M.loft([[(x, y, -6.4) for x, y, _ in g[0]], [(x * .96, y, -6.55) for x, y, _ in g[0]]], 'White', False)
    M.box((0, .25, -6.95), (3.2, .12, .95), 'WoodPale', .05); M.text('LA FORTUNA', (0, .82, -6.58), .36, 'Gold', .02)

    def cabin(rows, mat):
        M.loft([superflat(*q) for q in rows], mat)

    def superflat(hw, z0, z1, y, e=.3):
        """Sezione orizzontale arrotondata."""
        f = lambda c: m.copysign(abs(c) ** e, c)
        return [(hw * f(m.cos(i * TAU / 40)), y, (z0 + z1) / 2 + (z1 - z0) / 2 * f(m.sin(i * TAU / 40))) for i in range(40)]
    cabin([(1.5, -3.4, 3.3, 1.2), (1.48, -3.4, 3.0, 1.75)], 'White'); cabin([(1.47, -3.35, 2.95, 1.75), (1.32, -3.2, 1.7, 2.55)], 'Glass'); cabin([(1.5, -4.6, 1.9, 2.55), (1.52, -4.7, 1.8, 2.62), (1.48, -4.6, 1.7, 2.72)], 'White')
    for s in (-1, 1):
        for z in (-3.1, -1.3, .5):
            M.box((s * 1.41, 2.15, z), (.09, .84, .12), 'White', .03, tilt=(0, s * 10))
        M.cyl((s * 1.3, 1.3, -4.5), (s * 1.3, 2.6, -4.5), .05, 'Chrome', n=10)
    # flybridge: parabrezza, divano, roll-bar col radar
    cabin([(1.3, -3.9, 1.1, 2.7), (1.3, -3.9, 1.15, 3.05), (1.24, -3.84, 1.05, 3.05)], 'White'); cabin([(1.16, -3.7, .95, 2.72), (1.16, -3.7, .95, 3.06)], 'WoodPale')
    cabin([(1.2, .4, 1.1, 3.04), (1.05, .2, .8, 3.5)], 'Glass'); M.box((0, 3.05, -3.3), (2.0, .4, .7), 'Red', .14); M.box((0, 3.35, -3.6), (2.0, .5, .2), 'Red', .09); M.box((.4, 3.2, .1), (.6, .5, .3), 'White', .08)
    M.tube([(-1.25, 2.9, -2.6), (-1.15, 3.9, -3.0), (-.8, 4.25, -3.15), (.8, 4.25, -3.15), (1.15, 3.9, -3.0), (1.25, 2.9, -2.6)], .085, 'White', 12)
    M.lathe((0, 4.32, -3.15), [(.3, 0), (.32, .08), (.28, .2), (.05, .26)], 'White', 24); M.cyl((.55, 4.3, -3.15), (.55, 5.3, -3.3), .018, 'Chrome', n=7)
    for i in range(2):
        M.box((-.5 + i, 1.34 + .2, 4.0), (.85, .16, 1.8), 'White', .07); M.box((-.5 + i, 1.68, 3.1), (.8, .5, .14), 'White', .06, tilt=(-28, 0))
    for s in (-1, 1):
        for z in (-3.6, -.6, 2.2):
            M.lathe((s * 2.06, .35, z), [(.02, 0), (.14, .08), (.15, .5), (.05, .62)], 'White', 14)
    return M


@prop
def Lighthouse():
    M = Mesh('Lighthouse')
    M.ball((0, -.4, 0), (9, 1.6, 7), 'Rock', 26, 12, .14, 3)
    M.ball((0, .1, 0), (6.6, 1.3, 5), 'Grass', 24, 10, .08, 5)
    for i in range(5):
        y = 1 + i * 2.5
        a, b = 1.9 - i * .19, 1.9 - (i + 1) * .19
        M.cyl((0, y, 0), (0, y + 2.5, 0), a, 'White' if i % 2 else 'Red', b, 28)
    M.cyl((0, 13.5, 0), (0, 13.75, 0), 1.5, 'Iron', n=28)
    M.cyl((0, 13.7, 0), (0, 15.2, 0), .75, 'Bulb', n=18)
    for i in range(12):
        a = i * TAU / 12
        M.cyl((1.4 * m.cos(a), 13.7, 1.4 * m.sin(a)), (1.4 * m.cos(a), 14.6, 1.4 * m.sin(a)), .03, 'Iron', n=5)
    M.tube([(1.4 * m.cos(i * TAU / 24), 14.6, 1.4 * m.sin(i * TAU / 24)) for i in range(25)], .035, 'Iron', 5)
    M.lathe((0, 15.2, 0), [(1.0, 0), (.6, .6), (.08, 1.1), (.05, 1.6)], 'Red', 20)
    M.box((3.4, 1.9, .5), (2.4, 1.9, 2), 'Wall9', .03)
    M.prism([(-1.2, 0), (1.2, 0), (0, 1)], -.2, 2.4, 'RoofTile', 'z') if False else M.box((3.4, 2.95, .5), (2.8, .25, 2.4), 'RoofTile', .05)
    return M


@prop
def FerrisWheel():
    """Cavalletto della ruota: la parte ferma. Raggi e cabine girano nel gioco."""
    M = Mesh('FerrisWheel')
    c = 14.2
    for z in (-1, 1):
        for s in (-1, 1):
            M.loft([[(s * 5.2 * (1 - t) + .26 * (1 - .4 * t) * m.cos(a), t * c, z * (3.0 - 1.35 * t) + .26 * (1 - .4 * t) * m.sin(a)) for a in [k * TAU / 14 for k in range(14)]] for t in (0, .5, 1)], 'Blue')
            M.lathe((s * 5.2, 0, z * 3.0), [(.6, 0), (.6, .22), (.4, .34)], 'StoneDark', 18); M.solid((s * 4.9, 1.2, z * 2.9), (1.1, 2.4, .9))
        M.cyl((-2.6, c / 2, z * 2.32), (2.6, c / 2, z * 2.32), .14, 'Blue', n=12)
    M.cyl((0, c, -2.1), (0, c, 2.1), .3, 'Gold', n=26)
    for z in (-2.15, 2.15):
        M.lathe((0, c, z), [(0.01, 0), (.01, .01)], 'Gold', 8) if False else M.ball((0, c, z), (.5, .5, .16), 'Gold', 24, 12)
    # pedana con gradini, cancelletto e biglietteria
    M.prism(rounded(-3.4, -2.2, 3.4, 2.2, .6, 6), 0, .34, 'WoodPale'); M.box((0, .085, -2.42), (2.5, .17, .56), 'WoodDark', .03); M.box((0, .185, -2.42), (2.56, .04, .6), 'Wood', .015); M.prism(rounded(-3.46, -2.26, 3.46, 2.26, .6, 6), 0, .1, 'WoodDark')
    for s in (-1, 1):
        M.tube([(s * 1.3, .34, -2.1), (s * 1.3, 1.3, -2.1), (s * 3.3, 1.3, -2.1), (s * 3.3, .34, -2.1)], .04, 'Gold', 10); M.tube([(s * 1.3, .85, -2.1), (s * 3.3, .85, -2.1)], .025, 'Gold', 8)
    # ingombro pieno: si entra solo dal cancelletto davanti
    M.solid((0, 1.6, .25), (7.6, 3.2, 2.6)); M.solid((0, .8, .5), (7.0, 1.6, 4.0))
    for s in (-1, 1):
        M.solid((s * 2.35, .8, -2.1), (2.1, 1.6, .2))
    return M


@prop
def FerrisRim():
    """Ruota: due cerchi, raggi tesi, traverse e lampadine. Perno al centro, gira attorno a z."""
    M = Mesh('FerrisRim')
    R = 11
    circle = lambda r, z, w, c, n=72: M.tube([(r * m.cos(a), r * m.sin(a), z) for a in np.linspace(0, TAU, n + 1)], w, c, 9)
    for z in (-1.3, 1.3):
        circle(R, z, .11, 'White'); circle(R * .7, z, .07, 'White', 54); circle(1.0, z, .12, 'Gold', 26)
        for i in range(12):
            a = i * TAU / 12
            for k in (-1, 1):
                M.cyl((1.0 * m.cos(a + k * .5), m.sin(a + k * .5), z), (R * m.cos(a), R * m.sin(a), z), .035, 'White', n=7)
            for j in range(4):
                b = a + j * TAU / 48
                M.ball((R * m.cos(b), R * m.sin(b), z * 1.09), .11, ['NeonPink', 'NeonCyan', 'NeonGold', 'Bulb'][(i + j) % 4], 10, 7)
    for i in range(12):
        a = i * TAU / 12
        M.cyl((R * m.cos(a), R * m.sin(a), -1.3), (R * m.cos(a), R * m.sin(a), 1.3), .06, 'Steel', n=10)
        b = a + TAU / 24
        M.cyl((R * m.cos(b), R * m.sin(b), -1.3), (R * m.cos(b), R * m.sin(b), 1.3), .04, 'White', n=8)
    return M


@prop
def FerrisCabin():
    """Cabina appesa: perno in alto a (0,0,0), tetto a ombrello, panche imbottite."""
    M = Mesh('FerrisCabin')
    M.lathe((0, -2.5, 0), [(.45, 0), (.8, .1), (.95, .32), (1.0, .85), (1.04, .9), (.99, .93), (.93, .86), (.88, .36), (.02, .3)], 'CarA', 30)
    M.lathe((0, -.62, 0), [(1.2, 0), (1.22, .04), (.8, .3), (.2, .46), (.06, .56), (.06, .64)], 'CarA', 30); M.lathe((0, -.66, 0), [(1.17, 0), (1.19, .03), (1.17, .05)], 'Gold', 30)
    for i in range(4):
        a = m.pi / 4 + i * m.pi / 2
        M.cyl((.97 * m.cos(a), -1.62, .97 * m.sin(a)), (.97 * m.cos(a), -.6, .97 * m.sin(a)), .035, 'White', n=10)
    M.soft((0, -2.02, .52), (1.3, .16, .5), 'FabricCream', .4); M.soft((0, -2.02, -.52), (1.3, .16, .5), 'FabricCream', .4)
    return M


@prop
def Sunbed():
    """Lettino da spiaggia: telaio in legno, materasso a righe, schienale alzato verso -z, poggiatesta."""
    M = Mesh('Sunbed')
    a = m.radians(38)
    back = lambda d, h: (.36 + d * m.sin(a) + h * m.cos(a), -.3 - d * m.cos(a) + h * m.sin(a))
    for s in (-1, 1):
        M.box((s * .33, .3, .33), (.05, .07, 1.36), 'WoodPale', .015)
        p, q = back(0, -.05), back(.86, -.05)
        M.cyl((s * .33, p[0], p[1]), (s * .33, q[0], q[1]), .032, 'WoodPale', n=10)
        for z in (-.24, .9):
            M.cyl((s * .33, 0, z), (s * .33, .3, z), .034, 'WoodPale', n=10)
        M.cyl((s * .33, .06, -.75), (s * .33, back(.62, -.05)[0], back(.62, -.05)[1]), .02, 'Steel', n=8)
        M.lathe((s * .33, 0, .9), [(.0, 0)] * 2, 'Black', 4) if False else None
    for i in range(7):
        z0 = -.3 + i * .19
        M.box((0, .37, z0 + .095), (.62, .09, .192), 'White' if i % 2 else 'Teal', .025)
    for i in range(5):
        c = back(.09 + i * .18, .0)
        M.box((0, c[0], c[1]), (.62, .09, .19), 'White' if i % 2 == 0 else 'Teal', .025, tilt=(38, 0))
    c = back(.76, .09)
    M.soft((0, c[0], c[1]), (.21, .06, .12), 'Teal')
    M.solid((0, .25, .1), (.72, .5, 1.9))
    return M


@prop
def BellTower():
    """Campanile di Collefiore."""
    M = Mesh('BellTower')
    M.box((0, 7, 0), (3.8, 14, 3.8), 'BrickPale', .04)
    for y in (4.5, 9.4, 13.9):
        M.box((0, y, 0), (4.2, .3, 4.2), 'Stone', .05)
    for x in (-1.6, 1.6):
        for z in (-1.6, 1.6):
            M.box((x, 15.6, z), (.6, 3.4, .6), 'BrickPale', .03)
    M.box((0, 17.4, 0), (4.3, .35, 4.3), 'Stone', .05)
    M.lathe((0, 15, 0), [(.75, 0), (.7, .15), (.5, .9), (.25, 1.2), (.05, 1.3)], 'Gold', 22)
    M.cyl((0, 16.3, 0), (0, 17.2, 0), .06, 'Iron', n=6)
    M.lathe((0, 17.5, 0), [(2.9, 0), (1.6, 2.2), (.1, 4.4)], 'RoofTile', 4)
    M.ball((0, 22.1, 0), .22, 'Gold')
    M.cyl((0, 11.6, -1.9), (0, 11.6, -2.0), 1.05, 'White', n=32)
    for a, L, r in ((60, .55, .05), (-30, .85, .035)):
        M.cyl((0, 11.6, -2.03), (L * m.sin(m.radians(a)), 11.6 + L * m.cos(m.radians(a)), -2.03), r, 'Black', n=6)
    M.prism(arch(0, 0, 1.3, 2.6, 8), -1.98, -1.8, 'WoodDark', 'z')
    M.solid((0, 7, 0), (3.8, 14, 3.8))
    return M


@prop
def NoteBuoy():
    M = Mesh('NoteBuoy')
    M.lathe((0, -.3, 0), [(.5, 0), (.6, .3), (.5, .55), (.12, 1.3), (.1, 1.5)], 'Red', 16)
    M.ball((0, 1.35, 0), .14, 'Bulb', 9, 7)
    return M


# ---------------------------------------------------------------- 0.8: ponte, galleria, interni
# raccordi delle ringhiere sull'acqua: (punti x, z, quota; cordolo; paletto all'inizio; paletto alla fine)
RAIL_JOINS = (
    (((74.60, 46.49, 2.45), (74.52, 47.5, 2.6), (74.62, 48.5, 2.74)), True, True, False),   # fino dentro la roccia della galleria
    (((70.01, 15.13, .14), (70.40, 15.98, .14)), True, True, False),      # argine e ponte, lato sud
    (((72.40, 28.02, .14), (72.25, 28.94, .17)), True, False, False),     # argine e ponte, lato nord
    (((75.19, -7.28, .14), (74.62, -6.56, .2)), False, True, False),      # pontile di Borgo Grotta
    (((74.62, -3.44, .2), (72.98, -3.96, .14)), False, False, False),
    (((131.22, 9.04, .14), (131.28, 8.56, .2)), False, True, False),      # pontile del porto
    (((131.28, 5.44, .2), (131.88, 5.11, .14)), False, False, False),
    (((127.62, 47.5, .14), (127.73, 46.51, .14)), True, False, False),    # sotto il muro di Riva
)


@prop
def Raccordi():
    """Tratti di ringhiera che chiudono l'argine contro roccia, ponte e pontili. Coordinate del mondo."""
    M = Mesh('Raccordi')
    for pts, kerb, first, last in RAIL_JOINS:
        for k, ((x0, z0, y0), (x1, z1, y1)) in enumerate(zip(pts, pts[1:])):
            L = m.hypot(x1 - x0, z1 - z0); nx, nz = -(z1 - z0) / L * .3, (x1 - x0) / L * .3
            if kerb:
                M.add([(x + s * nx, y + t, z + s * nz) for x, z, y in ((x0, z0, y0), (x1, z1, y1)) for s in (-1, 1) for t in (-.25, .07)], [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)], 'StoneDark')
            if k or first:
                M.cyl((x0, y0, z0), (x0, y0 + 1, z0), .04, 'Iron', n=8); M.ball((x0, y0 + 1.03, z0), .065, 'Iron', 8, 6)
            for h in (.5, .94):
                M.cyl((x0, y0 + h, z0), (x1, y1 + h, z1), .028, 'Iron', n=7)
            with M.at((x0 + x1) / 2, 0, (z0 + z1) / 2, m.degrees(m.atan2(x1 - x0, z1 - z0))):
                M.solid((0, (y0 + y1) / 2 + 1, 0), (.24, 3, L + .1))
    # spalla di pietra dove l'argine di Borgo Grotta muore contro la collina: chiude lo spigolo aperto fra muro, roccia e ringhiera
    M.box((74.95, 1.3, 47.95), (1.36, 5.7, 1.9), 'Stone', .05); M.box((74.95, 4.2, 47.95), (1.56, .16, 2.1), 'StoneDark', .04); M.ball((74.95, 4.47, 47.95), .24, 'Stone', 18, 12); M.cyl((74.95, 4.2, 47.95), (74.95, 4.32, 47.95), .2, 'StoneDark', n=18)
    for y in (2.75, 3.45):
        M.box((74.95, y, 47.95), (1.4, .03, 1.94), 'StoneDark', .008)
    M.solid((74.95, 1.5, 47.95), (1.36, 5.6, 1.9))
    return M


def scala_retro(name, d, drop, n, seed, tread=.29):
    """Scala di pietra grezza dalla porta sul retro al prato. Origine della casa, solo da vedere: nessun ingombro."""
    M = Mesh(name); r = random.Random(seed); rise = drop / n
    with M.at(0, 0, d, 180):
        # pianerottolo di due lastroni, poi blocchi uno per gradino: affondano nel terreno, che e' in pendenza
        for s in (-1, 1):
            M.box((s * .47, .13 - (drop + .6) / 2, -.46), (.93, drop + .6, .92), 'Stone' if s < 0 else 'StoneDark', .035)
        M.box((0, .135, -.47), (1.98, .09, 1.0), 'Stone', .03)
        for i in range(1, n):
            y = .18 - i * rise; z = -.97 - (i - .5) * tread; w = 1.9 + .07 * i + r.uniform(-.04, .04); a = r.uniform(-.28, .28)
            for x0, x1 in ((-w / 2, a - .008), (a + .008, w / 2)):
                M.box(((x0 + x1) / 2, y - .5 + r.uniform(-.008, .008), z), (x1 - x0, 1.0, tread + .05 + r.uniform(0, .03)), r.choice(('Stone', 'StoneDark', 'Stone')), .035)
    return M


@prop
def ScalaRetroA():
    return scala_retro('ScalaRetroA', 11, 1.34, 6, 3)


@prop
def ScalaRetroB():
    return scala_retro('ScalaRetroB', 10, 1.1, 5, 8, .24)


ARCO = 6.25                     # distanza dell'arco dalla mezzeria: appena fuori dalla ringhiera, attaccato al bordo


@prop
def Bridge():
    """Ponte ad arco che sale verso Riva: x 70-140.3, asse z=22. Coordinate del mondo."""
    M = Mesh('Bridge')
    h = terrain.deck
    xs = list(np.linspace(70, terrain.QUAY, 72))
    M.skin = True
    M.sheet([[(x, h(x), 22 - 4.6) for x in xs], [(x, h(x), 22 + 4.6) for x in xs]], 'Asphalt', True)
    M.skin = False
    under = [q for q in xs if q > 74]
    M.sheet([[(x, h(x) - .55, 22 - 6.1) for x in under], [(x, h(x) - .55, 22 + 6.1) for x in under]], 'StoneDark', True, flip=True)
    for s in (-1, 1):
        # trave rossa a filo dell'impalcato: l'arco e i pendini ci arrivano sopra, niente pali a mezz'aria
        q = [(74 + 54 * i / 40) for i in range(41)]; c = 22 + s * ARCO
        M.loft([[(x, h(x) + y, c + z) for y, z in ((-.46, -.17), (.26, -.17), (.26, .17), (-.46, .17))] for x in q], 'Red')
        a, b = sorted((22 + s * 4.5, 22 + s * 6.1))
        M.skin = True
        M.sheet([[(x, h(x) + .14, a) for x in xs], [(x, h(x) + .14, b) for x in xs]], 'Paving', True)
        for z, y0, y1 in ((22 + s * 4.5, 0, .14), (22 + s * 6.1, -.55, .14)):
            g = [[(x, h(x) + y0, z) for x in xs], [(x, h(x) + y1, z) for x in xs]]
            M.sheet(g, 'Curb', True); M.sheet(g, 'Curb', True, flip=True)
        M.skin = False
        z = 22 + s * 5.95
        first = 72.4 if s > 0 else 70.4   # il primo paletto e' quello a cui si attacca l'argine: niente corrimano che sporge
        for x in np.arange(first, 140.2, 2):
            M.box((x, h(x) + .66, z), (.12, 1.05, .12), 'Stone', .02)
        for y, r in ((1.18, .07), (.75, .03), (.45, .03)):
            M.tube([(x, h(x) + y, z) for x in [first] + [q for q in xs[::2] if q > first + .3]] + [(xs[-1], h(xs[-1]) + y, z)], r, 'Iron' if r < .05 else 'Stone', 8)
        # arco d'acciaio sopra l'impalcato: doppio corrente e pendini
        for up, w in ((8.4, .24), (6.9, .13)):
            M.tube([(74 + 54 * i / 28, h(74 + 54 * i / 28) + up * m.sin(m.pi * i / 28), 22 + s * ARCO) for i in range(29)], w, 'Red', 12)
        for i in range(2, 27):
            x = 74 + 54 * i / 28
            y = m.sin(m.pi * i / 28)
            M.cyl((x, h(x) + 6.9 * y, 22 + s * ARCO), (x + 27 / 28 * (1 if i % 2 else -1), h(x) + 8.4 * m.sin(m.pi * (i + (.5 if i % 2 else -.5)) / 28), 22 + s * ARCO), .05, 'Red', n=7)
            if i % 2 == 0:
                M.cyl((x, h(x) + .2, 22 + s * ARCO), (x, h(x) + 6.9 * y, 22 + s * ARCO), .05, 'Red', n=8)
        for x in np.arange(72, 140, 4):
            c, l = (73.163, 1.725) if s > 0 and x == 72 else (x, 4.05)
            M.solid((c, h(x) + .7, z), (l, 1.6, .3))
    for i in (7, 10, 14, 18, 21):
        x = 74 + 54 * i / 28
        y = h(x) + 8.4 * m.sin(m.pi * i / 28)
        M.cyl((x, y, 22 - ARCO), (x, y, 22 + ARCO), .12, 'Red', n=12)
    for x in (86, 114):
        M.box((x, h(x) / 2 - 1.5, 22), (2.4, h(x) + 2.4, 10.6), 'Stone', .3); M.box((x, h(x) - .8, 22), (3.2, .5, 12), 'StoneDark', .12); M.box((x, -1.4, 22), (3.6, .9, 12.4), 'StoneDark', .3)
    # pilastri ad arco sulla banchina: sotto si passeggia
    for z in (17.2, 26.8):
        M.box((131.2, 2, z), (1.2, 5, 1.2), 'Stone', .12); M.solid((131.2, 2, z), (1.2, 5, 1.2))
    M.box((131.2, h(131.2) - .85, 22), (1.5, .6, 11.6), 'StoneDark', .1)
    for i in range(34):
        x = 72 + i * 2
        a, b = x - .55, x + .55
        M.add([(a, h(a) + .012, 21.93), (b, h(b) + .012, 21.93), (b, h(b) + .012, 22.07), (a, h(a) + .012, 22.07)], [(0, 1, 2, 3)], 'Line', orient=False)
    return M


def paste(M, o, at=(0, 0, 0), yaw=0, s=1.):
    """Copia un altro modello dentro questo."""
    with M.at(*at, yaw, s):
        for k, name in enumerate(o.slots):
            f = [q for q, g in zip(o.f, o.mat) if g == k]
            if f:
                used = sorted({i for q in f for i in q})
                ix = {i: n for n, i in enumerate(used)}
                M.add([o.v[i] for i in used], [tuple(ix[i] for i in q) for q in f], name, [w for w, g in zip(o.smooth, o.mat) if g == k], orient=False)


CAVE = (101, 5.0, 4.6)          # asse, mezza larghezza, altezza dell'arco sull'acqua


def mountain(M, top, f):
    """Tutto lo sperone in un volume unico: cenge morbide, rientranze, grotta e galleria scavate nella stessa roccia."""
    cx, hw, hh = CAVE
    SW, SE = (sorted(q, key=lambda p: p[1]) for q in (terrain.SHORE_W, terrain.SHORE_E)); SW, SE = list(zip(*SW)), list(zip(*SE))
    n3 = lambda x, y, z: noise.noise(Vector((x, y, z)))
    fade = lambda x: min(1, max(0, min(x - 74.3, 127.6 - x)) / 9) ** .7
    soft_ = lambda e0, e1, v: (lambda q: q * q * (3 - 2 * q))(min(1, max(0, (v - e0) / (e1 - e0))))

    def height_(x, z):
        if z >= 47.4:
            return top(x, z)
        # ai due lati la scogliera scende in acqua prima della passeggiata: niente roccia sopra il lastricato
        near = soft_(0, 4, 47.4 - z); w0 = soft_(.9, 12 + 2 * n3(z * .2, 5, 5), min(x - float(np.interp(z, SW[1], SW[0])), float(np.interp(z, SE[1], SE[0])) - x)); keep = 1 - near * (1 - w0)
        s = z - (47.4 - 10.6 * fade(x) + 2.6 * n3(x * .075, 3, 1) * fade(x) + .9 * n3(x * .28, 7, 2) * fade(x))
        if s < 0:
            return -3.2
        # quattro salti: posizione e altezza cambiano lungo la costa, a tratti si fondono in una parete sola
        lim = top(x, 47.4); y = -3.2
        for k, (at, w, h) in enumerate(((0, 1.0, 5.0), (2.5, 1.2, 3.9), (5.4, 1.4, 4.7), (8.0, 1.8, 4.4))):
            at = at + 1.7 * n3(x * .09, k * 5.3, 4) + .5 * n3(x * .4, k * 2.1, 8)
            y += h * (1 + .35 * n3(x * .12, k * 3.7, 6)) * soft_(at, at + w, s) + .06 * max(0, s - at - w)
        # mai piu' alta del prato che ha dietro: altrimenti ai lati, dove la collina e' bassa, resta in piedi una lama di roccia
        return -3.2 + (min(y, lim) + 3.2) * keep
    xs = list(np.arange(74.3, 127.61, .533))
    zs = list(np.arange(34.6, 50, .36)) + list(np.arange(50.2, 108.1, .9))
    nx, nz = len(xs), len(zs)
    S_ = Mesh('grezzo')
    v = [(x, height_(x, z), z) for z in zs for x in xs] + [(x, -3.6, z) for z in zs for x in xs]
    o = nx * nz
    fs = []
    for j in range(nz - 1):
        for i in range(nx - 1):
            a, b, c, d = j * nx + i, j * nx + i + 1, (j + 1) * nx + i + 1, (j + 1) * nx + i
            fs += [(a, b, c, d), (o + d, o + c, o + b, o + a)]
    for i in range(nx - 1):
        fs += [(o + i, o + i + 1, i + 1, i), ((nz - 1) * nx + i, (nz - 1) * nx + i + 1, o + (nz - 1) * nx + i + 1, o + (nz - 1) * nx + i)]
    for j in range(nz - 1):
        fs += [(j * nx, (j + 1) * nx, o + (j + 1) * nx, o + j * nx), (o + j * nx + nx - 1, o + (j + 1) * nx + nx - 1, (j + 1) * nx + nx - 1, j * nx + nx - 1)]
    S_.add(v, fs, 'Rock', True)

    def raw(q):
        me = bpy.data.meshes.new('t')
        me.from_pydata([(-p[0], -p[2], p[1]) for p in q.v], [], q.f)
        ob = bpy.data.objects.new('t', me)
        bpy.context.scene.collection.objects.link(ob)
        return ob
    body = raw(S_)
    # grotta: bocca larga e irregolare che si stringe verso il fondo
    C_ = Mesh('grotta')
    rings = []
    for z in np.arange(31, 58.1, 1.5):
        k = 1 - .12 * max(0, z - 40) / 17 + .16 * max(0, 40 - z) / 6
        if z > 56:
            k *= .7
        rings.append([(cx + .8 * m.sin(z * .28) + k * (hw + .5 * n3(m.cos(a) * 2, m.sin(a) * 2, z * .2)) * m.cos(a), -1.9 + k * (hh + .4 + .6 * n3(m.cos(a) * 2 + 5, m.sin(a) * 2, z * .2)) * m.sin(a) if m.sin(a) > 0 else -1.9 + 1.2 * m.sin(a), z) for a in np.linspace(0, TAU, 28, endpoint=False)])
    C_.loft(rings, 'Rock')
    # galleria e facce dei portali
    T_ = Mesh('galleria')
    prof = [(66 + 6.15 * m.cos(a), 2.1 + 4.55 * m.sin(a)) for a in np.linspace(0, m.pi, 15)]
    prof = [(72.15, -.5)] + prof + [(59.85, -.5)]
    T_.loft([[(x, y + f(min(124, max(78, x))), z) for z, y in prof] for x in np.linspace(70, 132, 12)], 'Rock')
    P_ = []
    for x0, x1, o_ in ((70, 76.6, 74.05), (125.3, 132, 127.9)):
        # la roccia arriva fino ai conci: si toglie solo lo spazio dell'arco
        B_ = Mesh('portale')
        pr = [(66 + 6.5 * m.cos(a), 2.1 + 4.9 * m.sin(a)) for a in np.linspace(0, m.pi, 15)]
        B_.loft([[(x, y + f(o_), z) for z, y in [(72.5, -.6)] + pr + [(59.5, -.6)]] for x in (x0, x1)], 'Rock')
        P_.append(B_)
    cut = []
    for q in [C_, T_] + P_:
        k = raw(q)
        cut.append(k)
        md = body.modifiers.new('b', 'BOOLEAN')
        md.operation, md.object, md.solver = 'DIFFERENCE', k, 'EXACT'
    a = body.modifiers.new('v', 'REMESH')
    a.mode, a.voxel_size = 'VOXEL', .36
    b = body.modifiers.new('s', 'SMOOTH')
    b.factor, b.iterations = .5, 3
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(body.evaluated_get(dg))
    for k in cut:
        bpy.data.objects.remove(k)
    # rughe della roccia lungo la normale: grandi, medie, piccole; ferme sui bordi e attorno ai portali
    # le normali si leggono tutte prima: spostando i punti uno a uno verrebbero ricalcolate ogni volta
    C0, N0 = [np.empty(len(me.vertices) * 3, 'f') for _ in range(2)]
    me.vertices.foreach_get('co', C0); me.vertices.foreach_get('normal', N0)
    C0, N0 = C0.reshape(-1, 3), N0.reshape(-1, 3)
    for i, (bx, by, bz) in enumerate(C0.tolist()):
        x, y, z = -bx, bz, -by
        w = 1.1 * n3(x * .16, y * .2, z * .16) + .5 * n3(x * .42, y * .62, z * .42) + .16 * n3(x * 1.2, y * 1.7, z * 1.2)
        side = min(x - 74.3, 127.6 - x)
        # al bordo la roccia rientra sotto il mantello della bocca, poi le rughe crescono piano: di colpo farebbero uno scalino
        k = soft_(1.2, 6.5, side); w = w * k - abs(w) * .5 * (1 - k)
        if m.hypot((z - 66) / 8.2, (y - 5.5) / 7) < 1:
            w *= .1
        C0[i] += N0[i] * w * .8
    me.vertices.foreach_set('co', C0.ravel())
    me.update()
    red = bpy.data.objects.new('r', me)
    bpy.context.scene.collection.objects.link(red)
    c = red.modifiers.new('d', 'DECIMATE')
    dg = bpy.context.evaluated_depsgraph_get()
    c.ratio = min(1, 48000 / max(1, len(me.polygons) * 2))
    dg.update()
    fin = bpy.data.meshes.new_from_object(red.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    V = [(-q.co.x, q.co.z, -q.co.y) for q in fin.vertices]
    group = {'Rock': [], 'RockDark': [], 'Alpine': []}
    ledge = []
    fin.calc_loop_triangles(); tris = [tuple(q.vertices) for q in fin.loop_triangles]
    def meadow(p, u):
        x, y, z = p
        if 40.5 < z < 60 and abs(x - cx) < hw + 1.5 and y < 4:
            return -1
        return min(u - .63 - .16 * n3(x * .09, z * .09, 7) - .08 * n3(x * .4, z * .4, 3), (y - 2.4) / 6, (m.hypot((z - 66) / 9, (y - 5) / 7.5) - 1) if min(x - 74.3, 127.6 - x) < 6 else 1)
    F_ = dict(g=[meadow(p, u) for p, u in zip(V, upward(V, tris, 2))])
    tris = contour(V, tris, F_, 'g', 0)   # bordo dell'erba lungo una linea continua
    for q in tris:
        c = np.mean([V[i] for i in q], 0)
        if c[1] < -2.9:
            continue
        inside = c[2] > 40.5 and abs(c[0] - cx) < hw + 1.5 and c[1] < 4 and c[2] < 60
        group['Alpine' if sum(F_['g'][i] for i in q) > 0 else 'RockDark' if c[1] < -1.45 or inside else 'Rock'].append(q)
    # il prato resta solo dove forma un ripiano vero; le schegge tornano roccia
    link = {}
    for k, F in enumerate(group['Alpine']):
        for i in F:
            link.setdefault(i, []).append(k)
    seen, keep_ = set(), []
    for k in range(len(group['Alpine'])):
        if k in seen:
            continue
        todo, isle = [k], []
        seen.add(k)
        while todo:
            j = todo.pop(); isle.append(j)
            for i in group['Alpine'][j]:
                for h in link[i]:
                    if h not in seen:
                        seen.add(h); todo.append(h)
        T3 = [np.array([V[i] for i in group['Alpine'][j][:3]]) for j in isle]
        if sum(np.linalg.norm(np.cross(q[1] - q[0], q[2] - q[0])) / 2 for q in T3) > 5:
            keep_ += isle
            ledge += [tuple(q.mean(0)) for q in T3 if q.mean(0)[2] < 47 and np.linalg.norm(np.cross(q[1] - q[0], q[2] - q[0])) > .12]
    ks = set(keep_)
    group['Rock'] += [F for k, F in enumerate(group['Alpine']) if k not in ks]
    group['Alpine'] = [group['Alpine'][k] for k in keep_]
    # un solo mantello: erba e roccia condividono i vertici, la trama gira attorno agli spigoli senza cuciture
    flat = lambda p, mt: (p[0], p[2]) if mt == 'Alpine' else ((p[0] - p[2]) if p[0] < cx else (p[0] + p[2] - 90), p[1])
    F = [(q, mt) for mt in group for q in group[mt]]; used = sorted({i for q, _ in F for i in q}); ix = {i: k for k, i in enumerate(used)}; first = len(M.mat)
    M.add([V[i] for i in used], [tuple(ix[i] for i in q) for q, _ in F], 'Rock', True, orient=False, uvs=[[flat(V[i], mt) for i in q] for q, mt in F])
    for k, (_, mt) in enumerate(F):
        M.mat[first + k] = M.slot(mt)
    bpy.data.objects.remove(body); bpy.data.objects.remove(red)
    return ledge


def prato_vero(M, pick, count, seed, gap, up=.8):
    """Punti sull'erba di un modello gia' fatto, distanziati: si guarda dall'alto e si tiene solo prato abbastanza piano."""
    from mathutils.bvhtree import BVHTree
    r = random.Random(seed); tree = BVHTree.FromPolygons([Vector(q) for q in M.v], [tuple(f) for f in M.f]); out = []
    for _ in range(count * 12):
        x, z = pick(r); hit, nn, k, _ = tree.ray_cast(Vector((x, 120, z)), Vector((0, -1, 0)))
        if hit is None or abs(nn.y) < up or not M.slots[M.mat[k]].startswith(('Alpine', 'Grass', 'Prato')) or any((hit.x - a) ** 2 + (hit.z - c) ** 2 < gap * gap for a, _, c in out):
            continue
        out.append(tuple(hit))
        if len(out) >= count:
            break
    return out


def pieno(M, n=2.6):
    """I blocchi che riempiono la collina seguono il terreno a gradini, sempre sotto l'erba: niente muri invisibili dove il dosso scende."""
    from mathutils.bvhtree import BVHTree
    big = [q for q in M.solids if q[3] > 50]; M.solids[:] = [q for q in M.solids if q[3] <= 50]
    tree = BVHTree.FromPolygons([Vector(q) for q in M.v], [tuple(f) for f in M.hull])
    for x, y, z, a, b, c, _ in big:
        i, k = round(a / n / 2), max(1, round(c / n / 2)); w, d = a / i, c / k; low = y - b / 2
        for j in range(k):
            row = []
            for e in range(i):
                X, Z = x - a / 2 + w * (e + .5), z - c / 2 + d * (j + .5); top = y + b / 2
                for u in np.linspace(-.5, .5, 6):
                    for v in np.linspace(-.5, .5, 6):
                        h = tree.ray_cast(Vector((X + u * w, 120, Z + v * d)), Vector((0, -1, 0)))[0]
                        top = min(top, h.y - .25) if h else top
                row.append(round(top * 2 - .5) / 2 if top < y + b / 2 else top)
            e = 0
            while e < i:   # celle vicine con la stessa quota: un blocco solo
                g = e
                while g + 1 < i and row[g + 1] == row[e]:
                    g += 1
                if row[e] > low + .4:
                    M.solid((x - a / 2 + w * (e + g + 1) / 2, (row[e] + low) / 2, z - c / 2 + d * (j + .5)), (w * (g - e + 1), row[e] - low, d))
                e = g + 1


def bosco(M):
    """Qualche pino a gruppetti e pochi cespugli sul dosso sopra la galleria."""
    r = random.Random(50); kit = [ALL['PineA'](), ALL['PineB']()]
    def pick(q):
        a, c = q.choice(((84, 62), (90, 78), (101, 66), (112, 74), (96, 92), (116, 60), (108, 90), (84, 88))); return a + q.gauss(0, 4), c + q.gauss(0, 4)
    for i, (x, y, z) in enumerate(prato_vero(M, pick, 20, 51, 2.9)):
        paste(M, kit[i % 2], (x, y - .25, z), r.uniform(0, 360), r.uniform(.7, 1.15)); M.solid((x, y + 1.2, z), (.5, 3, .5))
    for i, (x, y, z) in enumerate(prato_vero(M, lambda q: (q.uniform(79, 123), q.uniform(54, 102)), 14, 52, 4)):
        s = r.uniform(.4, .8); M.ball((x, y + s * .2, z), (s * 1.2, s * .8, s * 1.1), ('Leaf0', 'Leaf1', 'Leaf2')[i % 3], 12, 7, .18, i)


def erbetta(cave, first=60):
    """Ciuffi radi sulle montagne attorno, sul dosso della galleria e sopra la grotta: pochi, e divisi a riquadri cosi' da lontano non si disegnano."""
    T_, R_, C_ = ALL['Tunnel'](), ALL['Mountains'](), ALL['Cave'](); far = iter(mountain_spots(4200, 77)); a = m.radians(cave['r']); cell = {}
    def slope_(_):
        x, _, z, _ = next(far); return x, z
    P = prato_vero(T_, lambda q: (q.uniform(76, 126), q.uniform(40, 106)), 420, 61, 1.1, .72)
    P += prato_vero(R_, slope_, 340, 62, 1.6, .6)
    for x, y, z in prato_vero(C_, lambda q: (q.uniform(-13, 13), q.uniform(2, 23)), 150, 63, .65, .5):
        P.append((cave['x'] + x * m.cos(a) + z * m.sin(a), cave['y'] + y, cave['z'] - x * m.sin(a) + z * m.cos(a)))
    r = random.Random(64); out = []
    for x, y, z in P:
        cell.setdefault((int(x // 60), int(z // 60)), []).append((x, y, z))
    for i, (_, q) in enumerate(sorted(cell.items())):
        M = Mesh(f'Meadow{first + i}')
        for x, y, z in q:   # cespo di tre ciuffi alti, ogni tanto un fiore: pochi, ma che si vedano da lontano
            for _ in range(3):
                tuft_(M, x + r.uniform(-.28, .28), y - .06, z + r.uniform(-.28, .28), r, r.uniform(.32, .6), 7, r.choice(('Vine', 'Leaf1', 'VineDark')), 2.3)
            if r.random() < .16:
                c, kind = WILD[r.randrange(6)]; M.cyl((x, y - .05, z), (x, y + .4, z), .008, 'Vine', n=3, caps=False); corolla_(M, x, y + .4, z, c, 1.7, kind, r.random(), True)
        out.append(M)
    return out


def valle(root, first=100, zona=(262, 345, -60, 48), quanti=1150, seme=71):
    """Erba della valle attorno allo skatepark e sulla collina li' accanto: si legge il prato dal modello del terreno, lontano da strada bianca, piazzole e oggetti."""
    import json, bpy
    from types import SimpleNamespace as Box
    L = json.load(open(root / 'Assets/Resources/City/Layout.json', encoding='utf8')); lane = list(zip(L['lane'][::2], L['lane'][1::2]))
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o)
    bpy.ops.import_scene.fbx(filepath=str(root / 'Assets/Resources/City/Models/Country.fbx')); v, f, mats, names = [], [], [], []
    for o in [o for o in bpy.data.objects if o.type == 'MESH']:
        b, w = len(v), o.matrix_world; c = [w @ q.co for q in o.data.vertices]; v += [(-q.x, q.z, -q.y) for q in c]; k = len(names); names += [q.name.split('.')[0] for q in o.data.materials]
        for p in o.data.polygons:
            f.append([b + i for i in p.vertices]); mats.append(k + p.material_index)
    print('VALLE', min(q[0] for q in v), max(q[0] for q in v), sorted(set(names)))
    near = [(i['x'], i['z'], dict(Skatepark=99).get(i['m'], 1.0)) for i in L['items'] if 240 < i['x'] < 360 and not i['m'].startswith('Meadow') and i['m'] != 'Country']
    solid = [(s['x'], s['z'], max(s['sx'], s['sz']) / 2 + .3) for s in L['solids'] if 240 < s['x'] < 360 and max(s['sx'], s['sz']) < 16]
    def pick(q):
        while True:
            x, z = q.uniform(*zona[:2]), q.uniform(*zona[2:])
            if abs(x - 273.6) < 12 and abs(z + 46.4) < 6.2 or any((x - a) ** 2 + (z - b) ** 2 < 2.9 ** 2 for a, b in lane) or any((x - a) ** 2 + (z - b) ** 2 < d * d for a, b, d in near if d < 50) or any((x - a) ** 2 + (z - b) ** 2 < d * d for a, b, d in solid):
                continue
            return x, z
    P = prato_vero(Box(v=v, f=f, mat=mats, slots=names), pick, quanti, seme, 1.15, .72); cell, r, out = {}, random.Random(seme + 1), []
    for x, y, z in P:
        cell.setdefault((int(x // 28), int(z // 36)), []).append((x, y, z))
    for i, (_, q) in enumerate(sorted(cell.items())):
        M = Mesh(f'Meadow{first + i}')
        for x, y, z in q:
            for _ in range(2):
                tuft_(M, x + r.uniform(-.28, .28), y - .05, z + r.uniform(-.28, .28), r, r.uniform(.26, .48), 6, r.choice(('Vine', 'Leaf1', 'VineDark')), 2.1)
            if r.random() < .2:
                c, kind = WILD[r.randrange(6)]; M.cyl((x, y - .05, z), (x, y + .34, z), .008, 'Vine', n=3, caps=False); corolla_(M, x, y + .34, z, c, 1.5, kind, r.random(), True)
        out.append(M)
    return out


def coast(M, top, f, r):
    """Vita sulla costa e arredo della grotta: la roccia la scolpisce mountain."""
    cx, hw, hh = CAVE
    ledge = mountain(M, top, f)
    r.shuffle(ledge)
    done = []
    for c in ledge:
        if len(done) > 46:
            break
        if any(m.dist(c, q) < 2.1 for q in done) or min(c[0] - 74.3, 127.6 - c[0]) < 2:
            continue
        done.append(c)
        w = r.random()
        if w < .5:
            s = r.uniform(.35, .8)
            M.ball((c[0], c[1] + s * .25, c[2]), (s * 1.25, s * .8, s * 1.05), r.choice(['Leaf0', 'Leaf2', 'Leaf1']), 14, 10, .16, len(done))
        elif w < .74 and abs(c[0] - cx) > 6.5 and c[1] < 12:
            paste(M, pine('p', r.uniform(2.8, 5), r.randrange(99)), (c[0], c[1] - .15, c[2] + .3), r.uniform(0, 360))
        else:
            # ciuffo fiorito raccolto e piantato nella roccia
            M.ball((c[0], c[1] + .02, c[2]), (.42, .26, .36), 'Leaf0', 12, 8, .18, len(done))
            for i in range(7):
                a, q = i * 2.4, .3 * (i / 7) ** .5
                M.ball((c[0] + q * m.cos(a), c[1] + .27 - q * .35, c[2] + q * m.sin(a)), (.07, .06, .07), ['Pink', 'Yellow', 'White'][len(done) % 3], 8, 6)
    for i in range(13):
        x, z = r.uniform(78, 124), r.uniform(49.5, 56.5)
        paste(M, pine('p', r.uniform(4.5, 8), r.randrange(99)), (x, top(x, z) - .5, z), r.uniform(0, 360))
    # pontile interno con casse, botti e lanterne; insegna di legno appesa alla roccia
    for i in range(12):
        M.box((cx + 3.2, -.85, 43.4 + i * 1.02), (1.9, .09, .96), 'WoodPale', .02)
        if i % 3 == 0:
            for s in (-1, 1):
                M.cyl((cx + 3.2 + s * .85, -2.4, 43.4 + i * 1.02), (cx + 3.2 + s * .85, -.4, 43.4 + i * 1.02), .08, 'WoodDark', n=10)
    for x, z, s in ((3.6, 51.4, .8), (3.5, 52.4, .7), (3.6, 51.7, .55)):
        y = -.8 + s / 2 + (.8 if s < .6 else 0)
        M.box((cx + x, y, z), (s, s, s), 'WoodPale', .03); M.box((cx + x, y, z), (s * 1.02, s * .12, s * 1.02), 'WoodDark')
    for z in (53.4, 54.2):
        M.lathe((cx + 3.5, -.8, z), [(.28, 0), (.36, .4), (.28, .82), (.01, .83)], 'Wood', 18)
    for x, y, z in ((-2.6, 1.7, 42), (2.6, 1.7, 43.5), (-2.2, 1.6, 48.5), (2.0, 1.6, 50.5), (0, 2.0, 54)):
        M.cyl((cx + x, y + 1.6, z), (cx + x, y, z), .012, 'Black', n=5); M.ball((cx + x, y - .1, z), .13, 'Bulb', 14, 10); M.lathe((cx + x, y - .02, z), [(.17, 0), (.05, .1), (.02, .14)], 'Iron', 14)
    zf = SIGN_Z
    M.box((cx, 4.3, zf), (4.8, .8, .12), 'WoodDark', .05); M.box((cx, 4.3, zf - .07), (4.5, .58, .04), 'Wood', .02); M.text('APPRODO DELLO ZIO', (cx, 4.29, zf - .1), .38, 'NeonGold', .03)
    for s in (-1, 1):
        # mensole di ferro che entrano nella roccia, catene corte: l'insegna pende da qualcosa
        M.cyl((cx + s * 1.9, 5.25, zf - .12), (cx + s * 1.9, 5.25, zf + 9), .075, 'Iron', n=10); M.ball((cx + s * 1.9, 5.25, zf - .14), .085, 'Iron', 12, 8)
        M.cyl((cx + s * 1.9, 4.6, zf), (cx + s * 1.9, 5.25, zf), .022, 'Iron', n=7); M.tube([(cx + s * 1.9, 5.22, zf + .5), (cx + s * 1.9, 6.6, zf + 5.2)], .035, 'Iron', 7)
        M.cyl((cx + s * 5.9, -1.6, 35.6), (cx + s * 5.9, .9, 35.6), .1, 'WoodDark', n=10); M.lathe((cx + s * 5.9, .9, 35.6), [(.13, 0), (.13, .22), (.16, .24), (.02, .36)], 'Iron', 12); M.ball((cx + s * 5.9, 1.02, 35.6), .1, 'NeonRed' if s < 0 else 'NeonGreen', 12, 9)
    w = [(cx - hw - 1.6, -1.5, 36), (cx + hw + 1.6, -1.5, 36), (cx + hw + 1.6, -1.5, 58), (cx - hw - 1.6, -1.5, 58)]
    M.add(w, [(0, 1, 2, 3), (3, 2, 1, 0)], 'Lake', False, orient=False)


SIGN_Z = 36.3


# quanto la roccia scende verso la citta' ai due imbocchi: dall'altra parte del marciapiede, mai sopra
MOUTH = {1: (127.6, 7.2), -1: (74.3, 5.8)}


def alley(side, z):
    """1 dove passa il vialetto fra le case e la galleria: li' la roccia si ferma al bordo del lastricato."""
    return 1 - terrain.ease((z - 59) / 2) if side < 0 else 0


def lean(side, z):
    """Sporgenza del piede della roccia davanti alla parete, a quella z."""
    d = abs(z - 66); k = terrain.ease((d - 9.6) / 7); e = min(1, max(0, (z - 48.6) / 3.5)); n = noise.noise(Vector((z * .17, side * 3.1, 2))) + .5 * noise.noise(Vector((z * .43, side * 5.3, 7)))
    return (.5 + (MOUTH[side][1] - .5) * k * (.74 + .5 * n) + 3 * terrain.ease((z - 92) / 12)) * e * (1 - alley(side, z)) + .12


def bocca(M, f, side):
    """La parete dritta sparisce sotto una costa vera: piede largo di terra e prato, rocce che sporgono, cespugli e pini sulle cenge."""
    x0 = MOUTH[side][0]; r = random.Random(40 + side); ground_ = f(x0) - .25; zs = list(np.arange(47.6, 107.6, .5)); n = 24
    top = lambda z: terrain.spur(x0 - side * 1.6, z) + .25
    def free(y, z):
        """Distanza dal bordo dell'arco: vicino ai conci la roccia si ferma."""
        u, v = (z - 66) / 7.5, max(0, y - f(x0) - 2.1) / 5.9 if y > f(x0) + 2.1 else 0
        return (m.hypot(u, v) - 1) * 6.4 if y > f(x0) + 2.1 else (abs(u) - 1) * 7.5
    def point(z, t):
        H = top(z); way = alley(side, z); foot = ground_ - 1.5 * way; y = foot + (H - foot) * t; L = lean(side, z); drop = (1 - t) ** 2.1
        crest = 1 - abs(noise.noise(Vector((z * .27, y * .2, side * 9)))) * 2; bump = 1.5 * max(-.2, crest) ** 2 * .9 - .5 + .5 * noise.noise(Vector((z * .8, y * .8, side * 4))) + .22 * noise.noise(Vector((z * 2.1, y * 2.3, side * 6)))
        ledge_ = .5 * max(0, m.sin(y * 1.25 + 2.2 * noise.noise(Vector((z * .12, 3, side))))) ** 3
        out = .16 + L * drop + max(0, .55 + bump + ledge_) * min(1, L / 1.6 + .35) * (1 - .55 * t)
        out += (.08 + .4 * min(1, max(0, y - foot - 1.5) / 2.5) * min(1, max(0, .5 + bump)) - out) * way
        e = free(y, z); k = min(1, max(0, (e - .1) / 2.4)); out = .1 + (out - .1) * k * k * (3 - 2 * k)
        return (x0 + side * out - (side * 1.7 if t >= 1 else 0), y, z), e
    grid, far = [], []
    for z in zs:
        row = [point(z, j / (n - 1)) for j in range(n)]; row.append(((x0 - side * 4.2, terrain.spur(x0 - side * 4.2, z) - 1.3, z), row[-1][1]))   # oltre il ciglio il mantello si infila nella collina: nessun bordo tagliato in vista
        grid.append([q for q, _ in row]); far.append([e for _, e in row])
    n += 1; nz = len(zs); v = [q for row in grid for q in row]; first = len(M.mat); fs = []
    for i in range(nz - 1):
        for j in range(n - 1):
            a, b, c, d = i * n + j, i * n + j + 1, (i + 1) * n + j + 1, (i + 1) * n + j
            if max(far[i][j], far[i][j + 1], far[i + 1][j], far[i + 1][j + 1]) < -.05:
                continue
            # triangoli con la diagonale alternata: le chiazze d'erba non vengono a quadretti
            tri = ((a, d, c), (a, c, b)) if (i + j) % 2 else ((a, d, b), (d, c, b))
            for q in tri:
                fs.append(q if side > 0 else q[::-1])
    ups = upward(v, fs, 1); wide = [noise.noise(Vector((p[2] * .22, p[1] * .3, 3))) for p in v]; gap = [e for row in far for e in row]   # chiazze larghe, non briciole
    F_ = dict(lawn=[min((1.3 + b - p[1] + ground_) / 3, u - .3, lean(side, p[2]) - 1.4) for p, u, b in zip(v, ups, wide)], high=[min(u + .3 * b - .62, e - .9) for u, b, e in zip(ups, wide, gap)])
    for key in ('lawn', 'high'):
        fs = contour(v, fs, F_, key, 0)
    M.skin = True; M.add(v, fs, 'Rock', True, orient=False); M.skin = False
    for q, t in enumerate(fs):
        M.mat[first + q] = M.slot('Grass' if sum(F_['lawn'][i] for i in t) > 0 else 'Alpine' if sum(F_['high'][i] for i in t) > 0 else 'Rock')
    done = []
    for _ in range(600):   # vita sulle cenge, piu' fitta in alto
        i, j = r.randrange(2, nz - 2), r.randrange(1, n - 2); A, B, C = (Vector(grid[a][b]) for a, b in ((i, j), (i, j + 1), (i + 1, j))); nn = (B - A).cross(C - A); up = abs(nn.y) / (nn.length or 1)
        if alley(side, A.z) > 0 and A.y - ground_ < 3.5:
            continue
        if far[i][j] < 1.0 or any((A - q).length < 1.9 for q in done) or up < .42 and j < n - 4:
            continue
        done.append(A); w = r.random(); s = r.uniform(.35, .85)
        if w < .66 or A.y - ground_ < 3 or abs(A.z - 66) < 9:
            M.ball((A.x, A.y + s * .2, A.z), (s * 1.1, s * .75, s * 1.2), ('Leaf0', 'Leaf2', 'Leaf1')[len(done) % 3], 14, 9, .18, len(done))
            if w < .2:
                for k in range(6):
                    a = k * 1.05; M.ball((A.x + side * s * .9, A.y + s * (.3 + .3 * m.sin(a)), A.z + s * .8 * m.cos(a)), .07, ('Pink', 'Yellow', 'White')[len(done) % 3], 8, 5)
        else:
            paste(M, pine('p', r.uniform(2.6, 5), r.randrange(99)), (A.x - side * .2, A.y - .2, A.z), r.uniform(0, 360))
        if len(done) > 54:
            break
    for s in (-1, 1):   # edera che scende accanto ai conci e massi franati ai piedi
        for k in range(5):
            z = 66 + s * (7.9 + .55 * k + r.uniform(-.1, .1)); y = f(x0) + 6.9 - .35 * k; L = r.uniform(1.6, 3.8); pts = [(x0 + side * (.55 + .12 * m.sin(q * 2 + k)), y - L * q / 6, z + .16 * m.sin(q * 1.3 + k)) for q in range(7)]; M.tube(pts, .03, 'VineDark', 5)
            for q in range(13):
                a = pts[min(6, int(q * 6 / 12))]; M.ball((a[0] + side * .07, a[1] + r.uniform(-.2, .2), a[2] + r.uniform(-.2, .2)), (.07, .13, .15), 'Vine' if q % 3 else 'VineDark', 8, 5, .2, q)
        for k in range(6):
            z = 66 + s * r.uniform(10.5, 24); L = lean(side, z); h = r.uniform(.3, .85)
            if 49 < z < 106 and not alley(side, z):
                M.ball((x0 + side * (L + .3), ground_ + .25 + h * .3, z), (h * 1.1, h * .8, h * 1.25), 'Rock', 14, 9, .22, k + 20 * s)


@prop
def Tunnel():
    """Sperone roccioso con galleria lungo z=66, x 75-127: la strada sale di un metro. Coordinate del mondo."""
    M = Mesh('Tunnel')
    f = terrain.pipe
    # un volume solo e chiuso: il tetto e i quattro fianchi condividono gli stessi vertici lungo il ciglio
    xs = [74.3, 75.6, 77.4] + [77.4 + i * 2.35 for i in range(1, 20)] + [124.4, 126.2, 127.6]
    zs = [47.4, 48.8, 50.6, 53, 56, 58.9, 59.1, 62.5, 66, 69.5, 72.9, 73.1, 76, 79, 82, 86, 90, 94, 98, 103, 108]

    def edge(x, z):
        return min(x - 74.3, 127.6 - x, z - 47.4)

    def top(x, z):
        return terrain.spur(x, z)

    coast(M, top, f, random.Random(12))
    arch_ = [(66 + 5.9 * m.cos(a), 2.1 + 4.3 * m.sin(a)) for a in np.linspace(0, m.pi, 33)]
    rock_ = random.Random(31)
    for a, b, o in ((73.9, 77.4, 74.05), (124.6, 128.0, 127.9)):
        with M.at(0, f(o), 0):
            n = 19
            for i in range(n):
                q0, q1 = m.pi * i / n + .006, m.pi * (i + 1) / n - .006
                key = i == n // 2
                out = 1.25 if key else rock_.uniform(.82, 1.05)
                d = .2 if key else rock_.uniform(0, .08)
                ring_ = [(66 + (5.88 + e) * m.cos(q), 2.1 + (4.28 + e) * m.sin(q)) for q, e in ((q0, 0), ((q0 + q1) / 2, 0), (q1, 0), (q1, out), ((q0 + q1) / 2, out + .02), (q0, out))]
                M.prism(ring_, a - (d if o < 100 else 0), b + (0 if o < 100 else d), 'StoneDark' if key else 'Stone', 'x')
            for s in (-1, 1):
                y = -.5
                for k, h in enumerate((.72, .62, .66, .58)):
                    w = 1.3 if k % 2 == 0 else 1.0
                    c = 66 + s * (5.88 + w / 2)
                    M.box(((a + b) / 2, y + h / 2, c), (b - a + (.12 if k == 0 else 0), h - .02, w), 'StoneDark' if k == 0 else 'Stone', .04)
                    y += h + .005
    prof = [(71.9, 0)] + arch_ + [(60.1, 0)]
    ys = list(np.linspace(77.2, 124.8, 25))
    g = [[(x, y + f(x), z) for z, y in prof] for x in ys]
    M.sheet(g, 'Wall9', True); M.sheet(g, 'Wall9', True, flip=True)
    # costoloni in pietra, zoccolo chiaro con filo scuro, lampade alternate e canalina dei cavi
    for x in np.arange(79.6, 124, 6.2):
        rib = [[(x + dx, 2.1 + (4.3 - e) * m.sin(q) + f(x), 66 + (5.9 - e) * m.cos(q)) for q in np.linspace(0, m.pi, 25)] for dx, e in ((-.3, 0), (-.26, .16), (.26, .16), (.3, 0))]
        M.sheet(rib, 'Stone', True); M.sheet(rib, 'Stone', True, flip=True)
        for s in (-1, 1):
            M.box((x, 1.05 + f(x), 66 + s * 5.86), (.6, 2.1, .3), 'Stone', .03)
    for s in (-1, 1):
        for x0, x1 in zip(ys, ys[1:]):
            for y0, y1, mt, e in ((.14, 1.35, 'Tiles', 5.875), (1.35, 1.47, 'TilesTeal', 5.86)):
                v = [(x0, y0 + f(x0), 66 + s * e), (x1, y0 + f(x1), 66 + s * e), (x1, y1 + f(x1), 66 + s * e), (x0, y1 + f(x0), 66 + s * e)]
                M.add(v, [(0, 1, 2, 3)], mt, False, orient=False); M.add(v, [(3, 2, 1, 0)], mt, False, orient=False)
        M.tube([(x, 3.62 + f(x), 66 + s * 5.42) for x in ys], .035, 'Iron', 7); M.tube([(x, 3.76 + f(x), 66 + s * 5.36) for x in ys], .022, 'Rust', 6)
    for i in range(14):
        x = 78.2 + i * 3.45
        s = 1 if i % 2 else -1
        y = 4.15 + f(x)
        M.box((x, y, 66 + s * 5.06), (.95, .2, .16), 'Iron', .04); M.box((x, y - .03, 66 + s * 4.96), (.82, .13, .1), 'Bulb', .04)
        for k in (-1, 1):
            M.box((x, .62 + f(x), 66 + k * 5.85), (.26, .12, .04), 'Orange', .02)
    ys = list(np.linspace(72, 129.8, 31))
    M.skin = True
    road_ = [x for x in ys if x < 127.3] + [127.75]
    M.sheet([[(x, f(x), 61.4) for x in road_], [(x, f(x), 70.6) for x in road_]], 'Asphalt', True)
    for s in (-1, 1):
        a, b = sorted((66 + s * 4.55, 66 + s * 5.95))
        q = [71.6] + [x for x in ys if 72 < x]
        M.sheet([[(x, f(x) + .146, a) for x in q], [(x, f(x) + .146, b) for x in q]], 'Paving', True)
        k = [[(x, f(x), 66 + s * 4.55) for x in q], [(x, f(x) + .146, 66 + s * 4.55) for x in q]]
        M.sheet(k, 'Curb', True); M.sheet(k, 'Curb', True, flip=True)
    M.skin = False
    for i in range(24):
        a = 74 + i * 2.2
        b = a + 1.3
        M.add([(a, f(a) + .012, 65.93), (b, f(b) + .012, 65.93), (b, f(b) + .012, 66.07), (a, f(a) + .012, 66.07)], [(0, 1, 2, 3)], 'Line', orient=False)
    bocca(M, f, 1); bocca(M, f, -1)
    M.solid((101, 5, 53.8), (52.8, 16, 12.6)); M.solid((101, 6, 91), (52.8, 20, 38.2)); M.solid((101, 13.4, 66), (53.6, 5.6, 14))
    pieno(M)
    bosco(M)
    return M


def framed(name, tone, draw):
    M = Mesh(name)
    M.box((0, 0, .05), (.5, .4, .15), 'WoodDark')   # attacco al muro
    M.box((0, 0, -.02), (1.1, .82, .05), 'WoodDark', .02); M.box((0, 0, -.05), (.96, .68, .02), 'Cream')
    draw(M)
    return M


@prop
def PaintingA():
    def d(M):
        M.box((0, .1, -.064), (.92, .44, .008), 'Teal'); M.prism([(-.44, -.16), (-.2, .2), (0, -.02), (.18, .26), (.44, -.16)], -.074, -.066, 'StoneDark', 'z'); M.box((0, -.23, -.07), (.92, .16, .01), 'Green'); M.cyl((.28, .22, -.068), (.28, .22, -.078), .07, 'Yellow', n=20)
    return framed('PaintingA', 'Teal', d)


@prop
def PaintingB():
    def d(M):
        M.box((0, 0, -.064), (.92, .64, .008), 'FabricRed'); M.lathe((0, -.26, -.09), [(.1, 0), (.14, .05), (.12, .2), (.05, .26)], 'Gold', 16)
        for i in range(7):
            M.ball((-.2 + i * .066, .06 + .1 * m.sin(i * 1.3), -.09), (.055, .055, .02), ['Pink', 'Yellow', 'Cream'][i % 3], 12, 8)
    return framed('PaintingB', 'Red', d)


@prop
def Rug():
    M = Mesh('Rug')
    M.prism(rounded(-1.6, -1.1, 1.6, 1.1, .08, 3), 0, .014, 'FabricRed'); M.prism(rounded(-1.45, -.95, 1.45, .95, .06, 3), .012, .018, 'FabricCream'); M.prism(rounded(-1.32, -.82, 1.32, .82, .05, 3), .016, .022, 'FabricRed')
    M.prism([(-.7, 0), (0, -.55), (.7, 0), (0, .55)], .02, .026, 'FabricCream'); M.prism([(-.45, 0), (0, -.35), (.45, 0), (0, .35)], .024, .03, 'FabricBlue')
    for i in range(16):
        for s in (-1, 1):
            M.box((s * 1.66, .008, -1.0 + i * .133), (.12, .01, .04), 'FabricCream')
    return M


@prop
def PlantPot():
    M = Mesh('PlantPot')
    M.lathe((0, 0, 0), [(.2, 0), (.28, .42), (.3, .46), (.27, .5), (.24, .46)], 'RoofTile', 24); M.cyl((0, .4, 0), (0, .46, 0), .25, 'Soil', n=20)
    for i in range(13):
        a, h, L = i * 2.4, .75 + .5 * ((i * 37) % 10) / 10, .32 + .03 * (i % 4)
        p = [(L * q ** 1.5 * m.cos(a), .45 + h * m.sin(q * 2.1) * .8, L * q ** 1.5 * m.sin(a)) for q in np.linspace(0, 1, 7)]
        w = [.02, .06, .085, .09, .075, .045, .006]; t_ = (-m.sin(a), 0, m.cos(a))
        g = [[tuple(c[k] + s * w[j] * t_[k] + (.02 if s == 0 and k == 1 else 0) for k in range(3)) for s in (-1, 0, 1)] for j, c in enumerate(p)]
        M.sheet(g, 'Vine' if i % 2 else 'VineDark', True); M.sheet(g, 'VineDark', True, flip=True)
    M.solid((0, .4, 0), (.5, .8, .5))
    return M


@prop
def CoatStand():
    M = Mesh('CoatStand')
    M.lathe((0, 0, 0), [(.28, 0), (.26, .05), (.04, .1), (.035, 1.75), (.06, 1.8), (.02, 1.86)], 'WoodDark', 18)
    for i in range(4):
        a = i * TAU / 4 + .4
        M.tube([(0, 1.6, 0), (.16 * m.cos(a), 1.66, .16 * m.sin(a)), (.22 * m.cos(a), 1.78, .22 * m.sin(a))], .018, 'WoodDark', 7)
    M.loft([[(.17 * w * m.cos(a) + .16, y, .12 * w * m.sin(a) + .06) for a in [i * TAU / 16 for i in range(16)]] for y, w in ((.75, 1.15), (1.1, 1.05), (1.45, .9), (1.6, .35))], 'FabricDark')
    M.loft([[(.2 * w * m.cos(a) - .16, y, .2 * w * m.sin(a) - .06) for a in [i * TAU / 18 for i in range(18)]] for y, w in ((1.72, 1.1), (1.73, .62), (1.84, .56), (1.86, .2))], 'FabricRed')
    M.solid((0, .9, 0), (.5, 1.8, .5))
    return M


@prop
def WineRack():
    M = Mesh('WineRack')
    M.box((0, 1.05, .16), (2, 2.1, .04), 'WoodDark')
    for x in (-1, -.33, .33, 1):
        M.box((x, 1.05, 0), (.06, 2.1, .36), 'WoodDark', .01)
    for j in range(7):
        M.box((0, .05 + j * .33, 0), (2, .045, .36), 'WoodDark', .01)
    for j in range(6):
        for i in range(9):
            x, y = -.88 + i * .22, .16 + j * .33
            if (i * 5 + j * 3) % 7:
                c = ['Green', 'FeltRed', 'Black'][(i + j) % 3]; M.cyl((x, y, .14), (x, y, -.12), .058, c, n=12); M.cyl((x, y, -.12), (x, y, -.24), .024, c, .02, 8); M.cyl((x, y, -.2), (x, y, -.25), .026, 'Gold', n=8)
    M.solid((0, 1, 0), (2.05, 2.1, .4))
    return M


@prop
def MirrorStand():
    M = Mesh('MirrorStand')
    M.box((0, 1.1, 0), (.95, 2.05, .07), 'Gold', .03); M.box((0, 1.1, -.04), (.8, 1.9, .02), 'Chrome'); M.box((0, .05, .1), (.9, .08, .5), 'Gold', .02)
    M.solid((0, 1, .05), (.95, 2, .4))
    return M


@prop
def DisplayTable():
    """Tavolo con maglie piegate, scarpe e cappelli."""
    M = Mesh('DisplayTable')
    M.box((0, .72, 0), (1.9, .07, 1), 'WoodPale', .02); M.box((0, .3, 0), (1.7, .05, .85), 'WoodPale', .015)
    for x in (-.85, .85):
        for z in (-.4, .4):
            M.box((x, .36, z), (.08, .72, .08), 'WoodPale', .012)
    for i in range(4):
        for k in range(3):
            M.box((-.68 + i * .4, .785 + k * .06, .2), (.34, .055, .36), ['FabricRed', 'FabricBlue', 'FabricCream', 'FabricGreen'][(i + k) % 4], .02)
    for i in range(3):
        for s in (-.075, .075):
            x = -.62 + i * .62 + s
            M.loft([[(x + .05 * w * m.cos(a), .757 + y * (1 if m.sin(a) > -9 else 0), -.25 + .13 * m.sin(a) * w - .02 * y) for a in [q * TAU / 14 for q in range(14)]] for y, w in ((0, 1), (.03, 1.03), (.075, .85), (.1, .5))], ['White', 'FeltRed', 'Black'][i])
    for i in range(3):
        M.ball((-.55 + i * .55, .4, 0), (.17, .1, .19), ['FabricDark', 'FabricBlue', 'Orange'][i], 18, 10)
    M.solid((0, .4, 0), (1.9, .8, 1))
    return M


@prop
def ShoeWall():
    M = Mesh('ShoeWall')
    M.box((0, 1.1, .02), (2.2, 2, .06), 'Cream', .02)
    for j in range(4):
        y = .35 + j * .45
        M.box((0, y, -.16), (2.1, .035, .3), 'WoodPale', .01)
        for i in range(6):
            for s in (-.06, .06):
                x = -.85 + i * .34 + s; c = ['White', 'Red', 'Black', 'Leather', 'Blue', 'Yellow'][(i + j) % 6]
                M.loft([[(x + .046 * w * m.cos(a), y + .018 + h, -.17 + .12 * w * m.sin(a)) for a in [q * TAU / 12 for q in range(12)]] for h, w in ((0, 1), (.025, 1.04), (.07, .82), (.09, .5))], c)
    M.solid((0, 1.1, -.08), (2.2, 2.1, .4))
    return M


@prop
def BoxStack():
    M = Mesh('BoxStack')
    for x, y, z, w, h, a in ((0, 0, 0, .62, .46, 6), (.66, 0, .08, .5, .38, -8), (.05, .46, .02, .5, .38, -14), (.62, .38, .05, .4, .32, 16)):
        with M.at(x, y, z, a):
            M.box((0, h / 2, 0), (w, h, w * .8), 'WoodPale', .012); M.box((0, h + .001, 0), (.07, .004, w * .8), 'Cream'); M.box((0, h * .5, -w * .4 - .002), (w * .4, h * .3, .004), 'Cream')
    M.solid((.33, .4, .04), (1.3, .8, .6))
    return M


@prop
def WallClock():
    M = Mesh('WallClock')
    M.cyl((0, 0, 0), (0, 0, .14), .1, 'WoodDark', n=18)
    M.cyl((0, 0, 0), (0, 0, -.06), .26, 'Black', n=32); M.cyl((0, 0, -.06), (0, 0, -.066), .22, 'White', n=32)
    for i in range(12):
        a = i * TAU / 12
        M.box((.18 * m.sin(a), .18 * m.cos(a), -.069), (.016, .016, .004), 'Black')
    M.cyl((0, 0, -.07), (.08, .08, -.07), .009, 'Black', n=6); M.cyl((0, 0, -.074), (-.03, .16, -.074), .006, 'Black', n=6)
    return M


@prop
def OpenSign():
    M = Mesh('OpenSign')
    for s in (-1, 1):   # staffe fino al muro
        M.cyl((s * .38, .06, 0), (s * .38, .06, .24), .018, 'Iron', n=8)
    M.box((0, 0, 0), (1.1, .42, .05), 'Black', .04); M.text('APERTO', (0, 0, -.035), .26, 'NeonGreen', .02); M.tube([(x, y, -.03) for x, y in ((-.5, -.16), (.5, -.16), (.5, .16), (-.5, .16), (-.5, -.16))], .012, 'NeonPink', 6)
    return M


@prop
def BarberChair():
    M = Mesh('BarberChair')
    M.lathe((0, 0, 0), [(.34, 0), (.3, .06), (.08, .1), (.07, .45)], 'Chrome', 24)
    M.box((0, .52, 0), (.62, .16, .58), 'FeltRed', .06); M.box((0, .98, .3), (.58, .86, .14), 'FeltRed', .06, tilt=(-8, 0)); M.box((0, .6, .27), (.4, .2, .16), 'Chrome', .02); M.cyl((0, 1.3, .33), (0, 1.5, .36), .05, 'Chrome', n=10); M.box((0, 1.5, .36), (.32, .2, .1), 'FeltRed', .04)
    for s in (-1, 1):
        M.tube([(s * .36, .55, .22), (s * .36, .78, .18), (s * .36, .78, -.24)], .035, 'Chrome', 8); M.box((s * .36, .81, -.03), (.1, .05, .4), 'Black', .02); M.box((s * .335, .55, .1), (.09, .07, .3), 'Chrome', .02)
    M.box((0, .16, -.48), (.5, .05, .28), 'Chrome', .02); M.tube([(0, .45, -.2), (0, .2, -.4)], .04, 'Chrome', 8)
    M.solid((0, .7, 0), (.8, 1.4, .9))
    return M


@prop
def BarberMirror():
    M = Mesh('BarberMirror')
    M.box((0, 1.25, .11), (1.3, 1.6, .18), 'WoodDark', .02)
    M.box((0, 1.55, 0), (1.5, 1.15, .06), 'WoodDark', .03); M.box((0, 1.55, -.035), (1.34, 1, .015), 'Chrome')
    for i in range(6):
        M.ball((-.62 + i * .248, 2.2, -.04), .05, 'Bulb', 12, 8)
    M.box((0, .86, -.18), (1.5, .07, .4), 'Marble', .02); M.box((0, .5, -.12), (1.4, .66, .3), 'WoodDark', .02)
    for i in range(7):
        M.lathe((-.6 + i * .19, .895, -.2), [(.035, 0), (.035, .12), (.014, .15), (.014, .2)], ['Teal', 'Blue', 'Yellow', 'Red', 'Purple', 'Green', 'Orange'][i], 12)
    M.solid((0, .5, -.15), (1.5, 1, .5))
    return M


@prop
def LottoWheel():
    """Urna: la gabbia trasparente e le palline sono un pezzo a parte, che gira."""
    M = Mesh('LottoWheel')
    M.box((0, .4, 0), (1.1, .8, .6), 'Yellow', .05); M.text('LOTTO', (0, .45, -.31), .26, 'Red', .015)
    M.box((0, .82, 0), (.9, .04, .5), 'WoodDark', .015)
    for s in (-1, 1):
        M.prism([(-.16, .8), (.16, .8), (.05, 1.42), (-.05, 1.42)], s * .53 - .025, s * .53 + .025, 'Gold', 'x'); M.cyl((s * .43, 1.36, 0), (s * .58, 1.36, 0), .035, 'Chrome', n=16)
    M.cyl((.58, 1.36, 0), (.62, 1.36, 0), .09, 'Gold', n=20); M.cyl((.62, 1.36, 0), (.62, 1.2, .08), .014, 'Chrome', n=8); M.cyl((.61, 1.2, .08), (.72, 1.2, .08), .024, 'Red', n=12)
    # scivolo con le tre palline estratte
    M.box((0, .86, -.24), (.5, .035, .1), 'Chrome', .012)
    for i in range(3):
        M.ball((-.13 + i * .13, .915, -.24), .042, ['Red', 'White', 'Green'][i], 18, 12)
    M.solid((0, .8, 0), (1.1, 1.7, .7))
    return M


@prop
def LottoDrum():
    """Sfera trasparente con le palline dentro, ammucchiate sul fondo; perno al centro, gira attorno a x."""
    M = Mesh('LottoDrum')
    M.ball((0, 0, 0), .4, 'Pane', 34, 22)
    for a in (0, 60, 120):
        q = m.radians(a)
        M.tube([(.405 * m.cos(t), .405 * m.sin(t) * m.cos(q), .405 * m.sin(t) * m.sin(q)) for t in np.linspace(0, TAU, 45)], .007, 'Gold', 7)
    for s in (-1, 1):
        M.cyl((s * .38, 0, 0), (s * .44, 0, 0), .06, 'Gold', n=20)
    r = random.Random(3)
    done = []
    tries = 0
    while len(done) < 46 and tries < 40000:
        tries += 1
        p = np.array([r.uniform(-.34, .34), r.uniform(-.35, -.02 - .12 * (tries < 25000)), r.uniform(-.34, .34)])
        if np.linalg.norm(p) < .343 and all(np.linalg.norm(p - q) > .083 for q in done):
            done.append(p)
    for i, p in enumerate(done):
        M.ball(tuple(p), .042, ['Red', 'White', 'Yellow', 'Green', 'Blue'][i % 5], 14, 9)
    return M


@prop
def OldStuff():
    """Catasta da robivecchi: radio, tv, grammofono, valigie."""
    M = Mesh('OldStuff')
    M.box((0, .28, 0), (.95, .56, .5), 'Leather', .05); M.box((0, .28, -.255), (.2, .05, .02), 'Gold'); M.box((.02, .7, 0), (.8, .28, .42), 'FabricBlue', .05)
    M.box((.9, .3, .05), (.7, .6, .55), 'WoodDark', .04); M.box((.84, .34, -.23), (.44, .38, .02), 'Glass', .02)
    for y in (.2, .32, .44):
        M.cyl((1.14, y, -.225), (1.14, y, -.25), .03, 'Gold', n=10)
    M.box((.9, .7, .05), (.5, .2, .4), 'WoodPale', .03); M.cyl((.9, .8, .05), (.9, .83, .05), .17, 'Black', n=24)
    M.loft([[(.9 + .12 + r * m.cos(a), .98 + h + r * .3 * m.sin(a), .1 + r * m.sin(a) * .9) for a in [i * TAU / 18 for i in range(18)]] for h, r in ((0, .03), (.12, .04), (.26, .1), (.36, .2), (.4, .28))], 'Gold', caps=False)
    M.loft([[(.9 + .12 + r * m.cos(a), .98 + h + r * .3 * m.sin(a), .1 + r * m.sin(a) * .9) for a in [-i * TAU / 18 for i in range(18)]] for h, r in ((0, .03), (.12, .04), (.26, .1), (.36, .2), (.4, .28))][::-1], 'Gold', caps=False)
    M.solid((.4, .5, .03), (1.8, 1, .6))
    return M


@prop
def DeliCase():
    M = Mesh('DeliCase')
    M.box((0, .4, 0), (2.4, .8, .8), 'Steel', .04); M.box((0, 1.36, .05), (2.4, .05, .7), 'Steel', .015); M.box((0, 1.08, -.36), (2.3, .52, .02), 'Pane')
    for x in (-1.17, 1.17):
        M.box((x, 1.08, .02), (.04, .55, .74), 'Steel', .01)
    for i in range(6):
        x = -.95 + i * .38
        if i % 3 == 0:
            M.cyl((x, .92, -.05), (x, 1.02, -.05), .15, 'Yellow', n=20)
        elif i % 3 == 1:
            for k in range(3):
                M.cyl((x - .1 + k * .1, .86, -.22), (x - .1 + k * .1, .86, .16), .045, 'FeltRed', n=10)
        else:
            for k in range(4):
                M.ball((x - .07 + .14 * (k % 2), .87, -.14 + .2 * (k // 2)), (.08, .06, .09), 'Orange', 12, 8)
    M.solid((0, .7, 0), (2.4, 1.4, .8))
    return M


@prop
def BreadShelf():
    M = Mesh('BreadShelf')
    for x in (-.9, .9):
        M.box((x, .95, 0), (.06, 1.9, .42), 'Wood', .012)
    for j in range(4):
        with M.at(0, .35 + j * .45, 0):
            M.box((0, 0, 0), (1.8, .04, .46), 'WoodPale', .01, tilt=(12, 0))
            for i in range(6):
                if j % 2:
                    M.ball((-.72 + i * .29, .11, -.0), (.12, .08, .14), 'Orange', 14, 9)
                else:
                    M.ball((-.72 + i * .29, .1, -.0), (.07, .06, .21), 'WoodPale' if i % 2 else 'Orange', 14, 9)
    M.solid((0, .95, 0), (1.86, 1.9, .5))
    return M


@prop
def QuayArch():
    """Magazzino dei pescatori scavato nel muro della banchina: arco in pietra, portone colorato, lanterna, reti."""
    return quay_arch('QuayArch', 'FrameBlue', 1)


@prop
def QuayArchB():
    return quay_arch('QuayArchB', 'Red', 2)


@prop
def QuayArchC():
    return quay_arch('QuayArchC', 'FrameGreen', 3)


def quay_arch(name, tone, seed):
    M = Mesh(name)
    r = random.Random(seed)
    pts = arch(0, 0, 2.3, 2.55, 14)
    M.prism(pts, -.06, .02, 'Black', 'z')
    for i in range(15):
        a = m.pi * i / 14
        M.box((1.28 * m.cos(a), 1.4 + 1.28 * m.sin(a), -.1), (.3 if 0 < i < 14 else .28, .34, .26), 'Stone' if i % 2 else 'StoneDark', .04, tilt=(0, 0)) if False else M.ball((1.3 * m.cos(a), 1.4 + 1.3 * m.sin(a), -.08), (.17, .17, .13), 'Stone' if i % 2 else 'RockWarm', 8, 6)
    for s in (-1, 1):
        for j in range(4):
            M.box((s * 1.3, .19 + j * .37, -.09), (.32 - .05 * (j % 2), .35, .24), 'Stone' if j % 2 else 'RockWarm', .04)
        for k in range(4):
            x = s * (.14 + k * .27)
            h = 1.4 + m.sqrt(max(.02, 1.12 ** 2 - x * x))
            M.box((x, h / 2 + .02, -.1), (.255, h - .04, .05), tone, .012)
        for y in (.5, 1.4):
            M.box((s * .55, y, -.14), (1.0, .1, .03), 'Iron', .01)
        M.lathe((s * .1, 1.05, -.15), [(.05, 0), (.05, .02)], 'Gold', 12) if False else M.ball((s * .1, 1.08, -.17), .04, 'Gold', 10, 7)
    M.cyl((0, 2.95, -.02), (0, 2.95, -.4), .025, 'Iron', n=8); M.lathe((0, 2.66, -.4), [(.1, 0), (.13, .04), (.1, .22), (.03, .3)], 'Bulb', 14); M.lathe((0, 2.92, -.4), [(.16, 0), (.03, .1)], 'Iron', 14)
    x = 1.75 if seed % 2 else -1.75
    if seed == 1:
        for i in range(3):
            M.box((x, .18 + i * .3, -.35), (.7, .28, .5), ['Orange', 'WoodPale', 'Teal'][i], .03)
    elif seed == 2:
        for i in range(4):
            M.tube([((.36 - .05 * i) * m.cos(a) + x, .06 + .07 * i, -.42 + (.3 - .04 * i) * m.sin(a)) for a in np.linspace(0, TAU, 21)], .045, 'WoodPale', 7)
        M.cyl((x, 0, -.1), (x + .1, 2.1, -.03), .03, 'WoodDark', n=8)
    else:
        for i in range(2):
            M.lathe((x + .1 * i, 0, -.38 - .55 * i), [(.24, 0), (.3, .35), (.24, .7), (.01, .71)], 'Wood', 18)
    return M


@prop
def FairCandy():
    """Banco dei dolci: tendone a spicchi, zucchero filato, mele caramellate, vetrina e lampadine."""
    M = Mesh('FairCandy')
    M.prism(rounded(-1.4, -.6, 1.4, .8, .2, 5), 0, .95, 'Pink'); M.prism(rounded(-1.5, -.7, 1.5, .85, .22, 5), .95, 1.03, 'White')
    for i in range(9):
        M.box((-1.2 + i * .3, .48, -.61), (.14, .9, .02), 'White')
    for x, z in ((-1.35, -.55), (1.35, -.55), (-1.35, .75), (1.35, .75)):
        M.cyl((x, 1, z), (x, 2.45, z), .035, 'White', n=10)
    n = 24
    edge = [(1.75 * m.copysign(abs(m.cos(i * TAU / n)) ** .5, m.cos(i * TAU / n)), .1 + 1.15 * m.copysign(abs(m.sin(i * TAU / n)) ** .5, m.sin(i * TAU / n))) for i in range(n)]
    for i in range(n):
        a, b = edge[i], edge[(i + 1) % n]
        mt = 'Pink' if i % 2 else 'White'
        for q in ([(a[0], 2.42, a[1]), (b[0], 2.42, b[1]), (0, 3.35, .1)], [(a[0], 2.42, a[1]), (b[0], 2.42, b[1]), ((a[0] + b[0]) / 2 * .99, 2.2, (a[1] + b[1]) / 2 * .99)]):
            M.add(q, [(0, 1, 2)], mt, False, orient=False); M.add(q, [(2, 1, 0)], mt, False, orient=False)
        if i % 2 == 0:
            M.ball((a[0], 2.4, a[1]), .04, 'Bulb', 9, 6)
    M.ball((0, 3.4, .1), .1, 'Gold', 14, 9)
    r = random.Random(4)
    for i in range(5):
        x = -1.1 + i * .3
        M.cyl((x, 1.03, -.3), (x, 1.5, -.3), .012, 'WoodPale', n=6)
        for k in range(5):
            M.ball((x + r.uniform(-.07, .07), 1.56 + k * .045, -.3 + r.uniform(-.06, .06)), (.13, .11, .13), ['Pink', 'White', 'NeonCyan'][i % 3] if i % 3 < 2 else 'Pink', 11, 8, .12, k)
    for i in range(6):
        x, z = .5 + i % 3 * .28, -.42 + i // 3 * .3
        M.ball((x, 1.13, z), .095, 'Red', 14, 10); M.cyl((x, 1.2, z), (x, 1.38, z), .01, 'WoodPale', n=6)
    M.box((0, 2.0, -.98), (1.9, .34, .05), 'Black', .03); M.text('DOLCEZZE', (0, 2.0, -1.01), .26, 'NeonPink', .03)
    M.solid((0, 1.2, .1), (3, 2.4, 1.6))
    return M


@prop
def FairHammer():
    """Prova di forza: colonna graduata con campana, incudine a molla e mazza. Il peso lo muove il gioco."""
    M = Mesh('FairHammer')
    M.box((0, .09, 0), (1.5, .18, 1.5), 'WoodDark', .04); M.box((0, 2.5, .45), (.62, 4.7, .14), 'Blue', .04); M.box((0, 2.5, .37), (.12, 4.5, .03), 'Black')
    for i in range(9):
        M.box((-.2, .7 + i * .48, .37), (.12, .05, .02), 'White'); M.box((.2, .7 + i * .48, .37), (.12, .05, .02), ['White', 'Yellow', 'Orange', 'Red'][min(3, i // 2)])
    for s in (-1, 1):
        for i in range(12):
            M.ball((s * .34, .5 + i * .38, .4), .045, ['Bulb', 'NeonPink', 'NeonCyan'][i % 3], 9, 6)
    M.lathe((0, 4.98, .38), [(.3, 0), (.27, .1), (.16, .24), (.03, .3)], 'Gold', 26); M.ball((0, 4.96, .38), .06, 'Iron', 10, 7)
    M.box((0, 5.5, .45), (1.7, .42, .1), 'Red', .04); M.text('FORZA!', (0, 5.5, .38), .34, 'NeonGold', .03)
    M.cyl((0, .18, -.25), (0, .3, -.25), .26, 'Red', n=26); M.cyl((0, .3, -.25), (0, .34, -.25), .2, 'Steel', n=24)
    M.solid((0, 1.5, .4), (1.0, 3, .5)); M.solid((0, .15, 0), (1.5, .3, 1.5))
    return M


@prop
def FairMallet():
    M = Mesh('FairMallet')
    M.cyl((0, 0, 0), (0, .95, 0), .025, 'WoodPale', n=10); M.cyl((-.17, 1.0, 0), (.17, 1.0, 0), .1, 'Wood', n=18)
    for s in (-1, 1):
        M.cyl((s * .15, 1.0, 0), (s * .19, 1.0, 0), .105, 'Iron', n=18)
    return M


@prop
def FairPuck():
    M = Mesh('FairPuck')
    M.box((0, 0, 0), (.24, .12, .08), 'NeonRed', .02)
    return M


@prop
def FairShoot():
    """Tiro ai barattoli: bancone, ripiani con le piramidi e i pupazzi in palio."""
    M = Mesh('FairShoot')
    M.prism(rounded(-1.7, -.8, 1.7, -.45, .1, 4), 0, 1.0, 'Yellow'); M.prism(rounded(-1.78, -.88, 1.78, -.38, .12, 4), 1.0, 1.07, 'Wood')
    M.box((0, 1.4, 1.0), (3.4, 2.8, .1), 'Blue', .02)
    for s in (-1, 1):
        M.box((s * 1.7, 1.4, .1), (.1, 2.8, 1.9), 'Blue', .02); M.box((s * 1.7, 1.4, -.82), (.14, 2.8, .1), 'Yellow', .02)
    for i in range(12):
        x0 = -1.8 + i * .3
        mt = 'Yellow' if i % 2 else 'Blue'
        for g in ([[(x0, 2.95, 1.1), (x0 + .3, 2.95, 1.1)], [(x0, 2.75, -1.15), (x0 + .3, 2.75, -1.15)]], [[(x0, 2.75, -1.15), (x0 + .3, 2.75, -1.15)], [(x0 + .04, 2.5, -1.16), (x0 + .26, 2.5, -1.16)]]):
            M.sheet(g, mt, False); M.sheet(g, mt, False, flip=True)
    M.box((0, 1.05, .74), (3.36, .06, .48), 'Wood', .01); M.box((0, 1.75, .79), (3.36, .06, .38), 'Wood', .01)
    for i in range(6):
        x = -1.35 + i * .54
        c = ['Pink', 'Orange', 'Teal', 'Purple', 'Yellow', 'Red'][i]
        M.ball((x, 1.92, .74), (.13, .15, .12), c, 14, 10); M.ball((x, 2.13, .72), (.11, .1, .1), c, 14, 10)
        for s in (-1, 1):
            M.ball((x + s * .08, 2.22, .73), (.04, .04, .03), c, 9, 6); M.ball((x + s * .04, 2.15, .62), .015, 'Black', 7, 5)
    for i in range(4):
        M.ball((-.6 + i * .16, 1.12, -.6), .05, 'White', 12, 8)
    M.box((0, 2.98, -1.0), (2.2, .4, .06), 'Black', .03); M.text('BERSAGLIO', (0, 2.98, -1.04), .28, 'NeonCyan', .03)
    M.solid((0, .53, -.6), (3.5, 1.06, .5)); M.solid((0, 1.4, .98), (3.5, 2.8, .2)); M.solid((0, .8, .72), (3.4, 1.6, .5))
    for s in (-1, 1):
        M.solid((s * 1.7, 1.4, .1), (.2, 2.8, 1.9))
    return M


@prop
def FairCan():
    M = Mesh('FairCan')
    M.lathe((0, 0, 0), [(.08, 0), (.085, .01), (.085, .185), (.08, .197), (.001, .197)], 'CarA', 22); M.lathe((0, .06, 0), [(.0865, 0), (.0865, .075)], 'White', 22); M.lathe((0, .196, 0), [(.076, 0), (.07, .003), (.001, .003)], 'Steel', 18)
    return M


def stall_(name, a, b, goods, sign, roof='tenda', tone='WoodDark'):
    """Bancarella di mercato: banco a doghe, espositore, retro con mensola, copertura diversa per ognuna, insegna intagliata."""
    M = Mesh(name)
    r = random.Random(name)
    # banco: doghe verticali irregolari, cornice, piano spesso
    for i in range(15):
        x = -1.45 + i * 2.9 / 14
        M.box((x, .43, -.52), (.195, .78 + r.uniform(-.015, .015), .045), 'WoodPale' if i % 3 else 'Wood', .008)
    for s in (-1, 1):
        for i in range(5):
            M.box((s * 1.54, .43, -.42 + i * .2), (.045, .78, .185), 'Wood' if i % 2 else 'WoodPale', .008)
    M.box((0, .07, -.545), (3.1, .1, .06), tone, .012); M.box((0, .8, -.545), (3.1, .09, .07), tone, .012)
    M.box((0, .875, .02), (3.24, .07, 1.2), tone, .02)
    # quattro pali torniti con piedino, traverse e saette
    for s in (-1, 1):
        for z, h in ((-.56, 2.28), (1.2, 2.5)):
            M.box((s * 1.6, h / 2, z), (.085, h, .085), tone, .012); M.box((s * 1.6, .06, z), (.15, .12, .15), 'Iron', .02)
        M.box((s * 1.6, 2.26, .32), (.06, .08, 1.84), tone, .01)
        M.tube([(s * 1.58, 1.9, -.54), (s * 1.3, 2.2, -.54)], .025, tone, 7)
    M.box((0, 2.22, -.56), (3.2, .08, .06), tone, .01); M.box((0, 2.46, 1.2), (3.2, .08, .06), tone, .01)
    # retro: mensole solo ai lati, in mezzo si vede la piazza dietro a chi serve
    for s in (-1, 1):
        for y, d in ((1.5, .3), (1.98, .26)):
            M.box((s * 1.16, y, 1.17), (.92, .045, d), 'Wood', .01); M.tube([(s * .74, y - .02, 1.08), (s * .74, y - .16, 1.2)], .012, 'Iron', 6)
        M.box((s * .72, 1.4, 1.22), (.05, 2.2, .05), tone, .008)
    if roof == 'tenda':
        n = 14
        for i in range(n):
            x0, x1 = -1.86 + i * 3.72 / n, -1.86 + (i + 1) * 3.72 / n
            mt = a if i % 2 else b
            g = [[(x, y, z) for x in (x0, (x0 + x1) / 2, x1)] for y, z in ((2.56, 1.46), (2.68, .95), (2.66, .35), (2.5, -.35), (2.2, -1.02))]
            M.sheet(g, mt, True); M.sheet(g, mt, True, flip=True)
            for y, z, k in ((2.2, -1.02, 1), (2.56, 1.46, -1)):
                e = [[(x0 + (x1 - x0) * u, y, z) for u in np.linspace(0, 1, 6)], [(x0 + (x1 - x0) * u, y - .1 - .1 * m.sin(m.pi * u), z - .012 * k) for u in np.linspace(0, 1, 6)]]
                M.sheet(e, mt, True); M.sheet(e, mt, True, flip=True)
        M.cyl((-1.86, 2.2, -1.02), (1.86, 2.2, -1.02), .016, 'Gold', n=8)
    else:
        # gazebo a padiglione: otto spicchi, pinnacolo dorato, mantovana smerlata
        cz, n = .32, 24
        P_ = [(1.95 * max(-1, min(1, 1.35 * m.cos(q))), cz + 1.32 * max(-1, min(1, 1.35 * m.sin(q)))) for q in np.linspace(0, TAU, n + 1)]
        for i in range(n):
            mt = a if i // 2 % 2 else b
            g = [[(p[0] * k, y, cz + (p[1] - cz) * k) for p in (P_[i], ((P_[i][0] + P_[i + 1][0]) / 2, (P_[i][1] + P_[i + 1][1]) / 2), P_[i + 1])] for k, y in ((.03, 3.5), (.22, 3.12), (.55, 2.72), (.82, 2.5), (1, 2.34))]
            M.sheet(g, mt, True); M.sheet(g, mt, True, flip=True)
            q0, q1 = P_[i], P_[i + 1]
            e = [[(q0[0] + (q1[0] - q0[0]) * u, 2.34, q0[1] + (q1[1] - q0[1]) * u) for u in np.linspace(0, 1, 5)], [(q0[0] + (q1[0] - q0[0]) * u, 2.22 - .1 * m.sin(m.pi * u), q0[1] + (q1[1] - q0[1]) * u) for u in np.linspace(0, 1, 5)]]
            M.sheet(e, mt, True); M.sheet(e, mt, True, flip=True)
        M.lathe((0, 3.44, cz), [(.09, 0), (.05, .08), (.1, .16), (.02, .34)], 'Gold', 16)
    # insegna sagomata sopra la tenda, cosi' davanti alla faccia di chi vende non c'e' niente
    zs, dy = (-1.02, .62) if roof == 'tenda' else (-1.12, .66)
    # pedana: chi serve sta un gradino piu' su
    M.box((0, .15, .84), (2.9, .3, .56), 'WoodPale', .02); M.box((0, .31, .84), (2.96, .03, .6), 'Wood', .01)
    M.prism([(x, y + dy) for x, y in ((-.86, 1.9), (.86, 1.9), (.92, 2.02), (.86, 2.14), (.5, 2.17), (0, 2.23), (-.5, 2.17), (-.86, 2.14), (-.92, 2.02))], zs - .025, zs + .025, 'Wood', 'z'); M.text(sign, (0, 2.03 + dy, zs - .04), .19, 'Cream', .014)
    for s in (-1, 1):
        M.tube([(s * .7, 1.95 + dy, zs + .03), (s * .7, 1.8 + dy, zs + .12), (s * .7, 1.62 + dy, zs + (.4 if roof == 'tenda' else .3))], .016, 'Iron', 7)
    for s in (-1, 1):
        M.cyl((s * 1.22, 2.24, -.5), (s * 1.22, 2.0, -.5), .009, 'Black', n=5); M.lathe((s * 1.22, 1.93, -.5), [(.1, 0), (.03, .08), (.015, .12)], 'Iron', 14); M.ball((s * 1.22, 1.91, -.5), .055, 'Bulb', 14, 10)
    goods(M, r)
    M.solid((0, .6, .02), (3.24, 1.2, 1.24)); M.solid((0, 1.2, 1.18), (3.2, 2.4, .2))
    return M


def crate_(M, x, z, w=.56, d=.44, y=.91, tilt=0):
    """Cassetta di listelli, inclinata verso il cliente."""
    c, s = m.cos(tilt), m.sin(tilt)
    at_ = lambda a, b, e: (x + a, y + b * c + (e + d / 2) * s, z + e * c - b * s)
    def slab(p, size, mt='WoodPale'):
        v = [at_(p[0] + i * size[0] / 2, p[1] + j * size[1] / 2, p[2] + k * size[2] / 2) for i in (-1, 1) for j in (-1, 1) for k in (-1, 1)]
        M.add(v, [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)], mt)
    slab((0, .01, 0), (w, .02, d))
    for k in (-1, 1):
        for h in (.05, .125):
            slab((0, h, k * d / 2), (w, .055, .018)); slab((k * w / 2, h, 0), (.018, .055, d))
        for q in (-1, 1):
            slab((k * (w / 2 - .02), .08, q * (d / 2 - .02)), (.03, .15, .03), 'Wood')
    return at_


def fruit_(M, p, kind, s, r):
    """Un frutto vero: sagoma, picciolo, foglia, sfumatura."""
    x, y, z = p
    n = 12
    if kind in ('mela', 'pesca', 'prugna'):
        mt = {'mela': 'Apple', 'pesca': 'Peach', 'prugna': 'Plum'}[kind]
        if kind == 'mela' and r.random() < .3:
            mt = 'AppleB'
        M.lathe((x, y - s, z), [(.001, .14 * s), (.34 * s, .02 * s), (.82 * s, .42 * s), (s, 1.02 * s), (.8 * s, 1.6 * s), (.36 * s, 1.84 * s), (.001, 1.6 * s)], mt, n)
        a = r.uniform(0, TAU); M.tube([(x, y + .6 * s, z), (x + .05 * s, y + 1.0 * s, z), (x + .14 * s * m.cos(a), y + 1.25 * s, z + .14 * s * m.sin(a))], .05 * s, 'Stem', 5)
        if r.random() < .5:
            leaf_(M, (x, y + .95 * s, z), a, .95 * s, .24 * s, .3 * s)
    elif kind in ('arancia', 'limone'):
        k = (1, .94, 1) if kind == 'arancia' else (1.28, .86, .86)
        q = r.uniform(0, m.pi)
        if kind == 'arancia':
            M.lathe((x, y - .94 * s, z), [(.001, .03 * s), (.4 * s, .08 * s), (.86 * s, .5 * s), (s, .98 * s), (.84 * s, 1.46 * s), (.38 * s, 1.84 * s), (.08 * s, 1.86 * s), (.001, 1.8 * s)], 'Citrus', n)
            M.lathe((x, y + .84 * s, z), [(.13 * s, 0), (.09 * s, .06 * s), (.001, .07 * s)], 'Greens', 6)
        else:
            prof = [(-1.32, .03), (-1.2, .15), (-1.0, .34), (-.6, .72), (0, .86), (.6, .72), (1.0, .34), (1.2, .15), (1.32, .03)]
            M.loft([[(x + s * (t * m.cos(q) - w * m.cos(a) * m.sin(q)), y + s * w * m.sin(a), z + s * (t * m.sin(q) + w * m.cos(a) * m.cos(q))) for a in [h * TAU / 11 for h in range(12)]] for t, w in prof], 'Lemon')
        if r.random() < .3:
            leaf_(M, (x, y + .8 * s, z), q, 1.1 * s, .26 * s, .3 * s)
    elif kind == 'pomodoro':
        rows = [(.001, .12), (.4, .04), (.86, .36), (1.02, .86), (.84, 1.32), (.42, 1.52), (.001, 1.38)]
        M.loft([[(x + s * w * (1 + .06 * m.cos(5 * a)) * m.cos(a), y - .8 * s + h * s, z + s * w * (1 + .06 * m.cos(5 * a)) * m.sin(a)) for a in [k * TAU / 15 for k in range(16)]] for w, h in rows], 'Tomato')
        for i in range(5):
            petal_(M, (x, y + .6 * s, z), i * TAU / 5, .55 * s, .1 * s, .14 * s, .1 * s, 'Greens')
        M.cyl((x, y + .6 * s, z), (x, y + .95 * s, z), .05 * s, 'Greens', n=5)
    elif kind == 'pera':
        a = r.uniform(0, TAU); M.lathe((x, y - s, z), [(.001, .05 * s), (.5 * s, .02 * s), (.9 * s, .4 * s), (.92 * s, .85 * s), (.6 * s, 1.4 * s), (.36 * s, 1.9 * s), (.2 * s, 2.15 * s), (.001, 2.18 * s)], 'Pear', n)
        M.tube([(x, y + 1.1 * s, z), (x + .12 * s * m.cos(a), y + 1.6 * s, z + .12 * s * m.sin(a))], .05 * s, 'Stem', 5)
    elif kind == 'uva':
        for k in range(16):
            t_ = k / 16; q = .75 * s * (1 - t_ * .8); a = k * 2.4
            M.ball((x + q * m.cos(a), y + .55 * s - .1 * s * k % 7 * .1 + (.5 - t_) * .6 * s, z + (t_ - .4) * 1.9 * s + q * .55 * m.sin(a)), .34 * s, 'Grape' if r.random() < .85 else 'Plum', 7, 5)
        M.tube([(x, y + .8 * s, z - .8 * s), (x + .05 * s, y + 1.25 * s, z - 1.0 * s)], .05 * s, 'Stem', 5); leaf_(M, (x, y + 1.0 * s, z - .8 * s), r.uniform(0, 6), .9 * s, .4 * s, .25 * s)
    elif kind == 'melanzana':
        q = r.uniform(-.4, .4)
        prof = [(-1.5, .05), (-1.3, .42), (-.7, .62), (0, .56), (.7, .42), (1.15, .32), (1.3, .05)]
        M.loft([[(x + s * (t_ * m.sin(q) + w * m.cos(a) * m.cos(q)), y + s * w * m.sin(a), z + s * (t_ * m.cos(q) - w * m.cos(a) * m.sin(q))) for a in [h * TAU / 11 for h in range(12)]] for t_, w in prof], 'Plum')
        e = (x + s * 1.1 * m.sin(q), y, z + s * 1.1 * m.cos(q)); M.ball(e, (.36 * s, .36 * s, .22 * s), 'Greens', 9, 6); M.cyl(e, (e[0] + .4 * s * m.sin(q), y + .16 * s, e[2] + .4 * s), .08 * s, 'Greens', n=6)
    elif kind == 'peperone':
        mt = r.choice(('Pepper', 'Tomato', 'Greens'))
        M.loft([[(x + s * w * (1 + .13 * m.cos(4 * a)) * m.cos(a), y - .85 * s + h * s, z + s * w * (1 + .13 * m.cos(4 * a)) * m.sin(a)) for a in [k * TAU / 16 for k in range(17)]] for w, h in ((.001, .1), (.45, .02), (.68, .3), (.82, .9), (.84, 1.4), (.6, 1.72), (.001, 1.58))], mt)
        M.tube([(x, y + .72 * s, z), (x + .06 * s, y + 1.05 * s, z), (x + .2 * s, y + 1.2 * s, z)], .09 * s, 'Greens', 6)
    else:   # insalata a rosetta
        for lay, (k, l, up) in enumerate(((7, 1.25, .5), (6, 1.0, .9), (5, .7, 1.15), (4, .4, 1.25))):
            for i in range(k):
                a = lay * .5 + i * TAU / k; petal_(M, (x, y - .55 * s, z), a, l * s, .42 * s, up * s, .16 * s, 'Lettuce' if lay < 2 else 'LettuceB')


def heap_(M, at_, r, w, d, size, kind):
    """Cassetta piena: file sfalsate e un secondo strato, ogni pezzo girato a modo suo."""
    nx, nz = max(2, int(w / size / 2.1)), max(2, int(d / size / 2.1))
    for j in range(nz):
        for i in range(nx - (j % 2)):
            a = (i - (nx - 1 - (j % 2)) / 2) * size * 2.1 + r.uniform(-.004, .004); b = (j - (nz - 1) / 2) * size * 2.05
            fruit_(M, at_(a, .035 + size * .95, b), kind, size * r.uniform(.92, 1.05), r)
    for j in range(max(1, nz - 1)):
        for i in range(max(1, nx - 2)):
            if r.random() < .75:
                a = (i - (max(1, nx - 2) - 1) / 2) * size * 2.1; b = (j - (max(1, nz - 1) - 1) / 2) * size * 2.05
                fruit_(M, at_(a, .035 + size * 2.5, b), kind, size * r.uniform(.92, 1.05), r)


def basket_(M, p, rad, h, mt='Wicker'):
    M.lathe(p, [(rad * .7, 0), (rad * .8, .02), (rad, h * .9), (rad * 1.06, h), (rad * .94, h), (rad * .7, .05), (.01, .04)], mt, 22)
    for k in range(3):
        M.lathe((p[0], p[1] + h * (.25 + .25 * k), p[2]), [(rad * (.84 + .07 * k) + .012, 0), (rad * (.86 + .07 * k) + .018, h * .08), (rad * (.85 + .07 * k), h * .16)], 'WoodPale', 22)


def board_(M, x, z, lines, tone='White'):
    """Lavagnetta a cavalletto col prezzo del giorno."""
    for s in (-1, 1):
        v = [(x - .27, 0, z + s * .2), (x + .27, 0, z + s * .2), (x + .23, .95, z + s * .02), (x - .23, .95, z + s * .02)]
        M.add(v + [(a, b, c + s * .03) for a, b, c in v], [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)], 'Wood')
    v = [(x - .215, .12, z - .215), (x + .215, .12, z - .215), (x + .185, .87, z - .075), (x - .185, .87, z - .075)]
    M.add(v, [(0, 1, 2, 3)], 'Black', False, orient=False); M.add(v, [(3, 2, 1, 0)], 'Black', False, orient=False)
    for i, q in enumerate(lines):
        M.text(q, (x, .68 - i * .2, z - .118 - i * .037), .11, tone if i else 'Yellow', .008)


@prop
def StallFruit():
    def goods(M, r):
        low, high = ('mela', 'arancia', 'pomodoro', 'limone'), ('uva', 'melanzana', 'insalata', 'peperone')
        for i, x in enumerate((-1.26, -.7, .7, 1.26)):
            q = crate_(M, x, -.28, .52, .46, .915, .32); heap_(M, q, r, .46, .4, (.046, .05, .046, .042)[i], low[i])
            q = crate_(M, x, .2, .52, .44, 1.06, .32); heap_(M, q, r, .46, .4, (.075, .07, .1, .06)[i], high[i])
            # cartellino del prezzo
            M.box((x, 1.0, -.555), (.15, .1, .012), 'White', .004); M.text(('2', '3', '2', '4')[i] + ' $', (x, 1.0, -.564), .07, 'Black', .003)
        # caschi di banane e trecce d'aglio alla traversa, angurie a terra, cesti sulla mensola
        for x in (-1.38, 1.38):
            for k in range(7):
                a = (k - 3) * .24
                M.tube([(x + .02 * a, 2.12, -.42), (x + .16 * m.sin(a), 2.0, -.42 - .05 * m.cos(a)), (x + .2 * m.sin(a), 1.82 + .02 * abs(k - 3), -.45 - .06 * m.cos(a)), (x + .13 * m.sin(a), 1.68 + .02 * abs(k - 3), -.43)], .026, 'Yellow', 8)
        for x in (-1.12, 1.12):
            M.cyl((x, 2.2, -.42), (x, 1.62, -.42), .012, 'Hay', n=6)
            for k in range(9):
                M.ball((x + .05 * (-1) ** k, 1.68 + k * .055, -.44), (.045, .04, .045), 'Cream', 10, 7)
        for x, z, s in ((-1.05, -.95, .2), (-.68, -1.0, .17), (-.88, -1.24, .18)):
            M.ball((x, s * .92, z), (s * 1.12, s, s), 'VineDark', 20, 13)
            for k in range(6):
                a = k * TAU / 6
                M.tube([(x + s * 1.125 * m.cos(u), s * .92 + s * 1.01 * m.sin(u) * m.cos(a), z + s * 1.01 * m.sin(u) * m.sin(a)) for u in np.linspace(.35, m.pi - .35, 7)], .011, 'Leaf1', 4)
        for i, c in enumerate(('Orange', 'Red', 'Yellow', 'Purple', 'Vine')):
            basket_(M, ((-1.45, -1.16, -.88, .95, 1.35)[i], 1.525, 1.15), .12, .15)
            for k in range(8):
                a = k * 2.4; M.ball(((-1.45, -1.16, -.88, .95, 1.35)[i] + .09 * (k / 8) ** .5 * m.cos(a), 1.7 + .03 * (k % 2), 1.15 + .09 * (k / 8) ** .5 * m.sin(a)), .045, c, 9, 7)
        # bilancia
        M.lathe((0, .91, -.3), [(.1, 0), (.1, .03), (.03, .06), (.03, .2), (.15, .22), (.15, .235), (.01, .235)], 'Steel', 20)
        board_(M, 1.05, -1.1, ('OGGI', 'MELE 4', 'UVA 5'))
    return stall_('StallFruit', 'FrameGreen', 'FabricCream', goods, 'FRUTTA')


@prop
def StallCheese():
    def goods(M, r):
        for x, y, rad, h, mt in ((-1.2, .91, .23, .15, 'Yellow'), (-1.2, 1.06, .2, .13, 'Hay'), (-1.18, 1.19, .15, .1, 'Cream'), (-.68, .91, .21, .2, 'HayDark'), (-.68, 1.11, .17, .11, 'Yellow')):
            M.lathe((x, y, .12), [(rad - .02, 0), (rad, .02), (rad, h - .02), (rad - .02, h), (.001, h)], mt, 30)
        for k, x in enumerate((-1.25, -.95)):
            v = [(x, .915, -.42), (x + .24, .915, -.42), (x + .12, .915, -.2)]
            M.prism([(a, c) for a, _, c in v], .915, 1.03, 'Yellow'); M.prism([(x - .008, -.43), (x + .248, -.43), (x + .24, -.415), (x, -.415)], .914, 1.032, 'Orange')
        # tagliere con affettato e pane in cesta
        M.prism(rounded(-.62, -.5, -.02, -.18, .06, 5), .912, .94, 'Wood')
        for i in range(9):
            M.cyl((-.54 + i * .055, .95 + .012 * (i % 2), -.36), (-.53 + i * .055, .956 + .012 * (i % 2), -.35), .06, 'FabricRed' if i % 2 else 'Pink', n=16)
        basket_(M, (.78, .912, -.3), .25, .16)
        for i in range(8):
            a = i * 2.1
            M.ball((.78 + .11 * m.cos(a), 1.07 + .045 * (i % 3), -.3 + .1 * m.sin(a)), (.075, .055, .13), 'Crust' if i % 2 else 'WoodPale', 14, 9)
        for i in range(5):
            M.tube([(1.06 + i * .07, .95, .32), (1.08 + i * .07, 1.2, .26), (1.1 + i * .07, 1.42, .18 + .02 * i)], .035, 'Crust', 9)
        basket_(M, (1.2, .912, .3), .22, .3)
        # vasetti di miele e olio
        for i in range(6):
            M.lathe((1.12 + i % 3 * .14, .912, -.44 + i // 3 * .15), [(.05, 0), (.055, .01), (.055, .11), (.045, .125), (.05, .13), (.05, .16), (.001, .16)], 'Orange' if i % 2 else 'Hay', 16)
        for i in range(8):
            M.lathe(((-1.5, -1.3, -1.1, -.9, .9, 1.1, 1.3, 1.5)[i], 1.525, 1.15), [(.05, 0), (.055, .02), (.055, .2), (.018, .27), (.018, .35), (.001, .36)], ['VineDark', 'FrameGreen', 'Hay'][i % 3], 14)
        # prosciutti e salami appesi
        for i, x in enumerate((-1.42, -1.14)):
            M.cyl((x, 2.2, -.35), (x, 2.02, -.35), .008, 'Hay', n=5); M.lathe((x, 1.5, -.35), [(.001, 0), (.1, .04), (.13, .16), (.1, .3), (.045, .44), (.03, .53)], 'FabricRed' if i else 'Leather', 18)
        for i in range(6):
            x = .92 + i * .11
            h = .3 + .06 * (i % 3)
            M.cyl((x, 2.2, -.35), (x, 2.04, -.35), .006, 'Hay', n=5); M.lathe((x, 2.04 - h, -.35), [(.001, 0), (.036, .03), (.04, h / 2), (.036, h - .03), (.001, h)], 'Leather' if i % 2 else 'FabricRed', 12)
        board_(M, -1.15, -1.12, ('ASSAGGI', 'GRATIS', 'O QUASI'))
    return stall_('StallCheese', 'Red', 'FabricCream', goods, 'SAPORI', 'gazebo')


def bouquet_(M, x, y, z, tone, r, n=11, rad=.17, h=.3, heart='Yellow'):
    """Mazzo in secchio: ogni colore ha il suo fiore, steli curvi e foglie vere."""
    tone, kind = {'Pink': ('Pink', 'gerbera'), 'Yellow': ('Yellow', 'girasole'), 'White': ('White', 'giglio'), 'Red': ('Rose', 'rosa'), 'Purple': ('Lilac', 'gerbera'), 'Orange': ('Tulip', 'tulipano')}[tone]
    if kind == 'girasole':
        n = max(4, n // 2)
    for k in range(n):
        a, q = k * 2.4, rad * (k / n) ** .5
        p = (x + q * m.cos(a), y + h + r.uniform(-.03, .05) - q * .35, z + q * m.sin(a))
        b = (x + q * .35 * m.cos(a), y, z + q * .35 * m.sin(a)); c = ((p[0] + b[0]) / 2 - .012 * m.cos(a), (p[1] + b[1]) / 2, (p[2] + b[2]) / 2 - .012 * m.sin(a))
        M.tube([b, c, p], .005, 'Greens', 4); bloom_(M, p, tone, kind, r.uniform(1.0, 1.25), k)
        leaf_(M, c, a + 1.1, .09, .016, .03)
    for k in range(9):
        a = k * TAU / 9 + .2
        leaf_(M, (x + rad * .45 * m.cos(a), y + h * .12, z + rad * .45 * m.sin(a)), a, rad * 1.05, .032, h * .34, 'Greens' if k % 2 else 'Lettuce')


@prop
def StallFlower():
    def goods(M, r):
        tones = ['Pink', 'Yellow', 'White', 'Red', 'Purple', 'Orange', 'NeonPink']
        for j, (y, z) in enumerate(((.91, -.33), (1.08, .02), (1.25, .37))):
            if j:
                for s in (-1, 1):
                    M.box((s * 1.02, y - .03, z), (1.12, .05, .32), 'Wood', .01); M.box((s * 1.02, (y + .88) / 2 - .02, z + .13), (1.08, y - .9, .03), 'WoodPale', .006)
            for i, x in enumerate((-1.38, -1.0, -.64, .64, 1.0, 1.38)):
                x += .06 if j % 2 else -.03
                M.lathe((x, y, z), [(.085, 0), (.115, .2), (.125, .21), (.105, .21), (.08, .03)], ['Steel', 'RoofTile', 'Teal'][(i + j) % 3], 18)
                bouquet_(M, x, y + .16, z, tones[(i * 2 + j) % 6], r, 10, .16, .24)
        # secchi a terra e cesti appesi
        for x, z, c in ((-1.2, -.95, 'Yellow'), (-.8, -1.0, 'Purple'), (-1.02, -1.28, 'Red'), (.98, -.95, 'Pink'), (1.32, -1.05, 'White')):
            M.lathe((x, 0, z), [(.13, 0), (.18, .34), (.195, .35), (.165, .35), (.12, .05)], 'Steel' if c != 'White' else 'RoofTile', 20); bouquet_(M, x, .26, z, c, r, 14, .22, .36)
        for x in (-1.3, 1.3):
            M.cyl((x, 2.2, -.45), (x, 1.86, -.45), .008, 'Iron', n=5); basket_(M, (x, 1.62, -.45), .16, .14); bouquet_(M, x, 1.7, -.45, 'Pink' if x < 0 else 'Orange', r, 12, .2, .12)
            for k in range(7):
                a = k * TAU / 7
                M.tube([(x + .15 * m.cos(a), 1.74, -.45 + .15 * m.sin(a)), (x + .22 * m.cos(a), 1.64, -.45 + .22 * m.sin(a)), (x + .21 * m.cos(a), 1.46 + .05 * (k % 3), -.45 + .21 * m.sin(a))], .01, 'Vine', 4)
    return stall_('StallFlower', 'Pink', 'White', goods, 'FIORI', 'gazebo', 'FrameGreen')


@prop
def StallBooks():
    def goods(M, r):
        tones = ['Red', 'Blue', 'Green', 'Yellow', 'Purple', 'Cream', 'Teal', 'FabricDark', 'Leather', 'Orange']

        def row(x0, x1, y, z, d=.2, top=.3):
            x = x0
            while x < x1 - .07:
                w, h = r.uniform(.028, .062), r.uniform(top * .68, top)
                mt = r.choice(tones)
                M.box((x + w / 2, y + h / 2, z), (w * .94, h, d), mt, .006); M.box((x + w / 2, y + h / 2 + .002, z + .008), (w * .7, h - .012, d - .012), 'Paper')
                if r.random() < .5:
                    M.box((x + w / 2, y + h * .72, z - d / 2 - .001), (w * .9, .02, .003), 'Gold')
                x += w + (.05 if r.random() < .06 else 0)
        # libreria a due ripiani sul banco, casse di fumetti, pile e un mappamondo
        for y in (.91, 1.24):
            M.box((-1.04, y + .315, .25), (.98, .03, .26), 'Wood', .006); row(-1.5, -.58, y, .25)
        for x in (-1.53, -.55):
            M.box((x, 1.24, .25), (.035, .66, .27), 'Wood', .006)
        for x, c in ((-1.2, 0), (-.58, 1)):
            q = crate_(M, x, -.3, .54, .42, .915, .2)
            for k in range(11):
                p = q(0, .12, -.17 + k * .034); M.box((p[0] + r.uniform(-.02, .02), p[1] + .015, p[2]), (.42, .2, .02), r.choice(tones), .004)
        for x, z, n in ((.8, -.3, 6), (1.2, -.34, 4), (1.1, .05, 7)):
            y = .912
            for k in range(n):
                h = r.uniform(.03, .055)
                with M.at(x, y + h / 2, z, r.uniform(-16, 16)):
                    M.box((0, 0, 0), (.27, h, .2), r.choice(tones), .006); M.box((.004, 0, -.004), (.268, h * .7, .2), 'Paper')
                y += h
        M.lathe((.95, .912, .42), [(.11, 0), (.1, .02), (.025, .05), (.02, .12)], 'Gold', 18); M.ball((.95, 1.19, .42), .155, 'Blue', 24, 16); M.ball((.98, 1.22, .39), (.13, .1, .13), 'Vine', 12, 8, .2, 4)
        for a, b in ((-1.58, -.76), (.76, 1.58)):
            row(a, b, 1.525, 1.17, .18, .32); row(a, b, 2.005, 1.17, .16, .22)
        for i, x in enumerate((-1.36, -1.0, 1.0, 1.36)):
            cover(M, x, 1.93, -.38, .3, .4, 200 + i)
        for x, z in ((-1.1, -.98), (-.55, -1.02)):
            q = crate_(M, x, z, .5, .4, .02)
            row(x - .22, x + .22, .05, z, .24, .27)
        board_(M, 1.1, -1.12, ('USATI', '3 A 5', 'GIALLI'))
    return stall_('StallBooks', 'Blue', 'FabricCream', goods, 'LIBRI')


# ---------------------------------------------------------------- 0.14: prati, aiuole, cartone, carretto coperto, cose da raccattare
def petal_(M, o, a, l, w, up, droop, tone, side=0.):
    """Un petalo: stretto alla base, largo e arrotondato, con la punta che ricade."""
    c, s = m.cos(a), m.sin(a)
    f = lambda q, x, y: (o[0] + c * q - s * x, o[1] + y, o[2] + s * q + c * x)
    v = [f(0, 0, 0), f(l * .45, -w, up * .8), f(l * .45, w, up * .8), f(l * .85, -w * .72, up - droop * .5), f(l * .85, w * .72, up - droop * .5), f(l, 0, up - droop), f(l * .55, 0, up * .55)]
    F = [(0, 1, 6), (0, 6, 2), (1, 3, 6), (6, 4, 2), (3, 5, 6), (6, 5, 4)]
    M.add(v, F + [g[::-1] for g in F], tone, True, orient=False)


def corolla_(M, x, y, z, tone, s=1., kind=0, a0=0., lite=False):
    """Fiore di campo: margherita a petali tondi, papavero a coppa o spiga."""
    if kind == 2:
        for k in range(4):
            M.ball((x, y + k * .028 * s, z), (.02 * s * (1.1 - k * .2), .02 * s, .02 * s * (1.1 - k * .2)), tone, 5, 4)
        return
    if lite:   # nei prati: petali a rombo in una maglia sola
        n, l, w = (6, .058, .021) if kind == 0 else (4, .054, .034); v = [(x, y + .004, z)]; F = []
        for i in range(n):
            a = a0 + i * TAU / n; c, q = m.cos(a), m.sin(a); k = len(v); up = .006 if kind == 0 else .028
            v += [(x + s * (.6 * l * c - w * q), y + up * s, z + s * (.6 * l * q + w * c)), (x + s * l * c, y + up * .6 * s, z + s * l * q), (x + s * (.6 * l * c + w * q), y + up * s, z + s * (.6 * l * q - w * c))]
            F += [(0, k, k + 1, k + 2)]
        M.add(v, F + [f[::-1] for f in F], tone, False, orient=False); M.ball((x, y + .01 * s, z), (.016 * s, .011 * s, .016 * s), 'Yellow' if kind == 0 else 'Black', 5, 3)
        return
    n = 7 if kind == 0 else 4
    for i in range(n):
        a = a0 + i * TAU / n
        if kind == 0:
            petal_(M, (x, y, z), a, .056 * s, .016 * s, .008 * s, .008 * s, tone)
        else:
            petal_(M, (x, y - .008 * s, z), a, .05 * s, .03 * s, .034 * s, -.004 * s, tone)
    M.ball((x, y + .01 * s, z), (.017 * s, .012 * s, .017 * s), 'Yellow' if kind == 0 else 'Black', 6, 4)


def bloom_(M, p, tone, kind, s=1., a0=0.):
    """Fiore da mazzo: rosa a spirale, tulipano, gerbera doppia, girasole, giglio."""
    x, y, z = p
    if kind == 'rosa':
        for lay, (n, l, w, up) in enumerate(((3, .024, .016, .05), (4, .036, .024, .046), (5, .052, .03, .034))):
            for i in range(n):
                petal_(M, (x, y, z), a0 + lay * .7 + i * TAU / n, l * s, w * s, up * s, (-.004 + .008 * lay) * s, tone)
        M.ball((x, y - .004 * s, z), (.017 * s, .02 * s, .017 * s), 'Greens', 7, 5)
    elif kind == 'tulipano':
        M.lathe((x, y - .015 * s, z), [(.004 * s, 0), (.028 * s, .012 * s), (.034 * s, .035 * s), (.027 * s, .066 * s), (.02 * s, .064 * s), (.024 * s, .034 * s), (.001, .016 * s)], tone, 9)
        for i in range(3):
            petal_(M, (x, y - .01 * s, z), a0 + i * TAU / 3, .034 * s, .022 * s, .078 * s, 0, tone)
    elif kind == 'girasole':
        for lay in (0, 1):
            for i in range(12):
                petal_(M, (x, y - .004 * lay, z), a0 + (i + .5 * lay) * TAU / 12, (.1 - .008 * lay) * s, .015 * s, .01 * s, .012 * s, 'Yellow')
        M.ball((x, y + .006 * s, z), (.043 * s, .018 * s, .043 * s), 'Bark', 12, 6)
    elif kind == 'giglio':
        for i in range(6):
            petal_(M, (x, y, z), a0 + i * TAU / 6, .075 * s, .017 * s, .042 * s, .03 * s, tone)
        for i in range(4):
            a = a0 + i * TAU / 4; M.cyl((x, y, z), (x + .02 * m.cos(a) * s, y + .05 * s, z + .02 * m.sin(a) * s), .002, 'Yellow', n=3)
    else:
        for lay, (n, l) in enumerate(((11, .062), (9, .046), (7, .03))):
            for i in range(n):
                petal_(M, (x, y + .004 * lay, z), a0 + lay * .3 + i * TAU / n, l * s, .0105 * s, (.008 + .006 * lay) * s, (.01 - .005 * lay) * s, tone)
        M.ball((x, y + .014 * s, z), (.016 * s, .012 * s, .016 * s), 'Yellow', 8, 5)


def leaf_(M, o, a, l, w, up, tone='Greens'):
    petal_(M, o, a, l, w, up, l * .35, tone)


def tuft_(M, x, y, z, r, h=.26, n=7, mt='Vine', w=1.):
    """Ciuffo: lame ricurve a sezione triangolare, visibili da ogni lato."""
    for k in range(n):
        a = r.uniform(0, TAU); l = h * r.uniform(.6, 1.15); d = l * r.uniform(.25, .6)
        bx, bz = x + r.uniform(-.06, .06), z + r.uniform(-.06, .06)
        u, v = (m.cos(a), m.sin(a)), (-m.sin(a) * .013 * w, m.cos(a) * .013 * w)
        mx, mz = bx + u[0] * d * .35, bz + u[1] * d * .35
        p = [(bx - v[0], y - .02, bz - v[1]), (bx + v[0], y - .02, bz + v[1]), (mx - v[0] * .8, y + l * .62, mz - v[1] * .8), (mx + v[0] * .8, y + l * .62, mz + v[1] * .8), (bx + u[0] * d, y + l, bz + u[1] * d)]
        M.add(p, [(0, 1, 3, 2), (2, 3, 4), (2, 3, 1, 0), (4, 3, 2)], mt, True, orient=False)


WILD = (('White', 0), ('Yellow', 0), ('Red', 1), ('Purple', 2), ('Pink', 0), ('Blue', 2))


def meadow(name, spots, seed=1, ok=lambda x, z, y=None: True):
    """Erba alta e fiori a macchie su una zona di prato; spots = (x, y, z, forza)."""
    M = Mesh(name)
    r = random.Random(seed)
    for x, y, z, k, *wild in spots:
        q = noise.noise(Vector((x * .11, z * .11, 3)))
        tuft_(M, x, y, z, r, .15 + .13 * k + .08 * max(0, q), 6 + int(3 * k), r.choice(['Vine', 'Vine', 'VineDark', 'Leaf1']))
        if wild and q < .1:   # sulle pendici il suolo e' mosso: niente vicini alla stessa quota
            continue
        if q > -.02:   # macchia: erba piu' fitta attorno ai fiori
            for i in range(2):
                tx, tz = x + r.uniform(-.5, .5), z + r.uniform(-.5, .5)
                if not ok(tx, tz, y):
                    continue
                tuft_(M, tx, y, tz, r, .14 + .1 * r.random(), 5, r.choice(['Vine', 'Leaf1', 'VineDark']))
        if q > -.02 and r.random() < .62 + q or r.random() < .06:
            c, kind = WILD[int((noise.noise(Vector((x * .05, z * .05, 21))) + 1) * 3 * .999) % 6 if r.random() < .75 else r.randrange(6)]
            for i in range(r.randint(1, 4)):
                fx, fz, h = x + r.uniform(-.42, .42), z + r.uniform(-.42, .42), r.uniform(.14, .28)
                if not ok(fx, fz, y):
                    continue
                M.cyl((fx, y - .02, fz), (fx, y + h, fz), .005, 'Vine', n=3, caps=False); corolla_(M, fx, y + h, fz, c, r.uniform(1.0, 1.5), kind, r.random(), True)
    return M


def bed_(name, w, d, seed, curved=False):
    """Aiuola in pietra piena di fiori: cordolo, terra bombata, fiori alti dietro e bassi sul bordo."""
    M = Mesh(name)
    r = random.Random(seed)
    poly = rounded(-w / 2, -d / 2, w / 2, d / 2, min(w, d) * (.49 if curved else .22), 8)
    M.prism(poly, 0, .3, 'Stone'); M.prism([(x * 1.03, z * 1.05) for x, z in poly], .26, .34, 'Curb'); M.prism([(x * .9, z * (.8 if d < 1.5 else .9)) for x, z in poly], .3, .375, 'Soil')
    n = int(w * d * 62)
    for i in range(n):
        x, z = r.uniform(-w / 2, w / 2), r.uniform(-d / 2, d / 2)
        e = max(abs(x) / (w / 2), abs(z) / (d / 2)) if not curved else m.hypot(x / (w / 2), z / (d / 2))
        if e > .82:
            continue
        h = .16 + .3 * (1 - e) + r.uniform(0, .08)
        if i % 3 == 0:
            tuft_(M, x, .37, z, r, h * .8, 6, r.choice(['Vine', 'Leaf0', 'VineDark']))
            continue
        c, kind = WILD[(int((x + w / 2) / max(.6, w / 5)) + seed) % 6]
        M.cyl((x, .36, z), (x, .37 + h, z), .006, 'Vine', n=3, caps=False); corolla_(M, x, .37 + h, z, c, 1.75, kind, r.random())
    M.solid((0, .25, 0), (w, .5, d))
    return M


# ---------------------------------------------------------------- 0.16: la vita dietro ai palazzi
@prop
def BoxAuto():
    """Tre garage in fila col tetto di lamiera, una saracinesca mezza alzata."""
    M = Mesh('BoxAuto')
    M.box((0, 1.2, 2.55), (8.6, 2.4, .16), 'Stone', .02)
    for x in (-4.3, -1.43, 1.43, 4.3):
        M.box((x, 1.2, .1 + 1.2), (.18, 2.4, 2.6), 'Stone', .02)
    M.box((0, 2.48, 1.2), (8.9, .14, 3.1), 'StoneDark', .02)
    for i in range(30):
        M.cyl((-4.35 + i * .3, 2.6, -.38), (-4.35 + i * .3, 2.6, 2.8), .07, 'Rust' if i % 7 == 3 else 'Steel', n=6)
    for k, (x, up, c) in enumerate(((-2.87, 0, 'Teal'), (0, .9, 'FabricRed'), (2.87, 0, 'FrameGreen'))):
        for j in range(int((2.3 - up) / .17)):
            M.box((x, up + .09 + j * .17, .04), (2.62, .155, .05), c, .012)
        M.box((x, up + .3, 0), (.3, .06, .05), 'Iron', .01)
    M.box((0, 1.1, 2.3), (2.4, 2.1, .1), 'Black'); M.cyl((-.5, .33, .9), (-.5, .33, 1.2), .33, 'Rubber', n=18); M.box((.5, .3, 1.3), (.6, .6, .5), 'WoodPale', .02)
    M.solid((0, 1.25, 1.25), (8.8, 2.5, 2.7))
    return M


@prop
def Legnaia():
    """Catasta di ciocchi sotto una tettoia."""
    M = Mesh('Legnaia'); r = random.Random(6)
    for s in (-1, 1):
        for z, h in ((-.35, 1.9), (.45, 2.2)):
            M.box((s * 1.3, h / 2, z), (.09, h, .09), 'WoodDark', .01)
    M.add([(-1.55, 1.86, -.6), (1.55, 1.86, -.6), (1.55, 2.28, .7), (-1.55, 2.28, .7), (-1.55, 1.92, -.6), (1.55, 1.92, -.6), (1.55, 2.34, .7), (-1.55, 2.34, .7)], [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)], 'RoofTile')
    for j in range(8):
        for i in range(13 - j % 2):
            x, y, w = -1.14 + i * .19 + (j % 2) * .095, .1 + j * .165, r.uniform(.078, .096)
            M.cyl((x, y, -.32 + r.uniform(-.04, .04)), (x, y, .34 + r.uniform(-.04, .04)), w, 'Bark', n=9); M.cyl((x, y, -.365), (x, y, -.33), w * .9, 'WoodPale', n=9)
    M.cyl((.9, 0, -.9), (.9, .5, -.9), .24, 'Bark', n=14); M.cyl((.9, .5, -.9), (.9, .505, -.9), .23, 'WoodPale', n=14); M.cyl((.86, .48, -.9), (1.2, 1.0, -.9), .02, 'Wood', n=7); M.box((.88, .54, -.9), (.05, .16, .12), 'Steel', .01)
    M.solid((0, .9, 0), (2.8, 1.8, 1.0))
    return M


@prop
def Stendino():
    """Panni stesi fra due pali a T, cesta e mollette."""
    M = Mesh('Stendino'); r = random.Random(8)
    for s in (-1, 1):
        M.cyl((s * 2.4, 0, 0), (s * 2.4, 2.05, 0), .045, 'Steel', n=9); M.cyl((s * 2.4, 2.0, -.5), (s * 2.4, 2.0, .5), .03, 'Steel', n=8)
    for z in (-.42, 0, .42):
        M.tube([(-2.4 + 4.8 * u, 2.0 - .1 * m.sin(m.pi * u), z) for u in np.linspace(0, 1, 9)], .006, 'White', 4)
        x = -2.1
        while x < 1.9:
            w, h = r.uniform(.45, .95), r.uniform(.6, 1.15); y = 1.99 - .1 * m.sin(m.pi * (x + w / 2 + 2.4) / 4.8)
            g = [[(x + w * u, y - h * v, z + .05 * m.sin(u * 7 + x) * v) for u in np.linspace(0, 1, 6)] for v in np.linspace(0, 1, 5)]
            c = r.choice(['White', 'FabricCream', 'FabricBlue', 'FabricRed', 'FabricGreen', 'Yellow']); M.sheet(g, c, True); M.sheet(g, c, True, flip=True)
            for u in (.1, .9):
                M.box((x + w * u, y + .01, z), (.02, .07, .03), 'WoodPale')
            x += w + r.uniform(.08, .3)
    basket_(M, (1.7, 0, -.95), .3, .3); M.ball((1.7, .3, -.95), (.24, .1, .22), 'White', 12, 7, .15, 2)
    for s in (-1, 1):
        M.solid((s * 2.4, 1, 0), (.12, 2, .12))
    return M


@prop
def Altalena():
    """Altalena doppia e scivolo per i bambini del cortile."""
    M = Mesh('Altalena')
    for s in (-1, 1):
        for z in (-.9, .9):
            M.cyl((s * 1.6, 0, z), (s * 1.4, 2.4, 0), .05, 'Red', n=9)
    M.cyl((-1.5, 2.4, 0), (1.5, 2.4, 0), .05, 'Yellow', n=10)
    for x, sw in ((-.65, .18), (.65, -.1)):
        for q in (-.2, .2):
            M.cyl((x + q, 2.4, 0), (x + q, .55, sw), .01, 'Iron', n=5)
        M.box((x, .54, sw), (.48, .04, .2), 'WoodPale', .015)
    g = [[(3.2 + x, y, z) for x in (-.26, -.22, .22, .26)] for y, z in ((1.7, .9), (1.65, .5), (1.1, -.2), (.5, -.95), (.22, -1.45), (.2, -1.8))]
    M.sheet(g, 'Steel', True); M.sheet(g, 'Steel', True, flip=True)
    for s in (-1, 1):
        M.tube([(3.2 + s * .27, y + .12, z) for y, z in ((1.7, .9), (1.65, .5), (1.1, -.2), (.5, -.95), (.22, -1.45), (.2, -1.8))], .03, 'Blue', 7); M.cyl((3.2 + s * .26, 0, 1.35), (3.2 + s * .26, 2.3, .95), .035, 'Blue', n=8)
    for i in range(6):
        M.cyl((2.94, .25 + i * .27, 1.31 - i * .047), (3.46, .25 + i * .27, 1.31 - i * .047), .02, 'Blue', n=6)
    M.solid((0, 1.2, 0), (3.4, 2.4, .3)); M.solid((3.2, .9, -.2), (.6, 1.8, 3))
    return M


@prop
def Campetto():
    """Mezzo campo da cortile: porta con la rete, canestro storto, righe a gesso."""
    M = Mesh('Campetto')
    M.prism(rounded(-4, -3.2, 4, 3.2, .3, 4), 0, .03, 'Lot')
    for a, b in (((-3.7, -2.9), (3.7, -2.9)), ((-3.7, 2.9), (3.7, 2.9)), ((-3.7, -2.9), (-3.7, 2.9)), ((3.7, -2.9), (3.7, 2.9))):
        M.box(((a[0] + b[0]) / 2, .034, (a[1] + b[1]) / 2), (abs(a[0] - b[0]) + .07, .006, abs(a[1] - b[1]) + .07), 'Line')
    M.tube([(1.1 * m.cos(a), .038, -2.9 + 1.4 + 1.1 * m.sin(a)) for a in np.linspace(0, TAU, 31)], .02, 'Line', 4)
    M.tube([(-1.5, 0, 2.7), (-1.5, 2.0, 2.7), (1.5, 2.0, 2.7), (1.5, 0, 2.7)], .05, 'White', 9)
    for i in range(13):
        x = -1.5 + i * .25; M.tube([(x, 2.0, 2.7), (x, 1.7, 3.05), (x, 0, 3.15)], .006, 'White', 3)
    for y in (.3, .7, 1.1, 1.5):
        M.cyl((-1.5, y, 3.1), (1.5, y, 3.1), .006, 'White', n=3)
    M.cyl((-3.4, 0, -2.6), (-3.4, 3.2, -2.6), .06, 'Steel', n=9); M.box((-3.1, 3.05, -2.4), (.08, .8, 1.1), 'White', .01); M.tube([(-2.8 + .22 * m.cos(a), 2.8, -2.4 + .22 * m.sin(a)) for a in np.linspace(0, TAU, 17)], .015, 'Orange', 6)
    M.solid((0, 1.0, 3.12), (3.1, 2.0, .06)); [M.solid((s * 1.5, 1.0, 2.9), (.1, 2.0, .45)) for s in (-1, 1)]; M.solid((-3.4, 1.5, -2.6), (.14, 3, .14))
    return M


@prop
def Pergola():
    """Pergola con glicine, tavolata e panche: la domenica del cortile."""
    M = Mesh('Pergola'); r = random.Random(10)
    for x in (-2, 2):
        for z in (-1.3, 1.3):
            M.box((x, 1.2, z), (.13, 2.4, .13), 'WoodDark', .015); M.tube([(x + .08 * m.cos(q * 6), q * 2.4, z + .08 * m.sin(q * 6)) for q in np.linspace(0, 1, 15)], .022, 'Vine', 5)
    for z in (-1.3, 1.3):
        M.box((0, 2.42, z), (4.6, .13, .1), 'WoodDark', .01)
    for i in range(9):
        M.box((-2.1 + i * .525, 2.52, 0), (.07, .1, 3.3), 'Wood', .01)
    for i in range(46):
        x, z = r.uniform(-2.2, 2.2), r.uniform(-1.6, 1.6); M.ball((x, 2.6 + r.uniform(0, .12), z), (r.uniform(.16, .3), .1, r.uniform(.16, .3)), r.choice(['Leaf1', 'Vine', 'Leaf0']), 9, 6, .15, i)
        if i % 2:
            for k in range(6):
                M.ball((x + r.uniform(-.03, .03), 2.45 - k * .06, z + r.uniform(-.03, .03)), .055 - k * .006, 'Lilac', 6, 5)
    M.box((0, .74, 0), (2.7, .06, .8), 'Wood', .015)
    for s in (-1, 1):
        M.box((s * 1.1, .36, 0), (.08, .72, .6), 'WoodDark', .01); M.box((0, .44, s * .75), (2.5, .05, .28), 'WoodPale', .015)
        for q in (-1, 1):
            M.box((q * 1.0, .21, s * .75), (.07, .42, .22), 'WoodDark', .01)
    M.sheet([[(x, .775, -.3), (x, .775, .3)] for x in (-1.0, 1.0)], 'FabricRed', False); M.sheet([[(x, .775, -.3), (x, .775, .3)] for x in (-1.0, 1.0)], 'FabricRed', False, flip=True)
    M.lathe((-.4, .775, .05), [(.05, 0), (.055, .02), (.055, .2), (.018, .27), (.018, .35), (.001, .36)], 'VineDark', 12); basket_(M, (.35, .775, 0), .18, .11)
    for i in range(6):
        fruit_(M, (.35 + .09 * m.cos(i * 2.1), .9, .09 * m.sin(i * 2.1)), 'mela', .045, r)
    M.solid((0, .4, 0), (2.7, .8, 1.8))
    for x in (-2, 2):
        for z in (-1.3, 1.3):
            M.solid((x, 1.2, z), (.16, 2.4, .16))
    return M


@prop
def Baracca():
    """Capanno degli attrezzi con carriola, zappa e bidoni."""
    M = Mesh('Baracca'); r = random.Random(12)
    for i in range(12):
        for z in (-1, 1):
            if z < 0 and 4 <= i <= 7:
                continue
            M.box((-1.21 + i * .22, 1.05, z * .95), (.205, 2.1 + r.uniform(-.03, .03), .045), 'WoodDark' if i % 3 == 0 else 'Wood', .008)
    for s in (-1, 1):
        for i in range(9):
            M.box((s * 1.32, 1.05, -.88 + i * .22), (.045, 2.1, .205), 'Wood' if i % 2 else 'WoodDark', .008)
    M.box((.0, .98, -.96), (.86, 1.94, .05), 'FrameGreen', .01); M.ball((.32, .95, -1.0), .03, 'Iron', 9, 6)
    M.prism([(-1.65, 2.05), (0, 2.75), (1.65, 2.05), (1.65, 2.13), (0, 2.85), (-1.65, 2.13)], -1.25, 1.25, 'RoofTile', 'z'); M.prism([(-1.3, 2.05), (0, 2.66), (1.3, 2.05)], -.93, .93, 'Wood', 'z')
    M.cyl((1.55, .02, -.7), (1.42, 1.5, -.7), .018, 'WoodPale', n=6); M.box((1.55, .05, -.72), (.05, .1, .2), 'Iron', .005)
    M.loft([[(x * w - 1.0, y, z * w - 1.75) for x, z in ((-.45, -.35), (.45, -.35), (.45, .35), (-.45, .35), (-.45, -.35))] for y, w in ((.35, .6), (.7, 1.0))], 'Green', False); M.cyl((-1.55, .17, -1.79), (-1.55, .17, -1.71), .17, 'Rubber', n=16)
    for s in (-1, 1):
        M.cyl((-1.5, .3, -1.75 + s * .1), (-.1, .55, -1.75 + s * .28), .02, 'WoodPale', n=6)
    M.solid((0, 1.2, 0), (2.8, 2.4, 2.1))
    return M


@prop
def FlowerBed():
    return bed_('FlowerBed', 2.6, 1.0, 3)


@prop
def FlowerRound():
    return bed_('FlowerRound', 2.2, 2.2, 8, True)


@prop
def CarrettoTelo():
    """Il carretto dello zio sotto un telo: in attesa di essere rimesso in sesto."""
    M = Mesh('CarrettoTelo')
    r = random.Random(4)

    def edge(u, k):
        a = u * TAU
        x, z = max(-1, min(1, 1.32 * m.cos(a))), max(-1, min(1, 1.32 * m.sin(a)))
        w = 1 + (.05 * m.sin(a * 9) + .035 * m.sin(a * 14 + 1)) * k
        return x * w, z * w
    rings = []
    for y, sx, sz, k in ((.12, 1.02, .66, 1), (.35, .98, .62, .9), (.62, .92, .56, .6), (.8, .87, .5, .25), (.86, .8, .44, .1), (.93, .5, .3, .0), (1.02, .22, .16, 0), (1.03, .001, .001, 0)):
        rings.append([(edge(u, k)[0] * sx, y + .03 * k * m.sin(u * TAU * 5), edge(u, k)[1] * sz) for u in np.linspace(0, 1, 49)])
    M.sheet(rings, 'FabricGreen', True); M.sheet([[(x * .985, y - .008, z * .985) for x, y, z in q] for q in rings], 'FabricGreen', True, flip=True)
    for s in (-1, 1):
        M.tube([(s * .55, y, z) for y, z in ((.2, -.7), (.6, -.63), (.86, -.5), (.95, 0), (.86, .5), (.6, .63), (.2, .7))], .012, 'Hay', 6)
        for z in (-.42, .42):
            M.box((s * .8, .08, z), (.07, .16, .07), 'WoodDark')
    with M.at(.05, 0, -.68, 0):
        M.box((0, .5, 0), (.62, .3, .025), 'CardboardDark', .01); M.text('VENDESI 500', (0, .5, -.018), .1, 'FabricDark', .006)
    M.solid((0, .5, 0), (1.9, 1.0, 1.25))
    return M


@prop
def CanFlat():
    """Lattina schiacciata col piede."""
    M = Mesh('CanFlat')
    rings = []
    for k, (y, s) in enumerate(((0, .9), (.004, 1.06), (.012, .94), (.017, 1.08), (.024, .95), (.03, 1.02), (.034, .86))):
        rings.append([((.036 * s + .003 * m.sin(a * 3 + k)) * m.cos(a) + .004 * k, y + .003 * m.sin(a * 2 + k), (.031 * s + .003 * m.cos(a * 4 + k * 2)) * m.sin(a)) for a in [i * TAU / 20 for i in range(21)]])
    M.sheet(rings, 'Blue', True); M.sheet(rings, 'Blue', True, flip=True)
    M.lathe((.024, .031, 0), [(.031, 0), (.03, .004), (.001, .004)], 'Chrome', 16); M.ball((.02, .036, .004), (.01, .002, .006), 'Steel', 8, 5)
    return M


@prop
def CanBent():
    """Lattina piegata in due, stesa a terra."""
    M = Mesh('CanBent')
    rings = []
    for k in range(9):
        u = k / 8
        s = 1 - .55 * m.exp(-((u - .5) / .16) ** 2)
        b = .5 - abs(u - .5)
        rings.append([((u - .5) * .112, .031 + .031 * s * m.sin(a) - .006 * (s < .7), .033 * m.cos(a) + b * .05) for a in [i * TAU / 18 for i in range(19)]])
    M.sheet(rings, 'Green', True); M.sheet(rings, 'Green', True, flip=True)
    for q, z in ((-1, 0), (1, 0)):
        M.cyl((q * .056, .031, z), (q * .059, .031, z), .029, 'Chrome', n=16)
    return M


@prop
def Cicca():
    """Sigaretta quasi intera, persa sul marciapiede."""
    M = Mesh('Cicca')
    M.cyl((-.042, .009, 0), (.014, .009, 0), .0085, 'White', n=12); M.cyl((.014, .009, 0), (.042, .009, 0), .0088, 'Orange', n=12); M.cyl((.013, .009, 0), (.0155, .009, 0), .0091, 'Gold', n=12); M.cyl((-.0425, .009, 0), (-.042, .009, 0), .0075, 'HayDark', n=10)
    return M


@prop
def Pacchetto():
    """Pacchetto mezzo pieno, accartocciato."""
    M = Mesh('Pacchetto')
    M.box((0, .013, 0), (.058, .024, .088), 'Red', .004); M.box((0, .0135, .026), (.0585, .0245, .02), 'White', .002); M.box((0, .026, -.012), (.03, .002, .026), 'Gold', .003)
    for i in range(3):
        M.cyl((-.016 + i * .016, .013, .04), (-.016 + i * .016, .013, .06 + .008 * (i % 2)), .0042, 'Orange', n=8)
    return M


@prop
def FairPole():
    """Pennone del luna park con bandierine e lampada."""
    M = Mesh('FairPole')
    M.lathe((0, 0, 0), [(.22, 0), (.2, .1), (.06, .16), (.045, 4.6)], 'White', 16)
    for i in range(9):
        M.tube([(.05 * m.cos(a + i * .9), .3 + i * .48 + .04 * j, .05 * m.sin(a + i * .9)) for j, a in enumerate(np.linspace(0, 5, 9))], .012, 'Red', 5)
    M.ball((0, 4.7, 0), .13, 'Bulb', 16, 11); M.lathe((0, 4.82, 0), [(.16, 0), (.02, .12)], 'Gold', 16)
    M.add([(0, 5.6, 0), (0, 5.2, 0), (.7, 5.36, .05)], [(0, 1, 2), (2, 1, 0)], 'Red', False, orient=False); M.cyl((0, 4.8, 0), (0, 5.65, 0), .015, 'Gold', n=6)
    return M


@prop
def Bougainvillea():
    """Cascata di fiori che scende da un muro; attacco in alto a (0,0,0), rivolta a -z."""
    M = Mesh('Bougainvillea')
    r = random.Random(6)
    for i in range(9):
        x = -1.2 + i * .3
        L_ = r.uniform(.7, 2.0)
        for j in range(int(L_ / .16)):
            y = .1 - j * .16
            s = r.uniform(.1, .19)
            M.ball((x + r.gauss(0, .08), y, -.12 - .1 * m.sin(j * .5) - r.random() * .05), (s * 1.2, s, s * .7), r.choice(['Pink', 'FabricRed', 'Leaf0', 'Leaf2', 'Pink', 'Purple']) if j else 'Leaf2', 8, 6, .2, i * 20 + j)
    return M


@prop
def StringLights():
    M = Mesh('StringLights')
    p = [(-4 + i * .5, -.35 * abs(m.sin(i * m.pi / 4)), 0) for i in range(17)]
    M.tube(p, .012, 'Black', 5)
    for i, q in enumerate(p[1:-1]):
        M.ball((q[0], q[1] - .08, q[2]), .06, ['Bulb', 'NeonPink', 'Bulb', 'NeonCyan'][i % 4], 11, 8)
    return M


@prop
def ParkingLot():
    """Sei stalli lungo x: piazzola in asfalto chiaro con cordolo, fermaruota e aiuole di testa."""
    M = Mesh('ParkingLot')
    M.prism(rounded(-9.6, -3.4, 9.6, 3.4, .7, 5), -.1, .05, 'Curb'); M.prism(rounded(-9.35, -3.5, 9.35, 3.15, .5, 5), -.1, .062, 'Lot')
    for i in range(7):
        M.box((-8.4 + i * 2.8, .066, 0), (.1, .006, 5), 'Line')
    for i in range(6):
        M.prism([(-.8, 0), (.8, 0), (.7, .13), (-.7, .13)], 2.3, 2.5, 'Yellow', 'z') if False else M.box((-7 + i * 2.8, .12, 2.5), (1.5, .13, .2), 'Yellow', .05)
        for k in (-.45, .15):
            M.box((-7 + i * 2.8 + k + .15, .12, 2.5), (.22, .134, .204), 'Black', .05)
    return M


@prop
def TreeBed():
    """Aiuola quadrata per gli alberi di strada: cordolo in pietra, terra e griglia in ghisa."""
    M = Mesh('TreeBed')
    for s in (-1, 1):
        kit.Mesh.box(M, (s * .56, .03, 0), (.13, .16, 1.25), 'StoneDark', .025); kit.Mesh.box(M, (0, .03, s * .56), (1.0, .16, .13), 'StoneDark', .025)
    kit.Mesh.box(M, (0, .02, 0), (1.05, .06, 1.05), 'Soil')
    for i in range(9):
        z = -.44 + i * .11
        for s in (-1, 1) if abs(z) < .26 else (0,):
            kit.Mesh.box(M, (s * .37, .058, z), (.3 if s else 1.0, .016, .035), 'Iron')
    return M


@prop
def Stoop():
    """Gradini in pietra sotto le porte sulle strade in salita; la parte che non serve resta interrata."""
    M = Mesh('Stoop')
    M.box((0, -.9, -.32), (1.7, 1.8, .7), 'Stone', .04)
    for i in range(6):
        M.box((0, -.9 - (i + 1) * .19, -.7 - i * .27), (1.7, 1.8, .3), 'StoneDark' if i % 2 else 'Stone', .03)
    return M


@prop
def Waterfall():
    """Cascata a tre salti fra le rocce. Coordinate del mondo: nasce dalla gola a sud della baia."""
    M = Mesh('Waterfall')
    X = terrain.FALL
    # asse: (z, y, mezza larghezza)
    ax = STREAM
    path = spline(ax, 4)
    sway = lambda z: .9 * m.sin(z * .32)
    v, f, uvs = [], [], []
    n, run = 18, 0
    for j, (z, y, w) in enumerate(path):
        if j:
            run += m.dist((z, y), path[j - 1][:2])
        fall = 0 if j in (0, len(path) - 1) else min(1, abs(path[j + 1][1] - path[j - 1][1]) / (abs(path[j + 1][0] - path[j - 1][0]) + .3) / 2)
        for i in range(n + 1):
            u = i / n * 2 - 1
            # il velo si divide in lingue: bordi piu' bassi, creste verticali
            k = .22 * m.sin(i * 1.9 + 1) + .12 * m.sin(i * 4.1 + z)
            v.append((X + sway(z) + u * w * (1 + .05 * m.sin(z * 2 + i)), y + .3 * (1 - u * u) + .1 * k, z + fall * (.35 * (1 - u * u) + k)))
            uvs.append((u * w * .22, -run * .12))
    f = [(j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i) for j in range(len(path) - 1) for i in range(n)]
    for q in (f, [t_[::-1] for t_ in f]):
        M.add(v, q, 'Fall', True, orient=False, uvs=[[uvs[i] for i in t_] for t_ in q])
    # pietre: sponde, denti sotto ogni salto, scogli nella pozza
    r = random.Random(3)
    for z, y, w in [q for q in path[2::3] if q[0] > -140]:
        for s in (-1, 1):
            q = r.uniform(1.3, 2.3)
            M.ball((X + sway(z) + s * (w + q * .62), y - q * .3, z + r.uniform(-.4, .4)), (q, q * r.uniform(.75, 1.1), q), 'Rock' if r.random() < .7 else 'RockDark', 11, 8, .26, r.randrange(99))
    for z, y in ((-69.2, 9.9), (-63.6, 4.3), (-56.2, -1.4)):
        for i in range(5 if y > 0 else 8):
            q = r.uniform(.35, .75)
            M.ball((X + sway(z) + r.uniform(-3.6, 3.6), y, z + .4), (q, q * .8, q), 'RockDark', 10, 7, .25, r.randrange(99))
    for i in range(11):
        a = m.pi * i / 10
        q = r.uniform(.6, 1.4)
        M.ball((X + 9.4 * m.cos(a), -1.7, -56.4 + 4.2 * m.sin(a) * (1 if i % 2 else .6)), (q, q * .8, q), 'Rock', 11, 8, .26, i)
    # sponde: la roccia scende fino all'acqua e copre l'argine
    for s in (-1, 1):
        for i in range(7):
            q = r.uniform(1.0, 2.1)
            M.ball((X + s * (7.0 + i * 1.35), -.5 + r.uniform(-.4, .5) - i * .1, -57.0 + r.uniform(-.8, .5)), (q * 1.15, q, q), r.choice(['Rock', 'RockDark', 'RockWarm']), 10, 7, .28, i + (9 if s > 0 else 40))
            if i % 2:
                M.ball((X + s * (7.2 + i * 1.35), .9, -58.0), (.9, .6, .8), r.choice(['Leaf0', 'Leaf2']), 12, 8, .2, i)
    return M


@prop
def Splash():
    """Schiuma ai piedi della cascata: anelli irregolari, si allarga e si stringe nel gioco."""
    M = Mesh('Splash')
    r = random.Random(8)
    for i in range(34):
        x = r.uniform(-4.6, 4.6)
        q = r.uniform(.25, .62)
        M.ball((x, .05, -.2 + r.uniform(-.5, .9)), (q, q * .7, q), 'Foam', 11, 7, .1, i)
    return M



import wonders  # noqa: E402  luoghi da scoprire e cose dei cortili: si registrano da soli in ALL
import angoli  # noqa: E402  un pezzo diverso a ogni angolo
import negozi  # noqa: E402  prodotti con una marca, rifatti sulle tavole disegnate
import arredi  # noqa: E402  arredi fissi delle sale da gioco
import luoghi  # noqa: E402  cinema, rotonda, skatepark, faro, mulino, orti
import gioco  # noqa: E402  slot, tavoli, bicchieri, jukebox, cabinati, bancomat, edicola, benzinaio
import festa  # noqa: E402  luminarie, banda, tombola, stendardi, cartelli del Barone
import interni  # noqa: E402  stampe, tappeti, parete dello zio
import giardini  # noqa: E402  barbecue, tavoli, amache e siepi dietro le case
import moderni  # noqa: E402  oggetti moderni rifatti dai disegni: sostituiscono quelli vecchi con lo stesso nome
import giardino  # noqa: E402  cespugli, aiuole e osservatorio nuovi: prendono il posto di quelli vecchi
import disco  # noqa: E402  discoteca e area VIP del club
import mestieri  # noqa: E402  un bancone per mestiere e arredi dei negozi rifatti
import alberi  # noqa: E402  alberi con foglie vere
