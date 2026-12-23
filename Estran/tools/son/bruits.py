"""Tous les bruitages d'Estran, fabriqués à la main : souffles, vagues, chocs, bois, pierre, cloches, foule, petites phrases d'accordéon.
   python bruits.py sortie/  ->  bruits.mp3 + sons.json, et trois fonds sonores en boucle"""
import sys, json
from solfege import *
R = np.random.default_rng(1986); PI2 = 2 * np.pi
def T(d): return np.arange(int(d * SR)) / SR
def souffle(d, pts, tilt=0., grain=0.):
    """bruit sculpté : pts = [(temps, fréquence centrale, largeur en octaves, niveau)] interpolés"""
    n = int(d * SR); W = 1024; H = 256; x = R.standard_normal(n + W * 2); w = np.hanning(W); y = np.zeros(n + W * 2); f = np.maximum(np.fft.rfftfreq(W, 1 / SR), 20); lf = np.log2(f); P = np.array(pts, float)
    for i in range(0, n + W, H):
        t = i / SR; c, b, a = (np.interp(t, P[:, 0], P[:, k]) for k in (1, 2, 3))
        if a <= 1e-4: continue
        g = np.exp(-.5 * ((lf - np.log2(max(c, 20))) / b) ** 2) * (f / 1000) ** tilt
        if grain: g = g * (1 + grain * R.uniform(-1, 1))
        y[i:i + W] += np.fft.irfft(np.fft.rfft(x[i:i + W] * w) * g) * w * a
    return y[W // 2:W // 2 + n] * 1.6
def env(d, a=.003, r=None, k=5.): t = T(d); return np.minimum(1, t / a) * np.exp(-k * t / d) * np.minimum(1, (d - t) / (r or .02))
def coup(d, f0, f1, k=30., a=.001, dur=6.): t = T(d); return np.sin(PI2 * np.cumsum(f1 + (f0 - f1) * np.exp(-k * t)) / SR) * env(d, a, k=dur)
def modes(d, L, a=.0008): t = T(d); return sum(g * np.sin(PI2 * f * t + i) * np.exp(-t * q) for i, (f, g, q) in enumerate(L)) * np.minimum(1, t / a)
def corde(d, f, amorti=.996, dur=.5):
    n = int(d * SR); p = int(SR / f); b = sosfilt(butter(1, 1200 + 5000 * dur, 'lp', fs=SR, output='sos'), R.uniform(-1, 1, p)); y = np.zeros(n); y[:p] = b
    from scipy.signal import lfilter
    a = np.zeros(p + 2); a[0] = 1; a[p] = -amorti * .5; a[p + 1] = -amorti * .5; e = np.zeros(n); e[:p] = b; return lfilter([1], a, e)
def onde(freq, harm): ph = PI2 * np.cumsum(freq) / SR; return sum(g * np.sin(ph * k) for k, g in harm)
def mix(d, *L):
    y = np.zeros(int(d * SR))
    for t, x, g in L: i = int(t * SR); m = min(len(x), len(y) - i); y[i:i + m] += x[:m] * g if m > 0 else 0
    return y
def salle(x, t60=.5, q=.25, plus=None): n = len(x) + int((plus or t60 * .8) * SR); x2 = np.pad(x, (0, n - len(x))); y = espace(np.stack([x2, x2], 1), t60, R).mean(1); return x2 + y * q
def sat(x, k): return np.tanh(x * k) / np.tanh(k)
def filtre(x, lo=None, hi=None, o=2):
    if lo: x = sosfilt(butter(o, lo, 'hp', fs=SR, output='sos'), x)
    if hi: x = sosfilt(butter(o, hi, 'lp', fs=SR, output='sos'), x)
    return x
def vocal(d, f0, form, vib=0): t = T(d); f = f0 if np.ndim(f0) else np.full(len(t), float(f0)); f = f * (1 + vib * np.sin(PI2 * 5.5 * t)); s = 2 * ((np.cumsum(f) / SR) % 1) - 1; return sum(sosfilt(butter(1, [c * .88, c * 1.12], 'bp', fs=SR, output='sos'), s) * g for c, g in form)
def cailloux(d, n, t0=0, t1=None, lo=300, hi=2600, g=1.):
    y = np.zeros(int(d * SR))
    for _ in range(n): f = np.exp(R.uniform(np.log(lo), np.log(hi))); k = modes(.12, [(f, 1, 60), (f * 1.52, .6, 80), (f * 2.31, .4, 100)]) * R.uniform(.2, 1); i = int(R.uniform(t0, (t1 or d) - .12) * SR); y[i:i + len(k)] += k[:len(y) - i]
    return y * g
def petit(prog, notes, d, v=92, rev=.35, bpm=60, plus=()):
    m = Morceau('x', bpm, 5, humain=.004, large=.9); p = m.pupitre(prog, vol=1, rev=rev)
    for t, n, l in notes: p.note(t, hz(n), l, v)
    for prog2, L, vol in plus: q = m.batterie(prog2 - 1000, vol=vol, rev=rev) if prog2 >= 1000 else m.pupitre(prog2, vol=vol, rev=rev); [q.note(t, hz(n) if isinstance(n, str) else n, l, v) for t, n, l in L]
    y, _ = m.rend('', d, 0, seul=True, queue=.5); return y.mean(1)
B = {}
def son(nom, vol=.8): return lambda f: B.__setitem__(nom, (f(), vol))
# ---------------------------------------------------------------- vent, eau
son('vent_monte', .8)(lambda: souffle(1.7, [(0, 260, .5, 0), (.5, 420, .45, .25), (1.2, 1100, .4, .8), (1.45, 1700, .4, 1), (1.7, 900, .6, 0)], grain=.15) + .5 * souffle(1.7, [(0, 500, .12, 0), (1.3, 1500, .1, .9), (1.7, 1900, .1, 0)]))
son('souffle', .75)(lambda: souffle(.62, [(0, 500, .6, 0), (.12, 1900, .6, 1), (.3, 1200, .7, .5), (.62, 400, .8, 0)]))
son('souffle_bas', .7)(lambda: souffle(1.3, [(0, 160, .7, 0), (.4, 300, .7, 1), (1.3, 120, .8, 0)], grain=.1))
son('tornade', .85)(lambda: sum(souffle(2.6, [(0, f * .6, .3, 0), (.5, f, .3, .7), (1.9, f * 1.7, .35, 1), (2.6, f, .5, 0)]) * (1 + .75 * np.sin(PI2 * np.cumsum(np.linspace(2.5, 7, int(2.6 * SR))) / SR + p)) for f, p in ((260, 0), (560, 2), (1150, 4))) * .6)
son('vague', .8)(lambda: souffle(2.7, [(0, 180, .9, 0), (.7, 380, .9, .6), (1.15, 900, 1.1, 1), (1.7, 1800, 1.0, .55), (2.7, 2600, .8, 0)], grain=.25))
son('jaillit', .8)(lambda: mix(1.5, (0, coup(.5, 150, 45, 14), .8), (0, souffle(1.5, [(0, 300, .8, 0), (.05, 900, 1.1, 1), (.4, 2200, .9, .7), (1.5, 3400, .7, 0)], grain=.4), 1), (.3, cailloux(1.1, 34, lo=900, hi=4200), .1)))
son('plonge', .8)(lambda: salle(mix(1.2, (0, coup(.35, 260, 60, 20), .7), (0, souffle(.7, [(0, 1200, 1, .9), (.25, 700, .9, .6), (.7, 300, .8, 0)], grain=.3), .9), *[(.25 + i * .085, onde(np.linspace(260 + i * 60, 520 + i * 90, 2600), [(1, 1)]) * np.hanning(2600), .3) for i in range(8)]), .7, .3))
def goutte(): n = 3600; return salle(onde(np.linspace(760, 1750, n) , [(1, 1), (2, .15)]) * np.exp(-np.linspace(0, 6, n)) * np.minimum(1, np.arange(n) / 90), 1.1, .5)
son('goutte', .7)(goutte)
son('pluie', .5)(lambda: souffle(3.6, [(0, 4200, .9, 0), (.7, 4200, .9, .8), (2.6, 3800, .9, .8), (3.6, 3600, .9, 0)], grain=.2) + .35 * souffle(3.6, [(0, 700, .9, 0), (1, 700, .9, .5), (3.6, 600, .9, 0)], grain=.3) + .12 * cailloux(3.6, 150, .3, 3.3, 1500, 6000))
def tonnerre(): x = souffle(3.0, [(0, 1600, 1.2, 1), (.10, 400, 1.2, 1), (.5, 110, 1.0, .9), (1.2, 80, .9, .7), (3.0, 55, .8, 0)], grain=.6); lf = np.interp(T(3.0), np.arange(0, 3.2, .16), R.uniform(.35, 1, 20)); return sat(x * lf, 2.2)
son('tonnerre', .95)(tonnerre)
# ---------------------------------------------------------------- frappes
son('frappe', .8)(lambda: mix(.4, (0, coup(.26, 210, 62, 34), 1), (0, souffle(.06, [(0, 2400, 1, 1), (.06, 900, 1, 0)]), .9), (.02, souffle(.36, [(0, 900, .7, .5), (.36, 300, .8, 0)]), .5)))
son('frappe_max', 1)(lambda: salle(sat(mix(1.2, (0, coup(.9, 240, 38, 16, dur=5), 1.3), (0, souffle(.09, [(0, 3200, 1.2, 1), (.09, 900, 1, 0)]), 1.3), (.01, souffle(1.1, [(0, 1600, 1, 1), (.25, 500, 1, .6), (1.1, 140, .9, 0)]), .9)), 1.8), .9, .3))
son('impact_sol', .9)(lambda: sat(mix(.9, (0, coup(.6, 130, 36, 12), 1.2), (0, souffle(.5, [(0, 800, 1.1, 1), (.5, 160, .9, 0)]), .8), (.03, cailloux(.7, 26, 0, .6, 260, 1500), .2)), 1.6))
son('explosion', 1)(lambda: salle(sat(mix(2.2, (0, coup(1.5, 160, 28, 7, dur=4), 1.4), (0, souffle(2.2, [(0, 2600, 1.4, 1), (.12, 700, 1.3, 1), (.8, 220, 1, .6), (2.2, 90, .9, 0)], grain=.4), 1.1), (.15, cailloux(1.8, 60, 0, 1.5), .18)), 2.4), 1.2, .3))
son('charge', .7)(lambda: (lambda t: (onde(110 * 2 ** (t * 1.7), [(1, .6), (2, .4), (3, .3), (5, .15)]) * (.6 + .4 * np.sin(PI2 * np.cumsum(6 + 16 * t) / SR)) * np.minimum(1, t / .5) * np.minimum(1, (1.15 - t) / .04) * .5 + souffle(1.15, [(0, 400, .5, 0), (1.05, 3800, .5, .9), (1.15, 4200, .5, 0)])))(T(1.15)))
son('choc', .85)(lambda: mix(.45, (0, coup(.3, 170, 70, 26), 1), (0, souffle(.22, [(0, 900, .9, 1), (.22, 300, .9, 0)]), .9)))
son('chute', .8)(lambda: mix(.7, (0, coup(.28, 120, 50, 20), 1), (.13, coup(.2, 95, 48, 20), .55), (0, souffle(.7, [(0, 700, .9, .8), (.2, 1200, .9, .6), (.7, 1800, .8, 0)], grain=.4), .7)))
son('saut', .6)(lambda: mix(.45, (0, coup(.12, 130, 80, 20), .6), (.02, souffle(.42, [(0, 500, .6, .2), (.12, 1500, .6, 1), (.42, 2600, .6, 0)]), .8)))
son('attrape', .8)(lambda: mix(.4, (0, coup(.16, 240, 110, 40), .9), (0, souffle(.12, [(0, 1700, .8, 1), (.12, 600, .8, 0)]), 1.1), (.05, souffle(.3, [(0, 2500, .6, .4), (.3, 1500, .6, 0)], grain=.5), .5)))
son('passe', .6)(lambda: mix(.22, (0, coup(.13, 230, 95, 45), 1), (0, souffle(.04, [(0, 2200, .9, 1), (.04, 1000, .9, 0)]), .7)))
son('passe_haute', .65)(lambda: mix(.5, (0, coup(.16, 210, 80, 40), 1), (0, souffle(.04, [(0, 2200, .9, 1), (.04, 1000, .9, 0)]), .7), (.03, souffle(.45, [(0, 600, .5, .2), (.15, 1300, .5, .6), (.45, 2000, .5, 0)]), .7)))
son('controle', .5)(lambda: mix(.14, (0, coup(.1, 180, 95, 50), 1), (0, souffle(.03, [(0, 1500, .9, 1), (.03, 800, .9, 0)]), .5)))
son('duel', .75)(lambda: mix(.65, (0, souffle(.35, [(0, 700, .5, 0), (.27, 2600, .4, 1), (.35, 1500, .6, 0)]), .8), (.27, modes(.38, [(1310, .5, 12), (2093, .4, 16), (3140, .25, 20)]), .5), (.27, coup(.2, 160, 70, 30), .8)))
son('course', .5)(lambda: mix(.95, *[(i * .135, mix(.12, (0, coup(.08, 110, 70, 30), .8), (0, souffle(.1, [(0, 900, .9, .8), (.1, 1800, .8, 0)]), .6)), .6 + .4 * (i % 2)) for i in range(7)]))
son('rate', .6)(lambda: mix(.5, (0, onde(np.linspace(220, 130, 9000), [(1, .8), (2, .4), (3, .25)]) * env(9000 / SR, .01, k=2), .6), (0, coup(.2, 120, 70, 20), .5)))
son('pique', .75)(lambda: mix(.8, (0, onde(np.linspace(2600, 520, int(.55 * SR)), [(1, .5), (2, .2)]) * np.linspace(0, 1, int(.55 * SR)) ** 1.4, .35), (0, souffle(.75, [(0, 3000, .4, 0), (.5, 1200, .5, 1), (.75, 300, .7, 0)]), .9)))
son('filet', .75)(lambda: mix(.75, (0, souffle(.5, [(0, 2600, .8, 1), (.09, 4200, .6, .8), (.5, 5200, .5, 0)], grain=.7), 1), (0, coup(.14, 160, 80, 30), .4), (.08, cailloux(.5, 40, 0, .35, 2500, 7000), .07)))
son('metal', .8)(lambda: salle(modes(1.1, [(412, .8, 5), (683, .6, 6), (1127, .6, 7), (1745, .45, 9), (2630, .3, 12), (3820, .2, 18)]) + mix(1.1, (0, coup(.1, 200, 90, 40), .6)), .8, .3))
# ---------------------------------------------------------------- matière des techniques
son('enclume', .85)(lambda: salle(modes(1.7, [(523, .5, 4), (1244, .8, 3.2), (2093, .7, 4), (3322, .5, 5), (4790, .35, 7), (6400, .2, 10)]) + mix(1.7, (0, coup(.3, 210, 60, 28), 1.1), (0, souffle(.05, [(0, 4500, 1, 1), (.05, 2500, 1, 0)]), .8)), 1.1, .35))
son('pierre', .85)(lambda: sat(mix(.7, (0, coup(.32, 150, 52, 22), 1.1), (0, modes(.3, [(233, .7, 16), (391, .5, 20), (640, .4, 28), (1130, .25, 40)]), .9), (0, souffle(.4, [(0, 1400, 1, .9), (.4, 400, 1, 0)], grain=.5), .7), (.06, cailloux(.6, 18, 0, .5), .25)), 1.5))
son('eboulement', .9)(lambda: sat(mix(2.1, (0, souffle(2.1, [(0, 200, 1, .3), (.3, 260, 1.1, 1), (1.3, 180, 1.1, .7), (2.1, 90, 1, 0)], grain=.6), 1.1), (0, cailloux(2.1, 120, 0, 1.9, 160, 1800), .3), *[(q, coup(.4, 120, 42, 16), .8) for q in (.1, .32, .62, 1.0)]), 1.7))
son('grondement', .85)(lambda: sat(souffle(2.0, [(0, 60, .7, 0), (.5, 85, .7, 1), (1.4, 75, .7, .9), (2.0, 60, .7, 0)], grain=.35) * 1.5 + .5 * souffle(2.0, [(0, 180, .6, 0), (.8, 220, .6, .7), (2.0, 160, .6, 0)], grain=.6), 2))
son('bois', .8)(lambda: modes(.5, [(196, .9, 14), (415, .7, 18), (703, .5, 24), (1190, .35, 34), (1830, .2, 50)]) + mix(.5, (0, souffle(.05, [(0, 1800, .9, 1), (.05, 900, .9, 0)]), .8)))
def racines(): t = T(1.5); y = filtre(R.standard_normal(len(t)) * (np.sin(PI2 * np.cumsum(18 + 40 * np.abs(np.sin(2.6 * t))) / SR) > .93), 180, 1600) * 3; return mix(1.5, (0, y * np.sin(np.pi * t / 1.5), .8), (0, souffle(1.5, [(0, 140, .8, 0), (.6, 260, .8, .8), (1.5, 140, .8, 0)], grain=.5), .8), *[(q, B['bois'][0], .4) for q in (.35, .7, 1.0)])
son('racines', .85)(racines)
son('claquement', .8)(lambda: mix(.4, (0, souffle(.09, [(0, 3600, 1.1, 1), (.09, 1300, 1, 0)]), 1.5), (0, coup(.14, 330, 110, 40), .6), (.03, souffle(.3, [(0, 1500, .8, .4), (.3, 600, .8, 0)]), .5)))
son('flamme', .8)(lambda: souffle(1.5, [(0, 300, .8, 0), (.10, 900, 1, 1), (.5, 520, 1, .8), (1.5, 300, .9, 0)], grain=.7) + .16 * cailloux(1.5, 46, .05, 1.3, 1200, 5200))
son('comete', .85)(lambda: mix(1.4, (0, onde(1500 * 2 ** (-T(1.3) * 1.5), [(1, .5), (1.5, .3), (2.02, .2)]) * np.sin(np.pi * T(1.3) / 1.3) ** .7, .35), (0, souffle(1.4, [(0, 3600, .5, 0), (.2, 3000, .6, .8), (1.0, 900, .7, 1), (1.4, 300, .8, 0)]), 1)))
son('eclat', .75)(lambda: salle(mix(1.1, *[(i * .035, modes(.8, [(f, .7, 7), (f * 2.76, .3, 11), (f * 5.4, .1, 18)]), .5) for i, f in enumerate((1319, 1760, 2217, 2637, 3520))], (0, souffle(.3, [(0, 6000, .7, .7), (.3, 9000, .6, 0)]), .4)), 1.2, .4))
son('aile', .65)(lambda: mix(.62, *[(q, souffle(.26, [(0, 350, .6, 0), (.1, 800, .7, 1), (.26, 400, .7, 0)]), g) for q, g in ((0, .8), (.2, 1), (.36, .6))]))
def goeland():
    def cri(d, f): t = T(d); u = t / d; h = f * (1 + .42 * np.sin(np.pi * u) ** .6 - .25 * u); return vocal(d, h, [(1500, 1), (2700, .8), (3900, .5)]) * np.sin(np.pi * u) ** .5
    return salle(filtre(mix(1.5, (0, cri(.42, 760), 1), (.5, cri(.26, 860), .8), (.82, cri(.22, 850), .7), (1.1, cri(.2, 800), .5)), 500) * 2, 1.2, .35)
son('goeland', .5)(goeland)
def baleine(): t = T(2.7); f = 190 * (1 + .55 * np.sin(np.pi * np.minimum(1, t / 1.5)) + .5 * np.maximum(0, t - 1.7) ** 1.5) * (1 + .012 * np.sin(PI2 * 5 * t)); return salle(onde(f, [(1, .8), (2, .45), (3, .25), (4, .12)]) * np.minimum(1, t / .35) * np.minimum(1, (2.7 - t) / .6), 2.2, .7)
son('baleine', .75)(baleine)
def serpent(): t = T(1.3); return souffle(1.3, [(0, 5200, .4, 0), (.2, 4600, .5, 1), (.9, 5600, .4, .7), (1.3, 6500, .4, 0)], grain=.3) * (.7 + .3 * np.sin(PI2 * 26 * t)) + mix(1.3, (0, souffle(1.1, [(0, 300, .6, .2), (.6, 600, .6, .7), (1.1, 300, .6, 0)]), .7))
son('serpent', .65)(serpent)
son('ardoise', .8)(lambda: modes(.5, [(880, .7, 22), (1420, .6, 26), (2350, .5, 32), (3900, .3, 44)]) + mix(.5, (0, souffle(.06, [(0, 3500, 1, 1), (.06, 1500, 1, 0)]), 1), (.05, cailloux(.4, 10, 0, .3, 1200, 4000), .3)))
son('pince', .8)(lambda: mix(.42, (0, B['ardoise'][0], .9), (.09, B['ardoise'][0], 1), (.09, coup(.2, 260, 90, 30), .8)))
son('valse', .6)(lambda: petit(21, [(0, 'A4', .4), (0, 'D5', .4), (.34, 'F5', .28), (.62, 'A5', .28), (.9, 'D6', .8), (.9, 'F5', .8)], 1.9, 92))
# ---------------------------------------------------------------- objets, lieux
son('corne', .85)(lambda: salle(sat(onde(np.full(int(1.9 * SR), 116.), [(k, 1 / k ** .8) for k in range(1, 12)]) + onde(np.full(int(1.9 * SR), 155.5), [(k, .7 / k ** .8) for k in range(1, 10)]), .5) * np.minimum(1, T(1.9) / .12) * np.minimum(1, (1.9 - T(1.9)) / .25), 2.4, .5))
def sirene(): t = T(2.6); f = 300 + 340 * np.sin(np.pi * np.minimum(1, t / 2.6)) ** .8; return salle(filtre(onde(f, [(k, 1 / k) for k in range(1, 9)]), 250, 3500) * np.minimum(1, t / .3) * np.minimum(1, (2.6 - t) / .5), 2, .6)
son('sirene', .6)(sirene)
def cloche(): return modes(4.2, [(147, .5, .7), (294, .9, .9), (349, .55, 1.2), (440, .5, 1.5), (588, .75, 1.7), (882, .4, 2.6), (1176, .3, 3.4), (1764, .15, 5)]) * np.minimum(1, (4.2 - T(4.2)) / .8)
son('cloche', .8)(lambda: filtre(cloche(), None, 2400) + .15 * mix(4.2, (0, souffle(.05, [(0, 2000, 1, 1), (.05, 900, 1, 0)]), 1)))
son('moteur', .7)(lambda: sat(filtre(onde(np.interp(T(2.6), [0, .5, 1.6, 2.6], [40, 62, 58, 34]) * (1 + .02 * np.sin(PI2 * 11 * T(2.6))), [(k, 1 / k ** .5) for k in range(1, 16)]), 60, 900), .8) * np.interp(T(2.6), [0, .3, 1.8, 2.6], [0, 1, .8, 0]) + .3 * souffle(2.6, [(0, 400, .9, 0), (.6, 600, .9, .8), (2.6, 300, .9, 0)]))
def sifflet():
    def s(d): t = T(d); return onde(2350 + 60 * np.sin(PI2 * 32 * t) + 90 * np.minimum(1, t / .03), [(1, 1), (2, .25), (3, .08)]) * (.65 + .35 * np.sin(PI2 * 32 * t)) * np.minimum(1, t / .012) * np.minimum(1, (d - t) / .03) + .3 * souffle(d, [(0, 4500, .5, .6), (d, 4500, .5, .4)])
    return salle(mix(.95, (0, s(.16), .8), (.24, s(.62), 1)), .8, .22)
son('sifflet', .42)(sifflet)
def gens(d, n, pts, aigu=1.):
    y = np.zeros(int(d * SR))
    for _ in range(n):
        L = R.uniform(.35, 1.1); t = T(L); f = R.choice([1, 1.9]) * R.uniform(105, 175) * aigu * (1 + R.uniform(-.12, .28) * t / L); F = [(R.uniform(500, 900), 1), (R.uniform(1000, 1700), .7), (R.uniform(2400, 3100), .3)]; v = vocal(L, f, F) * np.sin(np.pi * t / L) ** .6; i = int(R.uniform(0, d - L) * SR); y[i:i + len(v)] += v * np.interp(i / SR, *zip(*pts)) * R.uniform(.4, 1)
    return y
son('foule', .7)(lambda: salle(gens(2.8, 90, [(0, .4), (.7, 1), (1.6, .8), (2.8, .1)]) * .5 + souffle(2.8, [(0, 700, .9, 0), (.6, 900, .9, .7), (2.8, 700, .9, 0)], grain=.2) * .8, 1.3, .4))
son('clameur', .9)(lambda: salle(gens(3.4, 170, [(0, .7), (.35, 1.2), (1.8, .9), (3.4, .1)], 1.25) * .5 + souffle(3.4, [(0, 800, .9, .2), (.3, 1300, .9, 1), (1.6, 1100, .9, .8), (3.4, 700, .9, 0)], grain=.2), 1.5, .4))
son('coeur', .9)(lambda: mix(.65, (0, coup(.24, 82, 44, 18), 1), (.21, coup(.26, 70, 38, 16), .8), (0, filtre(coup(.2, 190, 90, 20), 120), .3)))
son('tictac', .5)(lambda: mix(.9, *[(q, modes(.07, [(f, .8, 70), (f * 1.7, .5, 90), (f * 2.9, .3, 120)]), g) for q, f, g in ((0, 2100, 1), (.45, 1650, .85))]))
# ---------------------------------------------------------------- pas
def pas(f, b, g, d=.13): return lambda: mix(d, (0, coup(.07, f, f * .55, 40), .8), (0, souffle(d, [(0, b, .8, 1), (d, b * 1.4, .8, 0)], grain=g), .7))
son('pas', .35)(pas(190, 2100, .3)); son('pas_sable', .35)(pas(95, 1100, .7, .19)); son('pas_bois', .4)(lambda: modes(.16, [(170, .9, 32), (340, .6, 40), (610, .35, 55)]) + mix(.16, (0, souffle(.03, [(0, 1500, .9, .6), (.03, 800, .9, 0)]), .6)))
# ---------------------------------------------------------------- papier, album, interface
son('papier', .55)(lambda: souffle(.34, [(0, 3000, .8, 0), (.05, 3800, .8, 1), (.13, 2600, .8, .35), (.2, 4200, .7, .8), (.34, 5200, .7, 0)], grain=.85))
son('page', .55)(lambda: mix(.5, (0, souffle(.4, [(0, 1300, .7, 0), (.13, 2600, .7, .8), (.3, 4000, .7, .5), (.4, 5200, .6, 0)], grain=.6), 1), (.34, coup(.09, 160, 90, 30), .4), (.34, souffle(.06, [(0, 1800, .9, .8), (.06, 900, .9, 0)]), .6)))
son('colle', .7)(lambda: mix(.4, (0, souffle(.14, [(0, 3000, .7, .3), (.12, 5000, .7, .7), (.14, 5200, .7, 0)], grain=.8), .7), (.14, coup(.12, 210, 90, 40), 1), (.14, souffle(.09, [(0, 1700, .9, 1), (.09, 700, .9, 0)]), .9)))
son('album', .6)(lambda: mix(.7, (0, B['page'][0], .9), (.12, coup(.16, 130, 70, 24), .8), (.2, souffle(.4, [(0, 2400, .8, .5), (.4, 4200, .7, 0)], grain=.6), .6)))
son('ui', .5)(lambda: mix(.09, (0, modes(.09, [(620, .8, 60), (1240, .35, 80), (1980, .2, 100)]), 1), (0, coup(.05, 260, 160, 40), .5)))
son('cran', .45)(lambda: mix(.07, (0, modes(.07, [(980, .7, 90), (1710, .5, 110)]), 1)))
son('fil', .4)(lambda: onde(np.linspace(520, 980, 5200), [(1, .8), (2, .2)]) * np.hanning(5200))
son('trace', .4)(lambda: mix(.2, (0, onde(np.linspace(420, 760, 6000), [(1, .7), (3, .12)]) * np.hanning(6000), .7), (0, souffle(.18, [(0, 2600, .6, .2), (.09, 4000, .6, .6), (.18, 5200, .6, 0)]), .5)))
son('signe', .6)(lambda: salle(mix(.5, (0, modes(.45, [(1175, .7, 8), (2350, .3, 12), (3525, .12, 18)]), 1), (0, souffle(.2, [(0, 3000, .6, .5), (.2, 6000, .6, 0)]), .4)), .8, .3))
son('voix', .32)(lambda: vocal(.075, np.linspace(212, 196, int(.075 * SR)), [(620, 1), (1250, .6), (2600, .25)]) * np.hanning(int(.075 * SR)) ** .6 * 2.4)
son('fuite', .6)(lambda: mix(.7, *[(i * .075, mix(.09, (0, coup(.07, 170 + i * 12, 90, 36), .8), (0, souffle(.07, [(0, 1500, .9, .7), (.07, 2400, .8, 0)]), .5)), 1 - i * .1) for i in range(8)]))
# ---------------------------------------------------------------- petites phrases (de vrais instruments)
suite = lambda s, pas, l=1.1, t0=0: [(t0 + i * pas, n, pas * l) for i, n in enumerate(s.split())]
son('valide', .55)(lambda: petit(12, suite('A5 D6', .075, 2), .5)); son('ramasse', .6)(lambda: petit(12, suite('D5 A5 D6', .065, 2), .6)); son('objectif', .6)(lambda: petit(21, suite('D5 A5', .13), .7, 84, plus=[(12, suite('D6 A6', .13), .7)]))
son('valide_tech', .7)(lambda: petit(61, [(0, 'D4', .5), (0, 'A4', .5), (0, 'D5', .5)], .8, 104, plus=[(47, [(0, 'D2', .4)], .9), (9, suite('A6 D7', .06, 3), .5)]))
son('trouve', .7)(lambda: petit(46, suite('D5 F#5 A5 D6 F#6 A6', .07, 3), 1.2, plus=[(9, [(.42, 'D7', .8)], .5)])); son('titre', .8)(lambda: petit(46, suite('D4 E4 F4 A4 D5 E5 F5 A5', .06, 6), 2.2, 86, .6, plus=[(49, [(0, 'D3', 1.8), (0, 'A3', 1.8), (.1, 'F4', 1.8)], .8), (14, [(.45, 'D5', 1.4)], .5)]))
son('recrue', .85)(lambda: petit(21, [(0, 'D5', .22), (.22, 'E5', .1), (.33, 'F#5', .2), (.55, 'A5', .9)], 1.9, 96, plus=[(61, [(.55, n, .8) for n in ('D4', 'F#4', 'A4')], .8), (1000, [(0, 38, .1), (.11, 38, .1), (.22, 38, .1), (.33, 38, .1), (.44, 38, .1), (.55, 49, .1), (.55, 36, .1)], .7), (24, [(.55, n, 1) for n in ('D3', 'A3', 'D4', 'F#4')], .8)]))
son('appris', .95)(lambda: petit(61, [(0, 'D4', .3), (0, 'A4', .3), (.32, 'E4', .12), (.45, 'F#4', .3), (.45, 'D5', .3), (.8, 'A4', 1.3), (.8, 'D5', 1.3), (.8, 'F#5', 1.3)], 2.6, 108, .5, plus=[(52, [(.8, n, 1.4) for n in ('D4', 'A4', 'D5', 'F#5')], .8), (47, [(0, 'D2', .3), (.45, 'A2', .3), (.8, 'D2', 1)], .9), (46, suite('D5 E5 F#5 A5 D6 E6 F#6 A6', .05, 6, .8), .7), (1000, [(.8, 49, .1), (.8, 36, .1), (.62, 38, .1), (.71, 38, .1)], .7)]))
son('gagne', .9)(lambda: petit(56, [(0, 'D5', .1), (.11, 'D5', .1), (.22, 'D5', .1), (.33, 'F#5', .3), (.65, 'E5', .14), (.8, 'A5', 1.2)], 2.3, 108, plus=[(61, [(.33, 'A4', .3), (.33, 'D4', .3), (.8, 'D4', 1.2), (.8, 'F#4', 1.2), (.8, 'D5', 1.2)], .9), (1000, [(0, 38, .1), (.11, 38, .1), (.22, 38, .1), (.33, 36, .1), (.33, 49, .1), (.8, 57, .1), (.8, 36, .1)], .7)]))
son('perd', .7)(lambda: petit(21, [(0, 'A4', .4), (.42, 'F4', .4), (.84, 'E4', .4), (1.3, 'D4', 1.1), (1.3, 'A3', 1.1)], 2.6, 78, plus=[(42, [(0, 'D3', 1.2), (1.3, 'D2', 1.2)], .8)]))
# ---------------------------------------------------------------- les marais (toujours à la fin : l'ordre des tirages au sort des sons précédents ne change pas)
bulle = lambda f0, f1, d=.06: (lambda n: onde(np.linspace(f0, f1, n), [(1, 1), (2, .12)]) * np.exp(-np.linspace(0, 5, n)) * np.minimum(1, np.arange(n) / 60))(int(d * SR))
son('pas_eau', .5)(lambda: salle(mix(.30, (0, souffle(.16, [(0, 900, .8, .9), (.05, 1500, .8, .6), (.16, 700, .7, 0)], grain=.4), .7), (0, coup(.08, 170, 80, 40), .5), (.05, bulle(520, 1050), .35), (.11, bulle(700, 1300, .05), .25)), .4, .2))
son('eau_file', .7)(lambda: souffle(3.0, [(0, 500, .7, 0), (.5, 700, .8, .55), (1.6, 950, .8, .7), (2.4, 800, .8, .4), (3.0, 600, .7, 0)], grain=.45) * .7 + mix(3.0, *[(R.uniform(.2, 2.6), bulle(f, f * R.uniform(1.5, 2.1), R.uniform(.04, .09)), R.uniform(.12, .4)) for f in np.exp(R.uniform(np.log(380), np.log(1500), 46))]))
def grincement(): d = 1.1; t = T(d); f = 215 + 60 * np.sin(np.pi * t / d) + 12 * np.sin(PI2 * 7 * t); g = np.sin(np.pi * np.minimum(1, t / d)) ** .7 * (.55 + .45 * np.sign(np.sin(PI2 * np.cumsum(16 + 22 * np.sin(np.pi * t / d)) / SR))); x = filtre(onde(f, [(1, .5), (2, .7), (3, .5), (5, .35), (7, .2)]) * filtre(g, None, 260, 1), 180, 3000); return salle(mix(d + .1, (0, x, .8), (0, modes(.5, [(142, .6, 14), (236, .4, 18)]), .35)), .5, .25)
son('grince', .5)(grincement)
def rieuse(): # mouette rieuse : trois « krii » râpeux qui descendent
    def cri(d, f): n = int(d * SR); u = np.linspace(0, 1, n); q = f * (1 + .10 * np.sin(np.pi * u) - .22 * u ** 2) * (1 + .018 * np.sin(PI2 * 62 * u * d)); return sat(onde(q, [(1, .6), (2, .8), (3, .5), (4, .25)]) * np.sin(np.pi * u ** .6) ** .8, 1.6)
    return salle(filtre(mix(1.5, (0, cri(.30, 940), .8), (.38, cri(.24, 900), .65), (.68, cri(.42, 860), .8)), 500, 4200), 1.4, .4)
son('mouette', .5)(rieuse)
def fond_marais(n):
    """clapots espacés, un froissement de roseaux, une échasse et une avocette au loin. Du silence entre tout : jamais de souffle continu."""
    N = int((n + 1.5) * SR); y = np.zeros((N, 2)); pose = lambda t, x, p, g: (lambda i: [y.__setitem__((slice(i, i + len(x[:N - i])), c), y[i:i + len(x[:N - i]), c] + x[:N - i] * g * q) for c, q in ((0, 1.4 * (1 - p)), (1, 1.4 * p))])(int(t * SR))
    for t, p in ((.7, .3), (1.1, .34), (4.6, .72), (5.1, .7), (8.3, .2), (11.2, .6), (11.5, .62)): pose(t, bulle(R.uniform(420, 760), R.uniform(900, 1500), .09), p, .5); pose(t, filtre(souffle(.5, [(0, 500, .7, 0), (.08, 800, .7, .7), (.5, 500, .6, 0)], grain=.4), 200, 1600), p, .32)
    for t, p in ((2.6, .8), (9.2, .25)): v = filtre(souffle(2.2, [(0, 1500, .6, 0), (.8, 2100, .6, .5), (1.2, 1900, .6, .35), (2.2, 1500, .6, 0)], grain=.6), 600, 3200); pose(t, v * (.6 + .4 * np.sin(np.linspace(0, 46, len(v)))), p, .22)
    kip = lambda f: filtre(onde(np.linspace(f, f * .86, 3600), [(1, 1), (2, .4)]) * np.hanning(3600), 700, 4500); [pose(6.4 + i * .19, kip(1750), .82, .16) for i in range(5)]; [pose(12.6 + i * .34, kip(1320), .22, .15) for i in range(3)]; return y + espace(y, 1.8, R) * .35
def fonds():
    n = 14.; k = int(1.5 * SR)
    def boucle(y): y = y.copy(); y[:k] = y[:k] * np.linspace(0, 1, k)[:, None] ** .5 + y[-k:] * np.linspace(1, 0, k)[:, None] ** .5; return y[:-k]
    st = lambda f: np.stack([f(), f()], 1); on = lambda ph: [(t, 380 + 500 * max(0, np.sin(PI2 * (t / 5.17 + ph))) ** 2, 1.0, .22 + .5 * max(0, np.sin(PI2 * (t / 5.17 + ph))) ** 2) for t in np.arange(0, n + 1.6, .25)]
    # la mer : de petites vagues séparées par du vrai silence, sourdes, qui viennent chacune d'un côté. Jamais de souffle continu (retour d'Antoine : « insupportable »)
    N = int((n + 1.5) * SR); mer = np.zeros((N, 2)); g = filtre(B['goeland'][0], None, 2600)
    for t, a, p in ((.9, 1., .3), (5.6, .7, .7), (9.4, .9, .45)):
        v = souffle(3.4, [(0, 240, .7, 0), (.9, 330, .7, .5), (1.4, 520, .8, 1), (2.1, 420, .8, .35), (3.4, 260, .7, 0)], tilt=-.25); v = filtre(v, 90, 900); i = int(t * SR); v = v[:N - i]; mer[i:i + len(v), 0] += v * a * (1 - p) * 1.4; mer[i:i + len(v), 1] += v * a * p * 1.4
    for t, v, p in ((4.3, .22, .8), (8.2, .14, .2)): i = int(t * SR); mer[i:i + len(g), 0] += g * v * p; mer[i:i + len(g), 1] += g * v * (1 - p)
    public = np.stack([gens(n + 1.5, 420, [(0, 1), (n + 1.5, 1)]), gens(n + 1.5, 420, [(0, 1), (n + 1.5, 1)])], 1) * .16 + st(lambda: souffle(n + 1.5, [(t, 750 + 150 * np.sin(t), .9, .3 + .08 * np.sin(t * 1.7)) for t in np.arange(0, n + 1.6, .5)], grain=.1)); public = public + espace(public, 1.4, R) * .5
    temp = st(lambda: souffle(n + 1.5, [(t, 420 + 260 * np.sin(t * .9) + 120 * np.sin(t * 2.3), .5, .55 + .3 * np.sin(t * 1.1)) for t in np.arange(0, n + 1.6, .2)], grain=.15))
    return dict(mer=boucle(mer), public=boucle(public), tempete_fond=boucle(temp), marais_fond=boucle(fond_marais(n)))
if __name__ == '__main__':
    d = sys.argv[1]; os.makedirs(d, exist_ok=True); L = []; I = {}; t = .06; cible = .30
    for k, (x, v) in B.items():
        x = filtre(np.asarray(x, float), 45); w = 2205; e = np.sqrt(np.convolve(x ** 2, np.ones(w) / w, 'same')).max(); x = x * min(cible * v / (e + 1e-9), .92 * max(v, .5) / (np.abs(x).max() + 1e-9)); q = min(300, len(x) // 6); x[-q:] *= np.linspace(1, 0, q); q2 = 40; x[:q2] *= np.linspace(0, 1, q2); s = np.where(np.abs(x) > .0012)[0]; x = x[:s[-1] + 400]; I[k] = [round(t, 4), round(len(x) / SR, 4)]; L += [np.zeros(0), x, np.zeros(int(.09 * SR))]; t += len(x) / SR + int(.09 * SR) / SR
    y = np.concatenate([np.zeros(int(.06 * SR))] + L)
    if 'fonds' not in sys.argv: ecrit(y, f'{d}/bruits.mp3', 112); json.dump(I, open(f'{d}/bruits.json', 'w')); print(len(I), 'bruits', f'{len(y) / SR:.1f}s', os.path.getsize(f'{d}/bruits.mp3') // 1024, 'Ko')
    for k, x in fonds().items(): x = x * .16 / np.sqrt((x ** 2).mean()); ecrit(np.concatenate([x[-SR // 5:], x, x[:SR // 5]]), f'{d}/{k}.mp3', 80); json.dump(dict(ls=.1, le=round(.1 + len(x) / SR, 5)), open(f'{d}/{k}.json', 'w')); print(k, os.path.getsize(f'{d}/{k}.mp3') // 1024, 'Ko')
