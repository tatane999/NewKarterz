"""Le stade du Mulon, à Kerhalen : un pré salé au milieu des bassins, une halle de chaume pour tribune, des tas de sel derrière les buts.
Quatre bords mobiles (1 et 2 virages, 3 la halle, 4 les bancs) : le jeu les rapproche pour les matchs à cinq. Rien de planté (touffes) dans ces groupes : la végétation ne bouge pas."""
import sys, time; from paludier import *; from paludier import V as V
t0 = time.time(); g = Marais(31); r = g.r; FOND = -.30; X, Z = 49.5, 33.; ss = lambda a, b, t: (lambda q: q * q * (3 - 2 * q))(np.clip((np.asarray(t, float) - a) / (b - a), 0, 1)); hyp = np.hypot; I4 = np.eye(4).ravel().tolist(); GR = []
def deb(n): print(' ', n, sum(len(p['t']) for p in g.P), 'triangles', len(g.F), 'touffes', round(time.time() - t0, 1), 's', flush=True)
def groupe(f, M=I4): GR.append(M); g.grp = len(GR); f(); g.grp = 0
# ---------- relief : le pré, les cours de sable, puis la terre ferme au loin
def boite_douce(x, z, a, b, m): d = np.maximum(np.abs(x) - a, np.abs(z) - b) + .7 * np.sin(x * .31 + z * .17) * np.cos(z * .23); return ss(m, 0, d)
def terre(x, z):
    pre = np.maximum(boite_douce(x, z, X, Z, 2.2), np.maximum(boite_douce(x, z, 71, 24, 3.), np.maximum(boite_douce(x, z + 41, 31, 7, 2.4), boite_douce(x, z - 38, 31, 7, 2.4))))
    R = hyp(x, z * 1.1); m = np.maximum(ss(86, 104, np.abs(x)) * ss(66, 34, z), ss(-70, -86, z)); f = ss(96, 210, R)
    return -.62 + .62 * pre + m * (1.35 + 2.2 * np.exp(-((x - 104) ** 2 + (z + 14) ** 2) / 420) + 1.7 * np.exp(-((x + 108) ** 2 + (z + 6) ** 2) / 520) + f * (6 + 3.6 * np.sin(x * .021 + 1) + 2.4 * np.sin(x * .043 + z * .03)))
def grille(Xs, Zs, garde):
    for bi in range(0, len(Xs) - 1, 4):
        for bj in range(0, len(Zs) - 1, 4):
            xs, zs = Xs[bi:bi + 5], Zs[bj:bj + 5]; U, W = np.meshgrid(xs, zs); Y = terre(U, W); q = np.arange(U.size).reshape(U.shape); T = []
            for j in range(len(zs) - 1):
                for i in range(len(xs) - 1):
                    if garde(xs[i], xs[i + 1], zs[j], zs[j + 1]) and Y[j:j + 2, i:i + 2].max() > -.40: a, b, c, d = q[j, i], q[j, i + 1], q[j + 1, i + 1], q[j + 1, i]; T += [(a, c, b), (a, d, c)]
            if not T: continue
            v = np.stack([U, Y, W], 2).reshape(-1, 3); e = .3; nn = np.stack([terre(U - e, W) - terre(U + e, W), np.full(U.shape, 2 * e), terre(U, W - e) - terre(U, W + e)], 2).reshape(-1, 3); nn /= np.linalg.norm(nn, axis=1, keepdims=True); g.add(v, T, v[:, [0, 2]] / 8, TERRAIN, BL, n=nn)
grille(np.linspace(-78, 78, 79), np.linspace(-54, 48, 52), lambda *a: True)
XF = np.r_[-420, -330, -270, -220, -185, -160, -142, -128, -117, -108, -100, -93, -86, np.linspace(-78, 78, 14), 86, 93, 100, 108, 117, 128, 142, 160, 185, 220, 270, 330, 420]; ZF = np.r_[-300, -230, -180, -146, -124, -108, -97, -88, -80, -72, -63, -54, -40, -26, -12, 2, 16, 30, 44, 58, 72]
grille(XF, ZF, lambda x0, x1, z0, z1: not (x0 >= -78.1 and x1 <= 78.1 and z0 >= -54.1 and z1 <= 72))
deb('relief')
# ---------- mât, guirlande, projecteur de la Compagnie resté du chantier
def mat(x, z, h, c=BL): g.tour([(.12, -.2), (.10, 1.2), (.06, h - .1), (.10, h), (0, h + .22)], PEINT, c, 9, (x, 0, z)); [g.boite((x, .35 + k * .55, z), (.27, .16, .27), PEINT, '#c2415a', b=.02) for k in range(2)]
def lampions(a, b, creux, n):
    a, b = V(*a), V(*b); g.guirlande(a, b, creux, n * 3, ('#fbf6e8', '#c2415a', '#7fb8e0', '#ffc94a', '#f3b8c4'))
    for k in range(1, n): t = k / n; p = a * (1 - t) + b * t; p[1] -= creux * 4 * t * (1 - t) + .02; g.tube([p, p - [0, .16, 0]], .008, CORDE, BL, 3); g.tour([(.05, 0), (.15, -.06), (.19, -.20), (.15, -.34), (.05, -.40)][::-1], LAMPE, ('#fff0b8', '#ffd0c4', '#d8f0c8')[k % 3], 9, p - [0, .14, 0]); g.lueur(*(p - [0, .7, 0]), .16)
def projecteur(x, z, h=9.2):
    with g.a((x, 0, z), ry(np.arctan2(-x, -z))):
        g.boite((0, .35, 0), (1.5, .8, 1.5), PEINT, '#ff6a3a', b=.05); [g.boite((q, .35, .76), (.22, .6, .02), PEINT, '#1b2238', rz(.5), b=0) for q in (-.45, 0, .45)]; g.tour([(.17, .7), (.12, h - .4), (0, h - .3)], METAL, '#27324a', 10); g.boite((0, h - .1, .1), (2.3, .12, .12), METAL, '#27324a', b=.02)
        for q in (-.8, 0, .8): R = rx(.62); p = V(q, h + .15, .28); g.boite(p, (.70, .56, .26), METAL, '#39435f', R, b=.03); g.quad(*[p + R @ V(u * .29, v * .22, .135) for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1))], LAMPE)
        g.lueur(0, h - 1., 2.2, 7.)
def chassis(x, z, a):
    with g.a((x, 0, z), ry(a)): g.boite((0, .55, -.05), (6.24, 1.02, .07), PEINT, '#fdfbf6', b=.012, vert=0); [g.tube([(q, .5, -.08), (q, .02, -.55)], .03, METAL, '#5a6680', 5) for q in (-2.4, 0, 2.4)]
# ---------- virages : tas de sel où l'on s'assoit, montées de planches, clôture de châtaignier (mêmes tas dans src/world/stadium.js)
TAS = [(5.4, -16.2, 4.6), (4.8, -5.7, 5.4), (5.2, 5.3, 5.0), (5.6, 16.0, 4.7), (13.0, -11.0, 6.4), (13.8, .6, 7.2), (13.0, 12.0, 6.5)]
def virage(s_):
    with g.a((0, 0, 0), ry(0 if s_ > 0 else np.pi)):
        for i, (a, z, k) in enumerate(TAS): g.mulon(X + 2 + a, -.02, z, k, 0, 40)
        for a, z, k, n in ((4.8, -5.7, 5.4, 11), (5.6, 16.0, 4.7, 9)): # montée de planches
            for i in range(n): h = .10 + .66 * i / (n - 1); R = np.interp(h, [.13, .31, .51, .71, .87], [.95, .80, .62, .43, .25]) * k; g.boite((X + 2 + a - R - .10, h * k + .02, z), (.52, .07, 1.5), BOIS, hx('#ffe0b0') * r.uniform(.9, 1.1), b=.012, vert=2); g.boite((X + 2 + a - R + .06, h * k - .14, z), (.10, .26, 1.3), BOIS, '#c99a72', b=0)
        g.ganivelle([(X - .9, 0, -20.6), (X - .9, 0, -6.9)]); g.ganivelle([(X - .9, 0, -4.4), (X - .9, 0, 14.8)]); g.ganivelle([(X - .9, 0, 17.2), (X - .9, 0, 20.6)]); [chassis(46.6, -22.6 + i * 6.45, -P2) for i in (1, 2, 5, 6)]
        for z in (-21.4, 0, 21.4): mat(X - .3, z, 7.8)
        lampions((X - .3, 7.7, -21.4), (X - .3, 7.7, 0), 1.0, 6); lampions((X - .3, 7.7, 0), (X - .3, 7.7, 21.4), 1.0, 6); projecteur(X + 1.4, -23.4); projecteur(X + 1.4, 23.4)
        g.panier(X + .1, 0, -9.6, 1.2); g.panier(X + .3, 0, 10.4, 1.2); g.brouette(X + .6, 0, .6, 1.9); g.sacs(X + .4, 0, 19.0, .3, 5); [g.las(X + .5 + q * .1, .02, -13.6 + q, 1.4 + q * .1, False) for q in (0, .5)]
groupe(lambda: virage(-1)); groupe(lambda: virage(1)); deb('virages')
# ---------- la halle : cinq rangs de caisses à sel sous un grand toit de chaume
def halle():
    L = 52.; K = ('#ffe0b0', '#e8c79a', '#f4d8b0', '#a9c4d6', '#ffe0b0', '#e8b0a8'); z0 = -Z - 1.5
    for q in range(5):
        for i in range(35):
            h = .42 + q * .44; cx = -L / 2 + .74 + i * 1.486; cz = z0 - 1.0 - q * .95
            if abs(abs(cx) - 8.9) < .7: # escaliers
                g.boite((cx, h - .24, cz + .24), (1.3, .08, .46), BOIS, '#fff0d0', b=.01, vert=0); g.boite((cx, h / 2, cz), (1.36, h, .92), BOIS, '#c99a72', b=0, faces='xXYZ'); continue
            c = K[r.randint(6)]; g.boite((cx, h / 2, cz), (1.43, h, .92), BOIS, hx(c) * r.uniform(.9, 1.08), b=.015, vert=0, faces='xXYZ'); [g.quad((cx - .71, h - e, cz + .463), (cx + .71, h - e, cz + .463), (cx + .71, h - e + .025, cz + .463), (cx - .71, h - e + .025, cz + .463), UNI, '#6a5442') for e in (.16, .31)]
    with g.a((0, 0, z0 - 3.0)): # charpente, chaume
        g.chaume(L + 2, 8.2, 4.7, 3.5, iris=False)
        for i in range(8):
            x = -L / 2 - .3 + i * (L + .6) / 7; [g.tour([(.24, -.1), (.22, .25), (.15, .32), (.14, 4.75)], BOIS, '#d8b08c', 9, (x, 0, e)) for e in (4.3, -3.9)]; g.boite((x, 4.62, .2), (.22, .26, 8.6), BOIS, '#c99a72', b=.02, vert=2)
            for q in (-1, 1):
                if abs(x + q * 1.1) < L / 2 + .3: g.tube([(x, 3.55, 4.3), (x + q * 1.15, 4.6, 4.3)], .075, BOIS, '#c99a72', 6)
            if i < 7: xm = x + (L + .6) / 14; g.lanterne(xm, 3.9, 4.2, 1.5); g.lueur(xm, 3.6, 3.2, 1.1)
        g.boite((0, 4.62, 4.3), (L + 1.2, .30, .26), BOIS, '#d8b08c', b=.02, vert=0); g.boite((0, 4.62, -3.9), (L + 1.2, .30, .26), BOIS, '#c99a72', b=.02, vert=0)
        [g.boite((-L / 2 + (k + .5) * 1.3, 2.4, -4.05), (1.28, 4.8, .06), BOIS, hx('#cdb8a4') * r.uniform(.85, 1.08), b=0, vert=1) for k in range(40)]
        g.enseigne(0, 5.02, 5.62, 0, 10., 6, ENS2, '#22345c', .10); [g.tube([(q, 5.7, 5.55), (q, 4.6, 4.4)], .035, METAL, NO, 5) for q in (-4.4, 0, 4.4)]
        for i in range(12): x = -24.5 + i * 4.45; abs(x) > 6 and [g.quad((x - .62, 3.35 - .04 * abs(e), 4.47 + .01), (x + .62, 3.35 - .04 * abs(e), 4.48), (x + .62, 4.45, 4.48), (x - .62, 4.45, 4.48), TISSU, ('#fdfbf6', '#c2415a', '#ffc81f', '#4b7fd0')[i % 4]) for e in (0,)] # bannières pendues à la sablière
    g.ganivelle([(-L / 2, 0, -Z + .3), (-10, 0, -Z + .3)]); g.ganivelle([(-7.8, 0, -Z + .3), (7.8, 0, -Z + .3)]); g.ganivelle([(10, 0, -Z + .3), (L / 2, 0, -Z + .3)]); [chassis(-25.8 + i * 6.45 + 3.225, -30.6, 0) for i in range(8)]
groupe(halle); deb('halle')
# ---------- touche : bancs sous abri de chaume, buvette, tablées
def toit(w, d, rh):
    L = [couronne(w / 2 + a, d / 2 + b, y, 26, 5) for a, b, y in ((-.30, -.30, .02), (.08, .08, .0), (.16, .18, .06), (.15, .17, .20))]; g.loft(L, CHAUME, ['#6f6250', '#b8a27a', '#f0d8aa', '#fff2d4']); T = np.linspace(0, 1, 7); g.loft([couronne((w / 2 + .15) * (1 - .30 * t), (d / 2 + .17) * (1 - t) + .07 * t, .20 + rh * np.sin(t * P2 * .94) / np.sin(P2 * .94), 26, 5) for t in T], CHAUME, BL); g.tube([(-w * .30, .18 + rh, 0), (0, .25 + rh, 0), (w * .30, .18 + rh, 0)], .075, VASE, '#b9a27c', 6)
def touche():
    for s_, c in ((-1, '#ffc81f'), (1, '#c2415a')):
        with g.a((s_ * 9.5, 0, Z - 1.6), ry(np.pi)):
            [g.tour([(.09, -.1), (.075, 2.2)], BOIS, '#d8b08c', 8, (x, 0, z)) for x in (-2.7, 2.7) for z in (-.8, .8)]; [g.boite((-2.6 + (i + .5) * .346, .95, -.86), (.33, 1.9, .05), BOIS, hx('#e8d2b8') * r.uniform(.88, 1.1), b=.006, vert=1) for i in range(15)]; g.boite((0, .47, -.35), (5.0, .07, .46), BOIS, '#ffe0b0', b=.012, vert=0); [g.boite((x, .22, -.35), (.08, .46, .40), BOIS, '#d8b184', b=.01) for x in (-2.2, 0, 2.2)]; g.boite((0, 1.98, .82), (5.5, .26, .06), PEINT, c, b=.02, vert=0)
            with g.a((0, 2.2, 0)): toit(5.7, 2.2, .95)
    with g.a((0, 0, Z + 6.2), ry(np.pi)): # buvette
        [g.tour([(.10, -.1), (.085, 2.6)], BOIS, '#d8b08c', 8, (x, 0, z)) for x in (-2.5, 2.5) for z in (-1.3, 1.3)]; g.boite((0, .52, 1.2), (4.9, 1.0, .10), PEINT, '#4b8fb4', b=.02, vert=1); g.boite((0, 1.05, 1.2), (5.2, .08, .60), BOIS, '#ffe0b0', b=.015, vert=0); [g.boite((-2.4 + (i + .5) * .32, 1.3, -1.35), (.31, 2.6, .05), BOIS, hx('#e8d2b8') * r.uniform(.88, 1.1), b=.006, vert=1) for i in range(15)]; g.enseigne(0, 2.30, 1.42, 0, 3.6, 9, ENS3, '#4a2f10', .06); g.lanterne(-2.0, 2.05, 1.3, 1.1); g.lanterne(2.0, 2.05, 1.3, 1.1); g.lueur(0, 2.0, 1.0, .9)
        [g.tour([(.035, 0), (.045, .10), (.04, .10)], CREPI, c, 8, (x, 1.09, 1.2 + z)) for x, z, c in ((-1.6, .1, '#ffd98a'), (-1.35, -.05, '#8fb8e0'), (.3, .1, '#ff9d8a'), (1.2, 0, BL), (1.45, .12, '#ffd98a'))]; g.panier(-.6, 1.09, 1.2, .6, False); g.tonneau(2.0, -.6, .9, .33, 0); g.tonneau(1.2, -.8, .9, .33, 0); [g.boite((-1.4, .8 + k * .5, -1.2), (1.6, .05, .3), BOIS, '#ffe0b0', b=.008) for k in range(3)]; [g.tour([(.05, 0), (.055, .18), (.02, .26), (.02, .32), (0, .32)], VERRE if 0 else METAL, ('#4a9a6a', '#d98a3a', '#7fb8d0')[i % 3], 7, (-2.0 + (i % 6) * .24, .83 + (i // 6) * .5, -1.2)) for i in range(18)]
        with g.a((0, 2.6, 0)): toit(5.4, 3.1, 1.25)
    for x, a, c in ((-17.5, .2, '#ff9d9d'), (17.0, -.25, '#9dc4e8')):
        with g.a((x, 0, Z + 5.6), ry(a)): [g.boite((0, .73, -.30 + i * .20), (2.7, .05, .19), BOIS, '#ffe0b0', b=.012, vert=0) for i in range(4)]; [g.tube([(q * 1.05, 0, e * .42), (q * 1.05, .72, -e * .22)], .045, BOIS, '#d8b184', 5) for q in (-1, 1) for e in (-1, 1)]; [g.banc_bois(0, 0, e * .82, 0, 2.5) for e in (-1, 1)]; g.boite((0, .762, 0), (1.5, .012, .70), TISSU, c, b=0); g.panier(.3, .77, 0, .5, False)
    g.ganivelle([(-26, 0, Z + 1.2), (-14.5, 0, Z + 1.2)]); g.ganivelle([(-5.2, 0, Z + 1.2), (5.2, 0, Z + 1.2)]); g.ganivelle([(14.5, 0, Z + 1.2), (26, 0, Z + 1.2)]); [mat(x, Z + 8.2, 7.2) for x in (-25.5, 0, 25.5)]; lampions((-25.5, 7.1, Z + 8.2), (0, 7.1, Z + 8.2), 1.1, 7); lampions((0, 7.1, Z + 8.2), (25.5, 7.1, Z + 8.2), 1.1, 7); g.sacs(-22.4, 0, Z + 3.8, .4, 6); g.brouette(21.8, 0, Z + 3.4, -2.2)
groupe(touche); deb('touche')
# ---------- la lumière large des projecteurs, sentie partout sur le pré
for x in (-18, 0, 18):
    for z in (-12, 12): g.lueur(x, 15, z, 6.)
# ---------- autour : cabanes, mulons bâchés, hameau, moulin, chapelle, salorge
for x, z, k, b in ((-60, -40, 3.6, 1), (58, -42, 4.0, 0), (66, -36, 3.0, 1), (-66, 38, 3.4, 0), (60, 40, 3.8, 1), (-54, 44, 2.6, 1), (78, 30, 3.0, 0), (-80, -30, 3.2, 0)): g.mulon(x, FOND - .05, z, k, b, 30)
g.cabane(-72, FOND, -45, .7); g.cabane(76, FOND, -46, -.5, '#c2415a', True); g.cabane(74, FOND, 44, -2.2, '#3f8a7a', True); g.cabane(-78, FOND, 47, 2.4); g.observatoire(-34, FOND, 62, np.pi)
yM = float(terre(104., -14.)); g.moulin(104, yM - .25, -14, -1.95); ax = -1.95; M = np.eye(4); M[:3, :3] = ry(ax); M[:3, 3] = (104 + np.sin(ax) * 3.15, yM - .25 + 8.86, -14 + np.cos(ax) * 3.15)
def ailes():
    with g.a(tuple(M[:3, 3]), ry(ax)): g.ailes()
groupe(ailes, M.T.ravel().tolist()); print('ailes', [round(float(q), 3) for q in M[:3, 3]], ax)
g.loin = 1; y_ = lambda x, z: float(terre(np.float64(x), np.float64(z)))
with g.a((-108, y_(-108, -6), -6), ry(P2)): g.chapelle(0, 0, 0)
g.salorge(-112, y_(-112, 20) - .1, 20, P2); g.salorge(24, y_(24, -96) - .1, -98, .08)
for i, (x, z) in enumerate(((112, 10), (120, -34), (108, 24), (126, -4), (-120, -28), (-106, -30), (-126, 8), (-30, -98), (-44, -106), (-8, -104), (52, -104), (66, -100), (-72, -96), (92, -92), (-92, -88))): g.chaumiere(x, y_(x, z) - .08, z, (-P2 if x > 100 else P2 if x < -100 else 0) + r.uniform(-.4, .4), r.uniform(7, 9), shut=('#2f6fa8', '#d9596a', '#3f8a7a')[i % 3], loin=True)
for i in range(74):
    a = r.uniform(-np.pi, 0) if i % 4 else r.choice([-1, 1]) * r.uniform(0, .3) + (0 if i % 8 else np.pi); R = r.uniform(108, 190); x, z = np.cos(a) * R * 1.1, np.sin(a) * R * .9; y = y_(x, z)
    if y < .2 or hyp(x - 104, z + 14) < 11 or hyp(x + 108, z + 6) < 11 or hyp(x + 112, z - 20) < 11 or hyp(x - 24, z + 98) < 11: continue
    g.p_tree((x, y - .3, z, r.uniform(1.8, 3.4)), None)
g.loin = 0; deb('alentours')
# ---------- salicornes, lavandes, graminées et roseaux au bord du pré
def pousse(x, z, y, k, t, v=.8): g.touffe((x, y + t * .74, z), t, (r.normal() * .2, 1, .4), k, v)
n = 0
while n < 2300:
    x, z = r.uniform(-76, 76), r.uniform(-52, 47); y = y_(x, z); ta = np.sin(x * .33 + 1) * np.sin(z * .41) + .5 * np.sin(x * .81 - z * .5)
    if y < -.40 or (abs(x) < X - .6 and abs(z) < Z - .4) or (y > -.04 and r.rand() < .72) or (abs(z) < 23 and X - 2 < abs(x) < 70) or (abs(x) < 29 and abs(z) > Z - 2 and y > -.1) or ta < -.35 and r.rand() < .7: continue
    u = r.rand(); k, t = (9, r.uniform(.18, .32)) if u < .46 else (10, r.uniform(.24, .38)) if u < .66 else (11, r.uniform(.24, .44)) if u < .92 else (14, r.uniform(.2, .3)); pousse(x, z, y - .03, k, t); n += 1
n = 0
while n < 640:
    a = r.rand() * 6.283; R = r.uniform(76, 92); x, z = np.cos(a) * R * 1.02, np.sin(a) * R * .72; c = np.sin(a * 7) + .6 * np.sin(a * 13 + 1)
    if c < .1 or y_(x, z) > 0: continue
    t = r.uniform(1.05, 1.6); g.touffe((x, FOND + t * .76, z), t, (r.normal() * .2, 1, .4), 8, 1.1); n += 1
for _ in range(520): a = r.uniform(-np.pi, .3); R = r.uniform(100, 135); x, z = np.cos(a) * R, np.sin(a) * R * .9; y = y_(x, z); t = r.uniform(.4, .7); y > .3 and pousse(x, z, y - .04, (6, 14, 11)[r.randint(3)], t)
deb('végétation')
F_ = g.fusion(); print('sommets', len(F_['v']), 'triangles', len(F_['t']), 'touffes', len(g.F), bilan(g, F_))
np.savez(sys.argv[2], **F_, F=np.array(g.F), LP=np.array(g.LP), GR=np.array(GR, float), foyers=np.array([[-50, 50, -34, 34, .8], [-30, 30, -44, -31, 1.], [46, 66, -24, 24, .9], [-66, -46, -24, 24, .9], [-30, 30, 30, 43, .9], [-300, 300, -300, -56, .35], [84, 300, -60, 60, .4], [-300, -84, -60, 60, .4]]), eau=-.36, ceau=np.array([.55, .58, .55, 1.]), ech=190., dalles=12., soleils=np.array([[np.sin(a) * np.cos(e), np.sin(e), np.cos(a) * np.cos(e)] for a, e in np.radians([(-34, 34), (-64, 15), (-20, 11)])]))
