"""Forme d'onde et durée de chaque bruitage. python planche.py dossier sortie.png"""
import sys, json, subprocess, numpy as np, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
d, o = sys.argv[1:]; I = json.load(open(d + '/bruits.json')); y = np.frombuffer(subprocess.run(['ffmpeg', '-loglevel', 'error', '-i', d + '/bruits.mp3', '-f', 'f32le', '-ac', '1', '-ar', '44100', '-'], capture_output=True).stdout, np.float32); n = len(I); C = 10; R = -(-n // C); f, ax = plt.subplots(R, C, figsize=(20, R * 1.5)); ax = ax.ravel()
for a in ax: a.axis('off')
for a, (k, (t, l)) in zip(ax, I.items()): x = y[int(t * 44100):int((t + l) * 44100)]; a.specgram(x, NFFT=512, Fs=44100, noverlap=384, cmap='magma', vmin=-120, vmax=-35); a.set_yscale('symlog', linthresh=300); a.set_ylim(50, 16000); w = 2205; r = np.sqrt(np.convolve(x ** 2, np.ones(w) / w, 'same').max()); a.set_title(f'{k} {l:.1f}s {20 * np.log10(r + 1e-9):.0f}', fontsize=9)
plt.tight_layout(pad=.3); plt.savefig(o, dpi=55); print(min(np.abs(y).max(), 9))
