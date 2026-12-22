// Boss : chaque cerveau est une coroutine (yield = attendre l'image suivante).
import { Actor } from './gfx.js';
import { rnd, pick, clamp, lerp, TAU } from './world.js';
import { SP } from './fx.js';
import { BOSS } from './data.js';
import { bossPose } from './anim.js';
const hyp = Math.hypot, dA = (a, b) => Math.atan2(Math.sin(b - a), Math.cos(b - a));

export class Boss {
  constructor(g, id, x, z) { const d = BOSS[id]; Object.assign(this, { boss: 1, g, id, x, z, y: 0, r: d.r, h: d.h * .8, s: d.s, hp: d.pv * Math.pow(2.35, g.loop * 4) , ry: 0, t: 0, mode: 'idle', p: 0, run: 0, ph: 0, flash: 0, frost: 0, sq: 0, dead: 0, spawn: 0, phase: 1, def: d, side: 1 }); this.max = this.hp; this.actor = new Actor(id); this.brain = this[id](); this.dmg = 15; }
  get P() { return this.g.P; }
  ang() { return Math.atan2(this.P.x - this.x, this.P.z - this.z); } dist() { return hyp(this.P.x - this.x, this.P.z - this.z); }
  update(dt) {
    this.dt_ = dt; this.t += dt; const g = this.g; if (this.phase === 1 && this.hp < this.max * .5) { this.phase = 2; this.rage = 1; } this.brain.next(); g.world.keep(this, this.r + .4); this.gy = g.world.h(this.x, this.z);
    for (const o of g.world.obst) { const ex = this.x - o.x, ez = this.z - o.z, l = hyp(ex, ez), m = o.r + this.r * .7; if (l < m && l > .01 && !this.vole) { this.x = o.x + ex / l * m; this.z = o.z + ez / l * m; } } if (this.dist() < this.r + .45 && this.y < 1.2 && this.P.y < 1.2 && !this.vole) g.hurtP(this.dmg, this.x, this.z);
  }
  draw() { const b = this.actor.rig.reset(); bossPose[this.id](b, { t: this.t, mode: this.mode, p: this.p, run: this.run, ph: this.ph, side: this.side, dead: this.dead }); const o = this.actor.obj, q = this.sq * .06; o.position.set(this.x, (this.gy || 0) + this.y, this.z); o.rotation.set(0, this.ry, 0); o.scale.set(this.s * (1 + q), this.s * (1 - q), this.s * (1 + q)); this.actor.flash = this.flash * .5; this.actor.sync(); }
  // --- briques communes
  *wait(d, mode, f) { let t = 0; if (mode) this.mode = mode; while (t < d) { t += this.dt_; this.p = clamp(t / d, 0, 1); f?.(this.p, this.dt_); yield; } }
  turn(k = 5, a = this.ang()) { this.ry += dA(this.ry, a) * (1 - Math.exp(-this.dt_ * k)); }
  *walk(d, v, near = 3.5) { let t = 0; this.mode = 'idle'; while (t < d) { t += this.dt_; this.turn(5); const m = this.dist() > near ? 1 : 0; this.run = lerp(this.run, m, this.dt_ * 8); this.x += Math.sin(this.ry) * v * this.run * this.dt_; this.z += Math.cos(this.ry) * v * this.run * this.dt_; this.ph += v * this.run * this.dt_ * 2.2; yield; } this.run = 0; }
  *roar() { if (!this.rage) return; this.rage = 0; const g = this.g; this.inv = 1; g.snd.play('rugir'); g.kick(.9); g.ui.banner(this.def.nom + ' s’énerve !', ''); g.g.fx.uWarp.value.set(.5, .5, 0, 1); g.fx.ring(this.x, 0, this.z, 9, 0xff5a3a, .8, 2); const l = hyp(this.P.x - this.x, this.P.z - this.z) || 1; if (l < 6) { this.P.vx += (this.P.x - this.x) / l * 22; this.P.vz += (this.P.z - this.z) / l * 22; } yield* this.wait(1.3, 'roar'); this.inv = 0; const p = g.around(4, 7); g.drop('kart', p.x, p.z); g.ui.toast('KART FURIE est apparu !', '#ff2f55'); this.mode = 'idle'; }
  *jump(tx, tz, r, dmg, dur = .95, wave = 0) { const g = this.g; g.world.keep(this._o = { x: tx, z: tz }, this.r + .5); tx = this._o.x; tz = this._o.z; yield* this.wait(.42, 'prep', () => this.turn(8)); const x0 = this.x, z0 = this.z; g.tele.circle(tx, tz, r, dur); g.snd.play('saut', .5, .7); g.fx.puff(this.x, 0, this.z, 1.4, 0xffffff, 10, 4); this.vole = 1; yield* this.wait(dur, 'air', k => { this.x = lerp(x0, tx, k); this.z = lerp(z0, tz, k); this.y = Math.sin(k * Math.PI) * 7; }); this.y = 0; this.vole = 0; g.kick(.85); g.snd.play('boum', .9, .9); g.land(tx, tz, r * 1.1); if (hyp(this.P.x - tx, this.P.z - tz) < r && this.P.y < 1) g.hurtP(dmg, tx, tz); g.hitProps(tx, tz, r); if (wave) g.wave(tx, tz, wave, dmg * .8, this.col || 0xffffff, 8.5); yield* this.wait(.5, 'land'); this.mode = 'idle'; }
  *charge(len, w, v, dmg, prep = .8) { const g = this.g, a = this.ang(); g.tele.line(this.x, this.z, a, len, w, prep); yield* this.wait(prep, 'prep', () => this.turn(9, a)); g.snd.play('dash', 1, .6); this.mode = this.chMode || 'idle'; let d = 0, hit = 0; this.vole = this.id === 'hululu'; while (d < len) { const s = v * this.dt_; d += s; this.x += Math.sin(a) * s; this.z += Math.cos(a) * s; this.ph += s * 2.5; this.run = 1; g.fx.puff(this.x + rnd(-1, 1), .2, this.z + rnd(-1, 1), .9, 0xf2e0c0, 1, 1); if (!hit && this.dist() < this.r + .7 && this.P.y < 1.4) { hit = 1; g.hurtP(dmg, this.x, this.z); } g.hitProps(this.x, this.z, this.r); if (g.world.keep(this, this.r + .4) && d > 2) break; yield; } this.vole = 0; this.run = 0; g.kick(.3); this.mode = 'idle'; yield* this.wait(.35); }
  fan(n, sp, v, c, d, o) { const a = this.ang(), g = this.g; for (let i = 0; i < n; i++) g.bullet(this.x + Math.sin(this.ry) * this.r * .7, 1.4, this.z + Math.cos(this.ry) * this.r * .7, a + (i - (n - 1) / 2) * sp, v, d, c, o); }
  radial(n, v, c, d, o, off = 0) { for (let i = 0; i < n; i++) this.g.bullet(this.x, 1.2, this.z, (i + off) / n * TAU, v, d, c, o); }
  // --- Roi Gélato
  *roigelato() {
    const g = this.g; this.col = 0xff9ad0; yield; while (true) {
      yield* this.roar(); const k = this.phase, a = pick(k > 1 ? ['saut3', 'crache', 'saut3', 'appel'] : ['saut', 'crache', 'saut', 'appel']); yield* this.walk(rnd(.8, 1.5), 1.7 + k * .5);
      if (a === 'saut') yield* this.jump(this.P.x, this.P.z, 3, 18, .95, 7); if (a === 'saut3') for (let i = 0; i < 3; i++) yield* this.jump(this.P.x + this.P.vx * .3, this.P.z + this.P.vz * .3, 2.8, 18, .72, i === 2 ? 9 : 0);
      if (a === 'crache') for (let i = 0; i < 1 + k; i++) { let sh = 0; yield* this.wait(.75, 'spit', p => { this.turn(7); if (!sh && p > .5) { sh = 1; g.snd.play('plop', .8, .7); this.radial(10 + k * 3, 4.8, 0xff86c0, 12, {}, i * .5); this.fan(3, .22, 7, 0xff5fa8, 12); } }); }
      if (a === 'appel') { g.snd.play('rugir', .5, 1.4); yield* this.wait(.7, 'roar'); for (let i = 0; i < 4 + k * 2; i++) { const b = i / (4 + k * 2) * TAU; g.spawn(rnd() < .7 ? 'gelee' : 'champi', this.x + Math.cos(b) * 3.2, this.z + Math.sin(b) * 3.2); } } this.mode = 'idle';
    }
  }
  // --- Général Pincemoi
  *pincemoi() {
    const g = this.g; yield; while (true) {
      yield* this.roar(); const k = this.phase, a = pick(['charge', 'pinces', 'bulles', k > 1 ? 'pinces' : 'charge', k > 1 ? 'appel' : 'bulles']); yield* this.walk(rnd(.6, 1.2), 2.6 + k * .6);
      if (a === 'charge') for (let i = 0; i < k + 1; i++) yield* this.charge(11, 1.7, 17, 18, i ? .5 : .8);
      if (a === 'pinces') { const n = 3 + k * 2, b0 = this.ang(); for (let i = 0; i < n; i++) { this.side = i % 2 ? 1 : -1; const d = 2.6 + i * 1.5, b = b0 + this.side * .16, x = i > 2 ? this.P.x + rnd(-1, 1) : this.x + Math.sin(b) * d, z = i > 2 ? this.P.z + rnd(-1, 1) : this.z + Math.cos(b) * d; g.tele.circle(x, z, 2, .58, { cb: () => { const h = g.world.h(x, z); g.fx.explosion(x, h, z, 1.8, 0xffa060, { smoke: 0xf2dca8 }); g.snd.play('marteau', .7); g.kick(.4); if (hyp(this.P.x - x, this.P.z - z) < 2 && this.P.y < 1) g.hurtP(16, x, z); g.hitProps(x, z, 2); } }); yield* this.wait(.36, 'slam', () => this.turn(3)); } yield* this.wait(.5, 'idle'); }
      if (a === 'bulles') { let q = 0; yield* this.wait(1.7 + k * .5, 'bulles', (p, dt) => { this.turn(3); q -= dt; if (q < 0) { q = .2; g.snd.play('bulle', .5, .8); this.fan(k + 2, .36, rnd(3.8, 5.6), 0x7ae8ff, 11, { s: 1.35, r: .34 }); } }); }
      if (a === 'appel') { yield* this.wait(.7, 'roar'); for (let i = 0; i < 7; i++) { const p = g.around(5, 8); g.spawn('pincou', p.x, p.z); } } this.mode = 'idle';
    }
  }
  // --- Reine Hululu
  *hululu() {
    const g = this.g; this.chMode = 'fonce'; yield; while (true) {
      yield* this.roar(); const k = this.phase, a = pick(['plumes', 'fonce', 'spirale', k > 1 ? 'eclipse' : 'plumes', k > 1 ? 'spirale' : 'fonce']); yield* this.walk(rnd(.6, 1.1), 3.4 + k * .5, 5);
      if (a === 'plumes') for (let i = 0; i < 2 + k; i++) { yield* this.wait(.42, 'prep', () => this.turn(9)); g.snd.play('dash', .7, 1.3); this.fan(7 + k * 2, .17, 8.5, 0xb09aff, 13, { k: 'plume', r: .26 }); yield* this.wait(.3, 'tir'); }
      if (a === 'fonce') for (let i = 0; i < 1 + k; i++) yield* this.charge(13, 1.5, 21, 19, i ? .48 : .75);
      if (a === 'spirale') { let q = 0, o = rnd(TAU); yield* this.wait(2.2 + k * .5, 'spirale', (p, dt) => { q -= dt; o += dt * (k > 1 ? 2.6 : 2); if (q < 0) { q = .1; g.snd.play('plop', .2, 1.6, .08); for (let i = 0; i < 3 + k; i++) g.bullet(this.x, 1.3, this.z, o + i / (3 + k) * TAU, 5.4, 12, 0x9a7aff, { k: 'plume', r: .24, curve: .22 }); } }); }
      if (a === 'eclipse') { for (let j = 0; j < 3; j++) { g.fx.puff(this.x, 1.5, this.z, 2.2, 0x5a46c4, 16, 5); g.snd.play('gel', .5, .6); this.actor.grp.visible = false; this.inv = 1; this.vole = 1; yield* this.wait(.35); const b = rnd(TAU); this.x = this.P.x + Math.cos(b) * 5.5; this.z = this.P.z + Math.sin(b) * 5.5; g.world.keep(this, 2); this.ry = this.ang(); this.actor.grp.visible = true; this.inv = 0; this.vole = 0; g.fx.puff(this.x, 1.5, this.z, 2.2, 0xb09aff, 14, 5); yield* this.wait(.3, 'prep', () => this.turn(9)); this.radial(14, 6.5, 0xb09aff, 13, { k: 'plume', r: .26 }, j * .5); yield* this.wait(.35, 'tir'); } for (let i = 0; i < 6; i++) { const p = g.around(6, 9); g.spawn('zinzin', p.x, p.z); } } this.mode = 'idle';
    }
  }
  // --- Magmou le Grand
  *magmou() {
    const g = this.g; yield; while (true) {
      yield* this.roar(); const k = this.phase, a = pick(['feu', 'meteores', 'stomp', 'vol', k > 1 ? 'meteores' : 'feu']); yield* this.walk(rnd(.7, 1.3), 2.2 + k * .6, 4);
      if (a === 'feu') { yield* this.wait(.7, 'prep', () => this.turn(6)); const s = rnd() < .5 ? 1 : -1, a0 = this.ang() - s * .9; let q = 0; yield* this.wait(1.7, 'feu', (p, dt) => { this.ry += dA(this.ry, a0 + s * p * 1.8) * (1 - Math.exp(-dt * 14)); q -= dt; const x = this.x + Math.sin(this.ry) * 2.2, z = this.z + Math.cos(this.ry) * 2.2; if (q < 0) { q = .055; g.snd.play('feu', .35, 1, .1); g.bullet(x, 2, z, this.ry + rnd(-.13, .13), rnd(9, 12), 13, 0xff7a1f, { k: 'feu', life: .95, s: 1.3, r: .3 }); g.fx.light(x, 1.5, z, 0xff7a1f, 7, .12, 2.4); } for (let i = 0; i < 2; i++) { const b = this.ry + rnd(-.16, .16), v = rnd(9, 14); g.fx.add({ x, y: 2.1, z, vx: Math.sin(b) * v, vz: Math.cos(b) * v, vy: -1.4, sp: SP.flamme, c: 0xffe04a, c2: 0xff3a1a, k: 1.7, add: .6, s0: .9, s1: 1.9, life: .6, rot: rnd(TAU), vr: 3 }); } }); }
      if (a === 'meteores') { g.snd.play('rugir', .6, 1.2); yield* this.wait(.6, 'roar'); const n = 8 + k * 5; for (let i = 0; i < n; i++) { const o = i % 3 ? { x: this.P.x + rnd(-6, 6), z: this.P.z + rnd(-6, 6) } : { x: this.P.x + this.P.vx * .5, z: this.P.z + this.P.vz * .5 }; g.world.keep(o, 1); g.tele.circle(o.x, o.z, 2.1, 1, { cb: () => { const h = g.world.h(o.x, o.z); g.fx.explosion(o.x, h, o.z, 2.1, 0xff6a1a); g.snd.play('boum', .5, 1.2, .08); g.kick(.35); if (hyp(this.P.x - o.x, this.P.z - o.z) < 2.1 && this.P.y < 1) g.hurtP(17, o.x, o.z); g.hitProps(o.x, o.z, 2.1); } }); g.meteor(o.x, o.z, 1); yield* this.wait(.17, 'roar'); } }
      if (a === 'stomp') for (let i = 0; i < 1 + k; i++) { let s = 0; yield* this.wait(.8, 'stomp', p => { this.turn(4); if (!s && p > .62) { s = 1; g.snd.play('marteau', 1, .7); g.kick(.8); g.land(this.x, this.z, 3.5); g.wave(this.x, this.z, 13, 15, 0xffa04a, 9.5); if (k > 1) this.radial(12, 5, 0xff7a1f, 12, { k: 'feu' }, i * .5); } }); }
      if (a === 'vol') { const p0 = { x: this.x, z: this.z }, T = { x: this.P.x, z: this.P.z }; g.world.keep(T, 3); yield* this.wait(.5, 'prep', () => this.turn(7)); g.tele.circle(T.x, T.z, 4, 1.35); this.vole = 1; g.snd.play('dash', 1, .5); yield* this.wait(1.35, 'vol', p => { this.x = lerp(p0.x, T.x, p); this.z = lerp(p0.z, T.z, p); }); this.vole = 0; g.kick(1); g.snd.play('boum', 1, .8); g.land(T.x, T.z, 5); g.fx.explosion(T.x, 0, T.z, 3, 0xff7a1f); if (this.dist() < 4 && this.P.y < 1) g.hurtP(20, T.x, T.z); g.wave(T.x, T.z, 11, 14, 0xffa04a, 9); g.hitProps(T.x, T.z, 4); yield* this.wait(.5, 'idle'); } this.mode = 'idle';
    }
  }
}
