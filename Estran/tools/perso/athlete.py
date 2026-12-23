"""Corps d'athlète et tenue de match ample : remplace les formes de corps.py (importer après corps). Épaules, biceps, avant-bras, cuisses, genoux, mollets ;
maillot et short larges aux grands plis francs ; chaussures à crampons."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'slice')); from lib import *; import corps as K
SH, EL, WR, U, NV, sym, armT, ls = K.SH, K.EL, K.WR, K.U, K.NV, K.sym, K.armT, K.lisse; F = np.array([0, 0, 1.])
K.G['malo'].update(br=1.16, ja=1.12, ep=1.0); K.G['ysee'].update(br=.95, ja=1.05, ep=.92); K.G['costaud'] = dict(K.G['malo'])
def oval(e, c, ax, r): M = np.stack(ax); return ellipsoid((e - c) @ M.T, (0, 0, 0), r)
def bras(p, g, o=0., k=1):
    e = sym(p); b = g['br']; q = lambda t, n=0., z=0.: SH + U * t + NV * n + F * z
    d = polycap(e, [q(-.012), q(.03), q(.085), q(.165), q(.222), q(.262, .001), q(.32, 0, -.001), q(.427)], [r * b + o for r in (.038, .039, .0365, .031, .0282, .0322, .0282, .0190)])
    A = (U, NV, F)
    d = smin(d, oval(e, q(.022, .010), A, V(.058, .038, .044) * b + o), .012)                      # épaule ronde
    d = smin(d, oval(e, q(.112, .004, .011), A, V(.052, .031, .032) * b + o), .008)                # biceps
    d = smin(d, oval(e, q(.100, -.004, -.014), A, V(.060, .031, .029) * b + o), .008)              # triceps
    d = smin(d, oval(e, q(.272, .008, .008), A, V(.054, .029, .028) * b + o), .008)                # avant-bras, dessus
    d = smin(d, oval(e, q(.276, -.010, -.006), A, V(.060, .025, .027) * b + o), .008)              # avant-bras, dessous
    return smin(d, oval(e, q(.226, .001, -.020), A, V(.014, .015, .013) * b + o), .008)            # coude
def jambe(p, g, o=0.):
    e = sym(p); j = g['ja']; d = polycap(e, [(.066, .845, -.004), (.074, .74, .002), (.079, .61, .005), (.080, .52, .006), (.081, .460, .006), (.082, .420, .002), (.083, .335, -.012), (.084, .20, -.018), (.084, .095, -.020)], [r * j + o for r in (.072, .076, .066, .0535, .0475, .0440, .0455, .0335, .0285)])
    X, Y = np.array([1., 0, 0]), np.array([0, 1., 0]); A = (X, Y, F); el = lambda c, r, k: oval(e, V(*c), A, V(*r) * j + o)
    d = smin(d, el((.084, .640, .026), (.052, .120, .050), 0), .014)       # quadriceps
    d = smin(d, el((.058, .515, .026), (.026, .046, .026), 0), .009)       # goutte au-dessus du genou
    d = smin(d, el((.106, .535, .020), (.022, .055, .028), 0), .010)
    d = smin(d, el((.082, .640, -.028), (.048, .120, .044), 0), .014)      # arrière de la cuisse
    d = smin(d, el((.081, .462, .038), (.0235, .0290, .0170), 0), .007)    # rotule
    d = smin(d, el((.081, .418, .034), (.0150, .0200, .0120), 0), .008)
    d = smin(d, el((.068, .325, -.034), (.0290, .075, .0300), 0), .010)    # mollet, deux têtes
    return smin(d, el((.099, .335, -.031), (.0275, .072, .0290), 0), .010)
K.bras, K.jambe = bras, jambe
# ---------- maillot : grands plis tirés depuis les aisselles et la taille, ourlet qui flotte
PJ = [([(.168, 1.120), (.105, 1.122), (.030, 1.085)], .017, .0100), ([(.165, 1.092), (.112, 1.060), (.062, .995)], .018, .0098), ([(-.168, 1.122), (-.108, 1.118), (-.050, 1.080)], .017, .0098), ([(-.165, 1.090), (-.118, 1.050), (-.076, .985)], .018, .0100),
      ([(.150, .985), (.088, .955), (.010, .965)], .017, .0088), ([(-.150, .960), (-.085, .930), (-.012, .905)], .018, .0092), ([(.150, .905), (.095, .900), (.040, .868)], .016, .0082), ([(-.045, 1.040), (-.020, .955), (.020, .885)], .019, .0062),
      ([(.070, .880), (.082, .835), (.094, .775)], .017, .0092), ([(-.030, .870), (-.036, .825), (-.030, .775)], .017, .0086), ([(-.112, .885), (-.122, .835), (-.132, .775)], .017, .0092), ([(.020, .850), (.022, .815), (.030, .775)], .015, .0060), ([(.140, .880), (.148, .83), (.158, .775)], .015, .0080),
      ([(.200, 1.120), (.255, 1.130), (.320, 1.095)], .017, .0092), ([(.198, 1.085), (.250, 1.045), (.292, .980)], .018, .0096), ([(-.200, 1.120), (-.258, 1.122), (-.320, 1.080)], .017, .0090), ([(-.198, 1.080), (-.255, 1.035), (-.305, .970)], .018, .0094), ([(.345, 1.08), (.332, .99), (.300, .905)], .019, .0066), ([(-.345, 1.05), (-.330, .97), (-.290, .900)], .019, .0062),
      ([(.215, .915), (.280, .895), (.345, .905)], .017, .0088), ([(-.215, .900), (-.285, .905), (-.340, .880)], .017, .0086), ([(.240, .872), (.246, .83), (.252, .775)], .017, .0088), ([(-.265, .872), (-.262, .83), (-.274, .775)], .017, .0088), ([(.318, .870), (.326, .83), (.332, .775)], .016, .0078), ([(-.200, .86), (-.198, .82), (-.206, .775)], .016, .0078)]
def jersey(who):
    g = K.G[who]; m = who == 'malo'; fh = 1.0 if m else .84
    def f(p):
        o = .017 if m else .012; e = sym(p); q = p * [1, 1, 1.24]; q[:, 2] += .009; t = K.torse(p, g, o); fl = polycap(q, [(0, .72, 0), (0, .80, 0), (0, .90, 0), (0, 1.00, 0), (0, 1.12, 0)], [(.140 if m else .132), (.134 if m else .125), (.122 if m else .110), (.115 if m else .100), (.117 if m else .101)]) / 1.10; t = smin(t, fl, .03)
        pec = ellipsoid(p, (0, 1.140, .040), (.100, .055, .062)) if m else ellipsoid(sym(p), (.040, 1.118, .052), (.050, .046, .044)); t = smin(t, pec, .035); tra = capsule(e, V(.030, 1.236, -.020), V(.128, 1.213, -.012), .042 if m else .035, .050 if m else .041); t = smin(t, tra, .024)
        a = SH + U * .008; b = SH + U * .22; s = capsule(e, a, b, (.057 if m else .048), (.087 if m else .070)); d = smin(t, s, .030); nr = np.abs(d) < .026
        if nr.any():
            r = p[nr]; an = np.arctan2(r[:, 0], (r[:, 2] + .007) * 1.15); u = an * .110; y = r[:, 1]; ta = armT(r); hb = ls(1.02, 1.08, y); w = 1 - ls(.045, .085, ta * hb + (1 - hb) * -1); D = K.plis(u, y, PJ) * w * fh + .0085 * np.sin(an * 5 + 1.3 + np.sin(an * 2)) * ls(.92, .77, y) * w
            v = (sym(r) - SH) @ NV; ph = np.arctan2(r[:, 2] + .008, v) * .055; sg = np.sign(r[:, 0]); L = [([(.026, .150), (.075, .112), (.140, .096)], .017, .0096), ([(.024, -.150), (.070, -.118), (.140, -.104)], .017, .0092), ([(.034, .062), (.085, .040), (.150, .046)], .017, .0072), ([(.044, -.052), (.095, -.026), (.150, -.036)], .017, .0070)]
            D += K.plis(ta, ph * sg, L) * ls(.03, .07, ta) * hb * fh + .0050 * np.sin(ph / .055 * 4 + sg) * ls(.09, .16, ta) * hb; d[nr] -= D
        return d
    return f
PS = {1: [([(.026, .716), (.070, .758), (.130, .782)], .017, .0110), ([(.030, .692), (.082, .700), (.142, .728)], .017, .0100), ([(.040, .668), (.060, .620), (.066, .545)], .019, .0098), ([(.098, .690), (.108, .620), (.116, .540)], .018, .0084), ([(.142, .72), (.146, .64), (.154, .545)], .017, .0070)], -1: [([(.026, .724), (.078, .746), (.132, .744)], .017, .0108), ([(.032, .700), (.074, .682), (.112, .636)], .018, .0104), ([(.048, .655), (.052, .60), (.060, .540)], .018, .0092), ([(.118, .685), (.122, .61), (.134, .540)], .018, .0086)]}
def short(who):
    g = K.G[who]; m = who == 'malo'; fh = 1 if m else .9
    def f(p):
        e = sym(p); q = p * [1, 1, 1.20]; q[:, 2] += .008; h = capsule(q, (0, .80, 0), (0, .90, 0), .118 * g['ha'], .104 * g['ha']) / 1.08; l = polycap(e, [(.060, .83, -.002), (.084, .66, .002), (.108, .48, .006)], [.084 * g['ha'], .094 if m else .088, .103 if m else .096]); cr = .0030 - np.abs(p[:, 0]) - np.clip(p[:, 1] - .640, 0, 1) * 1.6 + np.clip(.640 - p[:, 1], 0, 1) * .05; d = smax(smin(h, l, .016), cr, .010); nr = np.abs(d) < .026
        if nr.any():
            r = p[nr]; x, y, z = np.abs(r[:, 0]), r[:, 1], r[:, 2]; sg = np.sign(r[:, 0]); side = np.abs(np.arctan2(z, x - .06)) / 1.57; u = .04 + .105 * (1 - np.clip(side, 0, 1.7)); D = np.zeros(len(r))
            for k in (1, -1): D = np.where(sg * np.where(z > 0, 1, -1) == k, K.plis(u, y, PS[k]), D)
            an = np.arctan2(z, x - .086); D = D * ls(.02, .034, np.abs(z)) * fh + .0078 * np.sin(an * 4 + sg * 1.1) * ls(.70, .53, y) + .0013 * np.sin(np.arctan2(r[:, 0], z) * 34) * ls(.835, .860, y); d[nr] -= D
        return d + (.018 if m else .020) * ls(.750, .790, p[:, 1])
    return f
K.jersey, K.short, K.PS, K.PJ = jersey, short, PS, PJ; K.SC = {'malo': .160, 'ysee': .140}
K.PLJ = lambda m: [((0, .776, 0), (0, -1, 0)), ((0, 1.2560 if m else 1.2540, -.055), (0, .955, .30 if m else .34)), (tuple(SH + U * (.160 if m else .140)), tuple(U)), (tuple((SH + U * (.160 if m else .140)) * [-1, 1, 1]), tuple(U * [-1, 1, 1]))]
def chaussette(who):
    g = K.G[who]
    def f(p): y = p[:, 1]; a = np.arctan2(p[:, 2], sym(p)[:, 0] - .083); rev = .0042 * np.clip((y - .362) / .004, 0, 1) * np.clip((.404 - y) / .003, 0, 1); pt = .0050 * ls(.0, .02, p[:, 2]) * np.exp(-((y - .235) / .085) ** 4); pl = .0026 * np.sin(y * 230 + 1.8 * np.sin(a * 2)) * np.exp(-((y - .125) / .030) ** 2); return jambe(p, g, .0040) - rev - pt - pl
    return f
K.chaussette = chaussette
_ch = K.chaussure
def chaussure(who):
    """chaussure basse de football : tige fine, languette, six crampons"""
    k = 1 if who == 'malo' else .94
    def f(p):
        e = sym(p); x, y, z = (e[:, 0] - .087) / k, e[:, 1], (e[:, 2] + .012) / k; q = np.stack([x, y, z], 1); mid = curve([-.075, -.05, 0, .06, .11, .17], [0, 0, .001, .005, .006, -.004])(z); X = q.copy(); X[:, 0] -= mid
        out = curve([-.074, -.066, -.045, -.01, .03, .075, .11, .140, .165, .178], [.004, .020, .0285, .0275, .0305, .0385, .0395, .0315, .0165, .003])(np.clip(z, -.074, .178)); lift = .012 * np.clip((z - .095) / .080, 0, 1) ** 2; ln = np.maximum(np.abs(X[:, 0]) - out, np.maximum(-.0745 - z, z - .1785))
        sem = smax(ln - .0012, np.abs(y - .0207 - lift) - .0054, .003)
        h = curve([-.075, -.055, -.02, .02, .055, .09, .125, .155, .178], [.088, .090, .080, .078, .066, .052, .043, .034, .022])(np.clip(z, -.075, .178)) + lift * .5; yy = np.clip((y - .016) / np.maximum(h - .016, .01), 0, 1.6); w = out * np.sqrt(np.maximum(1 - yy ** 2.4, 0)) * (1 - .10 * yy); up = smax(np.abs(X[:, 0]) - np.maximum(w, .001), np.maximum(y - h, -.070 - z), .010) * .80; up = smax(smax(up, z - .1725, .012), .0165 + lift - y, .003)
        col = capsule(X, (0, .080, -.030), (0, .098, -.028), .0285, .0285); up = smin(up, col, .012); lg = capsule(X, (0, .068, .024), (0, .104, -.002), .0200, .0205); up = smin(up, lg, .012); trou = capsule(X, (0, .094, -.026), (0, .16, -.030), .0258, .034); up = smax(up, -trou, .004)
        lac = None
        for i in range(5): zz = .014 + i * .0145; yy0 = curve([-.0, .02, .055, .09], [.092, .082, .069, .0555])(zz); c = capsule(np.stack([np.abs(X[:, 0]), y, z + (np.abs(X[:, 0]) * .18)], 1), (0, yy0 + .003, zz), (.0155 + i * .001, yy0 - .006, zz), .0024); lac = c if lac is None else np.minimum(lac, c)
        up = smin(up, lac, .0012); d = smin(up, sem, .0012)
        return d * k
    return f
K.chaussure = chaussure
def crampons(who, n=9):
    """six crampons coniques par pied, taillés à part pour rester nets"""
    k = 1 if who == 'malo' else .94; V_, T_ = [], []; A = np.linspace(0, 2 * np.pi, n, endpoint=False)
    for sx, zz in ((.021, .122), (-.018, .124), (.026, .070), (-.024, .072), (.017, -.046), (-.017, -.046)):
        lf = .012 * max(0, (zz - .095) / .080) ** 2; mid = np.interp(zz, [-.075, -.05, 0, .06, .11, .17], [0, 0, .001, .005, .006, -.004])
        for sg in (1, -1):
            i = len(V_) * (3 * n + 1); R = [(.0108, .0185), (.0092, .0100), (.0066, .0012)]; v = np.array([[sg * (.087 + k * (sx + mid + r * np.sin(q))), k * (y + lf), k * (zz + r * np.cos(q)) - .012] for r, y in R for q in A] + [[sg * (.087 + k * (sx + mid)), k * (.0004 + lf), k * zz - .012]]); V_.append(v); t = []
            for j in range(2):
                for q in range(n): a, b, c, d = j * n + q, j * n + (q + 1) % n, (j + 1) * n + q, (j + 1) * n + (q + 1) % n; t += [(a, c, b), (b, c, d)]
            t += [(2 * n + q, 3 * n, 2 * n + (q + 1) % n) for q in range(n)]; t = np.array(t); t = t if sg > 0 else t[:, ::-1]; e = np.cross(v[t[:, 1]] - v[t[:, 0]], v[t[:, 2]] - v[t[:, 0]]); T_.append((t if (e * (v[t].mean(1) - v[:-1].mean(0))).sum() > 0 else t[:, ::-1]) + i)
    return np.concatenate(V_), np.concatenate(T_)
K.crampons = crampons
