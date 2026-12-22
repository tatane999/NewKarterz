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
  uNuit: { value: 0 },                                         // fenêtres et réverbères allumés
  uNuage: { value: new THREE.Vector4(0, 0, 0, 0) },             // x : force, y : temps, zw : pente du soleil
  uShadowMap: { value: null }, uShadowMat: { value: new THREE.Matrix4() }, uShadowOn: { value: 1 },
  uRes: { value: new THREE.Vector2(1, 1) },
  uDim: { value: 0 },                                         // assombrit le décor pendant les techniques
  uDimCol: { value: new THREE.Color(0.05, 0.05, 0.16) },
};
export const SHADOW_GLSL = /* glsl */`
uniform highp sampler2DShadow uShadowMap; uniform mat4 uShadowMat; uniform float uShadowOn; uniform vec4 uNuage;
float nuH(vec2 p){ return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453); }
float nuN(vec2 p){ vec2 i=floor(p),f=fract(p); f=f*f*(3.-2.*f); return mix(mix(nuH(i),nuH(i+vec2(1.,0.)),f.x),mix(nuH(i+vec2(0.,1.)),nuH(i+vec2(1.,1.)),f.x),f.y); }
float nuage(vec3 w){ if(uNuage.x<.01) return 1.; vec2 q=(w.xz-uNuage.zw*w.y)*.021+uNuage.y*vec2(.5,.22); float n=nuN(q)*.66+nuN(q*2.7+5.)*.34; return 1.-uNuage.x*smoothstep(.56,.70,n); } // ombres des nuages qui passent
float shadowAt(vec3 w, float ndl){
  if(uShadowOn<.5) return 1.; float n=nuage(w);
  vec4 s=uShadowMat*vec4(w,1.); vec3 c=s.xyz/s.w*.5+.5; vec2 m=min(c.xy,1.-c.xy);
  if(m.x<.004||m.y<.004||c.z>1.) return n;
  float z=c.z-(.0013+.0036*(1.-clamp(ndl,0.,1.))); float t=1./float(SHADOW_RES);
  float r=texture(uShadowMap,vec3(c.xy+vec2(-.9,-.35)*t,z))+texture(uShadowMap,vec3(c.xy+vec2(.35,-.9)*t,z))+texture(uShadowMap,vec3(c.xy+vec2(.9,.35)*t,z))+texture(uShadowMap,vec3(c.xy+vec2(-.35,.9)*t,z));
  return mix(1.,r*.25,smoothstep(.004,.05,min(m.x,m.y)))*n;
}`;
export const FOG_GLSL = /* glsl */`
uniform vec3 uFogCol; uniform vec3 uFogCol2; uniform vec2 uFog; uniform float uDim; uniform vec3 uDimCol;
vec3 applyFog(vec3 c, vec3 w, vec3 cam, vec3 sun){
  vec3 d=w-cam; float l=length(d); float f=smoothstep(uFog.x,uFog.y,l); f=f*f*.9;
  float s=pow(clamp(dot(d/l,sun),0.,1.),6.); return mix(c,mix(uFogCol,uFogCol2,s*.7),f);
}`;

const _f = new THREE.Vector3(), _r = new THREE.Vector3(), _u = new THREE.Vector3(), _up = new THREE.Vector3(0, 1, 0);
export const LAYER_CAST = 1;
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
    const dt = new THREE.DepthTexture(SHADOW_RES, SHADOW_RES, THREE.UnsignedIntType); dt.compareFunction = THREE.LessEqualCompare; dt.minFilter = dt.magFilter = THREE.LinearFilter; // comparaison matérielle : bords lissés
    this.shadowRT = new THREE.WebGLRenderTarget(SHADOW_RES, SHADOW_RES, { minFilter: THREE.NearestFilter, magFilter: THREE.NearestFilter, depthTexture: dt, generateMipmaps: false });
    this.depthMat = new THREE.MeshBasicMaterial({ side: THREE.DoubleSide, colorWrite: false });
    G.uShadowMap.value = dt; this.nuages = .0;
    this.fx = { flash: 0, flashCol: new THREE.Color(1, 1, 1), invert: 0, speed: 0, speedCol: new THREE.Color(1, 1, 1), cx: .5, cy: .5, radial: 0, chroma: 0, vig: .25, fade: 0, fadeCol: new THREE.Color(0, 0, 0), sat: 1.06, con: 1.05, tone: 0, bars: 0, tint: new THREE.Color(1, 1, 1), ink: new THREE.Color(.05, .05, .2), paper: new THREE.Color(1, 1, 1) };
    this._post();
  }
  _post() {
    const quad = new THREE.BufferGeometry(); quad.setAttribute('position', new THREE.BufferAttribute(new Float32Array([-1, -1, 0, 3, -1, 0, -1, 3, 0]), 3));
    this.qs = new THREE.Scene(); this.qm = new THREE.Mesh(quad); this.qm.frustumCulled = false; this.qs.add(this.qm); this.qc = new THREE.Camera();
    const vs = 'varying vec2 vUv; void main(){ vUv=position.xy*.5+.5; gl_Position=vec4(position.xy,0.,1.); }';
    const mk = (u, fs) => new THREE.ShaderMaterial({ uniforms: u, vertexShader: vs, fragmentShader: fs, depthTest: false, depthWrite: false });
    this.mBright = mk({ t: { value: null }, px: { value: new THREE.Vector2() }, th: { value: 1 } }, `varying vec2 vUv; uniform sampler2D t; uniform vec2 px; uniform float th;
      vec3 s(vec2 o){ vec3 c=min(texture2D(t,vUv+o*px).rgb,vec3(6.)); float l=max(c.r,max(c.g,c.b)); return c*(smoothstep(th,th+.8,l)+.030); }
      void main(){ gl_FragColor=vec4((s(vec2(-1,-1))+s(vec2(1,-1))+s(vec2(-1,1))+s(vec2(1,1)))*.25,1.); }`);
    this.mDown = mk({ t: { value: null }, px: { value: new THREE.Vector2() } }, `varying vec2 vUv; uniform sampler2D t; uniform vec2 px;
      void main(){ vec3 c=texture2D(t,vUv).rgb*4.; c+=texture2D(t,vUv+vec2(-1,-1)*px).rgb+texture2D(t,vUv+vec2(1,-1)*px).rgb+texture2D(t,vUv+vec2(-1,1)*px).rgb+texture2D(t,vUv+px).rgb; gl_FragColor=vec4(c/8.,1.); }`);
    this.mUp = mk({ t: { value: null }, t2: { value: null }, px: { value: new THREE.Vector2() }, k: { value: .8 } }, `varying vec2 vUv; uniform sampler2D t,t2; uniform vec2 px; uniform float k;
      void main(){ vec3 c=texture2D(t,vUv+vec2(-1,0)*px).rgb+texture2D(t,vUv+vec2(1,0)*px).rgb+texture2D(t,vUv+vec2(0,-1)*px).rgb+texture2D(t,vUv+vec2(0,1)*px).rgb;
      c=c*2.+texture2D(t,vUv+vec2(-1,-1)*px*.7).rgb+texture2D(t,vUv+px*.7).rgb+texture2D(t,vUv+vec2(1,-1)*px*.7).rgb+texture2D(t,vUv+vec2(-1,1)*px*.7).rgb; gl_FragColor=vec4(c/12.*k+texture2D(t2,vUv).rgb,1.); }`);
    this.cu = { t: { value: null }, b: { value: null }, uB: { value: 1 }, uAsp: { value: 2 }, uT: { value: 0 }, uH: { value: 400 }, uFlash: { value: 0 }, uFlashCol: { value: null }, uInv: { value: 0 }, uSpeed: { value: 0 }, uSpeedCol: { value: null }, uC: { value: new THREE.Vector2() }, uRad: { value: 0 }, uChr: { value: 0 }, uVig: { value: 0 }, uFade: { value: 0 }, uFadeCol: { value: null }, uSat: { value: 1 }, uCon: { value: 1 }, uTone: { value: 0 }, uTint: { value: null }, uInk: { value: null }, uPaper: { value: null }, uGr1: { value: new THREE.Color(1, 1, 1) }, uGr2: { value: new THREE.Color(1, 1, 1) } }; this.grade = this.cu;
    this.mComp = mk(this.cu, `varying vec2 vUv; uniform sampler2D t,b; uniform float uB,uAsp,uT,uH,uFlash,uInv,uSpeed,uRad,uChr,uVig,uFade,uSat,uCon,uTone; uniform vec3 uFlashCol,uSpeedCol,uFadeCol,uTint,uInk,uPaper,uGr1,uGr2; uniform vec2 uC;
      float h(float n){ return fract(sin(n*127.1)*43758.5453); }
      void main(){
        vec2 uv=vUv; vec2 d=uv-uC; vec3 c;
        if(uRad>.002){ c=vec3(0.); for(int i=0;i<8;i++){ float k=1.-uRad*float(i)/7.*.22; vec2 q=uC+d*k; vec2 o=d*uChr*.03; c+=vec3(texture2D(t,q+o).r,texture2D(t,q).g,texture2D(t,q-o).b); } c/=8.; }
        else if(uChr>.002){ vec2 o=d*uChr*.03; c=vec3(texture2D(t,uv+o).r,texture2D(t,uv).g,texture2D(t,uv-o).b); }
        else c=texture2D(t,uv).rgb;
        c=min(c,vec3(3.))*.945+texture2D(b,uv).rgb*uB; // voile lumineux du dessin animé
        float mx=max(c.r,max(c.g,c.b)); if(mx>1.) c=mix(c/mx,vec3(1.),clamp((mx-1.)*.42,0.,1.)); // hautes lumières : la teinte tient, puis vire au blanc
        float l=dot(c,vec3(.3,.59,.11)); c=mix(vec3(l),c,uSat); c=(c-.5)*uCon+.5; c*=mix(uGr1,uGr2,smoothstep(.05,.8,l)); c*=uTint;
        vec2 a=d*vec2(uAsp,1.); float r=length(a);
        if(uSpeed>.01){ float an=atan(a.y,a.x)*18.; float f=floor(uT*14.); float i1=floor(an), n=h(i1+f*17.3); float w=abs(fract(an)-.5); 
          float an2=atan(a.y,a.x)*41.; float n2=h(floor(an2)+f*31.7+9.), w2=abs(fract(an2)-.5);
          float L=step(1.-uSpeed*.55,n)*smoothstep(.5,.0,w/(.25+r*.35))*smoothstep(.34+n*.35,.95+n*.2,r) + step(1.-uSpeed*.5,n2)*smoothstep(.5,.1,w2/(.2+r*.3))*smoothstep(.5+n2*.3,1.05,r)*.7;
          c=mix(c,uSpeedCol,clamp(L*uSpeed*1.1,0.,.92)); }
        float v=smoothstep(.55,1.25,r); c*=1.-v*uVig;
        if(uTone>.01){ vec2 g=vec2(gl_FragCoord.x+gl_FragCoord.y,gl_FragCoord.x-gl_FragCoord.y)/(uH*.0105); vec2 q=fract(g)-.5; float k=smoothstep(.35,1.25,r)*uTone; float dt=smoothstep(.06,-.06,length(q)-k*.62); c=mix(c,c*vec3(.42,.42,.62),dt*.55); }
        if(uInv>.01){ float s=smoothstep(.44,.52,l*1.05); vec3 k=mix(uPaper,uInk,s); c=mix(c,k,uInv); }
        c=mix(c,uFlashCol,uFlash); c=mix(c,uFadeCol,uFade);
        gl_FragColor=vec4(c,1.); }`);
  }
  resize(w, h) {
    this.w = w; this.h = h; const dpr = Math.min(this.maxDpr, globalThis.devicePixelRatio || 1) * this.scale;
    const W = Math.max(2, Math.round(w * dpr)), H = Math.max(2, Math.round(h * dpr)); if (W === this.W && H === this.H) return;
    this.W = W; this.H = H; this.r.setPixelRatio(1); this.r.setSize(W, H, false); G.uRes.value.set(W, H);
    this.camera.aspect = W / H; this.camera.updateProjectionMatrix();
    this.rt?.dispose(); this.chain?.forEach(t => t.dispose()); this.ups?.forEach(t => t.dispose());
    const o = { type: THREE.HalfFloatType, depthBuffer: false, minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter };
    this.rt = new THREE.WebGLRenderTarget(W, H, { ...o, depthBuffer: true, samples: this.samples ?? 4 });
    this.chain = []; this.ups = []; let a = W >> 1, b = H >> 1;
    for (let i = 0; i < 5; i++) { this.chain.push(new THREE.WebGLRenderTarget(Math.max(2, a), Math.max(2, b), o)); if (i < 4) this.ups.push(new THREE.WebGLRenderTarget(Math.max(2, a), Math.max(2, b), o)); a >>= 1; b >>= 1; }
  }
  _pass(m, target) { this.qm.material = m; this.r.setRenderTarget(target); this.r.render(this.qs, this.qc); }
  render() {
    const r = this.r, s = this.scene; r.info.reset(); G.uNuage.value.set(this.nuages, G.uTime.value * .05, G.uSun.value.x / Math.max(.2, G.uSun.value.y), G.uSun.value.z / Math.max(.2, G.uSun.value.y));
    // carte d'ombres centrée sur l'action
    if (G.uShadowOn.value) {
      const c = this.shadowCam, z = this.shadowSize, L = G.uSun.value; c.left = c.bottom = -z; c.right = c.top = z;
      const texel = 2 * z / SHADOW_RES, f = _f.copy(this.shadowFocus); _r.crossVectors(_up, L).normalize(); _u.crossVectors(L, _r); f.addScaledVector(_r, -(f.dot(_r) % texel)).addScaledVector(_u, -(f.dot(_u) % texel)); // calée sur la grille : les ombres ne grouillent pas
      c.position.set(f.x + L.x * 60, f.y + L.y * 60, f.z + L.z * 60); c.lookAt(f); c.updateMatrixWorld(); c.updateProjectionMatrix();
      G.uShadowMat.value.multiplyMatrices(c.projectionMatrix, c.matrixWorldInverse);
      const bg = s.background; s.background = null; s.overrideMaterial = this.depthMat; r.setRenderTarget(this.shadowRT); r.setClearColor(0xffffff, 1); r.clear(); r.render(s, c); s.overrideMaterial = null; s.background = bg;
    }
    this.reflet?.rend(r, s, this.camera, this.W, this.H);
    r.setRenderTarget(this.rt); r.setClearColor(0x000000, 1); r.clear(); r.render(s, this.camera);
    const px = m => t => m.uniforms.px.value.set(1 / t.width, 1 / t.height); const C = this.chain, U = this.ups;
    this.mBright.uniforms.t.value = this.rt.texture; this.mBright.uniforms.th.value = this.bloomTh; px(this.mBright)(this.rt); this._pass(this.mBright, C[0]);
    for (let i = 1; i < 5; i++) { this.mDown.uniforms.t.value = C[i - 1].texture; px(this.mDown)(C[i - 1]); this._pass(this.mDown, C[i]); }
    let t = C[4]; for (let i = 3; i >= 0; i--) { this.mUp.uniforms.t.value = t.texture; this.mUp.uniforms.t2.value = C[i].texture; px(this.mUp)(t); this._pass(this.mUp, U[i]); t = U[i]; }
    const u = this.cu, f = this.fx; u.t.value = this.rt.texture; u.b.value = U[0].texture; u.uB.value = this.bloom; u.uAsp.value = this.W / this.H; u.uH.value = this.H; u.uT.value = G.uTime.value;
    u.uFlash.value = f.flash; u.uFlashCol.value = f.flashCol; u.uInv.value = f.invert; u.uSpeed.value = f.speed; u.uSpeedCol.value = f.speedCol; u.uC.value.set(f.cx, f.cy); u.uRad.value = f.radial; u.uChr.value = f.chroma; u.uVig.value = f.vig; u.uFade.value = f.fade; u.uFadeCol.value = f.fadeCol; u.uSat.value = f.sat; u.uCon.value = f.con; u.uTone.value = f.tone; u.uTint.value = f.tint; u.uInk.value = f.ink; u.uPaper.value = f.paper;
    this._pass(this.mComp, null);
  }
  resetFx() { Object.assign(this.fx, { flash: 0, invert: 0, speed: 0, cx: .5, cy: .5, radial: 0, chroma: 0, vig: .25, fade: 0, sat: 1.06, con: 1.05, tone: 0 }); this.fx.tint.set(1, 1, 1); this.fx.speedCol.set(1, 1, 1); this.fx.flashCol.set(1, 1, 1); this.fx.fadeCol.set(0, 0, 0); }
}
export const shadowDefines = { SHADOW_RES };
