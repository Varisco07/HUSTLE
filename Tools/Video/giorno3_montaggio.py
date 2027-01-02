"""Day 3: sopra la partita vera, sotto il croupier, in mezzo le parole. Apertura e chiusura a tutto schermo.

python giorno3_montaggio.py cartella_partita cartella_citta uscita.mp4 [--audio solo.wav] [--fogli t,t,t foglio.jpg]
"""
import json, math as m, pathlib, subprocess, sys, wave
import numpy as np
from PIL import Image, ImageDraw
from giorno1_montaggio import ROOT, QUI, SUONI, W, H, SR, BIANCO, GIALLO, ROSSO, scritta, carica, filtro, font
FPS, FINE, TAGLIO = 30, 31.7, 860
TUTTO = json.loads((QUI / 'Voce/giorno3/tempi.json').read_text())
V = {}
for b in TUTTO:
    for p, q in b['parole']:
        V.setdefault((b['n'], p.strip('.,!?').lower()), q)
CAMBIO, TAZZE, FINALE = V['l2', 'yesterday'] - .08, V['l3', 'real'] - .08, V['mamma', 'deal'] - .42
EVID = set('3 casino mom out rent dealer gameplay street cups ball picks one deal cash laundromat back cards blackjack bucks tips roulette spin bets places palace four'.split())
UNITI = {('l1', 'casino'), ('l1', 'kicks'), ('l2', 'the'), ('l3', 'three'), ('l3', 'one'), ('l4', 'the'), ('l6', '40'), ('l7', 'no'), ('l7', 'more'), ('mamma', 'deal'), ('mamma', 'me'), ('l9', 'day'), ('l5', 'the'), ('l5', 'a'), ('l5', 'in'), ('l4', 'wrong'), ('l6', 'dealer'), ('l7', 'spin')}
ROSSI = ('THE RENT', 'THE WRONG ONE?', 'DEAL ME IN!')
DICE = {'40': '$40', 'four?': '4?'}


def gruppi():
    out = []
    for b in TUTTO:
        g, pp = [], b['parole']
        for k, (p, q) in enumerate(pp):
            fine = pp[k + 1][1] if k + 1 < len(pp) else b['fine'] + .14
            g.append((p, q))
            n = len(' '.join(x for x, _ in g))
            pross = len(pp[k + 1][0]) if k + 1 < len(pp) else 99
            pu = p.strip('.,!?').lower()
            if (b['n'], pu) in UNITI and k + 1 < len(pp):
                continue
            if p[-1] in '.,!?' or len(g) == 3 or n + pross > 12 or pu in EVID:
                te = ' '.join(DICE.get(x, x).strip('.,') for x, _ in g).upper()
                te = te.replace('THE WRONG ONE', 'THE WRONG ONE?').replace('ROULETTE', 'ROULETTE?')
                out.append((g[0][1], fine, te + '!' * (b['n'] == 'mamma'), any(x.strip('.,!?').lower() in EVID for x, _ in g), b['n']))
                g = []
    return [(a, min(b_, c[0]) if c else b_, *r) for (a, b_, *r), c in zip(out, out[1:] + [None])]


GR = gruppi()


def meta_(t):
    return t < CAMBIO - .001 or TAZZE - .001 <= t < FINALE - .001


def targhetta(im, t):
    """Dice chiaro che sopra si gioca davvero."""
    te, f = 'REAL GAMEPLAY', font(34)
    w = int(f.getlength(te)) + 92
    q = Image.new('RGBA', (w, 62), (0, 0, 0, 0))
    d = ImageDraw.Draw(q)
    d.rounded_rectangle((0, 0, w - 1, 61), 31, fill=(12, 12, 16, 205))
    d.ellipse((22, 21, 42, 41), fill=(255, 64, 52, 255 if t % 1 < .6 else 90))
    d.text((56, 31), te, font=f, anchor='lm', fill=(255, 255, 255, 255))
    im.paste(q, (36, 150), q)


def quadro(pa, ci, f, prova=False):
    t = f / FPS

    def prendi(c):
        p = c / f'{f:04d}.jpg'
        if prova and not p.exists():
            p = min(c.glob('*.jpg'), key=lambda q: abs(int(q.stem) - f))
        return Image.open(p).convert('RGB')
    if meta_(t):
        im = Image.new('RGB', (W, H))
        im.paste(prendi(ci).resize((W, H - TAGLIO), Image.LANCZOS), (0, TAGLIO))
        im.paste(prendi(pa), (0, 0))
        ImageDraw.Draw(im).rectangle((0, TAGLIO - 5, W, TAGLIO + 4), fill=(14, 14, 18))
        targhetta(im, t)
    else:
        im = prendi(ci)
        im = im if im.size == (W, H) else im.resize((W, H), Image.LANCZOS)
    for a, b, te, forte, n in GR:
        if a - .03 <= t < b - .03:
            u = t - a + .03
            urlo = n == 'mamma'
            sc = (1 + .16 * m.exp(-u * 22)) if u < .4 else 1
            scritta(im, te, TAGLIO if meta_(t) else 1450, 150 if urlo else 112 if forte else 100, ROSSO if te in ROSSI else GIALLO if forte else BIANCO, sc, 3 * m.sin(t * 40) if urlo else 0)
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
    # --- apertura: la fiche rimbalza fra le mani, spunta la mamma
    for i in range(4):
        t = .12 + .62 * i
        if t < w['l1', 'kicks']:
            tic(t, 2100, .35), soffio(t, .16, .10), tic(t + .5, 1800, .3)
    fx('carta', .1, .5), fx('carta', .5, .4), fx('roulette', .90, .38, dur=.95), fx('moneta', 2.0, .3), fiche(2.0, 8, .05, .14)
    soffio(w['l1', 'mom'] - .25, .25, .3), botto(w['l1', 'mom'] - .02, .6), fx('tocco', w['l1', 'kicks'] + .3, .4)
    # --- le mani nei capelli, poi il cambio d'abito
    fx('delusione', w['l2', 'rent'] - .05, .28, dur=1.)
    D_ = w['l2', 'dealer'] + .06
    fischio(D_ - .30, .30, 300, 1300, .10), soffio(D_ - .28, .4, .35), botto(D_ + .04, 1.1), fx('vittoria', D_ + .02, .26, dur=1.1)
    for i in range(12):
        fx('carta', D_ + .05 + .045 * i, .22, rng.uniform(-.6, .6), rng.uniform(.9, 1.3))
    # --- i tre bicchieri
    pop(w['l3', 'real'] - .02, 520), pop(w['l3', 'gameplay'], 660, .3), soffio(w['l3', 'you'] - .12, .25, .25), fx('clacson', w['l3', 'street'], .16, -.5)
    for i in range(3):
        fx('bicchiere', w['l3', 'three'] + .10 + .13 * i, .42, (i - 1) * .4, 1 + .08 * i)
    pop(w['l3', 'one'], 700, .3), tic(w['l3', 'ball'], 1500, .4)
    for i in range(4):
        fx('striscio', w['l3', 'ball'] + .30 + .165 * i, .26, (-1) ** i * .3, 1.2, .2)
    fx('bicchiere', w['l4', 'wrong'], .5), fx('delusione', w['l4', 'wrong'] + .04, .18, dur=.5)
    fx('bicchiere', w['l4', 'keep'] - .05, .5, .3, 1.1), fx('cassa', w['l4', 'cash'] - .05, .45), fx('moneta', w['l4', 'cash'] + .05, .3), fiche(w['l4', 'cash'], 9, .035, .2)
    # --- la lavanderia e il retro
    soffio(w['l5', 'then'] - .15, .3, .3), fx('striscio', w['l5', 'buy'], .35, dur=.4), fiche(w['l5', 'buy'], 14, .025, .2), fx('cassa', w['l5', 'laundromat'] + .1, .38)
    fx('porta', w['l5', 'because'] - .05, .45), soffio(w['l5', 'because'] - .1, .3, .25), fx('slot', w['l5', 'casino'] + .05, .30, dur=1.1)
    # --- le carte
    soffio(w['l6', 'now'] - .14, .25, .3)
    for i in range(6):
        fx('carta', w['l6', 'deal'] - .12 + .205 * i, .6, (-.5, 0, .5)[i % 3], rng.uniform(.95, 1.15))
    B_ = w['l6', 'blackjack']
    fx('carta', B_ - .15, .5), botto(B_, .9), fx('livello', B_, .24, dur=1.), fx('cassa', w['l6', '40'] - .02, .45), fiche(w['l6', '40'], 30, .035, .2), fx('moneta', w['l6', 'tips'], .32), fx('striscio', w['l6', 'tips'] + .22, .3, dur=.4), fiche(w['l6', 'tips'] + .2, 16, .025, .2)
    # --- la roulette
    soffio(w['l7', 'roulette'] - .18, .25, .3), pop(w['l7', 'roulette'], 480, .3), soffio(w['l7', 'spin'] - .1, .25, .3), fx('roulette', w['l7', 'spin'] + .05, .45, dur=w['l8', 'and'] - w['l7', 'spin'] - .15), botto(w['l7', 'no'], .6), soffio(w['l7', 'no'] - .02, .3, .25)
    # --- una pila per locale, poi il palazzo
    for i, t in enumerate((w['l8', 'buying'] - .22, w['l8', 'buying'], w['l8', 'places'], w['l8', 'until'], w['l8', 'own'] - .05)):
        fiche(t - .12, 7 + 2 * i, .012, .2), pop(t, 380 + 80 * i, .3), fx('cassa', t, .16 + .03 * i, 0, 1 + .05 * i, .5)
    P_ = w['l8', 'palace'] + .02
    soffio(P_ - .25, .35, .35), botto(P_ + .04, 1.3), fx('esulta', P_, .32, dur=1.0), fiche(P_ + .1, 36, .028, .2)
    # --- la mamma
    M_ = w['mamma', 'deal']
    graffio(FINALE, .34), soffio(FINALE, .35, .3)
    for i in range(3):
        fx(f'passo{i}', FINALE + .05 + .12 * i, .4, .5)
    for q, g_ in (('deal', 1.3), ('me', .5), ('in', 1.2)):
        botto(w['mamma', q] + .02, g_), fx('urto', w['mamma', q] + .02, .3 * g_), fiche(w['mamma', q] + .04, 8, .02, .16)
    for i in range(5):
        fx('striscio', w['l9', 'what'] + .10 + .10 * i, .20, .3, 1.1, .2), fiche(w['l9', 'what'] + .15 + .11 * i, 5, .03, .14, 2300)
    pop(w['l9', 'day'] - .05, 620, .35), botto(FINE - .22, .9)

    def base_(nome, a, b, g, da=0.):
        y = carica(SUONI / f'{nome}.ogg')
        y = y / np.sqrt((y ** 2).mean()) * .1
        y = y[:, int(da * SR):int((da + b - a) * SR)].copy()
        r = int(.04 * SR)
        y[:, :r] *= np.linspace(0, 1, r)
        y[:, -r:] *= np.linspace(1, 0, r)
        put(mu, a, y, g)
    base_('musica_fuga', 0, CAMBIO, .80, 4)
    base_('musica_grotta', CAMBIO, D_ - .30, .50, 3)
    base_('musica_casino', D_, FINALE, .98, 3)
    base_('musica_fuga', w['l9', 'so'] - .12, FINE - .1, .9, 8)
    for b in TUTTO:
        y = carica(QUI / f'Voce/giorno3/{b["n"]}.wav')[0]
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
