"""Colonna sonora ed effetti originali di HUSTLE, sintetizzati con numpy. Uscita in Assets/Resources/City/Audio (ogg via ffmpeg)."""
import hashlib, pathlib, shutil, subprocess, sys, wave
import numpy as np
P = pathlib.Path(__file__).resolve().parents[2]
OUT = P / 'Assets/Resources/City/Audio'
SR = 44100
rng = np.random.default_rng(7)


def hz(n):
    return 440 * 2 ** ((n - 69) / 12)


def t_(s):
    return np.arange(int(SR * s)) / SR


def lowpass(x, cut):
    f = np.fft.rfft(x)
    k = np.fft.rfftfreq(len(x), 1 / SR)
    return np.fft.irfft(f / np.sqrt(1 + (k / cut) ** 6), len(x))


def highpass(x, cut):
    return x - lowpass(x, cut)


def band(x, a, b):
    return lowpass(highpass(x, a), b)


def rhodes(n, s, v=1.):
    t = t_(s + .9)
    f = hz(n)
    mod = np.sin(2 * np.pi * f * t) * (1.5 * v * np.exp(-t * 3.2) + .12)
    x = np.sin(2 * np.pi * f * t + mod) + .16 * v * np.sin(2 * np.pi * f * 7 * t) * np.exp(-t * 16)
    env = np.minimum(1, t * 220) * np.exp(-t * (1.1 + n * .008)) * np.where(t > s, np.exp(-(t - s) * 9), 1)
    return x * env * v * .3 * (1 + .12 * np.sin(2 * np.pi * 4.6 * t))


def vibes(n, s, v=1.):
    t = t_(s + 1.6)
    f = hz(n)
    x = np.sin(2 * np.pi * f * t) + .28 * np.sin(2 * np.pi * f * 4 * t) * np.exp(-t * 7) + .06 * np.sin(2 * np.pi * f * 10 * t) * np.exp(-t * 22)
    return x * np.minimum(1, t * 400) * np.exp(-t * 1.7) * (1 + .28 * np.sin(2 * np.pi * 5.4 * t)) * v * .3


def bass(n, s, v=1.):
    t = t_(s + .12)
    f = hz(n)
    x = sum(np.sin(2 * np.pi * f * k * t + k) / k ** 1.5 * np.exp(-t * (1.4 + k * 1.5)) for k in range(1, 7))
    x += .22 * lowpass(rng.standard_normal(len(t)), 900) * np.exp(-t * 60)
    return x * np.minimum(1, t * 260) * np.where(t > s, np.exp(-(t - s) * 40), 1) * v * .42


def brass(n, s, v=1.):
    t = t_(s + .1)
    f = hz(n) * (1 + .004 * np.sin(2 * np.pi * 5.2 * t) * np.minimum(1, t * 3))
    ph = 2 * np.pi * np.cumsum(f) / SR
    bright = 1.2 + 3.5 * np.minimum(1, t * 14) * np.exp(-t * 2.2)
    x = sum(np.sin(ph * k) / k * np.exp(-k / (bright * 2.4)) for k in range(1, 13))
    return x * np.minimum(1, t * 45) * np.where(t > s, np.exp(-(t - s) * 45), 1) * v * .3


def pad(notes, s, v=1.):
    t = t_(s + 1.4)
    x = sum(np.sin(2 * np.pi * hz(n) * d * t + rng.random() * 6) for n in notes for d in (.997, 1, 1.0035)) / len(notes)
    return x * np.minimum(1, t / 1.1) * np.where(t > s, np.exp(-(t - s) * 3), 1) * v * .12


def kick(v=1.):
    t = t_(.3)
    return np.sin(2 * np.pi * (48 * t + 26 * (1 - np.exp(-t * 34)) / 8)) * np.exp(-t * 13) * v * .75


def snare(v=1., brush=False):
    t = t_(.34)
    n = band(rng.standard_normal(len(t)), 1100, 8200)
    return (n * np.exp(-t * (13 if brush else 20)) * np.minimum(1, t * (55 if brush else 900)) * .3 + (0 if brush else .32) * np.sin(2 * np.pi * 188 * t) * np.exp(-t * 26)) * v


def hat(v=1., open_=False):
    t = t_(.5 if open_ else .09)
    return highpass(rng.standard_normal(len(t)), 7200) * np.exp(-t * (8 if open_ else 60)) * v * .14


def ride(v=1.):
    t = t_(1.1)
    x = sum(np.sin(2 * np.pi * f * t + f) for f in (3127, 4211, 5333, 6871, 8017)) * .0035 * np.exp(-t * 9) + highpass(rng.standard_normal(len(t)), 6500) * .06
    return x * np.exp(-t * 4.5) * v


class Track:
    def __init__(self, bpm, bars, swing=.5):
        self.beat = 60 / bpm
        self.n = int(SR * self.beat * 4 * bars)
        self.x = np.zeros((2, self.n))
        self.swing = swing

    def at(self, pos, y, pan=0., g=1.):
        """pos in quarti; le crome in levare seguono lo swing. La coda rientra dall'inizio: il giro si chiude da solo."""
        b, f = divmod(pos, 1)
        if abs(f - .5) < .01:
            f = self.swing
        i = int((b + f) * self.beat * SR) % self.n
        for c, k in ((0, np.cos((pan + 1) * np.pi / 4)), (1, np.sin((pan + 1) * np.pi / 4))):
            idx = (i + np.arange(len(y))) % self.n
            np.add.at(self.x[c], idx, y * k * g * 1.3)

    def room(self, mix=.18, size=1.6, dark=3800):
        out = []
        for c in range(2):
            ir = lowpass(rng.standard_normal(int(SR * size)), dark) * np.exp(-t_(size) * 4.2 / size * 1.6)
            ir /= np.sqrt((ir ** 2).sum())
            pad_ = np.zeros(self.n)
            pad_[:min(len(ir), self.n)] = ir[:self.n]
            out.append(np.fft.irfft(np.fft.rfft(self.x[c]) * np.fft.rfft(pad_), self.n))
        self.x = self.x + np.array(out) * mix
        return self

    def master(self, peak=.82):
        x = np.tanh(self.x * 1.25 / np.percentile(np.abs(self.x), 99.6))
        return x / np.abs(x).max() * peak


def giorno():
    """Lo-fi funk da mattina di mercato, 92 bpm."""
    T = Track(92, 32, .6)
    ch = [((50, 57, 60, 64, 65), 38), ((55, 59, 62, 65, 69), 43), ((48, 55, 59, 62, 64), 36), ((57, 61, 64, 67, 70), 33)] * 2 + [((53, 57, 60, 64, 67), 41), ((52, 58, 62, 65, 67), 40), ((50, 57, 60, 64, 65), 38), ((55, 59, 62, 65, 69), 43)] * 2
    mel = {2: [(0, 76, .5), (.5, 77, .5), (1.5, 74, 1), (3, 72, .5)], 3: [(0, 73, 1.5), (2, 76, .5), (2.5, 79, 1)], 6: [(0, 74, .5), (1, 76, .5), (1.5, 79, 1.2), (3, 76, .5)], 7: [(.5, 74, .5), (1, 72, .5), (2, 69, 1.5)],
           8: [(0, 81, 1), (1.5, 79, .5), (2, 76, 1.5)], 9: [(0, 77, .5), (.5, 76, .5), (1, 74, 1), (2.5, 72, 1)], 12: [(0, 84, 1), (1.5, 81, .5), (2, 79, .5), (2.5, 76, 1)], 13: [(0, 77, 1), (1.5, 79, .5), (2, 74, 1.5)], 15: [(1, 79, .5), (1.5, 77, .5), (2, 74, .5), (2.5, 71, 1)]}
    for b, (c, r) in enumerate(ch * 2):
        q = b * 4
        for p, l, v in ((0, 1.2, .8), (1.5, .4, .55), (2.5, 1.1, .7)):
            for i, n in enumerate(c):
                T.at(q + p + i * .012, rhodes(n, l * T.beat, v), -.25 + i * .12, .62)
        nx = ch[(b + 1) % len(ch)][1]
        for p, n, l in ((0, r, .7), (.75, r, .2), (1.5, r + 7, .45), (2, r + 12, .4), (2.5, r + 10, .4), (3.5, nx + (1 if nx < r else -1), .4)):
            T.at(q + p, bass(n, l * T.beat, .95), 0, 1.05)
        for p in () if 16 <= b < 20 else (0, 1.75, 2.5):
            T.at(q + p, kick(.95 if p == 0 else .7))
        for p in (1, 3):
            T.at(q + p, snare(.8), .05)
        for k in range(8):
            T.at(q + k / 2, hat(.55 + .4 * (k % 2 == 0), k == 7 and b % 4 == 3), .35)
        # seconda meta': il tema passa al piano, un'ottava sotto, e la batteria respira
        for p, n, l in mel.get(b if b < 16 else (b + 8) % 16, ()):
            T.at(q + p, vibes(n, l * T.beat, .8) if b < 16 else rhodes(n - 12, l * T.beat, 1.1), .3, .9)
    return T.room(.16, 1.2).master()


def notte():
    """Noir lento con contrabbasso che cammina, 72 bpm."""
    T = Track(72, 32, .66)
    ch = [((60, 63, 67, 70, 74), [36, 39, 43, 46]), ((60, 63, 67, 69, 74), [48, 46, 43, 41]), ((56, 60, 63, 67), [44, 43, 41, 39]), ((55, 59, 65, 68), [43, 47, 50, 44])] * 2 + [((53, 56, 60, 63, 67), [41, 44, 48, 51]), ((58, 62, 65, 68), [46, 50, 53, 47]), ((51, 55, 58, 62), [39, 43, 46, 50]), ((55, 59, 65, 68), [43, 41, 38, 37])] * 2
    mel = {0: [(1, 79, 1.5), (3, 77, .5), (3.5, 75, .5)], 1: [(0, 74, 2.5)], 2: [(1, 75, .5), (1.5, 77, .5), (2, 79, 1.5)], 3: [(0, 80, 1), (1.5, 79, .5), (2, 74, 2)], 5: [(1.5, 72, .5), (2, 74, .5), (2.5, 75, 1.2)], 7: [(0, 77, 1), (1, 75, .5), (1.5, 74, .5), (2, 71, 2)],
           8: [(0, 80, 1.5), (2, 84, 1.5)], 9: [(0, 82, 1), (1.5, 80, .5), (2, 77, 2)], 10: [(0, 79, 1.5), (2, 82, 1.5)], 11: [(0, 80, .5), (.5, 79, .5), (1, 77, 1), (2, 74, 2)], 13: [(1, 74, .5), (1.5, 77, .5), (2, 80, 1.5)], 14: [(0, 79, 3)]}
    for b, (c, w) in enumerate(ch * 2):
        q = b * 4
        T.at(q, pad(c, 4 * T.beat, .8), 0, .8)
        for p, l in ((.5, .3), (2.5, .9)):
            for i, n in enumerate(c):
                T.at(q + p + i * .015, rhodes(n, l * T.beat, .5), -.3 + i * .1, .5)
        for i, n in enumerate(w):
            T.at(q + i, bass(n, .92 * T.beat, .9), 0, 1.1)
        for p in (0, 1, 1.5, 2, 3, 3.5):
            T.at(q + p, ride(.8 if p in (1, 3) else .55), .4)
        for p in (1, 3):
            T.at(q + p, snare(.4, True), -.2)
        if b % 2 == 0:
            T.at(q, kick(.4))
        for p, n, l in mel.get(b if b < 16 else (b + 5) % 16, ()):
            T.at(q + p, vibes(n, l * T.beat, .95) if b < 16 else brass(n - 12, l * T.beat, .42), .15, 1)
            T.at(q + p + .02, vibes(n - 12, l * T.beat, .3), -.3, .6)
    return T.room(.34, 2.4, 3000).master(.78)


def casino():
    """Swing brillante per il Royal e Sala Fortuna, 126 bpm."""
    T = Track(126, 32, .64)
    ch = [((58, 62, 65, 67), [46, 50, 53, 55]), ((55, 59, 65, 68), [43, 47, 50, 53]), ((60, 63, 67, 70), [48, 51, 55, 54]), ((53, 57, 63, 67), [41, 45, 48, 51])] * 2 + [((51, 55, 58, 60), [39, 43, 46, 48]), ((52, 55, 58, 61), [40, 43, 46, 49]), ((53, 58, 62, 65), [41, 46, 50, 53]), ((55, 59, 65, 68), [43, 47, 50, 47]), ((60, 63, 67, 70), [48, 46, 43, 42]), ((53, 57, 63, 67), [41, 43, 45, 47]), ((58, 62, 65, 67), [46, 43, 48, 41]), ((58, 62, 65, 67), [46, 53, 50, 45])]
    riff = {0: [(0, 74, .4), (.5, 77, .4), (1.5, 79, .9), (3, 77, .4)], 1: [(.5, 74, .4), (1, 71, .8), (2.5, 68, .9)], 2: [(0, 70, .4), (.5, 72, .4), (1.5, 75, .9), (3, 74, .4)], 3: [(.5, 72, .4), (1, 69, .8), (2.5, 65, 1.1)],
            8: [(0, 79, 1.4), (2, 82, .4), (2.5, 84, 1)], 9: [(0, 82, 1.4), (2, 79, .4), (2.5, 76, 1)], 10: [(0, 77, .4), (1, 77, .4), (1.5, 79, .4), (2, 82, 1.4)], 11: [(0, 83, 1), (1.5, 80, .4), (2, 77, 1.4)], 14: [(0, 82, .4), (1, 82, .4), (2, 82, .4), (2.5, 77, .4), (3, 74, .8)], 15: [(0, 70, 1.6)]}
    for k in (0, 1, 2, 3):
        riff[k + 4] = riff[k]
    for b, (c, w) in enumerate(ch * 2):
        q = b * 4
        for i, n in enumerate(w):
            T.at(q + i, bass(n, .85 * T.beat, .9), 0, 1.05)
        for p in ((.5, 2.5) if b % 2 else (0, 1.5, 3.5)):
            for i, n in enumerate(c):
                T.at(q + p, rhodes(n + 12, .25 * T.beat, .75), -.35 + i * .1, .42)
        for p in (0, 1, 1.5, 2, 3, 3.5):
            T.at(q + p, ride(.9 if p in (1, 3) else .6), .35)
        for p in (1, 3):
            T.at(q + p, hat(.9), .3)
            T.at(q + p, snare(.45, True), 0)
        for p in (0, 2):
            T.at(q + p, kick(.5))
        if b % 4 == 3:
            for p in (2.5, 3, 3.5):
                T.at(q + p, snare(.5 + p * .06), 0)
        for p, n, l in riff.get(b if b < 16 else (b + 8) % 16, ()) if not 20 <= b < 24 else ():
            for d, g, pan in ((0, .6, .2), (-5, .34, -.25), (-9, .3, .45)):
                T.at(q + p, brass(n + d, l * T.beat, g), pan, .6)
    return T.room(.2, 1.4, 4500).master(.8)


def grotta():
    """Lobby e caverna: tappeto scuro, vibrafono rado, gocce."""
    T = Track(60, 12)
    for b, (c, r) in enumerate([((48, 55, 60, 63, 67), 36), ((44, 51, 56, 60, 63), 32), ((41, 48, 53, 56, 60), 29), ((43, 50, 55, 59, 65), 31)] * 3):
        q = b * 4
        T.at(q, pad(c, 4 * T.beat, 1.3), 0, 1)
        T.at(q, bass(r, 3 * T.beat, .5), 0, .8)
        for p, i in ((0, 4), (1.5, 2), (2.5, 3)) if b % 2 == 0 else ((.5, 4), (3, 1)):
            T.at(q + p, vibes(c[i] + 12, T.beat, .55), (-.4, .4)[i % 2], .8)
        for _ in range(3):
            t = t_(.25)
            f = rng.uniform(900, 1900)
            T.at(q + rng.uniform(0, 4), np.sin(2 * np.pi * (f * t + 900 * t * t)) * np.exp(-t * 24) * .16, rng.uniform(-.9, .9))
    return T.room(.7, 3.2, 2600).master(.7)


def wah(n, s, v=1., rate=1.):
    """Chitarra col pedale: dente di sega filtrato che apre e chiude la bocca. L'unica in citta' ad averla."""
    t = t_(s + .05); f = hz(n)
    x = sum(np.sin(2 * np.pi * f * k * t) / k for k in range(1, 16)) * .5
    out = np.zeros(len(t)); m = 512; win = np.hanning(m * 2)
    for i in range(0, len(t), m):   # filtro mobile a finestre sovrapposte
        seg = np.zeros(m * 2); q = x[i:i + m * 2]; seg[:len(q)] = q
        u = min(1, i / max(1, len(t) - 1)); fc = 420 + 1500 * np.sin(np.pi * min(1, u * rate)) ** 2
        F = np.fft.rfft(seg * win); fr = np.fft.rfftfreq(m * 2, 1 / SR); y = np.fft.irfft(F * (.12 + 1.6 / (1 + ((fr - fc) / 260) ** 2)), m * 2)
        e = min(len(t), i + m * 2); out[i:e] += y[:e - i]
    return out * np.minimum(1, t * 300) * np.exp(-t * 5.5) * np.where(t > s, np.exp(-(t - s) * 60), 1) * v * .34


def conga(v=1., high=False):
    t = t_(.24); f = (330 if high else 205) * (1 + .25 * np.exp(-t * 60))
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * (17 if high else 13)) * v * .5 + lowpass(rng.standard_normal(len(t)), 3000) * np.exp(-t * 130) * v * .2


def hum(n, s, v=1.):
    """La melodia la canta qualcuno a bocca coperta: un mugolio col vibrato."""
    t = t_(s + .12); f = hz(n) * (1 - .035 * np.exp(-t * 16)) * (1 + .009 * np.sin(2 * np.pi * 5.3 * t) * np.clip(t * 3 - .5, 0, 1))
    ph = 2 * np.pi * np.cumsum(f) / SR
    x = np.sin(ph) + .42 * np.sin(2 * ph) + .16 * np.sin(3 * ph) + .07 * np.sin(4 * ph)
    return x * np.minimum(1, t * 22) * np.where(t > s, np.exp(-(t - s) * 26), 1) * v * .25


def tema():
    """Titoli di testa: poliziottesco in mi minore, 108 bpm. Basso a ottave, wah, congas, fiati e il motivo mugolato."""
    T = Track(108, 24, .52)
    ch = [((52, 59, 62, 67), 28), ((52, 59, 62, 67), 28), ((57, 60, 64, 67), 33), ((57, 60, 64, 66), 33), ((48, 55, 59, 64), 36), ((47, 54, 57, 63), 35), ((52, 59, 62, 66), 28), ((52, 59, 62, 67), 28)]
    mel = [[(0, 71, 1), (1.5, 74, .5), (2, 76, 1.8)], [(.5, 79, .5), (1, 76, .5), (1.5, 74, .5), (2, 71, 1.6)], [(0, 72, 1), (1.5, 76, .5), (2, 79, 1.8)], [(.5, 78, .5), (1, 76, .5), (1.5, 72, .5), (2, 69, 1.6)],
           [(0, 71, 1.4), (1.5, 72, .5), (2, 76, 1.8)], [(0, 75, 1.4), (1.5, 78, .5), (2, 81, 1.6)], [(0, 79, 1.5), (2, 76, 1.8)], [(0, 71, .5), (.5, 74, .5), (1, 76, 2.4)]]
    for b in range(24):
        c, r = ch[b % 8]; q = b * 4; full = b >= 8
        for p, n, l in ((0, r + 12, .3), (.75, r + 12, .2), (1, r + 24, .2), (1.5, r + 12, .2), (2, r + 12, .3), (2.5, r + 22, .2), (2.75, r + 24, .2), (3.5, r + 19, .3)):
            T.at(q + p, bass(n, l * T.beat, .95), 0, 1.05)
        for p, v in ((0, .5), (.5, .9), (.75, .6), (1.5, .8), (2, .4), (2.5, .95), (2.75, .6), (3.25, .7), (3.5, .85)):
            for n in c[1:3]:
                T.at(q + p, wah(n + 12, .16, v * .8, 1.4), -.45, .8)
        for p, h, v in ((.5, True, .6), (.75, True, .8), (1.5, False, .9), (2.25, True, .5), (2.75, False, .7), (3, False, .9), (3.5, True, .8), (3.75, True, .5)):
            T.at(q + p, conga(v, h), .42, .8)
        if b >= 2:
            for p in (0, 1.75, 2.5):
                T.at(q + p, kick(.95 if p == 0 else .7))
            for p in (1, 3):
                T.at(q + p, snare(.85), .05)
            for k in range(16):
                T.at(q + k / 4, hat(.34 + .4 * (k % 4 == 2), k == 14), .3)
        if full:
            T.at(q, pad([n + 12 for n in c], 4 * T.beat, .55), .1, .8)
            for p, n, l in mel[b % 8]:
                T.at(q + p, hum(n, l * T.beat, .95), -.05, 1.)
                if b >= 16:
                    T.at(q + p, hum(n - 5 if n - 5 in (66, 67, 69, 71, 74) else n - 8, l * T.beat, .4), .3, .8)
        if b % 8 in (5, 7) and full:
            for p in (2, 2.75, 3.5) if b % 8 == 7 else (0, 3):
                for i, n in enumerate(c[1:]):
                    T.at(q + p, brass(n + 12, .2, .55), -.3 + .3 * i, .8)
    return T.room(.17, 1.3).master()


def fuga():
    """Rapina e inseguimento: 138 bpm, basso ostinato, wah nervoso e colpi di fiati."""
    T = Track(138, 16, .5)
    for b in range(16):
        q = b * 4; r = (28, 28, 31, 30)[b // 2 % 4]; c = {28: (59, 62, 66), 31: (62, 65, 69), 30: (60, 64, 67)}[r]
        for k in range(8):
            T.at(q + k / 2, bass(r + 12 + (12 if k in (3, 6) else 1 if k == 7 else 0), .2 * T.beat * 2, .9), 0, 1.)
        for k in range(16):
            if k % 4 != 0:
                T.at(q + k / 4, wah(c[k % 3] + (12 if k % 5 == 0 else 0), .09, .5 + .3 * (k % 4 == 2), 2), -.4, .7)
            T.at(q + k / 4, hat(.3 + .35 * (k % 4 == 2)), .3)
        for p in (0, 1.5, 2, 3.25):
            T.at(q + p, kick(.9))
        for p in (1, 3):
            T.at(q + p, snare(.9), .05)
        for p, h in ((.5, True), (1.25, False), (1.75, True), (2.75, True), (3.5, False), (3.75, True)):
            T.at(q + p, conga(.75, h), .45, .8)
        if b % 4 == 3:
            for p in (0, .75, 1.5, 2.5, 3):
                for i, n in enumerate(c):
                    T.at(q + p, brass(n + 5 + (1 if p == 3 else 0), .14, .6), -.3 + .3 * i, .85)
        if b >= 8 and b % 2 == 0:
            T.at(q, pad([n + 12 for n in c], 8 * T.beat, .4), .1, .7)
    return T.room(.12, 1.).master()


def disco():
    """La pista del Luna Rossa, 118 bpm: cassa in quattro, basso a ottave, archi e chitarra in levare. Sedici battute che si chiudono da sole."""
    T = Track(118, 16); q = T.beat
    ch = [(45, (57, 60, 64, 67)), (41, (57, 60, 65, 69)), (38, (57, 60, 62, 65)), (40, (56, 59, 62, 64))]
    riff = {0: [(0, 76), (.75, 74), (1.5, 72), (2.5, 69), (3.25, 72)], 1: [(0, 74), (.75, 72), (1.5, 69), (3, 65)], 2: [(0, 69), (.5, 72), (1.5, 74), (2.5, 77), (3.25, 76)], 3: [(0, 76), (1, 74), (1.75, 71), (2.5, 68), (3.25, 71)]}
    def archi(n, s, v):   # sezione d'archi sintetica: tre seghe scordate, attacco veloce
        t = t_(s + .25); x = sum(np.sin(2 * np.pi * hz(n) * d * k * t + k * d) / k for d in (.995, 1, 1.006) for k in range(1, 11)); return lowpass(x, 3600) * np.minimum(1, t * 30) * np.where(t > s, np.exp(-(t - s) * 14), 1) * v * .11
    for b in range(16):
        root, c = ch[b % 4]; p = b * 4
        for i in range(4):
            T.at(p + i, kick(1.15)); T.at(p + i + .5, hat(1.5, True), .15, .8)
            for k in (0, .25, .5, .75): T.at(p + i + k, hat(.8 if k else .5), -.2)
            for k, o in ((0, 0), (.5, 12), (.75, 12 if i % 2 else 0)): T.at(p + i + k, bass(root - 12 + o + 12 * (root < 40), .2 * q, 1.0 if not o else .8), 0, 1.0)
        for i in (1, 3): T.at(p + i, snare(.95), .05)
        for k in (.5, 1.25, 1.5, 2.5, 3.25, 3.75): T.at(p + k, sum(wah(n + 12, .11 * q, .5, 2) for n in c[1:]), -.45, .5)
        for k, l in ((0, .3), (1.5, .3), (2.5, .7)): T.at(p + k, sum(rhodes(n, l * q, .55) for n in c), .35, .45)
        if b >= 4: T.at(p, sum(archi(n + 12, 3.6 * q, .5) for n in c[1:]), -.1, .5)
        if b >= 8:
            for k, n in riff[b % 4]: T.at(p + k, archi(n + 12, .45 * q, 1.1), .25, .8); T.at(p + k, brass(n, .3 * q, .5), -.25, .5)
        if b % 4 == 3:
            for k in (2.5, 2.75, 3, 3.25, 3.5, 3.75): T.at(p + k, conga(.7, k % 1 > .4), .4 * (-1) ** int(k * 4))
    return T.room(.12, .9, 4200).master(.84)


def loop(x, fade=.5):
    """Chiude un rumore continuo con dissolvenza incrociata."""
    n = int(SR * fade)
    k = np.linspace(0, 1, n)
    y = x[..., :-n].copy()
    y[..., :n] = x[..., :n] * np.sqrt(k) + x[..., -n:] * np.sqrt(1 - k)
    return y


def voice(s, f0, v=1., shape=(700, 1150)):
    """Voce indistinta: impulso glottale filtrato da due formanti che si spostano."""
    t = t_(s)
    f = f0 * (1 + .06 * np.sin(2 * np.pi * rng.uniform(1.5, 3) * t + rng.random() * 6) + .02 * np.sin(2 * np.pi * 6 * t))
    ph = 2 * np.pi * np.cumsum(f) / SR
    x = sum(np.sin(ph * k) / k * (np.exp(-((f0 * k - shape[0]) / 210) ** 2) + .6 * np.exp(-((f0 * k - shape[1]) / 260) ** 2) + .05) for k in range(1, 26))
    syl = np.clip(np.sin(2 * np.pi * rng.uniform(2.6, 4.4) * t + rng.random() * 6) * .8 + .5, 0, 1)
    return x * syl * v


def murmur(s, n):
    x = np.zeros((2, int(SR * s)))
    for _ in range(n):
        l = rng.uniform(1.2, 3)
        y = voice(l, rng.choice([rng.uniform(95, 140), rng.uniform(170, 240)]), .1, (rng.uniform(420, 800), rng.uniform(950, 1700))) * np.hanning(int(SR * l))
        i = rng.integers(0, x.shape[1])
        p = rng.random()
        idx = (i + np.arange(len(y))) % x.shape[1]
        np.add.at(x[0], idx, y * np.sqrt(p))
        np.add.at(x[1], idx, y * np.sqrt(1 - p))
    return x


def env(t, a, d):
    return np.minimum(1, t / a) * np.exp(-t * d)


def bell(f, s, v=1., d=5):
    t = t_(s)
    return sum(np.sin(2 * np.pi * f * k * t) * a * np.exp(-t * d * (1 + i * .7)) for i, (k, a) in enumerate(((1, 1), (2.76, .5), (5.4, .25), (8.9, .12)))) * v


def mix(s, *parts):
    x = np.zeros(int(SR * s))
    for at, y in parts:
        i = int(at * SR)
        y = y[:max(0, len(x) - i)]
        x[i:i + len(y)] += y
    return x


def noise(s):
    return rng.standard_normal(int(SR * s))


def effects():
    o = {}
    o['moneta'] = mix(.6, (0, bell(2350, .5, .4, 9)), (.05, bell(3140, .5, .35, 8)))
    o['cassa'] = mix(1.3, (0, lowpass(noise(.05), 3000) * .5), (.09, bell(2093, 1, .4, 5)), (.12, bell(2637, 1.1, .4, 4.5)), (.02, band(noise(.2), 900, 5000) * np.exp(-t_(.2) * 18) * .3))
    o['vittoria'] = mix(1.6, *[(i * .085, rhodes(n, .3, 1) * 1.3) for i, n in enumerate((67, 71, 74, 79, 83))], (.45, vibes(91, .6, .8)))
    o['sconfitta'] = mix(1.3, *[(i * .2, brass(n, .22 if i < 2 else .5, .8)) for i, n in enumerate((62, 60, 56))])
    o['missione'] = mix(2.8, *[(a, brass(n, l, .55)) for a, ns, l in ((0, (62, 65, 70), .16), (.2, (62, 65, 70), .16), (.4, (65, 70, 74), .16), (.6, (67, 72, 77), .9)) for n in ns], (.6, vibes(89, .8, .7)), (.6, snare(.7)), (.0, snare(.5)), (.2, snare(.5)))
    o['livello'] = mix(1.8, *[(i * .07, vibes(n, .5, .8)) for i, n in enumerate((72, 76, 79, 84, 88, 91))])
    t = t_(.55)
    o['telefono'] = np.sin(2 * np.pi * 168 * t) * (np.sin(2 * np.pi * 26 * t) > -.2) * np.where((t < .2) | (t > .3), 1, 0) * .4 + mix(.55, (.02, vibes(88, .2, .4)), (.14, vibes(93, .3, .4)))
    o['tocco'] = np.sin(2 * np.pi * 1350 * t_(.05)) * np.exp(-t_(.05) * 90) * .4
    o['striscio'] = band(noise(.3), 300, 2600) * np.hanning(int(SR * .3)) * .35
    o['bicchiere'] = mix(.22, (0, lowpass(noise(.03), 1800) * .8), (0, np.sin(2 * np.pi * 210 * t_(.2)) * np.exp(-t_(.2) * 34) * .7), (.004, np.sin(2 * np.pi * 640 * t_(.1)) * np.exp(-t_(.1) * 60) * .3))
    o['dado'] = mix(.5, *[(a, bell(rng.uniform(1700, 2600), .08, v, 60) + highpass(noise(.08), 2000) * np.exp(-t_(.08) * 120) * v * .5) for a, v in ((0, .5), (.09, .4), (.16, .3), (.21, .22), (.25, .15))])
    o['carta'] = band(noise(.16), 1500, 9000) * env(t_(.16), .02, 26) * .5
    o['slot'] = mix(2.1, *[(i * .06, bell(900 + (i * 7 % 5) * 140, .05, .16, 70)) for i in range(34)])
    o['roulette'] = mix(4.6, *[(4.5 * (1 - (1 - i / 60) ** .55), bell(3300, .05, .2 * (.4 + i / 100), 80)) for i in range(58)])
    for i in range(3):
        o[f'passo{i}'] = mix(.18, (0, lowpass(noise(.12), 700 + i * 160) * np.exp(-t_(.12) * 42) * .9), (.03, band(noise(.1), 1500, 4200) * np.exp(-t_(.1) * 60) * .16))
    o['porta'] = mix(.9, (0, np.sin(2 * np.pi * np.cumsum(260 + 60 * np.sin(np.arange(int(SR * .35)) / SR * 21)) / SR) * np.hanning(int(SR * .35)) * .1), (.4, lowpass(noise(.2), 500) * np.exp(-t_(.2) * 22) * .9), (.4, bell(2600, .3, .08, 14)))
    o['esulta'] = murmurs = None
    def shout(up, s=2.2, n=26):
        x = np.zeros(int(SR * s))
        for _ in range(n):
            f = rng.uniform(150, 330)
            l = rng.uniform(.7, 1.5)
            t = t_(l)
            g = f * (1 + (.35 if up else -.3) * np.minimum(1, t * 2.2))
            ph = 2 * np.pi * np.cumsum(g) / SR
            y = sum(np.sin(ph * k) / k * np.exp(-((f * k - (850 if up else 480)) / 420) ** 2) for k in range(1, 18)) * np.sin(np.pi * np.minimum(1, t / l)) ** .6
            i = int(rng.uniform(0, .5) * SR)
            x[i:i + len(y)] += y[:len(x) - i] * .11
        if up:
            for _ in range(70):
                i = int(rng.uniform(.1, s - .1) * SR)
                c = band(noise(.03), 900, 5200) * np.exp(-t_(.03) * 130) * .22
                x[i:i + len(c)] += c
        return x
    o['esulta'] = shout(True)
    o['delusione'] = shout(False, 1.7, 18)
    o['clacson'] = sum(np.sign(np.sin(2 * np.pi * f * t_(.55))) for f in (415, 523)) * .1 * np.minimum(1, np.minimum(t_(.55) * 60, (.55 - t_(.55)) * 30))
    s = t_(.9)
    o['frenata'] = (np.sin(2 * np.pi * np.cumsum(880 + 60 * np.sin(s * 160) + 40 * lowpass(noise(.9), 50) * 20) / SR) * .22 + band(noise(.9), 1400, 5000) * .22) * np.minimum(1, s * 30) * np.exp(-s * 2.8)
    def nocca(f, v): return v * (np.sin(2 * np.pi * f * t_(.16)) * np.exp(-t_(.16) * 42) + .55 * np.sin(2 * np.pi * f * 2.3 * t_(.16)) * np.exp(-t_(.16) * 70) + .5 * lowpass(noise(.16), 1800) * np.exp(-t_(.16) * 90))
    o['bussa'] = mix(.75, (0, nocca(185, .9)), (.19, nocca(178, .8)), (.4, nocca(190, 1.)))   # tre colpi di nocche sul legno
    o['urto'] = mix(.7, (0, np.sin(2 * np.pi * (70 * t_(.4) + 6 * (1 - np.exp(-t_(.4) * 20)))) * np.exp(-t_(.4) * 9)), (0, lowpass(noise(.3), 1500) * np.exp(-t_(.3) * 16) * .8), (.12, band(noise(.4), 2000, 7000) * np.exp(-t_(.4) * 12) * .14))
    o['ali'] = mix(1.1, *[(i * .075, band(noise(.09), 500, 3200) * np.hanning(int(SR * .09)) * .4 * (1 - i / 14)) for i in range(13)])
    o['sirena'] = np.sin(2 * np.pi * np.cumsum(np.where((t_(3) * 1.4) % 1 < .5, 660, 880)) / SR) * .22 * np.minimum(1, (3 - t_(3)) * 2)
    o['grimaldello'] = mix(1.2, *[(a, bell(rng.uniform(1900, 3300), .06, .22, 70)) for a in np.sort(rng.uniform(0, 1.1, 13))])
    # anelli ambientali
    n = int(SR * 14)
    city = np.array([lowpass(noise(14.5), 260) * 2.2 + band(noise(14.5), 300, 1200) * .06 for _ in range(2)])
    for _ in range(9):
        i = rng.integers(0, n - SR * 2)
        c = sum(np.sin(2 * np.pi * np.cumsum(f * (1 + .15 * np.sin(np.arange(int(SR * .16)) / SR * 90))) / SR * np.ones(int(SR * .16))) for f in [np.full(int(SR * .16), rng.uniform(2600, 4300))]) * np.hanning(int(SR * .16)) * .035
        for k in range(3):
            j = i + int(k * .21 * SR)
            city[rng.integers(0, 2), j:j + len(c)] += c
    o['~citta'] = loop(city)
    night = np.array([lowpass(noise(12.5), 200) * 1.6 for _ in range(2)])
    tt = t_(12.5)
    for c in range(2):
        night[c] += np.sin(2 * np.pi * (4150 + c * 90) * tt) * (np.sin(2 * np.pi * 21 * tt) > .2) * (np.sin(2 * np.pi * (.9 + c * .13) * tt) > .1) * .012
    o['~grilli'] = loop(night)
    o['~folla'] = murmur(12, 95)
    hall = murmur(12, 120) * .7
    for _ in range(46):
        i = rng.integers(0, hall.shape[1] - SR)
        y = bell(rng.choice([1047, 1319, 1568, 2093]), .5, .035, 7)
        hall[rng.integers(0, 2), i:i + len(y)] += y
    o['~sala'] = hall
    k = t_(2.02)
    ph = 2 * np.pi * 55 * k
    o['~motore'] = loop(sum(np.sin(ph * q + q) / q ** .8 for q in range(1, 12)) * .16 * (1 + .3 * np.sin(ph / 2)) + lowpass(noise(2.02), 500) * .4, .02)
    o['~goccia'] = mix(7, *[(a, np.sin(2 * np.pi * (f * t_(.2) + 1300 * t_(.2) ** 2)) * np.exp(-t_(.2) * 26) * .3) for a, f in ((.4, 900), (1.9, 1250), (2.2, 1100), (4.1, 820), (5.6, 1400), (5.75, 1300))])
    return o


def voci():
    """Nessuno in citta' ha la bocca: si sente un borbottio soffocato dal bavero. Dieci sillabe, piu' timbro, soffio e tasto dell'interfaccia."""
    r = np.random.default_rng(31)
    o = {}
    # (durata, nota di partenza, salto, formanti inizio, formanti fine)
    syl = [(.15, 128, .10, (320, 820), (620, 1100)), (.17, 122, -.12, (640, 1150), (380, 820)), (.13, 140, .16, (300, 760), (420, 1500)), (.20, 118, -.2, (560, 1000), (300, 720)), (.12, 134, .05, (420, 1650), (420, 1450)),
           (.18, 126, .22, (350, 800), (700, 1200)), (.14, 131, -.08, (480, 1300), (330, 900)), (.22, 116, -.28, (650, 1100), (320, 700)), (.13, 145, .12, (380, 1700), (560, 1300)), (.26, 120, .3, (330, 760), (520, 980))]
    for k, (d, f0, jump, a, b) in enumerate(syl):
        t = t_(d); u = t / d
        f = f0 * (1 + jump * u) * (1 + .012 * np.sin(2 * np.pi * 6.5 * t))
        ph = np.cumsum(f) / SR
        src = (2 * (ph % 1) - 1) * .7 + np.sin(2 * np.pi * ph) * .5 + r.standard_normal(len(t)) * .05
        x = np.zeros(len(t))
        for j, (g, w) in enumerate(((1., 90), (.55, 130))):
            fc = a[j] + (b[j] - a[j]) * u
            y1 = y2 = 0.
            rad = np.exp(-np.pi * w / SR); c1 = 2 * rad * np.cos(2 * np.pi * fc / SR); c2 = -rad * rad
            out = np.empty(len(t))
            for i in range(len(t)):
                y = src[i] + c1[i] * y1 + c2 * y2; y2 = y1; y1 = y; out[i] = y
            x += out / (np.abs(out).max() or 1) * g
        x = lowpass(x, 1150) + .1 * lowpass(highpass(r.standard_normal(len(t)), 300), 900) * np.sin(np.pi * u)   # stoffa davanti alla voce
        o['voce%d' % k] = x * np.minimum(1, t * 60) * np.minimum(1, (d - t) * 26)
    t = t_(.42)
    o['timbro'] = np.sin(2 * np.pi * (74 * t + 46 * (1 - np.exp(-t * 26)) / 26 * 6)) * np.exp(-t * 13) + lowpass(r.standard_normal(len(t)), 2600) * np.exp(-t * 60) * .7 + lowpass(r.standard_normal(len(t)), 420) * np.exp(-t * 16) * .5
    t = t_(.34)
    o['soffio'] = band(r.standard_normal(len(t)), 300, 2400) * np.sin(np.pi * t / .34) ** 2 * .6
    t = t_(.06)
    o['tasto'] = np.sin(2 * np.pi * 620 * t) * np.exp(-t * 90) * .5 + lowpass(r.standard_normal(len(t)), 3000) * np.exp(-t * 160) * .25
    for k in range(3):   # terra ed erba: passo morbido
        t = t_(.2); o['erba%d' % k] = band(r.standard_normal(len(t)), 500 + 90 * k, 3400) * (np.exp(-t * 26) + .7 * np.exp(-((t - .07) / .02) ** 2)) * .4 + lowpass(r.standard_normal(len(t)), 160) * np.exp(-t * 34)
    return o


def rifatti():
    """Suoni rifatti nella 0.50: attacchi e code morbidi, niente onde quadre, niente tagli a meta' coda."""
    r = np.random.default_rng(50); o = {}
    def dolce(x, a=.004, c=.03):
        n, m = int(SR * a), int(SR * c); x = x.copy(); x[:n] *= np.linspace(0, 1, n) ** 2; x[-m:] *= np.linspace(1, 0, m) ** 2
        return x
    def tromba(f, s, vib=0., taglio=2200):     # ottone di latta: armoniche che calano, due ance appena scordate
        t = t_(s); ph = np.cumsum(np.broadcast_to(f, t.shape) * (1 + vib * np.sin(2 * np.pi * 5.6 * t))) / SR
        return lowpass(sum(np.sin(2 * np.pi * ph * k * d) / k ** 1.25 for k in range(1, 9) for d in (.9985, 1.0015)), taglio)
    def marimba(n, s, v=1.):
        t = t_(s); f = hz(n)
        return (np.sin(2 * np.pi * f * t) * np.exp(-t * 7) + .28 * np.sin(2 * np.pi * f * 3.93 * t) * np.exp(-t * 22) + .1 * np.sin(2 * np.pi * f * 9.2 * t) * np.exp(-t * 60)) * np.minimum(1, t / .003) * v
    # clacson: due colpetti da utilitaria, non una sirena da nave
    def pe(s): return dolce(tromba(392, s) + .8 * tromba(494, s), .012, .05)
    o['clacson'] = mix(.62, (0, pe(.16)), (.22, pe(.36)))
    # sirena: due toni che scivolano uno nell'altro, come se girasse l'angolo
    t = t_(3); alto = np.clip(np.sin(2 * np.pi * t * 1.0) * 6, -1, 1) * .5 + .5; f = 587 + 196 * lowpass(alto, 9)
    o['sirena'] = dolce(tromba(f, 3, .004, 1900) * (.9 + .1 * np.sin(2 * np.pi * 7 * t)), .18, .45)
    # telefono: quattro note di legno e il ronzio sul tavolo sotto, che si spegne prima della fine
    b = t_(.34); ronzio = lowpass(np.sin(2 * np.pi * 155 * b) + .4 * np.sin(2 * np.pi * 310 * b), 700) * (.6 + .4 * np.sin(2 * np.pi * 27 * b)) * np.hanning(len(b)) * .22
    o['telefono'] = dolce(mix(1.1, (0, ronzio), (.5, ronzio * .8), *[(a, marimba(n, .55, v)) for a, n, v in ((.0, 76, .55), (.11, 79, .5), (.22, 83, .55), (.5, 79, .45), (.61, 86, .55))]), .002, .2)
    # sconfitta: tre passi in giu' di trombone con la sordina, l'ultimo si affloscia
    def sordo(n, s, giu=0.):
        t = t_(s); f = hz(n) * 2 ** (-giu * (t / s) ** 2 / 12); ph = np.cumsum(f * (1 + .012 * np.sin(2 * np.pi * 5.5 * t) * np.minimum(1, t * 4))) / SR
        apre = .5 + .5 * np.cos(2 * np.pi * np.minimum(1, t / s))
        scuro, chiaro = (sum(np.sin(2 * np.pi * ph * k) / k ** q for k in range(1, 10)) for q in (2.1, 1.15))
        return dolce((scuro * apre + chiaro * (1 - apre) * .8) * np.minimum(1, t / .03), .01, .09)
    o['sconfitta'] = mix(1.5, (0, sordo(58, .26) * .8), (.27, sordo(57, .26) * .8), (.54, sordo(55, .88, 2.6)))
    # tocco: un polpastrello sul legno invece di un bip
    t = t_(.09); o['tocco'] = dolce((np.sin(2 * np.pi * 620 * t) * np.exp(-t * 75) + .35 * np.sin(2 * np.pi * 1480 * t) * np.exp(-t * 130) + lowpass(r.standard_normal(len(t)), 2600) * np.exp(-t * 320) * .5), .0012, .02)
    # grilli: versi veri, a gruppi, lontani e vicini, sopra un filo d'aria
    n = int(SR * 12); notte1 = np.array([band(r.standard_normal(n + int(SR * .5)), 180, 900) * .05 for _ in range(2)]); notte1 = loop(notte1)[:, :n]
    for f, passo, lato, v, giri in ((4300, .62, .2, .30, 4), (3850, .8, .8, .24, 3), (4650, .5, .55, .13, 5), (4050, 1.2, .35, .12, 6)):
        a = r.uniform(0, passo)
        while a < 12 - .001:
            for g in range(giri):
                u = t_(.022); y = np.sin(2 * np.pi * f * (1 + r.uniform(-.004, .004)) * u) * np.hanning(len(u)) * v * (1 - .1 * g) * r.uniform(.8, 1.1)
                idx = (int((a + g * .037) * SR) + np.arange(len(y))) % n
                np.add.at(notte1[0], idx, y * np.sqrt(1 - lato)); np.add.at(notte1[1], idx, y * np.sqrt(lato))
            a += passo * r.uniform(.94, 1.06) * (1 if r.random() > .09 else 2.6)
    o['~grilli'] = notte1
    return o


def natura():
    """La citta' oltre la strada: onde del porto, passeri, una fisarmonica al caffe' e il carillon della giostra."""
    r = np.random.default_rng(77); o = {}
    def noi(s): return r.standard_normal(int(SR * s))
    s = 16.5; t = t_(s); sea = []
    for c in range(2):
        swell = .35 + .65 * (.5 + .5 * np.sin(2 * np.pi * t / 5.33 + c * .5)) ** 2.4
        sea.append(lowpass(noi(s), 420) * 1.3 * swell + band(noi(s), 700, 4200) * .11 * np.roll(swell, int(SR * .5)) ** 2)
    o['~mare'] = loop(np.array(sea))
    n = int(SR * 15); bird = np.zeros((2, n))
    for _ in range(13):
        i, p, f0, k = r.integers(0, n), r.random(), r.uniform(2700, 4600), r.integers(2, 7)
        for j in range(k):
            d = r.uniform(.05, .13); u = t_(d) / d
            y = np.sin(2 * np.pi * np.cumsum(f0 * (1 + r.uniform(-.22, .22) * u + .1 * np.sin(u * 9))) / SR) * np.sin(np.pi * u) ** 1.5 * .06
            idx = (i + int(j * r.uniform(.1, .17) * SR) + np.arange(len(y))) % n
            np.add.at(bird[0], idx, y * np.sqrt(p)); np.add.at(bird[1], idx, y * np.sqrt(1 - p))
    o['~uccelli'] = bird
    def reed(m_, l, v):   # ance appena scordate fra loro
        q = t_(l + .06); x = 0
        for det in (.9955, 1, 1.0055):
            ph = hz(m_) * det * q
            x = x + sum(np.sin(2 * np.pi * ph * h) / h ** 1.15 for h in range(1, 11))
        return x * np.minimum(1, q * 26) * np.where(q > l, np.exp(-(q - l) * 60), 1) * (.88 + .12 * np.sin(2 * np.pi * 5.1 * q)) * v * .1
    W = Track(150, 24, .5); W.n = int(SR * W.beat * 3 * 24); W.x = np.zeros((2, W.n))
    ch = [(45, (60, 64, 69)), (45, (60, 64, 69)), (50, (57, 62, 65)), (50, (57, 62, 65)), (40, (56, 62, 64)), (40, (56, 62, 64)), (45, (60, 64, 69)), (45, (60, 64, 69)),
          (43, (59, 62, 65)), (43, (59, 62, 65)), (48, (60, 64, 67)), (48, (60, 64, 67)), (50, (57, 62, 65)), (40, (56, 62, 64)), (45, (60, 64, 69)), (40, (56, 62, 64))]
    mel = {0: [(0, 76, 2), (2, 77, 1)], 1: [(0, 76, 1), (1, 72, 1), (2, 69, 1)], 2: [(0, 74, 2), (2, 77, 1)], 3: [(0, 81, 3)], 4: [(0, 80, 1), (1, 81, 1), (2, 83, 1)], 5: [(0, 80, 1), (1, 76, 1), (2, 74, 1)], 6: [(0, 72, 3)], 7: [(1, 71, 1), (2, 72, 1)],
           8: [(0, 74, 2), (2, 79, 1)], 9: [(0, 77, 1), (1, 74, 1), (2, 71, 1)], 10: [(0, 76, 2), (2, 79, 1)], 11: [(0, 84, 3)], 12: [(0, 81, 1), (1, 77, 1), (2, 74, 1)], 13: [(0, 76, 1), (1, 80, 1), (2, 83, 1)], 14: [(0, 81, 3)], 15: [(0, 80, 2), (2, 76, 1)]}
    for b in range(24):
        root, tri = ch[b % 16]; q = b * 3
        W.at(q, reed(root, .3, 1.2), -.1)
        for p in (1, 2):
            for m_ in tri:
                W.at(q + p, reed(m_, .14, .45), -.1)
        for p, m_, l in mel[b % 16]:
            W.at(q + p, reed(m_, l * W.beat * .92, 1.15), .1)
    o['~fisarmonica'] = W.room(.14, 1.1, 3200).x
    C = Track(132, 16, .5); C.n = int(SR * C.beat * 3 * 16); C.x = np.zeros((2, C.n))
    for b in range(16):
        q = b * 3; root = (60, 60, 65, 67)[b // 2 % 4]
        C.at(q, bell(hz(root), .8, .3, 5), -.2)
        for p in (1, 2):
            for m_ in (4, 7):
                C.at(q + p, bell(hz(root + 12 + m_), .4, .16, 8), .2)
        for p, m_ in enumerate(((12, 16, 19), (24, 19, 16), (17, 21, 24), (23, 19, 14))[b % 4] if root == 60 else ((12, 16, 19), (24, 21, 16))[b % 2]):
            C.at(q + p, bell(hz(root + m_), .6, .3, 6), .1)
    o['~carillon'] = C.room(.2, 1.3, 5000).x
    return o


def festa():
    """La banda alla Rotonda: tarantella in la minore, sei ottavi a 132. Fisarmonica, tromba, contrabbasso, tamburello."""
    r = np.random.default_rng(41); beat = 60 / 132; bars = 32
    T = Track(132, 16, .5); T.n = int(SR * beat * 2 * bars); T.x = np.zeros((2, T.n)); e = 1 / 3   # due tempi a battuta, terzine

    def put(pos, y, pan=0., g=1.):
        i = int(pos * beat * SR) % T.n
        for c, k in ((0, np.cos((pan + 1) * np.pi / 4)), (1, np.sin((pan + 1) * np.pi / 4))):
            np.add.at(T.x[c], (i + np.arange(len(y))) % T.n, y * k * g * 1.3)

    def reed(n, l, v):
        q = t_(l + .05); x = 0
        for det in (.9958, 1, 1.0052):
            x = x + sum(np.sin(2 * np.pi * hz(n) * det * q * h) / h ** 1.2 for h in range(1, 10))
        return x * np.minimum(1, q * 60) * np.where(q > l, np.exp(-(q - l) * 70), 1) * v * .1

    def tamb(v, skin=False):
        s = .2; q = t_(s); x = highpass(r.standard_normal(len(q)), 5200) * np.exp(-q * 24) * .32
        for f in (6100, 7400, 8900):
            x = x + np.sin(2 * np.pi * f * q + f) * np.exp(-q * 20) * .05
        if skin:
            x = x + np.sin(2 * np.pi * 190 * q * (1 + .4 * np.exp(-q * 40))) * np.exp(-q * 26) * .8
        return x * v
    A, B = [], []
    Am, E7, Dm, G7, C = (45, (57, 60, 64)), (40, (56, 59, 62)), (50, (57, 62, 65)), (43, (59, 62, 65)), (48, (60, 64, 67))
    ch = [Am, Am, E7, Am, Am, Am, E7, Am, Dm, Am, E7, Am, Dm, Am, E7, Am, C, G7, G7, C, C, G7, E7, Am, Dm, Am, E7, Am, Dm, Am, E7, Am]
    m1 = [(69, 71, 72, 72, 71, 69), (76, 76, 76, 76, 74, 72), (71, 72, 74, 74, 72, 71), (72, 71, 69, 69, None, None)]
    m2 = [(69, 71, 72, 72, 71, 69), (76, 77, 79, 81, 79, 77), (76, 74, 72, 71, 72, 74), (69, None, None, 69, None, None)]
    m3 = [(77, 77, 77, 81, 79, 77), (76, 76, 76, 81, 76, 72), (71, 72, 74, 80, 74, 71), (72, 74, 76, 69, None, None)]
    m4 = [(77, 79, 81, 86, 84, 81), (84, 81, 76, 72, 76, 81), (80, 81, 83, 86, 83, 80), (81, None, None, 81, None, None)]
    m5 = [(79, 76, 79, 84, 79, 76), (77, 74, 77, 83, 77, 74), (77, 79, 81, 83, 81, 79), (84, None, 79, 76, None, None)]
    m6 = [(79, 76, 79, 84, 86, 88), (86, 83, 79, 77, 79, 83), (80, 76, 80, 83, 80, 76), (81, None, None, 81, 76, 72)]
    mel = m1 + m2 + m3 + m4 + m5 + m6 + m3 + m4
    for b in range(bars):
        root, tri = ch[b]; q = b * 2; horn = b >= 16
        for k, n in enumerate(mel[b]):
            if n is None:
                continue
            l = .9 if k + 1 < 6 and mel[b][k + 1] is None else .27
            put(q + k * e, reed(n, l * beat, 1.25 if k % 3 == 0 else .95), -.25, .9 if not horn else .55)
            if horn:
                put(q + k * e, brass(n, l * beat * .9, .9 if k % 3 == 0 else .65), .3, .75)
        for h in (0, 1):
            put(q + h, bass(root if h == 0 else root + (7 if root < 45 else -5), .5 * beat, 1.), 0, 1.1)
            for k in (1, 2):
                for n in tri:
                    put(q + h + k * e, reed(n, .1, .38 if k == 1 else .5), -.35)
            put(q + h, kick(.75), 0)
            for k in range(3):
                put(q + h + k * e, tamb((.9, .45, .65)[k], k == 0 and h == 1), .4, .8)
        if b % 8 == 7:    # rullata prima di ripartire
            for k in range(6):
                put(q + 1 + k / 6, tamb(.4 + .1 * k, True), .4, .7)
    return T.room(.2, 1.4, 4200).x


def save(name, x, peak=None, rate=5):
    x = np.atleast_2d(x)
    if peak:
        x = x / (np.abs(x).max() or 1) * peak
    raw = (np.clip(x.T, -1, 1) * 32767).astype('<i2').tobytes()
    path = OUT / f'{name}.ogg'
    if not shutil.which('ffmpeg'):     # senza ffmpeg basta il Python di Blender
        import aud
        aud.Sound.buffer(np.ascontiguousarray(np.clip(x.T, -1, 1), dtype=np.float32), SR).write(str(path), SR, x.shape[0], aud.FORMAT_S16, aud.CONTAINER_OGG, aud.CODEC_VORBIS, 160000)
        return
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 's16le', '-ar', str(SR), '-ac', str(x.shape[0]), '-i', '-', '-c:a', 'libvorbis', '-q:a', str(rate), str(path)], input=raw, check=True)
    path.with_name(path.name + '.meta').write_text('fileFormatVersion: 2\nguid: %s\n' % hashlib.md5(('hustle05/audio/' + name).encode()).hexdigest())


OUT.mkdir(parents=True, exist_ok=True)
OUT.with_name('Audio.meta').write_text('fileFormatVersion: 2\nguid: %s\nfolderAsset: yes\nDefaultImporter:\n  externalObjects: {}\n  userData: \n  assetBundleName: \n  assetBundleVariant: \n' % hashlib.md5(b'hustle05/audio').hexdigest())
which = (sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]) or ['giorno', 'notte', 'casino', 'grotta', 'tema', 'fuga', 'disco', 'effetti', 'voci', 'natura', 'festa']
for f in (giorno, notte, casino, grotta, tema, fuga, disco):
    if f.__name__ in which:
        save('musica_' + f.__name__, f(), None, 5)
if 'effetti' in which or 'rifatti' in which:
    for n, x in ({**effects(), **rifatti()} if 'effetti' in which else rifatti()).items():
        save(('giro_' + n[1:]) if n[0] == '~' else n, x, .5 if n[0] == '~' else .85, 4)
if 'voci' in which:
    for n, x in voci().items():
        save(n, x, {'tasto': .3, 'soffio': .4}.get(n, .6), 4)
if 'festa' in which:
    save('giro_festa', festa(), .55, 5)
if 'natura' in which:
    for n, x in natura().items():
        save('giro_' + n[1:], x, .5, 4)
