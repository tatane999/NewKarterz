// Moteur de rendu : matériau cartoon unique (squelettes instanciés, vent, monde courbé, contours, lumières d'effets) + post-traitement.
import * as THREE from '../lib/three.module.min.js';
import { MODEL_HEAD, MODEL_B64 } from './models.js';

export const NPT = 5; // lumières d'effets simultanées
const V3 = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z), COL = h => new THREE.Color(h);
export const U = { // uniformes partagés par tous les matériaux
  uTime: { value: 0 }, uSun: { value: V3(.45, .8, .35).normalize() }, uSunCol: { value: V3(.74, .66, .5) },
  uSky: { value: V3(.36, .42, .56) }, uGnd: { value: V3(.2, .19, .3) }, uRim: { value: V3(.8, .85, 1) },
  uHor: { value: COL(0xcfeaff) }, uZen: { value: COL(0x4aa3ff) }, uFog: { value: new THREE.Vector2(30, 90) },
  uFocus: { value: V3() }, uCurve: { value: .0035 }, uPlayer: { value: V3() }, uWind: { value: 1 },
  uPt: { value: Array.from({ length: NPT }, () => new THREE.Vector4(0, -99, 0, 1)) }, uPtC: { value: Array.from({ length: NPT }, () => V3()) },
  uFade: { value: new THREE.Vector4(0, 0, 0, 0) }, uAsp: { value: 1 }, uOut: { value: .0022 }, uNoise: { value: null }, uNight: { value: 0 },
};

const COMMON_V = /* glsl */`
uniform float uTime,uCurve,uWind; uniform vec3 uFocus,uPlayer;
vec3 bend(vec3 w){ vec2 d=w.xz-uFocus.xz; w.y-=uCurve*(d.x*d.x*.7+d.y*d.y); return w; }
`;
const LIGHT = /* glsl */`
uniform vec3 uSun,uSunCol,uSky,uGnd,uRim,uHor,uZen; uniform vec2 uFog; uniform vec4 uPt[${NPT}]; uniform vec3 uPtC[${NPT}];
#if defined(USE_SHADOWMAP) && NUM_DIR_LIGHT_SHADOWS > 0 && !defined(DEPTHPASS)
uniform sampler2D directionalShadowMap[NUM_DIR_LIGHT_SHADOWS]; varying vec4 vSh;
const vec4 UP=vec4(1.,1./256.,1./65536.,1./16777216.)*(255./256.);
float sTap(vec2 u,float z){ return step(z,dot(texture2D(directionalShadowMap[0],u),vec4(255./256.,255./65536.,255./16777216.,1./16777216.))); }
float shadowAt(){ vec3 s=vSh.xyz/vSh.w; if(s.z>1.||s.x<.004||s.y<.004||s.x>.996||s.y>.996) return 1.;
 vec2 t=vec2(SHTX); float z=s.z-.0009;
 float a=sTap(s.xy+t*vec2(-.9,-.35),z)+sTap(s.xy+t*vec2(.35,-.9),z)+sTap(s.xy+t*vec2(.9,.35),z)+sTap(s.xy+t*vec2(-.35,.9),z)+sTap(s.xy,z);
 vec2 e=min(s.xy,1.-s.xy); float f=smoothstep(.0,.06,min(e.x,e.y)); return mix(1.,smoothstep(.1,.9,a*.2),f); }
#else
float shadowAt(){ return 1.; }
#endif
vec3 skyAt(float y){ return mix(uHor,uZen,smoothstep(-.02,.55,y)); }
vec3 shade(vec3 alb,vec3 N,vec3 W,float ao,float gloss,float em,float rimK){
 vec3 V=normalize(cameraPosition-W); float nl=dot(N,uSun); float sh=shadowAt();
 float l=smoothstep(-.06,.2,nl)*sh*mix(.55,1.,ao);
 vec3 amb=mix(uGnd,uSky,N.y*.5+.5)*mix(.42,1.,ao);
 vec3 c=alb*(amb+uSunCol*l);
 float band=(1.-abs(clamp(nl*3.2-.2,-1.,1.)))*sh; c+=alb*alb*uSunCol*band*.35;
 for(int i=0;i<${NPT};i++){ vec3 d=uPt[i].xyz-W; float L=length(d); float a=max(0.,1.-L/uPt[i].w); a*=a; c+=alb*uPtC[i]*a*(.35+.65*max(0.,dot(N,d/max(L,.01)))); }
 float fr=1.-max(dot(N,V),0.); c+=uRim*(alb*.6+.12)*smoothstep(.55,.95,fr)*rimK*(.35+.65*sh)*(.5+.5*N.y);
 if(gloss>.01){ vec3 H=normalize(V+uSun); float s=smoothstep(.965,.985,dot(N,H))+.35*smoothstep(.8,.97,dot(N,H)); c+=s*gloss*(.25+.75*sh)*uSunCol*.55; }
 return mix(c,alb*(1.15+em*.9),em); }
vec3 fog(vec3 c,vec3 W,vec3 W0){ vec3 d=W-cameraPosition; float L=length(d); float f=smoothstep(uFog.x,uFog.y,L); return mix(c,skyAt(d.y/L),f); }
`;

const VERT = /* glsl */`
${COMMON_V}
attribute vec4 aCol,aMat; varying vec3 vN,vW,vC;
#ifdef PAINT
attribute vec4 aCol2; varying vec4 vC2;
#endif
 varying vec4 vM; 
#ifdef SKIN
attribute vec4 aBi,aBw,aAnim; uniform sampler2D uBones; varying vec4 vA;
#endif
#ifdef OUTLINE
uniform float uOut,uAsp; 
#endif
#if defined(USE_SHADOWMAP) && NUM_DIR_LIGHT_SHADOWS > 0 && !defined(DEPTHPASS)
uniform mat4 directionalShadowMatrix[NUM_DIR_LIGHT_SHADOWS]; varying vec4 vSh;
#endif
#ifdef FADE
varying vec4 vF;
#endif
uniform float uSway;
void main(){
 vec3 p=position,n=normal; vC=pow(aCol.rgb,vec3(2.2));
 #ifdef PAINT
 vC2=vec4(pow(aCol2.rgb,vec3(2.2)),aCol2.a);
 #endif
 vM=vec4(aMat.x,aMat.y,aMat.z,aCol.a);
 #ifdef SKIN
 int row=int(aAnim.x+.5); vec4 a=vec4(0.),b=vec4(0.),c=vec4(0.); ivec3 J=ivec3(aBi.xyz*3.+.5);
 float tw=max(aBw.x+aBw.y+aBw.z,.001);
 { float w=aBw.x/tw; a+=w*texelFetch(uBones,ivec2(J.x,row),0); b+=w*texelFetch(uBones,ivec2(J.x+1,row),0); c+=w*texelFetch(uBones,ivec2(J.x+2,row),0); }
 if(aBw.y>.004){ float w=aBw.y/tw; a+=w*texelFetch(uBones,ivec2(J.y,row),0); b+=w*texelFetch(uBones,ivec2(J.y+1,row),0); c+=w*texelFetch(uBones,ivec2(J.y+2,row),0); }
 if(aBw.z>.004){ float w=aBw.z/tw; a+=w*texelFetch(uBones,ivec2(J.z,row),0); b+=w*texelFetch(uBones,ivec2(J.z+1,row),0); c+=w*texelFetch(uBones,ivec2(J.z+2,row),0); }
 vec4 q=vec4(p,1.); p=vec3(dot(a,q),dot(b,q),dot(c,q)); n=normalize(vec3(dot(a.xyz,n),dot(b.xyz,n),dot(c.xyz,n)));
 vA=aAnim;
 #endif
 mat4 M=modelMatrix;
 #ifdef USE_INSTANCING
 M=M*instanceMatrix;
 #endif
 vec4 w=M*vec4(p,1.); n=normalize(mat3(M)*n);
 #ifdef USE_INSTANCING_COLOR
 vC*=instanceColor;
  #ifdef PAINT
  vC2.rgb*=instanceColor;
  #endif
 #endif
 float sw=aMat.y*uSway;
 if(sw>0.){ vec3 o=(M*vec4(0.,0.,0.,1.)).xyz; float t=uTime*1.7+o.x*.35+o.z*.28;
  w.xz+=sw*uWind*vec2(sin(t)+.4*sin(t*2.3+p.y*2.+p.x),.6*cos(t*.8)+.3*sin(t*2.7+p.z*2.));
  #ifdef TREAD
  vec2 d=w.xz-uPlayer.xz; float L=length(d); float k=smoothstep(1.1,.2,L)*aMat.y; w.xz+=d/max(L,.05)*k*2.2; w.y-=k*1.2;
  #endif
 }
 vN=n;
 #if defined(USE_SHADOWMAP) && NUM_DIR_LIGHT_SHADOWS > 0 && !defined(DEPTHPASS)
 vSh=directionalShadowMatrix[0]*vec4(w.xyz+n*.045,1.);
 #endif
 vec3 wb=bend(w.xyz); vW=wb;
 #ifdef DEPTHPASS
 wb=w.xyz;
 #endif
 vec4 v=viewMatrix*vec4(wb,1.);
 #ifdef OUTLINE
 vec3 nv=normalize(mat3(viewMatrix)*n); v.xyz+=nv*uOut*(-v.z)*(aMat.w>.5?0.:1.)*(1.-.0*vM.x);
 #endif
 gl_Position=projectionMatrix*v;
 #ifdef FADE
 vF=vec4(gl_Position.xy/gl_Position.w,-v.z,1.);
 #endif
}`;
const FRAG = /* glsl */`
#include <packing>
${LIGHT}
varying vec3 vN,vW,vC; varying vec4 vM; uniform float uRimK;
#ifdef PAINT
varying vec4 vC2;
#endif
 uniform vec3 uTint;
#ifdef SKIN
varying vec4 vA;
#endif
#ifdef FADE
varying vec4 vF; uniform vec4 uFade; uniform float uAsp;
#endif
float bayer(vec2 p){ ivec2 q=ivec2(mod(p,4.)); int i=q.x+q.y*4; 
 int m[16]=int[16](0,8,2,10,12,4,14,6,3,11,1,9,15,7,13,5); return (float(m[i])+.5)/16.; }
void main(){
 #ifdef SKIN
 if(vA.w<.999 && bayer(gl_FragCoord.xy)>vA.w) discard;
 #endif
 #ifdef FADE
 { vec2 d=(vF.xy/max(vF.w,.01)-uFade.xy)*vec2(uAsp,1.); if(d.y<0.) d.y*=.6; float k=smoothstep(uFade.w,uFade.w*.45,length(d))*smoothstep(uFade.z-.6,uFade.z-2.2,vF.z)*.85; if(k>0.&&bayer(gl_FragCoord.xy)<k) discard; }
 #endif
 #ifdef DEPTHPASS
 gl_FragColor=packDepthToRGBA(gl_FragCoord.z);
 #else
 vec3 alb=vC;
 #ifdef PAINT
 { float k=vC2.a-.5, w=max(fwidth(vC2.a)*.75,.004); alb=mix(alb,vC2.rgb,smoothstep(-w,w,k)); }
 #endif
 alb*=uTint;
 #ifdef OUTLINE
 vec3 c=alb*alb*.32+alb*.07; 
  #ifdef SKIN
  c=mix(c,vec3(1.2),vA.y*.8);
  #endif
 #else
 vec3 N=normalize(vN);
 #ifdef TWOSIDE
 if(!gl_FrontFacing) N=-N;
 #endif
  #ifdef SKIN
  alb=mix(alb,vec3(.35,.72,1.)*(.55+.6*dot(alb,vec3(.4))),vA.z*.75);
  #endif
 vec3 c=shade(alb,N,vW,vM.z,vM.x,vM.w,uRimK);
  #ifdef SKIN
  c=mix(c,vec3(1.6,1.5,1.4),vA.y);
  #endif
 #endif
 gl_FragColor=vec4(fog(c,vW,vW),1.);
 #include <colorspace_fragment>
 #endif
}`;

let SHTX = 1 / 2048;
export function toon(o = {}) {
  const d = { SHTX: SHTX.toFixed(8) };
  for (const k of ['SKIN', 'OUTLINE', 'FADE', 'TREAD', 'TWOSIDE', 'DEPTHPASS', 'PAINT']) if (o[k]) d[k] = 1;
  const m = new THREE.ShaderMaterial({ vertexShader: VERT, fragmentShader: FRAG, defines: d, lights: !o.DEPTHPASS, glslVersion: null, side: o.side ?? (o.OUTLINE ? THREE.BackSide : o.TWOSIDE ? THREE.DoubleSide : THREE.FrontSide) });
  m.uniforms = { ...THREE.UniformsUtils.clone(THREE.UniformsLib.lights), ...U, uSway: { value: o.sway ?? .06 }, uRimK: { value: o.rim ?? .8 }, uTint: { value: COL(o.tint ?? 0xffffff) }, uBones: { value: o.bones || null } };
  return m;
}
// matériau libre partageant l'éclairage (terrain, eau…)
export function custom(vs, fs, uni = {}, opt = {}) {
  const m = new THREE.ShaderMaterial({ vertexShader: COMMON_V + `
#if defined(USE_SHADOWMAP) && NUM_DIR_LIGHT_SHADOWS > 0
uniform mat4 directionalShadowMatrix[NUM_DIR_LIGHT_SHADOWS]; varying vec4 vSh;
#endif
void setSh(vec3 w,vec3 n){
#if defined(USE_SHADOWMAP) && NUM_DIR_LIGHT_SHADOWS > 0
vSh=directionalShadowMatrix[0]*vec4(w+n*.05,1.);
#endif
}
` + vs, fragmentShader: LIGHT + 'uniform float uTime,uNight; uniform sampler2D uNoise;\n' + fs, defines: { SHTX: SHTX.toFixed(8) }, lights: true, ...opt });
  m.uniforms = { ...THREE.UniformsUtils.clone(THREE.UniformsLib.lights), ...U, ...uni };
  return m;
}

// ---------- modèles ----------
export const G = {}; // géométries par nom : {geo, bones, mn, mx}
export function loadModels() {
  const s = atob(MODEL_B64), n = s.length, buf = new Uint8Array(n); for (let i = 0; i < n; i++) buf[i] = s.charCodeAt(i);
  const ab = buf.buffer;
  for (const h of MODEL_HEAD) {
    const g = new THREE.BufferGeometry(), P = new Int16Array(ab, h.o[0], h.v * 3), F = new Float32Array(h.v * 3);
    for (let i = 0; i < h.v; i++) for (let k = 0; k < 3; k++) F[i * 3 + k] = P[i * 3 + k] / 32767 * h.e + h.c[k];
    g.setAttribute('position', new THREE.BufferAttribute(F, 3));
    const u8 = (o, norm, T = Uint8Array) => new THREE.BufferAttribute(new T(ab, o, h.v * 4), 4, norm);
    g.setAttribute('normal', u8(h.o[1], true, Int8Array)); g.setAttribute('aCol', u8(h.o[2], true)); g.setAttribute('aMat', u8(h.o[3], true));
    if (h.o[7] >= 0) g.setAttribute('aCol2', u8(h.o[7], true));
    if (h.o[4] >= 0) { g.setAttribute('aBi', u8(h.o[4], false)); g.setAttribute('aBw', u8(h.o[5], true)); }
    g.setIndex(new THREE.BufferAttribute(h.u32 ? new Uint32Array(ab, h.o[6], h.i + h.l) : new Uint16Array(ab, h.o[6], h.i + h.l), 1)); g.setDrawRange(0, h.i); g.userData = { i: h.i, l: h.l };
    g.boundingSphere = new THREE.Sphere(new THREE.Vector3(...h.c), h.e * 1.8);
    G[h.n] = { name: h.n, geo: g, bones: h.bones, mn: h.mn, mx: h.mx };
  }
}

// ---------- squelette léger ----------
const _m = new THREE.Matrix4(), _q = new THREE.Quaternion(), _e = new THREE.Euler(), _p = new THREE.Vector3(), _s = new THREE.Vector3();
export class Rig {
  constructor(model) {
    this.bones = model.bones; this.n = this.bones.length; this.idx = {}; this.b = {};
    this.bones.forEach((b, i) => { this.idx[b.n] = i; this.b[b.n] = { rx: 0, ry: 0, rz: 0, px: 0, py: 0, pz: 0, sx: 1, sy: 1, sz: 1 }; });
    this.list = this.bones.map(b => this.b[b.n]); this.w = this.bones.map(() => new THREE.Matrix4());
  }
  reset() { for (const b of this.list) { b.rx = b.ry = b.rz = b.px = b.py = b.pz = 0; b.sx = b.sy = b.sz = 1; } return this.b; }
  write(arr, row) {
    const W = this.n * 12, o = row * W;
    for (let i = 0; i < this.n; i++) {
      const B = this.bones[i], l = this.list[i], P = B.p >= 0 ? this.bones[B.p] : null;
      _p.set(B.x - (P ? P.x : 0) + l.px, B.y - (P ? P.y : 0) + l.py, B.z - (P ? P.z : 0) + l.pz); _q.setFromEuler(_e.set(l.rx, l.ry, l.rz, 'YXZ')); _s.set(l.sx, l.sy, l.sz);
      const w = this.w[i].compose(_p, _q, _s); if (P) w.premultiply(this.w[B.p]);
      const e = w.elements, k = o + i * 12;
      for (let r = 0; r < 3; r++) { arr[k + r * 4] = e[r]; arr[k + r * 4 + 1] = e[r + 4]; arr[k + r * 4 + 2] = e[r + 8]; arr[k + r * 4 + 3] = e[r + 12] - (e[r] * B.x + e[r + 4] * B.y + e[r + 8] * B.z); }
    }
  }
}
function boneTex(n, rows) { const t = new THREE.DataTexture(new Float32Array(n * 3 * rows * 4), n * 3, rows, THREE.RGBAFormat, THREE.FloatType); t.needsUpdate = true; return t; }

// passe d'ombre : on ne dessine que la version légère du modèle, rangée à la fin de l'index
function ombreLegere(im) { const g = im.geometry, u = g.userData; if (!u.l) return; im.onBeforeShadow = () => g.setDrawRange(u.i, u.l); im.onAfterShadow = () => g.setDrawRange(0, u.i); }
const hideM = new THREE.Matrix4().makeScale(0, 0, 0);
function skinMeshes(model, tex, max, o = {}) {
  const geo = model.geo.clone(); const an = new THREE.InstancedBufferAttribute(new Float32Array(max * 4), 4); an.setUsage(THREE.DynamicDrawUsage); geo.setAttribute('aAnim', an);
  const PAINT = geo.attributes.aCol2 ? 1 : 0; const im = new THREE.InstancedMesh(geo, toon({ SKIN: 1, PAINT, bones: tex, rim: o.rim ?? 1 }), max), ol = o.outline === false ? null : new THREE.InstancedMesh(geo, toon({ SKIN: 1, OUTLINE: 1, PAINT, bones: tex }), max);
  im.instanceMatrix.setUsage(THREE.DynamicDrawUsage); im.frustumCulled = false; im.castShadow = true; im.customDepthMaterial = toon({ SKIN: 1, DEPTHPASS: 1, bones: tex }); ombreLegere(im);
  const grp = new THREE.Group(); grp.add(im); if (ol) { ol.instanceMatrix = im.instanceMatrix; ol.frustumCulled = false; grp.add(ol); }
  return { grp, im, ol, an };
}
// Personnage unique, posé à chaque image
export class Actor {
  constructor(name, o = {}) {
    const m = G[name]; this.rig = new Rig(m); this.tex = boneTex(this.rig.n, 1); Object.assign(this, skinMeshes(m, this.tex, 1, o));
    this.obj = new THREE.Object3D(); this.flash = 0; this.frost = 0; this.alpha = 1; this.rig.write(this.tex.image.data, 0);
  }
  get b() { return this.rig.b; }
  sync() {
    this.rig.write(this.tex.image.data, 0); this.tex.needsUpdate = true; this.obj.updateMatrix(); this.im.setMatrixAt(0, this.obj.matrix); this.im.instanceMatrix.needsUpdate = true;
    this.an.setXYZW(0, 0, this.flash, this.frost, this.alpha); this.an.needsUpdate = true;
  }
  boneWorld(name, out = new THREE.Vector3(), dx = 0, dy = 0, dz = 0) { const i = this.rig.idx[name]; return out.set(dx, dy, dz).applyMatrix4(this.rig.w[i]).applyMatrix4(this.obj.matrix); }
  dispose() { this.grp.removeFromParent(); this.im.geometry.dispose(); this.im.material.dispose(); this.ol?.material.dispose(); this.tex.dispose(); }
}
// Horde : animations précalculées dans une texture, une seule passe pour tous
export class Horde {
  constructor(name, clips, max, o = {}) { // clips : {nom:{n, f(b,t)}}
    const m = G[name]; const rig = new Rig(m); this.clip = {}; let rows = 0; for (const k in clips) { this.clip[k] = { s: rows, n: clips[k].n }; rows += clips[k].n; }
    this.tex = boneTex(rig.n, rows); for (const k in clips) for (let i = 0; i < clips[k].n; i++) { clips[k].f(rig.reset(), i / clips[k].n); rig.write(this.tex.image.data, this.clip[k].s + i); }
    Object.assign(this, skinMeshes(m, this.tex, max, o)); this.max = max; this.i = 0; this.last = 0; this.o = new THREE.Object3D(); this.im.count = 0; if (this.ol) this.ol.count = 0;
  }
  begin() { this.i = 0; }
  add(x, y, z, ry, sx, sy, sz, clip, t, flash = 0, frost = 0, alpha = 1, rx = 0) {
    if (this.i >= this.max) return; const o = this.o, c = this.clip[clip]; o.position.set(x, y, z); o.rotation.set(rx, ry, 0, 'YXZ'); o.scale.set(sx, sy, sz); o.updateMatrix(); this.im.setMatrixAt(this.i, o.matrix);
    this.an.setXYZW(this.i, c.s + Math.min(c.n - 1, Math.floor((t - Math.floor(t)) * c.n)), flash, frost, alpha); this.i++;
  }
  end() { this.im.count = this.i; if (this.ol) this.ol.count = this.i; this.grp.visible = this.i > 0; if (this.i) { this.im.instanceMatrix.needsUpdate = true; this.an.needsUpdate = true; } }
}
// Objets simples répétés
export class Props {
  constructor(name, max, o = {}) {
    const g = G[name].geo, PAINT = g.attributes.aCol2 ? 1 : 0; this.im = new THREE.InstancedMesh(g, toon({ PAINT, FADE: o.fade, TREAD: o.tread, sway: o.sway, rim: o.rim, tint: o.tint }), max); this.im.frustumCulled = false; this.grp = new THREE.Group(); this.grp.add(this.im);
    if (o.shadow !== false) { this.im.castShadow = true; this.im.customDepthMaterial = toon({ DEPTHPASS: 1, sway: o.sway }); ombreLegere(this.im); }
    if (o.outline) { this.ol = new THREE.InstancedMesh(g, toon({ OUTLINE: 1, PAINT, FADE: o.fade, sway: o.sway, tint: o.tint }), max); this.ol.frustumCulled = false; this.ol.instanceMatrix = this.im.instanceMatrix; this.grp.add(this.ol); }
    this.max = max; this.i = 0; this.o = new THREE.Object3D(); if (o.dyn) this.im.instanceMatrix.setUsage(THREE.DynamicDrawUsage);
    if (o.color) this.im.instanceColor = new THREE.InstancedBufferAttribute(new Float32Array(max * 3).fill(1), 3);
    if (this.ol && this.im.instanceColor) this.ol.instanceColor = this.im.instanceColor;
  }
  begin() { this.i = 0; }
  add(x, y, z, ry = 0, s = 1, rx = 0, rz = 0, sy = s, col) {
    if (this.i >= this.max) return -1; const o = this.o; o.position.set(x, y, z); o.rotation.set(rx, ry, rz, 'YXZ'); o.scale.set(s, sy, s); o.updateMatrix(); this.im.setMatrixAt(this.i, o.matrix);
    if (col && this.im.instanceColor) this.im.instanceColor.setXYZ(this.i, col.r, col.g, col.b); return this.i++;
  }
  hide(i) { this.im.setMatrixAt(i, hideM); this.im.instanceMatrix.needsUpdate = true; }
  end() { this.im.count = this.i; if (this.ol) this.ol.count = this.i; this.grp.visible = this.i > 0; this.im.instanceMatrix.needsUpdate = true; if (this.im.instanceColor) this.im.instanceColor.needsUpdate = true; }
}

// N'envoie à la carte graphique que les exemplaires visibles (décor fixe). r = rayon d'un exemplaire à l'échelle 1
const _fr = new THREE.Frustum(), _pm = new THREE.Matrix4(), _sp = new THREE.Sphere();
export class Tri {
  constructor(im, r, n = im.count) { this.im = im; this.n = n; this.r = r; this.M = im.instanceMatrix.array.slice(0, n * 16); this.C = im.instanceColor ? im.instanceColor.array.slice(0, n * 3) : null; this.S = new Float32Array(n); for (let i = 0; i < n; i++) this.S[i] = Math.hypot(this.M[i * 16 + 4], this.M[i * 16 + 5], this.M[i * 16 + 6]) * r; im.instanceMatrix.setUsage(THREE.DynamicDrawUsage); im.instanceColor?.setUsage(THREE.DynamicDrawUsage); }
  maj(cam, m, fx, fz, curve) { // cam.updateMatrixWorld() déjà fait
    _fr.setFromProjectionMatrix(_pm.multiplyMatrices(cam.projectionMatrix, cam.matrixWorldInverse)); const M = this.M, D = this.im.instanceMatrix.array, C = this.C, E = C && this.im.instanceColor.array; let k = 0;
    for (let i = 0; i < this.n; i++) { const j = i * 16, x = M[j + 12], z = M[j + 14], s = this.S[i], dx = x - fx, dz = z - fz; _sp.center.set(x, M[j + 13] + s * .6 - curve * (dx * dx * .7 + dz * dz), z); _sp.radius = s + m; if (!_fr.intersectsSphere(_sp)) continue; const o = k * 16; for (let q = 0; q < 16; q++) D[o + q] = M[j + q]; if (C) { E[k * 3] = C[i * 3]; E[k * 3 + 1] = C[i * 3 + 1]; E[k * 3 + 2] = C[i * 3 + 2]; } k++; }
    this.im.count = k; const a = this.im.instanceMatrix; a.clearUpdateRanges(); a.addUpdateRange(0, k * 16); a.needsUpdate = true; if (C) { const c = this.im.instanceColor; c.clearUpdateRanges(); c.addUpdateRange(0, k * 3); c.needsUpdate = true; } return k;
  }
}

// bruit tuilable
export function makeNoise(n = 128) {
  const d = new Uint8Array(n * n * 4), per = (oct) => { const c = oct, g = new Float32Array(c * c); for (let i = 0; i < g.length; i++) g[i] = Math.random(); return (x, y) => { x *= c / n; y *= c / n; const X = Math.floor(x), Y = Math.floor(y); let u = x - X, v = y - Y; u = u * u * (3 - 2 * u); v = v * v * (3 - 2 * v); const q = (a, b) => g[((a % c) + c) % c + (((b % c) + c) % c) * c]; return (q(X, Y) * (1 - u) + q(X + 1, Y) * u) * (1 - v) + (q(X, Y + 1) * (1 - u) + q(X + 1, Y + 1) * u) * v; }; };
  const ch = [[4, 8, 16, 32], [8, 16, 32], [16, 32, 64], [4, 8]].map(o => o.map(per));
  for (let y = 0; y < n; y++) for (let x = 0; x < n; x++) for (let k = 0; k < 4; k++) { let s = 0, a = 1, t = 0; for (const f of ch[k]) { s += a * f(x, y); t += a; a *= .5; } d[(y * n + x) * 4 + k] = 255 * Math.min(1, Math.max(0, (s / t - .5) * 1.5 + .5)); }
  const t = new THREE.DataTexture(d, n, n, THREE.RGBAFormat); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.magFilter = THREE.LinearFilter; t.minFilter = THREE.LinearMipmapLinearFilter; t.generateMipmaps = true; t.needsUpdate = true; return t;
}

// ---------- rendu final ----------
const FSV = 'varying vec2 u; void main(){ u=position.xy*.5+.5; gl_Position=vec4(position.xy,0.,1.); }';
export class Gfx {
  constructor(canvas) {
    this.r = new THREE.WebGLRenderer({ canvas, antialias: true, powerPreference: 'high-performance', alpha: false, stencil: false });
    this.r.shadowMap.enabled = true; this.r.shadowMap.type = THREE.BasicShadowMap; this.r.toneMapping = THREE.NoToneMapping; this.r.setClearColor(0x88bbee, 1);
    this.scene = new THREE.Scene(); this.cam = new THREE.PerspectiveCamera(50, 1, .5, 420); this.scene.add(this.cam);
    const s = this.sun = new THREE.DirectionalLight(0xffffff, 1); s.castShadow = true; s.shadow.mapSize.set(2048, 2048); s.shadow.camera.near = 1; s.shadow.camera.far = 90; s.shadow.bias = 0; this.shR = 19; this.scene.add(s, s.target);
    U.uNoise.value = makeNoise();
    const tri = new THREE.BufferGeometry(); tri.setAttribute('position', new THREE.BufferAttribute(new Float32Array([-1, -1, 0, 3, -1, 0, -1, 3, 0]), 3)); this.q = new THREE.Mesh(tri); this.q.frustumCulled = false; this.qs = new THREE.Scene(); this.qs.add(this.q); this.qc = new THREE.Camera();
    const M = (fs, u) => new THREE.ShaderMaterial({ vertexShader: FSV, fragmentShader: 'varying vec2 u;\n' + fs, uniforms: u, depthTest: false, depthWrite: false });
    this.mB = M(`uniform sampler2D t; uniform vec2 px; void main(){ vec3 c=vec3(0.); for(int i=0;i<4;i++){ vec2 o=vec2(i<2?-1.:1.,(i==0||i==2)?-1.:1.); vec3 s=min(texture2D(t,u+o*px).rgb,vec3(4.)); float m=max(s.r,max(s.g,s.b)); c+=s*smoothstep(1.02,1.7,m);} gl_FragColor=vec4(c*.25,1.); }`, { t: { value: null }, px: { value: new THREE.Vector2() } });
    this.mD = M(`uniform sampler2D t; uniform vec2 px; void main(){ vec3 c=texture2D(t,u).rgb*.227; c+=(texture2D(t,u+px*1.385).rgb+texture2D(t,u-px*1.385).rgb)*.316; c+=(texture2D(t,u+px*3.23).rgb+texture2D(t,u-px*3.23).rgb)*.0703; gl_FragColor=vec4(c,1.); }`, { t: { value: null }, px: { value: new THREE.Vector2() } });
    this.fx = { uBloom: { value: .75 }, uVig: { value: .32 }, uVigC: { value: new THREE.Color(0x201040) }, uSat: { value: 1.08 }, uZoom: { value: 0 }, uFlash: { value: new THREE.Vector4(1, 1, 1, 0) }, uWarp: { value: new THREE.Vector4(0, 0, 0, 0) } };
    this.mF = M(`uniform sampler2D t,b1,b2; uniform float uBloom,uVig,uSat,uZoom,asp; uniform vec3 uVigC; uniform vec4 uFlash,uWarp;
      void main(){ vec2 q=u; vec2 d=(u-uWarp.xy)*vec2(asp,1.); float L=length(d); if(uWarp.w>0.){ float k=exp(-pow((L-uWarp.z)*14.,2.))*uWarp.w; q-=normalize(d+1e-4)*k*.03/vec2(asp,1.); }
      vec3 c=texture2D(t,q).rgb; if(uZoom>0.){ vec2 v=(q-.5)*uZoom*.05*smoothstep(.12,.5,length(q-.5)); c=c*.4+.2*(texture2D(t,q-v).rgb+texture2D(t,q-v*2.).rgb+texture2D(t,q-v*3.).rgb); }
      c+=(texture2D(b1,q).rgb*.7+texture2D(b2,q).rgb*.9)*uBloom; float g=dot(c,vec3(.3,.58,.12)); c=max(vec3(0.),mix(vec3(g),c,uSat));
      c=c/(1.+max(0.,max(c.r,max(c.g,c.b))-1.)*.55); vec2 e=u-.5; float v=smoothstep(.32,.95,length(e*vec2(.95,1.05))*1.25); c=mix(c,c*uVigC*2.2,v*uVig); c=mix(c,uFlash.rgb,uFlash.a); gl_FragColor=vec4(c,1.);
      #include <colorspace_fragment>
      }`, { t: { value: null }, b1: { value: null }, b2: { value: null }, asp: { value: 1 }, ...this.fx });
    this.q0 = 2; this.setQuality(2);
  }
  setQuality(q) { this.quality = q; const sz = q >= 2 ? 2048 : q === 1 ? 1536 : 1024; const s = this.sun.shadow; if (s.mapSize.x !== sz && !this._lockSh) { s.mapSize.set(sz, sz); s.map?.dispose(); s.map = null; } this.resize(); }
  resize() {
    const w = innerWidth, h = innerHeight, q = this.quality, dpr = Math.min(devicePixelRatio || 1, this.forceDpr || [1.25, 1.6, 2, 2.5][q]);
    this.w = w; this.h = h; this.r.setPixelRatio(dpr); this.r.setSize(w, h, false); this.cam.aspect = w / h; U.uAsp.value = w / h; U.uOut.value = Math.max(.0016, .95 / Math.max(420, Math.min(w, h) * 1.15));
    for (const t of [this.t0, this.b1a, this.b1b, this.b2a, this.b2b]) t?.dispose(); this.t0 = null;
    if (q >= 1) {
      const W = Math.round(w * dpr), H = Math.round(h * dpr), o = { type: THREE.HalfFloatType, depthBuffer: false, magFilter: THREE.LinearFilter, minFilter: THREE.LinearFilter };
      this.t0 = new THREE.WebGLRenderTarget(W, H, { ...o, depthBuffer: true, samples: q >= 2 ? 4 : 2 });
      const a = [W >> 2, H >> 2], b = [W >> 3, H >> 3]; this.b1a = new THREE.WebGLRenderTarget(...a, o); this.b1b = new THREE.WebGLRenderTarget(...a, o); this.b2a = new THREE.WebGLRenderTarget(...b, o); this.b2b = new THREE.WebGLRenderTarget(...b, o);
    }
    this.cam.updateProjectionMatrix();
  }
  pass(m, t) { this.q.material = m; this.r.setRenderTarget(t); this.r.render(this.qs, this.qc); }
  render() {
    const r = this.r, f = U.uFocus.value, L = U.uSun.value, s = this.sun, c = s.shadow.camera, R = this.shR;
    if (c.right !== R) { c.left = c.bottom = -R; c.right = c.top = R; c.updateProjectionMatrix(); }
    const tx = R * 2 / s.shadow.mapSize.x; // stabilise les ombres
    _p.set(0, 1, 0); const X = this._x ||= new THREE.Vector3(), Yv = this._y ||= new THREE.Vector3(); X.crossVectors(_p, L).normalize(); Yv.crossVectors(L, X); const fz = (this.shOff ?? -5);
    const px = f.x, pz = f.z + fz, a = Math.round((X.x * px + X.z * pz) / tx) * tx, b = Math.round((Yv.x * px + Yv.z * pz) / tx) * tx, dd = L.x * px + L.z * pz;
    s.target.position.set(X.x * a + Yv.x * b + L.x * dd, X.y * a + Yv.y * b + L.y * dd, X.z * a + Yv.z * b + L.z * dd); s.position.copy(s.target.position).addScaledVector(L, 40); s.target.updateMatrixWorld();
    if (!this.t0) { r.setRenderTarget(null); r.render(this.scene, this.cam); return; }
    r.setRenderTarget(this.t0); r.render(this.scene, this.cam);
    const W = this.t0.width, H = this.t0.height, B = this.mB.uniforms, D = this.mD.uniforms;
    B.t.value = this.t0.texture; B.px.value.set(1 / W, 1 / H); this.pass(this.mB, this.b1a);
    D.t.value = this.b1a.texture; D.px.value.set(4 / W, 0); this.pass(this.mD, this.b1b); D.t.value = this.b1b.texture; D.px.value.set(0, 4 / H); this.pass(this.mD, this.b1a);
    D.t.value = this.b1a.texture; D.px.value.set(8 / W, 0); this.pass(this.mD, this.b2a); D.t.value = this.b2a.texture; D.px.value.set(0, 8 / H); this.pass(this.mD, this.b2b); D.t.value = this.b2b.texture; D.px.value.set(14 / W, 0); this.pass(this.mD, this.b2a); D.t.value = this.b2a.texture; D.px.value.set(0, 14 / H); this.pass(this.mD, this.b2b);
    const F = this.mF.uniforms; F.t.value = this.t0.texture; F.b1.value = this.b1a.texture; F.b2.value = this.b2b.texture; F.asp.value = this.w / this.h; this.pass(this.mF, null);
  }
}
export { THREE };
