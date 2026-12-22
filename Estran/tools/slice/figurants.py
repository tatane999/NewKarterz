"""Habitants du port : corps des héros allégé (pour rester léger à l'écran) et complété d'un couvre-chef modelé.
python figurants.py pecheur|marchande  ->  assets/slice/<nom>.json"""
import sys, os; sys.path.insert(0, os.path.dirname(__file__)); from lib import *; from scipy.spatial import cKDTree
import heros as X, tete as T
BASE = dict(pecheur='malo', marchande='ysee')
def dec(s, t): return np.frombuffer(base64.b64decode(s), t)
def go(nom):
    import bpy; b = BASE[nom]; D = json.load(open(f'assets/slice/{b}.json')); n = D['n']; v = dec(D['pos'], '<i2').reshape(-1, 3) / 16000.; A = {k: dec(D[k], t).reshape(n, -1) for k, t in (('nor', 'i1'), ('out', 'i1'), ('mat', 'u1'), ('ex', 'i1'), ('si', 'u1'), ('sw', 'u1'))}; t = dec(D['idx'], '<u4' if n > 65535 else '<u2').reshape(-1, 3).astype(int); m = A['mat'][:, 0]; P = []
    TAUX = {0: .42, 1: .22, 2: .16, 3: .3, 4: .16, 5: .18, 6: .2, 7: .16, 8: .16, 9: .34, 10: .34, 11: .5, 12: .3}
    for k in np.unique(m):
        if nom == 'pecheur' and k == 10: continue
        tk = t[m[t[:, 0]] == k]; u, inv = np.unique(tk, return_inverse=True); tk = inv.reshape(-1, 3); vk = v[u]
        if k in (9, 10):  # mèches gardées entières : seules celles qui dépassent du couvre-chef comptent
            lim = (lambda p: p[:, 1] - 1.505 - .30 * np.maximum(p[:, 2], -.05)) if nom == 'pecheur' else (lambda p: p[:, 1] - 1.54 - .45 * p[:, 2]); keep = (lim(vk)[tk] < .004).any(1); tk = tk[keep]
        me = bpy.data.meshes.new('x'); me.from_pydata(vk.tolist(), [], tk.tolist()); o = bpy.data.objects.new('x', me); bpy.context.collection.objects.link(o); d = o.modifiers.new('d', 'DECIMATE'); d.ratio = TAUX[int(k)]; e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); q = np.empty(len(e.vertices) * 3); e.vertices.foreach_get('co', q); q = q.reshape(-1, 3); e.calc_loop_triangles(); w = np.empty(len(e.loop_triangles) * 3, int); e.loop_triangles.foreach_get('vertices', w); w = w.reshape(-1, 3); bpy.data.objects.remove(o)
        used = np.unique(w); r = np.full(len(q), -1); r[used] = np.arange(len(used)); q = q[used]; w = r[w]; i = cKDTree(vk).query(q)[1]; P.append((q, w, {a: A[a][u][i] for a in A}))
    # couvre-chef : bonnet de laine à revers, ou foulard noué
    k = X.KC[b]; f0 = T.tete(b, False)
    if nom == 'pecheur':
        def f(p): y = p[:, 1] - 1.50 - .22 * np.maximum(p[:, 2], -.06); a = np.arctan2(p[:, 0], p[:, 2] + .012); cot = .0016 * np.cos(a * 46); d = f0(p * [1, 1, 1] - V(0, .012, 0)); cal = d - .021 - cot * .8 - .016 * np.clip((p[:, 1] - 1.575) / .06, 0, 1); rev = np.maximum(d - .029 - cot, np.abs(y - .012) - .021); return smin(np.maximum(cal, -y), rev, .006)
        lo, hi = (-.15, 1.44, -.17), (.15, 1.71, .15)
    else:
        def f(p): d = f0(p); y = p[:, 1] - 1.535 - .42 * p[:, 2]; a = np.arctan2(p[:, 0], p[:, 2] + .012); cal = d - .0215 - .0016 * np.sin(p[:, 1] * 95 + np.abs(a) * 5) * ls_(p); nd = capsule(p, V(0, 1.462, -.142), V(0, 1.448, -.152), .017); q1 = capsule(p, V(.004, 1.455, -.150), V(.052, 1.385, -.168), .0125); q2 = capsule(p, V(-.004, 1.455, -.150), V(-.046, 1.372, -.166), .0125); return smin(np.maximum(cal, -y), smin(nd, smin(q1, q2, .006), .008), .010)
        ls_ = lambda p: np.clip((.02 - p[:, 2]) / .06, 0, 1); lo, hi = (-.15, 1.34, -.20), (.15, 1.67, .15)
    c, w, nn = mesh(f, lo, hi, .0042, 3200); c = X.crane(c, k); N = len(c); g = np.zeros((N, 4), 'i1'); sw = np.zeros((N, 4), 'u1'); sw[:, 0] = 255; si = np.zeros((N, 4), 'u1'); si[:, 0] = 4; ny = np.round(nn * 127).astype('i1'); P.append((c, w, dict(nor=ny, out=ny, mat=np.stack([np.full(N, 12), np.full(N, 235)], 1).astype('u1'), ex=g, si=si, sw=sw)))
    o = 0; V_, I = [], []
    for q, w, a in P: V_.append(q); I.append(w + o); o += len(q)
    v = np.concatenate(V_); t = np.concatenate(I); b64 = lambda a: base64.b64encode(np.ascontiguousarray(a).tobytes()).decode(); R = {k: b64(np.concatenate([p[2][k] for p in P])) for k in A}; R.update(nom=nom, n=len(v), tris=len(t), os=D['os'], chaines=D['chaines'], pos=b64(np.round(v * 16000).astype('<i2')), idx=b64(t.astype('<u4' if len(v) > 65535 else '<u2'))); json.dump(R, open(f'assets/slice/{nom}.json', 'w'), separators=(',', ':')); print(nom, len(v), 'sommets', len(t), 'triangles', os.path.getsize(f'assets/slice/{nom}.json') // 1024, 'Ko')
go(sys.argv[1])
