"""Il laboratorio nella grotta: tre banchi, lo scaffale, le casse del furgoncino e la merce. Chi lavora sta davanti, a -z."""
import math as m, random
import numpy as np
from props import prop, Mesh
from kit import TAU, rounded


def die(M, p, s, mat='Cream', pip='Black', yaw=0):
    with M.at(*p, yaw):
        M.box((0, 0, 0), (s, s, s), mat, s * .16)
        for face, dots in (('y', ((-.24, -.26), (-.24, 0), (-.24, .26), (.24, -.26), (.24, 0), (.24, .26))), ('z', ((-.24, .24), (.24, -.24), (0, 0))), ('x', ((-.22, .22), (.22, -.22), (.22, .22), (-.22, -.22)))):
            for a, b in dots:
                c = {'y': (a * s, s / 2, b * s), 'z': (a * s, b * s, -s / 2), 'x': (-s / 2, a * s, b * s)}[face]; r = s * .085; q = s * .02
                M.ball(c, {'y': (r, q, r), 'z': (r, r, q), 'x': (q, r, r)}[face], pip, 9, 6)


def bench(M, w=1.5, d=.72, h=.86, top='Wood'):
    M.box((0, h, 0), (w, .07, d), top, .015)
    for x in (-w / 2 + .08, w / 2 - .08):
        for z in (-d / 2 + .08, d / 2 - .08):
            M.box((x, h / 2 - .02, z), (.09, h - .04, .09), 'WoodDark', .012)
    M.box((0, .22, .05), (w - .16, .04, d - .2), 'WoodPale', .01); M.box((0, h - .12, d / 2 - .06), (w - .1, .14, .03), 'WoodDark', .008)


@prop
def BancoDadi():
    M = Mesh('BancoDadi'); bench(M)
    M.cyl((-.34, .9, .12), (-.34, .93, .12), .19, 'Iron', n=24); M.cyl((-.34, .92, .22), (-.34, 1.62, .22), .035, 'Chrome', n=14); M.box((-.34, 1.5, .1), (.2, .26, .38), 'Green', .035); M.cyl((-.34, 1.63, .18), (-.34, 1.72, .18), .1, 'Black', n=20)
    M.cyl((-.34, 1.4, -.02), (-.34, 1.24, -.02), .04, 'Steel', n=14); M.cyl((-.34, 1.24, -.02), (-.34, 1.06, -.02), .012, 'Chrome', n=8)
    for a in (0, 2.1, 4.2):
        M.cyl((-.23, 1.48, .06), (-.13, 1.48 + .16 * m.sin(a), .06 + .16 * m.cos(a)), .012, 'Chrome', n=7); M.ball((-.13, 1.48 + .16 * m.sin(a), .06 + .16 * m.cos(a)), .026, 'Red', 9, 7)
    M.box((-.34, .96, -.02), (.16, .06, .12), 'Steel', .01); die(M, (-.34, 1.02, -.02), .06)
    r = random.Random(3)
    for i in range(13):
        die(M, (.2 + r.uniform(-.1, .34), .925 + (.06 if i > 9 else 0), r.uniform(-.24, .2)), .062, r.choice(('Cream', 'Cream', 'Red', 'Teal')), 'Black' if i % 3 else 'Cream', r.uniform(0, 360))
    M.lathe((.62, .895, .2), [(.07, 0), (.08, .1), (.075, .11), (.001, .02)], 'Steel', 16); M.ball((.62, .95, .2), (.06, .03, .06), 'Iron', 10, 6)
    M.tube([(.1, .9, .3), (.1, 1.42, .3), (.12, 1.55, .15), (.14, 1.5, 0)], .016, 'Black', 7); M.lathe((.14, 1.38, -.02), [(.11, 0), (.09, .07), (.03, .13)], 'Red', 18); M.ball((.14, 1.39, -.02), .045, 'Bulb', 10, 7)
    M.solid((0, .6, 0), (1.5, 1.2, .72)); return M


@prop
def BancoCarte():
    M = Mesh('BancoCarte'); bench(M, top='WoodPale'); M.box((-.28, .92, .05), (.52, .06, .46), 'Iron', .015); M.box((-.28, 1.4, .05), (.52, .08, .46), 'Iron', .015)
    for x in (-.5, -.06):
        M.cyl((x, .94, .22), (x, 1.4, .22), .03, 'Chrome', n=12)
    M.cyl((-.28, 1.12, .05), (-.28, 1.72, .05), .032, 'Chrome', n=14); M.box((-.28, 1.1, .05), (.42, .05, .36), 'Steel', .01); M.lathe((-.28, 1.7, .05), [(.26, 0), (.29, .02), (.26, .04)], 'Red', 26)
    for a in (0, m.pi / 2, m.pi, 3 * m.pi / 2):
        M.cyl((-.28, 1.72, .05), (-.28 + .26 * m.cos(a), 1.72, .05 + .26 * m.sin(a)), .014, 'Red', n=7)
    for i in range(9):
        M.box((-.28 + .002 * (i % 3), .958 + i * .012, .05), (.2, .01, .28), 'Red' if i % 2 else 'Cream', .003)
    for i in range(5):
        a = (i - 2) * 13
        with M.at(.34 + (i - 2) * .075, .899 + i * .004, -.08 + abs(i - 2) * .014, a):
            M.box((0, 0, 0), (.13, .004, .19), 'Cream'); M.box((0, .0026, 0), (.11, .002, .17), 'Red' if i % 2 else 'Teal'); M.ball((.035, .004, .06), (.008, .002, .008), 'Yellow', 7, 4)
    for k, c in ((0, 'Red'), (1, 'Black'), (2, 'Teal')):
        M.lathe((.36 + k * .13, .895, .24), [(.04, 0), (.045, .06), (.022, .08), (.022, .1)], c, 12)
    M.cyl((.2, .9, .2), (.27, 1.0, .24), .008, 'Wood', n=6); M.lathe((.62, 1.12, -.1), [(.001, 0), (.075, .012), (.001, .024)], 'Glass', 18); M.tube([(.62, 1.13, -.02), (.64, 1.0, .16), (.64, .9, .16)], .01, 'Ottone', 6)
    M.solid((0, .6, 0), (1.5, 1.2, .72)); return M


@prop
def BancoStampa():
    M = Mesh('BancoStampa'); bench(M, 1.7, .8); M.box((-.3, 1.08, .06), (.86, .36, .56), 'Teal', .035); M.box((-.3, 1.28, .06), (.8, .05, .5), 'Cream', .015); M.box((-.3, 1.02, -.24), (.6, .035, .05), 'Black', .006)
    M.box((-.3, .945, -.36), (.56, .015, .28), 'Cream', .004)
    for i in range(3):
        for j in range(2):
            c = ('Yellow', 'Pink', 'Teal')[(i + j) % 3]; M.box((-.48 + i * .18, .957, -.42 + j * .13), (.15, .004, .11), c); M.box((-.48 + i * .18, .961, -.43 + j * .13), (.1, .003, .03), 'Steel')
    for i, c in enumerate(('Red', 'Yellow', 'Blue', 'Black')):
        M.cyl((-.58 + i * .19, 1.3, .06), (-.58 + i * .19, 1.42, .06), .065, c, n=18); M.cyl((-.58 + i * .19, 1.42, .06), (-.58 + i * .19, 1.44, .06), .07, 'Steel', n=18)
    M.box((.08, 1.2, -.22), (.08, .05, .02), 'NeonGreen'); M.ball((.02, 1.1, -.235), .022, 'Red', 9, 7)
    for i in range(12):
        M.box((.5 + .004 * (i % 3), .9 + i * .014, .1), (.3, .012, .4), 'Cream' if i % 3 else 'Cardboard', .002)
    M.box((.52, .93, -.24), (.34, .02, .2), 'WoodDark', .004); M.box((.52, .95, -.24), (.24, .012, .1), 'Yellow', .003); M.solid((0, .7, 0), (1.7, 1.4, .8)); return M


@prop
def Scaffale():
    M = Mesh('Scaffale'); r = random.Random(8)
    for x in (-.72, .72):
        for z in (-.18, .18):
            M.box((x, .95, z), (.05, 1.9, .05), 'Steel', .006)
    for y in (.16, .68, 1.2, 1.74):
        M.box((0, y, 0), (1.5, .035, .42), 'Wood', .006)
    for y, c, n in ((.18, 'Cardboard', 3), (.7, 'Cardboard', 3)):
        for i in range(n):
            M.box((-.48 + i * .48, y + .15, 0), (.38, .3, .32), 'Cardboard' if i % 2 else 'CardboardDark', .012); M.box((-.48 + i * .48, y + .301, 0), (.05, .004, .32), 'Cream')
    for i in range(6):
        die(M, (-.56 + (i % 3) * .1, 1.25 + (.075 if i > 2 else 0), -.03 + (i % 2) * .05), .075, ('Cream', 'Red', 'Teal')[i % 3], 'Black', i * 37)
    for i in range(4):
        M.box((-.06 + (i % 2) * .15, 1.245 + (i // 2) * .05, 0), (.12, .045, .17), ('Red', 'Teal')[i % 2], .006); M.box((-.06 + (i % 2) * .15, 1.269 + (i // 2) * .05, 0), (.07, .004, .1), 'Cream')
    for i in range(5):
        M.box((.42, 1.23 + i * .022, 0), (.3, .02, .22), ('Yellow', 'Pink')[i % 2], .003)
    M.lathe((-.4, 1.76, 0), [(.09, 0), (.1, .2), (.05, .26), (.05, .3)], 'Glass', 16); M.box((.3, 1.84, 0), (.4, .16, .28), 'Green', .02); M.solid((0, .95, 0), (1.5, 1.9, .44)); return M


@prop
def CassaMerce():
    """Cassa di cartone del fornitore, con nastro e un dado stampato sopra."""
    M = Mesh('CassaMerce'); M.box((0, .24, 0), (.62, .48, .5), 'Cardboard', .015); M.box((0, .484, 0), (.08, .006, .502), 'Cream'); M.box((0, .24, -.253), (.08, .48, .004), 'Cream')
    M.box((.17, .27, -.254), (.15, .15, .004), 'CardboardDark')
    for x, y in ((-.04, .04), (.04, -.04), (0, 0)):
        M.ball((.17 + x, .27 + y, -.257), (.014, .014, .003), 'Cream', 8, 5)
    return M


@prop
def MerceDadi():
    M = Mesh('MerceDadi'); die(M, (-.11, .13, 0), .24, 'Cream', 'Red', 24); die(M, (.15, .11, -.1), .21, 'Red', 'Cream', -18); return M


@prop
def MerceMazzi():
    M = Mesh('MerceMazzi')
    for i in range(12):
        with M.at(0, .012 + i * .013, 0, 14 + i * .8):
            M.box((0, 0, 0), (.3, .012, .42), 'Cream' if i % 2 else 'Red', .004)
    with M.at(0, .176, 0, 26):
        M.box((0, 0, 0), (.3, .01, .42), 'Red', .004); M.box((0, .006, 0), (.24, .004, .36), 'Cream'); M.box((0, .009, 0), (.2, .004, .32), 'Red'); M.ball((.09, .013, .13), (.022, .006, .022), 'Yellow', 10, 6)
    return M


@prop
def MerceGratta():
    M = Mesh('MerceGratta')
    for i, c in enumerate(('Teal', 'Pink', 'Yellow')):
        with M.at(-.05 + i * .06, .012 + i * .014, .04 - i * .05, -16 + i * 17):
            M.box((0, 0, 0), (.46, .012, .3), c, .008); M.box((-.02, .008, .05), (.36, .006, .09), 'Steel', .006); M.box((0, .008, -.08), (.3, .005, .06), 'Cream', .003); M.text('$', (.16, .012, -.08), .08, 'Red', .004, tilt=90) if False else M.ball((.17, .01, .05), (.03, .006, .03), 'Red', 12, 6)
    return M
