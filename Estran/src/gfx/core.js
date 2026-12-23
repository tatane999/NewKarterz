// Noyau de rendu : image en espace « affichage » (couleurs peintes = couleurs vues), éclat HDR, post-traitement dessin animé.
import * as THREE from 'three';
THREE.ColorManagement.enabled = false;

export const G = { // uniformes partagés par tous les matériaux
  uTime: { value: 0 },
  uSun: { value: new THREE.Vector3(0.45, 0.8, 0.4).normalize() },
  uSunCol: { value: new THREE.Color(1.0, 0.98, 0.93) },
  uShade: { value: new THREE.Color(0.60, 0.62, 0.86) },     // teinte multipliée dans l'ombre
  uRim: { value: new THREE.Color(1, 0.95, 0.85) },
  uFogCol: { value: new THREE.Color(0.75, 0.87, 0.95) },
  uFogCol2: { value: new THREE.Color(1.0, 0.9, 0.75) },
  uFog: { value: new THREE.Vector2(60, 420) },
  uAmbH: { value: new THREE.Color(.95, 1.0, 1.08) }, uAmbB: { value: new THREE.Color(1.07, 1.0, .92) }, // lumière du ciel (dessus) et renvoyée par le sol (dessous)
  uDecA: { value: new THREE.Color(1.08, 1.02, 1) }, uDecS: { value: new THREE.Color(1, .95, .84) }, // décor : teinte de la lumière du ciel (précalculée) et force du soleil (vive)
  uNuit: { value: 0 },                                         // fenêtres et réverbères allumés
  uLamp: { value: new THREE.Vector3(1.45, .88, .42) },          // leur couleur (fixée par le lieu affiché)
  uNuage: { value: new THREE.Vector4(0, 0, 0, 0) },             // x : force, y : temps, zw : pente du soleil
  uShadowMap: { value: null }, uShadowMat: { value: new THREE.Matrix4() }, uShadowOn: { value: 1 },
  uSvMap: { value: null }, uSvMat: { value: new THREE.Matrix4() }, uSvOn: { value: 0 },          // carte serrée sur les personnages proches
  uKeyC: { value: new THREE.Color('#8fe6ff') }, uKeyP: { value: new THREE.Vector4(0, 1, 0, 0) }, // lumière colorée portée par une technique (w : force)
  uRes: { value: new THREE.Vector2(1, 1) },
  uPente: { value: 0 },                                       // lointain relevé, comme au cinéma d'animation : la baie reste visible quand la caméra est au ras du sol
  uDim: { value: 0 },                                         // assombrit le décor pendant les techniques
  uDimCol: { value: new THREE.Color(0.05, 0.05, 0.16) },
};
export const PENTE_GLSL = /* glsl */`uniform float uPente; float montee(vec2 p){ float d=max(0.,length(p)-78.); return uPente*d*d/(d+40.); } `;
export const SHADOW_GLSL = /* glsl */`
uniform highp sampler2DShadow uShadowMap,uSvMap; uniform mat4 uShadowMat,uSvMat; uniform float uShadowOn,uSvOn; uniform vec4 uNuage;
float nuH(vec2 p){ return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453); }
float nuN(vec2 p){ vec2 i=floor(p),f=fract(p); f=f*f*(3.-2.*f); return mix(mix(nuH(i),nuH(i+vec2(1.,0.)),f.x),mix(nuH(i+vec2(0.,1.)),nuH(i+vec2(1.,1.)),f.x),f.y); }
float nuage(vec3 w){ if(uNuage.x<.01) return 1.; vec2 q=(w.xz-uNuage.zw*w.y)*.021+uNuage.y*vec2(.5,.22); float n=nuN(q)*.78+nuN(q*2.3+5.)*.22; return 1.-uNuage.x*smoothstep(.52,.76,n); } // ombres des nuages qui passent
float om(highp sampler2DShadow m, vec3 c, float t, float z){ float r=0.; for(int i=0;i<8;i++){ float a=float(i)*2.39996+.6, q=sqrt((float(i)+.5)/8.)*1.75; r+=texture(m,vec3(c.xy+vec2(cos(a),sin(a))*q*t,z)); } return r*.125; }
float ombreF(vec3 w, float b){ if(uShadowOn<.5) return 1.; vec3 c=(uShadowMat*vec4(w,1.)).xyz*.5+.5; vec2 m=min(c.xy,1.-c.xy); if(min(m.x,m.y)<.004||c.z>1.) return 1.; return mix(1.,om(uShadowMap,c,1./float(SHADOW_RES),c.z-b),smoothstep(.004,.05,min(m.x,m.y))); }
float ombreV(vec3 w, float b){ if(uSvOn<.5||uShadowOn<.5) return 1.; vec3 c=(uSvMat*vec4(w,1.)).xyz*.5+.5; vec2 m=min(c.xy,1.-c.xy); if(min(m.x,m.y)<.004||c.z>1.) return 1.; return mix(1.,om(uSvMap,c,1./float(SHADOW_RES),c.z-b),smoothstep(.004,.05,min(m.x,m.y))); }
float shadowAt(vec3 w, float ndl){ return min(ombreF(w,.0010+.0030*(1.-clamp(ndl,0.,1.))),ombreV(w,.0016))*nuage(w); 
}`;
export const FOG_GLSL = /* glsl */`
uniform vec3 uFogCol; uniform vec3 uFogCol2; uniform vec2 uFog; uniform float uDim; uniform vec3 uDimCol;
vec3 applyFog(vec3 c, vec3 w, vec3 cam, vec3 sun){
  vec3 d=w-cam; float l=length(d); float f=smoothstep(uFog.x,uFog.y,l); f=f*f*.9;
  float s=pow(clamp(dot(d/l,sun),0.,1.),6.); return mix(c,mix(uFogCol,uFogCol2,s*.7),f);
}`;

const _p = new THREE.Vector3(), _c = new THREE.Vector3(), _f = new THREE.Vector3(), _r = new THREE.Vector3(), _u = new THREE.Vector3(), _up = new THREE.Vector3(0, 1, 0);
export const LAYER_CAST = 1, LAYER_VIF = 2, LAYER_OMB = 4, LAYER_MIR = 5; // couches des projeteurs d'ombre : tout le monde / les personnages proches
export const VIVANTS = new Set(); // personnages présents : le rendu choisit lesquels méritent la carte serrée, et leur finesse
const SHADOW_RES = 1536;

export class Stage {
  constructor(canvas) {
    this.canvas = canvas;
    const r = this.r = new THREE.WebGLRenderer({ canvas, antialias: false, alpha: false, powerPreference: 'high-performance', stencil: false });
    r.outputColorSpace = THREE.LinearSRGBColorSpace; r.toneMapping = THREE.NoToneMapping; r.autoClear = false; r.info.autoReset = false;
    r.debug.checkShaderErrors = !!globalThis.__DEBUG;
    this.scene = new THREE.Scene(); this.camera = new THREE.PerspectiveCamera(40, 2, 0.1, 1200);
    this.scale = 1; this.maxDpr = 2; this.bloom = 0.85; this.bloomTh = 1.02;
    this.shadowCam = new THREE.OrthographicCamera(-20, 20, 20, -20, 1, 120); this.shadowCam.layers.set(LAYER_CAST);
    this.shadowFocus = new THREE.Vector3(); this.shadowSize = 22;
    const carte = () => { const d = new THREE.DepthTexture(SHADOW_RES, SHADOW_RES, THREE.UnsignedIntType); d.compareFunction = THREE.LessEqualCompare; d.minFilter = d.magFilter = THREE.LinearFilter; return new THREE.WebGLRenderTarget(SHADOW_RES, SHADOW_RES, { minFilter: THREE.NearestFilter, magFilter: THREE.NearestFilter, depthTexture: d, generateMipmaps: false }); }; // comparaison matérielle : bords lissés
    this.shadowRT = carte(); this.vifRT = carte(); this.vifCam = new THREE.OrthographicCamera(-3, 3, 3, -3, 1, 120); this.vifCam.layers.set(LAYER_VIF); G.uSvMap.value = this.vifRT.depthTexture;
    this.depthMat = new THREE.MeshBasicMaterial({ side: THREE.DoubleSide, colorWrite: false });
    G.uShadowMap.value = this.shadowRT.depthTexture; this.nuages = .0;
    this.fx = { flash: 0, flashCol: new THREE.Color(1, 1, 1), invert: 0, speed: 0, speedCol: new THREE.Color(1, 1, 1), cx: .5, cy: .5, radial: 0, chroma: 0, vig: .22, fade: 0, fadeCol: new THREE.Color(0, 0, 0), sat: 1.06, con: 1.05, tone: 0, bars: 0, foc: 4, flou: 0, onde: 0, ondeR: .3, chaud: 0, tint: new THREE.Color(1, 1, 1), ink: new THREE.Color(.05, .05, .2), paper: new THREE.Color(1, 1, 1) };
    this._post();
  }
  _post() {
    const quad = new THREE.BufferGeometry(); quad.setAttribute('position', new THREE.BufferAttribute(new Float32Array([-1, -1, 0, 3, -1, 0, -1, 3, 0]), 3));
    this.qs = new THREE.Scene(); this.qm = new THREE.Mesh(quad); this.qm.frustumCulled = false; this.qs.add(this.qm); this.qc = new THREE.Camera();
    const vs = 'varying vec2 vUv; void main(){ vUv=position.xy*.5+.5; gl_Position=vec4(position.xy,0.,1.); }';
    const mk = (u, fs) => new THREE.ShaderMaterial({ uniforms: u, vertexShader: vs, fragmentShader: fs, depthTest: false, depthWrite: false });
    this.mBright = mk({ t: { value: null }, px: { value: new THREE.Vector2() }, th: { value: 1 } }, `varying vec2 vUv; uniform sampler2D t; uniform vec2 px; uniform float th;
      vec3 s(vec2 o){ vec3 c=min(texture2D(t,vUv+o*px).rgb,vec3(6.)); float l=max(c.r,max(c.g,c.b)); return c*smoothstep(th,th+.7,l); }
      void main(){ gl_FragColor=vec4((s(vec2(-1,-1))+s(vec2(1,-1))+s(vec2(-1,1))+s(vec2(1,1)))*.25,1.); }`);
    this.mDown = mk({ t: { value: null }, px: { value: new THREE.Vector2() } }, `varying vec2 vUv; uniform sampler2D t; uniform vec2 px;
      void main(){ vec3 c=texture2D(t,vUv).rgb*4.; c+=texture2D(t,vUv+vec2(-1,-1)*px).rgb+texture2D(t,vUv+vec2(1,-1)*px).rgb+texture2D(t,vUv+vec2(-1,1)*px).rgb+texture2D(t,vUv+px).rgb; gl_FragColor=vec4(c/8.,1.); }`);
    this.mUp = mk({ t: { value: null }, t2: { value: null }, px: { value: new THREE.Vector2() }, k: { value: .8 } }, `varying vec2 vUv; uniform sampler2D t,t2; uniform vec2 px; uniform float k;
      void main(){ vec3 c=texture2D(t,vUv+vec2(-1,0)*px).rgb+texture2D(t,vUv+vec2(1,0)*px).rgb+texture2D(t,vUv+vec2(0,-1)*px).rgb+texture2D(t,vUv+vec2(0,1)*px).rgb;
      c=c*2.+texture2D(t,vUv+vec2(-1,-1)*px*.7).rgb+texture2D(t,vUv+px*.7).rgb+texture2D(t,vUv+vec2(1,-1)*px*.7).rgb+texture2D(t,vUv+vec2(-1,1)*px*.7).rgb; gl_FragColor=vec4(c/12.*k+texture2D(t2,vUv).rgb,1.); }`);
    // profondeur de champ : disque de Vogel à demi-résolution, pondéré par le flou de chaque échantillon
    this.mF = mk({ t: { value: null }, z: { value: null }, px: { value: new THREE.Vector2() }, nf: { value: new THREE.Vector2() }, foc: { value: 4 }, k: { value: 0 } }, `varying vec2 vUv; uniform sampler2D t; uniform highp sampler2D z; uniform vec2 px,nf; uniform float foc,k; float lin(vec2 u){ float d=texture2D(z,u).r*2.-1.; return 2.*nf.x*nf.y/(nf.y+nf.x-d*(nf.y-nf.x)); } float coc(float d){ return clamp(abs(1.-foc/d)*k-.05*k,0.,1.); }
      void main(){ vec2 v=vUv; float d0=lin(v), c0=coc(d0), a=fract(sin(dot(gl_FragCoord.xy,vec2(12.98,78.2)))*43758.5)*6.28; vec3 s=texture2D(t,v).rgb; float w=1.; for(int i=0;i<22;i++){ float r=sqrt((float(i)+.5)/22.), an=float(i)*2.39996+a; vec2 u=v+vec2(cos(an),sin(an))*r*px*9.; float d=lin(u), c=coc(d); float q=d<d0-.15?step(r*.9,c):step(r*.9,min(c,c0+.02)); vec3 x=min(texture2D(t,u).rgb,vec3(4.)); q*=1.+max(x.r,max(x.g,x.b))*.5; s+=x*q; w+=q; } gl_FragColor=vec4(s/w,smoothstep(.02,.35,max(c0,0.))); }`);
    const n = () => ({ value: 0 }); this.cu = { t: { value: null }, b: { value: null }, f: { value: null }, uB: n(), uAsp: { value: 2 }, uT: n(), uH: { value: 400 }, uFlash: n(), uFlashCol: { value: null }, uInv: n(), uSpeed: n(), uSpeedCol: { value: null }, uC: { value: new THREE.Vector2() }, uRad: n(), uChr: n(), uVig: n(), uFade: n(), uFadeCol: { value: null }, uSat: { value: 1 }, uCon: { value: 1 }, uTone: n(), uTint: { value: null }, uInk: { value: null }, uPaper: { value: null }, uGr1: { value: new THREE.Color(1, 1, 1) }, uGr2: { value: new THREE.Color(1, 1, 1) }, uOl: n(), uFlou: n(), uOnde: n(), uOndeR: n(), uChaud: n() }; this.grade = this.cu;
    this.mComp = mk(this.cu, `varying vec2 vUv; uniform sampler2D t,b,f; uniform float uB,uAsp,uT,uH,uFlash,uInv,uSpeed,uRad,uChr,uVig,uFade,uSat,uCon,uTone,uFlou,uOnde,uOndeR,uChaud,uOl; uniform vec3 uFlashCol,uSpeedCol,uFadeCol,uTint,uInk,uPaper,uGr1,uGr2; uniform vec2 uC;
      float h(float n){ return fract(sin(n*127.1)*43758.5453); }
      vec3 im(vec2 u){ vec3 a=texture2D(t,u).rgb; if(uFlou>.01){ vec4 q=texture2D(f,u); a=mix(a,q.rgb,q.a); } return a; }
      void main(){
        vec2 uv=vUv, d=uv-uC, a=d*vec2(uAsp,1.); float r=length(a); vec3 c;
        if(uOnde>.001){ float w=(r-uOndeR)/.07; uv+=normalize(d+1e-5)*exp(-w*w)*w*uOnde*.05; d=uv-uC; } if(uChaud>.001) uv+=vec2(sin(uv.y*70.+uT*9.),cos(uv.x*60.+uT*7.))*uChaud*.0016;
        if(uRad>.002){ c=vec3(0.); for(int i=0;i<10;i++){ float k=1.-uRad*float(i)/9.*.24; vec2 q=uC+d*k; vec2 o=d*uChr*.03; c+=vec3(im(q+o).r,im(q).g,im(q-o).b); } c*=.1; }
        else if(uChr>.002){ vec2 o=d*uChr*.03; c=vec3(im(uv+o).r,im(uv).g,im(uv-o).b); }
        else c=im(uv);
        c=min(c,vec3(4.))+texture2D(b,uv).rgb*uB; // hautes lumières : épaule douce, la teinte tient puis vire au blanc
        float mx=max(c.r,max(c.g,c.b)); if(mx>.86){ float k=.86+.14*(1.-exp(-(mx-.86)*1.9)); c=mix(c*(k/mx),vec3(k),clamp((mx-1.05)*.34,0.,1.)); }
        float l=dot(c,vec3(.3,.59,.11)); { float v=max(0.,c.g-max(c.r,c.b))*smoothstep(-.18,.05,c.r-c.b)*uOl; c+=v*vec3(.95,-.10,.02); } c=mix(vec3(l),c,uSat); c=(c-.5)*uCon+.5; // les verts francs glissent vers l'olive au soleil, le vert d'eau des maillots reste intact c*=mix(vec3(.985,.99,1.035)*uGr1,vec3(1.02,1.,.965)*uGr2,smoothstep(.1,.85,l)); c*=uTint;
        if(uSpeed>.01){ float an=atan(a.y,a.x)*18.; float f0=floor(uT*14.); float i1=floor(an), n=h(i1+f0*17.3); float w=abs(fract(an)-.5);
          float an2=atan(a.y,a.x)*41.; float n2=h(floor(an2)+f0*31.7+9.), w2=abs(fract(an2)-.5);
          float L=step(1.-uSpeed*.55,n)*smoothstep(.5,.0,w/(.22+r*.35))*smoothstep(.30+n*.3,.85+n*.2,r) + step(1.-uSpeed*.5,n2)*smoothstep(.5,.1,w2/(.2+r*.3))*smoothstep(.45+n2*.3,.95,r)*.7;
          c=mix(c,uSpeedCol,clamp(L*uSpeed*1.1,0.,.92)); }
        c*=1.-smoothstep(.45,1.1,r)*uVig;
        if(uTone>.01){ vec2 g=mat2(.707,-.707,.707,.707)*gl_FragCoord.xy/(uH*.0095); float k=smoothstep(.2,1.,r)*uTone; c=mix(c,c*vec3(.45,.45,.66),smoothstep(.07,-.07,length(fract(g)-.5)-k*.62)*.6); }
        if(uInv>.01){ float s=smoothstep(.42,.49,l*1.05); vec3 k=mix(uPaper,uInk,s); c=mix(c,k,uInv); }
        c=mix(c,uFlashCol,uFlash); c=mix(c,uFadeCol,uFade);
        gl_FragColor=vec4(c+(h(dot(gl_FragCoord.xy,vec2(.071,.113))+uT)-.5)/255.,1.); }`);
  }
  resize(w, h) {
    this.w = w; this.h = h; const dpr = Math.min(this.maxDpr, globalThis.devicePixelRatio || 1) * this.scale;
    const W = Math.max(2, Math.round(w * dpr)), H = Math.max(2, Math.round(h * dpr)); if (W === this.W && H === this.H) return;
    this.W = W; this.H = H; this.r.setPixelRatio(1); this.r.setSize(W, H, false); G.uRes.value.set(W, H);
    this.camera.aspect = W / H; this.camera.updateProjectionMatrix();
    this.rt?.dispose(); this.chain?.forEach(t => t.dispose()); this.ups?.forEach(t => t.dispose());
    const o = { type: THREE.HalfFloatType, depthBuffer: false, minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter };
    const pz = new THREE.DepthTexture(W, H, THREE.UnsignedIntType); pz.minFilter = pz.magFilter = THREE.NearestFilter; this.fl?.dispose(); this.fl = new THREE.WebGLRenderTarget(W >> 1, H >> 1, o); this.rt = new THREE.WebGLRenderTarget(W, H, { ...o, depthBuffer: true, depthTexture: pz, samples: this.samples ?? 4 });
    this.chain = []; this.ups = []; let a = W >> 1, b = H >> 1;
    for (let i = 0; i < 5; i++) { this.chain.push(new THREE.WebGLRenderTarget(Math.max(2, a), Math.max(2, b), o)); if (i < 4) this.ups.push(new THREE.WebGLRenderTarget(Math.max(2, a), Math.max(2, b), o)); a >>= 1; b >>= 1; }
  }
  _pass(m, target) { this.qm.material = m; this.r.setRenderTarget(target); this.r.render(this.qs, this.qc); }
  // une carte d'ombres, calée sur sa grille (les ombres ne grouillent pas) ; les personnages y passent en version légère
  carte(c, rt, M, foyer, z, V, vif) {
    const r = this.r, s = this.scene, L = G.uSun.value, texel = 2 * z / SHADOW_RES, f = _c.copy(foyer); _r.crossVectors(_up, L).normalize(); _u.crossVectors(L, _r); f.addScaledVector(_r, -(f.dot(_r) % texel)).addScaledVector(_u, -(f.dot(_u) % texel)); c.left = c.bottom = -z; c.right = c.top = z; c.position.set(f.x + L.x * 60, f.y + L.y * 60, f.z + L.z * 60); c.lookAt(f); c.updateMatrixWorld(); c.updateProjectionMatrix(); M.multiplyMatrices(c.projectionMatrix, c.matrixWorldInverse);
    for (const k of V) k.ombre(vif ? k.vif : !k.vif, vif); const bg = s.background; s.background = null; s.overrideMaterial = this.depthMat; r.setRenderTarget(rt); r.setClearColor(0xffffff, 1); r.clear(); r.render(s, c); s.overrideMaterial = null; if (!vif) { const m = c.layers.mask; c.layers.set(LAYER_OMB); r.render(s, c); c.layers.mask = m; } /* les feuillages ont leur propre ombre, découpée */ s.background = bg; for (const k of V) k.ombre(null);
  }
  render() {
    const r = this.r, s = this.scene; r.info.reset(); G.uNuage.value.set(this.nuages, G.uTime.value * .05, G.uSun.value.x / Math.max(.2, G.uSun.value.y), G.uSun.value.z / Math.max(.2, G.uSun.value.y));
    // finesse de chaque personnage, puis ceux qui méritent la carte serrée : le plus proche et ses voisins
    const cam = this.camera; cam.updateMatrixWorld(); const V = this._viv ||= []; V.length = 0; const tg = Math.tan(cam.fov * Math.PI / 360);
    for (const c of VIVANTS) { c.vif = false; let o = c.root, vu = c.mesh.visible; while (o && vu) { vu = o.visible; if (!o.parent && o !== s) vu = false; o = o.parent; } if (!vu) continue; c.root.getWorldPosition(_f); c.kv = Math.max(.4, Math.hypot(_f.x - cam.position.x, _f.y + .9 - cam.position.y, _f.z - cam.position.z)) * tg; _r.set(_f.x, _f.y, _f.z).project(cam); _u.set(_f.x, _f.y + 1.75, _f.z).project(cam); c.vu = (_r.z < 1 || _u.z < 1) && Math.min(Math.abs(_r.x), Math.abs(_u.x)) < 1.5 && Math.min(_r.y, _u.y) < 1.3 && Math.max(_r.y, _u.y) > -1.3; c.finesse(cam); V.push(c); }
    if (!this.pret) { this.pret = 1; for (const t of [this.shadowRT, this.vifRT]) { r.setRenderTarget(t); r.setClearColor(0xffffff, 1); r.clear(); } } /* une carte jamais dessinée n'existe pas pour la carte graphique */
    let sv = 0; if (G.uShadowOn.value) {
      let m = null; for (const c of V) if (c.vu && (!m || c.kv < m.kv)) m = c;
      if (m && m.kv < 7) { sv = 1; const p = m.root.getWorldPosition(_p), R = m.kv < 2 ? 3.2 : 5; let x0 = p.x, x1 = p.x, z0 = p.z, z1 = p.z, y0 = p.y, y1 = p.y; for (const c of V) { c.root.getWorldPosition(_f); if (Math.hypot(_f.x - p.x, _f.z - p.z) < R) { c.vif = true; x0 = Math.min(x0, _f.x); x1 = Math.max(x1, _f.x); z0 = Math.min(z0, _f.z); z1 = Math.max(z1, _f.z); y0 = Math.min(y0, _f.y); y1 = Math.max(y1, _f.y); } } this.carte(this.vifCam, this.vifRT, G.uSvMat.value, _f.set((x0 + x1) / 2, (y0 + y1) / 2 + .75, (z0 + z1) / 2), Math.hypot(x1 - x0, z1 - z0, y1 - y0) / 2 + 1.75, V, true); }
      this.carte(this.shadowCam, this.shadowRT, G.uShadowMat.value, this.shadowFocus, this.shadowSize, V, false);
    } G.uSvOn.value = sv; for (const c of V) c.u.uVif.value = c.vif ? 1 : 0;
    for (const o of s.children) if (o.visible && o.userData.lod) o.userData.lod(cam);
    for (const o of s.children) if (o.visible && o.userData.reflet) o.userData.reflet.rend(r, s, this.camera, this.W, this.H); this.reflet?.rend(r, s, this.camera, this.W, this.H);
    r.setRenderTarget(this.rt); r.setClearColor(0x000000, 1); r.clear(); r.render(s, this.camera);
    const px = m => t => m.uniforms.px.value.set(1 / t.width, 1 / t.height); const C = this.chain, U = this.ups;
    this.mBright.uniforms.t.value = this.rt.texture; this.mBright.uniforms.th.value = this.bloomTh; px(this.mBright)(this.rt); this._pass(this.mBright, C[0]);
    for (let i = 1; i < 5; i++) { this.mDown.uniforms.t.value = C[i - 1].texture; px(this.mDown)(C[i - 1]); this._pass(this.mDown, C[i]); }
    let t = C[4]; for (let i = 3; i >= 0; i--) { this.mUp.uniforms.t.value = t.texture; this.mUp.uniforms.t2.value = C[i].texture; px(this.mUp)(t); this._pass(this.mUp, U[i]); t = U[i]; }
    const u = this.cu, f = this.fx; if (f.flou > .01) { const q = this.mF.uniforms, k = this.H / 900; q.t.value = this.rt.texture; q.px.value.set(k / this.W, k / this.H); q.z.value = this.rt.depthTexture; q.nf.value.set(cam.near, cam.far); q.foc.value = f.foc; q.k.value = f.flou; this._pass(this.mF, this.fl); } u.f.value = this.fl.texture; u.uFlou.value = f.flou; u.uOnde.value = f.onde; u.uOndeR.value = f.ondeR; u.uChaud.value = f.chaud;
    u.t.value = this.rt.texture; u.b.value = U[0].texture; u.uB.value = this.bloom * .55; u.uAsp.value = this.W / this.H; u.uH.value = this.H; u.uT.value = G.uTime.value;
    u.uFlash.value = f.flash; u.uFlashCol.value = f.flashCol; u.uInv.value = f.invert; u.uSpeed.value = f.speed; u.uSpeedCol.value = f.speedCol; u.uC.value.set(f.cx, f.cy); u.uRad.value = f.radial; u.uChr.value = f.chroma; u.uVig.value = f.vig; u.uFade.value = f.fade; u.uFadeCol.value = f.fadeCol; u.uSat.value = f.sat; u.uCon.value = f.con; u.uTone.value = f.tone; u.uTint.value = f.tint; u.uInk.value = f.ink; u.uPaper.value = f.paper;
    this._pass(this.mComp, null);
  }
  resetFx() { Object.assign(this.fx, { flash: 0, invert: 0, speed: 0, cx: .5, cy: .5, radial: 0, chroma: 0, vig: .22, fade: 0, sat: 1.06, con: 1.05, tone: 0, foc: 4, flou: 0, onde: 0, ondeR: .3, chaud: 0 }); this.fx.tint.set(1, 1, 1); this.fx.speedCol.set(1, 1, 1); this.fx.flashCol.set(1, 1, 1); this.fx.fadeCol.set(0, 0, 0); }
}
export const shadowDefines = { SHADOW_RES };
