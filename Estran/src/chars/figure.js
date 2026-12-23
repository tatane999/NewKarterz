// Le visage de chacun, dessiné au pixel : la forme des yeux, des cils, des sourcils, du nez et de la bouche vient de src/data/figures.js.
// Unités : mm, x vers la gauche du personnage, y depuis le menton de référence. Les expressions (MINES) sont communes, chacun les joue à sa façon.
import * as THREE from 'three'; import { MINES } from '../slice/visage.js';
export const FIGURE_GLSL = /* glsl */`
uniform vec4 uOeil,uRegard,uSourcil,uBouche,uBouche2,uEmo,uFg[12],uMq[3]; uniform vec3 uIris,uIris2,uCil,uSourC,uFard,uLevre,uMqC; uniform float uFronce,uLarme,uBarbe;
// uOeil : ouverture G, D, plissement bas, pupille · uRegard : x, y, parallaxe x, y · uSourcil : hauteur G, D, angle G, D · uBouche : demi-largeur, ouverture, sourire, asymétrie · uBouche2 : y, rondeur, dents, moue · uEmo : fard, sueur, larmes, yeux rieurs
// uFg : 0 écart, hauteur, demi-largeur, rondeur · 1 haut, bas, coin int., coin ext. · 2 biais, coupe, pente, type · 3 iris rx, ry, motif, - · 4 cil, aile, style, paupière lourde · 5 cerne, pli, fard, cil clair
//       6 sourcil style, épaisseur, longueur, arc · 7 sourcil hauteur, décalage, pente, - · 8 nez style, force, hauteur, largeur · 9 lèvre haute, basse, couleur, dents · 10 rougeur, nez rouge, fossettes, taches · 11 rides, -, -, -
float bande(float d, float a, float aa){ return smoothstep(a+aa,a-aa,d); }
float seg(vec2 p, vec2 a, vec2 b, float r0, float r1){ vec2 q=b-a; float t=clamp(dot(p-a,q)/dot(q,q),0.,1.); return length(p-a-q*t)-mix(r0,r1,t); }
void trait(inout vec4 c, vec3 k, float a){ a=clamp(a,0.,1.); c=vec4(mix(c.rgb,k,a),c.a+(1.-c.a)*a); }
float tri(float x){ return abs(fract(x)-.5)*4.-1.; }
vec2 tourne(vec2 q, float a){ float c=cos(a),s=sin(a); return vec2(c*q.x+s*q.y,-s*q.x+c*q.y); }
// marques : ce que la vie a laissé sur la peau
void marques(vec2 p, inout vec3 a, float aa){
  float T=uFg[10].w; if(T>.5){ float s=p.x>0.?1.:2.; int n=T>1.5&&T<2.5?11:7; for(int i=0;i<11;i++){ if(i>=n) break; float f=float(i)*7.3+s*3.1; vec2 c=vec2(T>1.5&&T<2.5?6.+nuH(vec2(f,1.))*56.:30.+nuH(vec2(f,1.))*30.,uFg[0].y-31.+nuH(vec2(f,2.))*14.); vec2 q=vec2(abs(p.x),p.y)-c; a=mix(a,a*vec3(.80,.58,.46),bande(length(q),(T>2.5?.55:.85)+.6*nuH(vec2(f,3.)),aa)*(T>2.5?.6:.8)); } }
  if(uBarbe>.01){ float d=length((p-vec2(0.,uBouche2.x))/vec2(16.,8.5)); float g=smoothstep(64.,14.,p.y+abs(p.x)*-.30)*smoothstep(.85,1.45,d); a=mix(a,a*vec3(.80,.77,.80),g*uBarbe*.7); }
  if(uFg[11].x>.05){ vec2 q=vec2(abs(p.x),p.y); float X=uFg[0].x+uFg[0].z, Y=uFg[0].y, B=uBouche2.x; vec3 k=a*vec3(.80,.62,.58); float l=min(seg(q,vec2(19.5,B+22.),vec2(27.,B+4.),.55,.15),min(seg(q,vec2(30.,Y-20.),vec2(54.,Y-18.),.5,.1),min(seg(q,vec2(X+5.,Y+4.),vec2(X+12.,Y+8.),.45,.1),min(seg(q,vec2(X+5.5,Y-1.),vec2(X+13.,Y-2.),.45,.1),seg(q,vec2(X+4.,Y-6.),vec2(X+10.,Y-11.),.40,.1))))); a=mix(a,k,bande(l,0.,aa*.7)*.8*uFg[11].x); }
  for(int i=0;i<3;i++){ float g=uMq[i].x; if(g<.5) continue; vec2 q=tourne(p-uMq[i].yz,uMq[i].w);
    if(g<1.5){ float d=length(max(abs(q)-vec2(9.5,1.5),0.))-2.3; a=mix(a,vec3(.99,.92,.78),smoothstep(aa,-aa,d)); a=mix(a,a*vec3(.62,.44,.34),smoothstep(aa,-aa,abs(d)-.32)); if(abs(q.x)<3.6&&d<-.7) a*=vec3(.94,.88,.80); }
    else if(g<2.5){ float d=seg(q,vec2(-13.,0.),vec2(12.,0.),1.25,.25); a=mix(a,a*vec3(.98,.66,.62),bande(d,.5,aa)*.85); a=mix(a,min(a*1.25+.08,vec3(1.)),bande(d,-.55,aa)*.6); }
    else if(g<3.5){ float d=min(seg(q,vec2(-12.,0.),vec2(12.,0.),.6,.4),min(seg(q,vec2(-7.,-3.),vec2(-6.,3.),.45,.45),min(seg(q,vec2(-.5,-3.),vec2(.5,3.),.45,.45),seg(q,vec2(6.,-3.),vec2(7.,3.),.45,.45)))); a=mix(a,a*vec3(.74,.44,.40),bande(d,0.,aa*.8)*.9); }
    else if(g<4.5) a=mix(a,a*vec3(.36,.22,.20),bande(length(q),1.15,aa));
    else if(g<5.5){ float l=min(seg(q,vec2(-10.,2.6),vec2(9.,3.2),1.8,1.0),seg(q,vec2(-7.,-3.),vec2(8.,-2.),1.7,.9)); a=mix(a,uMqC,bande(l,0.,aa)); }
    else if(g<6.5){ float n=nuN(q*.32+3.)*.6+nuN(q*.9)*.4, d=length(q/vec2(10.,5.)); a=mix(a,uMqC,smoothstep(1.05,.35,d+(n-.5)*1.1)*.72); }
    else if(g<7.5){ float n=nuN(q*.22)*.6+nuN(q*.6+5.)*.4, d=length(q/vec2(13.,16.)); a=mix(a,a*mix(vec3(1.02,.72,.66),vec3(.92,.60,.54),step(.5,n)),smoothstep(1.05,.75,d+(n-.5)*.9)*.75); }
    else if(g>8.5){ float w=q.y>4.?mix(5.6,1.5,smoothstep(4.,9.,q.y)):mix(5.6,8.4,smoothstep(4.,-3.,q.y)); w*=smoothstep(14.5,12.,q.y); float d=abs(q.x)-w+.8*sin(q.y*1.9+q.x*.9), n=nuN(vec2(q.x*1.1+q.y*.12,q.y*.16)); a=mix(a,mix(uMqC,uMqC*1.9+.03,step(.60,n)*.55),smoothstep(aa,-aa,d)*step(-16.,q.y)*step(q.y,12.5)*.94); }
    else { float d=length(max(abs(q)-vec2(13.,.6),0.))-3.0+.5*sin(q.x*.9); a=mix(a,vec3(.985,.985,1.),bande(d,0.,aa)*.93); } } }
// rend : rgb = couleur, a = part « peinte » (échappe en partie à l'ombre). yeux = 1 sur l'œil et le sourcil
vec4 visage(vec2 p, vec3 peau, float aa, out float yeux, out float lum){
  vec4 c=vec4(peau,0.); yeux=0.; lum=0.; vec3 fonce=peau*vec3(.60,.34,.32), pli=peau*vec3(.84,.60,.56), ombre=peau*vec3(.88,.67,.65); vec4 F0=uFg[0],F1=uFg[1],F2=uFg[2],F3=uFg[3],F4=uFg[4],F5=uFg[5]; float B=uBouche2.x, l=F0.z;
  // joues, nez rougi par le vent
  { vec2 j=vec2(abs(p.x)-(F0.x+8.),p.y-(F0.y-25.)); j/=vec2(15.,9.); float g=exp(-dot(j,j)); vec2 n=(p-vec2(0.,uFg[8].z))/vec2(10.,6.5); g=max(g*(.38*uFg[10].x+.62*uEmo.x),exp(-dot(n,n))*(.55*uFg[10].y+.25*uEmo.x)); c.rgb=mix(c.rgb,c.rgb*vec3(1.01,.67,.65),min(g,1.));
    if(uFg[10].x+uEmo.x*1.4>.85){ float hc=0.; vec2 h=vec2(abs(p.x)-(F0.x+8.),p.y-(F0.y-25.)); for(int i=0;i<3;i++){ float f=float(i)-1.; hc=max(hc,bande(seg(h,vec2(f*4.6-1.4,-2.8),vec2(f*4.6+1.4,2.8),.42,.18),0.,aa*.7)); } c.rgb=mix(c.rgb,peau*vec3(.95,.50,.48),hc*smoothstep(.75,1.5,uFg[10].x+uEmo.x*1.4)*.75); } }
  // nez : une ombre franche d'un côté, une arête, des narines ; chacun le sien
  { float ny=uFg[8].z, w=uFg[8].w, f=uFg[8].y, T=uFg[8].x; vec2 n=p-vec2(0.,ny); float so=0.;
    if(T>1.5){ float x=-n.x; float haut=mix(-1.2,7.5,smoothstep(w*.95,0.,x)), bas=-5.6+1.6*smoothstep(0.,w,x); so=smoothstep(-aa,aa,x+1.0)*smoothstep(w+aa,w-aa,x)*smoothstep(aa,-aa,n.y-haut*(T>3.5?.5:1.))*smoothstep(-aa,aa,n.y-bas); }
    else { float d=T>.5?seg(n,vec2(-.4,-4.2),vec2(-3.9,-2.6),.85,.25):seg(n,vec2(-1.5,-3.6),vec2(1.5,-3.6),.55,.55); so=bande(d,0.,aa*.8); }
    c.rgb=mix(c.rgb,ombre,so*f); { float a=min(seg(n,vec2(1.7,12.),vec2(2.3,5.5),.12,1.0),length((n-vec2(2.4,3.4))/vec2(1.5,1.9))*1.6-1.6); c.rgb=mix(c.rgb,min(peau*1.13+.09,vec3(1.)),bande(a,0.,aa*.7)*.62*min(1.,f+.25)); } if(T>2.5&&T<3.5){ float a=min(seg(n,vec2(-3.4,30.),vec2(-3.0,15.),.15,.55),seg(n,vec2(-3.0,15.),vec2(-4.2,5.),.55,.2)); c.rgb=mix(c.rgb,pli,bande(a,0.,aa*.7)*f*.8); }
    if(T>1.5){ float a=min(seg(vec2(abs(n.x),n.y),vec2(w*.30,-5.0),vec2(w*.62,-4.2),.50,.35),T>3.5?seg(vec2(abs(n.x),n.y),vec2(w*.98,-3.4),vec2(w*1.02,.8),.42,.15):9.); c.rgb=mix(c.rgb,fonce,bande(a,0.,aa*.7)*.75*f); }
    float hl=bande(length((n-vec2(T>3.5?2.2:1.5,T>3.5?3.2:2.4))/vec2(T>3.5?2.3:1.3,T>3.5?1.7:1.2)),1.,aa*.6); c.rgb=mix(c.rgb,min(peau*1.12+.07,vec3(1.)),hl*(T>3.5?.75:.5)); }
  // ---------- yeux
  float s=p.x>0.?1.:-1.; vec2 e=vec2(p.x*s-F0.x,p.y-F0.y); float o=p.x>0.?uOeil.x:uOeil.y; bool point=F2.w>.5&&F2.w<1.5; if(F2.w>1.5) o*=mix(.13,1.,smoothstep(.98,1.12,o));
  float tx=(e.x+l)/(2.*l), t=clamp(tx,0.,1.), ts=pow(t,F2.x), base=mix(F1.z,F1.w,t), ar=pow(max(4.*ts*(1.-ts),0.),F0.w), si=sin(t*3.1416), ct=F2.y>.1?F2.y+F2.z*e.x:99.;
  float hO=base+F1.x*ar-F4.w*.55*ar; { float k=2.5,h=clamp(.5+.5*(ct-hO)/k,0.,1.); hO=mix(ct,hO,h)-k*h*(1.-h); } { float ra=clamp(uFronce*.30,0.,1.), bi=base+F1.x*(.46+.60*t), k=2.2, h=clamp(.5+.5*(bi-hO)/k,0.,1.); hO=mix(hO,mix(bi,hO,h)-k*h*(1.-h),ra*.92); } hO=max(hO,base-.5); float bO=base-F1.y*pow(max(4.*t*(1.-t),0.),F0.w+.14)+uOeil.z*F1.y*.30*si;
  float ferme=mix(base-F1.y*(.30+.22*si),base-F1.y*.42+F1.x*.40*si,uEmo.w); bO=mix(ferme,bO,clamp(o*1.6,0.,1.)); float H=mix(ferme,hO,o), hc_=min(F1.x-F4.w*.55,F2.y>.1?F2.y:99.);
  if(tx>1.) H=mix(ferme,F1.w,min(1.,o*1.3))+(tx-1.)*2.*l*.5; if(tx<0.) H=base+tx*2.*l*.5; float dH=e.y-H, dB=e.y-bO; vec3 cil=mix(uCil,uSourC*.72,F5.w);
  // paupière fardée, cernes
  { float z=smoothstep(-.10,.12,tx)*smoothstep(1.28,.95,tx), hf=F5.y<50.?F5.y:6.; float a=smoothstep(-1.,1.,dH)*smoothstep(hf+3.,hf-3.,dH)*z; if(F5.z>.01) trait(c,mix(peau,uFard,.85),a*F5.z); else if(F4.w>.5) c.rgb=mix(c.rgb,ombre,a*min(.75,F4.w*.30)); if(F5.z>.01) c.a*=.35;
    float g=smoothstep(1.,-1.,dB)*smoothstep(-8.,-1.5,dB)*z; if(F5.x>.01) c.rgb=mix(c.rgb,peau*vec3(.86,.70,.76),g*min(.9,F5.x*.45)); if(F5.x>.9) c.rgb=mix(c.rgb,pli,bande(abs(e.y-bO+6.2+1.4*si),.42,aa*.7)*smoothstep(.05,.3,tx)*smoothstep(.85,.6,tx)*min(1.,F5.x*.5)); }
  float dedans=smoothstep(-aa,aa,-dH)*smoothstep(-aa,aa,dB)*step(0.,tx)*step(tx,1.)*smoothstep(.03,.12,o);
  if(dedans>.001){ float M=F3.z; vec3 b=mix(vec3(.985,.985,1.),vec3(.72,.74,.89),smoothstep(-F1.x*.46,-1.5,dH)*.85); b=mix(b,vec3(.88,.79,.84),smoothstep(3.2,0.,min(e.x+l,l-e.x))*.55); if(M>4.5) b*=vec3(.95,.98,1.); if(point) b=peau;
    vec2 ci=vec2((uRegard.x+uRegard.z)*s-l*.02,base*.0+(F1.z+F1.w)*.5+(hc_-F1.y)*.36+uRegard.y+uRegard.w), q=(e-ci)/(F3.xy*mix(.78,1.,smoothstep(.27,.37,uOeil.w))); float r=length(q), an=atan(q.y,q.x), ai=aa/F3.x; vec3 i;
    if(M<.5){ i=mix(uIris*.30,uIris*.85,smoothstep(.5,-.8,q.y)); i=mix(i,uIris2,smoothstep(-.35,-1.,q.y)*.45); }
    else if(M<1.5){ i=mix(uIris*.30,uIris,smoothstep(.62,-.42,q.y)); i=mix(i,uIris2,smoothstep(-.05,-.85,q.y)*.85); i*=.88+.24*nuN(vec2(an*7.,r*2.)); }
    else if(M<2.5){ i=mix(uIris*.42,uIris*1.05,smoothstep(.55,-.35,q.y)); i=mix(i,uIris2,smoothstep(.25,.62,r)*smoothstep(.2,-.6,q.y)); i*=.80+.38*smoothstep(.35,.75,nuN(vec2(an*11.,1.))); }
    else if(M<3.5){ i=mix(uIris*.75,uIris2,smoothstep(.55,-.55,q.y)); i=mix(i,uIris*.55,smoothstep(.62,.50,r)*.65); i=mix(i,uIris2*1.08,bande(abs(r-.62),.05,ai)*.6); }
    else if(M<4.5){ float fa=floor((an+3.1416)*1.5915+.5); i=mix(uIris*.45,uIris2,smoothstep(.6,-.75,q.y)); i*=.80+.42*nuH(vec2(fa,floor(r*2.6))); }
    else { i=mix(uIris*.85,mix(uIris2,vec3(1.),.35),smoothstep(.75,-.6,q.y)); i=mix(i,uIris*.75,bande(abs(r-.55),.035,ai)*.7); }
    if(M>.5&&M<2.5){ float cr=smoothstep(.80,.70,length(q-vec2(0.,.05)))*smoothstep(.40,.62,length(q-vec2(0.,.30)))*smoothstep(.10,-.35,q.y); i=mix(i,mix(uIris2,vec3(1.),.55),cr*.75); }
    float bo=M>2.5&&M<3.5?.78:.84; i=mix(i,(M>4.5?uIris*.45:uCil*.7+uIris*.12),smoothstep(bo,bo+.07,r)); float P=uOeil.w, pu=M>3.5&&M<4.5?length(q/vec2(.55,1.45)):length(q/vec2(1.,1.12)); if(P>.02) i=mix(i,uIris*.10+vec3(.02,.015,.04),smoothstep(P+ai,P-ai,pu)); if(point) i=mix(uCil*.55,uIris*.7,smoothstep(-.2,-.95,q.y)*.5); i=mix(i,i*vec3(.50,.48,.66),smoothstep(-F1.x*.44,-2.,dH)*.8);
    vec2 k=vec2(F3.x/13.,F3.y/17.), h=vec2(e.x*s-ci.x*s,e.y-ci.y)/k; float r1=length((h-vec2(-4.8,6.2))/(M>1.5&&M<2.5?vec2(4.6,5.0):vec2(3.9,4.4))), r2=length((h-vec2(5.0,-6.6))/(M>1.5&&M<2.5?vec2(2.9,2.6):vec2(2.0,2.3))), r3=length((h-vec2(-.5,-9.2+sin(uT*2.1)*.3))/vec2(4.6,1.5)); if(M>2.5&&M<3.5) r1=length((h-vec2(-4.4,5.6))/vec2(3.2,3.4)); if(M>3.5&&M<4.5){ vec2 g=abs(h-vec2(-4.6,6.0)); r1=(g.x/4.0+g.y/5.6); } if(point) r1=length((h-vec2(-3.6,5.4))/vec2(4.2,4.6));
    float ir=smoothstep(1.+ai,1.-ai,r); b=mix(b,i,ir); float re=max(bande(r1,1.,aa/(3.9*k.x)),point?0.:bande(r2,1.,aa/(2.*k.x))*.92); re=max(re,bande(r3,1.,aa/2.)*uLarme*.8); if(M>4.5) re*=.75; b=mix(b,vec3(1.),re); lum=max(re*.5,ir*.12); float A=dedans*(point?max(ir,.0):1.); c.rgb=mix(c.rgb,b,A); c.a=max(c.a,A*(.80+.2*re)); yeux=A; }
  // cils : la ligne haute s'épaissit vers la tempe, l'aile file, le style change
  { float ep=F4.x*(1.+.22*min(uFronce*.3,1.))*(1.9+2.3*smoothstep(.05,.85,t))*smoothstep(F4.z<-.5?1.06:1.20,F4.z<-.5?.97:1.0,tx)*smoothstep(-.07,.12,tx)*mix(.70,1.,min(o,1.)); float a=smoothstep(-aa,aa,dH+.9*step(.02,ep))*smoothstep(aa,-aa,dH-ep)*smoothstep(.05,.5,ep);
    float yo=mix(ferme,mix(F1.w,hO,.55),min(o,1.)), lv=mix(-.35,1.,min(o,1.)), L=F4.y, S=F4.z; float d=9.; if(S<-.5){ float x=.80, xs=pow(x,F2.x), by_=mix(F1.z,F1.w,x), y8=by_+min(min(F1.x*pow(max(4.*xs*(1.-xs),0.),F0.w)-F4.w*.4,F2.y>.1?F2.y+F2.z*(2.*x-1.)*l-by_:99.),mix(99.,F1.x*(.46+.60*x),step(.5,uFronce))); y8=mix(mix(ferme,by_,.2),y8,min(o,1.)); vec2 A=vec2(l*(2.*x-1.),y8+1.2*F4.x), Z=vec2(l+2.2+2.4*L,mix(ferme,F1.w,min(o,1.))+.9*L*lv); d=min(seg(e,A,mix(A,Z,.62)+vec2(1.3,1.0),1.55*F4.x,1.35*F4.x),seg(e,mix(A,Z,.62)+vec2(1.3,1.0),Z,1.35*F4.x,.05)); } else if(L>.05){ d=seg(e,vec2(l-3.5,yo),vec2(l-2.+7.5*L,yo+4.6*L*lv),1.35*F4.x,.08);
      if(S>.5&&S<1.5) d=min(d,seg(e,vec2(l-6.,yo+F1.x*.22*o),vec2(l+4.5*L,yo+F1.x*.22*o+5.6*L*lv),1.2*F4.x,.08));
      if(S>1.5&&S<2.5){ for(int i=0;i<3;i++){ float f=float(i), x=.62+f*.15, y=mix(ferme,base+F1.x*pow(max(4.*x*(1.-x),0.),F0.w),min(o,1.)); vec2 g=vec2(-l+2.*l*x,mix(ferme,mix(F1.z,F1.w,x)+F1.x*pow(max(4.*pow(x,F2.x)*(1.-pow(x,F2.x)),0.),F0.w)-F4.w*.55,min(o,1.))); d=min(d,seg(e,g,g+vec2(2.6+1.8*f,6.4-1.3*f)*L*vec2(1.,lv),1.15*F4.x,.08)); } d=min(d,seg(e,vec2(l*.52,bO-.2),vec2(l*.66,bO-3.4),.55,.08)); }
      if(S>2.5) d=min(d,min(seg(e,vec2(l-6.,yo+F1.x*.2*o),vec2(l+3.6*L,yo+F1.x*.2*o+4.2*L*lv),.8*F4.x,.08),seg(e,vec2(l-3.,yo-2.),vec2(l+4.*L,yo-1.6),.6*F4.x,.08))); }
    a=max(a,bande(d,0.,aa*.7)); trait(c,mix(cil,mix(cil,fonce,.45),smoothstep(.30,-.02,tx)),a); yeux=max(yeux,a); }
  if(!point){ float a=bande(abs(e.y-bO+.35),.38+.42*F4.x*smoothstep(.45,.95,t),aa*.7)*smoothstep(.30,.60,t)*smoothstep(1.02,.95,tx)*step(.12,o); trait(c,mix(cil,fonce,.30),a*.92); if(F4.z>.5&&F4.z<2.5&&o>.3){ float g=seg(e,vec2(l*.72,bO),vec2(l*.90,bO-2.6),.55,.08); trait(c,cil,bande(g,0.,aa*.7)*.8); } }
  if(F5.y<50.){ float y=H+F5.y+F4.x*1.6+(1.-min(o,1.))*3., a=bande(abs(e.y-y-1.1*si),.46+.22*min(F4.w,2.)*.5,aa*.7)*smoothstep(.16,.36,tx)*smoothstep(1.02,.78,tx); trait(c,pli*.92,a*.88*step(.08,o)); }
  // ---------- sourcils
  { float b=p.x>0.?uSourcil.x:uSourcil.y, g=(p.x>0.?uSourcil.z:uSourcil.w)+uFg[7].z, S=uFg[6].x, E=uFg[6].y*.60, L=uFg[6].z, rh=clamp((-g-4.)*.10,0.,1.), rg=rh*smoothstep(5.4,3.,E); rh*=smoothstep(4.4,6.4,E); E*=1.+.42*rg-.12*rh; float u=(e.x-1.-uFg[7].y+L+uFronce)/(L*2.), x=clamp(u,0.,1.); float y=max(hc_,9.)+8.6-clamp(uFronce*.30,0.,1.)*3.4-rg*2.6*smoothstep(.75,.0,x)+rh*4.2+E*.5+uFg[7].x+b-(x-.35)*L*2.*g*.022+uFg[6].w*sin(x*2.6)+g*.26*smoothstep(.35,0.,x);
    float ep=E*mix(1.,.30,smoothstep(.30,1.,x)); if(S>.5&&S<1.5) ep=E*mix(.95,.78,x); else if(S>2.5&&S<3.5) ep=E*sqrt(max(1.-pow(abs(2.*x-1.),2.4),0.)); else if(S>3.5&&S<4.5) ep=E*mix(1.08,.36,x*x)*(1.+.15*tri(x*2.4+.15)*step(e.y,y+99.)); else if(S>4.5&&S<5.5) ep=E*mix(1.,.55,smoothstep(.4,1.,x)); else if(S>5.5&&S<6.5){ y+=E*.85*tri(x*1.5+.28); ep=E*mix(.95,.35,smoothstep(.45,1.,x)); } else if(S>6.5) ep=E*(.62+.42*sin(3.1416*min(1.,x*1.15+.10)))*mix(1.,.45,smoothstep(.65,1.,x));
    float bt=S>.5&&S<1.5?.006:.03; ep*=smoothstep(-.012,bt,u)*smoothstep(1.012,1.-bt*1.8,u); if(S>1.5&&S<2.5) ep*=smoothstep(.012,.030,abs(x-.68-(e.y-y)*.012)); float dy=abs(e.y-y); float a=bande(dy,ep,aa*.8)*step(-.02,u)*step(u,1.02)*step(.05,ep), bo=bande(dy,ep+.62,aa*.8)*step(-.03,u)*step(u,1.03)*step(.05,ep);
    trait(c,uCil*.8,bo*.80); vec3 k=uSourC; k=mix(k,min(k*1.25+.03,vec3(1.)),smoothstep(-.2,.8,(e.y-y)/max(ep,.1))*.35); trait(c,k,a); yeux=max(yeux,max(a,bo)); }
  { float k=clamp(max(-min(uSourcil.z,uSourcil.w)-5.,0.)*.12,0.,1.), Y=F0.y+max(hc_,9.)+3.; float a=min(seg(p,vec2(8.,Y),vec2(9.8,Y+8.),.5,.1),seg(p,vec2(-8.,Y),vec2(-9.8,Y+8.),.5,.1)); trait(c,pli*.9,bande(a,0.,aa*.7)*k); }
  // ---------- bouche : lèvres, intérieur, langue, dents (croc, dents du bonheur, dent en moins)
  { vec4 F9=uFg[9]; float D=F9.w; vec2 m=p-vec2(0.,B); float w=uBouche.x, u=clamp(m.x/w,-1.,1.), k=1.-u*u; float coin=uBouche.z*(u*u*4.4-1.2)+uBouche.w*u*2.; float gr=smoothstep(12.,26.,uBouche.y)*(1.-uBouche2.y*.8), ku=mix(k,1.-pow(abs(u),4.6),gr), kd=mix(k,max(0.,1.-pow(abs(u)*1.02,3.2)),gr); float hb=coin+uBouche2.w*k*2.4+uBouche.y*.30*pow(ku,.5)-.8*exp(-m.x*m.x*.10)*(1.-uBouche2.y); float bb=coin+uBouche2.w*k*2.4-uBouche.y*.78*pow(kd,mix(mix(.55,.5,uBouche2.y),.8,gr)); float ext=step(abs(m.x),w);
    if(F9.z>.01){ float hl=F9.x*pow(k,.75)*(1.-.42*exp(-m.x*m.x*.16)), bl=F9.y*pow(k,.60); float a=smoothstep(-aa,aa,hb+hl-m.y)*smoothstep(-aa,aa,m.y-hb), q=smoothstep(-aa,aa,m.y-bb+bl)*smoothstep(-aa,aa,bb-m.y); trait(c,uLevre*.90,a*ext*F9.z); trait(c,uLevre,q*ext*F9.z); c.rgb=mix(c.rgb,vec3(1.),bande(length((m-vec2(w*.22,bb-bl*.42))/vec2(w*.24,max(bl*.20,.2))),1.,aa*.6)*F9.z*.38*step(1.2,F9.y)); }
    float dc=0.; if(D>.5&&D<2.5) dc=1.;
    if(uBouche.y>.6){ float a=smoothstep(-aa,aa,hb-m.y)*smoothstep(-aa,aa,m.y-bb)*ext; float hau=(hb-m.y)/max(hb-bb,.1); vec3 i=mix(vec3(.50,.11,.15),vec3(.30,.05,.10),smoothstep(.2,.6,hau)); float la=length((m-vec2(0.,bb+uBouche.y*.02))/vec2(w*.62,uBouche.y*.44)); i=mix(i,vec3(.93,.47,.47),smoothstep(1.+aa*.1,1.-aa*.1,la)); i=mix(i,vec3(.98,.62,.60),smoothstep(.75,.55,length((m-vec2(-w*.12,bb+uBouche.y*.10))/vec2(w*.42,uBouche.y*.24)))*.55);
      float z=uBouche2.z; float dt=smoothstep(z+.03,z-.03,hau)*step(.01,z); if(D>2.5&&D<3.5) dt*=smoothstep(.35,.35+aa,abs(m.x)-.25); if(D>4.5) dt*=1.-step(w*.16,m.x)*step(m.x,w*.40)*step(z,.8); vec3 de=mix(vec3(.985,.98,.97),vec3(.84,.82,.90),smoothstep(.3,0.,hau/max(z,.05))*.5); if(z>.8){ float g=bande(abs(fract(m.x/w*2.5+.5)-.5)*w*.4,.20,aa*.6), h2=bande(abs(hau-.5)*(hb-bb),.30,aa*.6); de=mix(de,vec3(.52,.36,.42),max(g*.55,h2*.75)); } i=mix(i,de,dt); if(gr>.01){ float bas=smoothstep(.90-aa*.04,.90+aa*.04,hau)*gr*step(abs(m.x),w*.70); i=mix(i,vec3(.93,.92,.95),bas); }
      if(dc>.5){ float x=abs(m.x-w*.46), h=hb-m.y-z*(hb-bb)*.6; if(D>1.5) x=min(x,abs(m.x+w*.46)); float g=smoothstep(aa,-aa,x-(1.9-h*.42))*step(0.,hb-m.y)*step(h,4.6); i=mix(i,vec3(1.,.995,.985),g); }
      trait(c,i,a); float li_=max(bande(abs(m.y-hb),.74,aa*.7),bande(abs(m.y-bb),.56,aa*.7)); trait(c,vec3(.27,.07,.09),li_*ext); }
    else { float ep=.60+.32*smoothstep(.55,1.,abs(u)); float a=bande(abs(m.y-hb),ep,aa*.7)*smoothstep(w+aa,w-aa,abs(m.x)); trait(c,mix(vec3(.36,.12,.12),fonce*.55,.4),a*.95); if(dc>.5&&uBouche.z>.55){ float x=abs(m.x-w*.48), h=hb-m.y; if(D>1.5) x=min(x,abs(m.x+w*.48)); float g=x-(1.7-h*.55), j=max(g,-h); trait(c,vec3(.36,.12,.12),bande(j,.55,aa*.6)*step(-.2,h)); trait(c,vec3(1.),bande(j,0.,aa*.6)*step(0.,h)); } }
    float ci=min(seg(m,vec2(w,coin+uBouche.w*2.),vec2(w+1.8,coin+uBouche.w*2.+uBouche.z*1.6-.5),.62,.2),seg(m,vec2(-w,coin-uBouche.w*2.),vec2(-w-1.8,coin-uBouche.w*2.+uBouche.z*1.6-.5),.62,.2)); trait(c,vec3(.36,.12,.12),bande(ci,0.,aa*.7)*.9);
    if(F9.y<1.2){ float ls=bande(abs(m.y-bb+4.8+.02*m.x*m.x),.5,aa)*smoothstep(7.,3.,abs(m.x)); trait(c,pli,ls*.55); }
    float fo=max(uFg[10].z*smoothstep(.7,1.4,uBouche.z),smoothstep(1.5,2.2,uBouche.z)*.6); if(fo>.01){ vec2 q=vec2(abs(m.x)-w-5.4,m.y-uBouche.z*2.6); float a=bande(abs(length(q+vec2(4.2,0.))-4.2),.42,aa*.7)*step(0.,q.x+3.)*step(abs(q.y),3.2); trait(c,pli,a*fo); } }
  // sueur : gouttes qui perlent à la tempe et glissent ; larmes au bord de l'œil
  if(uEmo.y>.02) for(int i=0;i<3;i++){ float f=float(i), ph=fract(uT*(.20+.05*f)+f*.37), sx=i==1?-1.:1.; vec2 d=p-vec2(sx*(i==2?66.:F0.x+l*.45),i==2?118.:F0.y-19.)+vec2(sx*ph*2.,ph*ph*(i==2?40.:26.)); float r=length(d*vec2(1.25,d.y>0.?.42:1.)), k=2.6*smoothstep(0.,.18,ph)*smoothstep(1.,.88,ph)*uEmo.y; if(k>.2){ trait(c,vec3(.36,.52,.70),bande(r,k+.55,aa*.7)*.7); trait(c,vec3(.80,.94,1.),bande(r,k,aa*.7)); trait(c,vec3(1.),bande(length(d-vec2(-.7,.5)),k*.30,aa*.7)); } }
  if(uEmo.z>.02){ vec2 q=vec2(abs(p.x)-F0.x-7.,p.y); float Y=F0.y-9., y=clamp((Y-q.y)/40.,0.,1.), w=(1.6+.5*sin(q.y*.35+uT*5.))*uEmo.z*step(q.y,Y+1.)*smoothstep(1.,.9,y); float a=bande(abs(q.x+y*y*5.),w,aa*.7)*step(.1,w); trait(c,vec3(.78,.92,1.),a*.92); trait(c,vec3(1.),bande(abs(q.x+y*y*5.+.5),w*.3,aa*.7)*step(.1,w)); }
  return c; }`;
const V4 = THREE.Vector4, v3 = c => { const k = new THREE.Color(c); return new THREE.Vector3(k.r, k.g, k.b); };
// Des yeux plus grands et plus encrés que nature, comme à l'écran d'un film d'animation.
// Garçons : regard étiré, iris cerné de blanc, sourcils épais posés bas. Filles : l'iris reste plus grand et le sourcil plus fin.
const YG = { l: 1.14, h: 1.10, b: 1.0, i: 1.02, c: 1.65, s: 1.62 }, YF = { l: 1.15, h: 1.18, b: 1.08, i: 1.14, c: 1.65, s: 1.35 };
/** Les constantes du visage, rangées pour l'ombrage. */
export function traits(f, fille) {
  const Y = fille ? YF : YG, { t, o, s, n, b, j = {} } = f, q = (v, d) => v ?? d, F = [
    [o.x + o.l * .02, o.y, o.l * Y.l, o.k], [o.h * Y.h, o.b * Y.b, o.i, o.e + .6], [q(o.s, 1), q(o.c, 0) * Y.h, q(o.p, 0), q(o.t, 0)], [o.rx * Y.i, o.ry * Y.i, q(o.m, 1), 0], [o.cil * Y.c, q(o.aile, 0), q(o.cl, fille ? 0 : -1), q(o.lourd, 0)], [q(o.cerne, 0), q(o.pli, 5.4), o.fard ? q(o.fk, .5) : 0, o.cl === 3 ? .55 : .12],
    [s.t, s.e * Y.s, s.l * 1.06, s.a], [s.y, q(s.r, 0), s.p, 0], [n.t, Math.min(1, n.f * 1.25), (t.n || [68])[0], (t.n || [0, 0, 0, 8])[3] * .5 + 2], [q(b.s, .9), q(b.i, 1.3), b.c ? (fille ? .82 : .5) : fille ? .5 : .28, q(b.d, 0)], [q(j.r, .4), q(j.n, 0), q(j.f, 0), q(j.t, 0)], [q(j.rd, 0), 0, 0, 0]].map(a => new V4(...a)), m = f.m || [], M = [0, 1, 2].map(i => m[i] ? new V4(m[i][0], m[i][1], m[i][2], m[i][3] || 0) : new V4()), mc = (m.find(x => x[4]) || [])[4];
  return { F, M, mc: v3(mc || '#f4c81e'), fard: v3(o.fard || '#805060'), levre: b.c || null };
}
const N = MINES.neutre, AMPLE = { sg: 1, sd: 1, ag: 1, ad: 1, so: 1, as: 1, bl: 1, bo: 1, fr: 1, pl: .5 };
/** Une mine commune, jouée par quelqu'un : plus ou moins grand, sans jamais perdre sa mine au repos. */
export function joue(f, nom) {
  const J = f.J ||= {}; if (J[nom]) return J[nom]; const E = MINES[nom] || N, ex = f.ex ?? 1, r = f.r || {}, repos = nom === 'neutre' || nom === 'calme' ? 1 : .45, o = {};
  for (const k in N) { const a = AMPLE[k]; o[k] = N[k] + (E[k] - N[k]) * (a ? 1 + (ex - 1) * a : 1); if (r[k] !== undefined && !((k === 'og' || k === 'od') && E[k] < .1)) o[k] += r[k] * repos; } o.bl *= E.bo > 12 ? Math.max(1.05, f.b.l) : f.b.l; o.bo *= Math.max(E.de > .8 ? .85 : .72, Math.min(1.1, (f.b.y + (f.lg || 0)) / 41)); o.by += f.b.y - 41.5; o.pu *= (f.o.pu ?? .4) / .4; return J[nom] = o;
}
