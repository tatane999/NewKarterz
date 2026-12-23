"""Bloc de brise-lames (tétrapode de béton) entier et brisé : surface implicite, éclats taillés par cellules de Voronoï, creux ombrés. -> assets/slice/blocs.json"""
import sys, os, json, gzip, base64; sys.path.insert(0, os.path.dirname(__file__)); import numpy as np; from lib import *
A = [np.array([0, 1., 0])] + [np.array([np.cos(a) * .943, -.333, np.sin(a) * .943]) for a in (np.pi / 2, np.pi / 2 + 2.0944, np.pi / 2 + 4.1888)]; r = np.random.RandomState(4); H = r.normal(size=(10, 3)); H /= np.linalg.norm(H, axis=1, keepdims=True); K = r.uniform(3, 14, 10); O = r.uniform(0, 6, 10)
def bruit(p): return sum(np.sin((p @ H[i]) * K[i] + O[i]) / K[i] for i in range(10)) * .05
def bloc(p):
    d = None
    for a in A:
        t = p @ a; rad = np.linalg.norm(p - t[:, None] * a, axis=1); c = (rad - (.375 - .125 * np.clip(t, 0, 1))) * .985; c = smax(c, t - .98, .05); c = smax(c, -t - .05, .02); g = np.abs(t - .80) - .02; c = np.maximum(c, -np.maximum(g, -(rad - .245)) * .8 - .0) if False else c; d = c if d is None else smin(d, c, .12)
    e = np.array([.62, .72, .2]) ; return d + bruit(p) * .5
def ao(v, n): # cavités : distance signée à quelques pas le long de la normale
    o = 0
    for h in (.06, .14, .28, .5): o = o + np.clip(h - bloc(v + n * h), 0, None) / h * .3
    return np.clip(1 - o, .15, 1)
z = lambda a: base64.b64encode(gzip.compress(a.tobytes(), 9)).decode()
def exp(v, t, n, i): return dict(n=len(v), pos=z(np.round(v * 20000).astype('<i2')), nor=z(np.round(np.c_[n, np.zeros(len(n))] * 127).astype('i1')), ex=z(np.stack([ao(v, n) * 255, i * 255], 1).astype('u1')), idx=z(t.astype('<u2')))
v, t, n = mesh(bloc, (-1.2, -.8, -1.2), (1.2, 1.2, 1.2), .05, 2600); J = dict(entier=exp(v, t, n, np.zeros(len(v)))); print('entier', len(v), len(t)); C = [a * q + r.normal(size=3) * .09 for a in A for q in (.86, .50, .2)] + [np.array([0, -.1, 0])]; C = np.array(C); L = []; tot = 0
for k in range(len(C)):
    o = np.delete(C, k, 0); f = lambda p: np.maximum(bloc(p), np.max(((p[:, None] - (C[k] + o)[None] / 2) * (o - C[k])[None] / np.linalg.norm(o - C[k], axis=1)[None, :, None]).sum(2), 1) + .006 + bruit(p * 2.2) * .8)
    try: v, t, n = mesh(f, C[k] - .62, C[k] + .62, .045, 420)
    except Exception as e: print(k, e); continue
    i = (bloc(v) < -.012) * 1.; c = v.mean(0); d = exp(v - c, t, n, i); d['ex'] = z(np.stack([ao(v, n) * 255 * (1 - i) + i * 235, i * 255], 1).astype('u1')); d['c'] = c.round(4).tolist(); L.append(d); tot += len(t)
J['eclats'] = L; json.dump(J, open('assets/slice/blocs.json', 'w'), separators=(',', ':')); print(len(L), 'éclats', tot, 'triangles', os.path.getsize('assets/slice/blocs.json') // 1024, 'Ko')
