// Un joueur complet : géométrie fusionnée (corps + cheveux + accessoires), matériau, squelette, animation.
import * as THREE from 'three';
import { G, SHADOW_GLSL, FOG_GLSL, shadowDefines, LAYER_CAST } from '../gfx/core.js';
import { LIT_GLSL } from '../gfx/toon.js';
import { buildHair } from './hair.js';
import { drawFace } from './face.js';
import { kitTexture } from './kit.js';
import { Clips, Pose, sample, blend, mulBone, hands, keyAt, solve, setRest, UPPER, Ease } from './anim.js';

let META, BUF; export function loadBody(meta, buf) { META = meta; BUF = buf; setRest(meta.bones); }
const PART = { head: 0, jersey: 1, collar: 2, shorts: 3, arms: 4, legs: 5, socks: 6, shoes: 7, hair: 8, accA: 9, accB: 10, accC: 11, coat: 12 };
const geoCache = new Map();
function charGeometry(def, lod) {
  const parts = def.coat ? ['head', 'coat', 'shorts', 'arms', 'legs', 'socks', 'shoes'] : ['head', 'jersey', 'collar', 'shorts', 'arms', 'legs', 'socks', 'shoes'];
  const key = [def.hair, (def.acc || []).join('+'), def.coat ? 1 : 0, lod, def.seed ? def.seed % 7 : 0].join('|'); if (geoCache.has(key)) return geoCache.get(key);
  const H = buildHair(def.hair, def.acc, 7 + (def.seed || 0) % 7, lod), nh = H.p.length / 3; let nv = nh, ni = H.i.length;
  const L = parts.map(p => ({ p, m: META.parts[p], l: META.parts[p].lod[lod] })); for (const { l } of L) { nv += l[1]; ni += l[3]; }
  const pos = new Float32Array(nv * 3), nor = new Float32Array(nv * 3), inf = new Float32Array(nv * 4), si = new Uint8Array(nv * 4), sw = new Uint8Array(nv * 4), idx = nv > 65535 ? new Uint32Array(ni) : new Uint16Array(ni); let v = 0, k = 0;
  for (const { p, m, l } of L) { const [o, n, io, ic] = l, P = new Int16Array(BUF, o, n * 3), N = new Int8Array(BUF, o + n * 6, n * 3), A = new Uint8Array(BUF, o + n * 9, n), J = new Uint8Array(BUF, o + n * 10, n * 4), W = new Uint8Array(BUF, o + n * 14, n * 4), I = new Uint16Array(BUF, io, ic); for (let i = 0; i < n * 3; i++) { pos[v * 3 + i] = P[i] / 16000; nor[v * 3 + i] = N[i] / 127; } for (let i = 0; i < n; i++) { inf[(v + i) * 4] = PART[p]; inf[(v + i) * 4 + 1] = m.fat; inf[(v + i) * 4 + 2] = A[i] / 255; } si.set(J, v * 4); sw.set(W, v * 4); for (let i = 0; i < ic; i++) idx[k + i] = I[i] + v; v += n; k += ic; }
  pos.set(H.p, v * 3); nor.set(H.n, v * 3); for (let i = 0; i < nh; i++) { inf[(v + i) * 4] = H.part[i]; inf[(v + i) * 4 + 1] = -H.t[i]; inf[(v + i) * 4 + 2] = .55 + .45 * Math.min(1, H.t[i] * 2.2 + .25); inf[(v + i) * 4 + 3] = H.b[i]; si[(v + i) * 4] = H.bones[i]; sw[(v + i) * 4] = 255; } for (let i = 0; i < H.i.length; i++) idx[k + i] = H.i[i] + v;
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(pos, 3)); g.setAttribute('normal', new THREE.BufferAttribute(nor, 3)); g.setAttribute('aInf', new THREE.BufferAttribute(inf, 4)); g.setAttribute('skinIndex', new THREE.BufferAttribute(si, 4)); g.setAttribute('skinWeight', new THREE.BufferAttribute(sw, 4, true)); g.setIndex(new THREE.BufferAttribute(idx, 1)); g.boundingSphere = new THREE.Sphere(new THREE.Vector3(0, .9, 0), 3); geoCache.set(key, g); return g;
}
const VCOMMON = /* glsl */`
#include <common>
#include <skinning_pars_vertex>
attribute vec4 aInf; uniform float uFat,uGlove; uniform vec3 uWind; 
void bodyDeform(inout vec3 p, vec3 n){ float pt=aInf.x; if(pt<7.5||pt>11.5){ p+=n*aInf.y*uFat; if(pt>3.5&&pt<4.5&&uGlove>.5&&abs(p.x)>.485) p+=n*.0075; } else p+=uWind*aInf.w; }
`;
const VS = VCOMMON + /* glsl */`
varying vec3 vR,vRN,vN,vW; varying vec4 vI;
void main(){
  vec3 transformed=position; vec3 objectNormal=normal; bodyDeform(transformed,normal); vR=position; vRN=normal; vI=aInf;
  if(aInf.x<.5&&position.z>.0&&position.y>1.38){ vec3 s=normalize((position-vec3(0.,1.49,-.03))*vec3(1.,.75,1.)); objectNormal=normalize(mix(normal,s,.62)); }
  #include <skinbase_vertex>
  #include <skinnormal_vertex>
  #include <skinning_vertex>
  vec4 w=modelMatrix*vec4(transformed,1.); vW=w.xyz; vN=normalize(mat3(modelMatrix)*objectNormal); gl_Position=projectionMatrix*viewMatrix*w;
}`;
const PALF = /* glsl */`
uniform vec3 uPal[14]; uniform sampler2D uKit; uniform float uLong,uGlove,uTrou,uBand;
vec3 baseColor(vec3 r, vec3 rn, vec4 inf){
  float p=inf.x; vec3 c;
  if(p<.5) c=uPal[0];
  else if(p<1.5){ bool back=r.z<-.004; vec2 uv=vec2(clamp(r.x/.96+.5,.005,.995),(r.y-.74)/.66); if(back) uv.x=1.-uv.x; uv.x=uv.x*.5+(back?.5:0.); c=texture2D(uKit,uv).rgb; if(uBand>.5&&r.x>.175&&r.x<.31){ float t=(r.x-.150)*.743-(r.y-1.275)*.669; if(t>.066&&t<.120) c=uPal[13]; } }
  else if(p<2.5) c=uPal[2];
  else if(p<3.5){ c=uPal[3]; if(abs(r.x)>.150&&uTrou<.5) c=mix(c,uPal[2],step(abs(r.z-.004),.016)); }
  else if(p<4.5){ c=uPal[0]; float t=abs(r.x); if(uLong>.5&&t<.462){ c=uLong>1.5?uPal[12]:uPal[1]; } if(uGlove>.5&&t>.470){ c=uPal[10+0]; c=mix(c,uPal[2],step(t,.492)); } }
  else if(p<5.5) c=uTrou>.5?uPal[3]:uPal[0];
  else if(p<6.5){ c=uPal[4]; if(uTrou>.5) c=uPal[3]; else { float y=r.y; c=mix(c,uPal[5],step(.352,y)*step(y,.372)+step(.318,y)*step(y,.332)); } }
  else if(p<7.5){ c=uPal[6]; if(r.y<.0215) c=uPal[7]; else { float s=step(abs(r.y-.052-(r.z-.05)*.25),.008)*step(-.02,r.z)*step(r.z,.075)*step(.03,abs(abs(r.x)-.101)); c=mix(c,uPal[7],s); c=mix(c,uPal[7],step(.11,r.y)*step(r.z,.03)); if(r.z>.02&&r.z<.095&&r.y>.075) c=mix(c,vec3(.96),step(.5,fract(r.z*62.))*step(abs(abs(r.x)-.106),.014)); } }
  else if(p<8.5) c=uPal[8]; else if(p<9.5) c=uPal[9]; else if(p<10.5) c=uPal[11]; else if(p<11.5) c=vec3(.10,.11,.17); else c=uPal[12];
  return c; }`;
const FS = /* glsl */`
varying vec3 vR,vRN,vN,vW; varying vec4 vI; uniform sampler2D uFace; uniform float uHit,uEye,uGlowK; uniform vec3 uGlowC,uHairHi; 
${SHADOW_GLSL}${FOG_GLSL}${LIT_GLSL}${PALF}
void main(){
  vec3 V=normalize(cameraPosition-vW); vec3 N=normalize(vN); vec3 a=baseColor(vR,vRN,vI); float p=vI.x, ao=p<7.5||p>11.5?vI.z:vI.z; float fa=0.; vec4 ft=vec4(0.);
  if(p<.5){ vec2 u=vec2(vR.x/.2+.5,(vR.y-1.385)/.2); if(vR.z>.0&&u.x>0.&&u.x<1.&&u.y>0.&&u.y<1.&&vRN.z>.06){ ft=texture2D(uFace,u); ft.rgb/=max(ft.a,.004); fa=ft.a*smoothstep(.06,.22,vRN.z); a=mix(a,ft.rgb,fa); } 
    ao=mix(ao,1.,.55); if(vR.y<1.40&&vRN.y<-.1) ao*=.45; }
  float sh=shadowAt(vW+N*(p>7.5&&p<8.5?.05:.028)+uSun*.02,dot(N,uSun)); vec3 c=toon(a,N,V,ao,sh,p<.5?.03:.045,p<.5?.35:.8);
  if(fa>.0){ c=mix(c,mix(c,a,.55),fa*step(.5,ft.a)); float li=max(ft.r,max(ft.g,ft.b)); c+=ft.rgb*uEye*fa*smoothstep(.35,.7,li)*2.2; }
  if(p>7.5&&p<8.5){ // reflet des cheveux : anneau brisé
    vec3 H=normalize(uSun+V); float nh=dot(N,H); float t=-vI.y; float ring=smoothstep(.86,.93,nh)*(.65+.35*sin(vR.x*260.+vR.z*210.)); c+=uHairHi*ring*.38*sh; c=mix(c,c*1.12+uHairHi*.04,smoothstep(.55,1.,t)*.5); }
  if(p>10.5&&p<11.5){ vec3 H=normalize(uSun+V); c+=smoothstep(.9,.95,dot(N,H))*.8; }
  if(p>6.5&&p<7.5){ vec3 H=normalize(uSun+V); c+=smoothstep(.93,.97,dot(N,H))*.30*sh; }
  float fr=pow(1.-clamp(dot(N,V),0.,1.),2.2); c+=uGlowC*uGlowK*(fr*1.7+.10); c=mix(c,vec3(1.),uHit);
  c=applyFog(c,vW,cameraPosition,uSun); gl_FragColor=vec4(c,1.);
}`;
const OVS = VCOMMON + /* glsl */`
uniform float uW; uniform vec2 uRes; varying vec3 vR,vRN; varying vec4 vI;
void main(){ vec3 transformed=position; vec3 objectNormal=normal; bodyDeform(transformed,normal); vR=position; vRN=normal; vI=aInf;
  #include <skinbase_vertex>
  #include <skinnormal_vertex>
  #include <skinning_vertex>
  vec4 w=modelMatrix*vec4(transformed,1.); vec4 p=projectionMatrix*viewMatrix*w; vec4 q=projectionMatrix*viewMatrix*vec4(w.xyz+normalize(mat3(modelMatrix)*objectNormal)*.01,1.);
  vec2 d=(q.xy/q.w-p.xy/p.w)*uRes; float l=length(d); float k=uW*uRes.y/800.*clamp(7./p.w,.30,2.3); if(aInf.x<.5&&position.z>.05&&position.y>1.405) k*=.0; if(aInf.x>7.5&&aInf.x<11.5) k*=mix(1.,.45,-aInf.y);
  if(l>1e-5) p.xy+=d/l*k*2./uRes*p.w; p.z+=.00025*p.w; gl_Position=p; }`;
const OFS = /* glsl */`varying vec3 vR,vRN; varying vec4 vI; uniform vec3 uGlowC; uniform float uGlowK; ${PALF} void main(){ vec3 a=baseColor(vR,vRN,vI); vec3 c=a*a*.34*vec3(.95,.82,1.05)+vec3(.02,.015,.05); c+=uGlowC*uGlowK*.9; gl_FragColor=vec4(c,1.); }`;
const col = c => new THREE.Color(c ?? 0xffffff);
export class Character {
  constructor(def, o = {}) {
    this.def = def; this.lod = o.lod ?? 1; this.hd = o.hd ?? false; const root = this.root = new THREE.Group(); this.bones = META.bones.map((b, i) => { const n = new THREE.Bone(); n.position.set(b[2], b[3], b[4]); return n; }); META.bones.forEach((b, i) => { if (b[1] >= 0) this.bones[b[1]].add(this.bones[i]); });
    this.model = new THREE.Group(); this.model.add(this.bones[0]); root.add(this.model); const inv = META.bones.map((b, i) => { let x = 0, y = 0, z = 0; for (let j = i; j >= 0; j = META.bones[j][1]) { x += META.bones[j][2]; y += META.bones[j][3]; z += META.bones[j][4]; } return new THREE.Matrix4().makeTranslation(-x, -y, -z); }); this.skel = new THREE.Skeleton(this.bones, inv);
    this.u = { ...G, uPal: { value: [] }, uKit: { value: null }, uFace: { value: null }, uLong: { value: 0 }, uGlove: { value: 0 }, uTrou: { value: 0 }, uBand: { value: 0 }, uFat: { value: (def.fat ?? -.0055) }, uWind: { value: new THREE.Vector3() }, uHit: { value: 0 }, uEye: { value: 0 }, uGlowC: { value: new THREE.Color(1, 1, 1) }, uGlowK: { value: 0 }, uHairHi: { value: col(def.hairHi || def.hairCol).lerp(new THREE.Color(1, 1, 1), .55) }, uW: { value: 2.3 } };
    this.mat = new THREE.ShaderMaterial({ defines: { ...shadowDefines }, uniforms: this.u, vertexShader: VS, fragmentShader: FS }); this.omat = new THREE.ShaderMaterial({ uniforms: this.u, vertexShader: OVS, fragmentShader: OFS, side: THREE.BackSide });
    this.mesh = new THREE.SkinnedMesh(charGeometry(def, this.lod), this.mat); this.out = new THREE.SkinnedMesh(this.mesh.geometry, this.omat); for (const m of [this.mesh, this.out]) { m.bind(this.skel, new THREE.Matrix4()); m.frustumCulled = false; this.model.add(m); } this.mesh.layers.enable(LAYER_CAST);
    const h = (def.h || 1.62) / 1.645; this.model.scale.setScalar(h); this.scaleH = h; const br = def.broad || 1; this.bones[5].position.x *= br; this.bones[9].position.x *= br; this.bones[4].scale.setScalar(1.12 * (def.headK || 1));
    this.setKit(o.kit, o.num, o); this.faces = {}; this.setFace('neutre');
    this.pose = new Pose(); this.tmp = new Pose(); this.tmp2 = new Pose(); this.speed = 0; this.phase = Math.random() * 3; this.act = null; this.lean = 0; this.leanV = 0; this.look = null; this.lookW = 0; this.wind = new THREE.Vector3(); this.windV = new THREE.Vector3(); this.last = new THREE.Vector3(); this.blinkT = 1 + Math.random() * 3; this.gait = def.gait || 'jog'; this.idle = o.idle || 'idle'; this.fist = [.45, .45]; this.upper = null; this.free = null;
  }
  setKit(kit, num, o = {}) {
    const d = this.def, u = this.u; this.kit = kit; this.num = num; const k = kit || {}; const c = d.clothes || {}; const pal = [d.skin, k.a || c.top || '#ccc', k.c || c.top2 || '#fff', k.s || c.bottom || '#334', k.k || c.sock || '#eee', k.k2 || k.b || c.sock || '#eee', d.boots || c.shoe || '#e8e8ef', d.boots2 || c.sole || '#23263a', d.hairCol, d.accA || k.b || '#c33', k.g || '#fff', d.accB || k.a || '#fff', c.coat || '#f2c21a', k.band || '#e8412c'];
    u.uPal.value = pal.map(x => { const q = new THREE.Color(x); return new THREE.Vector3(q.r, q.g, q.b); }); u.uKit.value = kitTexture(kit ? kit : { id: 'civ' + (c.top || '') + (c.motif || '') + (c.top2 || ''), a: c.top || '#ccc', b: c.top2 || '#fff', c: c.cuff || c.top || '#ccc', n: '#fff', motif: c.motif, crest: c.crest, ca: c.ca, sponsor: c.text }, kit ? num : null, this.hd);
    u.uLong.value = o.keeper || k.long || c.long ? (d.coat ? 2 : 1) : 0; u.uGlove.value = o.keeper ? 1 : 0; u.uTrou.value = !kit && !c.shorts ? 1 : 0; u.uBand.value = o.captain ? 1 : 0;
  }
  setFace(e, hd = this.hd) { if (this.expr === e && this.exprHd === hd) return; this.expr = e; this.exprHd = hd; const key = e + (hd ? 'H' : ''); let t = this.faces[key]; if (!t) { const S = hd ? 512 : 128, c = document.createElement('canvas'); c.width = c.height = S; drawFace(c.getContext('2d'), S, { ...this.def.face, skin: this.def.skin, brow: this.def.face?.brow || this.def.hairCol }, e); t = this.faces[key] = new THREE.CanvasTexture(c); t.premultiplyAlpha = true; t.generateMipmaps = true; t.minFilter = THREE.LinearMipmapLinearFilter; t.anisotropy = 4; } this.u.uFace.value = t; }
  setHd(on) { if (on === this.hd) return; this.hd = on; this.mesh.geometry = this.out.geometry = charGeometry(this.def, on ? 0 : 1); if (this.kit) this.u.uKit.value = kitTexture(this.kit, this.num, on); const e = this.expr; this.expr = null; this.setFace(e, on); }
  // action ponctuelle : clip ou poses clés
  play(name, o = {}) { const keys = Array.isArray(name) ? name : null, clip = keys ? null : Clips[name]; if (!keys && !clip) { console.warn('clip', name); return; } const from = o.from || 0, to = o.to ?? (keys ? keys[keys.length - 1].t : clip.dur); this.act = { clip, keys, t: from, from, to, rate: o.rate ?? 1, fin: o.fin ?? .12, fout: o.fout ?? .18, w: 0, hold: o.hold, root: o.root ?? 'y', mask: o.upper ? UPPER : null, onEnd: o.onEnd, loop: o.loop, el: 0, prev: this.act && this.act.w > .3 ? new Pose().copy(this.pose) : null, name }; if (this.act.prev) this.act.snap = this.act.prev; return this.act; }
  stop(f = .18) { if (this.act) { this.act.ending = f; } }
  update(dt) {
    const P = this.pose, T = this.tmp, v = this.speed; const walk = Clips.walk, jog = Clips.jog, spr = Clips.sprint;
    // locomotion : marche -> trot -> sprint, cadence liée à la vitesse
    let base = Clips[this.idle] || Clips.idle; const s = v / this.scaleH; if (s < .15) { this.phase += dt; sample(base, this.phase, P); if (this.idle === 'idle') { mulBone(P, 3, -7, 0, 0); mulBone(P, 4, -9, 0, 0); mulBone(P, 1, -3, 0, 0); } } else { const cyc = s < 1.9 ? walk : s < 4.6 ? jog : spr, wv = cyc.v; let rate = Math.max(.65, s / wv) / cyc.dur; rate = Math.min(rate, cyc === spr ? 2.15 : cyc === jog ? 1.85 : 1.6); this.cycle = ((this.cycle || 0) + rate * dt) % 1; sample(cyc, this.cycle * cyc.dur, P); if (s < 1.2) { sample(base, this.phase += dt, T); blend(P, T, 1 - (s - .15) / 1.05); } else if (s > 1.5 && s < 2.3) { const o = cyc === walk ? jog : walk; sample(o, this.cycle * o.dur, T); blend(P, T, cyc === walk ? Math.max(0, (s - 1.5) / .8) : Math.max(0, 1 - (s - 1.5) / .8)); } else if (s > 4 && s < 5.2) { const o = cyc === jog ? spr : jog; sample(o, this.cycle * o.dur, T); blend(P, T, cyc === jog ? (s - 4) / 1.2 : 1 - (s - 4) / 1.2); } if (s > 3.4) { const k = Math.min(1, (s - 3.4) / 3); mulBone(P, 1, 9 * k, 0, 0); mulBone(P, 2, 7 * k, 0, 0); mulBone(P, 4, -12 * k, 0, 0); for (const b of AMP) ampBone(P, b, 1 + .28 * k); } }
    hands(P, this.fist[0], this.fist[1]);
    this.leanV += ((this.leanT || 0) - this.lean) * dt * 60 - this.leanV * dt * 12; this.lean += this.leanV * dt; if (Math.abs(this.lean) > .2) { mulBone(P, 0, 0, 0, this.lean); mulBone(P, 2, 0, 0, this.lean * -.25); }
    const a = this.act; if (a) {
      a.el += dt; a.t += dt * a.rate; let done = false; if (a.loop && a.t > a.to) a.t = a.from + (a.t - a.to); if (a.t >= a.to) { a.t = a.to; done = !a.hold; } if (a.t < a.from) a.t = a.from;
      if (a.keys) solve(keyAt(a.keys, a.t), T); else { sample(a.clip, a.t, T); hands(T, this.fist[0], this.fist[1]); if (a.root !== 'xyz') { T.h[0] = 0; T.h[2] = 0; } }
      if (a.snap && a.el < a.fin) { const k = Ease.io(a.el / a.fin); const q = this.tmp2.copy(a.snap); blend(q, T, k); T.copy(q); a.w = 1; } else a.w = a.snap ? 1 : Math.min(1, a.fin > 0 ? a.el / a.fin : 1);
      if (done && !a.ending) { a.ending = a.fout || .001; a.onEnd?.(); } if (a.ending) { a.eo = (a.eo || 0) + dt; a.w = 1 - Math.min(1, a.eo / a.ending); if (a.w <= 0 && this.act === a) this.act = null; } blend(P, T, Ease.io(a.w), a.mask);
    }
    if (this.free) this.free(P, dt); // retouche libre (cinématiques)
    if (this.look) { this.lookW = Math.min(1, this.lookW + dt * 5); } else this.lookW = Math.max(0, this.lookW - dt * 5); if (this.look) { const l = this.root.worldToLocal(_v.copy(this.look)); const yaw = Math.max(-70, Math.min(70, Math.atan2(l.x, l.z) * 57.3)), pit = Math.max(-35, Math.min(35, -Math.atan2(l.y - 1.45 * this.scaleH, Math.hypot(l.x, l.z)) * 57.3)); this.ly = (this.ly || 0) + (yaw - (this.ly || 0)) * Math.min(1, dt * 9); this.lp = (this.lp || 0) + (pit - (this.lp || 0)) * Math.min(1, dt * 9); } if (this.lookW > 0) { const w = this.lookW; mulBone(P, 2, 0, this.ly * .2 * w, 0); mulBone(P, 3, this.lp * .3 * w, this.ly * .3 * w, 0); mulBone(P, 4, this.lp * .5 * w, this.ly * .45 * w, 0); }
    for (let i = 0; i < 27; i++) this.bones[i].quaternion.fromArray(P.q, i * 4); this.bones[0].position.fromArray(P.h);
    // cheveux et tissus : ressort entraîné par la vitesse
    if (dt > 0) { this.root.updateWorldMatrix(true, false); _v.set(0, 1.5, 0).applyMatrix4(this.root.matrixWorld); if (!this.lastOk || _v.distanceTo(this.last) > 3) { this.last.copy(_v); this.lastOk = 1; } _w.subVectors(_v, this.last).divideScalar(Math.max(dt, .004)); this.last.copy(_v); _q.copy(this.root.quaternion).invert(); if (this.root.parent) { this.root.getWorldQuaternion(_q).invert(); } _w.applyQuaternion(_q).multiplyScalar(-.012); const w = this.extraWind; if (w) _w.add(w); _w.clampLength(0, .085); const t = G.uTime.value; _w.x += Math.sin(t * 2.1 + this.phase) * .004; this.windV.addScaledVector(_v.subVectors(_w, this.wind), dt * 130).multiplyScalar(Math.exp(-dt * 11)); this.wind.addScaledVector(this.windV, dt); this.u.uWind.value.copy(this.wind); }
    // clignements
    if (this.hd && (this.expr === 'neutre' || this.expr === 'calme' || this.expr === 'fache' || this.blinking)) { this.blinkT -= dt; if (this.blinkT < 0) { if (this.blinking) { this.setFace(this.blinking); this.blinking = null; this.blinkT = 1.6 + Math.random() * 3.4; } else { this.blinking = this.expr; this.setFace('ferme'); this.blinkT = .09; } } }
  }
  face(e) { this.blinking = null; this.blinkT = 2; this.setFace(e); }
  glow(c, k) { if (c) this.u.uGlowC.value.set(c); this.u.uGlowK.value = k; }
  bonePos(i, out = new THREE.Vector3()) { this.root.updateWorldMatrix(true, true); return out.setFromMatrixPosition(this.bones[i].matrixWorld); }
  dispose() { for (const t of Object.values(this.faces)) t.dispose(); this.mat.dispose(); this.omat.dispose(); this.skel.dispose(); this.root.removeFromParent(); }
}
const AMP = [6, 10, 13, 17, 14, 18]; function ampBone(p, i, k) { const j = i * 4, w = Math.max(-1, Math.min(1, p.q[j + 3])), a = Math.acos(Math.abs(w)), s0 = Math.sin(a); if (s0 < .01) return; const s = Math.sin(a * k) / s0; for (let n = 0; n < 3; n++) p.q[j + n] *= s; p.q[j + 3] = Math.cos(a * k) * Math.sign(w || 1); }
const _v = new THREE.Vector3(), _w = new THREE.Vector3(), _q = new THREE.Quaternion();
