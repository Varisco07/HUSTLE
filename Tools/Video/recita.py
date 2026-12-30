"""Il narratore recita: ogni battuta ha voce, tono, ritmo ed emozione propri.

Kokoro legge, WORLD (pyworld) riscrive l'intonazione: escursione piu' ampia, salite, tremore, sussurro, grido.
python recita.py cartella_kokoro   ->  Voce/it e Voce/en, con Voce/<lingua>/tempi.json per le parole a schermo
"""
import json, pathlib, sys, wave
import numpy as np
import pyworld as pw
QUI, FS = pathlib.Path(__file__).resolve().parent, 24000

# segmento: testo, voce, velocita', emozione. Emozione: tono (semitoni), vivo (escursione), curva (semitoni nel tempo),
# trema, sussurro, grido, gola (timbro), coro (altre voci che si sovrappongono), pausa (secondi prima)
COPIONE = {
    'it': [
        [('Polizia!', 'im_nicola', 1.05, dict(tono=4, vivo=1.7, curva=(-1, 3, 1), grido=1, coro=[('if_sara', 3, .07), ('im_nicola', 7, .13), ('am_puck', 1, .10)]))],
        [('Giriamo tutto!', 'im_nicola', 1.35, dict(tono=3.5, vivo=1.9, curva=(0, 2, 3), grido=.6)), ('È una lavanderia!', 'im_nicola', 1.22, dict(tono=2, vivo=2.0, curva=(0, 3, -1), grido=.3, pausa=.03))],
        [('Entra la poliziotta.', 'im_nicola', 1.25, dict(tono=-2, vivo=1.3, curva=(1, 0, -2), gola=.97))],
        [('Nessuno respira.', 'im_nicola', 1.28, dict(sussurro=1))],
        [('Solo bucato, agente!', 'if_sara', 1.22, dict(tono=2.5, vivo=1.9, curva=(0, 1, 5), trema=.7))],
        [('No.', 'im_nicola', 1.1, dict(sussurro=.8, vivo=1.2)), ('No.', 'im_nicola', 1.15, dict(tono=1, pausa=.02)), ('No, no,', 'im_nicola', 1.3, dict(tono=3.5, vivo=1.6, curva=(0, 2), trema=.3)), ('nooo!', 'im_nicola', .9, dict(tono=6, vivo=1.6, curva=(0, 2, -3), trema=.5, grido=.5))],
        [('Via!', 'im_nicola', .95, dict(tono=6, vivo=1.8, curva=(0, 3, 1), grido=1, coro=[('if_sara', 4, .05), ('am_puck', 3, .09)]))],
        [('Piano B!', 'im_nicola', 1.1, dict(tono=2, vivo=1.9, curva=(0, 3), grido=.4)), ('Prendi la slot,', 'im_nicola', 1.25, dict(tono=3, vivo=1.8, curva=(0, 2), grido=.4)), ('e corri!', 'im_nicola', 1.0, dict(tono=5.5, vivo=1.8, curva=(0, 3, 0), grido=1))],
        [('Questo è Hustle!', 'im_nicola', .98, dict(tono=1, vivo=2.0, curva=(-1, 1, 3, 0), grido=.3, coro=[('am_puck', 0, .0)]))],
        [('Apri un casinò con tre amici.', 'im_nicola', 1.2, dict(tono=1, vivo=1.8, curva=(0, 2, 1)))],
        [('Presto su PC!', 'im_nicola', 1.0, dict(tono=1.5, vivo=1.8, curva=(0, 1, 3)))]],
    'en': [
        [('Cops!', 'am_puck', .92, dict(tono=4, vivo=1.7, curva=(0, 3, 1), grido=1, coro=[('af_bella', 3, .07), ('am_fenrir', 5, .12), ('am_michael', 6, .10)]))],
        [('Flip the walls!', 'am_puck', 1.2, dict(tono=3.5, vivo=1.9, curva=(0, 2, 3), grido=.6)), ("It's a laundromat!", 'am_puck', 1.12, dict(tono=2, vivo=2.0, curva=(0, 3, -1), grido=.3, pausa=.03))],
        [('An officer walks in.', 'am_puck', 1.15, dict(tono=-2, vivo=1.3, curva=(1, 0, -2), gola=.97))],
        [('Nobody breathes.', 'am_puck', 1.05, dict(sussurro=1))],
        [('Just laundry, officer!', 'af_bella', 1.15, dict(tono=2, vivo=1.9, curva=(0, 1, 5), trema=.7))],
        [('No.', 'am_puck', 1.1, dict(sussurro=.8, vivo=1.2)), ('No.', 'am_puck', 1.15, dict(tono=1, pausa=.02)), ('No, no,', 'am_puck', 1.3, dict(tono=3.5, vivo=1.6, curva=(0, 2), trema=.3)), ('nooo!', 'am_puck', .9, dict(tono=6, vivo=1.6, curva=(0, 2, -3), trema=.5, grido=.5))],
        [('Run!', 'am_puck', .85, dict(tono=6, vivo=1.8, curva=(0, 3, 1), grido=1, coro=[('af_bella', 4, .05), ('am_fenrir', 5, .09)]))],
        [('Plan B!', 'am_puck', 1.05, dict(tono=2, vivo=1.9, curva=(0, 3), grido=.4)), ('Grab the slot machine,', 'am_puck', 1.15, dict(tono=3, vivo=1.8, curva=(0, 2), grido=.4)), ('and run!', 'am_puck', .95, dict(tono=5.5, vivo=1.8, curva=(0, 3, 0), grido=1))],
        [('This is Hustle!', 'am_puck', .88, dict(tono=1, vivo=2.0, curva=(-1, 1, 3, 0), grido=.3, coro=[('am_fenrir', 0, .0)]))],
        [('Build a casino with three friends.', 'am_puck', 1.12, dict(tono=1, vivo=1.8, curva=(0, 2, 1)))],
        [('Coming soon to PC!', 'am_puck', 1.0, dict(tono=1.5, vivo=1.8, curva=(0, 1, 3)))]]}


class Kokoro:
    def __init__(self, base):
        import onnxruntime as ort
        from kokoro_onnx.tokenizer import Tokenizer
        self.base, self.tok = pathlib.Path(base), Tokenizer()
        self.ses = ort.InferenceSession(str(self.base / 'k.onnx'))

    def leggi(self, testo, voce, vel, lingua):
        a, nome, c = testo.partition('Hustle')  # il nome si pronuncia sempre all'inglese
        fo = self.tok.phonemize
        fon = fo(testo, 'en-us') if lingua == 'en' else fo(a or testo, 'it') + (' ' + fo(nome, 'en-us') + c if nome else '')
        t = self.tok.tokenize(fon)
        v = np.fromfile(next(self.base.rglob(voce + '.bin')), np.float32).reshape(-1, 1, 256)
        y = self.ses.run(None, {'input_ids': np.array([[0, *t, 0]], np.int64), 'style': v[len(t)], 'speed': np.array([vel], np.float32)})[0].squeeze()
        n = np.where(np.abs(y) > .015)[0]
        return y[max(0, n[0] - 150):n[-1] + 500].astype(np.float64)


def emoziona(y, tono=0, vivo=1.4, curva=(0,), trema=0, sussurro=0, grido=0, gola=1., **_):
    f0, t = pw.harvest(y, FS, f0_floor=60, f0_ceil=520)
    sp, ap = pw.cheaptrick(y, f0, t, FS), pw.d4c(y, f0, t, FS)
    on = f0 > 0
    if on.any():
        l = np.log2(f0[on])
        med = np.median(l)
        k = np.linspace(0, 1, len(f0))[on]
        l = med + np.clip((l - med) * vivo, -.75, .75) + (tono + np.interp(k, np.linspace(0, 1, len(curva)), curva)) / 12
        if trema:
            l += trema * .045 * np.sin(2 * np.pi * 7.5 * t[on])
        f0[on] = np.clip(2 ** l, 65, 620)
    fr = np.linspace(0, 1, sp.shape[1])
    if gola != 1 or tono > 2:  # chi grida stringe la gola: il timbro sale un po' con il tono
        g = gola * (1 + max(0, tono - 2) * .012)
        sp = np.array([np.interp(fr / g, fr, r) for r in sp])
    if grido:  # piu' presenza fra 1,5 e 5 kHz
        hz = fr * FS / 2
        sp = sp * (1 + grido * 2.2 * np.exp(-((hz - 2900) / 1500) ** 2))
    if sussurro:
        hz = fr * FS / 2
        ap = ap + (1 - ap) * sussurro
        if sussurro >= 1:
            f0 = np.zeros_like(f0)
        sp = sp * np.interp(hz, [0, 300, 900, 3000, 12000], [.02, .06, .5, 1.6, 1.4]) ** sussurro
    out = pw.synthesize(np.ascontiguousarray(f0), np.ascontiguousarray(sp), np.ascontiguousarray(ap), FS)
    if grido:
        out = np.tanh(out / (np.abs(out).max() + 1e-9) * (1 + 1.6 * grido))
    return out / (np.abs(out).max() + 1e-9)


def main(base):
    K = Kokoro(base)
    for lingua, battute in COPIONE.items():
        d = QUI / 'Voce' / lingua
        d.mkdir(parents=True, exist_ok=True)
        tempi = []
        for i, segmenti in enumerate(battute):
            pista, x, info = np.zeros(FS * 6), 0., []
            for testo, voce, vel, e in segmenti:
                x += e.get('pausa', 0)
                y = emoziona(K.leggi(testo, voce, vel, lingua), **e)
                a = int(x * FS)
                pista[a:a + len(y)] += y * (.62 if e.get('sussurro', 0) >= 1 else .85)
                for v2, su, rit in e.get('coro', []):
                    z = emoziona(K.leggi(testo, v2, vel, lingua), **{**e, 'tono': su})
                    b = a + int(rit * FS)
                    pista[b:b + len(z)] += z * .42
                info.append([round(x, 3), round(x + len(y) / FS, 3), testo])
                x += len(y) / FS - .015
            n = np.where(np.abs(pista) > .01)[0][-1] + 400
            pista = pista[:n] / max(1, np.abs(pista).max() / .95)
            with wave.open(str(d / f'{i:02d}.wav'), 'wb') as f:
                f.setnchannels(1), f.setsampwidth(2), f.setframerate(FS)
                f.writeframes((pista * 32767).astype('<i2').tobytes())
            tempi.append(info)
        (d / 'tempi.json').write_text(json.dumps(tempi, ensure_ascii=False, indent=1))


if __name__ == '__main__':
    main(sys.argv[1])
