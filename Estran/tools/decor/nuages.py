"""Cumulus sculptés : boules sur quatre niveaux (chou-fleur), dessinées avec leur relief -> assets/ciel2.webp, 180° x 50°, répété deux fois.
Rouge et vert = normale (droite, haut), bleu = profondeur des creux, alpha = nuage. Le jeu les éclaire avec le soleil du moment."""
import numpy as np, sys, os; from PIL import Image; from scipy.ndimage import gaussian_filter as gf, map_coordinates, zoom
W, H, SS = 4096, 1024, 2; w, h = W * SS, H * SS; R = np.random.default_rng(11); out = sys.argv[1]
PX = w / 180.  # pixels par degré, mêmes dans les deux sens
Z = np.full((h, w), -1e9, np.float32); N = np.zeros((h, w, 3), np.float32); CR = np.zeros((h, w), np.float32)
def boule(c, r, anc, base, k):
    """c : centre (degrés, z vers nous), anc : [(centre, poids)] des boules mères, qui adoucissent la normale"""
    x0, x1 = int((c[0] - r) * PX), int((c[0] + r) * PX) + 1; y0, y1 = max(int((c[1] - r) * PX), int(base * PX), 0), min(int((c[1] + r) * PX) + 1, h)
    if y1 <= y0: return
    X = (np.arange(x0, x1) + .5) / PX - c[0]; Y = (np.arange(y0, y1) + .5) / PX - c[1]; X, Y = np.meshgrid(X, Y); q = r * r - X * X - Y * Y; m = q > 0
    if not m.any(): return
    zz = np.sqrt(np.maximum(q, 0)); z = c[2] + zz; ix = np.arange(x0, x1) % w; sub = np.ix_(np.arange(y0, y1), ix); cur = Z[sub]; m &= z > cur
    if not m.any(): return
    n = np.stack([X, Y, zz], -1) / r * .30; P = np.stack([X + c[0], Y + c[1], z], -1)
    for (cc, rr), p in zip(anc, (.40, .34, .30)): d = P - cc; n += d / np.maximum(np.linalg.norm(d, axis=-1, keepdims=True), 1e-6) * p
    Z[sub] = np.where(m, z, cur); a = N[sub]; a[m] = n[m]; N[sub] = a; b = CR[sub]; b[m] = (zz / r)[m] * (.55 + .45 * k); CR[sub] = b
def pousse(c, r, anc, base, niv, B, k=1.):
    B.append((c, r, anc, base, k))
    if niv == 0: return
    n = [0, 7, 11, 15][niv]
    for i in range(n):
        a = R.uniform(-.55, np.pi + .55); b = R.uniform(-.25, 1.25); d = np.array([np.cos(a) * np.cos(b), np.sin(a) * np.cos(b) * .95 + .10, np.sin(b)]); rr = r * R.uniform(.28, .50) * (1.05 if niv == 3 else 1.); cc = c + d * r * R.uniform(.82, 1.0)
        pousse(cc, rr, [(c, r)] + anc[:2], base, niv - 1, B, R.uniform(.7, 1.))
def cumulus(x, base, larg, haut, bosses, prof=0.):
    """bosses : (centre, hauteur, demi-largeur) en parts de la largeur et de la hauteur ; on remplit la silhouette de boules, grosses au coeur, petites au bord"""
    B = []; env = lambda u: max(max(q[1] * np.exp(-(abs(u - q[0]) / q[2]) ** 2.6) for q in bosses), .16 * np.exp(-(abs(u) / 1.05) ** 8)) * haut
    n = int(30 + larg * haut * .19); us = (np.arange(n) + R.uniform(0, 1, n)) / n * 2.3 - 1.15; R.shuffle(us)
    for i, u in enumerate(us):
        t = env(u)
        if t < .35: continue
        f = 1. if i % 5 < 3 else R.uniform(.12, .75); lo = env(u - .14), env(u + .14); r = np.clip(min(t * .42, larg * .24) * R.uniform(.62, 1.12), .35, 5.) * (.62 + .38 * min(lo) / max(t, 1e-3)); y = max(t * f - r * .92, r * .25); pousse(np.array([x + u * larg, base + y, prof + (1 - f) * r * 1.6 + R.normal() * r * .3]), r, [], base, 3 if r > 1.2 and f > .5 else 2, B)
    B.sort(key=lambda b: -b[0][2] - b[1]); [boule(*b) for b in B]; return len(B)
BRUT = sys.argv[2] if len(sys.argv) > 2 else None  # forme gardée d'un essai à l'autre, pour ne régler que la lumière
if BRUT and os.path.exists(BRUT): D_ = np.load(BRUT); Z, N, CR = D_['Z'], D_['N'], D_['CR']
else:
    T = 0
    T += cumulus(20, 3.0, 11, 12, [(-.45, .62, .42), (.15, 1., .36), (.70, .45, .30)], -8)
    T += cumulus(60, 2.2, 17, 27, [(-.62, .40, .30), (-.22, .74, .32), (.12, 1.0, .30), (.42, .80, .28), (.80, .38, .26)])
    T += cumulus(97, 4.5, 8, 6, [(-.35, .8, .5), (.4, 1., .42)], -8)
    T += cumulus(124, 2.6, 15, 18, [(-.66, .42, .30), (-.20, .80, .36), (.20, 1., .30), (.66, .55, .32)], -2)
    T += cumulus(158, 3.4, 12, 10, [(-.55, .62, .38), (.05, 1., .42), (.66, .66, .30)], -8)
    for i in range(18): x = R.uniform(0, 180); y = R.uniform(5, 24); s = R.uniform(1., 3.4); T += cumulus(x, y, s, s * .55, [(-.35, .8, .5), (.35, 1., .45)], -30)
    print(T, 'boules')
    if BRUT: np.savez(BRUT, Z=Z, N=N, CR=CR)
al = (Z > -1e8).astype(np.float32); n = N / np.maximum(np.linalg.norm(N, axis=-1, keepdims=True), 1e-6)
# le grand relief, lu dans la profondeur adoucie, porte la lumière ; le petit ne fait que la ciseler
m = np.where(al > 0, Z, 0); mac = 0
for sg, p in ((14, .45), (40, .55)): a_ = np.maximum(gf(al, sg, mode=('nearest', 'wrap')), 1e-3); b_ = gf(m, sg, mode=('nearest', 'wrap')) / a_ + (a_ - .5) * sg / PX * 1.6; gy, gx = np.gradient(b_, 1 / PX); q = np.stack([-gx, -gy, np.full_like(gx, .75)], -1); mac = mac + p * q / np.linalg.norm(q, axis=-1, keepdims=True)
n = n * .50 + mac * .85; n = np.stack([gf(n[..., i] * al, 2.2) / np.maximum(gf(al, 2.2), 1e-3) for i in range(3)], -1); n /= np.maximum(np.linalg.norm(n, axis=-1, keepdims=True), 1e-6); del mac
# creux : ce qui est en retrait de son voisinage est dans l'ombre
z0 = np.where(al > 0, Z, np.nan); m = np.nan_to_num(z0, nan=0.); occ = 0
for s, p in ((5, .30), (16, .38), (48, .32)): a_ = gf(al, s, mode=('nearest', 'wrap')); b_ = gf(m * al, s, mode=('nearest', 'wrap')) / np.maximum(a_, 1e-3); occ = occ + p * np.clip((b_ - m) / (s / PX * .9), -.4, 1)
cr = gf(np.clip(.80 - occ * .85, 0, 1) * (.80 + .20 * CR), 1.5)
def bas(a): return a.reshape(H, SS, W, SS, *a.shape[2:]).mean((1, 3))
A = bas(al); n = bas(n * al[..., None]) / np.maximum(A, 1e-3)[..., None]; cr = bas(cr * al) / np.maximum(A, 1e-3)
# bruit fractal en boucle : bords qui se défont, voiles d'altitude
def bruit(fx, fy, o=5, g=1):
    r = np.random.default_rng(g); t = np.zeros((H, W)); a = 1.; tot = 0
    for i in range(o): gx, gy = int(fx * 2 ** i), int(fy * 2 ** i); q = r.standard_normal((gy + 3, gx)); Y, X = np.meshgrid(np.arange(H) / H * gy + 1, np.arange(W) / W * gx, indexing='ij'); t += a * map_coordinates(q, [Y, X], order=3, mode='grid-wrap'); tot += a; a *= .55
    return t / tot
b1, b2 = bruit(48, 12, 5, 3), bruit(48, 12, 5, 4); Y, X = np.meshgrid(np.arange(H), np.arange(W), indexing='ij'); D = lambda a, k: map_coordinates(a, [np.clip(Y + b1 * k, 0, H - 1), (X + b2 * k) % W], order=1, mode='grid-wrap')
k = 7.; A = D(A, k); cr = D(cr, k); n = np.stack([D(n[..., i], k) for i in range(3)], -1)
el = (np.arange(H) + .5) / H * 50; E = el[:, None]
A = np.clip(A * 1.0, 0, 1) * np.clip((E - 1.2 + b1 * 1.2) / 2.8, 0, 1)
# voiles : bandes étirées et petits moutons, très légers
v = np.clip(bruit(9, 16, 6, 7) * 1.1 - .22, 0, 1) * np.clip((E - 10) / 10, 0, 1) * np.clip((48 - E) / 10, 0, 1); mo = np.clip(bruit(70, 40, 4, 9) + .25, 0, 1); v = np.clip(v * (.55 + .9 * mo), 0, .85); n0 = np.array([.0, .55, .75])
AA = A + v * (1 - A); n = (n * A[..., None] + n0 * (v * (1 - A))[..., None]) / np.maximum(AA, 1e-3)[..., None]; cr = (cr * A + .80 * v * (1 - A)) / np.maximum(AA, 1e-3)
im = np.stack([n[..., 0] * .5 + .5, n[..., 1] * .5 + .5, cr, AA], -1); im[AA < .004, :3] = (.5, .75, .7); im = (np.clip(im, 0, 1) * 255 + .5).astype(np.uint8)
Image.fromarray(im[::-1], 'RGBA').save(out, quality=88, method=6, alpha_quality=92); print(os.path.getsize(out) // 1024, 'Ko')
# aperçu éclairé
s = np.array([.80, .45, .10]); s /= np.linalg.norm(s); nn = n / np.maximum(np.linalg.norm(n, axis=-1, keepdims=True), 1e-3); l = (nn @ s) * .5 + .5; l = np.clip((l * 1. + cr * .40 - .52) / .60, 0, 1)[..., None]; C = np.array([.66, .62, .82]) * (1 - l) + np.array([1., .97, .90]) * l; sky = np.array([.20, .45, .85]) * (E / 50)[..., None] + np.array([.75, .86, .96]) * (1 - (E / 50)[..., None]); C = sky * (1 - AA[..., None]) + C * AA[..., None]; Image.fromarray((np.clip(C, 0, 1) * 255).astype(np.uint8)[::-1]).resize((2048, 512)).save(out + '.png')
