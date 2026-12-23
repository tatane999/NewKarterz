"""Garde-robe de ville, modélisée par surfaces implicites pour les deux corps : vestes, cirés, manteaux, sweats, tabliers, salopettes, jupes, écharpes, bottes.
python tools/perso/habits.py g|f sortie.npz [pièce…]
Matières : 25 veste 26 parement (côtes, col, boutons) 27 écharpe et tablier 28 jupe et salopette 29 ciré 30 bottes · 2 et 5 : sweat imprimé comme un maillot"""
import sys; import bpy; import os; R = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, R); import pieces as Q; from pieces import *; from lib import *; import tete as T, corps as K, heros as X
c_, out = sys.argv[1:3]; seul = sys.argv[3:]; who = 'malo' if c_ == 'g' else 'ysee'; m = c_ == 'g'; g = K.G[who]; b_ = g['br']; ls = K.lisse; SH, EL, WR, U, NV = K.SH, K.EL, K.WR, K.U, K.NV
EX, EF, EA = (.0625, .0530, .0685) if m else (.0570, .0480, .0620); E_ = .008
RJ = [.121, .119, .113, .109, .108] if m else [.117, .113, .102, .096, .097]
def buste(p, o, L, pli=1.):
    """buste ample. L : [(hauteur, supplément de rayon)…] du bas vers la taille"""
    q = p * [1, 1, 1.30]; q[:, 2] += .009; t = K.torse(p, g, (.014 if m else .010) + o); P_ = [((0, y, 0), RJ[0] + o + r) for y, r in L] + [((0, .93, 0), RJ[2] + o), ((0, 1.04, 0), RJ[3] + o), ((0, 1.12, 0), RJ[4] + o)]; fl = polycap(q, [a for a, _ in P_], [r for _, r in P_]) / 1.12; d = smin(t, fl, .03); nr = np.abs(d) < .024
    if nr.any() and pli: r = p[nr]; an = np.arctan2(r[:, 0], (r[:, 2] + .007) * 1.15); y = r[:, 1]; d[nr] -= (K.plis(an * .110, y, K.PJ) * .8 * ls(.80, .90, y) + .0050 * np.sin(an * 5 + 1.3 + np.sin(an * 2)) * ls(.93, .70, y)) * pli
    return d
def manche(p, r, pli=1., fin=.408):
    e = K.sym(p); t = K.armT(p); v = (e - SH) @ NV; an = np.arctan2(e[:, 2] + .008, v); d = polycap(e, [SH - U * .004, SH + U * .10, EL, EL + U * .07, WR - U * .020], [x * (.94 if not m else 1) for x in r]); return d - pli * (.0036 * np.sin(t * 150 + 1.9 * np.sin(an + .6)) * np.exp(-((t - .222) / .060) ** 2) + .0030 * np.sin(t * 190 + 2.2 * np.cos(an)) * np.exp(-((t - .350) / .045) ** 2) + .0022 * np.sin(an * 3 + t * 20) * ls(.03, .10, t)), t
cou_ = lambda p, k=1.: np.where(p[:, 1] > 1.14, -(np.hypot(p[:, 0] / (EX * k), (p[:, 2] + .004) / (np.where(p[:, 2] + .004 > 0, EF, EA) * k)) - 1) * .058, -1.)
def coque(d, *cuts):  # tissu épais, coupé net ; rend (volume, distance au bord le plus proche)
    o = cuts[0]; [o := np.maximum(o, c) for c in cuts[1:]]; return smax(smax(d, -(d + E_), .002), o, .003), o
def zs(f, x, y, dos=False):  # profondeur de la surface en (x, y)
    z = np.linspace(.20, 0, 400) * (-1 if dos else 1); p = np.stack([np.full(400, x), np.full(400, y), z], 1); return z[np.argmax(f(p) < 0)]
def bord(fo, a, k=1.): x = np.sin(a) * EX * k; z = np.where(np.cos(a) > 0, EF, EA) * np.cos(a) * k - .004; q = np.stack([x, np.full(len(a), 1.34), z], 1); [q.__setitem__((slice(None), 1), q[:, 1] - np.clip(fo(q), -.004, .02) * .7) for _ in range(50)]; return q
def bas_(v, W):  # sous la taille : le pan suit les deux cuisses en douceur, sans se fendre
    y, x = v[:, 1], v[:, 0]; b = (y < .905) & (np.abs(x) < .30); k = ls(.875, .64, y) * .88; s = ls(-.075, .075, x); w = np.zeros_like(W); w[:, 13] = k * s; w[:, 17] = k * (1 - s); w[:, 0] = 1 - k; f = ls(.905, .875, y)[:, None]; W[b] = (W * (1 - f) + w * f)[b]; return W
F = {}
def piece(nom, f, lo, hi, step, tris, mats, fo=None, ov=None, W=None, sym=False):
    """mats : [(matière, zone)…], zone(v) > 0 ; coupées net l'une contre l'autre"""
    v, t, n = mesh(f, lo, hi, step, tris)
    if fo is not None: inn = (fo(v) < -E_ * .55) & (ov(v) < -.030); k = ~inn[t].all(1); u, i = np.unique(t[k], return_inverse=True); v, t, n = v[u], i.reshape(-1, 3), n[u]
    if sym: v, t, n = X.miroir(v, t, n)
    VV, TT, NN, MM, o = [], [], [], [], 0
    for mt, z in mats:
        a, b, c = (v, t, n) if z is None else tranche(v, t, n, z(v)); 
        if len(b): VV.append(a); TT.append(b + o); NN.append(c); MM.append(np.full(len(a), mt)); o += len(a)
    v, t, n, mt = np.concatenate(VV), np.concatenate(TT), np.concatenate(NN), np.concatenate(MM); w = X.poids(v) if W is None else W(v); add(nom, v, t, n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-6), mt, w)
def joint(nom, v, t, n, mat, W):  # ajoute un morceau à une pièce déjà faite
    q = Q.P[nom]; o = len(q['v']); q['t'] = np.r_[q['t'], t + o]; q['v'] = np.r_[q['v'], v]; q['n'] = np.r_[q['n'], n]; q['on'] = np.r_[q['on'], n]; q['mat'] = np.r_[q['mat'], np.full(len(v), mat)]; q['W'] = np.r_[q['W'], W]; q['ex'] = np.zeros((len(q['v']), 4), np.float32)
def boutons(nom, fo, L, r=.0085, mat=26, plat=.42):
    for x, y in L: z = zs(fo, x, y); c = V(x, y, z + .0015); nr = grad(fo, c[None], 2e-3)[0]; f = lambda p: np.maximum(np.linalg.norm((p - c) - ((p - c) @ nr)[:, None] * nr, axis=1) - r, np.abs((p - c) @ nr) - r * plat) - .0012; v, t, n = mesh(f, tuple(c - r * 1.7), tuple(c + r * 1.7), r * .28, 90); joint(nom, v, t, n, mat, bas_(v, X.poids(np.repeat(c[None], len(v), 0))))
def tubes(nom, L, mat, W=None):
    for pts, rr in L: pts = np.array(pts, float); f = lambda p: polycap(p, list(pts), rr); lo, hi = pts.min(0) - max(rr) * 2, pts.max(0) + max(rr) * 2; v, t, n = mesh(f, tuple(lo), tuple(hi), min(rr) * .55, 260); joint(nom, v, t, n, mat, X.poids(v) if W is None else W(v))
LO, HI = (-.50, .42, -.22), (.50, 1.36, .20)
def veut(n): return not seul or n in seul
reset()
R_ = [.052, .052, .047, .044, .037]; faits = []
# ---------- sweat à capuche : corps imprimé, côtes à la taille et aux poignets, poche ventrale, cordons
def capuche(p, k=1.):
    a = np.arctan2(p[:, 0], p[:, 2] + .012); dv = (1 - np.cos(a)) / 2; c = np.stack([np.sin(a) * .080, 1.250 - .012 * np.cos(a) + .020 * dv, np.cos(a) * .070 - .012 + .004 * np.cos(a)], 1); r = .0135 + .0135 * dv; w = (p - c) * [1, .72, 1]; d = np.linalg.norm(w, axis=1) - r
    s = ellipsoid(p, (0, 1.198, -.112), (.088 * k, .076 * k, .034)); d = smin(d, s, .034); cr = ellipsoid(p, (0, 1.292, -.092), (.056, .050, .024)); d = smax(d, -cr, .012); a2 = np.abs(p[:, 0]); return d + .0022 * np.sin(p[:, 0] * 70 + p[:, 1] * 40) * ls(-.05, -.09, p[:, 2])
def sweat(p):
    d = buste(p, .009, [(.72, -.002), (.80, .010)]); y = p[:, 1]; x = np.abs(p[:, 0]); d = smin(d, manche(p, R_)[0], .036); t = K.armT(p); co = ls(.806, .800, y); d += co * .0075 + ls(.378, .382, t) * (y > .9) * .0050 * (x > .2)
    po = ls(.112, .106, x + .55 * np.maximum(y - .855, 0)) * ls(.808, .812, y) * ls(.932, .926, y) * (p[:, 2] > 0); return d - .0045 * po
sw = lambda p: coque(sweat(p), .772 - p[:, 1], cou_(p, 1.06), np.where(np.abs(p[:, 0]) > .2, K.armT(p) - .405, -1))
if veut('sweat'):
    piece('sweat', lambda p: sw(p)[0], LO, HI, .0052, 6800, [(26, lambda v: np.maximum(.806 - v[:, 1], np.where(np.abs(v[:, 0]) > .2, K.armT(v) - .380, -1))), (2, lambda v: np.minimum(np.minimum(v[:, 1] - .806, .070 - K.armT(v)), 1)), (5, lambda v: np.minimum(K.armT(v) - .070, .380 - K.armT(v)))], sweat, lambda p: sw(p)[1]); faits.append('sweat')
    v, t, n = mesh(capuche, (-.13, 1.09, -.17), (.13, 1.34, .11), .0046, 2600); joint('sweat', v, t, n, 26, X.poids(v)); so = lambda p: np.minimum(sweat(p), capuche(p)); tubes('sweat', [([(s * .020, 1.232, zs(so, s * .020, 1.232) + .002), (s * .024, 1.195, zs(so, s * .024, 1.195) + .003), (s * .026, 1.135 + s * .008, zs(so, s * .026, 1.135) + .003)], [.0030, .0030, .0042]) for s in (1, -1)], 3)
# ---------- vestes et manteaux ouverts
def ouvert(nom, bas, R=R_, o=.010, L=None, cotes=False, col='droit', w=((.76, .034), (1.0, .040), (1.2, .046)), sans=False, mat=25, matelas=False, tris=6200, poches=None, bout=(), ferme=False):
    L = L or [(.72, .004), (.80, .012)]; cw = curve([a for a, _ in w], [b for _, b in w])
    def fo(p):
        y = p[:, 1]; d = buste(p, o, L, .5 if matelas else 1.)
        if not sans: d = smin(d, manche(p, R)[0], .036)
        if matelas: d -= .0062 * np.abs(np.cos((y - .79) / .064 * np.pi)) ** .55 - .004
        if cotes: d += ls(bas + .034, bas + .028, y) * .0085 + (np.abs(p[:, 0]) > .2) * ls(.378, .382, K.armT(p)) * .0055
        if poches: px, py, lx, ly = poches; x = np.abs(p[:, 0]); d -= .0040 * ls(lx + .004, lx - .002, np.abs(x - px)) * ls(ly + .004, ly - .002, np.abs(y - py)) * (p[:, 2] > 0) + .0030 * ls(lx + .007, lx + .001, np.abs(x - px)) * ls(.014, .009, np.abs(y - py - ly)) * (p[:, 2] > 0)
        return d
    def cut(p):
        c = [bas - p[:, 1] - .006 * np.cos(p[:, 0] * 14), cou_(p, 1.10)]
        if not ferme: c.append(np.where(p[:, 2] > 0, cw(np.clip(p[:, 1], bas - .02, 1.30)) - np.abs(p[:, 0]), -1))
        c.append(np.where(np.abs(p[:, 0]) > .2, K.armT(p) - .407, -1) if not sans else np.minimum(K.armT(p) + .004, .086 - np.linalg.norm(K.sym(p) - K.SH - K.armT(p)[:, None] * K.U, axis=1))); return coque(fo(p), *c)
    cot = lambda v: np.maximum(bas + .031 - v[:, 1], np.where(np.abs(v[:, 0]) > .2, K.armT(v) - .380, -1)); M_ = [(26, cot), (mat, lambda v: -cot(v))] if cotes else [(mat, None)]
    if not cotes and not sans: pa = lambda v: np.where(np.abs(v[:, 0]) > .2, K.armT(v) - .372, -1); M_ = [(26, pa), (mat, lambda v: -pa(v))]
    piece(nom, lambda p: cut(p)[0], (LO[0], bas - .03, LO[2]), HI, .0052, tris, M_, fo, lambda p: cut(p)[1], W=lambda v: bas_(v, X.poids(v))); faits.append(nom); A = np.linspace(-np.pi, np.pi, 73); Y = bord(fo, A, 1.10)[:, 1]
    if col == 'droit' or col == 'montant':
        h = .030 if col == 'droit' else .046
        def fc(p): a = np.arctan2(p[:, 0] / EX, (p[:, 2] + .004) / np.where(p[:, 2] + .004 > 0, EF, EA)); y = p[:, 1] - np.interp(a, A, Y); r = np.hypot(p[:, 0] / EX, (p[:, 2] + .004) / np.where(p[:, 2] + .004 > 0, EF, EA)) - 1.12 - .9 * np.maximum(y, 0); d = smax(np.abs(r * .058) - .0050, np.maximum(y - h, -.014 - y), .003); return smax(d, np.where(p[:, 2] > 0, (.012 if ferme else .030) + .25 * np.maximum(y, 0) - np.abs(p[:, 0]), -1), .003)
        v, t, n = mesh(fc, (-.13, 1.15, -.13), (.13, 1.36, .12), .0036, 1300); joint(nom, v, t, n, 26, X.poids(v))
    elif col == 'rabat': v, t, n = X.col('malo', fo, lambda a: bord(fo, a, 1.08) - V(0, .005, 0)); joint(nom, v, t, n, 26, X.poids(v))
    elif col == 'capuche': v, t, n = mesh(lambda p: capuche(p * [.96, 1, .96]), (-.14, 1.09, -.18), (.14, 1.34, .12), .0048, 2400); joint(nom, v, t, n, mat, X.poids(v))
    if bout: boutons(nom, fo, bout)
if veut('blouson'): ouvert('blouson', .772, cotes=True, poches=(.082, .855, .003, .036))
if veut('manteau'): ouvert('manteau', .520, L=[(.50, .062), (.62, .046), (.70, .034), (.80, .016)], w=((.50, .075), (.76, .046), (1.0, .036), (1.2, .044)), col='montant', poches=(.098, .790, .030, .012), tris=7000, bout=[(s * (.036 + .013), y) for s in (1, -1) for y in (1.10, 1.02, .94)])
if veut('blazer'): ouvert('blazer', .715, L=[(.68, .024), (.80, .016)], w=((.70, .040), (.80, .016), (.92, .010), (1.05, .026), (1.2, .050)), col='rabat', poches=(.080, .815, .034, .010), bout=[(-.022, .945), (-.022, .875)])
if veut('gilet'): ouvert('gilet', .765, o=.026, sans=True, matelas=True, col='montant', w=((.76, .012), (1.0, .014), (1.2, .030)), tris=5600)
if veut('cire'): ouvert('cire', .560, o=.013, L=[(.54, .066), (.64, .050), (.72, .036), (.80, .020)], R=[.056, .056, .052, .050, .046], col='capuche', mat=29, ferme=True, poches=(.092, .800, .036, .034), tris=6400, bout=[(0, y) for y in (1.14, 1.04, .94, .84, .74)])
# ---------- tablier et salopette : panneaux posés sur le buste
hull = lambda p, o: smin(buste(p, o, [(.44, .092), (.56, .080), (.64, .062), (.71, .042), (.80, .014)], .5), 9. + p[:, 0] * 0, .001)
def panneau(d, e, *cuts): o = cuts[0]; [o := np.maximum(o, c) for c in cuts[1:]]; return smax(smax(d, -(d + e), .0015), o, .003)
if veut('tablier'):
    fo = lambda p: hull(p, .004) - .0030 * np.sin(p[:, 0] * 55) * ls(.86, .60, p[:, 1]); xb = curve([.50, .66, .80, .87, .93, 1.10], [.190, .172, .148, .128, .092, .072])
    def ft(p): y = p[:, 1]; x = np.abs(p[:, 0]); z = p[:, 2]; d = fo(p); a = panneau(d, .006, x - xb(np.clip(y, .5, 1.1)), np.maximum(.545 - y + 2.2 * np.maximum(x - .13, 0) ** 2 * 9, y - 1.105 - .012 * np.cos(x * 30)), -z - .02); ce = panneau(d - .002, .007, np.abs(y - .872) - .011); br = panneau(d - .001, .006, np.abs(x - .060 + .10 * np.maximum(y - 1.10, 0)) - .0095, 1.085 - y, cou_(p, 1.02)); nd = np.minimum(ellipsoid(p, (0, .872, zb), (.014, .012, .012)), np.minimum(polycap(K.sym(p), [(.004, .874, zb), (.045, .890, zb - .012), (.052, .862, zb - .010), (.006, .870, zb)], [.006, .008, .008, .005]), polycap(p * [1, 1, 1], [(.006, .868, zb), (.024, .80, zb - .006), (.030, .735, zb - .016)], [.006, .008, .010]))); return np.minimum(np.minimum(a, ce), np.minimum(np.where(y > 1.0, br, 9), nd))
    zb = zs(fo, 0, .872, True) - .004; piece('tablier', ft, (-.23, .50, -.18), (.23, 1.34, .21), .0044, 5200, [(27, None)], W=lambda v: bas_(v, X.poids(v))); faits.append('tablier'); f2 = lambda p: np.where((np.abs(np.abs(p[:, 0]) - .0) < .060) & (np.abs(p[:, 1] - .775) < .040) & (p[:, 2] > 0), fo(p) - .0055 * ls(.060, .056, np.abs(p[:, 0])) * ls(.040, .036, np.abs(p[:, 1] - .775)), 9); v, t, n = mesh(lambda p: smax(smax(f2(p), -(fo(p) + .001), .001), np.maximum(np.abs(p[:, 0]) - .058, np.abs(p[:, 1] - .775) - .038), .002), (-.08, .72, .02), (.08, .83, .17), .0034, 700); joint('tablier', v, t, n, 27, bas_(v, X.poids(v)))
if veut('salopette'):
    fo = lambda p: buste(p, .0035, [(.72, .008), (.80, .006)], .6); xb = curve([.76, .86, .92, 1.00, 1.10], [.16, .150, .112, .086, .078])
    def fs_(p): y = p[:, 1]; x = np.abs(p[:, 0]); z = p[:, 2]; d = fo(p); av = z > -.010; h = np.where(av, 1.105, 1.02 - .9 * x); a = panneau(d, .006, np.where(av, x - xb(np.clip(y, .76, 1.1)), x - np.interp(y, [.76, .86, .95, 1.02], [.16, .150, .10, .05])), y - h, .800 - y); br = panneau(d - .0022, .0075, np.abs(x - np.where(av, .064, .064 - .42 * np.maximum(1.17 - y, 0))) - .0125, np.where(av, 1.070, .985) - y, cou_(p, 1.02)); return np.minimum(a, np.where(y > .95, br, 9))
    piece('salopette', fs_, (-.19, .77, -.16), (.19, 1.34, .16), .0044, 3800, [(28, None)], W=lambda v: X.poids(v)); faits.append('salopette'); boutons('salopette', lambda p: fo(p) - .0025, [(.064, 1.088), (-.064, 1.088)], .0095)
    v, t, n = mesh(lambda p: smax(smax(fo(p) - .0045, -(fo(p) + .001), .001), np.maximum(np.abs(p[:, 0]) - .046, np.abs(p[:, 1] - 1.005) - .036), .002), (-.06, .95, .02), (.06, 1.06, .16), .0032, 600); joint('salopette', v, t, n, 28, X.poids(v))
# ---------- jupe plissée
if veut('jupe'):
    def fj_(p): y = p[:, 1]; q = p * [1, 1, 1.16]; q[:, 2] += .008; a = np.arctan2(p[:, 0], q[:, 2]); h = np.clip((.862 - y) / .28, 0, 1.1); r = .1005 * g['ha'] + .010 * ls(0, .2, h) + .135 * np.maximum(h - .30, 0) ** 1.15; pl = np.abs(((a * 22 / (2 * np.pi)) % 1) - .5) * 2; return (np.hypot(q[:, 0], q[:, 2]) - r - (.017 * pl ** 1.6 - .007) * ls(.30, .75, h)) * .86 
    fj2 = lambda p: smax(smax(fj_(p), -(fj_(p) + .006), .0015), np.maximum(.592 - p[:, 1], p[:, 1] - .862), .002); ce = lambda p: smax(smax(fj_(p) - .0035, -(fj_(p) + .003), .001), np.abs(p[:, 1] - .850) - .013, .002)
    piece('jupe', fj2, (-.24, .57, -.21), (.24, .89, .20), .0044, 5200, [(28, None)], fj_, lambda p: .592 - p[:, 1], W=lambda v: bas_(v, X.poids(v))); faits.append('jupe'); v, t, n = mesh(ce, (-.16, .82, -.14), (.16, .88, .13), .0042, 500); joint('jupe', v, t, n, 26, bas_(v, X.poids(v)))
# ---------- col du maillot : rabat plus court que celui de pieces.py (il le remplace)
if veut('col'):
    import inspect; NS = dict(vars(X)); exec(inspect.getsource(X.col).replace('.030 + .017', '.0175 + .0125').replace('.026 + .005', '.021 + .004'), NS); fjy = K.jersey(who); v, t, n = NS['col']('malo', fjy, lambda a: bord(fjy, a, .965) - V(0, .004, 0)); add('col', v, t, n, 3, X.poids(v)); faits.append('col')
# ---------- écharpe nouée, col roulé
if veut('echarpe'):
    def fe(p):
        a = np.arctan2(p[:, 0], p[:, 2] + .010); dv = (1 - np.cos(a)) / 2; o = None
        for i, (dy, k, ph) in enumerate(((0, 1., .4), (.020, .90, 2.2))): c = np.stack([np.sin(a) * .082 * k, 1.246 + dy + .016 * dv + .005 * np.sin(a * 2 + ph), np.cos(a) * .074 * k - .010], 1); d = np.linalg.norm((p - c) * [1, .82, 1], axis=1) - .0200 - .0022 * np.sin(a * 9 + p[:, 1] * 160 + ph); o = d if o is None else smin(o, d, .005)
        for x0, x1, y1 in ((.026, .050, .985), (.012, -.012, 1.045)): 
            z = zt; pts = [(x0, 1.236, z(1.236) + .012), (x0 + .4 * (x1 - x0), 1.16, z(1.16) + .013), (x1, y1, z(y1) + .012)]; q = p * [1, 1, 1]; A_, B_ = np.array(pts[0]), np.array(pts[2]); s = np.clip((1.236 - p[:, 1]) / (1.236 - y1), 0, 1); cx = x0 + (x1 - x0) * s; cz = np.interp(p[:, 1], Yz, Zz) + .012; d = np.maximum(np.maximum(np.abs(p[:, 0] - cx) - .024 - .004 * s, np.abs(p[:, 2] - cz) - .0052 - .0016 * np.sin((p[:, 0] - cx) * 210)), np.maximum(p[:, 1] - 1.250, y1 - p[:, 1] + .006 * np.abs(np.sin((p[:, 0] - cx) * 330)))) - .0018; o = smin(o, d, .008)
        return o
    fjx = lambda p: buste(p, .003, [(.72, 0), (.80, 0)], 0); Yz = np.linspace(.9, 1.26, 40); Zz = np.array([zs(fjx, .02, y) for y in Yz]); zt = lambda y: float(np.interp(y, Yz, Zz)); piece('echarpe', fe, (-.13, .96, -.13), (.13, 1.33, .16), .0036, 3600, [(27, None)]); faits.append('echarpe')
if veut('roule'):
    A = np.linspace(-np.pi, np.pi, 73); fjy = K.jersey(who); Y = bord(fjy, A, 1.)[:, 1]
    def fr_(p): a = np.arctan2(p[:, 0] / EX, (p[:, 2] + .004) / np.where(p[:, 2] + .004 > 0, EF, EA)); y = p[:, 1] - np.interp(a, A, Y); H = .040 + .006 * np.cos(a + np.pi); r = np.hypot(p[:, 0] / EX, (p[:, 2] + .004) / np.where(p[:, 2] + .004 > 0, EF, EA)) - .97 + .8 * np.clip(y, 0, .05); return smax(np.abs(r * .058) - .0065 - .0009 * np.sin(a * 60), np.abs(y - H / 2 + .008) - H / 2 - .006, .006)
    piece('roule', fr_, (-.09, 1.17, -.10), (.09, 1.35, .08), .0034, 1500, [(3, None)]); faits.append('roule')
# ---------- bottes de caoutchouc
if veut('bottes'):
    fc = K.chaussure(who)
    def fb(p): e = K.sym(p); y = p[:, 1]; q = np.stack([e[:, 0] - .0845, y, e[:, 2] + .016], 1); r = np.interp(y, [.06, .10, .18, .27, .345], [.036, .037, .046, .055, .059]); tg = (np.hypot(q[:, 0], q[:, 2] * .94) - r - .0016 * np.sin(y * 150 + 2 * np.sin(np.arctan2(q[:, 0], q[:, 2]) * 2)) * np.exp(-((y - .13) / .035) ** 2) - .0035 * ls(.334, .338, y)) * .95; tg = smax(tg, .055 - y, .01); s = polycap(e * [1, 1.12, 1], [(.0850, .052, -.040), (.0875, .050, .020), (.0900, .040, .085), (.0885, .036, .122)], [.0400, .0405, .0385, .0335]); s = smax(s, -y, .004); sm = polycap(e * [1, 0, 1], [(.0850, 0, -.040), (.0875, 0, .020), (.0900, 0, .085), (.0885, 0, .122)], [.0430, .0425, .0425, .0375]); s = np.minimum(s, smax(sm, np.abs(y - .010) - .011, .003)); d = smin(tg, s, .030); return smax(smax(np.where(y > .12, tg, d), y - .350, .003), -(np.maximum(np.hypot(q[:, 0], q[:, 2] * .94) - r + .006, .20 - y)), .002)
    piece('bottes', fb, (.0, -.008, -.12), (.175, .37, .185), .0040, 2600, [(26, lambda v: .021 - v[:, 1]), (30, lambda v: v[:, 1] - .021)], sym=True); faits.append('bottes')
for q in faits: Q.ao([q], [q], [])
D = {}
for q in faits:
    p = Q.P[q]; W = np.maximum(p['W'], 0); si = np.argsort(-W, axis=1)[:, :4]; sw_ = np.take_along_axis(W, si, 1); sw_ /= np.maximum(sw_.sum(1, keepdims=True), 1e-6); s = np.round(sw_ * 255).astype(int); s[:, 0] += 255 - s.sum(1); N = c_ + '_' + q
    D.update({N + '.pos': np.round(p['v'] * 16000).astype('<i2'), N + '.nor': np.round(p['n'] * 127).astype('i1'), N + '.out': np.round(p['on'] * 127).astype('i1'), N + '.mat': np.stack([p['mat'], np.round(np.clip(p['ao'], 0, 1) * 255)], 1).astype('u1'), N + '.ex': np.zeros((len(p['v']), 4), 'i1'), N + '.si': si.astype('u1'), N + '.sw': np.clip(s, 0, 255).astype('u1'), N + '.idx': p['t'].astype('<u2')}); print(N, len(p['v']), 'sommets', len(p['t']), 'triangles', flush=True)
np.savez(out, **D)
