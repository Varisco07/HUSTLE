"""Voci di "All in": gli amici urlano, lui resta calmo.  python flex.py cartella_kokoro_fp32  ->  Voce/flex"""
import zio
from zio import *
from amici import CHI
# nome, chi, battuta, velocita', dove comincia (secondi)
B = [('no1', 'MAX', "Bro, don't go all in!", 1.22, .04), ('no2', 'ZOE', "Don't do it!", 1.15, .92), ('si', 'BOSS', 'All in.', .92, 1.98), ('tel', 'BOSS', "Can't talk. I'm rich.", 1.12, 5.05),
     ('resto', 'BOSS', 'Keep the change.', 1.05, 14.72), ('ancora', 'BOSS', 'All in. Again.', 1.08, 18.0), ('boh', 'BOSS', 'All in?', .92, 21.82), ('mai', 'MAX', 'No!', 1.0, 22.34), ('mai2', 'ZOE', 'No!', 1.05, 22.37)]
if __name__ == '__main__':
    V, cart = Voce(sys.argv[1]), pathlib.Path(sys.argv[1])
    d = QUI / 'Voce/flex'
    d.mkdir(parents=True, exist_ok=True)
    for nome, chi, testo, vel, t in B:
        V.v = sum(np.fromfile(cart / f'voci/{n}.bin', np.float32).reshape(-1, 1, 256) * w for n, w in CHI[chi][0].items()).astype(np.float32)
        zio.SU = CHI[chi][1]
        y = finitura(V.leggi(testo, vel))
        with wave.open(str(d / f'{nome}.wav'), 'wb') as f:
            f.setnchannels(1), f.setsampwidth(2), f.setframerate(FS), f.writeframes((y * 32767).astype('<i2').tobytes())
        print(nome, t, 'dura', round(len(y) / FS, 2), 'finisce', round(t + len(y) / FS, 2))
