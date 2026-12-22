// Un joueur complet : géométrie fusionnée (corps + cheveux + accessoires), matériau, squelette, animation.
import * as THREE from 'three';
import { G, SHADOW_GLSL, FOG_GLSL, shadowDefines, LAYER_CAST } from '../gfx/core.js';
import { LIT_GLSL } from '../gfx/toon.js';
import { buildHair, SCALP } from './hair.js';
import { drawFace, FACE } from './face.js';
import { kitTexture } from './kit.js';
import { Clips, Pose, sample, blend, mulBone, hands, keyAt, solve, setRest, UPPER, Ease } from './anim.js';

let META, BUF; export function loadBody(meta, buf) { META = meta; BUF = buf; setRest(meta.bones); }
const PART = { head: 0, jersey: 1, collar: 2, collarR: 2, shorts: 3, arms: 4, legs: 5, socks: 6, shoes: 7, hair: 8, accA: 9, accB: 10, accC: 11, coat: 12, neck: 13, sleeves: 14 };
const geoCache = new Map(), maskCache = new Map(); let maskCv;
function charGeometry(def, lod, sl, rond) {
  const parts = ['head', 'neck', ...(def.coat ? ['coat'] : ['jersey', rond ? 'collarR' : 'collar', ...(sl ? ['sleeves'] : [])]), 'shorts', 'arms', 'legs', 'socks', 'shoes'];
  const hk = [def.hair, (def.acc || []).join('+'), def.seed ? def.seed % 7 : 0].join('|'), key = [hk, def.coat ? 1 : 0, lod, sl ? 1 : 0, rond ? 1 : 0].join('|'); if (geoCache.has(key)) return geoCache.get(key);
  const H = buildHair(def.hair, def.acc, 7 + (def.seed || 0) % 7, lod), nh = H.p.length / 3; let nv = nh, ni = H.i.length;
  const L = parts.map(p => ({ p, m: META.parts[p], l: META.parts[p].lod[lod] })); for (const { l } of L) { nv += l[1]; ni += l[3]; }
  const pos = new Float32Array(nv * 3), nor = new Float32Array(nv * 3), inf = new Float32Array(nv * 4), hr = new Int8Array(nv * 4), si = new Uint8Array(nv * 4), sw = new Uint8Array(nv * 4), idx = nv > 65535 ? new Uint32Array(ni) : new Uint16Array(ni); let v = 0, k = 0;
  for (const { p, m, l } of L) { const [o, n, io, ic] = l, P = new Int16Array(BUF, o, n * 3), N = new Int8Array(BUF, o + n * 6, n * 3), A = new Uint8Array(BUF, o + n * 9, n), J = new Uint8Array(BUF, o + n * 10, n * 4), W = new Uint8Array(BUF, o + n * 14, n * 4), I = new Uint16Array(BUF, io, ic); for (let i = 0; i < n * 3; i++) { pos[v * 3 + i] = P[i] / 16000; nor[v * 3 + i] = N[i] / 127; } for (let i = 0; i < n; i++) { inf[(v + i) * 4] = PART[p]; inf[(v + i) * 4 + 1] = A[i] < 16 && !['head', 'neck', 'arms', 'legs'].includes(p) ? -m.fat : m.fat; inf[(v + i) * 4 + 2] = A[i] / 255; } si.set(J, v * 4); sw.set(W, v * 4); for (let i = 0; i < ic; i++) idx[k + i] = I[i] + v; v += n; k += ic; }
  pos.set(H.p, v * 3); nor.set(H.n, v * 3); for (let i = 0; i < nh; i++) { const q = (v + i) * 4; inf[q] = H.part[i]; inf[q + 1] = -H.t[i]; inf[q + 2] = H.inn[i] ? .1 : 1; inf[q + 3] = H.b[i]; hr[q] = Math.round(H.e[i] * 127); hr[q + 1] = Math.round(H.t[i] * 127); hr[q + 2] = Math.round(Math.abs(H.rn[i]) * 127); hr[q + 3] = H.inn[i] ? 127 : 0; si[q] = H.bones[i]; sw[q] = 255; } for (let i = 0; i < H.i.length; i++) idx[k + i] = H.i[i] + v;
  const g = new THREE.BufferGeometry(), at = (n, a, s, z) => g.setAttribute(n, new THREE.BufferAttribute(a, s, z)); at('position', pos, 3); at('normal', nor, 3); at('aInf', inf, 4); at('aHair', hr, 4, true); at('skinIndex', si, 4); at('skinWeight', sw, 4, true); g.setIndex(new THREE.BufferAttribute(idx, 1)); g.boundingSphere = new THREE.Sphere(new THREE.Vector3(0, .9, 0), 3);
  // ombre de la frange sur le visage : la silhouette des mèches, décalée vers le bas
  let mk = maskCache.get(hk); if (!mk) { const c = document.createElement('canvas'), S = c.width = c.height = 256, x = c.getContext('2d'); x.fillStyle = '#000'; x.fillRect(0, 0, S, S); x.fillStyle = '#fff'; x.beginPath(); for (let i = 0; i < H.i.length; i += 3) { const t = [H.i[i], H.i[i + 1], H.i[i + 2]]; if (H.part[t[0]] > 10 || H.p[t[0] * 3 + 2] < .02 || H.p[t[1] * 3 + 2] < .02) continue; const q = t.map(j => [(H.p[j * 3] + .005) / FACE.w * S + S / 2, S - (H.p[j * 3 + 1] - .0165 - FACE.y0) / FACE.w * S]); if ((q[1][0] - q[0][0]) * (q[2][1] - q[0][1]) - (q[1][1] - q[0][1]) * (q[2][0] - q[0][0]) > 0) q.reverse(); x.moveTo(...q[0]); x.lineTo(...q[1]); x.lineTo(...q[2]); x.closePath(); } x.fill(); mk = new THREE.CanvasTexture(c); mk.generateMipmaps = true; mk.minFilter = THREE.LinearMipmapLinearFilter; maskCache.set(hk, mk); }
  g.userData.mask = mk; geoCache.set(key, g); return g;
}
const VCOMMON = /* glsl */`
#include <common>
#include <skinning_pars_vertex>
attribute vec4 aInf,aHair; uniform float uFat,uGlove,uTrou; uniform vec3 uWind;
float armT(vec3 p){ return (abs(p.x)-.116)*.7431-(p.y-1.212)*.6691; }
bool isHair(float pt){ return pt>7.5&&pt<11.5; }
// pantalon : le bas du short et la jambe se rejoignent en un tube droit qui casse sur la chaussure
void bodyDeform(inout vec3 p, inout vec3 n){ float pt=aInf.x; if(uTrou>.5&&pt>2.5&&pt<6.5&&p.y<(pt<3.5?.66:.60)){ vec2 a=vec2(sign(p.x)*.082,-.002), d=p.xz-a; float l=length(d), y=p.y, an=atan(d.y,d.x*sign(p.x)); float pli=(sin(y*74.+an*2.)*.5+.5)*.0034*smoothstep(.36,.10,y)+(sin(y*52.-an*3.)*.5+.5)*.0026*smoothstep(.12,.0,abs(y-.43)); float r=mix(.0565,.0735,smoothstep(.05,.47,y))+pli; float k=pt<3.5?smoothstep(.66,.52,y):smoothstep(.60,.54,y); r=pt<3.5?min(l,r-.0015):r; if(l>1e-4){ vec2 q=d/l; p.xz=mix(p.xz,a+q*r,k); if(pt>3.5) n=normalize(mix(n,vec3(q.x,.04+cos(y*74.+an*2.)*.16*smoothstep(.36,.10,y),q.y),k)); } } if(!isHair(pt)){ p+=n*aInf.y*uFat; if(pt>3.5&&pt<4.5&&uGlove>.5) p+=n*.0075*smoothstep(.385,.41,armT(p)); } else p+=uWind*aInf.w; }
`;
const VS = VCOMMON + /* glsl */`
varying vec3 vR,vRN,vN,vW; varying vec4 vI,vH;
void main(){
  vec3 transformed=position; vec3 objectNormal=normal; bodyDeform(transformed,objectNormal); vR=position; vRN=normal; vI=aInf; vH=aHair;
  if(isHair(aInf.x)&&aInf.x<10.5){ vec3 s=normalize((position-vec3(0.,1.47,-.03))*vec3(1.,.9,1.)); objectNormal=normalize(mix(normal,s,aInf.x<8.5?.62:.25)); }
  if(aInf.x<.5) objectNormal=normalize(objectNormal*vec3(1.,.55,1.)+vec3(0.,.05,.22*step(0.,position.z)));
  #include <skinbase_vertex>
  #include <skinnormal_vertex>
  #include <skinning_vertex>
  vec4 w=modelMatrix*vec4(transformed,1.); vW=w.xyz; vN=normalize(mat3(modelMatrix)*objectNormal); gl_Position=projectionMatrix*viewMatrix*w;
}`;
const PALF = /* glsl */`
uniform vec3 uPal[15]; uniform sampler2D uKit; uniform float uLong,uGlove,uTrou,uBand,uTipAt; uniform vec3 uTip; uniform vec4 uScalp;
float armT2(vec3 p){ return (abs(p.x)-.116)*.7431-(p.y-1.212)*.6691; }
vec3 kitAt(vec3 r){ bool back=r.z<-.004; vec2 uv=vec2(clamp(r.x/.96+.5,.005,.995),(r.y-.74)/.66); if(back) uv.x=1.-uv.x; uv.x=uv.x*.5+(back?.5:0.); return texture2D(uKit,uv).rgb; }
vec3 baseColor(vec3 r, vec3 rn, vec4 inf){
  float p=inf.x; vec3 c;
  if(p<.5){ c=uPal[0]; if(uScalp.w>.01){ vec3 q=(r-vec3(0.,1.490,-.017))/vec3(.1105,.1335,.1165); float el=degrees(atan(q.y,length(q.xz))), az=abs(degrees(atan(q.x,q.z))); float ln=az<50.?uScalp.x-(uScalp.x-uScalp.y-12.)*pow(az/50.,2.4):az<100.?uScalp.y+12.-12.*(az-50.)/50.:uScalp.y+(uScalp.z-uScalp.y)*min(1.,(az-100.)/40.); if(el>ln&&!(abs(r.x)>.1025&&r.y<1.462&&r.z<.0)) c=mix(c,uPal[8]*(uScalp.w>.9?.86:.9),uScalp.w); } }
  else if(p>12.5&&p<13.5) c=uPal[0];
  else if(p<1.5){ c=kitAt(r); float t=armT2(r); if(abs(r.x)>.12&&r.y<1.24&&r.y>1.03){ if(t>.139) c=uPal[2]; else if(t>.1355) c=uPal[2]*.45+uPal[1]*.2; if(uBand>.5&&r.x>0.&&t>.070&&t<.122) c=t>.075&&t<.117?uPal[13]:uPal[13]*.55; } if(r.y<.7995&&t<.3) c=mix(c,uPal[2],.0); }
  else if(p<2.5) c=uPal[2];
  else if(p<3.5){ c=uPal[3]; if(uTrou<.5){ float sx=abs(r.x)-.115; if(sx>0.&&abs(r.z-.002)<.013) c=uPal[2]; } if(r.y<.512&&uTrou<.5) c=mix(c,uPal[2],.0); }
  else if(p<4.5){ c=uPal[0]; float t=armT2(r); if(uGlove>.5&&t>.398){ c=uPal[10]; if(t<.418) c=uPal[2]; else if(rn.y>.35&&t<.478&&t>.440) c=uPal[2]; } }
  else if(p<5.5) c=uTrou>.5?uPal[3]:uPal[0];
  else if(p<6.5){ c=uPal[4]; if(uTrou>.5) c=uPal[3]*(1.-.22*step(.074,r.y)*step(r.y,.080)); else { float y=r.y; c=mix(c,uPal[5],step(.350,y)*step(y,.366)+step(.330,y)*step(y,.340)); } }
  else if(p<7.5){ c=uPal[6]; if(r.y<.0215) c=uPal[7]; else { float s=step(abs(r.y-.052-(r.z-.05)*.25),.008)*step(-.02,r.z)*step(r.z,.075)*step(.03,abs(abs(r.x)-.087)); c=mix(c,uPal[7],s); c=mix(c,uPal[7],step(.108,r.y)); if(r.z>.02&&r.z<.095&&r.y>.075) c=mix(c,vec3(.96),step(.5,fract(r.z*62.))*step(abs(abs(r.x)-.092),.014)); } }
  else if(p<8.5) c=mix(uPal[8],uTip,smoothstep(uTipAt-.02,uTipAt+.02,-inf.y)); else if(p<9.5) c=uPal[9]; else if(p<10.5) c=uPal[11]; else if(p<11.5) c=vec3(.10,.11,.17); else if(p<12.5) c=uPal[12];
  else { c=kitAt(vec3(sign(r.x)*.20,1.13,r.z)); float t=armT2(r); if(t>.376) c=uPal[2]; else if(t>.371) c*=.5; }
  return c; }`;
const FS = /* glsl */`
varying vec3 vR,vRN,vN,vW; varying vec4 vI,vH; uniform sampler2D uFace,uMask; uniform float uHit,uEye,uGlowK; uniform vec4 uKey; uniform vec3 uGlowC,uHairHi;
${SHADOW_GLSL}${FOG_GLSL}${LIT_GLSL}${PALF}
float softShadow(vec3 w,float ndl){ float nu=nuage(w); if(uShadowOn<.5) return nu; vec4 s=uShadowMat*vec4(w,1.); vec3 c=s.xyz/s.w*.5+.5; if(c.x<.005||c.y<.005||c.x>.995||c.y>.995||c.z>1.) return nu; float z=c.z-(.0017+.003*(1.-clamp(ndl,0.,1.))), t=1.6/float(SHADOW_RES), r=0.; for(int i=0;i<9;i++){ float f=float(i), a=f*2.39996, q=sqrt((f+.5)/9.)*1.9; r+=texture(uShadowMap,vec3(c.xy+vec2(cos(a),sin(a))*q*t*.8,z)); } return smoothstep(.36,.64,r/9.)*nu; }
void main(){
  vec3 V=normalize(cameraPosition-vW), N=normalize(vN); if(!gl_FrontFacing) N=-N; if(vI.x>3.5&&vI.x<4.5&&armT2(vR)<(uLong>.5?.383:.125)) discard; if(vI.x>4.5&&vI.x<5.5&&(uTrou<.5&&vR.y>.535||vR.y<.378)) discard; if(vI.x>12.5&&vI.x<13.5&&(vR.y<1.222||vR.y<1.262&&vR.z<.0)) discard; if(uTrou>.5&&(vI.x>2.5&&vI.x<3.5&&vR.y<.548||vI.x>5.5&&vI.x<6.5&&vR.y>.381)) discard; vec3 a=baseColor(vR,vRN,vI); float p=vI.x, ao=vI.z; if(uTrou>.5&&p>2.5&&p<6.5) ao=max(ao,.72*smoothstep(-.1,.5,vR.y)+.2); if(!gl_FrontFacing){ if(p<.5||p>3.5) discard; a*=.50; ao*=.3; } bool hair=p>7.5&&p<8.5||(p>9.5&&p<10.5), skin=p<.5||(p>3.5&&p<4.5&&!(uGlove>.5&&armT2(vR)>.398))||(p>4.5&&p<5.5&&uTrou<.5)||(p>12.5&&p<13.5);
  float ndl=dot(N,uSun), h=ndl*.5+.5; vec4 ft=vec4(0.); float fa=0., mk=0.;
  if(p<.5){ vec2 u=vec2(vR.x/${FACE.w.toFixed(3)}+.5,(vR.y-${FACE.y0.toFixed(4)})/${FACE.w.toFixed(3)}); if(vR.z>0.&&u.x>0.&&u.x<1.&&u.y>0.&&u.y<1.){ ft=texture2D(uFace,u); fa=ft.a*smoothstep(.02,.16,vRN.z); ft.rgb/=max(ft.a,.004); float m=texture2D(uMask,u).r; float fw=max(fwidth(m),.02); mk=smoothstep(.5-fw,.5+fw,m)*smoothstep(.0,.2,vRN.z); } }
  // tons : chaque matière a sa propre ombre (peau rosée, tissus lavande, cheveux profonds)
  vec3 env=uShade/dot(uShade,vec3(.333)); vec3 tint=skin?vec3(.92,.715,.70):hair?vec3(.69,.65,.82):vec3(.72,.69,.87); { float wm=clamp((a.r-a.b)*1.2,0.,1.)*(skin?0.:1.); tint=mix(tint,vec3(.90,.64,.62),wm*.85); } float wh=skin?0.:smoothstep(.62,.9,min(a.r,min(a.g,a.b))); tint=mix(tint,vec3(.83,.80,.91),wh); tint*=mix(vec3(1.),env,skin?.16:.30-.18*wh);
  float sh=1.; if(p>.5) sh=softShadow(vW+N*(hair?.055:.030)+uSun*.02,ndl); else sh=mix(1.,softShadow(vW+N*.10+uSun*.09,1.),.999);
  float s=.022+fwidth(h)*.7; float lit=smoothstep(.50-s,.50+s,h)*sh; if(uKey.w>.5){ h=dot(N,uKey.xyz)*.5+.5; lit=smoothstep(.50-s,.50+s,h); } if(p<.5) lit*=1.-mk; if(p>12.5&&p<13.5) lit*=step(1.288+abs(vR.x)*.35,vR.y)<.5?1.:0.;
  float deep=(1.-smoothstep(.10,.34,ao))+smoothstep(.30,.10,h)*.45; if(skin) deep*=.6; vec3 sd=a*tint; sd*=mix(1.,.72,clamp(deep,0.,1.)); vec3 c=mix(sd,min(a*uSunCol,vec3(1.)),lit);
  if(fa>0.){ vec3 f=mix(ft.rgb*mix(tint,vec3(1.),.45),ft.rgb*min(uSunCol,vec3(1.)),lit); c=mix(c,f,fa); float li=max(ft.r,max(ft.g,ft.b)); float st=(li-min(ft.r,min(ft.g,ft.b)))/max(li,.01), yy=(vR.y-1.325)/.22; float ek=smoothstep(.30,.36,yy)*smoothstep(.72,.66,yy)*smoothstep(.10,.18,abs(vR.x)/.11); c+=(ft.rgb*1.1+.05)*uEye*fa*smoothstep(.3,.6,li)*step(ft.r,ft.b+.12+st*.0)*ek*.8; }
  if(hair){ float e=abs(vH.x), t=vH.y, fw=fwidth(vH.x), rn=vH.z;
    // reflet : court éclat taillé en biseau sur le haut des mèches
    vec3 S=normalize((vR-vec3(0.,1.47,-.03))); float band=S.y+vH.x*.07+(rn-.5)*.16; float hl=smoothstep(.50,.52,band)*(1.-smoothstep(.56+.05*(1.-e),.58+.05*(1.-e),band))*step(e,.62)*step(.10,t)*step(t,.86)*step(.02,e+t*.2); c=mix(c,uHairHi,hl*lit*.55);
    c*=mix(1.,.90,smoothstep(.45,.0,t)*(1.-lit)); if(vH.w>.5) c=a*tint*.60;
    float ln=1.-smoothstep(fw*.55,fw*1.35,1.-e); ln*=smoothstep(.02,.16,t)*(1.-smoothstep(.22,.45,fw)); if(vH.w<.5) c=mix(c,a*a*.22+vec3(.015,.01,.03),ln*.88); }
  if(p>10.5&&p<11.5){ vec3 H=normalize(uSun+V); c+=smoothstep(.93,.96,dot(N,H))*.3; }
  if(p>6.5&&p<7.5){ vec3 H=normalize(uSun+V); c+=smoothstep(.93,.97,dot(N,H))*.22*sh; }
  float fr=1.-clamp(dot(N,V),0.,1.); float rim=smoothstep(.70,.78,fr)*smoothstep(.05,.5,ndl)*sh*(p<.5?0.:.20); c+=uRim*rim*(.35+a*.65); c+=uGlowC*uGlowK*(pow(fr,2.2)*1.7+.10); c=mix(c,vec3(1.),uHit);
  c=applyFog(c,vW,cameraPosition,uSun); gl_FragColor=vec4(c,1.);
}`;
const OVS = VCOMMON + /* glsl */`
uniform float uW; uniform vec2 uRes; varying vec3 vR,vRN; varying vec4 vI;
void main(){ vec3 transformed=position; vec3 objectNormal=normal; bodyDeform(transformed,objectNormal); vR=position; vRN=normal; vI=aInf;
  #include <skinbase_vertex>
  #include <skinnormal_vertex>
  #include <skinning_vertex>
  vec4 w=modelMatrix*vec4(transformed,1.); vec4 p=projectionMatrix*viewMatrix*w; vec4 q=projectionMatrix*viewMatrix*vec4(w.xyz+normalize(mat3(modelMatrix)*objectNormal)*.01,1.);
  vec2 d=(q.xy/q.w-p.xy/p.w)*uRes; float l=length(d); float k=uW*uRes.y/800.*clamp(7./(p.w*projectionMatrix[1][1]*.194),.42,1.3); if(aInf.x<.5&&position.z>.075&&abs(position.x)<.05&&position.y>1.35) k=0.; if(aInf.x>7.5&&aInf.x<11.5) k*=mix(1.,.55,-aInf.y);
  if(l>1e-5) p.xy+=d/l*k*2./uRes*p.w; p.z+=.00022*p.w; gl_Position=p; }`;
const OFS = /* glsl */`varying vec3 vR,vRN; varying vec4 vI; uniform vec3 uGlowC; uniform float uGlowK; ${PALF} void main(){ if(vI.x>3.5&&vI.x<4.5&&armT2(vR)<(uLong>.5?.383:.125)) discard; if(vI.x>4.5&&vI.x<5.5&&(uTrou<.5&&vR.y>.535||vR.y<.378)) discard; if(vI.x>12.5&&vI.x<13.5&&(vR.y<1.222||vR.y<1.262&&vR.z<.0)) discard; if(uTrou>.5&&(vI.x>2.5&&vI.x<3.5&&vR.y<.560||vI.x>4.5&&vI.x<5.5&&(vR.y>.542||vR.y<.392)||vI.x>5.5&&vI.x<6.5&&vR.y>.376)) discard; vec3 a=baseColor(vR,vRN,vI); vec3 c=a*a*.16+vec3(.030,.018,.045); c+=uGlowC*uGlowK*.9; gl_FragColor=vec4(c,1.); }`;
const col = c => new THREE.Color(c ?? 0xffffff);
export class Character {
  constructor(def, o = {}) {
    this.def = def; this.lod = o.lod ?? 1; this.hd = o.hd ?? false; const root = this.root = new THREE.Group(); this.bones = META.bones.map((b, i) => { const n = new THREE.Bone(); n.position.set(b[2], b[3], b[4]); return n; }); META.bones.forEach((b, i) => { if (b[1] >= 0) this.bones[b[1]].add(this.bones[i]); });
    this.model = new THREE.Group(); this.model.add(this.bones[0]); root.add(this.model); const inv = META.bones.map((b, i) => { let x = 0, y = 0, z = 0; for (let j = i; j >= 0; j = META.bones[j][1]) { x += META.bones[j][2]; y += META.bones[j][3]; z += META.bones[j][4]; } return new THREE.Matrix4().makeTranslation(-x, -y, -z); }); this.skel = new THREE.Skeleton(this.bones, inv);
    this.u = { ...G, uPal: { value: [] }, uKit: { value: null }, uFace: { value: null }, uLong: { value: 0 }, uGlove: { value: 0 }, uTrou: { value: 0 }, uBand: { value: 0 }, uFat: { value: (def.fat || 0) }, uMask: { value: null }, uTip: { value: new THREE.Vector3() }, uScalp: { value: new THREE.Vector4(...(SCALP[def.hair] || [30, -16, -52, 1])) }, uTipAt: { value: def.hairTipAt ?? .62 }, uWind: { value: new THREE.Vector3() }, uHit: { value: 0 }, uKey: { value: new THREE.Vector4(0, 1, 0, 0) }, uEye: { value: 0 }, uGlowC: { value: new THREE.Color(1, 1, 1) }, uGlowK: { value: 0 }, uHairHi: { value: col(def.hairHi || def.hairCol).lerp(new THREE.Color(1, 1, 1), .25) }, uW: { value: 1.65 } };
    this.mat = new THREE.ShaderMaterial({ defines: { ...shadowDefines }, uniforms: this.u, vertexShader: VS, fragmentShader: FS, side: THREE.DoubleSide }); this.omat = new THREE.ShaderMaterial({ uniforms: this.u, vertexShader: OVS, fragmentShader: OFS, side: THREE.BackSide });
    this.sl = !!(o.keeper || o.kit?.long || def.clothes?.long); this.rond = !!(o.kit ? o.kit.col === 'rond' : def.clothes?.col !== 'polo'); this.mesh = new THREE.SkinnedMesh(charGeometry(def, this.lod, this.sl, this.rond), this.mat); this.u.uMask.value = this.mesh.geometry.userData.mask; this.out = new THREE.SkinnedMesh(this.mesh.geometry, this.omat); for (const m of [this.mesh, this.out]) { m.bind(this.skel, new THREE.Matrix4()); m.frustumCulled = false; this.model.add(m); } this.mesh.layers.enable(LAYER_CAST);
    const h = (def.h || 1.62) / 1.625; this.model.scale.setScalar(h); this.scaleH = h; const br = def.broad || 1; this.bones[5].position.x *= br; this.bones[9].position.x *= br; this.bones[4].position.y *= .80; this.bones[4].scale.setScalar(1.10 * (def.headK || 1));
    this.setKit(o.kit, o.num, o); this.faces = {}; this.setFace('neutre');
    this.pose = new Pose(); this.tmp = new Pose(); this.tmp2 = new Pose(); this.speed = 0; this.phase = Math.random() * 3; this.act = null; this.lean = 0; this.leanV = 0; this.look = null; this.lookW = 0; this.wind = new THREE.Vector3(); this.windV = new THREE.Vector3(); this.last = new THREE.Vector3(); this.blinkT = 1 + Math.random() * 3; this.gait = def.gait || 'jog'; this.idle = o.idle || 'idle'; this.fist = [.45, .45]; this.upper = null; this.free = null;
  }
  setKit(kit, num, o = {}) {
    const d = this.def, u = this.u; this.kit = kit; this.num = num; const k = kit || {}; const c = d.clothes || {}; const pal = [d.skin, k.a || c.top || '#ccc', k.c || c.top2 || '#fff', k.s || c.bottom || '#334', k.k || c.sock || '#eee', k.k2 || k.b || c.sock || '#eee', d.boots || c.shoe || '#e8e8ef', d.boots2 || c.sole || '#23263a', d.hairCol, d.accA || k.b || '#c33', k.g || '#fff', d.accB || k.a || '#fff', c.coat || '#f2c21a', k.band || '#e8412c', '#000']; { const t = new THREE.Color(d.hairTip || d.hairCol); if (!d.hairTip) t.multiplyScalar(1.06); u.uTip.value.set(Math.min(1, t.r), Math.min(1, t.g), Math.min(1, t.b)); }
    u.uPal.value = pal.map(x => { const q = new THREE.Color(x); return new THREE.Vector3(q.r, q.g, q.b); }); u.uKit.value = kitTexture(kit ? kit : { id: 'civ' + (c.top || '') + (c.motif || '') + (c.top2 || ''), a: c.top || '#ccc', b: c.top2 || '#fff', c: c.cuff || c.top || '#ccc', n: '#fff', motif: c.motif, crest: c.crest, ca: c.ca, sponsor: c.text }, kit ? num : null, this.hd);
    u.uLong.value = o.keeper || k.long || c.long ? (d.coat ? 2 : 1) : 0; u.uGlove.value = o.keeper ? 1 : 0; u.uTrou.value = !kit && !c.shorts ? 1 : 0; u.uBand.value = o.captain ? 1 : 0;
  }
  setFace(e, hd = this.hd) { if (this.expr === e && this.exprHd === hd) return; this.expr = e; this.exprHd = hd; const key = e + (hd ? 'H' : ''); let t = this.faces[key]; if (!t) { const S = hd ? 1024 : 256, c = document.createElement('canvas'); c.width = c.height = S; drawFace(c.getContext('2d'), S, { ...this.def.face, skin: this.def.skin, brow: this.def.face?.brow || this.def.hairCol }, e); t = this.faces[key] = new THREE.CanvasTexture(c); t.premultiplyAlpha = true; t.generateMipmaps = true; t.minFilter = THREE.LinearMipmapLinearFilter; t.anisotropy = 4; } this.u.uFace.value = t; }
  setHd(on) { if (on === this.hd) return; this.hd = on; this.mesh.geometry = this.out.geometry = charGeometry(this.def, on ? 0 : 1, this.sl, this.rond); if (this.kit) this.u.uKit.value = kitTexture(this.kit, this.num, on); const e = this.expr; this.expr = null; this.setFace(e, on); }
  // action ponctuelle : clip ou poses clés
  play(name, o = {}) { const keys = Array.isArray(name) ? name : null, clip = keys ? null : Clips[name]; if (!keys && !clip) { console.warn('clip', name); return; } const from = o.from || 0, to = o.to ?? (keys ? keys[keys.length - 1].t : clip.dur); this.act = { clip, keys, t: from, from, to, rate: o.rate ?? 1, fin: o.fin ?? .12, fout: o.fout ?? .18, w: 0, hold: o.hold, root: o.root ?? 'y', mask: o.upper ? UPPER : null, onEnd: o.onEnd, loop: o.loop, el: 0, prev: this.act && this.act.w > .3 ? new Pose().copy(this.pose) : null, name }; if (this.act.prev) this.act.snap = this.act.prev; return this.act; }
  stop(f = .18) { if (this.act) { this.act.ending = f; } }
  update(dt) {
    const P = this.pose, T = this.tmp, v = this.speed; const walk = Clips.walk, jog = Clips.jog, spr = Clips.sprint;
    // locomotion : marche -> trot -> sprint, cadence liée à la vitesse
    // attente : le corps passe en fondu d'une occupation à l'autre (au travail, assis, à l'écoute…)
    const nom = this.ecoute && !ASSIS[this.idle] ? 'idle' : this.idle; let base = Clips[nom] || Clips.idle; const s = v / this.scaleH; if (base !== this.b0) { if (this.b0) { this.b1 = this.b0; this.ph1 = this.phase; this.bt = 1; } this.b0 = base; }
    // sens de la course par rapport au regard : de face, en pas chassés, à reculons
    const da = Math.abs(this.dirA || 0), sens = s < .15 || da < .95 ? 0 : da > 2.25 ? 1 : this.dirA > 0 ? 2 : 3; if (sens !== this.sens) { if (this.sens !== undefined) { (this.snapM ||= new Pose()).copy(this.pm || P); this.mt = 1; } this.sens = sens; }
    if (s < .15) { this.phase += dt * (this.idleR || 1); sample(base, this.phase, P); if (nom === 'idle') { mulBone(P, 3, -7, 0, 0); mulBone(P, 4, -13, 0, 0); mulBone(P, 1, -3, 0, 0); } if (this.bt > 0) { this.bt -= dt / .45; sample(this.b1, this.ph1 += dt, T); blend(P, T, Ease.io(Math.max(0, this.bt))); } }
    else if (sens) { const cyc = sens === 1 ? Clips.back : Clips.side, r = Math.min(2.3, Math.max(.6, s / Math.abs(cyc.v))) / cyc.dur * (sens === 3 ? -1 : 1); this.cycle = (((this.cycle || 0) + r * dt) % 1 + 1) % 1; sample(cyc, this.cycle * cyc.dur, P); P.h[1] -= .05; for (const b of LEGS) ampBone(P, b, 1.18); mulBone(P, 1, 8, 0, 0); if (s < .9) { sample(base, this.phase += dt, T); blend(P, T, 1 - (s - .15) / .75); } }
    else { const cyc = s < 1.9 ? this.pas || walk : s < 4.6 ? jog : spr, wv = cyc.v; let rate = Math.max(.65, s / wv) / cyc.dur; rate = Math.min(rate, cyc === spr ? 2.15 : cyc === jog ? 1.85 : 1.6); this.cycle = ((this.cycle || 0) + rate * dt) % 1; sample(cyc, this.cycle * cyc.dur, P); if (s < 1.2) { sample(base, this.phase += dt, T); blend(P, T, 1 - (s - .15) / 1.05); } else if (s > 1.5 && s < 2.3) { const o = cyc !== jog ? jog : this.pas || walk; sample(o, this.cycle * o.dur, T); blend(P, T, cyc !== jog ? Math.max(0, (s - 1.5) / .8) : Math.max(0, 1 - (s - 1.5) / .8)); } else if (s > 4 && s < 5.2) { const o = cyc === jog ? spr : jog; sample(o, this.cycle * o.dur, T); blend(P, T, cyc === jog ? (s - 4) / 1.2 : 1 - (s - 4) / 1.2); } if (s > 3.4) { const k = Math.min(1, (s - 3.4) / 3); mulBone(P, 1, 9 * k, 0, 0); mulBone(P, 2, 7 * k, 0, 0); mulBone(P, 4, -12 * k, 0, 0); for (const b of AMP) ampBone(P, b, 1 + .28 * k); } }
    if (this.mt > 0) { this.mt -= dt / .2; blend(P, this.snapM, Ease.io(Math.max(0, this.mt))); } (this.pm ||= new Pose()).copy(P);
    hands(P, this.fist[0], this.fist[1]);
    this.leanV += ((this.leanT || 0) - this.lean) * dt * 60 - this.leanV * dt * 12; this.lean += this.leanV * dt; if (Math.abs(this.lean) > .2) { mulBone(P, 0, 0, 0, this.lean); mulBone(P, 2, 0, 0, this.lean * -.25); }
    const a = this.act; if (a) {
      a.el += dt; a.t += dt * a.rate; let done = false; if (a.loop && a.t > a.to) a.t = a.from + (a.t - a.to); if (a.t >= a.to) { a.t = a.to; done = !a.hold; } if (a.t < a.from) a.t = a.from;
      if (a.keys) solve(keyAt(a.keys, a.t), T); else { sample(a.clip, a.t, T); hands(T, this.fist[0], this.fist[1]); if (a.root !== 'xyz') { T.h[0] = 0; T.h[2] = 0; } }
      if (a.snap && a.el < a.fin) { const k = Ease.io(a.el / a.fin); const q = this.tmp2.copy(a.snap); blend(q, T, k); T.copy(q); a.w = 1; } else a.w = a.snap ? 1 : Math.min(1, a.fin > 0 ? a.el / a.fin : 1);
      if (done && !a.ending) { a.ending = a.fout || .001; a.onEnd?.(); } if (a.ending) { a.eo = (a.eo || 0) + dt; a.w = 1 - Math.min(1, a.eo / a.ending); if (a.w <= 0 && this.act === a) this.act = null; } blend(P, T, Ease.io(a.w), a.mask);
    }
    if (this.free) this.free(P, dt); // retouche libre (cinématiques)
    if (this.look) { this.lookW = Math.min(1, this.lookW + dt * 5); } else this.lookW = Math.max(0, this.lookW - dt * 5); if (this.look) { const l = this.root.worldToLocal(_v.copy(this.look)); const yaw = Math.max(-70, Math.min(70, Math.atan2(l.x, l.z) * 57.3)), pit = Math.max(-35, Math.min(35, -Math.atan2(l.y - 1.43 * this.scaleH, Math.hypot(l.x, l.z)) * 57.3)); this.ly = (this.ly || 0) + (yaw - (this.ly || 0)) * Math.min(1, dt * 9); this.lp = (this.lp || 0) + (pit - (this.lp || 0)) * Math.min(1, dt * 9); } if (this.lookW > 0) { const w = this.lookW; mulBone(P, 2, 0, this.ly * .2 * w, 0); mulBone(P, 3, this.lp * .3 * w, this.ly * .3 * w, 0); mulBone(P, 4, this.lp * .5 * w, this.ly * .45 * w, 0); }
    for (let i = 0; i < 27; i++) this.bones[i].quaternion.fromArray(P.q, i * 4); this.bones[0].position.fromArray(P.h);
    // cheveux et tissus : ressort entraîné par la vitesse
    if (dt > 0) { this.root.updateWorldMatrix(true, false); _v.set(0, 1.5, 0).applyMatrix4(this.root.matrixWorld); if (!this.lastOk || _v.distanceTo(this.last) > 3) { this.last.copy(_v); this.lastOk = 1; } _w.subVectors(_v, this.last).divideScalar(Math.max(dt, .004)); this.last.copy(_v); _q.copy(this.root.quaternion).invert(); if (this.root.parent) { this.root.getWorldQuaternion(_q).invert(); } _w.applyQuaternion(_q).multiplyScalar(-.012); const w = this.extraWind; if (w) _w.add(w); _w.clampLength(0, .085); const t = G.uTime.value; _w.x += Math.sin(t * 2.1 + this.phase) * .004; this.windV.addScaledVector(_v.subVectors(_w, this.wind), dt * 130).multiplyScalar(Math.exp(-dt * 11)); this.wind.addScaledVector(this.windV, dt); this.u.uWind.value.copy(this.wind); }
    // clignements
    if (this.hd && !this.noBlink && (this.expr === 'neutre' || this.expr === 'calme' || this.expr === 'fache' || this.blinking)) { this.blinkT -= dt; if (this.blinkT < 0) { if (this.blinking) { this.setFace(this.blinking); this.blinking = null; this.blinkT = 1.6 + Math.random() * 3.4; } else { this.blinking = this.expr; this.setFace('ferme'); this.blinkT = .09; } } }
  }
  // objet tenu : attaché à la main (1 droite, 0 gauche) ; libéré avec le personnage
  tient(m, droite = 1, p = [0, 0, 0], r = [0, 0, 0]) { m.position.set(...p); m.rotation.set(...r); this.bones[droite ? 12 : 8].add(m); (this.objets ||= []).push(m); return m; }
  oublie() { for (const k in this.faces) if (this.faces[k] !== this.u.uFace.value) { this.faces[k].dispose(); delete this.faces[k]; } } // rend la mémoire des visages en gros plan
  face(e) { this.blinking = null; this.blinkT = 2; this.setFace(e); }
  glow(c, k) { if (c) this.u.uGlowC.value.set(c); this.u.uGlowK.value = k; }
  bonePos(i, out = new THREE.Vector3()) { this.root.updateWorldMatrix(true, true); return out.setFromMatrixPosition(this.bones[i].matrixWorld); }
  dispose() { for (const t of Object.values(this.faces)) t.dispose(); this.mat.dispose(); this.omat.dispose(); this.skel.dispose(); this.root.removeFromParent(); }
}
const ASSIS = { assis: 1, pensif: 1 }, LEGS = [13, 14, 17, 18], AMP = [6, 10, 13, 17, 14, 18]; function ampBone(p, i, k) { const j = i * 4, w = Math.max(-1, Math.min(1, p.q[j + 3])), a = Math.acos(Math.abs(w)), s0 = Math.sin(a); if (s0 < .01) return; const s = Math.sin(a * k) / s0; for (let n = 0; n < 3; n++) p.q[j + n] *= s; p.q[j + 3] = Math.cos(a * k) * Math.sign(w || 1); }
const _v = new THREE.Vector3(), _w = new THREE.Vector3(), _q = new THREE.Quaternion();
