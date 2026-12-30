"""Musichetta originale per le cartoline: pizzicati, marimba, fischio e schiocchi, 90 battiti al minuto.

python musichetta.py uscita.wav
"""
from montaggio import *
from cartoline_montaggio import BATT as B, FINE


def main(path):
    sp = importlib.util.spec_from_file_location('score', ROOT / 'Tools/Audio/score.py')
    z = importlib.util.module_from_spec(sp)
    arg, sys.argv = sys.argv, ['score.py', 'nessuno']  # altrimenti riscrive i suoni del gioco
    try:
        sp.loader.exec_module(z)
    finally:
        sys.argv = arg
    n = int(SR * FINE)
    x = np.zeros((2, n + SR * 4))
    rng = np.random.default_rng(12)

    def put(t, y, g=1., pan=0.):
        i = int(max(0, t) * SR)
        k = min(len(y), x.shape[1] - i)
        x[0, i:i + k] += y[:k] * g * min(1, 1 - pan)
        x[1, i:i + k] += y[:k] * g * min(1, 1 + pan)

    def pizzico(no, v=1.):       # corda pizzicata, Karplus-Strong
        p = int(SR / z.hz(no))
        L = int(SR * .55)
        y = np.zeros(L)
        y[:p] = z.lowpass(rng.uniform(-1, 1, p), 5200)
        for a in range(p, L, p):
            b = min(p, L - a)
            prima = y[a - p:a]
            y[a:a + b] = (.5 * (prima + np.roll(prima, 1)) * .985)[:b]
        return y * np.exp(-np.arange(L) / SR * 5.5) * v

    def marimba(no, v=1.):
        t = np.arange(int(SR * .7)) / SR
        f = z.hz(no)
        return (np.sin(2 * np.pi * f * t) * np.exp(-t * 7) + .35 * np.sin(2 * np.pi * f * 3.93 * t) * np.exp(-t * 24) + .1 * np.sin(2 * np.pi * f * 9.2 * t) * np.exp(-t * 60)) * v * .5

    def fischio(no, d, v=1.):
        t = np.arange(int(SR * (d + .08))) / SR
        f = z.hz(no) * (1 + .006 * np.sin(2 * np.pi * 5.6 * t) * np.minimum(1, t * 5)) * (1 - .035 * np.exp(-t * 28))
        y = np.sin(2 * np.pi * np.cumsum(f) / SR) + .05 * z.band(rng.standard_normal(len(t)), 1500, 5000)
        return y * np.minimum(1, t * 30) * np.minimum(1, (d + .08 - t) * 16) * v * .22

    def schiocco(v=1.):
        t = np.arange(int(SR * .12)) / SR
        return z.band(rng.standard_normal(len(t)), 1400, 4200) * np.exp(-t * 60) * v * .8
    acc = [(48, (64, 67, 72)), (45, (64, 69, 72)), (41, (65, 69, 72)), (43, (65, 67, 71)), (48, (64, 67, 72)), (43, (65, 67, 71))]
    # melodia in ottavi: battito, nota, durata
    mel = [(0, 76, .5), (.5, 79, .5), (1, 84, .75), (2, 83, .5), (2.5, 79, .5), (3, 81, .75), (4, 76, .5), (4.5, 81, .5), (5, 84, .75), (6, 88, .5), (6.5, 86, .5), (7, 84, .75),
           (8, 81, .5), (8.5, 84, .5), (9, 89, .75), (10, 88, .5), (10.5, 86, .5), (11, 84, .5), (12, 83, .5), (12.5, 86, .5), (13, 91, 1), (14.5, 89, .25), (14.75, 88, .25), (15, 86, .75),
           (16, 84, .5), (16.5, 88, .5), (17, 91, .75), (18, 96, .75), (19, 91, .75), (20, 89, .5), (20.5, 86, .5), (21, 84, .9)]
    for c, (ba, no) in enumerate(acc):
        for q in range(4):
            t = (c * 4 + q) * B
            if t > FINE - .3:
                break
            put(t, z.bass((ba, ba + 7)[q % 2], .22, 1), .85)
            for k, nn in enumerate(no):
                put(t + B / 2 + k * .006, pizzico(nn, .9), .42, -.3 + k * .3)
            if c >= 1:
                put(t + B * .75, pizzico(no[(q + c) % 3] + 12, .6), .34, .35)
            if q % 2 and c:
                put(t, schiocco(), .55, .1)
            if c >= 2:
                put(t, z.kick(.8), .5)
                for h in (0, .5, .75):
                    put(t + h * B, z.hat(.7), .4, -.25)
            if c >= 4 and q % 2:
                put(t, z.snare(.6, True), .5)
    for p, no, d in mel:
        put(p * B, marimba(no, 1), .85, .1)
        put(p * B + .004, pizzico(no, .8), .45, -.1)
        if p >= 8:
            put(p * B, fischio(no, d * B, 1), .8, .15)
    x = x[:, :n]
    L = int(SR * .9)
    ir = z.lowpass(rng.standard_normal(L), 5000) * np.exp(-np.arange(L) / SR * 6)
    ir /= np.sqrt((ir ** 2).sum())
    x = x + np.array([np.fft.irfft(np.fft.rfft(c, n + L) * np.fft.rfft(ir, n + L), n + L)[:n] for c in x]) * .16
    f = int(.35 * SR)
    x[:, -f:] *= np.linspace(1, 0, f)
    x = np.tanh(x * 1.2 / np.percentile(np.abs(x), 99.7))
    x *= .9 / np.abs(x).max()
    with wave.open(str(path), 'wb') as w:
        w.setnchannels(2), w.setsampwidth(2), w.setframerate(SR)
        w.writeframes((x.T * 32767).astype('<i2').tobytes())


if __name__ == '__main__':
    main(sys.argv[1])
