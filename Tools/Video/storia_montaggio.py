"""Montaggio di "In this game...": voce, parole a schermo, cifre, pioggia, effetti. La musica si aggiunge in TikTok.

python storia_montaggio.py cartella uscita.mp4 [--audio | --fogli t,t cartella]
"""
import json
import montaggio as M
from montaggio import *
TEMPI = json.loads((QUI / 'Voce/storia/tempi.json').read_text())
BATT, FINE = TEMPI['battute'], TEMPI['fine']
INIZI = [0] + [b['t'] - .06 for b in BATT[1:]]
FUORI = {'box', 'debito', 'zio', 'royal', 'trucco', 'coppe', 'bucato', 'palo', 'bocca'}
# zoom iniziale, finale, centro x, y, tremolio
MOTO = dict(box=(1.0, 1.16, .5, .40, 0), debito=(1.22, 1.05, .52, .36, 0), zio=(1.0, 1.12, .55, .5, 0), royal=(1.0, 1.18, .5, .42, 0), perso=(1.02, 1.24, .5, .45, 0), tano=(1.0, 1.14, .42, .42, 0), rate=(1.0, 1.08, .5, .42, 0),
            rate2=(1.10, 1.42, .5, .38, 5), trucco=(1.0, 1.1, .5, .4, 0), coppe=(1.0, 1.14, .5, .55, 0), bucato=(1.12, 1.0, .5, .55, 0), retro=(1.0, 1.12, .5, .52, 0), amici=(1.1, 1.0, .5, .5, 0), palo=(1.0, 1.12, .5, .42, 0), sbirri=(1.0, 1.1, .5, .5, 3),
            colpo=(1.0, 1.1, .5, .5, 0), giudizio=(1.05, 1.22, .5, .42, 0), undici=(1.0, 1.08, .5, .5, 0), sorriso=(1.0, 1.26, .5, .4, 0), bocca=(1.0, 1.12, .5, .5, 0), barone=(1.0, 1.2, .48, .45, 0), tavolo=(1.0, 1.18, .5, .52, 0), capito=(1.0, 1.3, .5, .55, 4), sfida=(1.0, 1.14, .5, .5, 0), fine=(1.04, 1.0, .5, .5, 0))
FORTI = dict(cardboard=GIALLO, box=GIALLO, debt=ROSSO, uncle=VERDE, half=GIALLO, bet=ROSSO, all=ROSSO, royal=(255, 120, 200), lost=ROSSO, tano=ROSSO, money=VERDE, me=ROSSO, forty=VERDE, bucks=VERDE, eleven=ROSSO, thousand=ROSSO, trick=GIALLO, cup=ROSSO, cups=ROSSO, nope=ROSSO, everybody=GIALLO, loses=ROSSO,
             laundromat=(88, 224, 255), laundry=(88, 224, 255), nobody=GIALLO, friends=VERDE, tables=GIALLO, door=GIALLO, cops=(110, 160, 255), hide=GIALLO, everything=ROSSO, robbed=ROSSO, jewelry=(88, 224, 255), judge=GIALLO, one=ROSSO, smiled=GIALLO, mouth=ROSSO, baron=ROSSO, three=ROSSO, red=ROSSO, shuffling=GIALLO, hustle=GIALLO, pc=VERDE, play=GIALLO)
# scritte grandi: (scena, ritardo, testo, colore, altezza, corpo, dal, al)
GRANDI = [('debito', .0, '-$29,380', ROSSO, 330, 150), ('rate', .55, '$40', VERDE, 330, 190), ('rate2', .55, '$11,000', ROSSO, 330, 200), ('coppe', .95, 'EMPTY!', ROSSO, 330, 170), ('bucato', .75, '-$900', ROSSO, 330, 150), ('retro', .7, '+$$$', VERDE, 330, 170),
          ('colpo', 1.7, 'WANTED', ROSSO, 330, 160), ('undici', .1, None, VERDE, 215, 150), ('fine', 1.05, None, VERDE, 330, 10)]


def parole():
    out = []
    for b in BATT:
        ws = b['testo'].split()
        peso = [len(w.strip('.,!?')) + 1.6 + (2.4 if w[-1] in ',.!?' and k < len(ws) - 1 else 0) for k, w in enumerate(ws)]
        x = b['t']
        for k, w in enumerate(ws):
            y = x + (b['d'] - .04) * peso[k] / sum(peso)
            n = w.strip('.,').lower()
            out.append([x, y + (.2 if k == len(ws) - 1 else 0), w.strip('.,'), FORTI.get(n.strip('!?'), BIANCO)])
            x = y
    for a, b in zip(out, out[1:]):
        a[1] = min(a[1], b[0])
    return out


PAROLE = parole()
_r = np.random.default_rng(5)
GOCCE = [(_r.uniform(-100, W + 200), _r.uniform(0, H), _r.uniform(.6, 1.5), _r.uniform(36, 95)) for _ in range(130)]


def quadro(cart, f):
    t = f / FPS
    i = max(j for j in range(len(BATT)) if round(INIZI[j] * FPS) <= f)
    nome = BATT[i]['scena']
    dur = (INIZI[i + 1] if i + 1 < len(BATT) else FINE) - INIZI[i]
    u = t - INIZI[i]
    fs = quadro.n.setdefault(nome, sorted((cart / nome).glob('*.jpg')))
    im = Image.open(fs[min(int(u * 12), len(fs) - 1)]).convert('RGB')
    z0, z1, cx, cy, tr = MOTO[nome]
    if nome == 'fine' and u > 1.62:
        z0, z1, cx, cy, k = 1.0, 1.1, .5, .4, (u - 1.62) / (dur - 1.62)
    else:
        k = min(1, u / dur)
    k = k * .6 + .4 * k * k * (3 - 2 * k)
    z = (z0 + (z1 - z0) * k) * (1 + (.09 * m.exp(-u * 13) if i else 0))
    w, h = im.width / z, im.height / z
    x0 = min(max(cx * im.width - w / 2, 0), im.width - w) + tr * m.sin(t * 61) / 2
    y0 = min(max(cy * im.height - h / 2, 0), im.height - h) + tr * m.sin(t * 47 + 1) / 2
    x0, y0 = min(max(x0, 0), im.width - w), min(max(y0, 0), im.height - h)
    im = im.resize((W, H), Image.LANCZOS, box=(x0, y0, x0 + w, y0 + h)).filter(ImageFilter.UnsharpMask(2.2, 70, 2))
    a = np.asarray(im).astype(np.float32) / 255
    a = np.clip(a, 0, 1) ** .84 * 1.05
    luci = np.clip((a - .7) * 2.4, 0, 1)
    al = np.asarray(Image.fromarray((luci * 255).astype(np.uint8)).resize((180, 320)).filter(ImageFilter.GaussianBlur(5)).resize((W, H), Image.BICUBIC)).astype(np.float32) / 255
    a = 1 - (1 - np.clip(a, 0, 1)) * (1 - al * np.float32((.42, .30, .22)))
    g = a.mean(2, keepdims=True)
    a = (g + (a - g) * 1.12) * quadro.vign
    im = Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8))
    if nome in FUORI:
        lay = Image.new('L', (W, H), 0)
        d = ImageDraw.Draw(lay)
        for x, y, v, l in GOCCE:
            yy = (y + t * 2100 * v) % (H + 200) - 100
            xx = x - (yy * .10)
            d.line((xx, yy, xx - l * .10, yy + l), fill=int(58 + 40 * v), width=2 if v < 1.1 else 3)
        im.paste(Image.new('RGB', (W, H), (190, 205, 240)), (0, 0), lay.filter(ImageFilter.GaussianBlur(.8)))
    lampo = .5 * m.exp(-u * 20) if nome in ('rate2', 'capito', 'sbirri') else 0
    if lampo > .03:
        im = Image.blend(im, Image.new('RGB', (W, H), (255, 60, 50) if nome != 'sbirri' else (120, 150, 255)), lampo)
    for sc, rit, testo, col, y, corpo in GRANDI:
        if sc != nome or u < rit:
            continue
        e = u - rit
        if sc == 'undici':
            n = min(11, int(e / .09))
            testo = f'{n}/12'
        if sc == 'fine':
            M.incolla(im, M.cartello([('COMING SOON TO PC', VERDE)], 84, False), W / 2, 1560, 1 + .5 * m.exp(-e * 14))
            continue
        M.incolla(im, M.cartello([(testo, col)], corpo, False), W / 2 + (12 * m.sin(e * 80) * m.exp(-e * 5)), y, 1 + .7 * m.exp(-e * 16), -4)
    for a_, b_, w_, c in PAROLE:
        if a_ <= t < b_:
            e = t - a_
            M.incolla(im, M.cartello([(w_, c)], 122, False), W / 2, 1330, 1 + .30 * m.exp(-e * 22), 0)
    if nome == 'fine' and u > 2.45:
        ImageDraw.Draw(im).text((W / 2, 1650), '1-4 player co-op', font=font(46, True), anchor='mm', fill=BIANCO, stroke_width=5, stroke_fill=(16, 12, 20))
    return im


quadro.n = {}
_y, _x = np.mgrid[0:H, 0:W]
quadro.vign = (1 - .36 * np.clip(((_x / W - .5) ** 2 * 1.6 + (_y / H - .5) ** 2 * 1.9) * 1.5, 0, 1))[..., None].astype(np.float32)


def audio(path):
    sp = importlib.util.spec_from_file_location('score', ROOT / 'Tools/Audio/score.py')
    z = importlib.util.module_from_spec(sp)
    arg, sys.argv = sys.argv, ['score.py', 'nessuno']  # altrimenti riscrive i suoni del gioco
    try:
        sp.loader.exec_module(z)
    finally:
        sys.argv = arg
    n = int(SR * FINE)
    fxs, vox, cache = np.zeros((2, n + SR * 6)), np.zeros((2, n + SR * 6)), {}
    rng = np.random.default_rng(2)

    def put(dst, t, y, g=1., pan=0.):
        y = np.array([y, y]) if y.ndim == 1 else y
        i = int(max(0, t) * SR)
        k = min(y.shape[1], dst.shape[1] - i)
        dst[0, i:i + k] += y[0, :k] * g * min(1, 1 - pan)
        dst[1, i:i + k] += y[1, :k] * g * min(1, 1 + pan)

    def fx(nome, t, g=.5, pan=0., dur=None, rate=1.):
        if nome not in cache:
            cache[nome] = suono(nome)
        y = cache[nome]
        if rate != 1:
            i = np.arange(0, y.shape[1] - 1, rate)
            y = np.array([np.interp(i, np.arange(y.shape[1]), c) for c in y])
        if dur:
            y = y[:, :int(dur * SR)].copy()
            y *= np.minimum(1, np.linspace(dur * 8, 0, y.shape[1]))
        put(fxs, t, y, g, pan)
    T_ = {b['scena']: INIZI[i] for i, b in enumerate(BATT)}
    D = {b['scena']: (INIZI[i + 1] if i + 1 < len(BATT) else FINE) - INIZI[i] for i, b in enumerate(BATT)}
    k = np.arange(int(SR * 1.2)) / SR
    boom = np.sin(2 * np.pi * (38 * k + 7 * (1 - np.exp(-k * 22)))) * np.exp(-k * 4) + z.lowpass(rng.standard_normal(len(k)), 1500) * np.exp(-k * 18) * .7
    piog = z.band(rng.standard_normal(SR * 6), 900, 6500) * .035
    for s in FUORI:
        L = int(D[s] * SR)
        y = piog[:L].copy()
        r = min(2000, L // 3)
        y[:r] *= np.linspace(0, 1, r)
        y[-r:] *= np.linspace(1, 0, r)
        put(fxs, T_[s], y, 1.)
    for i, b in enumerate(BATT[1:], 1):       # fruscio a ogni cambio
        L = int(SR * .16)
        put(fxs, INIZI[i] - .12, z.highpass(rng.standard_normal(L), 2500) * np.linspace(0, 1, L) ** 2, .10)
    for j in range(5):
        fx('striscio', T_['box'] + .3 + j * .4, .55, (-1) ** j * .3, rate=1.2)
    put(fxs, T_['debito'], boom, .8), put(fxs, T_['perso'], boom, .6), fx('delusione', T_['perso'], .4), fx('sconfitta', T_['perso'] + .1, .35)
    fx('esulta', T_['zio'], .3), fx('cassa', T_['zio'] + .2, .4), fx('roulette', T_['royal'] + .8, .3, dur=1.4)
    for j in range(4):
        fx(f'passo{j % 3}', T_['tano'] + .25 + j * .42, 1.3, rate=.72)
    fx('cassa', T_['rate'] + .55, .45), put(fxs, T_['rate2'] + .5, boom, .9), fx('urto', T_['rate2'] + .5, .6)
    fx('livello', T_['trucco'] + .4, .35)
    for j in range(5):
        fx('striscio', T_['coppe'] + .05 + j * .18, .7, (-1) ** j * .3, rate=1.35)
    fx('bicchiere', T_['coppe'] + .98, .9), fx('sconfitta', T_['coppe'] + 1.05, .4)
    fx('missione', T_['bucato'] + .1, .35), fx('cassa', T_['bucato'] + .75, .5)
    fx('giro_sala', T_['retro'], .4, dur=D['retro'] + D['amici']), fx('slot', T_['retro'] + .3, .4), fx('esulta', T_['retro'] + .6, .35)
    fx('carta', T_['amici'] + .3, .9), fx('carta', T_['amici'] + .7, .9), fx('giro_grilli', T_['palo'], .15, dur=D['palo'])
    fx('sirena', T_['sbirri'], .32, dur=D['sbirri']), put(fxs, T_['sbirri'], boom, .5)
    fx('grimaldello', T_['colpo'] + .2, .7), fx('porta', T_['colpo'] + 1.3, .6), fx('moneta', T_['colpo'] + 1.8, .4), fx('moneta', T_['colpo'] + 2.1, .4), fx('sirena', T_['colpo'] + 1.9, .10, dur=.8)
    for j in range(11):
        fx('carta', T_['undici'] + .02 + j * .09, .8, 0, None, 1 + j * .04)
    for j in range(8):
        fx('carta', T_['sorriso'] + .1 + j * .17, .5, .2, None, 1.3)
    fx('tocco', T_['bocca'] + .75, 1.2), put(fxs, T_['barone'], boom, .7)
    for j, q in enumerate((1.4, 1.8, 2.2)):
        fx('bicchiere', T_['tavolo'] + q, 1.0, (j - 1) * .3, None, .9)
    put(fxs, T_['capito'], boom, .8), fx('livello', T_['capito'] + .1, .5)
    for j in range(6):
        fx('striscio', T_['sfida'] + .1 + j * .3, .6, (-1) ** j * .3)
    put(fxs, T_['fine'], boom, 1.0), fx('esulta', T_['fine'] + .05, .4), fx('vittoria', T_['fine'], .4)
    for i, b in enumerate(BATT):
        with wave.open(str(QUI / f'Voce/storia/{i:02d}.wav')) as f:
            y = np.frombuffer(f.readframes(f.getnframes()), '<i2') / 32768
        y = np.interp(np.arange(0, len(y) / 24000, 1 / SR), np.arange(len(y)) / 24000, y)
        y = z.highpass(y, 110)
        put(vox, b['t'], np.tanh(y * 1.7) * .75)
    x = (vox * 1.1 + fxs * .62)[:, :n]
    x[:, -int(.3 * SR):] *= np.linspace(1, 0, int(.3 * SR))
    x = np.tanh(x * 1.05)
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
    ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-i', str(suoni), '-c:v', 'libx264', '-preset', 'fast', '-crf', '21', '-maxrate', '14M', '-bufsize', '24M', '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-vf', 'scale=out_color_matrix=bt709', '-af', 'loudnorm=I=-15:TP=-2:LRA=9', '-ar', '44100', '-c:a', 'aac', '-b:a', '256k', '-shortest', '-movflags', '+faststart', str(out)], stdin=subprocess.PIPE)
    with Pool(4) as p:
        for b in p.imap(pezzo, ((cart, f) for f in range(tot)), chunksize=4):
            ff.stdin.write(b)
    ff.stdin.close()
    ff.wait()
    suoni.unlink()
    print('durata', round(FINE, 2), 'fotogrammi', tot)
