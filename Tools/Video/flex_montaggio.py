"""Montaggio di "All in": flex a tempo, contatore dei soldi, phonk originale con campanaccio e 808.

python flex_montaggio.py cartella uscita.mp4 [--senza-musica] [--audio | --fogli t,t cartella]
"""
from montaggio import *
TAGLI = [('allin', 0), ('passo', 3), ('telefono', 5), ('ventaglio', 6.5), ('vasca', 8), ('trono', 10), ('spider', 12), ('mancia', 14), ('torre', 16), ('ancora', 18), ('strada', 20.5), ('logo', 23)]
FINE, BT, DROP, STOP = 24.5, .5, 3.0, 18.0
CIANO, ROSA = (88, 224, 255), (255, 120, 190)
# scena, dal, al, righe
FRASI = [('allin', 0, 1.62, [('MY FRIENDS:', BIANCO), ("DON'T GO ALL IN!", ROSSO)]), ('allin', 1.98, 9, [('ME:', BIANCO), ('ALL IN.', GIALLO)]), ('passo', 0, 9, [('5 MINUTES', BIANCO), ('LATER:', GIALLO)]), ('telefono', 0, 9, [("CAN'T TALK.", BIANCO), ("I'M RICH.", GIALLO)]),
         ('ventaglio', 0, 9, [('WHO NEEDS', BIANCO), ('CASH?', VERDE)]), ('vasca', 0, 9, [('BATH', BIANCO), ('TIME.', CIANO)]), ('trono', 0, 9, [('GOT A', BIANCO), ('NEW CHAIR.', GIALLO)]), ('spider', 0, 9, [('NEW CAR.', BIANCO), ('PAID IN CHIPS.', ROSA)]),
         ('mancia', .7, 9, [('KEEP THE', BIANCO), ('CHANGE.', VERDE)]), ('torre', 0, 9, [('NICE VIEW', BIANCO), ('FROM UP HERE.', CIANO)]), ('ancora', 0, 1.0, [('SO I WENT ALL IN.', BIANCO), ('AGAIN.', GIALLO)]),
         ('strada', 0, 1.32, [('5 MINUTES', BIANCO), ('LATER:', ROSSO)]), ('strada', 1.32, 1.84, [('...ALL IN?', GIALLO)]), ('strada', 1.84, 9, [('NO!', ROSSO)])]
# quanto ha in tasca: (secondo, dollari)
SOLDI = [(0, 500), (3.0, 500), (4.9, 48000), (6.4, 125000), (8, 410000), (10, 980000), (12, 2600000), (14, 4900000), (16, 7300000), (17.9, 9999500), (19.15, 9999500), (19.6, 1), (23, 1)]
VOCI = [('no1', .04, 1.0), ('no2', .92, .95), ('si', 1.98, 1.15), ('tel', 5.05, 1.1), ('resto', 14.72, 1.15), ('ancora', 18.0, 1.15), ('boh', 21.82, 1.15), ('mai', 22.34, .9), ('mai2', 22.37, .8)]
_y, _x = np.mgrid[0:H, 0:W]
VIGN = (1 - .26 * np.clip(((_x / W - .5) ** 2 * 1.6 + (_y / H - .5) ** 2 * 1.9) * 1.5, 0, 1))[..., None].astype(np.float32)
_n = {}
ALTEZZA = dict(torre=1300, spider=1290)            # dove in alto c'e' qualcuno da vedere


def tasca(t):
    for (a, x), (b, y) in zip(SOLDI, SOLDI[1:]):
        if a <= t < b:
            u = (t - a) / (b - a)
            return int(round(x + (y - x) * u)) if y >= x else max(1, int(x * (1 - u) ** 2))
    return 1


def quadro(cart, f):
    t = f / FPS
    i = max(j for j in range(len(TAGLI)) if round(TAGLI[j][1] * FPS) <= f)
    nome, da = TAGLI[i]
    u = t - da
    sorg = 'strada' if nome == 'logo' else nome
    fs = _n.setdefault(sorg, sorted((cart / sorg).glob('*.jpg')))
    k = f - round(da * FPS)
    if '--fogli' in sys.argv and len(fs) < 10:
        k = int(u / 2 * len(fs))
    im = Image.open(fs[-1 if nome == 'logo' else min(k, len(fs) - 1)]).convert('RGB')
    flex = DROP <= t < STOP
    z = 1 + (.09 * m.exp(-u * 12) if i else 0) + (.04 * m.exp(-((t - DROP) % BT) * 9) if flex else 0)
    dx = dy = 0
    for colpo, forza in ((DROP, 26), (14.5, 20), (19.15, 30)):                # scossa: partenza, pila sul vassoio, rastrello
        if 0 <= t - colpo < .4:
            e = forza * m.exp(-(t - colpo) * 11)
            dx, dy = dx + e * m.sin(t * 90), dy + e * m.cos(t * 77)
            z += .03 * m.exp(-(t - colpo) * 9)
    if nome == 'logo':
        z = 1.05 + .04 * u
    w, h = im.width / z, im.height / z
    q = im.width / W
    x0 = min(max((im.width - w) / 2 + dx * q, 0), im.width - w)
    y0 = min(max((im.height - h) / 2 + dy * q, 0), im.height - h)
    im = im.resize((W, H), Image.LANCZOS, box=(x0, y0, x0 + w, y0 + h)).filter(ImageFilter.UnsharpMask(2.2, 75, 2))
    a = np.clip(np.asarray(im).astype(np.float32) / 255, 0, 1) ** .84 * 1.05
    luci = np.clip((a - .76) * 2.4, 0, 1)
    al = np.asarray(Image.fromarray((luci * 255).astype(np.uint8)).resize((180, 320)).filter(ImageFilter.GaussianBlur(5)).resize((W, H), Image.BICUBIC)).astype(np.float32) / 255
    a = 1 - (1 - np.clip(a, 0, 1)) * (1 - al * np.float32((.26, .20, .13)))
    g = a.mean(2, keepdims=True)
    sat = .62 if nome == 'strada' and u < 1.32 else 1.14
    a = (g + (a - g) * sat) * VIGN
    if nome == 'logo':
        a = g * .22 * np.float32((.9, .85, 1.1))
    elif i and u < .09 and flex:                                              # lampo sul taglio
        a = a + (.34 if nome == 'passo' else .16) * (1 - u / .09)
    im = Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8))
    for sc, s0, s1, righe in FRASI:
        if sc == nome and s0 <= u < s1:
            lung = max(len(r[0]) for r in righe)
            incolla(im, cartello(righe, 200 if lung < 5 else 126 if lung < 12 else 96, False), W / 2, ALTEZZA.get(nome, 345), 1 + .24 * m.exp(-(u - s0) * 18))
    if nome != 'logo':
        v = tasca(t)
        sale = flex
        col = GIALLO if v > 500 else ROSSO if t > 19.15 else BIANCO
        bat = .10 * m.exp(-((t - DROP) % BT) * 10) if sale else .45 * m.exp(-max(0, t - 19.6) * 9) if t > 19.6 else 0
        incolla(im, cartello([(f'${v:,}', col)], 112, False), W / 2, 1500, 1 + bat)
    else:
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
    fxs, mus, voci, cache = np.zeros((2, n + SR * 8)), np.zeros((2, n + SR * 8)), np.zeros((2, n + SR * 8)), {}
    rng = np.random.default_rng(4)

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
    asse = lambda d: np.arange(int(SR * d)) / SR

    def campanaccio(q, d=.34):                        # due quadre stonate, come nelle drum machine
        c = asse(d)
        y = np.sign(np.sin(2 * np.pi * hz(q) * c)) + .8 * np.sign(np.sin(2 * np.pi * hz(q) * 1.504 * c))
        return np.tanh(z.band(y, 380, 5200) * (np.exp(-c * 13) + .25 * np.exp(-c * 5)) * np.minimum(1, (d - c) * 60) * 1.4)

    def basso(q, d, giu=0):
        c = asse(d)
        f = hz(q) * (1 + 1.2 * np.exp(-c * 55)) * 2 ** (-giu * (c / d) ** 2 / 12)
        return np.tanh(3.4 * np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-c * 1.6)) * np.minimum(1, (d - c) * 40)
    k = asse(.45)
    cassa = np.tanh(2.2 * np.sin(2 * np.pi * (46 * k + 10 * (1 - np.exp(-k * 32)))) * np.exp(-k * 8))
    k = asse(.3)
    mani = z.band(rng.standard_normal(len(k)), 1000, 6500) * (np.exp(-k * 24) + .7 * np.exp(-np.abs(k - .012) * 220))
    hat = z.highpass(rng.standard_normal(int(SR * .05)), 7800) * np.exp(-asse(.05) * 95)
    aperto = z.highpass(rng.standard_normal(int(SR * .22)), 7000) * np.exp(-asse(.22) * 16)
    # fa minore. Ottavi su due battute: il motivo resta in testa perche' e' corto
    TEMA = [65, None, 65, 68, None, 65, 72, 70, 68, None, 65, 63, None, 65, 60, 63]
    TEMA2 = [65, 65, 77, None, 75, 72, None, 68, 70, None, 72, 68, 65, None, 63, 60]
    BASSI = [29, 29, 25, 27]
    if musica:
        for b in range(int(round((STOP - DROP) / BT))):
            t, bar = DROP + b * BT, b // 4
            fond = BASSI[bar % 4]
            vuoto = t in (11.5,) or t == STOP - BT       # mezzo respiro, poi riparte
            for h in range(2):
                q = (TEMA2 if 10 <= t < 14 else TEMA)[(b * 2 + h) % 16]
                if q:
                    put(mus, t + h * BT / 2, campanaccio(q + (fond - 29 if fond < 29 else 0)), .30, .18 * (-1) ** h)
                    if t >= 14:
                        put(mus, t + h * BT / 2, campanaccio(q + 12 + (fond - 29 if fond < 29 else 0), .2), .12, -.3)
            if vuoto:
                for r in range(6):
                    put(mus, t + r * BT / 6, mani, .16 + .04 * r)
                continue
            put(mus, t, cassa, .95)
            if b % 4 in (0, 3):
                put(mus, t, basso(fond, BT * (2.4 if b % 4 == 0 else .95), 5 if b % 8 == 7 else 0), .50)
            elif b % 4 == 2:
                put(mus, t + BT / 2, basso(fond + 12, .24), .34)
            if b % 2:
                put(mus, t, mani, .55), put(mus, t + BT / 2, aperto, .16, .25)
            passi = 8 if b % 8 == 6 else 4
            for h in range(passi):
                put(mus, t + h * BT / passi, hat, .20 if h % 2 == 0 else .12, .3 - .1 * (h % 3))
        for t0 in np.arange(0, 2.0, .5):                 # prima: solo un cuore che batte
            put(mus, t0, cassa, .34), put(mus, t0 + .16, cassa, .2)
        c = asse(STOP + .32 - STOP)                      # il disco si ferma
        y = campanaccio(65, 1.)[:int(.32 * SR * .7)]
        put(mus, STOP, np.interp(np.cumsum(np.linspace(1, .15, int(.45 * SR))), np.arange(len(y)), y, right=0), .5)
        for q, t0 in ((53, 20.6), (52, 21.0), (51, 21.4)):           # tre note tristi
            put(mus, t0, campanaccio(q + 12, .5), .16)
    k = asse(1.2)
    boom = np.sin(2 * np.pi * (42 * k + 8 * (1 - np.exp(-k * 22)))) * np.exp(-k * 4.2) + z.lowpass(rng.standard_normal(len(k)), 1300) * np.exp(-k * 17) * .55
    c = asse(.95)
    put(fxs, 2.05, z.highpass(rng.standard_normal(len(c)), 1400) * (c / .95) ** 2.4, .42), put(fxs, DROP, boom, 1.5)
    L = int(SR * .14)
    for _, a in TAGLI[2:9]:
        put(fxs, a - .12, z.highpass(rng.standard_normal(L), 2500) * np.linspace(0, 1, L) ** 2, .09)

    def tic(t, g=.5, pan=0., r=1.):                      # una fiche che tocca l'altra
        d = asse(.06)
        put(fxs, t, (np.sin(2 * np.pi * 3100 * r * d) + .6 * np.sin(2 * np.pi * 4700 * r * d) + .5 * np.sin(2 * np.pi * 1900 * r * d)) * np.exp(-d * 110) * np.minimum(1, d * 4000), g * .32, pan)
    for j in range(14):
        tic(2.05 + j * .028, .7, .3 * (-1) ** j, rng.uniform(.85, 1.15))
    for a, b, passo, g in ((3, 5, .045, .28), (6.5, 8, .0625, .8), (8, 10, .04, .36), (10, 12, .05, .28), (12, 14, .05, .30), (19.15, 19.62, .012, .6)):
        for t0 in np.arange(a, b, passo):
            tic(t0 + rng.uniform(0, .012), g, rng.uniform(-.5, .5), rng.uniform(.8, 1.25))
    for j in range(3):
        tic(5.0 + j * .5, 1.1, -.4)
    fx('giro_folla', 0, .28, dur=2.0), fx('striscio', 2.0, .8), fx('esulta', 3.0, .42, dur=2), fx('cassa', 6.35, .35), fx('moneta', 6.5, .3), fx('esulta', 10.0, .34, dur=2)
    fx('giro_motore', 12, .55, dur=2), fx('clacson', 12.1, .30), fx('soffio', 16.3, .8), fx('esulta', 16.9, .25, dur=1.1)
    put(fxs, 14.5, boom, 1.4)
    for j in range(20):
        tic(14.5 + j * .016, .9, rng.uniform(-.3, .3), rng.uniform(.8, 1.2))
    fx('striscio', 18.15, .9), put(fxs, 19.15, boom, 1.0), fx('striscio', 19.15, 1.1, rate=.7), fx('sconfitta', 19.55, .75, dur=1.2), fx('delusione', 19.5, .45, dur=1.1)
    fx('giro_grilli', 20.5, .55, dur=2.5), tic(21.85, 1.2), put(fxs, 23, boom, 1.2), fx('porta', 23.0, .7), fx('vittoria', 23.05, .35)
    for nome, t0, g in VOCI:
        with wave.open(str(QUI / f'Voce/flex/{nome}.wav')) as f:
            y = np.frombuffer(f.readframes(f.getnframes()), '<i2') / 32768
            r = f.getframerate()
        y = np.interp(np.arange(0, len(y), r / SR), np.arange(len(y)), y)
        put(voci, t0, y / max(.01, np.sqrt((y ** 2).mean())) * .17, g, {'no1': -.25, 'mai': -.25, 'no2': .25, 'mai2': .25}.get(nome, 0))
    inv = np.abs(voci).max(0)
    w = int(.06 * SR)
    inv = np.convolve(inv, np.ones(w) / w, 'same')
    giu = 1 - .58 * np.clip(inv * 9, 0, 1)                # la musica si fa da parte quando parlano
    x = ((fxs * .55 + mus * .55) * giu + voci * 1.25)[:, :n]
    x[:, -int(.1 * SR):] *= np.linspace(1, 0, int(.1 * SR))
    x = np.tanh(x * 1.1)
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
    ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-i', str(suoni), '-c:v', 'libx264', '-preset', 'fast', '-crf', '20', '-maxrate', '13M', '-bufsize', '26M', '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-vf', 'scale=out_color_matrix=bt709', '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11', '-ar', '44100', '-c:a', 'aac', '-b:a', '256k', '-shortest', '-movflags', '+faststart', str(tmp)], stdin=subprocess.PIPE)
    with Pool(4) as p:
        for b in p.imap(pezzo, ((cart, f) for f in range(tot)), chunksize=4):
            ff.stdin.write(b)
    ff.stdin.close()
    if ff.wait():
        sys.exit('ffmpeg non riuscito')
    tmp.replace(out)
    suoni.unlink()
    print('durata', round(tot / FPS, 2), 'fotogrammi', tot)
