"""Corps, mains, chaussures (surfaces implicites) et vêtements (patron implicite, coupe nette, drapé par simulation de tissu Blender)."""
import sys, os; sys.path.insert(0, os.path.dirname(__file__)); from lib import *; from tete import cou
SH, EL, WR = V(.116, 1.212, -.008), V(.281, 1.0635, -.008), V(.4333, .9263, -.008); U = (WR - SH) / np.linalg.norm(WR - SH); NV = V(.6691, .7431, 0)   # axe du bras, dos de la main
def sym(p): q = p.copy(); q[:, 0] = np.abs(q[:, 0]); return q
def armT(p): return (np.abs(p[:, 0]) - .116) * .7431 - (p[:, 1] - 1.212) * .6691
G = {'malo': dict(ta=1.0, ha=1.0, ep=1.0, br=1.0, ja=1.0), 'ysee': dict(ta=.90, ha=1.02, ep=.93, br=.88, ja=.95)}
def torse(p, g, o=0.):
    q = p * [1, 1, 1.38]; q[:, 2] += .010 * 1.38; d = polycap(q, [(0, .845, 0), (0, .90, 0), (0, 1.00, 0), (0, 1.08, .004), (0, 1.165, .004), (0, 1.215, -.004)], [.088 * g['ha'] + o, .090 * g['ha'] + o, .076 * g['ta'] + o, .090 * g['ta'] + o, .098 * g['ta'] + o, .072 + o]); d = smin(d, capsule(sym(q), (0, 1.150, .0), (.055, 1.172, 0), .080 * g['ta'] + o, .066 + o), .03)
    d = smin(d, capsule(sym(q), (0, .855, 0), (.040, .845, 0), .078 * g['ha'] + o, .066 * g['ha'] + o), .03); return d / 1.12
def bras(p, g, o=0., k=1): e = sym(p); b = g['br']; m = SH + U * .075; av = EL + U * .055; d = polycap(e, [SH - U * .012, SH + U * .03, m, EL, av, WR], [.036 * b + o, .037 * b + o, .034 * b + o, .0275 * b + o, .0275 * b + o, .0185 * b + o]); return d
def jambe(p, g, o=0.):
    e = sym(p); j = g['ja']; return polycap(e, [(.066, .845, -.004), (.072, .74, 0), (.078, .60, .004), (.080, .475, .008), (.082, .43, .002), (.083, .335, -.014), (.084, .20, -.018), (.084, .095, -.020)], [.068 * j + o, .067 * j + o, .057 * j + o, .0465 * j + o, .0425 * j + o, .0465 * j + o, .0330 * j + o, .0270 * j + o])
def corps(who):
    g = G[who]; c = cou(who)
    def f(p): d = smin(torse(p, g), bras(p, g), .030); d = smin(d, jambe(p, g), .022); return smin(d, c(p), .030)
    return f
def main_(who):
    k = 1 if who == 'malo' else .90; H = WR; R = np.stack([U, NV, V(0, 0, 1)])
    def f(p):
        e = (sym(p) - H) @ R.T; u, v, w = e[:, 0], e[:, 1], e[:, 2]; e = np.stack([u, v, w], 1); D = lambda a, b, ra, rb=None: capsule(e, a, b, ra * k, (rb or ra) * k)
        d = D((-.035, 0, 0), (.004, 0, 0), .0185, .0180); F = [(.0235, .0720, .066, .0088), (.0078, .0745, .075, .0092), (-.0085, .0720, .070, .0088), (-.0235, .0665, .054, .0078)]
        pal = None
        for w0, u0, L, r in F: c = D((.010, .001, w0 * .62), (u0 - .004, .001, w0), .0125, .0112); pal = c if pal is None else smin(pal, c, .010)
        d = smin(d, pal, .016)
        for w0, u0, L, r in F:
            a, b, c, t = (u0 - .004, .0012, w0), (u0 + L * .44, .0010, w0 * 1.05), (u0 + L * .74, -.0012, w0 * 1.06), (u0 + L - r * .6, -.0040, w0 * 1.06); fg = polycap(e, [a, b, c, t], [r * k * 1.02, r * k * .96, r * k * .88, r * k * .70]); d = smin(d, fg, .0052)
        th = polycap(e, [(.012, -.006, .016), (.034, -.010, .037), (.056, -.011, .050), (.078, -.012, .056)], [.0135 * k, .0115 * k, .0098 * k, .0074 * k]); d = smin(d, th, .009); return d
    return f
def plis(u, v, L):
    """plis sculptés : chaque trait (points, largeur, hauteur) lève une arête douce d'un côté et creuse un sillon net de l'autre"""
    o = np.zeros_like(u)
    for P, w, h in L:
        P = np.asarray(P, float); n = len(P) - 1; best = np.full_like(u, 9.); side = np.zeros_like(u); al = np.zeros_like(u)
        for i in range(n):
            a, b = P[i], P[i + 1]; dx, dy = b - a; L2 = dx * dx + dy * dy; t = np.clip(((u - a[0]) * dx + (v - a[1]) * dy) / L2, 0, 1); ex, ey = u - a[0] - t * dx, v - a[1] - t * dy; q = np.hypot(ex, ey); m = q < best; best = np.where(m, q, best); side = np.where(m, np.sign(dx * ey - dy * ex), side); al = np.where(m, (i + t) / n, al)
        s = best * side / (w * (1.15 - .45 * al)); tp = np.sin(np.pi * np.clip(al * .86 + .10, 0, 1)) ** .8; o += h * tp * (np.exp(-(s * s) * 1.6) - .72 * np.exp(-((s - 1.15) ** 2) * 5.5))
    return o
def lisse(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
MJ = lambda L, dy=0: [([(-x, y + dy) for x, y in P], w, -h if False else h) for P, w, h in L]
PJ = [([(.158, 1.128), (.100, 1.146), (.048, 1.132)], .013, .0062), ([(.160, 1.110), (.108, 1.092), (.062, 1.058)], .015, .0070), ([(.158, 1.080), (.128, 1.020), (.112, .962)], .014, .0052), ([(-.158, 1.132), (-.112, 1.138), (-.070, 1.118)], .013, .0060), ([(-.158, 1.104), (-.112, 1.070), (-.082, 1.020)], .015, .0068), ([(-.150, 1.03), (-.128, .985), (-.10, .95)], .013, .0045),
      ([(.140, .905), (.085, .922), (.030, .904)], .013, .0066), ([(.120, .868), (.060, .882), (-.010, .868)], .012, .0056), ([(-.142, .915), (-.095, .900), (-.050, .872)], .014, .0066), ([(-.055, 1.045), (-.034, .970), (.006, .915)], .015, .0040), ([(.058, .880), (.064, .835), (.070, .784)], .013, .0050), ([(-.040, .868), (-.046, .82), (-.044, .784)], .012, .0046), ([(-.112, .880), (-.118, .83), (-.122, .784)], .013, .0050), ([(.126, .875), (.130, .83), (.138, .784)], .012, .0046),
      ([(.200, 1.125), (.250, 1.150), (.300, 1.140)], .014, .0062), ([(.198, 1.095), (.245, 1.070), (.285, 1.020)], .015, .0066), ([(-.200, 1.125), (-.250, 1.142), (-.290, 1.128)], .014, .0060), ([(-.198, 1.09), (-.250, 1.060), (-.300, 1.030)], .015, .0064), ([(.345, 1.10), (.330, 1.02), (.300, .945)], .015, .0040), ([(.215, .915), (.275, .900), (.340, .918)], .014, .0066), ([(-.215, .905), (-.280, .918), (-.335, .900)], .013, .0060), ([(.250, .872), (.255, .83), (.262, .784)], .013, .0048), ([(-.265, .872), (-.262, .83), (-.270, .784)], .013, .0048), ([(.325, .868), (.33, .83), (.334, .784)], .012, .0040), ([(-.200, .86), (-.198, .82), (-.202, .784)], .012, .0042)]
def jersey(who):
    g = G[who]; m = who == 'malo'; fh = 1.0 if m else .82
    def f(p):
        o = .014 if m else .010; e = sym(p); q = p * [1, 1, 1.30]; q[:, 2] += .009; t = torse(p, g, o); fl = polycap(q, [(0, .72, 0), (0, .80, 0), (0, .93, 0), (0, 1.04, 0), (0, 1.12, 0)], [(.121 if m else .117), (.119 if m else .113), (.113 if m else .102), (.109 if m else .096), (.108 if m else .097)]) / 1.12; t = smin(t, fl, .03)
        a = SH + U * .010; b = SH + U * .22; s = capsule(e, a, b, (.0475 if m else .0425), (.066 if m else .055)); d = smin(t, s, .036); nr = np.abs(d) < .022
        if nr.any():
            r = p[nr]; an = np.arctan2(r[:, 0], (r[:, 2] + .007) * 1.15); u = an * .110; y = r[:, 1]; ta = armT(r); w = 1 - lisse(.045, .085, ta * lisse(1.02, 1.08, y) + (1 - lisse(1.02, 1.08, y)) * -1); D = plis(u, y, PJ) * w * fh + .0042 * np.sin(an * 5 + 1.3 + np.sin(an * 2)) * lisse(.93, .79, y) * w
            v = (sym(r) - SH) @ NV; ph = np.arctan2(r[:, 2] + .008, v) * .055; sg = np.sign(r[:, 0]); L = [([(.030, .150), (.075, .118), (.125, .105)], .013, .0058), ([(.028, -.150), (.070, -.120), (.120, -.112)], .013, .0056), ([(.040, .060), (.085, .045), (.140, .050)], .013, .0040), ([(.050, -.050), (.095, -.030), (.142, -.036)], .013, .0040)]
            D += plis(ta, ph * sg, L) * lisse(.03, .07, ta) * lisse(1.02, 1.08, y) * fh + .0022 * np.sin(ph / .055 * 4 + sg) * lisse(.09, .15, ta) * lisse(1.02, 1.08, y); d[nr] -= D
        return d
    return f
PS = {1: [([(.030, .722), (.066, .752), (.120, .772)], .013, .0070), ([(.034, .700), (.075, .705), (.125, .722)], .013, .0062), ([(.044, .675), (.060, .630), (.064, .560)], .014, .0060), ([(.100, .690), (.106, .625), (.112, .550)], .014, .0050), ([(.140, .72), (.142, .65), (.150, .555)], .013, .0040)], -1: [([(.030, .730), (.075, .742), (.125, .738)], .013, .0068), ([(.036, .706), (.070, .690), (.105, .650)], .014, .0066), ([(.050, .660), (.052, .61), (.058, .550)], .013, .0056), ([(.118, .680), (.120, .62), (.130, .550)], .014, .0050)]}
def short(who):
    g = G[who]; m = who == 'malo'; bas = .545 if m else .585; fh = 1 if m else .85
    def f(p):
        e = sym(p); q = p * [1, 1, 1.22]; q[:, 2] += .008; h = capsule(q, (0, .80, 0), (0, .90, 0), .112 * g['ha'], .102 * g['ha']) / 1.08; l = polycap(e, [(.060, .83, -.002), (.080, .66, .000), (.088, .48, .002)], [.078 * g['ha'], .082 if m else .076, .092 if m else .081]); d = smin(h, l, .018); nr = np.abs(d) < .022
        if nr.any():
            r = p[nr]; x, y, z = np.abs(r[:, 0]), r[:, 1], r[:, 2]; sg = np.sign(r[:, 0]); side = np.abs(np.arctan2(z, x - .06)) / 1.57; u = np.where(z > 0, .04 + .105 * (1 - np.clip(side - .0, 0, 1.7)), .04 + .105 * (1 - np.clip(side, 0, 1.7))); D = np.zeros(len(r))
            for k in (1, -1): D = np.where(sg * np.where(z > 0, 1, -1) == k, plis(x if False else u, y, PS[k]), D)
            an = np.arctan2(z, x - .082); D = D * lisse(.02, .034, np.abs(z)) * fh + .0040 * np.sin(an * 4 + sg * 1.1) * lisse(.70, .54, y) + .0011 * np.sin(np.arctan2(r[:, 0], z) * 34) * lisse(.835, .860, y); d[nr] -= D
        return d + (.018 if m else .020) * lisse(.750, .790, p[:, 1])
    return f
def manches(who):  # maillot de corps moulant
    g = G[who]
    def f(p): t = armT(p); e = sym(p); v = (e - SH) @ NV; z = e[:, 2]; an = np.arctan2(z, v); pl = .0013 * np.sin(t * 330 + 1.6 * np.sin(an * 2)) * np.exp(-((t - .222) / .045) ** 2) + .0011 * np.sin(t * 420 + np.cos(an) * 2.2) * np.exp(-((t - .350) / .035) ** 2); return bras(p, g, .0052) - pl
    return f
def poignet(who): g = G[who]; return lambda p: bras(p, g, .0085) - .0007 * np.sin(np.arctan2(sym(p)[:, 2], (sym(p) - SH) @ NV) * 26)
def chaussette(who):
    g = G[who]
    def f(p): y = p[:, 1]; a = np.arctan2(p[:, 2], sym(p)[:, 0] - .083); rev = .0050 * np.clip((y - .352) / .004, 0, 1) * np.clip((.404 - y) / .003, 0, 1); pl = .0016 * np.sin(y * 260 + 1.8 * np.sin(a * 2)) * np.exp(-((y - .125) / .030) ** 2); return jambe(p, g, .0045) - rev - pl
    return f
def chaussure(who):
    k = 1 if who == 'malo' else .94
    def f(p):
        e = sym(p); x, y, z = (e[:, 0] - .087) / k, e[:, 1], (e[:, 2] + .012) / k; q = np.stack([x, y, z], 1); mid = curve([-.075, -.05, 0, .06, .11, .16], [0, 0, .001, .004, .005, -.002])(z); X = q.copy(); X[:, 0] -= mid
        out = curve([-.074, -.066, -.045, -.01, .03, .075, .11, .140, .160, .170], [.004, .021, .030, .0305, .0335, .0405, .0415, .034, .019, .003])(np.clip(z, -.074, .170)); ln = np.maximum(np.abs(X[:, 0]) - out, np.maximum(-.0745 - z, z - .1705)); lift = .010 * np.clip((z - .095) / .075, 0, 1) ** 2
        sem = smax(ln - .0025, np.abs(y - .0105 - lift) - .0105, .004)
        h = curve([-.075, -.055, -.02, .02, .055, .09, .125, .155, .170], [.078, .082, .083, .078, .065, .052, .042, .032, .024])(np.clip(z, -.075, .17)) + lift * .5; yy = np.clip((y - .012) / np.maximum(h - .012, .01), 0, 1.6); w = out * np.sqrt(np.maximum(1 - yy ** 2.6, 0)) * (1 - .12 * yy); up = smax(np.abs(X[:, 0]) - np.maximum(w, .001), np.maximum(y - h, -.070 - z), .010) * .80; up = smax(up, z - .1645, .012)
        lg = capsule(X, (0, .068, .024), (0, .100, -.006), .0215, .0225); up = smin(up, lg, .014); col = capsule(X, (0, .085, -.030), (0, .104, -.028), .0290, .0300); up = smin(up, col, .012); trou = capsule(X, (0, .100, -.026), (0, .16, -.030), .0265, .034); up = smax(up, -trou, .004)
        lac = None
        for i in range(5):
            zz = .012 + i * .0145; yy0 = curve([-.0, .02, .055, .09], [.094, .083, .069, .0565])(zz); c = capsule(np.stack([np.abs(X[:, 0]), y, z + (np.abs(X[:, 0]) * .18)], 1), (0, yy0 + .004, zz), (.0165 + i * .001, yy0 - .006, zz), .0026); lac = c if lac is None else np.minimum(lac, c)
        up = smin(up, lac, .0012); return smin(up, sem, .0015) * k
    return f

# ---------- vêtements : coupe nette et ourlets
def coupe(o, plans):
    import bpy, bmesh; from mathutils import Vector; bm = bmesh.new(); bm.from_mesh(o.data)
    for co, no in plans: bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=Vector(B(V(*co))), plane_no=Vector(B(V(*no))), clear_outer=False, dist=1e-6)
    import mathutils; kill = []
    for fc in bm.faces:
        c = J(np.array(fc.calc_center_median()))
        for co, no in plans:
            if (c - V(*co)) @ V(*no) > 0 and (abs(no[0]) < .1 or (c[0] * no[0] > .12 * abs(no[0]) and c[1] > .98)): kill.append(fc); break
    bmesh.ops.delete(bm, geom=kill, context='FACES'); bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
    bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=.0004); bm.to_mesh(o.data); bm.free(); o.data.update()
def vetement(name, f, lo, hi, plans, tris=13000, step=.0042):
    v, t, _ = mesh(f, lo, hi, step, tris, normals=False); o = obj(name, v, t); coupe(o, plans); v = np.empty(len(o.data.vertices) * 3); o.data.vertices.foreach_get('co', v); o['nn'] = grad(f, J(v.reshape(-1, 3)), 1.2e-3).ravel().tolist(); return o
def ourlet(o, d=.0028, larg=.010):
    """retourne le bord : une épaisseur visible et un revers intérieur"""
    import bmesh; bm = bmesh.new(); bm.from_mesh(o.data); bm.normal_update(); eds = [e for e in bm.edges if e.is_boundary]; vs = {v for e in eds for v in e.verts}; inward = {}
    for v in vs: q = [e.other_vert(v) for e in v.link_edges if not e.is_boundary]; a = sum(((x.co - v.co).normalized() for x in q), v.co * 0); inward[v] = ((a.normalized() if a.length > 1e-6 else v.co * 0) * larg, v.normal.copy())
    r = bmesh.ops.extrude_edge_only(bm, edges=eds); nv = [g for g in r['geom'] if isinstance(g, bmesh.types.BMVert)]; src = {}
    for v in nv: s = min(vs, key=lambda q: (q.co - v.co).length_squared); src[v] = s
    for v in nv: v.co -= src[v].normal * d
    e2 = [g for g in r['geom'] if isinstance(g, bmesh.types.BMEdge) and all(x in src for x in g.verts)]; r2 = bmesh.ops.extrude_edge_only(bm, edges=e2); nv2 = [g for g in r2['geom'] if isinstance(g, bmesh.types.BMVert)]
    for v in nv2: s = min(nv, key=lambda q: (q.co - v.co).length_squared); v.co += inward[src[s]][0] - src[s].normal * .001
    bm.to_mesh(o.data); bm.free(); o.data.update()
PLJ = lambda m: [((0, .782, 0), (0, -1, 0)), ((0, 1.2560 if m else 1.2540, -.055), (0, .955, .30 if m else .34)), (tuple(SH + U * (.148 if m else .132)), tuple(U)), (tuple((SH + U * (.148 if m else .132)) * [-1, 1, 1]), tuple(U * [-1, 1, 1]))]
def habits(who):
    m = who == 'malo'; j = vetement('jersey', jersey(who), (-.30, .72, -.15), (.30, 1.31, .15), PLJ(m), 13000); y = .545 if m else .585
    return j, vetement('short', short(who), (-.20, .47, -.14), (.20, .92, .14), [((0, y, 0), (0, -1, 0)), ((0, .845, 0), (0, 1, 0))], 9000)
if __name__ == '__main__':
    who, out = sys.argv[1:3]; bpy = reset(); j, s = habits(who); m = who == 'malo'
    for o, c in ((j, (.85, .65, .12) if m else (.85, .87, .9)), (s, (.08, .13, .30))): mt = bpy.data.materials.new('m'); mt.use_nodes = True; mt.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (*c, 1); o.data.materials.append(mt); o.data.polygons.foreach_set('use_smooth', [True] * len(o.data.polygons))
    ourlet(j); ourlet(s)
    for n, f, lo, hi, st, tg in (('main', main_(who), (.40, .74, -.07), (.56, .98, .08), .0026, 4000), ('sh', chaussure(who), (.02, -.004, -.10), (.15, .15, .175), .0034, 6000), ('ch', chaussette(who), (.02, .07, -.10), (.15, .41, .07), .005, 4000), ('ma', manches(who), (.10, .90, -.06), (.45, 1.25, .06), .005, 4000)): v, t, nn = mesh(f, lo, hi, st, tg); a = obj(n, v, t, (.8, .55, .42) if n == 'main' else (.9, .75, .2) if n in ('sh', 'ch') else (.08, .13, .3)); a.data.normals_split_custom_set_from_vertices(B(nn).tolist())
    from tete import tete; v, t, nn = mesh(tete(who), (-.115, 1.32, -.15), (.115, 1.61, .12), .004, 7000); a = obj('t', v, t, (.8, .55, .42)); a.data.normals_split_custom_set_from_vertices(B(nn).tolist())
    argile(out, [(0, 2, (0, .82, 0), 4.6), (35, 5, (0, .82, 0), 4.6), (180, 5, (0, .82, 0), 4.6), (20, 5, (0, 1.02, 0), 1.75), (60, 25, (.48, .87, 0), .62), (70, 12, (.087, .05, .03), .9)], (380, 640), 12)
