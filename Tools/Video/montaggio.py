"""Montaggio del trailer: colonna sonora, scritte a tempo e codifica 1080x1920.

python montaggio.py cartella_fotogrammi uscita.mp4 [--audio] [--fogli t,t,t cartella]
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
S0 = GIOCO + REPLAY
HIT = S0 + BAR
M0 = HIT + BAR
CUT = [('gioco', 0), ('replay', GIOCO), ('stampa', S0)]
q = M0
INIZIO = {}
for nome, lung in (('grotta', 1), ('lavanderia', 2), ('club', 1), ('fuga', 1.5), ('roulette', 1), ('sala', 1), ('finale', 3.5)):
    CUT.append((nome, q))
    q += lung * BAR
FINE = q
AT = dict(CUT)
GIALLO, ROSSO, BIANCO, VERDE = (255, 205, 60), (255, 74, 62), (255, 255, 255), (96, 232, 150)
a = AT
# inizio, fine, altezza, corpo, righe (testo, colore), animazione
SCRITTE = [
    (.0, 1.05, 285, 118, [('SEGUI', BIANCO), ('IL DADO', GIALLO)], 'pop'),
    (1.15, 4.25, 235, 84, [('TANTO SBAGLI.', BIANCO)], 'pop'),
    (4.32, 5.08, 285, 170, [("DOV'È?", GIALLO)], 'pop'),
    (5.14, 5.98, 285, 118, [('SBAGLIATO!', ROSSO)], 'botta'),
    (6.12, GIOCO, 285, 108, [('IL BANCO', BIANCO), ('SEI TU.', GIALLO)], 'pop'),
    (GIOCO + .75, S0, 1560, 74, [('VISTO IL TRUCCO?', GIALLO)], 'pop'),
    (S0 + .12, HIT - .3, 330, 74, [("C'È CHI STAMPA", (190, 194, 196)), ('SOLDI FALSI.', (190, 194, 196))], 'piatto'),
    (HIT, HIT + BEAT * 1.5, 330, 118, [('NOI APRIAMO', BIANCO)], 'botta'),
    (HIT + BEAT * 1.5, M0, 330, 150, [('UN CASINÒ.', GIALLO)], 'botta'),
    (a['grotta'], a['lavanderia'], 340, 118, [('SI PARTE', BIANCO), ('DA $0', VERDE)], 'botta'),
    (a['lavanderia'], a['lavanderia'] + BAR, 340, 112, [('FACCIATA', BIANCO), ('PULITA', BIANCO)], 'botta'),
    (a['lavanderia'] + BAR, a['club'], 340, 112, [('RETRO', BIANCO), ('MOLTO MENO', ROSSO)], 'botta'),
    (a['club'], a['fuga'], 340, 106, [('SEMPRE PIÙ', BIANCO), ('IN GRANDE', GIALLO)], 'botta'),
    (a['fuga'], a['fuga'] + BAR * .75, 1500, 150, [('RETATA!', ROSSO)], 'botta'),
    (a['fuga'] + BAR * .75, a['roulette'], 1450, 96, [('PAGHI O', BIANCO), ('NASCONDI TUTTO?', GIALLO)], 'botta'),
    (a['roulette'], a['sala'], 340, 112, [('IL BANCO', BIANCO), ('VINCE SEMPRE', GIALLO)], 'botta'),
    (a['sala'], a['finale'], 340, 112, [('DA SOLO', BIANCO), ('O IN 4', GIALLO)], 'botta'),
    (a['finale'] + BEAT * 4, a['finale'] + BEAT * 8, 960, 92, [('PARTI DA ZERO.', BIANCO), ('PRENDITI TUTTO.', GIALLO)], 'botta'),
    (a['finale'] + BEAT * 8, FINE, 940, 100, [('TAGGA I TUOI', BIANCO), ('3 SOCI', GIALLO)], 'botta')]
CASSA = [(a['grotta'], 0, 0), (a['lavanderia'], 0, 0), (a['lavanderia'] + BAR * 1.1, 0, 2200), (a['club'], 2200, 40000), (a['fuga'], 40000, 31500), (a['roulette'], 31500, 98000), (a['sala'], 98000, 140000), (a['finale'], 140000, 140000)]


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
            put(mus, t, z.bass([38, 41, 43, 44, 45, 44, 43, 41][i // 2 % 8], .4, 1), .85)
            put(mus, t, z.kick(1), .5)
        put(mus, t, z.hat(1.2), .5 if i % 2 else .9)
        if i % 4 == 2:
            put(mus, t, z.snare(.7, True), .5)
    for i in range(12):
        put(mus, 3.2 + 1.1 * (i / 12) ** .8, z.snare(.25 + i * .05), .5)
    for i, t in enumerate((4.35, 4.6, 4.85)):
        fx('tocco', t, 1.6)
        put(mus, t, z.kick(1), .9)
    # il gioco
    sw = [1.05, 1.52, 1.96, 2.38, 2.78, 3.17, 3.57, 3.96]
    fx('dado', .1, .8)
    fx('bicchiere', .84, 1.1)
    for i, t in enumerate(sw):
        fx('striscio', t, 1.0, -.3 if i % 2 else .3, 1.1 + i * .05)
        fx('bicchiere', t + .3, .4, .3 if i % 2 else -.3, 1.2)
    fx('giro_folla', 0, .30)
    cache['giro_folla'] = cache['giro_folla'][:, :int(SR * 7)]
    fx('bicchiere', 5.08, .9)
    fx('sconfitta', 5.15, .9)
    fx('delusione', 5.2, .7)
    fx('bicchiere', 6.03, .9)
    fx('vittoria', 6.12, .8)
    fx('cassa', 6.2, .8)
    fx('esulta', 6.1, .8)
    # replay: nastro che rallenta
    t = np.arange(int(SR * REPLAY)) / SR
    drone = sum(np.sin(2 * np.pi * f * t + k) for k, f in enumerate((55, 55.4, 82.5, 110.3))) * .08 * np.minimum(1, t * 6)
    put(mus, GIOCO, drone * np.minimum(1, (REPLAY - t) * 8), 1.2)
    fx('striscio', GIOCO + .1, 1, 0, .45)
    fx('striscio', GIOCO + .85, 1.2, .2, .35)
    fx('dado', GIOCO + .95, 1.3, 0, .5)
    fx('livello', GIOCO + 1.15, .5)
    # la stampante degli altri: motorino e due note tristi, poi il vuoto
    t = np.arange(int(SR * (BAR - .30))) / SR
    mot = np.sign(np.sin(2 * np.pi * 47 * t)) * .05 + z.band(rng.standard_normal(len(t)), 500, 2600) * .10 * (np.sin(2 * np.pi * 3.85 * t) > 0)
    put(mix, S0, z.lowpass(mot, 3000), .9)
    for k, note in enumerate((62, 61, 60)):
        put(mus, S0 + .2 + k * .42, z.vibes(note, .3, .6), .6)
    # caduta del bicchiere
    k = np.arange(int(SR * .3)) / SR
    put(mix, HIT - .3, np.sin(2 * np.pi * np.cumsum(1500 - 4000 * k) / SR) * k * .9, .5)
    k = np.arange(int(SR * 1.3)) / SR
    boom = np.sin(2 * np.pi * (38 * k + 7 * (1 - np.exp(-k * 22)))) * np.exp(-k * 3.6) + z.lowpass(rng.standard_normal(len(k)), 1800) * np.exp(-k * 16) * .8
    put(mix, HIT, boom, 1.0)
    fx('urto', HIT, 1.2, 0, .6)
    # il pezzo: lo swing del casino' del gioco con cassa dritta e basso
    swing = suono('musica_casino')
    parte = int(8 * BAR * SR)
    lun = int((FINE - HIT) * SR)
    giro = np.concatenate([swing[:, :4 * int(BAR * SR)], swing[:, parte:parte + lun]], 1)[:, :lun]
    put(mus, HIT, giro, .72)
    pompa = np.ones(mus.shape[1])
    battute = int(round((FINE - HIT) / BEAT))
    radici = [34, 31, 36, 29] + [39, 40, 41, 43, 36, 29, 34, 34]
    for b in range(battute):
        t = HIT + b * BEAT
        pieno = not (AT['fuga'] - BEAT <= t < AT['fuga'] - .01)
        r = radici[b // 4 % len(radici)]
        if pieno:
            put(mix, t, z.kick(1.1), .75)
            i = int(t * SR)
            e = np.arange(int(SR * .2)) / (SR * .2)
            pompa[i:i + len(e)] = np.minimum(pompa[i:i + len(e)], .45 + .55 * e)
        put(mus, t + BEAT * .5, z.hat(1.6, True), .8)
        if b % 2:
            put(mus, t, z.snare(1.1), .7)
            put(mus, t + .012, z.snare(.8), .4)
        s = np.arange(int(SR * BEAT * .42)) / SR
        f = z.hz(r + 12)
        onda = sum(np.sin(2 * np.pi * f * h * s) / h for h in range(1, 9)) * np.exp(-s * 4) * np.minimum(1, s * 200) * np.minimum(1, (BEAT * .42 - s) * 80)
        put(mus, t + BEAT * .5, onda, .34)
        put(mus, t + BEAT * .75, onda, .2)
    for nome, t in CUT[3:]:
        put(mix, t - .16, z.highpass(rng.standard_normal(int(SR * .2)), 2500) * np.linspace(0, 1, int(SR * .2)) ** 2, .16)
    fx('giro_goccia', a['grotta'], .5)
    fx('porta', a['lavanderia'] + .85, .8)
    fx('slot', a['lavanderia'] + BAR * 1.05, .75)
    for i in range(7):
        fx('moneta', a['lavanderia'] + BAR * 1.15 + i * .2, .4, (-1) ** i * .4, 1 + i * .05)
    fx('esulta', a['club'], .5)
    fx('sirena', a['fuga'], .75)
    fx('frenata', a['fuga'] + .1, .6)
    fx('clacson', a['fuga'] + BAR * .75, .5)
    cache['roulette'] = np.array([z.lowpass(c, 4200) for c in suono('roulette')])[:, :int(SR * 1.9)]
    fx('roulette', a['roulette'] - .1, .4)
    fx('cassa', a['roulette'] + 2 * BEAT, .8)
    fx('esulta', a['roulette'] + 2 * BEAT, .6)
    fx('esulta', a['sala'], .4)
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
        _f[s, lato] = ImageFont.truetype(str(ROOT / 'Assets/Resources/Lato-Bold.ttf' if lato else QUI / 'Fonts/BowlbyOne.ttf'), s)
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
    i = max(j for j, (_, s) in enumerate(CUT) if round(s * FPS) <= f)
    nome, s = CUT[i]
    k = f - round(s * FPS)
    files = quadro.lista.setdefault(nome, sorted((cartella / nome).glob('*.jpg')))
    im = Image.open(files[min(k, len(files) - 1)]).convert('RGB').resize((W, H), Image.LANCZOS)
    im = im.filter(ImageFilter.UnsharpMask(2.2, 70, 2))
    if nome == 'stampa' and t < HIT - .02:
        im = ImageEnhance.Color(im).enhance(.25)
    else:
        im = ImageEnhance.Contrast(ImageEnhance.Color(im).enhance(1.12)).enhance(1.05)
    if nome in ('finale', 'club'):
        im = ImageEnhance.Brightness(im).enhance(1.18)
    # colpo di zoom a ogni taglio, dentro il pezzo
    if t >= HIT:
        z = 1 + .055 * m.exp(-(t - s if nome != 'stampa' else t - HIT) * 11) + .012 * m.exp(-((t - HIT) % BEAT) * 12)
        w, h = W / z, H / z
        im = im.resize((W, H), Image.BICUBIC, box=((W - w) / 2, (H - h) / 2, (W + w) / 2, (H + h) / 2))
        lampo = .55 * m.exp(-(t - s if nome != 'stampa' else t - HIT) * 22)
        if lampo > .03:
            im = Image.blend(im, Image.new('RGB', (W, H), (255, 244, 224)), lampo)
    d = ImageDraw.Draw(im)
    if nome == 'replay':
        d.rectangle((0, 0, W, 150), fill=(0, 0, 0)), d.rectangle((0, H - 150, W, H), fill=(0, 0, 0))
        if k % 12 < 8:
            d.ellipse((90, 222, 130, 262), fill=ROSSO)
        d.text((150, 242), 'REPLAY  x0,15', font=font(48), anchor='lm', fill=BIANCO, stroke_width=6, stroke_fill=(16, 12, 20))
    if 4.32 <= t < 5.08:
        for j, x in enumerate((.152, .493, .84)):
            r = 46 * min(1, (t - 4.30 - j * .07) * 14)
            if r > 4:
                cx, cy = x * W, 1535
                d.ellipse((cx - r - 7, cy - r - 7, cx + r + 7, cy + r + 7), fill=(16, 12, 20)), d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=GIALLO)
                d.text((cx, cy - 2), str(j + 1), font=font(max(8, int(r * 1.15))), anchor='mm', fill=(16, 12, 20))
    if CASSA[0][0] <= t < a['finale']:
        s, v0, v1 = [c for c in CASSA if c[0] <= t][-1]
        v = v0 + (v1 - v0) * min(1, (t - s) / (BAR * .7)) ** .6
        testo = '$' + f'{int(v):,}'.replace(',', '.')
        y = 1290 if nome == 'fuga' else 1500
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
        d.text((W / 2, 1105), 'Co-op 1-4 giocatori  |  PC  |  In sviluppo', font=font(38, True), anchor='mm', fill=BIANCO, stroke_width=4, stroke_fill=(16, 12, 20))
        d.text((W / 2, 1152), 'Scene create con i modelli del gioco', font=font(30, True), anchor='mm', fill=(225, 225, 230), stroke_width=4, stroke_fill=(16, 12, 20))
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
    ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-i', str(suoni), '-c:v', 'libx264', '-preset', 'medium', '-crf', '17', '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-vf', 'scale=out_color_matrix=bt709', '-af', 'loudnorm=I=-13:TP=-1:LRA=9', '-ar', '44100', '-c:a', 'aac', '-b:a', '256k', '-shortest', '-movflags', '+faststart', str(out)], stdin=subprocess.PIPE)
    with Pool(4) as p:
        for b in p.imap(pezzo, ((cartella, f) for f in range(tot)), chunksize=4):
            ff.stdin.write(b)
    ff.stdin.close()
    ff.wait()
    suoni.unlink()
    print('durata', FINE, 'fotogrammi', tot)
