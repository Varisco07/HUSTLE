"""Montaggio del corto "Laundry" con narratore, parole a schermo e musica del gioco.

python corto_montaggio.py cartella_fotogrammi uscita.mp4 [--it] [--voce cartella_kokoro] [--senza-musica] [--fogli t,t cartella]
La voce e' sintetica (Kokoro-82M, Apache 2.0). Le frasi gia' registrate stanno in Voce, --voce le rifa'.
cartella_kokoro contiene k.onnx (kokoro-q8-shards unito) e i file voices/*.bin di kokoro-js.
"""
import montaggio as M
from montaggio import *
B = BEAT
IT = '--it' in sys.argv
# si entra a festa gia' iniziata: allarme dopo mezzo secondo, trasformazione entro due (meta' del pubblico se ne va prima)
SALTO = 5
QUADRI = [('casino', 19 - SALTO), ('moneta', 4), ('sguardo', 3), ('occhi', 2), ('piano', 6), ('finale', 10)]
CUT, AT, q = [], {}, 0
for nome, n in QUADRI:
    CUT.append((nome, q)); AT[nome] = q; q += n * B
FINE = q
ALLARME, CAMBIO, CONTROLLO = (6 - SALTO) * B, (8 - SALTO) * B, (12 - SALTO) * B
# istante, frase, velocita'
INGLESE = [('Cops!', .95), ("Flip the walls, and it's a laundromat.", 1.12), ('An officer walks in.', 1.12), ('Nobody breathes.', 1.05), ('Just laundry, officer.', 1.2), ('No, no, no, no, no.', 1.1), ('Run.', .95),
           ('Plan B. Grab the slot machine, and run!', 1.0), ('This is Hustle!', .85), ('Build a casino with three friends.', 1.1), ('Coming soon to PC.', 1.05)]
ITALIANO = [('Polizia!', 1.05), ('Giriamo tutto, ed è una lavanderia!', 1.2), ('Entra la poliziotta.', 1.32), ('Nessuno respira.', 1.36), ('Solo bucato, agente.', 1.25), ('No, no, no, no, no.', 1.15), ('Via!', 1.0),
            ('Piano B. Prendi la slot, e corri!', 1.08), ('Questo è Hustle!', 1.0), ('Apri un casinò con tre amici.', 1.22), ('Presto su PC.', 1.0)]
QUANDO = [ALLARME, CAMBIO, CONTROLLO + .14, CONTROLLO + 1.32, CONTROLLO + 2.32, AT['moneta'] + .42, AT['occhi'] + .4, AT['piano'] + .1, AT['finale'] + .25, AT['finale'] + 1.45, AT['finale'] + 3.25]
FRASI = [(t, *x) for t, x in zip(QUANDO, ITALIANO if IT else INGLESE)]
VOCI = QUI / ('Voce/it' if IT else 'Voce/en')
FORTI = {'illegal': ROSSO, 'casino': GIALLO, 'cops': ROSSO, 'laundromat': (88, 224, 255), 'officer': (120, 170, 255), 'laundry': (88, 224, 255), 'no': ROSSO, 'run': ROSSO, 'hustle': GIALLO, 'slot': GIALLO, 'machine': GIALLO, 'pc': VERDE,
         'polizia': ROSSO, 'lavanderia': (88, 224, 255), 'poliziotta': (120, 170, 255), 'bucato': (88, 224, 255), 'agente': (120, 170, 255), 'via': ROSSO, 'corri': ROSSO, 'casinò': GIALLO}


def registra(kokoro):
    import onnxruntime as ort
    from kokoro_onnx.tokenizer import Tokenizer
    kokoro = pathlib.Path(kokoro)
    ses, tok = ort.InferenceSession(str(kokoro / 'k.onnx')), Tokenizer()
    v = np.fromfile(next(kokoro.rglob('im_nicola.bin' if IT else 'am_puck.bin')), np.float32).reshape(-1, 1, 256)
    VOCI.mkdir(parents=True, exist_ok=True)
    for i, (_, s, vel) in enumerate(FRASI):
        a, nome, c = s.partition('Hustle')  # il nome si pronuncia sempre all'inglese
        fon = tok.phonemize(s, 'en-us') if not IT else tok.phonemize(a or s, 'it') + (' ' + tok.phonemize(nome, 'en-us') + c if nome else '')
        t = tok.tokenize(fon)
        y = ses.run(None, {'input_ids': np.array([[0, *t, 0]], np.int64), 'style': v[len(t)], 'speed': np.array([vel], np.float32)})[0].squeeze()
        n = np.where(np.abs(y) > .012)[0]
        y = y[max(0, n[0] - 200):n[-1] + 1000]
        y = y / np.abs(y).max() * .9
        with wave.open(str(VOCI / f'{i:02d}.wav'), 'wb') as f:
            f.setnchannels(1), f.setsampwidth(2), f.setframerate(24000)
            f.writeframes((y * 32767).astype('<i2').tobytes())


def voce(i):
    with wave.open(str(VOCI / f'{i:02d}.wav')) as f:
        y = np.frombuffer(f.readframes(f.getnframes()), '<i2') / 32768
    return np.interp(np.arange(0, len(y) / 24000, 1 / SR), np.arange(len(y)) / 24000, y)


def parole():
    """Ogni parola dura quanto le sue lettere; la virgola e il punto prendono una pausa."""
    out = []
    for i, (t, s, _) in enumerate(FRASI):
        d = len(voce(i)) / SR - .05
        ws = s.split()
        peso = [len(w.strip('.,!')) + 1.6 + (2.2 if w[-1] in ',.!' and k < len(ws) - 1 else 0) for k, w in enumerate(ws)]
        x = t
        for k, w in enumerate(ws):
            y = x + d * peso[k] / sum(peso)
            out.append([x, y if k < len(ws) - 1 else y + .28, w.strip('.,').upper(), FORTI.get(w.strip('.,!').lower(), BIANCO)])
            x = y
    for a, b in zip(out, out[1:]):
        a[1] = min(a[1], b[0])
    return out


def audio(path, musica=True):
    sp = importlib.util.spec_from_file_location('score', ROOT / 'Tools/Audio/score.py')
    z = importlib.util.module_from_spec(sp)
    arg, sys.argv = sys.argv, ['score.py', 'nessuno']  # altrimenti riscrive i suoni del gioco
    try:
        sp.loader.exec_module(z)
    finally:
        sys.argv = arg
    n = int(SR * FINE)
    fxs, mus, vox = (np.zeros((2, n + SR * 5)) for _ in range(3))
    rng, cache = np.random.default_rng(4), {}

    def put(dst, t, y, g=1., pan=0.):
        y = np.array([y, y]) if y.ndim == 1 else y
        i = int(t * SR)
        k = min(y.shape[1], dst.shape[1] - i)
        dst[0, i:i + k] += y[0, :k] * g * min(1, 1 - pan)
        dst[1, i:i + k] += y[1, :k] * g * min(1, 1 + pan)

    def fx(nome, t, g=.6, pan=0., rate=1., dur=None):
        if nome not in cache:
            cache[nome] = suono(nome)
        y = cache[nome]
        if rate != 1:
            i = np.arange(0, y.shape[1] - 1, rate)
            y = np.array([np.interp(i, np.arange(y.shape[1]), c) for c in y])
        if dur:
            y = y[:, :int(dur * SR)] * np.minimum(1, np.linspace(dur * 12, 0, min(y.shape[1], int(dur * SR))))
        put(fxs, t, y, g, pan)
    swing, pompa = suono('musica_casino'), np.ones(mus.shape[1])

    def ripresa(da, al, battuta):
        lun, i0 = int((al - da) * SR), int(battuta * BAR * SR)
        y = swing[:, i0:i0 + lun].copy()
        y[:, -300:] *= np.linspace(1, 0, 300)
        put(mus, da, y, .75)
        for b in range(int(round((al - da) / B))):
            t, r = da + b * B, [34, 31, 36, 29, 34, 31, 36, 29, 39, 40, 41, 43, 36, 29, 34, 34][(battuta + b // 4) % 16]
            put(mus, t, z.kick(1.1), .8)
            i = int(t * SR)
            e = np.arange(int(SR * .2)) / (SR * .2)
            pompa[i:i + len(e)] = np.minimum(pompa[i:i + len(e)], .5 + .5 * e)
            put(mus, t + B / 2, z.hat(1.6, True), .7)
            if b % 2:
                put(mus, t, z.snare(1.1), .7)
            s = np.arange(int(SR * B * .42)) / SR
            f = z.hz(r + 12)
            put(mus, t + B / 2, sum(np.sin(2 * np.pi * f * h * s) / h for h in range(1, 9)) * np.exp(-s * 4) * np.minimum(1, s * 200) * np.minimum(1, (B * .42 - s) * 80), .32)
    k = np.arange(int(SR * 1.3)) / SR
    boom = np.sin(2 * np.pi * (38 * k + 7 * (1 - np.exp(-k * 22)))) * np.exp(-k * 3.6) + z.lowpass(rng.standard_normal(len(k)), 1800) * np.exp(-k * 16) * .8
    # festa
    ripresa(0, ALLARME, 0)
    fx('giro_folla', 0, .35, dur=ALLARME)
    fx('slot', 0, .35, -.4, dur=ALLARME + .1)
    for i in range(3):
        fx('moneta', .04 + i * .15, .3, (-1) ** i * .5)
    # il disco si ferma
    g = np.arange(int(SR * .32)) / SR
    put(fxs, ALLARME - .03, z.band(rng.standard_normal(len(g)), 400, 3500) * np.abs(np.sin(2 * np.pi * (5 * g + 14 * g * g))) * .5, .6)
    fx('sirena', ALLARME, .32, dur=CAMBIO - ALLARME + .4)
    # si gira tutto
    put(fxs, CAMBIO, boom, .7)
    for i in range(16):
        put(mus, CAMBIO + i * B / 4, z.snare(.35 + i * .03), .5)
        put(mus, CAMBIO + i * B / 4, z.bass([38, 38, 41, 38, 43, 38, 44, 45][i % 8], .1, 1), .8)
    for i in range(4):
        fx('porta', CAMBIO + .1 + i * .12, .5, -.6 + i * .4, 1.3)
        fx('urto', CAMBIO + .5 + i * .12, .55, -.6 + i * .4, 1.2)
    fx('striscio', CAMBIO + .3, .8, 0, .7)
    fx('livello', CAMBIO + 1.15, .5)
    # silenzio di tomba: goccia, grilli, passi
    fx('porta', CONTROLLO + .08, .9, 0, .75)
    fx('giro_grilli', CONTROLLO + .3, .20, dur=AT['occhi'] - CONTROLLO - .3)
    fx('giro_goccia', CONTROLLO + .5, .25, dur=4)
    for i in range(7):
        fx(f'passo{i % 3}', CONTROLLO + .5 + i * .335, 1.5, (-1) ** i * .12, .85)
    # la moneta
    a, hit = AT['moneta'], AT['moneta'] + 2.1 * B
    w = np.arange(int(2.1 * B * SR)) / SR
    put(fxs, a, (z.band(rng.standard_normal(len(w)), 2600, 6000) * .10 + np.sin(2 * np.pi * 3100 * w) * .02) * (.6 + .4 * np.sin(2 * np.pi * (15 * w - 3.4 * w * w))) * np.minimum(1, w * 5), .9)
    fx('moneta', hit, 1.1, .1)
    for i in range(7):
        fx('moneta', hit + .30 + .42 * (1 - .72 ** i), .5 * .8 ** i, .1, 1.3)
    # lo sguardo
    a = AT['sguardo']
    put(mus, a + .45, z.brass(43, .28, 1), .6), put(mus, a + .45, z.bass(31, .5, 1), 1)
    put(mus, a + .85, z.brass(42, .7, 1), .8), put(mus, a + .85, z.bass(30, .7, 1), 1.2)
    fx('striscio', AT['occhi'] + .08, .6, 0, 1.6)
    fx('tocco', AT['occhi'] + .80, 1.5)
    # fuga e insegna
    ripresa(AT['piano'], FINE, 8)
    put(fxs, AT['piano'], boom, .9), put(fxs, AT['finale'], boom, .8)
    fx('sirena', AT['piano'], .3, dur=2.8), fx('frenata', AT['piano'] + .05, .5), fx('clacson', AT['piano'] + 1.9, .35)
    for i in range(7):
        fx('moneta', AT['piano'] + .2 + i * .36, .35, (-1) ** i * .5, 1.1)
    for i in range(6):
        fx('tocco', AT['finale'] + i * B / 2, 1.5, (i - 2.5) * .2, .7 + i * .06)
    fx('esulta', AT['finale'] + 3 * B, .4), fx('cassa', AT['finale'] + 3.2, .5)
    for nome, t in CUT[1:]:
        put(fxs, t - .14, z.highpass(rng.standard_normal(int(SR * .17)), 2500) * np.linspace(0, 1, int(SR * .17)) ** 2, .12)
    duck = np.ones(n + SR * 5)
    for i, (t, _, _) in enumerate(FRASI):
        y = voce(i)
        y = np.tanh(z.highpass(y, 90) * 2.1) * .72
        put(vox, t, y)
        duck[int(t * SR):int(t * SR) + len(y)] = .42
    larg = int(SR * .06)
    duck = np.convolve(duck, np.ones(larg) / larg, 'same')
    x = (vox * 1.15 + fxs * (.45 + .55 * duck) * .8 + (mus * pompa * duck * .8 if musica else 0))[:, :n]
    x[:, -int(.12 * SR):] *= np.linspace(1, 0, int(.12 * SR))
    x = np.tanh(x * 1.1)
    x *= .93 / np.abs(x).max()
    with wave.open(str(path), 'wb') as f:
        f.setnchannels(2), f.setsampwidth(2), f.setframerate(SR)
        f.writeframes((x.T * 32767).astype('<i2').tobytes())


PAROLE = parole() if (VOCI / '00.wav').exists() else []


def quadro(cartella, f):
    t = f / FPS
    i = max(j for j, c in enumerate(CUT) if round(c[1] * FPS) <= f)
    nome, s = CUT[i]
    files = M.quadro.lista.setdefault(nome, sorted((cartella / nome).glob('*.jpg')))
    im = Image.open(files[min(f - round(s * FPS) + (round(SALTO * B * FPS) if nome == 'casino' else 0), len(files) - 1)]).convert('RGB').resize((W, H), Image.LANCZOS)
    im = im.filter(ImageFilter.UnsharpMask(2.0, 65, 2))
    im = ImageEnhance.Contrast(ImageEnhance.Color(im).enhance(1.15)).enhance(1.05)
    if nome in ('finale', 'piano', 'moneta'):
        im = ImageEnhance.Brightness(im).enhance(1.15)
    zoom = 1 + (.05 * m.exp(-(t - s) * 11) if i else 0)
    if t >= AT['piano']:
        zoom += .014 * m.exp(-((t - AT['piano']) % B) * 12)
    if nome == 'sguardo':  # stretta sugli occhi a tempo con i fiati
        zoom += .10 * (t - s > .45) + .16 * (t - s > .85)
    if zoom > 1.001:
        w, h = W / zoom, H / zoom
        cy = H * (.50 if nome != 'sguardo' else .47)
        im = im.resize((W, H), Image.BICUBIC, box=((W - w) / 2, cy - h * cy / H, (W + w) / 2, cy + h * (1 - cy / H)))
    luce = .55 * m.exp(-(t - AT['piano']) * 22) if nome == 'piano' else .5 * m.exp(-(t - AT['finale']) * 22) if nome == 'finale' else 0
    if ALLARME <= t < CAMBIO:
        c = (255, 20, 20) if (t * 5) % 1 < .5 else (30, 60, 255)
        im = Image.blend(im, Image.new('RGB', (W, H), c), .20)
    if luce > .03:
        im = Image.blend(im, Image.new('RGB', (W, H), (255, 244, 224)), luce)
    d = ImageDraw.Draw(im)
    if t < CONTROLLO - .1:
        M.incolla(im, M.cartello([('COME NASCONDERE', BIANCO), ('UN CASINÒ', GIALLO)] if IT else [('HOW TO HIDE', BIANCO), ('A CASINO', GIALLO)], 92, False), W / 2, 285)
    for a, b, w, c in PAROLE:
        if a <= t < b and a >= s - .01 and t < AT['finale'] + 3.25:
            u = t - a
            grande = w in ('COPS!', 'RUN', 'POLIZIA!', 'VIA!')
            y = 1010 if nome == 'finale' else 1610 if nome in ('sguardo', 'occhi', 'moneta') else 1420
            M.incolla(im, M.cartello([(w, c)], 210 if grande else 132, False), W / 2 + (14 * m.sin(u * 95) * m.exp(-u * 4) if grande else 0), y, 1 + .28 * m.exp(-u * 20), -2)
    if t >= AT['finale'] + 3.25:
        M.incolla(im, M.cartello([('PRESTO DISPONIBILE SU PC' if IT else 'COMING SOON TO PC', VERDE)], 66, False), W / 2, 1125)
        d.text((W / 2, 1190), 'Co-op 1-4 giocatori  |  In sviluppo' if IT else '1-4 player co-op  |  In development', font=font(38, True), anchor='mm', fill=BIANCO, stroke_width=4, stroke_fill=(16, 12, 20))
    return im


def pezzo(arg):
    return quadro(*arg).tobytes()


if __name__ == '__main__':
    cartella, out = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2])
    if '--voce' in sys.argv:
        registra(sys.argv[sys.argv.index('--voce') + 1])
        PAROLE = parole()
    for (t, s, _), i in zip(FRASI, range(99)):
        fine = t + len(voce(i)) / SR
        if i + 1 < len(FRASI) and fine > FRASI[i + 1][0] + .03:
            print('ATTENZIONE, frase lunga:', s, round(fine, 2), '>', round(FRASI[i + 1][0], 2))
    if '--fogli' in sys.argv:
        i = sys.argv.index('--fogli')
        dest = pathlib.Path(sys.argv[i + 2])
        dest.mkdir(parents=True, exist_ok=True)
        for j, t in enumerate(sys.argv[i + 1].split(',')):
            quadro(cartella, int(float(t) * FPS)).save(dest / f'{j:03d}.jpg', quality=92)
        sys.exit()
    suoni = out.with_suffix('.wav')
    audio(suoni, '--senza-musica' not in sys.argv)
    if '--audio' in sys.argv:
        sys.exit()
    from multiprocessing import Pool
    tot = round(FINE * FPS)
    ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-i', str(suoni), '-c:v', 'libx264', '-preset', 'medium', '-crf', '20', '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-vf', 'scale=out_color_matrix=bt709', '-af', 'loudnorm=I=-13:TP=-1:LRA=9', '-ar', '44100', '-c:a', 'aac', '-b:a', '256k', '-shortest', '-movflags', '+faststart', str(out)], stdin=subprocess.PIPE)
    with Pool(4) as p:
        for b in p.imap(pezzo, ((cartella, f) for f in range(tot)), chunksize=4):
            ff.stdin.write(b)
    ff.stdin.close()
    ff.wait()
    suoni.unlink()
    print('durata', FINE, 'fotogrammi', tot)
