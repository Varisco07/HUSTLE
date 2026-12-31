"""Copione di "In this game...": battute, voce da ragazzino e tempi.

python storia.py cartella_kokoro [--prove cartella]   ->  Voce/storia/NN.wav e tempi.json
La voce e' costruita da una voce sintetica di Kokoro, alzata e schiarita: non imita nessuno.
"""
import json, pathlib, sys, wave
import numpy as np
from recita import Kokoro, emoziona, FS, QUI

VOCI = dict(a=('af_sky', 2.0, 1.05), b=('am_puck', 7.5, 1.17), c=('af_nova', 1.0, 1.07))
SCELTA = 'a'
# inquadratura, battuta, velocita', emozione, pausa dopo
B = [
    ('box', 'In this game, you start with a cardboard box.', 1.12, dict(vivo=1.7, curva=(0, 1, 2)), .10),
    ('debito', 'And a debt.', .92, dict(vivo=1.3, tono=-1.5, curva=(1, 0, -2)), .30),
    ('zio', 'My uncle used to own half this city.', 1.12, dict(vivo=1.8, curva=(0, 2, 0)), .08),
    ('royal', 'Then, one night, he bet it all, at the Royal.', 1.12, dict(vivo=1.7, curva=(0, 0, 2)), .16),
    ('perso', 'And he lost.', .95, dict(vivo=1.4, tono=-1.5, curva=(1, 0, -2)), .30),
    ('tano', 'So now, Tano wants his money. From me!', 1.12, dict(vivo=1.9, curva=(0, 0, 4), grido=.2), .14),
    ('rate', 'First payment? Forty bucks.', 1.15, dict(vivo=1.7, curva=(2, 0)), .08),
    ('rate2', 'Last payment? Eleven thousand!', 1.1, dict(vivo=2.0, tono=1.5, curva=(1, 3, 2), grido=.5, trema=.2), .22),
    ('trucco', 'So I learned a trick.', 1.08, dict(vivo=1.6, tono=-.5), .10),
    ('coppe', 'Follow the cup. Nope! Everybody loses.', 1.12, dict(vivo=1.9, curva=(0, 2, 0)), .16),
    ('bucato', 'I made enough to buy a laundromat.', 1.15, dict(vivo=1.7, curva=(0, 1, 2)), .10),
    ('retro', 'But nobody comes here, for the laundry.', 1.08, dict(vivo=1.8, tono=-.5, curva=(0, 2, -1)), .18),
    ('amici', 'My friends run the tables.', 1.15, dict(vivo=1.7, curva=(0, 2)), .05),
    ('palo', 'And he watches the door.', 1.1, dict(vivo=1.5, tono=-1), .12),
    ('sbirri', 'Because if the cops show up, we hide, everything!', 1.18, dict(vivo=2.0, tono=1, curva=(0, 1, 3), grido=.3), .18),
    ('colpo', 'One week, we were short. So we robbed the jewelry store.', 1.18, dict(vivo=1.8, curva=(0, 0, 2)), .12),
    ('giudizio', "Don't judge me.", 1.0, dict(vivo=1.5, tono=-1, curva=(1, -1)), .28),
    ('undici', 'Eleven payments done. One left.', 1.1, dict(vivo=1.6, curva=(0, 1, -1)), .16),
    ('sorriso', 'Tano counted the money, and he smiled.', 1.1, dict(vivo=1.6, curva=(0, 1, 0)), .30),
    ('bocca', 'I think. Nobody here has a mouth.', 1.12, dict(vivo=1.9, curva=(2, 0, -1)), .28),
    ('barone', 'Then he said, the Baron wants to meet you.', 1.05, dict(vivo=1.5, tono=-1.5, curva=(0, 0, -2)), .25),
    ('tavolo', 'And on the Baron\'s table, there were three, red, cups.', 1.0, dict(vivo=1.5, tono=-.5, curva=(0, 0, 1)), .25),
    ('capito', "That's how he beat my uncle!", 1.15, dict(vivo=2.0, tono=2, curva=(0, 2, 3), grido=.5), .22),
    ('sfida', "But this time, I'm the one shuffling.", 1.02, dict(vivo=1.7, tono=-1, curva=(0, 1, -2)), .35),
    ('fine', 'Hustle. Coming soon to PC. Would you play it?', 1.1, dict(vivo=1.8, curva=(0, 1, 3)), .9)]


def fai(K, testo, vel, emo, voce):
    nome, su, gola = VOCI[voce]
    e = dict(emo)
    e['tono'] = e.get('tono', 0) + su
    e['gola'] = gola / (1 + max(0, e['tono'] - 2) * .012)      # emoziona alza gia' il timbro con il tono
    return emoziona(K.leggi(testo, nome, vel, 'en'), **e)


def scrivi(p, y):
    with wave.open(str(p), 'wb') as f:
        f.setnchannels(1), f.setsampwidth(2), f.setframerate(FS)
        f.writeframes((np.clip(y, -1, 1) * 32767 * .92).astype('<i2').tobytes())


if __name__ == '__main__':
    K = Kokoro(sys.argv[1])
    if '--prove' in sys.argv:
        d = pathlib.Path(sys.argv[sys.argv.index('--prove') + 1])
        for v in VOCI:
            y = np.concatenate([np.concatenate([fai(K, B[i][1], B[i][2], B[i][3], v), np.zeros(int(FS * .25))]) for i in (0, 1, 7, 19)])
            scrivi(d / f'voce_{v}.wav', y)
        sys.exit()
    d = QUI / 'Voce/storia'
    d.mkdir(parents=True, exist_ok=True)
    t, out = .15, []
    for i, (ins, testo, vel, emo, dopo) in enumerate(B):
        y = fai(K, testo, vel, emo, SCELTA)
        scrivi(d / f'{i:02d}.wav', y)
        out.append(dict(scena=ins, testo=testo, t=round(t, 3), d=round(len(y) / FS, 3)))
        t += len(y) / FS + dopo
    (d / 'tempi.json').write_text(json.dumps(dict(fine=round(t, 3), battute=out), indent=1))
    print('durata', round(t, 2))
