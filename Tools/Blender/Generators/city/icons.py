"""Icone dell'inventario: piccoli modelli fotografati su fondo trasparente."""
import math as m, random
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
    M.lathe((0, .38, 0), [(.485, 0), (.545, .52)], 'FrameBrown', 32)
    M.lathe((0, 1.36, 0), [(.64, 0), (.64, .08), (.56, .16), (.54, .24), (.05, .25)], 'Black', 32)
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


THINGS = ['SlotMachine', 'BlackjackTable', 'RouletteTable', 'BaccaratTable', 'Bar', 'Palm', 'Sofa', 'Chandelier', 'Jukebox', 'Statue', 'Aquarium', 'Parcel2', 'DiceTable', 'PokerTable', 'FortuneWheel', 'SlotCrate', 'Scooter', 'Skateboard', 'Van', 'Fridge', 'Mannequin', 'Showcase', 'Mattress', 'Bed', 'Stove', 'Safe', 'CarCity', 'CarClassic', 'CarSport', 'CarSpider', 'CarLimo', 'Apetta']


def cornetto():
    M = Mesh('cornetto')
    for i in range(9):
        a = m.radians(-20 + i * 27.5); q = 1 - abs(i - 4) / 5.2
        M.ball((.72 * m.cos(a), .55 + .06 * q, .72 * m.sin(a) - .3), (.2 + .17 * q, .16 + .2 * q, .2 + .17 * q), 'Orange' if i % 2 else 'WoodPale', 16, 11)
    M.lathe((0, 0, 0), [(1.05, 0), (1.15, .1), (1.1, .12)], 'White', 36)
    return M


def spritz():
    M = Mesh('spritz')
    M.lathe((0, 0, 0), [(.46, 0), (.44, .05), (.07, .1), (.06, .75), (.3, .9), (.52, 1.25), (.5, 1.75), (.46, 1.75)], 'Chrome', 34); M.lathe((0, .92, 0), [(.25, 0), (.49, .34), (.49, .7)], 'Orange', 34)
    M.cyl((.42, 1.62, -.1), (.66, 1.85, -.15), .3, 'Yellow', n=26); M.cyl((-.1, 1.2, 0), (-.35, 2.15, .1), .035, 'Red', n=8)
    return M


def energy():
    M = Mesh('energy')
    M.lathe((0, 0, 0), [(.42, 0), (.5, .08), (.5, 1.5), (.4, 1.62), (.4, 1.66)], 'Blue', 36); M.prism([(.05, 1.35), (-.28, .72), (-.03, .76), (-.1, .28), (.27, .92), (.02, .88)], -.56, -.5, 'Yellow', 'z'); M.cyl((0, 1.66, 0), (0, 1.68, 0), .37, 'Chrome', n=30)
    return M


def panino():
    M = Mesh('panino')
    M.ball((0, .3, 0), (1.05, .28, .62), 'Bread', 28, 14); M.box((0, .5, 0), (1.8, .1, 1.1), 'Lettuce', .05); M.box((0, .6, 0), (1.75, .1, 1.05), 'Tomato', .05); M.box((0, .7, 0), (1.8, .08, 1.12), 'Yellow', .03); M.ball((0, .8, 0), (1.05, .38, .62), 'Orange', 28, 14)
    return M


def gomme():
    M = Mesh('gomme')
    M.box((0, .55, 0), (1.7, .62, .3), 'Teal', .06); M.text('MENTA', (0, .55, -.17), .38, 'White', .03)
    for i in range(3):
        M.box((-.5 + i * .5, 1.02, 0), (.36, .5, .1), 'Chrome', .03)
    return M


def gratta():
    M = Mesh('gratta')
    M.box((0, .75, 0), (1.9, 1.25, .06), 'Yellow', .04); M.box((0, .55, -.04), (1.6, .55, .02), 'Steel'); M.text('GRATTA!', (0, 1.12, -.05), .32, 'Red', .02)
    for i in range(3):
        M.cyl((-.52 + i * .52, .55, -.05), (-.52 + i * .52, .55, -.07), .2, 'Gold', n=24); M.text('$', (-.52 + i * .52, .55, -.08), .28, 'Red', .015)
    return M


def fiori():
    M = Mesh('fiori')
    M.lathe((0, 0, 0), [(.12, 0), (.5, 1.05), (.44, 1.05)], 'FabricCream', 22); M.lathe((0, .42, 0), [(.29, 0), (.33, .1)], 'Red', 20)
    for i in range(11):
        a, q = i * 2.4, .46 * (i / 11) ** .5; c = (q * m.cos(a), 1.2 + .3 * (1 - i / 11), q * m.sin(a))
        for k in range(6):
            b = k * TAU / 6; M.ball((c[0] + .1 * m.cos(b), c[1] + .1 * m.sin(b), c[2] - .1), (.085, .085, .05), ['Red', 'Pink', 'Yellow', 'White'][i % 4], 10, 7)
        M.ball((c[0], c[1], c[2] - .14), .06, 'Orange', 10, 7)
    return M


def kit():
    M = Mesh('kit')
    M.box((0, .6, 0), (1.7, 1.1, .6), 'White', .1); M.box((0, .6, -.31), (.7, .22, .03), 'Red', .02); M.box((0, .6, -.31), (.22, .7, .03), 'Red', .02); M.tube([(-.3, 1.15, 0), (-.3, 1.4, 0), (.3, 1.4, 0), (.3, 1.15, 0)], .06, 'Steel', 9)
    return M


def camomilla():
    M = Mesh('camomilla')
    M.lathe((0, 0, 0), [(.3, 0), (.5, .16), (.58, .72), (.53, .72)], 'White', 34); M.cyl((0, .64, 0), (0, .66, 0), .53, 'Yellow', n=32); M.tube([(.54, .56, 0), (.85, .56, 0), (.85, .24, 0), (.48, .2, 0)], .065, 'White', 10); M.lathe((0, -.1, 0), [(.9, 0), (1.0, .1), (.95, .11)], 'White', 36)
    for k in range(8):
        b = k * TAU / 8; M.ball((.18 * m.cos(b), .7, -.0 + .18 * m.sin(b)), (.1, .03, .1), 'White', 10, 6)
    M.ball((0, .72, 0), (.1, .05, .1), 'Orange', 12, 8)
    return M


def mazzo():
    M = Mesh('mazzo')
    for i in range(5):
        with M.at(-.5 + i * .25, .1 + .03 * abs(i - 2), -i * .04, 0):
            M.box((0, .7, 0), (.78, 1.15, .03), 'White', .04, tilt=(0, (2 - i) * 11)); M.text('AKQJ7'[i], (-.24 + (2 - i) * -.02, 1.02 - .06 * (2 - i), -.03), .36, 'Red' if i % 2 == 0 else 'Black', .02)
    return M


def magnet():
    M = Mesh('magnet')
    M.box((-.35, .4, 0), (.75, .75, .75), 'White', .12)
    for a, b in ((-.17, -.17), (.17, .17), (0, 0), (-.17, .17), (.17, -.17)):
        M.ball((-.35 + a, .4 + b, -.38), (.065, .065, .02), 'Black', 12, 8)
    M.tube([(.45, .25, -.1), (.45, .75, -.1), (.55, 1.05, -.1), (.85, 1.15, -.1), (1.12, 1.0, -.1), (1.2, .72, -.1), (1.2, .25, -.1)], .13, 'Red', 14)
    for x in (.45, 1.2):
        M.cyl((x, .1, -.1), (x, .3, -.1), .14, 'Chrome', n=18)
    return M


def horn():
    M = Mesh('horn')
    p = [(.1 + .5 * m.sin(t * 1.6) - .25, 1.6 - 1.45 * t, 0) for t in [i / 14 for i in range(15)]]
    for i, (a, b) in enumerate(zip(p, p[1:])):
        M.cyl(a, b, .3 * (1 - i / 15) ** .8, 'Red', .3 * (1 - (i + 1) / 15) ** .8 + .004, 22); M.ball(b, .3 * (1 - (i + 1) / 15) ** .8 + .004, 'Red', 18, 10)
    M.lathe((p[0][0], 1.55, 0), [(.33, 0), (.35, .1), (.3, .2), (.05, .24)], 'Gold', 24); M.tube([(p[0][0] + .12 * m.cos(a), 1.9 + .12 * m.sin(a), 0) for a in [i * TAU / 14 for i in range(15)]], .035, 'Gold', 8)
    return M


def pasta():
    M = Mesh('pasta')
    M.lathe((0, 0, 0), [(.6, 0), (.95, .18), (1.1, .26), (1.05, .28)], 'White', 38); r = random.Random(3)
    for i in range(26):
        a = r.uniform(0, 6.3); M.tube([(.62 * m.cos(a + t * 1.5) * (1 - t * .5), .28 + .25 * m.sin(t * 3), .62 * m.sin(a + t * 1.5) * (1 - t * .5)) for t in [k / 6 for k in range(7)]], .045, 'Yellow', 7)
    M.ball((0, .56, 0), (.42, .16, .4), 'Red', 20, 12, .1); M.ball((.1, .72, -.1), (.12, .04, .16), 'Vine', 10, 6)
    return M


def orologio():
    M = Mesh('orologio')
    M.lathe((0, .95, 0), [(.01, -.01)], 'Gold') if False else None
    for s in (-1, 1):
        M.loft([[(x * w, .95 + s * y, .1 * m.sin(a) + z) for a, x in [(k * TAU / 16, .3 * m.cos(k * TAU / 16)) for k in range(16)]] for y, w, z in ((.35, 1, 0), (.6, .92, .05), (.85, .8, .16), (.98, .7, .24))], 'Leather')
    M.cyl((0, .95, .12), (0, .95, -.14), .5, 'Gold', .47, 44); M.cyl((0, .95, -.14), (0, .95, -.155), .4, 'White', n=40); M.cyl((.5, .95, 0), (.6, .95, 0), .07, 'Gold', n=16)
    for i in range(12):
        a = i * TAU / 12
        M.box((.33 * m.sin(a), .95 + .33 * m.cos(a), -.16), (.03, .03, .01) if i % 3 else (.05, .05, .012), 'Gold')
    M.cyl((0, .95, -.165), (.13, 1.12, -.165), .018, 'Black', n=8); M.cyl((0, .95, -.165), (-.08, 1.22, -.165), .013, 'Black', n=8); M.ball((0, .95, -.165), .03, 'Red', 12, 8)
    return M


def anello():
    M = Mesh('anello')
    M.tube([(.5 * m.cos(a), .62 + .5 * m.sin(a), 0) for a in [i * TAU / 48 for i in range(49)]], .1, 'Gold', 14)
    M.prism([(.36 * m.cos(a), .36 * m.sin(a)) for a in [i * TAU / 30 for i in range(30)]], 1.12, 1.24, 'Gold'); M.lathe((0, 1.24, 0), [(.3, 0), (.32, .06), (.18, .17), (.02, .19)], 'Red', 8)
    return M


def gemelli():
    M = Mesh('gemelli')
    for x, y in ((-.42, .5), (.42, .95)):
        M.cyl((x, y, -.12), (x, y, .04), .34, 'Gold', .31, 36); M.cyl((x, y, -.13), (x, y, -.12), .27, 'Black', n=34); M.cyl((x, y, .04), (x, y, .4), .05, 'Gold', n=12); M.cyl((x - .16, y, .4), (x + .16, y, .4), .06, 'Gold', n=12)
        M.text('A' if x < 0 else 'K', (x, y, -.14), .34, 'Gold', .02)
    return M


def collana():
    M = Mesh('collana')
    for i in range(23):
        a = m.pi + m.pi * i / 22
        q = .085 + .05 * m.sin(m.pi * i / 22)
        M.ball((.72 * m.cos(a), 1.42 + 1.05 * m.sin(a), 0), q, 'White', 18, 12)
    M.ball((0, .2, -.02), (.12, .16, .12), 'NeonCyan', 18, 12); M.lathe((0, .33, -.02), [(.05, 0), (.1, .03), (.03, .07)], 'Gold', 16)
    return M


def dente():
    M = Mesh('dente')
    M.loft([[(w * m.cos(a) * (1 + .1 * m.cos(2 * a)), y, w * .8 * m.sin(a)) for a in [k * TAU / 28 for k in range(28)]] for y, w in ((.75, .42), (.95, .5), (1.2, .5), (1.38, .44), (1.45, .3), (1.42, .05))], 'Gold')
    for s in (-1, 1):
        M.loft([[(s * (.2 + .06 * t) + (.2 * (1 - t) + .05) * m.cos(a), .82 - .72 * t, (.24 * (1 - t) + .05) * m.sin(a)) for a in [k * TAU / 18 for k in range(18)]] for t in (0, .3, .6, .85, 1)], 'Gold')
    return M


def spilla():
    M = Mesh('spilla')
    pts = [(-.7, .3), (-.8, 1.1), (-.42, .72), (0, 1.35), (.42, .72), (.8, 1.1), (.7, .3)]
    M.prism(pts, -.07, .07, 'Gold', 'z')
    M.box((0, .28, 0), (1.5, .16, .22), 'Gold', .06)
    for x, y in ((-.8, 1.14), (0, 1.4), (.8, 1.14)):
        M.ball((x, y, 0), .1, 'Red', 18, 12)
    for x in (-.45, 0, .45):
        M.ball((x, .3, -.13), .06, 'NeonCyan', 12, 8)
    return M


def grip(out):
    """Mano che regge il telefono, in tre strati da colorare: manica, dorso dietro, dita davanti. 100 pixel = 1 unita'."""
    from people import organic
    from kit import to_blender

    def limb(G, pts, rr):
        for (a, b), (q, w) in zip(zip(pts, pts[1:]), zip(rr, rr[1:])):
            G.cyl(a, b, q, 'Skin', w, 18)
        for p, q in zip(pts, rr):
            G.ball(p, q, 'Skin', 18, 12)

    def back(G):
        G.ball((3.9, 1.5, .75), (1.25, 1.75, .5), 'Skin', 26, 16); G.ball((4.75, 1.1, .4), (.75, 1.25, .55), 'Skin', 24, 14)
        limb(G, [(4.7, .5, .7), (5.5, -1.0, .9), (6.4, -2.6, 1.1)], [.95, .8, .85])
        for i in range(3):
            limb(G, [(3.2, 1.7 + i * .95, .8), (1.6, 2.0 + i * 1.02, .85), (.2, 2.1 + i * 1.08, .62)], [.56, .54, .5])

    def front(G):
        for i in range(3):
            y = 2.1 + i * 1.08
            limb(G, [(-.1, y, .6), (-.52, y + .03, .3), (-.52, y + .05, -.05), (-.24, y + .06, -.26)], [.46, .45, .42, .36])
        limb(G, [(5.15, 1.3, .3), (5.0, 2.2, -.05), (4.8, 3.0, -.2), (4.62, 3.7, -.2)], [.72, .6, .5, .41])
    s = bpy.context.scene
    for name, build in (('mano_dietro', back), ('mano_davanti', front), ('mano_manica', None)):
        preview.clear()
        surfaces.MATS['Mano'] = ('F1ECE8', None, 1, .22, 0, 0)
        if build:
            O = organic(name, build, 5200, .045, 5, 'Mano')
            M = Mesh(name)
            M.add(O.v, O.f, 'Mano', True, orient=False)
            if name == 'mano_davanti':
                # unghia del pollice
                M.ball((4.56, 3.76, -.47), (.15, .22, .05), 'Mano', 20, 12)
        else:
            M = Mesh(name)
            M.loft([[(x + w * m.cos(a) * .87, y + w * m.cos(a) * .47, z + w * m.sin(a)) for a in [k * TAU / 40 for k in range(40)]] for x, y, z, w in ((5.55, -1.1, .9, 1.02), (5.6, -1.2, .9, 1.12), (5.95, -1.85, 1, 1.1), (6.0, -1.95, 1, 1.02), (6.6, -3.0, 1.1, 1.1), (7.4, -4.4, 1.2, 1.25))], 'Mano')
        M.build(surfaces.blender)
        preview.stage((38, 62), 2.0, (.9, .92, 1), .62, 28, (920, 920))
        s.render.film_transparent = True
        c = bpy.data.cameras.new('orto'); c.type, c.ortho_scale = 'ORTHO', 9.2
        o = bpy.data.objects.new('orto', c); s.collection.objects.link(o)
        o.location = to_blender((3.4, 1.4, -20)); o.rotation_euler = (m.pi / 2, 0, m.pi)
        s.camera = o; s.render.filepath = str(out / f'{name}.png'); s.render.image_settings.color_mode = 'RGBA'
        bpy.ops.render.render(write_still=True)
        surfaces.icon_meta(out / f'{name}.png')


def filato():
    M = Mesh('filato')
    M.cyl((0, 0, 0), (0, 1.5, 0), .035, 'Cream', n=10)
    r = random.Random(2)
    for i in range(16):
        a = i * 2.4
        M.ball((.2 * m.cos(a), 1.25 + i * .055, .2 * m.sin(a)), (.34, .28, .34), 'Pink', 16, 11, .1, i)
    return M


def mela():
    M = Mesh('mela')
    M.cyl((0, 0, 0), (0, 1.0, 0), .05, 'Cream', n=10); M.ball((0, 1.25, 0), (.48, .44, .48), 'Apple', 28, 18); M.lathe((0, .84, 0), [(.12, 0), (.3, .03), (.42, .14)], 'Orange', 24)
    return M


def cornetto_():
    """Senza piattino, da tenere in mano."""
    M = Mesh('cornetto_')
    for i in range(9):
        a = m.radians(-20 + i * 27.5); q = 1 - abs(i - 4) / 5.2
        M.ball((.72 * m.cos(a), .55 + .06 * q, .72 * m.sin(a) - .3), (.2 + .17 * q, .16 + .2 * q, .2 + .17 * q), 'Crust' if i % 2 else 'Bread', 16, 11)
    return M


def tazza():
    M = Mesh('tazza')
    M.lathe((0, 0, 0), [(.3, 0), (.5, .16), (.58, .72), (.53, .72)], 'White', 34); M.cyl((0, .64, 0), (0, .66, 0), .53, 'Yellow', n=32); M.tube([(.54, .56, 0), (.85, .56, 0), (.85, .24, 0), (.48, .2, 0)], .065, 'White', 10)
    for k in range(8):
        b = k * TAU / 8; M.ball((.18 * m.cos(b), .67, .18 * m.sin(b)), (.1, .03, .1), 'White', 10, 6)
    M.ball((0, .69, 0), (.1, .05, .1), 'Orange', 12, 8)
    return M


# tutto cio' che si compra e si tiene: nome dell'oggetto nel gioco -> modello
FOOD = dict(giornale='news', gratta='gratta', fiori='fiori', kit='kit', deck='mazzo', magnet='magnet', horn='horn', orologio='orologio', anello='anello', gemelli='gemelli', collana='collana', dente='dente', spilla='spilla', crowbar='crowbar', cutter='cutter', loot='loot', key='key', cups='cups', filato='filato', mela='mela', coffee='coffee', cornetto='cornetto_', spritz='spritz', energy='energy', panino='panino', gomme='gomme', camomilla='tazza', telefono='telefono')


def telefono():
    M = Mesh('phone')
    M.box((0, .95, 0), (.95, 1.8, .13), 'Black', .1); M.box((0, .95, -.07), (.84, 1.66, .02), 'Blue', .03)
    for i in range(3):
        for j in range(4):
            M.box((-.27 + i * .27, .45 + j * .3, -.09), (.19, .19, .02), ['Red', 'Yellow', 'Green', 'Orange', 'Cream'][(i + j * 2) % 5], .03)
    M.box((0, 1.68, -.085), (.3, .06, .02), 'Black', .02)
    return M


def moods(d):
    """La guardia secondo il sospetto: dorme, sbircia, guarda, fissa, vi ha visti."""
    base = [k for k in d['kit'] if k[0][:3] != 'Lid' and k[0] != 'Cheeks']
    for i, (lid_, gaze, up, tilt) in enumerate(((None, 0, -.012, -10), (.5, .021, -.004, -4), (.38, 0, .012, 0), (.24, 0, -.004, 20), (.1, 0, .004, 27))):
        lids = [['Blink', 'head', 1]] if lid_ is None else [[{.5: 'Lid4', .38: 'Lid0', .24: 'Lid2', .1: 'Lid1'}[lid_], 'head', s] for s in (1, -1)]
        yield dict(d, n=f'mood{i}', kit=base + lids, gaze=gaze, up=up, tilt=tilt)


def portraits(out, only=None):
    """Ritratti: gli stessi pezzi e colori scelti da Outfit.cs, scritti in ritratti.json dallo strumento di anteprima."""
    import folk, json, pathlib
    from mathutils import Matrix, Vector
    import math
    s = bpy.context.scene
    preview.clear()
    ex = {o.name: o for o in folk.extras(lambda n: bpy.data.materials.get(n) or bpy.data.materials.new(n))}
    cast = json.loads((pathlib.Path(__file__).parent / 'ritratti.json').read_text())
    cast += moods(next(d for d in cast if d['n'] == 'guardia'))
    for d in cast:
        if only and not d['n'].startswith(only):
            continue
        keep, hs = [], d['hs']
        kit = [k for k in d['kit'] if not k[1].startswith(('knee', 'foot', 'hip', 'body'))] + ([] if d['n'] == 'mood0' else [['Pupils', 'head', 1]]) + ([['Brow', 'head', 1], ['Brow', 'head', -1]] if d['brow'] else [])
        for n, j, mir, *w in kit:
            q = ex[n].copy(); q.data = q.data.copy(); q.hide_render = False
            s.collection.objects.link(q)
            dx = .2 * mir if j[:3] in ('arm', 'elb') else 0
            head = Matrix.Translation((0, 0, 1.24)) @ Matrix.Diagonal((hs[0], hs[2], hs[1], 1)) @ Matrix.Translation((0, 0, -1.24)) if j == 'head' else Matrix.Identity(4)
            q.matrix_world = head @ Matrix.Translation((-dx, 0, 0)) @ Matrix.Diagonal((mir * (w[0] if w else 1), w[0] if w else 1, 1, 1)) @ ex[n].matrix_world
            if n == 'Pupils' and d.get('gaze'):
                q.matrix_world = Matrix.Translation((d['gaze'], 0, 0)) @ q.matrix_world
            if n == 'Brow' and 'tilt' in d:
                c = Matrix.Translation(q.matrix_world @ (sum((v.co for v in q.data.vertices), Vector()) / len(q.data.vertices)))
                q.matrix_world = Matrix.Translation((0, 0, d['up'])) @ c @ Matrix.Rotation(math.radians(d['tilt'] * mir), 4, 'Y') @ c.inverted() @ q.matrix_world
            for i, mt in enumerate(q.data.materials):
                h = d['col'][mt.name.split('.')[0]][0]
                surfaces.MATS['X' + h] = (h, None, 1, .2, 0, 0)
                q.data.materials[i] = surfaces.blender('X' + h)
            keep.append(q)
        for o in ex.values():
            o.hide_render = True
        preview.stage((38, 160), 3.2, (.85, .85, .95), 1.0, 18, (256, 256))
        s.render.film_transparent = True
        top = 1.24 + .4 * hs[1]
        near = d['n'].startswith('mood')
        preview.shot(out / f"face_{d['n']}.png", (-.3, 1.62, 2.7) if near else (-.55, top - .06, 2.7), (0, 1.585, 0) if near else (0, top - .12, 0), 10.6 if near else 18)
        surfaces.icon_meta(out / f"face_{d['n']}.png")
        for q in keep + [o for o in bpy.data.objects if o.type in ('LIGHT', 'CAMERA')]:
            bpy.data.objects.remove(q)


def thing(name):
    import props
    return props.ALL[name]()


def render(out):
    grip(out)
    out.mkdir(parents=True, exist_ok=True)
    s = bpy.context.scene
    for f, yaw in ((filato, 0), (mela, 0), (cups, 0), (coffee, 0), (crowbar, 0), (cutter, 0), (loot, 0), (key, -14), (cash, 22), (trophy, 0), (news, 0), (crown, 10), (telefono, -18), (cornetto, 0), (spritz, 0), (energy, 0), (panino, 24), (gomme, 14), (gratta, 8), (fiori, 0), (kit, 20), (camomilla, 12), (mazzo, 0), (magnet, 12), (horn, 0), (pasta, 0), (orologio, 14), (anello, 24), (gemelli, 14), (collana, 0), (dente, 16), (spilla, 0)):
        preview.clear()
        M = f()
        o = M.build(surfaces.blender)
        o.rotation_euler[2] = m.radians(yaw)
        preview.stage((42, 35), 3.4, (.8, .85, .95), 1.1, 24, (192, 192))
        s.render.film_transparent = True
        ys = [p[1] for p in M.v]
        c = (min(ys) + max(ys)) / 2
        r = max(max(ys) - c, max(abs(p[0]) for p in M.v), .8)
        preview.shot(out / f'{f.__name__}.png', (0, c + r * (4.6 if f in (news, pasta, cornetto) else 1.7), -r * (3.4 if f in (news, pasta, cornetto) else 5.4)), (0, c, 0), 24)
        surfaces.icon_meta(out / f'{f.__name__}.png')
    portraits(out)
    # miniature del catalogo: gli stessi modelli che compaiono in sala
    for n in THINGS:
        preview.clear()
        M = thing(n)
        car = n.startswith('Car') or n in ('Van', 'Apetta')
        M.build(surfaces.blender)
        if car:
            import props
            k = {'CarCity': (.33, .76, 1.08, -1.08), 'CarClassic': (.42, .8, 1.16, -1.16), 'CarSport': (.36, .82, 1.2, -1.2), 'Van': (.37, .84, 1.42, -1.5), 'CarSpider': (.35, .8, 1.24, -1.22), 'CarLimo': (.36, .82, 2.05, -2.02), 'Apetta': (.27, .62, 1.02, -.92)}[n]
            for i in range(4):
                w = props.ALL[{'CarCity': 'WheelCity', 'CarSport': 'WheelSport', 'CarSpider': 'WheelWire', 'CarClassic': 'WheelOff', 'Van': 'WheelVan', 'Apetta': 'WheelVan', 'CarLimo': 'WheelLux'}.get(n, 'Wheel')]().build(surfaces.blender)
                preview.place(w, (i % 2 * 2 - 1) * (.03 if n == 'Apetta' and i < 2 else k[1]), k[0], k[2] if i < 2 else k[3])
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
