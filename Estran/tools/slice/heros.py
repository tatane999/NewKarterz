"""Assemble un héros complet et l'exporte : assets/slice/<nom>.json (positions et normales quantifiées, matière, occlusion, poids).
Matières : 0 visage 1 peau 2 maillot 3 col 4 short 5 manche 6 poignet 7 chaussette 8 chaussure 9 cheveux 10 mèche 11 dessous des cheveux 12 barrette"""
import sys, os; sys.path.insert(0, os.path.dirname(__file__)); from lib import *; import tete as T, corps as K, cheveux as H
from scipy.spatial import cKDTree
OS = [("hips", -1, (0, .88, 0)), ("spine", 0, (0, .075, -.004)), ("chest", 1, (0, .11, 0)), ("neck", 2, (0, .19, -.01)), ("head", 3, (0, .07, .008)), ("shL", 2, (.026, .157, 0)), ("armL", 5, (.09, -.01, -.004)), ("foreL", 6, (.165, -.1485, 0)), ("handL", 7, (.1523, -.1372, 0)), ("shR", 2, (-.026, .157, 0)), ("armR", 9, (-.09, -.01, -.004)), ("foreR", 10, (-.165, -.1485, 0)), ("handR", 11, (-.1523, -.1372, 0)), ("thighL", 0, (.074, -.04, 0)), ("shinL", 13, (.006, -.385, .006)), ("footL", 14, (.004, -.37, -.024)), ("toeL", 15, (.006, -.055, .113)), ("thighR", 0, (-.074, -.04, 0)), ("shinR", 17, (-.006, -.385, .006)), ("footR", 18, (-.004, -.37, -.024)), ("toeR", 19, (-.006, -.055, .113)), ("fingAL", 8, (.05395, -.04858, 0)), ("fingBL", 21, (.02068, -.02306, 0)), ("thumbL", 8, (.01504, -.01946, .0286)), ("fingAR", 12, (-.05395, -.04858, 0)), ("fingBR", 24, (-.02068, -.02306, 0)), ("thumbR", 12, (-.01504, -.01946, .0286))]
WP = []; [WP.append((WP[p] if p >= 0 else V(0, 0, 0)) + V(*o)) for n, p, o in OS]; ID = {n: i for i, (n, _, _) in enumerate(OS)}
ls = K.lisse
def poids(p):
    """poids analytiques : bassin/colonne en hauteur, épaule, coude, hanche, genou — transitions larges aux articulations"""
    n = len(p); W = np.zeros((n, 64), np.float32); x, y, z = p.T; ax = np.abs(x); L = x > 0; t = K.armT(p); e = K.sym(p); r = np.linalg.norm(e - K.SH - np.clip(t, -.05, .5)[:, None] * K.U, axis=1)
    arm = ls(-.030, .052, t + .35 * np.clip(y - 1.20, -.12, .05)) * ls(.97, 1.09, y + np.clip(t - .06, 0, .3) * 2.2) * (ax > .02) * (1 - ls(.058 + .09 * np.clip(t, 0, .16), .086 + .09 * np.clip(t, 0, .16), -((e - K.SH) @ K.NV))); el = ls(.222 - .038, .222 + .038, t); wr = ls(.427 - .022, .427 + .020, t); sh = ls(.03, .10, ax) * ls(1.13, 1.20, y) * (1 - arm) * .55
    lg = ls(.865, .755, y + np.clip(.055 - ax, 0, .055) * 1.1) * ls(.001, .018, ax); kn = ls(.455 + .045, .455 - .045, y); an = ls(.100, .068, y - np.clip(z, -.02, .02) * .5); to = ls(.080, .108, z) * ls(.10, .08, y)
    body = 1 - np.maximum(arm, lg); s1 = ls(.915, .985, y); s2 = ls(1.03, 1.10, y); s3 = ls(1.225, 1.265, y) * (ax < .08); s4 = ls(1.30, 1.345, y) * (ax < .08)
    for s, m in (('L', L), ('R', ~L)):
        W[:, ID['arm' + s]] += m * arm * (1 - el); W[:, ID['fore' + s]] += m * arm * el * (1 - wr); W[:, ID['hand' + s]] += m * arm * el * wr; W[:, ID['sh' + s]] += m * body * sh
        W[:, ID['thigh' + s]] += m * lg * (1 - kn); W[:, ID['shin' + s]] += m * lg * kn * (1 - an); W[:, ID['foot' + s]] += m * lg * kn * an * (1 - to); W[:, ID['toe' + s]] += m * lg * kn * an * to
    b = body * (1 - sh); W[:, 0] += b * (1 - s1); W[:, 1] += b * s1 * (1 - s2); W[:, 2] += b * s1 * s2 * (1 - s3); W[:, 3] += b * s1 * s2 * s3 * (1 - s4); W[:, 4] += b * s1 * s2 * s3 * s4; return W
def poids_main(p):
    W = np.zeros((len(p), 64), np.float32); L = p[:, 0] > 0; e = K.sym(p); q = e - K.WR; u, w = q @ K.U, q[:, 2]; fa = ls(.066, .080, u) * (1 - ls(.040, .046, w)); fb = ls(.099, .111, u) * fa; tq = e - np.abs(WP[23]); th = ls(-.006, .016, tq @ np.array([.60, -.55, .58])) * ls(.026, .036, w + .18 * np.clip(.07 - u, 0, .05)) * (1 - fa); wr = ls(-.020, .010, u)
    for s, m in (('L', L), ('R', ~L)): W[:, ID['fore' + s]] += m * (1 - wr); W[:, ID['hand' + s]] += m * wr * (1 - fa - th * (1 - fa)); W[:, ID['fingA' + s]] += m * wr * (fa - fb); W[:, ID['fingB' + s]] += m * wr * fb; W[:, ID['thumb' + s]] += m * wr * th * (1 - fa)
    return W
def miroir(v, t, n): q = v * [-1, 1, 1]; return np.r_[v, q], np.r_[t, t[:, ::-1] + len(v)], np.r_[n, n * [-1, 1, 1]]
def bpyobj(o):
    n = len(o.data.vertices); v = np.empty(n * 3); o.data.vertices.foreach_get('co', v); o.data.calc_loop_triangles(); t = np.empty(len(o.data.loop_triangles) * 3, int); o.data.loop_triangles.foreach_get('vertices', t); return J(v.reshape(-1, 3)), t.reshape(-1, 3)
def col(who, jf, enc=None):
    """col : suit l'encolure du maillot. Malo : polo rabattu ; Ysée : col droit montant."""
    m = who == 'malo'; N = 72; a = np.linspace(-np.pi, np.pi, N, endpoint=False); nx, nz, ny = (.0600, .0565, 1.248) if m else (.0535, .0500, 1.246); base = np.stack([np.sin(a) * nx, np.zeros(N), np.cos(a) * nz - .010], 1); base[:, 1] = ny - .024 * np.cos(a) * 1.0 + .004;
    if enc is not None: base = enc(a)
    out = np.stack([np.sin(a), 0 * a, np.cos(a)], 1); deg = np.degrees(np.abs(a)); R = []
    if m:
        g = np.clip((deg - 7) / 9, 0, 1); lh = .026 + .005 * np.cos(a); fl = .030 + .017 * np.exp(-((deg - 25) / 15) ** 2); ouv = -.012 * np.exp(-(deg / 20) ** 2)
        prof = [(-.004, -.010, 0), (-.0055, lh * .5, 0), (-.0060, lh, 0), (-.0025, lh + .0035, 0), (.0035, lh + .0005, 0), (.0100, lh * .35, .10), (.0190, -fl * .45, .5), (.0290, -fl, 1), (.0262, -fl - .0005, 1), (.0165, -fl * .45, .5), (.0050, lh * .45, 0)]
        for dr, dy, k in prof: q = base + out * (dr if np.isscalar(dr) else 0) + V(0, 1, 0) * np.reshape(dy * np.ones(N), (-1, 1)); q[:, 1] += ouv * (1 - k) * 1.0; q[:, 0] += np.sign(a) * (1 - g) * .012 * (.4 + k); q[:, 2] += k * .010 * np.maximum(np.cos(a), 0) - k * .004 * np.maximum(-np.cos(a), 0); q[:, 0] += k * .008 * np.sin(a) * np.abs(np.sin(a)); q[:, 1] -= k * .018 * np.abs(np.sin(a)) ** 3; R.append(q)
        fente = lambda i, j: abs(a[i]) < np.radians(5) or abs(a[j]) < np.radians(5)
    else:
        h = .044 + .005 * np.cos(a)
        for dr, dy in [(.0200, -.013), (.0150, -.004), (.0085, .006), (.0040, h * .4), (.0000, h * .92), (-.0015, h), (-.0032, h * .92), (-.0005, h * .4), (.002, -.010)]: q = base + out * dr + V(0, 1, 0) * np.reshape(dy * np.ones(N), (-1, 1)); R.append(q)
        fente = lambda i, j: False
    M = len(R); P = np.stack(R, 1).reshape(-1, 3); idx = []
    if m: ec = np.tile([-1, -1, -1, -1, -1, .0045, .0050, .0048, .0022, .0020, -1], N); s = ec > 0; q = P[s]
    if m:
        for _ in range(4): d = jf(q); g = grad(jf, q, 1.5e-3); q += g * np.clip(ec[s] - d, 0, .02)[:, None]
        P[s] = q
    for i in range(N):
        j = (i + 1) % N
        if fente(i, j): continue
        for k in range(M - 1): a0, b0 = i * M + k, j * M + k; idx += [(a0, b0, a0 + 1), (b0, b0 + 1, a0 + 1)]
    idx = np.array(idx); P, idx, _ = clean(P, idx); n = vnormals(P, idx); c = P.copy(); c[:, 1] = P[:, 1]; g = grad(jf, P, 1.5e-3); w = jf(P) > .0030; s = ((n * g).sum(1)[w].mean() if m else (n * (P - [0, 1.24, -.01]) * [1, 0, 1]).sum(1)[np.hypot(P[:, 0], P[:, 2] + .01) > .0515].mean())
    if s < 0: idx = idx[:, ::-1]; n = -n
    return P, idx, n
KC = dict(malo=.15, ysee=.19)
def crane(p, k):
    """abaisse le crâne et la coiffure au-dessus des sourcils : le front se raccourcit, le visage ne bouge pas"""
    p = np.array(p, float); d = np.maximum(p[..., 1] - 1.458, 0); p[..., 1] -= k * d * d / (d + .022); return p
def construit(who):
    import bpy; reset(); m = who == 'malo'; parts = []
    def add(v, t, n, mat, W, extra=None, on=None): parts.append(dict(v=v, t=t, n=n, on=n if on is None else on, mat=np.full(len(v), mat) if np.isscalar(mat) else mat, W=W, ex=np.zeros((len(v), 4), np.float32) if extra is None else extra))
    f = T.tete(who); v, t, n = mesh(f, (-.115, 1.32, -.15), (.115, 1.61, .12), .0030, 9500); q = (v - V(0, 1.455, -.012)) / [.098, .150, .108]; q /= np.linalg.norm(q, axis=1, keepdims=True); fr = ls(.0, .05, v[:, 2]) * ls(.085, .072, np.abs(v[:, 0])); sn = n * (1 - .62 * fr[:, None]) + q * .62 * fr[:, None]; sn /= np.linalg.norm(sn, axis=1, keepdims=True); W = np.zeros((len(v), 64), np.float32); W[:, 4] = 1; add(v, t, sn, 0, W, on=n)
    v, t, n = mesh(T.cou(who), (-.075, 1.20, -.08), (.075, 1.372, .045), .0050, 2200); v, t, n = tranche(v, t, n, np.minimum(v[:, 1] - (1.212 - .25 * (v[:, 2] + .01)), .064 - np.hypot(v[:, 0], v[:, 2] + .012))); add(v, t, n, 1, poids(v))
    v, t, n = miroir(*mesh(K.main_(who), (.40, .74, -.07), (.56, .98, .08), .0026, 3600)); add(v, t, n, 1, poids_main(v))
    v, t, n = miroir(*mesh(K.bras if False else (lambda p, g=K.G[who]: K.jambe(p, g)), (.0, .36, -.10), (.17, .72, .09), .0055, 1000)); v, t, n = tranche(v, t, n, np.minimum((.625 if m else .660) - v[:, 1], v[:, 1] - .375)); add(v, t, n, 1, poids(v))
    j, s = K.habits(who)
    for o, mat, ff in ((j, 2, K.jersey(who)), (s, 4, K.short(who))): K.ourlet(o); v, t = bpyobj(o); n = grad(ff, v, 1.1e-3); mn = vnormals(v, t); bad = (n * mn).sum(1) < .35; n[bad] = mn[bad]; add(v, t, n, mat, poids(v))
    v, t, n = col(who, K.jersey(who)); w = poids(v); up = ls(1.262, 1.29, v[:, 1]); w[:, 3] += 0; add(v, t, n, 3, w)
    tc = .374 if m else .392; v, t, n = miroir(*mesh(K.manches(who), (.10, .90, -.06), (.45, 1.25, .06), .0045, 3000)); tt = K.armT(v); v, t, n = tranche(v, t, n, np.minimum(tt - .085, tc + .006 - tt)); add(v, t, n, 5, poids(v))
    v, t, n = miroir(*mesh(K.poignet(who), (.35, .90, -.05), (.45, 1.03, .05), .0032, 2400)); tt = K.armT(v); v, t, n = tranche(v, t, n, np.minimum(tt - tc, tc + .021 - tt)); add(v, t, n, 6, poids(v))
    v, t, n = miroir(*mesh(K.chaussette(who), (.02, .055, -.10), (.15, .42, .07), .0045, 3000)); v, t, n = tranche(v, t, n, np.minimum(.4035 - v[:, 1], v[:, 1] - .062)); add(v, t, n, 7, poids(v))
    v, t, n = miroir(*mesh(K.chaussure(who), (.02, -.004, -.10), (.15, .15, .175), .0030, 4600)); add(v, t, n, 8, poids(v))
    h = getattr(H, who)().build(); ch = H.CHAINES[who]; nb = len(OS); names = {}; bones = [list(b) for b in OS]; chs = []
    ch = {a: ([tuple(crane(np.array(q), KC[who])) for q in b], c) for a, (b, c) in ch.items()}
    for name, (nodes, k) in ch.items(): ids = []; [(ids.append(len(bones)), bones.append([name + str(i), 4 if i == 0 else len(bones) - 1, tuple((np.array(nodes[i]) - (WP[4] if i == 0 else np.array(nodes[i - 1]))).tolist())])) for i in range(len(nodes) - 1)]; names[name] = ids; chs.append(dict(nom=name, os=ids, bout=(np.array(nodes[-1]) - np.array(nodes[-2])).tolist(), raide=k))
    hv = h['v']; W = np.zeros((len(hv), 64), np.float32); cn = np.array([c or '' for c in h['ch']]); W[:, 4] = 1
    for name, (nodes, k) in ch.items():
        nd = np.array(nodes); sel = np.char.startswith(cn, name) if not (who == 'ysee' and name[0] == 'D') else cn == 'D'
        if not sel.any(): continue
        if len(nodes) == 2: w = np.clip(h['t'][sel] * 1.1 - .18, 0, 1) ** 1.3 * .95; i = np.where(sel)[0]; W[i, names[name][0]] = w; W[i, 4] = 1 - w
        else:
            i = np.where(sel)[0]; y = h['cen'][i, 1]; lat = np.ones(len(i))
            if name[0] == 'D' and who == 'ysee': x = h['cen'][i, 0]; lat = np.maximum(1 - np.abs(x - nd[0, 0]) / .066, 0) if name == 'DC' else ls(.0, .066, x * (1 if name == 'DG' else -1))
            ys = nd[:, 1]; a0 = ls(ys[0] + .02, ys[0] - .055, y); a1 = ls(ys[1] + .035, ys[1] - .035, y); a2 = ls(ys[2] + .035, ys[2] - .035, y); W[i, names[name][0]] += lat * a0 * (1 - a1); W[i, names[name][1]] += lat * a0 * a1 * (1 - a2); W[i, names[name][2]] += lat * a0 * a1 * a2; W[i, 4] -= lat * a0
    ex = np.stack([np.where(h['u'] > 1.5, h['u'] - 2, h['u']), h['t'], h['r'], (h['u'] > 1.5) * 1.], 1); hn = h['n']; sp = (h['cen'] - V(0, 1.45, -.015)) * [1, .9 if m else .25, 1]; sp /= np.linalg.norm(sp, axis=1, keepdims=True); nn = hn * .58 + sp * .42; nn /= np.linalg.norm(nn, axis=1, keepdims=True); add(hv, h['i'], nn, np.array([9, 10, 11])[h['mat'].astype(int)], W, ex, hn)
    cf = lambda p: T.tete(who, False)(p) - .0055 - .006 * ls(1.49, 1.56, p[:, 1]); v, t, n = mesh(cf, (-.13, 1.36, -.16), (.13, 1.63, .13), .006, 2600); c = v; az = np.abs(np.degrees(np.arctan2(c[:, 0], c[:, 2] + .012))); el = np.degrees(np.arctan2(c[:, 1] - 1.47, np.hypot(c[:, 0], c[:, 2] + .012))); lim = np.interp(az, [0, 45, 70, 95, 125, 180], [29 if m else 27, 25 if m else 23, 12, 8, -26, -30]); v, t, n = tranche(v, t, n, el - lim); W = np.zeros((len(v), 64), np.float32); W[:, 4] = 1; e = np.zeros((len(v), 4), np.float32); e[:, 1] = .15; e[:, 3] = 1; add(v, t, n, 11, W, e)
    if not m:
        c = H.Coiffe(who)
        for q in ((62, 20), (62, 11)): p0 = c.scalp(q[0], q[1], 24); f = lambda p, a=p0: capsule(p * [1, 1.6, 1], a * [1, 1.6, 1] + V(.0, .006, .013), a * [1, 1.6, 1] + V(.006, -.004, -.017), .0042); v, t, n = mesh(f, p0 - .03, p0 + .03, .0016, 500); W = np.zeros((len(v), 64), np.float32); W[:, 4] = 1; add(v, t, n, 12, W)
    for p in parts:
        if p['mat'][0] in (0, 9, 10, 11, 12): p['v'] = crane(p['v'], KC[who])
    # assemblage, occlusion ambiante par lancer de rayons
    o = 0; Vv, Tt = [], []
    for p in parts: Vv.append(p['v']); Tt.append(p['t'] + o); o += len(p['v'])
    v = np.concatenate(Vv); t = np.concatenate(Tt); n = np.concatenate([p['n'] for p in parts]); on = np.concatenate([p['on'] for p in parts]); mat = np.concatenate([p['mat'] for p in parts]); ex = np.concatenate([p['ex'] for p in parts]); W = np.concatenate([p['W'] for p in parts])
    from mathutils.bvhtree import BVHTree; from mathutils import Vector; bv = BVHTree.FromPolygons(v.tolist(), t.tolist()); g = np.random.RandomState(3); N = 26; i = np.arange(N) + .5; ph = np.arccos(1 - i / N * .94); th = np.pi * (1 + 5 ** .5) * i; D = np.stack([np.cos(th) * np.sin(ph), np.sin(th) * np.sin(ph), np.cos(ph)], 1); ao = np.empty(len(v)); up = np.where(np.abs(on[:, 1:2]) < .9, [[0, 1, 0]], [[1, 0, 0]]); tx = np.cross(up, on); tx /= np.linalg.norm(tx, axis=1, keepdims=True); bx = np.cross(on, tx)
    for i in range(len(v)):
        R = D[:, :1] * tx[i] + D[:, 1:2] * bx[i] + D[:, 2:] * on[i]; o_ = Vector(v[i] + on[i] * .0022); s = 0.
        for r in R: h_ = bv.ray_cast(o_, Vector(r), .16); s += 1 if h_[0] is None else min(1, h_[3] / .16) ** .6
        ao[i] = s / N
    nbr = np.zeros(len(v)); ac = np.zeros(len(v)); [(np.add.at(ac, t[:, a], ao[t[:, b]]), np.add.at(nbr, t[:, a], 1)) for a in range(3) for b in range(3) if a != b]; ao = .5 * ao + .5 * ac / np.maximum(nbr, 1)
    W = np.maximum(W, 0); si = np.argsort(-W, axis=1)[:, :4]; sw = np.take_along_axis(W, si, 1); sw /= np.maximum(sw.sum(1, keepdims=True), 1e-6); swq = np.round(sw * 255).astype(int); swq[:, 0] += 255 - swq.sum(1)
    # tri des triangles par matière puis localité : un seul maillage
    key = mat[t[:, 0]] * 100 + np.floor(v[t[:, 0], 1] * 30); t = t[np.argsort(key, kind='stable')]; b64 = lambda a: base64.b64encode(a.tobytes()).decode()
    D_ = dict(nom=who, n=len(v), tris=len(t), os=[[b[0], b[1], *[round(float(c), 5) for c in b[2]]] for b in bones], chaines=chs, pos=b64(np.round(v * 16000).astype('<i2')), nor=b64(np.round(n * 127).astype('i1')), out=b64(np.round(on * 127).astype('i1')), mat=b64(np.stack([mat, np.round(np.clip(ao, 0, 1) * 255)], 1).astype('u1')), ex=b64(np.round(np.clip(ex, -1, 1) * 127).astype('i1')), si=b64(si.astype('u1')), sw=b64(np.clip(swq, 0, 255).astype('u1')), idx=b64(t.astype('<u4' if len(v) > 65535 else '<u2')))
    os.makedirs('assets/slice', exist_ok=True); json.dump(D_, open(f'assets/slice/{who}.json', 'w'), separators=(',', ':')); print(who, 'sommets', len(v), 'triangles', len(t), {int(k): int((mat[t[:, 0]] == k).sum()) for k in np.unique(mat)}, os.path.getsize(f'assets/slice/{who}.json') // 1024, 'Ko')
if __name__ == '__main__': construit(sys.argv[1])
