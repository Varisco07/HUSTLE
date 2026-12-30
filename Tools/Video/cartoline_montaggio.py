"""Clip orizzontali su fondo nero, una frase fissa in alto, tagli a tempo e musica nostalgica.

python cartoline_montaggio.py cartella uscita.mp4 [--audio | --fogli t,t cartella]
"""
import montaggio as M
from montaggio import *
BATT = 60 / 90
CLIP = [('01furgone', 2), ('02rifugio', 1), ('03vicolo', 1), ('04bicchieri', 1), ('05lavanderia', 1), ('06slot', 1), ('07porto', 1), ('08collina', 1), ('09roulette', 1), ('10lago', 2),
        ('11club', 1), ('12volanti', 1), ('13officina', 1), ('14royal', 1), ('15ruota', 1), ('16salone', 1), ('17soci', 2), ('18insegna', 2)]
T0, q = [], 0
for _, n in CLIP:
    T0.append(q)
    q += n * BATT
FINE = q
FRASE = ['This indie game lets you and', '3 friends run a secret casino \U0001F929']
VW, VH, VY = 1080, 608, 656


def scritta():
    f = ImageFont.truetype(str(QUI / 'Fonts/TikTokSans.ttf'), 60)
    e = ImageFont.truetype('/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf', 109)
    im = Image.new('RGB', (W, H), (0, 0, 0))
    d = ImageDraw.Draw(im)
    for i, r in enumerate(FRASE):
        testo = ''.join(c for c in r if ord(c) < 0x1F000).rstrip()
        emo = ''.join(c for c in r if ord(c) >= 0x1F000)
        w = f.getlength(testo) + (82 if emo else 0)
        x, y = (W - w) / 2, 490 + i * 78
        d.text((x, y), testo, font=f, fill=(255, 255, 255), anchor='ls')
        if emo:
            g = Image.new('RGBA', (136, 128), (0, 0, 0, 0))
            ImageDraw.Draw(g).text((0, 0), emo, font=e, embedded_color=True)
            g = g.resize((68, 64), Image.LANCZOS)
            im.paste(g, (int(x + f.getlength(testo) + 14), int(y - 54)), g)
    return im


_y, _x = np.mgrid[0:VH, 0:VW]
VIGN = (1 - .42 * np.clip(((_x / VW - .5) ** 2 * 2.3 + (_y / VH - .5) ** 2 * 2.3) * 1.35, 0, 1))[..., None]


def pellicola(im, f):
    """Ombre fredde, luci calde, alone sulle luci, grana e bordi scuri."""
    a = np.asarray(im).astype(np.float32) / 255
    a = a ** .80 * 1.10
    lum = a.mean(2, keepdims=True)
    luci = np.clip((a - .62) * 2.2, 0, 1)
    alone = np.asarray(Image.fromarray((luci * 255).astype(np.uint8)).resize((270, 152)).filter(ImageFilter.GaussianBlur(9)).resize((VW, VH), Image.BICUBIC)).astype(np.float32) / 255
    a = 1 - (1 - np.clip(a, 0, 1)) * (1 - alone * np.float32((.42, .26, .16)))
    a = a + np.float32((.045, .012, -.035)) * np.clip(lum * 1.6, 0, 1) + np.float32((-.012, .008, .035)) * np.clip(1 - lum * 2.4, 0, 1)
    a = a * VIGN
    g = np.random.default_rng(f).normal(0, .016, (VH, VW, 1)).astype(np.float32)
    return Image.fromarray((np.clip(a + g, 0, 1) * 255).astype(np.uint8))


def quadro(cart, f):
    t = f / FPS
    i = max(j for j in range(len(CLIP)) if round(T0[j] * FPS) <= f)
    fs = quadro.n.setdefault(i, sorted((cart / CLIP[i][0]).glob('*.jpg')))
    im = Image.open(fs[min(f - round(T0[i] * FPS), len(fs) - 1)]).convert('RGB')
    if im.size != (VW, VH):
        im = im.resize((VW, VH), Image.LANCZOS)
    im = pellicola(im, f)
    k = min(1, max(0, (FINE - .05 - t) / .55))
    if k < 1:
        im = Image.blend(Image.new('RGB', im.size), im, k)
    if quadro.base is None:
        quadro.base = scritta()
    out = quadro.base.copy()
    out.paste(im, (0, VY))
    return out


quadro.n, quadro.base = {}, None


def audio(path):
    sp = importlib.util.spec_from_file_location('score', ROOT / 'Tools/Audio/score.py')
    z = importlib.util.module_from_spec(sp)
    arg, sys.argv = sys.argv, ['score.py', 'nessuno']  # altrimenti riscrive i suoni del gioco
    try:
        sp.loader.exec_module(z)
    finally:
        sys.argv = arg
    n = int(SR * FINE)
    asc, bat = np.zeros((2, n + SR * 6)), np.zeros((2, n + SR * 6))
    rng = np.random.default_rng(9)

    def put(dst, t, y, g=1., pan=0.):
        i = int(max(0, t) * SR)
        k = min(len(y), dst.shape[1] - i)
        dst[0, i:i + k] += y[:k] * g * min(1, 1 - pan)
        dst[1, i:i + k] += y[:k] * g * min(1, 1 + pan)
    b = BATT
    # Fa7+ | Sol6 | La-7 | Do/Mi | Fa7+ | Sol: una salita che non si chiude
    acc = [((53, 57, 60, 64), 29), ((55, 59, 62, 64), 31), ((57, 60, 64, 67), 33), ((52, 55, 60, 67), 28), ((53, 57, 60, 64), 29), ((55, 59, 62, 67), 31)]
    mel = [(0, 76, 1.5), (1.5, 79, .5), (2, 81, 2), (4, 79, 1.5), (5.5, 76, .5), (6, 74, 2), (8, 72, 1), (9, 76, 1), (10, 79, 1.5), (11.5, 81, .5), (12, 84, 2), (14, 79, 2), (16, 81, 1), (17, 84, 1), (18, 88, 2), (20, 86, 2)]
    for c, (no, ba) in enumerate(acc):
        t0 = c * 4 * b
        if t0 >= FINE:
            break
        L = min(4 * b, FINE - t0)
        put(asc, t0, z.pad(no, L, 1.3), 1.5, -.2), put(asc, t0, z.pad([k + 12 for k in no[1:]], L, 1), 1.0, .25)
        for s in range(int(round(L / b * 2))):
            k = [0, 2, 1, 3, 2, 3, 1, 2][s % 8]
            put(asc, t0 + s * b / 2 + (.018 if s % 2 else 0), z.rhodes(no[k] + 12, .4, .55 + .15 * (s % 4 == 0)), .75, (-1) ** s * .3)
        put(bat, t0, z.bass(ba + 12, 1.6 * b, 1), 1.0), put(bat, t0 + 2.5 * b, z.bass(ba + 12, .9 * b, .8), .9)
    for p, no, d in mel:
        put(asc, p * b, z.vibes(no, d * b, .8), .62, .15)
        put(asc, p * b + b * .75, z.vibes(no, d * b * .6, .35), .4, -.4)      # eco
        if p >= 8:
            put(asc, p * b, z.vibes(no - 12, d * b, .6), .35, -.1)
    pompa = np.ones(asc.shape[1])
    for k in range(int(round(FINE / b))):
        t = k * b
        forte = k >= 8
        if k >= 2:
            if k % 4 in (0, 2) or forte and k % 4 == 3:
                put(bat, t if k % 4 != 3 else t + b / 2, z.kick(1), .85 if forte else .6)
                i = int((t if k % 4 != 3 else t + b / 2) * SR)
                e = np.arange(int(SR * .28)) / (SR * .28)
                pompa[i:i + len(e)] = np.minimum(pompa[i:i + len(e)], .55 + .45 * e)
            if k % 2 == 1:
                put(bat, t, z.snare(.9, not forte), .7), put(bat, t + .01, z.snare(.6), .25 if forte else 0)
            for h in (0, .5) if not forte else (0, .25, .5, .75):
                put(bat, t + h * b + (.02 if h in (.25, .75) else 0), z.hat(.8), .5, .25)
    # salita prima dell'apertura
    r = np.arange(int(SR * 2 * b)) / SR
    put(asc, 6 * b, z.highpass(rng.standard_normal(len(r)), 2000) * (r / r[-1]) ** 2.5, .10)
    x = asc * pompa
    out = []
    for c in range(2):      # stanza grande
        L = int(SR * 2.8)
        ir = z.lowpass(rng.standard_normal(L), 4200) * np.exp(-np.arange(L) / SR * 2.0)
        ir /= np.sqrt((ir ** 2).sum())
        m_ = x.shape[1] + L
        y = np.fft.irfft(np.fft.rfft(x[c] + .18 * bat[c], m_) * np.fft.rfft(ir, m_), m_)[:x.shape[1]]
        out.append(y)
    x = x + np.array(out) * .42 + bat * .8
    fr = np.zeros(x.shape[1])       # fruscio da vinile
    p = rng.integers(0, n, 130)
    fr[p] = rng.uniform(-1, 1, 130) * .25
    x = x + z.band(fr, 900, 6000) * .8 + z.band(rng.standard_normal(x.shape[1]), 300, 5000) * .004
    x = x[:, :n]
    f = int(1.0 * SR)
    x[:, -f:] *= np.linspace(1, 0, f) ** 1.3
    x = np.tanh(x * 1.25 / np.percentile(np.abs(x), 99.6))
    x *= .9 / np.abs(x).max()
    with wave.open(str(path), 'wb') as w:
        w.setnchannels(2), w.setsampwidth(2), w.setframerate(SR)
        w.writeframes((x.T * 32767).astype('<i2').tobytes())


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
    ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-i', str(suoni), '-c:v', 'libx264', '-preset', 'medium', '-crf', '17', '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-vf', 'scale=out_color_matrix=bt709', '-af', 'loudnorm=I=-14:TP=-2:LRA=11', '-ar', '44100', '-c:a', 'aac', '-b:a', '256k', '-shortest', '-movflags', '+faststart', str(out)], stdin=subprocess.PIPE)
    with Pool(4) as p:
        for b in p.imap(pezzo, ((cart, f) for f in range(tot)), chunksize=4):
            ff.stdin.write(b)
    ff.stdin.close()
    ff.wait()
    suoni.unlink()
    print('durata', round(FINE, 2), 'fotogrammi', tot)
