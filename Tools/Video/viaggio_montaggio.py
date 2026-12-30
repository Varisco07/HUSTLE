"""Monta lo zoom infinito: ogni varco mostra la scena dopo, l'ultimo la prima.

python viaggio_montaggio.py cartella uscita.mp4 [--audio | --fogli t,t cartella]
"""
import json
import cv2
import montaggio as M
from montaggio import *
cv2.setNumThreads(1)
B = BEAT
SCENE = [('v1', 6), ('v2', 7), ('v3', 6), ('v4', 6), ('v5', 6), ('v6', 6), ('v7', 8)]
T0, q = [], 0
for _, n in SCENE:
    T0.append(q)
    q += n * B
FINE = q
CIANO, ROSA = (90, 230, 255), (255, 110, 215)
# scena, battito di entrata e di uscita, altezza, corpo, righe
TESTI = [(0, 0, 4.6, 330, 108, [('YOU START', BIANCO), ('WITH $0', VERDE)]), (1, .2, 5, 300, 116, [('SCAM', BIANCO), ('STRANGERS', GIALLO)]), (2, .2, 4.4, 1620, 108, [('BUY A', BIANCO), ('LAUNDROMAT', CIANO)]),
         (3, .2, 4.4, 320, 112, [('HIDE A CLUB', BIANCO), ('INSIDE IT', ROSA)]), (4, .2, 4.4, 1560, 124, [('DODGE', BIANCO), ('THE COPS', ROSSO)]), (5, .2, 4.6, 1000, 120, [('OWN', BIANCO), ('THE CASINO', GIALLO)]),
         (6, .2, 3.6, 330, 124, [('NOW BET', BIANCO), ('IT ALL', GIALLO)]), (6, 4, 7.2, 330, 170, [('ALL IN.', ROSSO)])]
CASSA = [(0, 0), (0, 400), (400, 9500), (9500, 60000), (60000, 48000), (48000, 1000000), (1000000, 1000000)]


def cornice(cart, i, k):
    nome = SCENE[i][0]
    p = cart / nome
    n = quadro.n.setdefault(nome, len(list(p.glob('*.jpg'))))
    k = min(k, n - 1)
    im = cv2.cvtColor(cv2.imread(str(p / f'{k:04d}.jpg')), cv2.COLOR_BGR2RGB)
    return im, json.loads((p / f'{k:04d}.json').read_text())


def primo(cart, i):
    """Il primo fotogramma di una scena, col varco gia' riempito da quella dopo (tre livelli bastano)."""
    if i not in quadro.primi:
        im, d = cornice(cart, i, 0)
        im = cv2.resize(im, (W, H), interpolation=cv2.INTER_LANCZOS4)
        dopo, d2 = cornice(cart, (i + 1) % len(SCENE), 0)
        quadro.primi[i] = varco(im, d, cv2.resize(dopo, (W, H), interpolation=cv2.INTER_AREA), 1)
    return quadro.primi[i]


def varco(im, d, dentro, luce):
    q = np.float32(d['q']) * np.float32((W, H))
    mt = cv2.getPerspectiveTransform(np.float32([(0, 0), (W, 0), (W, H), (0, H)]), q)
    lato = np.linalg.norm(q[1] - q[0]) / W
    src = dentro
    if lato < .5:      # niente sfarfallio quando il varco e' lontano
        k = max(.04, min(1, lato * 2))
        src = cv2.resize(dentro, None, fx=k, fy=k, interpolation=cv2.INTER_AREA)
        mt = cv2.getPerspectiveTransform(np.float32([(0, 0), (src.shape[1], 0), (src.shape[1], src.shape[0]), (0, src.shape[0])]), q)
    c = cv2.warpPerspective(src, mt, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    ms = np.zeros((H, W), np.uint8)
    forma = np.float32(d['e']) * np.float32((W, H)) if 'e' in d else q
    cv2.fillPoly(ms, [np.int32(np.clip(forma, -9e4, 9e4) * 16)], 255, cv2.LINE_AA, 4)
    a = ms.astype(np.float32)[..., None] / 255
    if 'e' in d:       # bordo morbido: pupilla, oblo' e lente restano oggetti
        r = max(1.5, min(40, lato * 26))
        dentro_m = cv2.GaussianBlur(ms, (0, 0), r).astype(np.float32)[..., None] / 255
        a = a * np.clip((dentro_m - .5) * 2, 0, 1) if lato < .95 else a
    return (im * (1 - a) + c * a * luce).clip(0, 255).astype(np.uint8)


def strappo(im, forza):
    """Sfocatura radiale dello zoom."""
    if forza < .004:
        return im
    acc = im.astype(np.float32)
    n = 7
    for j in range(1, n):
        z = 1 + forza * j / n
        acc += cv2.warpAffine(im, np.float32([[z, 0, W / 2 * (1 - z)], [0, z, H / 2 * (1 - z)]]), (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    return (acc / n).astype(np.uint8)


def quadro(cart, f):
    t = f / FPS
    i = max(j for j in range(len(SCENE)) if round(T0[j] * FPS) <= f)
    k = f - round(T0[i] * FPS)
    im, d = cornice(cart, i, k)
    im = cv2.resize(im, (W, H), interpolation=cv2.INTER_LANCZOS4)
    dur = SCENE[i][1] * B
    u = (t - T0[i]) / dur
    im = varco(im, d, primo(cart, (i + 1) % len(SCENE)), 1)
    im = strappo(im, .16 * max(0, (u - .72) / .28) ** 1.6 + (.12 * max(0, 1 - (t - T0[i]) * 6) if i else 0))
    im = Image.fromarray(im)
    im = im.filter(ImageFilter.UnsharpMask(2.0, 60, 2))
    im = ImageEnhance.Contrast(ImageEnhance.Color(im).enhance(1.16)).enhance(1.05)
    if i in (0, 3, 4, 5):
        im = ImageEnhance.Brightness(im).enhance(1.16)
    batt = (t / B) % 1
    if not (i == 6 and t - T0[6] > 4 * B):
        z = 1 + .016 * m.exp(-batt * 9)
        im = im.resize((W, H), Image.BICUBIC, box=(W / 2 - W / z / 2, H / 2 - H / z / 2, W / 2 + W / z / 2, H / 2 + H / z / 2))
    lampo = .38 * m.exp(-(t - T0[i]) * 18) if f else 0
    if lampo > .02:
        im = Image.blend(im, Image.new('RGB', (W, H), (255, 246, 228)), lampo)
    d_ = ImageDraw.Draw(im)
    for sc, a, b, y, corpo, righe in TESTI:
        x = (t - T0[sc]) / B
        if a <= x < b:
            e = (x - a) * B
            fuori = max(0, 1 - (b - x) * 2.4)
            M.incolla(im, M.cartello(righe, corpo, False), W / 2, y, (1 + .3 * m.exp(-e * 15) if f else 1) * (1 + 1.6 * fuori ** 2), -2 * (sc % 2 * 2 - 1), 1 - fuori)
    # la cassa: sale con la scalata, poi si punta tutto
    x = (t - T0[i]) / B
    v0, v1 = CASSA[i]
    v = v0 + (v1 - v0) * min(1, max(0, (x - .3) / (SCENE[i][1] * .6))) ** .7
    col = ROSSO if v1 < v0 else VERDE
    if i == 6 and x > 6:
        v, col = 1000000 * max(0, 1 - (x - 6) / 1.5) ** 2, ROSSO
    testo = f'${int(v):,}'
    fo = font(76)
    w = fo.getlength(testo) / 2 + 48
    y = 1380 if i == 4 else 1420
    s = 1 + .10 * m.exp(-batt * 7)
    d_.rounded_rectangle((W / 2 - w * s, y - 62 * s, W / 2 + w * s, y + 62 * s), int(62 * s), fill=(16, 12, 20), outline=col, width=5)
    d_.text((W / 2, y - 4), testo, font=font(int(76 * s)), anchor='mm', fill=col)
    if i == 5 and .6 < x < 5:
        d_.text((W / 2, 1530), 'HUSTLE  -  COMING SOON TO PC', font=font(44), anchor='mm', fill=BIANCO, stroke_width=8, stroke_fill=(16, 12, 20))
    return im


quadro.n, quadro.primi = {}, {}


def audio(path):
    sp = importlib.util.spec_from_file_location('score', ROOT / 'Tools/Audio/score.py')
    z = importlib.util.module_from_spec(sp)
    arg, sys.argv = sys.argv, ['score.py', 'nessuno']  # altrimenti riscrive i suoni del gioco
    try:
        sp.loader.exec_module(z)
    finally:
        sys.argv = arg
    n = int(SR * FINE)
    fxs, mus = np.zeros((2, n + SR * 6)), np.zeros((2, n + SR * 6))
    rng, cache = np.random.default_rng(4), {}

    def put(dst, t, y, g=1., pan=0.):
        y = np.array([y, y]) if y.ndim == 1 else y
        i = int(max(0, t) * SR)
        k = min(y.shape[1], dst.shape[1] - i)
        dst[0, i:i + k] += y[0, :k] * g * min(1, 1 - pan)
        dst[1, i:i + k] += y[1, :k] * g * min(1, 1 + pan)

    def fx(nome, t, g=.6, pan=0., dur=None, rate=1.):
        if nome not in cache:
            cache[nome] = suono(nome)
        y = cache[nome]
        if rate != 1:
            i = np.arange(0, y.shape[1] - 1, rate)
            y = np.array([np.interp(i, np.arange(y.shape[1]), c) for c in y])
        if dur:
            y = y[:, :int(dur * SR)].copy()
            y *= np.minimum(1, np.linspace(dur * 6, 0, y.shape[1]))
        put(fxs, t, y, g, pan)
    stop = T0[6] + 4 * B        # qui la musica si ferma: tutto sul tavolo
    swing = suono('musica_casino')
    k = np.arange(int(SR * 1.3)) / SR
    boom = np.sin(2 * np.pi * (36 * k + 8 * (1 - np.exp(-k * 20)))) * np.exp(-k * 3.2) + z.lowpass(rng.standard_normal(len(k)), 1800) * np.exp(-k * 16) * .8
    pompa = np.ones(mus.shape[1])
    lun = int(stop * SR)
    y = swing[:, int(8 * BAR * SR):int(8 * BAR * SR) + lun].copy()
    y[:, -500:] *= np.linspace(1, 0, 500)
    mus[:, :lun] += y * .72
    radici = [39, 40, 41, 43, 36, 29, 34, 34, 34, 31, 36, 29, 34, 31, 36, 29]
    for b in range(int(round(stop / B))):
        t, r = b * B, radici[b // 4 % 16]
        put(mus, t, z.kick(1.15), .95)
        i = int(t * SR)
        e = np.arange(int(SR * .22)) / (SR * .22)
        pompa[i:i + len(e)] = np.minimum(pompa[i:i + len(e)], .4 + .6 * e)
        put(mus, t + B / 2, z.hat(1.6, True), .8)
        for h in (.25, .75):
            put(mus, t + h * B, z.hat(1.1), .6)
        if b % 2:
            put(mus, t, z.snare(1.2), .75), put(mus, t + .012, z.snare(.8), .4)
        s = np.arange(int(SR * B * .42)) / SR
        f = z.hz(r + 12)
        on = sum(np.sin(2 * np.pi * f * h * s * (1 + .002 * h)) / h for h in range(1, 15)) * np.exp(-s * 4) * np.minimum(1, s * 200) * np.minimum(1, (B * .42 - s) * 80)
        put(mus, t + B / 2, on, .36), put(mus, t + B * .75, on, .26)
    # ogni varco: risucchio che sale e tonfo dall'altra parte
    for i in range(1, len(SCENE) + 1):
        t = T0[i] if i < len(SCENE) else FINE
        r = np.arange(int(SR * 1.15)) / SR
        u = r / r[-1]
        ru = rng.standard_normal(len(r))
        aria = z.band(ru, 300, 1500) * (1 - u) + z.band(ru, 1500, 7500) * u
        put(fxs, t - 1.15, aria * u ** 2.6, .42)
        put(fxs, t - 1.15, np.sin(2 * np.pi * np.cumsum(90 + 620 * u ** 3) / SR) * u ** 2.4 * .25, .7)
        if i < len(SCENE):
            put(fxs, t, boom, 1.0)
    put(fxs, 0, boom, 1.0)
    fx('giro_goccia', .1, .5, dur=2.5)
    for j in range(9):
        fx('striscio', T0[1] + .15 + j * .24, .7, (-1) ** j * .4, rate=1.2)
    fx('moneta', T0[1] + 1.9, .6)
    fx('porta', T0[2] + .05, .6), fx('livello', T0[2] + .2, .45)
    fx('giro_folla', T0[3], .5, dur=2.8), fx('esulta', T0[3], .45)
    fx('sirena', T0[4], .5, dur=2.6), fx('frenata', T0[4] + .05, .5), fx('clacson', T0[4] + 1.2, .3)
    fx('esulta', T0[5], .6), fx('vittoria', T0[5] + .1, .6), fx('cassa', T0[5] + .5, .7)
    for j in range(8):
        fx('moneta', T0[5] + .3 + j * .2, .35, (-1) ** j * .5, rate=1 + j * .04)
    fx('esulta', T0[6], .4)
    # tutto sul tavolo: silenzio, cuore, roulette che rallenta, sconfitta
    put(fxs, stop, boom, .8)
    fx('roulette', stop + .05, .42, dur=1.9)
    for j in range(4):
        for g, v in ((0, 1.), (.16, .7)):
            c = np.arange(int(SR * .16)) / SR
            put(fxs, stop + .1 + j * B + g, np.sin(2 * np.pi * 52 * c) * np.exp(-c * 22) * v, 1.1)
    fx('sconfitta', T0[6] + 6 * B, .8)
    x = (mus * pompa * .72 + fxs * .82)[:, :n]
    # la coda rientra dall'inizio: il giro si chiude senza stacco
    x = np.tanh(x * 1.15)
    x *= .93 / np.abs(x).max()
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
    ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-i', str(suoni), '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '19', '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-vf', 'scale=out_color_matrix=bt709', '-af', 'loudnorm=I=-13:TP=-2:LRA=9,alimiter=limit=0.8:level=false', '-ar', '44100', '-c:a', 'aac', '-b:a', '256k', '-shortest', '-movflags', '+faststart', str(out)], stdin=subprocess.PIPE)
    with Pool(4) as p:
        for b in p.imap(pezzo, ((cart, f) for f in range(tot)), chunksize=4):
            ff.stdin.write(b)
    ff.stdin.close()
    ff.wait()
    suoni.unlink()
    print('durata', round(FINE, 2), 'fotogrammi', tot)
