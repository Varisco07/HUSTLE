"""Montaggio di "My uncle's notes". Voce in primo piano, effetti che si abbassano quando parla, niente musica.

python zio_montaggio.py cartella uscita.mp4 [--audio | --fogli t,t cartella]
"""
import json
import montaggio as M
from montaggio import *
TEMPI = json.loads((QUI / 'Voce/zio/tempi.json').read_text())
BATT, FINE = TEMPI['battute'], TEMPI['fine']
INIZI = [0] + [b['t'] - .05 for b in BATT[1:]]
PIOGGIA = {'sparito', 'biglietto', 'nota1', 'ultimo', 'nota3'}
ROSA, AZZURRO, PISTACCHIO = (255, 150, 185), (88, 224, 255), (178, 235, 110)
FORTI = dict(uncle=ROSA, city=GIALLO, one=ROSSO, night=ROSSO, disappeared=ROSSO, disappear=ROSSO, cave=GIALLO, debt=ROSSO, note=GIALLO, me=ROSA, looked=GIALLO, cup=ROSSO, game=GIALLO, casino=GIALLO, laundromat=AZZURRO, inspector=AZZURRO, every=GIALLO, noise=ROSSO, dryer=AZZURRO, docks=AZZURRO,
             never=ROSSO, home=GIALLO, everyone=GIALLO, nobody=ROSSO, last=ROSSO, royal=ROSA, lose=ROSSO, paid=VERDE, time=GIALLO, ice=ROSA, cream=ROSA, pistachio=PISTACCHIO, favorite=PISTACCHIO, that=ROSSO, there=ROSSO, whole=GIALLO, hustle=GIALLO, pc=VERDE, times=GIALLO, see=ROSSO)
# scena, ritardo, testo, colore, altezza, corpo
GRANDI = [('perso', .95, 'ALL IN', ROSSO, 330, 170), ('grotta', 1.15, '-$29,380', ROSSO, 330, 150), ('rumore', .75, 'JUST LAUNDRY', AZZURRO, 300, 104), ('chiedi', 1.0, '???', GIALLO, 300, 190), ('dubbio', .85, 'WAIT...', ROSSO, 300, 170)]


def _parole():
    out = [[a, b, w.strip('.,'), FORTI.get(w.strip('.,!?').lower(), BIANCO)] for q in BATT for w, a, b in q['parole']]
    for a, b in zip(out, out[1:]):
        a[1] = min(b[0], a[1] + .35)          # la parola resta fino alla prossima, o poco oltre nelle pause
    out[-1][1] += .6
    return out


PAROLE = _parole()
_r = np.random.default_rng(5)
GOCCE = [(_r.uniform(-100, W + 200), _r.uniform(0, H), _r.uniform(.6, 1.5), _r.uniform(36, 95)) for _ in range(120)]
_y, _x = np.mgrid[0:H, 0:W]
VIGN = (1 - .30 * np.clip(((_x / W - .5) ** 2 * 1.6 + (_y / H - .5) ** 2 * 1.9) * 1.5, 0, 1))[..., None].astype(np.float32)
_n = {}


def quadro(cart, f):
    t = f / FPS
    i = max(j for j in range(len(BATT)) if round(INIZI[j] * FPS) <= f)
    nome, u = BATT[i]['scena'], t - INIZI[i]
    fs = _n.setdefault(nome, sorted((cart / nome).glob('*.jpg')))
    k = f - round(INIZI[i] * FPS)
    if '--fogli' in sys.argv and len(fs) < 10:      # prove con pochi fotogrammi
        k = int(k * len(fs) / 60)
    im = Image.open(fs[min(k, len(fs) - 1)]).convert('RGB')
    z = 1 + (.07 * m.exp(-u * 13) if i else 0)
    w, h = im.width / z, im.height / z
    im = im.resize((W, H), Image.LANCZOS, box=((im.width - w) / 2, (im.height - h) / 2, (im.width + w) / 2, (im.height + h) / 2)).filter(ImageFilter.UnsharpMask(2.2, 70, 2))
    a = np.clip(np.asarray(im).astype(np.float32) / 255, 0, 1) ** .86 * 1.04
    luci = np.clip((a - .74) * 2.4, 0, 1)
    al = np.asarray(Image.fromarray((luci * 255).astype(np.uint8)).resize((180, 320)).filter(ImageFilter.GaussianBlur(5)).resize((W, H), Image.BICUBIC)).astype(np.float32) / 255
    a = 1 - (1 - np.clip(a, 0, 1)) * (1 - al * np.float32((.32, .24, .18)))
    g = a.mean(2, keepdims=True)
    a = (g + (a - g) * 1.1) * VIGN
    im = Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8))
    if nome in PIOGGIA:
        lay = Image.new('L', (W, H), 0)
        d = ImageDraw.Draw(lay)
        for x, y, v, l in GOCCE:
            yy = (y + t * 2100 * v) % (H + 200) - 100
            xx = x - yy * .10
            d.line((xx, yy, xx - l * .10, yy + l), fill=int(52 + 36 * v), width=2 if v < 1.1 else 3)
        im.paste(Image.new('RGB', (W, H), (190, 205, 240)), (0, 0), lay.filter(ImageFilter.GaussianBlur(.8)))
    for sc, rit, testo, col, y, corpo in GRANDI:
        if sc == nome and u >= rit:
            e = u - rit
            incolla(im, cartello([(testo, col)], corpo, False), W / 2 + 12 * m.sin(e * 80) * m.exp(-e * 5), y, 1 + .7 * m.exp(-e * 16), -4)
    if nome == 'fine':
        incolla(im, cartello([('HUSTLE', GIALLO)], 190, False), W / 2, 300, 1 + .8 * m.exp(-u * 13))
        if u > .72:
            incolla(im, cartello([('COMING SOON TO PC', VERDE)], 80, False), W / 2, 450, 1 + .5 * m.exp(-(u - .72) * 14))
    # sui biglietti le parole stanno piu' in basso, per lasciar leggere la scrittura
    alt = 1480 if nome.startswith('nota') else 1330
    for a_, b_, w_, c in PAROLE:
        if a_ <= t < b_:
            incolla(im, cartello([(w_, c)], 122, False), W / 2, alt, 1 + .26 * m.exp(-(t - a_) * 22))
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
    fxs, vox, cache = np.zeros((2, n + SR * 8)), np.zeros(n + SR * 8), {}
    rng = np.random.default_rng(2)

    def put(t, y, g=1., pan=0.):
        y = np.array([y, y]) if y.ndim == 1 else y
        i = int(max(0, t) * SR)
        k = min(y.shape[1], fxs.shape[1] - i)
        fxs[0, i:i + k] += y[0, :k] * g * min(1, 1 - pan)
        fxs[1, i:i + k] += y[1, :k] * g * min(1, 1 + pan)

    def fx(nome, t, g=.5, pan=0., dur=None, rate=1.):
        if nome not in cache:
            cache[nome] = suono(nome)
        y = cache[nome]
        if rate != 1:
            i = np.arange(0, y.shape[1] - 1, rate)
            y = np.array([np.interp(i, np.arange(y.shape[1]), c) for c in y])
        if dur:
            y = y[:, :int(dur * SR)].copy()
            r = min(int(.12 * SR), y.shape[1] // 3)
            y[:, :r] *= np.linspace(0, 1, r)
            y[:, -r:] *= np.linspace(1, 0, r)
        put(t, y, g, pan)

    def carillon(t, dur, g):
        """La canzoncina del furgone: un indizio, piano, ogni volta che lui e' in scena."""
        for j, (nota, quando) in enumerate(((76, 0), (79, .16), (84, .32), (83, .56), (79, .72), (81, .88), (77, 1.12), (74, 1.28), (76, 1.44), (72, 1.68))):
            if quando < dur:
                k = np.arange(int(SR * .7)) / SR
                hz = 440 * 2 ** ((nota - 69) / 12)
                y = sum(a * np.sin(2 * np.pi * hz * p * k) * np.exp(-k * d) for a, p, d in ((1, 1, 6), (.45, 3.01, 11), (.18, 6.2, 20)))
                put(t + quando, y * np.minimum(1, k * 400), g, .25 * (-1) ** j)
    T_ = {b['scena']: INIZI[i] for i, b in enumerate(BATT)}
    D = {b['scena']: (INIZI[i + 1] if i + 1 < len(BATT) else FINE) - INIZI[i] for i, b in enumerate(BATT)}
    k = np.arange(int(SR * 1.2)) / SR
    boom = np.sin(2 * np.pi * (40 * k + 7 * (1 - np.exp(-k * 22)))) * np.exp(-k * 4.5) + z.lowpass(rng.standard_normal(len(k)), 1200) * np.exp(-k * 18) * .5
    piog = z.band(rng.standard_normal(SR * 6), 900, 6000) * .022
    for s in PIOGGIA:
        L = int(D[s] * SR)
        y = piog[:L].copy()
        r = min(3000, L // 3)
        y[:r] *= np.linspace(0, 1, r)
        y[-r:] *= np.linspace(1, 0, r)
        put(T_[s], y)
    for a in INIZI[1:]:
        L = int(SR * .15)
        put(a - .11, z.highpass(rng.standard_normal(L), 2500) * np.linspace(0, 1, L) ** 2, .05)
    fx('moneta', .02, .3), fx('delusione', T_['perso'] + .95, .35), put(T_['perso'] + .78, boom, .5)
    for j in range(3):
        fx(f'passo{j % 3}', T_['sparito'] + .05 + j * .24, .9)
    put(T_['sparito'] + .62, boom, .6)
    for j in range(3):
        fx(f'passo{j % 3}', T_['grotta'] + .2 + j * .45, 1.1, rate=.72)
    fx('cassa', T_['grotta'] + 1.15, .35), fx('livello', T_['biglietto'] + .9, .28), fx('carta', T_['nota1'] + .02, .9)
    fx('carta', T_['cerca'] + .3, .8), fx('missione', T_['cerca'] + .55, .22)
    for j in range(5):
        fx('striscio', T_['coppe'] + .05 + j * .36, .55, (-1) ** j * .3, rate=1.25)
    fx('giro_sala', T_['retro'], .28, dur=D['retro']), fx('slot', T_['retro'] + .3, .28), fx('esulta', T_['retro'] + 1.2, .2)
    for j in range(6):
        put(T_['bruni'] + j * .33, boom[:int(SR * .3)], .10), put(T_['rumore'] + j * .27, boom[:int(SR * .3)], .38)
    for j in range(4):
        fx('moneta', T_['rumore'] + .55 + j * .22, .26, (-1) ** j * .3)
    fx('carta', T_['molo'] + 1.3, .6), fx('carta', T_['nota2'], .9), fx('tocco', T_['chiedi'] + 1.0, .8)
    fx('carta', T_['ultimo'] + 1.3, .6), fx('carta', T_['nota3'], .9), put(T_['nota3'] + 1.5, boom, .35)
    carillon(T_['coppe'] + .1, 1.6, .035), carillon(T_['molo'] + .1, 1.7, .045), carillon(T_['chiedi'] + .1, 1.7, .035)
    carillon(T_['gelato'], 1.8, .10), carillon(T_['cono'] + .1, 1.8, .07)
    fx('livello', T_['cono'] + .75, .22), put(T_['dubbio'] + .85, boom, .7), put(T_['zio'] + .1, boom, .5)
    carillon(T_['zio'] + .05, 1.3, .08), carillon(T_['fine'] + .1, 1.8, .07), fx('vittoria', T_['fine'], .22)
    for i, b in enumerate(BATT):
        with wave.open(str(QUI / f'Voce/zio/{i:02d}.wav')) as f:
            y = np.frombuffer(f.readframes(f.getnframes()), '<i2') / 32768
        y = resample_poly(y, SR // 300, 24000 // 300)
        j = int(b['t'] * SR)
        vox[j:j + len(y)] += y
    L = int(.09 * SR)
    env = np.cumsum(np.concatenate([np.zeros(L), np.abs(vox)]))
    env = np.roll((env[L:] - env[:-L]) / L, -L // 2)
    giu = 1 - .62 * np.clip(env / .05, 0, 1)                    # gli effetti si fanno da parte
    x = (vox + fxs * .5 * giu)[:, :n]
    x[:, -int(.3 * SR):] *= np.linspace(1, 0, int(.3 * SR))
    x = np.where(np.abs(x) > .8, np.sign(x) * (.8 + .18 * np.tanh((np.abs(x) - .8) / .18)), x)
    with wave.open(str(path), 'wb') as f:
        f.setnchannels(2), f.setsampwidth(2), f.setframerate(SR)
        f.writeframes((x.T * 32767).astype('<i2').tobytes())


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
    tot = round(FINE * FPS)
    tmp = out.with_name('_' + out.name)
    ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-i', str(suoni), '-c:v', 'libx264', '-preset', 'fast', '-crf', '20', '-maxrate', '14M', '-bufsize', '24M', '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-vf', 'scale=out_color_matrix=bt709', '-af', 'loudnorm=I=-15:TP=-1.5:LRA=11', '-ar', '44100', '-c:a', 'aac', '-b:a', '256k', '-shortest', '-movflags', '+faststart', str(tmp)], stdin=subprocess.PIPE)
    with Pool(4) as p:
        for b in p.imap(pezzo, ((cart, f) for f in range(tot)), chunksize=4):
            ff.stdin.write(b)
    ff.stdin.close()
    if ff.wait():
        sys.exit('ffmpeg non riuscito')
    tmp.replace(out)         # il file finale esiste solo se e' completo
    suoni.unlink()
    print('durata', round(FINE, 2), 'fotogrammi', tot)
