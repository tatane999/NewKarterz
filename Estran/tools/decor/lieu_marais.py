"""Kerhalen et ses marais : le village de chaume, la salorge, le moulin, le quai, la vanne douze, la tribune, les roselières, l'horizon.
Les bassins, les talus et l'eau restent fabriqués par le jeu (src/world/marais.js) : ils changent avec l'histoire."""
import sys, time, json; from paludier import *; from paludier import V as V
t0 = time.time(); D = json.load(open(sys.argv[1])); g = Marais(23); r = g.r; H = .8; FOND = -.21; ss = lambda a, b, t: (lambda q: q * q * (3 - 2 * q))(np.clip((np.asarray(t, float) - a) / (b - a), 0, 1)); hyp = np.hypot
def deb(n): print(' ', n, sum(len(p['t']) for p in g.P), 'triangles', len(g.F), 'touffes', round(time.time() - t0, 1), 's', flush=True)
# ---------- relief : même formule que src/world/marais.js (butte du moulin) ; le reste n'est jamais foulé
butte = lambda x, z: .80 * ss(9.5, 3.4, hyp(x + 46, z + 39))
def terre(x, z):
    est = np.maximum(ss(54.5, 51.2, x), ss(-41, -47, z)); zb = -14.6 + np.minimum(0, (x + 47) * .42); ouest = ss(zb + 1.6, zb - 3.0, z); l = np.where(x < -46.6, ouest, np.where(x > 50.6, est * ss(-13.2, -17.4, z), 1.)); far = ss(-62, -150, z) + ss(-60, -170, x) * ss(-20, -60, z) * .4
    return -.55 + (H + .55) * l + butte(x, z) + far * (5.5 + 3.5 * np.sin(x * .021 + 1) + 2.2 * np.sin(x * .047 + z * .03)) + .16 * ss(-55, -62, z) * np.sin(x * .3) * np.sin(z * .23)
def grille(X, Z, trou=lambda x, z: False):
    n = 0
    for bi in range(0, len(X) - 1, 4):
        for bj in range(0, len(Z) - 1, 4):
            xs, zs = X[bi:bi + 5], Z[bj:bj + 5]; U, W = np.meshgrid(xs, zs); Y = terre(U, W) ; q = np.arange(U.size).reshape(U.shape); T = []
            for j in range(len(zs) - 1):
                for i in range(len(xs) - 1):
                    if not trou((xs[i] + xs[i + 1]) / 2, (zs[j] + zs[j + 1]) / 2): a, b, c, d = q[j, i], q[j, i + 1], q[j + 1, i + 1], q[j + 1, i]; T += [(a, b, c), (a, c, d)]
            if not T: continue
            v = np.stack([U, Y, W], 2).reshape(-1, 3); e = .3; nn = np.stack([terre(U - e, W) - terre(U + e, W), np.full(U.shape, 2 * e), terre(U, W - e) - terre(U, W + e)], 2).reshape(-1, 3); nn /= np.linalg.norm(nn, axis=1, keepdims=True); g.add(v, T, v[:, [0, 2]] / 8, TERRAIN, BL, n=nn); n += len(T)
    return n
X = np.r_[-420, -340, -280, -230, -190, -160, -135, -112, -94, -80, np.linspace(-70, -46.6, 9), np.linspace(-43.6, 47.6, 32), np.linspace(50.6, 70, 9), 82, 98, 116, 136, 160, 190, 230, 280, 340, 420]; Z = np.r_[-9, -10.6, -12.2, -13.8, -15.2, -16.6, np.linspace(-19.2, -58, 16), -62, -68, -76, -86, -98, -112, -130, -152, -180][::1]
grille(X, Z, lambda x, z: (-46.6 < x < 50.6 and z > -16.6) or terre(x, z) < -.50)
# ---------- quai du village : pierre, algues au pied, dalles, pieux d'amarrage, échelles
BA = [(-2.4, -.62, '#7f8a6c'), (-.62, -.18, '#b9b48c'), (-.18, H, BL)]
with g.a((0, 0, -14.95)): g.quai(-46.6, 50.6, 0, H, BA)
with g.a((-46.6, 0, 0), ry(-P2)): g.quai(-19.4, -14.95, 0, H, BA)
with g.a((50.6, 0, 0), ry(P2)): g.quai(14.95, 19.4, 0, H, BA)
g.pave(-46.6, 50.6, -16.6, -15.2, H + .006, '#fff3e2')
for x in (-24, -12, 12, 24, 34): g.tour([(.17, 0), (.15, .5), (.16, .52), (.16, .60), (.12, .68), (0, .70)], BOIS, '#e0c0a0', 12, (x, H, -15.7)); g.glene(x, H + .26, -15.7, .17, 3)
for x in (-18, 18): [g.tube([(x + q, H + .25, -15.15), (x + q, H + .1, -14.86), (x + q, -2.2, -14.86)], .026, METAL, '#8f9fb0', 6) for q in (-.22, .22)]; [g.tube([(x - .22, H - .2 - i * .3, -14.86), (x + .22, H - .2 - i * .3, -14.86)], .018, METAL, '#8f9fb0', 5) for i in range(9)]
for i in range(60): g.touffe((r.uniform(-46, 50), r.uniform(-.5, .5), -14.86), r.uniform(.14, .26), (0, .3, 1), 7 if i % 3 else 11, .3)
for x in (-34, 0): g.passerelle(x, -11.8, 7.4, H)
deb('terrain et quai')
# ---------- les sept chaumières
for i, (x, z, yaw, w, c, dm, dos, fl, ro) in enumerate(((-10.5, -31, .16, 9, '#2f6fa8', 2, 0, 4, 3), (-16.5, -41, .5, 7.4, '#3f8a7a', 1, 0, 1, 2), (-3.4, -39.5, -.1, 8.4, '#5b6fc0', 1, 0, 3, 3), (20.5, -37, -.22, 9.6, '#2f6fa8', 2, 0, 3, 3), (31, -36.5, -.5, 7.2, '#d9596a', 1, 0, 2, 2), (24, -22.6, 0, 7.6, '#3f8a7a', 1, 1, 4, 3), (37.5, -27, -1.1, 7.4, '#4b7fd0', 1, 0, 4, 3))): g.chaumiere(x, H, z, yaw, w, 5.4, c, dm, i + 1, dos, fl=fl, rose=ro)
with g.a((20.5, H, -37), ry(-.22)): g.enseigne(3.1, 2.12, 2.80, 0, 2.6, 3, ENS3, '#1f4f80', .05)
with g.a((-3.4, H, -39.5), ry(-.1)): g.enseigne(2.5, 2.08, 2.80, 0, 2.3, 11, ENS3, '#2f6a5e', .05)
g.salorge(-26, H, -27, .10); g.moulin(-46, H + .80, -39, .55); g.chapelle(15, H, -48); g.calvaire(20.6, H, -42.4); g.puits(9.6, H, -26.2)
deb('village')
# ---------- la place : tilleul, tablées, lampions
TX, TZ_ = 5.4, -30.4
with g.a((TX, H, TZ_)):
    g.tube([(0, -.1, 0), (.06, 1.0, .02), (.02, 2.2, 0), (-.12, 3.3, .06), (-.2, 4.3, .1)], [.40, .30, .27, .21, .12], BOIS, '#d8b89a', 11); [g.tube([(np.sin(a) * .2, .0, np.cos(a) * .2), (np.sin(a) * .5, -.06, np.cos(a) * .5)], [.16, .05], BOIS, '#d8b89a', 6) for a in np.arange(5) * 1.257]
    BO = [(0, 4.9, 0, 1.6), (-1.5, 4.1, .5, 1.25), (1.45, 4.2, -.4, 1.3), (.3, 5.9, -.2, 1.2), (-.4, 4.0, -1.4, 1.2), (.7, 4.0, 1.4, 1.15), (-1.0, 5.2, .7, 1.1), (1.0, 5.3, .5, 1.1)]
    for x, y, z, k in BO:
        g.tube([(-.02, 2.6, 0), (x * .5, y - .9, z * .5), (x, y, z)], [.13, .08, .03], BOIS, '#d8b89a', 6); m = 21
        for i in range(m): q = 2.39996 * i + x * 5; h = 1 - 2 * (i + .5) / m; rr = np.sqrt(max(0, 1 - h * h)); d_ = V(np.cos(q) * rr, h, np.sin(q) * rr); g.touffe((x + d_[0] * k * .78, y + d_[1] * k * .66, z + d_[2] * k * .78), k * .47, d_ + [0, .45, 0], 15 if h > -.35 or i % 3 else 0, .8)
    A = np.arange(9) * .698; [g.boite((np.sin(a) * .93, .21, np.cos(a) * .93), (.08, .42, .30), BOIS, '#d8b184', ry(a), b=.01) for a in A]; n = 18
    for q in range(3): ra = .80 + q * .15; [g.boite((np.sin(a) * ra, .445, np.cos(a) * ra), (2 * ra * np.tan(np.pi / n) - .008, .05, .135), BOIS, '#ffe0b0', ry(a), b=.01, vert=0) for a in np.arange(n) * 2 * np.pi / n]
def tablee(x, z, yaw, nap):
    with g.a((x, H, z), ry(yaw)):
        [g.boite((0, .73, -.30 + i * .20), (2.7, .05, .19), BOIS, '#ffe0b0', b=.012, vert=0) for i in range(4)]; [g.tube([(q * 1.05, 0, e * .42), (q * 1.05, .72, -e * .22)], .045, BOIS, '#d8b184', 5) for q in (-1, 1) for e in (-1, 1)]; [g.banc_bois(0, 0, e * .82, 0, 2.5) for e in (-1, 1)]
        g.boite((0, .762, 0), (1.5, .012, .70), TISSU, nap, b=0); [g.quad((-.75, .56, e * .405), (.75, .56, e * .405), (.75, .768, e * .40), (-.75, .768, e * .40), TISSU, nap) if e > 0 else g.quad((.75, .56, e * .405), (-.75, .56, e * .405), (-.75, .768, e * .40), (.75, .768, e * .40), TISSU, nap) for e in (-1, 1)]
        g.tour([(.0, 0), (.09, .0), (.12, .10), (.07, .20), (.09, .24)], CREPI, '#8fb8e0', 12, (.1, .77, 0)); [g.touffe((.1 + r.normal() * .05, 1.10, r.normal() * .05), .15, (0, 1, .5), k, .5) for k in (3, 14, 1)]; [g.tour([(0, 0), (.10, .005), (.12, .03), (.0, .02)], CREPI, BL, 12, (u, .77, v)) for u, v in ((-.5, .18), (.55, -.16), (-.45, -.2), (.6, .2))]; [g.tour([(.035, 0), (.045, .10), (.04, .10)], CREPI, c, 8, (u, .77, v)) for u, v, c in ((-.25, .22, '#ffd98a'), (.32, .24, '#8fb8e0'), (-.2, -.22, '#ff9d8a'))]
        g.rocher((-.85, .84, .05), .11, (1.5, .7, 1), 2, CORDE, '#d8a060'); g.panier(.95, .77, .1, .55, False)
tablee(-2.6, -26.4, .5, '#ff9d9d'); tablee(13.4, -30.6, -.4, '#9dc4e8')
A = [(-4, H + 4.6, -33.5), (TX - .2, H + 4.4, TZ_), (16.6, H + 4.3, -34.4), (19.4, H + 3.9, -25.4), (-6.4, H + 4.2, -23.4)]
for x, y, z in (A[3], A[4]): g.tour([(.09, 0), (.07, y - H - .1), (.10, y - H - .08), (.10, y - H), (0, y - H + .06)], PEINT, BL, 9, (x, H, z)); [g.boite((x, H + .5 + k * .8, z), (.16, .10, .16), PEINT, '#e07a8a', b=.01) for k in range(4)]
for i in (0, 2, 3, 4):
    a, b = V(*A[1]), V(*A[i]); g.guirlande(A[1], A[i], .55, 12, ('#fbf6e8', '#e8708a', '#7fb8e0', '#ffc94a', '#b79ae8'))
    for k in range(1, 7): t = k / 7; p = a * (1 - t) + b * t; p[1] -= .55 * 4 * t * (1 - t) + .02; g.tube([p, p - [0, .14, 0]], .006, CORDE, BL, 3); g.tour([(.045, 0), (.11, -.05), (.14, -.15), (.11, -.25), (.045, -.30)][::-1], LAMPE, ('#fff0b8', '#ffd0c4', '#d8f0c8')[k % 3], 10, p - [0, .12, 0]); g.lueur(*(p - [0, .5, 0]), .06)
for x, z, a in ((-8, -20, 0), (14, -19.6, 0), (30, -20.4, 0), (-37, -22, 1), (28.4, -30.6, -1)): g.reverbere(x, H, z, a, '#2f4058', None, False)
for x, z, a in ((1.8, -34.2, np.pi), (12.6, -23, -2.4)): g.p_bench((x, H, z, a, '#4b7fd0'), None)
i = 0
for x, z, k in ((-6.2, -29.0, 1), (-14.2, -29.6, .9), (-7.6, -37.8, 1), (.6, -38.6, .95), (15.8, -34.0, 1), (25.0, -33.6, 1.05), (33, -32.6, .9), (28.4, -23.4, 1), (19.6, -23.2, .95), (11.4, -44.4, .9), (18.6, -44.2, .9), (-18, -23, .9), (35, -23.8, 1)): g.buisson((x, H + .06, z), .54 * k, (1, 3, 2, 1)[i % 4], 17, 13); i += 1
for x, z in ((-9, -28.3), (-12.6, -28.6), (18.6, -34.2), (22.6, -34.6), (-1.6, -36.7), (-5.4, -36.6), (26, -26.2), (22.4, -26.0)): [g.p_tremiere((x + r.uniform(-.35, .35), H, z + r.uniform(-.15, .15), r.uniform(.85, 1.2), k), None) for k in range(4)]
g.enseigne(-37.6, H + 1.5, -16.9, .3, 2.6, 0, ENS3, '#22496a', .07); [g.tube([(-37.6 + q * np.cos(.3), H, -16.95 - q * np.sin(.3)), (-37.6 + q * np.cos(.3), H + 1.95, -16.95 - q * np.sin(.3))], .05, PEINT, BL, 7) for q in (-1.2, 1.2)] # panneau d'entrée
deb('place')
# ---------- outils, cabanes, mulons, bateaux
for x, z, a in ((38.8, 22, -P2), (-38, 53.6, np.pi), (-46.4, -7.2, .3)): g.cabane(x, .05, z, a, ('#4b8fb4', '#c2577a', '#3f8a7a')[int(x) % 3])
for x, z, k in ((37.6, 33, 1.5), (38.2, 38.5, 1.9), (37.4, 10, 1.4), (-29, -18.6, 1.15), (-22.6, -18.4, 1.35)): g.mulon(x, H if z < -14 else .02, z, k)
for x, z, k, b in ((-6, 60, 3.0, 1), (4.8, 63, 2.5, 0), (12, 66, 3.4, 1)): g.mulon(x, FOND, z, k, b, 38)
g.brouette(2.6, .02, 12, .4); g.brouette(36.2, .02, 26, -1.2); g.brouette(-19.4, H, -18.6, 2.2); g.las(1.3, .02, 29.4, .3, False); g.las(36.6, .02, 19.4, .25, False); g.las(37.0, .02, 19.2, .32, False); g.panier(36.6, .02, 24.4, 1.1); g.panier(1.0, .02, 13.1, 1.1); g.panier(-21.0, H, -18.0, 1.2)
g.sacs(-31.6, H, -19.6, .2, 7); g.sacs(-14.4, H, -17.2, 1.4, 5); g.sacs(27.6, H, -17, 0, 4); g.tonneau(28.8, -18.2, .9, .33, H); g.caisse(-12.6, H, -18.4, .4, h=.40); g.caisse(-12.5, H + .41, -18.4, .7, h=.40)
g.p_boat((14, -1.05, -12.6, .04), dict(L=10, col='#2a3f60', mast=1, cabin=0)); g.p_boat((-22, -1.0, -12.4, 3.1), dict(L=5.4, col='#3f8a7a', cabin=0)); g.leger = 0
g.observatoire(66, FOND, 30, -P2); [g.ruche(x, FOND, z, c, a) for x, z, c, a in ((64, 3, '#f0b83a', .2), (66.4, 1.4, '#5fb0d0', -.1), (68.6, 3.4, '#f08a9a', .1), (70.2, .4, '#8ac88a', -.2))]
g.enseigne(41.6, 1.25, -9.6, -.5, 1.9, 5, ENS3, '#8a3a58', .05); g.tube([(41.6, -.3, -9.66), (41.6, 1.6, -9.66)], .05, PEINT, BL, 7); g.enseigne(58.4, 1.15, 40.2, -1.1, 2.0, 8, ENS3, '#4a2f10', .05); g.tube([(58.36, -.3, 40.18), (58.36, 1.5, 40.18)], .05, PEINT, BL, 7)
g.enseigne(9.6, 1.55, 112, np.pi * .95, 2.6, 7, ENS3, '#13294a', .06); [g.tube([(9.6 + q, -.3, 112.05 + q * .15), (9.6 + q, 1.95, 112.05 + q * .15)], .05, PEINT, BL, 7) for q in (-1.1, 1.1)]; g.enseigne(3.6, 1.55, 57.4, .1, 2.4, 0, ENS3, '#22496a', .06); [g.tube([(3.6 + q, -.3, 57.34 - q * .1), (3.6 + q, 1.95, 57.34 - q * .1)], .05, PEINT, BL, 7) for q in (-1.0, 1.0)]
g.potager(-25.6, H, -41, .06); g.linge((2.0, H, -45.4), (8.6, H, -47.2)); g.linge((28.6, H, -30.4 - 12.4), (28.4, H, -48.6), 3); g.charrette(-37.4, H, -30.6, 2.5)
PLUS = [[-25.6, -41, 3.6, 2.4, H + 1.2, H, .06], [-37.4, -30.6, .95, 1.35, H + 1.6, H, 2.5]]; PR = [[2.0, -45.4, .12], [8.6, -47.2, .12], [28.6, -42.8, .12], [28.4, -48.6, .12], [-37.6, -16.9, .3], [20.6, -42.4, .8]] + [[-40 + sx * 21, 76 + q * 3.2, .12] for sx in (-1, 1) for q in (-1, 1)]
deb('outils')
# ---------- trappes, vanne douze, tribune, buts du stade du Mulon
TR = [(-41, -9.4, 0), (-43, 20, P2), (-34, 11, P2), (-34, 34, P2), (-38.4, 50.6, 0)]; GR = []
def groupe(p, a, f, R=None):
    M = np.eye(4); M[:3, :3] = ry(a); M[:3, 3] = p; g.grp = len(GR) + 1; GR.append(M.T.ravel().tolist())
    with g.a(p, ry(a)): f()
    g.grp = 0
for x, z, a in TR: g.cadre(x, z, a)
for x, z, a in TR: groupe((x, -.32, z), a, g.pelle)
VX, VZ = 49.1, 62; g.vanne(VX, VZ); groupe((VX, 0, VZ), 0, g.porte_vanne); groupe((VX, 2.0, VZ - .95), 0, g.volant); groupe((-46 + np.sin(.55) * 3.15, H + .80 + 8.86, -39 + np.cos(.55) * 3.15), .55, g.ailes)
g.tribune(-40, FOND, 76); g.enseigne(-40, 2.9, 58.2, 0, 9., 6, ENS2, '#22345c', .10); g.enseigne(-40, 2.9, 58.04, np.pi, 9., 6, ENS2, '#22345c', .02); [g.tube([(-40 + q, -.3, 58.12), (-40 + q, 3.9, 58.12)], .07, PEINT, BL, 8) for q in (-4.7, 4.7)]
for sx in (-1, 1): # poteaux blancs, filet
    X0 = -40 + sx * 21; B = X0 + sx * 1.6; [g.tube([(X0, FOND, 76 + q * 3.2), (X0, 2.15, 76 + q * 3.2)], .06, PEINT, BL, 8) for q in (-1, 1)]; g.tube([(X0, 2.15, 72.8), (X0, 2.15, 79.2)], .06, PEINT, BL, 8); [g.tube([(X0, 2.15, 76 + q * 3.2), (B, .0, 76 + q * 3.2)], .03, PEINT, BL, 5) for q in (-1, 1)]; [g.add(np.array(q_, float), [(0, 1, 2), (0, 2, 3)], uv_, FILET, '#eef3f8', brut=True) for q_, uv_ in (([(X0, 2.13, 72.8), (X0, 2.13, 79.2), (B, -.15, 79.2), (B, -.15, 72.8)], [(0, 0), (45, 0), (45, 20), (0, 20)]), ([(X0, 2.13, 79.2), (X0, 2.13, 72.8), (B, -.15, 72.8), (B, -.15, 79.2)], [(45, 0), (0, 0), (0, 20), (45, 20)]))]
deb('vanne et stade')
# ---------- végétation des marais : roseaux, salicorne, lavande de mer, graminées, tamaris
rj = lambda i, j, k: (lambda s: s - np.floor(s) - .5)(np.sin(i * 127.1 + j * 311.7 + k * 74.7) * 43758.5453)
CX, CZ = [-33, -22, -11, 0, 11, 22, 33], [-5, 6, 17, 28, 39, 50]
def nud(i, j): b = i in (0, 6) or j in (0, 5) or i == 3; k = .5 if b else 1.7; return np.array([CX[i] + rj(i, j, 1) * k, CZ[j] + rj(i, j, 2) * k])
lw = lambda i, j, h: ((1.0 if j in (0, 5) else .62) if h else (1.35 if i == 3 else 1.0 if i in (0, 6) else .62))
ETIER = np.array([[51, 150], [47.5, 118], [50, 92], [49, 62], [47.4, 40], [50, 18], [48.6, 2], [46, -8], [38, -12], [22, -12.4], [4, -11.8], [-14, -12.5], [-30, -11.8], [-40.6, -11.6]], float)
CHEMINS = [[[8, 118], [6, 92], [3, 72], [1, 58], [0, 50], [0, -5], [0, -9]], [[0, -16], [2, -22], [6, -29], [16, -31], [30, -28], [40, -22]], [[2, -22], [-8, -24], [-20, -20], [-34, -20], [-40, -26], [-45, -34]], [[6, -29], [10, -38], [15, -43]], [[-34, -10], [-34, -20]], [[3, 72], [-6, 76]], [[36, 49.5], [44, 48], [54, 46], [62, 34], [66, 12], [62, -6]]]
def dseg(p, L): L = np.array(L, float); a, b = L[:-1], L[1:]; d = b - a; t = np.clip(((p - a) * d).sum(1) / (d * d).sum(1), 0, 1); return np.linalg.norm(p - a - d * t[:, None], axis=1).min()
dE = lambda p: dseg(p, ETIER); dC = lambda p: min(dseg(p, C) for C in CHEMINS); MU = D['solid'] + [dict(x=a[0], z=a[1], w=a[2], d=a[3], h=a[4], y=a[5], ry=a[6]) for a in PLUS]; RO = D['round'] + [dict(x=a[0], z=a[1], r=a[2]) for a in PR]
def libre(x, z, m=.25):
    for b in MU:
        dx, dz = x - b['x'], z - b['z']; c, s_ = np.cos(b['ry']), np.sin(b['ry'])
        if abs(dx * c - dz * s_) < b['w'] + m and abs(dx * s_ + dz * c) < b['d'] + m: return False
    return all(hyp(x - o['x'], z - o['z']) > o['r'] + m for o in RO)
def pousse(x, z, y, k, t, v=1.): g.touffe((x, y + t * .74, z), t, (r.normal() * .2, 1, .4), k, v)
def seme(x, z, y): u = r.rand(); k, t = (9, r.uniform(.17, .30)) if u < .52 else (10, r.uniform(.22, .36)) if u < .70 else (11, r.uniform(.24, .42)); pousse(x, z, y, k, t, .7)
for j in range(6):
    for i in range(6):
        a, b = nud(i, j), nud(i + 1, j)
        for _ in range(15): p = a + (b - a) * r.rand(); seme(p[0], p[1] + (1 if r.rand() < .5 else -1) * lw(i, j, 1) * r.uniform(.62, .95), -.05)
for i in range(7):
    for j in range(5):
        a, b = nud(i, j), nud(i, j + 1)
        for _ in range(15): p = a + (b - a) * r.rand(); seme(p[0] + (1 if r.rand() < .5 else -1) * lw(i, j, 0) * r.uniform(.70, .98), p[1], -.05)
n = 0
while n < 1500: # prés salés du sud, serrés en taches
    x, z = r.uniform(-94, 84), 54 + 62 * r.rand() ** 1.3; ta = np.sin(x * .23 + 1) * np.sin(z * .31) + .5 * np.sin(x * .61 - z * .4)
    if ta < -.25 and r.rand() < .8 or dE(np.array([x, z])) < 4 or dC(np.array([x, z])) < 2.6 or (-65 < x < -14 and 58 < z < 94) or not libre(x, z): continue
    seme(x, z, FOND - .02); n += 1
n = 0
while n < 620:
    x, z = r.uniform(53.5, 85.5), r.uniform(-8, 54)
    if dE(np.array([x, z])) < 3.8 or dC(np.array([x, z])) < 2.2 or not libre(x, z): continue
    seme(x, z, FOND - .02); n += 1
for _ in range(210): seme(-43 + r.uniform(-1.4, 1.4), r.uniform(-3, 51), -.02)
for _ in range(260): x, z = 38.2 + r.uniform(-3, 3), r.uniform(-5, 51); libre(x, z) and seme(x, z, -.02)
for _ in range(230): x = r.uniform(-43, 43); min(abs(x), abs(x + 34)) > 1.6 and seme(x, -7.4 + r.uniform(-.9, .9), -.02)
R_ = []
while len(R_) < 760: # roselières
    k = r.rand()
    if k < .40:
        z = r.uniform(-6, 146); L = ETIER; bx = 49
        for j in range(7):
            if (L[j, 1] - z) * (L[j + 1, 1] - z) <= 0: bx = L[j, 0] + (L[j + 1, 0] - L[j, 0]) * (z - L[j, 1]) / (L[j + 1, 1] - L[j, 1])
        x = bx + (1 if r.rand() < .72 else -1) * r.uniform(3.5, 6.4)
        if abs(z - 47) < 4 or abs(z - 62) < 7: continue
    elif k < .62: x, z = -95 - r.rand() * 9, r.uniform(-4, 64)
    elif k < .74: x, z = r.uniform(-90, -46), r.uniform(58.5, 64)
    elif k < .92: x, z = r.uniform(74, 92), r.uniform(-6, 62)
    else: x, z = r.uniform(-60, -48), r.uniform(-12, -8)
    if dC(np.array([x, z])) < 2.4 or not libre(x, z, .4): continue
    R_.append((x, z)); t = r.uniform(1.05, 1.62); g.touffe((x, FOND + t * .76, z), t, (r.normal() * .2, 1, .4), 8, 1.1)
def tamaris(x, y, z, k):
    with g.a((x, y, z)):
        [g.tube([(0, -.1, 0), (np.sin(a) * .25 * k, .7 * k, np.cos(a) * .25 * k), (np.sin(a) * .75 * k, 1.5 * k, np.cos(a) * .7 * k)], [.09 * k, .06 * k, .02], BOIS, '#b98a78', 6) for a in np.arange(4) * 1.57 + r.rand()]
        for i in range(17): q = 2.39996 * i; h = 1 - 1.6 * (i + .5) / 17; rr = np.sqrt(max(0, 1 - h * h)); g.touffe((np.cos(q) * rr * .95 * k, 1.55 * k + h * .72 * k, np.sin(q) * rr * .9 * k), .52 * k, (np.cos(q) * rr, h + .5, np.sin(q) * rr), 13 if i % 5 else 0, 1.)
for x, z, k in ((-49.5, -18.6, 1.1), (-54, -23, 1.4), (-59, -30, 1.3), (51.4, -21, 1.0), (50.6, -29, 1.2), (49.4, -37, 1.1), (-49, -29.5, .9), (41.6, -35.5, 1.1), (45.5, -44, 1.3), (56, 50.5, 1.0), (71, 18, 1.3), (74, 36, 1.2), (60, -4, 1.0)): tamaris(x, terre(x, z) if z < -14 else FOND, z, k)
for k in range(13): x, z = -52 + k * 9 + r.rand() * 4, -53 - r.rand() * 6; g.p_tree((x, float(terre(x, z)) - .1, z, r.uniform(1.4, 2.1)), None)
# herbes et fleurs du village : au pied des murs, en bordure des chemins
place = lambda x, z: hyp((x - 5) * .9, z + 28) < 9.3
n = 0
while n < 980:
    x, z = r.uniform(-49, 50), r.uniform(-54, -17); d = dC(np.array([x, z]))
    if d < 1.7 or place(x, z) or abs(z + 18.2) < 2.6 and -40 < x < 46 or not libre(x, z, .15): continue
    if d > 4 and r.rand() < .45: continue
    y = float(terre(x, z)); u = r.rand(); k, t = (6, r.uniform(.16, .28)) if u < .62 else (14, r.uniform(.22, .34)) if u < .86 else (11, r.uniform(.2, .34)); pousse(x, z, y - .02, k, t, .8); n += 1
for _ in range(500): x, z = r.uniform(-80, 90), r.uniform(-92, -57); t = r.uniform(.35, .6); pousse(x, z, float(terre(x, z)) - .04, (6, 14, 11)[r.randint(3)], t, .8)
deb('végétation')
# ---------- horizon : hameaux, bosquets, îlots du marais, digue en chantier et ses grues
g.loin = 1
for i in range(40):
    x, z = -190 + i * 10 + r.uniform(0, 6), -74 - r.rand() * 46; y = float(terre(x, z))
    if i % 5 == 2: g.chaumiere(x, y - .1, z, r.uniform(-.4, .4), 8, shut=('#2f6fa8', '#d9596a', '#3f8a7a')[i % 3], loin=True)
    else: g.p_tree((x, y - .4, z, r.uniform(2.2, 3.6)), None)
for x, z, w, d in ((-150, 24, 34, 15), (-160, 86, 30, 13), (118, -34, 30, 13), (-128, 128, 26, 11), (100, 118, 26, 11)): # îlots habités
    g.colline(x, -1.4, z, [(1.06 * d, 0), (.98 * d, .9), (.8 * d, 1.7), (0, 2.0)], w / d, 30, x * .1, HERBE, '#e6f0c8')
    for k in range(5): u, v_ = r.uniform(-.7, .7) * w, r.uniform(-.45, .45) * d; (g.chaumiere(x + u, .45, z + v_, r.uniform(-.5, .5), 8, shut='#2f6fa8', loin=True) if k < 3 else g.p_tree((x + u, .2, z + v_, r.uniform(1.6, 2.6)), None))
    g.mulon(x - w * .9, -.3, z + d * .9, 3.6, n=14); g.mulon(x - w * .9 + 8, -.3, z + d * .95, 2.8, n=14)
OR = '#ff6a3a'
for i in range(9):
    x, z = 122 + i * 5.9, 60 + i * 1.5; g.boite((x, 5.4, z), (5.8, 13, 5), BETON, np.ones(3) * (.94 if i % 2 else 1.02), b=0); g.boite((x, 12.0, z - 2.6), (5.8, .9, .3), PEINT, OR, b=0); [g.boite((x + q, 12.8, z - 2.2), (.12, 1.8, .12), METAL, OR, b=0) for q in (-2, 1)]; i > 5 and [g.tube([(x + q, 11.9, z), (x + q, 14.6 + (i % 2), z)], .09, METAL, '#b9774a', 4) for q in (-2, 0, 2)]
for x, z, h in ((140, 40, 38), (166, 84, 44)):
    [g.boite((x + u, h / 2, z + v_), (.45, h, .45), METAL, OR, b=0) for u in (-1.3, 1.3) for v_ in (-1.3, 1.3)]; m = int(h / 2.6); [g.tube([(x - 1.3 if k % 2 else x + 1.3, k * 2.6, z + e * 1.3), (x + 1.3 if k % 2 else x - 1.3, k * 2.6 + 2.6, z + e * 1.3)], .13, METAL, OR, 4) for k in range(m) for e in (-1, 1)]; [g.boite((x - 12, h + e * .9 + .9, z), (46, .4, .5), METAL, OR, b=0) for e in (0, 1.6)]; [g.tube([(x - 34 + k * 2.3, h + .9 + (1.45 if k % 2 else 0), z), (x - 31.7 + k * 2.3, h + .9 + (0 if k % 2 else 1.45), z)], .12, METAL, OR, 4) for k in range(19)]; g.boite((x, h + 2, z), (3, 4, 3), METAL, '#3f4f70', b=0); g.boite((x + 9, h + .4, z), (4, 2.6, 2.4), BETON, BL, b=0); g.tube([(x - 26, h, z), (x - 26, h - 17, z)], .09, METAL, NO, 4); g.boite((x - 26, h - 18, z), (1.6, 1.6, 1.6), BETON, BL, b=0)
g.loin = 0; deb('horizon')
F_ = g.fusion(); print('sommets', len(F_['v']), 'triangles', len(F_['t']), 'touffes', len(g.F), bilan(g, F_))
np.savez(sys.argv[2], **F_, F=np.array(g.F), LP=np.array(g.LP), GR=np.array(GR, float), foyers=np.array([[-34, 42, -44, -16, 1.], [-52, -40, -45, -33, .8], [36, 41, 8, 40, .55], [44, 54, 58, 66, .6], [-60, -20, 58, 64, .4], [-10, 16, 57, 70, .5]]), eau=-.16, ceau=np.array([.55, .58, .55, 1.]), ech=190., dalles=12., soleils=np.array([[np.sin(a) * np.cos(e), np.sin(e), np.cos(a) * np.cos(e)] for a, e in np.radians([(-34, 34), (-64, 15), (-20, 11)])]))
json.dump(dict(s=[[round(float(b[k]), 3) for k in ('x', 'z', 'w', 'd', 'h', 'y', 'ry')] for b in MU if b['w'] > 0], r=[[round(float(b[k]), 3) for k in ('x', 'z', 'r')] for b in RO]), open('../../src/world/murs/marais.json', 'w'), separators=(',', ':'))
