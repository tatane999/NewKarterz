"""Réunit les .npz de pieces.py et relève la forme du crâne (rayon par azimut et élévation), où les coiffures viennent se poser en jeu.
python tools/perso/emballe.py dossier_npz sortie_brute"""
import sys, os, json, glob; R = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(R, '..', 'slice')); from lib import *; import tete as T; import numpy as np
d, out = sys.argv[1:3]; J_ = {}; B_ = []; o = 0
def met(k, a):
    global o; b = a.tobytes(); p = -len(b) % 4; J_[k] = [o, int(a.size)]; B_.append(b + b'\0' * p); o += len(b) + p
for g in 'gfta':
    z = np.load(f'{d}/{g}.npz')
    for k in z.files:
        if k.split('.')[0] in ('t_garcon', 't_costaud', 't_enfant', 't_ancien', 't_fille', 't_ancienne', 'a_barbe'): continue  # remplacées par une tête (et une barbe) par personnage
        met(k, z[k])
for q in sorted(glob.glob(f'{d}/v_*.npz')):  # visages.py : tête, barbe, bijoux et rayons du crâne de chacun
    z = np.load(q)
    for k in z.files: met(k, z[k])
for q in sorted(glob.glob(f'{d}/hab/*.npz')):  # habits.py : garde-robe de ville
    z = np.load(q)
    for k in z.files: met(k, z[k])
C = V(0, 1.470, -.012); az, el = np.radians(np.arange(0, 360, 6)), np.radians(np.arange(-60, 91, 5)); r = np.linspace(.03, .2, 400)
for n, w in (('g', 'malo'), ('f', 'ysee')):
    f = T.tete(w, False); A, E_ = np.meshgrid(az, el); D = np.stack([np.sin(A) * np.cos(E_), np.sin(E_), np.cos(A) * np.cos(E_)], -1).reshape(-1, 3); q = f((C + D[:, None] * r[None, :, None]).reshape(-1, 3)).reshape(len(D), -1); i = np.argmax(q > 0, 1); k = np.arange(len(D)); r0 = r[i - 1] + (r[1] - r[0]) * -q[k, i - 1] / np.maximum(q[k, i] - q[k, i - 1], 1e-6); met('crane_' + n, np.round(r0 * 2e5).astype('<u2'))
open(out + '.bin', 'wb').write(b''.join(B_)); json.dump(J_, open(out + '.json', 'w')); print(o // 1024, 'Ko', len(J_))
