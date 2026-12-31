"""Montaggio del trailer: colonna sonora, scritte a tempo e codifica 1080x1920.

python montaggio.py cartella_fotogrammi uscita.mp4 [--en] [--audio] [--fogli t,t,t cartella]
"""
import importlib.util, math as m, pathlib, subprocess, sys, wave
import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont
QUI = pathlib.Path(__file__).resolve().parent
ROOT = QUI.parents[1]
SUONI = ROOT / 'Assets/Resources/City/Audio'
FPS, SR, W, H = 24, 44100, 1080, 1920
BEAT = 60 / 126
BAR = 4 * BEAT
GIOCO, REPLAY = 170 / 24, 55 / 24
# prima si capisce il gioco, poi si gioca: (inquadratura, durata, primo fotogramma)
SCALETTA = [('sala', BAR, 0), ('fuga', BAR / 2, 0), ('grotta', BAR, 0), ('gioco', GIOCO, 0), ('replay', REPLAY, 0), ('lavanderia', BAR * 2, 0),
            ('roulette', BAR, 0), ('club', BAR, 0), ('fuga', BAR, 23), ('finale', BAR * 3.5, 0)]
CUT, AT, q = [], {}, 0
for nome, lung, primo in SCALETTA:
    CUT.append((nome, q, primo))
    AT['retata' if primo else nome] = q
    q += lung
FINE = q
G, R0, DROP, INSEGNA = AT['gioco'], AT['replay'], AT['lavanderia'], AT['finale']
GIALLO, ROSSO, BIANCO, VERDE = (255, 205, 60), (255, 74, 62), (255, 255, 255), (96, 232, 150)
a = AT
# inizio, fine, altezza, corpo, righe (testo, colore), animazione
SCRITTE = [
    (0, BEAT * 2, 320, 112, [('TU E', BIANCO), ('3 AMICI', GIALLO)], 'pop'),
    (BEAT * 2, a['fuga'], 320, 112, [('APRITE', BIANCO), ('UN CASINÒ', GIALLO)], 'botta'),
    (a['fuga'], a['grotta'], 1480, 160, [('ILLEGALE.', ROSSO)], 'botta'),
    (a['grotta'], G, 340, 104, [('PARTITE DA', BIANCO), ('UNA GROTTA', GIALLO)], 'botta'),
    (G, G + 1.05, 285, 108, [('FREGHI', BIANCO), ('I PASSANTI', GIALLO)], 'pop'),
    (G + 1.12, G + 4.25, 235, 96, [('SEGUI IL DADO', BIANCO)], 'pop'),
    (G + 4.32, G + 5.08, 285, 170, [("DOV'È?", GIALLO)], 'pop'),
    (G + 5.14, G + 5.98, 285, 118, [('SBAGLIATO!', ROSSO)], 'botta'),
    (G + 6.12, R0, 285, 108, [('IL BANCO', BIANCO), ('SEI TU', GIALLO)], 'pop'),
    (a['lavanderia'], a['lavanderia'] + BAR, 340, 104, [('COMPRI UNA', BIANCO), ('COPERTURA', GIALLO)], 'botta'),
    (a['lavanderia'] + BAR, a['roulette'], 340, 100, [('NEL RETRO', BIANCO), ('METTI LE SLOT', GIALLO)], 'botta'),
    (a['roulette'], a['club'], 340, 112, [('ASSUMI', BIANCO), ('I CROUPIER', GIALLO)], 'botta'),
    (a['club'], a['retata'], 340, 112, [('TI PRENDI', BIANCO), ('LA CITTÀ', GIALLO)], 'botta'),
    (a['retata'], a['retata'] + BEAT * 1.5, 1480, 150, [('RETATA!', ROSSO)], 'botta'),
    (a['retata'] + BEAT * 1.5, INSEGNA, 1450, 96, [('PAGHI O', BIANCO), ('NASCONDI TUTTO?', GIALLO)], 'botta'),
    (a['finale'] + BEAT * 4, a['finale'] + BEAT * 8, 960, 92, [('PARTI DA ZERO.', BIANCO), ('PRENDITI TUTTO.', GIALLO)], 'botta'),
    (a['finale'] + BEAT * 8, FINE, 940, 100, [('TAGGA I TUOI', BIANCO), ('3 SOCI', GIALLO)], 'botta')]
INGLESE = {'TU E': 'YOU AND', '3 AMICI': '3 FRIENDS', 'APRITE': 'OPEN', 'UN CASINÒ': 'A CASINO', 'ILLEGALE.': 'ILLEGALLY.', 'PARTITE DA': 'YOU START', 'UNA GROTTA': 'IN A CAVE',
           'FREGHI': 'YOU SCAM', 'I PASSANTI': 'STRANGERS', 'SEGUI IL DADO': 'FOLLOW THE DIE', "DOV'È?": 'WHERE IS IT?', 'SBAGLIATO!': 'WRONG!', 'IL BANCO': 'YOU ARE', 'SEI TU': 'THE HOUSE',
           'COMPRI UNA': 'BUY A', 'COPERTURA': 'FRONT BUSINESS', 'NEL RETRO': 'HIDE THE SLOTS', 'METTI LE SLOT': 'IN THE BACK', 'ASSUMI': 'HIRE', 'I CROUPIER': 'DEALERS', 'TI PRENDI': 'TAKE OVER', 'LA CITTÀ': 'THE CITY',
           'RETATA!': 'POLICE RAID!', 'PAGHI O': 'PAY UP OR', 'NASCONDI TUTTO?': 'HIDE IT ALL?', 'PARTI DA ZERO.': 'START WITH $0.', 'PRENDITI TUTTO.': 'OWN IT ALL.', 'TAGGA I TUOI': 'TAG YOUR', '3 SOCI': '3 PARTNERS',
           'REPLAY  x0,15': 'REPLAY  x0.15', 'SPOSTI': 'MOVES', 'IL DADO': 'THE DIE', 'PRESTO DISPONIBILE SU PC': 'COMING SOON TO PC', 'Co-op 1-4 giocatori  |  In sviluppo': '1-4 player co-op  |  In development'}
EN = '--en' in sys.argv


def tr(s):
    return INGLESE[s] if EN else s


SCRITTE = [(*x[:4], [(tr(s), c) for s, c in x[4]], x[5]) for x in SCRITTE]
CASSA = [(a['grotta'], 0, 0), (G, None, 0), (G + 6.15, 0, 60), (R0, None, 0), (DROP, 400, 0), (DROP + BAR * 1.05, 0, 2200), (a['roulette'], 2200, 9500), (a['club'], 9500, 60000), (a['retata'], 60000, 48000), (INSEGNA, None, 0)]


def suono(nome):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', str(SUONI / f'{nome}.ogg'), '-f', 'f32le', '-ac', '2', '-ar', str(SR), '-'], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).reshape(-1, 2).T.astype(np.float64)


def audio(path):
    sp = importlib.util.spec_from_file_location('score', ROOT / 'Tools/Audio/score.py')
    z = importlib.util.module_from_spec(sp)
    # score.py riscrive i suoni del gioco appena caricato: un argomento sconosciuto gli fa usare solo gli strumenti
    argomenti, sys.argv = sys.argv, ['score.py', 'nessuno']
    try:
        sp.loader.exec_module(z)
    finally:
        sys.argv = argomenti
    n = int(SR * FINE)
    mix, mus = np.zeros((2, n + SR * 4)), np.zeros((2, n + SR * 4))
    cache = {}

    def put(dst, t, y, g=1., pan=0.):
        y = np.array([y, y]) if y.ndim == 1 else y
        i = int(t * SR)
        k = min(y.shape[1], dst.shape[1] - i)
        dst[0, i:i + k] += y[0, :k] * g * min(1, 1 - pan)
        dst[1, i:i + k] += y[1, :k] * g * min(1, 1 + pan)

    def fx(nome, t, g=.6, pan=0., rate=1.):
        if nome not in cache:
            cache[nome] = suono(nome)
        y = cache[nome]
        if rate != 1:
            i = np.arange(0, y.shape[1] - 1, rate)
            y = np.array([np.interp(i, np.arange(y.shape[1]), c) for c in y])
        put(mix, t, y, g, pan)

    rng = np.random.default_rng(3)
    # tensione: contrabbasso, spazzole e un battito che stringe fino alla domanda
    for i in range(int(4.3 / BEAT * 2)):
        t = i * BEAT / 2
        if i % 2 == 0:
            put(mus, G + t, z.bass([38, 41, 43, 44, 45, 44, 43, 41][i // 2 % 8], .4, 1), .85)
            put(mus, G + t, z.kick(1), .5)
        put(mus, G + t, z.hat(1.2), .5 if i % 2 else .9)
        if i % 4 == 2:
            put(mus, G + t, z.snare(.7, True), .5)
    for i in range(12):
        put(mus, G + 3.2 + 1.1 * (i / 12) ** .8, z.snare(.25 + i * .05), .5)
    for i, t in enumerate((4.35, 4.6, 4.85)):
        fx('tocco', G + t, 1.6)
        put(mus, G + t, z.kick(1), .9)
    # il gioco
    sw = [1.05, 1.52, 1.96, 2.38, 2.78, 3.17, 3.57, 3.96]
    fx('dado', G + .1, .8)
    fx('bicchiere', G + .84, 1.1)
    for i, t in enumerate(sw):
        fx('striscio', G + t, 1.0, -.3 if i % 2 else .3, 1.1 + i * .05)
        fx('bicchiere', G + t + .3, .4, .3 if i % 2 else -.3, 1.2)
    fx('giro_folla', G + 0, .30)
    cache['giro_folla'] = cache['giro_folla'][:, :int(SR * 7)]
    fx('bicchiere', G + 5.08, .9)
    fx('sconfitta', G + 5.15, .9)
    fx('delusione', G + 5.2, .7)
    fx('bicchiere', G + 6.03, .9)
    fx('vittoria', G + 6.12, .8)
    fx('cassa', G + 6.2, .8)
    fx('esulta', G + 6.1, .8)
    # replay: nastro che rallenta
    t = np.arange(int(SR * REPLAY)) / SR
    drone = sum(np.sin(2 * np.pi * f * t + k) for k, f in enumerate((55, 55.4, 82.5, 110.3))) * .08 * np.minimum(1, t * 6)
    put(mus, R0, drone * np.minimum(1, (REPLAY - t) * 8), 1.2)
    fx('striscio', R0 + .1, 1, 0, .45)
    fx('striscio', R0 + .45, 1.2, .2, .35)
    fx('dado', R0 + .95, 1.3, 0, .5)
    fx('livello', R0 + 1.15, .5)
    # botta grave per gli attacchi
    k = np.arange(int(SR * 1.3)) / SR
    boom = np.sin(2 * np.pi * (38 * k + 7 * (1 - np.exp(-k * 22)))) * np.exp(-k * 3.6) + z.lowpass(rng.standard_normal(len(k)), 1800) * np.exp(-k * 16) * .8
    # il pezzo: lo swing del casino' del gioco con cassa dritta e basso, in riprese
    swing = suono('musica_casino')
    pompa = np.ones(mus.shape[1])
    radici = [34, 31, 36, 29, 34, 31, 36, 29, 39, 40, 41, 43, 36, 29, 34, 34]

    def ripresa(da, al, battuta):
        lun, i0 = int((al - da) * SR), int(battuta * BAR * SR)
        y = swing[:, i0:i0 + lun].copy()
        y[:, -400:] *= np.linspace(1, 0, 400)
        put(mus, da, y, .72)
        for b in range(int(round((al - da) / BEAT))):
            t, r = da + b * BEAT, radici[(battuta + b // 4) % 16]
            put(mix, t, z.kick(1.1), .75)
            i = int(t * SR)
            e = np.arange(int(SR * .2)) / (SR * .2)
            pompa[i:i + len(e)] = np.minimum(pompa[i:i + len(e)], .45 + .55 * e)
            put(mus, t + BEAT * .5, z.hat(1.6, True), .8 if (b + 1) * BEAT < al - da - .01 else .3)
            if b % 2:
                put(mus, t, z.snare(1.1), .7)
                put(mus, t + .012, z.snare(.8), .4)
            s = np.arange(int(SR * BEAT * .42)) / SR
            f = z.hz(r + 12)
            onda = sum(np.sin(2 * np.pi * f * h * s) / h for h in range(1, 9)) * np.exp(-s * 4) * np.minimum(1, s * 200) * np.minimum(1, (BEAT * .42 - s) * 80)
            put(mus, t + BEAT * .5, onda, .34)
            put(mus, t + BEAT * .75, onda, .2)
    ripresa(0, a['grotta'], 0)
    ripresa(DROP, INSEGNA, 0)
    ripresa(INSEGNA, FINE, 8)
    put(mix, 0, boom, .6)
    put(mix, DROP, boom, .8)
    put(mix, INSEGNA, boom, 1.0)
    for nome, t, _ in CUT[1:]:
        put(mix, t - .16, z.highpass(rng.standard_normal(int(SR * .2)), 2500) * np.linspace(0, 1, int(SR * .2)) ** 2, .16)
    # la grotta: gocce e contrabbasso solo
    for i in range(4):
        put(mus, a['grotta'] + i * BEAT, z.bass([38, 36, 33, 31][i], .4, 1), .9)
    cache['sirena2'] = suono('sirena')[:, :int(SR * 1.9)]
    cache['sirena1'] = cache['sirena2'][:, :int(SR * .95)]
    fx('sirena1', a['fuga'], .6)
    fx('giro_goccia', a['grotta'], .5)
    fx('porta', a['lavanderia'] + .85, .8)
    fx('slot', a['lavanderia'] + BAR * 1.05, .75)
    for i in range(7):
        fx('moneta', a['lavanderia'] + BAR * 1.15 + i * .2, .4, (-1) ** i * .4, 1 + i * .05)
    fx('esulta', a['club'], .5)
    fx('sirena2', a['retata'], .75)
    fx('frenata', a['retata'] + .1, .6)
    cache['roulette'] = np.array([z.lowpass(c, 4200) for c in suono('roulette')])[:, :int(SR * 1.9)]
    fx('roulette', a['roulette'] - .1, .4)
    fx('cassa', a['roulette'] + 2 * BEAT, .8)
    fx('esulta', a['roulette'] + 2 * BEAT, .6)
    fx('esulta', a['sala'], .4)
    fx('cassa', DROP + .1, .6)
    for i in range(6):
        fx('tocco', a['finale'] + i * BEAT / 2, 1.8, (i - 2.5) * .2, .7 + i * .06)
    fx('missione', a['finale'] + 3 * BEAT, .6)
    fx('esulta', a['finale'] + 3 * BEAT, .6)
    fx('cassa', a['finale'] + 8 * BEAT, .7)
    x = (mix + mus * pompa * .85)[:, :n]
    x[:, -int(.12 * SR):] *= np.linspace(1, 0, int(.12 * SR))
    x = np.tanh(x * 1.15)
    x *= .93 / np.abs(x).max()
    with wave.open(str(path), 'wb') as f:
        f.setnchannels(2), f.setsampwidth(2), f.setframerate(SR)
        f.writeframes((x.T * 32767).astype('<i2').tobytes())


_f = {}


def font(s, lato=False):
    if (s, lato) not in _f:
        _f[s, lato] = ImageFont.truetype(str(ROOT / 'Assets/Resources/TestoForte.ttf' if lato else QUI / 'Fonts/BowlbyOne.ttf'), s)
    return _f[s, lato]


_c = {}


def cartello(righe, corpo, piatto):
    key = (str(righe), corpo)
    if key not in _c:
        while max(font(corpo).getlength(r[0]) for r in righe) > 930:
            corpo -= 2
        fo, bordo, passo = font(corpo), max(7, corpo // 9), int(corpo * 1.12)
        im = Image.new('RGBA', (W, passo * len(righe) + 90), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        for i, (s, _) in enumerate(righe):
            d.text((W // 2, 45 + passo * (i + .5) + corpo * .07), s, font=fo, anchor='mm', fill=(16, 12, 20), stroke_width=bordo, stroke_fill=(16, 12, 20))
        for i, (s, c) in enumerate(righe):
            d.text((W // 2, 45 + passo * (i + .5)), s, font=fo, anchor='mm', fill=c, stroke_width=bordo, stroke_fill=(16, 12, 20))
            d.text((W // 2, 45 + passo * (i + .5)), s, font=fo, anchor='mm', fill=c)
        _c[key] = im
    return _c[key]


def incolla(img, el, cx, cy, s=1, rot=0, alfa=1):
    if s != 1 or rot:
        el = el.resize((max(1, int(el.width * s)), max(1, int(el.height * s))), Image.BICUBIC)
        if rot:
            el = el.rotate(rot, Image.BICUBIC, expand=True)
    if alfa < 1:
        el = el.copy()
        el.putalpha(el.getchannel('A').point(lambda v: int(v * alfa)))
    img.paste(el, (int(cx - el.width / 2), int(cy - el.height / 2)), el)


def quadro(cartella, f):
    t = f / FPS
    i = max(j for j, c in enumerate(CUT) if round(c[1] * FPS) <= f)
    nome, s, primo = CUT[i]
    k = f - round(s * FPS) + primo
    vero = k
    if nome == 'replay':  # fermo immagine sul dado che scappa
        k = k if k < 17 else 17 if k < 31 else 17 + int((k - 31) * 1.6)
    files = quadro.lista.setdefault(nome, sorted((cartella / nome).glob('*.jpg')))
    im = Image.open(files[min(k, len(files) - 1)]).convert('RGB').resize((W, H), Image.LANCZOS)
    if nome == 'replay':
        z = 1.25 + .45 * m.exp(-((vero - 24) / 9) ** 4)
        w, h = W / z, H / z
        x0, y0 = .487 * W - w / 2, .516 * H - h * .47
        im = im.resize((W, H), Image.LANCZOS, box=(x0, y0, x0 + w, y0 + h))
    im = im.filter(ImageFilter.UnsharpMask(2.2, 70, 2))
    im = ImageEnhance.Contrast(ImageEnhance.Color(im).enhance(1.12)).enhance(1.05)
    if nome in ('finale', 'club', 'gioco'):
        im = ImageEnhance.Brightness(im).enhance(1.18)
    # colpo di zoom a ogni taglio, dentro il pezzo
    if t < G or t >= DROP:
        z = 1 + .055 * m.exp(-(t - s) * 11) + .012 * m.exp(-((t if t < G else t - DROP) % BEAT) * 12)
        w, h = W / z, H / z
        im = im.resize((W, H), Image.BICUBIC, box=((W - w) / 2, (H - h) / 2, (W + w) / 2, (H + h) / 2))
        lampo = .55 * m.exp(-(t - s) * 22)
        if lampo > .03:
            im = Image.blend(im, Image.new('RGB', (W, H), (255, 244, 224)), lampo)
    d = ImageDraw.Draw(im)
    if nome == 'replay':
        d.rectangle((0, 0, W, 150), fill=(0, 0, 0)), d.rectangle((0, H - 150, W, H), fill=(0, 0, 0))
        if vero % 12 < 8:
            d.ellipse((90, 222, 130, 262), fill=ROSSO)
        if 18 <= vero < 31:
            q = 165 + 120 * m.exp(-(vero - 18) * .6)
            d.ellipse((W * .5 - q, H * .47 - q, W * .5 + q, H * .47 + q), outline=(16, 12, 20), width=24)
            d.ellipse((W * .5 - q + 5, H * .47 - q + 5, W * .5 + q - 5, H * .47 + q - 5), outline=GIALLO, width=14)
        # il comando vero del gioco
        giu = 10 if .42 < t - s < 1.25 else 0
        d.rounded_rectangle((300, 1462, 440, 1602), 26, fill=(120, 120, 128))
        d.rounded_rectangle((300, 1444 + giu, 440, 1584 + giu), 26, fill=GIALLO if giu else BIANCO, outline=(16, 12, 20), width=7)
        d.text((370, 1512 + giu), 'Q', font=font(84), anchor='mm', fill=(16, 12, 20))
        d.text((474, 1520), tr('SPOSTI'), font=font(64), anchor='ls', fill=BIANCO, stroke_width=8, stroke_fill=(16, 12, 20))
        d.text((474, 1592), tr('IL DADO'), font=font(64), anchor='ls', fill=GIALLO, stroke_width=8, stroke_fill=(16, 12, 20))
        d.text((150, 242), tr('REPLAY  x0,15'), font=font(48), anchor='lm', fill=BIANCO, stroke_width=6, stroke_fill=(16, 12, 20))
    if G + 4.32 <= t < G + 5.08:
        for j, x in enumerate((.152, .493, .84)):
            r = 46 * min(1, (t - G - 4.30 - j * .07) * 14)
            if r > 4:
                cx, cy = x * W, 1535
                d.ellipse((cx - r - 7, cy - r - 7, cx + r + 7, cy + r + 7), fill=(16, 12, 20)), d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=GIALLO)
                d.text((cx, cy - 2), str(j + 1), font=font(max(8, int(r * 1.15))), anchor='mm', fill=(16, 12, 20))
    s, v0, v1 = ([c for c in CASSA if c[0] <= t] or [(0, None, 0)])[-1]
    if v0 is not None:
        v = v0 + (v1 - v0) * min(1, (t - s) / (BAR * .7)) ** .6
        testo = '$' + (f'{int(v):,}' if EN else f'{int(v):,}'.replace(',', '.'))
        y = 1290 if nome == 'fuga' else 1640 if nome == 'gioco' else 1500
        fo = font(64)
        w = fo.getlength(testo) / 2 + 44
        d.rounded_rectangle((W / 2 - w, y - 54, W / 2 + w, y + 54), 54, fill=(16, 12, 20))
        d.text((W / 2, y - 3), testo, font=fo, anchor='mm', fill=ROSSO if v1 < v0 else VERDE)
    for s, e, y, corpo, righe, anim in SCRITTE:
        if s <= t < e:
            u = t - s
            if anim == 'piatto':
                incolla(im, cartello(righe, corpo, True), W / 2, y, 1, 0, min(1, .3 + u * 5))
            elif anim == 'pop':
                incolla(im, cartello(righe, corpo, False), W / 2, y, 1 + .22 * m.exp(-u * 12) * m.cos(u * 26) if f else 1)
            else:
                incolla(im, cartello(righe, corpo, False), W / 2 + 10 * m.exp(-u * 10) * m.sin(u * 90), y, 1 + .55 * m.exp(-u * 17), -2.5)
    if t >= a['finale'] + BEAT * 8:
        d = ImageDraw.Draw(im)
        d.text((W / 2, 1112), tr('PRESTO DISPONIBILE SU PC'), font=font(50), anchor='mm', fill=VERDE, stroke_width=7, stroke_fill=(16, 12, 20))
        d.text((W / 2, 1172), tr('Co-op 1-4 giocatori  |  In sviluppo'), font=font(36, True), anchor='mm', fill=BIANCO, stroke_width=4, stroke_fill=(16, 12, 20))
    return im


quadro.lista = {}


def pezzo(arg):
    cartella, f = arg
    return quadro(cartella, f).tobytes()


if __name__ == '__main__':
    cartella, out = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2])
    if '--fogli' in sys.argv:
        i = sys.argv.index('--fogli')
        dest = pathlib.Path(sys.argv[i + 2])
        dest.mkdir(parents=True, exist_ok=True)
        for j, t in enumerate(sys.argv[i + 1].split(',')):
            quadro(cartella, int(float(t) * FPS)).save(dest / f'{j:03d}.jpg', quality=92)
        sys.exit()
    suoni = out.with_suffix('.wav')
    audio(suoni)
    if '--audio' in sys.argv:
        sys.exit()
    from multiprocessing import Pool
    tot = round(FINE * FPS)
    ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-i', str(suoni), '-c:v', 'libx264', '-preset', 'medium', '-crf', '21', '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-vf', 'scale=out_color_matrix=bt709', '-af', 'loudnorm=I=-13:TP=-1:LRA=9', '-ar', '44100', '-c:a', 'aac', '-b:a', '256k', '-shortest', '-movflags', '+faststart', str(out)], stdin=subprocess.PIPE)
    with Pool(4) as p:
        for b in p.imap(pezzo, ((cartella, f) for f in range(tot)), chunksize=4):
            ff.stdin.write(b)
    ff.stdin.close()
    ff.wait()
    suoni.unlink()
    print('durata', FINE, 'fotogrammi', tot)
