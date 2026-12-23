"""Feuillages des lieux du jeu : reprend les huit cases de la tranche et ajoute le houppier dessiné feuille à feuille, la forêt lointaine, le massif de bougainvillées et la haie.
python tools/decor/feuillage.py -> assets/lieux/veg.webp (4 x 3 cases de 256 px)"""
import numpy as np, os; from PIL import Image, ImageDraw, ImageFilter
Z = 4; N = 256; W = N * Z; C = W / 2; r = np.random.RandomState(11); os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
def mel(a, b, t): h = lambda c: np.array([int(c[i:i + 2], 16) for i in (1, 3, 5)], float); return tuple(int(q) for q in np.clip(h(a) * (1 - t) + h(b) * t, 0, 255))
def feuille(d, x, y, a, l, w, c):
    k = np.linspace(0, 1, 7); e = np.sin(np.pi * k ** .75) * w; ca, sa = np.cos(a), np.sin(a); d.polygon([(x + ca * l * t - sa * q, y + sa * l * t + ca * q) for t, q in zip(k, e)] + [(x + ca * l * t + sa * q, y + sa * l * t - ca * q) for t, q in zip(k[::-1], e[::-1])], fill=c)
def bouquets(n, R): # petites masses rangées du fond vers l'avant, plus hautes = plus claires
    P = []
    while len(P) < n:
        a, q = r.uniform(0, 6.283), np.sqrt(r.rand()) * R; x, y = np.cos(a) * q, np.sin(a) * q * .92; P.append((x, y))
    return sorted(P, key=lambda p: -p[1] * .6 - r.rand() * .5 * R)
def houppier(fonce, moyen, clair, vif, n=17, tf=.075, fleur=None):
    im = Image.new('RGBA', (W, W), (0, 0, 0, 0)); d = ImageDraw.Draw(im); P = bouquets(n, C * .60)
    for (x, y) in P: # fond sombre découpé
        for i in range(26): a = r.uniform(0, 6.283); q = C * r.uniform(.06, .27); feuille(d, C + x + np.cos(a) * q, C + y + np.sin(a) * q * .85 + C * .05, a + r.normal(0, .5), C * tf * r.uniform(1.0, 1.7), C * tf * .36, mel(fonce, moyen, r.uniform(0, .30)))
    for j, (x, y) in enumerate(P):
        hau = .5 - y / (C * 1.4); B = C * r.uniform(.18, .25)
        for m in range(4): # quatre passes : dessous, corps, dessus, éclats
            for i in range((22, 24, 20, 8)[m]):
                a = r.uniform(0, 6.283); q = np.sqrt(r.rand()) * B * (1.05, .95, .80, .62)[m]; px, py = C + x + np.cos(a) * q, C + y + np.sin(a) * q * .72 - B * (-.18, .02, .26, .42)[m]; an = -np.pi / 2 + (a + np.pi / 2 if m < 2 else r.normal(0, 1.1)); c = (mel(fonce, moyen, r.uniform(.2, .7)), mel(moyen, clair, r.uniform(0, .35) + hau * .1), mel(moyen, clair, np.clip(r.uniform(.45, 1.) + hau * .2 - .1, 0, 1)), mel(clair, vif, r.uniform(.3, 1)))[m]
                if fleur and m > 0 and r.rand() < (.0, .75, .85, .9)[m]:
                    s = C * tf * .52; c = mel(fleur[min(2, m - 1)], fleur[min(3, m)], r.rand()); [d.ellipse([px + np.cos(b) * s * .7 - s * .62, py + np.sin(b) * s * .7 - s * .62, px + np.cos(b) * s * .7 + s * .62, py + np.sin(b) * s * .7 + s * .62], fill=c) for b in (0.3, 1.87, 3.44, 5.01)]
                else: feuille(d, px, py, an, C * tf * r.uniform(.8, 1.35), C * tf * r.uniform(.26, .36), c)
    return im
def foret(): # couronnes serrées vues de loin
    im = Image.new('RGBA', (W, W), (0, 0, 0, 0)); d = ImageDraw.Draw(im); P = sorted([(r.uniform(-.66, .66) * C, r.uniform(-.42, .50) * C) for _ in range(20)], key=lambda p: p[1])
    for x, y in P:
        R = C * r.uniform(.20, .30); t = r.uniform(-.10, .14)
        for m, (dy, k, c0, c1) in enumerate(((.10, 1.05, '#1c4238', '#23503c'), (-.02, .95, '#2c6140', '#397343'), (-.20, .74, '#4a8845', '#5f9c48'), (-.34, .46, '#7fb04e', '#9cc458'))):
            for i in range((40, 34, 26, 13)[m]): a = r.uniform(0, 6.283); q = np.sqrt(r.rand()) * R * k; s = R * r.uniform(.12, .20); px, py = C + x + np.cos(a) * q, C + y + np.sin(a) * q * .80 + dy * R; c = mel(c0, c1, np.clip(r.rand() + t, 0, 1)); d.ellipse([px - s, py - s * .8, px + s, py + s * .8], fill=c)
    return im
cases = [houppier('#173f33', '#2f6f3a', '#6fa83f', '#bcd45c'), foret(), houppier('#1f4a38', '#3a7a3e', '#79ae48', '#b9d865', 16, .070, ['#c93f86', '#e4609f', '#f58dbb', '#ffc4dc']), houppier('#1d4a34', '#3b7f3c', '#83b944', '#cfe06a', 22, .055)]
A = np.zeros((3 * N, 4 * N, 4), 'u1'); A[:2 * N] = np.asarray(Image.open('assets/slice/veg.webp').convert('RGBA'))[:2 * N, :4 * N]
for k, im in enumerate(cases):
    a = np.asarray(im.resize((N, N), Image.LANCZOS)).astype(float); m = a[..., 3:] / 255.; c = a[..., :3].copy(); b = c * m; w = m.copy()
    for q in range(7): f = lambda z: np.asarray(Image.fromarray(np.clip(z, 0, 255).astype('u1')).filter(ImageFilter.GaussianBlur(3)), float); bb = np.stack([f(b[..., i]) for i in range(3)], -1); ww = f(w[..., 0] * 255)[..., None] / 255; b = np.where(m > .5, c, bb / np.maximum(ww, .02)); w = np.where(m > .5, 1., np.clip(ww * 3, 0, 1)); b = b * w
    A[2 * N:, k * N:(k + 1) * N] = np.concatenate([np.clip(np.where(w > .02, b / np.maximum(w, .02), c.mean((0, 1))), 0, 255), a[..., 3:]], -1)
Image.fromarray(A).save('assets/lieux/veg.webp', quality=88, method=6, exact=True); print(A.shape, os.path.getsize('assets/lieux/veg.webp') // 1024, 'Ko')
import sys
if len(sys.argv) > 1: g = Image.new('RGBA', (4 * N, 3 * N), '#cfe3ee'); g.alpha_composite(Image.fromarray(A)); g.convert('RGB').save(sys.argv[1])
