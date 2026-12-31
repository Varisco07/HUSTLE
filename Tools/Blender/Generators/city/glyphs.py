"""Simboli della mappa: sagome bianche, leggibili anche a 20 pixel. Si lancia da solo: python glyphs.py"""
import math as m, pathlib, sys
from PIL import Image, ImageDraw
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import surfaces

N = 384


def new():
    im = Image.new('L', (N, N), 0)
    return im, ImageDraw.Draw(im)


def s(*v):
    return [q * N / 100 for q in v]


def poly(g, pts, c=255):
    g.polygon([tuple(s(*p)) for p in pts], fill=c)


def box(g, a, b, c, d, r=3, f=255):
    g.rounded_rectangle(s(a, b, c, d), r * N / 100, fill=f)


def dot(g, x, y, r, f=255, ry=None):
    ry = ry or r
    g.ellipse(s(x - r, y - ry, x + r, y + ry), fill=f)


def line(g, pts, w, f=255):
    g.line([tuple(s(*p)) for p in pts], fill=f, width=int(w * N / 100), joint='curve')
    for p in (pts[0], pts[-1]):
        dot(g, *p, w / 2, f)


def casa(g): poly(g, [(50, 12), (92, 50), (80, 50), (80, 88), (20, 88), (20, 50), (8, 50)]); box(g, 41, 58, 59, 88, 2, 0)
def bicchieri(g):
    for x in (24, 50, 76):
        poly(g, [(x - 8, 34), (x + 8, 34), (x + 13, 74), (x - 13, 74)])
    dot(g, 50, 86, 6)
def carrello(g): line(g, [(8, 18), (22, 18), (34, 62), (80, 62)], 8); poly(g, [(26, 28), (92, 28), (84, 56), (34, 56)]); dot(g, 42, 80, 8); dot(g, 74, 80, 8)
def tazza(g): box(g, 16, 34, 70, 80, 10); g.ellipse(s(60, 40, 92, 68), outline=255, width=int(N * .07)); [line(g, [(x, 24), (x + 4, 16), (x, 8)], 5) for x in (32, 52)]
def maglia(g): poly(g, [(34, 14), (44, 22), (56, 22), (66, 14), (94, 32), (82, 52), (72, 46), (72, 88), (28, 88), (28, 46), (18, 52), (6, 32)])
def gemma(g): poly(g, [(28, 18), (72, 18), (94, 42), (50, 90), (6, 42)]); line(g, [(8, 42), (92, 42)], 4, 0); line(g, [(50, 88), (34, 42), (44, 20)], 4, 0); line(g, [(50, 88), (66, 42), (56, 20)], 4, 0)
def auto(g): poly(g, [(28, 24), (72, 24), (84, 48), (94, 54), (94, 76), (6, 76), (6, 54), (16, 48)]); poly(g, [(33, 31), (67, 31), (75, 47), (25, 47)], 0); dot(g, 26, 76, 11); dot(g, 74, 76, 11); dot(g, 22, 60, 5, 0); dot(g, 78, 60, 5, 0)
def dollaro(g): line(g, [(68, 30), (52, 22), (34, 30), (36, 46), (64, 54), (66, 70), (48, 80), (31, 71)], 11); line(g, [(50, 8), (50, 92)], 8)
def lavatrice(g): box(g, 14, 8, 86, 92, 8); dot(g, 50, 58, 25, 0); dot(g, 50, 58, 18); dot(g, 45, 53, 7, 0); dot(g, 28, 22, 5, 0); box(g, 50, 18, 76, 26, 3, 0)
def chiave(g): line(g, [(28, 74), (62, 38)], 15); dot(g, 68, 30, 21); poly(g, [(68, 30), (72, -4), (104, 26)], 0); dot(g, 27, 75, 5, 0)
def pizza(g): poly(g, [(8, 26), (92, 26), (50, 94)]); g.pieslice(s(4, 8, 96, 44), 180, 360, fill=255); [dot(g, x, y, 7, 0) for x, y in ((36, 40), (62, 42), (50, 62))]
def guantone(g): dot(g, 52, 38, 30); box(g, 24, 30, 82, 66, 14); dot(g, 24, 46, 14); box(g, 32, 72, 78, 92, 5)
def luna(g): dot(g, 48, 50, 40); dot(g, 66, 40, 33, 0); poly(g, [(74, 52), (78, 64), (91, 64), (81, 72), (85, 84), (74, 77), (63, 84), (67, 72), (57, 64), (70, 64)])
def corona(g): poly(g, [(8, 30), (30, 52), (50, 14), (70, 52), (92, 30), (82, 78), (18, 78)]); box(g, 18, 82, 82, 92, 3); [dot(g, *p, 6) for p in ((8, 28), (50, 13), (92, 28))]
def dadi(g): box(g, 8, 34, 58, 84, 10); [dot(g, *p, 5, 0) for p in ((21, 47), (45, 47), (33, 59), (21, 71), (45, 71))]; poly(g, [(52, 24), (78, 10), (94, 40), (70, 62), (64, 60), (64, 32)]); [dot(g, *p, 4.5, 0) for p in ((74, 26), (80, 42))]
def cassa(g): box(g, 10, 22, 90, 86, 5); line(g, [(12, 44), (88, 44)], 4, 0); box(g, 42, 22, 58, 58, 1, 0); box(g, 45, 22, 55, 54, 1)
def autobus(g): box(g, 12, 10, 88, 80, 10); box(g, 20, 20, 80, 46, 4, 0); dot(g, 28, 64, 6, 0); dot(g, 72, 64, 6, 0); box(g, 20, 80, 36, 92, 3); box(g, 64, 80, 80, 92, 3)
def forbici(g): line(g, [(30, 66), (78, 10)], 9); line(g, [(70, 66), (22, 10)], 9); [g.ellipse(s(x - 15, 62, x + 15, 92), outline=255, width=int(N * .08)) for x in (24, 76)]
def croce(g): box(g, 36, 8, 64, 92, 4); box(g, 8, 36, 92, 64, 4)
def bottiglia(g): box(g, 34, 38, 66, 94, 8); poly(g, [(34, 46), (43, 28), (57, 28), (66, 46)]); box(g, 43, 6, 57, 34, 3); box(g, 34, 56, 66, 74, 1, 0)
def biglietto(g): box(g, 6, 24, 94, 76, 6); [dot(g, x, y, 7, 0) for x, y in ((6, 50), (94, 50))]; poly(g, [(50, 32), (55, 45), (69, 45), (58, 54), (62, 68), (50, 60), (38, 68), (42, 54), (31, 45), (45, 45)], 0)
def lampada(g): poly(g, [(32, 12), (68, 12), (84, 50), (16, 50)]); box(g, 45, 50, 55, 82, 1); box(g, 28, 80, 72, 92, 5)
def distintivo(g): poly(g, [(50, 6), (62, 16), (82, 14), (84, 42), (76, 68), (50, 94), (24, 68), (16, 42), (18, 14), (38, 16)]); poly(g, [(50, 28), (56, 43), (72, 43), (59, 53), (64, 69), (50, 59), (36, 69), (41, 53), (28, 43), (44, 43)], 0)
def pugno(g): box(g, 20, 34, 80, 72, 12); [box(g, 20 + i * 15, 22, 34 + i * 15, 56, 6) for i in range(4)]; box(g, 30, 72, 70, 92, 3); [line(g, [(34.5 + i * 15, 28), (34.5 + i * 15, 50)], 2.4, 0) for i in range(3)]
def freccia(g): poly(g, [(50, 4), (88, 92), (50, 72), (12, 92)])
def socio(g): dot(g, 50, 28, 21); g.pieslice(s(12, 52, 88, 132), 180, 360, fill=255)
def scooter(g): g.ellipse(s(8, 60, 36, 88), outline=255, width=int(N * .08)); g.ellipse(s(64, 60, 92, 88), outline=255, width=int(N * .08)); line(g, [(24, 66), (54, 66), (70, 28), (56, 22)], 9); poly(g, [(14, 44), (46, 44), (54, 64), (18, 60)]); line(g, [(70, 30), (78, 70)], 8)
def furgone(g): poly(g, [(6, 24), (62, 24), (62, 36), (80, 36), (94, 56), (94, 76), (6, 76)]); poly(g, [(68, 42), (78, 42), (86, 55), (68, 55)], 0); dot(g, 28, 77, 11); dot(g, 74, 77, 11)
def esclama(g): box(g, 40, 8, 60, 64, 8); dot(g, 50, 82, 11)

def banca(g): poly(g, [(50, 8), (94, 34), (6, 34)]); [box(g, x, 40, x + 11, 74, 1) for x in (14, 34, 55, 75)]; box(g, 6, 78, 94, 90, 2)


ALL = [banca, casa, bicchieri, carrello, tazza, maglia, gemma, auto, dollaro, lavatrice, chiave, pizza, guantone, luna, corona, dadi, cassa, autobus, forbici, croce, bottiglia, biglietto, lampada, distintivo, pugno, freccia, socio, scooter, furgone, esclama]
if __name__ == '__main__':
    out = surfaces.OUT / 'Icons'
    for f in ALL:
        im, g = new()
        f(g)
        a = im.resize((128, 128), Image.LANCZOS)
        w = Image.new('L', (128, 128), 255)
        p = out / f'm_{f.__name__}.png'
        Image.merge('RGBA', (w, w, w, a)).save(p, optimize=True)
        surfaces.icon_meta(p)
    print(len(ALL), 'simboli')
