"""Matières et enseignes propres au jeu, peintes par calcul comme celles de la tranche -> assets/lieux/tex.webp (7 x 1 cases de 768)
0 enseignes du port (remplace la planche de la tranche) 1 enseignes des lieux 2 chaume 3 vase 4 béton 5 enseignes des marais 6 sel ; plus le gazon et le sable de jeu -> assets/lieux/sols.webp (2 x 1)"""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'slice')); import numpy as np, textures as T; from textures import *; from concurrent.futures import ProcessPoolExecutor
O, J, B, N_, R, V_, C = '#1d3266', '#ffc81f', '#fff6e4', '#1b2238', '#b8322a', '#2f6f5e', '#fbf6ea'
PORT = [('BAR DU MÔLE', R, B, J), ('GAUFRES SUZON', C, '#d9442e', '#d9442e'), ('VOILERIE RIOU', '#d95f8c', '#ffffff', '#ffd6e4'), ('LES BERNICLES', O, J, J), ('CHANTIER TANGUY', V_, B, J), ('BOULANGERIE', '#f7c95a', '#6a2f14', '#6a2f14'), ('CRIÉE DE PORT-GRÈVE', '#1f5f7a', B, '#9fd4e6'), ('ROZ AVEL', O, '#ffffff', J)]
LIEUX = [('COMPAGNIE DES DIGUES', '#ff6a3a', N_, N_), ('ACCÈS INTERDIT', N_, '#ff6a3a', '#ff6a3a'), ('PLACE DE LA FINALE', O, '#ffffff', J), ('PHARE DE LA VIEILLE', C, '#c6262e', '#c6262e'), ('1986', '#cfc4b0', '#5a4a3a', '#8a7a66'), ('SALORGE DE KERHALEN', '#f4ead4', '#22496a', '#22496a'), ('STADE DU MULON', '#2f7f74', '#ffffff', J), ('MARIE-GALANTE', '#c8452f', '#ffffff', '#ffd6c0'), ('PETITE OURSE', '#2f7f74', '#ffffff', '#bfe6dc'), ('GOÉLETTE', '#f0b62a', '#4a2f10', '#4a2f10'), ('LE GOÉMON', '#1b2f57', '#ffffff', '#9fc4ea'), ('ABGRALL ET FILS', '#e9edf2', '#22496a', '#22496a')]
MARAIS = [('KERHALEN', '#f4ead4', '#22496a', '#22496a'), ('VANNE 12', N_, '#ff6a3a', '#ff6a3a'), ('FLEUR DE SEL', '#fbf6ea', '#c2577a', '#c2577a'), ("AUBERGE DE L'ÉCHASSE", '#2f6fa8', '#ffffff', '#f4c84a'), ('LE MOULIN', '#6a4a34', B, J), ('LES ŒILLETS', '#c2577a', '#ffffff', '#ffd6e4'), ('LA VASIÈRE', '#5f7f9a', '#ffffff', '#cfe2ee'), ('PORT-GRÈVE 4 KM', O, '#ffffff', J), ('MIEL DES ROSELIÈRES', '#f0b62a', '#4a2f10', '#4a2f10'), ('BUVETTE', '#d9442e', B, J), ('FEST-NOZ SAMEDI', '#4a3a7a', '#ffffff', '#f4c84a'), ('ÉCOLE DE KERHALEN', '#3f8a7a', '#ffffff', '#cfeadf')]
def bandes(L):
    im = Image.new('RGB', (N, N), '#fbf6ea'); d = ImageDraw.Draw(im); fn = lambda s: ImageFont.truetype(POL, s)
    for i, (t, f, c, l) in enumerate(L):
        y = i * 64; d.rectangle([0, y, N, y + 64], fill=f); d.rounded_rectangle([7, y + 6, N - 8, y + 57], 8, outline=l, width=3); s = 40
        while d.textlength(t, font=fn(s)) > N - 90: s -= 1
        d.text((N / 2, y + 31), t, font=fn(s), fill=c, anchor='mm'); [d.ellipse([x - 5, y + 26, x + 5, y + 36], fill=l) for x in (24, N - 25)]
    return im
grain = lambda im, a=101: np.asarray(im) / 255. * (1 + .025 * bruit(9, a) + .02 * bruit(5, a + 1))[..., None]
def ens1(): T.SIG[:] = PORT; return enseignes()
def ens2(): return grain(bandes(LIEUX), 111)
def chaume():
    """paille en couches : brins verticaux, lits superposés, dessous sombres"""
    n = 7; f = (Y * n + .10 * bruit(4, 201, 3)) % 1; br = bruit(70, 202, 2, (1.6, .10)); br2 = bruit(150, 203, 1, (1.4, .07)); c = mix(hx('#a57c40'), hx('#e6c680'), np.clip(.55 + .22 * br + .14 * br2, 0, 1)); c = c * (1 + .06 * bruit(5, 204, 3))[..., None]; c = mix(c, c * hx('#8c8a78'), st(.6, 1.8, bruit(4, 205, 3)) * .55); omb = st(.80, .99, f) * .42 + st(.14, .0, f) * -.16; return kuwahara(np.clip(c * (1 - omb)[..., None], 0, 1.2), 3)
def vase():
    r = bruit(7, 211, 4, (.8, 1.3)); c = mix(hx('#7d7466'), hx('#a99c86'), st(-1.4, 1.4, r)); fl = st(.3, 1.2, bruit(5, 212, 3)); c = mix(c, hx('#6b6a63'), fl * .6); rid = np.sin((Y * 11 + .45 * bruit(4, 213, 3) * .3) * 2 * np.pi); c = c * (1 + .05 * rid * st(-.2, .8, bruit(3, 214, 2)))[..., None]; c = mix(c, hx('#7f8a5c'), st(1.5, 2.3, bruit(13, 215, 3)) * .7); return kuwahara(c, 4)
def beton():
    c = np.ones((N, N, 3)) * hx('#dfe0df') * (1 + .028 * bruit(6, 221, 5) + .018 * bruit(60, 222, 2))[..., None]; fx, fy = (X * 2) % 1, (Y * 3) % 1; j = np.minimum(np.minimum(fx, 1 - fx) / 2, np.minimum(fy, 1 - fy) / 3); c = c * (1 - .26 * (1 - st(.0014, .0042, j)))[..., None]; c = c * (1 + .06 * st(.004, .010, j) * (1 - st(.010, .018, j)))[..., None]
    for a in (.25, .75):
        for b in (.25, .75): d = np.hypot((fx - a) / 2, (fy - b) / 3); c = c * (1 - .30 * (1 - st(.006, .009, d)))[..., None]
    co = st(.5, 2., bruit(16, 223, 3, (1.6, .16))); c = mix(c, c * hx('#b9b3a4'), co * .75); return kuwahara(c, 4)
def ens3(): return grain(bandes(MARAIS), 121)
def sel():
    """croûte de sel : blanc cassé, creux bleutés et mauves, petits grains, éclats"""
    a = bruit(6, 251, 5); b = bruit(22, 252, 3); g = bruit(110, 253, 1); c = mix(hx('#dfe0f0'), hx('#fffdf8'), st(-1.5, .8, a * .7 + b * .6)); c = mix(c, hx('#f6dfe2'), st(.5, 1.7, bruit(4, 254, 3)) * .40); c = c * (1 + .035 * np.clip(g, -2, 2))[..., None]; c = mix(c, hx('#c9cce2'), st(1.2, 2.2, -b) * .5); c = kuwahara(np.clip(c, 0, 1), 2); return mix(c, np.ones(3), st(2.1, 2.7, bruit(140, 255, 1)) * .9)
def gazon():
    """herbe de terrain vue de haut : touches couchées par la tonte, brins clairs, quelques fleurs"""
    t = st(-1.5, 1.5, bruit(7, 231, 4)); c = mix(hx('#5fae3f'), hx('#8fce54'), t); r = np.random.RandomState(5); im = Image.fromarray((np.clip(c, 0, 1) * 255).astype('u1')); d = ImageDraw.Draw(im); pal = ['#4f9c37', '#6dbb46', '#7cc64e', '#9ad860', '#5aa93d', '#b2e472']
    for i in range(15000):
        x, y = r.rand(2) * N; a = r.normal(-1.57, .55); l = r.uniform(5, 13); k = pal[r.randint(0, 5) if i < 12500 else 5]; e = (np.cos(a) * l, np.sin(a) * l)
        for ox in (-N, 0, N):
            for oy in (-N, 0, N):
                if -20 < x + ox < N + 20 and -20 < y + oy < N + 20: d.line([x + ox, y + oy, x + ox + e[0], y + oy + e[1]], fill=k, width=2 if i % 3 else 3)
    return kuwahara(np.asarray(im) / 255., 2)
def sable2():
    c = mix(hx('#e3c58c'), hx('#f7e6bd'), st(-1.6, 1.6, bruit(5, 241, 5))); rid = np.sin((Y * 15 + .55 * bruit(4, 242, 3) * .35) * 2 * np.pi); m = st(-.4, .7, bruit(3, 243, 2)); c = c * (1 + (.055 * st(-.2, .9, rid) - .05 * st(.2, -.9, rid)) * m)[..., None]; c = mix(c, hx('#c9a874'), st(1.7, 2.4, bruit(50, 244, 2)) * .6); c = mix(c, hx('#fff6e0'), st(2.0, 2.6, bruit(70, 245, 2)) * .9); return kuwahara(c, 3)
def g(i): return [ens1, ens2, chaume, vase, beton, ens3, sel, gazon, sable2][i]()
if __name__ == '__main__':
    from fontTools.ttLib import TTFont; import glob
    F = [p for p in glob.glob('assets/fonts/*') if 'ela' in p.lower()][0]; t = TTFont(F); t.flavor = None; t.save(POL)
    with ProcessPoolExecutor(4) as ex: L = list(ex.map(g, range(9)))
    for nom, S in (('tex', L[:7]), ('sols', L[7:])): im = Image.fromarray((np.clip(np.concatenate(S, 1), 0, 1) * 255).astype('u1')); im.save(f'assets/lieux/{nom}.webp', quality=84, method=6); im.resize((im.width // 3, im.height // 3)).save(f'{sys.argv[1]}/{nom}.png'); print(nom, os.path.getsize(f'assets/lieux/{nom}.webp') // 1024, 'Ko', [np.round(c.mean((0, 1)), 2).tolist() for c in S])
