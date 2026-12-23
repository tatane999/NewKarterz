"""Coiffures : chaque mèche est une lame bombée balayée le long d'une courbe. Coordonnées (azimut, élévation, décollement mm) autour du crâne, ou point absolu."""
import sys, os; sys.path.insert(0, os.path.dirname(__file__)); from lib import *; from tete import tete
C = V(0, 1.470, -.012)
class Coiffe:
    def __init__(s, who): s.f = tete(who, False); s.L = []; s.rs = np.random.RandomState(7); s.cache = {}
    def scalp(s, az, el, mm=0.):
        k = (round(az, 1), round(el, 1))
        if k not in s.cache:
            a, e = np.radians(az), np.radians(el); d = V(np.sin(a) * np.cos(e), np.sin(e), np.cos(a) * np.cos(e)); r = np.linspace(.03, .2, 140); q = s.f(C + d * r[:, None]); i = np.argmax(q > 0); r0 = r[i - 1] + (r[1] - r[0]) * (-q[i - 1]) / max(q[i] - q[i - 1], 1e-6); s.cache[k] = (d, r0)
        d, r0 = s.cache[k]; return C + d * (r0 + mm / 1000)
    def pt(s, q): return s.scalp(*q) if not isinstance(q, dict) else V(*q['p'])
    # pts : racine -> pointe ; w demi-largeur (mm) ; ep épaisseur relative ; forme : où la mèche est la plus large ; mat : 0 base, 1 mèche claire, 2 dessous
    def m(s, pts, w=16, ep=.36, large=.38, mat=0, n=18, pointe=1.7, racine=.45, ch=None, tw=0., k=8, co=.0):
        P = np.array([s.pt(q) for q in pts]); s.L.append(dict(P=P, w=w / 1000, ep=ep, large=large, mat=mat, n=n, pointe=pointe, racine=racine, ch=ch, tw=tw, k=k, r=s.rs.rand(), co=co))
    def build(s):
        A = {k: [] for k in ('v', 'n', 'u', 't', 'r', 'mat', 'ch', 'cen', 'i')}; base = 0
        for L in s.L:
            P = L['P']; m = len(P); tt = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1) ** .7)]; tt /= tt[-1]; from scipy.interpolate import CubicSpline; cs = CubicSpline(tt, P, bc_type='natural'); n = L['n']; t = np.linspace(0, 1, n + 1); c = cs(t); T = np.gradient(c, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True)
            out = c - (C + V(0, -.02, 0)); out[:, 1] *= np.where(c[:, 1] < 1.40, .15, 1); N = out - (out * T).sum(1, keepdims=True) * T; N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-6)
            for i in range(1, n + 1): N[i] = N[i] * .55 + N[i - 1] * .45; N[i] -= N[i] @ T[i] * T[i]; N[i] /= np.linalg.norm(N[i])
            S_ = np.cross(T, N); a = L['tw'] * t; N2 = N * np.cos(a)[:, None] + S_ * np.sin(a)[:, None]; S_ = np.cross(T, N2); N = N2
            lg = L['large']; w = np.where(t < lg, L['racine'] + (1 - L['racine']) * np.sin(np.pi / 2 * np.clip(t / lg, 0, 1)), np.maximum(1 - np.clip((t - lg) / (1 - lg), 0, 1) ** L['pointe'], 0)) * L['w']; w = np.maximum(w, .0004); K = L['k']; V_ = []; U_ = []
            for j in range(K): u = -1 + 2 * j / (K - 1); h = (1 - abs(u) ** 2.1) ** .72 * (1 + .10 * np.cos(u * np.pi * 2.5) * (1 - abs(u))); V_.append(c + S_ * (w * u)[:, None] + N * (w * L['ep'] * h - w * L['co'] * u * u)[:, None]); U_.append(np.full(n + 1, u))      # face bombée, légèrement striée
            for j in range(1, K - 1): u = 1 - 2 * j / (K - 1); V_.append(c + S_ * (w * u)[:, None] - N * (w * L['ep'] * .42 * (1 - u * u) + w * L['co'] * u * u)[:, None]); U_.append(np.full(n + 1, 3. - u if False else 2 + abs(u)))
            R = len(V_); v = np.stack(V_, 1).reshape(-1, 3); idx = []
            for i in range(n):
                for j in range(R): a0, b0 = i * R + j, i * R + (j + 1) % R; idx += [(a0, b0, a0 + R), (b0, b0 + R, a0 + R)]
            idx = np.array(idx); nn = vnormals(v, idx); cc = np.repeat(c, R, 0)
            if np.einsum('ij,ij->i', nn, v - cc).mean() < 0: idx = idx[:, ::-1]; nn = -nn
            A['v'].append(v); A['n'].append(nn); A['u'].append(np.stack(U_, 1).ravel()); A['t'].append(np.repeat(t, R)); A['r'].append(np.full(len(v), L['r'])); A['mat'].append(np.full(len(v), L['mat'])); A['ch'] += [L['ch']] * len(v); A['cen'].append(cc); A['i'].append(idx + base); base += len(v)
        return {k: (np.concatenate(x) if k != 'ch' else x) for k, x in A.items()}
def malo():
    h = Coiffe('malo'); m = h.m; j = h.rs.uniform
    for i, az in enumerate(range(112, 262, 21)): m([(az, 34, 5), (az, 2, 9), (az + 4, -24, 10), (az + (9 if i % 2 else -5), -47, 13 + 5 * (i % 2))], 17, ch='dos', mat=2 if i % 2 else 0)
    for i, az in enumerate(range(96, 268, 21)): m([(170 + (az - 180) * .5, 74, 6), (az, 42, 15), (az + 3, 12, 20), (az + 12, -12 - 6 * (i % 2), 34 + 6 * (i % 3))], 21, .42, ch='dos', tw=.25)
    # épi : tout part d'un tourbillon à l'arrière du crâne et s'enroule ; les pointes se relèvent
    for i, (az, w, l, d, r) in enumerate(((-55, 15, 30, 34, 50), (-20, 16, 34, 30, 54), (15, 17, 36, 28, 52), (52, 18, 38, 34, 46), (88, 19, 40, 36, 42), (124, 19, 42, 34, 38), (160, 20, 40, 30, 34), (196, 19, 38, 30, 34), (232, 18, 34, 30, 40), (268, 17, 32, 32, 46))): m([(200 + (az - 200) * .25, 84, 0), (az, 71, 17), (az + d * .5, 58, l - 6), (az + d, r - 2, l + 12 + 5 * (i % 3))], w, .46, ch='haut', large=.45, tw=.28, racine=.3)
    for a, w, e1 in ((20, 17, 60), (-35, 16, 58), (70, 16, 60), (120, 15, 62)): m([(a, 62, 8), (a, 80, 25), (a + 176, 78, 30), (a + 190, e1, 33), (a + 205, e1 - 16, 42)], w, .42, ch='haut', large=.5, tw=.2, racine=.35)
    for a, l, e_, w in ((175, 46, 50, 14), (120, 50, 52, 14), (60, 44, 48, 12), (235, 40, 50, 12), (-70, 34, 52, 11)): m([(a + 20, 80, 2), (a + 6, 70, 26), (a - 8, 62, l - 6), (a - 18, e_, l + 10)], w, .5, ch='haut', large=.42, tw=.35, racine=.3)
    for s in (1, -1):
        m([(s * 40, 74, 6), (s * 76, 42, 15), (s * 84, 10, 16), (s * 90 + 6, -14, 24)], 20, ch='cote' + ('G' if s > 0 else 'D')); m([(s * 34, 72, 6), (s * 64, 40, 13), (s * 70, 6, 12), (s * 73, -24, 11), (s * 68, -38, 13)], 13, ch='cote' + ('G' if s > 0 else 'D'), large=.32); m([(s * 60, 70, 5), (s * 100, 38, 13), (s * 106, 8, 14), (s * 112 + 5, -18, 22)], 20, ch='cote' + ('G' if s > 0 else 'D')); m([(s * 80, 30, 4), (s * 88, 6, 8), (s * 90, -14, 10), (s * 86, -34, 12)], 11, mat=2, ch='cote' + ('G' if s > 0 else 'D'))
    f = 'front'
    for a1, a2, a3, w in ((-46, -44, -38, 19), (-26, -26, -20, 20), (-8, -8, -2, 20), (10, 12, 17, 20), (28, 30, 34, 20), (46, 48, 50, 19)): m([(a1 * .5, 80, 4), (a1, 54, 12), (a2, 28, 12), (a3, 2, 8)], w, .2, mat=2, ch=f, racine=.95, pointe=3.4, n=16)
    m([(22, 76, 7), (40, 50, 21), (54, 24, 21), (62, -4, 17)], 19, ch=f, tw=-.2, racine=.7); m([(-22, 76, 6), (-46, 48, 17), (-56, 22, 17), (-58, -8, 14)], 18, ch=f, tw=.2, racine=.7)
    m([(-14, 78, 7), (-26, 52, 20), (-34, 26, 19), (-30, -3, 13)], 18, ch=f, tw=.12); m([(12, 78, 8), (26, 52, 25), (37, 27, 24), (43, 1, 16)], 19, ch=f, tw=-.2, racine=.7)
    m([(-6, 79, 8), (-8, 54, 23), (-12, 28, 21), (-4, -2, 12)], 17, ch=f); m([(5, 79, 9), (12, 54, 27), (18, 29, 24), (22, 3, 14)], 17, ch=f, tw=-.1)
    m([(-2, 80, 8), (0, 56, 25), (4, 32, 23), (9, 7, 14)], 15, ch=f, tw=.1); m([(-10, 79, 7), (-18, 54, 21), (-22, 30, 20), (-17, 8, 14)], 13, ch=f)
    for a, b, c_, w_ in ((-40, 20, 21, 6), (30, 22, 27, 5), (-2, 24, 27, 5), (56, 18, 24, 6), (-62, 16, 22, 5)): m([(a * .4, 78, 10), (a * .9, 52, c_ + 3), (a + 6, b + 4, c_), (a + 16, b - 22, c_ - 7)], w_, .5, ch=f, pointe=2.4)
    for a, e_ in ((100, 10), (134, 4), (165, 12), (198, 2), (228, 9), (256, 6)): m([(a, 66, 16), (a + 3, 36, 23), (a + 9, e_, 30), (a + 20, e_ - 20, 44)], 7, .5, ch='dos', pointe=2.4)
    m([(8, 80, 11), (19, 56, 31), (29, 32, 29), (33, 9, 19)], 9, .5, mat=1, ch=f, tw=-.15); 
    return h
def ysee():
    h = Coiffe('ysee'); m = h.m; X = lambda x, y, z: {'p': (x, y, z)}
    for i, az in enumerate((118, 140, 160, 180, 200, 220, 242)): a = np.radians(az); x, z = np.sin(a), np.cos(a); m([(az, 40, 4), (az, 0, 7), X(x * .098, 1.345, z * .104 - .018), X(x * .098, 1.22, z * .088 - .034), X(x * .086 - .006 * (i % 2), 1.075 + .022 * (i % 3), z * .080 - .046)], 23, .22, ch='D', mat=2, n=26, large=.5, pointe=2.4)
    for i, az in enumerate((100, 121, 143, 165, 187, 209, 231, 254)):
        a = np.radians(az); x, z = np.sin(a), np.cos(a); L = (.155, .06, .015, -.02, .0, .035, .02, .13)[i]; m([(150 + (az - 170) * .55, 80, 6), (az, 48, 13), (az, 8, 14), X(x * .112, 1.355, z * .118 - .014), X(x * .118, 1.225, z * .104 - .030), X(x * .106 + (.012 if i % 2 else -.008), 1.045 + L, z * .098 - .048)], 27, .24, ch='D', n=30, large=.46, pointe=2.6, tw=.06)
    for s in (1, -1):
        c = 'G' if s > 0 else 'R'
        m([(-10 + s * 22, 78, 6), (s * 62, 46, 14), (s * 72, 8, 13), X(s * .101, 1.375, .036), X(s * .104, 1.255, .050), X(s * .090, 1.125, .072)], 15, .30, ch=c, n=28, large=.42, pointe=2.2); m([(-10 + s * 30, 78, 6), (s * 80, 46, 14), (s * 88, 8, 14), X(s * .109, 1.370, .004), X(s * .112, 1.260, .012), X(s * .106, 1.165, .020)], 18, .28, ch=c, n=28, large=.42, pointe=2.4); m([(s * 60, 40, 5), (s * 76, 8, 8), X(s * .096, 1.380, .022), X(s * .098, 1.27, .034), X(s * .092, 1.19, .046)], 12, .28, mat=2, ch=c, n=24, large=.4)
    p = -20
    for (a1, a2, a3, w) in ((-4, 6, 11, 25), (-20, -11, -7, 24), (12, 24, 31, 25), (30, 44, 52, 23), (-34, -30, -26, 23), (-50, -52, -50, 22)): m([(p + a1 * .2, 82, 5), (a1, 56, 12), (a2, 30, 12), (a3, 1, 8)], w, .2, mat=2, ch='F', racine=.95, pointe=3.4, n=18)
    m([(p + 2, 80, 8), (14, 54, 22), (36, 28, 21), (50, 2, 16), (58, -22, 13)], 21, .30, ch='F', racine=.85, tw=-.12, pointe=2.2, n=26); m([(p + 1, 80, 8), (4, 54, 22), (20, 28, 20), (30, 0, 14), (34, -14, 12)], 19, .30, ch='F', racine=.85, tw=-.08, pointe=2.4, n=26); m([(p, 80, 8), (-8, 54, 21), (3, 27, 19), (9, 2, 12), (11, -13, 11)], 15, .32, ch='F', racine=.85, pointe=2.4, n=26)
    m([(p - 3, 80, 8), (-34, 52, 19), (-40, 26, 17), (-36, 1, 12), (-32, -11, 11)], 15, .32, ch='F', racine=.85, tw=.08, pointe=2.2, n=26); m([(p - 5, 80, 7), (-48, 48, 17), (-56, 20, 15), (-58, -8, 13), (-60, -26, 12)], 17, .30, ch='F', racine=.85, tw=.12, pointe=2.2, n=26)
    m([(p - 1, 80, 8), (-20, 54, 22), (-17, 28, 20), (-11, 6, 13), (-7, -6, 11)], 14, .32, ch='F', racine=.85, pointe=2.4, n=26)
    for a0, a1, a2 in ((30, 60, 74), (-60, -66, -78), (70, 100, 108), (-90, -104, -112)): m([(p + a0 * .15, 86, 9), (a1, 62, 20), (a2, 30, 17), (a2, -4, 12)], 25, .26, ch=None, large=.5, pointe=3)
    for a, s_ in ((44, 1), (-50, -1), (20, 1)): m([(p + a * .2, 82, 12), (a * .9, 50, 26), (a * 1.1, 20, 23), (a * 1.18, -12, 17)], 5, .4, ch='F', pointe=2.4, n=24)
    for a in (140, 180, 220): m([(p, 87, 8), (a, 66, 20), (a, 34, 17), (a, 2, 12)], 30, .24, ch=None, large=.5, pointe=3)
    return h
CHAINES = {  # nœuds au repos : l'os suit la tête puis se balance ; (raideur, amorti, gravité)
 'malo': dict(front=([(0, 1.585, .055), (.01, 1.49, .118)], .92), haut=([(0, 1.585, -.03), (.0, 1.655, -.07)], .90), dos=([(0, 1.53, -.10), (.0, 1.42, -.155)], .90), coteG=([(.09, 1.52, 0), (.108, 1.43, .01)], .92), coteD=([(-.09, 1.52, 0), (-.108, 1.43, .01)], .92)),
 'ysee': dict(F=([(-.01, 1.585, .055), (.01, 1.47, .112)], .94), G=([(.102, 1.415, .030), (.106, 1.32, .040), (.103, 1.23, .050), (.092, 1.13, .066)], .5), R=([(-.102, 1.415, .030), (-.106, 1.32, .040), (-.103, 1.23, .050), (-.092, 1.13, .066)], .5), DG=([(.066, 1.415, -.112), (.068, 1.32, -.120), (.066, 1.22, -.128), (.060, 1.10, -.134)], .5), DC=([(0, 1.415, -.136), (0, 1.32, -.140), (0, 1.22, -.144), (0, 1.08, -.146)], .5), DD=([(-.066, 1.415, -.112), (-.068, 1.32, -.120), (-.066, 1.22, -.128), (-.060, 1.10, -.134)], .5))}
if __name__ == '__main__':
    out = sys.argv[1]
    for w in sys.argv[2:]:
        bpy = reset(); v, t, n = mesh(tete(w), (-.115, 1.32, -.15), (.115, 1.61, .12), .004, 6000); a = obj('t', v, t, (.86, .62, .50)); a.data.normals_split_custom_set_from_vertices(B(n).tolist()); H = globals()[w]().build(); print(w, 'mèches', len(np.unique(H['r'])), 'tris', len(H['i']))
        for k, c in ((0, (.42, .20, .09) if w == 'malo' else (.80, .83, .90)), (1, (.9, .72, .42)), (2, (.25, .11, .05) if w == 'malo' else (.55, .58, .70))): i = H['i'][H['mat'][H['i'][:, 0]] == k]; len(i) and obj('h%d' % k, *clean(H['v'], i)[:2], c)
        z = 1.47 if w == 'malo' else 1.38; ds = 1.15 if w == 'malo' else 1.6; argile(f'{out}_{w}.png', [(0, 0), (35, 5), (90, 5), (145, 12), (215, 12), (-40, 5)], (330, 440), 10, (0, z, 0), ds)
