"""Day 3, la partita vera: raddrizza lo schermo ripreso col telefono, corregge i colori, ricostruisce i dettagli e taglia i momenti scelti.

python giorno3_partita.py telefono.mp4 tazze.mov modello.onnx cartella [k/n] [:passo]
Il modello e' realesr-animevideov3 (Real-ESRGAN, BSD-3) convertito da giorno3_modello.py. Le riprese sono dell'autore del gioco e non stanno nel repository.
"""
import json, pathlib, sys
import cv2, numpy as np
FPS, PW, PH = 30, 1080, 860
V = {}
for b in json.loads((pathlib.Path(__file__).parent / 'Voce/giorno3/tempi.json').read_text()):
    for p, q in b['parole']:
        V.setdefault((b['n'], p.strip('.,!?').lower()), q)
CAMBIO, TAZZE, FINALE = V['l2', 'yesterday'] - .08, V['l3', 'real'] - .08, V['mamma', 'deal'] - .42
# da quando, sorgente (t = telefono, b = bicchieri), da che secondo, velocita', centro x e y, ingrandimento all'inizio e alla fine
TAGLIO = [
    (0, 't', 70.55, 1.25, .46, .60, 1.16, 1.24), (.90, 't', 183.1, 1.1, .50, .55, 1.08, 1.22), (1.85, 't', 128.9, 1.3, .50, .55, 1.22, 1.10), (CAMBIO, '', 0, 0, 0, 0, 0, 0),
    (TAZZE, 'b', .4, 1., .50, .55, 1.10, 1.22), (V['l3', 'you'] - .05, 't', 360.15, 1., .47, .48, 1.10, 1.25),
    (V['l3', 'three'] - .10, 'b', 3.5, 1., .50, .62, 1.32, 1.42), (V['l3', 'one'] - .06, 'b', 4.68, .9, .50, .62, 1.42, 1.55), (V['l3', 'ball'] + .22, 'b', 7.6, 3.1, .50, .62, 1.38, 1.38),
    (V['l4', 'picks'] - .08, 'b', 13.0, .95, .47, .55, 1.25, 1.35), (V['l4', 'you'] - .05, 'b', 13.95, 1., .53, .52, 1.22, 1.06),
    (V['l5', 'then'] - .10, 't', .35, 1., .48, .45, 1.08, 1.12), (V['l5', 'because'] - .05, 't', 3.15, 1.9, .52, .5, 1.08, 1.08), (V['l5', 'in'] - .06, 't', 7.75, 1.7, .60, .5, 1.08, 1.12),
    (V['l6', 'now'] - .08, 't', 70.45, 1.85, .46, .60, 1.18, 1.24), (V['l6', 'dealer'] - .12, 't', 74.1, 1.05, .48, .62, 1.25, 1.50), (V['l6', '40'] - .30, 't', 77.45, 1., .48, .52, 1.10, 1.28),
    (V['l7', 'roulette'] - .12, 't', 171.0, 1.1, .50, .5, 1.08, 1.14), (V['l7', 'you'] - .05, 't', 181.35, 1.8, .52, .54, 1.10, 1.12), (V['l7', 'no'] - .10, 't', 183.0, 1., .50, .56, 1.12, 1.35),
    (V['l8', 'and'] - .10, 't', 42.3, 1.2, .64, .5, 1.06, 1.10), (V['l8', 'buying'] - .06, 't', 102.2, .9, .50, .5, 1.06, 1.14), (V['l8', 'places'] - .04, 't', 170.6, 1., .50, .5, 1.12, 1.06), (V['l8', 'until'] - .06, 't', 268.85, 1., .62, .5, 1.04, 1.10), (V['l8', 'the'] - .06, 't', 270.55, 1.1, .52, .5, 1.06, 1.14),
    (FINALE, '', 0, 0, 0, 0, 0, 0)]
# angoli dello schermo nella ripresa 640x360, in senso orario da in alto a sinistra
M = cv2.getPerspectiveTransform(np.float32([[84, 8], [549, 25.5], [578.5, 281], [38.5, 268.5]]), np.float32([[0, 0], [640, 0], [640, 360], [0, 360]]))


def colore(x):
    """La telecamera accende troppo i rossi: piu' un colore e' carico, piu' lo si calma."""
    x = x.astype(np.float32) / 255
    g = (x @ np.float32([.114, .587, .299]))[..., None]
    s = np.abs(x - g).max(-1, keepdims=True)
    return (np.clip(g + (x - g) * (.86 - .28 * np.clip(s / .5, 0, 1)), 0, 1) ** .96 * 255).astype(np.uint8)


class Video:
    def __init__(self, f):
        self.c, self.n = cv2.VideoCapture(str(f)), -1
        self.fps = self.c.get(cv2.CAP_PROP_FPS)

    def a(self, t, quanti=1):
        n = round(t * self.fps)
        if not 0 <= n - self.n - 1 < 90:
            self.c.set(cv2.CAP_PROP_POS_FRAMES, n)
            self.n = n - 1
        while self.n < n - 1:
            self.c.grab()
            self.n += 1
        r = []
        for _ in range(quanti):
            k, i = self.c.read()
            self.n += 1
            k and r.append(i.astype(np.float32))
        return np.mean(r, 0).clip(0, 255).astype(np.uint8)


if __name__ == '__main__':
    import onnxruntime as o
    op = o.SessionOptions()
    op.intra_op_num_threads = 2
    vt, vb, mod, out = Video(sys.argv[1]), Video(sys.argv[2]), o.InferenceSession(sys.argv[3], op), pathlib.Path(sys.argv[4])
    out.mkdir(parents=True, exist_ok=True)
    ff = [f for f in range(round(FINALE * FPS)) if not round(CAMBIO * FPS) <= f < round(TAZZE * FPS)]
    for a in sys.argv[5:]:
        if '/' in a:
            k, n = map(int, a.split('/'))
            ff = ff[len(ff) * k // n:len(ff) * (k + 1) // n]
        if ':' in a:
            ff = ff[::int(a[1:])]
    for f in ff:
        if (out / f'{f:04d}.jpg').exists():
            continue
        t = f / FPS
        i = max(j for j, q in enumerate(TAGLIO) if round(q[0] * FPS) <= f)
        t0, s, da, v, cx, cy, z0, z1 = TAGLIO[i]
        e = t - round(t0 * FPS) / FPS
        u = e / (TAGLIO[i + 1][0] - t0)
        if s == 't':
            x = cv2.warpPerspective(vt.a(da + e * v, 2), M, (640, 360), flags=cv2.INTER_CUBIC)
            x = x[..., ::-1].transpose(2, 0, 1)[None].astype(np.float32) / 255
            im = colore((mod.run(None, {'x': x})[0][0].transpose(1, 2, 0)[..., ::-1].clip(0, 1) * 255).astype(np.uint8))
        else:
            im = cv2.LUT(vb.a(da + e * v), (255 * (np.arange(256) / 255) ** .70).astype(np.uint8))
        h, w = im.shape[:2]
        z = z0 + (z1 - z0) * u
        ch, cw = h / z, h / z * PW / PH
        x0, y0 = np.clip(cx * w - cw / 2, 0, w - cw), np.clip(cy * h - ch / 2, 0, h - ch)
        A = np.float32([[PW / cw, 0, -x0 * PW / cw], [0, PH / ch, -y0 * PH / ch]])
        if PW / cw < .8:
            im = cv2.GaussianBlur(im, (0, 0), .35 * cw / PW)
        q = cv2.warpAffine(im, A, (PW, PH), flags=cv2.INTER_CUBIC)
        cv2.imwrite(str(out / f'{f:04d}.jpg'), q, [1, 95])
    print('fatto', len(ff))
