"""Montaggio di "3 cups": una frase a inquadratura, tagli sul battito, musica originale con lo stacco a meta'.

python salita_montaggio.py cartella uscita.mp4 [--senza-musica] [--audio | --fogli t,t cartella]
"""
import montaggio as M
from montaggio import *
TAGLI = [('selfie', 0), ('coppe', 2.5), ('soldi', 4.5), ('bottega', 6), ('slot', 8), ('sala', 9.5), ('oblo', 11.5), ('limo', 13.5), ('torre', 15.5), ('selfie2', 17.5), ('logo', 20)]
FINE, BT = 21.5, .5
CIANO, ROSA = (88, 224, 255), (255, 120, 190)
# scena, dal, al, righe
FRASI = [('selfie', .0, 1.1, [('MY UNCLE LEFT ME', BIANCO), ('$0.', ROSSO)]), ('selfie', 1.1, 9, [('OH. AND', BIANCO), ('3 CUPS.', GIALLO)]), ('coppe', 0, 9, [('ONE LITTLE', BIANCO), ('GAME.', GIALLO)]), ('soldi', 0, 9, [('EASY', BIANCO), ('MONEY.', VERDE)]),
         ('bottega', 0, 9, [('BOUGHT A', BIANCO), ('LAUNDROMAT.', CIANO)]), ('slot', 0, 9, [('ADDED SOME', BIANCO), ('"DRYERS."', ROSA)]), ('sala', 0, 9, [('BUSINESS IS', BIANCO), ('GOOD.', VERDE)]), ('oblo', 0, 9, [('VERY CLEAN', BIANCO), ('MONEY.', VERDE)]),
         ('limo', 0, 9, [('OKAY, MAYBE', BIANCO), ('TOO MUCH MONEY.', ROSA)]), ('torre', 0, 9, [('NOW I OWN', BIANCO), ('THE CITY.', GIALLO)]), ('selfie2', 0, 1.3, [('AND NOBODY', BIANCO), ('SUSPECTS A THING.', CIANO)]), ('selfie2', 1.55, 9, [('SHE\'S BEHIND ME,', BIANCO), ("ISN'T SHE?", ROSSO)])]
_y, _x = np.mgrid[0:H, 0:W]
VIGN = (1 - .28 * np.clip(((_x / W - .5) ** 2 * 1.6 + (_y / H - .5) ** 2 * 1.9) * 1.5, 0, 1))[..., None].astype(np.float32)
_n = {}


def quadro(cart, f):
    t = f / FPS
    i = max(j for j in range(len(TAGLI)) if round(TAGLI[j][1] * FPS) <= f)
    nome, u = TAGLI[i][0], t - TAGLI[i][1]
    sorg = 'selfie2' if nome == 'logo' else nome
    fs = _n.setdefault(sorg, sorted((cart / sorg).glob('*.jpg')))
    k = f - round(TAGLI[i][1] * FPS)
    if '--fogli' in sys.argv and len(fs) < 10:
        k = int(u / 2 * len(fs))
    im = Image.open(fs[-1 if nome == 'logo' else min(k, len(fs) - 1)]).convert('RGB')
    z = 1 + (.07 * m.exp(-u * 13) if i else 0) + (.035 * m.exp(-((t - 13.5) % BT) * 9) if 13.5 <= t < 17.5 else 0)
    if nome == 'logo':
        z = 1.05 + .04 * u
    w, h = im.width / z, im.height / z
    im = im.resize((W, H), Image.LANCZOS, box=((im.width - w) / 2, (im.height - h) / 2, (im.width + w) / 2, (im.height + h) / 2)).filter(ImageFilter.UnsharpMask(2.2, 70, 2))
    a = np.clip(np.asarray(im).astype(np.float32) / 255, 0, 1) ** .86 * 1.04
    luci = np.clip((a - .76) * 2.4, 0, 1)
    al = np.asarray(Image.fromarray((luci * 255).astype(np.uint8)).resize((180, 320)).filter(ImageFilter.GaussianBlur(5)).resize((W, H), Image.BICUBIC)).astype(np.float32) / 255
    a = 1 - (1 - np.clip(a, 0, 1)) * (1 - al * np.float32((.28, .21, .16)))
    g = a.mean(2, keepdims=True)
    a = (g + (a - g) * 1.12) * VIGN
    if nome == 'logo':
        a = g * .22 * np.float32((.9, .85, 1.1))
    im = Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8))
    for sc, da, a_, righe in FRASI:
        if sc == nome and da <= u < a_:
            corpo = 118 if max(len(r[0]) for r in righe) < 13 else 92
            incolla(im, cartello(righe, corpo, False), W / 2, 345, 1 + .22 * m.exp(-(u - da) * 18))
    if nome == 'logo':
        incolla(im, cartello([('HUSTLE', GIALLO)], 250, False), W / 2, 860, 1 + .7 * m.exp(-u * 12), -3)
        if u > .3:
            incolla(im, cartello([('COMING SOON TO PC', VERDE), ('1-4 PLAYER CO-OP', BIANCO)], 74, False), W / 2, 1090, 1 + .4 * m.exp(-(u - .3) * 13))
    return im


def audio(path, musica=True):
    sp = importlib.util.spec_from_file_location('score', ROOT / 'Tools/Audio/score.py')
    z = importlib.util.module_from_spec(sp)
    arg, sys.argv = sys.argv, ['score.py', 'nessuno']  # altrimenti riscrive i suoni del gioco
    try:
        sp.loader.exec_module(z)
    finally:
        sys.argv = arg
    n = int(SR * FINE)
    fxs, mus, cache = np.zeros((2, n + SR * 8)), np.zeros((2, n + SR * 8)), {}
    rng = np.random.default_rng(2)
    T_ = dict(TAGLI)

    def put(dst, t, y, g=1., pan=0.):
        y = np.array([y, y]) if y.ndim == 1 else y
        i = int(max(0, t) * SR)
        k = min(y.shape[1], dst.shape[1] - i)
        dst[0, i:i + k] += y[0, :k] * g * min(1, 1 - pan)
        dst[1, i:i + k] += y[1, :k] * g * min(1, 1 + pan)

    def fx(nome, t, g=.5, pan=0., dur=None, rate=1.):
        y = cache.setdefault(nome, suono(nome))
        if rate != 1:
            i = np.arange(0, y.shape[1] - 1, rate)
            y = np.array([np.interp(i, np.arange(y.shape[1]), c) for c in y])
        if dur:
            y = y[:, :int(dur * SR)].copy()
            r = min(int(.12 * SR), y.shape[1] // 3)
            y[:, -r:] *= np.linspace(1, 0, r)
        put(fxs, t, y, g, pan)
    hz = lambda q: 440 * 2 ** ((q - 69) / 12)
    k = np.arange(int(SR * .5)) / SR
    cassa = np.sin(2 * np.pi * (47 * k + 9 * (1 - np.exp(-k * 30)))) * np.exp(-k * 8)
    mani = z.band(rng.standard_normal(len(k)), 900, 5200) * (np.exp(-k * 30) + .6 * np.exp(-np.abs(k - .012) * 220))
    hat = z.highpass(rng.standard_normal(int(SR * .06)), 7500) * np.exp(-np.arange(int(SR * .06)) / SR * 85)

    def nota(q, d, arm, cad):
        c = np.arange(int(SR * d)) / SR
        return sum(a * np.sin(2 * np.pi * hz(q) * p * c) for p, a in arm) * np.exp(-c * cad) * np.minimum(1, c * 400) * np.minimum(1, (d - c) * 60)
    camp = lambda q: nota(q, .8, ((1, 1), (2.01, .5), (3.02, .25), (5.4, .1)), 6)
    bas = lambda q, d: np.tanh(2.0 * nota(q, d, ((1, 1), (2, .4)), 2.5))
    ott = lambda q, d: np.tanh(1.6 * nota(q, d, ((1, 1), (2, .7), (3, .5), (4, .3), (5, .2)), 4))
    # re minore: un campanello povero, poi entra il ritmo, poi i fiati
    TEMA = ((0, 74), (.5, 77), (1, 81), (1.5, 79), (2, 77), (2.5, 74), (3, 73), (3.5, 69))
    BASSI = (38, 38, 34, 33)
    if musica:
        for b in range(int(20 / BT)):
            t = b * BT
            liv = 0 if t < 2.5 else 1 if t < 8 else 2 if t < 13 else 3
            if 13 <= t < 13.5 or t >= 19.0:                     # respiro prima dello stacco, e silenzio quando arriva lei
                continue
            fond = BASSI[(b // 4) % 4]
            for q, v in TEMA:
                if int(q) == b % 4:
                    put(mus, t + (q - int(q)) * BT, camp(v + (fond - 38 if fond < 38 else 0)), .15 if liv < 3 else .10, .3 * (-1) ** int(q * 2))
            if liv >= 1:
                put(mus, t, cassa, .8), put(mus, t, bas(fond, .32), .34), put(mus, t + .375, bas(fond + (12 if b % 4 == 3 else 0), .12), .26)
                if b % 2:
                    put(mus, t, mani, .32)
            if liv >= 2:
                for h in range(4):
                    put(mus, t + h * BT / 4, hat, .10 if h % 2 else .06, .3)
            if liv == 3:
                for o, d in ((0, .2), (.25, .12), (.375, .1)):
                    if (b % 4, o) not in ((1, .25), (3, .375)):
                        for v in (fond + 24, fond + 31, fond + 36):
                            put(mus, t + o, ott(v, d), .075, .2 * (-1) ** v)
    c = np.arange(int(SR * .5)) / SR
    salita = z.highpass(rng.standard_normal(len(c)), 1500) * (c / .5) ** 2
    L = int(SR * .14)
    for _, a in TAGLI[1:]:
        put(fxs, a - .10, z.highpass(rng.standard_normal(L), 2500) * np.linspace(0, 1, L) ** 2, .07)
    k = np.arange(int(SR * 1.2)) / SR
    boom = np.sin(2 * np.pi * (42 * k + 7 * (1 - np.exp(-k * 22)))) * np.exp(-k * 4.5) + z.lowpass(rng.standard_normal(len(k)), 1200) * np.exp(-k * 18) * .5
    fx('delusione', .15, .30), fx('bicchiere', 1.1, .9)
    for j in range(7):
        fx('striscio', 2.5 + j * .25, .7, (-1) ** j * .3, rate=1.35)
    for j in range(12):
        fx('carta', 4.58 + j * .075, .6, 0, None, 1 + j * .03)
    fx('cassa', 5.6, .4), fx('missione', 6.25, .35), fx('slot', 8, .55, dur=1.5), fx('moneta', 8.3, .35), fx('moneta', 8.8, .35), fx('giro_sala', 9.5, .5, dur=2), fx('esulta', 9.6, .35, dur=1.8)
    c2 = np.arange(int(SR * 2)) / SR
    put(fxs, 11.5, z.lowpass(rng.standard_normal(len(c2)), 500) * (.6 + .4 * np.sin(2 * np.pi * 3.2 * c2)) * np.minimum(1, (2 - c2) * 6), .9)
    for j in range(7):
        fx('moneta', 11.6 + j * .27, .16, (-1) ** j * .4)
    put(fxs, 13.0, salita, .35), put(fxs, 13.5, boom, 1.3), fx('soffio', 15.5, .8), fx('esulta', 16.6, .35, dur=1.5), fx('carta', 17.5, .5)
    put(fxs, 19.05, boom, .9), fx('sirena', 18.5, .26, dur=1.5), fx('tocco', 19.05, 1.2), put(fxs, 20, boom, 1.2), fx('porta', 20.0, .8), fx('vittoria', 20.05, .35)
    x = (fxs * .62 + mus * .62)[:, :n]
    x[:, -int(.1 * SR):] *= np.linspace(1, 0, int(.1 * SR))
    x = np.tanh(x * 1.15)
    x *= .93 / np.abs(x).max()
    with wave.open(str(path), 'wb') as f:
        f.setnchannels(2), f.setsampwidth(2), f.setframerate(SR), f.writeframes((x.T * 32767).astype('<i2').tobytes())


def pezzo(arg):
    return quadro(*arg).tobytes()


if __name__ == '__main__':
    cart, out = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2])
    if '--fogli' in sys.argv:
        i = sys.argv.index('--fogli')
        dest = pathlib.Path(sys.argv[i + 2])
        dest.mkdir(parents=True, exist_ok=True)
        for j, t in enumerate(sys.argv[i + 1].split(',')):
            quadro(cart, int(float(t) * FPS)).save(dest / f'{j:03d}.jpg', quality=92)
        sys.exit()
    suoni = out.with_suffix('.wav')
    audio(suoni, '--senza-musica' not in sys.argv)
    if '--audio' in sys.argv:
        sys.exit()
    from multiprocessing import Pool
    tot = int(FINE * FPS)
    tmp = out.with_name('_' + out.name)
    ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-i', str(suoni), '-c:v', 'libx264', '-preset', 'fast', '-crf', '20', '-maxrate', '11M', '-bufsize', '22M', '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-vf', 'scale=out_color_matrix=bt709', '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11', '-ar', '44100', '-c:a', 'aac', '-b:a', '256k', '-shortest', '-movflags', '+faststart', str(tmp)], stdin=subprocess.PIPE)
    with Pool(4) as p:
        for b in p.imap(pezzo, ((cart, f) for f in range(tot)), chunksize=4):
            ff.stdin.write(b)
    ff.stdin.close()
    if ff.wait():
        sys.exit('ffmpeg non riuscito')
    tmp.replace(out)
    suoni.unlink()
    print('durata', round(tot / FPS, 2), 'fotogrammi', tot)
