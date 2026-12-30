"""Icone dell'inventario: piccoli modelli fotografati su fondo trasparente."""
import math as m
import bpy
import preview, surfaces
from kit import Mesh, TAU, rounded


def cups():
    M = Mesh('cups')
    for x, z, y in ((-.62, .25, 0), (.62, .25, 0), (0, -.45, 0)):
        M.lathe((x, y, z), [(.56, 0), (.58, .06), (.55, .1), (.43, 1.18), (.38, 1.26), (.02, 1.27)], 'Red', 32)
        for h, r in ((.2, .555), (1.0, .455)):
            M.lathe((x, y + h, z), [(r, 0), (r + .012, .03), (r, .06)], 'Gold', 32)
    M.box((.95, .17, -.75), (.34, .34, .34), 'White', .05)
    for a, b in ((-.08, -.08), (.08, .08), (0, 0)):
        M.ball((.95 + a, .17 + b, -.925), (.032, .032, .01), 'Black', 8, 5)
    return M


def coffee():
    M = Mesh('coffee')
    M.lathe((0, 0, 0), [(.42, 0), (.58, 1.35), (.6, 1.38)], 'Cream', 32)
    M.lathe((0, .38, 0), [(.485, 0), (.545, .52)], 'WoodDark', 32)
    M.lathe((0, 1.36, 0), [(.64, 0), (.64, .08), (.56, .16), (.54, .24), (.05, .25)], 'WoodDark', 32)
    M.ball((0, .64, -.53), (.15, .19, .05), 'Cream', 16, 10)
    return M


def crowbar():
    M = Mesh('crowbar')
    pts = [(-.85, .1, 0), (.55, 1.5, 0), (.78, 1.62, 0), (.98, 1.5, 0), (1.02, 1.28, 0)]
    M.tube(pts, .1, 'Red', 12)
    M.prism([(-1.12, -.17), (-.86, .02), (-.74, .18), (-.98, -.02)], -.12, .12, 'Steel', 'z')
    M.prism([(.94, 1.3), (1.1, 1.3), (1.13, .98), (1.05, .98)], -.13, .13, 'Steel', 'z')
    return M


def cutter():
    M = Mesh('cutter')
    M.tube([(-.75, 0, 0), (.3, 1.05, 0)], .14, 'Teal', 16)
    M.tube([(.3, 1.05, 0), (.55, 1.3, 0)], .1, 'Gold', 16)
    M.cyl((.66, 1.41, -.05), (.66, 1.41, .05), .16, 'Chrome', n=28)
    M.lathe((.55, 0, .1), [(.46, 0), (.5, .1), (.34, .16), (.12, .22), (.1, .36), (.2, .42), (.02, .44)], 'Black', 28)
    return M


def loot():
    M = Mesh('loot')
    M.ball((0, .62, 0), (.86, .66, .7), 'FabricDark', 26, 18, .1, 2)
    M.cyl((0, 1.12, 0), (0, 1.36, 0), .24, 'FabricDark', .2, 18)
    M.lathe((0, 1.24, 0), [(.23, 0), (.26, .05), (.23, .1)], 'Gold', 20)
    M.ball((0, 1.5, 0), (.36, .16, .3), 'FabricDark', 18, 10, .3, 5)
    M.text('$', (0, .62, -.72), .82, 'Gold', .06)
    return M


def key():
    M = Mesh('key')
    M.box((0, 1.12, 0), (.78, .92, .22), 'Black', .1)
    M.cyl((0, 1.22, -.12), (0, 1.22, -.16), .2, 'Red', n=24)
    M.box((0, .3, 0), (.24, .9, .09), 'Chrome', .03)
    for i in range(3):
        M.box((.15, .02 + i * .18, 0), (.12, .09, .08), 'Chrome', .01)
    M.tube([(.0 + .26 * m.cos(i * TAU / 18), 1.78 + .26 * m.sin(i * TAU / 18), 0) for i in range(19)], .035, 'Gold', 8)
    return M


def cash():
    M = Mesh('cash')
    for k in range(3):
        with M.at((k - 1) * .06, k * .24, 0, (k - 1) * 7):
            M.box((0, .11, 0), (1.9, .2, .95), 'Green', .03)
            M.box((0, .11, 0), (.36, .21, .97), 'Cream', .01)
    M.box((0, .725, 0), (1.5, .012, .62), 'Leaf1', .004)
    M.cyl((0, .73, 0), (0, .745, 0), .22, 'Cream', n=28)
    return M


def trophy():
    M = Mesh('trophy')
    M.lathe((0, 0, 0), [(.5, 0), (.5, .16), (.36, .2), (.12, .34), (.1, .62), (.3, .74), (.56, 1.1), (.62, 1.62), (.55, 1.62), (.48, 1.12), (.05, .8)], 'Gold', 36)
    for s in (-1, 1):
        M.tube([(s * (.58 + .3 * m.sin(i * m.pi / 8)), 1.5 - i * .075, 0) for i in range(9)], .05, 'Gold', 8)
    M.text('1', (0, 1.28, -.6), .5, 'Red', .05)
    M.box((0, .02, 0), (1.1, .12, 1.1), 'WoodDark', .03)
    return M


def news():
    M = Mesh('news')
    for i in range(3):
        M.box((.03 * i, i * .05, .02 * i), (1.5, .05, 1.9), 'White', .01)
    M.box((.06, .14, .72), (1.2, .012, .24), 'Black')
    M.box((-.24, .14, .2), (.6, .012, .6), 'Red')
    for i in range(5):
        M.box((.4, .14, .42 - i * .13), (.5, .01, .05), 'StoneDark')
        M.box((.06, .14, -.3 - i * .13), (1.2, .01, .05), 'StoneDark')
    return M


def crown():
    M = Mesh('crown')
    M.lathe((0, 0, 0), [(.66, 0), (.72, .05), (.72, .28), (.66, .33)], 'Gold', 36)
    for i in range(8):
        a = i * TAU / 8
        x, z = .69 * m.cos(a), .69 * m.sin(a)
        M.cyl((x, .3, z), (x * 1.14, .95, z * 1.14), .15, 'Gold', .02, 8)
        M.ball((x * 1.15, .98, z * 1.15), .075, ['Red', 'Blue'][i % 2], 12, 8)
        M.ball((x * 1.06, .17, z * 1.06), .06, ['Green', 'Red'][i % 2], 10, 7)
    M.ball((0, .32, 0), (.6, .36, .6), 'FeltRed', 22, 12)
    return M


THINGS = ['SlotMachine', 'BlackjackTable', 'RouletteTable', 'BaccaratTable', 'Bar', 'Palm', 'Sofa', 'Chandelier', 'Jukebox', 'Statue', 'Aquarium', 'Parcel2', 'Mattress', 'Bed', 'Stove', 'Safe', 'CarCity', 'CarClassic', 'CarSport']


def thing(name):
    import props
    return props.ALL[name]()


def render(out):
    out.mkdir(parents=True, exist_ok=True)
    s = bpy.context.scene
    for f, yaw in ((cups, 0), (coffee, 0), (crowbar, 0), (cutter, 0), (loot, 0), (key, -14), (cash, 22), (trophy, 0), (news, 0), (crown, 10)):
        preview.clear()
        M = f()
        o = M.build(surfaces.blender)
        o.rotation_euler[2] = m.radians(yaw)
        preview.stage((42, 35), 3.4, (.8, .85, .95), 1.1, 24, (192, 192))
        s.render.film_transparent = True
        ys = [p[1] for p in M.v]
        c = (min(ys) + max(ys)) / 2
        r = max(max(ys) - c, max(abs(p[0]) for p in M.v), .8)
        preview.shot(out / f'{f.__name__}.png', (0, c + r * (4.6 if f is news else 1.7), -r * (3.4 if f is news else 5.4)), (0, c, 0), 24)
        surfaces.icon_meta(out / f'{f.__name__}.png')
    # miniature del catalogo: gli stessi modelli che compaiono in sala
    for n in THINGS:
        preview.clear()
        M = thing(n)
        car = n.startswith('Car')
        M.build(surfaces.blender)
        if car:
            import props
            k = {'CarCity': (.29, .74, 1.05, -1.05), 'CarClassic': (.34, .8, 1.42, -1.42), 'CarSport': (.34, .86, 1.35, -1.33)}[n]
            for i in range(4):
                w = props.ALL['Wheel']().build(surfaces.blender)
                preview.place(w, (i % 2 * 2 - 1) * k[1], k[0], k[2] if i < 2 else k[3])
                w.scale = (1.05, k[0], k[0])
        preview.stage((42, 35), 3.4, (.8, .85, .95), 1.1, 20, (256, 192))
        s.render.film_transparent = True
        v = M.v
        c = [(min(p[i] for p in v) + max(p[i] for p in v)) / 2 for i in range(3)]
        r = max(max(p[1] for p in v) - c[1], max(m.hypot(p[0] - c[0], p[2] - c[2]) for p in v) * .82)
        a = m.radians(150 if car else 24)
        d = r * 5.2
        preview.shot(out / f'{n}.png', (c[0] - d * m.sin(a), c[1] + d * .3, c[2] - d * m.cos(a)), c, 24)
        surfaces.icon_meta(out / f'{n}.png')
    s.render.film_transparent = False
