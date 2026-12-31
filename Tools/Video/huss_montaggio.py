"""Montaggio di "In this town... HUSS!": voci, HUSS a tempo, base originale a 125 bpm.

python huss_montaggio.py cartella uscita.mp4 [--senza-musica] [--audio | --fogli t,t cartella]
"""
import json
import montaggio as M
from montaggio import *
TH = json.loads((QUI / 'Voce/huss/tempi.json').read_text())
BATT, FINE, BT = TH['battute'], TH['fine'], .48
INIZI = [0] + [b['t'] - (.0 if b.get('colpi') else .05) for b in BATT[1:]]
CIANO, ORO = (88, 224, 255), GIALLO
MOTO = dict(tutti=(1.0, 1.14, .5, .5), io=(1.0, 1.2, .5, .45), huss1=(1.0, 1.1, .5, .5), roul=(1.0, 1.1, .5, .45), dadi=(1.1, 1.0, .5, .45), bruni=(1.0, 1.22, .5, .42), zia=(1.0, 1.12, .5, .5), nome=(1.0, 1.12, .5, .45), huss2=(1.0, 1.16, .5, .5), barone=(1.0, 1.08, .5, .5), box=(1.0, 1.1, .5, .5),
            risate=(1.0, 1.12, .5, .45), huss3=(1.0, 1.14, .5, .5), perso=(1.0, 1.06, .5, .5), zitti=(1.0, 1.22, .5, .55), come=(1.0, 1.12, .5, .4), segreto=(1.0, 1.18, .5, .42), vuoto=(1.0, 1.1, .5, .5), strada=(1.18, 1.0, .5, .5), huss4=(1.0, 1.0, .5, .5), fine=(1.0, 1.1, .5, .5), fine2=(1.0, 1.24, .5, .5))
FORTI = dict(town=ORO, everybody=ORO, gambling=ROSSO, me=ROSSO, roulette=ROSSO, laundromat=CIANO, dice=ROSSO, boxing=CIANO, inspector=CIANO, slots=ROSSO, aunt=ORO, tooth=ORO, blackjack=ROSSO, baron=ROSSO, million=VERDE, dollars=VERDE, cardboard=ORO, box=ORO, laughed=ROSSO, money=VERDE, hat=ORO, casino=ROSSO, silent=CIANO, good=ORO, hustling=ORO, hustles=ORO, empty=CIANO)


def _parole():
    out = [[a, b, w.strip('.,'), FORTI.get(w.strip('.,!?').lower(), BIANCO)] for q in BATT for w, a, b in q['parole']]
    for a, b in zip(out, out[1:]):
        a[1] = min(b[0], a[1] + .3)
    return out


PAROLE = _parole()
COLPI = [(t, i, b['scena']) for b in BATT if b.get('colpi') for i, t in enumerate(b['colpi'])]
_y, _x = np.mgrid[0:H, 0:W]
VIGN = (1 - .28 * np.clip(((_x / W - .5) ** 2 * 1.6 + (_y / H - .5) ** 2 * 1.9) * 1.5, 0, 1))[..., None].astype(np.float32)
_n = {}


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
    z = (z0 + (z1 - z0) * (.6 * q + .4 * q * q * (3 - 2 * q))) * (1 + (.06 * m.exp(-u * 13) if i else 0))
    colpo = max([m.exp(-(t - c) * 11) for c, _, _ in COLPI if 0 <= t - c < .4] or [0])
    z *= 1 + .05 * colpo                                      # ogni HUSS da' un colpo alla camera
    w, h = im.width / z, im.height / z
    x0, y0 = min(max(cx * im.width - w / 2, 0), im.width - w), min(max(cy * im.height - h / 2, 0), im.height - h)
    im = im.resize((W, H), Image.LANCZOS, box=(x0, y0, x0 + w, y0 + h)).filter(ImageFilter.UnsharpMask(2.2, 70, 2))
    a = np.clip(np.asarray(im).astype(np.float32) / 255, 0, 1) ** .86 * 1.04
    luci = np.clip((a - .74) * 2.4, 0, 1)
    al = np.asarray(Image.fromarray((luci * 255).astype(np.uint8)).resize((180, 320)).filter(ImageFilter.GaussianBlur(5)).resize((W, H), Image.BICUBIC)).astype(np.float32) / 255
    a = 1 - (1 - np.clip(a, 0, 1)) * (1 - al * np.float32((.32, .24, .18)))
    g = a.mean(2, keepdims=True)
    im = Image.fromarray((np.clip((g + (a - g) * 1.1) * VIGN, 0, 1) * 255).astype(np.uint8))
    for c, j, s in COLPI:
        if c <= t < c + .40:
            e = t - c
            lato = (-1) ** j
            incolla(im, cartello([('HUSS!', (BIANCO, ORO)[j % 2])], 190 + 8 * j, False), W / 2 + lato * 120, 360 + 60 * (j % 2), 1 + .55 * m.exp(-e * 18), -lato * 6)
    for a_, b_, w_, col in PAROLE:
        if a_ <= t < b_:
            incolla(im, cartello([(w_, col)], 122, False), W / 2, 1330, 1 + .26 * m.exp(-(t - a_) * 22))
    if nome == 'fine2' and u > .85:
        e = u - .85
        incolla(im, cartello([('HUSTLE', ORO)], 200, False), W / 2, 330, 1 + .8 * m.exp(-e * 13))
        incolla(im, cartello([('COMING SOON TO PC', VERDE)], 78, False), W / 2, 480, 1 + .5 * m.exp(-e * 13))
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

    def voce(nome):
        with wave.open(str(QUI / 'Voce/huss' / nome)) as f:
            y = np.frombuffer(f.readframes(f.getnframes()), '<i2') / 32768
        return resample_poly(y, SR // 300, 24000 // 300)
    T_ = {b['scena']: INIZI[i] for i, b in enumerate(BATT)}
    # --- base originale: re minore, basso saltellante, pizzicato, battito di mani
    hz = lambda q: 440 * 2 ** ((q - 69) / 12)
    zitto, ritorno = T_['zitti'], BT * np.ceil(T_['vuoto'] / BT)
    if musica:
        k = np.arange(int(SR * .5)) / SR
        cassa = np.sin(2 * np.pi * (48 * k + 9 * (1 - np.exp(-k * 30)))) * np.exp(-k * 9)
        mani = z.band(rng.standard_normal(len(k)), 900, 5000) * (np.exp(-k * 32) + .6 * np.exp(-np.abs(k - .012) * 220))
        piatto = z.highpass(rng.standard_normal(int(SR * .06)), 7500) * np.exp(-np.arange(int(SR * .06)) / SR * 85)

        def basso(q, d):
            c = np.arange(int(SR * d)) / SR
            return np.tanh(1.7 * (np.sin(2 * np.pi * hz(q) * c) + .35 * np.sin(4 * np.pi * hz(q) * c))) * np.minimum(1, c * 200) * np.exp(-c * 5) * np.minimum(1, (d - c) * 80)

        def pizzico(q):
            c = np.arange(int(SR * .45)) / SR
            return sum(a * np.sin(2 * np.pi * hz(q) * p * c) * np.exp(-c * d) for a, p, d in ((1, 1, 9), (.5, 2, 14), (.22, 3, 20), (.1, 5, 30))) * np.minimum(1, c * 500)
        GIRO = (38, 38, 34, 33)                       # re, re, si bemolle, la
        FRASE = ((0, 62), (.75, 65), (1.5, 69), (2, 68), (2.5, 65), (3.25, 62))
        for b in range(int(FINE / BT)):
            t = b * BT
            if zitto - .02 <= t < ritorno - .02:
                continue
            forte = any(T_[s] - .02 <= t < T_[s] + next(q['d'] for q in BATT if q['scena'] == s) for s in ('huss1', 'huss2', 'huss3', 'huss4'))
            fond = GIRO[(b // 4) % 4]
            put(mus, t, cassa, .75 if forte or b % 2 == 0 else .0)
            if b % 2:
                put(mus, t, mani, .34)
            for h in range(4 if forte else 2):
                put(mus, t + h * BT / (4 if forte else 2), piatto, .10 if h % 2 else .06, .3)
            put(mus, t, basso(fond, .30), .42), put(mus, t + BT * .75, basso(fond + (12 if b % 4 == 3 else 0), .14), .34)
            for q, nota in FRASE:
                if int(q) == b % 4:
                    put(mus, b * BT + (q - int(q)) * BT, pizzico(nota + (GIRO[(b // 4) % 4] - 38 if (b // 4) % 4 > 1 else 0) + (12 if forte else 0)), .15, .25 * (-1) ** int(q * 4))
    # --- effetti
    k = np.arange(int(SR * 1.2)) / SR
    boom = np.sin(2 * np.pi * (42 * k + 7 * (1 - np.exp(-k * 22)))) * np.exp(-k * 4.5) + z.lowpass(rng.standard_normal(len(k)), 1200) * np.exp(-k * 18) * .5
    fx('esulta', 0, .30, dur=1.9), fx('giro_sala', T_['roul'], .3, dur=1.5), fx('roulette', T_['roul'] + .1, .3, dur=1.4), fx('esulta', T_['dadi'], .25, dur=1.5)
    fx('slot', T_['bruni'] + .1, .4, dur=1.5), fx('tocco', T_['bruni'] + .78, .9), fx('urto', T_['zia'] + .62, .5), fx('cassa', T_['barone'] + 1.6, .4)
    fx('urto', T_['box'] + .45, .8), fx('esulta', T_['risate'], .45, dur=1.3)
    p = next(b for b in BATT if b['scena'] == 'perso')['parole']
    for ch, su in (('money', 'cassa'), ('hat', 'livello'), ('casino', 'vittoria')):
        fx(su, next(a for q, a, _ in p if q.lower().startswith(ch)), .35)
    put(fxs, zitto + .02, boom, .5), fx('giro_grilli', zitto + .2, .14, dur=1.5), fx('moneta', T_['vuoto'] + .3, .5), put(fxs, T_['fine2'] + .85, boom, .8), fx('vittoria', T_['fine2'] + .85, .28)
    for c, j, s in COLPI:
        fx('striscio', c, .35, (-1) ** j * .3, rate=1.3), fx('striscio', c + BT / 2, .28, (-1) ** j * -.3, rate=1.45)
        chi = [(0, .85, 0)] if s != 'huss4' else [(q, .52, (-.4, .4, -.2, .3)[q]) for q in range(4)]
        for q, g, pa in chi:                                  # alla fine lo grida tutta la citta'
            put(fxs, c + (.012 * q), voce(f'h{q}.wav'), g * 1.5, pa)
    for i, b in enumerate(BATT):
        if not b.get('colpi'):
            y = voce(f'{i:02d}.wav')
            j = int(b['t'] * SR)
            vox[j:j + len(y)] += y
    L = int(.09 * SR)
    env = np.cumsum(np.concatenate([np.zeros(L), np.abs(vox)]))
    env = np.clip(np.roll((env[L:] - env[:-L]) / L, -L // 2) / .05, 0, 1)
    x = (vox + fxs * .5 * (1 - .6 * env) + mus * .42 * (1 - .62 * env))[:, :n]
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
    ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-i', str(suoni), '-c:v', 'libx264', '-preset', 'fast', '-crf', '21', '-maxrate', '10M', '-bufsize', '20M', '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-vf', 'scale=out_color_matrix=bt709', '-af', 'loudnorm=I=-15:TP=-1.5:LRA=11', '-ar', '44100', '-c:a', 'aac', '-b:a', '256k', '-shortest', '-movflags', '+faststart', str(tmp)], stdin=subprocess.PIPE)
    with Pool(4) as p:
        for b in p.imap(pezzo, ((cart, f) for f in range(tot)), chunksize=4):
            ff.stdin.write(b)
    ff.stdin.close()
    if ff.wait():
        sys.exit('ffmpeg non riuscito')
    tmp.replace(out)
    suoni.unlink()
    print('durata', round(tot / FPS, 2), 'fotogrammi', tot)
