"""Copione di "One job": quattro amici, quattro voci.  python amici.py cartella_kokoro_fp32  ->  Voce/amici"""
import json
import zio
from zio import *
CHI = dict(BOSS=({'af_heart': .65, 'am_puck': .35}, 1.5), MAX=({'am_fenrir': .7, 'am_puck': .3}, 1.0), ZOE=({'af_bella': .7, 'af_nova': .3}, 1.0), LEO=({'am_michael': .8, 'am_onyx': .2}, -.5), COP=({'bf_emma': 1}, -1.0))
# scena, chi parla, battuta, velocita', pausa dopo
B = [
    ('piano', 'BOSS', 'Okay guys. One job each.', 1.08, .10),
    ('max', 'BOSS', 'Max, run the table.', 1.10, .06),
    ('zoe', 'BOSS', 'Zoe, watch the door.', 1.10, .06),
    ('leo', 'BOSS', "Leo. Don't touch anything.", 1.02, .12),
    ('perche', 'LEO', 'Why does everybody say that?', 1.02, .25),
    ('soldi', 'MAX', "Guys! We're actually making money!", 1.12, .12),
    ('banana', 'LEO', 'Hey! I found bananas!', 1.05, .55),
    ('polizia', 'ZOE', 'Cops! Cops! Hide everything!', 1.16, .75),
    ('entra', 'COP', 'Nobody move. This is a raid.', 1.0, .10),
    ('scivola', None, 1.25),
    ('silenzio', 'MAX', 'Leo, what did you do?', 1.0, .22),
    ('prego', 'LEO', "You're welcome.", .98, .22),
    ('corri', 'BOSS', 'Run! Run! Run!', 1.12, .95),
    ('guida', 'ZOE', "Wait. Who's driving?", 1.08, .18),
    ('leo2', 'LEO', 'Me!', .95, .22),
    ('no', 'BOSS', 'Nooo!', .85, .55),
    ('cella', 'BOSS', 'One. Job.', .80, .45),
    ('torta', 'LEO', 'I still have a pie.', 1.0, .30),
    ('dai', 'BOSS', "Leo. Don't you dare.", 1.0, .12),
    ('fine', None, 2.3)]
if __name__ == '__main__':
    V, base = Voce(sys.argv[1]), pathlib.Path(sys.argv[1])
    mix = lambda q: sum(np.fromfile(base / f'voci/{n}.bin', np.float32).reshape(-1, 1, 256) * w for n, w in q.items()).astype(np.float32)
    d = QUI / 'Voce/amici'
    d.mkdir(parents=True, exist_ok=True)
    t, out = .05, []
    for i, b in enumerate(B):
        if b[1] is None:
            out.append(dict(scena=b[0], t=round(t, 3), d=b[2], parole=[]))
            t += b[2]
            continue
        s, chi, testo, vel, dopo = b
        V.v, zio.SU = mix(CHI[chi][0]), CHI[chi][1]
        y = finitura(V.leggi(testo, vel))
        if s == 'no':                                     # lo gridano in tre
            for altro, r in (('MAX', .05), ('ZOE', .09)):
                V.v, zio.SU = mix(CHI[altro][0]), CHI[altro][1] + 1
                q = finitura(V.leggi(testo, vel))
                k = int(r * FS)
                n = np.zeros(max(len(y), k + len(q)))
                n[:len(y)] += y
                n[k:k + len(q)] += q * .7
                y = n / max(1, np.abs(n).max() / .97)
        with wave.open(str(d / f'{i:02d}.wav'), 'wb') as f:
            f.setnchannels(1), f.setsampwidth(2), f.setframerate(FS), f.writeframes((y * 32767).astype('<i2').tobytes())
        try:
            par = allinea(y, testo)
        except Exception:                                 # grida e parole rare: tempi in proporzione
            ws = testo.split()
            par = [(w, len(y) / FS * k / len(ws), len(y) / FS * (k + 1) / len(ws)) for k, w in enumerate(ws)]
        out.append(dict(scena=s, chi=chi, testo=testo, t=round(t, 3), d=round(len(y) / FS, 3), parole=[[w, round(t + a, 3), round(t + c, 3)] for w, a, c in par]))
        t += len(y) / FS + dopo
    (d / 'tempi.json').write_text(json.dumps(dict(fine=round(t, 3), battute=out), indent=1))
    print('durata', round(t, 2), [(o['scena'], o['t'], round(o['d'], 2)) for o in out])
