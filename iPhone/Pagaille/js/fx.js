// Effets : particules, traits (rayons, étincelles), arcs d'épée, chiffres de dégâts, lumières.
import { THREE, U, NPT } from './gfx.js';
import { rnd, TAU, TEL, NTEL } from './world.js';

const CELL = 128, GR = 4; // atlas 4x4
export const SP = { lueur: 0, puff: 1, etoile: 2, trait: 3, anneau: 4, coeur: 5, petale: 6, goutte: 7, flamme: 8, flash: 9, note: 10, eclat: 11, feuille: 12, choc: 13, disque: 14, confetti: 15 };
function atlas() {
  const c = document.createElement('canvas'); c.width = c.height = CELL * GR; const x = c.getContext('2d'); const at = (i, f) => { x.save(); x.beginPath(); x.rect((i % GR) * CELL, (i / GR | 0) * CELL, CELL, CELL); x.clip(); x.translate((i % GR + .5) * CELL, ((i / GR | 0) + .5) * CELL); f(); x.restore(); };
  const rg = (r, st) => { const g = x.createRadialGradient(0, 0, 0, 0, 0, r); st.forEach(([o, k]) => g.addColorStop(o, k)); return g; }, W = a => `rgba(255,255,255,${a})`, disc = (px, py, r) => { x.beginPath(); x.arc(px, py, r, 0, TAU); x.fill(); };
  const star = (n, r, k) => { x.beginPath(); for (let i = 0; i < n * 2; i++) { const a = i / n * Math.PI - Math.PI / 2, q = i % 2 ? r * k : r; x.lineTo(Math.cos(a) * q, Math.sin(a) * q); } x.closePath(); x.fill(); };
  at(0, () => { x.fillStyle = rg(62, [[0, W(1)], [.25, W(.6)], [.6, W(.16)], [1, W(0)]]); disc(0, 0, 62); });
  at(1, () => { x.fillStyle = '#b9b9c9'; for (const [a, b, r] of [[-20, 12, 30], [22, 14, 28], [0, -10, 34], [-26, -10, 24], [26, -12, 24], [0, 24, 28]]) disc(a, b, r); x.fillStyle = '#fff'; for (const [a, b, r] of [[-22, 4, 25], [18, 4, 24], [-2, -18, 29], [-24, -14, 18], [22, -18, 18]]) disc(a, b, r); });
  at(2, () => { x.fillStyle = '#fff'; x.lineJoin = 'round'; star(5, 56, .48); });
  at(3, () => { const g = x.createLinearGradient(0, -60, 0, 60); g.addColorStop(0, W(0)); g.addColorStop(.75, W(1)); g.addColorStop(1, W(.9)); x.fillStyle = g; x.beginPath(); x.moveTo(0, -60); x.quadraticCurveTo(26, 40, 0, 60); x.quadraticCurveTo(-26, 40, 0, -60); x.fill(); });
  at(4, () => { x.strokeStyle = '#fff'; x.lineWidth = 9; x.beginPath(); x.arc(0, 0, 54, 0, TAU); x.stroke(); });
  at(5, () => { x.fillStyle = '#fff'; x.beginPath(); x.moveTo(0, 48); x.bezierCurveTo(-90, -14, -40, -74, 0, -28); x.bezierCurveTo(40, -74, 90, -14, 0, 48); x.fill(); });
  at(6, () => { x.fillStyle = '#fff'; x.beginPath(); x.ellipse(0, 0, 26, 46, .4, 0, TAU); x.fill(); x.fillStyle = W(.4); });
  at(7, () => { x.fillStyle = '#fff'; x.beginPath(); x.moveTo(0, -56); x.bezierCurveTo(12, -20, 38, 6, 34, 26); x.arc(0, 26, 34, 0, Math.PI); x.bezierCurveTo(-38, 6, -12, -20, 0, -56); x.fill(); });
  at(8, () => { x.fillStyle = '#d8d8d8'; const fl = k => { x.beginPath(); x.moveTo(0, -58 * k); x.bezierCurveTo(20 * k, -26 * k, 44 * k, -4 * k, 36 * k, 26 * k); x.bezierCurveTo(28 * k, 58 * k, -28 * k, 58 * k, -36 * k, 26 * k); x.bezierCurveTo(-42 * k, 0, -18 * k, -10 * k, -14 * k, -30 * k); x.bezierCurveTo(-8 * k, -20 * k, -4 * k, -40 * k, 0, -58 * k); x.fill(); }; fl(1); x.translate(0, 14); x.fillStyle = '#fff'; fl(.62); });
  at(9, () => { x.fillStyle = '#fff'; star(8, 60, .34); }); at(10, () => { x.fillStyle = '#fff'; disc(-14, 34, 18); x.fillRect(-2, -46, 9, 82); x.beginPath(); x.moveTo(4, -46); x.quadraticCurveTo(40, -30, 30, 4); x.quadraticCurveTo(26, -16, 4, -18); x.fill(); });
  at(11, () => { x.fillStyle = '#fff'; x.beginPath(); x.moveTo(-30, 30); x.lineTo(4, -46); x.lineTo(34, 24); x.closePath(); x.fill(); }); at(12, () => { x.fillStyle = '#fff'; x.beginPath(); x.moveTo(0, -54); x.quadraticCurveTo(44, -6, 0, 54); x.quadraticCurveTo(-44, -6, 0, -54); x.fill(); x.globalCompositeOperation = 'destination-out'; x.fillRect(-2, -30, 4, 84); });
  at(13, () => { x.fillStyle = rg(62, [[0, W(0)], [.74, W(0)], [.9, W(.75)], [.95, W(1)], [1, W(0)]]); disc(0, 0, 62); }); at(14, () => { x.fillStyle = '#fff'; disc(0, 0, 54); }); at(15, () => { x.fillStyle = '#fff'; x.fillRect(-26, -40, 52, 80); });
  const t = new THREE.CanvasTexture(c); t.generateMipmaps = true; t.minFilter = THREE.LinearMipmapLinearFilter; t.flipY = false; return t;
}
const WORDS = ['BOUM !', 'PAF !', 'KO !', 'BING !', 'SPLASH !', 'WAOUH !', 'RATÉ !', 'NIVEAU +'];
function glyphs() { // rangée 0-1 : chiffres, puis mots
  const c = document.createElement('canvas'); c.width = 1024; c.height = 640; const x = c.getContext('2d'); x.textAlign = 'center'; x.textBaseline = 'middle'; x.lineJoin = 'round';
  const d = (s, px, py, sz, lw) => { x.font = `${sz}px Lilita, "Arial Black", sans-serif`; x.lineWidth = lw; x.strokeStyle = '#000'; x.strokeText(s, px, py); x.fillStyle = '#fff'; x.fillText(s, px, py); };
  [...'0123456789!+x-'].forEach((g, i) => d(g, (i % 8 + .5) * 128, (i / 8 | 0) * 128 + 66, 108, 24)); WORDS.forEach((w, i) => { x.save(); x.translate((i % 2 + .5) * 512, 256 + (i / 2 | 0) * 96 + 48); const m = 92; x.font = `${m}px Lilita, "Arial Black"`; const k = Math.min(1, 440 / x.measureText(w).width); x.scale(k, k); d(w, 0, 2, 74, 20); x.restore(); });
  const t = new THREE.CanvasTexture(c); t.flipY = false; t.generateMipmaps = true; t.minFilter = THREE.LinearMipmapLinearFilter; return t;
}
const CO = {}; const col = h => CO[h] ||= new THREE.Color(h);

export class Fx {
  constructor(scene, max = 1500) {
    this.max = max; this.n = 0; const q = new THREE.PlaneGeometry(1, 1), g = this.geo = new THREE.InstancedBufferGeometry(); g.index = q.index; g.attributes.position = q.attributes.position; g.attributes.uv = q.attributes.uv;
    const at = (n, k) => { const a = new THREE.InstancedBufferAttribute(new Float32Array(max * k), k); a.setUsage(THREE.DynamicDrawUsage); g.setAttribute(n, a); return a; };
    this.aP = at('iP', 4); this.aC = at('iC', 4); this.aM = at('iM', 4); this.aX = at('iX', 3);
    const m = new THREE.ShaderMaterial({ transparent: true, depthWrite: false, blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneMinusSrcAlphaFactor, uniforms: { t: { value: atlas() }, uFocus: U.uFocus, uCurve: U.uCurve }, side: THREE.DoubleSide,
      vertexShader: `attribute vec4 iP,iC,iM; attribute vec3 iX; uniform vec3 uFocus; uniform float uCurve; varying vec2 vU; varying vec4 vC; varying float vA;
      void main(){ vec3 c=iP.xyz; vec2 q=position.xy; vec4 v; vec2 d; float s=sin(iM.x),k=cos(iM.x);
       if(iM.w<.5){ d=c.xz-uFocus.xz; c.y-=uCurve*(d.x*d.x*.7+d.y*d.y); v=viewMatrix*vec4(c,1.); v.xy+=mat2(k,s,-s,k)*(q*vec2(iX.x,iX.y))*iP.w; v.z+=iX.z; }
       else if(iM.w<1.5){ vec2 r=mat2(k,s,-s,k)*q*iP.w; c.xz+=r; d=c.xz-uFocus.xz; c.y-=uCurve*(d.x*d.x*.7+d.y*d.y); v=viewMatrix*vec4(c,1.); }
       else { vec3 a=iX; float L=length(a); vec3 u=a/max(L,1e-4); vec3 e=normalize(cameraPosition-c); vec3 r=normalize(cross(u,e)); c+=u*q.y*L+r*q.x*iP.w; d=c.xz-uFocus.xz; c.y-=uCurve*(d.x*d.x*.7+d.y*d.y); v=viewMatrix*vec4(c,1.); }
       gl_Position=projectionMatrix*v; float f=iM.y; vU=(vec2(mod(f,4.),floor(f/4.))+vec2(uv.x,uv.y)*.96+.02)/4.; vC=iC; vA=iM.z; }`,
      fragmentShader: `uniform sampler2D t; varying vec2 vU; varying vec4 vC; varying float vA; void main(){ vec4 x=texture2D(t,vU); float a=x.a*vC.a; if(a<.004) discard; vec3 c=x.rgb/max(x.a,.001)*vC.rgb; gl_FragColor=vec4(c*a,a*(1.-vA));
      #include <colorspace_fragment>
      }` });
    this.mesh = new THREE.Mesh(g, m); this.mesh.frustumCulled = false; this.mesh.renderOrder = 5; scene.add(this.mesh); this.p = []; this.free = [];
    this.lights = []; this.arcs = []; this.texts = []; this.initText(scene); this.initArcs(scene); this.amb = 0; this.dens = 1;
  }
  // particule générique
  add(o) { if (this.p.length >= this.max) return null; const p = this.free.pop() || {}; Object.assign(p, { x: 0, y: 0, z: 0, vx: 0, vy: 0, vz: 0, g: 0, dr: 0, s0: .3, s1: 0, sp: 0, c: 0xffffff, c2: null, k: 1, a: 1, add: 0, rot: 0, vr: 0, life: .5, t: 0, mode: 0, ax: 1, ay: 1, az: 0, floor: null, fade: .4, turb: 0, pop: 0, fol: null }, o); p.col = col(p.c); p.col2 = p.c2 === null ? null : col(p.c2); this.p.push(p); return p; }
  burst(n, x, y, z, o, sp = 4, up = 2) { n = Math.ceil(n * this.dens); for (let i = 0; i < n; i++) { const a = rnd(TAU), v = sp * rnd(.35, 1); this.add({ x, y, z, vx: Math.cos(a) * v, vz: Math.sin(a) * v, vy: up * rnd(.3, 1.2), rot: rnd(TAU), vr: rnd(-6, 6), ...o, s0: (o.s0 ?? .3) * rnd(.6, 1.2), life: (o.life ?? .5) * rnd(.7, 1.2) }); } }
  puff(x, y, z, s = 1, c = 0xffffff, n = 6, sp = 2.2) { this.burst(n, x, y, z, { sp: SP.puff, c, s0: .75 * s, s1: .1, life: .55, dr: 4, pop: 1, vr: 1.5 }, sp * s, 1.4 * s); }
  sparks(x, y, z, c, n = 8, sp = 8) { n = Math.ceil(n * this.dens); for (let i = 0; i < n; i++) { const a = rnd(TAU), v = sp * rnd(.4, 1), u = rnd(1, 5); this.add({ x, y, z, vx: Math.cos(a) * v, vz: Math.sin(a) * v, vy: u, g: 14, dr: 2.5, sp: SP.trait, c, k: 1.8, add: 1, s0: rnd(.09, .16), s1: .03, life: rnd(.2, .45), mode: 3 }); } }
  ring(x, y, z, r, c, life = .4, k = 1.2) { this.add({ x, y: y + .15, z, mode: 1, sp: SP.choc, s0: r * .5, s1: r * 2.15, c, k, add: .7, life, fade: .9 }); }
  beam(ax, ay, az, bx, by, bz, w, c, life = .15, k = 2, sp = SP.trait, add = 1) { this.add({ x: (ax + bx) / 2, y: (ay + by) / 2, z: (az + bz) / 2, mode: 2, ax: bx - ax, ay: by - ay, az: bz - az, s0: w, s1: w * .2, c, k, add, life, sp, fade: 1 }); }
  bolt(ax, ay, az, bx, by, bz, c = 0xfff27a) { let x = ax, y = ay, z = az; const n = 5; for (let i = 1; i <= n; i++) { const t = i / n, j = i < n ? .45 : 0, X = ax + (bx - ax) * t + rnd(-j, j), Y = ay + (by - ay) * t + rnd(-j, j), Z = az + (bz - az) * t + rnd(-j, j); this.beam(x, y, z, X, Y, Z, .42, c, .2, 2.4, SP.disque); this.beam(x, y, z, X, Y, Z, .14, 0xffffff, .22, 2.5, SP.disque); x = X; y = Y; z = Z; } }
  explosion(x, y, z, r, c = 0xff9a2a, o = {}) {
    this.light(x, y + 1, z, o.lc || c, r * 2.6, .32, 1.7); this.add({ x, y: y + .5, z, sp: SP.flash, s0: r * 1.5, s1: r * .8, c: 0xffffff, k: 1.25, add: 1, life: .08, rot: rnd(TAU), az: 1 }); this.add({ x, y: y + .5, z, sp: SP.lueur, s0: r * 2.3, s1: r * 1.5, c, k: .45, add: 1, life: .2 }); this.ring(x, y, z, r * 1.15, c, .3, .9);
    const n = Math.ceil((7 + r * 3) * this.dens); for (let i = 0; i < n; i++) { const a = rnd(TAU), v = r * rnd(1.2, 3.2); this.add({ x: x + Math.cos(a) * r * .2, y: y + rnd(.2, .8), z: z + Math.sin(a) * r * .2, vx: Math.cos(a) * v, vz: Math.sin(a) * v, vy: rnd(.5, 3) * r * .5, dr: 4.5, sp: SP.puff, c: 0xfff3c0, c2: o.smoke || c, k: 1.1, s0: r * rnd(.42, .75), s1: r * .1, life: rnd(.25, .5), rot: rnd(TAU), vr: rnd(-2, 2), pop: 1 }); } this.sparks(x, y + .5, z, c, 6 + r * 3, 5 + r * 2.5);
  }
  splat(x, y, z, c, n = 8) { this.burst(n, x, y, z, { sp: SP.goutte, c, k: 1.1, s0: .26, s1: .06, g: 12, life: .55, vr: 0 }, 3.6, 4.5); }
  light(x, y, z, c, r = 5, dur = .3, k = 2) { if (this.lights.length > 14) return; const q = col(c); this.lights.push({ x, y, z, r, t: 0, dur, k, cr: q.r, cg: q.g, cb: q.b }); }
  arc(o) { const a = this.arcM.find(m => !m.visible) || this.arcM[0]; a.visible = true; a.position.set(o.x, o.y, o.z); a.rotation.set(o.tilt || 0, o.ry, 0, 'YXZ'); a.scale.setScalar(o.r); const u = a.material.uniforms; u.uC.value.set(o.c); u.uD.value = o.side || 1; u.uW.value = o.w || 1.3; a.userData = { t: 0, d: o.d || .24, fol: o.fol }; return a; }
  initArcs(scene) { this.arcM = Array.from({ length: 8 }, () => { const g = new THREE.RingGeometry(.28, 1, 40, 1, 0, TAU).rotateX(-Math.PI / 2); const m = new THREE.Mesh(g, new THREE.ShaderMaterial({ transparent: true, depthWrite: false, side: THREE.DoubleSide, blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneMinusSrcAlphaFactor, uniforms: { uP: { value: 0 }, uC: { value: new THREE.Color() }, uD: { value: 1 }, uW: { value: 1.3 }, uFocus: U.uFocus, uCurve: U.uCurve }, vertexShader: `varying vec2 p; uniform vec3 uFocus; uniform float uCurve; void main(){ p=position.xz; vec4 w=modelMatrix*vec4(position,1.); vec2 d=w.xz-uFocus.xz; w.y-=uCurve*(d.x*d.x*.7+d.y*d.y); gl_Position=projectionMatrix*viewMatrix*w; }`, fragmentShader: `varying vec2 p; uniform float uP,uD,uW; uniform vec3 uC; void main(){ float r=length(p); float a=atan(p.x,p.y)*uD; float hd=mix(uW*1.15,-uW*1.35,smoothstep(0.,.75,uP)); float k=a-hd; float len=uW*1.5*(1.-uP*.55); float tr=smoothstep(len,0.,k)*step(0.,k)*step(abs(a),3.1); float w=mix(.62,.9,uP); float b=smoothstep(w-.34*tr,w+.02,r)*smoothstep(1.,.965,r); float al=b*tr*(1.-smoothstep(.7,1.,uP)); vec3 c=mix(uC*1.5,vec3(1.9),smoothstep(.84,.95,r)*tr); if(al<.01) discard; gl_FragColor=vec4(c*al,al*.55);
      #include <colorspace_fragment>
      }` })); m.visible = false; m.frustumCulled = false; m.renderOrder = 4; scene.add(m); return m; }); }
  initText(scene) {
    const max = 260, q = new THREE.PlaneGeometry(1, 1), g = this.tg = new THREE.InstancedBufferGeometry(); g.index = q.index; g.attributes.position = q.attributes.position; g.attributes.uv = q.attributes.uv; const at = (n, k) => { const a = new THREE.InstancedBufferAttribute(new Float32Array(max * k), k); a.setUsage(THREE.DynamicDrawUsage); g.setAttribute(n, a); return a; }; this.tP = at('iP', 4); this.tC = at('iC', 4); this.tU = at('iU', 4); this.tO = at('iO', 3); this.tmax = max;
    const m = this.tm = new THREE.ShaderMaterial({ transparent: true, depthTest: false, depthWrite: false, uniforms: { t: { value: glyphs() }, uFocus: U.uFocus, uCurve: U.uCurve }, vertexShader: `attribute vec4 iP,iC,iU; attribute vec3 iO; uniform vec3 uFocus; uniform float uCurve; varying vec2 vU; varying vec4 vC; void main(){ vec3 c=iP.xyz; vec2 d=c.xz-uFocus.xz; c.y-=uCurve*(d.x*d.x*.7+d.y*d.y); vec4 v=viewMatrix*vec4(c,1.); float s=sin(iO.z),k=cos(iO.z); v.xy+=mat2(k,s,-s,k)*(vec2(iO.x,0.)+position.xy*vec2(iO.y,1.))*iP.w; gl_Position=projectionMatrix*v; vU=iU.xy+vec2(uv.x,1.-uv.y)*iU.zw; vC=iC; }`, fragmentShader: `uniform sampler2D t; varying vec2 vU; varying vec4 vC; void main(){ vec4 x=texture2D(t,vU); if(x.a*vC.a<.01) discard; float w=x.r/max(x.a,.01); gl_FragColor=vec4(mix(vC.rgb*vC.rgb*.12,vC.rgb*1.15,w),x.a*vC.a);
      #include <colorspace_fragment>
      }` }); const me = new THREE.Mesh(g, m); me.frustumCulled = false; me.renderOrder = 9; scene.add(me);
  }
  regenText() { this.tm.uniforms.t.value.dispose(); this.tm.uniforms.t.value = glyphs(); }
  num(x, y, z, v, c = 0xffffff, s = .62, crit = false) { if (this.texts.length > 46) this.texts.shift(); this.texts.push({ x: x + rnd(-.3, .3), y, z, s: crit ? s * 1.5 : s, c: col(crit ? 0xffd23c : c), t: 0, d: crit ? .85 : .6, str: String(v) + (crit ? '!' : ''), vx: rnd(-.8, .8), rot: crit ? rnd(-.15, .15) : 0 }); }
  word(x, y, z, i, c, s = .8, d = .8) { if (this.texts.length > 46) this.texts.shift(); this.texts.push({ x, y, z, s, c: col(c), t: 0, d, w: i, vx: 0, rot: rnd(-.22, .22) }); }
  ambient(kind, dt, f, night) { this.amb += dt * this.dens; const R = 13; while (this.amb > 0) { const x = f.x + rnd(-R, R), z = f.z + rnd(-R - 5, R - 3); if (kind === 'petales') { this.amb -= .16; this.add({ x, y: rnd(4, 7), z, vx: rnd(.4, 1.3), vy: -.8, vz: rnd(-.4, .4), sp: SP.petale, c: Math.random() < .6 ? 0xffb5d8 : 0xffffff, s0: rnd(.14, .24), s1: .12, life: 5, turb: 1.4, vr: rnd(-3, 3), rot: rnd(TAU), fade: .25 }); } else if (kind === 'lucioles') { this.amb -= .07; this.add({ x, y: rnd(.3, 3), z, vx: rnd(-.3, .3), vz: rnd(-.3, .3), vy: rnd(-.05, .25), sp: SP.lueur, c: Math.random() < .7 ? 0xd8ff6a : 0x7af0ff, k: 1.7, add: 1, s0: rnd(.2, .42), s1: .15, life: rnd(2, 4), turb: .8, fade: 1, pulse: rnd(2, 5) }); } else if (kind === 'braises') { this.amb -= .06; this.add({ x, y: rnd(-.2, 2), z, vx: rnd(-.4, .6), vz: rnd(-.4, .4), vy: rnd(.7, 2), sp: SP.lueur, c: 0xff7a2a, k: 2, add: 1, s0: rnd(.1, .26), s1: .04, life: rnd(2, 4), turb: 1.4, fade: .8 }); } else { this.amb -= .14; this.add({ x, y: rnd(.1, .5), z, sp: SP.etoile, c: 0xfff6c0, k: 1.5, add: 1, s0: 0.01, s1: .26, life: .7, fade: 1, vr: 3 }); } } }
  update(dt, t, focus) {
    const P = this.aP.array, Cc = this.aC.array, M = this.aM.array, X = this.aX.array; let n = 0; const L = this.p;
    for (let i = L.length - 1; i >= 0; i--) { const p = L[i]; p.t += dt; if (p.t >= p.life) { L[i] = L[L.length - 1]; L.pop(); this.free.push(p); } }
    for (const p of L) {
      if (p.g) p.vy -= p.g * dt; if (p.dr) { const k = Math.exp(-p.dr * dt); p.vx *= k; p.vz *= k; p.vy *= k; } if (p.turb) { p.vx += Math.sin(t * 2 + p.y * 2 + p.rot) * p.turb * dt; p.vz += Math.cos(t * 1.7 + p.x) * p.turb * dt; } p.x += p.vx * dt; p.y += p.vy * dt; p.z += p.vz * dt; if (p.fol) { p.x = p.fol.x; p.z = p.fol.z; } if (p.floor !== null && p.y < p.floor) { p.y = p.floor; p.vy *= -.45; p.vx *= .6; p.vz *= .6; } p.rot += p.vr * dt;
      const k = p.t / p.life; let s = p.s0 + (p.s1 - p.s0) * (p.mode === 1 ? 1 - (1 - k) * (1 - k) : k); if (p.pop) s = (k < .18 ? p.s0 * (.4 + .6 * k / .18) : p.s0 + (p.s1 - p.s0) * ((k - .18) / .82) ** 1.6); let a = p.a * Math.min(1, (1 - k) / p.fade); if (p.pulse) a *= Math.min(1, k * 5) * (.35 + .65 * Math.abs(Math.sin(p.t * p.pulse)));
      const j = n * 4, c = p.col, d = p.col2; P[j] = p.x; P[j + 1] = p.y; P[j + 2] = p.z; P[j + 3] = s; const m = d ? Math.min(1, k * 1.8) : 0; Cc[j] = (d ? c.r + (d.r - c.r) * m : c.r) * p.k; Cc[j + 1] = (d ? c.g + (d.g - c.g) * m : c.g) * p.k; Cc[j + 2] = (d ? c.b + (d.b - c.b) * m : c.b) * p.k; Cc[j + 3] = a; M[j] = p.rot; M[j + 1] = p.sp; M[j + 2] = p.add;
      if (p.mode === 3) { M[j + 3] = 2; const v = .055; X[n * 3] = p.vx * v; X[n * 3 + 1] = p.vy * v; X[n * 3 + 2] = p.vz * v; } else { M[j + 3] = p.mode; X[n * 3] = p.ax; X[n * 3 + 1] = p.ay; X[n * 3 + 2] = p.az; } n++;
    }
    this.geo.instanceCount = n; this.mesh.visible = n > 0; for (const a of [this.aP, this.aC, this.aM, this.aX]) { a.clearUpdateRanges(); a.addUpdateRange(0, n * a.itemSize); a.needsUpdate = true; }
    for (const m of this.arcM) if (m.visible) { const u = m.userData; u.t += dt; const k = u.t / u.d; if (k >= 1) m.visible = false; else { m.material.uniforms.uP.value = k; if (u.fol) { m.position.x = u.fol.x; m.position.z = u.fol.z; } } }
    this.lights = this.lights.filter(l => (l.t += dt) < l.dur); const ls = this.lights.slice(-NPT); for (let i = 0; i < NPT; i++) { const l = ls[i], a = U.uPt.value[i], c = U.uPtC.value[i]; if (l) { const k = (1 - l.t / l.dur) * l.k; a.set(l.x, l.y, l.z, l.r); c.set(l.cr * k, l.cg * k, l.cb * k); } else { a.y = -99; c.set(0, 0, 0); } }
    this.drawText(dt);
  }
  drawText(dt) {
    let n = 0; const P = this.tP.array, Cc = this.tC.array, Uu = this.tU.array, O = this.tO.array; this.texts = this.texts.filter(t => (t.t += dt) < t.d);
    for (const t of this.texts) { const k = t.t / t.d, pop = k < .15 ? .5 + k / .15 * .85 : k < .3 ? 1.35 - (k - .15) / .15 * .35 : 1, s = t.s * pop, y = t.y + 1.5 * (1 - (1 - k) ** 2) * (t.w === undefined ? 1 : .6), x = t.x + t.vx * k, a = k > .7 ? (1 - k) / .3 : 1; const put = (u, v, uw, vh, ox, w) => { if (n >= this.tmax) return; const j = n * 4; P[j] = x; P[j + 1] = y; P[j + 2] = t.z; P[j + 3] = s; Cc[j] = t.c.r; Cc[j + 1] = t.c.g; Cc[j + 2] = t.c.b; Cc[j + 3] = a; Uu[j] = u; Uu[j + 1] = v; Uu[j + 2] = uw; Uu[j + 3] = vh; O[n * 3] = ox; O[n * 3 + 1] = w; O[n * 3 + 2] = t.rot; n++; };
      if (t.w !== undefined) put(t.w % 2 / 2, (256 + (t.w / 2 | 0) * 96) / 640, .5, 96 / 640, 0, 512 / 96); else { const m = t.str.length; for (let i = 0; i < m; i++) { const g = '0123456789!+x-'.indexOf(t.str[i]); if (g >= 0) put(g % 8 / 8, (g / 8 | 0) * 128 / 640, 1 / 8, 128 / 640, (i - (m - 1) / 2) * .54, 1); } } }
    this.tg.instanceCount = n; for (const a of [this.tP, this.tC, this.tU, this.tO]) { a.clearUpdateRanges(); a.addUpdateRange(0, n * a.itemSize); a.needsUpdate = true; }
  }
  clear() { this.p.length = 0; this.texts.length = 0; this.lights.length = 0; this.arcM.forEach(m => m.visible = false); }
}
// Zones de danger dessinées dans le sol
export class Tele {
  constructor() { this.l = []; }
  circle(x, z, r, dur, o = {}) { const t = { x, z, r, dur, t: 0, k: 0, ...o }; this.l.push(t); return t; }
  line(x, z, a, len, w, dur, o = {}) { const t = { x, z, r: w, dur, t: 0, k: 1, dx: Math.sin(a), dz: Math.cos(a), len, ...o }; this.l.push(t); return t; }
  aura(x, z, r, c, a = 1) { this.au ||= []; this.au.push([x, z, r, c, a]); }
  update(dt) { const l0 = this.l; this.l = []; const kept = l0.filter(t => { t.t += dt; if (t.t >= t.dur) { t.cb?.(t); return false; } return true; }); this.l = kept.concat(this.l); const A = TEL.uTelA.value, B = TEL.uTelB.value; let i = 0; for (const t of this.l) { if (i >= NTEL) break; A[i].set(t.x, t.z, t.r, t.t / t.dur); if (t.k) B[i].set(1, t.dx, t.dz, t.len); else B[i].set(0, 0, 0, 0); i++; } for (const a of this.au || []) { if (i >= NTEL) break; const c = col(a[3]); A[i].set(a[0], a[1], a[2], a[4]); B[i].set(2, c.r, c.g, c.b); i++; } this.au = []; for (; i < NTEL; i++) A[i].z = 0; }
  clear() { this.l.length = 0; }
}
