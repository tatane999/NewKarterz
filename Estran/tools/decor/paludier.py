"""Pièces détaillées des marais : chaumières, salorge, moulin, chapelle, mulons, cabanes, outils, trappes, vanne de la Compagnie. Le lieu les pose dans lieu_marais.py, le stade du Mulon les reprend."""
from jeu import *; from jeu import V as V; import geo as G_
ENS3, SEL = 22, 23; G_.ECH.update({ENS3: 1., SEL: 2.6}); GOU = '#8a7f8c'; CHM = '#fff8ea'; PAILLE = '#ffe9bd'
def couronne(a, b, y, n=36, e=4.5, z=0.):
    t = (np.arange(n) + .5) / n * 2 * np.pi; c, s = np.cos(t), np.sin(t); k = (np.abs(c) ** e + np.abs(s) ** e) ** (-1 / e); return np.stack([c * k * a, np.full(n, y) if np.isscalar(y) else y, z + s * k * b], 1)
class Marais(Jeu):
    def loft(s, R, lay, tint=BL, dehors=True, uk=1., vent=0.):
        """empile des couronnes de points (m, n, 3), normales douces, texture en mètres : u le long du bord, v le long de la pente"""
        R = np.array(R, float); m, n = R.shape[:2]; f = np.zeros((m, n, 3)); q = np.arange(m * n).reshape(m, n); q2 = np.roll(q, -1, 1); a, b, c, d = q[:-1].ravel(), q2[:-1].ravel(), q2[1:].ravel(), q[1:].ravel(); T = np.r_[np.c_[a, c, b], np.c_[a, d, c]]; P = R.reshape(-1, 3); fn = np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]]); N = np.zeros_like(P); [np.add.at(N, T[:, k], fn) for k in range(3)]; ce = P.mean(0); sens = 1 if (N * (P - ce)).sum() > 0 else -1; N *= sens; T = T if sens > 0 else T[:, ::-1]; N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-9)
        i = np.r_[np.arange(n), 0]; P2_ = R[:, i].reshape(-1, 3); N2 = N.reshape(m, n, 3)[:, i].reshape(-1, 3); j = np.argmax(np.linalg.norm(np.roll(R, -1, 1) - R, axis=2).sum(1)); per = np.r_[0, np.cumsum(np.linalg.norm(np.roll(R[j], -1, 0) - R[j], axis=1))] * uk; v = np.r_[0, np.cumsum(np.linalg.norm(np.diff(R, axis=0), axis=2).mean(1))]; uv = np.stack([np.tile(per, m), np.repeat(v, n + 1)], 1); q = np.arange(m * (n + 1)).reshape(m, n + 1); a, b, c, d = q[:-1, :-1].ravel(), q[:-1, 1:].ravel(), q[1:, 1:].ravel(), q[1:, :-1].ravel(); T = np.r_[np.c_[a, c, b], np.c_[a, d, c]]; T = T if sens > 0 else T[:, ::-1]; ti = hx(tint) if isinstance(tint, str) or (np.ndim(tint) == 1 and not isinstance(tint[0], str)) else np.repeat(np.array([hx(q_) for q_ in tint]), n + 1, 0); s.add(P2_, T, uv, lay, ti, n=N2, vent=vent)
    def fleurs(s, x, y, z, k, n, ex=.5, ez=.2, t=(.16, .26)):
        for _ in range(n): q = s.r.uniform(*t); s.touffe((x + s.r.normal() * ex, y + q * (.72 if k in (6, 8, 9, 10, 11, 12, 14) else .3), z + s.r.normal() * ez), q, (s.r.normal() * .2, 1, .5), k, .8)
    # ---------- toit de chaume : lèvre épaisse, pente gonflée, faîtage de terre planté d'iris, ligatures de noisetier
    def chaume(s, w, d, h, rh=2.9, iris=True, loin=False):
        F = d / 2; r = s.r; n = 20 if loin else 52; m = 6 if loin else 15; ph = r.rand(4) * 6.28; bo = lambda P, k: P + np.stack([0 * P[:, 0], k * (.05 * np.sin(P[:, 0] * 1.3 + ph[0]) + .035 * np.sin(P[:, 2] * 1.7 + P[:, 0] * 2.9 + ph[1])), 0 * P[:, 0]], 1); pente = lambda t: (w / 2 + .72 - t * 1.62, (F + .80) * (1 - t ** 1.10) + .17 * t, h + .40 + rh * np.sin(t * P2 * .96) / np.sin(P2 * .96)); s.pente = pente; g = r.uniform(.94, 1.04)
        L = [bo(couronne(w / 2 + a, F + b, h + y, n), .4) for a, b, y in ((-.24, -.24, -.03), (.46, .48, .04), (.66, .70, .07))]; s.loft(L, CHAUME, ['#6f6250', '#a08d72', '#c9b48c']); L = [bo(couronne(w / 2 + a, F + b, h + y, n), .4) for a, b, y in ((.66, .70, .07), (.76, .84, .17), (.74, .82, .32), (.72, .80, .40))]; s.loft(L, CHAUME, ['#d8c096', '#f4dcae', '#fff0cc', '#fff4dc'])
        T = np.linspace(0, 1, m) ** .92; s.loft([bo(couronne(*pente(t), n), .4 + .9 * np.sin(np.pi * t)) for t in T], CHAUME, [np.array([1.02, 1.0, .97]) * g * (1 - .10 * np.sin(t * 9 + ph[2]) ** 2 * (t > .1)) for t in T])
        yf = h + .40 + rh; e = w / 2 - .95
        if loin: s.tube([(-e, yf, 0), (e, yf, 0)], .20, CHAUME, '#a89a70', 5); return yf
        # couvre-faîtage festonné et baguettes croisées
        for sg in (-1, 1):
            u = np.linspace(-e + .15, e - .15, 2 * int(w * 1.6) + 1); bas = .80 + .035 * (np.arange(len(u)) % 2); P = []
            for t_ in (0, .5, 1.): tt = bas + (1. - bas) * t_; _, b, y = pente(tt); P.append(np.stack([u, y + .055 + .02 * np.sin(u * 2 + ph[3]), sg * (b + .045)], 1))
            v = np.concatenate(P); k = len(u); q = np.arange(3 * k).reshape(3, k); a, b_, c, d_ = q[:-1, :-1].ravel(), q[:-1, 1:].ravel(), q[1:, 1:].ravel(), q[1:, :-1].ravel(); t = np.r_[np.c_[a, b_, c], np.c_[a, c, d_]]; t = t if sg > 0 else t[:, ::-1]; s.add(v, t, np.stack([v[:, 0], v[:, 1] * 1.3], 1), CHAUME, '#fff2cf', doux=True)
            f = lambda x, t_: (x, pente(t_)[2] + .085, sg * (pente(t_)[1] + .075)); [s.tube([f(-e + .25, t_), f(0, t_ + .003), f(e - .25, t_)], .018, BOIS, '#c99a66', 4) for t_ in (.835, .925)]; nx = int(w * 1.5); [s.tube([f(-e + .25 + (2 * e - .5) * i / nx, .835 if (i + z_) % 2 else .925), f(-e + .25 + (2 * e - .5) * (i + 1) / nx, .925 if (i + z_) % 2 else .835)], .012, BOIS, '#d8ac74', 3) for i in range(nx) for z_ in (0, 1)]
        s.tube([(-e, yf - .02, 0), (-e * .5, yf + .10, .02), (0, yf + .12, -.02), (e * .5, yf + .10, .02), (e, yf - .02, 0)], [.13, .19, .20, .19, .13], VASE, '#b9a27c', 7)
        if iris: [s.touffe((-e + .2 + (2 * e - .4) * (i + .5) / int(w * 3.0), yf + .30 + r.uniform(-.04, .06), r.normal() * .05), r.uniform(.26, .36), (0, 1, .3), 12 if i % 5 else 6, .9) for i in range(int(w * 3.0))]
        return yf
    # œil de chaume au-dessus d'une lucarne
    def oeil(s, u, h, F, g_=1.):
        L = [couronne(a, c, y, 22, 3.2) + [u, 0, b] for a, y, b, c in ((.60, h + 1.62, F - .62, .78), (.86, h + 1.50, F - .60, 1.02), (.94, h + 1.56, F - .60, 1.10), (.92, h + 1.72, F - .62, 1.08))]; s.loft(L, CHAUME, ['#7f705a', '#c9b48c', '#f4dcae', '#fff4dc']); L = [couronne(.92 * np.cos(t * P2 * .95), 1.08 * (1 - t * .55), h + 1.72 + .56 * np.sin(t * P2), 22, 3.2) + [u, 0, F - .62 - t * .35] for t in np.linspace(0, 1, 6)]; s.loft(L, CHAUME, np.ones(3) * g_)
    def pignonne(s, w, d, h, trous, lay=CREPI, t=BL, av=.22):
        """quatre murs autour de l'origine ; trous : {face: [(x, y, l, h)]} avec face 0 devant 1 droite 2 derrière 3 gauche"""
        for k, (p, a, l) in enumerate((((-w / 2, 0, d / 2), 0, w), ((w / 2, 0, d / 2), P2, d), ((w / 2, 0, -d / 2), np.pi, w), ((-w / 2, 0, -d / 2), -P2, d))):
            with s.a(p, ry(a)): s.mur(l, h, trous.get(k, []), lay, t, av)
    def chaumiere(s, x, y, z, yaw, w=8., d=5.4, shut='#2f6fa8', dorm=1, seed=1, dos=0, loin=False, fl=4, rose=3, puits=0):
        r = s.r; h = 2.42; F = d / 2; yf = 0
        with s.a((x, y, z), ry(yaw)):
            if loin:
                s.pignonne(w, d, h, {}, t='#fff8ec'); s.chaume(w, d, h, loin=True); s.boite((-w * .34, h + 2.6, 0), (.8, 2.6, .8), CREPI, BL, b=0, faces='xXYzZ')
                for u in (-.28, .02, .30): dr = u == .02; a, b, y0 = (.95, 2.0, 0) if dr else (.8, 1.0, 1.); s.quad((u * w - a / 2, y0, F + .02), (u * w + a / 2, y0, F + .02), (u * w + a / 2, y0 + b, F + .02), (u * w - a / 2, y0 + b, F + .02), PEINT if dr else VERRE, shut if dr else BL, uv=None if dr else (1, 0, 2, 1))
                return
            m = max(3, int(round(w / 2.35))); sp = w / m; dr = seed % m; a, b, y0 = .86, 1.06, 1.02; bays = [i for i in range(m) if i != dr]; tr = [(sp * (i + .5) - a / 2, y0, a, b) for i in bays]; xd = sp * (dr + .5) - .5; T = {0: tr + [(xd, 0, 1.0, 2.14)], 1: [(d / 2 - .3, 1.2, .6, .72)]}; ar = [(sp * (i + .5) - a / 2, y0, a, b) for i in range(m) if (i + seed) % 2 == 0] if dos else [(w * .6, 1.2, .6, .72)]; T[2] = ar; s.pignonne(w, d, h, T)
            with s.a((-w / 2, 0, F)): [s.fenetre(*q, shut, fl if r.rand() < .8 else None) for q in tr]; s.porte(xd, 1.0, 2.14, shut, False, True)
            with s.a((w / 2, 0, F), ry(P2)): s.fenetre(*T[1][0], None, None)
            with s.a((w / 2, 0, -F), ry(np.pi)): [s.fenetre(*q, shut if dos else None, fl if dos else None) for q in ar]
            for sx in (-1, 1): # pierres d'angle, à demi couvertes par la chaux
                for sz in (-1, 1): [s.boite((sx * (w / 2 - l / 2 + .03), .2 + i * .36, sz * (F - q / 2 + .03)), (l, .34, q), GRANIT, np.ones(3) * r.uniform(.96, 1.12), b=.02, faces='xXzZY') for i in range(6) for l, q in (((.46, .26) if i % 2 else (.26, .46)),) if r.rand() < .72]
            for u0, u1 in ((-w / 2, -w / 2 + xd - .3), (-w / 2 + xd + 1.3, w / 2)): u1 - u0 > .1 and s.boite(((u0 + u1) / 2, .17, F), (u1 - u0, .36, .14), GRANIT, '#fff3e2', b=.02, faces='xXYZ')
            s.boite((0, .17, -F), (w, .36, .14), GRANIT, '#fff3e2', b=0, faces='Yz'); [s.boite((q * w / 2, .17, 0), (.14, .36, d), GRANIT, '#fff3e2', b=0, faces='xXY') for q in (-1, 1)]; yf = s.chaume(w, d, h)
            for i in range(dorm): u = ([-.24, .25] if dorm == 2 else [.10])[i] * w; h += .70; s.boite((u, h + .85, F - .68), (1.22, 1.55, 1.64), CREPI, BL, b=.02, faces='xXZ'); [s.boite((u, h + yy, F + .21), (1.22, hh, .16), CREPI, BL, b=.012) for yy, hh in ((.32, .46), (1.48, .36))]; [s.boite((u + q * .46, h + .85, F + .21), (.30, 1.5, .16), CREPI, BL, b=.012) for q in (-1, 1)]; [s.boite((u + q * .60, h + .82, F + .25), (.12, 1.3, .16), GRANIT, BL, b=.015) for q in (-1, 1)]; s.oeil(u, h, F); _lucarne(s, u, h, F, shut, fl); h -= .70
            s.boite((-w * .34, yf - .55, 0), (.78, 2.4, .74), CREPI, BL, b=.03, faces='xXzZ'); s.boite((-w * .34, yf + .70, 0), (.96, .16, .92), GRANIT, BL, b=.03); [s.tour([(.10, 0), (.12, .05), (.10, .12), (.09, .34), (.115, .38), (.08, .40)], UNI, '#d9744a', 10, (-w * .34 + q * .2, yf + .78, 0)) for q in (-1, 1)]
            # au pied : rosier grimpant, roses trémières, banc, sabots, bois de chauffe
            xd0 = -w / 2 + xd + .5
            for i in range(26): q = r.rand(); e = -1 if i % 2 else 1; p = (xd0 + e * (.78 + .10 * np.sin(q * 9)), .1 + q * 2.35, F + .12) if q < .86 else (xd0 + r.uniform(-.8, .8), 2.42 + r.uniform(0, .16), F + .16); s.touffe(p, r.uniform(.17, .27), (r.normal() * .3, .3, 1), rose if i % 3 == 0 else 7, .5)
            q = xd0 + (1.75 if xd0 < 0 else -1.75); s.banc_bois(q, 0, F + .42, 0); [s.boite((xd0 + .72 + k * .13, .06, F + .52), (.09, .10, .25), BOIS, '#e8c08a', ry(.1 * k), b=.03) for k in range(2)]; s.lanterne(xd0 + .78, 2.05, F + .10)
            if seed % 2: s.buches(w / 2 + .32, 0, -.2, 1.5, P2)
            else: s.outils(w / 2 + .10, 0, .6, P2)
    def banc_bois(s, x, y, z, yaw, l=1.5):
        with s.a((x, y, z), ry(yaw)): s.boite((0, .44, 0), (l, .07, .34), BOIS, '#ffe0b0', b=.015, vert=0); [s.boite((q * l * .38, .21, 0), (.09, .42, .30), BOIS, '#d8b184', b=.012, vert=1) for q in (-1, 1)]
    def lanterne(s, x, y, z, k=.55): s.tube([(x, y + .24, z - .10), (x, y + .30, z + .04), (x, y + .20, z + .08)], .014, METAL, NO, 4); s.tour([(.05, 0), (.075, .02), (.07, .17), (.04, .19)], LAMPE, BL, 6, (x, y, z + .08), lisse=False); s.tour([(.10, .17), (.02, .25), (0, .26)], METAL, NO, 6, (x, y, z + .08), lisse=False); s.lueur(x, y + .05, z + .26, k)
    def buches(s, x, y, z, l, yaw):
        with s.a((x, y, z), ry(yaw)):
            for j in range(4):
                for i in range(int(l / .17) - j % 2): s.tour([(.0, -.17), (.078, -.17), (.078, .17), (0, .17)], BOIS, np.ones(3) * s.r.uniform(.85, 1.2), 7, lisse=False) if False else s.tube([(-l / 2 + .09 + i * .17 + (j % 2) * .085, .08 + j * .145, -.18), (-l / 2 + .09 + i * .17 + (j % 2) * .085, .08 + j * .145, .20)], .078, BOIS, np.array([1.1, .95, .8]) * s.r.uniform(.85, 1.15), 6), s.quad(*[(-l / 2 + .09 + i * .17 + (j % 2) * .085 + a * .055, .08 + j * .145 + b * .055, .203) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))], BOIS, '#fff0d0')
    # ---------- outils du paludier : le las et sa planche, la lousse, le panier
    def las(s, x, y, z, yaw, mur=True, L=3.6):
        with s.a((x, y, z), ry(yaw) @ rx(-.15 if mur else 0)):
            if mur: s.tube([(0, 0, 0), (.01, L * .5, .02), (0, L, 0)], .026, BOIS, '#ffe2b0', 5); s.boite((0, L - .06, .05), (1.1, .17, .035), BOIS, '#ffe9c4', b=.01, vert=0); s.tube([(-.3, L - .06, .05), (0, L - .5, .01), (.3, L - .06, .05)], .012, BOIS, '#d8b184', 3)
            else: s.tube([(0, .06, -L * .6), (0, .10, L * .6)], .026, BOIS, '#ffe2b0', 5); s.boite((0, .09, L * .6), (1.1, .17, .035), BOIS, '#ffe9c4', b=.01, vert=0)
    def panier(s, x, y, z, k=1., sel=True):
        with s.a((x, y, z), np.eye(3) * k):
            s.tour([(.0, .0), (.20, .0), (.25, .10), (.28, .24), (.29, .26), (.26, .26), (.24, .20)], CORDE, '#e8c48a', 14); s.tube([(-.27, .24, 0), (-.20, .46, 0), (0, .54, 0), (.20, .46, 0), (.27, .24, 0)], .016, CORDE, '#d8b07a', 5); sel and s.tour([(.25, .20), (.15, .30), (0, .35)], SEL, '#ffffff', 12)
    def outils(s, x, y, z, yaw):
        with s.a((x, y, z), ry(yaw)): s.las(0, 0, 0, 0, L=3.2); s.las(.42, 0, .02, .12, L=2.8); s.tube([(.8, 0, .28), (.82, 1.7, .04)], .024, BOIS, '#ffe2b0', 5); s.quad((.66, 0, .33), (.94, 0, .33), (.92, .34, .27), (.68, .34, .27), METAL, '#8f9fb0'); s.panier(-.6, 0, .35, 1.1)
    # ---------- le sel : tas à la peau grenue, coulures, toile des grands mulons
    def mulon(s, x, y, z, k, bache=0, n=30):
        r = s.r; ph = r.rand(6) * 6.28; A = np.arange(n) / n * 2 * np.pi
        def cour(R, h, e=.05): return np.stack([x + np.sin(A) * R * k * (1 + e * np.sin(A * 3 + ph[0]) + e * .6 * np.sin(A * 7 + h * 9 + ph[1])), np.full(n, y + h * k) + .012 * k * np.sin(A * 9 + ph[2] + h * 20), z + np.cos(A) * R * k * (1 + e * np.sin(A * 3 + ph[0]) + e * .6 * np.sin(A * 7 + h * 9 + ph[1]))], 1)
        s.loft([cour(a, h) for a, h in ((1.12, -.03), (1.04, .035), (.95, .13), (.80, .31), (.62, .51), (.43, .71), (.25, .87), (.10, .965), (.015, .985))], SEL, ['#d9d2c8', '#f2eee8', BL, '#ffffff', '#ffffff', '#ffffff', '#ffffff', '#ffffff', '#ffffff'])
        for _ in range(int(9 * k)): a = r.rand() * 6.28; q = r.uniform(1.08, 1.32) * k; e = r.uniform(.04, .10) * min(k, 1.6); s.rocher((x + np.sin(a) * q, y + e * .3, z + np.cos(a) * q), e, (1, .7, 1), 1, SEL, '#ffffff')
        if bache: # toile écrue, cordes, galets
            s.loft([cour(a, h + .035, .055) for a, h in ((.885, .20), (.87, .235), (.80, .32), (.62, .52), (.43, .72), (.25, .88), (.10, .975), (.015, .995))], TISSU, ['#8fb0bd', '#b9d2da', '#d5e6ea', '#dcebee', '#dcebee', '#dcebee', '#e6f2f4', '#e6f2f4']); [s.tube([(x + np.sin(a) * R * k, y + (h + .055) * k, z + np.cos(a) * R * k) for R, h in ((1.02, .06), (.88, .23), (.62, .52), (.25, .885), (.02, .99))], .014, CORDE, '#fff0cc', 4) for a in np.arange(8) * .785 + ph[3]]; [s.rocher((x + np.sin(a) * 1.0 * k, y + .16 * k, z + np.cos(a) * 1.0 * k), .10 * k, (1.1, .8, 1), 1) for a in np.arange(10) * .628 + ph[4]]
    def cabane(s, x, y, z, yaw, c='#4b8fb4', chaume=False):
        with s.a((x, y, z), ry(yaw)):
            W, H, d = 2.7, 2.05, 2.3; g_ = '#d9cfc8'; n = 11; [s.boite((sx * (W / 2 - .12), -.2, sz * (d / 2 - .12)), (.18, .5, .18), BOIS, '#a89a90', b=.01) for sx in (-1, 1) for sz in (-1, 1)]
            for a, w_, z_ in ((0, W, d / 2), (np.pi, W, d / 2), (P2, d, W / 2), (-P2, d, W / 2)):
                pig = a in (0, np.pi)
                with s.a((0, 0, 0), ry(a)): m = int(round(w_ / .25)); [s.boite((-w_ / 2 + (k + .5) * w_ / m, (H + q) / 2 + .02, z_ - .02 + .012 * (k % 2)), (w_ / m - .012, H + q, .05), BOIS, hx(g_) * s.r.uniform(.84, 1.12), b=.006, vert=1, faces='xXyYZ') for k in range(m) for q in ((.84 * (1 - abs((k + .5) * 2 / m - 1)) if pig else -.03),)]
            for q in (-1, 1): v = [(q * (W / 2 + .26), H - .20, d / 2 + .28), (q * (W / 2 + .26), H - .20, -d / 2 - .28), (0, H + .98, -d / 2 - .28), (0, H + .98, d / 2 + .28)]; w2 = [V(*x_) + V(0, .07, 0) for x_ in v]; s.quad(*(w2 if q > 0 else [w2[1], w2[0], w2[3], w2[2]]), ARDOISE, '#e6ecff', nu=3, nv=2); s.quad(*([v[1], v[0], v[3], v[2]] if q > 0 else v), BOIS, '#c9a88a'); [s.tube([(q * (W / 2 + .26), H - .16, e * (d / 2 + .29)), (0, H + 1.02, e * (d / 2 + .29))], .04, PEINT, BL, 5) for e in (-1, 1)]; s.quad(*[(q * (W / 2 + .26), H - .20 + (.07 if k > 1 else 0), e * q * (d / 2 + .28)) for k, e in enumerate((1, -1, -1, 1))], UNI, '#8a93b0')
            s.tube([(0, H + 1.07, d / 2 + .3), (0, H + 1.07, -d / 2 - .3)], .05, METAL, '#b9c4d4', 6); s.boite((.35, .96, d / 2 + .04), (.86, 1.84, .06), PEINT, c, b=.012, vert=1); [s.boite((.35, yy, d / 2 + .08), (.80, .10, .03), PEINT, BL, b=0, vert=0) for yy in (.35, 1.62)]; [s.boite((.35 + q * .47, .98, d / 2 + .04), (.08, 1.92, .10), PEINT, BL, b=.01, vert=1) for q in (-1, 1)]; s.boite((.35, 1.95, d / 2 + .04), (1.04, .09, .12), PEINT, BL, b=.01, vert=0); s.tour([(0, -.02), (.03, 0), (0, .02)], METAL, '#e8b64a', 7, (.64, .95, d / 2 + .10))
            s.quad((-1.08, 1.0, d / 2 + .05), (-.55, 1.0, d / 2 + .05), (-.55, 1.52, d / 2 + .05), (-1.08, 1.52, d / 2 + .05), VERRE, uv=(1, 0, 2, 1)); [s.boite(c_, d_, PEINT, BL, b=.006) for c_, d_ in (((-.815, .97, d / 2 + .07), (.66, .07, .10)), ((-.815, 1.55, d / 2 + .06), (.62, .07, .07)), ((-1.09, 1.26, d / 2 + .06), (.06, .56, .07)), ((-.54, 1.26, d / 2 + .06), (.06, .56, .07)), ((-.815, 1.26, d / 2 + .06), (.035, .52, .04)))]; s.boite((.35, .05, d / 2 + .35), (1.2, .12, .6), BOIS, '#d8c4a8', b=.015, vert=0)
            s.las(-1.66, 0, .3, P2, L=1.72); s.panier(-.8, 0, d / 2 + .42, 1.05); s.bouee(1.2, 1.35, d / 2 + .14, .14, '#ff6a3a'); s.tube([(1.2, 1.5, d / 2 + .10), (1.2, 1.75, d / 2 + .04)], .01, CORDE, BL, 3)
    def brouette(s, x, y, z, yaw, sel=1):
        with s.a((x, y, z), ry(yaw)):
            for c, e, R in (((0, .36, 0), (.62, .05, .86), None), ((-.37, .52, 0), (.045, .32, .92), rz(.24)), ((.37, .52, 0), (.045, .32, .92), rz(-.24)), ((0, .54, .47), (.72, .36, .045), rx(.22)), ((0, .50, -.45), (.70, .26, .045), rx(-.16))): s.boite(c, e, BOIS, '#ffd9a0', R, b=.01)
            for q in (-1, 1): s.tube([(q * .22, .30, .86), (q * .28, .33, .2), (q * .33, .42, -.55), (q * .34, .52, -1.18)], .030, BOIS, '#d8a872', 6); s.tube([(q * .30, .38, -.40), (q * .33, .0, -.52)], .026, BOIS, '#d8a872', 5)
            A = np.linspace(0, 6.2832, 15); s.tube([(0, .25 + np.sin(a) * .22, .84 + np.cos(a) * .22) for a in A], .030, BOIS, '#8a6a52', 5); [s.tube([(0, .25 - np.sin(a) * .2, .84 - np.cos(a) * .2), (0, .25 + np.sin(a) * .2, .84 + np.cos(a) * .2)], .016, BOIS, '#c99a66', 4) for a in (0, 1.05, 2.1)]; s.tube([(-.24, .25, .84), (.24, .25, .84)], .02, METAL, NO, 5)
            sel and s.loft([np.stack([np.cos(np.arange(16) * .3927) * a, np.full(16, h_), np.sin(np.arange(16) * .3927) * b], 1) for a, b, h_ in ((.40, .48, .60), (.30, .36, .74), (.15, .18, .86), (.01, .01, .90))], SEL, '#ffffff')
    def sac(s, x, y, z, a, c='#fff4de', debout=False):
        R = ry(a) @ (np.eye(3) if debout else rx(P2)); L = [(.05, -.35), (.17, -.33), (.20, -.20), (.205, .05), (.19, .22), (.12, .30), (.06, .33), (.055, .37), (.10, .45)]
        with s.a((x, y, z), R): n = 14; A = np.arange(n) / n * 6.2832; s.loft([np.stack([np.cos(A) * q * 1.15 * (1 + .05 * np.sin(A * 5 + h * 12)), np.full(n, h), np.sin(A) * q * .82], 1) for q, h in L], CORDE, hx(c) * s.r.uniform(.94, 1.04), uk=.8); s.tour([(.066, .30), (.074, .33), (.066, .36)], CORDE, '#c2577a', 8)
    def sacs(s, x, y, z, yaw, n):
        P = [(-.52, 0, 0), (.06, .05, 0), (.64, -.04, 0), (-.24, .02, 1), (.36, -.02, 1), (.06, 0, 2), (-.82, .36, 0)]
        with s.a((x, y, z), ry(yaw)): [s.sac(P[i % 7][0], .17 + P[i % 7][2] * .28, P[i % 7][1], s.r.normal() * .16 + (0 if i % 2 else np.pi), ('#fff4de', '#f4e2c4', '#fff4de')[i % 3]) for i in range(n)]
    def ruche(s, x, y, z, c, yaw=0.):
        with s.a((x, y, z), ry(yaw)):
            [s.boite((a, .17, b), (.07, .36, .07), BOIS, '#d8a872', b=.008) for a in (-.3, .3) for b in (-.3, .3)]
            for i in range(3): s.boite((0, .50 + i * .32, 0), (.74, .305, .74), PEINT, hx(c) * (.92 if i % 2 else 1.04), b=.014, vert=0); s.boite((0, .56 + i * .32, .375), (.22, .05, .03), UNI, '#3a3338', b=0)
            s.boite((0, 1.35, 0), (.86, .10, .86), METAL, '#eef2f4', b=.015); s.rocher((.1, 1.45, .05), .13, (1.2, .6, 1), 1); s.boite((0, .37, .46), (.42, .035, .18), BOIS, '#e8c08a', b=.008)
    # ---------- puits, passerelle, observatoire
    def puits(s, x, y, z):
        with s.a((x, y, z)):
            for j in range(4):
                for i in range(13): a = (i + .5 * (j % 2)) * 2 * np.pi / 13; s.boite((np.sin(a) * .92, .11 + j * .215, np.cos(a) * .92), (.44, .205, .28), GRANIT, np.ones(3) * s.r.uniform(.94, 1.12), ry(a), b=.03)
            for i in range(9): a = i * 2 * np.pi / 9; s.boite((np.sin(a) * .93, .94, np.cos(a) * .93), (.67, .14, .42), GRANIT, '#fff3e2', ry(a), b=.035)
            s.tour([(.80, .9), (.78, -.2)], GRANIT, '#8a8494', 20); s.tour([(.78, .35), (0, .35)], VERRE, '#5f7f9a', 20, lisse=False)
            for q in (-1, 1): s.tube([(q * .93, .5, 0), (q * .93, 2.5, 0)], .075, BOIS, '#e0b483', 7); s.tube([(q * .93, 1.9, 0), (q * .55, 2.36, 0)], .045, BOIS, '#e0b483', 5)
            s.tube([(-1.12, 1.95, 0), (1.2, 1.95, 0)], .06, BOIS, '#d8a872', 7); s.tube([(1.2, 1.95, 0), (1.2, 1.68, 0), (1.42, 1.68, 0)], .022, METAL, NO, 5); s.tube([(.02 * np.sin(i * 2.) - .2 + i * .05, 1.95 + .075 * np.sin(i * 2.4), .075 * np.cos(i * 2.4)) for i in range(9)], .017, CORDE, BL, 4); s.tube([(0, 1.95, .07), (0, 1.36, .07)], .013, CORDE, BL, 4); s.tour([(.0, .0), (.12, .0), (.165, .28), (.15, .28), (.11, .04)], BOIS, '#ffd9a0', 12, (0, 1.02, .07)); s.tube([(-.15, 1.28, .07), (0, 1.40, .07), (.15, 1.28, .07)], .010, METAL, NO, 4); [s.tour([(.13 + .03 * k, .06 + .16 * k), (.145 + .03 * k, .10 + .16 * k)], METAL, '#6d7890', 12, (0, 1.02, .07)) for k in (0, 1)]
        with s.a((x, y + 2.22, z)): s.chaume_simple(2.5, 1.9, .9)
        [s.touffe((x + np.sin(a) * 1.2, y + .14, z + np.cos(a) * 1.2), .22, (np.sin(a), 1, np.cos(a)), (0, 4, 14, 0, 2, 6)[i % 6], .5) for i, a in enumerate(np.arange(16) * .39)]
    def chaume_simple(s, w, d, rh, h=0.):
        """petit toit de chaume posé sur l'origine"""
        L = [couronne(w / 2 + a, d / 2 + b, h + y, 26, 5) for a, b, y in ((-.30, -.30, .02), (.08, .08, .0), (.16, .18, .06), (.15, .17, .20))]; s.loft(L, CHAUME, ['#6f6250', '#b8a27a', '#f0d8aa', '#fff2d4']); T = np.linspace(0, 1, 7); s.loft([couronne((w / 2 + .15) * (1 - .30 * t), (d / 2 + .17) * (1 - t) + .07 * t, h + .20 + rh * np.sin(t * P2 * .94) / np.sin(P2 * .94), 26, 5) for t in T], CHAUME, BL); y = h + .20 + rh; s.tube([(-w * .30, y - .02, 0), (0, y + .05, 0), (w * .30, y - .02, 0)], .075, VASE, '#b9a27c', 6); [s.touffe((-w * .27 + w * .54 * i / 6, y + .20, 0), .19, (0, 1, .3), 12 if i % 2 else 6, .8) for i in range(7)]
    def passerelle(s, x, zc, L, H):
        N = 22; P = lambda u: (-(L / 2) + L * u, H * (1 - u) + np.sin(u * np.pi) * .42)
        for i in range(N): (z, y), (z2, y2) = P(i / N), P((i + 1) / N); s.boite((x + s.r.normal() * .02, (y + y2) / 2 - .035, zc + (z + z2) / 2), (2.5, .07, L / N - .03), BOIS, np.array([1.1, 1.04, .96]) * s.r.uniform(.90, 1.12), rx(np.arctan2(y - y2, z2 - z)), b=.012, vert=0)
        for q in (-1, 1):
            s.tube([(x + q * 1.05, P(u)[1] - .16, zc + P(u)[0]) for u in np.linspace(0, 1, 9)], .085, BOIS, '#c99a72', 6)
            for u in (0, .25, .5, .75, 1.): z, y = P(u); s.tube([(x + q * 1.22, y - 2.6 if 0 < u < 1 else y - .5, zc + z), (x + q * 1.22, y + 1.02, zc + z)], .062, BOIS, '#d8b08c', 7); s.tour([(.075, 0), (.05, .06), (0, .08)], PEINT, BL, 7, (x + q * 1.22, y + 1.02, zc + z))
            for h_, k in ((.94, .036), (.52, .024)): s.tube([(x + q * 1.22, P(u)[1] + h_, zc + P(u)[0]) for u in np.linspace(0, 1, 11)], k, PEINT, BL, 6)
    def observatoire(s, x, y, z, yaw):
        with s.a((x, y, z), ry(yaw)):
            for a in (-1.7, 1.7):
                for b in (-1.7, 1.7): s.tube([(a * 1.12, -.4, b * 1.12), (a, 4.5, b)], .10, BOIS, '#d8b08c', 7)
            for q in (-1, 1): s.tube([(q * 1.88, .3, -1.88), (q * 1.8, 2.0, 1.78)], .045, BOIS, '#c99a72', 5); s.tube([(-1.88, .3 if q > 0 else 2., q * 1.86), (1.8, 2.0 if q > 0 else .3, q * 1.8)], .045, BOIS, '#c99a72', 5)
            [s.boite((-1.8 + i * .30, 2.17, 0), (.28, .07, 3.9), BOIS, np.ones(3) * s.r.uniform(.95, 1.15), b=.01, vert=2) for i in range(13)]
            for a, y0, h in ((0, 2.22, .95), (0, 3.72, .62), (np.pi, 2.22, 2.1), (P2, 2.22, .95), (P2, 3.72, .62), (-P2, 2.22, .95), (-P2, 3.72, .62)):
                with s.a((0, 0, 0), ry(a)): [s.boite((-1.75 + i * .292, y0 + h / 2, 1.80), (.27, h, .05), BOIS, hx('#d9cfc4') * s.r.uniform(.86, 1.12), b=.006, vert=1) for i in range(13)]
            with s.a((0, 4.34, 0)): s.chaume_simple(4.1, 4.1, 1.5)
            for q in (-1, 1): s.tube([(2.0, 2.15, -.6 + q * .5), (3.9, -.1, -.6 + q * .5)], .05, BOIS, '#c99a72', 6); s.tube([(2.0, 3.1, -.6 + q * .5), (3.9, .85, -.6 + q * .5), (3.9, -.1, -.6 + q * .5)], .032, BOIS, '#d8b08c', 5)
            [s.boite((2.1 + i * .215, 2.0 - i * .252, -.6), (.26, .05, 1.0), BOIS, '#ffe6c0', b=.01, vert=2) for i in range(9)]; s.enseigne(0, 1.05, 1.98, 0, 2.2, 8, ENS3, '#4a2f10', .05)
    # ---------- salorge : planches goudronnées, montagne de sel, palan
    def salorge(s, x, y, z, yaw):
        w, d, h = 15., 9., 4.4; r = s.r
        with s.a((x, y, z), ry(yaw)):
            s.boite((0, .32, 0), (w + .3, .76, d + .3), GRANIT, BL, b=.05); P = [(5.45, 0, 4.4, 3.8), (1.5, 1.85, 1.0, 1.05), (12.5, 1.85, 1.0, 1.05)]
            with s.a((-w / 2, 0, d / 2)):
                s.mur(w, h, P, BOIS, GOU, .18); n = 40 # couvre-joints
                for i in range(n + 1): u = i * w / n; [s.boite((u, (a + b) / 2, .02), (.055, b - a, .05), BOIS, hx(GOU) * r.uniform(.72, .95), b=0, vert=1, faces='xXZ') for a, b in ([(.7, h)] if not (5.3 < u < 10. or 1.35 < u < 2.65 or 12.35 < u < 13.65) else [(3.85, h)] if 5.3 < u < 10. else [(.7, 1.8), (3.0, h)])]
                for q in (1.5, 12.5): s.fenetre(q, 1.85, 1.0, 1.05, None, None, pierre=False); [s.boite(c, e, PEINT, BL, b=.01) for c, e in (((q + .5, 1.78, .04), (1.3, .12, .14)), ((q + .5, 2.97, .04), (1.24, .14, .10)), ((q - .06, 2.37, .04), (.13, 1.1, .10)), ((q + 1.06, 2.37, .04), (.13, 1.1, .10)))]
                # intérieur : murs sombres, montagne de sel, pelle, lampe
                s.quad((3.4, .72, -5.2), (11.9, .72, -5.2), (11.9, h, -5.2), (3.4, h, -5.2), BOIS, '#6a5a58', nu=4); s.quad((3.4, .72, 0), (3.4, .72, -5.2), (3.4, h, -5.2), (3.4, h, 0), BOIS, '#6a5a58', nu=3); s.quad((11.9, .72, -5.2), (11.9, .72, 0), (11.9, h, 0), (11.9, h, -5.2), BOIS, '#6a5a58', nu=3); s.quad((3.4, .72, 0), (11.9, .72, 0), (11.9, .72, -5.2), (3.4, .72, -5.2), BOIS, '#b9a898', nu=4, nv=3); s.quad((3.4, h, -5.2), (11.9, h, -5.2), (11.9, h, 0), (3.4, h, 0), BOIS, '#5a4c4c', nu=3)
                for q in (4.2, 6.6, 9.0, 11.2): s.boite((q, h - .14, -2.6), (.2, .26, 5.2), BOIS, '#8a7468', b=.01, vert=2)
                s.mulon(8.4, .72, -3.0, 2.25, n=34); s.mulon(5.2, .72, -3.5, 1.35); s.tube([(6.6, .75, -1.0), (6.9, 2.1, -1.35)], .026, BOIS, '#ffe2b0', 5); s.quad((6.46, .72, -.92), (6.74, .72, -.92), (6.76, 1.05, -1.02), (6.48, 1.05, -1.02), METAL, '#9fb0c0'); s.lanterne(7.6, 3.55, -.8, 1.6); s.tube([(7.6, 3.8, -.75), (7.6, h, -.75)], .01, METAL, NO, 3)
                s.boite((7.65, 3.98, .08), (9.4, .12, .12), METAL, '#5a6680', b=.02); s.boite((7.65, .70, .24), (4.5, .14, .7), GRANIT, '#fff3e2', b=.03); s.boite((7.65, .30, .60), (4.0, .30, .8), GRANIT, BL, b=.04)
                for q in (-1, 1): # vantaux
                    cx = 7.65 + q * 3.55; s.boite((cx, 2.28, .16), (2.35, 3.36, .09), PEINT, '#7fa3c4', b=.012, vert=1); [s.boite((cx, yy, .22), (2.25, .17, .05), PEINT, BL, b=.008, vert=0) for yy in (.82, 2.28, 3.76)]; [s.boite((cx, yy, .22), (2.62, .14, .045), PEINT, BL, rz(q * .56), b=.008, vert=0) for yy in (1.55, 3.02)]; [s.tour([(.0, -.05), (.09, -.05), (.09, .05), (0, .05)], METAL, NO, 9, (0, 0, 0)) if False else s.boite((cx + e, 3.98, .17), (.09, .22, .05), METAL, NO, b=.01) for e in (-.9, .9)]
                s.enseigne(7.65, 4.06, .78, 0, 6.4, 5, ENS2, '#22496a', .10); [s.tube([(7.65 + q, 4.2, .1), (7.65 + q, 4.3, .70)], .03, METAL, NO, 5) for q in (-2.6, 2.6)]
            for a, p, l in ((P2, (w / 2, 0, d / 2), d), (np.pi, (w / 2, 0, -d / 2), w), (-P2, (-w / 2, 0, -d / 2), d)):
                with s.a(p, ry(a)): pg = 3.4 if l == d else None; s.mur(l, h, [], BOIS, GOU, .1, pignon=pg, pas=2.); m = int(l / .375); [s.boite((i * l / m, (.7 + h + q) / 2, .02), (.055, h + q - .7, .05), BOIS, hx(GOU) * r.uniform(.72, .95), b=0, vert=1, faces='xXZ') for i in range(1, m) for q in ((3.3 * (1 - abs(i / m * 2 - 1)) if pg else 0),)]
            with s.a((-w / 2, 0, d / 2)): s.toit(w, d, h, 3.4, .55, .60, teinte='#eef2ff')
            with s.a((-w / 2, 0, -d / 2), ry(-P2)): s.sousface(d, h, 3.4, -.02, .6, deb=.5)
            with s.a((w / 2, 0, d / 2), ry(P2)): s.sousface(d, h, 3.4, -.02, .6, deb=.5)
            with s.a((w / 2 + .02, 0, 0), ry(P2)): # porte haute et palan du pignon est
                s.boite((0, 5.35, .05), (1.5, 1.7, .08), PEINT, '#7fa3c4', b=.012, vert=1); [s.boite((0, yy, .11), (1.44, .12, .04), PEINT, BL, b=.006, vert=0) for yy in (4.65, 5.35, 6.05)]; s.boite((0, 6.75, .75), (.20, .24, 1.9), BOIS, '#d8a872', b=.02, vert=2); s.tour([(.0, -.05), (.12, -.05), (.12, .05), (0, .05)], METAL, NO, 10, (0, 6.45, 1.45)); s.tube([(0, 6.4, 1.45), (0, 3.6, 1.45)], .016, CORDE, BL, 4); s.sac(0, 3.1, 1.45, .3, debout=True)
            s.las(-6.9, .1, d / 2 + .5, .05, L=3.9); s.las(-6.3, .1, d / 2 + .5, -.04, L=3.6); s.panier(-5.6, 0, d / 2 + .55, 1.2); s.panier(-5.0, 0, d / 2 + .62, 1.0); s.tonneau(6.6, d / 2 + .6, .9, .33); s.tonneau(7.3, d / 2 + .55, .8, .30); s.buches(4.6, 0, -d / 2 - .35, 2.2, np.pi)
    # ---------- moulin : tour chaulée, bonnet d'ardoise, queue ; les ailes sont un groupe à part
    def moulin(s, x, y, z, az=.55):
        with s.a((x, y, z)):
            s.tour([(3.25, -.3), (3.2, .75), (3.05, .85)], GRANIT, BL, 30); R = lambda h: 2.98 - .088 * h + .12 * np.exp(-h * 1.2); s.tour([(R(h), h) for h in np.linspace(.8, 7.45, 12)], CREPI, BL, 34); s.tour([(2.36, 7.4), (2.58, 7.48), (2.62, 7.62), (2.58, 7.78), (2.3, 7.86)], GRANIT, '#fff3e2', 30)
            for k in range(7): a = k * .9 + .2; h = .9 + (k * 1.7) % 5.6; s.boite((np.sin(a) * (R(h) - .03), h, np.cos(a) * (R(h) - .03)), (.5, .26, .12), GRANIT, np.ones(3) * s.r.uniform(.98, 1.1), ry(a), b=.03)
            for a, h, w, b in ((.5, 3.5, .62, .92), (-.7, 5.4, .56, .8), (1.7, 4.7, .56, .8), (3.0, 3.2, .6, .9), (-2.0, 5.0, .56, .8)):
                with s.a((np.sin(a) * R(h), h, np.cos(a) * R(h)), ry(a) @ rx(-.085)): s.boite((0, b / 2, -.05), (w + .34, b + .34, .22), GRANIT, BL, b=.03); s.quad((-w / 2, 0, .065), (w / 2, 0, .065), (w / 2, b, .065), (-w / 2, b, .065), VERRE, uv=(2, 0, 3, 1)); s.boite((0, b / 2, .075), (.045, b, .03), UNI, BL, b=0); s.boite((0, b * .55, .075), (w, .035, .03), UNI, BL, b=0); s.boite((0, -.08, .10), (w + .3, .10, .16), GRANIT, BL, b=.02)
            with s.a((0, 0, 3.0)): s.boite((0, 1.15, -.05), (1.75, 2.55, .34), GRANIT, BL, b=.05); s.boite((0, 1.08, .10), (1.08, 2.16, .10), PEINT, '#2f6fa8', b=.015, vert=1); [s.boite((0, yy, .16), (1.0, .10, .03), PEINT, '#5a93c4', b=.006, vert=0) for yy in (.4, 1.75)]; s.tour([(0, -.02), (.035, 0), (0, .02)], METAL, '#e8b64a', 7, (.36, 1.05, .20)); s.boite((0, .02, .55), (2.0, .16, 1.0), GRANIT, '#fff3e2', b=.03); s.enseigne(0, 2.62, .16, 0, 2.3, 4, ENS3, '#4a3020', .05); s.lanterne(1.02, 1.95, .02)
            with s.a((0, 0, 0), ry(az)): # bonnet et queue
                s.tour([(2.72, 7.80), (2.60, 7.95), (2.25, 8.75), (1.5, 9.9), (.75, 10.9), (.16, 11.55), (0, 11.62)], ARDOISE, '#e6ecff', 22, lisse=False); s.tour([(2.62, 7.74), (2.74, 7.80), (2.70, 7.86)], METAL, '#8fa0b8', 26); s.tour([(.16, 11.5), (.10, 11.75), (.05, 11.9), (.04, 12.5), (0, 12.52)], METAL, '#e8b64a', 8); s.boite((0, 8.8, 1.9), (1.15, 1.2, 1.4), PEINT, '#c9d6e4', b=.05, vert=2); s.tube([(0, 8.8, 1.2), (0, 8.86, 3.12)], .17, BOIS, '#a87a58', 9); s.tour([(0, -.0), (.34, 0), (.34, .1), (0, .1)], METAL, NO, 10) if False else None
                s.tube([(0, 8.2, -2.4), (0, 5.0, -4.4), (0, .9, -6.6)], .12, BOIS, '#c99a72', 7); s.tube([(-1.6, 8.0, -1.9), (0, 3.0, -5.5)], .07, BOIS, '#c99a72', 5); s.tube([(1.6, 8.0, -1.9), (0, 3.0, -5.5)], .07, BOIS, '#c99a72', 5)
            s.mulon(-3.4, 0, 2.2, .7); [s.sac(3.0 + i * .5, .19, 2.0 - i * .3, .5 + i) for i in range(3)]; [s.touffe((np.sin(a) * 3.35, .10 + s.r.rand() * .1, np.cos(a) * 3.35), s.r.uniform(.22, .34), (np.sin(a), .6, np.cos(a)), (6, 14, 6, 11)[i % 4], .6) for i, a in enumerate(np.linspace(.5, 5.8, 38))]
    def ailes(s):
        for i in range(4):
            with s.a((0, 0, 0), rz(i * P2)):
                s.tube([(0, 0, 0), (0, 3.4, .02), (0, 7.05, 0)], [.11, .08, .05], BOIS, '#e0b88c', 6); [s.boite((.53, 1.25 + k * .46, .02), (1.16, .045, .05), BOIS, '#f0cda0', b=0) for k in range(13)]; [s.boite((u, 4.0, .02), (.05, 5.6, .05), BOIS, '#f0cda0', b=0) for u in (.02, .55, 1.09)]
                n = 8; U, W = np.meshgrid(np.linspace(.08, 1.05, 4), np.linspace(1.3, 6.7, n + 1)); Z = -.03 - .10 * np.sin(np.pi * (U - .08) / .97) * (.7 + .3 * np.sin(W * 2)); v = np.stack([U, W, Z], 2).reshape(-1, 3); q = np.arange(len(v)).reshape(n + 1, 4); a, b, c, d = q[:-1, :-1].ravel(), q[:-1, 1:].ravel(), q[1:, 1:].ravel(), q[1:, :-1].ravel(); t = np.r_[np.c_[a, b, c], np.c_[a, c, d]]; k = ('#fffaf0', '#f4e4d0')[i % 2]; s.add(v, t, v[:, :2], TISSU, k, doux=True); s.add(v - [0, 0, .012], t[:, ::-1], v[:, :2], TISSU, hx(k) * .9, doux=True)
        with s.a((0, 0, 0), rx(P2)): s.tour([(0, -.2), (.34, -.18), (.36, .0), (.26, .16), (0, .22)], BOIS, '#a87a58', 10)
    # ---------- chapelle : murs blancs, pierres d'angle, clocher-mur, rosace
    def chapelle(s, x, y, z):
        w, d, h = 6., 8.6, 3.5; pg = 3.0; F = d / 2
        with s.a((x, y, z)):
            with s.a((-w / 2, 0, F)): s.mur(w, h, [(w / 2 - .72, 0, 1.44, 2.6)], CREPI, BL, .34, pignon=pg)
            with s.a((w / 2, 0, -F), ry(np.pi)): s.mur(w, h, [], CREPI, BL, .1, pignon=pg, pas=2)
            for a, p in ((P2, (w / 2, 0, F)), (-P2, (-w / 2, 0, -F))):
                with s.a(p, ry(a)):
                    T = [(1.7 + i * 2.6, 1.25, .62, 1.5) for i in range(3)]; s.mur(d, h, T, CREPI, BL, .28)
                    for q, y0, a_, b in T: s.quad((q, y0, -.24), (q + a_, y0, -.24), (q + a_, y0 + b, -.24), (q, y0 + b, -.24), VERRE, uv=(3, 0, 4, 1)); [s.boite((q + a_ / 2, y0 + k * .3, -.21), (a_, .03, .04), METAL, NO, b=0) for k in range(1, 5)]; s.boite((q + a_ / 2, y0 + b / 2, -.21), (.04, b, .04), METAL, NO, b=0); s.boite((q + a_ / 2, y0 - .08, .05), (a_ + .4, .16, .22), GRANIT, BL, b=.02); [s.boite((q + a_ / 2 + e * (a_ / 2 + .11), y0 + b / 2, .03), (.22, b, .10), GRANIT, np.ones(3) * s.r.uniform(.98, 1.08), b=.02) for e in (-1, 1)]; [s.boite((q + a_ / 2 + e * .20, y0 + b + .14, .03), (.56, .2, .12), GRANIT, BL, rz(-e * .5), b=.02) for e in (-1, 1)]
                    [s.boite((q, 1.3, .22), (.5, 2.6, .5), GRANIT, BL, b=.04) for q in (.25, 3.3, 5.9, d - .25)]
            with s.a((w / 2, 0, F), ry(P2)): s.toit(d, w, h, pg, .35, .08, teinte='#eef2ff')
            for sx in (-1, 1): [s.boite((sx * (w / 2 - l / 2 + .04), .2 + i * .38, F - .1 + .04), (l, .36, .3), GRANIT, np.ones(3) * s.r.uniform(.96, 1.1), b=.02) for i in range(9) for l in ((.5 if i % 2 else .3),)]
            [s.tube([(q * (w / 2 + .3), h - .25, F + .06), (0, h + pg + .05, F + .06)], .12, GRANIT, '#fff3e2', 6) for q in (-1, 1)]
            # clocher-mur
            with s.a((0, h + pg - 1.05, F - .1)): [s.boite((q * .72, 1.6, 0), (.46, 2.0, .7), GRANIT, BL, b=.04) for q in (-1, 1)]; s.boite((0, .35, 0), (1.94, .7, .74), GRANIT, BL, b=.04); [s.boite((q * .30, 2.72, 0), (.72, .28, .7), GRANIT, BL, rz(-q * .5), b=.03) for q in (-1, 1)]; [s.boite((q * .52, 3.02, 0), (1.3, .20, .84), GRANIT, '#fff3e2', rz(-q * .5), b=.03) for q in (-1, 1)]; s.boite((0, 2.92, 0), (.7, .3, .66), GRANIT, BL, b=.02); s.tube([(0, 3.3, 0), (0, 4.4, 0)], .035, METAL, '#e8b64a', 6); s.tube([(-.28, 4.0, 0), (.28, 4.0, 0)], .03, METAL, '#e8b64a', 6); s.tube([(-.5, 2.35, 0), (.5, 2.35, 0)], .06, BOIS, '#c99a72', 6); s.tour([(.34, 1.45), (.35, 1.5), (.27, 1.62), (.20, 1.95), (.17, 2.12), (.09, 2.2), (0, 2.22)], METAL, '#d8a04a', 18); s.tour([(0, 1.36), (.07, 1.42), (0, 1.5)], METAL, NO, 8)
            # porte voûtée, perron, rosace
            s.boite((0, 1.3, F - .30), (1.44, 2.6, .10), PEINT, '#4b6fc0', b=.02, vert=1); s.boite((0, 1.3, F - .23), (.05, 2.6, .05), PEINT, '#2f4a86', b=.01); [s.boite((q * .36, yy, F - .23), (.62, .08, .03), METAL, '#3a3f52', b=.01) for q in (-1, 1) for yy in (.5, 1.3, 2.1)]
            for k in range(2): e = .13 + k * .20; zz = F + .04 + k * .06; s.tube([(-.72 - e, 0, zz), (-.72 - e, 1.9, zz)] + [(-np.cos(a) * (.72 + e), 1.9 + np.sin(a) * (.82 + e), zz) for a in np.linspace(.2, np.pi - .2, 9)] + [(.72 + e, 1.9, zz), (.72 + e, 0, zz)], .11, GRANIT, '#fff3e2', 7)
            with s.a((0, 3.75, F + .02), rx(P2)): s.tour([(.66, -.02), (.66, .10), (.50, .13), (.48, .05)], GRANIT, BL, 26); s.tour([(.50, .04), (0, .04)], LAMPE, '#ffd98a', 24, lisse=False); [s.boite((0, .07, 0), (.96, .04, .05), METAL, NO, ry(a), b=0) for a in np.arange(4) * np.pi / 4]
            [s.boite((0, .05 + .11 * i, F + .85 - i * .3), (2.8 - i * .4, .13, 1.2), GRANIT, BL, b=.025) for i in range(2)]
            for i in range(30): sx = (-1, 1)[i % 2]; s.touffe((sx * (w / 2 + .45 + s.r.rand() * .3), .16, s.r.uniform(-F, F)), s.r.uniform(.2, .34), (sx, .8, .2), (6, 14, 6)[i % 3], .7)
    def calvaire(s, x, y, z):
        with s.a((x, y, z)): [s.boite((0, .12 + .24 * i, 0), (1.9 - .5 * i, .26, 1.9 - .5 * i), GRANIT, np.ones(3) * s.r.uniform(.98, 1.08), b=.04) for i in range(3)]; s.tour([(.17, .7), (.13, 1.1), (.12, 2.8)], GRANIT, BL, 8, lisse=False); s.boite((0, 2.95, 0), (.86, .20, .20), GRANIT, BL, b=.04); s.boite((0, 3.12, 0), (.20, .62, .20), GRANIT, BL, b=.04); [s.touffe((np.sin(a) * .95, .16, np.cos(a) * .95), .24, (np.sin(a), 1, np.cos(a)), (3, 0, 14)[i % 3], .5) for i, a in enumerate(np.arange(12) * .524)]
    # ---------- trappe : cadre et pelle ; vanne douze de la Compagnie
    def cadre(s, x, z, yaw):
        with s.a((x, 0, z), ry(yaw)):
            for q in (-1, 1): s.boite((q * .63, .34, 0), (.15, 1.72, .20), BOIS, '#c9a27a', b=.018, vert=1); s.boite((q * .52, .1, 0), (.07, 1.2, .26), BOIS, '#a8846a', b=.01, vert=1); [s.boite((q * (.92 + .42 * i), -.16, s.r.normal() * .03), (.44, .52, .46), GRANIT, np.ones(3) * s.r.uniform(.94, 1.1), b=.04) for i in range(2)]
            s.boite((0, 1.22, 0), (1.66, .14, .24), BOIS, '#e8c08a', b=.02, vert=0); s.boite((0, -.40, 0), (1.2, .22, .22), BOIS, '#8a6a58', b=.015, vert=0); [s.touffe((q * 1.35, .22, s.r.normal() * .2), .2, (q, 1, 0), (11, 9)[k], .6) for k, q in enumerate((-1, 1))]
    def pelle(s): [s.boite((-.44 + i * .222, .31, 0), (.212, .62, .055), BOIS, hx('#e88a5c') * s.r.uniform(.92, 1.08), b=.008, vert=1) for i in range(5)]; [s.boite((0, yy, .045), (1.08, .085, .035), BOIS, '#b86a48', b=.006, vert=0) for yy in (.12, .50)]; s.boite((0, 1.06, 0), (.11, 1.0, .075), BOIS, '#ffe9c4', b=.012, vert=1); s.boite((0, 1.55, 0), (.52, .085, .10), BOIS, '#ffe9c4', b=.02, vert=0); [s.tour([(0, 0), (.022, .004), (0, .012)], METAL, NO, 6) if False else s.boite((q * .2, .5, .066), (.03, .03, .012), METAL, NO, b=0) for q in (-1, 1)]
    def vanne(s, x, z):
        O = '#ff6a3a'
        with s.a((x, 0, z)):
            for q in (-1, 1):
                X = q * 3.4; s.boite((X, .1, 0), (2.4, 5.4, 4.6), BETON, BL, b=.06); s.boite((X, 2.90, 0), (2.66, .20, 4.86), BETON, '#e6eaf0', b=.04); [s.boite((X, .42 + i * .36, -2.33), (2.2, .18, .04), PEINT, O if i % 2 else BL, b=0) for i in range(6)]; [s.boite((X, .42 + i * .36, 2.33), (2.2, .18, .04), PEINT, O if i % 2 else BL, b=0) for i in range(6)]; s.boite((X, 3.66, 0), (1.1, 1.4, 1.2), BETON, BL, b=.05); s.boite((q * 4.35, 5.1, 0), (.34, .5, .34), METAL, '#27324a', b=.03); s.tour([(0, -.02), (.20, .04), (.24, .22), (.16, .38), (0, .44)], LAMPE, BL, 12, (q * 4.35, 5.36, 0)); s.lueur(q * 4.35, 5.6, 0, 3.); s.tube([(X + q * 1.0, -2.6, -2.36), (X + q * 1.0, 2.9, -2.36)], .06, METAL, '#8f9fb0', 6); [s.touffe((X + s.r.uniform(-1.1, 1.1), s.r.uniform(-1.2, -.5), e * 2.36), .3, (0, .3, e), 7, .3) for e in (-1, 1) for _ in range(4)]
                g_ = [(q * 1.95 if False else X + a, 2.98, b) for a, b in ((-1.2, -2.3), (1.2, -2.3), (1.2, 2.3), (-1.2, 2.3))]; s.garde([g_[0], g_[1], g_[2], g_[3]] if q > 0 else [g_[1], g_[0], g_[3], g_[2]], .95, O, NO, 1.3)
            s.boite((0, .52, 0), (9.2, .20, 3.1), BETON, '#dfe6ee', b=.03); s.boite((0, 4.70, 0), (9.5, .72, 1.4), BETON, BL, b=.06); [s.garde([(-2.2, .62, q * 1.45), (2.2, .62, q * 1.45)], .98, O, O, 1.4) for q in (-1, 1)]; s.enseigne(0, 4.44, .74, 0, 5.2, 1, ENS3, '#1b2238', .05); s.enseigne(0, 4.44, -.74, np.pi, 5.2, 0, ENS2, '#1b2238', .05); s.enseigne(-3.4, 1.55, 2.37, 0, 2.0, 1, ENS2, '#1b2238', .03); s.boite((0, 2.1, -.62), (.5, 2.9, .30), METAL, '#aab8c8', b=.03, vert=1); s.boite((-1.2, 4.2, -.62), (.5, .5, .4), METAL, O, b=.04); [s.tube([(e, 4.4, -.2), (e, 1.0, -.2)], .05, METAL, '#6d7890', 6) for e in (-1.6, 1.6)]
    def porte_vanne(s): s.boite((0, 1.5, 0), (4.4, 3.0, .24), METAL, '#8f9db0', b=.03, vert=1); [s.boite((-1.65 + i * 1.1, 1.5, .17), (.16, 2.9, .12), METAL, '#6a7890', b=.015, vert=1) for i in range(4)]; [s.boite((0, .35 + i * .55, .19), (4.3, .11, .08), METAL, '#a4b2c4', b=.01, vert=0) for i in range(5)]; [s.boite((-1.65 + i * 1.1, .35 + j * .55, .25), (.07, .07, .03), METAL, NO, b=0) for i in range(4) for j in range(5)]
    def volant(s):
        A = np.linspace(0, 2 * np.pi, 33); s.tube([(np.sin(a) * 1.02, np.cos(a) * 1.02, 0) for a in A], .078, METAL, '#ff6a3a', 9); [s.tube([(0, 0, 0), (np.sin(a), np.cos(a), 0)], .045, METAL, '#e0562c', 6) for a in np.arange(6) * np.pi / 3]
        with s.a((0, 0, 0), rx(P2)): s.tour([(0, -.14), (.18, -.12), (.22, 0), (.16, .12), (0, .16)], METAL, NO, 12)
    def tribune(s, x, y, z):
        r = s.r; K = ('#ffe0b0', '#e8c79a', '#f4d8b0', '#a9c4d6', '#ffe0b0')
        for q in range(4):
            for i in range(26):
                if r.rand() < .05: continue
                h = .42 + q * .42; cx = x - 19 + i * 1.5; cz = z - 13.8 - q * .9; c = K[r.randint(5)]; s.boite((cx, y + h / 2, cz), (1.40, h, .84), BOIS, hx(c) * r.uniform(.9, 1.08), b=.015, vert=0, faces='xXYZ'); [s.quad((cx - .7, y + h * e, cz + .423), (cx + .7, y + h * e, cz + .423), (cx + .7, y + h * e + .025, cz + .423), (cx - .7, y + h * e + .025, cz + .423), UNI, '#6a5442') for e in ((.5,) if h < .9 else (.33, .66))]
        for i in range(9): a = x - 20 + i * 5; s.tube([(a, y - .2, z - 17.6), (a, y + 5.2, z - 17.6)], .055, PEINT, BL, 6); s.tour([(0, 0), (.09, .06), (0, .16)], UNI, '#f4c84a', 7, (a, y + 5.2, z - 17.6)); c = ('#fffaf0', '#e8708a', '#4b7fd0')[i % 3]; v = [(a, y + 5.1, z - 17.6), (a, y + 4.3, z - 17.6), (a + 1.5, y + 4.7, z - 17.6)]; vv = np.array([0, 0, 1.]); s.add(v, [(0, 1, 2)], np.array(v)[:, :2], TISSU, c, vent=vv); s.add(np.array(v) - [0, 0, .008], [(0, 2, 1)], np.array(v)[:, :2], TISSU, hx(c) * .85, vent=vv)
class Marais(Marais):
    def ganivelle(s, P, h=.95):
        """clôture de lattes de châtaignier le long de P"""
        P = np.array(P, float); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; at = lambda q: np.array([np.interp(q, d, P[:, k]) for k in range(3)])
        for i in range(int(d[-1] / .135) + 1): q = at(i * .135); hh = h * s.r.uniform(.88, 1.06); e = s.r.normal(size=2) * .02; s.tube([q, q + V(e[0], hh, e[1])], [.022, .012], BOIS, np.array([1.25, 1.15, 1.05]) * s.r.uniform(.82, 1.12), 4)
        for i in range(int(d[-1] / 1.6) + 1): q = at(min(i * 1.6, d[-1])); s.tube([q - V(0, .1, 0), q + V(0, h * 1.12, 0)], .045, BOIS, '#d8b89a', 6)
        [s.tube([at(q) + V(0, h * k, 0) for q in np.linspace(0, d[-1], max(2, int(d[-1] / .8)))], .012, METAL, '#9fa8b8', 3) for k in (.25, .75)]
    def potager(s, x, y, z, yaw, w=7.0, d=4.6):
        with s.a((x, y, z), ry(yaw)):
            a, b = w / 2, d / 2; s.ganivelle([(-.6, 0, b), (-a, 0, b), (-a, 0, -b), (a, 0, -b), (a, 0, b), (.6, 0, b)])
            for i in range(4):
                zz = -b + .75 + i * 1.02; s.loft([np.stack([np.r_[np.linspace(-a + .5, a - .5, 12), np.linspace(a - .5, -a + .5, 12)], np.full(24, h_), zz + np.r_[np.full(12, e), np.full(12, -e)] + .03 * np.sin(np.arange(24) * 1.9)], 1) for e, h_ in ((.36, -.02), (.28, .10), (.14, .17), (.01, .18))], VASE, '#c9a084')
                for k in range(int(w / .42)):
                    u = -a + .7 + k * .42
                    if u > a - .6: break
                    if i == 0: s.tube([(u, .1, zz), (u, 1.35, zz)], .012, BOIS, '#ffe0b0', 4) if k % 2 == 0 else None; [s.touffe((u, .35 + q * .3, zz + .04), .17, (0, .3, 1), 0 if q % 2 else 7, .5) for q in range(4)]; k % 3 == 0 and s.rocher((u + .06, .62, zz + .14), .05, (1, 1, 1), 1, UNI, '#e8412c')
                    elif i == 1: s.touffe((u, .27, zz), .21, (0, 1, .3), 15, .4); k % 2 and s.touffe((u, .33, zz), .15, (0, 1, .3), 15, .4)
                    elif i == 2: s.touffe((u, .30, zz), .19, (0, 1, .3), 6, .6)
                    else: s.touffe((u, .36, zz), .26, (0, 1, .3), 14 if k % 3 else 10, .6)
            s.tour([(.10, 0), (.15, .02), (.17, .28), (.16, .28), (.13, .06)], METAL, '#8fb0c0', 14, (0, 0, b - .5)); s.tube([(.15, .12, b - .5), (.42, .34, b - .5)], .022, METAL, '#8fb0c0', 5)
            s.tube([(a - .9, 0, b - .7), (a - .9, 1.65, b - .7)], .035, BOIS, '#d8b184', 6); s.tube([(a - 1.55, 1.22, b - .7), (a - .25, 1.30, b - .7)], .03, BOIS, '#d8b184', 5); s.tour([(.10, .72), (.30, .78), (.24, 1.22), (.16, 1.34), (.05, 1.38)], TISSU, '#4b7fb8', 12, (a - .9, 0, b - .7)); s.tour([(0, 1.38), (.13, 1.44), (.15, 1.58), (.09, 1.70), (0, 1.72)], CORDE, '#ffe0a8', 12, (a - .9, 0, b - .7)); s.tour([(.36, 1.66), (.17, 1.70), (.14, 1.84), (0, 1.87)], CORDE, '#e8c070', 14, (a - .9, 0, b - .7)); s.tour([(.155, 1.70), (.155, 1.75)], TISSU, '#d9442e', 14, (a - .9, 0, b - .7)) # l'épouvantail au chapeau de paille
    def linge(s, p, q, seed=0):
        """corde à linge : draps, marinières, tabliers qui claquent"""
        p, q = V(*p), V(*q); d = q - p; L = np.linalg.norm(d); d /= L
        for e in (p, q): s.tube([e, e + V(0, 2.1, 0)], .045, PEINT, BL, 7); s.tube([e + V(0, 1.9, 0) - d[[2, 1, 0]] * [.35, 0, -.35], e + V(0, 1.9, 0) + d[[2, 1, 0]] * [.35, 0, -.35]], .03, PEINT, BL, 5)
        s.corde(p + V(0, 1.92, 0), q + V(0, 1.92, 0), .14, .009, '#fff6e0', 12, .2, UNI); x = .35; k = seed; G_ = ((1.35, 1.25, '#ffffff'), (.62, .72, '#8fb8e0'), (.95, .95, '#ffe0e4'), (.55, .8, '#e8708a'), (1.25, 1.15, '#fffaf0'), (.6, .7, '#ffd25a'))
        while x < L - .8:
            w, h, c = G_[k % 6]; w = min(w, L - .2 - x); n = 6; U, T = np.meshgrid(np.linspace(0, 1, n + 1), np.linspace(0, 1, n + 1)); y0 = 1.92 - .14 * 4 * ((x + U * w) / L) * (1 - (x + U * w) / L); nrm = np.array([-d[2], 0, d[0]]); v = p + (x + U * w)[..., None] * d + np.stack([0 * U, y0 - T * h, 0 * U], 2) + (.05 * np.sin(U * 9 + k) * T)[..., None] * nrm; v = v.reshape(-1, 3); i = np.arange(len(v)).reshape(n + 1, n + 1); a, b, c_, e = i[:-1, :-1].ravel(), i[:-1, 1:].ravel(), i[1:, 1:].ravel(), i[1:, :-1].ravel(); t = np.r_[np.c_[a, b, c_], np.c_[a, c_, e]]; uv = np.stack([U.ravel() * w, T.ravel() * h], 1); vt = (T.ravel() * .75); s.add(v, t, uv, TISSU, c, vent=vt, doux=True); s.add(v + nrm * .008, t[:, ::-1], uv, TISSU, hx(c) * .94, vent=vt, doux=True); [s.boite(p + d * (x + u_ * w) + V(0, 1.94 - .14 * 4 * ((x + u_ * w) / L) * (1 - (x + u_ * w) / L), 0), (.02, .08, .03), BOIS, '#ffe0b0', b=0) for u_ in (.08, .92)]; x += w + .16; k += 1
    def charrette(s, x, y, z, yaw):
        """charrette bleue à deux roues, brancards au sol, chargée de sacs"""
        with s.a((x, y, z), ry(yaw)):
            with s.a((0, .78, 0), rx(.16)):
                [s.boite((-.62 + i * .207, 0, 0), (.2, .05, 2.3), BOIS, '#ffe0b0', b=.01, vert=2) for i in range(7)]
                for q in (-1, 1): s.boite((q * .72, .20, 0), (.05, .12, 2.3), PEINT, '#3f7fb8', b=.012, vert=2); s.boite((q * .74, .46, 0), (.05, .10, 2.3), PEINT, '#3f7fb8', b=.012, vert=2); [s.boite((q * .73, .25, u), (.05, .56, .06), PEINT, '#3f7fb8', b=.01) for u in (-1.05, -.35, .35, 1.05)]; s.tube([(q * .50, -.06, -1.1), (q * .48, -.04, 1.2), (q * .40, .0, 2.9)], .045, BOIS, '#d8a872', 7)
                [s.sac(-.36 + (i % 2) * .72, .22 + (i // 4) * .27, -.75 + (i % 4) // 2 * .75 + (i // 4) * .3, P2 + s.r.normal() * .1, ('#fff4de', '#f4e2c4')[i % 2]) for i in range(6)]
            for q in (-1, 1):
                A = np.linspace(0, 6.2832, 25); s.tube([(q * .93, .66 + np.sin(a) * .62, np.cos(a) * .62) for a in A], .042, BOIS, '#b98a62', 6); s.tube([(q * .93, .66 + np.sin(a) * .665, np.cos(a) * .665) for a in A], .014, METAL, '#6d7890', 4); [s.tube([(q * .93, .66, 0), (q * .93, .66 + np.sin(a) * .6, np.cos(a) * .6)], .024, PEINT, '#e8a23a', 5) for a in np.arange(10) * .6283]; s.tube([(q * .84, .66, 0), (q * 1.05, .66, 0)], .085, BOIS, '#a87a58', 9)
            s.tube([(-.9, .66, 0), (.9, .66, 0)], .05, BOIS, '#a87a58', 6)
def _lucarne(s, u, h, F, shut, fl):
    with s.a((u - .31, h + .42, F + .30)): s.fenetre(0, .12, .62, .74, None, fl, pierre=False); s.boite((.31, .06, .05), (.96, .10, .18), GRANIT, BL, b=.02)
