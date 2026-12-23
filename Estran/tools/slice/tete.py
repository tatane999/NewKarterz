"""Tête dessinée : contour de face et profil, puis orbites, pommettes, nez, lèvres, oreilles. Surface implicite, normales exactes."""
import sys, os; sys.path.insert(0, os.path.dirname(__file__)); from lib import *
Y0 = 1.336  # menton
P = {  # hauteur au-dessus du menton (mm) : demi-largeur, avant, arrière, centre (mm)
 'malo': dict(y=[0, 5, 12, 24, 40, 58, 78, 98, 122, 150, 178, 204, 228, 246, 257, 262], w=[8, 22, 33, 48.5, 65, 77.5, 86.5, 91, 93.5, 96, 96.5, 91.5, 76, 54, 28, 6], f=[68, 76, 79.5, 80.5, 81.5, 84, 87, 89.5, 95, 99, 97.5, 90, 74, 52, 26, 4], b=[-46, -36, -20, 4, 30, 52, 78, 100, 116, 124, 123, 113, 92, 64, 32, 6], c=[56, 44, 30, 12, 0, -8, -12, -13, -13, -13, -13, -13, -13, -13, -13, -13]),
 'ysee': dict(y=[0, 5, 12, 24, 40, 58, 78, 98, 122, 150, 178, 204, 228, 246, 257, 262], w=[6, 18, 28, 42.5, 59, 73, 83, 88.5, 91.5, 94, 94.5, 89.5, 74, 52, 27, 6], f=[69.5, 77, 80, 80.5, 81, 83, 86, 88.5, 94.5, 99, 97.5, 90, 74, 52, 26, 4], b=[-48, -38, -22, 2, 28, 50, 76, 98, 114, 122, 121, 111, 90, 62, 31, 6], c=[58, 46, 32, 13, 0, -8, -12, -13, -13, -13, -13, -13, -13, -13, -13, -13]),
}
FILLES = {'ysee', 'ancienne', 'fillette'}
def tete(who, oreilles=True):
    q = P[who]; y = np.array(q['y']) / 1000; W, F, Bk, C = [curve(y, np.array(q[k]) / 1000) for k in 'wfbc']; fille = who in FILLES
    def f(p):
        x, yy, z = p[:, 0], p[:, 1] - Y0, p[:, 2]; yc = np.clip(yy, 0, .262); w, c = np.maximum(W(yc), .002), C(yc); fr, bk = F(yc) - c, Bk(yc) + c; dz = z - c; D = np.where(dz > 0, np.maximum(fr, .003), np.maximum(bk, .003))
        n = np.where(dz > 0, 2.12 + .42 * np.exp(-((yc - .045) / .035) ** 2), 2.25); r = ((np.abs(x) / w) ** n + (np.abs(dz) / D) ** n) ** (1 / n); rad = np.minimum(w, D); L = np.sqrt(x * x + dz * dz); d = np.where(r > 1e-4, L * (1 - 1 / np.maximum(r, 1e-4)), -rad); d = np.minimum(d, .06)
        d = np.where(yy < 0, np.sqrt(np.maximum(d, 0) ** 2 + yy ** 2), np.where(yy > .262, np.sqrt(np.maximum(d, 0) ** 2 + (yy - .262) ** 2), d))
        ax, av = np.abs(x), (z > .02) * np.clip((z - .02) / .03, 0, 1)
        d = d + av * (.0052 * gauss(ax, yy, .041, .101, .026, .0165) - .0022 * gauss(ax, yy, .047, .064, .024, .020) - .0016 * gauss(ax, yy, .030, .131, .036, .010) + .0016 * gauss(ax, yy, .013, .092, .009, .016))
        d = d + av * (.0009 * gauss(x, yy, 0, .0415, .017, .0024) - .0010 * gauss(x, yy, 0, .0360, .013, .0040) - .0011 * gauss(x, yy, 0, .0475, .013, .0038) + .0012 * gauss(x, yy, 0, .0285, .016, .0045) - .0014 * gauss(x, yy, 0, .012, .014, .009))
        nb, nt = (0, Y0 + .102, .0835), (0, Y0 + .0685, .0965 if not fille else .0955); nez = capsule(p, nb, nt, .0030, .0050 if not fille else .0044); nez = smin(nez, ellipsoid(p * [1, 1, 1], (0, Y0 + .0650, .0875), (.0098 if not fille else .0082, .0046, .0078)), .005); d = smin(d, nez, .0095)
        if oreilles:
            M = rot('x', -10) @ rot('y', 0); e = p.copy(); s = np.sign(e[:, 0]) + (e[:, 0] == 0); e[:, 0] *= s; R = rot('y', -24) @ rot('x', 12); o = (0.0905 if not fille else .0885, Y0 + .097, -.016); sh = ellipsoid(e, o, (.0062, .0285, .0165), R); sh = smin(sh, ellipsoid(e, (o[0] - .002, o[1] - .021, o[2] + .006), (.0052, .0100, .0085), R), .006)
            cr = ellipsoid(e, (o[0] + .0068, o[1] + .003, o[2] + .0015), (.0058, .0205, .0108), R); sh = smax(sh, -cr, .0028); tr = ellipsoid(e, (o[0] + .0005, o[1] - .004, o[2] + .0135), (.0036, .0062, .0040), R); sh = smin(sh, tr, .003); d = smin(d, sh, .0050)
        return d
    return f
def cou(who):
    k = 1 if who == 'malo' else .90
    def f(p): d = polycap(p, [(0, 1.215, -.014), (0, 1.285, -.016), (0, 1.375, -.022), (0, 1.420, -.034)], [.050 * k, .0440 * k, .0430 * k, .0370 * k]); e = p.copy(); e[:, 0] = np.abs(e[:, 0]); d = smin(d, capsule(e, (.010, 1.238, .026), (.046, 1.372, -.012), .0065 * k, .010 * k), .016); return smin(d, capsule(e, (.0, 1.225, -.02), (.075, 1.208, -.018), .032 * k, .026 * k), .03)
    return f
if __name__ == '__main__':
    bpy = reset(); out = sys.argv[1]; x = 0
    for w in ('malo', 'ysee'):
        v, t, n = mesh(tete(w), (-.115, 1.32, -.15), (.115, 1.61, .12), .0032, 9000); v2, t2, _ = mesh(cou(w), (-.12, 1.2, -.08), (.12, 1.36, .06), .005, 1500); print(w, len(v), len(t)); a = obj(w, v, t, (.86, .62, .50)); a.data.normals_split_custom_set_from_vertices(B(n).tolist()); b = obj(w + 'c', v2, t2, (.86, .62, .50))
        if w == 'malo': argile(out.replace('.png', '_m.png'), [(0, 0), (35, 0), (62, 0), (90, 0), (150, 5), (25, -25)], (330, 440), 12, (0, 1.455, 0), .92); bpy.ops.object.select_all(action='DESELECT'); [bpy.data.objects.remove(o) for o in (a, b)]
        else: argile(out.replace('.png', '_y.png'), [(0, 0), (35, 0), (62, 0), (90, 0), (150, 5), (25, -25)], (330, 440), 12, (0, 1.455, 0), .92)
