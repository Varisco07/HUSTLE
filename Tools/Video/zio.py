"""Copione di "My uncle's notes": voce a piena qualita' e tempi parola per parola.

python zio.py cartella_kokoro_fp32   ->  Voce/zio/NN.wav e tempi.json
Niente vocoder: Kokoro fp32 legge piu' lento e il ricampionamento alza insieme tono e timbro, quindi resta pulita.
La voce e' una miscela di due voci sintetiche, non imita nessuno.
"""
import json, pathlib, re, sys, wave
import numpy as np
from fractions import Fraction
from scipy.signal import resample_poly
QUI, FS = pathlib.Path(__file__).resolve().parent, 24000
MISTO, SU = {'af_heart': .65, 'am_puck': .35}, 1.5
# inquadratura, battuta, velocita', pausa dopo
B = [
    ('perso', 'In this game, my uncle lost the whole city in one night.', 1.12, .14),
    ('sparito', 'And then, he disappeared.', 1.02, .22),
    ('grotta', 'All he left me was a cave, and his debt.', 1.10, .22),
    ('biglietto', 'But last week, I found a note.', 1.08, .12),
    ('nota1', "It said, don't look for me.", 1.04, .22),
    ('cerca', 'So obviously, I looked for him.', 1.10, .20),
    ('coppe', 'By day, I ran the cup game on the street.', 1.12, .10),
    ('retro', 'By night, my friends ran a casino behind a laundromat.', 1.14, .14),
    ('bruni', 'The inspector came in every single day.', 1.10, .08),
    ('rumore', 'I told her the noise was the dryer.', 1.08, .26),
    ('molo', 'Then I found another note, down at the docks.', 1.12, .10),
    ('nota2', 'People who disappear are never far from home.', 1.02, .24),
    ('chiedi', 'So I asked everyone. Nobody knew anything.', 1.10, .20),
    ('ultimo', 'The last note was right outside the Royal.', 1.08, .14),
    ('nota3', "I didn't lose that night. I paid, to buy you time.", .98, .42),
    ('gelato', 'I was so tired, I just stopped for ice cream.', 1.06, .14),
    ('cono', 'The guy gave me pistachio. My favorite.', 1.06, .30),
    ('dubbio', 'But I never told him that.', .98, .50),
    ('zio', 'He was there, the whole time.', .98, .40),
    ('fine', 'Hustle. Coming soon to PC. How many times did you see him?', 1.08, 1.1)]


class Voce:
    def __init__(self, base):
        import onnxruntime as ort
        from kokoro_onnx.tokenizer import Tokenizer
        base = pathlib.Path(base)
        self.tok, self.ses = Tokenizer(), ort.InferenceSession(str(base / 'k.onnx'))
        self.v = sum(np.fromfile(base / f'voci/{n}.bin', np.float32).reshape(-1, 1, 256) * w for n, w in MISTO.items()).astype(np.float32)

    def leggi(self, testo, vel):
        k = 2 ** (SU / 12)
        t = self.tok.tokenize(self.tok.phonemize(testo, 'en-us'))
        y = self.ses.run(None, {'input_ids': np.array([[0, *t, 0]], np.int64), 'style': self.v[len(t)], 'speed': np.array([vel / k], np.float32)})[0].squeeze()
        f = Fraction(1 / k).limit_denominator(80)
        y = resample_poly(y.astype(np.float64), f.numerator, f.denominator)
        n = np.where(np.abs(y) > .008)[0]
        y = y[max(0, n[0] - 400):n[-1] + 1400]
        y[:200] *= np.linspace(0, 1, 200)
        y[-900:] *= np.linspace(1, 0, 900)
        return y


def finitura(y):
    """Da studio: via il rimbombo, un filo di presenza e un compressore dolce. Stesso livello per ogni battuta."""
    from scipy.signal import butter, sosfiltfilt
    y = sosfiltfilt(butter(2, 95, 'high', fs=FS, output='sos'), y)
    y = y + .18 * sosfiltfilt(butter(2, (2500, 6500), 'band', fs=FS, output='sos'), y)
    env = np.sqrt(np.convolve(y * y, np.ones(480) / 480, 'same') + 1e-9)
    voc = env > env.max() * .12
    ref = np.sqrt((env[voc] ** 2).mean())
    g = np.minimum(1.6, (ref / np.maximum(env, ref * .3)) ** .4)
    y = y * np.convolve(g, np.ones(960) / 960, 'same')
    y *= .16 / np.sqrt((y[voc] ** 2).mean())
    return y / max(1, np.abs(y).max() / .97)


def allinea(y, testo):
    """Inizio e fine di ogni parola misurati sull'audio."""
    from pocketsphinx import Decoder
    ws = testo.split()
    pul = [re.sub(r"[^a-z']", '', w.lower()) for w in ws]
    d = Decoder(lm=None, bestpath=False, loglevel='FATAL')
    pcm = (resample_poly(y, 2, 3) * 30000).clip(-32000, 32000).astype('<i2').tobytes()
    d.set_align_text(' '.join('p c' if w == 'pc' else w for w in pul))
    d.start_utt(), d.process_raw(pcm, full_utt=True), d.end_utt()
    seg = [(s.word, s.start_frame / 100, s.end_frame / 100) for s in d.seg() if s.word[0] not in '<[']
    out, i = [], 0
    for w, p in zip(ws, pul):
        n = 2 if p == 'pc' else 1
        out.append((w, seg[i][1], seg[i + n - 1][2]))
        i += n
    assert i == len(seg)
    return out


if __name__ == '__main__':
    V = Voce(sys.argv[1])
    d = QUI / 'Voce/zio'
    d.mkdir(parents=True, exist_ok=True)
    t, out = .12, []
    for i, (scena, testo, vel, dopo) in enumerate(B):
        y = finitura(V.leggi(testo, vel))
        with wave.open(str(d / f'{i:02d}.wav'), 'wb') as f:
            f.setnchannels(1), f.setsampwidth(2), f.setframerate(FS)
            f.writeframes((y * 32767).astype('<i2').tobytes())
        out.append(dict(scena=scena, testo=testo, t=round(t, 3), d=round(len(y) / FS, 3), parole=[[w, round(t + a, 3), round(t + b, 3)] for w, a, b in allinea(y, testo)]))
        t += len(y) / FS + dopo
        print(scena, out[-1]['t'], out[-1]['d'])
    (d / 'tempi.json').write_text(json.dumps(dict(fine=round(t, 3), battute=out), indent=1))
    print('durata', round(t, 2))
