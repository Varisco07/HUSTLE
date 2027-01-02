"""Texture procedurali ripetibili, materiali URP (.mat con .meta) e gemelli Blender."""
import hashlib, pathlib, re
import numpy as np
import bpy
from PIL import Image

P = pathlib.Path(__file__).resolve().parents[4]
OUT = P / 'Assets/Resources/City'
N = 512
rng = np.random.default_rng(404)


def guid(path):
    return hashlib.md5(('hustle04/' + str(path)).encode()).hexdigest()


def haze(beta=2.0, lo=1, hi=200, sx=1, sy=1):
    """Rumore periodico filtrato nello spettro, 0..1."""
    f = np.fft.fft2(rng.standard_normal((N, N)))
    k = np.hypot(np.fft.fftfreq(N)[:, None] * N * sy, np.fft.fftfreq(N)[None] * N * sx)
    w = np.where((k >= lo) & (k <= hi), 1 / np.maximum(k, 1) ** (beta / 2), 0)
    a = np.fft.ifft2(f * w).real
    a = (a - a.mean()) / a.std()
    return np.clip(.5 + a * .19, 0, 1)


yy, xx = np.mgrid[0:N, 0:N] / N


def bricks(cols, rows, gap, shift=.5):
    y = yy * rows
    r = np.floor(y)
    x = xx * cols + (r % 2) * shift
    fx, fy = x % 1, y % 1
    d = np.minimum(np.minimum(fx, 1 - fx) * (rows / cols), np.minimum(fy, 1 - fy))
    ids = (r * 37 + np.floor(x) % cols).astype(int)
    tone = rng.random(4000)[ids % 4000]
    return np.clip(d / gap, 0, 1), tone


def cells(count, seed=1):
    """Voronoi periodico: distanza dal bordo e identita'."""
    g = np.random.default_rng(seed)
    pts = g.random((count, 2))
    d1, d2, own = np.full((N, N), 9.), np.full((N, N), 9.), np.zeros((N, N), int)
    for i, (px, py) in enumerate(pts):
        dx, dy = np.abs(xx - px), np.abs(yy - py)
        d = np.hypot(np.minimum(dx, 1 - dx), np.minimum(dy, 1 - dy))
        near = d < d1
        d2 = np.where(near, d1, np.minimum(d2, d))
        own = np.where(near, i, own)
        d1 = np.where(near, d, d1)
    return d2 - d1, g.random(count)[own]


def recipe():
    fine, soft, broad = haze(.6, 20), haze(2.4, 2), haze(3, 1, 12)
    crack = np.clip(1 - np.abs(haze(2.2, 2, 60) - .5) * 60, 0, 1) * (broad > .56)
    t = {}
    t['Plaster'] = (.86 + .16 * (soft - .5) + .12 * (fine - .5) - .14 * np.clip(broad - .55, 0, 1) * 2 - .05 * crack, soft * .5 + fine * .3 - crack * .1, 1.8)
    d, tone = bricks(4, 12, .12)
    t['Brick'] = ((.55 + .45 * d) * (.78 + .26 * tone) + .1 * (fine - .5), d * .8 + .2 * fine, 4)
    peb, pid = cells(900, 3)
    t['Asphalt'] = (.74 + .2 * (pid - .5) + .22 * (fine - .5) + .2 * (broad - .5) - .12 * crack, np.clip(peb * 28, 0, 1) * .4 + fine * .4 - crack * .3, 2.2)
    d, tone = bricks(4, 4, .035, .5)
    t['Paving'] = ((.62 + .38 * d) * (.86 + .2 * tone) + .12 * (soft - .5) + .1 * (fine - .5), d * .8 + .15 * fine, 3.5)
    e, pid = cells(120, 7)
    s = np.clip(e * 26, 0, 1)
    t['Cobble'] = ((.68 + .32 * s) * (.8 + .26 * pid) + .08 * (fine - .5), np.sqrt(s) + .12 * fine, 6)
    rows, cols = 8, 10
    u = (xx * cols) % 1
    w = (yy * rows) % 1
    tone = rng.random((rows, cols))[(yy * rows).astype(int) % rows, (xx * cols).astype(int) % cols]
    hump = np.sqrt(np.clip(1 - (2 * u - 1) ** 2, 0, 1))
    t['RoofTile'] = ((.5 + .5 * hump) * (.72 + .28 * w) * (.8 + .3 * tone), hump * .8 + (1 - w) * .5, 7)
    plank = (xx * 6) % 1
    pid = rng.random(6)[(xx * 6).astype(int) % 6]
    grain = haze(1.5, 4, 220, sx=.35, sy=5)
    edge = np.clip(np.minimum(plank, 1 - plank) / .03, 0, 1)
    t['Wood'] = ((.45 + .55 * edge) * (.72 + .22 * pid) + .42 * (grain - .5), edge * .6 + grain * .4, 3)
    t['Metal'] = (.85 + .2 * (haze(1, 4, 220, 6, .3) - .5) - .22 * np.clip(broad - .6, 0, 1) * 2, soft * .3 + fine * .15, 1)
    strata = haze(2.2, 2, 60, 3.2, .7)
    ridge = 1 - np.abs(haze(2.2, 2, 80) - .5) * 4
    t['Rock'] = (.86 + .3 * (strata - .5) + .08 * (ridge - .5) + .07 * (fine - .5), strata * .6 + ridge * .2 + fine * .05, 2.6)
    blade = haze(.7, 30, 250, 2.4, .8)
    # velo d'acqua: lingue verticali chiare e scure, si ripete in altezza
    s_ = sum(a * np.sin(2 * np.pi * (f_ * xx + p_ + .035 * np.sin(2 * np.pi * (yy * q_ + p_)))) for f_, p_, a, q_ in ((3, .1, .5, 1), (7, .6, .35, 2), (13, .3, .3, 1), (29, .8, .2, 3)))
    s_ = np.clip(.72 + .3 * s_, 0, 1)
    t['Fall'] = (np.stack([.42 + .58 * s_, .7 + .3 * s_, .8 + .2 * s_], -1), s_, 3)
    t['Grass'] = (.72 + .5 * (blade - .5) + .4 * (soft - .5), blade, 4)
    t['Concrete'] = (.86 + .2 * (soft - .5) + .1 * (fine - .5) + .08 * (broad - .5) - .03 * crack, soft * .3 + fine * .25 - crack * .08, 1.3)
    weave = .5 + .25 * np.sin(xx * 2 * np.pi * 64) + .25 * np.sin(yy * 2 * np.pi * 64)
    t['Fabric'] = (.8 + .16 * (weave - .5) + .1 * (soft - .5), weave, 1.6)
    d, tone = bricks(4, 4, .025, 0)
    t['Tiles'] = ((.6 + .4 * d) * (.94 + .06 * tone) + .04 * (soft - .5), d, 2.5)
    vein = np.clip(1 - np.abs(haze(2.6, 1, 50) - .5) * 26, 0, 1)
    t['Marble'] = (.93 + .1 * (soft - .5) - .22 * vein, soft * 0, 0)
    q = np.abs(((xx * 4) % 1) - .5) + np.abs(((yy * 4) % 1) - .5)
    r = np.hypot(((xx * 4) % 1) - .5, ((yy * 4) % 1) - .5)
    gold = ((np.abs(q - .46) < .035) | (np.abs(r - .2) < .03) | (r < .06)).astype(float)
    base = np.stack([.45 + .5 * gold, .10 + .55 * gold, .12 + .18 * gold], -1) + (.1 * (weave - .5))[..., None]
    t['Carpet'] = (base, weave * .7 + gold * .2, 1.3)
    return t


# nome: colore, texture, metri per ripetizione, lucentezza, metallo, emissione
MATS = {}


def mat(name, hexa, tex=None, tile=1., gloss=.2, metal=0., glow=0.):
    MATS[name] = (hexa, tex, tile, gloss, metal, glow)


for i, c in enumerate(['D9A679', 'C9785A', 'E3CFA4', '8FA39A', 'B9584A', '7F93AD', 'E0B24F', 'CDB7AE', '6E8F7B', 'D8D2C2']):
    mat(f'Wall{i}', c, 'Plaster', 3, .12)
mat('Brick', 'B5694F', 'Brick', 1, .12); mat('BrickDark', '7A4A41', 'Brick', 1, .14)
mat('BrickPale', 'C9AE8C', 'Brick', 1, .12)
mat('Stone', 'BDB4A3', 'Concrete', 2, .18); mat('StoneDark', '6E6A68', 'Concrete', 2, .2)
mat('Paving', 'A9A298', 'Paving', 1.6, .25); mat('Cobble', '8E8780', 'Cobble', 1.8, .3)
mat('Curb', 'C9C3B6', 'Concrete', 2, .22); mat('Asphalt', '55565E', 'Asphalt', 2.4, .22)
mat('Line', 'E8E2D0', 'Concrete', 1, .25); mat('LineGold', 'E0A93E', 'Concrete', 1, .25)
mat('Grass', '7C9E4E', 'Grass', 2.2, .06); mat('GrassDry', '9A9355', 'Grass', 2.2, .06)
mat('Soil', '6B4F3A', 'Rock', 2, .06)
mat('RoofTile', 'B55F42', 'RoofTile', 2, .2); mat('RoofSlate', '59616E', 'RoofTile', 2, .3)
mat('Tar', '4A4A50', 'Asphalt', 3, .12)
mat('Wood', '9A6238', 'Wood', 1.2, .3); mat('WoodDark', '5B3825', 'Wood', 1.2, .38)
mat('WoodPale', 'CFA06A', 'Wood', 1.2, .3); mat('Parquet', 'A8703F', 'Wood', 1, .55)
mat('Iron', '2B2D33', 'Metal', 1.5, .45, .35); mat('Steel', 'A4A8AD', 'Metal', 1.5, .62, .7)
mat('Rust', '8A5136', 'Rock', 1.4, .2, .2); mat('Gold', 'E2AE4A', 'Metal', 1.5, .72, .8)
mat('Chrome', 'D6DADF', None, 1, .9, .9)
mat('Frame', 'EFE6D2', None, 1, .35); mat('FrameGreen', '2F5D50', None, 1, .35)
mat('FrameBrown', '5A3A2A', None, 1, .35); mat('FrameBlue', '35577A', None, 1, .35)
mat('Glass', '24424F', None, 1, .93, .1); mat('Window', 'FFC97A', None, 1, .8, 0, .35)
mat('Rock', 'A3968A', 'Rock', 7, .08); mat('RockWarm', 'BFA281', 'Rock', 7, .08); mat('RockDark', '6B6567', 'Rock', 6, .16)
mat('Snow', 'F2F5FA', 'Plaster', 6, .3); mat('Alpine', '5F7449', 'Grass', 5, .05)
# dal prato della citta' all'erba di montagna, un passo alla volta: il cambio non si vede piu' come una riga
for i, (c, k) in enumerate((('779852', 2.4), ('719052', 2.8), ('6B884F', 3.4), ('657E4C', 4.1))):
    mat(f'Prato{i}', c, 'Grass', k, .055)
mat('CaveRock', '6A625C', 'Rock', 3, .5)
mat('Bark', '5C4637', 'Wood', .7, .08)
for i, c in enumerate(['5E8A3E', '7FA04A', '3F6E45', 'C28A3A']):
    mat(f'Leaf{i}', c, 'Grass', 1.4, .1)
mat('Leaf3', 'C77A2E', 'Grass', 1.4, .1); mat('Leaf4', 'E0A040', 'Grass', 1.4, .1)
mat('Pine', '34573F', 'Grass', 1.2, .08)
mat('Red', 'C4362C', None, 1, .4); mat('Cream', 'F3E7CF', None, 1, .35); mat('Green', '2F7D5B', None, 1, .4)
mat('Blue', '2F6DA8', None, 1, .45); mat('Yellow', 'F0B93A', None, 1, .4); mat('Pink', 'E58AA0', None, 1, .4)
mat('Black', '1C1B1F', None, 1, .4); mat('White', 'F4F3EE', None, 1, .45); mat('Orange', 'E57B31', None, 1, .4)
mat('Teal', '2B8C8C', None, 1, .4); mat('Purple', '6B4A9A', None, 1, .4); mat('Paper', 'DDD0B0', 'Concrete', 1, .1)
mat('FabricRed', 'A83A35', 'Fabric', .5, .1); mat('FabricBlue', '3E5C86', 'Fabric', .5, .1)
mat('FabricGreen', '3D6B52', 'Fabric', .5, .1); mat('FabricCream', 'E6D9BC', 'Fabric', .5, .1)
mat('FabricDark', '35323A', 'Fabric', .5, .12); mat('Leather', '6A3328', 'Plaster', 1, .5)
mat('Felt', '1F7A4F', 'Fabric', .3, .05); mat('FeltRed', '8E2430', 'Fabric', .3, .05)
mat('Carpet', 'FFFFFF', 'Carpet', 2.4, .06); mat('Tiles', 'E4E0D4', 'Tiles', 1.2, .6)
mat('TilesTeal', '7DB0AC', 'Tiles', 1.2, .6); mat('TilesDark', '4C4A52', 'Tiles', 1.2, .65)
mat('Marble', 'F0EAE0', 'Marble', 2.5, .8); mat('MarbleDark', '3A3436', 'Marble', 2.5, .34)
mat('Rubber', '222226', None, 1, .2)
mat('Grafite', '34373E', None, 1, .34); mat('Avorio', 'EFE8DA', None, 1, .34); mat('Gesso', 'E9E0CF', 'Plaster', 4, .12); mat('Cemento', 'A7A6A2', 'Concrete', 3, .3); mat('Velluto', '7A1626', 'Fabric', .35, .16)
for n, c in dict(CarA='B8322A', CarB='E0A52E', CarC='3F6F96', CarD='EDE3CE', CarE='7A2230', CarF='4A7F5E', CarG='D06A28', CarH='7FB0B8', CarI='8A6FA0', CarJ='A8835A').items():
    mat(n, c, None, 1, .82, .25)
mat('Bulb', 'FFD9A0', None, 1, .5, 0, 2.4); mat('NeonPink', 'FF4F8B', None, 1, .5, 0, 3); mat('NeonCyan', '46E0E8', None, 1, .5, 0, 2.6)
mat('NeonGold', 'FFB52E', None, 1, .5, 0, 3); mat('NeonGreen', '58F08A', None, 1, .5, 0, 2.4); mat('NeonRed', 'FF3B30', None, 1, .5, 0, 3)
mat('Screen', '3FB6FF', None, 1, .8, 0, 1.4); mat('HeadLamp', 'FFE08A', None, 1, .8, 0, .75); mat('TailLamp', 'E3231B', None, 1, .7, 0, 1)
mat('Skin', 'BD805F', None, 1, .28); mat('Nail', 'E3B196', None, 1, .5); mat('Sleeve', '394249', None, 1, .1)
for n, c in dict(SignalGreen='58F08A', SignalAmber='FFB52E', SignalRed='FF3B30').items():
    mat(n, c, None, 1, .5, 0, 3)
mat('Ottone', 'D8A840', None, 1, .75, .75); mat('CarGlass', '3A5560', None, 1, .94, .1); mat('Interior', '54463E', 'Plaster', 1, .3); mat('Seat', 'A9794F', 'Fabric', .4, .22); mat('Beam', 'FFE2A8', None, 1, 0, 0, 1.6); mat('Pane', 'BFE3E6', None, 1, .92)
for _i in range(6):
    mat(f'HallWall{_i}', '8E7A66', 'Plaster', 3, .16); mat(f'HallFloor{_i}', '7A6A58', 'Wood', 1, .55)
mat('HallWall', 'A8483C', 'Plaster', 3, .16); mat('HallFloor', 'A8703F', 'Wood', 1, .55); mat('Sand', 'D8C08C', None, 1, .1); mat('Lake', '2C86A6', None, 1, .9, .02, .06); mat('Foam', 'E9F6F8', None, 1, .3, 0, .15)
for _i, _c in enumerate(('EDE3D0', 'EBCF9C', '5E8068', 'E6C3BC', '3F5478', 'E2A27E', 'A9B894', 'D3E8DF', 'B9D3E4')):
    mat(f'In{_i}', _c, None, 1, .08)   # tinte pulite degli interni
mat('CaveWall', '9A7C60', 'Rock', 2.4, .08); mat('CaveDark', '7D6650', 'Rock', 2, .06); mat('CaveFloor', '86694F', 'Rock', 3, .05)
mat('Vine', '5C8A3A', None, 1, .1); mat('VineDark', '456F30', None, 1, .1); mat('Apple', 'C0281F', None, 1, .55); mat('AppleB', 'D9A93A', None, 1, .55); mat('Citrus', 'EE8420', None, 1, .32); mat('Lemon', 'F2CF35', None, 1, .34); mat('Tomato', 'D2371F', None, 1, .62); mat('Pear', 'B9C04A', None, 1, .35); mat('Grape', '5B2A5E', None, 1, .5); mat('GrapeB', 'A9BF55', None, 1, .5); mat('Peach', 'EE9A62', None, 1, .15); mat('Plum', '4A2350', None, 1, .6); mat('Pepper', 'D8B21E', None, 1, .6); mat('Lettuce', '7FB43C', None, 1, .22); mat('LettuceB', 'B9D873', None, 1, .22); mat('Greens', '3F7A2C', None, 1, .2); mat('Stem', '6A5230', None, 1, .1); mat('Bread', 'D9A45C', None, 1, .16); mat('Birch', 'E6E2D8', 'Plaster', .5, .08); mat('Olive', '7E8F5E', 'Grass', 1.4, .1); mat('OliveB', 'A3B07E', 'Grass', 1.4, .1); mat('Blossom', 'EFB4C6', 'Grass', 1.4, .1); mat('BlossomB', 'F7D9E1', 'Grass', 1.4, .1); mat('Birchleaf', 'A9BE4C', 'Grass', 1.4, .1); mat('Rose', 'C22A48', None, 1, .25); mat('Tulip', 'E8562E', None, 1, .3); mat('Lilac', '9A78C8', None, 1, .25); mat('Cardboard', 'B48A5E', 'Concrete', 1, .08); mat('CardboardDark', '9A7350', 'Concrete', 1, .08); mat('Crust', 'C48A4A', None, 1, .2); mat('Wicker', 'A07440', 'Fabric', .2, .12); mat('Hay', 'D9B24C', None, 1, .05); mat('HayDark', 'B98F36', None, 1, .05); mat('Feather', '8F9BAA', None, 1, .2); mat('FeatherDark', '5D6878', None, 1, .2); mat('FeatherNeck', '4E8F86', None, 1, .55, .2)
mat('Manifesti', 'FFFFFF', 'Manifesti', 1, .2); mat('Etichette', 'FFFFFF', 'Etichette', 1, .42); mat('Pelle', '6E1A28', None, 1, .42); mat('Etichette2', 'FFFFFF', 'Etichette2', 1, .38); mat('Etichette3', 'FFFFFF', 'Etichette3', 1, .36); mat('Verde', '105C4E', None, 1, .42); mat('Ciliegia', '8A2C3E', None, 1, .72, .55); mat('Notte', '2A1420', None, 1, .6); mat('TuboArancio', 'FF7A2E', None, 1, .5, 0, .9); mat('TuboGiallo', 'FFC53A', None, 1, .5, 0, .9); mat('Crema', 'EDD6A2', None, 1, .38); mat('Corallo', 'CE4527', None, 1, .42); mat('Petrolio', '1C4747', None, 1, .4); mat('Vino', '861826', None, 1, .5); mat('Fondo', '3A302B', None, 1, .3)
mat('VetroPetrolio', '2C7C6E', None, 1, .92); mat('VetroBruno', '80430F', None, 1, .92); mat('VetroVino', '7C1420', None, 1, .92); mat('VetroVerde', '1F6B35', None, 1, .92); mat('VetroAcqua', 'A6CFC9', None, 1, .94); mat('VetroChiaro', 'CFE0DC', None, 1, .95); mat('VetroBottiglia', '1D3A26', None, 1, .94); mat('VetroOliva', '7FA045', None, 1, .92)
mat('Ambra', 'C46A14', None, 1, .92); mat('Sughero', 'C99A62', None, 1, .12); mat('Noce', '7E4526', 'Wood', 1.1, .42); mat('Graniglia', 'EAD7B2', 'Marble', 1.1, .62); mat('Ocra', 'F2BC26', None, 1, .35); mat('Caffe', '4A2A20', None, 1, .4); mat('Rosso', 'C5251C', None, 1, .5); mat('Turchese', '2B8A87', None, 1, .5)
mat('Fall', 'E4F4F8', 'Fall', 1, .5, 0, .12); mat('Path', 'B79A72', 'Asphalt', 3, .05); mat('Lot', '4A4C52', 'Asphalt', 4, .08)
mat('Water', '3E8A9C', None, 1, .95, .05); mat('Cloud', 'FFFFFF', None, 1, 0, 0, .12)
mat('Piscina', '3CC4DE', None, 1, .95); mat('AcquaVasca', '49BFE8', None, 1, .95)   # si vede attraverso
# il gigante delle fiches (gigante.py): il colore della pelle si cambia qui
mat('PelleViola', '9560AE', None, 1, 0.2, 0, 0); mat('PelleViolaScura', '663480', None, 1, 0.3, 0, 0); mat('PeloRosso', 'A31F33', None, 1, 0.16, 0, 0); mat('PeloScuro', '6E1122', None, 1, 0.14, 0, 0); mat('PeloChiaro', 'C93A4C', None, 1, 0.18, 0, 0); mat('Gilet', '232C36', None, 1, 0.22, 0, 0); mat('Riga', '5D6A76', None, 1, 0.2, 0, 0); mat('Camicia', 'E8E4EC', None, 1, 0.2, 0, 0); mat('Pantaloni', '2C262E', None, 1, 0.2, 0, 0); mat('Lente', '0C0D12', None, 1, 0.95, 0, 0); mat('Cuoio', '3A2117', None, 1, 0.45, 0, 0); mat('Lucido', '101014', None, 1, 0.88, 0, 0); mat('Sigaro', '6B3B1E', None, 1, 0.25, 0, 0); mat('Brace', 'FF6A1E', None, 1, 0.3, 0, 2.0); mat('Cicatrice', 'D9734E', None, 1, 0.3, 0, 0); mat('AcciaioLiscio', 'A3A9B2', None, 1, .5, .3, 0); mat('OroLiscio', 'EBB03A', None, 1, .55, .3, 0); mat('Mantello', '8C1A2B', None, 1, .14, 0, 0); mat('Ferro', '3E424B', None, 1, .4, .15, 0)


def linear(h):
    return [(int(h[i:i + 2], 16) / 255) ** 2.2 for i in (0, 2, 4)]


# tavolozza dei fiori: un quadretto per colore, il materiale Fiori li contiene tutti
mat('Fiori', 'FFFFFF', 'Fiori', 1, .22)
TAVOLOZZA = ('Greens', 'Vine', 'VineDark', 'Leaf2', 'Pine', 'Soil', 'Ocra', 'Vino', 'Rose', 'Red', 'Pink', 'White', 'Lilac', 'Purple', 'CarC', 'CarH', 'FabricBlue', 'Yellow', 'Crema')


def cella(n):
    k = TAVOLOZZA.index(n); return ((k % 8 + .5) / 8, 1 - (k // 8 + .5) / 8)


def tavolozza():
    a = np.zeros((128, 128, 3), 'uint8')
    for k, n in enumerate(TAVOLOZZA):
        h = MATS[n][0]; s = .8 if MATS[n][1] else 1   # quelli con la trama sono un po' piu' scuri della tinta
        a[k // 8 * 16:k // 8 * 16 + 16, k % 8 * 16:k % 8 * 16 + 16] = [int(int(h[i:i + 2], 16) * s) for i in (0, 2, 4)]
    return a


def textures():
    (OUT / 'Tex').mkdir(parents=True, exist_ok=True)
    meta = (P / 'Assets/TutorialInfo/Icons/URP.png.meta').read_text()
    for name, (c, h, k) in recipe().items():
        rgb = c if c.ndim == 3 else np.repeat(c[..., None], 3, -1)
        dx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * k
        dy = (np.roll(h, 1, 0) - np.roll(h, -1, 0)) * k
        n = np.stack([-dx, dy, np.ones_like(h)], -1)
        # riga 0 dell'immagine = alto
        n[..., 1] *= -1
        n /= np.linalg.norm(n, axis=-1, keepdims=True)
        for suffix, a in (('', rgb), ('_N', n * .5 + .5)):
            if suffix and k == 0:
                continue
            path = OUT / 'Tex' / f'{name}{suffix}.png'
            Image.fromarray((np.clip(a, 0, 1) * 255).astype('uint8')).save(path, optimize=True)
            t = re.sub(r'guid: \w+', 'guid: ' + guid('Tex/' + path.name), meta)
            t = t.replace('enableMipMap: 0', 'enableMipMap: 1').replace('wrapU: 1', 'wrapU: 0').replace('wrapV: 1', 'wrapV: 0')
            t = t.replace('filterMode: 0', 'filterMode: 2').replace('aniso: 1', 'aniso: 8').replace('alphaIsTransparency: 1', 'alphaIsTransparency: 0')
            t = t.replace('textureType: 2', 'textureType: ' + ('1' if suffix else '0'))
            t = t.replace('nPOTScale: 0', 'nPOTScale: 1')
            if suffix:
                t = t.replace('sRGBTexture: 1', 'sRGBTexture: 0')
            path.with_name(path.name + '.meta').write_text(t)
    path = OUT / 'Tex/Fiori.png'; Image.fromarray(tavolozza()).save(path, optimize=True); path.with_name('Fiori.png.meta').write_text(re.sub(r'guid: \w+', 'guid: ' + guid('Tex/Fiori.png'), meta).replace('alphaIsTransparency: 1', 'alphaIsTransparency: 0').replace('textureType: 2', 'textureType: 0').replace('textureCompression: 1', 'textureCompression: 0'))
    # tavola delle etichette: niente ripetizione, niente rilievo
    import etichette
    for two in (False, True, None, 3, *etichette.LINGUE):   # la terza tavola esce in ogni lingua: il gioco carica quella scelta
        path = OUT / ('Tex/Manifesti.png' if two is None else 'Tex/Etichette3.png' if two == 3 else f'Tex/Etichette3_{two}.png' if isinstance(two, str) else 'Tex/Etichette2.png' if two else 'Tex/Etichette.png'); (etichette.scan('manifesti').resize((1536, 2048), etichette.Image.LANCZOS) if two is None else etichette.texture(4096, 3, two if isinstance(two, str) else '').quantize(256, dither=etichette.Image.Dither.NONE) if two == 3 or isinstance(two, str) else etichette.texture(4096 if two else 2048, two)).save(path, optimize=two is not True)
        t = re.sub(r'guid: \w+', 'guid: ' + guid('Tex/' + path.name), meta).replace('enableMipMap: 0', 'enableMipMap: 1').replace('filterMode: 0', 'filterMode: 2').replace('aniso: 1', 'aniso: 8').replace('alphaIsTransparency: 1', 'alphaIsTransparency: 0').replace('textureType: 2', 'textureType: 0').replace('maxTextureSize: 2048', 'maxTextureSize: 4096').replace('textureCompression: 0', 'textureCompression: 2')
        path.with_name(path.name + '.meta').write_text(t)


def clear(t, alpha, add):
    """Variante trasparente, con gli stessi campi che scrive l'Editor."""
    t = t.replace('m_ValidKeywords: []', 'm_ValidKeywords:\n').replace('m_ValidKeywords:\n', 'm_ValidKeywords:\n  - _SURFACE_TYPE_TRANSPARENT\n', 1).replace('TRANSPARENT\n\n', 'TRANSPARENT\n').replace('RenderType: Opaque', 'RenderType: Transparent').replace('m_CustomRenderQueue: -1', 'm_CustomRenderQueue: 3000')
    t = t.replace('- MOTIONVECTORS', '- DepthOnly\n  - SHADOWCASTER\n  - MOTIONVECTORS').replace('_Surface: 0', '_Surface: 1').replace('_ZWrite: 1', '_ZWrite: 0').replace('_SrcBlend: 1\n', '_SrcBlend: 5\n').replace('_DstBlend: 0\n', '_DstBlend: %d\n' % (1 if add else 10)).replace('_DstBlendAlpha: 0', '_DstBlendAlpha: %d' % (1 if add else 10))
    if add:
        t = t.replace('_Blend: 0\n', '_Blend: 2\n')
    return re.sub(r'(- _(?:Base)?Color: \{[^}]*a: )1\}', r'\g<1>%s}' % alpha, t)


THIN = dict(Beam='0.05', Pane='0.14', CarGlass='0.24', Piscina='0.55', AcquaVasca='0.27')


def materials():
    base = (P / 'Assets/Art/Materials/Tar.mat').read_text()
    meta = (P / 'Assets/Art/Materials/Tar.mat.meta').read_text()
    (OUT / 'Mats').mkdir(parents=True, exist_ok=True)
    for name, (hexa, tex, tile, gloss, metal, glow) in MATS.items():
        t = base.replace('m_Name: Tar', 'm_Name: ' + name)
        keys = []
        bump = tex and (OUT / 'Tex' / f'{tex}_N.png').exists()
        if glow:
            keys.append('_EMISSION')
        if bump:
            keys.append('_NORMALMAP')
        t = t.replace('  - _SMOOTHNESS_TEXTURE_ALBEDO_CHANNEL_A\n', ''.join(f'  - {k}\n' for k in keys))
        if not keys:
            t = t.replace('m_ValidKeywords:\n', 'm_ValidKeywords: []\n')
        ref = '{fileID: 2800000, guid: %s, type: 3}' % guid(f'Tex/{tex}.png') if tex else '{fileID: 0}'
        k = 1 / tile
        for slot in ('_BaseMap', '_MainTex'):
            t = re.sub(r'(- %s:\n\s+m_Texture: )\{[^}]*\}(\n\s+m_Scale: )\{[^}]*\}' % slot, r'\g<1>%s\g<2>{x: %g, y: %g}' % (ref, k, k), t)
        if bump:
            t = re.sub(r'(- _BumpMap:\n\s+m_Texture: )\{[^}]*\}(\n\s+m_Scale: )\{[^}]*\}', r'\g<1>{fileID: 2800000, guid: %s, type: 3}\g<2>{x: %g, y: %g}' % (guid(f'Tex/{tex}_N.png'), k, k), t)
        r, g, b = [int(hexa[i:i + 2], 16) / 255 for i in (0, 2, 4)]
        for slot in ('_BaseColor', '_Color'):
            t = re.sub(r'- %s: \{[^}]*\}' % slot, '- %s: {r: %.5f, g: %.5f, b: %.5f, a: 1}' % (slot, r, g, b), t)
        t = re.sub(r'- _EmissionColor: \{[^}]*\}', '- _EmissionColor: {r: %.5f, g: %.5f, b: %.5f, a: 1}' % (r * glow, g * glow, b * glow), t)
        t = t.replace('_Smoothness: 0.22', f'_Smoothness: {gloss}').replace('_Metallic: 0\n', f'_Metallic: {metal}\n').replace('_SmoothnessTextureChannel: 1', '_SmoothnessTextureChannel: 0')
        if glow:
            t = t.replace('m_LightmapFlags: 4', 'm_LightmapFlags: 2')
        if name in THIN:
            t = clear(t, *(('0.05', True) if name == 'Beam' else ('0.24', False) if name == 'CarGlass' else (THIN[name], False)))
        (OUT / 'Mats' / f'{name}.mat').write_text(t)
        (OUT / 'Mats' / f'{name}.mat.meta').write_text(re.sub(r'guid: \w+', 'guid: ' + guid(f'Mats/{name}.mat'), meta))


def icon_meta(path):
    t = (P / 'Assets/TutorialInfo/Icons/URP.png.meta').read_text()
    t = re.sub(r'guid: \w+', 'guid: ' + guid('Icons/' + path.name), t).replace('enableMipMap: 0', 'enableMipMap: 1').replace('filterMode: 0', 'filterMode: 2').replace('nPOTScale: 0', 'nPOTScale: 0')
    path.with_name(path.name + '.meta').write_text(t)


def model_meta(path):
    t = (P / 'Assets/Resources/Cast03.fbx.meta').read_text()
    t = re.sub(r'guid: \w+', 'guid: ' + guid('Models/' + path.name), t)
    t = t.replace('isReadable: 0', 'isReadable: 1').replace('animationType: 2', 'animationType: 0').replace('importAnimation: 1', 'importAnimation: 0')
    t = t.replace('importCameras: 1', 'importCameras: 0').replace('importLights: 1', 'importLights: 0')
    path.with_name(path.name + '.meta').write_text(t)


def folder_metas():
    for d in (OUT, OUT / 'Mats', OUT / 'Tex', OUT / 'Models', OUT / 'Icons'):
        d.mkdir(parents=True, exist_ok=True)
        d.with_name(d.name + '.meta').write_text('fileFormatVersion: 2\nguid: %s\nfolderAsset: yes\nDefaultImporter:\n  externalObjects: {}\n  userData: \n  assetBundleName: \n  assetBundleVariant: \n' % guid('dir/' + d.name))


def blender(name):
    """Gemello Cycles dello stesso materiale, per i provini."""
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    hexa, tex, tile, gloss, metal, glow = MATS[name]
    mt = bpy.data.materials.new(name)
    mt.use_nodes = True
    n, l = mt.node_tree.nodes, mt.node_tree.links
    b = n['Principled BSDF']
    col = (*linear(hexa), 1)
    mt.diffuse_color = col
    b.inputs['Base Color'].default_value = col
    b.inputs['Roughness'].default_value = 1 - gloss * .85
    b.inputs['Metallic'].default_value = metal
    if glow:
        b.inputs['Emission Color'].default_value = col
        b.inputs['Emission Strength'].default_value = glow
    if tex:
        uv = n.new('ShaderNodeUVMap')
        mp = n.new('ShaderNodeMapping')
        mp.inputs['Scale'].default_value = (1 / tile, 1 / tile, 1)
        l.new(uv.outputs[0], mp.inputs[0])
        im = n.new('ShaderNodeTexImage')
        im.image = bpy.data.images.load(str(OUT / 'Tex' / f'{tex}.png'), check_existing=True)
        l.new(mp.outputs[0], im.inputs[0])
        mix = n.new('ShaderNodeMix')
        mix.data_type, mix.blend_type = 'RGBA', 'MULTIPLY'
        mix.inputs[0].default_value = 1
        mix.inputs[6].default_value = col
        l.new(im.outputs[0], mix.inputs[7])
        l.new(mix.outputs[2], b.inputs['Base Color'])
        if (OUT / 'Tex' / f'{tex}_N.png').exists():
            nm = n.new('ShaderNodeTexImage')
            nm.image = bpy.data.images.load(str(OUT / 'Tex' / f'{tex}_N.png'), check_existing=True)
            nm.image.colorspace_settings.name = 'Non-Color'
            l.new(mp.outputs[0], nm.inputs[0])
            nn = n.new('ShaderNodeNormalMap')
            l.new(nm.outputs[0], nn.inputs[1])
            l.new(nn.outputs[0], b.inputs['Normal'])
    # come in Unity: una faccia vista da dietro non si disegna
    out = n['Material Output']
    geo, clear_, pick = n.new('ShaderNodeNewGeometry'), n.new('ShaderNodeBsdfTransparent'), n.new('ShaderNodeMixShader')
    l.new(geo.outputs['Backfacing'], pick.inputs[0]); l.new(b.outputs[0], pick.inputs[1]); l.new(clear_.outputs[0], pick.inputs[2])
    if name in THIN:
        thin = n.new('ShaderNodeMixShader')
        thin.inputs[0].default_value = .86
        l.new(pick.outputs[0], thin.inputs[1]); l.new(clear_.outputs[0], thin.inputs[2]); l.new(thin.outputs[0], out.inputs[0])
    else:
        l.new(pick.outputs[0], out.inputs[0])
    return mt
