"""Les terrains : criee (sur le quai), greve (la plage), legende (la finale de 1986), digues (le stade neuf).
node tools/decor/plan.mjs criee plan.json ; python lieu_stade.py plan.json scene.npz ; python cuit.py scene.npz criee"""
import sys, time, json; from jeu import *
from jeu import V as V
t0 = time.time(); D = json.load(open(sys.argv[1])); K = D['lieu']; g = Jeu({'criee': 21, 'greve': 22, 'legende': 23, 'digues': 24}[K]); r = g.r; GE = D['geos']; GR = []; I4 = np.eye(4).ravel().tolist(); EAU = -2.6
VERT, SABL = '#8fc46a', '#ecd6a4'
def deb(n): print(' ', n, sum(len(p['t']) for p in g.P), 'triangles', len(g.F), 'touffes', round(time.time() - t0, 1), 's', flush=True)
def pos(it): m = np.array(it['m'], float).reshape(4, 4).T; return m[:3, :3] @ V(*[float(q or 0) for q in it['a'][:3]]) + m[:3, 3] if it['f'] not in ('face', 'tube', 'bunting') else V(0, 0, 0)
def tout(f, ok=lambda p: True): return [i for G in GE if not G['mobile'] for i in G['items'] if i['f'] in f and ok(pos(i))]
def groupe(n, m, f): # élément à part : il bouge ou s'efface dans le jeu
    while len(GR) < n: GR.append(I4)
    GR[n - 1] = m; g.grp = n; f(); g.grp = 0
def plat(x0, x1, z0, z1, y, lay, c, pas=6.): g.quad((x0, y, z1), (x1, y, z1), (x1, y, z0), (x0, y, z0), lay, c, uv0=(x0 % 6.8, z0 % 6.8), nu=max(1, int((x1 - x0) / pas)), nv=max(1, int((z1 - z0) / pas)))
def pelouse(): g.quad((-46.4, 0, 30.4), (46.4, 0, 30.4), (46.4, 0, -30.4), (-46.4, 0, -30.4), TERRAIN, VERT, nu=16, nv=10)
def bordure(lay, c, e=.34, h=.09):
    for a, b, s_ in ((-46.4, 46.4, 0), (-30.4, 30.4, 1)):
        for q in (-1, 1):
            x = a
            while x < b - .02: l = min(1.55, b - x); g.boite((x + l / 2, h / 2 - .02, q * (30.4 + e / 2)) if not s_ else (q * (46.4 + e / 2), h / 2 - .02, x + l / 2), (l - .012, h, e) if not s_ else (e, h, l - .012), lay, hx(c) * r.uniform(.95, 1.06), b=.02); x += l
def panneaux(c): # châssis des panneaux peints (leur face est posée par le jeu)
    def un(x, z, a):
        with g.a((x, 0, z), ry(a)): g.boite((0, .55, -.05), (6.24, 1.02, .07), PEINT, c, b=.012, vert=0); [g.tube([(q, .5, -.08), (q, .02, -.55)], .03, METAL, '#5a6680', 5) for q in (-2.4, 0, 2.4)]
    [un(-42 + i * 6.45, -30.6, 0) for i in range(14)]; [un(s_ * 46.6, -22.6 + i * 6.45, -s_ * P2) for s_ in (-1, 1) for i in range(8) if i not in (3, 4)]
def marin(x, y, z, k): # phare lointain
    with g.a((x, y, z), np.eye(3) * k): g.tour([(3.6, 0), (3.4, 2.4), (3.0, 2.5)], GRANIT, BL, 16); [g.tour([(2.6 - i * .22, 2.5 + i * 3.2), (2.6 - (i + 1) * .22, 5.7 + i * 3.2)], CREPI, (BL, '#e8412c')[i % 2], 18) for i in range(6)]; g.tour([(1.3, 21.7), (1.9, 22.0), (1.9, 22.3), (1.0, 22.3)], METAL, NO, 14); g.tour([(.9, 22.3), (.9, 24.2)], VERRE, BL, 10); g.tour([(1.25, 24.2), (.6, 25.2), (.0, 25.8)], METAL, '#e8412c', 12)
def projecteur(x, z, h, c, n=4): # mât d'éclairage de quai
    a = np.arctan2(-x, -z)
    with g.a((x, 0, z), ry(a)):
        g.tour([(.26, 0), (.26, .3), (.15, .4), (.10, h - .4), (.0, h - .3)], METAL, c, 12); g.boite((0, h - .1, .1), (1.9, .10, .10), METAL, c, b=.02); g.boite((0, h - .9, .1), (1.9, .10, .10), METAL, c, b=.02)
        for i in range(n): q = V((i % 2 - .5) * 1.1, h - .1 - (i // 2) * .8, .32); R = rx(.45); g.boite(q, (.62, .52, .26), METAL, '#39435f', R, b=.03); g.quad(*[q + R @ V(u * .25, v * .20, .135) for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1))], LAMPE)
        g.lueur(0, h - 1.2, 1.6, 9.)
# ---------------------------------------------------------------- tribunes en bois du quai
def gradin(n, L, y0, dy, dz, allees, c=('#d8a878', '#cf9c6a')):
    """tribune de planches, face à +z, premier rang en z = 0"""
    for i in range(n):
        y = y0 + dy * i; z = -dz * i; m = int(round(L / 4.4)); l = L / m
        for k in range(m):
            for j in range(3): g.boite((-L / 2 + (k + .5) * l, y - .03, z - dz * (j + .5) / 3), (l - .012, .055, dz / 3 - .014), BOIS, hx('#ffe2bc') * r.uniform(.90, 1.10), b=0, vert=0, faces='xXYzZ')
        g.quad((-L / 2, y - dy if i else 0, z - .02), (L / 2, y - dy if i else 0, z - .02), (L / 2, y - .05, z - .02), (-L / 2, y - .05, z - .02), BOIS, c[i % 2], nu=m)
        for a in allees: g.boite((a, y - dy / 2 + .0, z + .17), (1.05, .06, .34), BOIS, '#ffe9c8', b=.01, vert=0); g.boite((a, y - dy / 4 - .16, z + .17), (.98, dy / 2, .30), BOIS, c[1], b=0); g.boite((a, y - .005, z - .03), (1.05, .03, .07), PEINT, '#ffc81f', b=.006, vert=0)
        for q in (-1, 1): g.boite((q * (L / 2 + .03), y / 2, z - dz / 2), (.05, y, dz - .02), BOIS, c[(i + 1) % 2], b=.008, vert=1); g.tube([(q * (L / 2 + .02), y, z - .1), (q * (L / 2 + .02), y + 1., z - .1)], .032, METAL, NO, 6)
    H = y0 + dy * (n - 1); Z = -dz * n
    for q in (-1, 1): g.tube([(q * (L / 2 + .02), y0 + 1., -.1), (q * (L / 2 + .02), H + 1., Z + dz - .1), (q * (L / 2 + .02), H + 1., Z)], .036, METAL, '#ffc81f', 7)
    m = int(L / 2.6)
    for k in range(m + 1): x = -L / 2 + L * k / m; g.boite((x, H / 2 + .6, Z - .06), (.12, H + 1.2, .12), BOIS, '#d09a70', b=.015, vert=1)
    for y in (H + .35, H + .75, H + 1.12): g.boite((0, y, Z + .02), (L, .16, .045), BOIS, '#ffe2bc', b=.01, vert=0)
    g.quad((L / 2, 0, Z - .02), (-L / 2, 0, Z - .02), (-L / 2, H, Z - .02), (L / 2, H, Z - .02), BOIS, c[0], nu=m)
def barriere(L, z, allees, bas=NO, haut='#ffc81f'):
    m = int(L / 2.1); l = L / m
    for k in range(m):
        x = -L / 2 + (k + .5) * l
        if any(abs(x - a) < .9 for a in allees): continue
        [g.boite((x + (j - 3.5) * l / 8, .50, z), (l / 8 - .018, .84, .035), PEINT, hx(bas) * r.uniform(.94, 1.10), b=.006, vert=1) for j in range(8)]; g.boite((x, .98, z), (l + .02, .09, .13), PEINT, haut, b=.018, vert=0); g.boite((x, .20, z - .04), (l, .08, .05), PEINT, bas, b=.008, vert=0); g.boite((x - l / 2, .52, z - .05), (.09, 1.04, .09), PEINT, bas, b=.012, vert=1)
def voilure(L, n, zA, zB, yA, yB, mats): # voile rayée tendue entre les mâts
    P = lambda x, t, d=0: (x, yA + (yB - yA) * t - .55 * np.sin(t * np.pi) - .16 * np.sin(np.pi * ((x + L / 2) / 7.5 % 1.)) ** 2 * (1 - t) - d, zA + (zB - zA) * t)
    for i in range(n):
        a, b = -L / 2 + L * i / n, -L / 2 + L * (i + 1) / n; c = (BL, '#ee4a34')[i % 2]; m = (a + b) / 2; T = np.linspace(0, 1, 7)
        for u, v in ((a, m), (m, b)):
            for k in range(6): g.quad(P(u, T[k]), P(v, T[k]), P(v, T[k + 1]), P(u, T[k + 1]), TISSU, c); g.quad(P(u, T[k + 1], .02), P(v, T[k + 1], .02), P(v, T[k], .02), P(u, T[k], .02), TISSU, hx(c) * .82)
        A, B_ = V(*P(a, 0)), V(*P(b, 0)); A, B_ = A + [0, 0, .015], B_ + [0, 0, .015]; w = [A, A - [0, .42, 0], (A * 3 + B_) / 4 - [0, .58, 0], (A + B_) / 2 - [0, .63, 0], (A + B_ * 3) / 4 - [0, .58, 0], B_ - [0, .42, 0], B_]; v = np.array(w); t = [(0, i_, i_ + 1) for i_ in range(1, 6)]; g.add(v, t, v[:, :2], TISSU, c); g.add(v - [0, 0, .02], [q[::-1] for q in t], v[:, :2], TISSU, hx(c) * .85); g.tube([q + V(0, 0, .01) for q in w[1:6]], .02, UNI, '#ffc81f', 3, bouts=False)
    for x in mats:
        for z, h in ((zA - .1, yA + .5), (zB + .3, yB + .5)): g.tour([(.17, 0), (.17, .12), (.12, .2), (.095, h), (.14, h + .02), (.10, h + .16), (0, h + .2)], BOIS, '#d8a070', 9, (x, 0, z)); [g.tour([(.135, y), (.135, y + .20)], CORDE, BL, 9, (x, 0, z)) for y in (.55, h - 1.)]
        g.corde((x, yA + .4, zA - .1), (x, yB + .4, zB + .3), .35, .022)
    for z, y in ((zA - .1, yA + .28), (zB + .3, yB + .28)): g.tube([(-L / 2, y, z), (L / 2, y, z)], .055, BOIS, '#d8a070', 6)
def criee():
    pelouse(); bordure(GRANIT, '#fff3e2'); panneaux('#1f3a6b')
    for a in ((-76, 76, -52.2, -30.74), (-76, 76, 30.74, 53.8), (-76, -46.74, -30.74, 30.74), (46.74, 76, -30.74, 30.74)): g.pave(*a, 0, pas=3.)
    M = [(-3.4, -2.55, '#6f8a62'), (-2.55, -2.1, '#cbc59e'), (-2.1, 0, BL)]
    for p, a, L in (((0, 0, -52.4), np.pi, 76), ((0, 0, 54), 0, 76), ((76, 0, .8), P2, 53.2), ((-76, 0, .8), -P2, 53.2)):
        with g.a(p, ry(a)): g.quai(-L, L, 0, 0, M)
    g.joue(tout(['bollard'])); deb('quai')
    with g.a((0, 0, -33.5)): gradin(6, 62, .35, .62, 1.05, (-20, 0, 20)); barriere(62, .75, (-20, 0, 20))
    with g.a((0, 0, 0)): voilure(63, 24, -32.4, -41.0, 6.9, 8.4, np.linspace(-30, 30, 9))
    g.enseigne(0, 6.95, -32.18, 0, 9., 6, ENSEIGNE, NO); [g.lueur(x, 6.0, -36.5, 4.) for x in (-24, -12, 0, 12, 24)]; deb('tribune')
    for s_, n in ((-1, 1), (1, 2)):
        def bout():
            with g.a((s_ * 49.7, 0, 0), ry(-s_ * P2)): gradin(7, 52, .5, .66, 1.05, (-9, 9)); barriere(52, .35, (-9, 9), *((NO, '#ffc81f') if s_ < 0 else ('#3f86c0', '#fff6ea'))); g.auvent(54, -8.3, .9, 7.5, 6.9, '#93a9c0', np.linspace(-26, 26, 7))
            g.joue(tout(['house', 'tree'], lambda p: abs(p[0] - s_ * 66) < 8 and abs(p[2]) < 38)); [g.lueur(s_ * 53, 7.5, z, 3.) for z in (-18, 0, 18)]
        groupe(n, I4, bout)
    deb('virages')
    g.joue(tout(['crate', 'pot', 'barrel', 'bench', 'bunting'])); [projecteur(s_ * 58, z, 13, '#fbf3e0') for s_ in (-1, 1) for z in (-31, 31)]
    # halle aux poissons, côté large
    with g.a((0, 0, 47), ry(np.pi)):
        W = 42; [g.boite((x, 1.7, z), (.62, 3.4, .62), GRANIT, BL, b=.04) for x in np.linspace(-W / 2 + .6, W / 2 - .6, 8) for z in (-3.6, 3.6)]; [g.boite((x, .12, z), (.86, .24, .86), GRANIT, '#fff3e2', b=.03) for x in np.linspace(-W / 2 + .6, W / 2 - .6, 8) for z in (-3.6, 3.6)]
        for z in (-3.6, 3.6): g.boite((0, 3.55, z), (W, .34, .36), BOIS, '#7f9fc8', b=.03, vert=0)
        for x in np.linspace(-W / 2 + .6, W / 2 - .6, 8): g.boite((x, 3.6, 0), (.2, .26, 7.2), BOIS, '#d8a882', b=.02, vert=2); g.tube([(x, 3.7, -3.4), (x, 6.0, 0), (x, 3.7, 3.4)], .09, BOIS, '#d8a882', 6); g.tube([(x, 3.7, 0), (x, 6.0, 0)], .08, BOIS, '#d8a882', 6)
        with g.a((-W / 2, 3.72, 4.0)): g.toit(W, 8.0, 0, 2.7, .30, .3, teinte=te('#3f8f96', ARDOISE))
        g.enseigne(0, 3.42, 3.84, 0, 9.5, 6, ENSEIGNE, NO)
        for x in np.linspace(-15, 15, 6):
            g.boite((x, .42, -.4), (3.2, .84, 1.3), CREPI, '#cfe3ec', b=.03); g.boite((x, .87, -.4), (3.36, .08, 1.46), GRANIT, '#eef2f4', b=.02); [g.caisse(x - 1 + k, .91, -.4, .1 * k, ('#2f8fc4', '#e8c79a', '#fbf7ea')[k], True, h=.24) for k in range(3)]; g.tube([(x, 3.5, .4), (x, 2.9, .4)], .012, METAL, NO, 4); g.tour([(.30, -.02), (.16, .12), (.05, .20), (0, .22)], METAL, '#e8412c', 12, (x, 2.72, .4)); g.tour([(0, -.07), (.09, .0), (.08, .06)], LAMPE, BL, 8, (x, 2.70, .4)); g.lueur(x, 2.4, .6, .9)
    for x in (-66, -48, -30, 30, 48, 66): g.reverbere(x, 0, 38.5, 0, NO, True, False)
    for x in (-38, -27, 27, 38): g.p_bench([x, 0, 40.5, np.pi, '#2f7fb0'], {}); g.buisson((x + 2.4, .35, 40.8), .55, 1 + int(x > 0), 18, 14); g.boite((x + 2.4, .2, 40.8), (1.2, .4, .8), BOIS, '#d8a070', b=.02)
    for s_ in (-1, 1): # arbres du quai, haies fleuries, garde-corps face à la baie
        [g.arbre(s_ * x, 0, z, k) for x, z, k in ((73.2, 50.6, 1.25), (57, 50.8, 1.05), (41, -46.5, 1.75), (50.5, -45, 2.1), (60, -47, 1.8), (57.5, -37.5, 1.5))]
        g.garde([(s_ * 24, 0, 53.2), (s_ * 75.2, 0, 53.2), (s_ * 75.2, 0, 33)], 1.12, '#f4f1e8', '#5b6f8c', 1.5); g.massif(s_ * 53, 34.6, s_ * 72, 34.6, 0, 80, .75); g.massif(s_ * 44.5, -41.5, s_ * 60, -41.5, 0, 80, .9, 10)
    [g.herbes(a, -30.9, b, -30.9, .03, 24, .2) for a, b in ((-46, -20), (20, 46))]; g.herbes(-46, 30.95, 46, 30.95, .03, 70, .2); deb('abords')
    # le port en face
    g.loin = 1; loin = lambda p: p[2] < -90
    with g.a((0, 0, -113)): g.quai(-165, 165, -3.4, 1.02, [(-3.4, -2.1, '#8a9a6c'), (-2.1, 1.02, BL)], cour=False, nu=30)
    for z, y0, y1, w in ((-113, 0, 1.02, 165), (-133.5, 1, 5, 126), (-148.5, 5, 10.5, 104), (-163.5, 10.5, 15.5, 86)):
        with g.a((-6 if y0 else 0, 0, z)): y0 and g.quad((-w, y0, 0), (w, y0, 0), (w, y1, 0), (-w, y1, 0), GRANIT, BL, nu=20)
        plat(-w - (6 if y0 else 0), w - (6 if y0 else 0), z - 21, z, y1, DALLE, '#f2e6d8', 12.)
    g.joue(tout(['house', 'tree', 'rock'], loin)); g.loin = 0
    with g.a((-6, 15.5, -170)):
        g.boite((0, 5, -6), (9, 10, 18), GRANIT, BL, b=0); g.p_gable([0, 10, -6, 9.6, 5, 18.6, '#4f5f80'], {'wall': '#d8d0c0'}); g.boite((0, 9.5, 6), (5, 19, 5), GRANIT, BL, b=.05); g.tour([(3.6, 19), (.3, 31), (0, 32)], ARDOISE, '#8fa0c8', 4, a0=np.pi / 4, lisse=False); [g.boite((q * 1.0, 15, 8.52), (.9, 2.6, .06), UNI, '#2a3150', b=0) for q in (-1, 1)]; g.tour([(1.15, 0), (1.15, .1), (0, .1)], UNI, '#fffaf0', 20, (0, 0, 0)) if False else None
    H1, H2 = '#b9cf95', '#a9c49c'; g.loin = 1
    for x, y, z, P, sx, n, sd, t, nb, ta, to, i0 in ((-20, 0, -200, [(74, 0), (62, 13), (44, 24), (20, 31), (0, 33)], 1.9, 48, 1., H1, 560, 4.4, 9, 2.6), (-160, -3, -186, [(80, 0), (55, 16), (20, 24), (0, 25)], 1.3, 34, 2.3, H2, 300, 4.8, 8, .3), (96, -3, -214, [(76, 0), (48, 15), (18, 22), (0, 23)], 1.4, 34, 3.1, H2, 260, 4.8, 7, 1.)
        # la baie, au large du terrain : caps boisés de part et d'autre, villages au ras de l'eau
        , (410, -4, 318, [(135, 0), (105, 12), (70, 28), (30, 40), (0, 44)], 1.3, 44, 4.2, H2, 560, 8.4, 26, .5), (425, -4, 78, [(150, 0), (116, 22), (70, 44), (28, 60), (0, 64)], 1.15, 40, 5.1, H1, 480, 8.0, 18, .5), (262, -4, 172, [(62, 0), (47, 6), (28, 13), (0, 17)], 1.25, 34, 9.4, H2, 260, 4.6, 16, .5), (150, -4, 430, [(150, 0), (112, 12), (66, 26), (0, 36)], 1.7, 38, 6.4, H2, 420, 8.0, 18, .5), (-400, -4, 300, [(140, 0), (108, 14), (70, 30), (30, 41), (0, 44)], 1.3, 44, 7.7, H2, 520, 8.2, 22, .5), (-415, -4, 60, [(140, 0), (106, 22), (64, 42), (0, 56)], 1.2, 38, 8.3, H1, 400, 8.0, 12, .5)):
        g.colline(x, y, z, P, sx, n, sd, t=t); g.boise(x, y, z, P, sx, sd, nb, ta, .16, (0, 0), to, i0)
    for x, z, k, a, c in ((92, 128, 1.5, .5, '#e8412c'), (128, 84, 1.1, -.4, '#1f3a6b'), (-70, 140, 1.3, 2.6, '#ffc81f'), (150, 150, 1.2, 1.1, '#fffaf0'), (-120, 100, 1.2, .3, '#e8412c')): g.voile_au_large(x, -2.5, z, k, a, c)
    with g.a((132, -2.6, 112), ry(-.7)): # le môle et son phare, au milieu de la baie
        g.boite((0, .7, 0), (52, 2.6, 4.4), GRANIT, '#b9b3b4', b=0); g.boite((0, 2.5, 1.9), (52, 1.1, .6), GRANIT, BL, b=0); g.boite((-24, 1.0, 0), (9, 3.4, 9), GRANIT, '#c9c2c0', b=0)
    q_ = ry(-.7) @ np.array([-24., 0, 0]); marin(132 + q_[0], .1, 112 + q_[2], .62)
    g.loin = 0
    marin(132, 0, -103, .95); deb('ville')
    for i, G in enumerate([G for G in GE if G['mobile']]): o = G['items'][0]; groupe(3 + i, G['m'], lambda: [setattr(g, 'loin', 0), [g.joue([q]) for G_ in ((0,),) for q in [o]]] if False else g_bateau(G['m'], o))
    deb('bateaux')
def g_bateau(m, it):
    with g.rep(m): g.joue([it])
# ---------------------------------------------------------------- la grève
ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
def dune(x, z):
    x, z = np.asarray(x, float), np.asarray(z, float); b = np.maximum(ss(50, 64, np.abs(x)), np.maximum(ss(32, 44, z), ss(-31, -40, z))); on = .30 * np.sin(x * .13 + 1) * np.sin(z * .17) + .14 * np.sin(x * .31 + z * .23)
    return (b * on * (z > -36) + 2.0 * ss(36, 50, z) + .7 * ss(36, 46, z) * np.sin(x * .16 + 2) ** 2 * (1 - ss(50, 58, z)) - 1.9 * ss(-33, -62, z) - 2.6 * ss(-62, -100, z)) * (1 - 0) - .4 * ss(90, 160, np.abs(x)) * (z < 30)
def greve():
    xs = np.r_[np.linspace(-215, -56, 34), np.linspace(-52, 52, 40), np.linspace(56, 215, 34)]; zs = np.r_[np.linspace(-120, -64, 9), np.linspace(-60, -33, 14), np.linspace(-31, 31, 20), np.linspace(33, 61.4, 16)]; X, Z = np.meshgrid(xs, zs); v = np.stack([X, dune(X, Z), Z], 2).reshape(-1, 3); q = np.arange(len(v)).reshape(len(zs), len(xs)); A, B, C, E = q[:-1, :-1].ravel(), q[:-1, 1:].ravel(), q[1:, 1:].ravel(), q[1:, :-1].ravel(); g.add(v, np.r_[np.c_[A, E, C], np.c_[A, C, B]], v[:, [0, 2]] * 0, TERRAIN, SABL, doux=True); deb('sable')
    Y = lambda x, z: float(dune(x, z))
    # front de mer : mur, promenade, maisons
    with g.a((0, 0, 60), ry(np.pi)): g.quai(-120, 120, .6, 3.4, [(.6, 3.4, BL)])
    g.pave(-120, 120, 60.6, 76, 3.4, pas=4.)
    for x in np.arange(-105, 106, 15.): g.reverbere(x, 3.4, 61.6, 0, NO, abs(x) < 50, abs(x) > 80)
    for x0, x1 in ((-118, -8), (8, 118)): g.garde([(x0, 3.4, 60.7), (x1, 3.4, 60.7)], 1., '#fbf3e0', NO, 2.2)
    for i in range(9): g.boite((0, .55 + i * .34, 53.6 + i * .72), (6., .36, .80), GRANIT, hx('#fff3e2') * r.uniform(.96, 1.04), b=.03)
    for q in (-1, 1): g.tube([(q * 2.9, 1.5, 53.5), (q * 2.9, 4.4, 59.9)], .035, METAL, '#fbf3e0', 6); [g.tube([(q * 2.9, .6 + k * 1.02, 53.6 + k * 2.1), (q * 2.9, 1.55 + k * 1.0, 53.6 + k * 2.1)], .028, METAL, NO, 6) for k in range(4)]
    M_ = ['#fff3dc', '#f3b7a2', '#ffd98a', '#cfe3ea', '#fbf3e0', '#d9e6b8', '#f6cfa8', '#e8d4ee']; T_ = ['#4f5f80', '#5a6a86', '#48587a', '#566488']; F_ = ['#2f7fb0', '#e8412c', '#2f8f86', '#27406f', '#d95f8c', '#f0b62a']; x = -116; k = 0
    g.ens = {}
    while x < 114:
        w = r.uniform(5.2, 7.2); cx = x + w / 2; pr = abs(cx) < 21; g.loin = 0 if pr else 1; shop = (F_[(k * 5 + 1) % 6], '#fff6e4') if pr and k % 2 else None
        if shop: g.ens[(round(cx), 80)] = (1, 5, 2)[(k // 2) % 3]
        if abs(cx) < 21 or r.rand() < .93: g.p_house([cx, 3.4, 80, np.pi], {'w': w, 'd': 7, 'floors': 2 + int(r.rand() < .4), 'wall': M_[(k * 5 + 2) % 8], 'roof': T_[k % 4], 'shut': F_[(k * 7 + 3) % 6], 'shop': shop, 'dormer': k % 3 == 0, 'gable': k % 3 == 1, 'flowers': k % 2})
        x += w + (.15 if r.rand() < .8 else 2.4); k += 1
    g.loin = 1; [g.p_house([-100 + i * 9.4 + r.rand() * 2, 7 + 3 * (i % 2), 99 + 9 * (i % 2), np.pi], {'w': 7, 'd': 7, 'floors': 2, 'wall': M_[(i * 3) % 8], 'roof': T_[i % 4], 'shut': F_[i % 6]}) for i in range(22)]; g.loin = 0; g.colline(0, 0, 128, [(56, 0), (46, 9), (30, 17), (12, 22), (0, 23)], 3.2, 46, 1.4, t='#dff0c8'); deb('front de mer')
    for i, (c, c2) in enumerate((('#fff6ea', '#e8412c'), ('#2f7fb0', '#fff6ea'), ('#fff6ea', '#f0b62a'), ('#2f8f86', '#fff6ea'), ('#fff6ea', '#d95f8c'), ('#f0b62a', '#fff6ea'), ('#fff6ea', '#2f7fb0'), ('#e8412c', '#fff6ea'))): x = -40 + i * 2.7 + (22 if i > 3 else 0) + (19 if i > 3 else 0); g.cabine(x, Y(x, 43.4) + .15, 43.4, np.pi + r.normal() * .06, c, c2)
    for x0, x1 in ((-50, -30), (-14, -6), (6, 20), (31, 50)): # ganivelles
        n = int((x1 - x0) / .17)
        for i in range(n): x = x0 + i * .17; y = Y(x, 37.5 + .5 * np.sin(x * .2)); h = 1.0 + r.normal() * .05; g.boite((x, y + h / 2, 37.5 + .5 * np.sin(x * .2)), (.055, h, .022), BOIS, hx('#f2dfc4') * r.uniform(.85, 1.1), rz(r.normal() * .04), b=0, vert=1)
        for h in (.3, .8): g.tube([(x, Y(x, 37.5) + h, 37.52 + .5 * np.sin(x * .2)) for x in np.linspace(x0, x1, 14)], .012, METAL, '#8f9ab0', 3)
        [g.tour([(.06, 0), (.05, 1.35), (0, 1.4)], BOIS, '#d8b48a', 6, (x, Y(x, 37.5) - .1, 37.6 + .5 * np.sin(x * .2))) for x in np.linspace(x0, x1, int((x1 - x0) / 2.6) + 1)]
    for _ in range(900): x, z = r.uniform(-110, 110), r.uniform(39, 59); y = Y(x, z); (np.sin(x * .3) * np.sin(z * .5 + x * .1) > -.1 and not (abs(x) < 4)) and g.touffe((x, y + .16, z), r.uniform(.24, .42), (0, 1, .3), 6, 1.)
    for it in tout(['rock']): p = pos(it); k = it['a'][3]; abs(p[0]) < 130 and p[2] > -80 and g.rocher((p[0], Y(p[0], p[2]) + k * .12, p[2]), k * .95, (1, .7, 1), 2 if k < 1.4 else 3)
    for _ in range(16): x = r.choice([-1, 1]) * r.uniform(56, 100); z = r.uniform(-40, 34); g.rocher((x, Y(x, z) + .5, z), r.uniform(1.6, 3.6), (1.1, .8, 1), 3)
    for x, z in [(r.uniform(-60, 60), r.uniform(-58, -47)) for _ in range(34)]: h = r.uniform(1.2, 2.2); g.tour([(.10, -2.4), (.085, h), (0, h + .04)], BOIS, '#a98468', 7, (x, -.25, z)); g.tour([(.12, -.6), (.12, .25)], VASE, '#7a8a58', 7, (x, -.25, z))
    for it in tout(['boat']): p = pos(it); a = long_(it['a']); g.p_boat([p[0], Y(p[0], p[2]) + .1, p[2], a[3]], a[-1])
    [g.herbes(x - .8, z, x + .8, z + .3, Y(x, z), 10, .5, (.10, .2)) for x, z in [(r.uniform(-60, 60), -35.5 + 1.2 * np.sin(i)) for i in range(60)]] if False else None
    for zl, n in ((-35.5, 120), (-39.5, 90)): # laisse de mer
        for _ in range(n): x = r.uniform(-90, 90); z = zl + 1.1 * np.sin(x * .13 + zl) + r.normal() * .35; g.touffe((x, Y(x, z) + .03, z), r.uniform(.12, .28), (0, 1, .3), 7, .15)
    for _ in range(120): x, z = r.uniform(-60, 60), r.choice([-1, 1]) * r.uniform(28.6, 40) - 3; e = r.uniform(.03, .075); g.rocher((x, Y(x, z) + e * .2, z), e * 1.6, (1.2, .5, 1), 1, t=('#cfd3e0', '#e6dcd0', '#fff3e6')[r.randint(3)])
    for x, z, c in ((-47, 14, '#e8412c'), (-49.5, 6, '#ffc527'), (48, 18, '#2f8fc4'), (50, -8, '#e8412c')): # parasols et serviettes
        g.tube([(x, 0, z), (x + .12, 2.3, z + .05)], .03, BOIS, '#fff1dc', 6); n = 10
        for i in range(n): a, b = i * 2 * np.pi / n, (i + 1) * 2 * np.pi / n; o = V(x + .12, 2.45, z + .05); p, q_ = o + [np.sin(a) * 1.4, -.52, np.cos(a) * 1.4], o + [np.sin(b) * 1.4, -.52, np.cos(b) * 1.4]; m = (p + q_) / 2 - [0, .12, 0]; cc = (c, BL)[i % 2]; vv = np.array([o, p, m, q_]); g.add(vv, [(0, 1, 2), (0, 2, 3)], vv[:, [0, 2]], TISSU, cc); g.add(vv - [0, .02, 0], [(2, 1, 0), (3, 2, 0)], vv[:, [0, 2]], TISSU, hx(cc) * .8)
        for q in (-1, 1): g.boite((x + q * 1.0, .03, z + .9), (.8, .03, 1.8), TISSU, (c, '#fff6ea')[q > 0], ry(q * .12), b=0); g.boite((x + q * 1.0, .035, z + .3), (.8, .032, .12), TISSU, ('#fff6ea', c)[q > 0], ry(q * .12), b=0)
    for x, z in ((-46, 24), (45, 25)): [g.caisse(x + i * .8, 0, z, .2 * i, '#e8c79a', i == 1, h=.4) for i in range(3)]; g.caisse(x + .4, .41, z, .5, '#2f8fc4', False, h=.4); g.filets(x + 2.8, z + .4, 1.0, .5); g.tonneau(x - .9, z + .3)
    g.guirlande((-46, 4.2, 33), (-15, 4.2, 33), .8, 26); g.guirlande((15, 4.2, 33), (46, 4.2, 33), .8, 26); [g.tour([(.08, -.3), (.06, 4.4), (0, 4.5)], BOIS, '#e8c79a', 8, (x, 0, 33)) for x in (-46, -30.5, -15, 15, 30.5, 46)]
    marin(90, 1, -112, 1.0); g.loin = 1; [g.rocher((80 + r.rand() * 26, -.4, -102 - r.rand() * 20), r.uniform(4, 8), (1, .7, 1), 3) for _ in range(12)]; g.loin = 0; g.colline(-190, -4, -90, [(70, 0), (52, 12), (24, 19), (0, 20)], 1.5, 34, 4., t='#cfe6cc'); g.colline(230, -4, -40, [(80, 0), (58, 15), (26, 22), (0, 23)], 1.2, 34, 5., t='#cfe6cc'); deb('plage')
    for n, W, L in ((1, 27, 42), (2, 15, 24)): # ligne de bouées selon la taille du terrain
        def ligne():
            z = -W - 2.5; m = 26 if W > 20 else 15; P = [(-L + i * 2 * L / (m - 1), 0, z) for i in range(m)]; [g.bouee(p[0], .22, p[2], .22, ('#e8412c', '#f0b62a', '#2f7fb0')[i % 3]) for i, p in enumerate(P)]; [g.corde((a[0] + .1, .12, a[2]), (b[0] - .1, .12, b[2]), .04, .016, n=5) for a, b in zip(P[:-1], P[1:])]
            if W < 20:
                g.p_bench([-6, 0, W + 3.4, np.pi, '#2f7fb0'], {}); g.p_bench([6, 0, W + 3.4, np.pi, '#e8412c'], {}); [g.tour([(.17, 0), (.17, .03), (.12, .03), (.03, .42), (0, .43)], UNI, '#ff7a2b', 12, (x, 0, z_)) for x in (-L - 1.6, L + 1.6) for z_ in (-W, W)]; [g.caisse(q * 10, 0, W + 3.6, q * .3, '#e8c79a', False, h=.4) for q in (-1, 1)]; g.p_boat([32, .1, 13, .7], {'L': 6, 'col': '#ffc527', 'rx': .1}); g.p_boat([-33, .1, -12, 2.4], {'L': 6, 'col': '#2f8f86', 'rx': -.12}); g.filets(-29, 12, 1.1, .5); [g.tonneau(29 + i * .8, -13 + (i % 2) * .5) for i in range(3)]; [g.tube([(q * 27.5, 0, z_), (q * 27.5, 2.4, z_)], .05, BOIS, '#e8c79a', 7) for q in (-1, 1) for z_ in (-10, 0, 10)]; [g.guirlande((q * 27.5, 2.35, a), (q * 27.5, 2.35, a + 10), .35, 9) for q in (-1, 1) for a in (-10, 0)]
        groupe(n, I4, ligne)
    deb('bouées')
# ---------------------------------------------------------------- les grands stades
def grand():
    dig = K == 'digues'; C = dict(a='#eef1f5', b='#dfe5ec', r='#ff6a3a', s='#27324a', toit='#f4f7fa', ch='#ffffff', S=('#ff6a3a', '#ffffff', '#27324a')) if dig else dict(a='#c9cbdc', b='#b9bcd2', r='#c6262e', s='#1d2d55', toit='#7f8cb8', ch='#3f4f86', S=('#c6262e', '#f2e6d0', '#27407c'))
    pelouse(); bordure(BETON, '#ffffff'); panneaux(C['s']); SOL = '#d8dfe8' if dig else '#a9afc6'
    for a in ((-98, 98, -80, -30.74), (-98, 98, 30.74, 80), (-98, -46.74, -30.74, 30.74), (46.74, 98, -30.74, 30.74)): plat(*a, 0, BETON, SOL, 5.)
    RY = lambda i: 1.2 + i * .72 + (1.8 if i > 6 else 0); RZ = lambda i: -1.2 - i * 1.05 - (.8 if i > 6 else 0)
    def tribune(L, gd):
        al = [a for a in np.arange(-200, 200, 17.) if abs(a) < L / 2 - 1]; m = int(round(L / 5.5)); l = L / m
        g.boite((0, .75, 0), (L, 1.5, .30), BETON, C['a'], b=.03); g.boite((0, .80, .17), (L, .92, .05), PEINT, C['r'], b=.012, vert=0); g.boite((0, 1.53, .02), (L, .09, .42), PEINT, C['s'], b=.02, vert=0); g.tube([(-L / 2, 1.95, 0), (L / 2, 1.95, 0)], .03, METAL, '#e9edf4', 6); [g.tube([(-L / 2 + L * k / (m * 2), 1.55, 0), (-L / 2 + L * k / (m * 2), 1.95, 0)], .022, METAL, '#e9edf4', 5) for k in range(m * 2 + 1)]
        plat(-L / 2, L / 2, -.7, -.15, 1.2 - .72 + .5, BETON, C['b'], 8.)
        for i in range(13):
            y, z = RY(i), RZ(i); y_ = RY(i - 1) if i else 0; c = (C['a'], C['b'])[i % 2]; zf = z + .525
            g.quad((-L / 2, y, zf), (L / 2, y, zf), (L / 2, y, zf - 1.05), (-L / 2, y, zf - 1.05), BETON, c, nu=m)
            if i == 7: # coursive : mur, portes, bandeau lumineux
                g.quad((-L / 2, RY(6), zf + .8), (L / 2, RY(6), zf + .8), (L / 2, RY(6), zf), (-L / 2, RY(6), zf), BETON, C['b'], nu=m); g.quad((-L / 2, RY(6), zf), (L / 2, RY(6), zf), (L / 2, y, zf), (-L / 2, y, zf), BETON, C['s'] if not dig else '#8f9cb4', nu=m); g.boite((0, y + .02, zf + .04), (L, .22, .12), PEINT, C['r'], b=.02, vert=0)
                for a in al: g.boite((a, RY(6) + 1.05, zf + .02), (1.7, 2.1, .06), UNI, '#141a30', b=0); [g.boite((a + q * .92, RY(6) + 1.08, zf + .06), (.14, 2.16, .16), PEINT, '#fff6ea', b=.02, vert=1) for q in (-1, 1)]; g.boite((a, RY(6) + 2.2, zf + .06), (1.98, .14, .16), PEINT, '#ffc81f', b=.02, vert=0); g.quad((a - .6, RY(6) + 1.98, zf + .12), (a + .6, RY(6) + 1.98, zf + .12), (a + .6, RY(6) + 2.10, zf + .12), (a - .6, RY(6) + 2.10, zf + .12), LAMPE); g.lueur(a, RY(6) + 1.8, zf + .5, .5)
            else: g.quad((-L / 2, y_, zf), (L / 2, y_, zf), (L / 2, y, zf), (-L / 2, y, zf), BETON, hx(c) * .92, nu=m)
            n = int(L / 2.15)
            for k in range(n): # bancs colorés, par blocs
                x = -L / 2 + (k + .5) * L / n
                if min(abs(x - a) for a in al) < 1.5: continue
                bl = int((x + 200) // 17); cc = C['S'][(bl + (i > 6)) % 3] if (bl + i // 3) % 4 else C['S'][1]; g.boite((x, y + .36, z - .22), (L / n - .06, .07, .40), PEINT, hx(cc) * r.uniform(.94, 1.05), b=0, vert=0, faces='xXYZ'); g.boite((x, y + .55, z - .44), (L / n - .06, .34, .05), PEINT, hx(cc) * r.uniform(.92, 1.02), b=0, vert=0, faces='xXYZ')
            for a in al: g.boite((a, y - .36 * .5, zf + .17), (1.25, .36, .34), BETON, '#ffffff', b=.015) if i not in (0, 7) else None; g.boite((a, y + .008, zf - .05), (1.25, .02, .09), PEINT, '#ffc81f', b=0, faces='YZxX')
            for q in (-1, 1): g.boite((q * (L / 2 + .06), y / 2 + .3, z), (.14, y + .6, 1.05), BETON, c, b=0, faces='xXYzZ')
        Z = -16.6; g.quad((L / 2, 0, Z - .3), (-L / 2, 0, Z - .3), (-L / 2, 13.4, Z - .3), (L / 2, 13.4, Z - .3), BETON, C['a'], nu=m, nv=2); g.quad((-L / 2, RY(12), Z), (L / 2, RY(12), Z), (L / 2, 13.4, Z), (-L / 2, 13.4, Z), BETON, C['a'], nu=m); g.boite((0, 13.45, Z - .15), (L, .16, .5), PEINT, C['r'], b=.02, vert=0)
        # toiture : pannes, fermes, bandeau, lumières
        yf, yb, zf, zb = 15.6, 19., 2.2, -17.4; Yt = lambda z: yf + (yb - yf) * (zf - z) / (zf - zb); n = int(L / 3.3); X = np.linspace(-L / 2 - .4, L / 2 + .4, n + 1)
        for a, b in zip(X[:-1], X[1:]): g.quad((a, yf + .16, zf), (b, yf + .16, zf), (b, yb + .16, zb), (a, yb + .16, zb), METAL, C['toit'], nv=3); g.quad((a, yb, zb), (b, yb, zb), (b, yf, zf), (a, yf, zf), METAL if dig else BOIS, C['ch'] if dig else '#b8a8b8', nv=4)
        for x in X[1:-1]: g.boite((x, (yf + yb) / 2 + .20, (zf + zb) / 2), (.10, .09, np.hypot(zf - zb, yb - yf)), METAL, hx(C['toit']) * .92, rx(np.arctan2(yb - yf, zf - zb)), b=0, faces='xXY')
        g.boite((0, yf - .12, zf + .02), (L + .9, 1.0, .24), PEINT, C['r'], b=.04, vert=0); g.boite((0, yf - .12, zf + .16), (L + .9, .16, .05), PEINT, '#fff6ea', b=0, vert=0); g.boite((0, yf - .66, zf - .05), (L + .8, .10, .34), METAL, C['s'], b=.02)
        k = int(round(L / 6.5))
        for j in range(k + 1):
            x = -L / 2 + L * j / k; F = [(x, Yt(z) - .05, z) for z in np.linspace(zf - .3, zb + .5, 7)]; B = [(x, Yt(z) - .35 - 1.25 * np.sin(np.pi * np.clip((zf - z) / (zf - zb), 0, 1)) ** .7, z) for z in np.linspace(zf - .3, zb + .5, 7)]; g.tube(F, .07, METAL, C['ch'], 6); g.tube(B, .085, METAL, C['ch'], 7); [g.tube([F[q], B[q + 1] if q % 2 == 0 else B[q]], .04, METAL, C['ch'], 5) for q in range(6)]; [g.tube([F[q], B[q]], .04, METAL, C['ch'], 5) for q in range(1, 6)]
            if j < k: xm = x + L / k / 2; [(g.boite((xm, Yt(z) - .16, z), (1.5, .12, .28), METAL, '#eef1f5', b=.01), g.quad((xm - .68, Yt(z) - .23, z - .10), (xm + .68, Yt(z) - .23, z - .10), (xm + .68, Yt(z) - .23, z + .10), (xm - .68, Yt(z) - .23, z + .10), LAMPE)) for z in (-1.5, -9.)]; j % 2 == 0 and (g.lueur(xm, 14.2, -2.5, 5.), g.lueur(xm, 15.5, -10., 3.5))
        for j in range(int(round(L / 13)) + 1): # mâts et haubans
            x = -L / 2 + j * L / round(L / 13); g.tour([(.52, 0), (.52, .5), (.40, .6), (.30, 27.4), (.36, 27.5), (.30, 27.9), (0, 28.1)], METAL, C['s'] if not dig else '#ffffff', 12, (x, 0, -17.3)); [g.tube([(x, 27., -17.1), (x, Yt(z) + .3, z)], .035, METAL, '#dfe5f0', 4) for z in (1.6, -7.)]; g.tube([(x, 27., -17.5), (x, 0, -27)], .035, METAL, '#dfe5f0', 4)
            g.tour([(.62, 0), (.62, .14), (0, .16)], PEINT, C['r'], 12, (x, 24.5, -17.3)); g.boite((x, 15.6 + 1.3, -17.0), (.5, .9, 1.4), METAL, C['r'], b=.04)
        if gd and not dig: [g.guirlande((-L / 2 + j * L / 7, 26.6, -17.1), (-L / 2 + (j + 1) * L / 7, 26.6, -17.1), 1.6, 12) for j in range(7)]
        if gd: w = 15; g.enseigne(0, yf + .62, zf + .10, 0, w, 0 if dig else 4, ENS2, C['s'], .16)
    with g.a((0, 0, -32)): tribune(88, 1)
    deb('tribune nord')
    with g.a((0, 0, 34), ry(np.pi)): tribune(88, 0)
    for s_, n in ((-1, 1), (1, 2)):
        def bout():
            with g.a((s_ * 50, 0, 0), ry(-s_ * P2)): tribune(58, 0)
        groupe(n, I4, bout)
    deb('virages')
    for x in (-1, 1): # pylônes d'éclairage en treillis
        for z in (-1, 1):
            with g.a((x * 62, 0, z * 46), ry(np.arctan2(-x, -z))):
                h = 33.; e = lambda y: 1.25 - .75 * y / h; c = '#ffffff' if dig else '#8f9cc4'; [g.tube([(q * e(0), 0, w * e(0)), (q * e(h), h, w * e(h))], .11, METAL, c, 6) for q in (-1, 1) for w in (-1, 1)]; N = 11
                for j in range(N): y, y2 = h * j / N, h * (j + 1) / N; a, b = e(y), e(y2); [g.tube([(p[0] * a, y, p[1] * a), (q[0] * b, y2, q[1] * b)], .045, METAL, c, 4) for p, q in (((-1, -1), (1, -1)), ((1, -1), (1, 1)), ((1, 1), (-1, 1)), ((-1, 1), (-1, -1)))]; [g.tube([(p[0] * b, y2, p[1] * b), (q[0] * b, y2, q[1] * b)], .04, METAL, c, 4) for p, q in (((-1, -1), (1, -1)), ((1, -1), (1, 1)), ((1, 1), (-1, 1)), ((-1, 1), (-1, -1)))]
                for k in range(3): g.boite((0, .35, 0), (3.4, .7, 3.4), BETON, SOL, b=.05) if k == 0 else None
                R = rx(.25)
                with g.a((0, 36.2, .6), R):
                    g.boite((0, 0, -.12), (9.2, 5.6, .22), METAL, '#39435f', b=.05); [g.tube([(-4.4, y, .02), (4.4, y, .02)], .05, METAL, c, 5) for y in (-2.5, 2.5)]
                    for i in range(24): q = V((i % 6 - 2.5) * 1.42, (i // 6 - 1.5) * 1.28, 0); g.tour([(.58, .28), (.40, .02), (0, .02)][::-1], METAL, '#e9edf4', 12, q) if False else None
                    for i in range(24):
                        with g.a(((i % 6 - 2.5) * 1.42, (i // 6 - 1.5) * 1.28, 0), rx(P2)): g.tour([(.0, 0), (.40, .0), (.58, .26), (.62, .26)], METAL, '#e9edf4', 12); g.tour([(0, .16), (.46, .15)][::-1], LAMPE, BL, 10)
                g.boite((0, 33.1, 0), (3., .12, 2.4), METAL, c, b=.02)
    for x, z in ((-26, -16), (0, -16), (26, -16), (-26, 16), (0, 16), (26, 16)): g.lueur(x, 27, z, 46.)
    for q in (-1, 1): # bancs des remplaçants, tunnel
        with g.a((q * 11, 0, 32.1), ry(np.pi)):
            W = 7.2; [g.tube([(x, 0, .55), (x, 1.5, .62), (x, 2.05, .2), (x, 2.05, -.75), (x, 0, -.8)], .045, METAL, C['s'], 6) for x in np.linspace(-W / 2, W / 2, 5)]; P_ = [(1.5, .62), (2.05, .2), (2.05, -.75), (.1, -.8)]; [(g.quad((-W / 2, a[0], a[1]), (W / 2, a[0], a[1]), (W / 2, b[0], b[1]), (-W / 2, b[0], b[1]), PEINT if k else METAL, (C['r'], C['r'], C['s'])[k], nu=3), g.quad((-W / 2, b[0] - .02, b[1] + .02), (W / 2, b[0] - .02, b[1] + .02), (W / 2, a[0] - .02, a[1] + .02), (-W / 2, a[0] - .02, a[1] + .02), PEINT, '#dfe5ec', nu=3)) for k, (a, b) in enumerate(zip(P_[:-1], P_[1:]))]
            for k in range(9): g.boite((-W / 2 + .5 + k * .78, .46, -.25), (.62, .10, .5), PEINT, C['s'], b=.03); g.boite((-W / 2 + .5 + k * .78, .80, -.52), (.62, .62, .09), PEINT, C['s'], b=.03)
    with g.a((0, 0, 32.6), ry(np.pi)): n = 7; [g.tube([(np.sin(t) * 1.7 * 1, max(0, np.cos(t)) * 2.5 if abs(t) < P2 else 0, z) for t in np.linspace(-P2, P2, 11)], .05, METAL, C['s'], 5) for z in np.linspace(1.4, -1.4, 4)]; T_ = np.linspace(-P2, P2, 11); [(g.quad(*(p := [(np.sin(a) * 1.7, np.cos(a) * 2.5, 1.4), (np.sin(a) * 1.7, np.cos(a) * 2.5, -1.4), (np.sin(b) * 1.7, np.cos(b) * 2.5, -1.4), (np.sin(b) * 1.7, np.cos(b) * 2.5, 1.4)])[::-1], TISSU, (C['r'], '#fff6ea')[i % 2]), g.quad(*p, TISSU, '#8f96aa')) for i, (a, b) in enumerate(zip(T_[:-1], T_[1:]))]; g.boite((0, 1.2, -1.3), (3., 2.5, .05), UNI, '#10142a', b=0)
    for q in (-1, 1): # tableaux d'affichage dans les angles
        with g.a((q * 53, 0, -39.5), ry(-q * .72)):
            [g.tour([(.28, 0), (.24, 9.2)], METAL, C['s'], 10, (x, 0, -.3)) for x in (-3.4, 3.4)]; g.boite((0, 10.2, 0), (10.4, 5.0, .5), METAL, '#1b2440', b=.06); g.boite((0, 12.9, .05), (10.8, .5, .7), PEINT, C['r'], b=.05, vert=0); g.boite((0, 7.6, .05), (10.8, .3, .7), PEINT, C['r'], b=.05, vert=0); g.enseigne(0, 11.1, .30, 0, 8.6, 0 if dig else 4, ENS2, '#1b2440', .06, False)
            for i in range(22): g.tour([(.10, 0), (.07, .08), (0, .1)], LAMPE, BL, 6, (-5. + i * 10. / 21, 7.6, .42)) if False else g.boite((-5. + i * 10. / 21, 7.6, .43), (.14, .14, .08), LAMPE, BL, b=0)
            for u, t_ in ((-2.6, 0), (2.6, 0)): [g.boite((u + a, 9.3 + b, .27), (w, h, .04), LAMPE, '#ffd070', b=0) for a, b, w, h in ((-.55, .5, .14, .9), (.55, .5, .14, .9), (-.55, -.5, .14, .9), (.55, -.5, .14, .9), (0, 1.0, .9, .14), (0, -1.0, .9, .14))]
            [g.boite((0, 9.3 + b, .27), (.16, .16, .04), LAMPE, '#ffd070', b=0) for b in (-.4, .4)]
    for x in (-1, 1): # angles : grilles, arbres, réverbères
        for z in (-1, 1): g.garde([(x * 45, 0, z * 33.2), (x * 49.6, 0, z * 33.2), (x * 49.8, 0, z * 29.6)], 1.2, '#ffffff', C['s'], 1.2); g.p_tree([x * 58, 0, z * 38, 1.9], {}); g.p_tree([x * 66, 0, z * 54, 2.2], {}); g.p_tree([x * 55, 0, z * 52, 1.7], {}); g.reverbere(x * 53, 0, z * 34.5, 0, NO if not dig else '#ffffff', False, False)
    deb('abords')
    # la ville autour
    g.loin = 1; M_ = ['#fff3dc', '#f3b7a2', '#ffd98a', '#cfe3ea', '#fbf3e0', '#d9e6b8']; T_ = ['#4f5f80', '#5a6a86', '#48587a']; F_ = ['#2f7fb0', '#e8412c', '#2f8f86', '#27406f']
    for i in range(58):
        a = i / 58 * 6.2832; R_ = 112 + 13 * (i % 2); x, z = np.sin(a) * R_ * 1.18, np.cos(a) * R_
        if dig and i % 3: w, d, h = r.uniform(12, 20), r.uniform(10, 14), r.uniform(14, 34); f = lambda: [g.boite((0, h / 2, 0), (w, h, d), BETON, '#ffffff', b=0), [g.boite((0, 2.6 + 3.4 * k, 0), (w + .1, 1.5, d + .1), VERRE, '#cfe6f4', b=0, faces='xXzZ') for k in range(int(h / 3.4))], g.boite((0, h + .3, 0), (w + .6, .6, d + .6), PEINT, ('#ff6a3a', '#dfe5ec')[i % 2], b=0)]
        else: f = lambda: [g.p_house([(q - 1) * 7.2, 0, 0, 0], {'w': 7, 'd': 7, 'floors': 2 + (i + q) % 2, 'wall': M_[(i * 3 + q) % 6], 'roof': T_[(i + q) % 3], 'shut': F_[(i + q * 3) % 4]}) for q in range(3)]
        with g.a((x, 0, z), ry(np.arctan2(-x, -z))): f()
    g.loin = 0; plat(-160, 160, -160, -80, -.05, BETON, SOL, 20.); plat(-160, 160, 80, 160, -.05, BETON, SOL, 20.); plat(-160, -98, -80, 80, -.05, BETON, SOL, 20.); plat(98, 160, -80, 80, -.05, BETON, SOL, 20.)
    g.colline(-60, -2, -220, [(90, 0), (74, 16), (46, 30), (18, 37), (0, 39)], 2.0, 46, 1., t='#dff0c8'); g.colline(170, -2, 190, [(90, 0), (66, 16), (30, 26), (0, 28)], 1.5, 34, 2., t='#cfe6cc'); g.colline(-190, -2, 160, [(80, 0), (60, 13), (26, 22), (0, 24)], 1.4, 34, 3., t='#cfe6cc'); deb('ville')
{'criee': criee, 'greve': greve}.get(K, grand)()
F_ = g.fusion(); print('sommets', len(F_['v']), 'triangles', len(F_['t']), 'touffes', len(g.F), bilan(g, F_))
S_ = {'criee': [(38, 52), (-64, 15), (-30, 38)], 'digues': [(-30, 38), (-64, 15)], 'legende': [(24, 44)], 'greve': [(-52, 26), (38, 52), (-64, 15)]}[K] # soleils des ambiances jouées ici : jour, soir, tempête, matin
np.savez(sys.argv[2], **F_, F=np.array(g.F) if g.F else np.zeros((0, 9)), LP=np.array(g.LP), GR=np.array(GR, float), foyers=np.array([[-58, 58, -43, 43, 1.], [-47, 47, -31, 31, .9]]), eau=-2.6 if K == 'criee' else -.25 if K == 'greve' else -40., ech=190., soleils=np.array([[np.sin(a) * np.cos(e), np.sin(e), np.cos(a) * np.cos(e)] for a, e in np.radians(S_)]))
