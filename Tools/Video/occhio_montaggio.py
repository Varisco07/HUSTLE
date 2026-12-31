"""Montaggio di "Keep your eyes on the die".  python occhio_montaggio.py cartella uscita.mp4 [--audio | --fogli t,t cartella]"""
import json
import montaggio as M
from montaggio import *
from occhio import MESCOLA
TO = json.loads((QUI / 'Voce/occhio/tempi.json').read_text())
BATT, FINE, M0, M1, SU = TO['battute'], TO['fine'], TO['mescola'], TO['ferma'], TO['alza']
VIA, SFIDA, DOVE, ECCO, MA = (b['t'] for b in BATT)
_y, _x = np.mgrid[0:H, 0:W]
VIGN = (1 - .26 * np.clip(((_x / W - .5) ** 2 * 1.6 + (_y / H - .5) ** 2 * 1.9) * 1.5, 0, 1))[..., None].astype(np.float32)
CIANO = (88, 224, 255)
POSTI = (240, 540, 832)         # le tre postazioni a schermo


def quadro(cart, f):
    t = f / FPS
    im = Image.open(cart / f'{f:04d}.jpg').convert('RGB') if '--fogli' not in sys.argv else Image.open(min(cart.glob('*.jpg'), key=lambda p: abs(int(p.stem) - f))).convert('RGB')
    z = 1 + (.05 * m.exp(-(t - SU) * 9) if t > SU else 0) + (.06 * m.exp(-(t - MA) * 7) if t > MA else 0)
    w, h = im.width / z, im.height / z
    im = im.resize((W, H), Image.LANCZOS, box=((im.width - w) / 2, (im.height - h) * .6, (im.width + w) / 2, (im.height - h) * .6 + h)).filter(ImageFilter.UnsharpMask(2.2, 70, 2))
    a = np.clip(np.asarray(im).astype(np.float32) / 255, 0, 1) ** .9 * 1.03
    g = a.mean(2, keepdims=True)
    im = Image.fromarray((np.clip((g + (a - g) * 1.1) * VIGN, 0, 1) * 255).astype(np.uint8))

    def scritta(righe, corpo, y, da, a_=99, x=W / 2, rot=0):
        if da <= t < a_:
            incolla(im, cartello(righe, corpo, False), x, y, 1 + .45 * m.exp(-(t - da) * 15), rot)
    scritta([('FOLLOW THE DICE', GIALLO)], 102, 300, 0, M0 + .35)
    scritta([("DON'T BLINK", ROSSO)], 118, 300, SFIDA, SFIDA + 1.1, rot=-3)
    for i in range(3):
        if DOVE + .1 + i * .12 <= t < SU + .05:
            scritta([(str(i + 1), GIALLO)], 150, 1190, DOVE + .1 + i * .12, x=POSTI[i])
    scritta([('WHICH CUP?', BIANCO)], 118, 300, DOVE, SU)
    scritta([('NUMBER 1', VERDE)], 128, 300, SU + .1, MA)
    scritta([('5 THINGS', GIALLO), ('CHANGED', GIALLO)], 138, 330, MA + .75)
    scritta([('DID YOU NOTICE?', BIANCO)], 88, 330, MA, MA + .75)
    scritta([('HOW MANY DID YOU SEE?', BIANCO)], 62, 520, MA + 1.5)
    scritta([('HUSTLE  |  SOON ON PC', BIANCO)], 46, 1560, MA + 1.5)
    return im


def audio(path):
    sp = importlib.util.spec_from_file_location('score', ROOT / 'Tools/Audio/score.py')
    z = importlib.util.module_from_spec(sp)
    arg, sys.argv = sys.argv, ['score.py', 'nessuno']  # altrimenti riscrive i suoni del gioco
    try:
        sp.loader.exec_module(z)
    finally:
        sys.argv = arg
    from scipy.signal import resample_poly
    n = int(SR * FINE)
    fxs, vox, cache = np.zeros((2, n + SR * 6)), np.zeros(n + SR * 6), {}
    rng = np.random.default_rng(2)

    def put(t, y, g=1., pan=0.):
        y = np.array([y, y]) if y.ndim == 1 else y
        i = int(max(0, t) * SR)
        k = min(y.shape[1], fxs.shape[1] - i)
        fxs[0, i:i + k] += y[0, :k] * g * min(1, 1 - pan)
        fxs[1, i:i + k] += y[1, :k] * g * min(1, 1 + pan)

    def fx(nome, t, g=.5, pan=0., rate=1.):
        y = cache.setdefault(nome, suono(nome))
        if rate != 1:
            i = np.arange(0, y.shape[1] - 1, rate)
            y = np.array([np.interp(i, np.arange(y.shape[1]), c) for c in y])
        put(t, y, g, pan)
    k = np.arange(int(SR * 1.2)) / SR
    boom = np.sin(2 * np.pi * (42 * k + 7 * (1 - np.exp(-k * 22)))) * np.exp(-k * 4.5) + z.lowpass(rng.standard_normal(len(k)), 1200) * np.exp(-k * 18) * .5
    fx('bicchiere', M0 - .10, .35)
    t = M0
    for j, d in enumerate(MESCOLA):                            # ogni scambio: uno striscio che sale di tono
        fx('striscio', t, .75, (-1) ** j * .3, 1.1 + j * .05)
        t += d
    q = M0
    while q < SU:                                              # orologio che accelera e poi si ferma sulla risposta
        L = np.arange(int(SR * .05)) / SR
        put(q, np.sin(2 * np.pi * 1900 * L) * np.exp(-L * 130), .20)
        q += .32 if q < M1 else .24
    fx('bicchiere', M1, .6), fx('bicchiere', SU, .8, 0, .9), fx('vittoria', SU + .1, .30), put(MA, boom, .6), put(MA + .75, boom, .9), fx('livello', MA + 1.5, .3)
    for i, b in enumerate(BATT):
        with wave.open(str(QUI / f'Voce/occhio/{i:02d}.wav')) as f:
            y = np.frombuffer(f.readframes(f.getnframes()), '<i2') / 32768
        y = resample_poly(y, SR // 300, 24000 // 300)
        j = int(b['t'] * SR)
        vox[j:j + len(y)] += y
    L = int(.09 * SR)
    env = np.cumsum(np.concatenate([np.zeros(L), np.abs(vox)]))
    env = np.roll((env[L:] - env[:-L]) / L, -L // 2)
    x = (vox + fxs * .5 * (1 - .6 * np.clip(env / .05, 0, 1)))[:, :n]
    x[:, -int(.12 * SR):] *= np.linspace(1, 0, int(.12 * SR))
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
    audio(suoni)
    if '--audio' in sys.argv:
        sys.exit()
    from multiprocessing import Pool
    tot = int(FINE * FPS)
    tmp = out.with_name('_' + out.name)
    ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-i', str(suoni), '-c:v', 'libx264', '-preset', 'medium', '-crf', '19', '-maxrate', '14M', '-bufsize', '24M', '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-vf', 'scale=out_color_matrix=bt709', '-af', 'loudnorm=I=-15:TP=-1.5:LRA=11', '-ar', '44100', '-c:a', 'aac', '-b:a', '256k', '-shortest', '-movflags', '+faststart', str(tmp)], stdin=subprocess.PIPE)
    with Pool(4) as p:
        for b in p.imap(pezzo, ((cart, f) for f in range(tot)), chunksize=4):
            ff.stdin.write(b)
    ff.stdin.close()
    if ff.wait():
        sys.exit('ffmpeg non riuscito')
    tmp.replace(out)
    suoni.unlink()
    print('durata', round(tot / FPS, 2), 'fotogrammi', tot)
