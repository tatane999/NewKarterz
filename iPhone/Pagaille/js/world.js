// Îles : relief, sentiers, étangs, végétation instanciée, base (nuages / mer / brume / lave), ciel, faune.
import { THREE, U, G, Props, Horde, Tri, custom, toon } from './gfx.js';
import { CLIPS } from './anim.js';

export const TAU = Math.PI * 2, rnd = (a = 1, b) => b === undefined ? Math.random() * a : a + Math.random() * (b - a), pick = a => a[Math.floor(Math.random() * a.length)], clamp = (v, a, b) => v < a ? a : v > b ? b : v, lerp = (a, b, t) => a + (b - a) * t, sstep = (a, b, x) => { x = clamp((x - a) / (b - a), 0, 1); return x * x * (3 - 2 * x); };
const C = h => new THREE.Color(h), SZ = 256, EXT = 40; // carte de sol : 80 m de côté
export const NTEL = 12;
export const TEL = { uTelA: { value: Array.from({ length: NTEL }, () => new THREE.Vector4(0, 0, 0, 0)) }, uTelB: { value: Array.from({ length: NTEL }, () => new THREE.Vector4(0, 0, 0, 0)) } };

const cpuNoise = (x, y, ch) => { const t = U.uNoise.value.image, n = t.width, d = t.data; x = (x - Math.floor(x)) * n - .5; y = (y - Math.floor(y)) * n - .5; const X = Math.floor(x), Y = Math.floor(y), u = x - X, v = y - Y, q = (a, b) => d[(((b + n) % n) * n + (a + n) % n) * 4 + ch] / 255; return (q(X, Y) * (1 - u) + q(X + 1, Y) * u) * (1 - v) + (q(X, Y + 1) * (1 - u) + q(X + 1, Y + 1) * u) * v; };

export class World {
  constructor(gfx, biome, q = 2) {
    this.g = gfx; this.b = biome; this.q = q; this.root = new THREE.Group(); gfx.scene.add(this.root); this.t = 0; this.obst = []; this.tick = []; this.disp = []; this.tris = []; this.spots = { jarre: [], pasteque: [], tramp: [] };
    this.R = biome.R; const s = this.seed = rnd(100); this.ph = [rnd(TAU), rnd(TAU), rnd(TAU)];
    this.light(); this.layout(); this.ground(); this.baseSea(); this.sky(); this.plants(); this.life();
  }
  light() {
    const L = this.b.light; U.uSun.value.set(...L.sun).normalize(); U.uSunCol.value.set(...L.sunCol); U.uSky.value.set(...L.sky); U.uGnd.value.set(...L.gnd); U.uRim.value.set(...L.rim); U.uHor.value.set(L.hor); U.uZen.value.set(L.zen); U.uFog.value.set(...L.fog); U.uNight.value = L.night;
    const f = this.g.fx; f.uBloom.value = L.bloom; f.uVig.value = L.vig[0]; f.uVigC.value.set(L.vig[1]); this.g.r.setClearColor(L.hor, 1);
  }
  edge(a) { const p = this.ph; return this.R * (1 + .055 * Math.sin(2 * a + p[0]) + .045 * Math.sin(3 * a + p[1]) + .028 * Math.sin(5 * a + p[2])); }
  // hauteur du sol (sert aussi au jeu)
  h(x, z) { const s = this.seed, r = Math.hypot(x, z), e = this.R; let y = (Math.sin(x * .21 + s) * Math.cos(z * .19 + s * 1.7) + .5 * Math.sin(x * .47 + z * .33 + s)) * .3 * sstep(3, 9, r) * (1 - sstep(e * .8, e, r)); const p = this.pondD(x, z); return y - sstep(.6, -1.3, p) * .62 - (p < 1.2 ? y * sstep(1.2, 0, p) : 0); }
  pondD(x, z) { let d = 99; for (const p of this.ponds) { const dx = x - p.x, dz = z - p.z, a = Math.atan2(dz, dx); d = Math.min(d, Math.hypot(dx, dz) - p.r * (1 + .16 * Math.sin(a * 2 + p.s) + .1 * Math.sin(a * 3 + p.s * 2))); } return d; }
  pathD(x, z) { let d = 99; for (const P of this.paths) for (let i = 1; i < P.length; i++) { const a = P[i - 1], b = P[i], vx = b[0] - a[0], vz = b[1] - a[1], t = clamp(((x - a[0]) * vx + (z - a[1]) * vz) / (vx * vx + vz * vz), 0, 1); d = Math.min(d, Math.hypot(x - a[0] - vx * t, z - a[1] - vz * t)); } return Math.min(d - 1.15, Math.abs(Math.hypot(x, z) - 0) - 3.4); }
  inside(x, z, m = 1.2) { const r = Math.hypot(x, z); return r < this.edge(Math.atan2(z, x)) - m; }
  keep(o, m = 1.1) { const r = Math.hypot(o.x, o.z), e = this.edge(Math.atan2(o.z, o.x)) - m; if (r > e) { o.x *= e / r; o.z *= e / r; return true; } return false; }
  layout() {
    const R = this.R; this.ponds = []; this.paths = []; const n = 4, a0 = rnd(TAU);
    for (let i = 0; i < n; i++) { let a = a0 + i / n * TAU, P = [[0, 0]], w = rnd(-.5, .5); for (let r = 4; r < R * .95; r += 3) { a += w * .16; P.push([Math.cos(a) * r, Math.sin(a) * r]); if (rnd() < .3) w = rnd(-.6, .6); } this.paths.push(P); }
    { const P = [], r = R * .56, a1 = rnd(TAU); for (let i = 0; i <= 26; i++) { const a = a1 + i / 26 * TAU, q = r * (1 + .1 * Math.sin(a * 3)); P.push([Math.cos(a) * q, Math.sin(a) * q]); } this.paths.push(P); }
    for (let t = 0; t < 300 && this.ponds.length < 3; t++) { const a = rnd(TAU), r = rnd(9, R * .78), p = { x: Math.cos(a) * r, z: Math.sin(a) * r, r: rnd(2, 3.1), s: rnd(9) }; if (this.pathD(p.x, p.z) > p.r * .7 && this.ponds.every(o => Math.hypot(o.x - p.x, o.z - p.z) > 11)) this.ponds.push(p); }
    const d = new Uint8Array(SZ * SZ * 4); // r = sentier, g = étang, b = bord de l'île
    for (let j = 0; j < SZ; j++) for (let i = 0; i < SZ; i++) { const x = (i + .5) / SZ * EXT * 2 - EXT, z = (j + .5) / SZ * EXT * 2 - EXT, k = (j * SZ + i) * 4, f = v => clamp(.5 - v / 6, 0, 1) * 255; d[k] = f(this.pathD(x, z)); d[k + 1] = f(this.pondD(x, z)); d[k + 2] = clamp(.5 - (Math.hypot(x, z) - this.edge(Math.atan2(z, x))) / 24, 0, 1) * 255; d[k + 3] = 255; }
    const t = this.splat = new THREE.DataTexture(d, SZ, SZ, THREE.RGBAFormat); t.magFilter = t.minFilter = THREE.LinearFilter; t.needsUpdate = true; this.disp.push(t);
  }
  ground() {
    const b = this.b, S = b.sol, N = 44, M = 120, K = 12, pos = [], cl = [], idx = [];
    const depth = b.base === 'mer' ? 3 : b.base === 'lave' ? 4 : 11;
    for (let i = 0; i <= N + K; i++) for (let j = 0; j <= M; j++) {
      const a = j / M * TAU, e = this.edge(a), c = Math.cos(a), s = Math.sin(a);
      if (i <= N) { const r = e * Math.pow(i / N, .92); pos.push(c * r, this.h(c * r, s * r), s * r); cl.push(0); } else {
        const t = (i - N) / K, n = cpuNoise(a / TAU * 3, t * .7 + .3, 1) - .5, n2 = cpuNoise(a / TAU * 7, t * 1.3, 2) - .5; let r, y;
        if (b.base === 'mer') { r = e * (1 + t * .32); y = -.15 - t * depth * .7; } else if (b.base === 'lave') { r = e * (1.01 + t * .06 + n * .06); y = -t * depth; } else { r = e * (1.012 - Math.pow(t, 1.5) * .8 + n * .22 * t + n2 * .1); y = -Math.pow(t, .9) * depth - n * t * 2; }
        pos.push(c * r, y, s * r); cl.push(b.base === 'mer' ? 0 : 1);
      }
      if (i < N + K && j < M) { const q = i * (M + 1) + j; idx.push(q, q + 1, q + M + 1, q + 1, q + M + 2, q + M + 1); }
    }
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute('aCl', new THREE.Float32BufferAttribute(cl, 1)); g.setIndex(idx); g.computeVertexNormals();
    const m = this.gmat = custom(`attribute float aCl; varying vec3 vN,vW,vP; varying float vC; void main(){ vec4 w=modelMatrix*vec4(position,1.); vP=w.xyz; vN=normal; vC=aCl; setSh(w.xyz,normal); vW=bend(w.xyz); gl_Position=projectionMatrix*viewMatrix*vec4(vW,1.); }`, `
      varying vec3 vN,vW,vP; varying float vC; uniform sampler2D uSplat; uniform vec3 cA,cB,cC,cP1,cP2,cS,cF1,cF2,cG; uniform float uLava; uniform vec4 uTelA[${NTEL}],uTelB[${NTEL}];
      float ed(float v,float w){ float f=fwidth(v)*.8+w; return smoothstep(.5-f,.5+f,v); }
      void main(){ vec3 N=normalize(vN); vec2 p=vP.xz; vec4 s=texture2D(uSplat,p/${(EXT * 2).toFixed(1)}+.5); vec4 n=texture2D(uNoise,p*.045); vec4 m=texture2D(uNoise,p*.19+.37); vec4 f=texture2D(uNoise,p*.5);
       float ao=1.; vec3 c=mix(cA,cB,ed(n.r+(m.g-.5)*.16,.01)); c=mix(c,cC,ed(n.b*.55+m.r*.42+.02,.012)*.75); c*=.95+.1*f.g;
       float pa=s.r+(m.g-.5)*.09+(f.r-.5)*.03; float pk=ed(pa,.004); vec3 pc=mix(cP1,cP2,ed(m.b*.6+f.r*.4,.02)); pc*=1.-.18*smoothstep(.56,.5,pa); c=mix(c*(1.-.2*smoothstep(.44,.5,pa)),pc,pk);
       float po=s.g+(m.g-.5)*.05; c=mix(c,cS*(.95+.1*f.r),ed(po+.1,.006)); c=mix(c,cS*vec3(.55,.75,.8),smoothstep(.5,.72,s.g)); if(uLava>.5){ float g=smoothstep(.36,.5,po); c=mix(c,vec3(1.,.28,.05),g*.55); }
       if(vC>.01){ float y=vP.y; float a=atan(vP.z,vP.x)*6.; vec4 q=texture2D(uNoise,vec2(a*.16,y*.11)); vec3 k=mix(cF1,cF2,ed(fract(y*.28+q.r*.9)*.5+q.g*.4,.05)); k*=.72+.3*smoothstep(-8.,0.,y); float dr=ed(.5+(y+.55+q.b*1.3-.35)*.6,.01); c=mix(k,cB*.92,dr); if(uLava>.5) c+=vec3(1.,.25,.04)*smoothstep(-1.,-3.2,y)*.8; }
       vec3 o=shade(c,N,vW,ao,0.,0.,.0);
       if(uNight>.6){ float sp=smoothstep(.8,.86,f.b)*smoothstep(.55,.7,m.r); o+=sp*vec3(.1,.5,.5)*(.6+.4*sin(uTime*2.+n.r*30.)); }
       for(int i=0;i<${NTEL};i++){ vec4 A=uTelA[i],B=uTelB[i]; if(A.z<=0.) continue; vec2 d=p-A.xy; float k=0.; vec3 tc=vec3(1.,.16,.1);
         if(B.x<.5){ float L=length(d)/A.z; if(L<1.){ float pr=A.w; k=.22+.32*step(L,pr); k=max(k,.95*smoothstep(.9,.93,L)); k=max(k,.6*smoothstep(.05,.0,abs(L-pr))); } }
         else if(B.x<1.5){ vec2 u=vec2(dot(d,B.yz),dot(d,vec2(-B.z,B.y))); if(u.x>0.&&u.x<B.w&&abs(u.y)<A.z){ float pr=A.w*B.w; k=.22+.3*step(u.x,pr); float ch=fract((u.x-abs(u.y)*.8)/2.2-uTime*1.6); k+=.28*step(.6,ch); k=max(k,.9*step(A.z-.12,abs(u.y))); } }
         else { float L=length(d)/A.z; tc=vec3(B.y,B.z,B.w); if(L<1.) k=A.w*(.18+.75*smoothstep(.86,.95,L)+.25*step(.8,fract(atan(d.y,d.x)*1.2732+uTime*.6))*smoothstep(.7,.75,L)); }
         o=mix(o,tc*1.25,clamp(k,0.,1.)*.8); }
       gl_FragColor=vec4(fog(o,vW,vW),1.);
       #include <colorspace_fragment>
      }`, { uSplat: { value: this.splat }, cA: { value: C(S.a) }, cB: { value: C(S.b) }, cC: { value: C(S.c) }, cP1: { value: C(S.p1) }, cP2: { value: C(S.p2) }, cS: { value: C(S.sable) }, cF1: { value: C(S.f1) }, cF2: { value: C(S.f2) }, uLava: { value: b.base === 'lave' ? 1 : 0 }, ...TEL });
    const me = this.gmesh = new THREE.Mesh(g, m); me.frustumCulled = false; this.root.add(me);
    // étangs
    const wg = new THREE.CircleGeometry(1, 40).rotateX(-Math.PI / 2), lava = b.base === 'lave';
    const wm = this.water(lava ? 'lave' : 'etang'); for (const p of this.ponds) { const w = new THREE.Mesh(wg, wm); w.position.set(p.x, -.17, p.z); w.scale.setScalar(p.r * 1.35); w.renderOrder = 1; w.frustumCulled = false; this.root.add(w); }
  }
  water(kind) {
    const b = this.b; return custom(`varying vec3 vW,vP; void main(){ vec4 w=modelMatrix*vec4(position,1.); ${kind === 'mer' ? 'w.y+=sin(w.x*.35+uTime*1.1)*.09+cos(w.z*.4+uTime*.9)*.09;' : ''} vP=w.xyz; setSh(w.xyz,vec3(0.,1.,0.)); vW=bend(w.xyz); gl_Position=projectionMatrix*viewMatrix*vec4(vW,1.); }`, `
      varying vec3 vW,vP; uniform sampler2D uSplat; uniform vec3 c1,c2;
      void main(){ vec2 p=vP.xz; vec2 q=p/${(EXT * 2).toFixed(1)}+.5; vec4 s=texture2D(uSplat,clamp(q,0.,1.)); 
       ${kind === 'etang' || kind === 'lave' ? 'float e=(s.g-.5)*6.; if(e<-.35) discard;' : 'float e=(.5-s.b)*24.; if(q.x<0.||q.y<0.||q.x>1.||q.y>1.) e=12.;'}
       vec2 w1=vec2(uTime*.018,uTime*.011), w2=vec2(-uTime*.013,uTime*.017); float a=texture2D(uNoise,p*.06+w1).g, d=texture2D(uNoise,p*.075+w2).g; float k=abs(a-d); 
       ${kind.startsWith('lave') ? `
       float crust=smoothstep(.05,.3,k+(texture2D(uNoise,p*.02-w1*.5).r-.5)*.5); vec3 c=mix(c2*1.5,c1*1.15,smoothstep(0.,.16,k)); c=mix(c,vec3(.22,.05,.06),crust*.82*smoothstep(.2,1.4,abs(e))); c+=c2*smoothstep(.5,.0,e)*.9; gl_FragColor=vec4(fog(c,vW,vW),1.);` : `
       float shal=${kind === 'mer' ? 'smoothstep(9.,.3,e+(a-.5)*2.)' : 'smoothstep(1.6,.1,e)'}; vec3 c=mix(c1,c2,shal*.85); c*=mix(.72,1.,shadowAt()); c+=(c2*.35+.12)*smoothstep(.035,.012,k)*(.5+.5*shal); c*=.62+.5*dot(uSunCol+uSky,vec3(.4));
       float fo=e-.18-.16*sin(uTime*1.4+a*9.); float foam=smoothstep(.12,.05,abs(fo-.12))+smoothstep(.07,.03,abs(e-.95-.25*sin(uTime*.9+d*8.)))*step(.42,d); c=mix(c,vec3(.95,1.,1.)*mix(1.,.6,uNight),clamp(foam,0.,1.)*.85);
       float gl=smoothstep(.78,.82,texture2D(uNoise,p*.33+w1*4.).b*texture2D(uNoise,p*.27+w2*4.).b*1.75); c+=gl*.6*uSunCol; gl_FragColor=vec4(fog(c,vW,vW),${kind === 'mer' ? 'mix(.97,.62,smoothstep(3.,.2,e))' : '.8'});`}
       #include <colorspace_fragment>
      }`, { uSplat: { value: this.splat }, c1: { value: C(b.eau[0]) }, c2: { value: C(b.eau[1]) } }, { transparent: !kind.startsWith('lave'), depthWrite: kind.startsWith('lave') });
  }
  baseSea() {
    const b = this.b.base, add = (n, k, o, f) => { const p = new Props(n, k, { shadow: false, sway: 0, ...o }); p.begin(); for (let i = 0; i < k; i++) f(p, i); p.end(); this.root.add(p.grp); return p; };
    if (b === 'mer' || b === 'lave') { const g = new THREE.PlaneGeometry(420, 420, 60, 60).rotateX(-Math.PI / 2), m = new THREE.Mesh(g, this.water(b === 'mer' ? 'mer' : 'lavemer')); m.position.y = b === 'mer' ? -.75 : -2.1; m.frustumCulled = false; m.renderOrder = 1; this.root.add(m); }
    if (b === 'nuages' || b === 'brume') {
      const n = 70, cl = Array.from({ length: n }, (_, i) => ({ a: rnd(TAU), r: 26 + Math.pow(rnd(), .8) * 70, y: -5 - rnd(9), s: rnd(1.6, 3.6), v: rnd(.004, .012), k: i % 2 }));
      const ps = ['nuage1', 'nuage2'].map(k => { const p = new Props(k, n, { shadow: false, sway: 0, tint: b === 'brume' ? 0x7a78d8 : 0xffffff, rim: 1.2, dyn: 1 }); this.root.add(p.grp); return p; });
      const up = dt => { ps.forEach(p => p.begin()); for (const c of cl) { c.a += c.v * dt; ps[c.k].add(Math.cos(c.a) * c.r, c.y + Math.sin(this.t * .3 + c.r) * .3, Math.sin(c.a) * c.r, c.r, c.s); } ps.forEach(p => p.end()); }; up(0); let ac = 0; this.tick.push(dt => { ac += dt; if (ac > .05) { up(ac); ac = 0; } });
    }
    // lointain
    const far = b === 'mer' ? 5 : 9; const il = new Props('ilot', far, { shadow: false, tint: this.b.id === 'bois' ? 0x7a80d0 : this.b.id === 'volcan' ? 0xb07a70 : 0xffffff }), Is = Array.from({ length: far }, (_, i) => ({ a: -Math.PI / 2 + (i / far - .5) * 5.2 + rnd(.3), r: rnd(48, 85), y: b === 'mer' ? rnd(4, 12) : rnd(-7, 9), s: rnd(1.4, 3) }));
    this.root.add(il.grp); const iu = () => { il.begin(); Is.forEach((o, i) => il.add(Math.cos(o.a) * o.r, o.y + Math.sin(this.t * .4 + i * 2) * .8, Math.sin(o.a) * o.r, i, o.s)); il.end(); }; iu(); this.tick.push(iu);
    if (this.b.id === 'prairie' || this.b.id === 'lagon') { const mg = new Props('montgolfiere', 4, { shadow: false }); this.root.add(mg.grp); this.tick.push(() => { mg.begin(); for (let i = 0; i < 4; i++) { const a = i * 1.7 + this.t * .012; mg.add(Math.cos(a) * (42 + i * 7), 6 + i * 2.5 + Math.sin(this.t * .5 + i) * .7, Math.sin(a) * (42 + i * 7), a, 2 + i * .3); } mg.end(); }); }
    if (this.b.id === 'volcan') { add('volcan', 3, {}, (p, i) => p.add([-6, 52, -58][i], -4, [-74, -50, -40][i], i, [2.4, 1.5, 1.7][i])); }
  }
  sky() {
    const m = custom(`varying vec3 vD; void main(){ vD=normalize(position); vec4 p=projectionMatrix*mat4(mat3(viewMatrix))*vec4(position,1.); gl_Position=p.xyww; }`, `varying vec3 vD; void main(){ vec3 d=normalize(vD); vec3 c=skyAt(d.y); float sd=dot(d,normalize(vec3(uSun.x,uSun.y*.45,-abs(uSun.z)-.4)));
      vec3 sc=mix(vec3(1.,.93,.7),vec3(.85,.92,1.),uNight); c+=sc*(smoothstep(.9965,.9975,sd)*1.5+pow(max(sd,0.),24.)*.35+pow(max(sd,0.),5.)*.1);
      if(uNight>.5&&uNight<1.5){ vec2 q=d.xz/(abs(d.y)+.35); vec2 g=q*16., ig=floor(g), fg=fract(g)-.5; float h1=fract(sin(dot(ig,vec2(127.1,311.7)))*43758.5), h2=fract(h1*57.3), h3=fract(h1*131.7); float st=step(.72,h1)*smoothstep(.1*h3+.03,.0,length(fg-vec2(h2-.5,h3-.5)*.7)); c+=st*1.6*(.6+.4*sin(uTime*3.*h2+h1*60.))*smoothstep(0.,.2,d.y); float au=texture2D(uNoise,vec2(atan(d.z,d.x)*.35+uTime*.008,uTime*.01)).r; c+=vec3(.1,.8,.6)*smoothstep(.06,.0,abs(d.y-.32-au*.35))*.35*au+vec3(.5,.2,.9)*smoothstep(.12,.0,abs(d.y-.42-au*.35))*.25*au; }
      if(d.y>0.){ vec2 q=d.xz/(d.y+.22); float a=texture2D(uNoise,q*.09+uTime*.0016).r*.65+texture2D(uNoise,q*.23-uTime*.001).g*.4; float k=smoothstep(.56,.6,a)*smoothstep(.02,.18,d.y); vec3 cc=mix(uHor*1.05,vec3(1.),.6)*(1.-uNight*.65); cc=mix(cc*.86,cc,smoothstep(.6,.72,a)); c=mix(c,cc,k*.8*(1.-uNight*.6)); }
      gl_FragColor=vec4(c,1.);
      #include <colorspace_fragment>
      }`, {}, { side: THREE.BackSide, depthWrite: false }); m.lights = true; const s = new THREE.Mesh(new THREE.SphereGeometry(200, 32, 20), m); s.frustumCulled = false; s.renderOrder = -1; this.root.add(s);
  }
  free(x, z, r) { return this.obst.every(o => Math.hypot(o.x - x, o.z - z) > o.r + r) && Object.values(this.spots).every(l => l.every(o => Math.hypot(o.x - x, o.z - z) > 1.6 + r)); }
  spot(r0, r1, m, tries = 60) { for (let i = 0; i < tries; i++) { const a = rnd(TAU), r = Math.sqrt(rnd(r0 * r0, r1 * r1)), x = Math.cos(a) * r, z = Math.sin(a) * r; if (this.inside(x, z, m + .4) && this.pathD(x, z) > m && this.pondD(x, z) > m && this.free(x, z, m)) return { x, z }; } return null; }
  plants() {
    const b = this.b, R = this.R, lists = {}, put = (n, x, z, s, ry = rnd(TAU), dy = 0) => (lists[n] ||= []).push([x, z, s, ry, dy]);
    if (b.id === 'prairie') { const s = this.spot(R * .5, R * .72, 2.4, 400) || { x: 12, z: -12 }; put('moulin', s.x, s.z, 1.25, .2, -.05); this.obst.push({ x: s.x, z: s.z, r: 1.55 }); const w = new Props('ailes', 1, { sway: 0, dyn: 1 }); this.root.add(w.grp); this.tick.push(() => { w.begin(); w.add(s.x + Math.sin(.2) * 1.6, this.h(s.x, s.z) + 3.75, s.z + Math.cos(.2) * 1.6, .2, 1.25, 0, this.t * .8); w.end(); }); }
    for (let i = 0; i < 9; i++) { const s = this.spot(6, R * .85, 1); if (s) this.spots.jarre.push(s); } for (let i = 0; i < 7; i++) { const s = this.spot(6, R * .85, 1); if (s) this.spots.pasteque.push(s); } for (let i = 0; i < 4; i++) { const s = this.spot(8, R * .8, 1.2); if (s) this.spots.tramp.push(s); }
    for (let i = 0; i < 46; i++) { const s = this.spot(R * .8, R * 1.05, .75, 30); if (s) { const n = pick(b.arbres), k = rnd(.95, 1.5); put(n, s.x, s.z, k); this.obst.push({ x: s.x, z: s.z, r: .5 * k }); } }
    for (let i = 0; i < 8; i++) { const s = this.spot(8, R * .78, 1.5, 40); if (s) { const n = pick(b.arbres), k = rnd(.85, 1.2); put(n, s.x, s.z, k); this.obst.push({ x: s.x, z: s.z, r: .5 * k }); } }
    for (let i = 0; i < 15; i++) { const s = this.spot(7, R * .95, 1.2, 40); if (s) { const n = pick(b.gros), k = rnd(.8, 1.25); put(n, s.x, s.z, k, rnd(TAU), -.05); this.obst.push({ x: s.x, z: s.z, r: (n === 'parasol' || n === 'lanterne' ? .25 : .72) * k }); } }
    if (b.id === 'prairie') for (const P of this.paths.slice(0, 3)) for (let i = 2; i < P.length - 2; i += 1) if (rnd() < .4) { const a = P[i], c = P[i + 1], d = Math.atan2(c[1] - a[1], c[0] - a[0]), x = a[0] - Math.sin(d) * 1.75, z = a[1] + Math.cos(d) * 1.75; if (this.free(x, z, .4) && this.pondD(x, z) > .5) put('cloture', x, z, .85, -d); }
    for (const [n, k] of b.petits) { let left = k; while (left > 0) { const c = this.spot(3, R * .98, .1, 20); if (!c) break; const m = Math.min(left, n.startsWith('buis') || n.startsWith('cristal') ? 1 : 3 + Math.floor(rnd(6))); left -= m; for (let i = 0; i < m; i++) { const x = c.x + (m > 1 ? rnd(-1.5, 1.5) : 0), z = c.z + (m > 1 ? rnd(-1.5, 1.5) : 0); if (this.inside(x, z, .6) && this.pathD(x, z) > .2 && this.pondD(x, z) > .25) put(n, x, z, (n.startsWith('fleur') || n === 'tulipe' ? rnd(1.1, 1.8) : rnd(.7, 1.15)) * (n === 'cristalfeu' ? .6 : 1)); } } }
    for (const p of this.ponds) for (let i = 0; i < 9; i++) { const a = rnd(TAU), r = p.r * rnd(1.15, 1.5), x = p.x + Math.cos(a) * r, z = p.z + Math.sin(a) * r; if (this.inside(x, z, .5) && this.pondD(x, z) > .1) put(b.id === 'volcan' ? 'cristalfeu' : pick(['fougere', 'rocher1']), x, z, rnd(.25, .5)); }
    const small = new Set(b.petits.map(p => p[0]));
    for (const n in lists) { const L = lists[n], big = !small.has(n) || n === 'cristalfeu', p = new Props(n, L.length, { fade: big, sway: n.startsWith('fleur') || n === 'tulipe' || n === 'fougere' ? .16 : .1, tread: small.has(n) && !n.startsWith('buis') && !n.startsWith('cristal'), shadow: big || n.startsWith('buis') || n === 'champi1', outline: big && this.q > 1, rim: .7 }); p.begin(); for (const [x, z, s, ry, dy] of L) p.add(x, this.h(x, z) + dy - .03, z, ry, s); p.end(); this.root.add(p.grp); const m = G[n]; this.tris.push([new Tri(p.im, Math.max(m.mx[1], m.mx[0] - m.mn[0], m.mx[2] - m.mn[2]) * .62), p.ol, big ? 2.6 : .4]); }
    this.grass();
  }
  grass() {
    const b = this.b, [c0, c1, dens] = b.herbe, n = Math.floor([1800, 3200, 5200][Math.min(2, this.q)] * Math.min(1, dens)), pos = [], nor = [], col = [], mat = [], idx = [], lo = C(c0).convertLinearToSRGB(), hi = C(c1).convertLinearToSRGB();
    for (let k = 0; k < 6; k++) { const a = k / 6 * TAU + k, r = k ? .12 + .05 * (k % 3) : 0, x = Math.cos(a) * r, z = Math.sin(a) * r, h = .26 + .14 * ((k * 7) % 5) / 5, w = .042, d = a * 2.3, wx = Math.cos(d) * w, wz = Math.sin(d) * w, lx = Math.cos(a) * h * .35, lz = Math.sin(a) * h * .35, o = pos.length / 3; [[-1, 0, 0], [1, 0, 0], [-.75, .5, .3], [.75, .5, .3], [0, 1, 1]].forEach(([u, v, l]) => { pos.push(x + wx * u + lx * l, h * v - .02, z + wz * u + lz * l); nor.push(0, 1, 0); const c = lo.clone().lerp(hi, v * v * .9 + v * .1); col.push(c.r, c.g, c.b, 0); mat.push(0, v * .5, .72 + v * .28, 0); }); idx.push(o, o + 1, o + 2, o + 1, o + 3, o + 2, o + 2, o + 3, o + 4); }
    const g = new THREE.BufferGeometry(), F = (a, k) => new THREE.Float32BufferAttribute(a, k); g.setAttribute('position', F(pos, 3)); g.setAttribute('normal', F(nor, 3)); g.setAttribute('aCol', F(col, 4)); g.setAttribute('aMat', F(mat, 4)); g.setIndex(idx); this.disp.push(g);
    const m = toon({ TREAD: 1, sway: .22, rim: 0 }); m.side = THREE.DoubleSide; const im = new THREE.InstancedMesh(g, m, n), o = new THREE.Object3D(); im.frustumCulled = false; im.instanceColor = new THREE.InstancedBufferAttribute(new Float32Array(n * 3), 3); let i = 0;
    for (let t = 0; t < n * 8 && i < n; t++) { const a = rnd(TAU), r = Math.sqrt(rnd()) * this.R * 1.03, x = Math.cos(a) * r, z = Math.sin(a) * r; if (!this.inside(x, z, .25)) continue; const pd = this.pathD(x, z), wd = this.pondD(x, z); if (pd < .12 || wd < .3) continue; const nn = cpuNoise(x * .045, z * .045, 2); if (nn < .42 && rnd() < .6) continue; const k = rnd(.75, 1.35) * (pd < .5 ? .7 : 1); o.position.set(x, this.h(x, z), z); o.rotation.y = rnd(TAU); o.scale.set(k, k * rnd(.8, 1.3), k); o.updateMatrix(); im.setMatrixAt(i, o.matrix); const q = .86 + nn * .28; im.instanceColor.setXYZ(i, q * rnd(.94, 1.06), q, q * .96); i++; }
    im.count = i; this.root.add(im); this.tris.push([new Tri(im, .5, i), null, .3]);
  }
  life() { // animaux, papillons, oiseaux
    const b = this.b; this.animals = [];
    for (const n of b.animaux) { const k = n === 'mouton' ? 5 : 6, H = new Horde(n, CLIPS[n], k); this.root.add(H.grp); for (let i = 0; i < k; i++) { const s = this.spot(6, this.R * .9, .5) || { x: 5, z: 5 }; this.animals.push({ n, H, x: s.x, z: s.z, a: rnd(TAU), t: rnd(9), w: rnd(4), go: 0, fear: 0, s: n === 'mouton' ? rnd(.9, 1.1) : rnd(1, 1.3) }); } }
    const mk = (geoF, n, cols) => { const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(geoF, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(geoF.map((_, i) => i % 3 === 1 ? 1 : 0), 3)); const k = geoF.length / 3; g.setAttribute('aCol', new THREE.Float32BufferAttribute(Array.from({ length: k * 4 }, (_, i) => i % 4 === 3 ? .25 : 1), 4)); g.setAttribute('aMat', new THREE.Float32BufferAttribute(Array.from({ length: k * 4 }, (_, i) => i % 4 === 2 ? 1 : 0), 4)); const m = toon({ rim: 0 }); m.side = THREE.DoubleSide; const im = new THREE.InstancedMesh(g, m, n * 2); im.frustumCulled = false; im.instanceColor = new THREE.InstancedBufferAttribute(new Float32Array(n * 6), 3); for (let i = 0; i < n * 2; i++) { const c = C(cols[(i >> 1) % cols.length]); im.instanceColor.setXYZ(i, c.r, c.g, c.b); } this.root.add(im); return im; };
    const O = new THREE.Object3D(), Q = new THREE.Object3D(); O.add(Q); const wing = (im, i, x, y, z, ry, f, s) => { O.position.set(x, y, z); O.rotation.y = ry; O.scale.setScalar(s); O.updateMatrix(); for (let k = 0; k < 2; k++) { Q.rotation.z = k ? -f : f; Q.scale.x = k ? -1 : 1; Q.updateMatrix(); Q.matrixWorld.multiplyMatrices(O.matrix, Q.matrix); im.setMatrixAt(i * 2 + k, Q.matrixWorld); } im.instanceMatrix.needsUpdate = true; };
    if (b.papillons) { const n = b.papillons, im = mk([0, 0, -.05, .16, 0, -.2, .17, 0, .03, 0, 0, -.05, .17, 0, .03, 0, 0, .06, 0, 0, .02, .12, 0, .06, .09, 0, .17], n, b.id === 'bois' ? [0x7af0ff, 0xc79aff, 0x9affc8] : [0xff8ac0, 0xffd23c, 0x7ac8ff, 0xffffff, 0xff9a4a]), L = Array.from({ length: n }, () => { const s = this.spot(3, this.R * .9, .1) || { x: 3, z: 3 }; return { ...s, p: rnd(9) }; }); this.tick.push(() => L.forEach((o, i) => { const t = this.t * .7 + o.p, x = o.x + Math.sin(t) * 1.7 + Math.sin(t * 2.7) * .4, z = o.z + Math.cos(t * .8) * 1.7; wing(im, i, x, this.h(x, z) + .9 + Math.sin(t * 2.3) * .4, z, t * 1.3, .3 + Math.abs(Math.sin(this.t * 14 + o.p)) * 1.1, 1.5); })); }
    if (b.oiseaux) { const n = b.oiseaux, im = mk([0, 0, -.12, .75, .1, .1, 0, 0, .22], n, [0xffffff, 0xeef4ff]); im.castShadow = false; this.tick.push(() => { for (let i = 0; i < n; i++) { const g = i % 2 ? 1 : 0, a = this.t * (.1 + g * .03) + g * 3, r = 17 + g * 9, k = Math.floor(i / 2), s = (k % 2 ? 1 : -1) * Math.ceil(k / 2), a2 = a - Math.abs(s) * .05; wing(im, i, Math.cos(a2) * (r + s * 1.1), 7.5 + g * 3 + Math.sin(this.t + i) * .3, Math.sin(a2) * (r + s * 1.1), -a2 + Math.PI, .15 + Math.sin(this.t * 7 + i) * .5 * (Math.sin(this.t * .5 + i * .3) > -.2 ? 1 : .15), 1); } }); }
  }
  // ne garde que le décor visible ; appelé toutes les quelques images
  trie(cam, f, curve) { for (const [t, ol, m] of this.tris) { const k = t.maj(cam, m, f.x, f.z, curve); t.im.visible = k > 0; if (ol) { ol.count = k; ol.visible = k > 0; } } }
  update(dt, px, pz) {
    this.t += dt; for (const f of this.tick) f(dt);
    const Hs = new Set(this.animals.map(a => a.H)); Hs.forEach(h => h.begin());
    for (const a of this.animals) {
      const dx = a.x - px, dz = a.z - pz, d = Math.hypot(dx, dz); if (d < 3) { a.fear = 1.2; a.a = Math.atan2(dx, dz) + rnd(-.4, .4); } a.fear -= dt; a.w -= dt; if (a.w < 0) { a.go = !a.go; a.w = a.go ? rnd(1, 2.5) : rnd(1, 4); if (a.go) a.a += rnd(-1.6, 1.6); }
      const v = a.fear > 0 ? 4.4 : a.go ? .9 : 0; a.x += Math.sin(a.a) * v * dt; a.z += Math.cos(a.a) * v * dt; if (this.keep(a, 1) || this.pondD(a.x, a.z) < .2) { a.a += Math.PI * .7; a.x += Math.sin(a.a) * .1; a.z += Math.cos(a.a) * .1; } for (const o of this.obst) { const ex = a.x - o.x, ez = a.z - o.z, l = Math.hypot(ex, ez), m = o.r + .3; if (l < m && l > .01) { a.x = o.x + ex / l * m; a.z = o.z + ez / l * m; } }
      a.ra = a.ra === undefined ? a.a : a.ra + Math.atan2(Math.sin(a.a - a.ra), Math.cos(a.a - a.ra)) * Math.min(1, dt * 9); a.t += dt * (v > 2 ? 3.2 : v ? 1.5 : .6); a.H.add(a.x, this.h(a.x, a.z), a.z, a.ra, a.s, a.s, a.s, v ? 'go' : 'idle', a.t);
    }
    Hs.forEach(h => h.end());
  }
  dispose() { this.root.removeFromParent(); this.root.traverse(o => { if (o.isMesh) { const shared = Object.values(G).some(m => m.geo === o.geometry); if (!shared) o.geometry.dispose(); o.material.dispose(); o.customDepthMaterial?.dispose(); o.dispose?.(); if (o.material.uniforms?.uBones?.value) o.material.uniforms.uBones.value.dispose(); } }); this.disp.forEach(d => d.dispose()); }
}
