"""Montaggio di "One job".  python amici_montaggio.py cartella uscita.mp4 [--senza-musica] [--audio | --fogli t,t cartella]"""
import json
import montaggio as M
from montaggio import *
TA = json.loads((QUI / 'Voce/amici/tempi.json').read_text())
BATT, FINE = TA['battute'], TA['fine']
INIZI = [0] + [b['t'] - .04 for b in BATT[1:]]
COL = dict(BOSS=(255, 150, 60), MAX=(96, 225, 120), ZOE=(96, 185, 255), LEO=GIALLO, COP=(255, 90, 90))
MOTO = dict(piano=(1.0, 1.10, .5, .5), max=(1.0, 1.08, .5, .45), zoe=(1.0, 1.08, .5, .45), leo=(1.0, 1.20, .5, .45), perche=(1.0, 1.06, .5, .5), soldi=(1.0, 1.12, .5, .5), banana=(1.0, 1.08, .5, .45), polizia=(1.0, 1.08, .5, .5), entra=(1.0, 1.10, .5, .6), scivola=(1.0, 1.0, .5, .5), silenzio=(1.0, 1.14, .5, .5),
            prego=(1.0, 1.24, .5, .42), corri=(1.0, 1.06, .5, .5), guida=(1.0, 1.12, .5, .5), leo2=(1.0, 1.12, .5, .4), no=(1.0, 1.10, .5, .5), cella=(1.0, 1.18, .5, .55), torta=(1.0, 1.08, .5, .5), dai=(1.0, 1.12, .5, .5), fine=(1.05, 1.16, .42, .5))
PAROLE = []
for b in BATT:
    for w, a, c in b['parole']:
        PAROLE.append([a, c, w.strip('.,'), b['chi']])
for a, b in zip(PAROLE, PAROLE[1:]):
    a[1] = min(b[0], a[1] + .3)
_y, _x = np.mgrid[0:H, 0:W]
VIGN = (1 - .24 * np.clip(((_x / W - .5) ** 2 * 1.6 + (_y / H - .5) ** 2 * 1.9) * 1.5, 0, 1))[..., None].astype(np.float32)
_n = {}
T_ = {b['scena']: INIZI[i] for i, b in enumerate(BATT)}
CROLLO = T_['scivola'] + .76          # Bruni tocca terra
SPLAT = T_['fine'] + .14


def quadro(cart, f):
    t = f / FPS
    i = max(j for j in range(len(BATT)) if round(INIZI[j] * FPS) <= f)
    nome, u = BATT[i]['scena'], t - INIZI[i]
    dur = (INIZI[i + 1] if i + 1 < len(BATT) else FINE) - INIZI[i]
    fs = _n.setdefault(nome, sorted((cart / nome).glob('*.jpg')))
    k = (f - round(INIZI[i] * FPS)) // 2
    if '--fogli' in sys.argv and len(fs) < 8:
        k = int(u / dur * len(fs))
    im = Image.open(fs[min(k, len(fs) - 1)]).convert('RGB')
    z0, z1, cx, cy = MOTO[nome]
    q = min(1, u / dur)
    z = (z0 + (z1 - z0) * (.6 * q + .4 * q * q * (3 - 2 * q))) * (1 + (.05 * m.exp(-u * 13) if i else 0))
    scossa = 0
    for c, g in ((CROLLO, 26), (SPLAT, 18)):
        if 0 <= t - c < .5:
            scossa += g * m.exp(-(t - c) * 9)
            z *= 1 + .05 * m.exp(-(t - c) * 9)
    if nome == 'no':
        scossa += 7
    z *= 1 + scossa / 700
    w, h = im.width / z, im.height / z
    x0 = min(max(cx * im.width - w / 2 + scossa * .5 * m.sin(t * 71), 0), im.width - w)
    y0 = min(max(cy * im.height - h / 2 + scossa * .5 * m.sin(t * 89), 0), im.height - h)
    im = im.resize((W, H), Image.LANCZOS, box=(x0, y0, x0 + w, y0 + h)).filter(ImageFilter.UnsharpMask(2.2, 70, 2))
    a = np.clip(np.asarray(im).astype(np.float32) / 255, 0, 1) ** .88 * 1.03
    g = a.mean(2, keepdims=True)
    im = Image.fromarray((np.clip((g + (a - g) * 1.1) * VIGN, 0, 1) * 255).astype(np.uint8))
    if t < 3.0:
        incolla(im, cartello([('YOUR FRIENDS', BIANCO), ('HAVE ONE JOB', GIALLO)], 104, False), W / 2, 330, 1 + .4 * m.exp(-t * 16) if t > .04 else 1)
    for a_, b_, w_, chi in PAROLE:
        if a_ <= t < b_:
            incolla(im, cartello([(w_, COL[chi])], 128 if nome != 'no' else 190, False), W / 2, 1340, 1 + .26 * m.exp(-(t - a_) * 22))
            incolla(im, cartello([(chi, BIANCO)], 44, False), W / 2, 1232, 1)
    if t > CROLLO and nome == 'scivola':
        incolla(im, cartello([('BONK!', ROSSO)], 210, False), W / 2, 420, 1 + .7 * m.exp(-(t - CROLLO) * 15), -8)
    if nome == 'no' and dur - u < .14:
        im = Image.new('RGB', (W, H), (255, 246, 226))       # lo schianto non si vede: si sente
        incolla(im, cartello([('CRASH!', ROSSO)], 220, False), W / 2, 900, 1, -6)
    if nome == 'fine':
        if .14 < u < .85:
            incolla(im, cartello([('SPLAT!', GIALLO)], 210, False), W / 2, 400, 1 + .7 * m.exp(-(u - .14) * 15), 7)
        if u > .95:
            e = u - .95
            incolla(im, cartello([('HUSTLE', GIALLO)], 200, False), W / 2, 330, 1 + .8 * m.exp(-e * 13))
            incolla(im, cartello([('1-4 PLAYER CO-OP', BIANCO), ('COMING SOON TO PC', VERDE)], 74, False), W / 2, 530, 1 + .5 * m.exp(-e * 13))
    return im


def audio(path, musica=True):
    sp = importlib.util.spec_from_file_location('score', ROOT / 'Tools/Audio/score.py')
    z = importlib.util.module_from_spec(sp)
    arg, sys.argv = sys.argv, ['score.py', 'nessuno']  # altrimenti riscrive i suoni del gioco
    try:
        sp.loader.exec_module(z)
    finally:
        sys.argv = arg
    from scipy.signal import resample_poly
    n = int(SR * FINE)
    fxs, vox, mus, cache = np.zeros((2, n + SR * 8)), np.zeros(n + SR * 8), np.zeros((2, n + SR * 8)), {}
    rng = np.random.default_rng(2)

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
    if musica:                                  # pizzicato furtivo, poi corsa, poi silenzio in cella
        def pizz(q, d=.4):
            c = np.arange(int(SR * d)) / SR
            return sum(a * np.sin(2 * np.pi * hz(q) * p * c) * np.exp(-c * e) for a, p, e in ((1, 1, 10), (.5, 2, 15), (.25, 3, 22))) * np.minimum(1, c * 500)
        tic = z.highpass(rng.standard_normal(int(SR * .05)), 7000) * np.exp(-np.arange(int(SR * .05)) / SR * 90)
        k = np.arange(int(SR * .3)) / SR
        cassa = np.sin(2 * np.pi * (52 * k + 8 * (1 - np.exp(-k * 32)))) * np.exp(-k * 12)
        ALTO = (69, None, 72, None, 76, 75, 72, None, 69, None, 68, None, 69, None, None, None)
        for dal, al, passo in ((0, T_['polizia'], .25), (T_['corri'], T_['guida'], .17), (T_['no'], T_['cella'] - .14, .15)):
            j, t = 0, dal
            while t < al - .05:
                if j % 2 == 0:
                    put(mus, t, pizz((45, 52, 45, 51)[(j // 2) % 4]), .36)
                if ALTO[j % 16]:
                    put(mus, t, pizz(ALTO[j % 16]), .17, .2)
                put(mus, t, tic, .07 if j % 2 else .04, -.3)
                if passo < .2 and j % 2 == 0:
                    put(mus, t, cassa, .5)
                j, t = j + 1, t + passo
    k = np.arange(int(SR * 1.2)) / SR
    boom = np.sin(2 * np.pi * (42 * k + 7 * (1 - np.exp(-k * 22)))) * np.exp(-k * 4.5) + z.lowpass(rng.standard_normal(len(k)), 1200) * np.exp(-k * 18) * .5
    c = np.arange(int(SR * .42)) / SR
    fischio = np.sin(2 * np.pi * np.cumsum(500 + 1500 * (c / .42) ** 1.5) / SR) * np.minimum(1, c * 60) * np.minimum(1, (.42 - c) * 30)
    c = np.arange(int(SR * .35)) / SR
    plaf = z.lowpass(rng.standard_normal(len(c)), 2600) * np.exp(-c * 20) + .6 * np.sin(2 * np.pi * 120 * c) * np.exp(-c * 22)
    fx('urto', T_['perche'] + 1.15, .7), fx('striscio', T_['perche'] + .85, .4)
    fx('giro_sala', T_['soldi'], .4, dur=1.5), fx('slot', T_['soldi'], .35, dur=1.5), fx('cassa', T_['soldi'] + .3, .35)
    fx('livello', T_['banana'] + .1, .3), fx('soffio', T_['banana'] + 1.5, .7), put(fxs, T_['banana'] + 1.95, plaf, .25)
    fx('sirena', T_['polizia'], .30, dur=T_['entra'] - T_['polizia'])
    for j in range(8):
        fx(f'passo{j % 3}', T_['polizia'] + .2 + j * .26, .6)
    fx('porta', T_['entra'], .6), put(fxs, T_['scivola'] + .28, fischio, .22), put(fxs, CROLLO, boom, 1.3), fx('urto', CROLLO, 1.0), fx('giro_grilli', CROLLO + .35, .16, dur=2.6)
    fx('sirena', T_['corri'], .34, dur=T_['guida'] - T_['corri'])
    for j in range(11):
        fx(f'passo{j % 3}', T_['corri'] + j * .16, .7)
    fx('sirena', T_['no'], .22, dur=1.2)
    fx('urto', T_['cella'] - .16, 1.4), put(fxs, T_['cella'] - .16, boom, 1.3), fx('porta', T_['cella'] + .02, .5), fx('goccia' if (ROOT / 'Assets/Resources/Audio/goccia.wav').exists() else 'tocco', T_['cella'] + 1.2, .4)
    fx('tocco', T_['torta'] + .3, .6), put(fxs, SPLAT, plaf, 1.3), put(fxs, T_['fine'] + .95, boom, .8), fx('vittoria', T_['fine'] + .95, .3)
    for i, b in enumerate(BATT):
        if b.get('testo'):
            with wave.open(str(QUI / f'Voce/amici/{i:02d}.wav')) as f:
                y = np.frombuffer(f.readframes(f.getnframes()), '<i2') / 32768
            y = resample_poly(y, SR // 300, 24000 // 300)
            j = int(b['t'] * SR)
            vox[j:j + len(y)] += y
    L = int(.09 * SR)
    env = np.cumsum(np.concatenate([np.zeros(L), np.abs(vox)]))
    env = np.clip(np.roll((env[L:] - env[:-L]) / L, -L // 2) / .05, 0, 1)
    x = (vox + fxs * .5 * (1 - .62 * env) + mus * .5 * (1 - .6 * env))[:, :n]
    x[:, -int(.1 * SR):] *= np.linspace(1, 0, int(.1 * SR))
    x = np.where(np.abs(x) > .8, np.sign(x) * (.8 + .18 * np.tanh((np.abs(x) - .8) / .18)), x)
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
    ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-i', str(suoni), '-c:v', 'libx264', '-preset', 'fast', '-crf', '20', '-maxrate', '10M', '-bufsize', '20M', '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-vf', 'scale=out_color_matrix=bt709', '-af', 'loudnorm=I=-15:TP=-1.5:LRA=11', '-ar', '44100', '-c:a', 'aac', '-b:a', '256k', '-shortest', '-movflags', '+faststart', str(tmp)], stdin=subprocess.PIPE)
    with Pool(4) as p:
        for b in p.imap(pezzo, ((cart, f) for f in range(tot)), chunksize=4):
            ff.stdin.write(b)
    ff.stdin.close()
    if ff.wait():
        sys.exit('ffmpeg non riuscito')
    tmp.replace(out)
    suoni.unlink()
    print('durata', round(tot / FPS, 2), 'fotogrammi', tot)
