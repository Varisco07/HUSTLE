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


THINGS = ['SlotMachine', 'BlackjackTable', 'RouletteTable', 'BaccaratTable', 'Bar', 'Palm', 'Sofa', 'Chandelier', 'Jukebox', 'Statue', 'Aquarium', 'Parcel2', 'DiceTable', 'PokerTable', 'FortuneWheel', 'SlotCrate', 'Scooter', 'Skateboard', 'Van', 'Fridge', 'Mannequin', 'Showcase', 'Mattress', 'Bed', 'Stove', 'Safe', 'CarCity', 'CarClassic', 'CarSport']


def telefono():
    M = Mesh('phone')
    M.box((0, .95, 0), (.95, 1.8, .13), 'Black', .1); M.box((0, .95, -.07), (.84, 1.66, .02), 'Blue', .03)
    for i in range(3):
        for j in range(4):
            M.box((-.27 + i * .27, .45 + j * .3, -.09), (.19, .19, .02), ['Red', 'Yellow', 'Green', 'Orange', 'Cream'][(i + j * 2) % 5], .03)
    M.box((0, 1.68, -.085), (.3, .06, .02), 'Black', .02)
    return M


# ritratti: (nome, pelle, capelli, tinta, sopra, sotto, stile, accessorio, baffi/barba, donna, fondo della camicia, cappello)
FACES = [('rosa', 2, 4, 'B9AFA4', 'C2436A', '4A3A30', 0, 1, 0, 1, 'EFE8DE', '26252B'), ('gino', 0, 11, '4A2E20', '5B3826', '4A3A30', 7, 5, 1, 0, 'C8B08C', '6A4A34'), ('bruni', 3, 22, '4A2E20', '27325C', '27325C', 14, 0, 0, 1, 'EFE8DE', '26252B'),
         ('nives', 4, 3, '231F22', '26252B', '26252B', 12, 0, 0, 1, 'EFE8DE', '26252B'), ('barone', 0, 7, '4A2E20', 'EFE6D8', 'EFE6D8', 2, 5, 1, 0, '26252B', 'EFE6D8'),
         ('croupier0', 2, 2, '231F22', '26252B', '26252B', 12, 0, 0, 0, 'EFE8DE', '26252B'), ('croupier1', 5, 9, '231F22', '7A2230', '26252B', 12, 0, 0, 1, 'EFE8DE', '26252B'), ('bodyguard0', 0, 6, '231F22', '26252B', '26252B', 2, 2, 0, 0, 'EFE8DE', '26252B'), ('bodyguard1', 3, 4, '4A2E20', '26252B', '26252B', 2, 2, 0, 1, 'EFE8DE', '26252B'),
         ('manager0', 4, 2, '8A5230', '2B2D38', '26252B', 2, 1, 0, 0, 'EFE8DE', '26252B'), ('manager1', 2, 18, 'D9A95C', '5B3826', '26252B', 2, 1, 0, 1, 'EFE8DE', '26252B'), ('palo0', 1, 15, '231F22', '26252B', '26252B', 0, 0, 0, 0, 'EFE8DE', '26252B'), ('palo1', 6, 15, '8E3B2A', '26252B', '26252B', 0, 0, 0, 1, 'EFE8DE', '26252B')]


def portraits(out):
    import people
    from mathutils import Matrix
    s = bpy.context.scene
    for name, skin, hair, shade, top, pants, style, extra, face, girl, under, hat in FACES:
        preview.clear()
        ex = {o.name: o for o in people.extras(lambda n: bpy.data.materials.get(n) or bpy.data.materials.new(n))} if not portraits.kit else portraits.kit
        col = dict(people.FIXED, Skin=people.SKINS[skin], Lip=['C97E52', '8F5334', 'D79A70', 'A5683F', 'DDA680', '55301F', 'E0B498', '74452B'][skin], Hair=shade, Cloth=top, Lapel=top, Pants=pants, Skirt=pants, Under=under, Trim=hat if hair == 11 else '26252B', Hat=hat, Shoe='1E1C20', Stripe='EFE8DE')
        T, up, fo = people.parts(style, extra, hair, face)
        use = [(n, 0, 1) for n in T + ['Face', 'Pupils', 'Brow-1', 'Brow1', people.HAIRPART[hair]] + (['LipsF', 'Lashes'] if girl else ['Mouth']) + {1: ['Glasses'], 2: ['Shades'], 5: ['Cigar']}.get(extra, []) + {1: ['Moustache'], 2: ['Beard']}.get(face, [])] + [(n, d * .235, d * (1 if n == up else -1)) for d in (-1, 1) for n in (up, fo)]
        keep = []
        for n, dx, mir in use:
            q = ex[n]
            q = q.copy(); q.data = q.data.copy()
            s.collection.objects.link(q)
            q.matrix_world = Matrix.Translation((-dx, 0, 0)) @ Matrix.Diagonal((mir, 1, 1, 1)) @ ex[n].matrix_world
            if girl and n[:4] == 'Brow':
                q.matrix_world = Matrix.Translation((0, 0, 1.585)) @ Matrix.Diagonal((.94, 1, .62, 1)) @ Matrix.Translation((0, 0, -1.572)) @ q.matrix_world
            for i, mt in enumerate(q.data.materials):
                h = col.get(mt.name.split('.')[0], 'FF00FF')
                surfaces.MATS['X' + h] = (h, None, 1, .25, 0, 0)
                q.data.materials[i] = surfaces.blender('X' + h)
            keep.append(q)
        for o in ex.values():
            o.hide_render = True
        preview.stage((38, 160), 3.2, (.85, .85, .95), 1.0, 18, (192, 192))
        s.render.film_transparent = True
        preview.shot(out / f'face_{name}.png', (-.5, 1.56, 2.6), (0, 1.47, 0), 19 if hair not in (7, 22) else 21)
        surfaces.icon_meta(out / f'face_{name}.png')


portraits.kit = None


def thing(name):
    import props
    return props.ALL[name]()


def render(out):
    out.mkdir(parents=True, exist_ok=True)
    s = bpy.context.scene
    for f, yaw in ((cups, 0), (coffee, 0), (crowbar, 0), (cutter, 0), (loot, 0), (key, -14), (cash, 22), (trophy, 0), (news, 0), (crown, 10), (telefono, -18)):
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
    portraits(out)
    # miniature del catalogo: gli stessi modelli che compaiono in sala
    for n in THINGS:
        preview.clear()
        M = thing(n)
        car = n.startswith('Car') or n == 'Van'
        M.build(surfaces.blender)
        if car:
            import props
            k = {'CarCity': (.33, .76, 1.08, -1.08), 'CarClassic': (.42, .8, 1.16, -1.16), 'CarSport': (.36, .82, 1.2, -1.2), 'Van': (.37, .84, 1.42, -1.5)}[n]
            for i in range(4):
                w = props.ALL['Wheel']().build(surfaces.blender)
                preview.place(w, (i % 2 * 2 - 1) * k[1], k[0], k[2] if i < 2 else k[3])
                w.scale = (1.35, k[0], k[0])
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
