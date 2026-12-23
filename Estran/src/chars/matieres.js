// Ombrage des personnages : chaque matière a sa lumière et son ombre propres, le visage est peint au pixel, les contours sont teintés.
import { SHADOW_GLSL, FOG_GLSL } from '../gfx/core.js'; import { FIGURE_GLSL } from './figure.js'; import { TX } from './kit.js';
const VSC = /* glsl */`
#include <common>
#include <skinning_pars_vertex>
attribute vec3 aOut; attribute vec4 aMat; attribute vec4 aEx; uniform float uMach,uMent,uGras,uLarge,uPoi; uniform vec4 uHem,uTen; uniform vec3 uCui;
// mâchoire, carrure, ourlet du maillot
float ourlet(float z, float w){ float m=aMat.x, x=abs(position.x), d; if(m>7.5&&m<8.5&&x<.2){ d=.024*smoothstep(.045,.080,position.y); } else if(uTen.x>.5&&uHem.w>1.5&&m>3.5&&m<4.5) d=-.018*smoothstep(.50,.56,position.y); else if(uTen.x>.5){ if(uHem.w<.5||m<.5||m>3.5||x>.19||position.y<.72) return z; d=-.024*smoothstep(1.275,1.235,position.y+max(.10-x,0.)*.4)*(uHem.w>1.5&&position.y>.98?smoothstep(.135,.112,x):smoothstep(.19,.165,x)); } else if(x>.34) d=.036; else if(m>3.5&&m<4.5){ d=.034*smoothstep(.80,.70,position.y); } else { if(m<1.5||m>2.5||x>.20||position.y>1.02) return z; d=.020*smoothstep(1.02,.90,position.y)+.030*smoothstep(.97,.89,position.y); } if(projectionMatrix[2][3]>-.5) return z+projectionMatrix[2][2]*d; float v=w-d; return (projectionMatrix[2][2]*-v+projectionMatrix[3][2])/v*w; }
void forme(inout vec3 p){ float m=aMat.x, pan=0.; if(m>7.5&&m<8.5){ float k=smoothstep(.115,.050,p.y); vec2 c=vec2(p.x<0.?-.083:.083,.004); p.xz=c+(p.xz-c)*(1.+vec2(.17,.15)*k); { float t=smoothstep(.060,.150,p.z), dx=p.x-c.x, L=.043; p.x=c.x+mix(dx,L*sin(1.5708*clamp(dx*1.25/L,-1.,1.)),t*.42); p.z-=.30*max(p.z-.152,0.); p.y+=max(p.y-.028,0.)*.62*t; } p.y*=1.+.10*smoothstep(.0,.05,p.y)*k; return; } // bout rond et trapu ; pieds et poings un peu forts : la silhouette d'un dessin if(m>24.5&&m<30.5){ if(m>29.5) m=7.; else if(p.y<.03) return; else { pan=1.; m=2.; } } if(m<.5){ float q=(1.-smoothstep(1.350,1.366,p.y))*(1.-smoothstep(.030,.052,p.z)); p.xz=vec2(p.x,p.z+.008)*(1.-.34*q)-vec2(0.,.008); p.y+=.006*q; } // le bord ouvert sous la mâchoire rentre dans le cou if(m<.5||m>16.5&&m<17.5){ float k=smoothstep(uMent+.009,uMent-.025,p.y)*smoothstep(-.02,.05,p.z); p.y-=uMach*k*.0115; p.z-=uMach*k*.003; return; }
  if(m>8.5&&m<12.5||m>13.5) return; float ax=abs(p.x), sg=p.x<0.?-1.:1., t=(ax-.116)*.7431-(p.y-1.212)*.6691, br=smoothstep(.125,.165,ax)*step(.90,p.y);
  // la corpulence grossit chaque membre autour de son axe : plis et motifs restent intacts
  if(br>0.&&(m<2.5||m>4.5&&m<6.5)){ vec3 c=vec3(sg*(.116+t*.7431),1.212-t*.6691,-.008), d=p-c; float k=1.+(uGras*8.+(m<1.5?.13:.05))*smoothstep(.375,.24,t)*br+(m<1.5?uPoi*.10*smoothstep(.306,.312,t)*smoothstep(.344,.338,t):0.); p=c+d*k; }
  if(br>0.&&t>.335&&(m<1.5||m>12.5&&m<13.5)){ vec3 c=vec3(sg*(.116+t*.7431),1.212-t*.6691,-.008), o=vec3(sg*(.116+.345*.7431),1.212-.345*.6691,-.008); float k=smoothstep(.335,.375,t); p=o+(p-o)*(1.+.13*k); }
  if(br<1.&&(p.y>.62||pan>.5)&&(m>1.5&&m<4.5)){ float k=(1.-br)*(smoothstep(1.27,1.12,p.y)+(m<3.5&&m>2.5?.16:0.)); p.x*=1.+(uGras*4.2+(uLarge-1.)*.62*smoothstep(.74,1.10,p.y))*k; p.z*=1.+uGras*7.5*k; if(m>3.5) p.xz*=mix(vec2(1.),vec2(.84,.90),smoothstep(.71,.81,p.y)); }
  if(m<1.5&&m>.5&&ax<.25&&p.y>.53&&p.y<.75){ float k=1.-.20*smoothstep(uCui.z-.012,uCui.z+.030,p.y)*(1.-.45*smoothstep(.75,1.35,sg>0.?uCui.x:uCui.y)); vec2 c=vec2(sg*.080,.004); p.xz=c+(p.xz-c)*k; }
  if(p.y<.9&&(m>3.5&&m<4.5||m>6.5&&m<7.5||m<1.5&&ax<.25)){ float k=1.+uGras*5.*smoothstep(.05,.16,p.y)*(m>3.5&&m<4.5?smoothstep(.70,.55,p.y):1.); vec2 c=vec2(sg*.083,-.006); p.xz=c+(p.xz-c)*k; }
  if(m>.5&&m<1.5&&ax<.14&&p.y>1.10&&p.y<1.29&&p.z>-.02) p-=aOut*.0075*smoothstep(1.285,1.250,p.y+max(ax-.045,0.)*-.4)*smoothstep(.14,.12,ax); // la peau reste sous le tissu
  if(m>1.5&&m<2.5&&pan<.5&&ax<.16&&p.y>1.12) p-=aOut*.0052*smoothstep(1.13,1.17,p.y)*smoothstep(.16,.13,ax); // le maillot passe sous le col
  if(uHem.w>.5&&m>1.5&&m<2.5&&ax<.20) p-=aOut*.0085*smoothstep(1.275,1.25,p.y+max(.10-ax,0.)*.4)*mix(smoothstep(.20,.17,ax),smoothstep(.135,.105,ax),uHem.w>1.5?smoothstep(.96,1.02,p.y):0.); // sous une veste ou un gilet, la chemise se plaque
  float fin=.35*(1.-clamp(uGras*45.+(uLarge-1.)*2.5,0.,1.)); if(m>1.5&&m<2.5){ float q=exp(-pow((p.y-.93)/.105,2.))*(1.-br); p.x*=1.-.085*q*fin; p.z*=1.-.05*q*fin; } if(m>3.5&&m<4.5){ float q=smoothstep(.78,.60,p.y); vec2 c=vec2(sg*.078,-.004); float ev=smoothstep(uCui.z+.13,uCui.z,p.y)*(pan>.5?0.:step(.5,uCui.z))*(1.-1.1*smoothstep(.75,1.35,sg>0.?uCui.x:uCui.y)); // assis ou jambe très haute : le tissu se pose sur la cuisse
  p.xz=mix(p.xz*(1.-.075*fin),c+(p.xz-c)*(1.-.13*fin*(1.-ev)+.075*ev),q); p.x*=1.-.075*fin*exp(-pow((p.y-.70)/.095,2.)); }
  if(m>1.5&&m<2.5&&(uHem.w<.5||pan>.5)){ float q=smoothstep(.96,.78,p.y)*smoothstep(.17,.12,ax); if(aEx.x<.5||pan>.5){ p.xz+=uHem.xy*q; p.y+=uHem.z*q; } else {
    // bas du maillot ample : il s'évase, flotte vers l'extérieur sans entrer dans le ventre, et chaque cuisse qui se lève le soulève
    vec2 r=normalize(p.xz*vec2(1.,1.4)+1e-4); p.xz*=1.+.085*smoothstep(.93,.775,p.y)*(1.-br); float d=dot(uHem.xy,r); p.xz+=(uHem.xy+r*(d>0.?d*.9:-d*.85))*q; p.y+=(uHem.z+max(d,0.)*.55)*q;
    float w=smoothstep(.90,.765,p.y)*(1.-br); for(int i=0;i<2;i++){ float s=i==0?1.:-1., an=i==0?uCui.x:uCui.y, k=smoothstep(-.085,.055,p.x*s)*w; float av=max(an,0.)*smoothstep(-.02,.06,p.z)+min(an,0.)*.75*smoothstep(.02,-.06,p.z); av=clamp(av,-.9,1.25)*k*.72; vec2 o=vec2(.845,.0); vec2 e=p.yz-o; float c=cos(av),n=sin(av); p.yz=o+vec2(e.x*c+e.y*n*.55,e.y*c-e.x*n); } } } }`;
// ourlet : le bas du maillot passe toujours devant le short ; on avance sa profondeur de deux centimètres, jamais sa place à l'image
export const VS = VSC + /* glsl */`
varying vec3 vR,vRN,vN,vW,vG; varying vec2 vM; varying vec4 vE;
void main(){ vec3 transformed=position, objectNormal=normal; forme(transformed); vR=position; vRN=aOut; vM=vec2(aMat.x,aMat.y/255.); vE=aEx;
  #include <skinbase_vertex>
  #include <skinnormal_vertex>
  vec3 g=(skinMatrix*vec4(aOut,0.)).xyz;
  #include <skinning_vertex>
  vec4 w=modelMatrix*vec4(transformed,1.); vW=w.xyz; vN=normalize(mat3(modelMatrix)*objectNormal); vG=normalize(mat3(modelMatrix)*g); gl_Position=projectionMatrix*viewMatrix*w; gl_Position.z=ourlet(gl_Position.z,gl_Position.w); }`;
export const COMMUN = /* glsl */`
uniform float uTime; uniform vec3 uSun,uSunCol,uAmbH,uAmbB,uKeyC; uniform vec4 uKeyP; uniform vec2 uRes;
#define uT uTime
${SHADOW_GLSL}${FOG_GLSL}
#define vn nuN
vec3 cleF(vec3 w, vec3 N){ if(uKeyP.w<.01) return vec3(0.); vec3 d=uKeyP.xyz-w; float l=length(d); return uKeyC*uKeyP.w*max(dot(N,d/l)*.6+.4,0.)/(1.+l*l*.16); }`;
const TEINTES = /* glsl */`
uniform vec3 uP[31]; uniform sampler2D uKit; uniform float uPoi; uniform sampler2D uPlis; uniform vec4 uTen,uTen2,uPli; uniform vec2 uPli2; uniform vec3 uCV; // uCV : échancrure en V · uTen : ville, pantalon, rayures de manche, brassard · uTen2 : bande de short, chaussettes, verres pleins, gants
float bT(vec3 p){ return (abs(p.x)-.116)*.7431-(p.y-1.212)*.6691; }
bool poignet(vec3 r){ if(uPoi<.5||abs(r.x)<.25) return false; float t=bT(r); return t>.308&&t<.342; }
float cousu(float d, float along, float w){ float a=fwidth(d); return smoothstep(w+a,w,abs(d))*step(.35,fract(along*150.))*smoothstep(w*5.,w*1.5,a); }
float li(float d, float w){ float a=fwidth(d); return smoothstep(w+a,w-a*.2,abs(d))*smoothstep(w*7.,w*2.,a); }
float cran(float x, float p, float d){ float a=fwidth(x)*.8; return smoothstep(d-a,d+a,abs(fract(x/p)-.5)*p); }
vec3 toile(vec3 r){ bool dos=r.z<-.008; vec2 k=vec2((r.x-(${TX.x0.toFixed(3)}))/${TX.w.toFixed(3)},(r.y-${TX.y0.toFixed(3)})/${TX.h.toFixed(3)}); if(dos) k.x=1.-k.x; return texture2D(uKit,vec2(clamp(k.x,.003,.997)*.5+(dos?.5:0.),clamp(k.y,.003,.997))).rgb; }
// plis d'encreur (assets/plis.webp) : quatre jeux mêlés selon la pose ; valeur 1 au creux, l'ombre s'élargit quand le tissu tire
float jeux(vec4 q, float g, float d, float k, float rep){ float t=max(g,d); k*=1.-t*.8; vec4 f=q*vec4(rep*(1.-.75*max(t,k)),g,d,k); return max(max(f.r,f.g),max(f.b,f.a)); }
float pli(vec3 r, float m){
  if(m>1.5&&m<2.5&&abs(r.x)<.150){ bool dos=r.z<-.008; vec2 u=vec2(((dos?-r.x:r.x)+.20)/.40*.5+(dos?.5:0.),(1.29-r.y)/.53*.5); return jeux(texture2D(uPlis,u),max(uPli.x,0.),max(-uPli.x,0.),dos?uPli.y*.8:uPli.y,.85)*smoothstep(.150,.138,abs(r.x)); }
  if(m>3.5&&m<4.5){ bool dos=r.z<0.; vec2 u=vec2(((dos?-r.x:r.x)+.20)/.40*.40+(dos?.40:0.),.5+(.90-r.y)/.40*.5); if(u.y>.998) return 0.; float cu=r.x>0.?uPli.z:uPli.w; vec4 q=texture2D(uPlis,u); return dos?jeux(q,r.x<0.?max(cu,0.):0.,r.x>0.?max(cu,0.):0.,max(-cu,0.),.85):jeux(q,r.x>0.?max(cu,0.):0.,r.x<0.?max(cu,0.):0.,max(-cu,0.)*.8,.85); }
  if(m>1.5&&m<2.5||m>4.5&&m<5.5){ float t=bT(r); if(t>.172||t<.004) return 0.; float an=atan(r.z+.008,dot(vec2(abs(r.x),r.y)-vec2(.116,1.212)-t*vec2(.7431,-.6691),vec2(.669,.743)))/6.2832; vec2 u=vec2(.8008+fract(an*(r.x>0.?1.:-1.)+.5)*.1984,.5+t/.17*.5); float b=r.x>0.?uPli2.x:uPli2.y; vec4 q=textureLod(uPlis,u,0.); return jeux(q,max(b,0.),max(b,0.)*.6,max(-b,0.),.8)*smoothstep(.004,.030,t)*(m<3.?smoothstep(.150,.176,abs(r.x)):1.); }
  return 0.; }
// formes du corps soulignées au trait : rotule, vaste interne, mollet, coude, avant-bras
float trait2(vec2 p, vec2 a, vec2 b, float cou, float w){ vec2 d=b-a; float l=length(d); d/=l; vec2 q=p-a; float x=dot(q,d)/l, y=dot(q,vec2(-d.y,d.x))-cou*4.*x*(1.-x); float e=w*sqrt(max(x*(1.-x)*4.,0.)), f=fwidth(y); return step(0.,x)*step(x,1.)*smoothstep(e+f,e-f*.3,abs(y))*smoothstep(w*5.,w*1.4,f); }
float muscles(vec3 r){ float ax=abs(r.x), o=0.; if(ax<.25&&r.y<.72){ vec2 q=vec2(ax-.081,r.y-.462); if(r.z>.0){ o=max(o,trait2(q,vec2(-.0215,.004),vec2(.017,-.021),-.0085,.0013)); o=max(o,trait2(q,vec2(-.0250,.024),vec2(-.0100,.034),.0035,.0011)); o=max(o,trait2(q,vec2(.0230,.030),vec2(.0275,.074),.0045,.0012)*.8);  } else { o=max(o,trait2(q,vec2(-.020,.000),vec2(.018,.003),.0030,.0012)); o=max(o,trait2(q,vec2(-.014,.020),vec2(-.018,.090),.003,.0010)*.8); } }
  else if(ax>.25){ float t=bT(r); vec2 n=vec2(dot(vec2(ax,r.y)-vec2(.116,1.212)-t*vec2(.7431,-.6691),vec2(.669,.743)),r.z+.008); if(n.y>0.){ o=max(o,trait2(vec2(t-.222,n.x),vec2(-.004,-.018),vec2(.006,.012),.0025,.0010)); o=max(o,trait2(vec2(t-.222,n.x),vec2(.018,.010),vec2(.085,.003),.0040,.0009)*.8); } else { o=max(o,trait2(vec2(t-.222,n.x),vec2(-.006,-.010),vec2(-.004,.012),-.0030,.0011)); } }
  if(ax<.07&&r.y>1.20&&r.z>.0){ vec2 q=vec2(ax,r.y); o=max(o,trait2(q,vec2(.010,1.236),vec2(.040,1.325),-.0035,.0014)*.9); o=max(o,trait2(q,vec2(.016,1.232),vec2(.058,1.246),.0030,.0012)*.8); }
  if(ax>.40){ float u=bT(r)-.427, w=r.z+.008; float f=fwidth(w)+.0002, n=(abs(w-.0157)<.0085?w-.0157:abs(w+.0004)<.0085?w+.0004:w+.0160); float av=smoothstep(.050,.066,u)*smoothstep(.150,.138,u); if(abs(w)<.030) o=max(o,smoothstep(.00115+f,.00115-f*.2,abs(n))*av*smoothstep(.009,.003,f)); float ph=abs(fract((w+.0320)/.0161)-.5); o=max(o,smoothstep(.0010+f,.0010-f*.2,abs(u-.0700+ph*ph*.020))*step(abs(w),.029)*step(.12,ph)*.0+smoothstep(.0008+f,.0008-f*.2,abs(u-.107))*step(abs(w),.029)*smoothstep(.12,.30,.5-ph)*.55*smoothstep(.006,.002,f)); }
  return o; }
vec3 base(vec3 r, vec3 rn, float m, vec4 e){
  vec3 c=uP[int(m+.5)]; float t=bT(r); bool ville=uTen.x>.5;
  if(m>.5&&m<1.5&&poignet(r)){ c=uP[6]; c*=.90+.10*smoothstep(.2,.5,abs(fract(t*230.)-.5)); return c; }
  if(m>1.5&&m<2.5){ if(uCV.x>.5&&r.z>0.&&r.y>uCV.y&&abs(r.x)<(r.y-uCV.y)*uCV.z) discard; bool br=abs(r.x)>.135&&r.y>1.0;
    if(br){ c=uP[19]; if(uTen.z>.5) c=mix(uP[19],uP[21],cran(t,.029,.0088)); if(!ville){ c=mix(c,uP[20],smoothstep(.1385,.1395,t)); c=mix(c,uP[20],li(t-.130,.0022)); } if(uTen.w>.5&&r.x>0.){ c=mix(c,vec3(1.),smoothstep(.038,.039,t)*smoothstep(.091,.090,t)); c=mix(c,uP[23],smoothstep(.043,.044,t)*smoothstep(.086,.085,t)); } c*=1.-.35*cousu(t-(ville?.145:.1365),r.z*1.3+r.y,.0007); c*=1.-.22*li(t-.012-.02*smoothstep(1.10,1.24,r.y),.0008); }
    else { c=toile(r); c*=1.-.32*cousu(r.y-.7935,r.x+r.z*.7,.0007)-.32*cousu(r.y-.7975,r.x+r.z*.7,.0007); } }
  else if(m>2.5&&m<3.5){ c*=1.-.10*step(.5,fract(atan(r.x,r.z+.01)*22.)); }
  else if(m>3.5&&m<4.5){ if(uTen.y<.5){ float ha=.565, z=r.z+.002; if(abs(r.x)>.10&&uTen2.x>.5){ float k=abs(z), a=fwidth(z); c=mix(c,uP[20],smoothstep(.0150+a,.0150,k)); c=mix(c,uP[21],smoothstep(.0085+a,.0085,k)*step(1.5,uTen2.x)); } c*=1.-.45*cousu(r.y-ha-.0125,r.x+r.z,.0007); c*=1.-.35*li(r.x,.0009)*step(.0,abs(r.z)-.03); }
    else { float s=abs(r.x)-.083; c*=1.-.22*li(r.z+.004,.0009)*step(.02,abs(s)); c*=1.-.28*li(s,.0007)*step(.03,abs(r.z))*step(r.y,.74); c*=1.-.35*cousu(r.y-.090,r.x+r.z,.0008); if(r.y>.775) c*=.86; vec2 q=vec2(abs(r.x)-.070,r.y-.735); if(r.z<-.03){ float d=max(abs(q.x)-.028,abs(q.y+.010)-.032); c*=1.-.30*li(d,.0008); } else c*=1.-.35*li(q.y+q.x*.9+.004,.0009)*step(abs(q.x),.030); } }
  else if(m>4.5&&m<5.5){ if(uTen.z>.5) c=mix(uP[5],uP[21],cran(t,.029,.0088)); c*=1.-.40*li(r.z+.0075,.0007)*step(rn.y,-.2); c=mix(c,uP[20],smoothstep(.366,.367,t)); if(!ville) c=mix(c,uP[20],li(t-.352,.0035)); if(uTen.w>.5&&r.x>0.){ c=mix(c,vec3(1.),smoothstep(.038,.039,t)*smoothstep(.091,.090,t)); c=mix(c,uP[23],smoothstep(.043,.044,t)*smoothstep(.086,.085,t)); } }
  else if(m>5.5&&m<6.5){ float n=atan(r.z+.008,dot(vec2(abs(r.x),r.y)-vec2(.4,.96),vec2(.669,.743))); c*=.93+.07*step(.5,fract(n*6.)); }
  else if(m>6.5&&m<7.5){ if(uTen.y>.5&&r.y>.16) discard; float a=atan(r.z,abs(r.x)-.083); c*=.955+.045*smoothstep(.35,.65,fract(a*11.)); if(!ville||uTen2.y>.5){ if(uTen2.y>1.5){ if(r.y>.352) c=uP[21]; } else if(r.y>.366&&r.y<.375||r.y>.381&&r.y<.390) c=uP[21]; } if(r.y>.349&&r.y<.3515) c*=.7; }
  else if(m>7.5&&m<8.5){ vec2 q=vec2(abs(r.x)-.087,r.z+.012); float av=pow(clamp((q.y-.095)/.080,0.,1.),2.)*.012,se=.0268+av; vec3 k=uP[22],b=c; // chaussure de football : semelle fine et sombre, crampons clairs, empeigne en panneaux
    if(ville&&r.y<se+.002){ c=mix(k*.95,vec3(.95,.92,.86),.30); c=mix(c,c*.55,smoothstep(.0016,.0006,abs(r.y-se+.0045))+smoothstep(.0070,.0055,r.y)*.6); }
    else if(r.y<se){ c=mix(vec3(.13,.14,.19),k*.40,.35); if(r.y<.0150+av){ c=mix(vec3(.93,.90,.84),k,.25); c*=.72+.28*smoothstep(.002,.011,r.y-av); } else c=mix(c,k,smoothstep(.0014,.0004,abs(r.y-se+.0030))); }
    else { float y=r.y-se,co=step(.35,abs(rn.x)); c=mix(b,b*vec3(.80,.76,.84),smoothstep(-.036,-.040,q.y+.35*max(y-.02,0.))); if(!ville){ float w1=y-.010-.62*(q.y+.050)-.0060*sin(q.y*52.),w2=w1-.0165; float ta=smoothstep(.078,.070,q.y)*smoothstep(-.050,-.042,q.y); c=mix(c,k,co*ta*max(smoothstep(.0046*ta+.0006,.0046*ta-.0006,abs(w1)),smoothstep(.0028*ta+.0005,.0028*ta-.0005,abs(w2)))); }
      c*=1.-.42*li(q.y-.088-q.x*q.x*7.,.0010)*step(.0,y); c*=1.-.32*li(q.y-.108-q.x*q.x*9.,.0008); c*=1.-.40*li(q.y+.038+.35*max(y-.02,0.),.0009);
      bool la=rn.y>.10&&abs(q.x-.003)<.0195&&q.y>.004&&q.y<.082&&r.y>.050; if(la){ float w=fract((q.y+abs(q.x)*.18-.0107)/.0145); c=w<.46?mix(vec3(.98),k,.10):b*.60; } if(r.y>.090) c=mix(k,b,.15); } }
  else if(m>8.5&&m<11.5){ c=mix(c*.80,c,smoothstep(.0,.45,e.y)); c=mix(c,min(c*1.16+.02,vec3(1.)),smoothstep(.55,1.,e.y)); }
  else if(m>11.5&&m<12.5){ c*=.94+.10*nuN(vec2(atan(r.x,r.z)*60.,r.y*900.)); }
  else if(m>12.5&&m<13.5){ if(rn.y>.30&&t<.455&&t>.415) c=uP[20]; else if(t<.392) c=uP[20]; if(rn.y<-.35) c=mix(c,vec3(.96),.55); }
  else if(m>24.5&&m<25.5||m>28.5&&m<29.5){ float se=max(li(t-.020-.03*smoothstep(1.10,1.24,r.y),.0009)*step(.112,abs(r.x))*step(1.04,r.y),li(r.z+.006,.0008)*step(rn.y,.2)*step(.09,abs(r.x))); c*=1.-.34*se; if(m<28.) c*=.965+.035*step(.5,fract((r.x+r.y)*210.))*smoothstep(.006,.001,fwidth(r.y)); else { if(abs(r.x)>.2) c=mix(c,vec3(.93,.95,.97),smoothstep(.3005,.3015,t)*smoothstep(.3225,.3215,t)); else if(r.y<.70) c=mix(c,vec3(.93,.95,.97),smoothstep(.6305,.6315,r.y)*smoothstep(.6525,.6515,r.y)); } }
  else if(m>25.5&&m<26.5){ float bd=abs(r.x)>.2?atan(r.z+.008,dot(vec2(abs(r.x),r.y)-vec2(.4,.96),vec2(.669,.743)))*5.:atan(r.x,r.z)*17.; if(r.y<.82||abs(r.x)>.2) c*=.86+.14*smoothstep(.30,.45,abs(fract(bd)-.5)); }
  else if(m>26.5&&m<27.5){ if(uTen.w<-.5){ float k=cran(r.y+.35*abs(r.x),.044,.0095); c=mix(c,uP[21],k); c*=.93+.07*step(.5,fract(r.x*160.)); } else { c*=1.-.35*cousu(abs(r.x)-.118,r.y,.0007); if(r.z>0.){ float d=max(abs(r.x)-.056,abs(r.y-.775)-.036); c*=1.-.40*li(d,.0011)-.12*step(d,0.); c*=1.-.35*cousu(d+.005,r.x+r.y,.0007); } } }
  else if(m>27.5&&m<28.5){ c*=.97+.03*step(.5,fract((r.x-r.y)*230.))*smoothstep(.006,.001,fwidth(r.y)); if(r.y<.80) c=mix(c,uP[26],li(r.y-.612,.0030)); }
  else if(m>16.5&&m<17.5){ float n=nuN(vec2(r.x*190.+r.z*70.+r.y*30.,r.y*26.)),f=fwidth(n)+.02; c*=mix(.90,1.04,smoothstep(.40-f,.40+f,n)); }
  return c; }`;
export const FS = /* glsl */`
varying vec3 vR,vRN,vN,vW,vG; varying vec2 vM; varying vec4 vE; uniform vec3 uMecheH; uniform float uHit,uGlowK,uPasse,uVif,uEye; uniform vec3 uGlowC; uniform vec4 uKey;
${COMMUN}${TEINTES}${FIGURE_GLSL}
void main(){
  float m=vM.x, ao=vM.y; vec3 V=normalize(cameraPosition-vW), N=normalize(vN), G=normalize(vG); bool envers=!gl_FrontFacing&&!(m>.5&&m<1.5&&abs(vR.x)<.07&&vR.y>1.22); if(envers){ N=-N; G=-G; } bool face=m<.5, peau=m<1.5&&!(m>.5&&poignet(vR)), chev=m>8.5&&m<11.5, poil=m>16.5&&m<17.5||m>11.5&&m<12.5; if(m>11.5&&m<12.5) ao=max(ao,.80); if(uTen2.w>.5&&m>1.5&&m<3.5&&vR.z>0.) ao*=mix(.62,1.,smoothstep(.052,.022,abs(vR.x))); vec3 a=base(vR,vRN,m,vE); vec3 L=uKey.w>.5?normalize(uKey.xyz):uSun; float dl=dot(L,V); vec3 Ls=uVif>.5&&uKey.w<.5?normalize(L-V*max(0.,dl-(face?.42:.36))):L; // éclairage d'animateur : jamais de plein face, chaque membre garde un côté dans l'ombre
  float yeux=0., lum=0., peint=0., aa=0.;
  if(m>15.5&&m<16.5&&uTen2.z<.5){ float k=vR.x*.8+vR.y-1.44, f=fract(k*16.); if(f>.16&&!(f>.24&&f<.30)) discard; a=vec3(1.); gl_FragColor=vec4(applyFog(a,vW,cameraPosition,uSun),1.); return; }
  if(face){ vec2 p=vec2(vR.x*1000.,(vR.y-1.336)*1000.); aa=max(length(vec2(length(dFdx(p)),length(dFdy(p))))*.55,.12); if(vRN.z>.02&&vR.z>.015){ marques(p,a,aa); vec4 f=visage(p,a,aa,yeux,lum); { float k=smoothstep(.02,.09,dot(G,V)); f=mix(vec4(a,0.),f,k); yeux*=k; lum*=k; } a=f.rgb; peint=f.a; }
    if(uPasse>.5){ if(yeux<.5) discard; gl_FragColor=vec4(applyFog(a*mix(vec3(.80,.74,.86),vec3(1.),.6),vW,cameraPosition,uSun),.30); return; }
    if(abs(vR.x)>.080) a*=mix(vec3(1.),vec3(.95,.80,.76),smoothstep(.75,.35,ao)); } else if(uPasse>.5) discard;
  if(m>3.5&&m<4.5) ao*=mix(.35,1.,smoothstep(.004,.040,abs(vR.x)+max(vR.y-.735,0.)*.9)); // l'entrejambe reste dans l'ombre
  // lumière : le visage reçoit une lumière aplanie (pas d'ombre sous les arcades), le tissu garde ses plis
  vec3 Lf=face?normalize(vec3(Ls.x,Ls.y*.40,Ls.z)):Ls; if(chev) N=normalize(mix(N,G,.30)+normalize(vG)*.10); float ndl=dot(N,Lf), h=ndl*.5+.5; float loin=1.-uVif; float sf=ombreF(vW+G*mix(.03,.06,loin)+L*loin*.05,mix(.0012,.0022,loin)), sv=uVif>.5?ombreV(vW+G*(face?.010:chev?.016:.010)+L*(face?.012:.006),face?.0035:.0045):1.; if(face&&uVif>.5&&vR.y>1.41){ float fg=ombreV(vW+G*.012+vec3(0.,.017,0.)+L*.010,.0030); sv=min(sv,mix(1.,fg,smoothstep(1.41,1.43,vR.y))); } // la frange ombre le front et les yeux
  if(uKey.w>.5){ sf=1.; sv=mix(sv,1.,.8); } sf*=nuage(vW); if(envers) sv*=.0;
  float s=fwidth(h)*.8+(face?.012:peau?.016:chev?.03:.014); float seuil=face?.50:peau?.555:poil?.42:.52; float pq=uTen.x>.5&&m>3.5?0.:pli(vR,m), pc=m>.5&&m<1.5?muscles(vR):0.; float lit=smoothstep(seuil-s,seuil+s,h+(ao-.72)*(face?.05:.14)-pq*.30); { float e=fwidth(pq)*.8+.012; lit*=1.-smoothstep(.40-e,.40+e,pq)*smoothstep(.30,.12,e); } float omb=smoothstep(.34,.66,sv); if(face&&peint>.5) omb=mix(omb,1.,.55); lit*=omb; float ens=smoothstep(.30,.70,sf); lit*=ens; float cou=0.; if(peau&&!face&&abs(vR.x)<.085&&vR.y>1.215&&vR.y<1.46&&vR.z>-.09){ float b=vR.y-1.243-abs(vR.x)*.42-max(.022-vR.z,0.)*1.35-(h-.62)*.030*smoothstep(.022,.040,vR.z), e=fwidth(b)+.0004; cou=smoothstep(-e,e,b); lit*=1.-cou; } // l'ombre du menton sur le cou
  // teinte d'ombre propre à chaque matière, puis second ton dans les creux
  float pale=smoothstep(.50,.82,a.g); vec3 T=face?mix(vec3(.80,.63,.56),vec3(.91,.77,.75),pale):peau?mix(vec3(.68,.48,.41),vec3(.81,.63,.60),pale):chev||poil?vec3(.56,.51,.72):vec3(.58,.57,.79); float clair=smoothstep(.55,.9,min(a.r,min(a.g,a.b))); if(!peau) T=mix(T,vec3(.68,.70,.86),clair); float chaud=clamp((a.r-a.b)*1.3,0.,1.); if(chev) T=mix(T,vec3(.88,.68,.50),clair*smoothstep(.04,.22,a.r-a.b)); // cheveux clairs : ombre miel, pas grise
  if(!peau&&!chev) T=mix(T,vec3(.82,.53,.50),chaud*.75);
  vec3 amb=mix(uAmbB,uAmbH,N.y*.5+.5); amb/=max(dot(amb,vec3(.333)),.01); vec3 sh=a*T*mix(vec3(1.),amb,.34); float creux=smoothstep(.50,.16,ao)*(face?.0:1.)+smoothstep(.34,.12,h)*.35*(face?.4:1.); sh*=mix(vec3(1.),vec3(.70,.66,.80),clamp(creux,0.,1.)); sh*=mix(.88,1.,ens); { float e=fwidth(pq)+.01; sh*=mix(vec3(1.),vec3(.80,.77,.90),smoothstep(.40-e,.40+e,pq+(.5-h)*.5)*.8); }
  if(!peau&&!chev&&!poil){ float so=1.-smoothstep(.08,.30,dot(a,vec3(.3,.59,.11))); sh=mix(sh,sh*1.30+vec3(.006,.014,.024),so); }
  float force=dot(uSunCol,vec3(.333)); sh*=mix(.62,1.,smoothstep(.35,.95,force)); vec3 li_=a*mix(vec3(1.),uSunCol,mix(.62,.34,clair))*(1.015+.055*smoothstep(.62,1.,h)); if(peau){ float te=smoothstep(seuil+s+.034,seuil+s+.022,h)*lit; li_*=mix(vec3(1.),vec3(1.02,.92,.89),te*.7); } if(!peau&&!chev) li_*=mix(1.,.93,smoothstep(.60,.30,ao)); if(!peau&&!chev){ float so=1.-smoothstep(.10,.34,dot(a,vec3(.3,.59,.11))); li_=mix(li_,li_*1.42+vec3(.016,.026,.036),so); } // tissu sombre : la lumière y dessine quand même les plis
  vec3 c=mix(sh,li_,lit)*mix(vec3(1.),vec3(.86,.79,.83),cou); c*=mix(vec3(1.),peau?vec3(.74,.50,.47):vec3(.62,.58,.74),pc*(peau?.62:.85)); if(peint>0.) c=mix(c,a*mix(vec3(.84,.80,.93),vec3(1.),lit)*mix(.75,1.,smoothstep(.35,.9,force)),peint*.8); c+=lum*.22+lum*uEye*1.6*(uIris+.25);
  if(chev){ // fibres, reflet en couronne dentelé, liseré de mèche
    float u=vE.x,v=vE.y,r=vE.z,au=fwidth(u)+.02,av=1.-step(.5,vE.w); c*=mix(vec3(1.),vec3(.62,.58,.74),smoothstep(.86-au,.90+au,abs(u))*.62*smoothstep(.10,.34,v)*av); // le bord de la mèche, au pinceau
    float q=(r-.5)*.5, e1=.20*sqrt(max(0.,1.-pow(abs((v-.50-q*.2)/.24),2.))), e2=.055*sqrt(max(0.,1.-pow(abs((v-.58+q*.2)/.20),2.))), cx=.10-q+.22*(v-.5); float ec=max(smoothstep(e1+au,e1-au,abs(u-cx))*step(.02,e1),smoothstep(e2+au,e2-au,abs(u-cx-.42))*step(.01,e2))*smoothstep(.42,.40,fwidth(u)); ec*=av*lit*smoothstep(.60,.78,h)*step(.35,fract(r*7.3)+.25); if(m>9.5) ec*=.4; c=mix(c,mix(c*1.22,uMecheH,.50),ec*.62); if(m>10.5) c*=mix(vec3(1.),vec3(.80,.78,.90),.65); }
  if(m>7.5&&m<8.5||m>15.5&&m<16.5||m>17.5&&m<18.5||m>23.5&&m<24.5||m>28.5){ vec3 H=normalize(L+V); c+=smoothstep(.955,.975,dot(N,H))*.30*omb*ens; }
  // contre-jour : liseré net du côté du soleil, plus fort quand il est derrière
  float fr=1.-clamp(dot(G,V),0.,1.), dos=clamp(-dot(V,normalize(vec3(L.x,0.,L.z))),0.,1.); float ri=smoothstep(.62,.72,fr+dos*.14)*smoothstep(.02,.35,dot(G,L)+dos*.35)*ens*(face?.75:1.); c+=uSunCol*(a*.55+.10)*ri*(.35+dos*.9)*clamp(1.22-c*(peau?1.:.92),0.,1.);
  c+=cleF(vW,N)*(a*.75+.08); c+=uGlowC*uGlowK*(pow(fr,2.3)*1.6+.07); c=mix(c,vec3(1.3),uHit); gl_FragColor=vec4(applyFog(c,vW,cameraPosition,uSun),1.); }`;
export const OVS = VSC + /* glsl */`
uniform float uW; uniform vec2 uRes; varying vec3 vR,vRN,vW; varying vec2 vM; varying vec4 vE;
void main(){ vec3 transformed=position, objectNormal=aOut; forme(transformed); vR=position; vRN=aOut; vM=vec2(aMat.x,aMat.y/255.); vE=aEx;
  #include <skinbase_vertex>
  #include <skinnormal_vertex>
  #include <skinning_vertex>
  vec4 w=modelMatrix*vec4(transformed,1.); vW=w.xyz; vec3 n=normalize(mat3(modelMatrix)*objectNormal); vec4 p=projectionMatrix*viewMatrix*w; vec2 d=normalize((projectionMatrix*viewMatrix*vec4(n,0.)).xy*vec2(uRes.x/uRes.y,1.)+1e-6);
  float ech=projectionMatrix[1][1]/p.w; float k=clamp(.0027*ech,.00105,.0068)*uW; if(aMat.x<.5){ k*=position.z>.03&&position.y<1.50&&abs(position.x)<.074?mix(1.25,mix(.35,.8,smoothstep(.03,.07,abs(position.x))),smoothstep(1.366,1.392,position.y)):.95; k*=smoothstep(1.338,1.350,position.y+max(position.z-.045,0.)*2.); } else if(aMat.x<1.5) k*=.78*(abs(position.x)<.075?1.-smoothstep(1.300,1.335,position.y):1.); else if(aMat.x>8.5&&aMat.x<11.5) k*=mix(1.05,.45,smoothstep(.45,1.,aEx.y)); k*=.55+.45*vM.y+.15; p.xy+=d*vec2(uRes.y/uRes.x,1.)*k*p.w; p.z=ourlet(p.z,p.w)+(aMat.x>8.5&&aMat.x<11.5?.00035:.00022)*p.w; gl_Position=p; }`;
export const OFS = /* glsl */`varying vec3 vR,vRN,vW; varying vec2 vM; varying vec4 vE; uniform vec3 uGlowC; uniform float uGlowK; ${COMMUN}${TEINTES} void main(){ if(vM.x>15.5&&vM.x<16.5&&uTen2.z<.5) discard; vec3 a=base(vR,vRN,vM.x,vE); float g=dot(a,vec3(.3,.59,.11)); vec3 c=vM.x<1.5?a*vec3(.15,.065,.060):mix(vec3(g),a,1.3)*a*vec3(.36,.30,.42)+vec3(.018,.014,.035); if(g>.72&&vM.x>1.5) c=vec3(.30,.32,.46); c=applyFog(c+uGlowC*uGlowK*.7,vW,cameraPosition,uSun); gl_FragColor=vec4(c,1.); }`;
