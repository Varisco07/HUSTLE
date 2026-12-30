"""Video a ritmo "Tap with your HANDS": sei mondi di HUSTLE su un tavolo verde, a tempo con la musica del gioco.

python ritmo.py cartella_sagome uscita.mp4 [--audio | --fogli t,t cartella]
"""
import cv2
import montaggio as M
from montaggio import *
cv2.setNumThreads(1)
FPS, B = 30, BEAT
YH, F, G, ZH, V, VS = 380, 1228, 445, 1.35, 2.7, 1.25   # orizzonte, prospettiva, mezza pista, linea del colpo, velocita'
CITTA, TEX = ROOT / 'Tools/Blender/Previews/City', ROOT / 'Assets/Resources/City/Tex'
# nome, battute, sfondo, orizzonte dello sfondo, pavimento, tinta, nebbia, neon, persone, cose, schema (8 crome o 16 semicrome per battuta)
MONDI = [
    dict(nome='THE CAVE', n=3, fondo='caverna', oriz=.60, tex='Rock', tinta=(118, 84, 60), nebbia=(34, 20, 14), neon=(255, 160, 60), gente=['rosso', 'gialla', 'cilindro', 'viola'], cose=['Barrel', 'Crates', 'Stove', 'Safe'],
         note=['L...R...', 'L...R.L.', 'R.L.B...']),
    dict(nome='THE ALLEY', n=3, fondo='vicolo', oriz=.62, tex='Cobble', tinta=(120, 104, 110), nebbia=(46, 34, 58), neon=(255, 120, 90), gente=['cliente', 'rosa', 'gino', 'gialla'], cose=['Lamp1', 'TrashCan', 'CafeSet', 'PhoneBox'],
         note=['L.R.L.R.', 'L.L.R.R.', 'L.R.LRB.']),
    dict(nome='THE LAUNDRY', n=3, fondo='lavanderia', oriz=.68, tex='Tiles', tinta=(120, 190, 200), nebbia=(20, 60, 70), neon=(90, 230, 255), gente=['viola', 'rosa', 'rosso', 'cliente'], cose=['Washer', 'ClothesRack', 'Washer', 'SlotMachine'],
         note=['L-----R.', 'R-----L.', 'L---R---']),
    dict(nome='THE CLUB', n=4, fondo=None, oriz=.5, tex='Carpet', tinta=(170, 70, 200), nebbia=(50, 8, 80), neon=(255, 70, 210), gente=['dj', 'gialla', 'viola', 'nives'], cose=['Jukebox', 'SlotMachine', 'Jukebox', 'PokerTable'],
         note=['L.RLR.LR', 'L.RLR.B.', 'LRL.RLR.', 'LRLRB.B.']),
    dict(nome='POLICE RAID', n=4, fondo='notte', oriz=.63, tex='Asphalt', tinta=(96, 96, 120), nebbia=(14, 12, 40), neon=(255, 50, 60), gente=['agente', 'agente2', 'agente', 'agente2'], cose=['CarPolice', 'Lamp1', 'CarPolice', 'CarSport'],
         note=['L.R.L.R.L.R.LRLR', 'B...L.R.LRL.R...', 'L.R.LRL.R.L.RLR.', 'LRLRB...LRLRB...']),
    dict(nome='YOUR PALACE', n=5, fondo='palace', oriz=.66, tex='Carpet', tinta=(190, 40, 44), nebbia=(52, 22, 12), neon=(255, 205, 70), gente=['barone', 'nives', 'cilindro', 'rosso', 'gialla', 'viola'], cose=['Palm', 'SlotMachine', 'FortuneWheel', 'Statue'],
         note=['L.R.B...', 'LRL.RLR.', 'B.B.LRB.', 'L.R.LRB.', 'B.......'])]
q = 0
for i, w in enumerate(MONDI):
    w['t0'] = q
    q += w['n'] * BAR
    w['t1'] = q
FINE = q
NOTE = []   # (t, corsia, durata)
for w in MONDI:
    for b, riga in enumerate(w['note']):
        p = BAR / len(riga)
        for k, c in enumerate(riga):
            if c in 'LRB':
                d = 0
                while k + 1 + d < len(riga) and riga[k + 1 + d] == '-':
                    d += 1
                NOTE.append((w['t0'] + b * BAR + k * p, c, d * p))
ROSSO_T, NERO_T, ORO_T = (214, 44, 48), (44, 92, 214), (255, 200, 60)
CORSIA = dict(L=(-.97, -.04, ROSSO_T, 'LEFT'), R=(.04, .97, NERO_T, 'RIGHT'), B=(-.97, .97, ORO_T, 'BOTH'))


def mondo(t):
    return next((i for i, w in enumerate(MONDI) if t < w['t1'] - 1e-6), len(MONDI) - 1)


def px(X, z):
    return 540 + X * G / z, YH + F / z


def quad(xa, xb, z0, z1):
    """Dal fondo: alto-sinistra, alto-destra, basso-destra, basso-sinistra."""
    return np.float32([px(xa, z1), px(xb, z1), px(xb, z0), px(xa, z0)])


def stendi(im, sprite, pts, alfa=1.):
    """Incolla uno sprite RGBA su un quadrilatero in prospettiva."""
    x0, y0 = np.floor(pts.min(0)).astype(int)
    x1, y1 = np.ceil(pts.max(0)).astype(int) + 1
    x0, y0, x1, y1 = max(x0, 0), max(y0, 0), min(x1, W), min(y1, H)
    if x1 <= x0 or y1 <= y0:
        return
    h, w = sprite.shape[:2]
    m_ = cv2.getPerspectiveTransform(np.float32([(0, 0), (w, 0), (w, h), (0, h)]), pts - np.float32([x0, y0]))
    s = cv2.warpPerspective(sprite, m_, (x1 - x0, y1 - y0), flags=cv2.INTER_AREA if h > 2 * (y1 - y0) else cv2.INTER_LINEAR)
    a = s[..., 3:4].astype(np.float32) * (alfa / 255)
    r = im[y0:y1, x0:x1]
    r[:] = (r * (1 - a) + s[..., :3] * a).astype(np.uint8)


def posa(im, sprite, cx, base, alt, alfa=1., luce=1., spec=False):
    """Sprite in piedi: base al suolo, altezza in pixel."""
    k = alt / sprite.shape[0]
    w, h = max(1, int(sprite.shape[1] * k)), max(1, int(alt))
    x0, y0 = int(cx - w / 2), int(base - h)
    if x0 >= W or x0 + w <= 0 or y0 >= H or y0 + h <= 0 or w > 1500:
        return
    s = cv2.resize(sprite, (w, h), interpolation=cv2.INTER_AREA if k < 1 else cv2.INTER_LINEAR)
    if spec:
        s = s[:, ::-1]
    a0, b0, a1, b1 = max(0, -x0), max(0, -y0), min(w, W - x0), min(h, H - y0)
    s = s[b0:b1, a0:a1]
    a = s[..., 3:4].astype(np.float32) * (alfa / 255)
    r = im[y0 + b0:y0 + b1, x0 + a0:x0 + a1]
    r[:] = np.clip(r * (1 - a) + s[..., :3].astype(np.float32) * luce * a, 0, 255).astype(np.uint8)


class Banco:
    def __init__(self, sag):
        def apri(p):
            im = Image.open(p).convert('RGBA')
            c = np.array(ImageEnhance.Color(im.convert('RGB')).enhance(1.2)).astype(np.float32) * 1.35 + 6
            return np.dstack([np.clip(c, 0, 255).astype(np.uint8), np.array(im.getchannel('A'))])
        self.p, self.c = {}, {}
        for w in MONDI:
            for g in w['gente']:
                if g not in self.p:
                    fs = [apri(sag / f'{g}_{k}.png') for k in range(8)]
                    box = np.max([f[..., 3] for f in fs], 0) > 8
                    ys, xs = np.where(box.any(1))[0], np.where(box.any(0))[0]
                    self.p[g] = [f[ys[0]:ys[-1] + 1, xs[0]:xs[-1] + 1] for f in fs]
            for g in w['cose']:
                if g not in self.c:
                    f = apri(sag / f'{g}.png')
                    ys, xs = np.where((f[..., 3] > 8).any(1))[0], np.where((f[..., 3] > 8).any(0))[0]
                    self.c[g] = f[ys[0]:ys[-1] + 1, xs[0]:xs[-1] + 1]
        mano = apri(sag / 'mano.png')
        ys, xs = np.where((mano[..., 3] > 8).any(1))[0], np.where((mano[..., 3] > 8).any(0))[0]
        self.mano = mano[ys[0]:, xs[0]:xs[-1] + 1]
        al = self.mano[:, :, 3] > 40
        self.palmo = (float(np.where(al[:int(self.mano.shape[1] * .5)].any(0))[0].mean()), self.mano.shape[1] * .33)
        self.fondi, self.piani = [], []
        yy = np.arange(H)[:, None, None]
        for w in MONDI:
            if w['fondo']:
                f = Image.open(CITTA / f"{w['fondo']}.png").convert('RGB')
                hh = 1000
                f = f.resize((int(f.width * hh / f.height), hh), Image.LANCZOS)
                f = f.crop(((f.width - W) // 2, 0, (f.width + W) // 2, hh))
                off = int(500 - w['oriz'] * hh)
                im = Image.new('RGB', (W, H), w['nebbia'])
                if off > 0:
                    im.paste(f.crop((0, 0, W, 40)).resize((W, off + 2)).filter(ImageFilter.GaussianBlur(20)), (0, 0))
                im.paste(f, (0, off))
                im = ImageEnhance.Brightness(ImageEnhance.Color(im.filter(ImageFilter.GaussianBlur(2.2))).enhance(1.25)).enhance(1.0 if w['fondo'] != 'caverna' else 1.7)
                a = np.array(im).astype(np.float32)
            else:
                a = np.zeros((H, W, 3), np.float32) + np.float32(w['nebbia'])
                for k in range(9):
                    x = 60 + k * 120
                    cv2.fillConvexPoly(a, np.int32([(x, 0), (x + 20, 0), (x + (k - 4) * 60 + 90, 620), (x + (k - 4) * 60 - 40, 620)]), [(150, 30, 190), (40, 60, 210), (210, 40, 120)][k % 3])
                a = cv2.GaussianBlur(a, (0, 0), 14)
            fog = np.clip((yy - 300) / 230, 0, 1)
            a = a * (1 - fog) + np.float32(w['nebbia']) * fog
            a[:330] *= np.linspace(.42, .85, 330)[:, None, None]
            self.fondi.append(a.clip(0, 255).astype(np.uint8))
            t = np.array(Image.open(TEX / f"{w['tex']}.png").convert('RGB').resize((128, 128), Image.LANCZOS)).astype(np.float32)
            t = t / t.mean() * .85
            t = np.tile(t, (9, 9, 1)) * np.float32(w['tinta'])      # 1 unita' = 64 px, periodo 2
            self.piani.append(t.clip(0, 255).astype(np.uint8))
        self.nebbia = np.clip((yy - 440) / 420, 0, 1).astype(np.float32)
        fe = np.array(Image.open(TEX / 'Fabric.png').convert('L').resize((256, 256))).astype(np.float32)
        fe = np.tile(fe / fe.mean(), (5, 1))[..., None] * np.float32((18, 98, 62))
        self.panno = fe.clip(0, 255).astype(np.uint8)
        le = np.array(Image.open(TEX / 'Wood.png').convert('RGB').resize((64, 256))).astype(np.float32)
        self.legno = (np.tile(le / le.mean(), (5, 1, 1)) * np.float32((132, 66, 34))).clip(0, 255).astype(np.uint8)
        self.targhe = {}
        for c, (_, _, col, s) in CORSIA.items():
            w_ = 620 if c != 'B' else 1260
            im = Image.new('RGBA', (w_, 220), (0, 0, 0, 0))
            d = ImageDraw.Draw(im)
            scuro = tuple(int(v * .62) for v in col)
            d.rounded_rectangle((4, 4, w_ - 4, 216), 26, fill=(*scuro, 255))
            d.rounded_rectangle((4, 4, w_ - 4, 176), 26, fill=(*col, 255), outline=(255, 255, 255, 235), width=7)
            d.text((w_ // 2, 88), s, font=font(112), anchor='mm', fill=(255, 255, 255) if c != 'B' else (40, 22, 6))
            self.targhe[c] = np.array(im)
        r = random_(7)
        self.monete = [(r.uniform(-1, 1), r.uniform(.5, 1), r.uniform(0, 6)) for _ in range(12)]

    def quadro(self, f):
        t = f / FPS
        i = mondo(t)
        w = MONDI[i]
        im = self.fondi[i].copy()
        # pavimento che scorre
        o = (t * VS) % 2
        z0, z1, L_ = .72, 10., 8.
        src = np.float32([(576 - 256, (z1 - z0 - 0) * 64), (576 + 256, (z1 - z0) * 64), (576 + 256, 0), (576 - 256, 0)])
        m_ = cv2.getPerspectiveTransform(np.float32([(576 + a * 64, 1152 - (z + o) * 64) for a, z in ((-9, z1 - 1.5), (9, z1 - 1.5), (9, z0), (-9, z0))]), np.float32([px(a, z) for a, z in ((-9, z1 - 1.5), (9, z1 - 1.5), (9, z0), (-9, z0))]))
        g = cv2.warpPerspective(self.piani[i], m_, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP)
        y0 = 500
        k = self.nebbia[y0:]
        im[y0:] = (im[y0:] * (1 - k) + g[y0:] * k).astype(np.uint8)
        batt = (t / B) % 1
        # gente e oggetti ai lati, dal fondo in avanti
        passo = 1.15
        n0 = int(t * VS / passo)
        for n in range(n0 + 8, n0 - 2, -1):
            z = n * passo - t * VS + .9
            if not .78 < z < 8.6:
                continue
            tz = t + 0
            for lato in (-1, 1):
                w2 = w
                j = n * 2 + (lato > 0)
                cosa = (n + (lato > 0)) % 2
                x, y = px(lato * (1.60 if not cosa else 1.95), z)
                fade = min(1, (8.6 - z) / 2.2)
                if cosa:
                    nome = w2['cose'][(j // 2) % len(w2['cose'])]
                    alt = dict(Lamp1=2.0, CafeSet=.75, PokerTable=.7, CarPolice=.92, CarSport=.85, Palm=1.35, Barrel=.85, Crates=.95, TrashCan=.8, Stove=1.5, Safe=.9).get(nome, 1.25)
                    if nome.startswith('Car') or nome == 'PokerTable':
                        x += lato * .5 * G / z
                    posa(im, self.c[nome], x, y, alt * G / z, fade, .55 + .5 * min(1, 2.6 / z), spec=lato > 0 and nome.startswith('Car'))
                else:
                    nome = w2['gente'][(j // 2) % len(w2['gente'])]
                    fr = self.p[nome][int((t / B + n * .25) % 1 * 8)]
                    posa(im, fr, x, y, 1.55 * G / z, fade, .55 + .5 * min(1, 2.6 / z), spec=lato > 0)
        # tavolo: legno, panno, righe d'oro
        o = (t * VS * 128) % 256
        for xa, xb, tex in ((-1.12, 1.12, self.legno), (-1.02, 1.02, self.panno)):
            p = quad(xa, xb, .74, 9)
            h = 1024
            sorg = np.dstack([np.roll(tex, int(o), 0)[:h], np.full((h, tex.shape[1]), 255, np.uint8)])
            stendi(im, sorg, p)
        fg = np.clip((np.arange(500, 760) - 500) / 260, 0, 1)[:, None, None]
        im[500:760] = (im[500:760] * (.35 + .65 * fg) + np.float32(w['nebbia']) * .65 * (1 - fg)).astype(np.uint8)
        for X in (-1.02, 0, 1.02):
            a_, b_ = px(X - .012, 8.5), px(X, .74)
            cv2.fillConvexPoly(im, np.int32([px(X - .012, 8.5), px(X + .012, 8.5), px(X + .012, .74), px(X - .012, .74)]), (214, 168, 70), cv2.LINE_AA)
        # archi: il mondo nuovo si vede arrivare
        for j, w2 in enumerate(MONDI[1:], 1):
            z = ZH + (w2['t0'] - t) * V * .8
            if .9 < z < 8.5:
                x, y = px(0, z)
                r = 1.5 * G / z
                pts = np.int32([(x - r, y)] + [(x + r * m.cos(a), y - r * 1.55 + r * .95 * m.sin(a)) for a in np.linspace(m.pi, 2 * m.pi, 28)] + [(x + r, y)])
                sp = max(2, int(34 / z))
                strato = im.copy()
                cv2.polylines(strato, [pts], False, w2['neon'], sp * 3, cv2.LINE_AA)
                im = cv2.addWeighted(strato, .35, im, .65, 0)
                cv2.polylines(im, [pts], False, w2['neon'], sp, cv2.LINE_AA)
                cv2.polylines(im, [pts], False, (255, 255, 255), max(1, sp // 3), cv2.LINE_AA)
        # bersagli
        giu = dict(L=9., R=9.)
        su = dict(L=9., R=9.)
        for tn, c, d in NOTE:
            for h_ in ('LR' if c == 'B' else c):
                if tn <= t:
                    giu[h_] = 0 if t < tn + d else t - tn - d
                else:
                    su[h_] = min(su[h_], tn - t)
        for c in 'LR':
            xa, xb, col, _ = CORSIA[c]
            p = quad(xa + .03, xb - .03, ZH - .13, ZH + .17)
            acc = m.exp(-giu[c] * 9)
            if acc > .05:
                strato = im.copy()
                cv2.fillConvexPoly(strato, p.astype(np.int32), tuple(int(v + (255 - v) * .35) for v in col), cv2.LINE_AA)
                im = cv2.addWeighted(strato, .75 * acc, im, 1 - .75 * acc, 0)
            cv2.polylines(im, [p.astype(np.int32)], True, tuple(int(v + (255 - v) * (.35 + .6 * acc)) for v in col), 7, cv2.LINE_AA)
        # tessere
        for tn, c, d in sorted(NOTE, reverse=True):
            dt = tn - t
            if dt > 2.9 or dt + d < 0:
                continue
            xa, xb, col, _ = CORSIA[c]
            za, zb = ZH - .12 + max(0, dt) * V, ZH + .16 + dt * V
            if d:
                zf = ZH + (dt + d) * V
                p = quad(xa + .05, xb - .05, za, min(zf, 8.8))
                strato = im.copy()
                cv2.fillConvexPoly(strato, p.astype(np.int32), col, cv2.LINE_AA)
                im = cv2.addWeighted(strato, .78, im, .22, 0)
                cv2.polylines(im, [p.astype(np.int32)], True, (255, 255, 255), 3, cv2.LINE_AA)
            if dt >= 0:
                stendi(im, self.targhe[c], quad(xa + .02, xb - .02, za, min(zb, 8.9)), min(1, (2.9 - dt) / .5))
        # mani: si alzano prima del colpo e sbattono
        for c, s in (('L', -1), ('R', 1)):
            alto = 1.
            if su[c] < .13:
                alto = 1 + .8 * m.sin(m.pi * min(1, (.13 - su[c]) / .13 * .75)) if su[c] > .035 else su[c] / .035
            if giu[c] < .05:
                alto = 0
            elif giu[c] < .20:
                alto = min(alto, (giu[c] - .05) / .15)
            k = .92 * (1 + .07 * alto)
            x, y = px(s * .50, ZH - .03)
            y -= 62 * alto
            hs, ws = self.mano.shape[:2]
            px_, py_ = self.palmo
            spr = self.mano if s < 0 else self.mano[:, ::-1]
            pxs = px_ if s < 0 else ws - px_
            m2 = np.float32([[k, 0, x - pxs * k], [0, k, y - py_ * k]])
            m2[1, 2] -= 900
            lay = cv2.warpAffine(spr, m2, (W, H - 900), flags=cv2.INTER_AREA)
            omb = cv2.GaussianBlur(cv2.warpAffine(lay[..., 3], np.float32([[1, 0, 8 + 14 * alto], [0, 1, 12 + 60 * alto]]), (W, H - 900)), (0, 0), 7 + 6 * alto).astype(np.float32)[..., None] / 255 * (.5 - .22 * min(1, alto))
            rr = im[900:]
            a = lay[..., 3:4].astype(np.float32) / 255
            rr[:] = ((rr * (1 - omb)) * (1 - a) + lay[..., :3] * a).astype(np.uint8)
        # monete e lampi dei colpi
        for tn, c, d in NOTE:
            u = t - tn
            if 0 <= u < .55:
                xa, xb, col, _ = CORSIA[c]
                x, y = px((xa + xb) / 2, ZH + .05)
                if u < .16:
                    cv2.ellipse(im, (int(x), int(y)), (int((90 + 900 * u) * (1.7 if c == 'B' else 1)), int(40 + 420 * u)), 0, 0, 360, (255, 244, 200), max(1, int(12 * (1 - u / .16))), cv2.LINE_AA)
                for a_, b_, ph in self.monete[:12 if c == 'B' else 7]:
                    cx = x + a_ * (560 if c == 'B' else 360) * u * 1.9
                    cy = y - 40 - 950 * b_ * u + 2100 * u * u
                    rw = abs(m.cos(u * 14 + ph))
                    cv2.ellipse(im, (int(cx), int(cy)), (max(3, int(20 * rw)), 20), 0, 0, 360, (190, 120, 20), -1, cv2.LINE_AA)
                    cv2.ellipse(im, (int(cx), int(cy)), (max(2, int(15 * rw)), 15), 0, 0, 360, (255, 208, 70), -1, cv2.LINE_AA)
        # luci del mondo
        if i == 4:
            c = np.float32((255, 20, 30) if (t / B) % 1 < .5 else (30, 60, 255))
            im = (im * .84 + c * .16).astype(np.uint8)
        elif i == 3:
            c = np.float32([(255, 40, 180), (70, 60, 255), (255, 150, 40), (60, 220, 255)][int(t / B) % 4])
            kk = .18 * m.exp(-batt * 3)
            im = (im * (1 - kk) + c * kk).astype(np.uint8)
        u = t - w['t0']
        if i and u < .25:
            kk = .75 * m.exp(-u * 16)
            im = (im * (1 - kk) + np.float32(w['neon']) * kk).astype(np.uint8)
        z = 1 + .012 * m.exp(-batt * 9)
        if z > 1.001:
            im = cv2.warpAffine(im, np.float32([[z, 0, 540 * (1 - z)], [0, z, 1100 * (1 - z)]]), (W, H), flags=cv2.INTER_LINEAR)
        return self.scritte(Image.fromarray(im), t, i, w, u)

    def scritte(self, im, t, i, w, u):
        d = ImageDraw.Draw(im)
        nero = (16, 12, 20)
        d.text((W / 2, 215), 'Tap with your HANDS', font=font(66), anchor='mm', fill=BIANCO, stroke_width=9, stroke_fill=nero)
        fatti = sum(2 if c == 'B' else 1 for tn, c, _ in NOTE if tn <= t)
        soldi = int(sum((2 if c == 'B' else 1) * 5 * 2.6 ** mondo(tn + .001) for tn, c, _ in NOTE if tn <= t) * 3)
        ult = max([tn for tn, _, _ in NOTE if tn <= t], default=-9)
        s = 1 + .22 * m.exp(-(t - ult) * 14)
        d.rounded_rectangle((90, 280, 990, 300), 10, fill=(255, 255, 255, 60), outline=nero, width=3)
        d.rounded_rectangle((93, 283, 93 + 894 * t / FINE, 297), 7, fill=w['neon'])
        for w2 in MONDI[1:]:
            x = 93 + 894 * w2['t0'] / FINE
            d.ellipse((x - 11, 279, x + 11, 301), fill=w2['neon'], outline=nero, width=4)
        M.incolla(im, M.cartello([(f'${soldi:,}', VERDE)], 62, False), 300, 360, s)
        d.text((985, 360), f'x{fatti}', font=font(54), anchor='rm', fill=BIANCO, stroke_width=8, stroke_fill=nero)
        fin = t - (MONDI[-1]['t0'] + 4 * BAR)
        if u < 1.5 and fin < 0:
            a = min(1, (1.5 - u) * 5)
            c = tuple(w['neon'])
            M.incolla(im, M.cartello([(f'LEVEL {i + 1}', BIANCO), (w['nome'], c)], 104, False), W / 2, 640, 1 + .5 * m.exp(-u * 16), -2, a)
        elif i == 4 and w['t0'] + 2 * BAR < t < w['t0'] + 2 * BAR + 1.3:
            M.incolla(im, M.cartello([("DON'T STOP!", ROSSO)], 120, False), W / 2 + 6 * m.sin(t * 60), 620, 1, -2)
        for tn, c, dd in NOTE:
            if dd and -.1 < t - tn < min(dd, .8):
                M.incolla(im, M.cartello([('HOLD ' + CORSIA[c][3], BIANCO)], 84, False), W / 2, 850 if u < 1.5 else 640)
        if fin >= 0:
            M.incolla(im, M.cartello([('YOU OWN', BIANCO), ('THE CASINO!', GIALLO)], 116, False), W / 2, 610, 1 + .6 * m.exp(-fin * 14), -2)
            if fin > .5:
                M.incolla(im, M.cartello([('HUSTLE', GIALLO)], 150, False), W / 2, 900, 1 + .4 * m.exp(-(fin - .5) * 14))
                d.text((W / 2, 1000), 'COMING SOON TO PC', font=font(50), anchor='mm', fill=VERDE, stroke_width=8, stroke_fill=nero)
        return im


def random_(s):
    import random
    return random.Random(s)


def audio(path):
    sp = importlib.util.spec_from_file_location('score', ROOT / 'Tools/Audio/score.py')
    z = importlib.util.module_from_spec(sp)
    arg, sys.argv = sys.argv, ['score.py', 'nessuno']  # altrimenti riscrive i suoni del gioco
    try:
        sp.loader.exec_module(z)
    finally:
        sys.argv = arg
    n = int(SR * FINE)
    fxs, mus = np.zeros((2, n + SR * 5)), np.zeros((2, n + SR * 5))
    rng, cache = np.random.default_rng(4), {}

    def put(dst, t, y, g=1., pan=0.):
        y = np.array([y, y]) if y.ndim == 1 else y
        i = int(max(0, t) * SR)
        k = min(y.shape[1], dst.shape[1] - i)
        dst[0, i:i + k] += y[0, :k] * g * min(1, 1 - pan)
        dst[1, i:i + k] += y[1, :k] * g * min(1, 1 + pan)

    def fx(nome, t, g=.6, pan=0., dur=None):
        if nome not in cache:
            cache[nome] = suono(nome)
        y = cache[nome]
        if dur:
            y = y[:, :int(dur * SR)].copy()
            y *= np.minimum(1, np.linspace(dur * 8, 0, y.shape[1]))
        put(fxs, t, y, g, pan)
    accordi = [(58, 62, 65, 67), (55, 59, 65, 68), (60, 63, 67, 70), (53, 57, 63, 67)] * 2 + [(51, 55, 58, 60), (52, 55, 58, 61), (53, 58, 62, 65), (55, 59, 65, 68), (60, 63, 67, 70), (53, 57, 63, 67), (58, 62, 65, 67), (58, 62, 65, 67)]
    radici = [34, 31, 36, 29, 34, 31, 36, 29, 39, 40, 41, 43, 36, 29, 34, 34]
    swing = suono('musica_casino')
    brano = np.concatenate([swing] * 2, 1)[:, :n]
    k = np.arange(int(SR * 1.3)) / SR
    boom = np.sin(2 * np.pi * (38 * k + 7 * (1 - np.exp(-k * 22)))) * np.exp(-k * 3.6) + z.lowpass(rng.standard_normal(len(k)), 1800) * np.exp(-k * 16) * .8
    pompa = np.ones(mus.shape[1])
    for i, w in enumerate(MONDI):
        a, b = int(w['t0'] * SR), int(w['t1'] * SR)
        y = brano[:, a:b].copy()
        # la grotta e' ovattata, il vicolo si apre, poi il pezzo e' pieno
        if i < 2:
            y = np.array([z.lowpass(c, (650, 2200)[i]) for c in y]) * (1.25, 1.05)[i]
        if i == 4:
            y = np.array([z.highpass(c, 260) for c in y]) * .8
        r = min(400, y.shape[1])
        y[:, :r] *= np.linspace(0, 1, r)
        y[:, -r:] *= np.linspace(1, 0, r)
        mus[:, a:b] += y[:, :b - a] * .8
        for q in range(w['n'] * 4):
            t = w['t0'] + q * B
            root = radici[int(round(t / BAR - .49)) % 16] if False else radici[int(t / BAR + 1e-6) % 16]
            put(mus, t, z.kick(1.1), .85)
            ii = int(t * SR)
            e = np.arange(int(SR * .2)) / (SR * .2)
            pompa[ii:ii + len(e)] = np.minimum(pompa[ii:ii + len(e)], .5 + .5 * e)
            if i:
                put(mus, t + B / 2, z.hat(1.6, i > 1), .75)
            if i and q % 2:
                put(mus, t, z.snare(1.1), .75)
            if i >= 2:
                s = np.arange(int(SR * B * .42)) / SR
                f = z.hz(root + 12)
                y = sum(np.sin(2 * np.pi * f * h * s) / h for h in range(1, 9 + 6 * (i >= 3))) * np.exp(-s * 4) * np.minimum(1, s * 200) * np.minimum(1, (B * .42 - s) * 80)
                put(mus, t + B / 2, y, .34)
                if i >= 3:
                    put(mus, t + B * .75, y, .26)
            if i == 4:
                for h in range(4):
                    put(mus, t + h * B / 4, z.snare(.35 + .1 * (h == 0)), .35)
        put(fxs, w['t0'], boom, .9)
        if i:
            r = np.arange(int(SR * BAR / 2)) / SR
            put(fxs, w['t0'] - BAR / 2, z.highpass(rng.standard_normal(len(r)), 1500) * (r / r[-1]) ** 2.4, .30)
            fx('livello', w['t0'] + .02, .45)
    fx('giro_goccia', 0, .5, dur=5)
    fx('sirena', MONDI[4]['t0'], .38, dur=3), fx('sirena', MONDI[4]['t0'] + 2 * BAR, .38, dur=3)
    fx('giro_folla', MONDI[3]['t0'], .4, dur=7)
    fx('esulta', MONDI[5]['t0'], .5), fx('esulta', FINE - BAR, .8), fx('cassa', FINE - BAR + .5, .9), fx('vittoria', FINE - BAR, .5)
    # ogni colpo suona: una nota dell'accordo, lo schiaffo sul tavolo e una moneta
    g = np.arange(int(SR * .12)) / SR
    sch = z.band(rng.standard_normal(len(g)), 500, 5200) * np.exp(-g * 55) + np.sin(2 * np.pi * 150 * g) * np.exp(-g * 38) * .9
    for j, (t, c, d) in enumerate(NOTE):
        ac = accordi[int(t / BAR + 1e-6) % 16]
        pan = dict(L=-.35, R=.35, B=0)[c]
        gradi = [ac[(j * 2 + (c == 'R')) % 4] + 12] + ([ac[0] + 12, ac[2] + 12, ac[3] + 24] if c == 'B' else [])
        for nn in gradi:
            put(fxs, t, z.vibes(nn + 12, max(.3, d), 1), .62 if c != 'B' else .5, pan)
        put(fxs, t, sch, .75 if c != 'B' else 1.1, pan)
        if c == 'B':
            put(fxs, t, z.snare(1.2), .6)
            fx('moneta', t, .4)
    x = (mus * pompa * .62 + fxs * .8)[:, :n]
    x[:, -int(.25 * SR):] *= np.linspace(1, 0, int(.25 * SR))
    x = np.tanh(x * 1.1)
    x *= .93 / np.abs(x).max()
    with wave.open(str(path), 'wb') as f:
        f.setnchannels(2), f.setsampwidth(2), f.setframerate(SR)
        f.writeframes((x.T * 32767).astype('<i2').tobytes())


BANCO = None


def avvia(sag):
    global BANCO
    BANCO = Banco(sag)


def pezzo(f):
    return BANCO.quadro(f).tobytes()


if __name__ == '__main__':
    sag, out = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2])
    if '--fogli' in sys.argv:
        i = sys.argv.index('--fogli')
        dest = pathlib.Path(sys.argv[i + 2])
        dest.mkdir(parents=True, exist_ok=True)
        avvia(sag)
        for j, t in enumerate(sys.argv[i + 1].split(',')):
            BANCO.quadro(int(float(t) * FPS)).save(dest / f'{j:03d}.jpg', quality=92)
        sys.exit()
    suoni = out.with_suffix('.wav')
    audio(suoni)
    if '--audio' in sys.argv:
        sys.exit()
    from multiprocessing import Pool
    tot = round(FINE * FPS)
    ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-i', str(suoni), '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '20', '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-vf', 'scale=out_color_matrix=bt709', '-af', 'loudnorm=I=-13:TP=-2:LRA=9,alimiter=limit=0.8:level=false', '-ar', '44100', '-c:a', 'aac', '-b:a', '256k', '-shortest', '-movflags', '+faststart', str(out)], stdin=subprocess.PIPE)
    with Pool(4, avvia, (sag,)) as p:
        for b in p.imap(pezzo, range(tot), chunksize=4):
            ff.stdin.write(b)
    ff.stdin.close()
    ff.wait()
    suoni.unlink()
    print('durata', round(FINE, 2), 'fotogrammi', tot, 'colpi', len(NOTE))
