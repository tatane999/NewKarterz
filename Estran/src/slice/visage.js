// Visage calculé au pixel : aucune image, donc net en gros plan et animable en continu. Unités : mm, x vers la gauche du personnage, y depuis le menton.
export const VISAGE_GLSL = /* glsl */`
uniform vec4 uOeil,uOeil2,uRegard,uSourcil,uSourcil2,uBouche,uBouche2; uniform vec3 uIris,uIris2,uCil,uSourC; uniform float uFille,uLarme;
// uOeil: ouverture G, D, plissement bas, taille pupille · uOeil2: haut, bas, coin int., coin ext. · uRegard: x, y, parallaxe x, y
// uSourcil: hauteur G, D, angle G, D · uSourcil2: épaisseur, arc, longueur, froncement · uBouche: demi-largeur, ouverture, sourire, asymétrie · uBouche2: y, rondeur, dents, moue
float bande(float d, float a, float aa){ return smoothstep(a+aa,a-aa,d); }
float seg(vec2 p, vec2 a, vec2 b, float r0, float r1){ vec2 q=b-a; float t=clamp(dot(p-a,q)/dot(q,q),0.,1.); return length(p-a-q*t)-mix(r0,r1,t); }
void trait(inout vec4 c, vec3 k, float a){ a=clamp(a,0.,1.); c=vec4(mix(c.rgb,k,a),c.a+(1.-c.a)*a); }
// rend : rgb = couleur, a = part « peinte » (échappe en partie à l'ombre). yeux = 1 sur l'œil et le sourcil
vec4 visage(vec2 p, vec3 peau, float aa, out float yeux, out float lum){
  vec4 c=vec4(peau,0.); yeux=0.; lum=0.; vec3 fonce=peau*vec3(.60,.34,.32), pli=peau*vec3(.86,.62,.58);
  // joues : fard doux et trois hachures
  { vec2 j=vec2(abs(p.x)-50.,p.y-70.); float g=exp(-dot(j/vec2(14.,8.5),j/vec2(14.,8.5))); c.rgb=mix(c.rgb,c.rgb*vec3(1.,.70,.68),g*(.34+.16*uFille)); }
  float s=p.x>0.?1.:-1.; vec2 e=vec2(p.x*s-41.5,p.y-97.); float o=p.x>0.?uOeil.x:uOeil.y;
  float t=clamp((e.x+21.5)/45.,0.,1.), tx=(e.x+21.5)/45.; float base=mix(uOeil2.z,uOeil2.w,t); float ar=pow(max(4.*t*(1.-t),0.),.60), dis=mix(1.10,.93,t);
  float hO=base+uOeil2.x*ar*dis, bO=base-uOeil2.y*pow(max(4.*t*(1.-t),0.),.72)+uOeil.z*4.2*sin(t*3.14), ferme=base-4.-3.4*sin(t*3.14); bO=mix(ferme,bO,clamp(o*1.6,0.,1.)); float H=mix(ferme,hO,o); float tt=clamp(tx,-.2,1.3); if(tx>1.) H=mix(ferme,uOeil2.w,min(1.,o*1.3))+(tx-1.)*45.*.62*(.55+.45*uFille); if(tx<0.) H=base+tx*45.*.5;
  float dH=e.y-H, dB=e.y-bO; float dedans=smoothstep(-aa,aa,-dH)*smoothstep(-aa,aa,dB)*step(0.,tx)*step(tx,1.)*smoothstep(.02,.09,o);
  if(dedans>.001){ vec3 b=mix(vec3(.985,.985,1.),vec3(.74,.76,.90),smoothstep(-8.5,-1.5,dH)*.85); b=mix(b,vec3(.86,.78,.84),smoothstep(3.,0.,min(e.x+21.5,23.5-e.x))*.5);
    vec2 ci=vec2((uRegard.x*s+uRegard.z*s)-.6,-1.6+uRegard.y+uRegard.w+(uOeil2.x-15.)*.12), q=(e-ci)/vec2(12.4,min(16.2,uOeil2.x+3.2)); float r=length(q), an=atan(q.y,q.x), ai=aa/13.;
    vec3 i=mix(uIris*.30,uIris,smoothstep(.62,-.42,q.y)); i=mix(i,uIris2,smoothstep(-.05,-.85,q.y)*.85); i*=.88+.24*vn(vec2(an*7.,r*2.)); float cr=smoothstep(.80,.70,length(q-vec2(0.,.05)))*smoothstep(.40,.62,length(q*vec2(1.,1.)-vec2(0.,.30)))*smoothstep(.10,-.35,q.y); i=mix(i,mix(uIris2,vec3(1.),.55),cr*.75);
    i=mix(i,uCil*.7+uIris*.12,smoothstep(.83,.90,r)); float pu=length(q/vec2(1.,1.12)); i=mix(i,uIris*.10+vec3(.02,.015,.04),smoothstep(uOeil.w+ai,uOeil.w-ai,pu)); i=mix(i,i*vec3(.50,.48,.66),smoothstep(-7.5,-2.,dH)*.8);
    vec2 h=vec2(p.x-(s*41.5+s*ci.x),e.y-ci.y); float r1=length((h-vec2(-4.6,6.3))/vec2(3.7,4.3)), r2=length((h-vec2(4.8,-6.4))/vec2(2.0,2.3)), r3=length((h-vec2(-.5,-9.2+sin(uT*2.1)*.3))/vec2(4.6,1.5)); float ir=smoothstep(1.+ai,1.-ai,r); b=mix(b,i,ir); float re=max(bande(r1,1.,aa/3.6),bande(r2,1.,aa/2.)*.92); re=max(re,bande(r3,1.,aa/2.)*uLarme*.8); b=mix(b,vec3(1.),re); lum=max(re*.5,ir*.12); c.rgb=mix(c.rgb,b,dedans); c.a=max(c.a,dedans*(.80+.2*re)); yeux=dedans; }
  // paupière haute : pleine, plus lourde vers la tempe, finie en pointe
  { float ep=(2.5+2.6*smoothstep(.05,.85,tt)+.7*uFille)*smoothstep(1.30-.07*(1.-uFille),1.02,tt)*smoothstep(-.09,.10,tt)*mix(.72,1.,o); float a=smoothstep(-aa,aa,dH+.9*step(.02,ep))*smoothstep(aa,-aa,dH-ep)*smoothstep(.05,.5,ep); trait(c,uCil,a); yeux=max(yeux,a);
    if(uFille>.5){ float l=min(seg(e,vec2(19.,uOeil2.x*.50*o+uOeil2.w*.6+1.),vec2(29.5,uOeil2.x*.86*o+uOeil2.w*.6+1.5),1.5,.1),seg(e,vec2(22.,uOeil2.x*.16*o+uOeil2.w*.7),vec2(31.,uOeil2.x*.36*o+uOeil2.w*.7),1.4,.1)); a=bande(l,0.,aa*.7); trait(c,uCil,a); yeux=max(yeux,a); } }
  { float a=bande(abs(e.y-bO+.35),.42+.30*smoothstep(.45,.9,t),aa*.7)*smoothstep(.36,.62,t)*smoothstep(1.02,.95,tx)*step(.12,o); trait(c,mix(uCil,fonce,.35),a*.92); }
  { float y=H+5.6+(1.-o)*3.,a=bande(abs(e.y-y-1.3*sin(t*3.)),.50,aa*.7)*smoothstep(.22,.40,tx)*smoothstep(1.02,.80,tx); trait(c,pli*.92,a*.85*step(.25,o)); }
  // sourcil
  { float b=p.x>0.?uSourcil.x:uSourcil.y, g=p.x>0.?uSourcil.z:uSourcil.w, L=uSourcil2.z; float u=(e.x+19.+uSourcil2.w)/(L*2.), x=clamp(u,0.,1.); float y=122.5-97.+b+-(x-.35)*L*2.*g*.022+uSourcil2.y*sin(x*2.6)*1.+g*.13*smoothstep(.35,0.,x)*2.; float ep=uSourcil2.x*mix(1.,.30,smoothstep(.30,1.,x))*smoothstep(-.012,.05,u)*smoothstep(1.012,.94,u); float a=bande(abs(e.y-y),ep,aa*.8)*step(-.02,u)*step(u,1.02); float bo=bande(abs(e.y-y),ep+.75,aa*.8)*step(-.03,u)*step(u,1.03); trait(c,uCil*.8,bo*.85); trait(c,uSourC,a); yeux=max(yeux,max(a,bo)); }
  // ride du lion quand il fronce
  { float k=max(-min(uSourcil.z,uSourcil.w)-5.,0.)*.12; k=clamp(k,0.,1.); float a=min(abs(seg(p,vec2(8.5,117.),vec2(10.,126.),.45,.1)),abs(seg(p,vec2(-8.5,117.),vec2(-10.,126.),.45,.1))); a=min(seg(p,vec2(8.,117.),vec2(9.8,125.),.5,.1),seg(p,vec2(-8.,117.),vec2(-9.8,125.),.5,.1)); trait(c,pli*.9,bande(a,0.,aa*.7)*k); }
  // bouche : lèvre haute et lèvre basse, intérieur, dents, langue
  { vec2 m=p-vec2(0.,uBouche2.x); float w=uBouche.x, u=clamp(m.x/w,-1.,1.), k=1.-u*u; float coin=uBouche.z*(u*u*4.4-1.2)+uBouche.w*u*2.; float hb=coin+uBouche2.w*k*2.4+uBouche.y*.30*pow(k,.5)-.8*exp(-m.x*m.x*.10)*(1.-uBouche2.y); float bb=coin+uBouche2.w*k*2.4-uBouche.y*.78*pow(k,mix(.55,.5,uBouche2.y)); float ext=step(abs(m.x),w);
    if(uBouche.y>.6){ float a=smoothstep(-aa,aa,hb-m.y)*smoothstep(-aa,aa,m.y-bb)*ext; float hau=(hb-m.y)/max(hb-bb,.1); vec3 i=mix(vec3(.50,.11,.15),vec3(.30,.05,.10),smoothstep(.2,.6,hau)); float la=length((m-vec2(0.,bb+uBouche.y*.02))/vec2(w*.62,uBouche.y*.44)); i=mix(i,vec3(.93,.47,.47),smoothstep(1.+aa*.1,1.-aa*.1,la)); float dt=smoothstep(uBouche2.z+.03,uBouche2.z-.03,hau)*step(.01,uBouche2.z); i=mix(i,vec3(.985,.98,.97),dt); trait(c,i,a); float l=max(bande(abs(m.y-hb),.78,aa*.7),bande(abs(m.y-bb),.62,aa*.7)); trait(c,vec3(.27,.07,.09),l*ext); }
    else { float ep=.62+.32*smoothstep(.55,1.,abs(u)); float a=bande(abs(m.y-hb),ep,aa*.7)*smoothstep(w+aa,w-aa,abs(m.x)); trait(c,vec3(.36,.12,.12),a*.95); }
    float ci=min(seg(m,vec2(w,coin+uBouche.w*2.),vec2(w+1.8,coin+uBouche.w*2.+uBouche.z*1.6-.5),.62,.2),seg(m,vec2(-w,coin-uBouche.w*2.),vec2(-w-1.8,coin-uBouche.w*2.+uBouche.z*1.6-.5),.62,.2)); trait(c,vec3(.36,.12,.12),bande(ci,0.,aa*.7)*.9);
    float ls=bande(abs(m.y-bb+5.2+.02*m.x*m.x),.5,aa)*smoothstep(7.,3.,abs(m.x)); trait(c,pli,ls*.55); }
  return c; }`;
// Expressions : cibles vers lesquelles le visage glisse (jamais de saut)
const E = (o = {}) => ({ og: .92, od: .92, pl: 0, pu: .40, sg: 0, sd: 0, ag: 0, ad: 0, fr: 0, bl: 9.5, bo: 0, so: .35, as: 0, by: 0, ro: .2, de: .28, mo: 0, ...o });
export const MINES = {
  neutre: E(), calme: E({ og: .80, od: .80, sg: -.6, sd: -.6, so: .15, bl: 8.5 }), sourire: E({ so: 1.5, bl: 14, pl: .45, sg: 1.4, sd: 1.4 }), rire: E({ og: 0, od: 0, so: 1.7, bl: 17, bo: 17, de: .30, sg: 3.4, sd: 3.4, pl: 1 }), joie: E({ og: 1.02, od: 1.02, so: 1.6, bl: 17, bo: 15, de: .30, sg: 3.4, sd: 3.4, pl: .35 }),
  defi: E({ og: .80, od: .80, ag: -10, ad: -10, sg: -3.2, sd: -3.2, fr: 1, so: 1.1, as: .8, bl: 13, pu: .34 }), fache: E({ og: .82, od: .82, ag: -15, ad: -15, sg: -4.4, sd: -4.4, fr: 2, so: -.7, bl: 10, pu: .32, mo: .3 }), cri: E({ og: .98, od: .98, ag: -16, ad: -16, sg: -3.6, sd: -3.6, fr: 2, so: .25, bl: 16, bo: 27, de: .24, pu: .27 }), effort: E({ og: .62, od: .62, ag: -17, ad: -17, sg: -5, sd: -5, fr: 2, so: -.4, bl: 14, bo: 8, de: .98, pu: .32 }),
  choc: E({ og: 1.16, od: 1.16, sg: 5, sd: 5, ag: 5, ad: 5, pu: .24, bl: 6.5, bo: 12, ro: 1, de: 0, so: 0 }), triste: E({ og: .74, od: .74, sg: .8, sd: .8, ag: 13, ad: 13, so: -.9, bl: 8.5, mo: .5 }), froid: E({ og: .72, od: .72, sg: -1.6, sd: -1.6, ag: -4, ad: -4, so: -.1, bl: 8 }), doute: E({ og: .86, od: .74, sg: 3.2, sd: -2.4, ag: 4, ad: -9, so: -.2, as: -.7, bl: 9 }), doux: E({ og: .84, od: .84, sg: .8, sd: .8, ag: 4, ad: 4, so: 1.0, bl: 11, pl: .25 }), ferme: E({ og: 0, od: 0, so: .3 }), mal: E({ og: .2, od: 0, ag: -12, ad: -14, sg: -4, sd: -5, so: -.9, bo: 7, de: .98, bl: 13 }),
  // en jeu : elles se posent toutes seules selon la situation
  course: E({ og: .86, od: .86, ag: -7, ad: -7, sg: -2.4, sd: -2.4, fr: 1, so: 0, bl: 9.5, bo: 4.5, de: .45, pu: .36 }), concentre: E({ og: .74, od: .74, ag: -8, ad: -8, sg: -3, sd: -3, fr: 1.4, so: -.15, bl: 8.5, pu: .34 }), epuise: E({ og: .58, od: .58, ag: 9, ad: 9, sg: -.4, sd: -.4, so: -.35, bl: 11, bo: 9, ro: .5, de: .2, pl: .5 }),
  surpris: E({ og: 1.08, od: 1.08, sg: 4, sd: 4, bl: 7.5, bo: 5, ro: .9, de: 0, pu: .32 }), amuse: E({ og: .80, od: .80, sg: 2.6, sd: .4, ag: 0, ad: -4, so: 1.3, as: .9, bl: 12, pl: .35 }), fier: E({ og: .72, od: .72, sg: .4, sd: .4, ag: -4, ad: -4, so: 1.2, bl: 13, pl: .5 }), gene: E({ og: .88, od: .88, sg: 1.6, sd: 2.8, ag: 8, ad: 8, so: .5, as: -.6, bl: 10, bo: 1.5, de: .9 }), hurle: E({ og: 1.0, od: 1.0, ag: -12, ad: -12, sg: -2, sd: -2, fr: 1.4, so: 1.2, bl: 17, bo: 24, de: .26, pu: .30 }),
};
