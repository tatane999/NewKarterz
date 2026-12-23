"""Une tête sculptée par personnage : ovale, mâchoire, pommettes, nez, oreilles, barbe et bijoux d'oreille.
python tools/perso/visages.py sortie.npz nom nom …      les mesures viennent de tools/perso/tetes.json (écrit depuis src/data/figures.js)
Le crâne ne change pas (les coiffures s'y posent) ; seul le visage, sous les tempes, est propre à chacun. Unités des mesures : millimètres."""
import sys, os, json; R = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(R, '..', 'slice')); from lib import *; import bpy, tete as T, heros as X
Y0 = T.Y0; KC = dict(g=.15, f=.19); ls = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1)); YS = [0, 5, 12, 24, 40, 58, 78, 98, 122, 150, 178, 204, 228, 246, 257, 262]
# l'ovale : menton dessiné et avancé, mâchoire qui file droit vers l'oreille, front moins bombé, nuque qui rejoint le cou
BASE = dict(
    g=dict(w=[8, 19.5, 29.5, 44, 59.5, 72.5, 82.5, 88.5, 92.5, 95.5, 96, 91.5, 76, 54, 28, 6], f=[73, 82, 85.5, 85, 84.5, 86, 87.5, 89.5, 93.5, 96.5, 96, 90, 74, 52, 26, 4], b=[-50, -38, -16, 12, 44, 70, 92, 107, 118, 125, 123, 113, 92, 64, 32, 6], c=[60, 48, 33, 13, 0, -8, -12, -13, -13, -13, -13, -13, -13, -13, -13, -13]),
    f=dict(w=[6.5, 17, 26, 40, 56, 70, 80.5, 87, 91, 93.5, 94, 89.5, 74, 52, 27, 6], f=[73, 81, 84, 83.5, 83, 84.5, 86, 88.5, 93, 96.5, 96, 90, 74, 52, 26, 4], b=[-52, -40, -18, 10, 42, 68, 90, 105, 116, 123, 121, 111, 90, 62, 31, 6], c=[62, 50, 35, 14, 0, -8, -12, -13, -13, -13, -13, -13, -13, -13, -13, -13]))
def prof(c):
    b = BASE['f' if c.get('g') == 'f' else 'g']; q = {k: np.array(b[k], float) for k in 'wfbc'}; g = lambda k, d=0: c.get(k, d)
    def aj(t, k, v): t[:len(v)] += k * np.array(v)
    aj(q['w'], g('mb'), [.5, .9, 1, .7, .25]); aj(q['w'], g('ma'), [0, .1, .35, .8, 1, .7, .25]); aj(q['w'], g('jo'), [0, 0, 0, .25, .7, 1, .75, .25]); aj(q['w'], g('po'), [0, 0, 0, 0, 0, .3, 1, .9, .3]); aj(q['w'], g('cr'), [0, 1, 4, 7, 5, 2])
    aj(q['f'], g('mv'), [1, 1, .9, .5, .1]); aj(q['f'], g('pr'), [0, 0, .1, .5, 1, .4]); q['w'] = np.maximum(q['w'], 2); return q
def oreille(c):
    k, dec, pt = c.get('o', [1, 6, 0]); fille = c.get('g') == 'f'; R_ = rot('y', -(17 + dec * 1.35)) @ rot('x', 12); o = V((.0885 if fille else .0905) + dec * .00022, Y0 + .096, -.016); return k * (.94 if fille else 1), pt, R_, o
def tete(c, oreilles=True):
    q = prof(c); y = np.array(YS) / 1000; W, F, Bk, C = [curve(y, q[k] / 1000) for k in 'wfbc']; lg = c.get('lg', 0) / 1000; g = lambda k, d=0: c.get(k, d); ex, ey, by = c['ox'] / 1000, c['oy'] / 1000, c['by'] / 1000; n_ = c['n']; ko, pt, RO, oo = oreille(c)
    def f(p):
        x, ya, z = p[:, 0], p[:, 1] - Y0, p[:, 2]; yy = np.where(ya < .1, .1 * (ya + lg) / (.1 + lg), ya)  # visage allongé ou raccourci : le menton bouge, les yeux non
        yc = np.clip(yy, 0, .262); w, cc = np.maximum(W(yc), .002), C(yc); fr, bk = F(yc) - cc, Bk(yc) + cc; dz = z - cc; D = np.where(dz > 0, np.maximum(fr, .003), np.maximum(bk, .003))
        n = np.where(dz > 0, 2.10 + (-.20 + .62 * g('cr')) * np.exp(-((yc - .032) / .032) ** 2), 2.25); r = ((np.abs(x) / w) ** n + (np.abs(dz) / D) ** n) ** (1 / n); rad = np.minimum(w, D); L = np.sqrt(x * x + dz * dz); d = np.where(r > 1e-4, L * (1 - 1 / np.maximum(r, 1e-4)), -rad); d = np.minimum(d, .06)
        d = np.where(yy < 0, np.sqrt(np.maximum(d, 0) ** 2 + yy ** 2), np.where(yy > .262, np.sqrt(np.maximum(d, 0) ** 2 + (yy - .262) ** 2), d))
        ax, av = np.abs(x), (z > .02) * np.clip((z - .02) / .03, 0, 1); mm = .001
        d = d + av * (.0052 * g('orb', 1) * gauss(ax, ya, ex, ey + .004, .026, .0165) - .0020 * gauss(ax, ya, .047, .064, .024, .020) - .0016 * gauss(ax, ya, .030, ey + .035, .036, .010) + .0016 * gauss(ax, ya, .013, ey - .004, .009, .016))
        d = d - av * mm * (g('arc') * gauss(ax, ya, .027, ey + .024, .026, .0085) + g('pom') * gauss(ax, ya, .060, .076, .016, .012) - g('cx') * gauss(ax, ya, .057, .045, .015, .017))
        lv = g('lev', 1); d = d - av * (lv * .0009 * gauss(x, ya, 0, by + .0050, .017, .0026) - .0010 * gauss(x, ya, 0, by, .013, .0036) + lv * .0011 * gauss(x, ya, 0, by - .0060, .015, .0038)) - av * (-.0011 * gauss(x, ya, 0, by + .012, .012, .004) - .0014 * gauss(x, ya, 0, by - .015, .016, .0048)) + av * mm * g('fo') * gauss(x, ya, 0, -lg + .010, .0024, .006)
        d = d - av * (.0024 * gauss(x, ya, 0, -lg + .011, .013, .008) - .0016 * gauss(x, ya, 0, by - .016, .017, .0055))  # le menton pointe, un creux sous la lèvre
        # nez : arête (bosse ou creux, déviation), bout, ailes
        h, sa, ra, la, ha, bo, hh, ep, dv = n_; h, hh = h / 1000, hh / 1000; zt = .0925 + sa * mm - ra * mm + .0044; a0 = V(0, Y0 + hh, .0835 + (.0015 if g('arc') > 2 else 0)); a3 = V(dv * .3 * mm, Y0 + h + .0010, zt); a1 = a0 * .62 + a3 * .38 + V(dv * mm, 0, (.0012 + bo * mm)); a2 = a0 * .28 + a3 * .72 + V(dv * .8 * mm, 0, (.0004 + bo * .55 * mm)); e_ = ep * mm
        P_ = np.array([a3, a2, a1, a0]); zl = np.interp(p[:, 1], P_[:, 1], P_[:, 2]); pn = p.copy(); pn[:, 2] += np.clip(zl - p[:, 2], 0, .030)  # l'arête est pleine jusqu'à la joue : jamais de jour derrière le nez
        nz = polycap(pn, [a0, a1, a2, a3], [e_, e_ * 1.12, e_ * 1.25, ra * mm * .86]); nz = smin(nz, ellipsoid(p, a3 + V(0, -.0004, .0004), V(ra, ra * .92, ra) * mm), .003); e = p.copy(); e[:, 0] = np.abs(e[:, 0] - a3[0]); nz = smin(nz, ellipsoid(e, V(la * .52 * mm, Y0 + h - .0030, zt - .0085), V(la * .50, ha, 7.6) * mm), .0045); d = smin(d, nz, .0090)
        if oreilles:
            e = p.copy(); s = np.sign(e[:, 0]) + (e[:, 0] == 0); e[:, 0] *= s; o = oo; sh = ellipsoid(e, o, V(.0062, .0285 * ko, .0165 * ko), RO); sh = smin(sh, ellipsoid(e, o + RO.T @ V(-.001, -.0215 * ko, .0045 * ko), V(.0052, .0100 * ko, .0085 * ko), RO), .006)
            if pt: sh = smin(sh, capsule(e, o + RO.T @ V(0, .018 * ko, -.004), o + RO.T @ V(.002, .0285 * ko + pt * mm, -.010 - pt * .5 * mm), .0050, .0016), .007)
            cr = ellipsoid(e, o + RO.T @ V(.0068, .003, .0015), V(.0058, .0205 * ko, .0108 * ko), RO); sh = smax(sh, -cr, .0028); tr = ellipsoid(e, o + RO.T @ V(.0005, -.004, .0125 * ko), V(.0036, .0062, .0040), RO); sh = smin(sh, tr, .003); d = smin(d, sh, .0050)
        return d
    return f
def barbe(c, f, genre):
    by, lg = c['by'], c.get('lg', 0); h, la = c['n'][0], c['n'][3]
    def coor(p): y = (p[:, 1] - Y0) * 1000; return y, (y + lg) / (by + lg) * 41, np.abs(p[:, 0]) * 1000, p[:, 2]
    st = lambda x, y: 2.3 * np.sin(x * .27 + y * .10) + .8 * np.sin(x * .52 - y * .16 + 1)  # grosses mèches, pas de bruit
    def pleine(p):
        y, u, x, z = coor(p); bord = 26 + 34 * np.clip((x - 24) / 52, 0, 1) ** 1.3 + 26 * np.clip((x - 70) / 18, 0, 1); joue = ls(4, -6, u - bord - 4.5 * np.sin(x * .19 + .6)); m = ls(1.06, 1.22, np.hypot(x / 19, (y - by) / 10.5)); return joue * m * (z > -.045) * (8 + 13 * np.exp(-((u - 2) / 22) ** 2) * np.exp(-(x / 40) ** 2) + st(x, y))
    def moust(p, k=1): y, u, x, z = coor(p); return ls(1.12, .86, np.hypot((x - 13) / 17, (y - by - 13 + .16 * np.abs(x - 6)) / 5.6)) * (z > .05) * (6 * k + st(x, y) * .6)
    if genre == 'favoris':
        def ep(p): y, u, x, z = coor(p); return ls(56, 66, x + (u - 50) * .16) * ls(20, 32, u) * ls(100, 92, y) * ls(-.040, -.026, z) * ls(.066, .050, z) * (4.6 + st(x, y) * .6)
    elif genre == 'bouc':
        def ep(p): y, u, x, z = coor(p); return np.maximum(ls(1.08, .74, np.hypot(x / 21, (u - 9) / 17)) * (z > .02) * ls(29, 24, u) * (9 + st(x, y) * .6), 0)
    elif genre == 'pleine': ep = lambda p: np.maximum(pleine(p), moust(p, 1.25))
    elif genre == 'fourche': ep = lambda p: np.maximum(pleine(p) * .85, moust(p))
    else: ep = lambda p: p[:, 0] * 0 - 1
    def g(p):
        e = p.copy(); e[:, 0] = np.abs(e[:, 0]); d = np.maximum(f(p) - np.maximum(ep(p), -2) / 1000 + .0012, -(f(p) + .006)); x, y = e[:, 0] * 1000, (p[:, 1] - Y0) * 1000
        if genre == 'morse': z0 = .0885; d = polycap(e, [(.004, Y0 + (by + 15) / 1000, z0), (.020, Y0 + (by + 12) / 1000, z0 - .003), (.034, Y0 + (by + 1) / 1000, z0 - .012), (.039, Y0 + (by - 16) / 1000, z0 - .021)], [.0085, .0092, .0070, .0022]) - .0006 * np.sin(x * .42 + y * .18)
        if genre == 'fourche': d = smin(d, polycap(e, [(.010, Y0 + (-lg + 8) / 1000, .066), (.019, Y0 + (-lg - 14) / 1000, .080), (.023, Y0 + (-lg - 42) / 1000, .074)], [.0150, .0115, .0020]) - .0010 * np.sin(x * .40 + y * .12), .008)
        if genre == 'pleine': d = smin(d, polycap(e, [(.004, Y0 + (-lg + 6) / 1000, .066), (.006, Y0 + (-lg - 16) / 1000, .074), (.001, Y0 + (-lg - 34) / 1000, .070)], [.022, .0165, .0030]) - .0013 * np.sin(x * .32 + y * .10), .010)
        return d
    v, t, n = mesh(g, (-.12, 1.262, -.06), (.12, 1.47, .135), .0029, dict(pleine=3000, fourche=3200, favoris=1300, bouc=900, morse=1000)[genre])
    v, t, n = tranche(v, t, n, np.maximum(np.maximum(ep(v), 0) - .5, (f(v) - .0018) * 1000)); return v, t, n  # bord coupé net, sans dents de scie
def tore(c, ax, R_, r, A=18, B_=7):
    z = V(*ax) / np.linalg.norm(ax); x = np.cross([0, 1, 0] if abs(z[1]) < .9 else [1, 0, 0], z); x /= np.linalg.norm(x); y = np.cross(z, x); a, b = [q.ravel() for q in np.meshgrid(np.arange(A) / A * 2 * np.pi, np.arange(B_) / B_ * 2 * np.pi, indexing='ij')]; d = np.cos(a)[:, None] * x + np.sin(a)[:, None] * y; n = np.cos(b)[:, None] * d + np.sin(b)[:, None] * z; v = c + d * R_ + n * r; i = np.arange(A * B_).reshape(A, B_); j = np.roll(i, -1, 0); k = np.roll(i, -1, 1); l = np.roll(j, -1, 1); t = np.r_[np.c_[i.ravel(), j.ravel(), k.ravel()], np.c_[j.ravel(), l.ravel(), k.ravel()]]; q = np.cross(v[t[0, 1]] - v[t[0, 0]], v[t[0, 2]] - v[t[0, 0]]); return v, (t if q @ n[t[0, 0]] > 0 else t[:, ::-1]), n
def perle(c, r, A=10, E=6):
    th, a = [q.ravel() for q in np.meshgrid(np.arange(E + 1) / E * np.pi, np.arange(A) / A * 2 * np.pi, indexing='ij')]; n = np.stack([np.sin(th) * np.sin(a), np.cos(th), np.sin(th) * np.cos(a)], 1); i = np.arange((E + 1) * A).reshape(E + 1, A); k = np.roll(i, -1, 1); t = np.r_[np.c_[i[:-1].ravel(), i[1:].ravel(), k[:-1].ravel()], np.c_[k[:-1].ravel(), i[1:].ravel(), k[1:].ravel()]]; return c + n * r, t, n
def bijoux(c, b):
    ko, pt, RO, o = oreille(c); L = lambda *a: o + RO.T @ V(*a); lob = L(.001, -.0275 * ko, .004); bord = lambda a: L(.001, np.sin(a) * .0275 * ko, -np.cos(a) * .0160 * ko); G = []
    if b == 1: G = [(tore(lob + V(.001, -.0045, 0), (1, 0, .35), .0052, .0012), 1)]
    if b == 2: G = [(perle(lob + V(.004, .001, .001), .0030), 1), (perle(lob + V(.004, .001, .001), .0030), -1)]
    if b == 3: G = [(tore(lob + V(.001, -.0038, 0), (1, 0, .35), .0046, .0011), 1)] + [(tore(bord(a), (0, .9, .5), .0038, .0010, 14, 6), 1) for a in (.15, .62)] + [(perle(lob + V(.004, .001, .001), .0028), -1)]
    if b == 4: H = tore(lob + V(.002, -.0110, 0), (1, 0, .30), .0122, .0016, 26, 7); G = [(H, 1), (H, -1)]
    V_, T_, N_, k = [], [], [], 0
    for (v, t, n), s in G: m = V(s, 1, 1); V_.append(v * m); N_.append(n * m); T_.append((t if s > 0 else t[:, ::-1]) + k); k += len(v)
    return np.concatenate(V_), np.concatenate(T_), np.concatenate(N_)
def rayons(c):  # le crâne et les joues vus du centre : les mèches s'y posent
    C = V(0, 1.470, -.012); az, el = np.radians(np.arange(0, 360, 6)), np.radians(np.arange(-60, 91, 5)); r = np.linspace(.03, .2, 400); f = tete(c, False); A, E_ = np.meshgrid(az, el); D = np.stack([np.sin(A) * np.cos(E_), np.sin(E_), np.cos(A) * np.cos(E_)], -1).reshape(-1, 3); q = f((C + D[:, None] * r[None, :, None]).reshape(-1, 3)).reshape(len(D), -1); i = np.argmax(q > 0, 1); k = np.arange(len(D)); return np.round((r[i - 1] + (r[1] - r[0]) * -q[k, i - 1] / np.maximum(q[k, i] - q[k, i - 1], 1e-6)) * 2e5).astype('<u2')
def occ(v, on, t, ctx):
    from mathutils.bvhtree import BVHTree; from mathutils import Vector; o = 0; A, B_ = [], []
    for a, b in ctx: A.append(a); B_.append(b + o); o += len(a)
    bv = BVHTree.FromPolygons(np.concatenate(A).tolist(), np.concatenate(B_).tolist()); N = 20; i = np.arange(N) + .5; ph = np.arccos(1 - i / N * .94); th = np.pi * (1 + 5 ** .5) * i; D = np.stack([np.cos(th) * np.sin(ph), np.sin(th) * np.sin(ph), np.cos(ph)], 1); up = np.where(np.abs(on[:, 1:2]) < .9, [[0, 1, 0]], [[1, 0, 0]]); tx = np.cross(up, on); tx /= np.linalg.norm(tx, axis=1, keepdims=True); bx = np.cross(on, tx); a = np.empty(len(v))
    for i in range(len(v)):
        r = D[:, :1] * tx[i] + D[:, 1:2] * bx[i] + D[:, 2:] * on[i]; o_ = Vector(v[i] + on[i] * .0024); s = 0.
        for x in r: h = bv.ray_cast(o_, Vector(x), .16); s += 1 if h[0] is None else min(1, h[3] / .16) ** .6
        a[i] = s / N
    nb = np.zeros(len(v)); ac = np.zeros(len(v)); [(np.add.at(ac, t[:, i], a[t[:, j]]), np.add.at(nb, t[:, i], 1)) for i in range(3) for j in range(3) if i != j]; return .5 * a + .5 * ac / np.maximum(nb, 1)
if __name__ == '__main__':
    J = json.load(open(os.path.join(R, 'tetes.json'))); cv, ct, _ = mesh(T.cou('malo'), (-.12, 1.2, -.08), (.12, 1.36, .06), .005, 1500); D = {}
    def pose(N, v, t, sn, n, mat, a): D.update({N + '.pos': np.round(v * 16000).astype('<i2'), N + '.nor': np.round(sn * 127).astype('i1'), N + '.out': np.round(n * 127).astype('i1'), N + '.mat': np.stack([np.full(len(v), mat), np.round(np.clip(a, 0, 1) * 255)], 1).astype('u1'), N + '.idx': t.astype('<u2')}); print(N, len(v), 'sommets', len(t), 'triangles', flush=True)
    for nom in sys.argv[2:]:
        c = J[nom]; k = KC[c.get('g', 'g')]; f = tete(c); v, t, n = mesh(f, (-.14, 1.300 - max(c.get('lg', 0), 0) / 1000, -.15), (.14, 1.61, .122), .0030, 5000); q = (v - V(0, 1.455, -.012)) / [.098, .150, .108]; q /= np.linalg.norm(q, axis=1, keepdims=True); fr = ls(.0, .05, v[:, 2]) * ls(.085, .072, np.abs(v[:, 0])); m = .60 * fr[:, None]; sn = n * (1 - m) + q * m; sn /= np.linalg.norm(sn, axis=1, keepdims=True)
        vc = X.crane(v, k); pose('t_' + nom, vc, t, sn, n, 0, occ(vc, n, t, [(vc, t), (cv, ct)])); D['crane_' + nom] = rayons(c)
        if c.get('ba'): bv_, bt, bn = barbe(c, f, c['ba']); pose('b_' + nom, bv_, bt, bn, bn, 17, occ(bv_, bn, bt, [(bv_, bt)]))
        if c.get('bi'): v, t, n = bijoux(c, c['bi']); pose('j_' + nom, v, t, n, n, 24, np.ones(len(v)))
    np.savez(sys.argv[1], **D)
