"""Finitura del volo: colore, alone, vignetta e due scritte. Senza audio: la musica si mette in TikTok.

python volo_montaggio.py cartella uscita.mp4 [--fogli t,t cartella]
"""
from montaggio import *
from volo import DUR


def scritta(righe, y, corpo, emo=''):
    f = ImageFont.truetype(str(QUI / 'Fonts/TikTokSans.ttf'), corpo)
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    om = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d, o = ImageDraw.Draw(im), ImageDraw.Draw(om)
    for i, r in enumerate(righe):
        ultimo = emo and i == len(righe) - 1
        w = f.getlength(r) + (corpo * 1.35 if ultimo else 0)
        x, yy = (W - w) / 2, y + i * corpo * 1.24
        o.text((x, yy), r, font=f, fill=(0, 0, 0, 230), stroke_width=9, stroke_fill=(0, 0, 0, 230))
        d.text((x, yy), r, font=f, fill=(255, 255, 255, 255), stroke_width=3, stroke_fill=(0, 0, 0, 255))
        if ultimo:
            e = ImageFont.truetype('/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf', 109)
            g = Image.new('RGBA', (136, 128), (0, 0, 0, 0))
            ImageDraw.Draw(g).text((0, 0), emo, font=e, embedded_color=True)
            k = int(corpo * 1.12)
            g = g.resize((k, int(k * .94)), Image.LANCZOS)
            im.alpha_composite(g, (int(x + f.getlength(r) + corpo * .22), int(yy + corpo * .1)))
    return Image.alpha_composite(om.filter(ImageFilter.GaussianBlur(9)), im)


_y, _x = np.mgrid[0:H, 0:W]
VIGN = (1 - .34 * np.clip(((_x / W - .5) ** 2 * 1.5 + (_y / H - .5) ** 2 * 1.9) * 1.5, 0, 1))[..., None].astype(np.float32)
CARTELLI = {}


def quadro(cart, f):
    t = f / FPS
    im = Image.open(cart / f'{f:04d}.jpg').convert('RGB').resize((W, H), Image.LANCZOS).filter(ImageFilter.UnsharpMask(2.2, 75, 2))
    a = np.asarray(im).astype(np.float32) / 255
    a = np.clip(a, 0, 1) ** .74 * 1.10
    luci = np.clip((a - .66) * 2.2, 0, 1)
    al = np.asarray(Image.fromarray((luci * 255).astype(np.uint8)).resize((180, 320)).filter(ImageFilter.GaussianBlur(5)).resize((W, H), Image.BICUBIC)).astype(np.float32) / 255
    a = 1 - (1 - np.clip(a, 0, 1)) * (1 - al * np.float32((.40, .26, .18)))
    g = a.mean(2, keepdims=True)
    a = g + (a - g) * 1.14
    a = (a - .5) * 1.05 + .5
    a = a * VIGN + np.random.default_rng(f).normal(0, .010, (H, W, 1)).astype(np.float32)
    im = Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8))
    if not CARTELLI:
        CARTELLI['a'] = scritta(['We flew a drone through', 'our indie game'], 1290, 68, '\U0001F92F')
        CARTELLI['b'] = scritta(['HUSTLE', ], 1240, 150)
        CARTELLI['c'] = scritta(['1-4 player co-op  •  coming soon to PC'], 1430, 48)
    def metti(k, forza):
        if forza > .01:
            c = CARTELLI[k]
            if forza < 1:
                c = c.copy()
                c.putalpha(c.getchannel('A').point(lambda v: int(v * forza)))
            im.paste(c, (0, 0), c)
    metti('a', min(1, max(0, (4.6 - t) * 3)))
    metti('c', min(1, max(0, (t - 18.2) * 3)))
    return im


def pezzo(arg):
    return quadro(*arg).tobytes()


if __name__ == '__main__':
    cart, out = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2])
    if '--fogli' in sys.argv:
        i = sys.argv.index('--fogli')
        dest = pathlib.Path(sys.argv[i + 2])
        dest.mkdir(parents=True, exist_ok=True)
        for j, f in enumerate(sys.argv[i + 1].split(',')):
            quadro(cart, int(f)).save(dest / f'{j:03d}.jpg', quality=92)
        sys.exit()
    from multiprocessing import Pool
    tot = round(DUR * FPS)
    ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'medium', '-crf', '22', '-maxrate', '18M', '-bufsize', '30M', '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-vf', 'scale=out_color_matrix=bt709', '-movflags', '+faststart', str(out)], stdin=subprocess.PIPE)
    with Pool(4) as p:
        for b in p.imap(pezzo, ((cart, f) for f in range(tot)), chunksize=4):
            ff.stdin.write(b)
    ff.stdin.close()
    ff.wait()
    print('durata', DUR, 'fotogrammi', tot)
