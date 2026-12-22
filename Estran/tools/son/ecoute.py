"""« Écouter » sans oreilles : niveau, équilibre grave/médium/aigu, dynamique, image du spectre et couture de boucle. python ecoute.py planche.png fichiers.mp3"""
import sys, json, os, subprocess, numpy as np; import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
fs = sys.argv[2:]; fig, ax = plt.subplots(len(fs), 1, figsize=(15, 2.1 * len(fs)), squeeze=False)
for f, a in zip(fs, ax[:, 0]):
    x = np.frombuffer(subprocess.run(['ffmpeg', '-loglevel', 'error', '-i', f, '-f', 'f32le', '-ac', '2', '-ar', '32000', '-'], capture_output=True).stdout, np.float32).reshape(-1, 2); m = x.mean(1); P = np.abs(np.fft.rfft(m * np.hanning(len(m)))) ** 2; F = np.fft.rfftfreq(len(m), 1 / 32000); tot = P.sum(); b = [P[(F >= l) & (F < h)].sum() / tot * 100 for l, h in ((0, 120), (120, 500), (500, 2000), (2000, 6000), (6000, 16000))]
    w = 6400; e = np.sqrt((m[:len(m) // w * w].reshape(-1, w) ** 2).mean(1)); L = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', f, '-af', 'ebur128', '-f', 'null', '-'], capture_output=True, text=True).stderr; I = L[L.rfind('I:'):].split()[1]; j = f[:-3] + 'json'; c = ''
    if os.path.exists(j):
        q = json.load(open(j))
        if q: s = lambda t: m[int(t * 32000) - 1600:int(t * 32000) + 1600]; A, B = s(q['ls']), s(q['le'] - .06); C = np.correlate(A, B, 'same').max() / (np.linalg.norm(A) * np.linalg.norm(B) + 1e-9); c = f" boucle {q['ls']:.1f}->{q['le']:.1f}s"
    print(f"{os.path.basename(f):14s} {len(m) / 32000:5.1f}s LUFS {I} bandes% {' '.join(f'{v:4.1f}' for v in b)} dyn {20 * np.log10(np.percentile(e, 95) / np.percentile(e, 10)):.1f} dB larg {np.std(x[:, 0] - x[:, 1]) / np.std(m):.2f}{c}"); a.specgram(m, NFFT=2048, Fs=32000, noverlap=1024, cmap='magma', vmin=-130, vmax=-40); a.set_yscale('symlog', linthresh=200); a.set_ylim(40, 15000); a.set_ylabel(os.path.basename(f)[:-4]); a.set_xticks(range(0, int(len(m) / 32000), 10))
plt.tight_layout(); plt.savefig(sys.argv[1], dpi=60)
