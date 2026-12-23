"""Remonte un lieu du jeu avec les pièces détaillées de la tranche : chaque élément du plan (tools/decor/plan.mjs) garde sa place exacte."""
import sys, os, json, colorsys; sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'slice')); import numpy as np; import geo as G_; from geo import *; from port import Port, BL, NO
ENS2, CHAUME, VASE, BETON, TERRAIN = 17, 18, 19, 20, 21; G_.ECH.update({ENS2: 1., CHAUME: 2.4, VASE: 4.5, BETON: 3.4, TERRAIN: 8.}); ECH = G_.ECH
MOY = np.array([[.97, .95, .91], [.79, .71, .63], [.81, .74, .64], [.38, .43, .56], [.92, .91, .88], [.72, .57, .41], [.83, .73, .54], [.51, .72, .33], [.68, .61, .57], [.94, .87, .7], [.95, .94, .94], [.59, .56, .5], [.25, .35, .5], [.8, .8, .8], [1, .95, .8], [1, 1, 1], [1, 1, 1], [.6, .6, .6], [.80, .66, .42], [.62, .57, .50], [.86, .86, .86], [1, 1, 1]])
P2 = np.pi / 2
def te(c, lay, k=1.): return np.clip(hx(c) / MOY[lay] * k, .04, 1.4)
def hsv(c): h, s, v = colorsys.rgb_to_hsv(*[float(min(1, q)) for q in hx(c)]); return h * 360, s, v
def matiere(c, t, forme='box'):
    """couche de texture d'après la couleur peinte et la taille de la pièce"""
    h, s, v = hsv(c)
    if t < .09: return UNI
    if s < .24:
        if v > .93: return CREPI if t > 2.2 else PEINT if forme == 'box' and t > .3 else UNI
        if 170 < h < 290: return (BETON if t > 1.6 else METAL) if v > .55 else METAL if forme != 'box' or t < 2 else PEINT
        return GRANIT if v > .42 and t > .35 else METAL if forme == 'tube' else UNI
    if 12 < h < 46 and .24 <= s < .72 and .22 < v < .93: return BOIS if t > .12 else UNI
    if 60 < h < 170 and s > .2 and t > 9: return HERBE
    return (METAL if forme in ('tube', 'tour') else PEINT if t > .3 else UNI)
def long_(o): # couleurs courtes « #abc » -> « #aabbcc »
    if isinstance(o, str): return '#' + ''.join(q * 2 for q in o[1:]) if len(o) == 4 and o[0] == '#' else o
    return [long_(q) for q in o] if isinstance(o, list) else {k: long_(q) for k, q in o.items()} if isinstance(o, dict) else o
def dfl(a, D): a = list(a); return [a[i] if i < len(a) and a[i] is not None else D[i] for i in range(len(D))]
class Jeu(Port):
    def __init__(s, seed=11): super().__init__(seed); s.loin = 0; s.LP = []
    def lueur(s, x, y, z, k=1.): R, p = s.M[-1]; s.LP.append([*(R @ V(x, y, z) + p), k]) # une lumière de nuit, cuite à part
    # finesse adaptée à la taille : le téléphone dessine tout le port, l'œil ne voit pas l'arête d'une tige
    def tour(s, prof, lay, tint='#ffffff', n=16, c=(0, 0, 0), lisse=True, **k): m = max(q[0] for q in prof) * np.linalg.norm(s.M[-1][0][:, 0]); return super().tour(prof, lay, tint, n if not lisse or n <= 6 else min(n, 6 if m < .045 else 8 if m < .12 else 12 if m < .45 else n), c, lisse, **k)
    def tube(s, pts, r, lay, tint='#ffffff', n=6, vent=0., bouts=True): m = float(np.max(r)) * np.linalg.norm(s.M[-1][0][:, 0]); return super().tube(pts, r, lay, tint, min(n, 3 if m < .014 else 4 if m < .026 else 5 if m < .045 else 6 if m < .10 else n), vent, bouts)
    def boite(s, c, d, lay, tint='#ffffff', R=None, b=.012, faces='xXyYzZ', vert=None): q = sorted(d); k = np.linalg.norm(s.M[-1][0][:, 0]); return super().boite(c, d, lay, tint, R, 0 if s.loin or q[0] * k < .055 or q[1] * k < .11 else b, faces, vert)
    def fenetre(s, x, y, a, b, volet=None, fl=None, pierre=True, loin=False, bois='#fbfaf4'):
        T = lambda: np.array([1, 1, 1]) * s.r.uniform(.94, 1.06)
        if pierre:
            s.boite((x + a / 2, y + b + .125, .012), (a + .46, .25, .07), GRANIT, T(), b=.014); s.boite((x + a / 2, y - .055, .05), (a + .30, .11, .17), GRANIT, T() * 1.04, b=.014)
            for i in range(3):
                for c, q in ((x, -1), (x + a, 1)): l = .23 if (i + (q > 0)) % 2 else .15; s.boite((c + q * l / 2, y + b * (i + .5) / 3, .010), (l, b / 3 - .01, .065), GRANIT, T(), b=0, faces='xXyYZ')
        z = -.115; e = .055; q = s.r.randint(0, 5); s.quad((x, y, z - .025), (x + a, y, z - .025), (x + a, y + b, z - .025), (x, y + b, z - .025), VERRE, uv=(q, 0, q + 1, 1))
        for c, d in (((x + e / 2, y + b / 2), (e, b)), ((x + a - e / 2, y + b / 2), (e, b)), ((x + a / 2, y + b / 2), (.05, b)), ((x + a / 2, y + e / 2), (a, e)), ((x + a / 2, y + b - e / 2), (a, e)), ((x + a / 2, y + b * .64), (a, .036)), ((x + a / 2, y + b * .32), (a, .028))): s.boite((*c, z), (*d, .05), UNI, bois, b=0, faces='xXYZ' if d[1] > d[0] else 'yYZ')
        if volet:
            w = a / 2
            for q in (-1, 1):
                x0 = x - w - .03 if q < 0 else x + a + .03; an = q * s.r.uniform(-.03, .10)
                with s.a((x0 if q > 0 else x0 + w, y, .055), ry(-an * 1.4)):
                    o = 0 if q > 0 else -w; f = .055; s.quad((o, 0, -.002), (o + w, 0, -.002), (o + w, b, -.002), (o, b, -.002), UNI, hx(volet) * .58)
                    for c, d in (((o + f / 2, b / 2), (f, b)), ((o + w - f / 2, b / 2), (f, b)), ((o + w / 2, f / 2), (w, f)), ((o + w / 2, b - f / 2), (w, f)), ((o + w / 2, b * .46), (w, f))): s.boite((*c, 0), (*d, .035), PEINT, volet, b=0, vert=1, faces='xXyYZ')
                    nl = 9
                    for i in range(nl):
                        yy = f + (b - 2 * f) * (i + .5) / nl
                        if abs(yy - b * .46) < f * .7: continue
                        h = (b - 2 * f) / nl * .60; s.quad((o + f, yy - h, .014), (o + w - f, yy - h, .014), (o + w - f, yy + h, .001), (o + f, yy + h, .001), UNI, hx(volet) * .97)
        if fl: s.jardiniere(x + .02, y - .01, a - .04, fl)
    leger = 0
    def casier(s, x, y, z, yaw=0, c='#2f7f86', l=.78, r=.25): not s.leger and super().casier(x, y, z, yaw, c, l, r)
    def glene(s, x, y, z, r=.26, n=5, c='#f2e4bf'):
        if s.leger: return
        n = 4; a = np.linspace(0, n * 2 * np.pi, n * 12); k = a / a[-1]; Geo.tube(s, np.stack([x + np.sin(a) * (r - .05 * np.sin(k * 9) ** 2), y + .025 + k * n * .04, z + np.cos(a) * (r - .05 * np.sin(k * 9) ** 2)], 1), .024, CORDE, c, 4)
    def rep(s, m): m = np.array(m, float).reshape(4, 4).T; return s.a(m[:3, 3], m[:3, :3])
    # ---------- formes simples du plan, arêtes abattues et matières peintes
    def p_box(s, a, o):
        x, y, z, w, h, d, c = a[:7]; w, h, d = max(w, .004), max(h, .004), max(d, .004); t = max(w, h, d); lay = matiere(c, t); T = te(c, lay); b = min(.028, min(w, h, d) * .22) if t > .25 and not s.loin else 0; o = o or {}; R = ry(o.get('ry') or 0) @ rx(o.get('rx') or 0) @ rz(o.get('rz') or 0); k = 1 - (o.get('t') or 0); kz = 1 - (o['tz'] if o.get('tz') is not None else (o.get('t') or 0))
        with s.a((x, y, z), R):
            i0 = len(s.P); s.boite((0, h / 2, 0), (w, h, d), lay, T, b=b, vert=(0 if w >= max(h, d) else 2 if d > h else 1) if lay in (BOIS, PEINT) else None)
            if k != 1 or kz != 1: # fuite du haut
                R_, p_ = s.M[-1]; Ri = np.linalg.inv(R_); [p.__setitem__('v', ((lambda q: np.stack([q[:, 0] * (1 + (k - 1) * q[:, 1] / h), q[:, 1], q[:, 2] * (1 + (kz - 1) * q[:, 1] / h)], 1))((p['v'] - p_) @ Ri.T)) @ R_.T + p_) for p in s.P[i0:]]
            if o.get('top') and o['top'] != c and not s.loin: l2 = matiere(o['top'], t); s.quad((-w / 2 + .01, h + .002, d / 2 - .01), (w / 2 - .01, h + .002, d / 2 - .01), (w / 2 - .01, h + .002, -d / 2 + .01), (-w / 2 + .01, h + .002, -d / 2 + .01), l2, te(o['top'], l2))
    def p_lathe(s, a, o):
        x, y, z, prof, c = dfl(a, [0, 0, 0, [], None]); o = o or {}; n = o.get('s') or 12; n = n if n <= 6 or s.loin else max(n, 16); cur = c; i = 0
        while i < len(prof) - 1:
            j = i; cc = prof[i][2] if len(prof[i]) > 2 and prof[i][2] else cur; cur = c; seg = [prof[i][:2]]
            while j < len(prof) - 1:
                cj = prof[j][2] if len(prof[j]) > 2 and prof[j][2] else c
                if cj != cc: break
                seg.append(prof[j + 1][:2]); j += 1
            t = max(max(q[0] for q in seg) * 2, abs(seg[-1][1] - seg[0][1])); lay = matiere(cc or '#ffffff', t, 'tour'); s.tour([(max(q[0], 0), q[1]) for q in seg], lay, te(cc or '#ffffff', lay), n, (x, y, z), lisse=n > 6, a0=o.get('a0') or 0., k=(o.get('sx') or 1, 1)); i = j
    def p_cyl(s, a, o): x, y, z, r, h, c = a[:6]; o = o or {}; r1 = o['r1'] if o.get('r1') is not None else r; s.p_lathe([x, y, z, [[r, 0], [r1, h]] + ([] if o.get('open') else [[0, h]]), c], dict(o, s=max(o.get('s') or 8, 8)))
    def p_tube(s, a, o): p, r, c = a[:3]; o = o or {}; rr = np.max(r); lay = matiere(c, rr * 2 if rr > .05 else .1, 'tube'); lay = UNI if rr < .02 else lay; s.tube(p, r, lay, te(c, lay), max(o.get('s') or 6, 6 if rr > .03 and not s.loin else 4))
    def p_ball(s, a, o):
        x, y, z, r, c = a[:5]; o = o or {}; sy = o.get('sy') or 1; h, sa, v = hsv(c)
        if 60 < h < 150 and sa > .3 and v < .75: # verdure : touffes de feuilles, algues
            n = max(1, min(16, int(r * 14))); [s.touffe((x + d[0] * r * .7, y + d[1] * r * sy * .7, z + d[2] * r * .7), max(.12, r * (.75 if n > 4 else 1.25)), (d[0], abs(d[1]) + .5, d[2]), 7 if y < 0 else 0, .4) for d in [(lambda q: q / np.linalg.norm(q))(s.r.normal(size=3)) for _ in range(n)]]; return
        e = np.linspace(-np.pi / 2, np.pi / 2, 7 if r < .3 else 13); lay = matiere(c, r * 2, 'tour'); s.tour([(np.cos(q) * r, np.sin(q) * r * sy) for q in e], lay, te(c, lay), 10 if r < .3 else 18, (x, y, z))
    def p_face(s, a, o):
        P, c = a[:2]; P = np.array(P, float); t = np.ptp(P, axis=0).max(); lay = matiere(c, t); n = np.cross(P[1] - P[0], P[-1] - P[0]); n = n / max(np.linalg.norm(n), 1e-9); u = np.cross([0, 1., 0] if abs(n[1]) < .8 else [0, 0, -1.], n); u /= np.linalg.norm(u); w = np.cross(n, u); s.add(P, [(0, i, i + 1) for i in range(1, len(P) - 1)], np.stack([P @ u, P @ w], 1), lay, te(c, lay))
    def p_gable(s, a, o):
        x, y, z, w, h, d, c = a[:7]; o = o or {}; wall = o.get('wall') or c; lay = matiere(wall, max(w, d)); lay = GRANIT if lay == UNI else lay
        if h < .05: return
        with s.a((x - w / 2, y, z + d / 2)):
            if s.loin or d < 3: # petit toit : deux pans simples
                lt = matiere(c, max(w, d)); lt = ARDOISE if lt in (PEINT, UNI, METAL, BETON) and hsv(c)[1] < .45 else lt; s.quad((0, 0, 0), (w, 0, 0), (w, h, -d / 2), (0, h, -d / 2), lt, te(c, lt)); s.quad((w, 0, -d), (0, 0, -d), (0, h, -d / 2), (w, h, -d / 2), lt, te(c, lt)); s.tube([(0, h, -d / 2), (w, h, -d / 2)], .05, UNI, '#d9744a', 5)
            else: s.toit(w, d, 0, h, .06, .04, teinte=te(c, ARDOISE, 1.05))
            for q in (0, w): v = np.array([(q, 0, 0), (q, 0, -d), (q, h, -d / 2)]); s.add(v, [(0, 1, 2)] if q else [(0, 2, 1)], v[:, [2, 1]], lay, te(wall, lay))
    # ---------- pièces détaillées
    def p_house(s, a, o):
        x, y, z, ryy = a[:4]; o = o or {}; w, d, fl = o.get('w') or 5, o.get('d') or 6, o.get('floors') or 2; wall = o.get('wall') or '#fbf3e0'; sh = o.get('shut') or '#2f6fa8'; shop = o.get('shop'); toit = te(o.get('roof') or '#4f5f80', ARDOISE); toit = toit / toit.mean() * .5 + .5; pi = int(round(x * 3.1 + z)) % 7
        with s.a((x, y, z), ry(ryy)):
            if s.loin: return s.fond(w, d, fl, wall, sh, toit, o)
            b = None
            if shop: s.lueur(0, 1.9, d / 2 + 1.25, .5); b = (shop[0], s.ens.get((round(x), round(z)), 5), tuple(shop), .62)
            s.maison(-w / 2, d / 2, w, d, fl, BL if pi == 6 else te(wall, CREPI), sh, boutique=b, lucarnes=2 if o.get('dormer') and w > 5.6 else 1 if o.get('dormer') or o.get('gable') else 0, chem=((pi % 2), 1 - pi % 2 if pi < 5 else 1), fl=(1, 4, 3, 2)[pi % 4] if o.get('flowers') else 4, porte=sh, portex=None, pierre=pi == 6)
    def fond(s, w, d, fl, wall, sh, toit, o):
        """maison de second plan : volumes justes, fenêtres et volets peints"""
        h = fl * 2.55 + .3; ri = d * .5; C = te(wall, CREPI); q0 = s.r.rand(2) * 5; s.quad((-w / 2, -1.5, d / 2), (w / 2, -1.5, d / 2), (w / 2, h, d / 2), (-w / 2, h, d / 2), CREPI, C)
        for q in (-1, 1): v = np.array([(q * w / 2, -1.5, d / 2), (q * w / 2, -1.5, -d / 2), (q * w / 2, h, -d / 2), (q * w / 2, h + ri, 0), (q * w / 2, h, d / 2)]); s.add(v, [(0, 1, 2), (0, 2, 4), (4, 2, 3)] if q > 0 else [(0, 2, 1), (0, 4, 2), (4, 3, 2)], v[:, [2, 1]], CREPI, C)
        e = .22; yb = h - ri / (d / 2) * e; f = lambda x, u, sg: (x, yb + (h + ri - yb) * u + .05, sg * (d / 2 + e) * (1 - u)); T = np.ones(3) * toit
        for sg in (1, -1): p = [f(-w / 2 - .12, 0, sg), f(w / 2 + .12, 0, sg), f(w / 2 + .12, 1, sg), f(-w / 2 - .12, 1, sg)]; s.quad(*(p if sg > 0 else [p[1], p[0], p[3], p[2]]), ARDOISE, T); p = [f(-w / 2 - .12, 0, sg), f(w / 2 + .12, 0, sg)]; p = [V(*p[0]) - V(0, .1, 0), V(*p[1]) - V(0, .1, 0), V(*p[1]), V(*p[0])]; s.quad(*(p if sg > 0 else [p[1], p[0], p[3], p[2]]), UNI, '#fbf7ea')
        s.tube([(-w / 2 - .12, h + ri + .06, 0), (w / 2 + .12, h + ri + .06, 0)], .09, UNI, '#d9744a', 4)
        for q in (-1, 1): q == 1 and s.boite((q * w * .36, h + ri + .1, 0), (.55, 1.5, .8), GRANIT, BL, b=0, faces='xXYzZ')
        n = max(1, int(round(w / 2.1))); z = d / 2 + .02
        for k in range(fl):
            for i in range(n):
                cx = -w / 2 + w * (i + .5) / n; y0 = k * 2.55 + 1.0; dr = k == 0 and i == n // 2; a, b = (.98, 2.2) if dr else (.86, 1.22); y0 = 0. if dr else y0; s.quad((cx - a / 2 - .10, y0 - .06, z), (cx + a / 2 + .10, y0 - .06, z), (cx + a / 2 + .10, y0 + b + .16, z), (cx - a / 2 - .10, y0 + b + .16, z), GRANIT, '#fff6ec')
                if dr: s.quad((cx - a / 2, y0, z + .02), (cx + a / 2, y0, z + .02), (cx + a / 2, y0 + b, z + .02), (cx - a / 2, y0 + b, z + .02), PEINT, sh); continue
                r = s.r.randint(0, 5); s.quad((cx - a / 2, y0, z + .02), (cx + a / 2, y0, z + .02), (cx + a / 2, y0 + b, z + .02), (cx - a / 2, y0 + b, z + .02), VERRE, uv=(r, 0, r + 1, 1)); s.quad((cx - .025, y0, z + .035), (cx + .025, y0, z + .035), (cx + .025, y0 + b, z + .035), (cx - .025, y0 + b, z + .035), UNI, BL); s.quad((cx - a / 2, y0 + b * .6, z + .035), (cx + a / 2, y0 + b * .6, z + .035), (cx + a / 2, y0 + b * .6 + .05, z + .035), (cx - a / 2, y0 + b * .6 + .05, z + .035), UNI, BL)
                for q in (-1, 1): xx = cx + q * (a / 2 + .25); s.quad((xx - .20, y0, z + .04), (xx + .20, y0, z + .04), (xx + .20, y0 + b, z + .04), (xx - .20, y0 + b, z + .04), PEINT, sh)
    ens = {}
    def p_lamp(s, a, o): x, y, z, r = dfl(a, [0, 0, 0, 0]); o = o or {}; s.reverbere(x, y, z, r, o.get('c') or NO, o.get('basket'), bool(s.loin or o.get('c')))
    def reverbere(s, x, y, z, r, c, fleurs, vieux):
        h = 3.7; n = 7 if vieux else 14
        with s.a((x, y, z), ry(r)):
            s.tour([(0, 0), (.20, 0), (.20, .12), (.155, .17), (.145, .42), (.10, .50), (.085, .62), (.062, .72), (.052, h * .6), (.046, h - .25), (.085, h - .22), (.085, h - .17), (.04, h - .12), (.04, h), (0, h)], METAL, c, n)
            with s.a((0, h, 0)):
                s.tour([(.0, 0), (.10, .0), (.13, .04), (.05, .06)], METAL, c, 6, lisse=False); s.tour([(.10, .06), (.175, .46)], UNI if vieux else LAMPE, '#8fb0a4' if vieux else BL, 6, lisse=False); s.tour([(.21, .46), (.215, .49), (.12, .60), (.06, .64), (.05, .69), (.025, .72), (0, .80)], METAL, c, 6, lisse=False)
                s.lueur(0, .26, 0, 2.4) if not vieux else None
                if vieux: [s.touffe((s.r.normal() * .12, -s.r.uniform(.2, 3.4), s.r.normal() * .12), .28, (0, .5, 1), 7, .3) for _ in range(5)]; return
                for k in range(6): q = k * np.pi / 3; s.tube([(np.sin(q) * .10, .05, np.cos(q) * .10), (np.sin(q) * .178, .47, np.cos(q) * .178)], .010, METAL, c, 4)
                s.tube([(-.32, -.35, 0), (0, -.35, 0), (.32, -.35, 0)], .018, METAL, c, 6)
                for q in (-1, 1):
                    s.tour([(0, -.05), (.03, 0), (0, .05)], METAL, '#e8b64a', 8, (q * .32, -.35, 0))
                    if fleurs: s.tube([(q * .28, -.36, 0), (q * .2, -.48, 0), (q * .05, -.62, 0)], .012, METAL, c, 5); s.buisson((q * .26, -.78, 0), .19, 4, 7, 7, .8, .5); s.tour([(0, -.80), (.11, -.78), (.15, -.66), (.15, -.64)], UNI, '#c9653f', 10, (q * .26, 0, 0)); s.tube([(q * .26, -.36, 0), (q * .26, -.66, 0)], .006, METAL, c, 4)
    def p_bench(s, a, o):
        x, y, z, r, c = dfl(a, [0, 0, 0, 0, '#2f7f86'])
        with s.a((x, y, z), ry(r)):
            for i in range(4): s.boite((0, .44, -.16 + i * .115), (1.7, .035, .095), PEINT, c, b=.008, vert=0)
            for i in range(3): s.boite((0, .60 + i * .125, -.235 - i * .028), (1.7, .095, .032), PEINT, c, rx(-.22), b=.008, vert=0)
            for q in (-.7, .7): s.tube([(q, 0, .24), (q, .20, .19), (q, .40, .20), (q, .42, 0), (q, .42, -.20), (q, .62, -.26), (q, .92, -.32)], .020, METAL, NO, 6); s.tube([(q, .42, -.18), (q, .2, -.2), (q, 0, -.27)], .020, METAL, NO, 6)
    def p_crate(s, a, o): x, y, z, r, c = dfl(a, [0, 0, 0, 0, '#c98f56']); o = o or {}; h, sa, v = hsv(c); s.caisse(x, y, z, r, '#e8c79a' if 12 < h < 46 else ('#2f8fc4' if 170 < h < 240 else c), bool(o.get('fish')), h=.40)
    def p_barrel(s, a, o): x, y, z = a[:3]; c = a[3] if len(a) > 3 else None; bois = c is None or 12 < hsv(c)[0] < 46; s.tonneau(x, z, .9, .33, y, '#e0b483' if bois else te(c, BOIS))
    def p_bollard(s, a, o):
        with s.a((a[0], a[1], a[2])): s.bitte(0, 0)
    def p_buoy(s, a, o): x, y, z, k, c = dfl(a, [0, 0, 0, 1, '#e8412c']); k = k or 1; s.bouee(x, y + .30 * k, z, .31 * k, c)
    def p_pot(s, a, o): x, y, z, r = dfl(a, [0, 0, 0, 0]); s.casier(x, y, z, r, ('#2f7f86', '#1f4f8f', '#e8702c')[int(abs(x * 7 + z * 3 + y * 5)) % 3])
    def p_rock(s, a, o): x, y, z, k = a[:4]; s.rocher((x, y + k * .18, z), k * .92, (1, .72, 1), 2 if k < 1.4 or s.loin else 3)
    def p_bunting(s, a, o): p, q, n, sag = dfl(a, [0, 0, 14, 1]); s.guirlande(p, q, sag, n)
    def p_tree(s, a, o): # feuillu : tronc fourchu, couronnes inégales, chaque touffe éclairée comme un morceau de l'arbre entier
        x, y, z, k = dfl(a, [0, 0, 0, 1]); s.arbre(x, y, z, k * .92, (o or {}).get('sorte') or 8)
    def arbre(s, x, y, z, k=1., sorte=8, haut=1.):
        loin = s.loin; r = s.r; q0 = r.uniform(0, 6.283); C = [(0, 3.55, 0, 1.18), (.1, 4.55, -.1, .92)]
        for i in range(6): a = q0 + i * 1.047 + r.uniform(-.25, .25); d = r.uniform(1.05, 1.5); C.append((np.cos(a) * d, r.uniform(2.55, 3.5), np.sin(a) * d, r.uniform(.72, 1.0)))
        for i in range(3): a = q0 + .5 + i * 2.1; C.append((np.cos(a) * .75, r.uniform(4.0, 4.5), np.sin(a) * .75, r.uniform(.62, .82)))
        with s.a((x, y, z), np.eye(3)):
            h = [(0, -.1, 0), (.05 * k, .7 * k, .02 * k), (-.04 * k, 1.5 * k, .05 * k), (.03 * k, 2.3 * k * haut, 0), (0, 3.3 * k * haut, 0)]; s.tube(h, [.27 * k, .18 * k, .15 * k, .11 * k, .05 * k], BOIS, '#a98568', 5 if loin else 9)
            if not loin: [s.tube([V(*h[2 + i % 2]), V(c[0] * .45 * k, (c[1] * haut - .75) * k, c[2] * .45 * k), V(c[0] * .85 * k, c[1] * haut * k, c[2] * .85 * k)], [.085 * k, .06 * k, .025 * k], BOIS, '#a98568', 5) for i, c in enumerate(C[2:8])]
            M = V(0, 3.2 * haut, 0)
            for c in C:
                m = 3 if loin else 11
                for i in range(m):
                    q = 2.39996 * i + c[0] * 7; t = 1 - 2 * (i + .5) / m; w = np.sqrt(max(0, 1 - t * t)); d_ = V(np.cos(q) * w, t, np.sin(q) * w); p = V(c[0], c[1] * haut, c[2]) + d_ * c[3] * [.70, .55, .70]; e = p - M; e /= np.linalg.norm(e) + .3
                    s.touffe(p * k, c[3] * k * (.98 if loin else .66) * r.uniform(.88, 1.12), d_ * .45 + e * .75 + [0, .18, 0], sorte, .7)
    def _pente(s, x, y, z, prof, sx, seed): # même surface que colline(), en continu : a (angle), i (0..14)
        P = np.array([p[:2] for p in prof], float); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
        def f(a, i): u = i / 14 * L[-1]; r_, h = np.interp(u, L, P[:, 0]), np.interp(u, L, P[:, 1]); k = np.sin(np.pi * (i / 14) ** .8); no = 1 + .10 * k * np.sin(a * 3 + seed + i * .5) + .06 * k * np.sin(a * 7 - seed * 2 + i * .9); return V(x + np.sin(a) * r_ * no * sx, y + h * (1 + .10 * k * np.sin(a * 5 + seed * 3 + i)), z + np.cos(a) * r_ * no)
        return f, P
    def boise(s, x, y, z, prof, sx=1., seed=0., n=300, t=4.2, vide=.16, vers=(0, 0), toits=0, i0=0., evite=None):
        """forêt lointaine sur une colline, côté terrain seulement, trouée de clairières ; toits : maisons blanches nichées dans les arbres"""
        f, P = s._pente(x, y, z, prof, sx, seed); r = s.r; w = np.interp(np.linspace(0, 14, 60), np.linspace(0, 14, 60), np.interp(np.linspace(0, 1, 60), np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))] / np.linalg.norm(np.diff(P, axis=0), axis=1).sum(), P[:, 0]) + 6); w[np.linspace(0, 14, 60) < i0] = 0; w /= w.sum(); face = np.arctan2(vers[0] - x, vers[1] - z); H = []
        for j in range(toits):
            a = face + r.uniform(-1.25, 1.25); i = r.uniform(max(.6, i0), 7.5); p = f(a, i); H.append(p); la, hh = r.uniform(5, 8), r.uniform(4.5, 7); c = ('#fffaf0', '#fff3dc', '#fbf3e0', '#ffe9d2')[j % 4]; to = ('#c9694a', '#d57a52', '#5a6a86', '#c25f45', '#4f5f80')[j % 5]
            with s.a((p[0], p[1] - 1.2, p[2]), ry(np.arctan2(vers[0] - p[0], vers[1] - p[2]) + r.uniform(-.5, .5))): s.boite((0, hh / 2, 0), (la, hh, 6), CREPI, c, b=0); s.p_gable([0, hh, 0, la + .5, 2.6, 6.8, to], {'wall': c}); [s.boite((q * la * .26, hh * .62, 3.03), (.95, 1.35, .05), UNI, '#4a5a7a', b=0) for q in (-1, 0, 1)]; [s.boite((q * la * .26, hh * .22, 3.03), (.95, 1.35, .05), UNI, '#4a5a7a', b=0) for q in (-1, 1)]
        for j in range(n):
            a = face + r.uniform(-1.62, 1.62); i = r.choice(60, p=w) / 60 * 14 + r.uniform(0, .23)
            if np.sin(a * 9 + seed * 5 + i * .8) + .6 * np.sin(a * 23 + i * 1.7 - seed) > 1.6 - vide * 4: continue
            p = f(a, i)
            if evite is not None and ((np.abs(evite[:, 0] - p[0]) < 6.2) & (p[2] - evite[:, 1] > -5) & (p[2] - evite[:, 1] < 9)).any(): continue
            if any(abs(p[0] - q[0]) < 6 and -8 < (np.linalg.norm(p[[0, 2]] - np.array(vers)) - np.linalg.norm(q[[0, 2]] - np.array(vers))) < 3 for q in H) and any(np.linalg.norm(p[[0, 2]] - np.array(vers)) < np.linalg.norm(q[[0, 2]] - np.array(vers)) - 1 for q in H if abs(p[0] - q[0]) < 6): continue
            o = f(a, max(0, i - .5)) - p; g_ = V(-o[0], abs(o[1]) + 6, -o[2]); g_ = V(p[0] - x, 0, p[2] - z); g_ = g_ / (np.linalg.norm(g_) + 1e-6) * .75 + [0, .55, 0]; q = t * r.uniform(.75, 1.25); s.touffe(p + [0, q * .42, 0], q, g_ + r.normal(size=3) * .22, 9, .15)
    def massif(s, x0, z0, x1, z1, y, n, h=.8, sorte=10, mele=.35): # haie fleurie
        for i in range(n): u = s.r.rand(); q = h * s.r.uniform(.55, .85); v = s.r.rand() ** .7; a = s.r.uniform(0, 6.283); s.touffe((x0 + (x1 - x0) * u + np.cos(a) * h * .45, y + v * h * 1.1 + .1, z0 + (z1 - z0) * u + np.sin(a) * h * .45), q, (np.cos(a) * .6, .35 + v, np.sin(a) * .6), 11 if s.r.rand() < mele + .4 * (1 - v) else sorte, .5)
    def voile_au_large(s, x, y, z, k=1., yaw=0., c='#e8412c'):
        with s.a((x, y, z), ry(yaw) * k):
            n = 12; t = np.linspace(0, 1, n + 1); b = .95 * np.sin(np.pi * np.clip(t * .92 + .12, 0, 1)) ** .8
            for q in (1, -1): [s.quad((-3.4 + 7 * t[i], -.2, q * b[i] * .55), (-3.4 + 7 * t[i + 1], -.2, q * b[i + 1] * .55), (-3.4 + 7 * t[i + 1], .75 + .3 * t[i + 1] ** 3, q * b[i + 1]), (-3.4 + 7 * t[i], .75 + .3 * t[i] ** 3, q * b[i]), PEINT, BL) if q > 0 else s.quad((-3.4 + 7 * t[i + 1], -.2, q * b[i + 1] * .55), (-3.4 + 7 * t[i], -.2, q * b[i] * .55), (-3.4 + 7 * t[i], .75 + .3 * t[i] ** 3, q * b[i]), (-3.4 + 7 * t[i + 1], .75 + .3 * t[i + 1] ** 3, q * b[i + 1]), PEINT, BL) for i in range(n)]
            [s.quad((-3.4 + 7 * t[i], .74, b[i]), (-3.4 + 7 * t[i + 1], .74, b[i + 1]), (-3.4 + 7 * t[i + 1], .74, -b[i + 1]), (-3.4 + 7 * t[i], .74, -b[i]), BOIS, '#e8c79a') for i in range(n)]; s.tube([(.4, .7, 0), (.4, 9.2, 0)], .07, UNI, '#fbf3e0', 5); s.tube([(.4, 1.6, 0), (-3.2, 1.7, .5)], .05, UNI, '#fbf3e0', 4)
            for P, cc in (([(.3, 9.0, .02), (.3, 1.7, .02), (-3.1, 1.8, .5)], '#fffaf0'), ([(.5, 8.4, 0), (.6, 1.1, .5), (3.5, 1.1, 0)], c)):
                v = np.array(P); m = v.mean(0) + [0, 0, .5]; v = np.r_[v, [m]]; tt = [(0, 1, 3), (1, 2, 3), (2, 0, 3)]; s.add(v, tt, v[:, :2], TISSU, cc); s.add(v, [q[::-1] for q in tt], v[:, :2], TISSU, cc)
    def auvent(s, L, z0, z1, y0, y1, c='#8fa6bd', poteaux=(), c2='#5b6f8c'):
        """toiture de tribune : bac acier sur fermes, avant-toit relevé ; face au terrain (+z)"""
        n = int(L / .62)
        for i in range(n):
            a, b = -L / 2 + L * i / n, -L / 2 + L * (i + 1) / n; m = a + (b - a) * .62; s.quad((a, y1 + .05, z1), (m, y1 + .05, z1), (m, y0 + .05, z0), (a, y0 + .05, z0), METAL, c); s.quad((m, y1 + .05, z1), (b, y1 + .11, z1), (b, y0 + .11, z0), (m, y0 + .05, z0), METAL, hx(c) * .90)
        s.quad((-L / 2, y0 - .02, z0), (L / 2, y0 - .02, z0), (L / 2, y1 - .02, z1), (-L / 2, y1 - .02, z1), METAL, hx(c) * .72, nu=int(L / 4), nv=3)
        s.boite((0, y1 - .02, z1 + .05), (L + .3, .34, .10), PEINT, '#fbf3e0', b=.012, vert=0); s.boite((0, y1 - .16, z1 + .08), (L + .3, .07, .10), PEINT, '#1f3a6b', b=0, vert=0)
        for q in (-1, 1): u = V(q * (L / 2 + .06), y0, z0); w = V(q * (L / 2 + .06), y1, z1); s.quad(*([u - [0, .16, 0], w - [0, .16, 0], w + [0, .16, 0], u + [0, .16, 0]][:: -q]), PEINT, '#fbf3e0')
        for k in range(1, 5): t = k / 5; s.boite((0, y0 + (y1 - y0) * t - .09, z0 + (z1 - z0) * t), (L, .13, .08), METAL, c2, b=0, faces='yzZ')
        for x in poteaux:
            s.tour([(.13, 0), (.13, .12), (.085, .16), (.085, y0 - .1)], METAL, c2, 8, (x, 0, z0 + .25)); s.tour([(.10, 0), (.10, .10), (.065, .14), (.065, y1 - .1)], METAL, c2, 8, (x, 0, z1 - .75))
            s.tube([(x, y0 - .12, z0), (x, y1 - .12, z1)], .06, METAL, c2, 6); s.tube([(x, y0 - .95, z0 + .25), (x, y0 + (y1 - y0) * .26 - .12, z0 + (z1 - z0) * .26)], .04, METAL, c2, 5); s.tube([(x, y1 - .9, z1 - .75), (x, y1 - .13, z1 - 1.9)], .035, METAL, c2, 5)
    def p_pine(s, a, o): x, y, z, k, l = dfl(a, [0, 0, 0, 1, .8]); s.pin2(x, y, z, 3.9 * k, .26 * l, k)
    def pin2(s, x, y, z, h, pen, ech):
        p = [(x + pen * h * t ** 1.6, y + h * t, z + .05 * h * np.sin(t * 4)) for t in np.linspace(0, 1, 6)]; s.tube(p, np.linspace(.20, .07, 6) * ech, BOIS, '#c98a62', 6); top = V(*p[-1])
        for k in range(5): a = k * 1.26 + s.r.rand(); q = top + V(np.sin(a) * h * .24, -.08 * h * (k % 3) * .6 + .1, np.cos(a) * h * .22); s.tube([V(*p[4]), q], np.linspace(.05, .025, 2) * ech, BOIS, '#c98a62', 4); [s.touffe(q + s.r.normal(size=3) * [.42, .13, .42] * h * .24, s.r.uniform(.75, 1.05) * h / 5.5, (s.r.normal() * .6, 1, s.r.normal() * .6 + .2), 5, .7) for _ in range(6)]
    def p_hortensia(s, a, o): x, y, z, k, c = dfl(a, [0, 0, 0, 1, 0]); s.buisson((x, y + .06, z), .50 * k, (1, 3, 2, 1)[int(c) % 4], 16, 13)
    def p_tremiere(s, a, o):
        x, y, z, k, c = dfl(a, [0, 0, 0, 1, 0]); H = (1.5 + (np.sin(x * 7 + z) * .5 + .5) * .5) * k; s.tube([(x, y, z), (x + .02, y + H * .5, z + .02), (x + .05, y + H, z + .03)], [.018, .014, .007], UNI, '#5a9a4c', 4); [s.touffe((x + s.r.normal() * .10, y + .12 + .10 * i, z + s.r.normal() * .10), .19 * k, (s.r.normal(), 1, 1), 0, .5) for i in range(3)]
        for i in range(6): t = i / 5; q = i * 2.4; s.touffe((x + .03 + np.sin(q) * .055, y + H * (.42 + .56 * t), z + .03 + np.cos(q) * .055), (.125 - .06 * t) * k, (np.sin(q), .3, np.cos(q)), (3, 4, 3, 2)[int(c) % 4], .7)
    def p_lierre(s, a, o):
        x, y, z, r, w, h = a[:6]
        with s.a((x, y, z), ry(r)):
            for i in range(int(w * h * 5.5)):
                u, v = s.r.rand() - .5, s.r.rand()
                if v > (np.sin(u * 9 + 1) * .2 + .8) * (1 - abs(u) * .5): continue
                s.touffe((u * w, v * h, .06 + s.r.rand() * .08), s.r.uniform(.22, .36), (0, .25, 1), 7, .3)
    def p_filet(s, a, o): # filet étendu à sécher : maille souple et flotteurs
        x, y, z, w, h, c = dfl(a, [0, 0, 0, 1, 1, '#3f7f8a']); nx, ny = 24, 7; U, W = np.meshgrid(np.linspace(0, 1, nx + 1), np.linspace(0, 1, ny + 1)); X = x + (U - .5) * w; Y = y + h * W - .16 * np.sin(np.pi * U * 5) ** 2 * (1 - W) ; Z = z + .07 * np.sin(U * 22) * (1 - W) + .05 * (1 - W); v = np.stack([X, Y, Z], 2).reshape(-1, 3); q = np.arange(len(v)).reshape(ny + 1, nx + 1); A, B, C, D = q[:-1, :-1].ravel(), q[:-1, 1:].ravel(), q[1:, 1:].ravel(), q[1:, :-1].ravel(); t = np.r_[np.c_[A, B, C], np.c_[A, C, D]]; uv = np.stack([U.ravel() * w * 9, W.ravel() * h * 9], 1); s.add(v, t, uv, FILET, c, brut=True, doux=True); s.add(v, t[:, ::-1], uv, FILET, hx(c) * .8, brut=True, doux=True); [s.bouee(x + (i / 6 - .5) * w, y + h, z, .055, '#f0b62a') for i in range(7)]; s.tube([(x + (u - .5) * w, y + h, z) for u in np.linspace(0, 1, 6)], .016, CORDE, '#fff3d0', 5)
    def p_boat(s, a, o):
        x, y, z, r = a[:4]; o = o or {}; L = o.get('L') or 7
        with s.a((x, y + L * .05, z), ry(r) @ rx(o.get('rx') or 0) @ rz(o.get('rz') or 0)):
            c = o.get('col') or '#2f7fb0'; g = s.grp; mast = o.get('mast'); cab = o.get('cabin') != 0
            if L > 20: k = s.coque(L, L * .28, 5.4, te(c, PEINT), '#7a5a48', '#5f6a5a', None, gr=g, pont='#a08a70'); return
            if L < 6.6 and not mast: e = L / 3.7; f = lambda: s.annexe(0, 0, 0, g, c)
            elif mast and not cab: e = L / 6.; f = lambda: s.voilier(0, 0, 0, g, c)
            else: e = L / 9.2; f = lambda: s.chalutier(0, 0, 0, g, c, o.get('coq') or '#b8322a', 9.2, o.get('nom'))
            s.leger = 1
            with s.a((0, 1.5 * e, 0), np.eye(3) * e): f()
            s.leger = 0
            s.grp = g
    def joue(s, items, saute=lambda it: False):
        for it in items:
            if saute(it): continue
            a = long_(it['a']); o = a[-1] if a and isinstance(a[-1], dict) else None; a = a[:-1] if o is not None else a
            while a and a[-1] is None: a = a[:-1]
            with s.rep(it['m']): getattr(s, 'p_' + it['f'])(a, o)
    # ---------- maçonneries : murs de quai, soutènements, pavages, collines
    def quai(s, x0, x1, y0, y1, bandes=None, cour=True, nu=None, t=BL):
        """mur face à +z dans le repère courant (z = 0), bandes de marée, couronnement de pierres"""
        L = x1 - x0; bandes = bandes or [(y0, y1, t)]; [s.quad((x0, a, 0), (x1, a, 0), (x1, b, 0), (x0, b, 0), GRANIT, c, uv0=(x0 % 20.8, a % 20.8), nu=nu or max(1, int(L / 2))) for a, b, c in bandes]; x = x0
        while cour and x < x1 - .02: l = min(s.r.uniform(.9, 1.45), x1 - x); l > .2 and s.boite((x + l / 2, y1 - .13, -.19), (l - .012, .33, .62), GRANIT, np.ones(3) * s.r.uniform(.98, 1.10), b=.028); x += l
    def pave(s, x0, x1, z0, z1, y, t=BL, ech=1., pas=2.): nx, nz = max(1, int((x1 - x0) / pas)), max(1, int((z1 - z0) / pas)); U, W = np.meshgrid(np.linspace(x0, x1, nx + 1), np.linspace(z1, z0, nz + 1)); v = np.stack([U, U * 0 + y, W], 2).reshape(-1, 3); q = np.arange(len(v)).reshape(nz + 1, nx + 1); A, B, C, D = q[:-1, :-1].ravel(), q[:-1, 1:].ravel(), q[1:, 1:].ravel(), q[1:, :-1].ravel(); s.add(v, np.r_[np.c_[A, B, C], np.c_[A, C, D]], v[:, [0, 2]] * ech * [1, -1], DALLE, t)
    def muret(s, x0, x1, h=.85, e=.42, y=0., coif=True):
        """muret de pierres dans l'axe x"""
        x = x0
        while x < x1 - .02: l = min(s.r.uniform(.7, 1.2), x1 - x); s.boite((x + l / 2, y + h / 2, 0), (l - .01, h, e), GRANIT, np.ones(3) * s.r.uniform(.96, 1.1), b=.03); coif and s.boite((x + l / 2, y + h + .04, 0), (l - .004, .10, e + .12), GRANIT, '#fff3e2', b=.025); x += l
    def garde(s, P, h=1., c='#fbf3e0', pc=NO, pas=1.6):
        P = np.array(P, float); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; n = max(1, int(d[-1] / pas)); Q = [np.array([np.interp(d[-1] * i / n, d, P[:, q]) for q in range(3)]) for i in range(n + 1)]; [s.tube([q, q + V(0, h, 0)], .028, METAL, pc, 6) for q in Q]; [s.tube([q + V(0, y, 0) for q in P], r, METAL, c, 6) for y, r in ((h, .034), (h * .5, .022))]
    def colline(s, x, y, z, prof, sx=1., n=44, seed=0., lay=HERBE, t=BL):
        P = np.array([p[:2] for p in prof], float); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; m = 15; u = np.linspace(0, L[-1], m); r, h = np.interp(u, L, P[:, 0]), np.interp(u, L, P[:, 1]); A = np.linspace(0, 2 * np.pi, n + 1); k = np.sin(np.pi * np.linspace(0, 1, m) ** .8); no = lambda a, i: 1 + .10 * k[i] * np.sin(a * 3 + seed + i * .5) + .06 * k[i] * np.sin(a * 7 - seed * 2 + i * .9); v = np.array([[(x + np.sin(a) * r[i] * no(a, i) * sx, y + h[i] * (1 + .10 * k[i] * np.sin(a * 5 + seed * 3 + i)), z + np.cos(a) * r[i] * no(a, i)) for i in range(m)] for a in A[:-1]]).reshape(-1, 3); q = np.arange(n * m).reshape(n, m); q2 = np.roll(q, -1, 0); a_, b_, c_, d_ = q[:, :-1].ravel(), q2[:, :-1].ravel(), q2[:, 1:].ravel(), q[:, 1:].ravel(); s.add(v, np.r_[np.c_[a_, b_, c_], np.c_[a_, c_, d_]], v[:, [0, 2]] * .5, lay, t, doux=True)
    def herbes(s, x0, z0, x1, z1, y, n, e=.25, t=(.16, .30)):
        for _ in range(n): u = s.r.rand(); q = s.r.uniform(*t); s.touffe((x0 + (x1 - x0) * u + (s.r.rand() - .5) * e, y + q * .50, z0 + (z1 - z0) * u + (s.r.rand() - .5) * e), q, (0, 1, .4), 6, .8)
    def cabine(s, x, y, z, yaw, c, c2):
        with s.a((x, y, z), ry(yaw)):
            W, H, d = 1.74, 2.15, 1.7; s.boite((0, .09, .1), (W + .24, .18, d + .5), BOIS, '#e8c79a', b=.02, vert=0); [s.boite((sx * (W / 2 - .1), -.25, sz * (d / 2 - .1)), (.14, .7, .14), BOIS, '#c99a6c', b=.01) for sx in (-1, 1) for sz in (-1, 1)]; y0 = .18
            for r_, w_, z_ in ((0, W, d / 2), (np.pi, W, d / 2), (P2, d, W / 2), (-P2, d, W / 2)):
                with s.a((0, y0, 0), ry(r_)):
                    n = int(round(w_ / .218)); [s.boite((-w_ / 2 + (k + .5) * w_ / n, H / 2 + (0 if r_ in (P2, -P2) else .24 * (1 - abs((k + .5) * 2 / n - 1)) * 1.45), z_ - .02), (w_ / n - .008, H + (0 if r_ in (P2, -P2) else .48 * (1 - abs((k + .5) * 2 / n - 1)) * 1.45), .04), PEINT, (c, c2)[k % 2], b=0, vert=1, faces='xXYZ') for k in range(n)]; [s.boite((q * (w_ / 2), H / 2, z_), (.09, H, .09), PEINT, BL, b=.01, vert=1) for q in (-1, 1)]
            R_ = .72; yh = y0 + H
            for q in (-1, 1): v = [(q * (W / 2 + .20), yh - .16, d / 2 + .18), (q * (W / 2 + .20), yh - .16, -d / 2 - .18), (0, yh + R_, -d / 2 - .18), (0, yh + R_, d / 2 + .18)]; s.quad(*(v if q > 0 else [v[1], v[0], v[3], v[2]]), ARDOISE, te('#5a6a96', ARDOISE)); w2 = [V(*x) - V(0, .05, 0) for x in v]; s.quad(*([w2[1], w2[0], w2[3], w2[2]] if q > 0 else w2), BOIS, '#d8b48a'); [s.tube([(q * (W / 2 + .20), yh - .17, z_), (0, yh + R_ - .01, z_)], .035, UNI, BL, 5) for z_ in (d / 2 + .18, -d / 2 - .18)]
            s.tube([(0, yh + R_ + .02, d / 2 + .2), (0, yh + R_ + .02, -d / 2 - .2)], .045, UNI, '#fff6ea', 6); s.tour([(0, 0), (.06, .05), (.0, .16)], UNI, '#ffc81f', 8, (0, yh + R_ + .03, d / 2 + .18))
            s.boite((0, y0 + .92, d / 2 + .03), (.78, 1.84, .05), PEINT, c2 if c2 != '#fff6ea' else c, b=.012, vert=1); s.boite((0, y0 + 1.88, d / 2 + .03), (.92, .09, .08), PEINT, BL, b=.01); [s.boite((q * .43, y0 + .93, d / 2 + .03), (.08, 1.86, .08), PEINT, BL, b=.01, vert=1) for q in (-1, 1)]; s.tour([(.13, 0), (.13, .03), (0, .03)], VERRE, BL, 14, (0, y0 + 1.5, d / 2 + .05)) if False else None; s.boite((.28, y0 + .95, d / 2 + .075), (.05, .05, .05), METAL, '#e8b64a', b=.01); [s.boite((0, y0 + y, d / 2 + .06), (.76, .08, .02), PEINT, BL, b=0) for y in (.35, 1.5)]
    def sousface(s, w, h, rise, z0, z1, deb=.35):
        """dessous d'un toit débordant, en planches (pignon face à +z, largeur w)"""
        k = rise / (w / 2); a, b, c = (-deb, h - k * deb - .06), (w / 2, h + rise - .06), (w + deb, h - k * deb - .06); s.quad((a[0], a[1], z0), (b[0], b[1], z0), (b[0], b[1], z1), (a[0], a[1], z1), BOIS, '#c9a27a'); s.quad((b[0], b[1], z0), (c[0], c[1], z0), (c[0], c[1], z1), (b[0], b[1], z1), BOIS, '#c9a27a')
    def enseigne(s, x, y, z, r, w, i, lay=ENS2, fond='#1f3a6b', ep=.08, cadre=True):
        """panneau peint, bande i de la planche d'enseignes"""
        h = w / 12 * 1.0
        with s.a((x, y, z), ry(r)): cadre and s.boite((0, h / 2, -ep / 2 - .004), (w + .16, h + .16, ep), PEINT, fond, b=.02, vert=0); s.quad((-w / 2, 0, .004), (w / 2, 0, .004), (w / 2, h, .004), (-w / 2, h, .004), lay, uv=(0, 1 - (i * 64 + 63) / 768, 1, 1 - (i * 64 + 1) / 768))
    def fusion(s): D = super().fusion(); D['n'] = D['n'] / np.maximum(np.linalg.norm(D['n'], axis=1, keepdims=True), 1e-9); return D
def bilan(g, D): return {int(k): int(n) for k, n in zip(*np.unique(D['lay'][D['t'][:, 0]], return_counts=True))}
