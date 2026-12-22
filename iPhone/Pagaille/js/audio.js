// Son 100 % synthétisé : échantillons calculés au chargement, séquenceur pour les musiques.
const SR = 24000, PI2 = Math.PI * 2, rnd = Math.random;
const mk = (d, f) => { const n = Math.floor(d * SR), a = new Float32Array(n); f(a, n); return a; };
const env = (t, a, d) => t < a ? t / a : Math.exp(-(t - a) / d);
// synthèse simple : w(t)->échantillon
const syn = (d, w, g = 1) => mk(d, (a, n) => { for (let i = 0; i < n; i++) { const t = i / SR; a[i] = w(t, i) * g * Math.min(1, (n - i) / 200); } });
const noise = () => { let l = 0; return k => { l += ((rnd() * 2 - 1) - l) * k; return l; }; }; // bruit filtré passe-bas
const sweep = (f0, f1, d, w = Math.sin, c = 1) => { let p = 0; return t => { const k = Math.min(1, t / d); p += PI2 * (f0 * Math.pow(f1 / f0, Math.pow(k, c))) / SR; return w(p); }; };
const sq = p => Math.sin(p) + Math.sin(3 * p) / 3 + Math.sin(5 * p) / 5, saw = p => { let s = 0; for (let k = 1; k < 9; k++) s += Math.sin(k * p) / k; return s * .6; }, tri = p => Math.asin(Math.sin(p)) * .64;
const notes = (list, wv, dec) => { const T = list[list.length - 1][0] + dec * 4; return syn(T, t => { let s = 0; for (const [t0, m] of list) if (t >= t0) { const u = t - t0; s += wv(PI2 * 440 * Math.pow(2, (m - 69) / 12) * u) * env(u, .004, dec); } return s; }, .3); };

const SFX = {
  coup: () => { const n = noise(), s = sweep(260, 90, .08); return syn(.14, t => (s(t) * .8 + n(.5) * .7) * env(t, .001, .035)); },
  crit: () => { const n = noise(), s = sweep(700, 120, .12, sq); return syn(.28, t => (s(t) * .55 + n(.7) * .6) * env(t, .001, .06)); },
  pop: () => { const s = sweep(320, 900, .07); return syn(.12, t => s(t) * env(t, .002, .035) * .8); },
  tranche: () => { let l = 0, b = 0; return syn(.24, t => { const f = .12 + .7 * Math.sin(Math.min(1, t / .2) * Math.PI); const x = rnd() * 2 - 1; l += (x - l) * f; b += (l - b) * .12; return (l - b) * Math.sin(Math.min(1, t / .22) * Math.PI) * .75; }); },
  marteau: () => { const n = noise(), s = sweep(150, 38, .22); return syn(.5, t => s(t) * env(t, .001, .13) * 1.1 + n(.25) * env(t, .001, .05) * 1.2); },
  bulle: () => { const s = sweep(380, 1150, .1); return syn(.16, t => s(t) * env(t, .006, .045) * .5); },
  canon: () => { const n = noise(), s = sweep(190, 45, .16); return syn(.42, t => s(t) * env(t, .001, .09) + n(.35) * env(t, .001, .07) * 1.3); },
  boum: () => { const n = noise(), n2 = noise(), s = sweep(120, 30, .4); return syn(.95, t => Math.tanh((s(t) * env(t, .001, .2) * 1.2 + n(.1 + .35 * Math.exp(-t * 9)) * env(t, .001, .16) * 2.4 + n2(.05) * env(t, .02, .3) * 1.6) * 1.3) * .8); },
  gemme: () => notes([[0, 84], [.045, 91]], Math.sin, .06), piece: () => notes([[0, 83], [.07, 88]], p => sq(p) * .6, .11), coeur: () => notes([[0, 72], [.07, 76], [.14, 79]], tri, .14),
  niveau: () => notes([[0, 72], [.07, 76], [.14, 79], [.21, 84], [.33, 88]], p => tri(p) + .3 * Math.sin(2 * p), .22), choix: () => notes([[0, 79], [.06, 84]], tri, .1), clic: () => notes([[0, 76]], tri, .035), refus: () => notes([[0, 55], [.1, 52]], sq, .08),
  coffre: () => notes([[0, 67], [.09, 72], [.18, 76], [.27, 79], [.36, 84], [.45, 88], [.54, 91]], p => tri(p) + .25 * Math.sin(3 * p), .25), victoire: () => notes([[0, 72], [.13, 72], [.26, 72], [.39, 76], [.62, 74], [.78, 76], [.94, 79], [.94, 84], [.94, 88]], p => saw(p) * .8, .38), defaite: () => notes([[0, 67], [.25, 63], [.5, 60], [.8, 55], [.8, 51]], tri, .42),
  dash: () => { let l = 0, b = 0; return syn(.28, t => { const f = .05 + .5 * Math.exp(-t * 9); l += (rnd() * 2 - 1 - l) * f; b += (l - b) * .03; return (l - b) * env(t, .02, .09) * 1.6; }); },
  gel: () => { const L = [2093, 2637, 3136, 4186]; return syn(.55, t => L.reduce((s, f, i) => s + Math.sin(PI2 * f * (1 + .002 * i) * t) * env(Math.max(0, t - i * .03), .001, .11) * (t > i * .03 ? 1 : 0), 0) * .22 + (rnd() * 2 - 1) * env(t, .01, .07) * .25); },
  zap: () => { const s = sweep(1800, 140, .2, saw); return syn(.26, t => s(t) * (.5 + .5 * Math.sign(Math.sin(t * 430))) * env(t, .001, .07) * .7 + (rnd() * 2 - 1) * env(t, .001, .025) * .4); },
  boing: () => { let p = 0; return syn(.6, t => { const f = 190 + 330 * Math.min(1, t * 3.2) + Math.sin(t * 62) * 75 * Math.exp(-t * 5); p += PI2 * f / SR; return tri(p) * env(t, .003, .19) * .9; }); },
  plouf: () => { const n = noise(), s = sweep(700, 240, .15); return syn(.35, t => n(.5) * env(t, .005, .08) * .9 + s(t) * env(t, .01, .06) * .3); },
  aie: () => { let p = 0; return syn(.3, t => { const f = 620 - 900 * t + 60 * Math.sin(t * 70); p += PI2 * f / SR; return sq(p) * env(t, .005, .09) * .55; }); },
  ulti: () => { const n = noise(); let p = 0; return syn(1.1, t => { p += PI2 * (110 * Math.pow(2, Math.min(t, .55) * 4)) / SR; const c = t > .55 ? [60, 64, 67, 72, 76].reduce((s, m) => s + saw(PI2 * 440 * Math.pow(2, (m - 69) / 12) * t), 0) * .22 * env(t - .55, .004, .22) : 0; return (t < .55 ? saw(p) * t * .7 : 0) + n(.4) * (t < .55 ? t : env(t - .55, .001, .12)) * .8 + c; }); },
  rugir: () => { const n = noise(); let p = 0; return syn(1.3, t => { p += PI2 * (95 + 35 * Math.sin(t * 5) - 28 * t + 9 * Math.sin(t * 90)) / SR; return Math.tanh((saw(p) * 1.4 + n(.2) * 1.8) * 1.6) * Math.min(1, t * 9) * Math.min(1, (1.3 - t) * 2.6) * .7; }); },
  alerte: () => notes([[0, 81], [.14, 81]], sq, .06), saut: () => { const s = sweep(300, 1500, .7, tri); return syn(.75, t => s(t) * Math.min(1, t * 20) * (.75 - t) * .7); }, chute: () => { const s = sweep(1700, 220, .8, tri); return syn(.8, t => s(t) * Math.min(1, t * 6) * .3); },
  feu: () => { const n = noise(); return syn(.5, t => n(.18) * env(t, .04, .14) * 2 * (.7 + .3 * Math.sin(t * 130))); }, plop: () => { const s = sweep(520, 170, .1); return syn(.16, t => s(t) * env(t, .002, .05) * .7); }, brise: () => syn(.3, t => (rnd() * 2 - 1) * env(t, .001, .03) * .5 + [1310, 1890, 2570].reduce((s, f) => s + Math.sin(PI2 * f * t) * env(t, .001, .05), 0) * .2),
  moteur: () => { let p = 0; return syn(.5, t => { p += PI2 * 88 / SR; return Math.tanh(saw(p) * 1.5 + saw(p * .5) * .7) * .5 * 1; }); },
};
const INST = { // instruments, note de référence 60 (do4)
  marimba: () => syn(.9, t => { const p = PI2 * 261.63 * t; return (Math.sin(p) + .35 * Math.sin(4 * p) * Math.exp(-t * 16) + .12 * Math.sin(9.2 * p) * Math.exp(-t * 40)) * env(t, .002, .2) * .6; }),
  pluck: () => syn(.7, t => { const p = PI2 * 261.63 * t; let s = 0; for (let k = 1; k < 9; k++) s += Math.sin(k * p) / k * Math.exp(-t * k * 3.2); return s * env(t, .002, .24) * .5; }),
  steel: () => syn(1, t => { const p = PI2 * 261.63 * t; return (Math.sin(p + .8 * Math.sin(2 * p) * Math.exp(-t * 6)) + .4 * Math.sin(2.01 * p) * Math.exp(-t * 5) + .2 * Math.sin(3.02 * p) * Math.exp(-t * 8)) * env(t, .003, .22) * .5; }),
  cloche: () => syn(1.6, t => { const p = PI2 * 261.63 * t; return (Math.sin(p) + .5 * Math.sin(3 * p) * Math.exp(-t * 5) + .25 * Math.sin(5.4 * p) * Math.exp(-t * 11)) * env(t, .002, .45) * .42; }),
  flute: () => syn(1.6, t => { const v = Math.min(1, t * 4) * .012, p = PI2 * 261.63 * t + v * 261 * .16 * Math.sin(t * 34); return (Math.sin(p) + .28 * Math.sin(2 * p) + .1 * Math.sin(3 * p) + (rnd() - .5) * .06) * Math.min(1, t / .03) * .42; }),
  cuivre: () => syn(1.4, t => { const p = PI2 * 261.63 * t; let s = 0; const b = Math.min(1, t * 14); for (let k = 1; k < 11; k++) s += Math.sin(k * p + .01 * k * Math.sin(t * 33)) / k * Math.pow(b, k * .35) * (k > 5 ? .6 : 1); return s * Math.min(1, t / .02) * .36; }),
  basse: () => syn(.8, t => { const p = PI2 * 65.41 * t; return Math.tanh((Math.sin(p) + .5 * Math.sin(2 * p) * Math.exp(-t * 8) + .3 * saw(p) * Math.exp(-t * 12)) * 1.4) * env(t, .003, .3) * .62; }),
  accord: () => syn(.6, t => { const p = PI2 * 261.63 * t; return (tri(p) + .3 * Math.sin(2 * p) + .15 * saw(p)) * env(t, .003, .11) * .36; }),
  nappe: () => syn(3, t => { const p = PI2 * 261.63 * t; return (Math.sin(p) + Math.sin(p * 1.004) + .3 * Math.sin(2 * p + Math.sin(t * 2)) + .2 * Math.sin(3.003 * p)) * Math.min(1, t * 2.2) * Math.min(1, (3 - t) * 1.4) * .2; }),
  kick: () => { const s = sweep(155, 42, .11); return syn(.26, t => s(t) * env(t, .001, .075) * 1.05); }, snare: () => { const s = sweep(240, 160, .05); return syn(.2, t => s(t) * env(t, .001, .03) * .5 + (rnd() * 2 - 1) * env(t, .001, .055) * .5); }, clap: () => syn(.2, t => (rnd() * 2 - 1) * (env(t, .001, .012) + (t > .015 ? env(t - .015, .001, .05) : 0)) * .4),
  hat: () => { let l = 0; return syn(.07, t => { const x = rnd() * 2 - 1, y = x - l; l = x; return y * env(t, .001, .014) * .3; }); }, open: () => { let l = 0; return syn(.25, t => { const x = rnd() * 2 - 1, y = x - l; l = x; return y * env(t, .001, .07) * .24; }); }, tom: () => { const s = sweep(190, 80, .16); return syn(.3, t => s(t) * env(t, .001, .1) * .8); }, shak: () => { let l = 0; return syn(.08, t => { const x = rnd() * 2 - 1, y = x - l; l = x; return y * Math.sin(Math.min(1, t / .07) * Math.PI) * .16; }); },
};
const MAJ = [0, 2, 4, 5, 7, 9, 11], MIN = [0, 2, 3, 5, 7, 8, 10], HAR = [0, 2, 3, 5, 7, 8, 11], PHR = [0, 1, 4, 5, 7, 8, 10];
// mélodie : « degré/durée » en doubles-croches (1 = tonique, 8 = octave, « - » = silence). acc : degré de l'accord par mesure
const SONGS = [
  { bpm: 128, root: 60, sc: MAJ, lead: 'flute', arp: 'marimba', acc: [1, 5, 6, 4, 1, 5, 4, 5, 4, 5, 3, 6, 4, 5, 1, 1], swing: .12, stab: 'off',
    mel: '5/2 6/2 8/4 5/2 3/2 5/4 5/2 4/2 2/4 -/2 2/2 3/2 4/2 3/2 5/2 8/4 7/2 8/2 6/4 6/2 5/2 4/2 6/2 5/8 5/2 6/2 8/4 10/2 9/2 8/4 9/2 8/2 7/4 5/8 6/2 5/2 4/2 3/2 4/4 6/4 5/4 4/2 3/2 2/8 6/3 8/3 6/2 4/4 6/4 7/3 9/3 7/2 5/8 8/3 7/3 5/2 3/4 5/4 6/6 7/2 8/8 6/2 8/2 11/4 10/2 9/2 8/4 9/2 7/2 5/4 7/4 9/4 8/4 5/2 3/2 5/4 8/4 8/8 -/8', dr: { k: 'x...x...x...x...', s: '....x.......x..x', h: 'x.x.x.x.x.x.x.x.', o: '..............x.' } },
  { bpm: 112, root: 62, sc: MAJ, lead: 'steel', arp: 'marimba', acc: [1, 4, 5, 1, 1, 4, 5, 1, 6, 4, 1, 5, 4, 5, 1, 1], swing: 0, stab: 'cal',
    mel: '3/3 5/3 8/2 5/3 3/3 5/2 6/3 8/3 6/2 4/8 5/3 7/3 9/2 7/3 5/3 7/2 8/6 5/2 3/8 3/3 5/3 8/2 10/3 8/3 5/2 11/3 10/3 8/2 6/8 9/3 8/3 7/2 5/3 7/3 9/2 8/8 -/8 10/3 8/3 6/2 8/6 6/2 8/3 6/3 4/2 6/8 5/3 8/3 5/2 3/6 5/2 5/3 4/3 2/2 5/8 6/3 6/3 8/2 11/3 10/3 8/2 9/3 9/3 7/2 5/3 7/3 9/2 8/3 5/3 3/2 5/3 8/3 10/2 8/8 -/8', dr: { k: 'x..x..x.x..x..x.', s: '....x.......x...', h: 'xxxxxxxxxxxxxxxx', o: '..x.......x.....', sh: 1 } },
  { bpm: 104, root: 57, sc: HAR, lead: 'cloche', arp: 'pluck', acc: [1, 6, 4, 5, 1, 6, 4, 5, 4, 1, 6, 5, 4, 1, 5, 1], swing: .1, stab: 'arp', pad: 1,
    mel: '8/4 -/2 7/2 8/2 10/6 6/4 -/2 5/2 6/2 8/6 4/4 6/4 11/4 10/4 9/6 7/2 5/8 8/4 -/2 7/2 8/2 12/6 13/4 12/2 10/2 8/8 11/3 10/3 9/2 8/4 6/4 7/4 9/4 5/8 11/4 13/4 11/4 8/4 10/4 12/4 10/4 8/4 13/3 12/3 10/2 8/4 6/4 7/3 9/3 12/2 11/8 11/2 10/2 8/2 6/2 4/8 10/2 8/2 5/2 3/2 1/8 5/2 7/2 9/2 12/2 11/4 9/4 8/12 -/4', dr: { k: 'x.......x.x.....', s: '........x.......', h: '..x...x...x...x.', o: '', cl: 1 } },
  { bpm: 138, root: 52, sc: PHR, lead: 'cuivre', arp: 'pluck', acc: [1, 1, 2, 1, 1, 1, 2, 1, 4, 4, 1, 1, 2, 2, 1, 1], swing: 0, stab: 'gal', lo: 12,
    mel: '1/3 1/1 3/4 2/4 1/4 -/4 5/3 5/1 4/4 3/4 2/3 2/1 4/4 6/4 5/4 5/12 -/4 1/3 1/1 3/4 5/4 8/4 -/4 7/3 6/1 5/4 3/4 2/3 4/1 6/4 5/2 4/2 2/4 1/12 -/4 8/3 8/1 6/4 4/4 6/4 11/4 9/4 8/8 5/3 5/1 3/4 5/4 8/4 10/4 9/4 8/8 9/3 9/1 6/4 4/4 6/4 9/3 8/1 6/4 4/4 2/4 1/3 3/1 5/4 8/4 5/4 1/12 -/4', dr: { k: 'x..xx..xx..xx.x.', s: '....x.......x...', h: 'x.xxx.xxx.xxx.xx', o: '', t: '..............xx' } },
  { bpm: 156, root: 50, sc: HAR, lead: 'cuivre', arp: 'pluck', acc: [1, 1, 6, 6, 4, 4, 5, 5, 1, 1, 6, 6, 4, 5, 1, 5], swing: 0, stab: 'gal', lo: 12, boss: 1,
    mel: '8/2 8/2 -/2 8/2 10/4 9/4 8/4 5/4 8/8 6/2 6/2 -/2 6/2 8/4 10/4 13/8 12/8 11/2 11/2 -/2 11/2 13/4 11/4 10/4 8/4 6/8 9/4 7/4 5/4 7/4 9/8 12/8 8/2 8/2 10/2 8/2 12/8 12/2 11/2 10/2 9/2 8/8 13/2 12/2 10/2 8/2 6/8 10/2 9/2 8/2 6/2 5/8 11/4 10/4 11/4 13/4 12/4 11/4 9/4 7/4 8/12 -/4 5/2 5/2 7/2 7/2 9/2 9/2 12/4', dr: { k: 'x...x..xx...x.x.', s: '....x.......x...', h: 'xxx.xxx.xxx.xxx.', o: '..............x.', t: '.............xxx' } },
  { bpm: 96, root: 65, sc: MAJ, lead: 'flute', arp: 'marimba', acc: [1, 6, 4, 5, 1, 3, 4, 5, 6, 3, 4, 1, 4, 5, 1, 1], swing: .14, stab: 'arp', pad: 1, calm: 1,
    mel: '3/4 5/4 8/6 7/2 6/8 5/4 3/4 4/4 6/4 8/4 6/4 5/12 -/4 3/4 5/4 8/6 10/2 9/8 7/8 6/4 8/4 6/4 4/4 5/12 -/4 8/4 7/4 6/8 5/6 6/2 7/8 6/4 5/4 4/4 6/4 5/12 -/4 4/4 6/4 8/4 6/4 7/4 9/4 7/4 5/4 8/12 -/4 -/16', dr: { k: 'x.......x.......', s: '', h: '....x.......x...', o: '', sh: 1 } },
];
export class Sound {
  constructor(save) { this.s = save; this.buf = {}; this.last = {}; this.song = -1; this.want = -1; this.int = 1; this.duck = 1; }
  // à appeler dans un geste de l'utilisateur
  unlock() {
    if (!this.c) { const A = window.AudioContext || window.webkitAudioContext; if (!A) return; try { this.c = new A({ latencyHint: 'interactive' }); } catch { return; } const c = this.c; this.out = c.createDynamicsCompressor(); this.out.threshold.value = -14; this.out.ratio.value = 5; this.out.attack.value = .004; this.out.release.value = .16; this.out.connect(c.destination); this.mus = c.createGain(); this.fx = c.createGain(); this.lp = c.createBiquadFilter(); this.lp.type = 'lowpass'; this.lp.frequency.value = 18000; this.mus.connect(this.lp); this.lp.connect(this.out); this.fx.connect(this.out); this.vol(); this.make(); setInterval(() => this.seq(), 60); }
    if (this.c.state !== 'running') this.c.resume().catch(() => {});
  }
  *gen() { for (const L of [SFX, INST]) for (const k in L) { const d = L[k](), b = this.c.createBuffer(1, d.length, SR); b.copyToChannel ? b.copyToChannel(d, 0) : b.getChannelData(0).set(d); this.buf[k] = b; yield; } }
  make() { const g = this.gen(), step = () => { const t = performance.now(); while (performance.now() - t < 7) if (g.next().done) { this.ready = true; if (this.want >= 0) this.music(this.want); return; } setTimeout(step, 10); }; step(); }
  vol() { if (!this.c) return; const t = this.c.currentTime; this.mus.gain.setTargetAtTime(this.s.musique ? .5 * this.duck : 0, t, .08); this.fx.gain.setTargetAtTime(this.s.sons ? .8 : 0, t, .02); }
  setDuck(d) { this.duck = d; if (this.c) { this.lp.frequency.setTargetAtTime(d < .9 ? 900 : 18000, this.c.currentTime, .1); this.vol(); } }
  play(n, v = 1, r = 1, gap = .035) { if (!this.c || !this.buf[n] || !this.s.sons || this.c.state !== 'running') return; const t = this.c.currentTime; if (t - (this.last[n] || 0) < gap) return; this.last[n] = t; const s = this.c.createBufferSource(), g = this.c.createGain(); s.buffer = this.buf[n]; s.playbackRate.value = r * (.95 + rnd() * .1); g.gain.value = v; s.connect(g); g.connect(this.fx); s.start(); }
  engine(on, r = 1) { if (!this.c || !this.buf.moteur) return; if (on && !this.en) { const s = this.c.createBufferSource(), g = this.c.createGain(); s.buffer = this.buf.moteur; s.loop = true; g.gain.value = .22; s.connect(g); g.connect(this.fx); s.start(); this.en = { s, g }; } if (this.en) { if (on) this.en.s.playbackRate.setTargetAtTime(r, this.c.currentTime, .05); else { this.en.g.gain.setTargetAtTime(0, this.c.currentTime, .08); this.en.s.stop(this.c.currentTime + .4); this.en = null; } } }
  music(i) { this.want = i; if (!this.ready || this.song === i) return; this.song = i; this.S = SONGS[i]; if (!this.S) return; const S = this.S; if (!S.ev) { S.ev = []; let p = 0; for (const tk of S.mel.split(' ')) { const [d, l] = tk.split('/'); if (d !== '-') (S.ev[p] ||= []).push([+d, +l]); p += +l; } S.len = S.acc.length * 16; } this.pos = 0; this.nt = this.c.currentTime + .12; }
  deg(S, d, base) { const n = d - 1, o = Math.floor(n / 7); return base + S.sc[((n % 7) + 7) % 7] + o * 12; }
  note(n, m, t, v, dur, ref = 60) { const s = this.c.createBufferSource(), g = this.c.createGain(); s.buffer = this.buf[n]; s.playbackRate.value = Math.pow(2, (m - ref) / 12); g.gain.setValueAtTime(v, t); if (dur) { g.gain.setValueAtTime(v, t + dur * .82); g.gain.linearRampToValueAtTime(0, t + dur + .04); } s.connect(g); g.connect(this.mus); s.start(t); if (dur) s.stop(t + dur + .06); }
  seq() {
    if (!this.ready || !this.S || !this.s.musique || this.c.state !== 'running') { if (this.c) this.nt = Math.max(this.nt || 0, this.c.currentTime + .05); return; } if (this.nt < this.c.currentTime - .3) this.nt = this.c.currentTime + .05; const S = this.S, st = 15 / S.bpm;
    while (this.nt < this.c.currentTime + .28) {
      const p = this.pos % S.len, q = p % 16, bar = p >> 4, sw = q % 4 === 2 ? st * S.swing * 2 : 0, t = this.nt + sw, D = S.dr, I = this.int, on = (r, i = q) => r && r[i] === 'x', A = S.acc[bar], ch = [A, A + 2, A + 4], lo = S.lo || 0, hi = lo;
      if (on(D.k)) this.note('kick', 60, t, .85); if (on(D.s) && I > 0) this.note(S.boss ? 'snare' : D.cl ? 'clap' : 'snare', 60, t, .55); if (on(D.h) && I > 0) this.note(D.sh ? 'shak' : 'hat', 60, t, q % 4 ? .4 : .65); if (on(D.o) && I > 0) this.note('open', 60, t, .5); if (on(D.t) && I > 0 && bar % 2) this.note('tom', 60 + (q - 13) * -3, t, .6); if (bar % 8 === 7 && q > 11 && I > 0) this.note('tom', 66 - q, t, .5);
      const bp = S.stab === 'gal' ? 'x.xxx.xxx.xxx.xx' : S.stab === 'cal' ? 'x..x..x.x..x..x.' : S.calm ? 'x.......x.......' : 'x...x...x.x.x...'; if (on(bp)) { const alt = (q === 8 || q === 12) && S.stab !== 'gal'; this.note('basse', this.deg(S, alt ? A + 4 : A, S.root - 24 + lo - (S.root > 58 ? 0 : 0)) - (alt ? 12 : 0), t, .8, 0, 36); }
      if (S.stab === 'off' && q % 4 === 2) ch.forEach(d => this.note('accord', this.deg(S, d, S.root), t, .42)); if (S.stab === 'cal' && (q === 3 || q === 6 || q === 11 || q === 14)) ch.forEach(d => this.note('accord', this.deg(S, d, S.root), t, .36)); if (S.stab === 'gal' && I > 0 && (q === 4 || q === 12 || q === 7)) ch.forEach(d => this.note('accord', this.deg(S, d, S.root + lo), t, .34)); if (S.stab === 'arp' && q % 2 === 0) { const o = [0, 1, 2, 3, 2, 1, 2, 1][q >> 1]; this.note(S.arp, this.deg(S, o === 3 ? A + 7 : ch[o], S.root), t, .32); } if (S.pad && q === 0) ch.forEach(d => this.note('nappe', this.deg(S, d, S.root), t, .3, st * 16));
      if (I > 1 && S.stab !== 'arp') { const o = [0, 1, 2, 3, 2, 1, 3, 1][(q >> 1)]; if (q % 2 === 0) this.note(S.arp, this.deg(S, o === 3 ? A + 7 : ch[o], S.root + 12), t, .22); }
      const e = S.ev[p]; if (e && (I > 0 || S.calm)) for (const [d, l] of e) this.note(S.lead, this.deg(S, d, S.root + hi), t, S.lead === 'cuivre' ? .5 : .6, l * st); this.pos++; this.nt += st;
    }
  }
}
export { SONGS };
