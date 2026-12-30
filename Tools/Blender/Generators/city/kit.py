"""Costruttore di mesh in coordinate Unity (x destra, y alto, z avanti, metri).

Ogni primitiva e' chiusa, con normali verso l'esterno e UV in metri, cosi' la
scala delle texture resta uguale su tutta la citta'.
"""
import math as m, random
import bpy
import numpy as np
from mathutils import Vector, noise

TAU = m.tau


def to_blender(p):
    return (-p[0], -p[2], p[1])


class Mesh:
    def __init__(self, name):
        self.name = name
        self.v, self.f, self.mat, self.smooth, self.uv = [], [], [], [], []
        self.slots = []
        self.solids = []
        self.ghosts = []
        self.skin, self.hull = False, []   # facce che fanno anche da collisione
        self.stack = [(0, 0, 0, 0, 1)]

    # --- trasformazioni locali -------------------------------------------------
    def at(self, x=0, y=0, z=0, yaw=0, s=1):
        mesh = self

        class Scope:
            def __enter__(self):
                mesh.stack.append(mesh._join(mesh.stack[-1], (x, y, z, m.radians(yaw), s)))

            def __exit__(self, *a):
                mesh.stack.pop()
        return Scope()

    @staticmethod
    def _join(a, b):
        p = Mesh._apply(a, b[:3])
        return (*p, a[3] + b[3], a[4] * b[4])

    @staticmethod
    def _apply(t, p):
        c, s = m.cos(t[3]), m.sin(t[3])
        x, y, z = (k * t[4] for k in p)
        return (t[0] + x * c + z * s, t[1] + y, t[2] - x * s + z * c)

    def slot(self, name):
        if name not in self.slots:
            self.slots.append(name)
        return self.slots.index(name)

    # --- base ------------------------------------------------------------------
    def add(self, verts, faces, mat, smooth=False, orient=True, uvs=None):
        """verts in coordinate locali, faces come tuple di indici."""
        pts = [self._apply(self.stack[-1], p) for p in verts]
        if orient:
            # volume con segno: decide il verso delle facce del pezzo chiuso
            q = np.array([to_blender(p) for p in pts])
            q = q - q.mean(0)
            vol = 0
            for f in faces:
                a = q[f[0]]
                for i in range(1, len(f) - 1):
                    vol += np.dot(a, np.cross(q[f[i]], q[f[i + 1]]))
            if vol < 0:
                faces = [tuple(reversed(f)) for f in faces]
                if uvs:
                    uvs = [list(reversed(u)) for u in uvs]
        base = len(self.v)
        self.v += pts
        s = self.slot(mat)
        for k, f in enumerate(faces):
            self.f.append(tuple(base + i for i in f))
            if self.skin:
                self.hull.append(self.f[-1])
            self.mat.append(s)
            self.smooth.append(smooth if isinstance(smooth, bool) else smooth[k])
            self.uv.append(uvs[k] if uvs else None)

    def solid(self, p, size):
        """Volume di collisione allineato agli assi locali."""
        t = self.stack[-1]
        c = self._apply(t, p)
        q = round(m.degrees(t[3])) % 180
        sx, sy, sz = (k * t[4] for k in size)
        yaw = m.degrees(t[3])
        if q == 90:
            sx, sz, yaw = sz, sx, 0
        elif q == 0:
            yaw = 0
        self.solids.append([*c, sx, sy, sz, yaw])

    # --- primitive ---------------------------------------------------------------
    def box(self, p, size, mat, r=.0, solid=False, tilt=(0, 0)):
        """Parallelepipedo con spigoli smussati. tilt = (pitch x, roll z) in gradi."""
        x, y, z = (k / 2 for k in size)
        if solid:
            self.solid(p, size)
        r = min(r, x * .98, y * .98, z * .98)
        px, rz = m.radians(tilt[0]), m.radians(tilt[1])

        def place(v):
            a, b, c = v
            b, c = b * m.cos(px) - c * m.sin(px), b * m.sin(px) + c * m.cos(px)
            a, b = a * m.cos(rz) - b * m.sin(rz), a * m.sin(rz) + b * m.cos(rz)
            return (p[0] + a, p[1] + b, p[2] + c)
        if r <= 0:
            v = [(i * x, j * y, k * z) for i in (-1, 1) for j in (-1, 1) for k in (-1, 1)]
            f = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
            self.add([place(q) for q in v], f, mat)
            return
        v, idx = [], {}
        for i in (-1, 1):
            for j in (-1, 1):
                for k in (-1, 1):
                    for ax in range(3):
                        q = [i * (x - r), j * (y - r), k * (z - r)]
                        q[ax] = (i, j, k)[ax] * (x, y, z)[ax]
                        idx[i, j, k, ax] = len(v)
                        v.append(place(q))
        f = []
        for ax in range(3):
            o1, o2 = [a for a in range(3) if a != ax]
            for s in (-1, 1):
                ring = []
                for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
                    c = [0, 0, 0]
                    c[ax], c[o1], c[o2] = s, a, b
                    ring.append(idx[(*c, ax)])
                f.append(tuple(ring))
        for ax in range(3):
            o1, o2 = [a for a in range(3) if a != ax]
            for a in (-1, 1):
                for b in (-1, 1):
                    lo, hi = [0, 0, 0], [0, 0, 0]
                    lo[ax], hi[ax] = -1, 1
                    lo[o1] = hi[o1] = a
                    lo[o2] = hi[o2] = b
                    f.append((idx[(*lo, o1)], idx[(*hi, o1)], idx[(*hi, o2)], idx[(*lo, o2)]))
        for i in (-1, 1):
            for j in (-1, 1):
                for k in (-1, 1):
                    f.append(tuple(idx[i, j, k, a] for a in range(3)))
        # orienta ogni faccia dal centro: il solido e' convesso
        c = np.array(place((0, 0, 0)))
        out = []
        for q in f:
            a = [np.array(v[i]) for i in q]
            n = np.cross(a[1] - a[0], a[2] - a[0])
            # lo specchio Unity -> Blender inverte il verso
            out.append(q if np.dot(n, sum(a) / len(a) - c) < 0 else tuple(reversed(q)))
        self.add(v, out, mat, orient=False)

    def loft(self, rings, mat, smooth=True, caps=True, cap_mat=None):
        """Rings: liste di punti con lo stesso numero di elementi."""
        n = len(rings[0])
        v = [p for r in rings for p in r]
        f = [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i)
             for j in range(len(rings) - 1) for i in range(n)]
        k = len(f)
        if caps:
            b = len(v)
            v += list(rings[0]) + list(rings[-1])
            f += [tuple(reversed(range(b, b + n))), tuple(range(b + n, b + 2 * n))]
        self.add(v, f, mat, [smooth] * k + [False] * (len(f) - k))

    def cyl(self, a, b, r, mat, r2=None, n=12, caps=True):
        a, b = np.array(a, float), np.array(b, float)
        w = b - a
        w = w / (np.linalg.norm(w) or 1)
        u = np.cross(w, [0, 0, 1] if abs(w[2]) < .9 else [1, 0, 0])
        u /= np.linalg.norm(u)
        t = np.cross(w, u)
        r2 = r if r2 is None else r2
        self.loft([[tuple(c + q * (u * m.cos(i * TAU / n) + t * m.sin(i * TAU / n))) for i in range(n)]
                   for c, q in ((a, r), (b, r2))], mat, caps=caps)

    def tube(self, pts, r, mat, n=8):
        """Superficie continua lungo una spezzata: niente giunture a vista."""
        P = [np.array(p, float) for p in pts]
        P = [p for i, p in enumerate(P) if i == 0 or np.linalg.norm(p - P[i - 1]) > 1e-5]
        if len(P) < 2:
            return
        loop = len(P) > 3 and np.linalg.norm(P[0] - P[-1]) < 1e-4
        D = [(b - a) / np.linalg.norm(b - a) for a, b in zip(P, P[1:])]
        T, W = [], []
        for i in range(len(P)):
            a, b = D[i - 1] if i else D[-1] if loop else D[0], D[i] if i < len(D) else D[0] if loop else D[-1]
            t = a + b
            k = np.linalg.norm(t)
            t = t / k if k > .2 else b
            T.append(t); W.append(min(1.5, 1 / max(.5, float(np.dot(t, b)))))
        u = np.cross(T[0], [0, 1, 0] if abs(T[0][1]) < .9 else [1, 0, 0])
        u /= np.linalg.norm(u)
        rings = []
        for p, t, w in zip(P, T, W):
            u = u - t * np.dot(u, t)
            u /= np.linalg.norm(u) or 1
            v = np.cross(t, u)
            rings.append([tuple(p + r * w * (u * m.cos(i * TAU / n) + v * m.sin(i * TAU / n))) for i in range(n)])
        if loop:
            # il giro si chiude sullo stesso anello: si sceglie lo sfasamento che torce di meno
            a, b = np.array(rings[0]), np.array(rings[-1])
            k = min(range(n), key=lambda s: ((np.roll(a, -s, 0) - b) ** 2).sum())
            rings[-1] = [tuple(q) for q in np.roll(a, -k, 0)]
        self.loft(rings, mat, caps=not loop)

    def soft(self, p, size, mat, e=.32, n=30, k=16, tilt=0):
        """Volume imbottito: cuscini, sedute, elettrodomestici. e = quanto e' squadrato (1 = ovale)."""
        f = lambda c, q: m.copysign(abs(c) ** q, c)
        v, c0, s0 = [], m.cos(m.radians(tilt)), m.sin(m.radians(tilt))
        for j in range(k + 1):
            a = -m.pi / 2 + m.pi * j / k
            for i in range(n):
                b = i * TAU / n
                x, y, z = size[0] / 2 * f(m.cos(a), e) * f(m.cos(b), e), size[1] / 2 * f(m.sin(a), e), size[2] / 2 * f(m.cos(a), e) * f(m.sin(b), e)
                v.append((p[0] + x, p[1] + y * c0 - z * s0, p[2] + y * s0 + z * c0))
        self.add(v, [(j * n + i, (j + 1) * n + i, (j + 1) * n + (i + 1) % n, j * n + (i + 1) % n) for j in range(k) for i in range(n)], mat, True)

    def lathe(self, p, prof, mat, n=20, arc=TAU):
        """prof: (raggio, altezza) dal basso. Verticale."""
        self.loft([[(p[0] + max(r, .0005) * m.cos(i * arc / n), p[1] + h, p[2] + max(r, .0005) * m.sin(i * arc / n))
                    for i in range(n)] for r, h in prof], mat)

    def ball(self, p, r, mat, n=16, k=10, jitter=0, seed=0):
        if not hasattr(r, '__len__'):
            r = (r, r, r)
        v = [(p[0], p[1] - r[1], p[2])]
        for j in range(1, k):
            a = -m.pi / 2 + m.pi * j / k
            for i in range(n):
                b = i * TAU / n
                d = (m.cos(a) * m.cos(b), m.sin(a), m.cos(a) * m.sin(b))
                q = 1 + (jitter * noise.noise(Vector((d[0] * 1.9 + seed * 3.1, d[1] * 1.9, d[2] * 1.9 + seed))) * 2 if jitter else 0)
                v.append(tuple(p[c] + d[c] * r[c] * q for c in range(3)))
        v.append((p[0], p[1] + r[1], p[2]))
        f = [(0, 1 + i, 1 + (i + 1) % n) for i in range(n)]
        for j in range(k - 2):
            for i in range(n):
                a, b = 1 + j * n + i, 1 + j * n + (i + 1) % n
                f.append((a, a + n, b + n, b))
        t = len(v) - 1
        f += [(t, t - n + (i + 1) % n, t - n + i) for i in range(n)]
        self.add(v, f, mat, True)

    def prism(self, poly, a, b, mat, axis='y', smooth=False, convex=False):
        """Estrude un contorno 2D (u,v). y: (x,z), z: (x,y), x: (z,y)."""
        def at(p, h):
            return {'y': (p[0], h, p[1]), 'z': (p[0], p[1], h), 'x': (h, p[1], p[0])}[axis]
        n = len(poly)
        v = [at(p, a) for p in poly] + [at(p, b) for p in poly]
        f = [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]
        v += v[:2 * n]
        f += [tuple(reversed(range(2 * n, 3 * n))), tuple(range(3 * n, 4 * n))]
        self.add(v, f, mat, [smooth] * n + [False, False])

    def sheet(self, grid, mat, smooth=True, flip=False):
        """Superficie aperta: matrice di punti."""
        h, w = len(grid), len(grid[0])
        f = [(j * w + i, j * w + i + 1, (j + 1) * w + i + 1, (j + 1) * w + i) for j in range(h - 1) for i in range(w - 1)]
        if flip:
            f = [tuple(reversed(q)) for q in f]
        self.add([p for r in grid for p in r], f, mat, smooth, orient=False)

    def text(self, s, p, size, mat, depth=.05, yaw=0, font=None, tilt=0):
        """Scritta estrusa leggibile da chi guarda verso +z."""
        c = bpy.data.curves.new('t', 'FONT')
        c.body, c.size, c.extrude, c.align_x, c.align_y = s, size, depth / 2, 'CENTER', 'CENTER'
        c.resolution_u = 6
        if font:
            c.font = font
        o = bpy.data.objects.new('t', c)
        bpy.context.scene.collection.objects.link(o)
        me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
        with self.at(*p, yaw=yaw):
            self.add([(q.co.x, q.co.y, -q.co.z) for q in me.vertices], [tuple(q.vertices) for q in me.polygons], mat)
        bpy.data.objects.remove(o)
        bpy.data.meshes.remove(me)

    # --- uscita ------------------------------------------------------------------
    def part(self, gap=.0065, near=.0045):
        """Due facce di materiali diversi sullo stesso piano sfarfallano: la piu' piccola viene rialzata di pochi millimetri."""
        if len(self.f) > 40000 or len(self.slots) < 2:
            return
        from shapely.geometry import Polygon
        V = np.array(self.v)
        bins = {}
        for i, f in enumerate(self.f):
            q = V[list(f)]
            n = np.cross(q[1] - q[0], q[2] - q[0]) if len(f) < 5 else sum(np.cross(q[k] - q[0], q[k + 1] - q[0]) for k in range(1, len(f) - 1))
            a = np.linalg.norm(n)
            if a < 2e-3:
                continue
            n = -n / a          # verso l'esterno, in assi Unity
            k = int(np.argmax(abs(n)))
            bins.setdefault((*np.round(n, 2), round(float(n @ q.mean(0)) / .03)), []).append((i, float(n @ q.mean(0)), q, k, a, n, q.min(0) + .001, q.max(0) - .001))
        push = {}
        for key, L in bins.items():
            R = L + bins.get((*key[:3], key[3] + 1), [])
            for x, A in enumerate(L):
                for B in R[x + 1:]:
                    if self.mat[A[0]] == self.mat[B[0]] or abs(A[1] - B[1]) > near or (A[7] < B[6]).any() and any(A[7][c] < B[6][c] for c in range(3) if c != A[3]) or any(B[7][c] < A[6][c] for c in range(3) if c != A[3]):
                        continue
                    ax = [c for c in range(3) if c != A[3]]
                    try:
                        if Polygon(A[2][:, ax]).buffer(0).intersection(Polygon(B[2][:, ax]).buffer(0)).area < .0015:
                            continue
                    except Exception:
                        continue
                    up, low = (A, B) if A[4] < B[4] * .999 else (B, A)
                    k = low[1] + gap - up[1]
                    if k > push.get(up[0], (0,))[0]:
                        push[up[0]] = (k, up[5])
        moved = {}
        for i, (k, n) in push.items():
            for v in self.f[i]:
                if k > moved.get(v, 0):
                    moved[v] = k
                    self.v[v] = tuple(V[v] + n * k)

    def build(self, mats):
        self.part(); self.part(.0052, .0035)
        # due facce opposte sugli stessi punti: la seconda riceve punti propri, appena scostati verso il suo lato
        seen, twin, push = set(), {}, {}
        for i, f in enumerate(self.f):
            k = frozenset(tuple(round(c, 5) for c in self.v[v]) for v in f)
            if k in seen and len(k) > 2:
                q = [np.array(self.v[v]) for v in f[:3]]
                nn = np.cross(q[2] - q[0], q[1] - q[0])
                nn = nn / (np.linalg.norm(nn) or 1)
                for v in f:
                    if v not in twin:
                        twin[v] = len(self.v)
                        self.v.append(self.v[v])
                        push[v] = np.zeros(3)
                    push[v] = push[v] + nn
                self.f[i] = tuple(twin[v] for v in f)
            seen.add(k)
        size = max(1e-3, max((max(p[i] for p in self.v) - min(p[i] for p in self.v) for i in range(3)), default=1)) if self.v else 1
        for v, n in push.items():
            self.v[twin[v]] = tuple(np.array(self.v[v]) + n / (np.linalg.norm(n) or 1) * min(.004, .0012 + size * .0002))
        me = bpy.data.meshes.new(self.name)
        me.from_pydata([to_blender(p) for p in self.v], [], self.f)
        for s in self.slots:
            me.materials.append(mats(s))
        me.polygons.foreach_set('material_index', self.mat)
        me.polygons.foreach_set('use_smooth', self.smooth)
        lay = me.uv_layers.new(name='UV')
        buf = []
        for f, uv in zip(self.f, self.uv):
            if uv:
                buf += [c for q in uv for c in q]
                continue
            a, b, c = (np.array(self.v[i]) for i in (f[0], f[1], f[2]))
            nrm = np.abs(np.cross(b - a, c - a))
            ax = int(np.argmax(nrm))
            for i in f:
                p = self.v[i]
                buf += [(p[2], p[1]), (p[0], p[2]), (p[0], p[1])][ax]
        lay.data.foreach_set('uv', buf)
        me.validate()
        me.update()
        o = bpy.data.objects.new(self.name, me)
        bpy.context.scene.collection.objects.link(o)
        return o


def rounded(x0, z0, x1, z1, r, n=6):
    """Rettangolo con angoli raccordati in pianta."""
    out = []
    for cx, cz, a in ((x1 - r, z1 - r, 0), (x0 + r, z1 - r, 90), (x0 + r, z0 + r, 180), (x1 - r, z0 + r, 270)):
        for i in range(n + 1):
            t = m.radians(a + 90 * i / n)
            out.append((cx + r * m.cos(t), cz + r * m.sin(t)))
    return out


def arch(x, y0, w, h, n=10, rise=None):
    """Contorno (x,y) di un'apertura ad arco."""
    rise = w / 2 if rise is None else rise
    pts = [(x + w / 2, y0), (x + w / 2, y0 + h - rise)]
    pts += [(x + w / 2 * m.cos(i * m.pi / n), y0 + h - rise + rise * m.sin(i * m.pi / n)) for i in range(1, n)]
    return pts + [(x - w / 2, y0 + h - rise), (x - w / 2, y0)]
