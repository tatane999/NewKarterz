"""Textures peintes du port, toutes calculées ici (aucune photo). 12 couches carrées raccordables, rangées en 4 x 3 -> assets/slice/port_tex.webp
0 crépi 1 granit appareillé 2 dalles du quai 3 ardoises 4 bois peint 5 bois brut 6 cordage 7 herbe 8 roche 9 sable/terre 10 métal peint 11 enseignes"""
import sys, os, numpy as np; from scipy import ndimage as nd; from scipy.spatial import cKDTree; from PIL import Image, ImageDraw, ImageFont; from concurrent.futures import ProcessPoolExecutor
N = 768; Y, X = np.mgrid[0:N, 0:N] / N; hx = lambda c: np.array([int(c[i:i + 2], 16) for i in (1, 3, 5)]) / 255.
def bruit(s, seed, o=4, an=(1, 1)):
    """bruit fractal raccordable ; an étire le motif"""
    r = np.random.RandomState(seed); a = np.zeros((N, N)); k = 1.
    for i in range(o):
        q = s * 2 ** i; g = r.rand(max(1, int(q * an[1])), max(1, int(q * an[0]))); a += k * nd.zoom(np.pad(g, 3, mode='wrap'), (N / g.shape[0], N / g.shape[1]), order=3, mode='nearest', grid_mode=True)[int(3 * N / g.shape[0]):, int(3 * N / g.shape[1]):][:N, :N]; k *= .5
    return (a - a.mean()) / a.std()
def kuwahara(im, r=4, q=8.):
    """filtre de Kuwahara à 8 secteurs : aplats et bords nets, comme des touches de gouache"""
    R = np.arange(-r, r + 1); yy, xx = np.meshgrid(R, R, indexing='ij'); an = np.arctan2(yy, xx); ds = np.hypot(yy, xx); num = 0; den = 0; L = im @ [.3, .59, .11]
    for k in range(8):
        d = np.abs((an - k * np.pi / 4 + np.pi) % (2 * np.pi) - np.pi); w = np.exp(-(ds / (r * .6)) ** 2) * (d < np.pi / 5) * (ds <= r); w[r, r] = .5; w /= w.sum(); m = np.stack([nd.convolve(im[..., c], w, mode='wrap') for c in range(3)], -1); v = nd.convolve(L * L, w, mode='wrap') - nd.convolve(L, w, mode='wrap') ** 2; g = 1 / (1e-6 + np.maximum(v, 0)) ** (q / 4); num = num + m * g[..., None]; den = den + g
    return num / den[..., None]
mix = lambda a, b, t: a + (b - a) * (t[..., None] if np.ndim(t) == 2 else t); st = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
def pierres(rows, seed, wmin, wmax, joint, warp=.006, alt=0.):
    """appareil irrégulier : rangées de hauteurs variées, blocs de largeurs variées. -> id, distance au joint, position locale"""
    r = np.random.RandomState(seed); h = r.uniform(1 - alt, 1 + alt, rows); h /= h.sum(); e = np.r_[0, np.cumsum(h)]; wx = bruit(5, seed + 1, 3) * warp; wy = bruit(5, seed + 2, 3) * warp; x, y = (X + wx) % 1, (Y + wy) % 1; row = np.clip(np.searchsorted(e, y, side='right') - 1, 0, rows - 1); idm = np.zeros((N, N), int); d = np.zeros((N, N)); lx = np.zeros((N, N)); ly = np.zeros((N, N)); k = 0
    for i in range(rows):
        W = []; 
        while sum(W) < 1: W.append(r.uniform(wmin, wmax))
        W = np.array(W) / sum(W); f = np.r_[0, np.cumsum(W)]; o = r.rand(); m = row == i; xx = (x[m] - o) % 1; j = np.clip(np.searchsorted(f, xx, side='right') - 1, 0, len(W) - 1); a, b = xx - f[j], f[j + 1] - xx; c, q = y[m] - e[i], e[i + 1] - y[m]; dx, dy = np.minimum(a, b), np.minimum(c, q); ro = joint * 2.6; ax, ay = np.maximum(ro - dx, 0), np.maximum(ro - dy, 0); d[m] = np.where((ax > 0) & (ay > 0), ro - np.hypot(ax, ay), np.minimum(dx, dy)); idm[m] = k + j; lx[m] = a / (a + b); ly[m] = c / (c + q); k += len(W)
    return idm, d, lx, ly, k
def roc(idm, d, lx, ly, k, seed, pal, joint, coul_joint, relief=.16):
    r = np.random.RandomState(seed); pal = np.array([hx(c) for c in pal]); base = pal[r.randint(0, len(pal), k)] * r.uniform(.93, 1.06, (k, 1)); c = base[idm]; g = r.uniform(-1, 1, (k, 2)); n1 = bruit(9, seed + 3, 4); n2 = bruit(26, seed + 4, 3); c = c * (1 + .045 * n1 + .035 * n2)[..., None]; c = mix(c, c * hx('#e9d9f2'), st(.4, 1.6, bruit(6, seed + 5)) * .7); c = mix(c, c * hx('#fff0c8'), st(.5, 1.6, bruit(5, seed + 6)) * .8)
    c = c * (1 + relief * (.5 - ly) + relief * .5 * (.5 - lx) * g[idm, 0])[..., None]; ar = st(joint, joint * 2.1, d) * (1 - st(joint * 2.1, joint * 4.2, d)); haut = (ly < .5) * 1.; c = c * (1 + ar * (.17 * haut - .13 * (1 - haut)))[..., None]; ecl = st(1.5, 2.2, n2 + .4 * n1); c = mix(c, c * .78, ecl * .7); return mix(hx(coul_joint) * (1 + .08 * n2)[..., None], c, st(joint * .5, joint * 1.15, d + .0012 * n2))
def crepi():
    c = np.ones((N, N, 3)) * hx('#fbf6ea'); a = bruit(4, 1, 5); b = bruit(18, 2, 3, (1.6, .6)); c = c * (1 + .018 * a + .016 * b)[..., None]; c = mix(c, hx('#efe2cd'), st(.7, 2.2, a) * .55); c = mix(c, hx('#e6e6f2'), st(.6, 2.0, bruit(5, 3)) * .5); t = bruit(40, 4, 2, (2, 1)); c = c * (1 - .035 * st(1.0, 2.2, t))[..., None]; return kuwahara(c, 5)
def granit(): i = pierres(8, 11, .16, .36, .0055, alt=.22); return kuwahara(roc(*i, 12, ['#d9c7ae', '#cdbba6', '#e2d2b8', '#c6b6ad', '#d8bfa0', '#bfb3b2', '#e6d9c4', '#cfae93'], .0055, '#8f7d74'), 4)
def dalles():
    i = pierres(7, 21, .12, .30, .0042, .005, .20); c = roc(*i, 22, ['#e3d4b8', '#d8c7ad', '#e9dcc3', '#cfc0ae', '#dcc4a0', '#c9bdb4', '#ecdfc6', '#d5c2b4', '#dfcfae'], .0042, '#9c8b76', .06); m = bruit(7, 23, 4); jo = 1 - st(.003, .0085, i[1]); c = mix(c, hx('#86985a'), jo * st(.35, 1.2, m) * .85); return kuwahara(c, 4)
def ardoise():
    R = 14; C = 12; r = np.random.RandomState(31); wx = bruit(6, 32, 3) * .0022; wy = bruit(8, 33, 3) * .0018; y = (Y + wy) % 1; row = np.minimum((y * R).astype(int), R - 1); fy = y * R - row; x = (X + wx + (row % 2) * .5 / C) % 1; j = np.minimum((x * C).astype(int), C - 1); fx = x * C - j; k = row * C + j; pal = np.array([hx(c) for c in ('#5d6b8c', '#66769a', '#546283', '#707fa2', '#5a6a90', '#7583a0', '#4e5b7c', '#68749a')]); b = pal[r.randint(0, 8, R * C)] * r.uniform(.92, 1.08, (R * C, 1)); c = b[k]; h = r.uniform(-.05, .05, R * C)[k]; bas = 1 - fy + h * .6
    c = c * (1.08 - .22 * (1 - st(0, .75, fy)))[..., None]; c = c * (1 + .06 * bruit(20, 34, 3, (1.8, .5)))[..., None]; ed = np.minimum(fx, 1 - fx) / C; c = c * (1 - .42 * (1 - st(.0012, .0036, ed)))[..., None]; c = c * (1 + .28 * st(.86, .93, fy) * (1 - st(.955, .975, fy + h * .3)))[..., None]; c = c * (1 - .5 * st(.962, .99, fy + h * .3))[..., None]; c = mix(c, hx('#a9b28a'), st(1.3, 2.4, bruit(12, 35, 4)) * .55); c = mix(c, hx('#c9a878'), st(1.7, 2.6, bruit(15, 36, 3)) * .5); return kuwahara(c, 3)
def planches(peint):
    P = 7; r = np.random.RandomState(41 + peint); wx = bruit(4, 42, 2, (1, .5)) * .0016; x = (X + wx) % 1; j = np.minimum((x * P).astype(int), P - 1); fx = x * P - j; v = bruit(3, 43 + peint, 5, (14, 1.2)); n = bruit(6, 44, 4); ed = np.minimum(fx, 1 - fx) / P
    if peint: c = np.ones((N, N, 3)) * hx('#f4f1ea') * r.uniform(.95, 1.03, P)[j][..., None]; c = c * (1 + .028 * v + .02 * n)[..., None]; ec = st(1.55, 2.0, n * .7 + v * .7); c = mix(c, hx('#b99c7c'), ec * .8)
    else: pal = np.array([hx(q) for q in ('#b98d5e', '#c89c6a', '#a97d52', '#bf9a72', '#b0875f', '#cba577', '#a68562')]); c = pal[r.permutation(7)[j]] * (1 + .085 * v + .04 * n)[..., None]; c = mix(c, hx('#cfc3b4'), st(.8, 2.6, n) * .30)
    c = c * (1 - .55 * (1 - st(.0010, .0034, ed)))[..., None]; c = c * (1 + .10 * st(.0034, .006, ed) * (1 - st(.006, .012, ed)) * (fx < .5))[..., None]
    if not peint:
        for py in (.12, .62):
            for i in range(P):
                for ox in (.3, .7): q = np.hypot(((X - (i + ox) / P + .5) % 1 - .5), ((Y - py + .5) % 1 - .5)); c = mix(c, hx('#5a4638'), 1 - st(.003, .0055, q))
    return kuwahara(c, 3)
def corde(): t = (X * 8 + Y * 8) % 1; a = np.sin(t * np.pi) ** .6; c = mix(hx('#9b7a4c'), hx('#ead3a0'), a); c = c * (1 + .06 * np.sin((X * 40 - Y * 24) * 2 * np.pi))[..., None]; return kuwahara(c * (1 + .04 * bruit(8, 51))[..., None], 3)
def herbe():
    c = mix(hx('#6fae4a'), hx('#93c558'), st(-1.2, 1.2, bruit(5, 61, 4))); c = mix(c, hx('#4f9447'), st(.5, 1.8, bruit(8, 62)) * .7); c = mix(c, hx('#c4d869'), st(.9, 2.1, bruit(7, 63)) * .7); im = Image.fromarray((np.clip(c, 0, 1) * 255).astype('u1')); d = ImageDraw.Draw(im); r = np.random.RandomState(64); cl = ['#7dbb50', '#a5d265', '#5d9f49', '#b8da72', '#4c8d45', '#8cc65a']
    for i in range(5200):
        x, y = r.rand(2) * N; l = r.uniform(7, 19); a = r.normal(0, .45); w = r.uniform(1.2, 2.6); q = cl[r.randint(6)]
        for ox in (-N, 0, N):
            for oy in (-N, 0, N):
                if -30 < x + ox < N + 30 and -30 < y + oy < N + 30: d.polygon([(x + ox - w, y + oy), (x + ox + w, y + oy), (x + ox + np.sin(a) * l, y + oy - np.cos(a) * l)], fill=q)
    for i in range(70):
        x, y = r.rand(2) * (N - 12) + 6; q = ['#ffffff', '#ffe16a', '#f7b7d2'][r.randint(3)]; [d.ellipse([x + np.cos(k) * 3 - 1.8, y + np.sin(k) * 3 - 1.8, x + np.cos(k) * 3 + 1.8, y + np.sin(k) * 3 + 1.8], fill=q) for k in np.arange(5) * 1.256]; d.ellipse([x - 1.5, y - 1.5, x + 1.5, y + 1.5], fill='#f0a83c')
    return kuwahara(np.asarray(im) / 255., 2)
def roche():
    r = np.random.RandomState(71); n = 60; P = r.rand(n, 2) * [1, 1]; T = np.concatenate([P + [i, j] for i in (-1, 0, 1) for j in (-1, 0, 1)]); wx, wy = bruit(6, 72) * .012, bruit(6, 73) * .012; q = np.stack([(X + wx).ravel(), (Y * 1. + wy).ravel()], 1); d, i = cKDTree(T * [1, 1.8]).query(q * [1, 1.8], k=2); e = (d[:, 1] - d[:, 0]).reshape(N, N); k = (i[:, 0] % n).reshape(N, N); pal = np.array([hx(c) for c in ('#b7a49a', '#a8958f', '#c6b3a2', '#9b8a8c', '#bda894', '#cbb9a6', '#a08f94')]); c = pal[r.randint(0, 7, n)][k] * r.uniform(.88, 1.08, n)[k][..., None]; g = r.uniform(-1, 1, (n, 2))
    c = c * (1 + .5 * ((X * n ** .5 % 1 - .5) * 0) + .05 * bruit(14, 74) + .05 * bruit(5, 75))[..., None]; c = c * (1 - .42 * (1 - st(.002, .014, e)))[..., None]; c = c * (1 + .16 * st(.014, .022, e) * (1 - st(.022, .045, e)))[..., None]; c = mix(c, hx('#e0b95a'), st(1.4, 2.2, bruit(11, 76)) * .6); c = mix(c, hx('#d5dcc4'), st(1.3, 2.2, bruit(9, 77)) * .5); return kuwahara(c, 5)
def sable(): c = mix(hx('#ecd6a6'), hx('#f6e6c0'), st(-1.5, 1.5, bruit(4, 81, 5))); c = c * (1 + .03 * np.sin((Y * 14 + .35 * bruit(3, 82, 2) * .3) * 2 * np.pi) + .02 * bruit(60, 83, 2))[..., None]; return kuwahara(mix(c, hx('#d9b98a'), st(1.2, 2.3, bruit(12, 84)) * .5), 4)
def metal():
    c = np.ones((N, N, 3)) * hx('#f2f2f2') * (1 + .03 * bruit(5, 91) + .02 * bruit(4, 92, 3, (.5, 6)))[..., None]; m = bruit(7, 93, 5); c = mix(c, hx('#c9773c'), st(1.7, 2.1, m)); c = mix(c, hx('#8a4a2c'), st(2.15, 2.5, m)); return kuwahara(c, 3)
SIG = [('CAFÉ DU PORT', '#1d3a6b', '#fff3d6', '#ffc527'), ('CRÊPERIE DES FLOTS', '#b8322a', '#fff3d6', '#ffd98a'), ('POISSONNERIE', '#e9f3f2', '#17567a', '#e8412c'), ('CLUB DES BERNICLES', '#1b3568', '#ffc527', '#ffffff'), ('AU BON GRÉEMENT', '#245c4b', '#f6ecd0', '#e8b64a'), ('BOULANGERIE', '#f2c14e', '#5a2f1c', '#ffffff'), ('HÔTEL DE LA JETÉE', '#f7f0e2', '#2a4c80', '#c8452f'), ('ROZ AVEL', '#17305c', '#ffffff', '#ffc527')]
def enseignes():
    im = Image.new('RGB', (N, N), '#fbf6ea'); d = ImageDraw.Draw(im); F = 'tools/slice/_polices/'
    fn = lambda s: ImageFont.truetype(POL, s)
    for i, (t, f, c, l) in enumerate(SIG):
        y = i * 64; d.rectangle([0, y, N, y + 64], fill=f); d.rounded_rectangle([7, y + 6, N - 8, y + 57], 8, outline=l, width=3); s = 38
        while d.textlength(t, font=fn(s), features=None) > N - 90: s -= 1
        d.text((N / 2, y + 31), t, font=fn(s), fill=c, anchor='mm'); [d.ellipse([x - 5, y + 26, x + 5, y + 36], fill=l) for x in (24, N - 25)]
    # affiches : quatre images peintes, 192 x 256
    def aff(k, bg, tt, st_, ink):
        x0 = k * 192; y0 = 512; d.rectangle([x0, y0, x0 + 192, y0 + 256], fill=bg); d.rectangle([x0 + 6, y0 + 6, x0 + 185, y0 + 249], outline=ink, width=3); return x0, y0
    x, y = aff(0, '#ffc527', '', '', '#1b3568'); d.ellipse([x + 46, y + 74, x + 146, y + 174], fill='#ffffff', outline='#1b3568', width=6); d.polygon([(x + 96, y + 104), (x + 116, y + 119), (x + 108, y + 143), (x + 84, y + 143), (x + 76, y + 119)], fill='#1b3568'); d.text((x + 96, y + 36), 'TOURNOI', font=fn(27), fill='#1b3568', anchor='mm'); d.text((x + 96, y + 205), 'DES QUAIS', font=fn(23), fill='#e8412c', anchor='mm')
    x, y = aff(1, '#8fd0ea', '', '', '#17305c'); d.rectangle([x + 9, y + 150, x + 182, y + 246], fill='#1f7fa6'); d.polygon([(x + 92, y + 60), (x + 92, y + 150), (x + 38, y + 150)], fill='#c8452f'); d.polygon([(x + 100, y + 74), (x + 100, y + 150), (x + 150, y + 150)], fill='#fff3d6'); d.polygon([(x + 34, y + 156), (x + 158, y + 156), (x + 138, y + 182), (x + 52, y + 182)], fill='#17305c'); d.text((x + 96, y + 34), 'RÉGATE', font=fn(29), fill='#17305c', anchor='mm'); d.text((x + 96, y + 218), '15 AOÛT', font=fn(22), fill='#ffffff', anchor='mm')
    x, y = aff(2, '#f7f0e2', '', '', '#c8452f'); [d.ellipse([x + 96 - q, y + 122 - q, x + 96 + q, y + 122 + q], fill=c) for q, c in ((62, '#e8a13c'), (52, '#f6c766'), (20, '#fff3d6'))]; d.text((x + 96, y + 36), 'CRÊPES', font=fn(29), fill='#c8452f', anchor='mm'); d.text((x + 96, y + 216), 'BEURRE SALÉ', font=fn(18), fill='#5a2f1c', anchor='mm')
    x, y = aff(3, '#17305c', '', '', '#ffffff'); d.polygon([(x + 82, y + 176), (x + 88, y + 84), (x + 104, y + 84), (x + 110, y + 176)], fill='#ffffff'); d.rectangle([x + 85, y + 110, x + 107, y + 134], fill='#e8412c'); d.polygon([(x + 104, y + 72), (x + 182, y + 48), (x + 182, y + 100)], fill='#ffc527'); d.rectangle([x + 86, y + 64, x + 106, y + 84], fill='#ffc527'); d.text((x + 96, y + 34), 'LE PHARE', font=fn(24), fill='#ffc527', anchor='mm'); d.text((x + 96, y + 212), 'VISITES', font=fn(22), fill='#ffffff', anchor='mm')
    a = np.asarray(im) / 255.; return a * (1 + .025 * bruit(9, 101) + .02 * bruit(5, 102))[..., None]
POL = '/tmp/dela.ttf'
def f(i): return [crepi, granit, dalles, ardoise, lambda: planches(1), lambda: planches(0), corde, herbe, roche, sable, metal, enseignes][i]()
if __name__ == '__main__':
    from fontTools.ttLib import TTFont; import glob
    F = [p for p in glob.glob('assets/fonts/*') if 'ela' in p.lower()][0]; t = TTFont(F); t.flavor = None; t.save(POL)
    with ProcessPoolExecutor(4) as ex: L = list(ex.map(f, range(12)))
    A = np.zeros((3 * N, 4 * N, 3))
    for i, c in enumerate(L): A[(i // 4) * N:(i // 4 + 1) * N, (i % 4) * N:(i % 4 + 1) * N] = c
    im = Image.fromarray((np.clip(A, 0, 1) * 255).astype('u1')); im.save('assets/slice/port_tex.webp', quality=86, method=6); im.resize((1536, 1152)).save(sys.argv[1]); print(os.path.getsize('assets/slice/port_tex.webp') // 1024, 'Ko', [np.round(c.mean((0, 1)), 2).tolist() for c in L])
