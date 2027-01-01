"""Montaggio del giro: colore, nomi dei luoghi, tema musicale del gioco e vento.

python giro_montaggio.py cartella uscita.mp4 [--senza-musica] [--fogli t,t cartella]
"""
from montaggio import *
from giro import DUR, NOMI, V, rotta
SFONDO_MUSICA, INIZIO = 'musica_tema', 0.0
_y, _x = np.mgrid[0:H, 0:W]
VIGN = (1 - .26 * np.clip(((_x / W - .5) ** 2 * 1.5 + (_y / H - .5) ** 2 * 1.9) * 1.5, 0, 1))[..., None].astype(np.float32)


def quadro(cart, f):
    t = f / FPS
    p = cart / f'{f:04d}.jpg'
    if '--fogli' in sys.argv and not p.exists():
        p = min(cart.glob('*.jpg'), key=lambda q: abs(int(q.stem) - f))
    im = Image.open(p).convert('RGB').resize((W, H), Image.LANCZOS).filter(ImageFilter.UnsharpMask(2.2, 80, 2))
    a = np.clip(np.asarray(im).astype(np.float32) / 255, 0, 1) ** .86 * 1.05
    luci = np.clip((a - .78) * 2.2, 0, 1)
    al = np.asarray(Image.fromarray((luci * 255).astype(np.uint8)).resize((180, 320)).filter(ImageFilter.GaussianBlur(5)).resize((W, H), Image.BICUBIC)).astype(np.float32) / 255
    a = 1 - (1 - np.clip(a, 0, 1)) * (1 - al * np.float32((.24, .17, .12)))
    g = a.mean(2, keepdims=True)
    a = ((g + (a - g) * 1.16 - .5) * 1.05 + .5) * VIGN
    im = Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8))
    if t < 2.6:
        incolla(im, cartello([('THE WHOLE MAP', GIALLO), ('IN 33 SECONDS', BIANCO)], 104, False), W / 2, 360, 1 + (.35 * m.exp(-t * 14) if t > .05 else 0))
    elif t < 39.6 * V:
        for da, a_, nome in NOMI[1:]:
            da, a_ = da * V, a_ * V
            if da <= t < a_:
                e = t - da
                incolla(im, cartello([(nome, BIANCO)], 84 if len(nome) < 15 else 72, False), W / 2, 1420, 1 + .3 * m.exp(-e * 16))
    if t > DUR - 3.0:
        e = t - (DUR - 3.0)
        incolla(im, cartello([('HUSTLE', GIALLO)], 230, False), W / 2, 330, 1 + .7 * m.exp(-e * 12), -3)
        if e > .4:
            incolla(im, cartello([('1-4 PLAYER CO-OP', BIANCO), ('COMING SOON TO PC', VERDE)], 76, False), W / 2, 550, 1 + .4 * m.exp(-(e - .4) * 13))
    return im


def audio(path, musica=True):
    from scipy.signal import butter, sosfilt
    n = int(SR * DUR)
    rng = np.random.default_rng(4)
    t = np.arange(n) / SR
    c = np.arange(0, DUR, .05)
    vel = np.array([m.dist(rotta(q), rotta(min(DUR, q + .05))) / .05 for q in c])
    v = np.interp(t, c, vel / max(vel))
    vento = np.stack([sosfilt(butter(2, (220, 1500), 'band', fs=SR, output='sos'), rng.standard_normal(n)) for _ in range(2)]) * v * .16
    acqua = np.stack([sosfilt(butter(2, (400, 5200), 'band', fs=SR, output='sos'), rng.standard_normal(n)) for _ in range(2)])
    acqua *= np.interp(t, [0, .8, 2.0, 2.6, 4.6, 5.4], [.35, .5, .42, .16, .10, 0])
    x = vento + acqua * .55
    dentro = np.interp(t, [18.0 * V, 18.5 * V, 20.3 * V, 20.9 * V], [0, 1, 1, 0])          # rimbombo in galleria
    k = np.zeros(int(.35 * SR))
    for i in range(1, 7):
        k[int(i * .051 * SR)] = .62 ** i
    from scipy.signal import fftconvolve
    x += np.stack([fftconvolve(x[j], k)[:n] for j in range(2)]) * dentro * 1.4

    def put(q, y, g):
        i = int(max(0, q) * SR)
        y = y[:, :n - i]
        x[:, i:i + y.shape[1]] += y * g
    for q in (5.5 * V, 18.3 * V, 20.6 * V, 27 * V):        # passaggi ravvicinati
        put(q - .2, suono('soffio'), .8)
    put(1.0, suono('giro_uccelli')[:, :SR * 9] * np.linspace(1, 0, SR * 9), .25)
    put(22.0 * V, suono('giro_folla')[:, :SR * 3] * np.minimum(1, np.minimum(np.linspace(0, 6, SR * 3), np.linspace(6, 0, SR * 3))), .35)
    put(DUR - 3.0, suono('vittoria'), .35)
    if musica:
        y = suono(SFONDO_MUSICA)[:, int(INIZIO * SR):][:, :n]
        y = y / np.sqrt((y ** 2).mean()) * .15
        x = x * .75 + y * np.interp(t[:y.shape[1]], [0, .15, DUR - 1.2, DUR], [0, 1, 1, 0]) * (1 - .45 * dentro)
    x[:, -int(.1 * SR):] *= np.linspace(1, 0, int(.1 * SR))
    x = np.tanh(x * 1.1)
    with wave.open(str(path), 'wb') as f:
        f.setnchannels(2), f.setsampwidth(2), f.setframerate(SR), f.writeframes((x.T * 32767 * .95).astype('<i2').tobytes())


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
    tot = round(DUR * FPS)
    tmp = out.with_name('_' + out.name)
    ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-i', str(suoni), '-c:v', 'libx264', '-preset', 'fast', '-crf', '21', '-maxrate', '14M', '-bufsize', '26M', '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-vf', 'scale=out_color_matrix=bt709', '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11', '-ar', '44100', '-c:a', 'aac', '-b:a', '256k', '-shortest', '-movflags', '+faststart', str(tmp)], stdin=subprocess.PIPE)
    with Pool(4) as p:
        for b in p.imap(pezzo, ((cart, f) for f in range(tot)), chunksize=4):
            ff.stdin.write(b)
    ff.stdin.close()
    if ff.wait():
        sys.exit('ffmpeg non riuscito')
    tmp.replace(out)
    suoni.unlink()
    print('durata', round(tot / FPS, 2), 'fotogrammi', tot)
