"""Végétation du jeu, 4 x 4 cases de 256 px -> assets/lieux/veg.webp : les deux premières rangées viennent de la tranche (assets/slice/veg.webp), les deux autres sont peintes ici.
8 roseau 9 salicorne 10 lavande de mer 11 herbe blonde 12 iris 13 tamaris en fleur 14 fleurs des champs 15 feuillage clair (tilleul, saule) ; 8 à 12 et 14 poussent debout, les autres sont des touffes rondes"""
import numpy as np, os, sys; from PIL import Image, ImageDraw, ImageFilter
Z = 4; N = 256; r = np.random.RandomState(8); C = N * Z / 2; B = N * Z
def lame(d, x, y, a, l, w, c, courbe=0., pointe=.9, n=10):
    """brin effilé qui part de (x, y), angle a depuis la verticale, courbé"""
    t = np.linspace(0, 1, n); an = a + courbe * t; px = x + np.r_[0, np.cumsum(np.sin(an[1:]) * l / (n - 1))]; py = y - np.r_[0, np.cumsum(np.cos(an[1:]) * l / (n - 1))]; e = w * (1 - t ** 2 * pointe); d.polygon([(a_ - np.cos(q) * k, b - np.sin(q) * k) for a_, b, q, k in zip(px, py, an, e)] + [(a_ + np.cos(q) * k, b + np.sin(q) * k) for a_, b, q, k in list(zip(px, py, an, e))[::-1]], fill=c); return px, py, an
def feuille(d, x, y, a, l, w, c, nerv=None): k = np.linspace(0, 1, 9); e = np.sin(np.pi * k ** .8) * w; P = [(x + np.cos(a) * l * t - np.sin(a) * q, y + np.sin(a) * l * t + np.cos(a) * q) for t, q in zip(k, e)] + [(x + np.cos(a) * l * t + np.sin(a) * q, y + np.sin(a) * l * t - np.cos(a) * q) for t, q in zip(k[::-1], e[::-1])]; d.polygon(P, fill=c); nerv and d.line([(x, y), (x + np.cos(a) * l * .9, y + np.sin(a) * l * .9)], fill=nerv, width=max(1, int(w * .14)))
def rond(d, x, y, s, c): d.ellipse([x - s, y - s, x + s, y + s], fill=c)
def case(k):
    im = Image.new('RGBA', (B, B), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    if k == 8: # roseau : cannes, longues feuilles, plumeaux roses et bruns
        for j, (ct, cf) in enumerate((('#7c8248', '#6f8a4a'), ('#a49a58', '#8fa558'), ('#cdbb78', '#b9c270'))):
            for i in range(9):
                x = C + r.normal(0, .26) * C; a = (x - C) / C * .16 + r.normal(0, .04); l = B * r.uniform(.66, .97) * (1 - .05 * j); px, py, an = lame(d, x, B, a, l, C * .013, ct, r.normal(0, .10), .5)
                for m in range(4): q = r.randint(2, 8); s = r.choice([-1, 1]); lame(d, px[q], py[q], an[q] + s * r.uniform(.35, .8), C * r.uniform(.28, .48), C * .024, cf, s * r.uniform(.4, 1.1), 1.)
                if j and r.rand() < .85: # plumeau
                    e = r.choice([-1, 1]); cp = [('#8a6658', '#b48c78'), ('#a07a68', '#d3ab90'), ('#b8917c', '#e6c6ac')][r.randint(3)]
                    for m in range(26): t = m / 25; q = (px[-1] + e * t * t * C * .10, py[-1] - C * .02 + (1 - t) * C * .22 - C * .12); lame(d, q[0], q[1], e * (.35 + r.normal(0, .5)), C * r.uniform(.07, .13) * (1.1 - .5 * t), C * .012, cp[m % 2], e * .6, 1.)
    elif k == 9: # salicorne : petites chandelles charnues, vertes au pied, rouges au bout
        def tige(x, y, a, l, p):
            n = max(3, int(l / (C * .075))); g = np.array([110, 156, 74.]); ro = np.array([[214, 66, 92.], [232, 112, 98], [186, 48, 84]][r.randint(3)])
            for i in range(n): t = i / n; c = g * (1 - min(1, t * 1.5 + .25 * p)) + ro * min(1, t * 1.5 + .25 * p); c = np.clip(c * r.uniform(.92, 1.10), 0, 255).astype(int); s = C * (.034 - .010 * t); yy = y - np.cos(a) * l * (t + .5 / n); xx = x + np.sin(a) * l * (t + .5 / n); e = l / n * .62; d.ellipse([xx - s, yy - e, xx + s, yy + e], fill=tuple(c)); d.ellipse([xx - s * .55, yy - e * .7, xx - s * .05, yy + e * .1], fill=tuple(np.clip(c * 1.22 + 14, 0, 255).astype(int)))
            if p < 2: [tige(x + np.sin(a) * l * q, y - np.cos(a) * l * q, a + s * r.uniform(.4, .75), l * r.uniform(.40, .62), p + 1) for q in (.28, .48, .68) for s in (-1, 1) if r.rand() < .78]
        for i in range(12): x = C + np.clip(r.normal(0, .20), -.4, .4) * C; tige(x, B - r.rand() * C * .06, (x - C) / C * .45 + r.normal(0, .10), C * r.uniform(.7, 1.2), 0)
    elif k == 10: # lavande de mer : rosette, rameaux fins, nuages lilas
        for i in range(12): a = r.uniform(-1.35, 1.35); feuille(d, C, B, -np.pi / 2 + a, C * r.uniform(.30, .5), C * .075, ('#5f7f4c', '#7a9a5a')[i % 2], '#93b070')
        for i in range(15):
            a = r.uniform(-.75, .75); px, py, an = lame(d, C + r.normal(0, .06) * C, B, a, C * r.uniform(1.0, 1.7), C * .012, '#8a9a6a', r.normal(0, .3), .5)
            for q in range(4, 10):
                for s in (-1, 1): x2, y2, _ = lame(d, px[q], py[q], an[q] + s * r.uniform(.5, .9), C * r.uniform(.12, .26), C * .007, '#8a9a6a'); [rond(d, x2[m] + r.normal() * C * .02, y2[m] + r.normal() * C * .02, C * r.uniform(.016, .030), ('#8e74cf', '#b19ae8', '#d3c2f8', '#9f86dc')[r.randint(4)]) for m in range(3, 10, 2)]
    elif k == 11: # herbe blonde : touffe de graminées, épis légers
        for j in range(3):
            for i in range(24): x = C + r.normal(0, .24) * C; a = (x - C) / C * .75 + r.normal(0, .14); px, py, an = lame(d, x, B, a, C * r.uniform(.9, 1.75) * (1 - .1 * j), C * .020, ('#a08a52', '#cdb676', '#efdda2')[j], a * r.uniform(.3, .9), 1.); (i % 4 == 0) and [lame(d, px[-1 - m // 3], py[-1 - m // 3], an[-1] + (-1) ** m * .5, C * .07, C * .010, ('#d9bf86', '#f4e6b4')[m % 2]) for m in range(8)]
    elif k == 12: # iris du faîtage
        for j in range(3):
            for i in range(11): x = C + r.normal(0, .24) * C; lame(d, x, B, (x - C) / C * .5 + r.normal(0, .12), C * r.uniform(.8, 1.45) * (1 - .1 * j), C * .052, ('#3f7a48', '#5f9f54', '#93c46a')[j], r.normal(0, .3), 1.)
        for x0, h in ((-.42, 1.35), (.02, 1.66), (.40, 1.42), (-.16, 1.06), (.24, .98)):
            x = C + x0 * C; y = B - h * C; d.line([(x, B), (x, y)], fill='#5a9450', width=int(C * .024))
            for a, l, c in ((np.pi * .80, .25, '#5a45b4'), (np.pi * .20, .25, '#5a45b4'), (np.pi / 2, .24, '#7a62d2'), (-np.pi * .68, .27, '#8f78e2'), (-np.pi * .32, .27, '#8f78e2'), (-np.pi / 2, .28, '#b3a0f2')): feuille(d, x, y, a, C * l, C * l * .36, c)
            rond(d, x, y + C * .03, C * .030, '#f4c63c')
    elif k == 13: # tamaris : plumes roses sur feuillage bleuté
        for j in range(4):
            for i in range(22):
                a = r.uniform(0, 6.283); q = np.sqrt(r.rand()) * C * .55; x, y = C + np.cos(a) * q, C + np.sin(a) * q; b = a + r.normal(0, .5); l = C * r.uniform(.30, .48); c = ('#4f7f68', '#74a07c', '#e08fb0', '#f8c4d6')[j]
                if j < 2: d.line([(x, y), (x + np.cos(b) * l, y + np.sin(b) * l)], fill=c, width=int(C * .020)); [d.line([(x + np.cos(b) * l * t, y + np.sin(b) * l * t), (x + np.cos(b) * l * t + np.cos(b + s * .8) * l * .22, y + np.sin(b) * l * t + np.sin(b + s * .8) * l * .22)], fill=c, width=int(C * .012)) for t in np.linspace(.2, .95, 7) for s in (-1, 1)]
                else: [rond(d, x + np.cos(b) * l * t + r.normal() * C * .018, y + np.sin(b) * l * t + r.normal() * C * .018, C * .030 * (1.15 - .6 * t), c) for t in np.linspace(0, 1, 13)]
    elif k == 14: # fleurs des champs : marguerites, coquelicots, bleuets
        for j in range(2):
            for i in range(22): x = C + r.normal(0, .28) * C; lame(d, x, B, (x - C) / C * .5 + r.normal(0, .18), C * r.uniform(.5, 1.05), C * .024, ('#4f9348', '#86bd58')[j], r.normal(0, .4), 1.)
        for i in range(15):
            x0 = C + r.normal(0, .30) * C; px, py, an = lame(d, x0, B, (x0 - C) / C * .4 + r.normal(0, .10), C * r.uniform(.85, 1.65), C * .012, '#6aa24e', 0, .4); x, y = px[-1], py[-1]; s = C * r.uniform(.085, .115); t = i % 5
            if t in (0, 3): [d.ellipse([x + np.cos(b) * s * .62 - s * .36, y + np.sin(b) * s * .50 - s * .30, x + np.cos(b) * s * .62 + s * .36, y + np.sin(b) * s * .50 + s * .30], fill=('#ffffff', '#eceaf8')[m % 2]) for m, b in enumerate(np.arange(10) * .6283)]; rond(d, x, y, s * .32, '#f6c53a')
            elif t in (1, 4): [d.ellipse([x + q[0] * s - s * .66, y + q[1] * s - s * .55, x + q[0] * s + s * .66, y + q[1] * s + s * .55], fill=c) for q, c in (((-.4, 0), '#d8352c'), ((.4, 0), '#e4483a'), ((0, .22), '#f4604a'))]; rond(d, x, y - s * .05, s * .2, '#3a2230')
            else: [feuille(d, x, y, b, s * 1.0, s * .28, ('#4a62d0', '#7f96f0')[m % 2]) for m, b in enumerate(np.arange(9) * .698)]; rond(d, x, y, s * .22, '#2f3f9a')
    else: # feuillage clair
        pal = [('#4f8a45', '#5f9a4c'), ('#6aa84e', '#7fba58'), ('#8fc85c', '#a6d86c'), ('#b8e070', '#d0ee8c')]
        for j in range(4):
            for i in range(17): a = r.uniform(0, 6.283); q = np.sqrt(r.rand()) * C * (.76 - .06 * j); x, y = C + np.cos(a) * q, C + np.sin(a) * q - j * C * .05; an = a + r.normal(0, .8); l = r.uniform(.20, .30) * C; c, n = pal[j]; feuille(d, x - np.cos(an) * l * .5, y - np.sin(an) * l * .5, an, l, l * .40, c, n)
    return im.resize((N, N), Image.LANCZOS)
def etale(a): # couleur prolongée hors du contour, pour des bords sans liseré
    m = a[..., 3:] / 255.; c = a[..., :3].copy(); b = c * m; w = m.copy()
    for q in range(7): f = lambda z: np.asarray(Image.fromarray(np.clip(z, 0, 255).astype('u1')).filter(ImageFilter.GaussianBlur(3)), float); bb = np.stack([f(b[..., i]) for i in range(3)], -1); ww = f(w[..., 0] * 255)[..., None] / 255; b = np.where(m > .5, c, bb / np.maximum(ww, .02)); w = np.maximum(m, (ww > .02) * 1.); b = b * w
    return np.concatenate([np.clip(b, 0, 255), a[..., 3:]], -1)
A = np.zeros((4 * N, 4 * N, 4), 'u1'); A[:2 * N] = np.asarray(Image.open('assets/slice/veg.webp').convert('RGBA'))
for k in range(8, 16): A[(k // 4) * N:(k // 4 + 1) * N, (k % 4) * N:(k % 4 + 1) * N] = etale(np.asarray(case(k)).astype(float))
Image.fromarray(A).save('assets/lieux/veg.webp', quality=88, method=6, exact=True); print(os.path.getsize('assets/lieux/veg.webp') // 1024, 'Ko')
if len(sys.argv) > 1: bg = Image.new('RGBA', (4 * N, 4 * N), '#7a86a8'); bg.alpha_composite(Image.fromarray(A)); bg.convert('RGB').save(sys.argv[1])
