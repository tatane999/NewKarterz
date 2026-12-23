"""Cumulus peints à la façon des décors d'animation : des bourgeons qui se chevauchent, crête ciselée en pleine lumière, ventre doux dans l'ombre.
-> assets/ciel2.webp, 180° x 50°, répété deux fois. Rouge et vert = normale (droite, haut), bleu = proximité de la crête, alpha = nuage.
Le jeu les éclaire avec le soleil du moment.   python tools/decor/nuages.py sortie.webp"""
import numpy as np, sys, os; from PIL import Image; from numba import njit
from scipy.ndimage import distance_transform_edt as edt, gaussian_filter as gf, map_coordinates
W, H, SS = 4096, 1024, 2; w, h = W * SS, H * SS; R = np.random.default_rng(23); out = sys.argv[1]; PX = w / 180.
N = np.zeros((h, w, 2), np.float32); C = np.zeros((h, w), np.float32); A = np.zeros((h, w), np.float32)
@njit(cache=True)
def disques(M, Z, nx, ny, D):
    for x, y, r, z in D:
        for j in range(max(0, int(y - r)), min(M.shape[0], int(y + r) + 2)):
            for i in range(max(0, int(x - r)), min(M.shape[1], int(x + r) + 2)):
                a, b = (i + .5 - x) / r, (j + .5 - y) / r; q = 1 - a * a - b * b
                if q > 0:
                    q = q ** .5; M[j, i] = 1; t = z + r * q
                    if t > Z[j, i]: Z[j, i] = t; nx[j, i] = a; ny[j, i] = b
def bourgeon(x, y, r, plat=.82, fin=1., jupe=1., al=1., base=0., fr=.30, gx0=0., gy0=0.):
    """x, y (degrés) : centre ; r : rayon ; plat : écrasement ; jupe : jusqu'où descend le ventre ; fr : épaisseur de la crête éclairée"""
    P = r * PX; m = int(P * 1.42) + 6; n = 2 * m; s = (n, n); M = np.zeros(s, np.uint8); Z = np.full(s, -1e9, np.float32); nx = np.zeros(s, np.float32); ny = np.zeros(s, np.float32); D = [(m, m, P * .90, 0.)]; ph = R.uniform(0, 7)
    # le contour : trois tailles de bosses, chacune posée sur le bord de la précédente
    k = int(R.integers(8, 12)); 
    for i in range(k):
        a = -.45 + (np.pi + .9) * (i + R.uniform(.1, .9)) / k; q = P * R.uniform(.20, .36); d = P * (.80 + .10 * np.sin(a * 3 + ph)); X, Y = m + np.cos(a) * d, m + np.sin(a) * d; D.append((X, Y, q, P * .25))
        if fin < .3: continue
        for _ in range(5):
            b = a + R.uniform(-1.25, 1.25); q2 = q * R.uniform(.30, .55); X2, Y2 = X + np.cos(b) * q * .86, Y + np.sin(b) * q * .86; D.append((X2, Y2, q2, P * .36))
            if q2 > 7:
                for _ in range(4): c = b + R.uniform(-1.3, 1.3); q3 = q2 * R.uniform(.30, .55); D.append((X2 + np.cos(c) * q2 * .86, Y2 + np.sin(c) * q2 * .86, q3, P * .42))
    # quelques bosses à l'intérieur, sous la crête
    for _ in range(int(9 * fin)): a = R.uniform(.0, np.pi); d = P * R.uniform(.40, .75); D.append((m + np.cos(a) * d, m + np.sin(a) * d, P * R.uniform(.10, .22), P * .30))
    disques(M, Z, nx, ny, np.array(D, np.float64)); J, I = np.mgrid[0:n, 0:n]; u, v = (I + .5 - m) / P, (J + .5 - m) / P
    B = M.astype(bool) | ((v < 0) & (np.abs(u) < .90 - .12 * np.clip(-v, 0, 2) ** 2)); E = np.pad(B, ((40, 0), (0, 0)), constant_values=True); d = edt(E)[40:] / P  # seul le bord du haut compte
    cr = np.exp(-(d / fr) ** 1.25); g = gf(d.astype(np.float32) * P, max(1.5, P * .035)); gy, gx = np.gradient(g); l = np.sqrt(gx * gx + gy * gy + .15); ex, ey = -gx / l, -gy / l  # pente du bord
    q = np.clip(1.02 - (u * .92) ** 2 - np.clip(v, -.3, 2) ** 2, .02, 1) ** .5; o = gf(nx, 1.3), gf(ny, 1.3); f = cr ** .7
    NX = u * .62 * (1 - .35 * f) + ex * .34 * f + o[0] * .50 * f; NY = (v * .62 + .12) * (1 - .35 * f) + ey * .34 * f + o[1] * .50 * f
    NX, NY = NX + gx0, NY + gy0  # place du bourgeon dans le nuage : tout un flanc se tourne vers le soleil, l'autre s'en détourne
    oc = np.clip((Z - gf(np.where(Z > -1e8, Z, 0), max(2, P * .05))) / (P * .05), -1, 1) * .16 * f  # le creux entre deux bosses
    a = B * np.clip((v + jupe) / (.75 * jupe), 0, 1) ** 1.0 * al; a = gf(a.astype(np.float32), .7)
    x0 = int(x * PX) - m; y0 = int((y * PX) - m * plat); hh = int(n * plat); jj = (np.arange(hh) + .5) / plat - .5; pr = lambda t: map_coordinates(t.astype(np.float32), [jj[:, None].repeat(n, 1), np.arange(n)[None].repeat(hh, 0)], order=1, mode='nearest')
    a, NX, NY, cr = pr(a), pr(NX), pr(NY), pr(np.clip(cr + oc, 0, 1)); ys = np.arange(y0, y0 + hh); ok = (ys >= 0) & (ys < h); sub = np.ix_(ys[ok], (x0 + np.arange(n)) % w); a, NX, NY, cr = a[ok], NX[ok], NY[ok], cr[ok]
    if base: a = a * np.clip((ys[ok] / PX - base + .8) / 1.6, 0, 1)[:, None]
    q = A[sub]; tot = a + q * (1 - a); t = np.where(tot > 1e-4, a / np.maximum(tot, 1e-4), 0); z = N[sub]; z[..., 0] += (NX - z[..., 0]) * t; z[..., 1] += (NY - z[..., 1]) * t; N[sub] = z; c = C[sub]; C[sub] = c + (cr - c) * t; A[sub] = tot
def masse(X, Y, r, al, base, gx, gy):
    """un grand volume : bord ciselé, couronne de bourgeons sur sa moitié haute, et tout le ventre laissé lisse, dans l'ombre"""
    bourgeon(X, Y, r, .88, 1., 1.7, al, base, .20, gx, gy); L = []
    for a in np.linspace(-.05, np.pi + .05, int(R.integers(7, 10))): a += R.uniform(-.16, .16); L.append((X + np.cos(a) * r * R.uniform(.66, .84), Y + np.sin(a) * r * R.uniform(.56, .74), r * R.uniform(.20, .50)))
    for _ in range(int(R.integers(3, 6))): a = R.uniform(.2, 2.6); L.append((X + np.cos(a) * r * .46, Y + np.sin(a) * r * R.uniform(.26, .46), r * R.uniform(.15, .30)))
    for a, b, e in sorted(L, key=lambda q: -q[1]):
        bourgeon(a, b, e, .86, 1., 1.25, al, base, .34, gx, gy)
        for _ in range(2 if e > .7 else 0): t = R.uniform(-.1, 3.2); bourgeon(a + np.cos(t) * e * .8, b + np.sin(t) * e * .62, e * R.uniform(.26, .46), .86, 1., 1.1, al, base, .40, gx, gy)
def cumulus(x, base, larg, haut, M, al=1.):
    """M : les grandes masses (place en largeur -1..1, hauteur 0..1, rayon en part de la hauteur), peintes de haut en bas"""
    for u, v, r in sorted(M, key=lambda m: -m[1]):  # le corps, plein et dans l'ombre : aucun jour entre deux masses
        X, r = x + u * larg * .94, r * haut
        for y in np.arange(base + v * haut - r * .35, base - r, -r * .8): bourgeon(X, y, r * .98, 1., .9, 2.4, al, base, .06, np.clip(u * .3, -.4, .4), -.10)
    for u, v, r in sorted(M, key=lambda m: -m[1]): masse(x + u * larg, base + v * haut, r * haut, al, base, np.clip(u * .30, -.4, .4), (v - .40) * .45)
    for i in range(int(larg * .8)): u = R.uniform(-1.1, 1.1); bourgeon(x + u * larg, base + R.uniform(-.2, .05 * haut), R.uniform(.7, 1.9) * (.6 + haut / 40), .46, 1., 1., al * .95, base, .30, u * .3, -.10)
def bande(x, y, l, e, al):  # nuage couché : une traînée de petits bourgeons plats
    for i in range(int(l / e * 1.1)): t = R.uniform(-1, 1); bourgeon(x + t * l, y + R.normal() * e * .25, e * R.uniform(.7, 1.5) * (1.1 - .7 * abs(t)), R.uniform(.24, .40), .8, .9, al, 0, .42)
def moutons(x, y, l, pente, al):  # altocumulus : des bancs de petites plaques serrées, qui s'effilochent
    for g in range(5):
        t0 = R.uniform(-.8, .8); g0, g1 = x + t0 * l, y + t0 * l * pente + R.normal() * .8; s_ = R.uniform(1.2, 2.6)
        P = [(g0 + R.normal() * s_, g1 + R.normal() * s_ * .20) for _ in range(int(s_ * 13))]; P.sort(key=lambda p: -p[1])
        for a, b in P: e = R.uniform(.20, .62) * np.exp(-((a - g0) / s_ / 2) ** 2); bourgeon(a, b, max(e, .14), R.uniform(.40, .62), 1., .9, al * R.uniform(.7, 1), 0, .55, .05, .05)
for x in np.linspace(4, 176, 9): bande(x + R.uniform(-6, 6), R.uniform(2.6, 5.2), R.uniform(5, 10), R.uniform(.5, .9), .62)
for x, y, l, p in ((34, 25, 6, .16), (88, 27, 7, .22), (94, 19, 5, .15), (110, 35, 6, .20), (146, 25, 6, .14), (166, 33, 8, .18), (8, 33, 6, .2)): moutons(x, y, l, p, .82)
cumulus(20, 3.2, 11, 11, [(.05, .80, .20), (-.22, .62, .20), (.34, .58, .21), (-.52, .36, .20), (.02, .40, .24), (.62, .30, .26), (-.80, .14, .19), (-.28, .16, .28), (.34, .15, .26), (.92, .10, .17)])
cumulus(96, 3.6, 8, 5.5, [(.30, .74, .26), (-.36, .54, .26), (.02, .40, .26), (.62, .36, .26), (-.72, .18, .22), (-.10, .10, .24), (.92, .10, .18)])
cumulus(158, 3.0, 12, 10, [(-.10, .80, .20), (.20, .66, .20), (-.40, .52, .22), (.52, .44, .24), (.06, .40, .30), (-.76, .24, .22), (.80, .20, .22), (-.34, .16, .29), (.32, .14, .30)])
cumulus(60, 2.4, 19, 25, [(.02, .82, .17), (-.24, .74, .13), (.26, .66, .16), (-.10, .58, .21), (-.44, .50, .15), (.42, .47, .15), (.12, .42, .20), (-.30, .32, .20), (.62, .30, .15), (-.66, .24, .14), (.34, .22, .21), (.86, .15, .12), (-.06, .15, .17), (-.46, .10, .16), (.64, .08, .15), (-.88, .07, .10), (.18, .04, .15)])
cumulus(125, 2.6, 16, 17, [(-.14, .80, .19), (.12, .70, .21), (-.36, .58, .19), (.36, .50, .18), (-.06, .46, .25), (-.60, .34, .18), (.58, .31, .21), (.20, .26, .24), (-.34, .20, .25), (.84, .15, .16), (-.82, .12, .15), (.46, .07, .20), (-.02, .05, .20), (-.58, .04, .16)])
for x in (10, 40, 78, 108, 142, 172): bande(x + R.uniform(-4, 4), R.uniform(2.4, 3.6), R.uniform(5, 9), R.uniform(.45, .8), .85)
for i in range(10): bourgeon(R.uniform(0, 180), R.uniform(8, 22), R.uniform(.5, 1.1), .55, 1., .9, .9, 0, .4)
bas = lambda a: a.reshape(H, SS, W, SS, *a.shape[2:]).mean((1, 3)); AA = bas(A); n = bas(N * A[..., None]) / np.maximum(AA, 1e-3)[..., None]; cr = bas(C * A) / np.maximum(AA, 1e-3)
def bruit(fx, fy, o=5, g=1):
    r = np.random.default_rng(g); t = np.zeros((H, W)); a = 1.; tot = 0
    for i in range(o): gx, gy = int(fx * 2 ** i), int(fy * 2 ** i); q = r.standard_normal((gy + 3, gx)); Y, X = np.meshgrid(np.arange(H) / H * gy + 1, np.arange(W) / W * gx, indexing='ij'); t += a * map_coordinates(q, [Y, X], order=3, mode='grid-wrap'); tot += a; a *= .55
    return t / tot
b1, b2 = bruit(48, 12, 5, 3), bruit(48, 12, 5, 4); Y, X = np.meshgrid(np.arange(H), np.arange(W), indexing='ij'); k = 3.5; D = lambda a: map_coordinates(a, [np.clip(Y + b1 * k, 0, H - 1), (X + b2 * k) % W], order=1, mode='grid-wrap'); AA = D(AA); cr = D(cr); n = np.stack([D(n[..., i]) for i in range(2)], -1); E = ((np.arange(H) + .5) / H * 50)[:, None]; AA = np.clip(AA, 0, 1) * np.clip((E - 1. + b1 * 1.2) / 2.2, 0, 1)
v = np.clip(bruit(9, 16, 6, 7) * 1.1 - .30, 0, 1) * np.clip((E - 12) / 10, 0, 1) * np.clip((48 - E) / 10, 0, 1); mo = np.clip(bruit(70, 40, 4, 9) + .25, 0, 1); v = np.clip(v * (.55 + .9 * mo), 0, .6); T = AA + v * (1 - AA); n = (n * AA[..., None] + np.array([0., .55]) * (v * (1 - AA))[..., None]) / np.maximum(T, 1e-3)[..., None]; cr = (cr * AA + .75 * v * (1 - AA)) / np.maximum(T, 1e-3)
im = np.stack([n[..., 0] * .5 + .5, n[..., 1] * .5 + .5, cr, T], -1); im[T < .004, :3] = (.5, .75, .5); im = (np.clip(im, 0, 1) * 255 + .5).astype(np.uint8); Image.fromarray(im[::-1], 'RGBA').save(out, quality=86, method=6, alpha_quality=92); print(os.path.getsize(out) // 1024, 'Ko')
