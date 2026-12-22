// Le socle : canevas, boucle, tactile, résolution adaptative, scènes. Le jeu se tient en portrait ; sur un écran large, il occupe une colonne centrée.
import * as THREE from 'three'; import { Stage, G } from './gfx/core.js'; import { Sky } from './gfx/sky.js'; import { Cine } from './cine/director.js'; import { CineUI } from './ui/cineui.js'; import { Nettete } from './nettete.js';
export const el = (cls, html = '', tag = 'div') => { const e = document.createElement(tag); if (cls) e.className = cls; if (html) e.innerHTML = html; return e; };
export const wait = ms => new Promise(r => setTimeout(r, ms)), frame = () => new Promise(r => requestAnimationFrame(() => r()));
export class App {
  constructor(o = {}) {
    this.o = o; this.root = document.getElementById('app'); this.canvas = document.getElementById('c'); this.ui = document.getElementById('ui'); this.stage = new Stage(this.canvas); this.stage.maxDpr = o.dpr || 2; this.stage.samples = o.samples ?? 4; this.sky = new Sky(this.stage.scene); this.sky.stage = this.stage; this.cu = new CineUI(document.getElementById('cine')); this.cine = new Cine(this.stage, this.cu); this.cine.sfxFn = (n, v, r) => this.sfx(n, v, r); this.scene = null; this.ptr = new Map(); this.paused = false; this.net = new Nettete(); this.fixed = !!o.dpr; this._input(); this.resize(); addEventListener('resize', () => this.resize()); addEventListener('orientationchange', () => setTimeout(() => this.resize(), 250)); document.addEventListener('visibilitychange', () => this._vis()); addEventListener('pagehide', () => this._vis(true)); this.fadeEl = document.getElementById('fade');
  }
  sfx(n, v, r) { this.audio?.sfx(n, v, r); }
  music(n, o) { this.audio?.music(n, o); }
  _vis(h) { const hid = h === true || document.hidden; this.hidden = hid; this.cancelPtr(); if (hid) { this.scene?.onHide?.(); this.audio?.suspend(); this.save?.flush?.(); } else { this.last = performance.now(); this.audio?.resume(); } }
  resize() { const W = innerWidth, H = innerHeight, w = this.w = Math.min(W, Math.round(H * .64)), h = this.h = H; this.ox = Math.round((W - w) / 2); this.root.classList.toggle('large', w < W); Object.assign(this.root.style, { width: w + 'px', height: h + 'px', left: this.ox + 'px' }); this.root.style.setProperty('--vh', h / 100 + 'px'); this.root.style.setProperty('--vw', w / 100 + 'px'); this.cancelPtr(); this.stage.resize(w, h); this.scene?.onResize?.(w, h); }
  loc(e) { return { x: e.clientX - this.ox, y: e.clientY }; }
  _input() {
    const c = this.canvas; c.addEventListener('pointerdown', e => { e.preventDefault(); this.audio?.unlock(); const p = { id: e.pointerId, ...this.loc(e), t: performance.now() }; p.x0 = p.x; p.y0 = p.y; this.ptr.set(e.pointerId, p); try { c.setPointerCapture(e.pointerId); } catch { /* pointeur déjà relâché */ } this.scene?.down?.(p); });
    c.addEventListener('pointermove', e => { const p = this.ptr.get(e.pointerId); if (!p) return; const q = this.loc(e); p.dx = q.x - p.x; p.dy = q.y - p.y; p.x = q.x; p.y = q.y; p.far = p.far || Math.hypot(p.x - p.x0, p.y - p.y0) > 11; this.scene?.move?.(p); });
    const up = (e, cancel) => { const p = this.ptr.get(e.pointerId); if (!p) return; this.ptr.delete(e.pointerId); p.tap = !p.far && performance.now() - p.t < 420; cancel ? this.scene?.cancel?.(p) : this.scene?.up?.(p); }; c.addEventListener('pointerup', e => up(e)); c.addEventListener('pointercancel', e => up(e, true)); for (const n of ['touchstart', 'touchmove', 'gesturestart', 'contextmenu', 'dblclick']) this.root.addEventListener(n, e => { if (e.target.closest?.('.scroll')) return; if (e.cancelable && n !== 'touchstart') e.preventDefault(); }, { passive: false }); this.root.addEventListener('pointerdown', () => this.audio?.unlock(), true);
  }
  cancelPtr() { for (const p of this.ptr.values()) this.scene?.cancel?.(p); this.ptr.clear(); }
  ray(x, y, out = new THREE.Vector3(), h = 0) { const c = this.stage.camera; _n.set(x / this.w * 2 - 1, 1 - y / this.h * 2); _r.setFromCamera(_n, c); const d = _r.ray.direction, o = _r.ray.origin; if (d.y > -.001) return null; return out.copy(o).addScaledVector(d, (h - o.y) / d.y); }
  proj(x, y, z) { _v.set(x, y, z).project(this.stage.camera); return { x: (_v.x * .5 + .5) * this.w, y: (.5 - _v.y * .5) * this.h, ok: _v.z < 1 }; }
  async fade(on, ms = 320, col = '#05070f') { const f = this.fadeEl; f.style.background = col; f.style.transition = `opacity ${ms}ms linear`; f.style.pointerEvents = on ? 'auto' : 'none'; await frame(); f.style.opacity = on ? 1 : 0; await wait(ms + 30); }
  async go(make, o = {}) { if (this.going) return; this.going = true; try { await this.fade(1, o.in ?? 280); if (o.charge) this.jeu?.e.chargement(o.charge); this.cine.finish(true); const old = this.scene; this.scene = null; await old?.dispose?.(); this.ui.innerHTML = ''; this.stage.resetFx(); G.uDim.value = 0; const s = await make(this); this.scene = s; s.enter?.(); s.update?.(.001); this.stage.render(); await frame(); this.jeu?.e.chargement(null); await this.fade(0, o.out ?? 380); s.ready?.(); return s; } finally { this.going = false; } }
  tick(dt) { G.uTime.value += dt; this.sky.update(dt); this.scene?.update?.(dt); }
  start() { this.last = performance.now(); const f = n => { requestAnimationFrame(f); if (this.hidden) return; const raw = (n - this.last) / 1000; this.last = n; if (!this.scene) return; this._adapt(raw); this.tick(Math.min(.05, Math.max(.001, raw))); this.stage.render(); }; requestAnimationFrame(f); }
  // netteté : voir src/nettete.js
  _adapt(dt) { if (this.fixed || !this.net.image(dt)) return; const S = this.stage; S.scale = this.net.k; S.resize(this.w, this.h); }
}
const _n = new THREE.Vector2(), _r = new THREE.Raycaster(), _v = new THREE.Vector3();
