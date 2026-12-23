// Matériau « dessin animé » des décors : couleurs de sommets, deux tons, ombre portée, brume, liseré.
import * as THREE from 'three';
import { G, SHADOW_GLSL, FOG_GLSL, shadowDefines } from './core.js';

export const LIT_GLSL = /* glsl */`
uniform vec3 uSun,uSunCol,uShade,uRim,uAmbH,uAmbB;
vec3 toon(vec3 alb, vec3 N, vec3 V, float ao, float sh, float soft, float rimK){
  float ndl=dot(N,uSun); float h=ndl*.5+.5; h*=mix(.72,1.,ao);
  float lit=smoothstep(.52-soft,.52+soft,h)*sh;
  float deep=smoothstep(.36,.10,h*mix(.45,1.,ao))*.55 + (1.-smoothstep(.12,.42,ao))*.35;
  float g=dot(alb,vec3(.3,.59,.11)); vec3 sAlb=mix(vec3(g),alb,1.18);
  vec3 shade=sAlb*uShade*mix(uAmbB,uAmbH,clamp(N.y*.5+.5,0.,1.)); shade=mix(shade,shade*uShade*1.05,clamp(deep,0.,1.));
  vec3 c=mix(shade,alb*uSunCol*(.95+.11*smoothstep(.5,.98,h)),lit);
  float fr=1.-clamp(dot(N,V),0.,1.); float rim=smoothstep(.62,.86,fr)*smoothstep(-.35,.45,ndl)*rimK; c+=uRim*alb*rim*.55+uRim*rim*.10;
  return c;
}`;
const VS = /* glsl */`
#include <common>
#include <skinning_pars_vertex>
attribute vec3 aCol; attribute float aAo;
varying vec3 vCol,vN,vW; varying float vAo; 
#ifdef SWAY
uniform float uTime; attribute float aSway;
#endif
#ifdef USE_MAP2
varying vec2 vUv2;
#endif
varying vec3 vLoc,vLN;
void main(){
  vec3 transformed=position; vec3 objectNormal=normal; vCol=aCol; vAo=aAo;
  #ifdef USE_INSTANCING_COLOR
   vCol*=instanceColor;
  #endif
  #ifdef USE_MAP2
   vUv2=uv;
  #endif
  vec4 w=vec4(transformed,1.);
  #ifdef USE_INSTANCING
   w=instanceMatrix*w; objectNormal=mat3(instanceMatrix)*objectNormal;
  #endif
  w=modelMatrix*w;
  #ifdef SWAY
   float ph=w.x*.35+w.z*.27; w.xz+=vec2(sin(uTime*1.7+ph),cos(uTime*1.3+ph*1.3))*aSway*.12; w.xz+=vec2(sin(uTime*5.+ph*4.))*aSway*.02;
  #endif
  vW=w.xyz; vN=normalize(mat3(modelMatrix)*objectNormal);
  vLoc=position; vLN=normal;
  #ifdef USE_INSTANCING
   vLoc+=instanceMatrix[3].xyz;
  #endif
  gl_Position=projectionMatrix*viewMatrix*w;
}`;
const FS = /* glsl */`
varying vec3 vCol,vN,vW; varying float vAo; uniform vec3 uTint;
varying vec3 vLoc,vLN; uniform float uSoft,uRimK,uGlow,uPeint,uNuit; uniform float uTime;
#ifdef USE_MAP2
uniform sampler2D map2; varying vec2 vUv2;
#endif
${SHADOW_GLSL}${FOG_GLSL}${LIT_GLSL}
#ifdef EXTRA
EXTRA_GLSL
#endif
void main(){
  vec3 N=normalize(vN); if(!gl_FrontFacing) N=-N; vec3 V=normalize(cameraPosition-vW); vec3 a=vCol*uTint; float glow=uGlow;
  #ifdef USE_MAP2
   vec4 tx=texture2D(map2,vUv2); if(tx.a<.5) discard; a*=tx.rgb;
  #endif
  #ifdef EXTRA
   extra(a,N,glow);
  #else
   { vec3 n=abs(vLN); vec2 q=n.y>.62?vLoc.xz:vec2(vLoc.x*n.z+vLoc.z*n.x+vLoc.x*.3,vLoc.y); float g=nuN(q*vec2(1.3,2.1)+3.)*.55+nuN(q*vec2(4.2,8.5))*.45; g=smoothstep(.2,.8,g); if(uNuit>.01){ vec3 k=abs(vCol-vec3(.247,.373,.525)); float w=step(k.r+k.g+k.b,.03)*step(.40,nuN(vec2(vLoc.x+vLoc.z*1.3,vLoc.y*1.1)*.31+8.)); k=abs(vCol-vec3(1.,.941,.722)); w=max(w,step(k.r+k.g+k.b,.03)*1.3); a=mix(a,vec3(1.,.80,.44)*(w>1.?1.25:.92+.16*g),min(1.,w)*uNuit); glow=max(glow,min(1.,w)*uNuit*.92); } a*=mix(vec3(1.),mix(vec3(.90,.90,.945),vec3(1.055,1.05,1.02),g),uPeint*(1.-glow)); } // touches de gouache
  #endif
  float sh=shadowAt(vW,dot(N,uSun)); vec3 c=toon(a,N,V,vAo,sh,uSoft,uRimK); c=mix(c,a*1.6,glow);
  c=applyFog(c,vW,cameraPosition,uSun); c=mix(c,c*uDimCol*2.,uDim); gl_FragColor=vec4(c,1.);
}`;
export function toonMat(o = {}) {
  const defines = { ...shadowDefines }; if (o.sway) defines.SWAY = 1; if (o.map) defines.USE_MAP2 = 1; if (o.extra) defines.EXTRA = 1;
  const m = new THREE.ShaderMaterial({
    defines, vertexShader: o.vs ? VS.replace('void main(){', `uniform float uTime; ${o.vs}\nvoid main(){`).replace('transformed=position', 'transformed=def(position)') : VS, fragmentShader: FS.replace('EXTRA_GLSL', o.extra || ''), side: o.side ?? THREE.FrontSide,
    uniforms: { ...G, uTint: { value: new THREE.Color(o.tint ?? 0xffffff) }, uSoft: { value: o.soft ?? .035 }, uRimK: { value: o.rim ?? .6 }, uGlow: { value: o.glow ?? 0 }, uPeint: { value: o.peint ?? (o.map ? .5 : 1) }, map2: { value: o.map ?? null }, ...(o.uniforms || {}) },
  });
  if (o.map) { m.defines.USE_UV = 1; }
  return m;
}
// Contour par coque inversée, d'épaisseur constante à l'écran
export function outlineMat(o = {}) {
  const M = new THREE.ShaderMaterial({
    side: THREE.BackSide, defines: o.sway ? { SWAY: 1 } : {}, uniforms: { ...G, uW: { value: o.w ?? 2.2 }, uInkC: { value: new THREE.Color(o.color ?? 0x141a33) }, ...(o.uniforms || {}) },
    vertexShader: `#include <common>
    attribute vec3 aCol,aOut; uniform float uW,uTime; uniform vec2 uRes; varying vec3 vCol; varying vec3 vW; varying float vLoin;
    #ifdef SWAY
    attribute float aSway;
    #endif
    void main(){ vec4 w=vec4(position,1.); vec3 n=aOut; 
     #ifdef USE_INSTANCING
      w=instanceMatrix*w; n=mat3(instanceMatrix)*n;
     #endif
     w=modelMatrix*w;
     #ifdef SWAY
      float ph=w.x*.35+w.z*.27; w.xz+=vec2(sin(uTime*1.7+ph),cos(uTime*1.3+ph*1.3))*aSway*.12; w.xz+=vec2(sin(uTime*5.+ph*4.))*aSway*.02;
     #endif
     vW=w.xyz; vec4 p=projectionMatrix*viewMatrix*w; vec4 q=projectionMatrix*viewMatrix*vec4(w.xyz+normalize(mat3(modelMatrix)*n)*.01,1.);
     vec2 d=(q.xy/q.w-p.xy/p.w)*uRes; float l=length(d); float k=uW*uRes.y/800.*clamp(14./p.w,.12,1.); if(l>1e-5) p.xy+=d/l*k*2./uRes*p.w; p.z+=.0004*p.w; vCol=aCol; vLoin=smoothstep(26.,95.,p.w); gl_Position=p; }`,
    fragmentShader: `varying vec3 vCol; varying vec3 vW; varying float vLoin; uniform vec3 uInkC,uSun; ${FOG_GLSL} void main(){ vec3 c=mix(mix(uInkC,vCol*.32,.45),vCol*.74,vLoin*.88); c=applyFog(c,vW,cameraPosition,uSun); c=mix(c,c*uDimCol*2.,uDim); gl_FragColor=vec4(c,1.); }`,
  }); if (o.vs) M.vertexShader = M.vertexShader.replace('void main(){', o.vs + ' void main(){').replace('vec4(position,1.)', 'vec4(def(position),1.)'); return M; // vs : déformation « vec3 def(vec3 p) »
}
