"""Day 1: editor + gioco, sottotitoli a parola, cursore, voce vicina, suoni e musica del gioco.

python giorno1_montaggio.py cartella_editor cartella_citta uscita.mp4 [--audio solo.wav] [--fogli t,t,t foglio.jpg]
"""
import json, math as m, pathlib, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
ROOT = pathlib.Path(__file__).resolve().parents[2]
QUI = pathlib.Path(__file__).parent
SUONI = next(ROOT.glob('Assets/**/moneta.ogg')).parent
W, H, FPS, SR = 1080, 1920, 24, 48000
TUTTO = json.loads((QUI / 'Voce/giorno1/tempi.json').read_text())
V = {}
for b in TUTTO:
    for p, q in b['parole']:
        V.setdefault((b['n'], p.strip('.,!?').lower()), q)
FINE = 33.0
DA, A = 3.70, V['l7', 'into'] - .02
BIANCO, GIALLO, ROSSO, NERO = (255, 255, 255), (255, 226, 20), (255, 64, 52), (0, 0, 0)
EVID = set('1 casino mom job character cube head body legs nose bigger perfect hoodie beanie $0 animate almost city box cups die win eat tonight customers cops illegal afford'.split())
UNITI = {('l1', 'casino'), ('l6', 'animate'), ('l9', 'eat'), ('mamma', 'get')}            # parole che restano con la successiva
FONT = str(QUI / 'Fonts/Montserrat.ttf')
_f = {}


def font(c):
    if c not in _f:
        _f[c] = ImageFont.truetype(FONT, c)
        _f[c].set_variation_by_axes([900])
    return _f[c]


def gruppi():
    """Una, due o tre parole alla volta; chi finisce con un segno chiude il gruppo."""
    out = []
    for b in TUTTO:
        g = []
        for k, (p, q) in enumerate(b['parole']):
            fine = b['parole'][k + 1][1] if k + 1 < len(b['parole']) else b['fine'] + .12
            g.append((p, q))
            n = len(' '.join(x for x, _ in g))
            pross = len(b['parole'][k + 1][0]) if k + 1 < len(b['parole']) else 99
            if (b['n'], p.strip('.,!?').lower()) in UNITI:
                continue
            if p[-1] in '.,!?' or p == 'wrong' or len(g) == 3 or n + pross > 12 or p.strip('.,!?').lower() in EVID and p != '1':
                testo = ' '.join(x for x, _ in g).upper().rstrip('.,')
                testo = testo.replace('REAL JOB?', 'REAL JOB')
                testo = 'GET A JOB!' if b['n'] == 'mamma' else testo
                forte = b['n'] == 'l11' and 'TWO' in testo or g[-1][0].strip('.,!?').lower() in EVID
                out.append([g[0][1], fine, testo, forte, b['n']])
                g = []
    return out


GR = gruppi()


def scritta(im, testo, cy, corpo, colore, scala=1., giro=0.):
    f = font(corpo)
    while f.getlength(testo) > 960:
        corpo -= 4
        f = font(corpo)
    w = int(f.getlength(testo)) + 80
    h = corpo * 2
    q = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(q)
    sp = max(8, corpo // 8)
    d.text((w / 2, h / 2 + 6), testo, font=f, anchor='mm', fill=NERO, stroke_width=sp, stroke_fill=NERO)
    d.text((w / 2, h / 2), testo, font=f, anchor='mm', fill=colore, stroke_width=sp, stroke_fill=NERO)
    if abs(scala - 1) > .004 or giro:
        q = q.rotate(giro, resample=Image.BICUBIC, expand=True).resize((max(1, int(w * scala)), max(1, int(h * scala))), Image.LANCZOS)
    im.paste(q, (int(W / 2 - q.width / 2), int(cy - q.height / 2)), q)


def naso(t):
    """Stessi valori del cursore in giorno1_editor.py."""
    T_NO, T_G = V['l4', 'nah'], V['l4', 'bigger']
    s = lambda a, b: (lambda x: x * x * (3 - 2 * x))(min(1, max(0, (t - a) / (b - a))))
    return min(1, .28 + s(T_NO + .28, T_G + .05) * .30 + s(T_G + .08, T_G + .42) * .42)


PANX0, PANX1, PANY = 702, 1048, 307
K_MOUSE = [(DA, 300, 560), (DA + .35, 420, 620), (V['l2', 'start'], 690, 880), (V['l2', 'cube'] - .12, 585, 800), (V['l2', 'cube'] + .3, 590, 790), (V['l3', 'head'] - .1, 500, 700), (V['l3', 'body'], 640, 900), (V['l3', 'legs'], 560, 1120), (V['l3', 'nose'], 650, 800), (V['l4', 'nah'] + .02, 760, 560),
           (V['l4', 'nah'] + .24, PANX0 + .28 * (PANX1 - PANX0), PANY), (V['l4b', 'perfect'] + .3, PANX1 - 4, PANY + 2), (V['l5', 'then'] + .1, 800, 700), (V['l5', 'hoodie'], 600, 980), (V['l5', 'beanie'], 620, 560), (V['l6', 'now'] - .1, 420, 1500), (V['l6', 'now'] + .2, 244, 1762), (V['l6', 'animate'] - .05, 244, 1762), (V['l6b', 'almost'], 820, 700), (V['l6b', 'almost'] + .6, 244, 1762), (A, 300, 1500)]


def cursore(im, t):
    for (a, x0, y0), (b, x1, y1) in zip(K_MOUSE, K_MOUSE[1:]):
        if a <= t <= b:
            u = (t - a) / (b - a)
            u = u * u * (3 - 2 * u)
            x, y = x0 + (x1 - x0) * u, y0 + (y1 - y0) * u + 14 * m.sin(m.pi * u)
            break
    else:
        return
    if V['l4', 'nah'] + .24 < t < V['l4b', 'perfect'] + .3:
        x, y = PANX0 + naso(t) * (PANX1 - PANX0), PANY
    p = [(0, 0), (0, 46), (11, 37), (19, 55), (28, 51), (20, 34), (34, 33)]
    q = Image.new('RGBA', (160, 240), (0, 0, 0, 0))
    d = ImageDraw.Draw(q)
    pp = [(20 + a * 4, 12 + b_ * 4 - 0) for a, b_ in p]
    d.polygon([(a, b_) for a, b_ in pp], fill=(20, 20, 20, 255), outline=(255, 255, 255, 255), width=9)
    q = q.resize((52, 78), Image.LANCZOS)
    im.paste(q, (int(x - 6), int(y - 4)), q)


EFF = [('botto', .0)]


def quadro(ed, ci, f, prova=False):
    t = f / FPS
    dentro = round(DA * FPS) <= f < round(A * FPS)
    c = ed if dentro else ci
    p = c / f'{f:04d}.jpg'
    if prova and not p.exists():
        vicini = sorted(c.glob('*.jpg'), key=lambda q: abs(int(q.stem) - f))
        p = vicini[0]
    im = Image.open(p).convert('RGB')
    if dentro:
        im = im.crop((0, 0, 1080, 1920))
        cursore(im, t)
        # il pannello si ingrandisce mentre si trascina il cursore del naso
        s = lambda a, b: (lambda x: x * x * (3 - 2 * x))(min(1, max(0, (t - a) / (b - a))))
        z = s(V['l4', 'nah'] + .02, V['l4', 'nah'] + .22) - s(V['l4b', 'perfect'] + .42, V['l4b', 'perfect'] + .58)
        if z > .02:
            k = 1 + 1.02 * z
            q = im.crop((690, 160, 1066, 372))
            q = q.resize((int(376 * k), int(212 * k)), Image.LANCZOS)
            b_ = Image.new('RGB', (q.width + 12, q.height + 12), BIANCO)
            b_.paste(q, (6, 6))
            im.paste(b_, (1070 - b_.width, 160))
        if im.size != (W, H):
            im = im.resize((W, H), Image.LANCZOS)
    elif im.size != (W, H):
        im = im.resize((W, H), Image.LANCZOS)
    for a, b, testo, forte, n in GR:
        if a - .03 <= t < b - .03:
            u = t - a + .03
            urlo = n == 'mamma'
            sc = (1 + .16 * m.exp(-u * 22)) if u < .4 else 1
            corpo = 150 if urlo else 112 if forte else 100
            col = ROSSO if urlo or testo in ('COPS', 'ILLEGAL', 'AND $0') else GIALLO if forte else BIANCO
            # sul tavolo i bicchieri e il dado devono restare liberi: la scritta scende
            scritta(im, testo, 1520 if 20.6 < t < 24.95 else 1330, corpo, col, sc, 3 * m.sin(t * 40) if urlo else 0)
    return im


def carica(p, sr=SR):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', str(p), '-f', 'f32le', '-ac', '2', '-ar', str(sr), '-'], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).reshape(-1, 2).T.astype(np.float64)


def filtro(y, lo=None, hi=None):
    F = np.fft.rfft(y, axis=-1)
    q = np.fft.rfftfreq(y.shape[-1], 1 / SR)
    g = np.ones_like(q)
    if lo:
        g *= 1 / np.sqrt(1 + (lo / np.maximum(q, 1)) ** 6)
    if hi:
        g *= 1 / np.sqrt(1 + (q / hi) ** 6)
    return np.fft.irfft(F * g, y.shape[-1], axis=-1)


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
        y = cache.setdefault(nome, carica(next((ROOT / 'Assets').rglob(f'{nome}.ogg'))))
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

    def clic(t, g=.2):
        c = asse(.03)
        y = filtro(rng.standard_normal(len(c)), 1800, 7000) * np.exp(-c * 260)
        put(fx_, t, y, g), put(fx_, t + .07, y, g * .6)

    def soffio(t, d=.22, g=.16):
        c = asse(d)
        put(fx_, t, filtro(rng.standard_normal(len(c)), 500, 5000) * np.sin(np.pi * c / d) ** 2, g)

    def botto(t, g=.9):
        c = asse(.7)
        put(fx_, t, np.sin(2 * np.pi * np.cumsum(48 + 110 * np.exp(-c * 30)) / SR) * np.exp(-c * 6) + .4 * filtro(rng.standard_normal(len(c)), 100, 1600) * np.exp(-c * 30), g)

    def boing(t, d=.5, f0=170, f1=520, g=.25):
        c = asse(d)
        f = f0 + (f1 - f0) * (c / d) ** 1.5
        f = f * (1 + .06 * np.sin(2 * np.pi * 17 * c))
        y = np.sin(2 * np.pi * np.cumsum(f) / SR)
        put(fx_, t, np.tanh(1.6 * (y + .35 * np.sin(4 * np.pi * np.cumsum(f) / SR))) * np.minimum(1, c * 60) * np.minimum(1, (d - c) * 14), g)
    w = V
    # --- apertura: inseguimento
    fx('sirena', 0, .30, dur=1.75), botto(0, .5), fx('fiches', .05, .4) if (SUONI / 'fiches.ogg').exists() else fx('moneta', .05, .4)
    for i in range(9):
        fx('moneta', .1 + i * .17, .16, (-1) ** i * .4, .9 + .06 * (i % 4))
    fx('bruni_rabbia0', w['l1', 'before'] - .0, .15), fx('bruni_rabbia1', w['l1', 'makes'] + .35, .15)
    # --- editor
    soffio(DA - .1), pop(DA + .12, 300), clic(w['l2', 'cube'] - .1), pop(w['l2', 'cube'], 380), clic(w['l2', 'cube'] + .28, .14)
    for p, f in (('head', 420), ('body', 360), ('legs', 320), ('nose', 560)):
        clic(w['l3', p] - .05, .12), pop(w['l3', p], f)
    clic(w['l4', 'nah'] + .24), boing(w['l4', 'nah'] + .28, w['l4', 'bigger'] + .42 - w['l4', 'nah'] - .28)
    clic(w['l4b', 'perfect'] + .0, .15), soffio(w['l5', 'then'] - .05)
    pop(w['l5', 'hoodie'], 300, .4), pop(w['l5', 'beanie'] + .16, 240, .4), botto(w['l5', 'beanie'] + .16, .22)
    fx('delusione', w['l5', '$0'] + .15, .22, dur=.9)
    clic(w['l6', 'now'] + .2)
    for i in range(7):
        boing(w['l6', 'animate'] + .05 + i * .17, .15, 260 + 90 * (i % 3), 620 - 110 * (i % 2), .12)
    pop(w['l6b', 'almost'] - .22, 700, .3), clic(w['l6b', 'almost'] + .58)
    # --- citta'
    soffio(A - .05, .5, .3), botto(A + .42, .9), fx('m0_sorpresa0', A + .05, .25)
    fx('m0_triste0', w['l8', 'afford'] + .3, .0)
    botto(w['l8', 'box'] - .2, .55)
    for i in range(3):
        fx('bicchiere', w['l8', 'cups'] - .06 + .09 * i, .5, (i - 1) * .3)
    fx('dado', w['l8', 'die'] + .02, .6)
    t0 = w['l9', 'guess'] - .2
    for i, d in enumerate((.12, .36, .58)):
        fx('bicchiere', t0 + d, .30, (-1) ** i * .3, 1.1)
    fx('moneta', w['l9', 'win'] - .02, .6), fx('m1_allegro0', w['l9', 'win'] + .05, .16)
    for i in range(4):
        fx('bicchiere', w['l9', 'win'] + .36 + i * .14, .26, (-1) ** i * .3, 1.2)
    fx('delusione', w['l9', 'wrong'] + .05, .22, dur=.7)
    for i in range(4):
        fx('moneta', w['l9', 'eat'] - .05 + i * .06, .28, .2, 1 + .08 * i)
    for i in range(6):
        pop(w['l10', 'added'] + .02 + i * .075, 360 + 50 * i, .24)
    fx('esulta', w['l10', 'customers'] - .15, .32, dur=1.3)
    botto(w['l10', 'cops'] - .04, .6), fx('sirena', w['l10', 'cops'] - .02, .22, dur=.62)
    botto(w['l10b', 'illegal'] + .02, 1.0)
    fx('sirena', w['l10b', 'illegal'] + .72, .30, dur=2.1), soffio(w['l10b', 'illegal'] + .62, .3, .3)
    for i in range(10):
        fx('moneta', w['l11', 'tell'] + i * .15, .13, (-1) ** i * .4, .9 + .06 * (i % 4))
    fx('guardia_rabbia0', w['l11', 'tell'] - .3, .16)
    botto(w['mamma', 'get'] - .05, 1.1)
    # --- musica del gioco, bassa: fuga, giorno, silenzio, fuga
    def base_(nome, a, b, g, da=0.):
        y = carica(SUONI / f'{nome}.ogg')
        y = y / np.sqrt((y ** 2).mean()) * .1
        y = y[:, int(da * SR):int((da + b - a) * SR)].copy()
        r = int(.04 * SR)
        y[:, :r] *= np.linspace(0, 1, r)
        y[:, -r:] *= np.linspace(1, 0, r)
        put(mu, a, y, g)
    base_('musica_fuga', 0, w['l1', 'before'] - .05, .85, 4)
    base_('musica_giorno', DA - .02, w['l10', 'cops'] - .05, .62, 2)
    base_('musica_fuga', w['l10b', 'illegal'] + .72, w['mamma', 'get'] - .07, .95, 4)
    # --- voce: vicina, asciutta, davanti a tutto
    for b in TUTTO:
        y = carica(QUI / f'Voce/giorno1/{b["n"]}.wav')[0]
        y = filtro(y, 75)
        y = y + .30 * filtro(y, 2600, 9000) + .22 * filtro(y, 90, 240)      # presenza e corpo da microfono vicino
        e = np.sqrt(np.convolve(y * y, np.ones(960) / 960, 'same') + 1e-9)
        y = y * np.minimum(3.2, (np.maximum(e, .02) / .11) ** -.48)          # compressione
        y = np.tanh(y * 1.5 / max(.2, np.percentile(np.abs(y), 99.5))) * .62
        put(vo, b['t'], y, 1.12 if b['n'] == 'mamma' else 1.)
    vo, mu, fx_ = vo[:, :n], mu[:, :n], fx_[:, :n]
    inv = np.convolve(np.abs(vo[0]), np.ones(4800) / 4800, 'same')
    duck = 1 - .5 * np.minimum(1, inv / .06)
    mix = vo + mu * duck + fx_ * (1 - .35 * np.minimum(1, inv / .06))
    mix = np.tanh(mix * 1.05)
    import wave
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
        tt = [float(x) for x in sys.argv[i + 1].split(',')]
        q = [quadro(ed, ci, round(t * FPS), True).resize((270, 480)) for t in tt]
        col = min(8, len(q))
        fo = Image.new('RGB', (270 * col, 480 * -(-len(q) // col)))
        for k, im in enumerate(q):
            fo.paste(im, (270 * (k % col), 480 * (k // col)))
        fo.save(sys.argv[i + 2])
        sys.exit()
    wav = out.with_suffix('.wav')
    audio(wav)
    tmp = out.with_name('_' + out.name)
    p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-i', str(wav), '-af', 'loudnorm=I=-14:TP=-1.2:LRA=9', '-ar', '48000', '-c:v', 'libx264', '-preset', 'medium', '-crf', '16', '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-c:a', 'aac', '-b:a', '256k', '-movflags', '+faststart', '-t', str(FINE), str(tmp)], stdin=subprocess.PIPE)
    for f in range(round(FINE * FPS)):
        p.stdin.write(quadro(ed, ci, f).tobytes())
    p.stdin.close()
    assert p.wait() == 0
    tmp.rename(out)
    print('fatto', FINE, round(FINE * FPS))
