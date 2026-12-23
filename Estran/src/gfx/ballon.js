// Le ballon : icosaèdre tronqué calculé au pixel (douze pentagones sombres, vingt hexagones blancs cousus), ombrage de dessin animé et contour.
import * as THREE from 'three'; import { G, shadowDefines, LAYER_CAST } from './core.js'; import { COMMUN } from '../chars/matieres.js';
const VS = /* glsl */`varying vec3 vL,vN,vW; uniform float uW; void main(){ vL=position; vec4 w=modelMatrix*vec4(position,1.); vW=w.xyz; vN=normalize(mat3(modelMatrix)*normal); vec4 p=projectionMatrix*viewMatrix*w;
  if(uW>0.){ vec2 d=normalize((projectionMatrix*viewMatrix*vec4(vN,0.)).xy*vec2(uRes.x/uRes.y,1.)+1e-6); float k=clamp(.0022*projectionMatrix[1][1]/p.w,.0011,.0060)*uW; p.xy+=d*vec2(uRes.y/uRes.x,1.)*k*p.w; p.z+=.0003*p.w; } gl_Position=p; }`;
const FS = /* glsl */`varying vec3 vL,vN,vW; ${COMMUN}
const float PH=1.6180340;
void main(){ vec3 d=normalize(vL), a=abs(d); // symétries de l'icosaèdre : trois familles de sommets, quatre de faces
  float p1=dot(a,normalize(vec3(0.,1.,PH))), p2=dot(a,normalize(vec3(1.,PH,0.))), p3=dot(a,normalize(vec3(PH,0.,1.))), p=max(p1,max(p2,p3));
  float h0=dot(a,vec3(.57735)), h1=dot(a,normalize(vec3(0.,1./PH,PH).yxz.zyx)), h2, h3; h1=dot(a,normalize(vec3(1./PH,0.,PH))); h2=dot(a,normalize(vec3(PH,1./PH,0.))); h3=dot(a,normalize(vec3(0.,PH,1./PH)));
  float m1=max(h0,h1), m2=min(h0,h1); if(h2>m1){ m2=m1; m1=h2; } else m2=max(m2,h2); if(h3>m1){ m2=m1; m1=h3; } else m2=max(m2,h3);
  // l'autre côté de chaque plan de symétrie compte aussi : arêtes entre deux hexagones jumeaux
  vec3 b=a; float jx=dot(vec3(-a.x,a.y,a.z),normalize(vec3(1./PH,0.,PH))), jy=dot(vec3(a.x,-a.y,a.z),normalize(vec3(PH,1./PH,0.))), jz=dot(vec3(a.x,a.y,-a.z),normalize(vec3(0.,PH,1./PH))); if(m1-h1<1e-4) m2=max(m2,jx); if(m1-h2<1e-4) m2=max(m2,jy); if(m1-h3<1e-4) m2=max(m2,jz);
  float e=(p-.0)*.99-m1*1.0+.0215-.0215, pe=p-m1-.0060, f=fwidth(pe)+1e-5; float pen=smoothstep(-f,f,pe-.0); float c1=abs(pe), c2=(m1-m2); float w=.0052; float cou=max(smoothstep(w+f,w-f*.3,c1),(1.-pen)*smoothstep(w+f,w-f*.3,c2)); float creux=max(smoothstep(.030,.0,c1),(1.-pen)*smoothstep(.026,.0,c2));
  vec3 N=normalize(vN), V=normalize(cameraPosition-vW), L=uSun; vec3 col=mix(vec3(.985,.975,.955),vec3(.105,.115,.165),pen); float h=dot(N,L)*.5+.5-creux*.05; float sf=ombreF(vW+N*.04,.0016); float lit=smoothstep(.49,.52,h)*smoothstep(.3,.7,sf);
  vec3 sh=col*mix(vec3(.66,.68,.86),vec3(.60,.62,.90),pen)*mix(1.,.86,smoothstep(.30,.10,h)); vec3 li=col*mix(vec3(1.),uSunCol,.38)*1.03; vec3 c=mix(sh,li,lit); c*=mix(1.,.90,creux*(1.-pen)); c=mix(c,vec3(.12,.12,.20),cou*(pen>.5?.35:.72));
  c+=vec3(1.,.98,.92)*smoothstep(.972,.982,dot(N,normalize(L+V)))*lit*(pen>.5?.55:.22); float fr=1.-max(dot(N,V),0.); c+=uSunCol*smoothstep(.66,.76,fr)*smoothstep(.1,.5,dot(N,L))*.22; c+=vec3(.20,.36,.10)*smoothstep(-.35,-.95,N.y)*.35*mix(.4,1.,sf); c+=cleF(vW,N)*(col*.75+.08);
  gl_FragColor=vec4(applyFog(c,vW,cameraPosition,uSun),1.); }`;
const FO = /* glsl */`varying vec3 vL,vN,vW; ${COMMUN} void main(){ gl_FragColor=vec4(applyFog(vec3(.075,.07,.12),vW,cameraPosition,uSun),1.); }`;
let M = null; export function ballon() {
  if (!M) { const g = new THREE.SphereGeometry(.115, 40, 26), u = { ...G, uW: { value: 0 } }, o = { ...G, uW: { value: 1.25 } }, mk = (fs, un, side) => new THREE.ShaderMaterial({ defines: { ...shadowDefines }, vertexShader: 'uniform vec2 uRes;\n' + VS, fragmentShader: fs, uniforms: un, side }); g.keep = 1; const a = mk(FS, u, THREE.FrontSide), b = mk(FO, o, THREE.BackSide); a.keep = b.keep = 1; M = [g, a, b]; }
  const q = new THREE.Group(), x = new THREE.Mesh(M[0], M[1]); x.layers.enable(LAYER_CAST); q.add(x, new THREE.Mesh(M[0], M[2])); return q;
}
