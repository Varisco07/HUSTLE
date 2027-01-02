"""Day 2: editor + gioco a 30 fotogrammi, sottotitoli a parola, cursore, voce vicina, suoni e musica del gioco.

python giorno2_montaggio.py cartella_editor cartella_citta uscita.mp4 [--audio solo.wav] [--fogli t,t,t foglio.jpg]
"""
import json, math as m, pathlib, subprocess, sys, wave
import numpy as np
from PIL import Image, ImageDraw
import giorno1_montaggio as g1
from giorno1_montaggio import ROOT, QUI, SUONI, W, H, SR, BIANCO, GIALLO, ROSSO, scritta, carica, filtro
FPS, FINE = 30, 31.3
TUTTO = json.loads((QUI / 'Voce/giorno2/tempi.json').read_text())
V = {}
for b in TUTTO:
    for p, q in b['parole']:
        V.setdefault((b['n'], p.strip('.,!?').lower()), q)
DA, A = V['l2', 'yesterday'] - .08, V['l4', 'now'] - .06
DA2, A2 = V['l5', 'next'] - .05, V['l6', 'but'] - .05
STOP = V['l4b', 'stop'] + .04
EVID = set('2 casino mom out arms glued rebuilt body gaps wave dance stop chips hands fingers smooth afford roulette street red black rent wins 3'.split())
UNITI = {('l1', 'casino'), ('l1', 'kicks'), ('l2', 'glued'), ('l3', 'one'), ('l3', 'no'), ('l9', 'on'), ('mamma', 'the'), ('mamma', 'that'), ('l11', 'day')}
ROSSI = ('ON RED', 'RED', 'THE RENT!', 'THAT WAS', 'STOP')


def gruppi():
    out = []
    for b in TUTTO:
        g = []
        pp = b['parole']
        for k, (p, q) in enumerate(pp):
            fine = pp[k + 1][1] if k + 1 < len(pp) else b['fine'] + .14
            g.append((p, q))
            n = len(' '.join(x for x, _ in g))
            pross = len(pp[k + 1][0]) if k + 1 < len(pp) else 99
            pu = p.strip('.,!?').lower()
            if (b['n'], pu) in UNITI and k + 1 < len(pp):
                continue
            if p[-1] in '.,!?' or len(g) == 3 or n + pross > 12 or pu in EVID:
                te = ' '.join(x.strip('.,') for x, _ in g).upper()
                if b['n'] == 'mamma':
                    te = te.replace('RENT', 'RENT!')
                out.append((g[0][1], fine, te, any(x.strip('.,!?').lower() in EVID for x, _ in g), b['n']))
                g = []
    return [(a, min(b_, c[0]) if c else b_, *r) for (a, b_, *r), c in zip(out, out[1:] + [None])]


GR = gruppi()
MOUSE = [(DA, 300, 700), (V['l2', 'arms'], 640, 620), (V['l2', 'glued'] - .02, 760, 610), (V['l2', 'glued'] + .3, 790, 1180), (V['l3', 'so'], 520, 900), (V['l3', 'rebuilt'], 330, 760), (V['l3', 'one'] - .05, 540, 820), (V['l3', 'body'], 620, 980), (V['l3', 'no'], 700, 700), (A, 860, 1150)]
MOUSE2 = [(DA2, 420, 760), (V['l5', 'needs'] - .05, 560, 900), (V['l5', 'chips'] - .1, 640, 820), (V['l5', 'chips'] + .3, 860, 1040), (A2, 900, 1100)]


def cursore(im, t, K):
    for (a, x0, y0), (b, x1, y1) in zip(K, K[1:]):
        if a <= t <= b:
            u = (t - a) / (b - a)
            u = u * u * (3 - 2 * u)
            x, y = x0 + (x1 - x0) * u, y0 + (y1 - y0) * u + 14 * m.sin(m.pi * u)
            break
    else:
        return
    p = [(0, 0), (0, 46), (11, 37), (19, 55), (28, 51), (20, 34), (34, 33)]
    q = Image.new('RGBA', (160, 240), (0, 0, 0, 0))
    ImageDraw.Draw(q).polygon([(20 + a * 4, 12 + b_ * 4) for a, b_ in p], fill=(20, 20, 20, 255), outline=(255, 255, 255, 255), width=9)
    q = q.resize((52, 78), Image.LANCZOS)
    im.paste(q, (int(x - 6), int(y - 4)), q)


def quadro(ed, ci, f, prova=False):
    t = f / FPS
    uno, due = round(DA * FPS) <= f < round(A * FPS), round(DA2 * FPS) <= f < round(A2 * FPS)
    c = ed if uno or due else ci
    p = c / f'{f:04d}.jpg'
    if prova and not p.exists():
        p = min(c.glob('*.jpg'), key=lambda q: abs(int(q.stem) - f))
    im = Image.open(p).convert('RGB')
    if uno or due:
        im = im.crop((0, 0, 1080, 1920))
        cursore(im, t, MOUSE if uno else MOUSE2)
    if im.size != (W, H):
        im = im.resize((W, H), Image.LANCZOS)
    for a, b, te, forte, n in GR:
        if a - .03 <= t < b - .03:
            u = t - a + .03
            urlo = n == 'mamma'
            sc = (1 + .16 * m.exp(-u * 22)) if u < .4 else 1
            scritta(im, te, 1450, 150 if urlo else 112 if forte else 100, ROSSO if te in ROSSI else GIALLO if forte else BIANCO, sc, 3 * m.sin(t * 40) if urlo else 0)
    return im


def audio(uscita):
    n = int(SR * FINE)
    fx_, mu, vo = (np.zeros((2, n + SR * 12)) for _ in range(3))
    rng = np.random.default_rng(3)
    asse = lambda d: np.arange(int(SR * d)) / SR

    def put(dst, t, y, g=1., pan=0.):
        y = np.array([y, y]) if y.ndim == 1 else y
        i = int(max(0, t) * SR)
        k = min(y.shape[1], dst.shape[1] - i)
        dst[0, i:i + k] += y[0, :k] * g * min(1, 1 - pan)
        dst[1, i:i + k] += y[1, :k] * g * min(1, 1 + pan)
    cache = {}

    def fx(nome, t, g=.5, pan=0., rate=1., dur=None):
        if nome not in cache:
            cache[nome] = carica(next((ROOT / 'Assets').rglob(f'{nome}.ogg')))
        y = cache[nome]
        y = y / max(.05, np.abs(y).max())
        if rate != 1:
            i = np.arange(0, y.shape[1] - 1, rate)
            y = np.array([np.interp(i, np.arange(y.shape[1]), c) for c in y])
        if dur:
            y = y[:, :int(dur * SR)].copy()
            r = min(int(.1 * SR), y.shape[1] // 3)
            y[:, -r:] *= np.linspace(1, 0, r)
        put(fx_, t, y, g, pan)

    def pop(t, f=420, g=.34):
        c = asse(.085)
        put(fx_, t, np.sin(2 * np.pi * np.cumsum(f * (1 + 1.6 * c / .085)) / SR) * np.exp(-c * 34) * np.minimum(1, c * 900), g)

    def soffio(t, d=.22, g=.16, pan=0.):
        c = asse(d)
        put(fx_, t, filtro(rng.standard_normal(len(c)), 500, 5000) * np.sin(np.pi * c / d) ** 2, g, pan)

    def botto(t, g=.9):
        c = asse(.7)
        put(fx_, t, np.sin(2 * np.pi * np.cumsum(48 + 110 * np.exp(-c * 30)) / SR) * np.exp(-c * 6) + .4 * filtro(rng.standard_normal(len(c)), 100, 1600) * np.exp(-c * 30), g)

    def tic(t, f=2600, g=.16, pan=0.):                                      # argilla contro argilla
        c = asse(.06)
        put(fx_, t, (np.sin(2 * np.pi * f * c) + .6 * np.sin(2 * np.pi * f * 1.47 * c)) * np.exp(-c * 95) + .5 * filtro(rng.standard_normal(len(c)), 2500, 9000) * np.exp(-c * 200), g, pan)

    def fischio(t, d, f0, f1, g=.12):
        c = asse(d)
        put(fx_, t, np.sin(2 * np.pi * np.cumsum(f0 * (f1 / f0) ** (c / d)) / SR) * np.minimum(1, c * 30) * np.minimum(1, (d - c) * 40), g)

    def graffio(t, g=.3):                                                   # il disco che si ferma
        c = asse(.30)
        f = 900 * np.abs(np.sin(2 * np.pi * 4.2 * c)) + 200
        put(fx_, t, np.tanh(2 * filtro(rng.standard_normal(len(c)), 300, 3500) * (.4 + .6 * np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)))) * np.exp(-c * 5) * np.minimum(1, c * 200), g)

    def fiche(t, n_, passo, g=.14, f=2500):
        for i in range(n_):
            tic(t + i * passo * rng.uniform(.7, 1.3), f * rng.uniform(.85, 1.2), g * rng.uniform(.6, 1), rng.uniform(-.5, .5))
    w = V
    # --- apertura
    soffio(.12, .25, .3), botto(.36, .85), fiche(.37, 12, .022, .22), fiche(w['l1', 'casino'], 6, .09, .12)
    k_ = w['l1', 'kicks'] + .07
    soffio(k_ - .28, .30, .35), botto(k_, 1.1), fx('urto', k_, .5), fiche(k_ + .05, 22, .028, .18), fx('m0_sorpresa0', k_ + .03, .30, .5, 1.1), fischio(k_ + .08, .55, 500, 1500, .07)
    for i in range(3):
        soffio(k_ + .62 + i * .13, .07, .16)
    # --- editor
    gl = w['l2', 'glued'] + .05
    soffio(DA - .08), pop(w['l2', 'arms'] - .08, 300), pop(gl, 720, .4), botto(gl + .43, .45), fx('tocco', gl + .62, .2)
    soffio(w['l3', 'so'] - .2, .35, .25)
    for i in range(6):
        pop(w['l3', 'so'] - .05 + i * .03, 300 + 60 * i, .12)
    soffio(w['l3', 'one'] - .32, .32, .3), botto(w['l3', 'one'], .6), pop(w['l3', 'one'], 260, .4)
    pop(w['l3', 'no'] - .05, 520, .3), fx('livello', w['l3', 'no'], .16, dur=.9)
    # --- saluto e ballo
    for i in range(4):
        soffio(w['l4', 'wave'] - .2 + i * .2, .16, .12, (-1) ** i * .4)
    for i in range(9):
        t = w['l4', 'dance'] - .2 + i * .255
        if t < w['l4b', 'he']:
            soffio(t, .14, .10, (-1) ** i * .5)
    for i in range(7):
        soffio(w['l4b', 'he'] + .02 + .17 * i * (1 - .035 * i), .13, .16, (-1) ** i * .5)
    graffio(STOP - .02, .34)
    # --- la fiche
    soffio(DA2 - .08), pop(DA2 + .02, 300), pop(w['l5', 'needs'], 480, .4), fx('tocco', w['l5', 'needs'], .25)
    for j in range(8):
        tic(w['l5', 'chips'] + .08 + .035 * j, 2100 + 130 * j, .30), tic(w['l5', 'chips'] + .14 + .035 * j, 2300 + 130 * j, .2, .4)
    # --- gli passano attraverso
    fiche(w['l6', 'but'] + .22, 34, .055, .26, 2300)
    fx('delusione', w['l6', 'hands'] + .35, .24, dur=.9)
    # --- le dita
    d0 = w['l7', 'fingers'] - .10
    for j, f in enumerate((380, 450, 520, 600, 700)):
        pop(d0 + .05 + .075 * j, f, .32)
    oo, sm_ = w['l7b', 'ooh'], w['l7b', 'smooth']
    tic(oo - .30, 2000, .4), fx('tocco', oo - .30, .3), soffio(oo, .2, .2), fx('moneta', oo + .02, .22, 0, 1.4, .5), tic(sm_ - .02, 1900, .5), fx('tocco', sm_ - .02, .35)
    # --- il tavolo dal cielo
    T_ = w['l8', 'roulette'] + .22
    fx('delusione', w['l8', 'afford'] + .05, .16, dur=.9), soffio(w['l8', 'so'] - .05, .3, .18), fischio(T_ - .55, .52, 1500, 420, .13)
    botto(T_, 1.35), fx('urto', T_, .6), fiche(T_ + .03, 10, .04, .16), fx('clacson', w['l8', 'street'] + .05, .22, .5, 1, .7), fx('clacson', w['l8', 'street'] + .30, .14, -.5, 1.18, .5)
    # --- tutto sul rosso
    p_ = w['l9', 'everything'] + .16
    fx('striscio', p_, .4, dur=.6), fiche(p_ + .05, 26, .022, .22), botto(w['l9', 'red'], .4)
    g0, g1_ = w['l10', 'please'] - .10, w['l10b', 'black'] - .12
    fx('roulette', g0, .42, dur=g1_ - g0 + .1)
    for i in range(4):                                                      # il cuore
        t = g0 + .5 + .48 * i
        for d, g in ((0, .5), (.13, .35)):
            c = asse(.16)
            put(fx_, t + d, np.sin(2 * np.pi * 62 * c) * np.exp(-c * 22), g)
    for i in range(7):
        tic(g1_ - .62 + .62 * (1 - .72 ** i) / (1 - .72 ** 7), 3400 - 150 * i, .34)
    tic(g1_, 2200, .6), botto(w['l10b', 'black'] - .03, .5)
    b0 = w['l10b', 'black'] + .42
    tic(b0 + .36 + .28, 1800, .55), tic(b0 + .36 + .40, 2000, .3), fischio(b0 + .30, .55, 180, 320, .05)
    # --- la mamma
    for q in ('that', 'was', 'the', 'rent'):
        botto(w['mamma', q] - .02, 1.1 if q == 'rent' else .45)
    s0 = w['l11', 'tell'] - .08
    fx('sirena', s0, .26, dur=FINE - s0), soffio(s0 - .08, .3, .3), fiche(s0 + .1, 22, .1, .12)
    for i in range(13):
        fx(f'passo{i % 3}', s0 + .05 + i * .196, .26, (-1) ** i * .2)
    L_ = w['l11', 'day'] + .10
    soffio(L_ - .16, .25, .3, .4), fischio(L_, FINE - L_ - .12, 480, 1100, .07), botto(FINE - .10, 1.3), fx('urto', FINE - .10, .8)

    def base_(nome, a, b, g, da=0.):
        y = carica(SUONI / f'{nome}.ogg')
        y = y / np.sqrt((y ** 2).mean()) * .1
        y = y[:, int(da * SR):int((da + b - a) * SR)].copy()
        r = int(.04 * SR)
        y[:, :r] *= np.linspace(0, 1, r)
        y[:, -r:] *= np.linspace(1, 0, r)
        put(mu, a, y, g)
    base_('musica_fuga', 0, k_, .85, 4)
    base_('musica_giorno', DA - .02, w['l4', 'dance'] - .22, .62, 2)
    base_('musica_casino', w['l4', 'dance'] - .22, STOP, 1.15, 3)
    base_('musica_giorno', DA2, w['l6', 'hands'] + .25, .62, 12)
    base_('musica_giorno', w['l7', 'so'] - .06, w['l8', 'he'] - .1, .62, 18)
    base_('musica_giorno', T_ + .05, g0, .62, 24)
    base_('musica_fuga', s0, FINE - .1, .95, 4)
    for b in TUTTO:
        y = carica(QUI / f'Voce/giorno2/{b["n"]}.wav')[0]
        y = filtro(y, 75)
        y = y + .30 * filtro(y, 2600, 9000) + .22 * filtro(y, 90, 240)
        e = np.sqrt(np.convolve(y * y, np.ones(960) / 960, 'same') + 1e-9)
        y = y * np.minimum(3.2, (np.maximum(e, .02) / .11) ** -.48)
        y = np.tanh(y * 1.5 / max(.2, np.percentile(np.abs(y), 99.5))) * .62
        put(vo, b['t'], y, 1.12 if b['n'] == 'mamma' else 1.)
    vo, mu, fx_ = vo[:, :n], mu[:, :n], fx_[:, :n]
    inv = np.convolve(np.abs(vo[0]), np.ones(4800) / 4800, 'same')
    mix = np.tanh((vo + mu * (1 - .5 * np.minimum(1, inv / .06)) + fx_ * (1 - .35 * np.minimum(1, inv / .06))) * 1.05)
    with wave.open(str(uscita), 'wb') as q:
        q.setnchannels(2), q.setsampwidth(2), q.setframerate(SR)
        q.writeframes((np.clip(mix / max(1, np.abs(mix).max()), -1, 1).T * 32000).astype('<i2').tobytes())


if __name__ == '__main__':
    if '--audio' in sys.argv:
        audio(sys.argv[sys.argv.index('--audio') + 1])
        sys.exit()
    ed, ci, out = map(pathlib.Path, sys.argv[1:4])
    if '--fogli' in sys.argv:
        i = sys.argv.index('--fogli')
        q = [quadro(ed, ci, round(float(x) * FPS), True).resize((270, 480)) for x in sys.argv[i + 1].split(',')]
        col = min(8, len(q))
        fo = Image.new('RGB', (270 * col, 480 * -(-len(q) // col)))
        for k, im in enumerate(q):
            fo.paste(im, (270 * (k % col), 480 * (k // col)))
        fo.save(sys.argv[i + 2])
        sys.exit()
    wav, tmp = out.with_suffix('.wav'), out.with_name('_' + out.name)
    audio(wav)
    p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-i', str(wav), '-af', 'loudnorm=I=-14:TP=-1.2:LRA=9', '-ar', '48000', '-c:v', 'libx264', '-preset', 'medium', '-crf', '16', '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-c:a', 'aac', '-b:a', '256k', '-movflags', '+faststart', '-t', str(FINE), str(tmp)], stdin=subprocess.PIPE)
    for f in range(round(FINE * FPS)):
        p.stdin.write(quadro(ed, ci, f, '--prova' in sys.argv).tobytes())
    p.stdin.close()
    assert p.wait() == 0
    tmp.rename(out)
    print('fatto', FINE, round(FINE * FPS))
