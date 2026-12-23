"""Pièces des personnages de tout le jeu : têtes, corps, vêtements, accessoires. Chaque personnage est assemblé en jeu à partir de ces pièces.
python tools/perso/pieces.py groupe [sortie]   groupes : g (corps garçon) f (corps fille) t (têtes) a (accessoires)  ->  .npz, puis assemble.mjs
Matières : 0 visage 1 peau 2 maillot 3 col 4 bas 5 manche longue 6 poignet 7 chaussette 8 chaussure 9 cheveux 11 dessous des cheveux 13 gant 14 accessoire A 15 accessoire B 16 verre 17 barbe 18 noir verni"""
import sys, os; R = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(R, '..', 'slice')); from lib import *; import tete as T, corps as K; sys.path.insert(0, R); import athlete, heros as X
ls = K.lisse; V = lambda *a: np.array(a, float)
# ---------- cinq têtes : la mâchoire, les joues et le menton changent ; le crâne reste le même, les coiffures s'y posent toutes
b = T.P['malo']; v_ = lambda k, d: [round(x + y, 2) for x, y in zip(b[k], d + [0] * (16 - len(d)))]
T.P['costaud'] = dict(b, w=v_('w', [5, 9, 11, 12, 9, 6, 3.5, 2, 1]), f=v_('f', [2, 1.5, 1.2, .5]))
T.P['enfant'] = dict(b, w=v_('w', [-1, -1, -1, 1.5, 4.5, 5.5, 3.5, 1.5]), f=v_('f', [-3, -2, -1.2, -.5, .6, .8]))
T.P['ancien'] = dict(b, w=v_('w', [2, 3, 3.5, 1.5, -2.5, -3.5, -.5, 0]), f=v_('f', [2, 1.6, 1, 0, -.8, -1]))
T.P['ancienne'] = dict(T.P['ysee'], w=[7, 20, 31, 46, 61, 72.5, 82, 88, 91, 94, 94.5, 89.5, 74, 52, 27, 6])
K.G['costaud'] = dict(K.G['malo'])
KC = dict(g=.15, f=.19)
P = {}
def add(nom, v, t, n, mat, W, on=None, ex=None): P[nom] = dict(v=v, t=t, n=n, on=n if on is None else on, mat=np.full(len(v), mat) if np.isscalar(mat) else mat, W=W, ex=np.zeros((len(v), 4), np.float32) if ex is None else ex)
def tetew(n): W = np.zeros((n, 64), np.float32); W[:, 4] = 1; return W
def cran(p, k): return X.crane(p, k)
def tete(nom, who, k, tris=6200):
    f = T.tete(who); v, t, n = mesh(f, (-.12, 1.32, -.15), (.12, 1.61, .12), .0030, tris); q = (v - V(0, 1.455, -.012)) / [.098, .150, .108]; q /= np.linalg.norm(q, axis=1, keepdims=True); fr = ls(.0, .05, v[:, 2]) * ls(.085, .072, np.abs(v[:, 0])); sn = n * (1 - .62 * fr[:, None]) + q * .62 * fr[:, None]; sn /= np.linalg.norm(sn, axis=1, keepdims=True); add(nom, cran(v, k), t, sn, 0, tetew(len(v)), on=n)
LIM = {  # ligne basse du dessous des cheveux, en degrés, selon l'azimut
 'm': [29, 25, 12, 8, -26, -30], 'f': [27, 23, 12, 8, -26, -30], 'ras': [34, 30, 10, 2, -30, -36]}
def calotte(nom, who, k, l, ep):
    cf = lambda p: T.tete(who, False)(p) - ep[0] - ep[1] * ls(1.49, 1.56, p[:, 1]); v, t, n = mesh(cf, (-.13, 1.36, -.16), (.13, 1.63, .13), .005, 2600 if l == 'ras' else 1500); az = np.abs(np.degrees(np.arctan2(v[:, 0], v[:, 2] + .012))); el = np.degrees(np.arctan2(v[:, 1] - 1.47, np.hypot(v[:, 0], v[:, 2] + .012))); xs = [0, 45, 70, 95, 125, 180]; lim = np.interp(az, xs, LIM[l])
    if l == 'ras': lim = np.interp(az, [0, 30, 44, 56, 66, 74, 84, 96, 108, 125, 180], [24.5, 24, 21, 10, 6, -8, -10, 4, -8, -30, -38])
    v, t, n = tranche(v, t, n, el - lim); e = np.zeros((len(v), 4), np.float32); e[:, 1] = .15; e[:, 3] = 1; add(nom, cran(v, k), t, n, 11 if l != 'ras' else 12, tetew(len(v)), ex=e)
def pantalon(who):
    g = K.G[who]; m = who == 'malo'; fj_ = K.jersey(who)
    def f(p):
        e = K.sym(p); q = p * [1, 1, 1.22]; q[:, 2] += .008; h = capsule(q, (0, .80, 0), (0, .90, 0), .110 * g['ha'], .102 * g['ha']) / 1.08; l = polycap(e, [(.062, .83, -.002), (.078, .66, .000), (.082, .47, .004), (.084, .28, -.012), (.0845, .06, -.018)], [.078 * g['ha'], .076 * g['ja'], .064 * g['ja'], .0595 * g['ja'], .0620 * g['ja']]); d = smin(h, l, .016); nr = np.abs(d) < .022
        if nr.any():
            r = p[nr]; x, y, z = np.abs(r[:, 0]), r[:, 1], r[:, 2]; sg = np.sign(r[:, 0]); an = np.arctan2(z + .008, x - .083); u = an * .062
            L = [([(-.10, .735), (-.03, .752), (.05, .742)], .013, .0066), ([(-.09, .705), (-.02, .700), (.05, .715)], .013, .0056), ([(.02, .515), (.07, .490), (.12, .505)], .014, .0062), ([(.03, .470), (.08, .445), (.13, .462)], .013, .0058), ([(-.12, .455), (-.05, .440), (.02, .462)], .013, .0040), ([(.05, .180), (.10, .160), (.16, .175)], .012, .0050), ([(-.10, .150), (-.03, .135), (.05, .150)], .012, .0054), ([(-.02, .115), (.05, .100), (.12, .112)], .011, .0052), ([(-.15, .110), (-.09, .098), (-.02, .108)], .011, .0044), ([(.03, .66), (.045, .58), (.05, .50)], .014, .0040)]
            D = K.plis(u, y, [([(a * 1., b_ + (.012 if 1 else 0)) for a, b_ in Q], w, h_) for Q, w, h_ in L]) + .0016 * np.sin(an * 3 + y * 22 + sg) * ls(.70, .3, y); D *= ls(.0, .012, np.abs(r[:, 0])) ; d[nr] -= D
        d = d + .018 * ls(.750, .790, p[:, 1]); j = p[:, 1] > .768
        if j.any(): d[j] = np.maximum(d[j], fj_(p[j]) + .0075) # la ceinture reste sous le maillot
        return d
    return f
def bas(o, who, ff, nom, mat, k=1.1e-3):
    K.ourlet(o); v, t = X.bpyobj(o); n = grad(ff, v, k); mn = vnormals(v, t); bad = (n * mn).sum(1) < .35; n[bad] = mn[bad]; add(nom, v, t, n, mat, X.poids(v))
def corps(c):
    who = 'malo' if c == 'g' else 'ysee'; m = c == 'g'; reset(); mi = X.miroir
    v, t, n = mesh(T.cou(who), (-.075, 1.20, -.085), (.075, 1.412, .045), .0050, 1000); v, t, n = tranche(v, t, n, np.minimum(v[:, 1] - (1.212 - .25 * (v[:, 2] + .01)), .064 - np.hypot(v[:, 0], v[:, 2] + .012))); add('cou', v, t, n, 1, X.poids(v))
    fm = K.main_(who); v, t, n = mi(*mesh(fm, (.40, .74, -.07), (.56, .98, .08), .0026, 1900)); add('mains', v, t, n, 1, X.poids_main(v))
    g = K.G[who]; fb = lambda p: K.bras(p, g, .0012); v, t, n = mi(*mesh(fb, (.10, .90, -.06), (.46, 1.25, .06), .0040, 1700)); tt = K.armT(v); v, t, n = tranche(v, t, n, np.minimum(tt - .085, .433 - tt)); add('bras', v, t, n, 1, X.poids(v))
    v, t, n = mi(*mesh(lambda p: smax(K.jambe(p, g), .0060 + .14 * np.clip(p[:, 1] - .575, 0, 1) - p[:, 0], .014), (.0, .10, -.10), (.17, .74, .09), .0050, 1900)); v, t, n = tranche(v, t, n, np.minimum((.625 if m else .660) - v[:, 1], v[:, 1] - .375)); w = X.poids(v); g_ = v[:, 0] > 0; w[g_, 13] += w[g_, 0] + w[g_, 17]; w[g_, 17] = 0; w[~g_, 17] += w[~g_, 0] + w[~g_, 13]; w[~g_, 13] = 0; w[:, 0] = 0; add('jambes', v, t, n, 1, w) # chaque cuisse est fermée et ne suit que son os : rien ne s'étire à l'entrejambe
    fj, fs, fp = K.jersey(who), K.short(who), pantalon(who); y = .562 if m else .598
    # encolure : le maillot monte jusqu'au cou et couvre les épaules ; le bord suit sa surface
    EX, EF, EA = (.0625, .0530, .0685) if m else (.0570, .0480, .0620)
    def bord(a, k=1.): x = np.sin(a) * EX * k; z = np.where(np.cos(a) > 0, EF, EA) * np.cos(a) * k - .004; y = np.full(len(a), 1.33); q = np.stack([x, y, z], 1); [q.__setitem__((slice(None), 1), q[:, 1] - np.clip(fj(q), -.004, .02) * .7) for _ in range(40)]; return q
    v, t, _ = mesh(fj, (-.32, .72, -.17), (.32, 1.33, .17), .0042, 9000, normals=False); z = v[:, 2] + .004; dn = np.hypot(v[:, 0] / EX, z / np.where(z > 0, EF, EA)) - 1; v, t, _ = tranche(v, t, v * 0 + 1, np.where(v[:, 1] > 1.17, dn, 1.)); o = obj('jersey', v, t); PL = K.PLJ(m); K.coupe(o, [PL[0], *PL[2:]]); bas(o, who, fj, 'maillot', 2); q_ = P['maillot']; W_ = q_['W']; W_[:, 0] += W_[:, 13] + W_[:, 17]; W_[:, 13] = W_[:, 17] = 0; q_['ex'][:, 0] = 1
    bas(K.vetement('short', fs, (-.23, .47, -.16), (.23, .92, .16), [((0, y, 0), (0, -1, 0)), ((0, .845, 0), (0, 1, 0))], 5000), who, fs, 'short', 4)
    bas(K.vetement('pantalon', fp, (-.20, .04, -.14), (.20, .92, .14), [((0, .072, 0), (0, -1, 0)), ((0, .845, 0), (0, 1, 0))], 5200), who, fp, 'pantalon', 4)
    # col en V : bord-côte à plat le long de l'échancrure, gorge visible dessous (le maillot y est écarté au rendu : forme YV, PV de matieres.js)
    YV, PV = (1.198, .74) if m else (1.198, .70); aa = np.linspace(-np.pi, np.pi, 481); be = bord(aa, .985); vf = np.where((be[:, 2] > 0), np.abs(be[:, 0]) - (be[:, 1] - YV) * PV, 1.); k0 = np.argmax((aa > 0) & (vf > 0)); a0 = aa[k0]; ar = np.linspace(a0, 2 * np.pi - a0, 41); arr = bord((ar + np.pi) % (2 * np.pi) - np.pi, .985); xs = np.linspace(arr[0, 0], 0, 12)[1:]; g_ = np.stack([xs, YV + xs / PV, np.full(len(xs), .07)], 1)
    for _ in range(60): g_[:, 2] -= np.clip(fj(g_), -.01, .01) * .7
    lig = np.r_[g_[::-1], arr, (g_ * [-1, 1, 1])[:-1]]; nb = len(lig); tg = np.roll(lig, -1, 0) - np.roll(lig, 1, 0); tg /= np.linalg.norm(tg, axis=1, keepdims=True); nj = grad(fj, lig, 2e-3); de = np.cross(tg, nj); de /= np.linalg.norm(de, axis=1, keepdims=True); de *= np.where((de * (lig - V(0, 1.255, .0))).sum(1) < 0, -1, 1)[:, None]; mit = 1 + .30 * np.exp(-(np.minimum(np.arange(nb), nb - np.arange(nb)) / 1.0) ** 2); L_ = []
    for dd, hh in ((-.0035, .0002), (-.0045, .0040), (-.0010, .0064), (.0065, .0068), (.0150, .0062), (.0172, .0042), (.0174, .0008)):
        q = lig + de * (dd * mit)[:, None]
        for _ in range(12): q = q - (np.clip(fj(q) - hh, -.006, .006) * .8)[:, None] * grad(fj, q, 2e-3)
        L_.append(q)
    vv = np.stack(L_, 1).reshape(-1, 3); ml = len(L_); tt = np.array([x for i in range(nb) for j in range(ml - 1) for a_, b_, c_, d_ in [(i * ml + j, (i + 1) % nb * ml + j, i * ml + j + 1, (i + 1) % nb * ml + j + 1)] for x in ((a_, b_, c_), (b_, d_, c_))]); nn = vnormals(vv, tt)
    if (nn * grad(fj, vv, 2e-3)).sum() < 0: tt = tt[:, ::-1]; nn = -nn
    add('colv', vv, tt, nn, 3, X.poids(vv)); fg = lambda p: smin(K.torse(p, g, .002), T.cou(who)(p), .03); v, t, n = mesh(fg, (-.075, 1.12, -.005), (.075, 1.30, .11), .0045, 1500); v, t, n = tranche(v, t, n, np.minimum(np.minimum(v[:, 1] - (YV - .022), v[:, 2] - .004), .012 + (v[:, 1] - YV + .02) * PV + .012 - np.abs(v[:, 0]))); add('gorge', v, t, n, 1, X.poids(v))
    v, t, n = X.col('malo', fj, lambda a: bord(a, .965) - V(0, .004, 0)); w = X.poids(v); add('col', v, t, n, 3, w)
    # encolure ronde côtelée, pour les maillots sans col
    N, M = 56, 8; a = np.linspace(-np.pi, np.pi, N, endpoint=False); c0 = bord(a, .985) + V(0, .0012, 0); o_ = np.stack([np.sin(a), 0 * a, np.cos(a)], 1); ph = np.linspace(0, 2 * np.pi, M, endpoint=False); vv = (c0[:, None] + o_[:, None] * (np.cos(ph) * .0040 + .0004)[None, :, None] + V(0, 1, 0) * (np.sin(ph) * .0072)[None, :, None]).reshape(-1, 3); i = np.arange(N * M).reshape(N, M); q = np.roll(i, -1, 0); r = np.roll(i, -1, 1); s_ = np.roll(q, -1, 1); tt = np.r_[np.c_[i.ravel(), q.ravel(), r.ravel()], np.c_[q.ravel(), s_.ravel(), r.ravel()]]; nn = vnormals(vv, tt)
    if ((nn * np.repeat(o_, M, 0)).sum(1) * np.cos(np.tile(ph, N))).mean() < 0: tt = tt[:, ::-1]; nn = -nn
    add('rond', vv, tt, nn, 3, X.poids(vv))
    tc = .374 if m else .392; v, t, n = mi(*mesh(K.manches(who), (.10, .90, -.06), (.45, 1.25, .06), .0045, 1300)); tt = K.armT(v); v, t, n = tranche(v, t, n, np.minimum(tt - .085, tc + .006 - tt)); add('manches', v, t, n, 5, X.poids(v))
    v, t, n = mi(*mesh(K.poignet(who), (.35, .90, -.05), (.45, 1.03, .05), .0032, 700)); tt = K.armT(v); v, t, n = tranche(v, t, n, np.minimum(tt - tc, tc + .021 - tt)); add('poignets', v, t, n, 6, X.poids(v))
    v, t, n = mi(*mesh(K.chaussette(who), (.02, .055, -.10), (.15, .42, .07), .0045, 1500)); v, t, n = tranche(v, t, n, np.minimum(.4035 - v[:, 1], v[:, 1] - .062)); add('chaussettes', v, t, n, 7, X.poids(v))
    v, t, n = mi(*mesh(K.chaussure(who), (.02, -.004, -.10), (.15, .15, .185), .0026, 3900)); cv, ct = K.crampons(who); t = np.r_[t, ct + len(v)]; n = np.r_[n, vnormals(cv, ct)]; v = np.r_[v, cv]; add('chaussures', v, t, n, 8, X.poids(v))
    # gants de gardien : paume épaisse, doigts larges, manchette
    U, WR = K.U, K.WR
    def fg(p): e = K.sym(p); u = (e - WR) @ U; d = fm(p) - .0052 - .0012 * np.clip(u / .05, 0, 1); man = capsule(e, WR - U * .046, WR + U * .006, .0265, .0255) - .0009 * np.sin(u * 420); return smin(d, man, .008)
    v, t, n = mi(*mesh(fg, (.36, .72, -.08), (.58, 1.0, .09), .0030, 2100)); u = (K.sym(v) - WR) @ U; v, t, n = tranche(v, t, n, u + .046); add('gants', v, t, n, 13, X.poids_main(v))
    ctx = ['cou', 'mains', 'jambes', 'maillot', 'short', 'bras', 'chaussettes', 'chaussures']; f = T.tete(who); tv, tt, _ = mesh(f, (-.115, 1.32, -.15), (.115, 1.61, .12), .006, 2500); return ctx, (cran(tv, KC[c]), tt)
def accessoires():
    reset(); k = KC['g']; f0 = T.tete('malo', False); f1 = T.tete('malo'); A = lambda nom, v, t, n, mat: add(nom, cran(v, k), t, n, mat, tetew(len(v)))
    cot = lambda p, n=46: .0016 * np.cos(np.arctan2(p[:, 0], p[:, 2] + .012) * n)
    # bonnet de laine : calotte côtelée, revers épais, pompon
    def fb(p): y = p[:, 1] - 1.497 - .20 * np.maximum(p[:, 2], -.06); d = f0(p - V(0, .012, 0)); return np.maximum(d - .021 - cot(p) * .8 - .016 * np.clip((p[:, 1] - 1.575) / .06, 0, 1), -y)
    def fr(p): y = p[:, 1] - 1.497 - .20 * np.maximum(p[:, 2], -.06); d = f0(p - V(0, .012, 0)); return smax(np.maximum(d - .030 - cot(p) * 1.1, .012 - d), np.abs(y - .010) - .022, .006)
    lo, hi = (-.16, 1.43, -.18), (.16, 1.75, .16); A('bonnet_a', *mesh(fb, lo, hi, .0042, 2000), 14); A('bonnet_b', *mesh(fr, lo, hi, .0042, 1700), 15)
    # casquette : six quartiers, bouton, visière bombée
    def fc(p): y = p[:, 1] - 1.512 - .16 * p[:, 2]; d = f0(p - V(0, .010, -.002)); az = np.arctan2(p[:, 0], p[:, 2] + .012); s = np.abs(np.sin(az * 3)); d2 = d - .021 - .006 * np.clip((p[:, 1] - 1.56) / .05, 0, 1) + .0016 * np.exp(-(s / .06) ** 2); return smin(smax(np.maximum(d2, .010 - d), -y, .003), ellipsoid(p, (0, 1.6445, -.014), (.010, .006, .010)), .003)
    A('casquette_a', *mesh(fc, (-.15, 1.46, -.17), (.15, 1.70, .15), .0040, 1900), 14)
    def fv(p): z = p[:, 2] - .070; r = np.hypot(p[:, 0] / .098, np.maximum(z, 0) / .112); y = 1.5235 - .10 * z - 1.9 * p[:, 0] ** 2 - .9 * np.maximum(z, 0) ** 2; return np.maximum(smax(np.abs(p[:, 1] - y) - .0032, (r - 1) * .09, .003), -(f0(p) - .010))
    A('casquette_b', *mesh(fv, (-.12, 1.46, .02), (.12, 1.55, .20), .0030, 1000), 15)
    # casquette de marin : bandeau, plateau mou, petite visière vernie
    def fm1(p): y = p[:, 1] - 1.545 - .20 * p[:, 2]; q = (p - V(0, 1.5715, -.022)) * [1, 1, .98]; q[:, 1] -= .20 * (p[:, 2] + .01); r = np.hypot(q[:, 0], q[:, 2]); pl = smax(r - .134 + .0024 * np.sin(np.arctan2(q[:, 0], q[:, 2]) * 9), np.abs(q[:, 1]) - .0185 - .026 * np.clip(1 - r / .13, 0, 1), .018); return pl
    def fm2(p): y = p[:, 1] - 1.533 - .20 * p[:, 2]; d = f0(p); return smax(np.maximum(d - .0235, .008 - d), np.abs(y - .004) - .025, .003)
    def fm3(p): z = p[:, 2] - .075; y = 1.531 - .42 * z - 2.2 * p[:, 0] ** 2; r = np.hypot(p[:, 0] / .080, np.maximum(z, 0) / .066); return np.maximum(smax(np.abs(p[:, 1] - y) - .0030, (r - 1) * .06, .003), -(f0(p) - .012))
    L2, H2 = (-.17, 1.46, -.19), (.17, 1.68, .16); A('marin_a', *mesh(fm1, L2, H2, .0045, 1500), 14); A('marin_b', *mesh(fm2, L2, H2, .0040, 1200), 15); A('marin_c', *mesh(fm3, (-.1, 1.46, .03), (.1, 1.56, .17), .0030, 700), 18)
    # bandeau de sport, noué derrière (les deux rubans qui flottent sont dans coiffures.js)
    def fbd(p): y = p[:, 1] - 1.5095 - .055 * p[:, 2]; d = f0(p); r = smax(np.abs(d - .0165) - .0036, np.abs(y) - .0145 - .002 * np.abs(p[:, 0]) / .1, .003); nd = ellipsoid(p, (0, 1.505, -.152), (.014, .012, .010)); b1 = ellipsoid((p - V(.021, 1.509, -.151)) @ rot('z', 24).T, (0, 0, 0), (.017, .0085, .0055)); b2 = ellipsoid((p - V(-.020, 1.507, -.151)) @ rot('z', -18).T, (0, 0, 0), (.016, .008, .0055)); return smin(r, smin(nd, np.minimum(b1, b2), .003), .004)
    A('bandeau_a', *mesh(fbd, (-.14, 1.39, -.20), (.14, 1.57, .13), .0034, 2000), 14)
    # lunettes : montures rondes et branches ; verres en lentille
    def monture(p): e = K.sym(p); q = e - V(.043, 1.4285, .0985); q = q @ rot('y', 9).T; r = np.hypot(q[:, 0] / 1.06, q[:, 1]); an = np.hypot(r - .0262, q[:, 2]) - .0021; pt = capsule(e, V(0, 1.4335, .1065), V(.0165, 1.4325, .1035), .0019); br = polycap(e, [V(.0705, 1.4345, .093), V(.0885, 1.4365, .074), V(.0990, 1.4375, .010), V(.0985, 1.4300, -.020)], [.0021, .0020, .0018, .0018]); return np.minimum(np.minimum(an, pt), br)
    v, t, n = mesh(monture, (-.11, 1.39, -.03), (.11, 1.47, .12), .0016, 2200); add('lunettes_a', v, t, n, 14, tetew(len(v)))
    vv, tt = [], []
    for s in (1, -1):
        a = np.linspace(0, 2 * np.pi, 20, endpoint=False); c = V(s * .043, 1.4285, .0985); R9 = rot('y', s * 9); o = len(vv); vv += [c + R9.T @ V(0, 0, .0022)] + [c + R9.T @ V(np.cos(x) * .0262 * 1.06, np.sin(x) * .0262, 0) for x in a]; tt += [(o, o + 1 + i, o + 1 + (i + 1) % 20) for i in range(20)]
    vv, tt = np.array(vv), np.array(tt); nn = np.tile(V(0, 0, 1), (len(vv), 1)); add('lunettes_v', vv, tt, nn, 16, tetew(len(vv)))
    # lunettes de mer relevées sur le front
    def sangle(p): y = p[:, 1] - 1.528 - .16 * p[:, 2]; d = f0(p); return smax(np.abs(d - .0175) - .0026, np.abs(y) - .0095, .002)
    def coque(p): e = K.sym(p); M = rot('x', -20) ; q = (e - V(.0335, 1.556, .0895)) @ rot('y', 16).T @ M.T; r = np.hypot(q[:, 0] / 1.22, q[:, 1]); co = smax(np.abs(r - .0205) - .0042, np.abs(q[:, 2]) - .0125, .003); pt = capsule(e, V(0, 1.556, .103), V(.014, 1.556, .101), .0045); return smin(co, pt, .003)
    A('mer_a', *mesh(sangle, (-.14, 1.46, -.17), (.14, 1.60, .13), .0036, 1100), 14); A('mer_b', *mesh(coque, (-.08, 1.51, .04), (.08, 1.61, .14), .0024, 1700), 15)
    vv, tt = [], []
    for s in (1, -1):
        a = np.linspace(0, 2 * np.pi, 18, endpoint=False); M = rot('x', -20) @ rot('y', 16); D = lambda q: (q @ M) * [s, 1, 1] + V(s * .0335, 1.556, .0895); o = len(vv); vv += [D(V(0, 0, .0135))] + [D(V(np.cos(x) * .0200 * 1.22, np.sin(x) * .0200, .0085)) for x in a]; tt += [(o, o + 1 + i, o + 1 + (i + 1) % 18) if s > 0 else (o, o + 1 + (i + 1) % 18, o + 1 + i) for i in range(18)]
    vv, tt = np.array(vv), np.array(tt); A('mer_v', vv, tt, vnormals(vv, tt), 16)
    # barbe : pleine au menton, amincie vers les pattes, bouche dégagée, moustache
    def epb(p):
        y = (p[:, 1] - T.Y0) * 1000; x = np.abs(p[:, 0]) * 1000; z = p[:, 2]; bord = 26 + 34 * np.clip((x - 24) / 52, 0, 1) ** 1.3 + 26 * np.clip((x - 70) / 18, 0, 1); joue = ls(4, -6, y - bord - 5 * np.sin(x * .33)); m = ls(1.06, 1.22, np.hypot(x / 19, (y - 41) / 10.5)); mo = ls(1.12, .86, np.hypot((x - 13) / 17, (y - 54.5 + .16 * np.abs(x - 6)) / 5.6)) * (z > .05); h = 9 + 12 * np.exp(-((y - 2) / 22) ** 2) * np.exp(-(x / 40) ** 2); st = 1.6 * np.sin(x * .62 + y * .20) + .9 * np.sin(x * 1.3 - y * .3); return np.maximum(joue * m * (z > -.045) * (h + st), mo * (6 + st * .6)) / 1000 - .0012
    fbb = lambda p: np.maximum(f1(p) - epb(p), -(f1(p) + .006)); v, t, n = mesh(fbb, (-.12, 1.300, -.06), (.12, 1.47, .125), .0030, 3600); e = np.zeros((len(v), 4), np.float32); e[:, 0] = np.clip(v[:, 0] / .09, -1, 1); e[:, 1] = np.clip((1.42 - v[:, 1]) / .12, 0, 1); keep = epb(v) > -.0004; q = keep[t].all(1); u, inv = np.unique(t[q], return_inverse=True); add('barbe', v[u], inv.reshape(-1, 3), n[u], 17, tetew(len(u)), ex=e[u])
def ao(noms, ctx, autres=()):
    from mathutils.bvhtree import BVHTree; from mathutils import Vector; o = 0; Vv, Tt = [], []
    for q in ctx: Vv.append(P[q]['v']); Tt.append(P[q]['t'] + o); o += len(P[q]['v'])
    for v, t in autres: Vv.append(v); Tt.append(t + o); o += len(v)
    bv = BVHTree.FromPolygons(np.concatenate(Vv).tolist(), np.concatenate(Tt).tolist()); N = 24; i = np.arange(N) + .5; ph = np.arccos(1 - i / N * .94); th = np.pi * (1 + 5 ** .5) * i; D = np.stack([np.cos(th) * np.sin(ph), np.sin(th) * np.sin(ph), np.cos(ph)], 1)
    for q in noms:
        p = P[q]; v, on, t = p['v'], p['on'], p['t']; up = np.where(np.abs(on[:, 1:2]) < .9, [[0, 1, 0]], [[1, 0, 0]]); tx = np.cross(up, on); tx /= np.linalg.norm(tx, axis=1, keepdims=True); bx = np.cross(on, tx); a = np.empty(len(v))
        for i in range(len(v)):
            r = D[:, :1] * tx[i] + D[:, 1:2] * bx[i] + D[:, 2:] * on[i]; o_ = Vector(v[i] + on[i] * .0024); s = 0.
            for x in r: h = bv.ray_cast(o_, Vector(x), .16); s += 1 if h[0] is None else min(1, h[3] / .16) ** .6
            a[i] = s / N
        nb = np.zeros(len(v)); ac = np.zeros(len(v)); [(np.add.at(ac, t[:, i], a[t[:, j]]), np.add.at(nb, t[:, i], 1)) for i in range(3) for j in range(3) if i != j]; p['ao'] = .5 * a + .5 * ac / np.maximum(nb, 1)
if __name__ == '__main__':
    c, out = sys.argv[1], sys.argv[2]
    if c in 'gf':
        ctx, t = corps(c); ao([q for q in P if q not in ('pantalon', 'gants', 'manches', 'poignets', 'rond')], ctx, [t]); ao(['pantalon'], ['maillot', 'pantalon', 'chaussures'], [t]); ao(['gants', 'manches', 'poignets', 'rond'], ['maillot', 'gants', 'manches', 'poignets', 'short', 'cou'], [t]); pre = c + '_'
    elif c == 't':
        reset(); [tete(n, w, KC[s]) for n, w, s in (('garcon', 'malo', 'g'), ('costaud', 'costaud', 'g'), ('enfant', 'enfant', 'g'), ('ancien', 'ancien', 'g'), ('fille', 'ysee', 'f'), ('ancienne', 'ancienne', 'f'))]; calotte('dessous_g', 'malo', KC['g'], 'm', (.0055, .006)); calotte('dessous_f', 'ysee', KC['f'], 'f', (.0055, .006)); calotte('ras_g', 'malo', KC['g'], 'ras', (.0030, .0015)); calotte('ras_f', 'ysee', KC['f'], 'ras', (.0030, .0015)); pre = 't_'
        cv, ct, _ = mesh(T.cou('malo'), (-.12, 1.2, -.08), (.12, 1.36, .06), .005, 1500); [ao([q], [q], [(cv, ct)]) for q in list(P)]
    else: accessoires(); [ao([q], [q2 for q2 in P if q2.split('_')[0] == q.split('_')[0]], []) for q in list(P)]; pre = 'a_'
    D = {}
    for q, p in P.items():
        W = np.maximum(p['W'], 0); si = np.argsort(-W, axis=1)[:, :4]; sw = np.take_along_axis(W, si, 1); sw /= np.maximum(sw.sum(1, keepdims=True), 1e-6); s = np.round(sw * 255).astype(int); s[:, 0] += 255 - s.sum(1); N = pre + q
        D.update({N + '.pos': np.round(p['v'] * 16000).astype('<i2'), N + '.nor': np.round(p['n'] * 127).astype('i1'), N + '.out': np.round(p['on'] * 127).astype('i1'), N + '.mat': np.stack([p['mat'], np.round(np.clip(p['ao'], 0, 1) * 255)], 1).astype('u1'), N + '.ex': np.round(np.clip(p['ex'], -1, 1) * 127).astype('i1'), N + '.si': si.astype('u1'), N + '.sw': np.clip(s, 0, 255).astype('u1'), N + '.idx': p['t'].astype('<u2')}); print(N, len(p['v']), 'sommets', len(p['t']), 'triangles')
    np.savez(out, **D)
