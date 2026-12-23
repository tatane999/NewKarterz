"""Port-Grève en entier, au plan du jeu : quai, criée, club, chantier, ville haute, môle, grève, route noyée, Digue.
node tools/decor/plan.mjs port plan.json ; python lieu_port.py plan.json scene.npz ; python cuit.py scene.npz port"""
import sys, time, json; from jeu import *
from jeu import V as V
t0 = time.time(); D = json.load(open(sys.argv[1])); g = Jeu(11); r = g.r; GE = D['geos']; P2 = np.pi / 2
relief = lambda x, z: (lambda f, b, s: f + (np.maximum(b, f) - f) * s)(-4.7 - .010 * np.maximum(0, z - 12) - .05 * np.maximum(0, z - 215) + .18 * np.sin(x * .11 + 1) * np.sin(z * .09) + .07 * np.sin(x * .31 + z * .23), -1.55 - .018 * np.maximum(0, z + 14) - .06 * np.maximum(0, z - 26), (lambda t: t * t * (3 - 2 * t))(np.clip((-42 - x) / 8, 0, 1)))
MAREE = [(-6.6, -3.3, '#6f8a62'), (-3.3, -2.5, '#8a9a6c'), (-2.5, -2.05, '#cbc59e'), (-2.05, -.28, BL)]
def deb(n): print(' ', n, sum(len(p['t']) for p in g.P), 'triangles', len(g.F), 'touffes', round(time.time() - t0, 1), 's', flush=True)
# ---------- sols et murs
g.pave(-46.2, 61.9, -6.4, 11.5, 0); g.pave(-46.2, -13.6, -19.5, -6.4, 0); g.pave(25, 45.2, -17.6, -6.4, 0); g.pave(-14.2, 34, -46.6, -16.6, 3.2, '#fff0d8', 1.55); g.pave(-45.2, -14.2, -34.2, -20.3, 3.2, '#fff0d8', 1.55); g.pave(52.6, 59.3, 11.5, 80, 0); g.tour([(9.6, 0), (0, .004)], DALLE, BL, 40, (56, .004, 87), lisse=False)
with g.a((0, 0, 12.25)): g.quai(-46.9, 62.1, 0, 0, MAREE); [(g.boite((x, -.02, -.62), (.02, .02, .02), GRANIT, BL, b=0) if False else None) for x in ()]
g.pave(-46.9, 62.1, 11.5, 11.95, 0, pas=6)
for z0, z1 in ((-18, 0), (8, 12.25)):
    with g.a((-46.9, 0, 0), ry(-P2)): g.quai(z0, z1, 0, 0, MAREE)
for x in (-43, -27, -9.5, 6, 24, 38.5, 49): # échelles, pneus, anneaux
    with g.a((x, 0, 12.25)): [g.tube([(q, .35, -.35), (q, .38, -.05), (q, .10, .11), (q, -4.6, .11)], .024, METAL, '#c9773c', 6) for q in (-.22, .22)]; [g.tube([(-.22, -.15 - i * .32, .11), (.22, -.15 - i * .32, .11)], .018, METAL, '#c9773c', 5) for i in range(14)]
    for q in (2.4, 5.2, 8.0): a = np.linspace(0, 6.283, 13); g.tube([(x + q + np.sin(k) * .32, -.95 + np.cos(k) * .32, 12.40) for k in a], .11, UNI, '#3a3f52', 7); [g.tube([(x + q + s_ * .12, -.65, 12.38), (x + q + s_ * .05, .06, 12.2)], .012, CORDE, BL, 4) for s_ in (-1, 1)]
# môle : deux parements, parapet côté large, musoir et garde-corps
with g.a((52.0, 0, 0), ry(-P2)): g.quai(12.2, 80, 0, 0, MAREE)
with g.a((60.2, 0, 0), ry(P2)): g.quai(-80, -12.2, 0, 1.05, [(a, b if b > -1 else b, c) for a, b, c in MAREE] + [(-.28, 1.0, BL)])
with g.a((59.3, 0, 0), ry(-P2)): g.quai(12.2, 80, 0, 1.05, [(0, 1.0, BL)], cour=False)
g.quad((59.3, 1.0, 80), (59.95, 1.0, 80), (59.95, 1.0, 12.2), (59.3, 1.0, 12.2), GRANIT, '#fff3e2', nv=20)
for a, b, c in MAREE: g.tour([(10.6 + (a + 6.5) / 6.5 * -.7, a), (10.6 + (b + 6.5) / 6.5 * -.7, b)], GRANIT, c, 40, (56, 0, 87))
for i in range(40): a = i / 40 * 6.2832; g.boite((56 + np.sin(a) * 9.72, -.10, 87 + np.cos(a) * 9.72), (1.52, .30, .62), GRANIT, np.ones(3) * r.uniform(.98, 1.1), ry(a), b=.03)
g.garde([(56 + np.sin(a) * 9.5, 0, 87 + np.cos(a) * 9.5) for a in np.linspace(-2.6, 2.6, 31)], 1., '#fbf3e0', '#e8412c')
# escalier de la place : marches pleines, limons, mains courantes
n = 16
for i in range(n): g.boite((7, .1 * (i + 1), -6.5 - i * .61), (6.0, .2 * (i + 1), .66), GRANIT, np.ones(3) * r.uniform(1., 1.12), b=.022, faces='xXYZ')
for q in (-1, 1):
    x0, x1 = 7 + q * 3.0, 7 + q * 3.42; a, b = min(x0, x1), max(x0, x1); v = [(a, 0, -5.9), (b, 0, -5.9), (b, .62, -5.9), (a, .62, -5.9), (a, 4.0, -16.2), (b, 4.0, -16.2), (a, 0, -16.2), (b, 0, -16.2)]; uf = lambda ax: np.array(v)[:, ax]; g.add(v, [(0, 1, 2), (0, 2, 3)], uf([0, 1]), GRANIT); g.add(v, [(3, 2, 5), (3, 5, 4)], uf([0, 2]), GRANIT, '#fff3e2'); g.add(v, [(1, 7, 5), (1, 5, 2), (6, 0, 3), (6, 3, 4)], uf([2, 1]), GRANIT); g.boite((7 + q * 3.2, .55, -5.9), (.6, 1.1, .6), GRANIT, BL, b=.04); g.boite((7 + q * 3.2, 1.15, -5.9), (.74, .12, .74), GRANIT, '#fff3e2', b=.03); g.tour([(0, 0), (.16, .04), (.22, .20), (.16, .36), (0, .42)], GRANIT, '#fff3e2', 16, (7 + q * 3.2, 1.2, -5.9))
    g.tube([(7 + q * 3.1, 1.1, -6.2), (7 + q * 3.1, 4.3, -16)], .032, METAL, NO, 7); [g.tube([(7 + q * 3.1, .3 + i * .40, -6.5 - i * 1.25), (7 + q * 3.1, 1.17 + i * .40, -6.5 - i * 1.25)], .022, METAL, NO, 6) for i in range(8)]
# cale : plan incliné, rails, joues
g.quad((-57, -2.05, 8), (-46, 0, 8), (-46, 0, 0), (-57, -2.05, 0), DALLE, '#e6e0d2', nu=11, nv=6)
for z in (-.2, 8.2):
    with g.a((-51.5, -1.05, z), rz(.184)): g.boite((0, -1.2, 0), (11.4, 2.55, .5), GRANIT, BL, b=.03); g.boite((0, .14, 0), (11.4, .14, .62), GRANIT, '#fff3e2', b=.03)
for z in (3.2, 4.8): g.tube([(-45.5, .06, z), (-57, -2.0, z)], .045, METAL, '#b9774a', 6)
# soutènements et murets
with g.a((0, 0, -15.85)): g.quai(-14, 4, 0, 3.24, [(0, 1.6, '#f3ead8'), (1.6, 3.2, BL)]); g.quai(10, 34, 0, 3.24, [(0, 1.6, '#f3ead8'), (1.6, 3.2, BL)])
with g.a((0, 0, -19.45)): g.quai(-46, -14, 0, 3.24, [(0, 1.6, '#f3ead8'), (1.6, 3.2, BL)])
with g.a((-14, 0, 0), ry(-P2)): g.quai(-19.8, -15.9, 0, 3.24, [(0, 3.2, BL)])
with g.a((-45.7, 0, 0), ry(-P2)): g.quai(-34.5, -19.5, 0, 3.24, [(-4.6, .1, '#e6e0d2'), (.1, 3.2, BL)])
with g.a((0, 0, -15.2)): g.quai(-120.5, -45.5, 0, .1, [(-4.5, -.2, '#efe6d4')])
for x, z, L in ((-30, -20.2, 31), (-3, -16.3, 13), (22, -16.3, 23.6)):
    with g.a((x, 3.2, z)): g.muret(-L / 2, L / 2, .80)
with g.a((-45.2, 3.2, -27), ry(P2)): g.muret(-7.2, 7.2, .80)
deb('maçonneries')
# ---------- façades du quai, criée
g.ens.update({(-11, -10): 2, (0, -10): 0, (13, -10): 1, (35, -32): 5})
terr = lambda it: it['f'] in ('cyl',) and -3 < it['a'][0] < 4 and it['a'][2] > -5 or it['f'] == 'box' and (it['m'][14] or it['a'][2]) > -5.2 and -3 < (it['m'][12] or it['a'][0]) < 5
def quai_(it):
    a = it['a']
    if it['f'] == 'house' or it['f'] == 'tree' or it['f'] == 'crate': return False
    x, z = (it['m'][12] or a[0]), (it['m'][14] or a[2])
    if terr(it) or it['f'] == 'ball': return True
    if x > 24 and it['f'] == 'box': return a[6] in ('#8fa9b8', '#1f5f7a') or a[3] < .13 # étals et bandeau refaits
    return it['f'] == 'lathe' or it['f'] == 'gable'
g.joue(GE[1]['items'], quai_)
for x, z, p in ((-1.6, -2.9, ('#8f2015', '#fff6e4')), (1.2, -3.3, ('#ffc527', '#fff6e4')), (2.9, -2.4, ('#8f2015', '#fff6e4'))): g.table(x, z, p)
with g.a((4.1, 0, -4.4), rx(-.12)): g.boite((0, .55, 0), (.72, 1.1, .05), BOIS, '#d8a872', b=.012); g.quad((-.29, .16, .03), (.29, .16, .03), (.29, .98, .03), (-.29, .98, .03), UNI, '#2f3b5c'); [g.quad((-.2, .84 - i * .15, .034), (-.2 + (.36, .24, .40, .30)[i], .84 - i * .15, .034), (-.2 + (.36, .24, .40, .30)[i], .87 - i * .15, .034), (-.2, .87 - i * .15, .034), UNI, ('#ffc527', BL, BL, '#ff9d7a')[i]) for i in range(4)]
TA = '#5fa3b4'
with g.a((35 - 10.8, 5.75, -12 + 6.7)): g.toit(21.6, 13.4, 0, 3.4, .30, .25, teinte=te(TA, ARDOISE, .92))
for q, sg in ((24.4, -1), (45.6, 1)): v = np.array([(q, 5.7, -5.6), (q, 5.7, -18.4), (q, 9.1, -12)]); g.add(v, [(0, 1, 2)] if sg > 0 else [(0, 2, 1)], v[:, [2, 1]], PEINT, '#eaf4f4'); g.add(v + [0, 0, 0], [(0, 2, 1)] if sg > 0 else [(0, 1, 2)], v[:, [2, 1]], PEINT, '#c9dcdc')
for i in range(6): # fermes de charpente
    x = 25 + i * 4; g.tube([(x, 5.5, -6.3), (x, 5.5, -17.4)], .11, BOIS, '#e0b184', 6); g.tube([(x, 5.5, -6.3), (x, 8.7, -12)], .09, BOIS, '#e0b184', 6); g.tube([(x, 5.5, -17.4), (x, 8.7, -12)], .09, BOIS, '#e0b184', 6); g.tube([(x, 5.5, -12), (x, 8.7, -12)], .08, BOIS, '#e0b184', 6)
for z in (-6.3, -9.2, -14.8, -17.4): g.tube([(24.6, 5.72 + 3.2 * (1 - abs(z + 12) / 5.7) * .92, z), (45.4, 5.72 + 3.2 * (1 - abs(z + 12) / 5.7) * .92, z)], .07, BOIS, '#d8a872', 5)
g.boite((35, 5.42, -6.1), (21.2, .62, .5), PEINT, '#1f5f7a', b=.03, vert=0); g.boite((35, 5.76, -6.05), (21.5, .10, .72), PEINT, BL, b=.02, vert=0); g.enseigne(35, 4.72, -5.80, 0, 7.4, 6, ENSEIGNE, '#1f5f7a', .10)
for q in (-1, 1): g.tube([(35 + q * 3.2, 5.2, -5.86), (35 + q * 3.2, 5.45, -5.86)], .02, METAL, NO, 5)
for i in range(5):
    for z in (-7.6, -12.6): x = 27 + i * 4; g.tube([(x, 5.5, z), (x, 4.55, z)], .012, METAL, NO, 4); g.tour([(.34, 0), (.30, .12), (.12, .22), (.05, .32), (0, .33)], METAL, '#e8412c', 16, (x, 4.25, z)); g.tour([(0, -.04), (.10, .0), (.11, .08)], LAMPE, BL, 10, (x, 4.25, z)); g.lueur(x, 4.1, z, .8)
for i in range(4):
    x = 28 + i * 4.6; g.boite((x, .36, -13.4), (3.4, .62, 1.3), METAL, '#b9ccd8', b=.03); g.boite((x, .70, -13.4), (3.6, .09, 1.5), METAL, '#dfe9ef', b=.03); [g.caisse(x - 1.25 + k * .84, .745, -13.4 + .28 * q, 0 + .04 * (k % 2), ('#2f8fc4', '#ffffff')[(k + i) % 2], True, l=.74, w=.50, h=.17) for k in range(4) for q in (-1, 1)]
for x, z, k in ((26.2, -16.6, 2), (43.7, -16.7, 1)): [g.tonneau(x + i * .75, z, .9, .33) for i in range(k)]
deb('quai et criée')
# ---------- club et chantier
def club(it):
    a = it['a']; m = it['m']; X, Z = m[12], m[14]
    if it['f'] in ('bench', 'buoy', 'boat'): return False
    if it['f'] == 'lathe' and a[1] > 5: return False
    if abs(X + 38) < 3.2 and Z < -3.9 and it['f'] in ('box', 'gable', 'lathe', 'tube'): return not (it['f'] == 'tube')
    if it['f'] == 'gable' or it['f'] == 'box' and a[3] > 12: return True
    return False
g.joue(GE[2]['items'], club)
with g.a((-38 - 5.5, 0, -4.4)): # maison du club : bardage jaune et blanc, grandes portes ouvertes sur le local
    W, H, d = 11., 4.95, 12.; tr = [(.75, 1.35, 1.25, 1.35), (3.0, 0, 5.0, 3.9), (9.0, 1.35, 1.25, 1.35)]; g.mur(W, H, tr, PEINT, '#fbf3e0', .22, pignon=3.5)
    for i in range(7):
        y0 = .62 + i * .74
        if y0 > H - .3: break
        for a, b in ((0, 3.0), (8.0, W)):
            o = [(a, b)] if not (1.35 - .36 < y0 < 2.7) else [(a, a + .75 if a < 1 else 9.0), (2.0 if a < 1 else 10.25, b)]
            for u, w_ in o: w_ - u > .05 and g.boite(((u + w_) / 2, y0 + .18, .015), (w_ - u, .36, .05), PEINT, '#ffc81f', b=.008, vert=0)
        if y0 > 3.9: g.boite((5.5, y0 + .18, .015), (5.0, .36, .05), PEINT, '#ffc81f', b=.008, vert=0)
    g.boite((W / 2, .28, .02), (W + .1, .56, .12), GRANIT, BL, b=.03, faces='xXYZ') if False else None; [g.boite(((a + b) / 2, .28, .04), (b - a, .56, .14), GRANIT, BL, b=.03) for a, b in ((-.05, 2.9), (8.1, W + .05))]; [g.boite((x, H / 2, .04), (.24, H, .12), PEINT, '#1d3266', b=.02, vert=1) for x in (.06, W - .06)]
    [g.fenetre(x, 1.35, 1.25, 1.35, '#1d3266', 1, loin=False) for x in (.75, 9.0)]; [g.boite((5.5 + q * 2.6, 1.98, .06), (.22, 3.96, .16), PEINT, '#1d3266', b=.02, vert=1) for q in (-1, 1)]; g.boite((5.5, 4.04, .06), (5.5, .24, .18), PEINT, '#1d3266', b=.02, vert=0)
    for q in (-1, 1): # vantaux ouverts, planches et écharpes
        with g.a((5.5 + q * 2.5, .06, .10), ry(q * 1.95) if q > 0 else ry(q * 1.95)):
            s_ = -q; g.boite((s_ * 1.2, 1.9, 0), (2.4, 3.8, .09), PEINT, '#ffc81f', b=.012, vert=1); [g.boite((s_ * 1.2, y, .06), (2.3, .2, .05), PEINT, '#1d3266', b=.01, vert=0) for y in (.35, 1.9, 3.45)]; [g.boite((s_ * 1.2, y, .06), (2.35, .16, .045), PEINT, '#1d3266', rz(s_ * .55), b=.01, vert=0) for y in (1.12, 2.68)]
    # le local : casiers, maillots pendus, banc, ballons
    g.quad((2.6, .02, -4.2), (8.4, .02, -4.2), (8.4, 3.9, -4.2), (2.6, 3.9, -4.2), PEINT, '#e9d6ac'); g.quad((2.6, .02, 0), (2.6, .02, -4.2), (2.6, 3.9, -4.2), (2.6, 3.9, 0), PEINT, '#d9c391'); g.quad((8.4, .02, -4.2), (8.4, .02, 0), (8.4, 3.9, 0), (8.4, 3.9, -4.2), PEINT, '#d9c391'); g.quad((2.6, .02, 0), (8.4, .02, 0), (8.4, .02, -4.2), (2.6, .02, -4.2), BOIS, BL); g.quad((2.6, 3.9, -4.2), (8.4, 3.9, -4.2), (8.4, 3.9, 0), (2.6, 3.9, 0), BOIS, '#b98a5a')
    for i in range(6): x = 3.05 + i * .88; g.boite((x, 1.05, -3.85), (.80, 2.0, .55), PEINT, ('#1d3266', '#ffc81f')[i % 2], b=.02, vert=1); [g.quad((x - .22, y, -3.56), (x + .22, y, -3.56), (x + .22, y + .03, -3.56), (x - .22, y + .03, -3.56), UNI, '#17254c') for y in (1.7, 1.78, 1.86)]
    for i in range(5): x = 3.4 + i * 1.05; w_ = .32; [g.quad((x - w_, 2.25, -3.50), (x + w_, 2.25, -3.50), (x + w_ * .92, 3.0, -3.50), (x - w_ * .92, 3.0, -3.50), TISSU, ('#ffc81f', '#1d3266')[i % 2]), g.quad((x - w_ - .17, 2.66, -3.51), (x - w_ + .02, 2.60, -3.51), (x - w_ + .06, 3.0, -3.51), (x - w_ - .02, 2.98, -3.51), TISSU, ('#ffc81f', '#1d3266')[i % 2]), g.quad((x + w_ - .02, 2.60, -3.51), (x + w_ + .17, 2.66, -3.51), (x + w_ + .02, 2.98, -3.51), (x + w_ - .06, 3.0, -3.51), TISSU, ('#ffc81f', '#1d3266')[i % 2])]
    g.boite((5.5, .42, -2.8), (4.2, .07, .42), BOIS, BL, b=.012, vert=0); [g.boite((x, .2, -2.8), (.08, .4, .36), BOIS, BL, b=.01) for x in (3.7, 5.5, 7.3)]; g.tube([(5.5, 3.88, -2), (5.5, 3.2, -2)], .012, METAL, NO, 4); g.tour([(.30, 0), (.26, .10), (.05, .24), (0, .25)], METAL, '#1d3266', 14, (5.5, 2.98, -2)); g.tour([(0, -.05), (.10, 0), (.10, .08)], LAMPE, BL, 10, (5.5, 2.98, -2)); g.lueur(5.5, 2.85, -2, .8); [g.tour([(0, -.17), (.12, -.12), (.17, 0), (.12, .12), (0, .17)], UNI, BL, 14, p) for p in ((3.3, .19, -1.4), (3.62, .19, -1.65), (3.42, .50, -1.52), (7.6, .19, -1.2))]
    with g.a((0, 0, -d), ry(-P2)): g.mur(d, H, [], PEINT, '#fbf3e0', .2); [g.boite((d / 2, .8 + i * .74, .015), (d, .36, .05), PEINT, '#ffc81f', b=.008, vert=0) for i in range(6)]
    with g.a((W, 0, 0), ry(P2)):
        g.mur(d, H, [(2.2, 1.35, 1.25, 1.35), (8.4, 1.35, 1.25, 1.35)], PEINT, '#fbf3e0', .2); [g.fenetre(x, 1.35, 1.25, 1.35, '#1d3266', None) for x in (2.2, 8.4)]
        for i in range(6):
            y0 = .62 + i * .74; [g.boite(((a + b) / 2, y0 + .18, .015), (b - a, .36, .05), PEINT, '#ffc81f', b=.008, vert=0) for a, b in (((0, d),) if not .99 < y0 < 2.7 else ((0, 2.2), (3.45, 8.4), (9.65, d)))]
    with g.a((W, 0, -d), ry(np.pi)): g.mur(W, H, [], PEINT, '#fbf3e0', .1, pignon=3.5, pas=3)
    with g.a((W, 0, 0), ry(P2)): g.toit(d, W, H, 3.5, .35, .40, teinte=te('#2b4a8f', ARDOISE, .95))
    [g.tube([(W / 2 + q * (W / 2 + .35), H - .28, .42), (W / 2, H + 3.46, .42)], .09, UNI, '#ffc81f', 6) for q in (-1, 1)]; g.sousface(W, H, 3.5, -.02, .42); g.sousface(W, H, 3.5, -d - .42, -d + .02); g.enseigne(5.5, 4.30, .16, 0, 6.2, 3, ENSEIGNE, '#1d3266', .10); g.cheminee(8.4, H + 1.6, -7.5, 1.9, .9)
with g.a((-22 - 7.5, 0, -15.7)): # hangar du chantier : portes coulissantes, établi, bois debout
    W, H, d = 15., 5., 3.4; g.mur(W, H, [(5.0, 0, 5.0, 3.8), (1.4, 1.5, 1.8, 1.3), (11.8, 1.5, 1.8, 1.3)], PEINT, te('#8fb0a4', PEINT), .2); [g.fenetre(x, 1.5, 1.8, 1.3, None, None, pierre=False, bois='#2f6f5e') for x in (1.4, 11.8)]; g.quad((4.6, .02, -2.8), (10.4, .02, -2.8), (10.4, 3.8, -2.8), (4.6, 3.8, -2.8), BOIS, '#a08068'); g.quad((5, .02, 0), (10, .02, 0), (10, .02, -2.8), (5, .02, -2.8), BOIS, '#c9a27a'); g.boite((7.5, 3.95, .08), (10.6, .12, .12), METAL, '#5a6680', b=.02)
    for q in (3.6, 11.4): g.boite((q, 1.95, .14), (2.6, 3.75, .09), PEINT, '#2f6f5e', b=.015, vert=1); [g.boite((q, y, .20), (2.5, .18, .05), PEINT, '#4a9480', b=.01, vert=0) for y in (.35, 1.95, 3.55)]
    [g.boite((5.6 + i * .27, 1.5 + .1 * (i % 3), -2.55), (.2, 3.0 + .2 * (i % 3), .05), BOIS, '#f0d0a0', rz(.03 * (i % 3 - 1)), b=.008, vert=1) for i in range(7)]; g.boite((8.7, .85, -2.2), (2.2, .08, .8), BOIS, BL, b=.012, vert=0); [g.boite((8.7 + q, .4, -2.2), (.1, .8, .7), BOIS, BL, b=.01) for q in (-.95, .95)]
    with g.a((0, 0, 0)): g.toit(W, d + .6, H, 1.7, .35, .3, teinte=te('#3f8f78', ARDOISE, .95))
    for q, a in ((0, -P2), (W, P2)):
        with g.a((q, 0, -d if q == 0 else 0), ry(a)): g.mur(d, H, [], PEINT, te('#8fb0a4', PEINT), .1, pignon=1.7)
    g.enseigne(7.5, 4.22, .12, 0, 6.0, 4, ENSEIGNE, '#2f6f5e', .10)
deb('club et chantier')
# ---------- ville haute
def haut(it):
    a, m = it['a'], it['m']; X, Z = (m[12] or a[0]) if it['f'] != 'house' else a[0], (m[14] or a[2]) if it['f'] != 'house' else a[2]
    if it['f'] == 'tube': return False
    if it['f'] in ('house', 'bench'): return False
    if Z < -42 and 2 < X < 17: return True # église refaite
    if abs(X - 9.2) < 3.6 and abs(Z + 30) < 3.6: return not (it['f'] == 'lathe' and a[0] == 9.2)
    return False
g.joue(GE[3]['items'], haut); g.ens[(35, -32)] = 5
def eglise(W=10.6, prof=16.4):
    GR = '#fff3e2'; g.mur(5.2, 14.3, [(-.9, 0, 1.8, 3.2), (-1.25, 10.1, .95, 2.7), (.30, 10.1, .95, 2.7)], GRANIT, GR, .5, x0=-2.6)
    def abat(x): [g.boite((x, 10.25 + k * .34, -.22), (.95, .035, .34), PEINT, '#6a7fa8', rx(.62), b=0) for k in range(8)]; g.quad((x - .47, 10.1, -.46), (x + .47, 10.1, -.46), (x + .47, 12.8, -.46), (x - .47, 12.8, -.46), UNI, '#27304a'); g.boite((x, 10.02, .05), (1.2, .16, .26), GRANIT, BL, b=.03); [g.boite((x + q * .56, 11.45, .03), (.17, 2.7, .14), GRANIT, BL, b=.02) for q in (-1, 1)]; [g.boite((x + q * .30, 13.02, .03), (.78, .17, .14), GRANIT, BL, rz(-q * .62), b=.02) for q in (-1, 1)]
    abat(-.775); abat(.775)
    with g.a((0, 7.4, .02), rx(P2)): # horloge
        g.tour([(1.18, 0), (1.18, .16), (1.02, .20), (1.00, .10)], GRANIT, BL, 40); g.tour([(1.02, .08), (0, .08)], UNI, '#fffaf0', 40, lisse=False); g.tour([(1.0, .085), (1.0, .11), (.95, .11), (.95, .085)], METAL, '#d8a53a', 40)
        for k in range(12): a = k * np.pi / 6; q = .80; g.boite((np.sin(a) * q, .09, -np.cos(a) * q), (.05 if k % 3 else .08, .02, .15 if k % 3 else .24), UNI, '#1c2b52', ry(-a), b=0)
        for a, l, w in ((np.radians(305), .50, .09), (np.radians(60), .74, .06)): g.boite((np.sin(a) * l * .42, .105, -np.cos(a) * l * .42), (w, .02, l), UNI, '#1c2b52', ry(-a), b=.004)
        g.tour([(.07, .09), (.07, .14), (0, .15)], METAL, '#d8a53a', 14)
    for yb in (4.8, 9.5): g.boite((0, yb, -2.6), (5.5, .22, 5.5), GRANIT, GR, b=.05)
    for a, c in ((P2, (2.6, 0, 0)), (-P2, (-2.6, 0, -5.2)), (np.pi, (2.6, 0, -5.2))):
        with g.a(c, ry(a)): g.mur(5.2, 14.3, [(1.35, 10.1, .95, 2.7), (2.90, 10.1, .95, 2.7)], GRANIT, GR, .5); abat(1.825); abat(3.375)
    for sx in (-2.6, 2.6):
        for sz in (0, -5.2): g.boite((sx, 7.2, sz), (.8, 14.4, .8), GRANIT, BL, b=.05); g.tour([(.55, 14.4), (.5, 15.0), (.0, 17.2)], GRANIT, BL, 8, (sx, 0, sz), lisse=False)
    g.boite((0, 14.4, -2.6), (6.0, .4, 6.0), GRANIT, GR, b=.06); g.tour([(3.3, 14.6), (2.5, 16.4), (1.2, 21.8), (.12, 27.2), (0, 27.4)], ARDOISE, BL, 8, (0, 0, -2.6), lisse=False, a0=np.pi / 8); g.tube([(0, 27.2, -2.6), (0, 28.8, -2.6)], .05, METAL, '#e8b64a', 6); g.tube([(-.4, 28.1, -2.6), (.4, 28.1, -2.6)], .04, METAL, '#e8b64a', 6)
    # portail : porte cloutée, voussures, perron
    g.boite((0, 1.55, -.34), (1.8, 3.1, .1), PEINT, '#7a3b2a', b=.02, vert=1); g.boite((0, 1.55, -.28), (.06, 3.1, .06), PEINT, '#5a2a1e', b=.01); [g.boite((q * .45, y, -.27), (.8, .09, .04), METAL, '#3a3f52', b=.01) for q in (-1, 1) for y in (.6, 1.55, 2.5)]
    for k in range(3): e = .16 + k * .20; z = .06 + k * .10; g.tube([(-.9 - e, 0, z), (-.9 - e, 2.3, z)] + [(-np.cos(a) * (.9 + e), 2.3 + np.sin(a) * (1.15 + e), z) for a in np.linspace(.2, np.pi - .2, 11)] + [(.9 + e, 2.3, z), (.9 + e, 0, z)], .11, GRANIT, '#fff3e2', 7)
    [g.boite((0, .06 + .12 * i, .9 - i * .3), (4.4 - i * .5, .14, 1.4), GRANIT, BL, b=.02) for i in range(2)]
    # nef : murs percés de vitraux, contreforts, toit
    w2 = W / 2; hm = 7.6
    for sg in (-1, 1):
        with g.a((sg * w2, 0, -2.8 if sg > 0 else -2.8 - prof), ry(sg * P2)):
            L = prof; ou = [(1.6 + i * 3.3, 2.4, 1.1, 3.4) for i in range(4)]; g.mur(L, hm, ou, GRANIT, GR, .35)
            for x, y, a, b in ou: g.quad((x, y, -.3), (x + a, y, -.3), (x + a, y + b, -.3), (x, y + b, -.3), VERRE, uv=(3, 0, 4, 1)); [g.boite((x + a / 2, y + k * .56, -.26), (a, .04, .05), METAL, NO, b=0) for k in range(1, 6)]; g.boite((x + a / 2, y + b / 2, -.26), (.05, b, .05), METAL, NO, b=0); g.boite((x + a / 2, y - .1, .06), (a + .4, .18, .3), GRANIT, BL, b=.03); [g.boite((x + a / 2 + q * .36, y + b + .16, .05), (.9, .2, .16), GRANIT, BL, rz(-q * .55), b=.02) for q in (-1, 1)]
            for i in range(5): x = .5 + i * 3.3; x < L and (g.boite((x, 2.6, .35), (.6, 5.2, .7), GRANIT, BL, b=.05), g.boite((x, 5.3, .22), (.62, .5, .62), GRANIT, '#fff3e2', rx(.5), b=.05))
    for z, a in ((-2.8, 0), (-2.8 - prof, np.pi)):
        with g.a((-w2 if a == 0 else w2, 0, z), ry(a)): g.mur(W, hm, [], GRANIT, GR, .1, pignon=5.2, pas=2.)
    with g.a((w2, 0, -2.8), ry(P2)): g.toit(prof, W, hm, 5.2, .35, .30, loin=True)
with g.a((9.4, 3.2, -42.6)): eglise()
with g.a((9.2, 3.2, -30)): # monument de 1986 : onze joueurs de bronze autour du ballon
    BZ = '#8fae9c'; BO = '#c08a4a'; g.tour([(0, 1.95), (.62, 1.95), (.72, 2.05), (.50, 2.16), (.42, 2.30), (.36, 2.36)][::1], METAL, BO, 24)
    e = np.linspace(-P2, P2, 19); g.tour([(np.cos(q) * .95, np.sin(q) * .95) for q in e], METAL, '#e6c27a', 32, (0, 3.15, 0)); f = (1 + 5 ** .5) / 2; ico = np.array([(0, 1, f), (0, -1, f), (0, 1, -f), (0, -1, -f), (1, f, 0), (-1, f, 0), (1, -f, 0), (-1, -f, 0), (f, 0, 1), (-f, 0, 1), (f, 0, -1), (-f, 0, -1)]) / np.hypot(1, f)
    for d in ico: # pentagones du ballon, en creux sombre
        d = d @ rx(.3).T; u = np.cross(d, [0, 1, .3]); u /= np.linalg.norm(u); w_ = np.cross(d, u); c = V(0, 3.15, 0) + d * .905; p = [c + d * .062 + (u * np.cos(k * 2 * np.pi / 5) + w_ * np.sin(k * 2 * np.pi / 5)) * .30 for k in range(5)]; v = np.array([c + d * .075] + p); t = [(0, 1 + k, 1 + (k + 1) % 5) for k in range(5)]; n_ = np.cross(v[1] - v[0], v[2] - v[0]) @ d; g.add(v, t if n_ > 0 else [q[::-1] for q in t], v[:, :2], METAL, '#6a4a30')
    for i in range(11):
        a = i / 11 * 6.2832 + .2
        with g.a((np.sin(a) * 2.1, .56, np.cos(a) * 2.1), ry(a)):
            s_ = 1 if i % 2 else -1; T = lambda p, r_, n=9: g.tube(p, r_, METAL, BZ, n); g.tour([(0, 0), (.30, 0), (.30, .05), (0, .06)], GRANIT, '#e6dcc8', 14)
            T([(.09 * s_, .06, .16), (.095 * s_, .34, .17), (.075 * s_, .66, .03)], [.045, .062, .085]); T([(-.10 * s_, .08, -.16), (-.09 * s_, .34, -.05), (-.07 * s_, .66, .0)], [.045, .062, .085]); g.tour([(.0, .60), (.16, .62), (.15, .74), (.135, .86), (.17, 1.02), (.185, 1.13), (.10, 1.21), (.05, 1.24), (.048, 1.30)], METAL, BZ, 16, k=(1.15, .78)); g.tour([(0, 1.27), (.075, 1.30), (.105, 1.39), (.098, 1.48), (.05, 1.53), (0, 1.54)], METAL, BZ, 14)
            T([(.19 * s_, 1.12, 0), (.27 * s_, .95, -.10), (.22 * s_, .84, .08)], [.052, .045, .034]); T([(-.19 * s_, 1.12, 0), (-.28 * s_, 1.24, .06), (-.20 * s_, 1.46, .10)] if i % 3 == 0 else [(-.19 * s_, 1.12, 0), (-.27 * s_, .94, .10), (-.18 * s_, .90, .26)], [.052, .045, .034]); [g.boite((q * .095 * s_, .09, z + .05), (.085, .07, .22), METAL, BZ, b=.02) for q, z in ((1, .16), (-1, -.16))]
    g.enseigne(0, .95, 1.47, 0, 1.75, 4, ENS2, '#a89a84', .05)
g.enseigne(12.2, 5.1, -43.9, 0, 2.6, 2, ENS2, '#1d3266', .06); [g.tube([(12.2 + q * 1.2, 3.2, -43.94), (12.2 + q * 1.2, 5.3, -43.94)], .04, METAL, NO, 7) for q in (-1, 1)]
deb('ville haute')
# ---------- môle et mobilier
g.joue(GE[4]['items'], lambda it: it['f'] in ('ball', 'lighthouse'))
for x, c in ((-22, '#2c7f8f'), (2, '#c8682f'), (13, '#2f6fa8')): g.filets(x, 6.2, .95, .55, c); g.glene(x + 1.15, 0, 6.0, .22)
with g.a((56, 0, 88.5)): # phare
    g.boite((0, 1.6, 0), (7.4, 3.2, 7.4), GRANIT, BL, b=.12); g.boite((0, 3.3, 0), (7.9, .3, 7.9), GRANIT, '#fff3e2', b=.06); g.tour([(3.0, 3.4), (2.9, 3.8), (2.62, 3.95), (2.52, 5.2), (2.8, 5.35), (2.8, 5.65), (2.4, 5.7)], GRANIT, '#fff3e2', 24)
    rad = lambda y: 2.3 - .062 * (y - 5.7) + .30 * np.exp(-(y - 5.7) * .9); [g.tour([(rad(y), y) for y in np.linspace(a, b, 6)], CREPI, c, 28) for a, b, c in ((5.7, 8.6, BL), (8.6, 11.4, '#e8412c'), (11.4, 14.4, BL), (14.4, 17.2, '#e8412c'), (17.2, 19.4, BL))]
    with g.a((0, 6.4, 0)):
        g.tour([(1.42, 13.0), (1.95, 13.25), (2.15, 13.35), (2.15, 13.55), (0, 13.55)], GRANIT, '#fff3e2', 24); g.garde([(np.sin(a) * 2.05, 13.55, np.cos(a) * 2.05) for a in np.linspace(0, 6.2832, 25)], .95, NO, NO, .8); g.tour([(1.1, 13.55), (1.1, 14.1), (1.16, 14.15)], METAL, NO, 16); g.tour([(1.05, 14.15), (1.05, 15.7)], VERRE, BL, 12, lisse=False); g.tour([(0, 14.2), (.35, 14.3), (.48, 14.9), (.35, 15.5), (0, 15.6)], LAMPE, BL, 12); [g.tube([(np.sin(a) * 1.07, 14.15, np.cos(a) * 1.07), (np.sin(a) * 1.07, 15.7, np.cos(a) * 1.07)], .03, METAL, NO, 5) for a in np.arange(12) * np.pi / 6]; g.tour([(1.35, 15.7), (1.38, 15.78), (1.05, 16.3), (.55, 16.75), (.22, 16.95), (.20, 17.15), (.26, 17.3), (.12, 17.45), (.03, 17.5), (.02, 18.4), (0, 18.4)], METAL, '#e8412c', 20)
    for y, a in ((8.0, np.pi), (11.2, np.pi), (14.6, np.pi), (9.6, 0), (13., 0)): rr = rad(y); g.boite((np.sin(a) * rr, y, np.cos(a) * rr), (.72, 1.2, .16), GRANIT, BL, ry(a), b=.03); g.boite((np.sin(a) * (rr + .03), y, np.cos(a) * (rr + .03)), (.42, .9, .14), VERRE, BL, ry(a), b=0)
    with g.a((0, 0, -3.7), ry(np.pi)): g.boite((0, 1.35, .06), (1.8, 2.7, .25), GRANIT, BL, b=.04); g.boite((0, 1.2, .16), (1.2, 2.4, .14), PEINT, '#1f4f8f', b=.02, vert=1); [g.boite((0, y, .25), (1.1, .1, .04), METAL, '#3a3f52', b=.01) for y in (.5, 1.9)]; g.boite((0, .08, .55), (2.2, .16, .9), GRANIT, BL, b=.03); [(g.fenetre(q - .4, 1.0, .8, 1.2, None, 4)) for q in (-2.4, 2.4)] if False else None; g.enseigne(0, 2.78, .16, 0, 2.6, 3, ENS2, '#c6262e', .06)
deb('môle')
g.joue(GE[5]['items']); g.joue([i for i in GE[6]['items']]); deb('jardins')
for a in ((-14, -5.9, 22, -5.9, 0, 70), (46, -5.9, 62, -5.9, 0, 26), (-46, 11.7, 62, 11.7, 0, 70, .15), (52.6, 13, 52.6, 78, 0, 46, .2), (59.1, 13, 59.1, 78, 0, 46, .15), (-14, -16.8, 4, -16.8, 3.2, 30), (10, -16.8, 32, -16.8, 3.2, 36), (-44, -20.8, -15, -20.8, 3.2, 44), (32, -44, 32, -17, 3.2, 34), (-14, -43.9, 32, -43.9, 3.2, 60), (12, -26, 6, -34, 3.2, 26, 6), (-45.0, -34, -45.0, -20, 3.2, 24, .3), (-120, -14.6, -46, -14.6, -1.4, 60, .8)): g.herbes(*a)
g.joue(GE[7]['items'], lambda it: it['f'] == 'face' or it['f'] == 'tube' or it['f'] == 'cyl')
for x in (-8.5, 33.5): [g.tube([(x + s_, 0, 9.9), (x + s_, 1.95, 9.9)], .05, BOIS, '#e0b184', 7) for s_ in (-1.7, 1.7)]; g.tube([(x - 1.85, 1.86, 9.9), (x + 1.85, 1.86, 9.9)], .035, BOIS, '#e0b184', 6)
deb('herbes, filets')
# ---------- grève
g.joue(GE[25]['items'], lambda it: it['f'] in ('box', 'gable') and it['m'][12] < -60 and it['m'][14] < -10)
for i, (c, c2) in enumerate((('#e8412c', '#fff6ea'), ('#fff6ea', '#2f7fb0'), ('#f0b62a', '#fff6ea'), ('#fff6ea', '#2f8f86'), ('#2f7fb0', '#fff6ea'))): # cabines de bain
    with g.a((-66 - i * 2.2, -1.62, -12.6), ry(.1 * i)):
        W, H, d = 1.74, 2.15, 1.7; g.boite((0, .09, .1), (W + .24, .18, d + .5), BOIS, '#e8c79a', b=.02, vert=0); [g.boite((sx * (W / 2 - .1), -.25, sz * (d / 2 - .1)), (.14, .7, .14), BOIS, '#c99a6c', b=.01) for sx in (-1, 1) for sz in (-1, 1)]; y0 = .18
        for r_, w_, z_ in ((0, W, d / 2), (np.pi, W, d / 2), (P2, d, W / 2), (-P2, d, W / 2)):
            with g.a((0, y0, 0), ry(r_)):
                n = int(round(w_ / .218)); [g.boite((-w_ / 2 + (k + .5) * w_ / n, H / 2 + (0 if r_ in (P2, -P2) else .24 * (1 - abs((k + .5) * 2 / n - 1)) * 1.45), z_ - .02), (w_ / n - .008, H + (0 if r_ in (P2, -P2) else .48 * (1 - abs((k + .5) * 2 / n - 1)) * 1.45), .04), PEINT, (c, c2)[k % 2], b=0, vert=1, faces='xXYZ') for k in range(n)]; [g.boite((q * (w_ / 2), H / 2, z_), (.09, H, .09), PEINT, BL, b=.01, vert=1) for q in (-1, 1)]
        R_ = .72; yh = y0 + H
        for q in (-1, 1): v = [(q * (W / 2 + .20), yh - .16, d / 2 + .18), (q * (W / 2 + .20), yh - .16, -d / 2 - .18), (0, yh + R_, -d / 2 - .18), (0, yh + R_, d / 2 + .18)]; g.quad(*(v if q > 0 else [v[1], v[0], v[3], v[2]]), ARDOISE, te('#5a6a96', ARDOISE)); w2 = [V(*x) - V(0, .05, 0) for x in v]; g.quad(*([w2[1], w2[0], w2[3], w2[2]] if q > 0 else w2), BOIS, '#d8b48a'); [g.tube([(q * (W / 2 + .20), yh - .17, z_), (0, yh + R_ - .01, z_)], .035, UNI, BL, 5) for z_ in (d / 2 + .18, -d / 2 - .18)]
        g.tube([(0, yh + R_ + .02, d / 2 + .2), (0, yh + R_ + .02, -d / 2 - .2)], .045, UNI, '#fff6ea', 6); g.tour([(0, 0), (.06, .05), (.0, .16)], UNI, '#ffc81f', 8, (0, yh + R_ + .03, d / 2 + .18))
        g.boite((0, y0 + .92, d / 2 + .03), (.78, 1.84, .05), PEINT, c2 if c2 != '#fff6ea' else c, b=.012, vert=1); g.boite((0, y0 + 1.88, d / 2 + .03), (.92, .09, .08), PEINT, BL, b=.01); [g.boite((q * .43, y0 + .93, d / 2 + .03), (.08, 1.86, .08), PEINT, BL, b=.01, vert=1) for q in (-1, 1)]; g.tour([(.13, 0), (.13, .03), (0, .03)], VERRE, BL, 14, (0, y0 + 1.5, d / 2 + .05)) if False else None; g.boite((.28, y0 + .95, d / 2 + .075), (.05, .05, .05), METAL, '#e8b64a', b=.01); [g.boite((0, y0 + y, d / 2 + .06), (.76, .08, .02), PEINT, BL, b=0) for y in (.35, 1.5)]
# laisse de mer : algues sèches, bois flotté, coquilles, étoiles (rien qui arrête le pas)
for zl, n in ((23.5, 150), (17., 60), (8.5, 34)):
    for _ in range(n): x = -118 + r.rand() * 68; z = zl + 2.2 * np.sin(x * .13 + zl) + r.normal() * .5; y = float(relief(x, z)); g.touffe((x, y + .02, z), r.uniform(.14, .34), (0, 1, .3), 7, .15)
for _ in range(46): x, z = -116 + r.rand() * 66, r.uniform(-8, 27); y = float(relief(x, z)); a = r.rand() * 6.28; l = r.uniform(.25, .8); g.tube([(x, y + .03, z), (x + np.sin(a) * l * .5, y + .05 + r.rand() * .04, z + np.cos(a) * l * .5), (x + np.sin(a + .3) * l, y + .03, z + np.cos(a + .3) * l)], [.035, .03, .012], BOIS, '#f4e6d6', 5)
for _ in range(150): # coquilles et galets
    x, z = -118 + r.rand() * 69, r.uniform(-10, 27); y = float(relief(x, z)); e = r.uniform(.035, .085)
    if r.rand() < .55:
        with g.a((x, y + .01, z), ry(r.rand() * 6.28)): k = 7; v = [(0, .0, -e * .8)] + [(np.sin(t_) * e, e * .28 * np.cos((j - (k - 1) / 2) * .8), np.cos(t_) * e) for j, t_ in enumerate(np.linspace(-1.25, 1.25, k))] + [(0, e * .42, .1 * e)]; g.add(v, [(k + 1, j, j + 1) for j in range(1, k)] + [(k + 1, 0, 1), (k + 1, k, 0)], np.array(v)[:, [0, 2]], UNI, ('#fff3e6', '#f6c9b0', '#e8d8f0', '#ffdfae')[r.randint(4)])
    else: g.rocher((x, y + e * .2, z), e * r.uniform(1., 2.2), (1.2, .5, 1), 1, t=('#cfd3e0', '#e6dcd0', '#b4b8cc')[r.randint(3)])
for x, z in ((-61, 12), (-72, 20), (-88, 15), (-54, 21), (-97, 24)): y = float(relief(x, z)); a0 = r.rand() * 6; [g.tube([(x, y + .035, z), (x + np.sin(a0 + k * 1.2566) * .16, y + .03, z + np.cos(a0 + k * 1.2566) * .16)], [.045, .014], UNI, '#f08a4a', 6) for k in range(5)]
# ---------- route noyée, épave
g.loin = 1; g.joue(GE[26]['items']); g.loin = 0; deb('grève et route noyée')
def epave():
    it = [i for i in GE[27]['items'] if i['f'] == 'boat'][0]; g.joue([it]); a = it['a']; x, y, z, rr = a[:4]; o = a[4]
    with g.a((x, y + 1.5, z), ry(rr) @ rx(o['rx'])):
        g.boite((-7, 5.6, 0), (5.0, 3.4, 4.6), PEINT, te('#c9bfa8', PEINT), b=.08); g.boite((-7, 7.4, 0), (5.6, .25, 5.2), METAL, '#8a6a52', b=.06); [g.boite((-4.46, 6.0, q), (.08, 1.0, 1.0), VERRE, BL, b=0) for q in (-1.4, 0, 1.4)]; [g.boite((-7 + p, 6.0, q * 2.32), (1.1, 1.0, .06), VERRE, BL, b=0) for p in (-1.4, 1.2) for q in (-1, 1)]; g.tour([(.62, 0), (.55, 2.6), (.62, 2.7), (.62, 2.9), (0, 2.9)], METAL, '#a8583a', 14, (-8.2, 7.5, 0)); g.tube([(3, 3, 0), (3.6, 13.5, .6)], [.22, .10], BOIS, '#b08a68', 8); g.tube([(3.3, 8, .3), (9.5, 6.2, 1.6)], [.12, .07], BOIS, '#b08a68', 7); [g.corde((3.5, 13, .6), p, .5, .03, '#8a8a70', 9) for p in ((13.6, 5.4, 0), (-4.6, 7.3, 2.0), (-4.6, 7.3, -2.0))]
        for i in range(9): u = -12 + i * 2.7; g.tube([(u, 4.4, q * 3.9) for q in (-1,)] + [(u, 5.3, -3.95)], .06, METAL, '#8a6a52', 5); g.tube([(u, 4.4, 3.9), (u, 5.3, 3.95)], .06, METAL, '#8a6a52', 5)
        for _ in range(60): g.touffe((r.uniform(-13, 12), r.uniform(-.5, 3.6), r.choice([-1, 1]) * r.uniform(3.2, 4.3)), r.uniform(.4, .8), (0, .3, 1), 7, .3)
epave(); g.loin = 1; g.joue(GE[27]['items'], lambda it: it['f'] == 'boat'); deb('épave')
g.joue(GE[28]['items']); deb('ville engloutie')
# ---------- Digue, hauteurs
def digue(it):
    if it['f'] == 'house': return False
    if it['f'] == 'lathe' or it['f'] == 'tree': return True
    return it['f'] == 'box' and (it['a'][3] == 5 or it['a'][3] in (150, 76))
g.joue(GE[29]['items'], digue)
with g.a((65.6, 0, 0), ry(-P2)): # le mur de béton : voiles, joints, larmier, bande orange
    for i in range(24): z0 = -55 + i * 6; g.quad((z0, -7, .10), (z0 + 5.94, -7, .10), (z0 + 5.94, 10.5, -.18), (z0, 10.5, -.18), BETON, ('#ffffff', '#eef2f6')[i % 2], nu=3, nv=4, uv0=(z0 % 3.4, 0)); g.boite((z0 + 2.97, 10.6, -.35), (5.96, .36, .8), BETON, BL, b=.05)
    g.quad((-55, 10.4, -.75), (89, 10.4, -.75), (89, 10.4, -5.4), (-55, 10.4, -5.4), BETON, '#dfe6ec', nu=40); [g.touffe((r.uniform(-50, 80), r.uniform(-.2, .5), .16), r.uniform(.2, .4), (0, .4, 1), 6, .6) for _ in range(40)]
g.enseigne(65.1, 5.9, 3, -P2, 9.0, 0, ENS2, '#1b2238', .14); g.enseigne(65.14, 2.0, 3, -P2, 4.4, 1, ENS2, '#ff6a3a', .10)
H1, H2 = '#e6f2c8', '#d8ecc8'
g.grp = 40
g.colline(8, 0, -146, [(92, 0), (80, 9), (56, 21), (26, 31), (0, 34)], 1.6, 52, 1., t=H1); g.colline(-108, -2, -96, [(52, 0), (40, 9), (22, 16), (0, 18)], 1., 34, 2.3, t=H2); g.colline(120, -4, -110, [(80, 0), (58, 17), (26, 26), (0, 28)], 1., 38, 3.1, t=H2); g.colline(-190, -5, 150, [(60, 0), (44, 13), (18, 20), (0, 21)], 1.6, 30, 4., t='#c4e0d0'); g.colline(210, -5, 190, [(70, 0), (50, 15), (20, 24), (0, 25)], 1.5, 30, 5., t='#c4e0d0')
g.grp = 0
def sol(x0, x1, z0, z1, y, n=26):
    U, W = np.meshgrid(np.linspace(x0, x1, n), np.linspace(z1, z0, 9)); Y = y + .22 * np.sin(U * .4) * np.sin(W * .5); v = np.stack([U, Y, W], 2).reshape(-1, 3); q = np.arange(len(v)).reshape(9, n); A, B, C, D_ = q[:-1, :-1].ravel(), q[:-1, 1:].ravel(), q[1:, 1:].ravel(), q[1:, :-1].ravel(); g.add(v, np.r_[np.c_[A, B, C], np.c_[A, C, D_]], v[:, [0, 2]] * [1, -1], HERBE, H1, doux=True)
sol(-68, 84, -80, -50.6, 2.95); sol(-122, -45.8, -45, -15.4, .06); sol(34.4, 84, -50.6, -17.8, 2.4); sol(-68, -14.4, -52, -34.4, 3.05); g.quad((34.2, 0, -16.4), (62, 0, -16.4), (62, 2.6, -18.2), (34.2, 2.6, -18.2), GRANIT, BL, nu=10); g.quad((45.4, 0, -6.4), (62, 0, -6.4), (62, 0, -16.6), (45.4, 0, -16.6), DALLE, '#e6e0d2', nu=6, nv=4)
k = 0
for it in GE[29]['items']: # bois sur les hauteurs : touffes larges, sans tronc visible de si loin
    if it['f'] != 'tree': continue
    x, y, z, e = it['a'][:4]; [g.touffe((x + r.normal() * 1.5 * e, y - 1.5 + e * (1.0 + r.rand() * 1.6), z + r.normal() * 1.2 * e), e * r.uniform(1.3, 1.9), (r.normal() * .4, 1, .6), 0, .5) for _ in range(5)]
for x, z, h in ((-52, -21, 6), (-66, -30, 7), (-24, -39, 6.5), (-33, -41, 7), (-38, -38, 6), (47, -20.5, 6.5), (57, -21.5, 7), (39, -48, 7), (62, -47, 7), (12, -66, 8), (-20, -66, 8), (41, -65, 8)): g.pin2(x, 2.9 if x > -46 else .1, z, h, .15, h / 4.5)
for i in range(60): x = r.uniform(-44, -16); g.touffe((x, 3.2 + .3, r.uniform(-49, -35)), r.uniform(.5, .9), (0, 1, .4), r.choice([0, 0, 6]), .8)
deb('digue et hauteurs')
# ---------- ce qui bouge : pontons, passerelle, bateaux (repère de groupe 1..17, position de repos = marée haute)
g.loin = 0; GR = []
def groupe(i, f):
    g.grp = len(GR) + 1; GR.append(GE[i]['m'])
    with g.rep(GE[i]['m']): f()
    g.grp = 0
def ponton():
    for i in range(10):
        x = 3 + i * 4
        for k in range(13): g.boite((x - 1.84 + k * .307, .155, 0), (.285, .05, 2.6), BOIS, np.ones(3) * r.uniform(.95, 1.18), b=.008, vert=2)
        for z in (-1.22, 1.22): g.boite((x, .06, z), (3.9, .16, .12), BOIS, '#c99a6c', b=.015, vert=0)
        for s_ in (-1, 1): g.tour([(.0, -.42), (.30, -.42), (.34, -.21), (.30, 0), (0, 0)], METAL, '#3f8fc4', 12, (x, 0, s_ * .95))
        i % 2 and g.boite((x, .24, 1.12), (.36, .10, .12), METAL, NO, b=.02)
    for x in (1.4, 11, 21, 31, 40.6): g.tour([(.14, -3.4), (.13, 2.8), (.16, 2.82), (.16, 2.92), (0, 3.02)], BOIS, '#d8a882', 10, (x, 0, 1.45))
    for x in (8, 28): g.caisse(x, .19, -.8, x, '#2f8fc4', False, h=.40); g.bouee(x + 1, .36, -.85, .17); g.glene(x - .9, .18, .8, .22)
def passerelle():
    for i in range(23): g.boite((0, -.03, -3.55 + i * .325), (1.6, .05, .30), BOIS, np.ones(3) * r.uniform(.98, 1.18), b=.008, vert=0)
    for s_ in (-1, 1): g.boite((s_ * .74, -.10, 0), (.09, .14, 7.4), METAL, '#c9d3dc', b=.015); g.garde([(s_ * .76, 0, -3.6), (s_ * .76, 0, 3.6)], .92, '#fbf3e0', '#c9d3dc', 1.4)
groupe(8, ponton); groupe(9, passerelle)
for i in range(15):
    it = dict(GE[10 + i]['items'][0]); o = dict(it['a'][-1]); o['nom'] = {5: 7}.get(i); o['coq'] = ('#b8322a', '#22345c')[i % 2]; it['a'] = it['a'][:-1] + [o]; groupe(10 + i, lambda: g.joue([it]))
deb('bateaux')
F_ = g.fusion(); print('sommets', len(F_['v']), 'triangles', len(F_['t']), 'touffes', len(g.F), bilan(g, F_))
np.savez(sys.argv[2], **F_, F=np.array(g.F), LP=np.array(g.LP), GR=np.array(GR, float), foyers=np.array([[-46, 62, -20, 12, 1.], [-15, 34, -45, -16, 1.], [-45, -14, -34, -20, .8], [52, 60, 12, 97, .7]]), eau=-2.45, ech=190.)
