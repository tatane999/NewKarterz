"""Touffes de feuillage et fleurs peintes, 4 x 2 cases de 256 px avec transparence -> assets/slice/veg.webp"""
import numpy as np, os; from PIL import Image, ImageDraw, ImageFilter
Z = 4; N = 256; r = np.random.RandomState(3)
def feuille(d, x, y, a, l, w, c, nerv=None):
    k = np.linspace(0, 1, 9); e = np.sin(np.pi * k ** .8) * w; P = [(x + np.cos(a) * l * t - np.sin(a) * q, y + np.sin(a) * l * t + np.cos(a) * q) for t, q in zip(k, e)] + [(x + np.cos(a) * l * t + np.sin(a) * q, y + np.sin(a) * l * t - np.cos(a) * q) for t, q in zip(k[::-1], e[::-1])]; d.polygon(P, fill=c)
    if nerv: d.line([(x, y), (x + np.cos(a) * l * .9, y + np.sin(a) * l * .9)], fill=nerv, width=max(1, int(w * .14)))
def fini(im): return im.resize((N, N), Image.LANCZOS)
def case(k):
    im = Image.new('RGBA', (N * Z, N * Z), (0, 0, 0, 0)); d = ImageDraw.Draw(im); C = N * Z / 2
    if k in (0, 7):
        pal = [('#2f6b3a', '#3d7d42'), ('#3f8a45', '#559c4d'), ('#5aa84c', '#77bd5a'), ('#7cc257', '#9bd56a')] if k == 0 else [('#245a38', '#2f6b3f'), ('#2f7544', '#418a4e'), ('#46934c', '#5fab58'), ('#66b055', '#85c767')]
        for j in range(4):
            for i in range(15): a = r.uniform(0, 6.283); q = np.sqrt(r.rand()) * C * (.74 - .06 * j); x, y = C + np.cos(a) * q, C + np.sin(a) * q - j * C * .05; an = a + r.normal(0, .7); l = r.uniform(.24, .36) * C * (1 if k == 0 else .8); c, n = pal[j]; feuille(d, x - np.cos(an) * l * .5, y - np.sin(an) * l * .5, an, l, l * (.27 if k == 0 else .34), c, n)
    elif k in (1, 2, 3):
        pal = {1: ['#3e6fd0', '#5b8ee6', '#7fb0f4', '#b4d6ff'], 2: ['#8a55c4', '#a877de', '#c79cf0', '#e8cfff'], 3: ['#d8568a', '#ee7fa9', '#f9a9c6', '#ffd9e6']}[k]
        for j in range(4):
            for i in range(26 - j * 3):
                a = r.uniform(0, 6.283); q = np.sqrt(r.rand()) * C * (.76 - .12 * j); x, y = C + np.cos(a) * q - j * C * .05, C + np.sin(a) * q - j * C * .06; s = C * r.uniform(.12, .15); o = r.uniform(0, 1.57)
                for m in range(4): b = o + m * np.pi / 2; d.ellipse([x + np.cos(b) * s * .62 - s * .62, y + np.sin(b) * s * .62 - s * .62, x + np.cos(b) * s * .62 + s * .62, y + np.sin(b) * s * .62 + s * .62], fill=pal[j])
                d.ellipse([x - s * .2, y - s * .2, x + s * .2, y + s * .2], fill=pal[max(0, j - 2)] if j > 1 else pal[j + 1])
    elif k == 4:
        for i in range(22): a = r.uniform(0, 6.283); q = np.sqrt(r.rand()) * C * .7; an = r.uniform(0, 6.283); feuille(d, C + np.cos(a) * q, C + np.sin(a) * q, an, C * .26, C * .10, ('#3f8a45', '#5aa84c', '#2f6b3a')[i % 3])
        for j in range(3):
            for i in range(15): a = r.uniform(0, 6.283); q = np.sqrt(r.rand()) * C * .72; x, y = C + np.cos(a) * q, C + np.sin(a) * q; s = C * .12; c = ('#c92a35', '#ec4350', '#ff7a7a')[j]; [d.ellipse([x + np.cos(b) * s * .6 - s * .6, y + np.sin(b) * s * .6 - s * .6, x + np.cos(b) * s * .6 + s * .6, y + np.sin(b) * s * .6 + s * .6], fill=c) for b in np.arange(5) * 1.2566]; d.ellipse([x - s * .22, y - s * .22, x + s * .22, y + s * .22], fill='#ffe28a')
    elif k == 5:
        for j in range(4):
            for i in range(34):
                a = r.uniform(0, 6.283); q = np.sqrt(r.rand()) * C * .55; x, y = C + np.cos(a) * q, C + np.sin(a) * q; c = ('#1f5a48', '#2c7455', '#46945f', '#74b56c')[j]
                for m in range(7): b = a + r.normal(0, .8); l = C * r.uniform(.22, .40); d.line([(x, y), (x + np.cos(b) * l, y + np.sin(b) * l)], fill=c, width=int(C * .022))
    else:
        for j in range(3):
            for i in range(26): x = C + r.normal(0, .30) * C; l = C * r.uniform(1.0, 1.75) * (1 - j * .12); a = (x - C) / C * .5 + r.normal(0, .16); w = C * .035; c = ('#4c8d45', '#76b551', '#b3d867')[j]; d.polygon([(x - w, N * Z), (x + w, N * Z), (x + np.sin(a) * l, N * Z - np.cos(a) * l)], fill=c)
    return fini(im)
A = np.zeros((2 * N, 4 * N, 4), 'u1')
for k in range(8):
    a = np.asarray(case(k)).astype(float); m = a[..., 3:] / 255.; c = a[..., :3].copy(); b = c * m; w = m.copy() # couleur prolongée hors du contour, pour des bords sans liseré
    for q in range(7): f = lambda z: np.asarray(Image.fromarray(np.clip(z, 0, 255).astype('u1')).filter(ImageFilter.GaussianBlur(3)), float); bb = np.stack([f(b[..., i]) for i in range(3)], -1); ww = f(w[..., 0] * 255)[..., None] / 255; b = np.where(m > .5, c, bb / np.maximum(ww, .02)) * 1.; w = np.maximum(m, (ww > .02) * 1.); b = b * w
    A[(k // 4) * N:(k // 4 + 1) * N, (k % 4) * N:(k % 4 + 1) * N] = np.concatenate([np.clip(b, 0, 255), a[..., 3:]], -1)
Image.fromarray(A).save('assets/slice/veg.webp', quality=88, method=6, exact=True); print(os.path.getsize('assets/slice/veg.webp') // 1024, 'Ko'); bg = Image.new('RGBA', (4 * N, 2 * N), '#cfe3ee'); bg.alpha_composite(Image.fromarray(A)); bg.convert('RGB').save('/tmp/claude-0/s/911426729569/scratchpad/veg.png')
