"""Petit atelier de composition : notation courte -> MIDI par pupitre -> FluidSynth -> mixage (espace, égalisation, boucle sans couture)."""
import re, os, subprocess, tempfile, json
import numpy as np, mido
from scipy.io import wavfile
from scipy.signal import fftconvolve, butter, sosfilt
SR = 44100; SF2 = '/usr/share/sounds/sf2/FluidR3_GM.sf2'
N = {'C': 0, 'D': 2, 'E': 4, 'F': 5, 'G': 7, 'A': 9, 'B': 11}
def hz(n):
    m = re.fullmatch(r'([A-G])([#b]?)(-?\d)', n); return 12 * (int(m[3]) + 1) + N[m[1]] + {'#': 1, 'b': -1, '': 0}[m[2]]
Q = {'': (0, 4, 7), 'm': (0, 3, 7), '7': (0, 4, 7, 10), 'm7': (0, 3, 7, 10), 'M7': (0, 4, 7, 11), 'sus4': (0, 5, 7), 'sus2': (0, 2, 7), 'add9': (0, 4, 7, 14), 'madd9': (0, 3, 7, 14), 'dim': (0, 3, 6), '5': (0, 7), '6': (0, 4, 7, 9)}
def accord(s):
    b = None
    if '/' in s: s, b = s.split('/')
    m = re.fullmatch(r'([A-G][#b]?)(.*)', s); r = hz(m[1] + '0') % 12; return r, Q[m[2]], (hz(b + '0') % 12 if b else r)
def grille(s, per=4):
    """'Dm C | Bb:2 A:2' : chaque accord dure une mesure sauf indication :temps -> [(debut, duree, accord)]"""
    t = 0; L = []
    for x in s.replace('|', ' ').split():
        a, _, d = x.partition(':'); d = float(d) if d else per; L.append((t, d, a)); t += d
    return L, t
def voix(ch, centre, n=3):
    r, q, _ = accord(ch); P = []
    for iv in q: p = r + iv; P += [p + 12 * k for k in range(0, 10)]
    P = sorted(P, key=lambda p: abs(p - centre)); out = []
    for p in P:
        if all((p - o) % 12 for o in out): out.append(p)
        if len(out) >= min(n, len(q)): break
    return sorted(out)
class Pupitre:
    def __init__(s, morceau, prog, vol=1., pan=0., rev=.25, canal=0, grave=0, aigu=0, banque=0, tr=0, sat=0): s.m, s.prog, s.vol, s.pan, s.rev, s.canal, s.grave, s.aigu, s.banque, s.tr, s.sat = morceau, prog, vol, pan, rev, canal, grave, aigu, banque, tr, sat; s.n = []; s.cc = []
    def note(s, t, p, d, v): s.n.append((t, p + s.tr, d, v)); return s
    def mel(s, t, txt, v=90, leg=.95, tr=0, acc=6):
        """'D5 E5/ F5. A5:3 r' : / = moitié, . = pointé, :x = temps ; ~ devant = petite note d'agrément"""
        t0 = t
        for k in txt.replace('|', ' ').split():
            m = re.fullmatch(r'(~?)(r|[A-G][#b]?-?\d)(//|/\.|/|\.)?(?::([\d.]+))?', k); assert m, k
            d = float(m[4]) if m[4] else {None: 1, '/': .5, '//': .25, '/.': .75, '.': 1.5}[m[3]]
            if m[1]: s.note(t - .11, hz(m[2]) + tr, .1, v - 14); continue
            if m[2] != 'r': s.note(t, hz(m[2]) + tr, d * leg, v + (acc if abs((t - t0) % 2) < .01 else 0))
            t += d
        return t
    def nappe(s, t, g, centre=60, v=60, n=3, leg=1.02, per=4):
        L, T = grille(g, per)
        for a, d, c in L:
            for p in voix(c, centre, n): s.note(t + a, p, d * leg, v)
        return t + T
    def coups(s, t, g, ryt, centre=60, v=80, n=3, pas=.25, leg=.8, per=4):
        """rythme en pas : X fort, x normal, o faible, - tenu, . silence ; répété sur la grille"""
        L, T = grille(g, per)
        k = 0
        while k * pas < T - 1e-6:
            c = ryt[k % len(ryt)]
            if c in 'Xxo':
                d = 1
                while ryt[(k + d) % len(ryt)] == '-' and d < 64: d += 1
                a = next(q for q in reversed(L) if q[0] <= k * pas + 1e-6)[2]
                for p in (voix(a, centre, n) if n else puissance(a, centre)): s.note(t + k * pas, p, d * pas * leg, v + {'X': 14, 'x': 0, 'o': -22}[c])
            k += 1
        return t + T
    def arpege(s, t, g, ordre, centre=60, v=70, pas=.5, n=3, leg=1.6, per=4, acc=8):
        L, T = grille(g, per); k = 0
        while k * pas < T - 1e-6:
            a = next(q for q in reversed(L) if q[0] <= k * pas + 1e-6); V = voix(a[2], centre, n); i = ordre[k % len(ordre)]; k += 1
            if i is None: continue
            o, r = divmod(i, len(V)); s.note(t + (k - 1) * pas, V[r] + 12 * o, pas * leg, v + (acc if (k - 1) % len(ordre) == 0 else 0))
        return t + T
    def basse(s, t, g, ryt, oct=2, v=90, pas=.5, leg=.9, per=4):
        """rythme : 0 fondamentale, 5 quinte, 8 octave, 3 tierce, - tenu, . silence"""
        L, T = grille(g, per); k = 0
        while k * pas < T - 1e-6:
            c = ryt[k % len(ryt)]
            if c not in '.-':
                d = 1
                while ryt[(k + d) % len(ryt)] == '-' and d < 64: d += 1
                a = next(q for q in reversed(L) if q[0] <= k * pas + 1e-6)[2]; r, q, b = accord(a); base = b if c == '0' else r; p = 12 * (oct + 1) + base + {'0': 0, '5': 7 if len(q) < 3 or q[2] == 7 else 6, '8': 12, '3': q[1]}[c]
                if p > 12 * (oct + 1) + 16: p -= 12
                s.note(t + k * pas, p, d * pas * leg, v + (8 if k % len(ryt) == 0 else 0))
            k += 1
        return t + T
    def enfle(s, t0, t1, a, b):
        for i in range(17): s.cc.append((t0 + (t1 - t0) * i / 16, 11, int(a + (b - a) * i / 16)))
def puissance(c, centre):
    r = accord(c)[0]; p = r + 12 * round((centre - r) / 12); return [p, p + 7, p + 12]
BAT = {'k': 36, 's': 38, 'h': 42, 'H': 46, 'c': 49, 'r': 51, 't': 45, 'T': 41, 'u': 48, 'b': 54, 'm': 70, 'l': 39, 'S': 40, 'C': 57, 'x': 37, 'o': 43, 'g': 56}
class Batterie(Pupitre):
    def boucle(s, t, mes, /, pas=.25, per=4, v=92, **L):
        """k='X...x...' par instrument"""
        for i in range(int(round(mes * per / pas))):
            for q, ryt in L.items():
                c = ryt[i % len(ryt)]
                if c in 'Xxo': s.note(t + i * pas, BAT[q], .1, v + {'X': 16, 'x': 0, 'o': -30}[c])
        return t + mes * per
class Morceau:
    def __init__(s, nom, bpm, graine=1, swing=0, humain=.006, large=1., gain=-15., air=.7): s.nom, s.bpm, s.swing, s.humain, s.large, s.lufs, s.air = nom, bpm, swing, humain, large, gain, air; s.P = []; s.rang = []; s.rng = np.random.default_rng(graine)
    def pupitre(s, prog, **k): p = Pupitre(s, prog, **k); s.P.append(p); return p
    def batterie(s, kit=0, **k): p = Batterie(s, kit, canal=9, banque=128, **k); s.P.append(p); return p
    def _midi(s, p, f, fin, boucle0, rep):
        mf = mido.MidiFile(ticks_per_beat=960); tr = mido.MidiTrack(); mf.tracks.append(tr); E = []; q = 60 / s.bpm
        def T(t):
            if s.swing: b = np.floor(t); r = t - b; r = r * (1 + s.swing) if r <= .5 else (.5 * (1 + s.swing)) + (r - .5) * (1 - s.swing); t = b + r
            return t
        def pose(L, dec, a, b):
            for (t, pit, d, v) in L:
                if t < a - .2 or t >= b - 1e-6: continue
                h = s.rng.normal(0, s.humain) / q; t0 = max(0, T(t) + dec + h); t1 = max(t0 + .03, T(t + d) + dec + h * .5); E.append((t0, 1, pit, int(np.clip(v + s.rng.normal(0, 3.5), 12, 127)))); E.append((t1, 0, pit, 0))
        pose(p.n, 0, -1, fin); [E.append((t, 2, c, v)) for t, c, v in p.cc if t < fin]
        for r in range(1, rep): pose(p.n, (fin - boucle0) * r, boucle0, fin); [E.append((t + (fin - boucle0) * r, 2, c, v)) for t, c, v in p.cc if boucle0 <= t < fin]
        E.sort(key=lambda e: (e[0], e[1])); tr.append(mido.MetaMessage('set_tempo', tempo=int(6e7 / s.bpm))); c = p.canal
        if c != 9: tr.append(mido.Message('control_change', channel=c, control=0, value=p.banque))
        tr.append(mido.Message('program_change', channel=c, program=p.prog)); tr.append(mido.Message('control_change', channel=c, control=7, value=110)); last = 0
        for t, k, a, v in E: x = int(round(t * 960)); dt = x - last; last = x; tr.append(mido.Message('note_on', channel=c, note=a, velocity=v, time=dt) if k == 1 else mido.Message('note_off', channel=c, note=a, velocity=0, time=dt) if k == 0 else mido.Message('control_change', channel=c, control=a, value=v, time=dt))
        tr.append(mido.Message('control_change', channel=c, control=7, value=110, time=960 * 4)); mf.save(f)
    def verifie(s):
        """notes mélodiques tenues qui frottent contre l'accord du moment (demi-ton avec une note d'accompagnement)"""
        A = [(t, t + d, p) for q in s.P if q.canal != 9 for t, p, d, v in q.n if d >= .9]; pb = 0
        for i, (a, b, p) in enumerate(A):
            for (c, d, r) in A[i + 1:]:
                if min(b, d) - max(a, c) > .6 and abs(p - r) % 12 in (1, 11) and abs(p - r) < 14: pb += 1
        return pb
    def rend(s, dossier, fin, boucle0=0, seul=False, queue=2.5):
        q = 60 / s.bpm; rep = 1 if seul else 2; D = fin * q; B0 = boucle0 * q; total = D + (queue if seul else (D - B0) + 1); n = int(total * SR) + SR; sec = np.zeros((n, 2)); env = np.zeros((n, 2)); tmp = tempfile.mkdtemp()
        for i, p in enumerate(s.P):
            if not p.n: continue
            f = f'{tmp}/{i}'; s._midi(p, f + '.mid', fin, boucle0, rep); subprocess.run(['fluidsynth', '-ni', '-q', '-g', '.55', '-R', '0', '-C', '0', '-r', str(SR), '-F', f + '.wav', SF2, f + '.mid'], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            x = wavfile.read(f + '.wav')[1].astype(np.float64) / 32768; x = x[:n]; x = np.pad(x, ((0, n - len(x)), (0, 0))); os.remove(f + '.wav')
            if p.prog in (32, 33, 34, 38, 43) and p.canal != 9: h = np.tanh(x * 7); x = x * .8 + sosfilt(butter(2, [170, 1400], 'bp', fs=SR, output='sos'), h, axis=0) * .16
            if p.grave: x = sosfilt(butter(2, p.grave, 'hp', fs=SR, output='sos'), x, axis=0)
            if p.aigu: x = sosfilt(butter(2, p.aigu, 'lp', fs=SR, output='sos'), x, axis=0)
            if p.canal != 9: m = x.mean(1); w = .35; x = np.stack([m * (1 - w) + x[:, 0] * w, m * (1 - w) + x[:, 1] * w], 1); a = (p.pan + 1) * np.pi / 4; x *= np.array([np.cos(a), np.sin(a)]) * 1.414
            x *= p.vol; b = sosfilt(butter(2, [350, 5000], 'bp', fs=SR, output='sos'), x.mean(1)); e = b[:len(b) // 4410 * 4410].reshape(-1, 4410).std(1); s.rang.append((p.prog if p.canal != 9 else f'bat{p.prog}', 20 * np.log10(np.percentile(e, 85) + 1e-9))); sec += x; env += x * p.rev
        y = sec + espace(env, 2.1 * s.large, s.rng) * .55; y = sosfilt(butter(2, 32, 'hp', fs=SR, output='sos'), y, axis=0); bas = sosfilt(butter(1, 130, 'lp', fs=SR, output='sos'), y, axis=0); air = sosfilt(butter(1, 3200, 'hp', fs=SR, output='sos'), y, axis=0); y = y - bas * .5 + air * s.air
        y = maitre(y, s.lufs); d = 1.2; bout = int((D + (queue if seul else d)) * SR); y = y[:bout]
        if seul: k = int(.5 * SR); y[-k:] *= np.linspace(1, 0, k)[:, None] ** 2
        return y, dict(ls=round(B0 + d, 5), le=round(D + d, 5)) if not seul else {}
def espace(x, t60, rng):
    n = int(t60 * 1.2 * SR); t = np.arange(n) / SR; r = np.stack([rng.standard_normal(n), rng.standard_normal(n)], 1) * np.exp(-6.9 * t / t60)[:, None]; r = sosfilt(butter(1, [220, 5200], 'bp', fs=SR, output='sos'), r, axis=0); r[:int(.018 * SR)] = 0; k = int(.05 * SR); r[:k] *= np.linspace(0, 1, k)[:, None]
    for d, g in ((.013, .5), (.021, .4), (.034, .33), (.047, .25)): r[int(d * SR), 0] += g * 9; r[int(d * 1.13 * SR), 1] += g * 9
    r /= np.sqrt((r ** 2).sum(0)); return np.stack([fftconvolve(x[:, c], r[:, c])[:len(x)] for c in (0, 1)], 1)
def sonie(y):
    s = sosfilt(butter(1, 60, 'hp', fs=SR, output='sos'), y, axis=0); s = s + .5 * sosfilt(butter(1, 1700, 'hp', fs=SR, output='sos'), y, axis=0); w = int(.4 * SR); e = (s ** 2).sum(1); m = np.add.reduceat(e, np.arange(0, len(e) - w, w // 2)) / (w // 2); m = m[m > m.max() * .003]; return 10 * np.log10(m.mean() + 1e-12) - .7
def maitre(y, cible):
    for _ in range(2):
        y = y * 10 ** ((cible - sonie(y)) / 20); w = int(.004 * SR); pic = np.abs(y).max(1); n = len(pic); k = int(np.ceil(n / w)); P = np.pad(pic, (0, k * w - n)).reshape(k, w).max(1); g = np.minimum(1, .84 / np.maximum(P, 1e-6)); g = np.minimum(g, np.minimum(np.r_[g[1:], 1], np.r_[g[2:], 1, 1])); o = g.copy()
        for i in range(1, k): o[i] = min(g[i], o[i - 1] + (1 - o[i - 1]) * .06)
        G = np.interp(np.arange(n), np.arange(k) * w, o); y = y * G[:, None]
    return np.clip(y, -.93, .93)
def ecrit(y, f, debit=112, mono=False):
    x = (y.mean(1) if mono and y.ndim > 1 else y); w = f + '.wav'; wavfile.write(w, SR, (np.clip(x, -1, 1) * 32767).astype(np.int16)); subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', w, '-codec:a', 'libmp3lame', '-b:a', f'{debit}k', '-map_metadata', '-1', f], check=True); os.remove(w)
