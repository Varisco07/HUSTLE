"""Copione di "In this town... except me. HUSS!": voci e tempi, con gli HUSS a tempo di musica (125 bpm).

python huss.py cartella_kokoro_fp32   ->  Voce/huss/NN.wav, h0..h3.wav, tempi.json
"""
import json
import zio
from zio import *
BATTITO = .48
IO, BARONE = ({'af_heart': .65, 'am_puck': .35}, 1.5), ({'bm_george': .5, 'am_onyx': .5}, -1.5)
# scena, battuta (o numero di HUSS), velocita', pausa dopo, voce
B = [
    ('tutti', 'In this town, everybody goes gambling.', 1.10, .08, IO),
    ('io', 'Except me.', 1.0, .10, IO),
    ('huss1', 4),
    ('roul', "There's roulette behind the laundromat.", 1.14, .06, IO),
    ('dadi', "There's dice under the boxing gym.", 1.14, .06, IO),
    ('bruni', 'Even the inspector plays the slots.', 1.12, .08, IO),
    ('zia', 'My aunt lost a tooth playing blackjack!', 1.12, .14, IO),
    ('nome', 'Not me.', .98, .10, IO),
    ('huss2', 6),
    ('barone', 'Then the Baron came to town, with a million dollars.', 1.12, .12, IO),
    ('box', 'I put down my cardboard box.', 1.08, .08, IO),
    ('risate', 'Everybody laughed.', 1.02, .30, IO),
    ('huss3', 4),
    ('perso', 'He lost his money. He lost his hat. He lost his casino!', 1.08, .16, IO),
    ('zitti', 'The whole street went silent.', 1.0, .35, IO),
    ('come', 'How did you get so good?', .98, .25, BARONE),
    ('segreto', 'While you were gambling, I was hustling.', 1.0, .35, IO),
    ('vuoto', 'The next day, the casinos were empty.', 1.08, .14, IO),
    ('strada', 'Because everybody had a cardboard box.', 1.08, .10, IO),
    ('huss4', 6),
    ('fine', 'So now, in this town, everybody hustles.', 1.06, .12, IO),
    ('fine2', 'Except me.', .98, 1.5, IO)]


def huss(V, mix, su, soffio):
    """Un HUSS: colpo di fiato piu' la parola gridata."""
    zio.SU = su
    V.v = mix
    y = V.leggi('Huss!', 1.25)
    y = finitura(y)[:int(.40 * FS)]
    y[-1500:] *= np.linspace(1, 0, 1500)
    r = np.random.default_rng(int(soffio * 100))
    from scipy.signal import butter, sosfilt
    n = np.zeros(int(.40 * FS))
    n[:len(y)] = y
    k = np.arange(len(n)) / FS
    fiato = sosfilt(butter(2, (900, 5200), 'band', fs=FS, output='sos'), r.standard_normal(len(n)))
    n = np.tanh(1.5 * n) * .8 + fiato * (np.exp(-((k - .03) / .03) ** 2) * .22 + np.exp(-((k - .24) / .07) ** 2) * .12) * soffio
    return n / np.abs(n).max() * .9


if __name__ == '__main__':
    V = Voce(sys.argv[1])
    base = pathlib.Path(sys.argv[1])
    mix = lambda q: sum(np.fromfile(base / f'voci/{n}.bin', np.float32).reshape(-1, 1, 256) * w for n, w in q.items()).astype(np.float32)
    d = QUI / 'Voce/huss'
    d.mkdir(parents=True, exist_ok=True)

    def scrivi(nome, y):
        with wave.open(str(d / nome), 'wb') as f:
            f.setnchannels(1), f.setsampwidth(2), f.setframerate(FS), f.writeframes((np.clip(y, -1, 1) * 32767).astype('<i2').tobytes())
    for i, (q, su, so) in enumerate(((IO[0], 1.5, 1), ({'bm_george': 1}, -1, .8), ({'af_bella': 1}, 1, .9), ({'am_onyx': 1}, -2, .7))):
        scrivi(f'h{i}.wav', huss(V, mix(q), su, so))
    t, out = .08, []
    for i, b in enumerate(B):
        if len(b) == 2:
            t = np.ceil((t - .02) / BATTITO) * BATTITO         # gli HUSS cadono sul battito
            out.append(dict(scena=b[0], t=round(float(t), 3), d=b[1] * BATTITO, colpi=[round(float(t + k * BATTITO), 3) for k in range(b[1])], parole=[]))
            t += b[1] * BATTITO
            continue
        s, testo, vel, dopo, voce = b
        V.v, zio.SU = mix(voce[0]), voce[1]
        y = finitura(V.leggi(testo, vel))
        scrivi(f'{i:02d}.wav', y)
        out.append(dict(scena=s, testo=testo, t=round(float(t), 3), d=round(len(y) / FS, 3), parole=[[w, round(float(t + a), 3), round(float(t + c), 3)] for w, a, c in allinea(y, testo)]))
        t += len(y) / FS + dopo
    (d / 'tempi.json').write_text(json.dumps(dict(fine=round(float(t), 3), battute=out), indent=1))
    print('durata', round(float(t), 2), [(o['scena'], o['t'], round(o['d'], 2)) for o in out])
