"""Boîte à outils de modélisation du décor : chaque pièce porte ses UV en mètres, sa couche de texture, sa teinte et son mouvement."""
import numpy as np
CREPI, GRANIT, DALLE, ARDOISE, PEINT, BOIS, CORDE, HERBE, ROCHE, SABLE, METAL, ENSEIGNE, VERRE, FILET, LAMPE, UNI, TISSU = range(17)
ECH = {CREPI: 3.2, GRANIT: 2.6, DALLE: 4.2, ARDOISE: 1.9, PEINT: 1.15, BOIS: 1.5, CORDE: .30, HERBE: 3.6, ROCHE: 5.5, SABLE: 4.5, METAL: 1.6, ENSEIGNE: 1., VERRE: 1., FILET: 1., LAMPE: 1., UNI: 1., TISSU: 1.}
V = lambda *a: np.array(a, float); hx = lambda c: np.array([int(c[i:i + 2], 16) for i in (1, 3, 5)]) / 255. if isinstance(c, str) else np.array(c, float)
def ry(a): c, s = np.cos(a), np.sin(a); return np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])
def rx(a): c, s = np.cos(a), np.sin(a); return np.array([[1, 0, 0], [0, c, -s], [0, s, c]])
def rz(a): c, s = np.cos(a), np.sin(a); return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])
class Geo:
    def __init__(s, seed=5): s.P = []; s.M = [(np.eye(3), V(0, 0, 0))]; s.r = np.random.RandomState(seed); s.grp = 0; s.F = []; s.col = []
    # repères emboîtés : with g.a((x,y,z), R):
    def a(s, p=(0, 0, 0), R=None):
        g = s
        class C:
            def __enter__(_): R0, p0 = g.M[-1]; g.M.append((R0 @ (np.eye(3) if R is None else R), p0 + R0 @ V(*p))); return g
            def __exit__(_, *e): g.M.pop()
        return C()
    def add(s, v, t, uv, lay, tint='#ffffff', n=None, vent=0., grp=None, brut=False, doux=False):
        v = np.asarray(v, float).reshape(-1, 3); t = np.asarray(t, int).reshape(-1, 3); uv = np.asarray(uv, float).reshape(-1, 2); R, p = s.M[-1]; k = len(v)
        if doux: # normales lissées sur les sommets partagés
            f = np.cross(v[t[:, 1]] - v[t[:, 0]], v[t[:, 2]] - v[t[:, 0]]); n = np.zeros_like(v); [np.add.at(n, t[:, q], f) for q in range(3)]; n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9)
        if n is None: # facettes : sommets dédoublés
            a, b, c = v[t[:, 0]], v[t[:, 1]], v[t[:, 2]]; f = np.cross(b - a, c - a); l = np.linalg.norm(f, axis=1, keepdims=True); ok = l[:, 0] > 1e-10; t = t[ok]; f = f[ok] / l[ok]; idx = t.ravel(); v = v[idx]; uv = uv[idx]; n = np.repeat(f, 3, 0); t = np.arange(len(v)).reshape(-1, 3)
            if np.ndim(tint) == 2: tint = tint[idx]
            if np.ndim(vent) == 1: vent = np.asarray(vent)[idx]
        k = len(v); ti = hx(tint); ti = np.tile(ti, (k, 1)) if ti.ndim == 1 else ti
        s.P.append(dict(v=v @ R.T + p, t=t, n=np.asarray(n, float) @ R.T, uv=uv if brut else uv / ECH[lay], lay=np.full(k, lay), ti=ti, vent=np.full(k, vent) if np.isscalar(vent) else np.asarray(vent), grp=np.full(k, s.grp if grp is None else grp)))
    def quad(s, a, b, c, d, lay, tint='#ffffff', uv0=None, nu=1, nv=1, vent=0., uv=None):
        a, b, c, d = map(lambda q: V(*q), (a, b, c, d)); U, W = np.meshgrid(np.linspace(0, 1, nu + 1), np.linspace(0, 1, nv + 1)); U, W = U.ravel(), W.ravel(); v = (1 - W)[:, None] * ((1 - U)[:, None] * a + U[:, None] * b) + W[:, None] * ((1 - U)[:, None] * d + U[:, None] * c)
        if uv is None: lu = np.linalg.norm(b - a); lv = np.linalg.norm(d - a); o = s.r.rand(2) * 7 if uv0 is None else uv0; q = np.stack([o[0] + U * lu, o[1] + W * lv], 1); br = False
        else: x0, y0, x1, y1 = uv; q = np.stack([x0 + (x1 - x0) * U, y0 + (y1 - y0) * W], 1); br = True
        i = np.arange((nu + 1) * (nv + 1)).reshape(nv + 1, nu + 1); A, B_, C_, D_ = i[:-1, :-1].ravel(), i[:-1, 1:].ravel(), i[1:, 1:].ravel(), i[1:, :-1].ravel(); t = np.r_[np.c_[A, B_, C_], np.c_[A, C_, D_]]; s.add(v, t, q, lay, tint, vent=vent if np.isscalar(vent) else np.asarray(vent)[t.ravel()] if False else vent, brut=br)
    def boite(s, c, d, lay, tint='#ffffff', R=None, b=.012, faces='xXyYzZ', vert=None):
        """boîte de centre c et de dimensions d, arêtes abattues ; vert : axe du fil du bois"""
        c = V(*c); h = V(*d) / 2; b = min(b, h.min() * .6); R = np.eye(3) if R is None else R; o = s.r.rand(2) * 7
        Vv, Uu, Nn, Tt, ID = [], [], [], [], {}
        for ax in range(3):
            for sg in (-1, 1):
                if 'xyz'[ax].upper() not in faces and sg > 0 or 'xyz'[ax] not in faces and sg < 0: continue
                u, w = (ax + 1) % 3, (ax + 2) % 3; q = []; ks = []
                for su, sw in ((-1, -1), (1, -1), (1, 1), (-1, 1)): p = np.zeros(3); p[ax] = sg * h[ax]; p[u] = su * (h[u] - b); p[w] = sw * (h[w] - b); q.append(p); e = [0, 0, 0]; e[ax], e[u], e[w] = sg, su, sw; ks.append((ax, *e))
                hor, ver = (0, 1) if ax == 2 else (2, 1) if ax == 0 else (0, 2); lv = vert if vert is not None else (1 if ax != 1 else 2); q = np.array(q); k = len(Vv); Uu += (np.stack([q[:, hor if lv != hor else ver], q[:, lv] if lv != ax else q[:, ver]], 1) + o).tolist(); m = np.zeros(3); m[ax] = sg; Vv += q.tolist(); Nn += [m] * 4; Tt += [(k, k + 1, k + 2), (k, k + 2, k + 3)] if sg > 0 else [(k, k + 2, k + 1), (k, k + 3, k + 2)]; ID.update({a: k + z for z, a in enumerate(ks)})
        if b > .002:
            Q = np.array(Vv)
            for ax in range(3): # arêtes : elles partagent les sommets des faces, la lumière y glisse d'une face à l'autre
                u, w = (ax + 1) % 3, (ax + 2) % 3
                for su in (-1, 1):
                    for sw in (-1, 1):
                        e = lambda f, sa: (f, *[sa if c_ == ax else su if c_ == u else sw for c_ in range(3)]); z = [e(u, -1), e(u, 1), e(w, 1), e(w, -1)]
                        if not all(a in ID for a in z): continue
                        z = [ID[a] for a in z]; f = np.cross(Q[z[1]] - Q[z[0]], Q[z[2]] - Q[z[0]]); m = np.zeros(3); m[u], m[w] = su, sw; z = z if f @ m > 0 else z[::-1]; Tt += [(z[0], z[1], z[2]), (z[0], z[2], z[3])]
        with s.a(c, R): s.add(Vv, Tt, Uu, lay, tint, n=np.array(Nn, float))
    def tour(s, prof, lay, tint='#ffffff', n=16, c=(0, 0, 0), lisse=True, ferme=True, a0=0., sect=2 * np.pi, k=(1, 1)):
        """surface de révolution, profil [(rayon, hauteur)] de bas en haut"""
        P = np.array(prof, float); m = len(P); A = a0 + np.linspace(0, sect, n + 1); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; T = np.gradient(P, axis=0); nr = np.stack([T[:, 1], -T[:, 0]], 1); nr /= np.maximum(np.linalg.norm(nr, axis=1, keepdims=True), 1e-9); rm = max(P[:, 0].max() * .8, .05)
        v = np.stack([np.outer(np.sin(A), P[:, 0]) * k[0], np.tile(P[:, 1], (n + 1, 1)), np.outer(np.cos(A), P[:, 0]) * k[1]], 2).reshape(-1, 3) + V(*c); no = np.stack([np.outer(np.sin(A), nr[:, 0]), np.tile(nr[:, 1], (n + 1, 1)), np.outer(np.cos(A), nr[:, 0])], 2).reshape(-1, 3); uv = np.stack([np.repeat(A * rm, m), np.tile(L, n + 1)], 1); i = np.arange((n + 1) * m).reshape(n + 1, m); a, b, c_, d = i[:-1, :-1].ravel(), i[1:, :-1].ravel(), i[1:, 1:].ravel(), i[:-1, 1:].ravel(); t = np.r_[np.c_[a, b, c_], np.c_[a, c_, d]]; s.add(v, t, uv, lay, tint, n=no if lisse else None)
    def tube(s, pts, r, lay, tint='#ffffff', n=6, vent=0., bouts=True):
        P = np.array(pts, float); m = len(P); T = np.gradient(P, axis=0); T /= np.maximum(np.linalg.norm(T, axis=1, keepdims=True), 1e-9); u = np.cross(T[0], V(0, 1, 0) if abs(T[0][1]) < .9 else V(1, 0, 0)); u /= np.linalg.norm(u); U = []
        for i in range(m): u = u - (u @ T[i]) * T[i]; u /= np.linalg.norm(u); U.append(u)
        U = np.array(U); W = np.cross(T, U); A = np.linspace(0, 2 * np.pi, n + 1); r = np.broadcast_to(r, m); no = (U[:, None] * np.cos(A)[None, :, None] + W[:, None] * np.sin(A)[None, :, None]); v = P[:, None] + no * r[:, None, None]; L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; uv = np.stack([np.tile(A * max(r.max(), .012) * 1.6, m), np.repeat(L, n + 1)], 1); i = np.arange(m * (n + 1)).reshape(m, n + 1); a, b, c, d = i[:-1, :-1].ravel(), i[1:, :-1].ravel(), i[1:, 1:].ravel(), i[:-1, 1:].ravel(); t = np.r_[np.c_[a, d, c], np.c_[a, c, b]]; vv = vent if np.isscalar(vent) else np.repeat(np.asarray(vent), n + 1); s.add(v.reshape(-1, 3), t, uv, lay, tint, n=no.reshape(-1, 3), vent=vv)
    def corde(s, a, b, creux, r=.018, tint='#f2e4bf', n=12, vent=0., lay=CORDE): t = np.linspace(0, 1, n + 1); p = np.outer(1 - t, V(*a)) + np.outer(t, V(*b)); p[:, 1] -= creux * 4 * t * (1 - t); s.tube(p, r, lay, tint, 5, vent=vent * np.sin(np.pi * t) if vent else 0.); return p
    def mur(s, w, h, trous, lay, tint='#ffffff', prof=.16, x0=0., y0=0., pas=1.1, fond=True, pignon=None):
        """mur dans le plan z=0 tourné vers +z, percé de trous (x, y, l, h), avec les tableaux ; pignon : hauteur de la pointe"""
        xs = {x0, x0 + w}; ys = {y0, y0 + h}
        for x, y, a, b in trous: xs |= {x, x + a}; ys |= {y, y + b}
        def dec(q): q = sorted(q); o = [q[0]]; [o.extend(np.linspace(a, b, max(1, int(np.ceil((b - a) / pas))) + 1)[1:]) for a, b in zip(q, q[1:])]; return np.array(o)
        xs, ys = dec(xs), dec(ys); dans = lambda x, y: any(a < x < a + c and b < y < b + d for a, b, c, d in trous); v = np.stack([np.tile(xs, len(ys)), np.repeat(ys, len(xs)), np.zeros(len(xs) * len(ys))], 1); n = len(xs); t = []
        for j in range(len(ys) - 1):
            for i in range(n - 1):
                if not dans((xs[i] + xs[i + 1]) / 2, (ys[j] + ys[j + 1]) / 2): a = j * n + i; t += [(a, a + 1, a + n + 1), (a, a + n + 1, a + n)]
        s.add(v, t, v[:, :2], lay, tint)
        for x, y, a, b in trous: s.quad((x, y, 0), (x, y, -prof), (x, y + b, -prof), (x, y + b, 0), lay, tint); s.quad((x + a, y, -prof), (x + a, y, 0), (x + a, y + b, 0), (x + a, y + b, -prof), lay, tint); s.quad((x, y + b, -prof), (x + a, y + b, -prof), (x + a, y + b, 0), (x, y + b, 0), lay, tint); s.quad((x, y, 0), (x + a, y, 0), (x + a, y, -prof), (x, y, -prof), lay, tint)
        if pignon: m = 5; k = np.linspace(0, 1, m + 1); g = np.linspace(x0, x0 + w, 2 * m + 1); top = y0 + h + pignon * (1 - np.abs((g - x0) / w * 2 - 1)); v = np.r_[np.c_[g, np.full(2 * m + 1, y0 + h), 0 * g], np.c_[g, top, 0 * g]]; q = 2 * m + 1; t = []; [t.extend([(i, i + 1, q + i + 1), (i, q + i + 1, q + i)]) for i in range(2 * m)]; s.add(v, t, v[:, :2], lay, tint)
    def deforme(s, i0, f):
        for p in s.P[i0:]: p['v'] = f(p['v'])
    def fusion(s): k = np.r_[0, np.cumsum([len(p['v']) for p in s.P])]; return {**{q: np.concatenate([p[q] for p in s.P]) for q in ('v', 'n', 'uv', 'lay', 'ti', 'vent', 'grp')}, 't': np.concatenate([p['t'] + o for p, o in zip(s.P, k)])}
