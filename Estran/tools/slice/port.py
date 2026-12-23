"""Le port de Port-Grève (tranche verticale) : x le long du quai, y vers le haut, z vers le large. Quai à y = 0, mer à y = -1,5. Unités : mètres."""
import sys, os; sys.path.insert(0, os.path.dirname(__file__)); import numpy as np; from geo import *
BL, NO = '#ffffff', '#1b2f57'
class Port(Geo):
    # ---------- végétation : touffes (p, taille, normale, sorte, teinte) ; sortes 0 feuilles 1 hortensia bleu 2 mauve 3 rose 4 géranium 5 pin 6 herbes 7 lierre
    def touffe(s, p, t, n, k, vent=1.): R, q = s.M[-1]; s.F.append((*(q + R @ V(*p)), t, *(R @ (np.array(n) / max(np.linalg.norm(n), 1e-6))), k, s.r.rand(), vent))
    def buisson(s, c, r, sorte=1, nf=22, nb=15, ap=.8, fl=.30):
        c = V(*c)
        for i in range(nf): d = s.r.normal(size=3); d[1] = abs(d[1]) * .9 - .1; d /= np.linalg.norm(d); q = c + d * r * [1, ap, 1] * s.r.uniform(.62, .95) + [0, r * .30, 0]; s.touffe(q, r * s.r.uniform(.60, .85), d + [0, .35, 0], 0, .6)
        for i in range(nb): a = i * 2.39996 + s.r.rand() * .5; h = np.sqrt(s.r.uniform(.02, .96)); y = np.sqrt(1 - h * h); d = V(np.cos(a) * h, y * .95 + .05, np.sin(a) * h); s.touffe(c + d * r * [1.03, ap * 1.02, 1.03] + [0, r * .32, 0], r * s.r.uniform(fl * .9, fl * 1.25), d, sorte, .4)
    def jardiniere(s, x, y, a, sorte=4):
        s.boite((x + a / 2, y + .09, .17), (a, .18, .20), PEINT, '#c9653f', b=.012, vert=0)
        for i in range(int(a * 9)): u = s.r.rand(); s.touffe((x + .04 + u * (a - .08), y + .18 + s.r.uniform(0, .12), .17 + s.r.uniform(-.05, .10)), s.r.uniform(.15, .21), (s.r.normal() * .4, .7, .8), 0 if i % 5 < 2 else sorte, .5)
        for i in range(int(a * 4)): s.touffe((x + .05 + s.r.rand() * (a - .1), y + s.r.uniform(-.05, .08), .28), s.r.uniform(.12, .17), (0, .2, 1), 0 if i % 2 else sorte, .6)
    # ---------- menuiseries
    def fenetre(s, x, y, a, b, volet=None, fl=None, pierre=True, loin=False, bois='#fbfaf4'):
        T = lambda: np.array([1, 1, 1]) * s.r.uniform(.94, 1.06)
        if pierre and not loin:
            s.boite((x + a / 2, y + b + .125, .012), (a + .46, .25, .07), GRANIT, T(), b=.014); s.boite((x + a / 2, y - .055, .05), (a + .30, .11, .17), GRANIT, T() * 1.04, b=.014); m = 4
            for i in range(m):
                for c, q in ((x, -1), (x + a, 1)): l = .23 if (i + (q > 0)) % 2 else .15; s.boite((c + q * l / 2, y + b * (i + .5) / m, .010), (l, b / m - .008, .065), GRANIT, T(), b=.012)
        elif pierre: s.boite((x + a / 2, y + b + .10, .01), (a + .3, .2, .05), GRANIT, T(), b=0, faces='xXyYZ'); s.boite((x + a / 2, y - .05, .04), (a + .2, .1, .12), GRANIT, T(), b=0, faces='xXyYZ')
        z = -.115; e = .055; q = s.r.randint(0, 5); s.quad((x, y, z - .025), (x + a, y, z - .025), (x + a, y + b, z - .025), (x, y + b, z - .025), VERRE, uv=(q, 0, q + 1, 1))
        for c, d in (((x + e / 2, y + b / 2), (e, b)), ((x + a - e / 2, y + b / 2), (e, b)), ((x + a / 2, y + b / 2), (.045, b)), ((x + a / 2, y + e / 2), (a, e)), ((x + a / 2, y + b - e / 2), (a, e)), ((x + a / 2, y + b * .64), (a, .032))) + (() if loin else (((x + a / 2, y + b * .32), (a, .026)),)): s.boite((*c, z), (*d, .05), UNI, bois, b=0, faces='xXyYZ')
        if volet:
            w = a / 2
            for q in (-1, 1):
                x0 = x - w - .03 if q < 0 else x + a + .03; an = q * s.r.uniform(-.03, .10)
                with s.a((x0 if q > 0 else x0 + w, y, .055), ry(-an * 1.4)):
                    o = 0 if q > 0 else -w; f = .055
                    for c, d in (((o + f / 2, b / 2), (f, b)), ((o + w - f / 2, b / 2), (f, b)), ((o + w / 2, f / 2), (w, f)), ((o + w / 2, b - f / 2), (w, f)), ((o + w / 2, b * .46), (w, f))): s.boite((*c, 0), (*d, .035), PEINT, volet, b=0 if loin else .006, vert=1)
                    if loin: s.quad((o, 0, 0), (o + w, 0, 0), (o + w, b, 0), (o, b, 0), PEINT, hx(volet) * .82)
                    else:
                        nl = 13
                        for i in range(nl):
                            yy = f + (b - 2 * f) * (i + .5) / nl
                            if abs(yy - b * .46) < f * .7: continue
                            h = (b - 2 * f) / nl * .62; s.quad((o + f, yy - h, .012), (o + w - f, yy - h, .012), (o + w - f, yy + h, -.012), (o + f, yy + h, -.012), UNI, hx(volet) * .96); s.quad((o + f, yy - h, -.014), (o + w - f, yy - h, -.014), (o + w - f, yy - h, .012), (o + f, yy - h, .012), UNI, hx(volet) * .6)
        if fl: s.jardiniere(x + .02, y - .01, a - .04, fl)
    def porte(s, x, a, b, coul, imposte=True, pierre=True):
        T = lambda: np.array([1, 1, 1]) * s.r.uniform(.94, 1.06); z = -.12
        if pierre:
            s.boite((x + a / 2, b + .15, .014), (a + .56, .30, .08), GRANIT, T(), b=.016)
            for i in range(6):
                for c, q in ((x, -1), (x + a, 1)): l = .28 if (i + (q > 0)) % 2 else .18; s.boite((c + q * l / 2, b * (i + .5) / 6, .012), (l, b / 6 - .008, .075), GRANIT, T(), b=.014)
        bb = b - .42 if imposte else b; s.quad((x, 0, z), (x + a, 0, z), (x + a, bb, z), (x, bb, z), PEINT, coul)
        for c, d in (((x + .06, bb / 2), (.12, bb)), ((x + a - .06, bb / 2), (.12, bb)), ((x + a / 2, .10), (a, .20)), ((x + a / 2, bb * .45), (a, .12)), ((x + a / 2, bb - .06), (a, .12))): s.boite((*c, z + .02), (*d, .045), PEINT, hx(coul) * 1.05, b=.008, vert=1)
        s.quad((x + .14, bb * .52, z + .01), (x + a - .14, bb * .52, z + .01), (x + a - .14, bb - .14, z + .01), (x + .14, bb - .14, z + .01), VERRE, uv=(1, .1, 2, .9)); s.tour([(0, -.03), (.03, -.02), (.034, 0), (.03, .02), (0, .03)], METAL, '#d8b45a', 8, (x + a - .10, bb * .44, z + .07))
        if imposte: s.quad((x, bb, z), (x + a, bb, z), (x + a, b, z), (x, b, z), VERRE, uv=(2, .2, 3, .7)); s.boite((x + a / 2, bb, z + .02), (a, .07, .07), PEINT, coul, b=.008, vert=0)
        s.boite((x + a / 2, .045, .20), (a + .5, .09, .44), GRANIT, BL, b=.02)
    def toit(s, w, d, h, rise, deb=.20, ov=.10, loin=False, teinte=BL):
        L = np.hypot(d / 2 + deb, rise * (d / 2 + deb) / (d / 2)); ang = np.arctan2(rise, d / 2); y0 = h - np.tan(ang) * deb; nr = int(L / (.42 if loin else .27)); T = hx(teinte); seg = max(4, int(w / (.9 if loin else .42)))
        for front in ((1, -1) if not loin else (1, -1)):
            for i in range(nr):
                a0, a1 = i / nr, min(1., (i + 1.18) / nr); xs = np.linspace(-ov, w + ov, seg + 1); j = s.r.normal(0, .010, seg + 1); P = lambda u, up: (V(0, y0 + np.sin(ang) * L * u + np.cos(ang) * up, front * (deb - np.cos(ang) * L * u + np.sin(ang) * up) - (0 if front > 0 else d)))
                b0 = np.array([P(a0, .034) + [x, 0, 0] + (P(1, 0) - P(0, 0)) / L * q for x, q in zip(xs, j)]); b1 = np.array([P(a1, .002) + [x, 0, 0] for x in xs]); bb = np.array([P(a0, -.004) + [x, 0, 0] + (P(1, 0) - P(0, 0)) / L * q for x, q in zip(xs, j)]); n = seg + 1; t = []
                for k in range(seg): q = [(k, k + 1, n + k + 1), (k, n + k + 1, n + k), (2 * n + k, 2 * n + k + 1, k + 1), (2 * n + k, k + 1, k)]; t += q if front > 0 else [x[::-1] for x in q]
                rr = i * ECH[ARDOISE] / 14 * 2; hh = ECH[ARDOISE] / 14 * 2; uv = np.r_[np.c_[xs, np.full(n, rr)], np.c_[xs, np.full(n, rr + hh * 1.1)], np.c_[xs, np.full(n, rr)]]; ti = np.tile(T * s.r.uniform(.94, 1.06), (3 * n, 1)); ti[2 * n:] *= .55; s.add(np.r_[b0, b1, bb], t, uv, ARDOISE, ti)
        yr = h + rise + .02; m = int((w + .2) / .30) * 2; xs = np.linspace(-ov, w + ov, m + 1); s.tube([(x, yr, -d / 2) for x in xs], .085 + .020 * (np.arange(m + 1) % 2), UNI, '#d9744a', 7)
        for x in (-ov, w + ov):  # planches de rive
            for f in (1, -1): a_, b_ = V(x, y0 - .03, f * deb - (0 if f > 0 else d)), V(x, h + rise - .03, -d / 2); s.tube([a_, b_], .045, UNI, '#fbf7ea', 4)
    def gouttiere(s, w, h, deb=.20, x1=None):
        s.tube([(-.1, h - .10, deb + .05), (w * .5, h - .115, deb + .05), (w + .1, h - .13, deb + .05)], .055, METAL, '#c9d3dc', 7); x = w - .12 if x1 is None else x1; s.tube([(x, h - .14, deb + .04), (x, h - .28, .10), (x, h - .45, .07), (x, h * .5, .07), (x, .25, .07), (x, .10, .16)], .040, METAL, '#c9d3dc', 7)
        for y in (h * .25, h * .6): s.tour([(.052, -.03), (.056, 0), (.052, .03)], METAL, '#9fb0bd', 8, (x, y, .07))
    def cheminee(s, x, y, z, h=1.1, l=.95):
        s.boite((x, y + h / 2, z), (.52, h, l), GRANIT, BL, b=.02); s.boite((x, y + h, z), (.64, .10, l + .12), GRANIT, '#fff3e6', b=.02)
        for q in (-1, 1): s.tour([(.0, .05), (.105, .05), (.085, .30), (.11, .33), (.11, .37), (.06, .37)], UNI, '#d9744a', 10, (x, y + h, z + q * l * .24))
    def lucarne(s, x, h, d, rise, volet=None):
        w, hh = 1.34, 1.30; pg = .62; ang = np.arctan2(rise, d / 2)
        with s.a((x - w / 2, h - .06, .03)):
            s.mur(w, hh, [(.27, .22, .80, 1.0)], GRANIT, '#fff6ec', .14, pignon=pg); s.fenetre(.27, .22, .80, 1.0, None, None, pierre=False); s.boite((w / 2, 1.33, .02), (1.0, .16, .06), GRANIT, BL, b=.012); s.boite((w / 2, .17, .04), (1.05, .09, .14), GRANIT, BL, b=.012)
            zt = -(hh + .06) / np.tan(ang); zr = -(hh + pg + .06) / np.tan(ang)
            for q in (0, w): pts = [(q, 0, 0), (q, hh, 0), (q, hh, zt)]; v = np.array(pts); s.add(v, [(0, 1, 2)] if q == 0 else [(0, 2, 1)], v[:, [2, 1]], ARDOISE, '#e8ecff')
            o = .13; k = pg / (w / 2)
            for i in range(5):
                a0, a1 = i / 5, min(1, (i + 1.2) / 5)
                for f in (1, -1):
                    X_ = lambda u: w / 2 + f * (w / 2 + o) * (1 - u); Y_ = lambda u: hh - o * k + (pg + o * k) * u; z0 = .16; zb = lambda u: zt + (zr - zt) * u - .1; q = [(X_(a0), Y_(a0) + .03, z0), (X_(a0), Y_(a0) + .03, zb(a0)), (X_(a1), Y_(a1), zb(a1)), (X_(a1), Y_(a1), z0)]; q = q if f > 0 else [q[1], q[0], q[3], q[2]]; s.quad(*q, ARDOISE, hx(BL) * s.r.uniform(.94, 1.06), uv0=(0, i * .27)); q = [(X_(a0), Y_(a0) - .01, z0), (X_(a0), Y_(a0) + .03, z0), (X_(a1), Y_(a1) + .0, z0), (X_(a1), Y_(a1) - .03, z0)]; s.quad(*(q if f < 0 else q[::-1]), UNI, '#8a93b0')
            s.tube([(w / 2, hh + pg + .03, .17), (w / 2, hh + pg + .03, zr)], .06, UNI, '#d9744a', 6); s.boite((w / 2, hh + pg + .12, .08), (.14, .26, .14), GRANIT, BL, b=.03)
    def boutique(s, w, coul, ens, store=None, porte=.72, mar=.25):
        """devanture peinte : soubassement, vitrines, pilastres, bandeau et enseigne"""
        c = hx(coul); W = w - 2 * mar; H = 2.55; L = np.minimum(c * 1.18 + .03, 1.2); pw = .95; px = mar + (W - pw) * porte
        with s.a((0, 0, .13)):
            for a, b in ((mar, px), (px + pw, mar + W)):
                l = b - a
                if l < .5: continue
                s.boite(((a + b) / 2, .32, -.05), (l, .64, .12), PEINT, c, b=.012); n = max(1, int(l / .8)); [s.boite((a + l * (i + .5) / n, .34, .015), (l / n - .16, .40, .03), PEINT, L, b=.012) for i in range(n)]; s.boite(((a + b) / 2, .67, .02), (l, .07, .20), PEINT, L, b=.012, vert=0)
                k = s.r.randint(5, 9); s.quad((a, .70, -.06), (b, .70, -.06), (b, 2.42, -.06), (a, 2.42, -.06), VERRE, uv=(k, 0, k + 1, 1)); [s.boite((a + l * i / n, 1.56, -.03), (.055, 1.75, .07), PEINT, L, b=.008) for i in range(1, n)]; s.boite(((a + b) / 2, 2.02, -.03), (l, .05, .07), PEINT, L, b=.008, vert=0)
            for a in (mar, px, px + pw, mar + W): s.boite((a, H / 2, .0), (.15, H, .18), PEINT, L, b=.014, vert=1); s.boite((a, .12, .01), (.20, .24, .22), PEINT, c, b=.014)
            with s.a((0, 0, -.02)): s.porte(px + .07, pw - .14, 2.42, coul, True, False)
            s.boite((w / 2, H + .30, .02), (W + .2, .62, .20), PEINT, c, b=.014, vert=0); s.boite((w / 2, H + .64, .08), (W + .34, .09, .34), PEINT, L, b=.02, vert=0); s.boite((w / 2, H - .02, .06), (W + .26, .07, .28), PEINT, L, b=.016, vert=0); l = min(W - .3, 5.0); hh = min(l / 12 * 1.12, .46); y = H + .30; s.quad((w / 2 - l / 2, y - hh / 2, .135), (w / 2 + l / 2, y - hh / 2, .135), (w / 2 + l / 2, y + hh / 2, .135), (w / 2 - l / 2, y + hh / 2, .135), ENSEIGNE, uv=(0, 1 - (ens * 64 + 63) / 768, 1, 1 - (ens * 64 + 1) / 768))
            if store:
                n = int(W / .30); Z = [.12, .55, .98, 1.18]; Yy = [H + .03, H - .10, H - .30, H - .43]
                for i in range(n):
                    a, b = mar + W * i / n, mar + W * (i + 1) / n; ti = store[i % 2]
                    for k in range(3): s.quad((a, Yy[k + 1], Z[k + 1]), (b, Yy[k + 1], Z[k + 1]), (b, Yy[k], Z[k]), (a, Yy[k], Z[k]), TISSU, ti); s.quad((a, Yy[k] - .012, Z[k]), (b, Yy[k] - .012, Z[k]), (b, Yy[k + 1] - .012, Z[k + 1]), (a, Yy[k + 1] - .012, Z[k + 1]), TISSU, hx(ti) * .80)
                    m = (a + b) / 2; y1 = Yy[3]; v = [(a, y1, Z[3]), (b, y1, Z[3]), (b, y1 - .13, Z[3] + .01), (m + (b - a) * .25, y1 - .185, Z[3] + .012), (m - (b - a) * .25, y1 - .185, Z[3] + .012), (a, y1 - .13, Z[3] + .01)]; t = [(0, 5, 4), (0, 4, 3), (0, 3, 2), (0, 2, 1)]; vv = [0, 0, .5, .7, .7, .5]; s.add(v, t, np.array(v)[:, :2], TISSU, ti, vent=np.array(vv)); s.add(v, [q[::-1] for q in t], np.array(v)[:, :2], TISSU, hx(ti) * .8, vent=np.array(vv))
                for a in (mar + .05, mar + W - .05): s.tube([(a, H - .42, .14), (a, H - .43, 1.16)], .015, METAL, '#e8edf2', 5)
    def maison(s, x, z, w, d, niv, coul, volet, yaw=0., boutique=None, lucarnes=1, chem=(1, 1), rise=None, y=0., loin=False, pierre=False, fl=4, porte='#2a4c80', portex=None, r=.05):
        i0 = len(s.P); f0 = len(s.F); lay = GRANIT if pierre else CREPI; rdc = 3.35 if boutique else 2.85; et = 2.55; h = rdc + et * (niv - 1) + .30; rise = rise or d * .52; nb = max(1, int(round((w - .5) / (1.95 if volet else 1.6)))); a, b = .92, 1.34; xc = [w * (i + .5) / nb for i in range(nb)]
        with s.a((x, y, z), ry(yaw)):
            tr = [(c - a / 2, rdc + et * k + .55, a, b) for k in range(niv - 1) for c in xc]; pi = nb // 2 if portex is None else portex
            if boutique: tr.append((.35, 0, w - .7, 3.0))
            else: tr += [(c - a / 2, .95, a, 1.36) if i != pi else (c - .52, 0, 1.04, 2.45) for i, c in enumerate(xc)]
            s.mur(w, h, tr, lay, coul, .20 if not loin else .12)
            for i, (tx, ty, ta, tb) in enumerate(tr):
                if boutique and i == len(tr) - 1: continue
                if tb > 2: s.porte(tx, ta, tb, porte); continue
                s.fenetre(tx, ty, ta, tb, volet, fl if (not loin and s.r.rand() < .72) else None, not pierre or True, loin)
            if boutique: s.boutique(w, *boutique)
            with s.a((0, 0, -d), ry(-np.pi / 2)): s.mur(d, h, [] if loin else [(d * .5 - .4, rdc + .7, .8, 1.15)] if niv > 1 else [], lay, coul, .16, pignon=rise); (not loin and niv > 1) and s.fenetre(d * .5 - .4, rdc + .7, .8, 1.15, None, None)
            with s.a((w, 0, 0), ry(np.pi / 2)): s.mur(d, h, [] if loin else [(d * .5 - .4, rdc + .7, .8, 1.15)] if niv > 1 else [], lay, coul, .16, pignon=rise); (not loin and niv > 1) and s.fenetre(d * .5 - .4, rdc + .7, .8, 1.15, None, None)
            with s.a((w, 0, -d), ry(np.pi)): s.mur(w, h, [], lay, coul, .1, pas=3)
            if not loin:
                n = int(h / .30)
                for i in range(n):
                    yy = (i + .5) * h / n
                    for c, q in ((0, 1), (w, -1)): l, m = (.46, .28) if (i % 2) else (.28, .46); s.boite((c + q * (l / 2 - .028), yy, -m / 2 + .028), (l, h / n - .010, m), GRANIT, np.ones(3) * s.r.uniform(.93, 1.07), b=.014, faces='xXyYzZ')
                if not boutique: s.boite((w / 2, .22, .0), (w - .5, .44, .07), GRANIT, BL, b=.012, faces='xXYZ') if portex == -1 else None
                s.boite((w / 2, h - .07, .06), (w - .3, .14, .16), GRANIT, '#fff3e2', b=.02, faces='xXyYZ')
            s.toit(w, d, h, rise, loin=loin); [s.lucarne(w * (i + .5) / lucarnes if lucarnes > 1 else w * .5, h, d, rise) for i in range(lucarnes)] if not loin else None
            if not loin: s.gouttiere(w, h)
            for q, xx in zip(chem, (.30, w - .30)): q and s.cheminee(xx, h + rise - .35, -d / 2, .95 if not loin else .8)
        # la main de l'artisan : rien n'est parfaitement droit
        ph = s.r.rand(6) * 6.28; am = .035 if not loin else .05
        def dfm(v): q = v - [x, y, z]; k = np.clip(q[:, 1] / 3, 0, 1); o = v.copy(); o[:, 0] += k * am * np.sin(q[:, 1] * .55 + ph[0] + q[:, 2] * .3); o[:, 2] += k * am * np.sin(q[:, 0] * .7 + ph[1] + q[:, 1] * .4); o[:, 1] += k * am * .9 * np.sin(q[:, 0] * .8 + ph[2]) * np.clip(q[:, 1] / h, 0, 1.4) - .05 * np.clip((q[:, 1] - h) / rise, 0, 1) * np.sin(np.pi * np.clip(q[:, 0] / w, 0, 1)); return o
        s.deforme(i0, dfm)
        if len(s.F) > f0: A = np.array(s.F[f0:]); A[:, :3] = dfm(A[:, :3]); s.F[f0:] = [tuple(q) for q in A]
    # ---------- accastillage et mobilier
    def bitte(s, x, z): s.tour([(.0, 0), (.20, 0), (.20, .05), (.125, .10), (.105, .30), (.115, .36), (.19, .42), (.205, .47), (.17, .52), (.0, .545)], METAL, '#2b3a5c', 16, (x, .03, z))
    def lampadaire(s, x, z, h=3.7, c=NO, bras=1):
        s.tour([(0, 0), (.20, 0), (.20, .12), (.155, .17), (.145, .42), (.10, .50), (.085, .62), (.062, .72), (.052, h * .6), (.046, h - .25), (.085, h - .22), (.085, h - .17), (.04, h - .12), (.04, h), (0, h)], METAL, c, 14, (x, 0, z))
        for k in range(8): a = k * np.pi / 4; s.tube([(x + np.sin(a) * .152, .17, z + np.cos(a) * .152), (x + np.sin(a) * .148, .42, z + np.cos(a) * .148)], .012, METAL, c, 4)
        with s.a((x, h, z)):
            s.tour([(.0, 0), (.10, .0), (.13, .04), (.05, .06)], METAL, c, 6, lisse=False); s.tour([(.10, .06), (.175, .46)], LAMPE, BL, 6, lisse=False); s.tour([(.21, .46), (.215, .49), (.12, .60), (.06, .64), (.05, .69), (.025, .72), (0, .80)], METAL, c, 6, lisse=False)
            for k in range(6): a = k * np.pi / 3; s.tube([(np.sin(a) * .10, .05, np.cos(a) * .10), (np.sin(a) * .178, .47, np.cos(a) * .178)], .010, METAL, c, 4)
            s.tube([(-.32, -.35, 0), (0, -.35, 0), (.32, -.35, 0)], .018, METAL, c, 6)
            for q in (-1, 1): s.tour([(0, -.05), (.03, 0), (0, .05)], METAL, '#e8b64a', 8, (q * .32, -.35, 0)); s.tube([(q * .28, -.36, 0), (q * .2, -.48, 0), (q * .05, -.62, 0)], .012, METAL, c, 5); s.buisson((q * .26, -.78, 0), .19, 4, 8, 9, .8, .5); s.tour([(0, -.80), (.11, -.78), (.15, -.66), (.15, -.64)], UNI, '#c9653f', 10, (q * .26, 0, 0)); s.tube([(q * .26, -.36, 0), (q * .26, -.66, 0)], .006, METAL, c, 4)
    def banc(s, x, z, yaw):
        with s.a((x, 0, z), ry(yaw)):
            for i in range(4): s.boite((0, .44, -.16 + i * .115), (1.7, .035, .095), PEINT, '#2f7f86', b=.008, vert=0)
            for i in range(3): s.boite((0, .60 + i * .125, -.235 - i * .028), (1.7, .095, .032), PEINT, '#2f7f86', rx(-.22), b=.008, vert=0)
            for q in (-.7, .7): s.tube([(q, 0, .24), (q, .20, .19), (q, .40, .20), (q, .42, 0), (q, .42, -.20), (q, .62, -.26), (q, .92, -.32)], .020, METAL, NO, 6); s.tube([(q, .42, -.18), (q, .2, -.2), (q, 0, -.27)], .020, METAL, NO, 6)
    def tonneau(s, x, z, h=.86, r=.29, y=0., t='#e0b483'):
        P = [(0, 0), (r * .84, 0), (r * .93, h * .2), (r, h * .5), (r * .93, h * .8), (r * .84, h), (r * .78, h), (r * .78, h - .04), (0, h - .04)]; s.tour(P, BOIS, t, 18, (x, y, z)); [s.tour([(r * k + .002, h * q - .025), (r * k + .010, h * q - .025), (r * k + .010, h * q + .025), (r * k + .002, h * q + .025)], METAL, '#6d7890', 18, (x, y, z)) for k, q in ((.885, .09), (.965, .30), (.965, .70), (.885, .91))]
    def caisse(s, x, y, z, yaw=0, c='#e8c79a', poisson=False, l=.72, w=.46, h=.27):
        with s.a((x, y, z), ry(yaw)):
            for q in (-1, 1):
                for i in range(2): s.boite((0, h * (.27 + i * .48), q * w / 2), (l, h * .42, .020), PEINT if c[1] != 'e' else BOIS, c, b=.005, vert=0); s.boite((q * l / 2, h * (.27 + i * .48), 0), (.020, h * .42, w), PEINT if c[1] != 'e' else BOIS, c, b=.005, vert=2)
                for k in (-1, 1): s.boite((q * (l / 2 - .03), h / 2, k * (w / 2 - .03)), (.04, h, .04), BOIS, '#d8b184', b=.004, vert=1)
            s.boite((0, .02, 0), (l, .02, w), BOIS, '#c9a27a', b=0, vert=0)
            if poisson:
                s.quad((-l / 2, h * .62, w / 2), (l / 2, h * .62, w / 2), (l / 2, h * .62, -w / 2), (-l / 2, h * .62, -w / 2), UNI, '#eef6fb')
                for i in range(9): a = s.r.uniform(-.5, .5); px, pz = -l * .38 + (i % 5) * l * .19, (i // 5 - .5) * w * .42; self_ = [(-.13, 0), (-.10, .035), (-.02, .045), (.06, .030), (.10, .008), (.145, .035), (.145, -.035), (.10, -.008), (.06, -.030), (-.02, -.045), (-.10, -.035)]; v = [(px + np.cos(a + 1.3) * q[0] - np.sin(a + 1.3) * q[1], h * .66 + .02 * (i % 3), pz + np.sin(a + 1.3) * q[0] + np.cos(a + 1.3) * q[1]) for q in self_] + [(px, h * .66 + .055 + .02 * (i % 3), pz)]; n = len(self_); s.add(v, [(k, n, (k + 1) % n)[::1] for k in range(n)], np.array(v)[:, [0, 2]], UNI, np.r_[np.tile(hx(('#7fb1d6', '#9ec3dc', '#f09a78')[i % 3]), (n, 1)), hx('#eaf4fb')[None]])
    def casier(s, x, y, z, yaw=0, c='#2f7f86', l=.78, r=.25):
        with s.a((x, y, z), ry(yaw)):
            for i in range(3): s.boite((0, .02, -r + .04 + i * (r - .04)), (l, .03, .05), BOIS, '#d8b184', b=.005, vert=0)
            for q in (-.5, 0, .5): s.tube([(q * l, .03 + np.sin(a) * r * 1.25, np.cos(a) * r) for a in np.linspace(0, np.pi, 9)], .013, METAL, c, 5)
            n = 8; A = np.linspace(0, np.pi, n + 1); v = np.array([(sx * l / 2, .03 + np.sin(a) * r * 1.22, np.cos(a) * r * .97) for a in A for sx in (-1, 1)]); t = []; [t.extend([(2 * i, 2 * i + 1, 2 * i + 3), (2 * i, 2 * i + 3, 2 * i + 2)]) for i in range(n)]; uv = np.array([(sx * l / 2, a * r * 1.1) for a in A for sx in (-1, 1)]) * 16; s.add(v, t, uv, FILET, c, brut=True); s.add(v, [q[::-1] for q in t], uv, FILET, hx(c) * .75, brut=True)
            for q in (-1, 1): m = [(q * l / 2, .03, 0)] + [(q * l / 2, .03 + np.sin(a) * r * 1.22, np.cos(a) * r * .97) for a in A]; m = np.array(m); s.add(m, [(0, i + 1, i + 2) if q < 0 else (0, i + 2, i + 1) for i in range(n)], m[:, [2, 1]] * 16, FILET, c, brut=True); s.tube([(q * l / 2, .15 + np.sin(a) * .07, np.cos(a) * .07) for a in np.linspace(0, 6.283, 9)], .012, UNI, '#ff7a3a', 4)
    def bouee(s, x, y, z, r=.17, c='#ff6a2b', c2=BL, R=None):
        with s.a((x, y, z), R): A = np.linspace(-np.pi / 2, np.pi / 2, 9); P = [(np.cos(a) * r * (1 - .22 * (np.sin(a) < 0) * abs(np.sin(a))), r * 1.12 * np.sin(a)) for a in A]; s.tour(P[:5], UNI, c, 14); s.tour(P[4:6], UNI, c2, 14); s.tour(P[5:], UNI, c, 14); s.tour([(.03, r * 1.05), (.035, r * 1.3), (.0, r * 1.32)], UNI, NO, 6)
    def glene(s, x, y, z, r=.26, n=5, c='#f2e4bf'):
        a = np.linspace(0, n * 2 * np.pi, n * 18); k = a / a[-1]; s.tube(np.stack([x + np.sin(a) * (r - .05 * np.sin(k * 9) ** 2), y + .025 + k * n * .036, z + np.cos(a) * (r - .05 * np.sin(k * 9) ** 2)], 1), .021, CORDE, c, 5)
    def filets(s, x, z, r=.9, h=.55, c='#2c6f8f', y=0.):
        """tas de filets : plis en vagues, deux épaisseurs de mailles, ralingue et flotteurs"""
        n, m = 56, 15; ph = s.r.rand(6) * 6; A, K = np.meshgrid(np.arange(n) / n * 2 * np.pi, np.linspace(0, 1, m)[1:]); rr = r * K * (1 + .13 * np.sin(A * 3 + ph[0]) + .06 * np.sin(A * 7 + ph[1])); yy = h * (1 - K ** 2.2) * (1 + .20 * np.sin(A * 4 + K * 6 + ph[2]) * K) + h * .10 * np.sin(A * 11 + K * 9 + ph[3]) * np.sin(np.pi * K) + h * .07 * np.sin(A * 5 - K * 17 + ph[4]) * np.sin(np.pi * K); yy = np.maximum(yy, .012); v = np.r_[[[0, h, 0]], np.stack([np.sin(A) * rr, yy, np.cos(A) * rr], 2).reshape(-1, 3)]; ab = np.r_[[0], (K * r * 1.15).ravel()]; uv = np.stack([np.r_[[0], A.ravel()] * r * 5.0, ab * 9.5], 1)
        t = [(0, 1 + i, 1 + (i + 1) % n) for i in range(n)]; [t.extend([(1 + j * n + i, 1 + (j + 1) * n + i, 1 + (j + 1) * n + (i + 1) % n), (1 + j * n + i, 1 + (j + 1) * n + (i + 1) % n, 1 + j * n + (i + 1) % n)]) for j in range(m - 2) for i in range(n)]
        U1 = np.stack([v[:, 0] * 11, v[:, 2] * 11], 1); U1[:, 0] = np.round(U1[:, 0] * 900) / 900
        with s.a((x, y, z)):
            s.add(v * [.985, .96, .985], t, uv, UNI, hx(c) * .50 + .03, doux=True); s.add(v, t, U1, FILET, hx(c) * .95, brut=True, doux=True); s.add(v * [1.015, 1.0, 1.015] + [0, .022, 0], t, U1[:, ::-1] * .93 + .4, FILET, hx(c) * 1.22 + .05, brut=True, doux=True)
            H = lambda a, u: float(np.interp(u, np.linspace(0, 1, m), np.r_[h, yy[:, int(a / 6.2832 * n) % n]])) + .045; RR = lambda a, u: r * u * (1 + .13 * np.sin(a * 3 + ph[0]) + .06 * np.sin(a * 7 + ph[1])); a = np.linspace(.4, 11.4, 90); k = np.linspace(.12, 1.02, 90); P = [(np.sin(q) * RR(q, u), H(q, u), np.cos(q) * RR(q, u)) for q, u in zip(a, k)]; s.tube(P, .015, CORDE, '#fff3d0', 6); [s.bouee(*(np.array(P[i]) + [0, .03, 0]), .055, '#ff8a45', '#ffb27a', rx(1.35) @ rz(a[i])) for i in range(7, 90, 8)]
    def table(s, x, z, parasol=None):
        s.tour([(0, .72), (.36, .72), (.37, .735), (.36, .75), (0, .75)], UNI, '#f7f4ec', 20, (x, 0, z)); s.tour([(0, 0), (.22, 0), (.22, .02), (.03, .05), (.025, .72)], METAL, NO, 12, (x, 0, z))
        for a in (.4, 2.5, 4.6):
            with s.a((x + np.sin(a) * .74, 0, z + np.cos(a) * .74), ry(a)): s.boite((0, .45, 0), (.40, .03, .40), UNI, '#e8412c', b=.012); [s.tube([(p, 0, q * 1.06), (p, .45, q)], .013, METAL, NO, 5) for p in (-.17, .17) for q in (-.17, .17)]; s.tube([(-.18, .45, .18), (-.19, .80, .24), (0, .90, .26), (.19, .80, .24), (.18, .45, .18)], .015, METAL, NO, 5); [s.boite((0, y, .23), (.34, .06, .015), UNI, '#e8412c', b=.004) for y in (.62, .74)]
        for q in ((.12, .1), (-.14, -.05)): s.tour([(0, .755), (.05, .755), (.055, .765), (.02, .77), (.03, .80), (.038, .84), (.030, .84), (.0, .80)], UNI, BL, 10, (x + q[0], 0, z + q[1]))
        if parasol:
            n = 8; s.tube([(x, .75, z), (x, 2.55, z)], .020, BOIS, '#e8c79a', 6); s.tour([(0, 0), (.03, .02), (0, .10)], UNI, BL, 8, (x, 2.55, z))
            for i in range(n):
                a0, a1 = i * 2 * np.pi / n, (i + 1) * 2 * np.pi / n; am = (a0 + a1) / 2; ti = parasol[i % 2]; Q = lambda a, r, y: (x + np.sin(a) * r, y, z + np.cos(a) * r); R_ = 1.30; v = [Q(a0, 0, 2.52), Q(a0, R_ * .55, 2.36), Q(am, R_ * .53, 2.33), Q(a1, R_ * .55, 2.36), Q(a0, R_, 2.08), Q(am, R_ * .955, 2.05), Q(a1, R_, 2.08), Q(a0, R_ * 1.0, 1.94), Q(am, R_ * .96, 1.89), Q(a1, R_, 1.94)]; t = [(0, 1, 2), (0, 2, 3), (1, 4, 5), (1, 5, 2), (2, 5, 6), (2, 6, 3), (4, 7, 8), (4, 8, 5), (5, 8, 9), (5, 9, 6)]; uv = np.array(v)[:, [0, 2]]; vv = np.array([0, 0, 0, 0, .2, .2, .2, .6, .8, .6]); s.add(v, t, uv, TISSU, ti, vent=vv); s.add(np.array(v) - [0, .01, 0], [q[::-1] for q in t], uv, TISSU, hx(ti) * .82, vent=vv)
    def guirlande(s, a, b, creux, n, pal=('#ffc527', '#e8412c', BL, '#2f8fc4', '#1b3568'), form=0):
        p = s.corde(a, b, creux, .010, '#f7f1e0', max(10, n), .25, UNI); a, b = V(*a), V(*b); d = (b - a); d[1] = 0; d /= np.linalg.norm(d)
        for i in range(n):
            t = (i + .5) / n; q = a * (1 - t) + b * t; q[1] -= creux * 4 * t * (1 - t); w, h = .15, .30; v = [q - d * w, q + d * w, q + V(0, -h, 0)] if form == 0 else [q - d * w, q + d * w, q + d * w - V(0, h, 0), q - V(0, h * .72, 0), q - d * w - V(0, h, 0)]; tr = [(0, 2, 1)] if form == 0 else [(0, 4, 3), (0, 3, 1), (1, 3, 2)]; vv = np.array([.25 * np.sin(np.pi * t)] * 2 + [1.] * (len(v) - 2)); c = pal[i % len(pal)]; s.add(v, tr, np.array(v)[:, [0, 1]], TISSU, c, vent=vv); s.add(v, [k[::-1] for k in tr], np.array(v)[:, [0, 1]], TISSU, c, vent=vv)
    def rocher(s, c, r, k=(1, .8, 1), n=3, lay=ROCHE, t=BL):
        import bpy, bmesh; bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=n, radius=1); v = np.array([q.co[:] for q in bm.verts]); f = np.array([[q.index for q in x.verts] for x in bm.faces]); bm.free(); ph = s.r.rand(9) * 6; d = 1 + .20 * np.sin(v[:, 0] * 2.3 + ph[0]) * np.sin(v[:, 1] * 2.1 + ph[1]) + .13 * np.sin(v[:, 2] * 4.1 + ph[2] + v[:, 0] * 3) + .06 * np.sin(v[:, 1] * 9 + ph[3] + v[:, 2] * 5); q = np.round(v * d[:, None] * 3.2) / 3.2 * .35 + v * d[:, None] * .65; v = q * r * k; A, B, C_ = v[f[:, 0]], v[f[:, 1]], v[f[:, 2]]; nn = np.cross(B - A, C_ - A); nn /= np.linalg.norm(nn, axis=1, keepdims=True); w = v[f.ravel()]; m = np.repeat(np.abs(nn), 3, 0); a = m.argmax(1); uv = np.where((a == 1)[:, None], w[:, [0, 2]], np.where((a == 0)[:, None], w[:, [2, 1]], w[:, [0, 1]])); vn = np.zeros_like(v); [np.add.at(vn, f[:, i], nn) for i in range(3)]; vn /= np.linalg.norm(vn, axis=1, keepdims=True); no = vn[f.ravel()] * .6 + np.repeat(nn, 3, 0) * .4; no /= np.linalg.norm(no, axis=1, keepdims=True)
        with s.a(c): s.add(w, np.arange(len(w)).reshape(-1, 3), uv + s.r.rand(2) * 5, lay, t, n=no)
    def pin(s, x, y, z, h=6, pen=.25, ech=1.):
        p = [(x + pen * h * t ** 1.6, y + h * t, z + .06 * h * np.sin(t * 4)) for t in np.linspace(0, 1, 9)]; s.tube(p, np.linspace(.20, .07, 9) * ech, BOIS, '#c98a62', 8); top = V(*p[-1])
        for k in range(6): a = k * 1.05 + s.r.rand(); q = top + V(np.sin(a) * h * .22, -.10 * h * (k % 3) * .6 + .1, np.cos(a) * h * .20); b = V(*p[5 + k % 3]); s.tube([b, (b + q) / 2 + V(0, .12, 0), q], np.linspace(.06, .025, 3) * ech, BOIS, '#c98a62', 5); [s.touffe(q + s.r.normal(size=3) * [.42, .13, .42] * h * .24, s.r.uniform(.55, .85) * ech * h / 5.5, (s.r.normal() * .6, 1, s.r.normal() * .6 + .2), 5, .7) for _ in range(13)]
    # ---------- bateaux : coque lissée sur des couples
    def coque(s, L, B, H, c, c2, c3, nom=None, tq=.75, gr=1, pont='#e0bd90', liston='#d9a86a'):
        """c : bordé, c2 : liseré, c3 : œuvres vives ; ligne de flottaison à y = 0"""
        s.grp = gr; n = 30; t = np.linspace(0, 1, n + 1); b = B / 2 * np.where(t < .55, 1 - .22 * ((.55 - t) / .55) ** 2, np.sqrt(np.maximum(1 - ((t - .55) / .45) ** 2.3, 0))); sh = H * (.78 + .55 * np.maximum(t - .35, 0) ** 1.8 * 1.9 + .10 * np.maximum(.35 - t, 0)); ke = -tq * (1 - .75 * np.maximum((t - .72) / .28, 0) ** 2)
        def P(i, u): # u 0 quille -> 1 livet
            y = ke[i] + (sh[i] - ke[i]) * u; w = b[i] * np.sin(np.pi / 2 * min(1, u * 1.18 + .02)) ** (.75 + .9 * t[i] ** 3) * (1 + .10 * max(0, u - .7) * t[i] * 3); return (L * (t[i] - .5) + L * .085 * u ** 1.4 * t[i] ** 5 - L * .03 * (1 - u) * t[i] ** 4, y, w)
        def yb(i, y): return np.clip((y - ke[i]) / (sh[i] - ke[i]), 0, 1)
        lims = [lambda i: 0., lambda i: yb(i, .05), lambda i: yb(i, .13), lambda i: .90, lambda i: 1.]; tin = [c3, BL, c, c2]
        for k in range(4):
            m = [5, 1, 5, 1][k]
            for sg in (1, -1):
                v = np.array([[P(i, lims[k](i) + (lims[k + 1](i) - lims[k](i)) * j / m) for j in range(m + 1)] for i in range(n + 1)]); v[..., 2] *= sg; N_ = np.cross(np.gradient(v, axis=0), np.gradient(v, axis=1) if m > 0 else 0) * sg; N_ /= np.maximum(np.linalg.norm(N_, axis=2, keepdims=True), 1e-9); q = np.arange((n + 1) * (m + 1)).reshape(n + 1, m + 1); a, b_, c_, d = q[:-1, :-1].ravel(), q[1:, :-1].ravel(), q[1:, 1:].ravel(), q[:-1, 1:].ravel(); tr = np.r_[np.c_[a, b_, c_], np.c_[a, c_, d]]; tr = tr if sg > 0 else tr[:, ::-1]; w = v.reshape(-1, 3); s.add(w, tr, w[:, :2] * [1, 1], PEINT if k == 2 else UNI, tin[k], n=N_.reshape(-1, 3))
        # tableau arrière, pavois intérieur, pont, liston
        m = 8; v = np.array([P(0, j / m) for j in range(m + 1)]); w = np.r_[v, v * [1, 1, -1]]; tr = []; [tr.extend([(j, j + 1, m + 1 + j + 1), (j, m + 2 + j, m + 1 + j)]) for j in range(m)]; s.add(w, tr, w[:, [2, 1]], PEINT, c); dp = sh - .34 * H / 1.3; dp = np.maximum(dp, .12); I = np.arange(0, n, 1)
        for sg in (1, -1): a = np.array([P(i, 1.) for i in range(n + 1)]) * [1, 1, sg]; e = a.copy(); e[:, 1] = dp; e[:, 2] = sg * np.maximum(np.abs(a[:, 2]) - .05, 0); q = np.r_[a - [0, 0, 0] + np.c_[0 * t, 0 * t, -sg * np.minimum(.05, np.abs(a[:, 2]))], e]; k = n + 1; tr = []; [tr.extend([(i, i + 1, k + i + 1), (i, k + i + 1, k + i)]) for i in range(n)]; s.add(q, tr if sg < 0 else [z[::-1] for z in tr], q[:, :2], UNI, '#f4efe2'); s.tube(a + [0, .015, 0], .045, BOIS, liston, 6); s.tube(np.array([P(i, .90) for i in range(n + 1)]) * [1, 1, sg] + [0, 0, sg * .012], .026, UNI, liston, 5)
        a = np.array([P(i, 1.) for i in range(n + 1)]); q = np.r_[np.c_[a[:, 0], dp, np.maximum(a[:, 2] - .04, 0)], np.c_[a[:, 0], dp, -np.maximum(a[:, 2] - .04, 0)]]; k = n + 1; tr = []; [tr.extend([(i, i + 1, k + i + 1), (i, k + i + 1, k + i)]) for i in range(n)]; s.add(q, tr, q[:, [2, 0]], BOIS, pont); s.tube([P(0, 1.), V(*P(0, 1.)) * [1, 1, -1]], .045, BOIS, liston, 6)
        if nom is not None:
            for sg in (1, -1): i0, i1 = 20, 26; A_, B_ = V(*P(i0, .70)) * [1, 1, sg], V(*P(i1, .70)) * [1, 1, sg]; hh = np.linalg.norm(B_ - A_) / 12 * 1.15 * 2.2; o = V(0, 0, sg * .035); y = V(0, hh / 2, 0); kk = nom * 64; uv = (.30, 1 - (kk + 56) / 768, .70, 1 - (kk + 8) / 768); s.quad(*( (A_ + o - y, B_ + o - y, B_ + o + y, A_ + o + y) if sg > 0 else (B_ + o - y, A_ + o - y, A_ + o + y, B_ + o + y)), ENSEIGNE, uv=uv)
        s.grp = gr; return dict(P=P, sh=sh, dp=dp, t=t, b=b, L=L)
    def chalutier(s, x, z, yaw, gr=1, c='#1f4f8f', c3='#b8322a', L=10.5, nom=7):
        with s.a((x, -1.5, z), ry(yaw)):
            k = s.coque(L, 3.5, 1.45, c, '#ffc527', c3, nom, gr=gr); y = k['dp'][8]
            with s.a((-L * .16, y, 0)):
                s.boite((0, .55, 0), (2.5, 1.1, 2.0), PEINT, '#fbf8ee', b=.05); s.boite((.10, 1.62, 0), (1.9, 1.10, 1.8), PEINT, '#fbf8ee', b=.05); s.boite((.12, 2.24, 0), (2.4, .12, 2.15), PEINT, '#e8412c', b=.04); s.boite((0, 1.12, 0), (2.6, .07, 2.1), PEINT, c, b=.02)
                for q in (-.55, 0, .55): s.quad((1.056, 1.45, q + .24), (1.056, 1.45, q - .24), (1.056, 2.02, q - .24), (1.056, 2.02, q + .24), VERRE, uv=(1, .1, 2, .9)); s.boite((1.05, 1.735, q), (.03, .66, .57), UNI, c, b=0, faces='X') if False else None
                for sg in (1, -1):
                    for q in (-.35, .45): a_, b_ = (q - .30, q + .30) if sg > 0 else (q + .30, q - .30); s.quad((a_, 1.45, sg * .906), (b_, 1.45, sg * .906), (b_, 2.02, sg * .906), (a_, 2.02, sg * .906), VERRE, uv=(2, .1, 3, .9)); s.tour([(.13, -.03), (.17, -.03), (.17, .03), (.13, .03)], METAL, '#d8b45a', 12, (q, .62, 0)) if False else None
                    s.tour([(.0, 0), (.055, 0), (.045, .16), (0, .17)], LAMPE, '#ff5a4a' if sg > 0 else '#59e08a', 8, (.7, 2.30, sg * .8))
                s.tube([(-.6, 2.3, 0), (-.62, 4.9, 0)], [.06, .035], BOIS, '#f0c98f', 7); s.tube([(-.6, 3.0, 0), (-3.2, 4.2, 0)], [.05, .03], BOIS, '#f0c98f', 6); s.tube([(-.75, 3.95, -.6), (-.62, 4.0, 0), (-.75, 3.95, .6)], .02, METAL, BL, 5); s.tour([(0, 0), (.09, .02), (.09, .16), (0, .2)], LAMPE, BL, 8, (-.62, 4.9, 0)); s.tour([(.0, 0), (.16, 0), (.16, .7), (.19, .72), (.19, .80), (.12, .80)], METAL, NO, 10, (-.95, 2.28, .55)); s.bouee(.35, 1.62, 1.0, .01) if False else None
                a = np.linspace(0, 6.283, 15); [s.tube([(.05 + np.sin(q0) * .23, .62 + np.cos(q0) * .23, sg * 1.03) for q0 in a], .055, UNI, '#ff6a2b', 6) for sg in (1, -1)]
            m = V(-L * .16 - .62, y + 4.85, 0); bow = V(*k['P'](29, 1.)); st_ = V(*k['P'](0, 1.)); [s.corde(m, bow * [1, 1, 0] + [-.1, .1, 0], .10, .011, '#e8e2d0', 8), s.corde(m, st_ * [1, 1, .8], .05, .011, '#e8e2d0', 8), s.corde(m, st_ * [1, 1, -.8], .05, .011, '#e8e2d0', 8)]; s.guirlande(m + [0, -.1, 0], bow * [1, 1, 0] + [-.15, .15, 0], .15, 13)
            s.tour([(.0, -.9), (.34, -.9), (.34, -.84), (.20, -.82), (.20, .82), (.34, .84), (.34, .9), (0, .9)], METAL, '#e8b64a', 14) if False else None
            with s.a((-L * .40, k['dp'][3] + .42, 0), rx(np.pi / 2)): s.tour([(.0, -.8), (.36, -.8), (.36, -.74), (.17, -.72)], METAL, '#e8b64a', 14); s.tour([(.17, .72), (.36, .74), (.36, .8), (0, .8)], METAL, '#e8b64a', 14); s.tour([(.27, -.70), (.30, -.3), (.28, .1), (.31, .4), (.27, .70)], UNI, '#2c8f8a', 14)
            for q in ((2.2, .5), (2.6, -.4), (1.9, -.6)): s.casier(q[0], k['dp'][20], q[1], .3 * q[1])
            s.glene(1.4, k['dp'][18], .7, .22); [s.bouee(-L * .30 + i * 1.25, .62, 1.80 - .02 * i * i, .16, ('#ff6a2b', '#ffc527')[i % 2]) for i in range(5)]; [s.tube([(-L * .30 + i * 1.25, .80, 1.80 - .02 * i * i), (-L * .30 + i * 1.25, 1.15, 1.70 - .02 * i * i)], .010, CORDE, BL, 4) for i in range(5)]
        s.grp = 0
    def voilier(s, x, z, yaw, gr=2, c='#c8452f'):
        L = 6.0
        with s.a((x, -1.5, z), ry(yaw)):
            k = s.coque(L, 2.05, .95, c, BL, '#22345c', None, .5, gr); m = V(.35, 0, 0); s.tube([m + [0, .2, 0], m + [0, 6.3, 0]], [.065, .035], BOIS, '#f0c98f', 8); s.tube([m + [-.1, 1.35, 0], m + [-3.0, 1.55, 0]], .035, BOIS, '#f0c98f', 6); a, b, c_, d = m + [-.10, 1.45, .02], m + [-2.95, 1.65, .10], m + [-1.7, 5.7, .22], m + [-.05, 4.3, .05]; n = 9; v, uv, vv = [], [], []
            for j in range(n + 1):
                for i in range(n + 1): u, w = i / n, j / n; p = (a * (1 - u) + b * u) * (1 - w) + (d * (1 - u) + c_ * u) * w; p = p + V(0, 0, .42 * np.sin(np.pi * u) * np.sin(np.pi * min(1, w * .9 + .1))); v.append(p); uv.append((p[0], p[1])); vv.append(.12 * np.sin(np.pi * u))
            q = np.arange((n + 1) ** 2).reshape(n + 1, n + 1); A_, B_, C__, D_ = q[:-1, :-1].ravel(), q[:-1, 1:].ravel(), q[1:, 1:].ravel(), q[1:, :-1].ravel(); t = np.r_[np.c_[A_, B_, C__], np.c_[A_, C__, D_]]; s.add(v, t[:, ::-1], uv, TISSU, '#d9683c', vent=np.array(vv), doux=True); s.add(v, t, uv, TISSU, '#c85a34', vent=np.array(vv), doux=True); s.tube([d, c_ + [-.15, .1, 0]], .032, BOIS, '#f0c98f', 6); bow = V(*k['P'](29, 1.)) * [1, 1, 0]; s.corde(m + [0, 6.1, 0], bow, .06, .009, '#f7f1e0', 6); s.boite((-.9, k['dp'][10] + .22, 0), (.3, .05, 1.6), BOIS, '#e8c79a', b=.01, vert=2); s.boite((-2.0, k['dp'][5] + .22, 0), (.4, .05, 1.5), BOIS, '#e8c79a', b=.01, vert=2); s.glene(1.5, k['dp'][22], 0, .18)
        s.grp = 0
    def annexe(s, x, z, yaw, gr=3, c='#ffc527'):
        with s.a((x, -1.5, z), ry(yaw)):
            k = s.coque(3.7, 1.45, .62, c, NO, '#f7f1e0', None, .28, gr, pont='#e8c79a'); [s.boite((q, .40, 0), (.24, .035, 1.25 - .3 * (q > .5)), BOIS, '#d8a872', b=.008, vert=2) for q in (-1.0, -.1, .85)]
            for sg in (-1, 1): s.tube([(-1.3, .52, sg * .25), (.9, .50, sg * .38)], .018, BOIS, '#f0c98f', 6); s.boite((1.1, .50, sg * .40), (.5, .015, .12), BOIS, '#f0c98f', ry(-.05 * sg), b=.004, vert=0)
        s.grp = 0
def terrain(x, z):
    """relief de l'arrière-pays, des deux pointes et de la plage"""
    S = lambda a, b, t: (lambda q: q * q * (3 - 2 * q))(np.clip((t - a) / (b - a), 0, 1)); n = .55 * np.sin(x * .13 + 1) * np.sin(z * .17) + .35 * np.sin(x * .31 + z * .23) + .18 * np.sin(x * .7 - z * .5 + 2)
    arr = 4.15 + 9.5 * S(-21, -58, z) + n * S(-21, -30, z) * 1.6; back = S(-13.5, -14.6, z); r1 = np.hypot((x - 66) / 27, (z + 6) / 25); r2 = np.hypot((x + 70) / 26, (z + 12) / 24); c1 = 12.5 * S(1.06, .62, r1 + .05 * n) + n * S(1, .5, r1); c2 = 10.5 * S(1.06, .60, r2 + .05 * n) + n * S(1, .5, r2); fo = -4.2; pl = fo + 5.2 * S(16, -9, z + .12 * np.abs(x)) ; h = np.where(np.abs(x) < 37.5, np.where(z < -13.6, fo + (arr - fo) * back, fo), np.maximum(np.maximum(fo + (arr - fo) * S(-8, -17, z), pl), np.maximum(fo + (c1 - fo) * S(1.12, .92, r1), fo + (c2 - fo) * S(1.12, .92, r2)))); return h
def scene():
    g = Port(11); r = g.r
    # quai : dalles, couronnement, mur, échelles, pneus, anneaux
    g.quad((-37, 0, 8), (37, 0, 8), (37, 0, -6.6), (-37, 0, -6.6), DALLE, nu=74, nv=14, uv0=(0, 0)); x = -37.
    while x < 37: l = min(r.uniform(.9, 1.45), 37 - x); l > .25 and g.boite((x + l / 2, -.13, 7.86), (l - .012, .33, .62), GRANIT, np.ones(3) * r.uniform(.96, 1.10), b=.028); x += l
    for i, (y0, y1, t) in enumerate(((-3.6, -1.75, '#6f8a62'), (-1.75, -1.35, '#93a06e'), (-1.35, -.95, '#c9c39c'), (-.95, -.28, BL))): g.quad((-37, y0, 8.05), (37, y0, 8.05), (37, y1, 8.05), (-37, y1, 8.05), GRANIT, t, uv0=(0, y0), nu=60)
    for x in (-24, -11.5, 9.5): [g.tube([(x + q, .35, 7.7), (x + q, .38, 8.0), (x + q, .10, 8.16), (x + q, -2.4, 8.16)], .024, METAL, '#c9773c', 6) for q in (-.22, .22)]; [g.tube([(x - .22, -.15 - i * .28, 8.16), (x + .22, -.15 - i * .28, 8.16)], .018, METAL, '#c9773c', 5) for i in range(8)]
    for x in (-27.5, -20.5, -17.4, -8.2, -4.4, 3.2, 6.4): a = np.linspace(0, 6.283, 15); g.tube([(x + np.sin(q) * .30, -.72 + np.cos(q) * .30, 8.18) for q in a], .11, UNI, '#3a3f52', 8); [g.tube([(x + q * .12, -.45, 8.16), (x + q * .05, .06, 8.12)], .012, CORDE, BL, 4) for q in (-1, 1)]
    for x in (-29.5, -22.4, -15.4, -9.6, -3.2, 2.2, 8.4): g.bitte(x, 7.35)
    # trottoir
    x = -37.
    while x < 36.9: l = min(r.uniform(.9, 1.4), 37 - x); (l > .3 and not -3.4 < x + l / 2 < 1.6) and g.boite((x + l / 2, .04, -5.55), (l - .01, .19, .26), GRANIT, np.ones(3) * r.uniform(.98, 1.12), b=.022, faces='xXYzZ'); x += l
    for a, b in ((-37, -3.3), (1.5, 37)): g.quad((a, .12, -5.68), (b, .12, -5.68), (b, .12, -7.4), (a, .12, -7.4), DALLE, '#fff3e2', nu=30, uv0=(.4, .7))
    # rangée du quai
    M = g.maison; z = -6.75
    M(-35.2, z, 7.4, 6.4, 2, '#fffdf6', '#2a5ea8', boutique=('#1f4384', 3, ('#ffc527', '#1f4384'), .5), lucarnes=2, chem=(1, 0)); M(-27.5, z - .35, 6.2, 6.6, 3, '#ffe9b8', '#2f8f9c', boutique=('#f3ead6', 6, None, .5), lucarnes=1, fl=4); M(-21.0, z, 5.5, 6.2, 2, '#ffffff', '#c8452f', boutique=('#b8322a', 1, ('#e8412c', '#fff6e4'), .7), lucarnes=1, chem=(0, 1), fl=1)
    M(-15.2, z - .2, 6.8, 6.5, 3, '#ffd9cc', '#3f8f6a', boutique=('#f2b93c', 5, ('#ffffff', '#f2b93c'), .28), lucarnes=1, chem=(1, 1), fl=4); M(-8.1, z + .1, 4.3, 6.2, 2, BL, '#2f7fc4', pierre=True, lucarnes=1, chem=(0, 1), fl=3, porte='#2f7fc4', portex=0)
    M(1.9, z, 6.6, 6.5, 3, '#fff8ea', '#1f4f8f', boutique=('#1d3a6b', 0, ('#1d3a6b', '#fff6e4'), .5), lucarnes=1, chem=(1, 0), fl=4); M(8.8, z - .15, 5.3, 6.2, 2, '#ffd98a', '#24706e', boutique=('#dff0f2', 2, ('#2f8fc4', '#ffffff'), .75), lucarnes=1, chem=(0, 1)); M(14.4, z, 6.3, 6.4, 2, '#ffffff', '#38a3a5', boutique=('#245c4b', 4, None, .3), lucarnes=2, chem=(1, 1), fl=1)
    M(21.0, z - .3, 5.7, 6.4, 3, '#cfe6f5', '#ffffff', lucarnes=1, chem=(0, 1), fl=4, porte='#e8412c', portex=0); M(27.0, z, 8.2, 6.4, 2, BL, '#e8412c', pierre=True, lucarnes=2, chem=(1, 1), fl=1, porte='#e8412c')
    # escalier du bourg ; limons et massifs entre l'escalier et les maisons
    for x0, x1 in ((-3.9, -2.86), (1.16, 2.05)): v = [(x0, 0, -6.3), (x1, 0, -6.3), (x1, .55, -6.3), (x0, .55, -6.3), (x0, 4.75, -14.3), (x1, 4.75, -14.3), (x0, 0, -14.3), (x1, 0, -14.3)]; uvf = lambda ax: np.array(v)[:, ax]; g.add(v, [(0, 1, 2), (0, 2, 3)], uvf([0, 1]), GRANIT); g.add(v, [(3, 2, 5), (3, 5, 4)], uvf([0, 2]), GRANIT, '#fff3e2'); g.add(v, [(1, 7, 5), (1, 5, 2), (6, 0, 3), (6, 3, 4)], uvf([2, 1]), GRANIT)
    for x, z, k in ((-3.35, -6.5, 1), (1.58, -6.6, 3), (-3.4, -8.6, 2), (1.6, -8.8, 1), (-3.3, -11.2, 3), (1.6, -11.0, 2)): g.buisson((x, .55 + 4.2 * (-6.3 - z) / 8., z), .42, k)
    n = 26
    for i in range(n): g.boite((-.85, 4.16 * (i + .5) / n - .1, -6.5 - 7.8 * (i + .5) / n), (4.1, 4.16 / n + .2, 7.8 / n + .06), GRANIT, np.ones(3) * r.uniform(1., 1.12), b=.018, faces='xXYZ')
    for q in (-2.98, 1.28):
        g.boite((q, 2.2, -10.4), (.34, .5, 9.0), GRANIT, BL, rx(np.arctan2(4.16, 7.8)), b=.03) if False else None; v = [(q, 0, -6.4), (q, 4.6, -14.6)]; g.tube([(q, .95, -6.5), (q, 5.1, -14.3)], .028, METAL, NO, 7); [g.tube([(q, 4.16 * k / 9, -6.6 - 7.7 * k / 9), (q, .95 + 4.15 * k / 9, -6.6 - 7.7 * k / 9)], .020, METAL, NO, 6) for k in range(10)]
    g.guirlande((-2.9, 5.4, -7.0), (1.6, 5.2, -7.2), .45, 9); g.guirlande((-2.9, 6.2, -10.0), (1.6, 6.3, -10.4), .4, 9)
    # linge entre deux maisons
    g.corde((-3.7, 4.3, -8.6), (1.9, 4.5, -8.8), .25, .010, BL, 12, .1, UNI)
    for i, (w, h, c) in enumerate(((.7, .9, '#ffffff'), (.5, .6, '#ff9d7a'), (.8, 1.0, '#a9d8ee'), (.45, .55, '#ffc527'), (.7, .85, '#ffffff'))):
        x0 = -3.0 + i * .95; g.quad((x0, 4.12 - h, -8.70), (x0 + w, 4.12 - h, -8.70), (x0 + w, 4.12, -8.70), (x0, 4.12, -8.70), TISSU, c, nu=3, nv=3, vent=np.repeat(np.linspace(1, 0, 4), 4)); g.quad((x0 + w, 4.12 - h, -8.71), (x0, 4.12 - h, -8.71), (x0, 4.12, -8.71), (x0 + w, 4.12, -8.71), TISSU, hx(c) * .85, nu=3, nv=3, vent=np.repeat(np.linspace(1, 0, 4), 4))
    # rue haute, murets, bourg
    g.quad((-44, 4.18, -14.2), (44, 4.18, -14.2), (44, 4.18, -20.5), (-44, 4.18, -20.5), DALLE, '#fff0d8', nu=44, nv=3); g.quad((-37.4, -.1, -14.3), (37.4, -.1, -14.3), (37.4, 4.2, -14.3), (-37.4, 4.2, -14.3), GRANIT, nu=30, nv=2)
    pal = ['#fffdf6', '#ffe9b8', '#ffd9cc', '#ffffff', '#e8f1f7', '#fff3d2']; vol = ['#2a5ea8', '#c8452f', '#3f8f6a', '#2f8f9c', '#7a5aa8', '#e8b64a']
    for i, (x, z, w, niv, yw) in enumerate(((-40, -21, 6.5, 2, .10), (-32, -22, 6, 2, 0), (-24.6, -21.6, 6.4, 2, -.05), (-16.8, -23, 5.6, 2, .06), (-10.6, -21.4, 5.2, 2, 0), (5.2, -21.6, 6, 2, -.04), (12.2, -22.6, 6.4, 2, .05), (20, -21.4, 5.8, 2, 0), (27.4, -22.4, 6.6, 2, .06), (35.4, -21.4, 6, 2, -.12), (-36, -35, 6, 2, .1), (-26, -37, 6.4, 2, 0), (-17, -36, 5.8, 2, .1), (15, -36, 6, 2, -.05), (25, -37, 6.6, 2, .06), (34, -34, 6, 2, -.1), (44, -30, 6, 2, -.3))): M(x, z, w, 6., niv, pal[i % 6], vol[(i * 5 + 2) % 6], yaw=yw, y=float(terrain(np.array(x + 3.), np.array(z - 1.))) - .35, loin=True, pierre=i % 5 == 2, chem=(i % 2, 1), porte=vol[(i + 3) % 6], portex=0)
    # église
    with g.a((-.9, float(terrain(np.array(0.), np.array(-34.))) - .2, -33)):
        g.mur(5.2, 13.5, [(-.9, 0, 1.8, 3.2), (-1.25, 9.3, .95, 2.7), (.30, 9.3, .95, 2.7)], GRANIT, '#fff3e2', .5, x0=-2.6); [((lambda c, a: g.a(c, ry(a)))((q * 2.6, 0, -2.6 + q * 2.6 * 1), q * np.pi / 2)) and None for q in ()]
        def abat(x): # baie du clocher : abat-sons en ardoise, arc et appui
            [g.boite((x, 9.45 + k * .34, -.22), (.95, .035, .34), PEINT, '#6a7fa8', rx(.62), b=0) for k in range(8)]; g.quad((x - .47, 9.3, -.46), (x + .47, 9.3, -.46), (x + .47, 12, -.46), (x - .47, 12, -.46), UNI, '#27304a'); g.boite((x, 9.22, .05), (1.2, .16, .26), GRANIT, BL, b=.03); [g.boite((x + q * .56, 10.65, .03), (.17, 2.7, .14), GRANIT, BL, b=.02) for q in (-1, 1)]; g.boite((x - .30, 12.22, .03), (.78, .17, .14), GRANIT, BL, rz(.62), b=.02); g.boite((x + .30, 12.22, .03), (.78, .17, .14), GRANIT, BL, rz(-.62), b=.02)
        abat(-.775); abat(.775)
        with g.a((0, 7.0, .02), rx(np.pi / 2)): # horloge
            g.tour([(1.18, 0), (1.18, .16), (1.02, .20), (1.00, .10)], GRANIT, BL, 40); g.tour([(1.02, .08), (0, .08)], UNI, '#fffaf0', 40, lisse=False); g.tour([(1.0, .085), (1.0, .11), (.95, .11), (.95, .085)], METAL, '#d8a53a', 40)
            for k in range(12):
                a = k * np.pi / 6; q = .80; g.boite((np.sin(a) * q, .09, -np.cos(a) * q), (.05 if k % 3 else .08, .02, .15 if k % 3 else .24), UNI, '#1c2b52', ry(-a), b=0)
            for a, l, w in ((np.radians(305), .50, .09), (np.radians(60), .74, .06)): g.boite((np.sin(a) * l * .42, .105, -np.cos(a) * l * .42), (w, .02, l), UNI, '#1c2b52', ry(-a), b=.004)
            g.tour([(.07, .09), (.07, .14), (0, .15)], METAL, '#d8a53a', 14)
        for yb in (4.4, 8.75): g.boite((0, yb, -2.6), (5.5, .22, 5.5), GRANIT, '#fff3e2', b=.05)
        for a, c in ((np.pi / 2, (2.6, 0, 0)), (-np.pi / 2, (-2.6, 0, -5.2)), (np.pi, (2.6, 0, -5.2))):
            with g.a(c, ry(a)): g.mur(5.2, 13.5, [(1.35, 9.3, .95, 2.7), (2.90, 9.3, .95, 2.7)], GRANIT, '#fff3e2', .5); abat(1.825); abat(3.375)
        for sx in (-2.6, 2.6):
            for sz in (0, -5.2): g.boite((sx, 6.8, sz), (.8, 13.6, .8), GRANIT, BL, b=.05); g.tour([(.55, 13.6), (.5, 14.2), (.0, 16.4)], GRANIT, BL, 8, (sx, 0, sz), lisse=False)
        g.boite((0, 13.6, -2.6), (6.0, .4, 6.0), GRANIT, '#fff3e2', b=.06); g.tour([(3.3, 13.8), (2.5, 15.6), (1.2, 21.0), (.12, 26.4), (0, 26.6)], ARDOISE, BL, 8, (0, 0, -2.6), lisse=False, a0=np.pi / 8); g.tube([(0, 26.4, -2.6), (0, 28.0, -2.6)], .05, METAL, '#e8b64a', 6); g.tube([(-.4, 27.3, -2.6), (.4, 27.3, -2.6)], .04, METAL, '#e8b64a', 6); g.boite((0, 1.6, -.3), (1.8, 3.2, .1), PEINT, '#7a3b2a', b=.02); g.tour([(.72, -.02), (.80, 0), (.72, .02)], GRANIT, BL, 20, (0, 0, 0)) if False else None
        with g.a((-3.4, 0, -5.4)): g.mur(6.8, 6.2, [], GRANIT, BL, .3); g.toit(6.8, 15, 6.2, 5.2, loin=True)
        with g.a((-3.4, 0, -20.4), ry(-np.pi / 2)): g.mur(15, 6.2, [], GRANIT, BL, .3)
        with g.a((3.4, 0, -5.4), ry(np.pi / 2)): g.mur(15, 6.2, [], GRANIT, BL, .3)
    # relief
    xs = np.r_[np.linspace(-100, -37.4, 34), np.linspace(-35, 35, 24), np.linspace(37.4, 100, 34)]; zs = np.r_[np.linspace(34, -13.4, 34), np.linspace(-14.4, -80, 30)]; X, Z = np.meshgrid(xs, zs); Y = terrain(X, Z); nx = len(xs); v = np.stack([X, Y, Z], 2).reshape(-1, 3); q = np.arange(len(v)).reshape(len(zs), nx); a, b, c, d = q[:-1, :-1].ravel(), q[:-1, 1:].ravel(), q[1:, 1:].ravel(), q[1:, :-1].ravel(); t = np.r_[np.c_[a, b, c], np.c_[a, c, d]]; m = v[t].mean(1); t = t[(m[:, 1] > -3.4) & ~((np.abs(m[:, 0]) < 37.6) & (m[:, 2] > -20.2))]; gy, gx = np.gradient(Y, zs, xs, edge_order=1); no = np.stack([-gx, np.ones_like(Y), -gy], 2).reshape(-1, 3); no /= np.linalg.norm(no, axis=1, keepdims=True); f = np.cross(v[t[:, 1]] - v[t[:, 0]], v[t[:, 2]] - v[t[:, 0]]); fy = f[:, 1] / np.linalg.norm(f, axis=1); hh = v[t].mean(1)[:, 1]
    for lay, mk in ((ROCHE, fy < .74), (SABLE, (fy >= .74) & (hh < .75)), (HERBE, (fy >= .74) & (hh >= .75))):
        T = t[mk]; idx = T.ravel(); w = v[idx]; fn = np.repeat(np.abs(f[mk]), 3, 0); uv = np.where((fn[:, 0] > fn[:, 2])[:, None], w[:, [2, 1]], w[:, [0, 1]]) if lay == ROCHE else w[:, [0, 2]]; g.add(w, np.arange(len(w)).reshape(-1, 3), uv, lay, BL if lay != ROCHE else '#fff4ea', n=no[idx])
    for i in range(46):
        sg = 1 if i % 2 else -1; a = r.uniform(0, 6.283); cx, cz, R = (66, -6, 27) if sg > 0 else (-70, -12, 26); px, pz = cx + np.sin(a) * R * r.uniform(.98, 1.10), cz + np.cos(a) * R * .93 * r.uniform(.98, 1.1)
        if abs(px) > 39 and pz > -14: g.rocher((px, r.uniform(-2.2, -1.2), pz), r.uniform(.9, 2.6), (1, r.uniform(.6, 1.1), 1), 2)
    for px, pz, q in ((39.5, 9.5, 1.5), (41.5, 7, 1.1), (38.6, 12, 1.0), (-39.6, 10, 1.2), (43.5, 11, 1.7), (40, 4.5, .8)): g.rocher((px, -1.3, pz), q, (1, .75, 1), 3)
    # muret du terrain et massifs d'hortensias
    x = -5.2
    while x < 7.9: l = r.uniform(.6, 1.1); g.boite((36.2, .36, x + l / 2), (.42, .74, l - .01), GRANIT, np.ones(3) * r.uniform(.96, 1.1), b=.03); g.boite((36.2, .78, x + l / 2), (.54, .10, l + .0), GRANIT, '#fff3e2', b=.025); x += l
    for i in range(9): g.buisson((37.3 + r.uniform(-.2, .3), .35, -4.6 + i * 1.45), r.uniform(.62, .85), 1 + i % 3)
    # môle et phare
    g.quad((-37, .55, 44), (-31, .55, 44), (-31, .55, 8), (-37, .55, 8), DALLE, nu=6, nv=36)
    for q, sg in ((-31, 1), (-37, -1)):
        with g.a((q, 0, 44 if sg > 0 else 8), ry(sg * np.pi / 2)): [g.quad((0, y0, 0), (36, y0, 0), (36, y1, 0), (0, y1, 0), GRANIT, t, nu=36) for y0, y1, t in ((-3.6, -1.75, '#6f8a62'), (-1.75, -1.3, '#93a06e'), (-1.3, .55, BL))]
        z = 8.
        while z < 38.5: l = r.uniform(1., 1.6); g.boite((q - sg * .28, .55 if sg > 0 else .95, z + l / 2), (.6, .26 if sg > 0 else 1.0, l - .012), GRANIT, np.ones(3) * r.uniform(.97, 1.1), b=.03, faces='xXYzZ'); z += l
    g.boite((-34, .27, 8.2), (6.4, .54, .5), GRANIT, BL, b=.03); [g.boite((-34, .14 + .18 * i, 7.6 - .32 * (2 - i) + .3), (3, .20, .34), GRANIT, BL, b=.02) for i in range(3)]
    with g.a((-34, 0, 44)):
        g.tour([(7.6, -3.8), (7.0, .2), (7.1, .3), (7.1, .7), (0, .7)], GRANIT, BL, 24, lisse=False); g.tour([(3.0, .7), (2.9, 1.0), (2.55, 1.1), (2.45, 3.2), (2.75, 3.3), (2.75, 3.6), (2.3, 3.65)], GRANIT, '#fff3e2', 8, lisse=False, a0=np.pi / 8)
        hs = [(3.6, 7.0, BL), (7.0, 9.6, '#e8412c'), (9.6, 13.0, BL)]; rad = lambda y: 2.0 - .062 * (y - 3.6) + .30 * np.exp(-(y - 3.6) * .9)
        for a_, b_, c_ in hs: g.tour([(rad(y), y) for y in np.linspace(a_, b_, 7)], CREPI, c_, 24)
        g.tour([(1.42, 13.0), (1.95, 13.25), (2.15, 13.35), (2.15, 13.55), (0, 13.55)], GRANIT, '#fff3e2', 20); [g.tube([(np.sin(a) * 2.05, 13.55, np.cos(a) * 2.05), (np.sin(a) * 2.05, 14.5, np.cos(a) * 2.05)], .022, METAL, NO, 5) for a in np.arange(16) * np.pi / 8]; [g.tube([(np.sin(a) * 2.05, y, np.cos(a) * 2.05) for a in np.linspace(0, 6.2832, 25)], .024, METAL, NO, 5) for y in (14.05, 14.5)]
        g.tour([(1.1, 13.55), (1.1, 14.1), (1.16, 14.15)], METAL, NO, 16); g.tour([(1.05, 14.15), (1.05, 15.7)], VERRE, BL, 12, lisse=False); g.tour([(0, 14.2), (.35, 14.3), (.48, 14.9), (.35, 15.5), (0, 15.6)], LAMPE, BL, 12); [g.tube([(np.sin(a) * 1.07, 14.15, np.cos(a) * 1.07), (np.sin(a) * 1.07, 15.7, np.cos(a) * 1.07)], .03, METAL, NO, 5) for a in np.arange(12) * np.pi / 6]; g.tour([(1.35, 15.7), (1.38, 15.78), (1.05, 16.3), (.55, 16.75), (.22, 16.95), (.20, 17.15), (.26, 17.3), (.12, 17.45), (.03, 17.5), (.02, 18.4), (0, 18.4)], METAL, '#e8412c', 20)
        for y, a in ((5.4, .3), (8.4, .3), (11.2, .3)): rr = rad(y); g.boite((np.sin(a) * rr, y, np.cos(a) * rr), (.62, 1.05, .16), GRANIT, BL, ry(a), b=.03); g.boite((np.sin(a) * (rr + .03), y, np.cos(a) * (rr + .03)), (.36, .78, .14), VERRE, BL, ry(a), b=0)
        with g.a((0, .7, 2.5)): g.boite((0, 1.1, 0), (1.3, 2.3, .35), GRANIT, BL, b=.04); g.boite((0, 1.0, .12), (.9, 2.0, .16), PEINT, '#1f4f8f', b=.02)
    # mobilier du quai
    for x in (-31, -18.6, -6.2, 6.8, 13.2, 35.0): g.lampadaire(x, 6.6 if x < 12 else -4.9)
    L = [(-31, 6.6), (-18.6, 6.6), (-6.2, 6.6), (6.8, 6.6)]
    for a, b in zip(L, L[1:]): g.guirlande((a[0] + .1, 3.55, a[1]), (b[0] - .1, 3.55, b[1]), .75, 21)
    for a, b in (((-18.6, 3.55, 6.5), (-17.8, 5.6, -6.4)), ((-6.2, 3.55, 6.5), (-7.6, 5.0, -6.3)), ((6.8, 3.55, 6.5), (7.8, 5.6, -6.4)), ((13.2, 3.5, -4.9), (6.8, 3.55, 6.5))): g.guirlande(a, b, .7, 21)
    for x, y in ((-26.2, 0), (-13.4, 0), (-1.2, 0)): g.banc(x, 5.9, 0)
    for x, z, p in ((3.2, -3.6, ('#1d3a6b', '#fff6e4')), (5.6, -2.9, ('#ffc527', '#fff6e4')), (7.9, -3.8, ('#1d3a6b', '#fff6e4'))): g.table(x, z, p)
    for x, z, k in ((-20.6, -4.9, 2), (-15.6, -4.95, 1), (-8.6, -5.0, 3), (-3.6, -5.6, 1), (1.7, -5.7, 2), (14.3, -5.0, 1), (20.9, -5.0, 3), (26.6, -5.0, 2), (34.6, -5.1, 1), (-27.6, -5.0, 1), (-34.8, -5.0, 3)):
        g.tour([(0, 0), (.24, 0), (.27, .05), (.34, .42), (.37, .46), (.37, .50), (.31, .50), (.30, .44), (0, .44)], UNI, ('#c9653f', '#2f7f86', '#f7f1e0')[k % 3], 16, (x, .0, z)); g.buisson((x, .46, z), .44, k, 16, 12)
    for x, z in ((-23.2, 5.4), (-16.6, 6.2), (-10.2, 5.5)): 
        for i in range(r.randint(4, 7)): j = i % 3; g.casier(x + j * .86 - .8 + r.uniform(-.05, .05), (i // 3) * .33, z + r.uniform(-.08, .08), r.uniform(-.12, .12), ('#2f7f86', '#1f4f8f', '#e8702c')[r.randint(3)])
    g.filets(-20.4, 5.9, 1.0, .62, '#2c7f8f'); g.filets(-12.4, 6.6, .85, .5, '#3f8f5a'); g.filets(11.0, 6.6, .9, .5, '#c8682f'); [g.glene(*p) for p in ((-22.0, .0, 6.9), (-14.6, 0, 6.8), (-8.9, 0, 6.6), (2.9, 0, 6.6), (8.9, 0, 6.5), (-33, .56, 14))]
    for x, z in ((-24.6, -4.7), (-24.0, -4.35), (12.9, -4.2), (13.5, -4.6), (-7.0, 6.9), (10.2, 5.9)): g.tonneau(x, z)
    for i, (x, y, z, yw, c, p) in enumerate(((9.5, .0, -4.3, .1, '#2f8fc4', 1), (10.3, .0, -4.25, -.1, '#2f8fc4', 1), (11.1, .0, -4.35, .05, '#ffffff', 1), (9.7, .28, -4.45, -.05, '#2f8fc4', 1), (10.6, .28, -4.4, .1, '#ffffff', 1), (-17.8, 0, 5.6, .5, '#e8c79a', 0), (-17.7, .28, 5.65, .2, '#e8c79a', 0), (-9.0, 0, 5.2, -.3, '#2f8fc4', 0), (11.6, 0, 6.9, .3, '#e8c79a', 0), (11.5, .28, 6.85, .1, '#ffc527', 0), (12.2, 0, 6.7, -.2, '#2f8fc4', 0), (-28.6, 0, 6.3, .2, '#ffc527', 0), (-28.5, .28, 6.35, 0, '#2f8fc4', 0), (-29.4, 0, 6.2, -.2, '#e8c79a', 0))): g.caisse(x, y, z, yw, c, bool(p))
    for i, (x, z) in enumerate(((-21.4, 7.0), (-21.0, 6.9), (-13.6, 7.0), (10.4, 7.0), (-9.4, 7.0), (12.6, 5.9))): g.bouee(x, .17, z, .19, ('#ff6a2b', '#ffc527', '#e8412c')[i % 3], BL, rz(1.3) @ rx(i))
    # panneau, bouée de sauvetage, affiches
    for x, z in ((-1.6, 7.3), (-25.4, 7.3)): g.tube([(x, 0, z), (x, 1.75, z)], .035, METAL, BL, 7); a = np.linspace(0, 6.283, 17); [g.tube([(x + np.sin(q) * .27, 1.35 + np.cos(q) * .27, z - .07) for q in a[i * 4:i * 4 + 5]], .062, UNI, ('#ff5a2b', BL)[i % 2], 8) for i in range(4)]; g.boite((x, 1.35, z - .03), (.75, .75, .03), PEINT, '#1f4f8f', b=.01)
    def aff(x, y, z, k, h=.80, ro=0.): w = h * .75; g.quad((x - w / 2, y, z), (x + w / 2, y, z), (x + w / 2, y + h, z), (x - w / 2, y + h, z), ENSEIGNE, uv=(k * .25 + .002, .002, k * .25 + .248, .331))
    aff(-7.2 + 3.0, 1.0, -6.60, 0, .9); aff(27.6, 1.0, -6.70, 0, .9); aff(28.5, 1.0, -6.70, 3, .9)
    with g.a((13.9, 0, 3.2), ry(-np.pi / 2 - .3)): g.boite((0, 1.15, -.04), (1.9, 1.15, .06), BOIS, '#e8c79a', b=.012, vert=0); [g.boite((q, .9, -.05), (.09, 1.8, .09), BOIS, '#c9925f', b=.012, vert=1) for q in (-.9, .9)]; g.boite((0, 1.82, 0), (2.15, .06, .30), BOIS, '#c9925f', b=.01, vert=0); [aff(q, .70, .0, k, .86) for q, k in ((-.62, 1), (0.03, 0), (.66, 2))]
    # but (poteaux ; le filet est vivant, côté jeu)
    for q in (-1.5, 3.7): g.tube([(33.2, 0, q), (33.2, 2.3, q)], .055, METAL, BL, 10); g.tube([(33.2, 2.3, q), (34.2, 2.2, q), (34.75, .02, q)], .026, METAL, BL, 7); g.tube([(33.2, .03, q), (34.75, .03, q)], .026, METAL, BL, 7)
    g.tube([(33.2, 2.3, -1.555), (33.2, 2.3, 3.755)], .055, METAL, BL, 10); g.tube([(34.75, .03, -1.5), (34.75, .03, 3.7)], .026, METAL, BL, 7)
    # ponton et bateaux
    g.quad((-14.2, -.85, 22), (-12.2, -.85, 22), (-12.2, -.85, 8.3), (-14.2, -.85, 8.3), BOIS, nu=1, nv=8); g.boite((-13.2, -.98, 15.2), (2.0, .22, 13.8), BOIS, '#c9925f', b=.02, faces='xXzZ'); [g.tour([(.13, -3.4), (.13, .35), (.15, .36), (.15, .42), (0, .46)], BOIS, '#d8a872', 9, (x, 0, z)) for x in (-14.35, -12.05) for z in (9.5, 13.5, 17.5, 21.6)]
    for i in range(6): g.boite((-13.2, -.12 - .15 * i, 8.25 + .24 * i), (1.4, .05, .26), BOIS, '#e8c79a', b=.01, vert=0)
    g.chalutier(-22.5, 10.3, 0.02, 1); g.voilier(-10.0, 12.5, -np.pi / 2 + .1, 2); g.annexe(-1.5, 9.4, np.pi + .06, 3); g.chalutier(-19.0, 19.5, np.pi - .25, 4, '#c8452f', '#22345c', 8.6, None); g.annexe(-15.6, 13.2, np.pi / 2 + .1, 5, '#38a3a5'); g.voilier(6.0, 27.0, .5, 6, '#1f4f8f')
    for a, b in (((-27.6, -.1, 9.4), (-29.5, .38, 7.35)), ((-17.4, .35, 9.7), (-15.4, .38, 7.35)), ((-3.3, -1.0, 9.3), (-3.2, .38, 7.35)), ((.3, -.9, 9.3), (2.2, .38, 7.35)), ((-10.0, -.5, 9.6), (-9.6, .38, 7.35))): g.corde(a, b, .22, .022, '#f7ecc8', 12)
    # balises flottantes
    for i, (x, z, c) in enumerate(((14, 18, '#e8412c'), (22, 30, '#ffc527'), (2, 36, '#e8412c'), (-24, 27, '#ffc527'))): g.grp = 7 + i % 2; g.tour([(0, -.5), (.45, -.4), (.55, 0), (.45, .3), (.12, .5), (.09, 1.3), (.14, 1.32), (.14, 1.5), (0, 1.7)], UNI, c, 14, (x, -1.5, z)); g.grp = 0
    # arbres et massifs
    for x, z, h, p in ((44, -9, 6.5, .22), (50, -4, 7.5, .28), (55, 2, 6.0, .3), (60, -14, 8, .2), (47, -18, 6.5, .2), (-45, -9, 6.5, .2), (-52, -5, 7, .25), (-58, -14, 7.5, .22), (39.5, -26, 7, .15), (-44, -28, 7, .15), (-6.5, -28, 6.5, .1), (9.5, -29, 7, .12), (-21, -31, 6.5, .1), (30, -30, 7, .1), (52, -34, 8, .1), (-55, -34, 8, .1), (1, -52, 8, .1), (-14, -50, 7.5, .1), (18, -51, 8, .1), (66, 4, 6.5, .3), (72, -8, 7, .3), (-66, -3, 6.5, .26)): g.pin(x, float(terrain(np.array(float(x)), np.array(float(z)))) - .2, z, h, p)
    for i in range(34):
        x = r.uniform(-60, 60); z = r.uniform(-46, -20.6); y = float(terrain(np.array(x), np.array(z)))
        if abs(x + .9) > 5: g.buisson((x, y - .1, z), r.uniform(.6, 1.2), 1 + r.randint(3), 13, 9)
    for i in range(26):
        x = r.choice([-1, 1]) * r.uniform(40, 80); z = r.uniform(-12, 10); y = float(terrain(np.array(x), np.array(z)))
        if y > 3: g.buisson((x, y - .1, z), r.uniform(.5, .95), r.choice([0, 3, 2]), 11, 7)
    for i in range(520):
        x = r.uniform(-85, 85); z = r.uniform(-60, 16); y = float(terrain(np.array(x), np.array(z)))
        if y > 1.2 and (abs(x) > 38 or z < -21): g.touffe((x, y + .16, z), r.uniform(.35, .6), (0, 1, .3), 6, 1.)
    for i in range(16): x = r.uniform(-35, 35); g.touffe((x, .10, -5.75), r.uniform(.12, .2), (0, 1, .5), 6, .6)
    for i in range(50): a = r.uniform(0, 1); g.touffe((-8.1 + r.uniform(0, .7), 1.0 + 3.6 * a, -6.55), r.uniform(.22, .36), (0, .2, 1), 7, .3)
    for i in range(60): a = r.uniform(0, 1); g.touffe((34.6 + r.uniform(-.35, .5), .4 + 4.4 * a, -6.62), r.uniform(.24, .4), (0, .2, 1), 7, .3)
    return g
if __name__ == '__main__':
    import time; t0 = time.time(); g = scene(); D = g.fusion()
    # carte des obstacles du quai : distance à la première chose haute de 16 cm à 1,5 m, tous les 25 cm
    from scipy import ndimage as nd; X0, Z0, PAS, NX, NZ = -38., -7., .25, 304, 64; P = D['v'][D['t']]; e = np.maximum(np.linalg.norm(P[:, 1] - P[:, 0], axis=1), np.linalg.norm(P[:, 2] - P[:, 0], axis=1)); m = (P[:, :, 1].max(1) > .16) & (P[:, :, 1].min(1) < 1.5) & (P[:, :, 2].max(1) > Z0) & (P[:, :, 2].min(1) < 8.5); P, e = P[m], e[m]; G = np.zeros((NZ, NX), bool); rr = np.random.RandomState(1)
    for lo, hi, k in ((0, .25, 3), (.25, 1.2, 40), (1.2, 99, 900)):
        q = P[(e >= lo) & (e < hi)]; w = rr.dirichlet((1, 1, 1), k) if k > 3 else np.eye(3); c = np.einsum('kj,ijc->ikc', w, q).reshape(-1, 3); c = c[(c[:, 1] > .16) & (c[:, 1] < 1.5)]; i, j = ((c[:, 0] - X0) / PAS).astype(int), ((c[:, 2] - Z0) / PAS).astype(int); ok = (i >= 0) & (i < NX) & (j >= 0) & (j < NZ); G[j[ok], i[ok]] = True
    xs_, zs_ = X0 + (np.arange(NX) + .5) * PAS, Z0 + (np.arange(NZ) + .5) * PAS; G |= (np.abs(xs_)[None] > 36.4) | (zs_[:, None] < -5.5) | (zs_[:, None] > 7.45); SD = np.clip(nd.distance_transform_edt(~G) * PAS * 50, 0, 255).astype('u1'); Image_ = __import__('PIL.Image', fromlist=['x']); Image_.fromarray((~G * 255).astype('u1')[::-1]).resize((NX * 4, NZ * 4), 0).save('/tmp/obst.png')
    np.savez(sys.argv[1], **D, F=np.array(g.F), SD=SD); print('sommets', len(D['v']), 'triangles', len(D['t']), 'touffes', len(g.F), {int(k): int(n) for k, n in zip(*np.unique(D['lay'][D['t'][:, 0]], return_counts=True))}, round(time.time() - t0, 1), 's')
