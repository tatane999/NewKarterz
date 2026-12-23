// Le son : une planche de bruitages, une musique à la fois (boucle sans couture), un fond d'ambiance. Rien ne joue avant le premier toucher.
import { BRUITS, BOUCLES } from './data/sons.js';
const BASE = 'a/son/', FORTS = new Set(['frappe_max', 'explosion', 'clameur', 'tonnerre', 'gagne', 'perd', 'recrue', 'appris', 'titre', 'cloche', 'eboulement', 'corne', 'trouve']), JUSTES = new Set(['voix', 'valide', 'valide_tech', 'ramasse', 'objectif', 'trouve', 'titre', 'recrue', 'appris', 'gagne', 'perd', 'cloche', 'sifflet', 'signe', 'tictac', 'corne', 'valse', 'ui', 'cran', 'baleine', 'coeur']), VOL = { titre: .9, port: .8, soir: 1, match: .72, rival: .72, victoire: .85, tempete: .95, recul: 1, eveil: .9, marais: .9, festnoz: .8, aube: 1 };
// Niveaux perçus à la sortie (LUFS). Un fond d'ambiance reste loin derrière la musique : test/son.test.js y veille.
const GM = .62, dB = x => 20 * Math.log10(x), AMB = { mer: -42, public: -37, tempete_fond: -36, marais_fond: -43 };
export const niveauMusique = n => BOUCLES[n][2] + dB((VOL[n] ?? .8) * GM), niveauAmbiance = n => AMB[n], AMBIANCES = Object.keys(AMB);
const gainAmb = n => 10 ** ((AMB[n] - BOUCLES[n][2]) / 20);
export class Audio {
  constructor(app) {
    this.app = app; this.opt = { mus: 1, bruit: 1, amb: 1 }; this.brut = {}; this.der = {}; this.n = 0; this.joues = {}; this.veut = null; this.fond = null; this.lu = 0;
    for (const e of ['pointerup', 'touchend', 'click', 'keydown']) addEventListener(e, () => this.unlock(), { capture: true, passive: true });
  }
  va(f) { return this.brut[f] ||= fetch(BASE + f + '.mp3').then(r => { if (!r.ok) throw new Error('son ' + f + ' ' + r.status); return r.arrayBuffer(); }).catch(e => { delete this.brut[f]; throw e; }); }
  // à l'avance, sans rien décoder : le fichier attend dans la mémoire du navigateur
  prepare(...L) { for (const f of L) this.va(f).catch(() => {}); }
  async tampon(f) { const b = await this.va(f); delete this.brut[f]; return this.c.decodeAudioData(b); }
  unlock() {
    if (this.c) { if (this.c.state !== 'running' && !this.dort) this.c.resume().catch(() => {}); return; } const AC = globalThis.AudioContext || globalThis.webkitAudioContext; if (!AC) return;
    try { this.c = new AC({ latencyHint: 'interactive' }); } catch { return; } const c = this.c, g = (v, d) => { const n = c.createGain(); n.gain.value = v; n.connect(d); return n; };
    const k = this.k = c.createDynamicsCompressor(); k.threshold.value = -9; k.knee.value = 8; k.ratio.value = 5; k.attack.value = .004; k.release.value = .18; k.connect(c.destination); this.gm = g(0, k); this.creux = g(1, this.gm); this.gb = g(0, k); this.ga = g(0, k); this.regle(this.opt); c.resume?.().catch(() => {});
    this.tampon('bruits').then(b => { this.b = b; }).catch(e => console.warn(e.message)); if (this.veut) this._joue(this.veut); if (this.fond) this._fond(this.fond);
  }
  regle(o) { this.opt = { ...this.opt, ...o }; if (!this.c) return; const t = this.c.currentTime; this.gm.gain.setTargetAtTime(this.opt.mus * GM, t, .08); this.gb.gain.setTargetAtTime(this.opt.bruit * .95, t, .05); this.ga.gain.setTargetAtTime(this.opt.amb ? 1 : 0, t, .15); }
  // ---------- bruitages
  sfx(n, v = 1, r = 1) {
    if (!this.b || !this.opt.bruit || this.c.state !== 'running' || this.app.hidden) return; const s = BRUITS[n]; if (!s) { if (__DEV__) console.warn('bruit inconnu', n); return; } const t = this.c.currentTime; if (t - (this.der[n] || -9) < .035 || this.n > 22) return; this.der[n] = t; this.joues[n] = (this.joues[n] || 0) + 1;
    const x = this.c.createBufferSource(), g = this.c.createGain(); x.buffer = this.b; x.playbackRate.value = r * (JUSTES.has(n) ? 1 : .96 + Math.random() * .08); g.gain.value = v; x.connect(g); g.connect(this.gb); x.start(t, s[0], s[1]); this.n++; x.onended = () => { this.n--; g.disconnect(); };
    if (FORTS.has(n)) { const q = this.creux.gain; q.cancelScheduledValues(t); q.setTargetAtTime(.42, t, .03); q.setTargetAtTime(1, t + Math.min(1.6, s[1] * .55), .45); }
  }
  // ---------- musique
  music(n) { if (n === this.veut) return; this.veut = n; if (this.c) this._joue(n); }
  async _joue(n) {
    const c = this.c, old = this.m, id = this.lu = (this.lu || 0) + 1; this.m = null; if (old) { old.g.gain.cancelScheduledValues(c.currentTime); old.g.gain.setTargetAtTime(0, c.currentTime, n ? .28 : .5); old.x.stop(c.currentTime + 2.2); } if (!n) return;
    try { const b = await this.tampon(n); if (this.lu !== id) return; const x = c.createBufferSource(), g = c.createGain(), [a, z] = BOUCLES[n]; x.buffer = b; x.loop = true; x.loopStart = a; x.loopEnd = Math.min(z, b.duration); g.gain.value = 0; g.gain.setTargetAtTime(VOL[n] ?? .8, c.currentTime, old ? .2 : .05); x.connect(g); g.connect(this.creux); x.start(); x.onended = () => g.disconnect(); this.m = { n, x, g }; } catch (e) { console.warn(e.message); if (this.lu === id) this.veut = null; }
  }
  // ---------- ambiance : la mer, le public, la tempête
  amb(n) { if (this.fond === n) return; this.fond = n; if (this.c) this._fond(n); }
  async _fond(n) { const c = this.c, o = this.f, id = this.fu = (this.fu || 0) + 1; this.f = null; if (o) { o.g.gain.setTargetAtTime(0, c.currentTime, .5); o.x.stop(c.currentTime + 2.5); } if (!n) return; try { const b = await this.tampon(n); if (this.fu !== id) return; const x = c.createBufferSource(), g = c.createGain(); x.buffer = b; x.loop = true; [x.loopStart, x.loopEnd] = BOUCLES[n]; g.gain.value = 0; g.gain.setTargetAtTime(gainAmb(n), c.currentTime, .8); x.connect(g); g.connect(this.ga); x.start(); x.onended = () => g.disconnect(); this.f = { x, g }; } catch (e) { console.warn(e.message); } }
  suspend() { this.dort = 1; this.c?.suspend().catch(() => {}); } resume() { this.dort = 0; this.c?.resume().catch(() => {}); }
}
