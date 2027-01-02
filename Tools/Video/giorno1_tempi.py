"""Taglia i silenzi, mette in fila le battute e scrive i tempi di ogni parola.

python giorno1_tempi.py cartella_provini cartella_con_asr.py [giorno]
"""
import json, pathlib, sys
import numpy as np, soundfile as sf
G = sys.argv[3] if len(sys.argv) > 3 else '1'
QUI = pathlib.Path(__file__).parent / f'Voce/giorno{G}'
# battuta, pausa prima (secondi)
FILA = [('l1', .05), ('l2', .22), ('l3', .16), ('l4', .18), ('l4b', .42), ('l5', .16), ('l6', .16), ('l6b', 1.05), ('l7', .5), ('l8', .3), ('l9', .5), ('l10', .2), ('l10b', .25), ('l11', .65), ('mamma', .12)]
if G == '2':
    FILA = [('l1', .05), ('l2', .28), ('l3', .30), ('l4', .30), ('l4b', .75), ('l5', .55), ('l6', .35), ('l7', .70), ('l7b', .95), ('l8', .45), ('l9', .40), ('l10', .60), ('l10b', 1.15), ('mamma', .85), ('l11', .35)]
if G == '3':
    FILA = [('l1', .05), ('l2', .20), ('l3', .25), ('l4', .30), ('l5', .55), ('l6', .30), ('l7', .55), ('l8', .55), ('mamma', .45), ('l9', .55)]

if __name__ == '__main__':
    prov = pathlib.Path(sys.argv[1])
    sys.path.insert(0, sys.argv[2])
    import asr
    t, out = 0, []
    for n, pausa in FILA:
        a, sr = sf.read(prov / f'{n}.wav', dtype='float32')
        e = np.sqrt(np.convolve(a * a, np.ones(441) / 441, 'same'))
        i = np.where(e > .012)[0]
        a = a[max(0, i[0] - int(.03 * sr)):i[-1] + int(.07 * sr)]
        a[:200] *= np.linspace(0, 1, 200)
        a[-900:] *= np.linspace(1, 0, 900)
        sf.write(QUI / f'{n}.wav', a, sr)
        t += pausa
        w = [[p, round(t + max(0, q), 3)] for p, q in asr.parole(asr.senti(str(QUI / f'{n}.wav')))]
        out.append(dict(n=n, t=round(t, 3), fine=round(t + len(a) / sr, 3), parole=w))
        t += len(a) / sr
        print(n, out[-1]['t'], out[-1]['fine'], ' '.join(f'{p}@{q:.2f}' for p, q in w))
    (QUI / 'tempi.json').write_text(json.dumps(out, indent=1))
