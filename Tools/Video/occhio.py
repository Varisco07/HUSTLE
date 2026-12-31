"""Voce e tempi di "Keep your eyes on the dice".  python occhio.py cartella_kokoro_fp32"""
import json
from zio import *
MESCOLA = [.62, .58, .54, .50, .46, .42, .38, .36, .36]      # durata di ogni scambio
SCAMBI = [(0, 1), (1, 2), (0, 2), (1, 2), (0, 1), (1, 2), (0, 2), (1, 2), (0, 1)]
B_ = [('via', 'Keep your eye on the dice.', 1.05), ('sfida', "Don't blink.", 1.0), ('dove', 'So, which cup?', 1.02), ('ecco', 'Number one! Too easy.', 1.08), ('ma', 'But did you notice the five things that changed?', 1.06)]
if __name__ == '__main__':
    V = Voce(sys.argv[1])
    d = QUI / 'Voce/occhio'
    d.mkdir(parents=True, exist_ok=True)
    y = [finitura(V.leggi(t, v)) for _, t, v in B_]
    L = [len(q) / FS for q in y]
    inizio = 1.166                            # fissato dal render: si mescola appena finisce la frase
    fine = inizio + sum(MESCOLA)
    q = [.05, inizio + 1.6, fine + .08]
    q.append(q[2] + L[2] + .75)
    q.append(q[3] + L[3] + .30)
    out = []
    for i, (n, t, _) in enumerate(B_):
        with wave.open(str(d / f'{i:02d}.wav'), 'wb') as f:
            f.setnchannels(1), f.setsampwidth(2), f.setframerate(FS), f.writeframes((y[i] * 32767).astype('<i2').tobytes())
        out.append(dict(scena=n, testo=t, t=round(q[i], 3), d=round(L[i], 3), parole=[[w, round(q[i] + a, 3), round(q[i] + b, 3)] for w, a, b in allinea(y[i], t)]))
    T = dict(mescola=round(inizio, 3), ferma=round(fine, 3), alza=round(q[3] - .1, 3), fine=round(q[4] + L[4] + .85, 3), battute=out)
    (d / 'tempi.json').write_text(json.dumps(T, indent=1))
    print({k: v for k, v in T.items() if k != 'battute'}, [(b['scena'], b['t'], b['d']) for b in out])
