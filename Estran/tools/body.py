"""Corps des joueurs d'Estran. Tête : sections horizontales dessinées (front, profil). Vêtements : champs de distance maillés puis COUPÉS net
(ourlets droits, manches, encolure) avec un revers intérieur. Sortie : assets/body.json + body.bin (2 niveaux de détail)."""
import sys, os, json, math
import numpy as np
from skimage.measure import marching_cubes
from scipy.interpolate import PchipInterpolator
import fast_simplification as fs
sys.path.insert(0, os.path.dirname(__file__))
from mocap import BONES, REST, ARM_A, L_ARM, L_FORE, L_HAND, OUT
V=lambda *a: np.array(a,float)
def ln(p): return np.sqrt((p*p).sum(-1))
def smin(a,b,k): h=np.clip(.5+.5*(b-a)/k,0,1); return b*(1-h)+a*h-k*h*(1-h)
def smax(a,b,k): return -smin(-a,-b,k)
def cap(p,a,b,ra,rb):
    ab=b-a; t=np.clip(((p-a)@ab)/(ab@ab),0,1); return ln(p-a-t[...,None]*ab)-(ra+(rb-ra)*t)
def ell(p,c,r): q=(p-c)/r; k0=ln(q); k1=ln(q/r); return k0*(k0-1)/np.maximum(k1,1e-6)
def sst(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def spl(xs,vs): return PchipInterpolator(np.array(xs,float),np.array(vs,float))
SG=(1,-1)
def side(s): return 'L' if s>0 else 'R'
ADIR={s:V(s*math.cos(ARM_A),-math.sin(ARM_A),0) for s in SG}; AUP={s:V(s*math.sin(ARM_A),math.cos(ARM_A),0) for s in SG}
def armco(p,s): A=REST['arm'+side(s)]; D=ADIR[s]; t=(p-A)@D; return t,ln(p-A-t[...,None]*D)

# ---------- vêtements
def torso(p,ys,ax,bz,cz,n=2.35):
    y=np.clip(p[...,1],ys[0],ys[-1]); a=spl(ys,ax)(y); b=spl(ys,bz)(y); c=spl(ys,cz)(y)
    q=(np.abs(p[...,0]/a)**n+np.abs((p[...,2]-c)/b)**n)**(1/n); d=(q-1)*np.minimum(a,b)*.9; return np.maximum(d,p[...,1]-ys[-1])
JY=[.60,.72,.80,.88,.97,1.06,1.14,1.195,1.235,1.262,1.285]
def crease(x,y,x0,y0,ang,L,w,d): # pli : creux effilé le long d'une droite
    c,s=math.cos(ang),math.sin(ang); u=(x-x0)*c+(y-y0)*s; v=-(x-x0)*s+(y-y0)*c; m=np.clip(u/L,0,1); return d*np.sin(m*math.pi)*np.exp(-(v/w)**2)*(u>0)*(u<L)
def jersey_solid(p,g=0.,coat=False):
    ax=[.150,.139,.132,.122,.112,.110,.117,.114,.082,.055,.038]; bz=[.116,.108,.101,.091,.082,.082,.086,.079,.063,.052,.036]; cz=[0,0,0,0,.001,.003,.004,0,-.006,-.012,-.014]
    d=torso(p,JY,ax,bz,cz)-g
    for s in SG:
        A=REST['arm'+side(s)]; D=ADIR[s]
        sl=cap(p,A-D*.022+V(0,-.004,0),A+D*(.40 if coat else .19)+V(0,-.006,0),.047+g,(.040 if coat else .0605)+g); d=smin(d,sl,.036)
    x,y,z=np.abs(p[...,0]),p[...,1],p[...,2]; fr=sst(-.02,.03,z)
    f=crease(x,y,.100,1.115,math.radians(-128),.15,.0075,.0045)+crease(x,y,.112,1.05,math.radians(-140),.12,.007,.004)*fr+crease(x,y,.125,.90,math.radians(160),.10,.0065,.0042)+crease(x,y,.13,.86,math.radians(172),.12,.0065,.0036)
    return d+f*(1-.4*(1-fr))
def shorts_solid(p,g=0.):
    d=torso(p,[.60,.72,.80,.86,.92],[.126,.124,.116,.104,.096],[.094,.092,.085,.074,.066],[0,-.002,-.003,-.003,0])-g; d=np.maximum(d,.715-p[...,1])
    for s in SG: d=smin(d,cap(p,V(s*.062,.80,-.002),V(s*.092,.46,.006),.064+g,.077+g),.008)
    x,y=np.abs(p[...,0]),p[...,1]; return d+crease(x,y,.03,.70,math.radians(-58),.16,.008,.005)+crease(x,y,.125,.72,math.radians(-112),.15,.008,.004)
# ---------- peau
HS=1.10
def hand(p,s,g=0.):
    H=REST['hand'+side(s)]; D=ADIR[s]; U=AUP[s]; Z=V(0,0,1.)
    q=np.stack([(p-H)@D,(p-H)@U,(p-H)@Z],-1)/HS
    palm=ell(q,V(.036,-.001,0),V(.035,.0135,.030))
    palm=smin(palm,cap(q,V(.018,0,.010),V(.066,.001,.021),.0130,.0110),.012); palm=smin(palm,cap(q,V(.018,0,-.010),V(.062,.001,-.021),.0130,.0105),.012); d=palm
    for i,(z,l,r) in enumerate(((.0225,.054,.0084),(.0075,.061,.0088),(-.0075,.057,.0084),(-.0215,.046,.0074))):
        a=V(.066-.003*abs(i-1),.001,z); m=a+V(l*.52,-.004,z*.10); b=m+V(l*.46,-.012,z*.02); d=smin(d,smin(cap(q,a,m,r,r*.94),cap(q,m,b,r*.94,r*.74),.004),.005)
    a=V(.020,-.004,.024); m=V(.044,-.010,.046); b=V(.066,-.013,.054); d=smin(d,smin(cap(q,a,m,.0120,.0096),cap(q,m,b,.0096,.0078),.005),.010)
    return d*HS-g
def arms(p):
    d=np.full(p.shape[:-1],9.)
    for s in SG:
        k=side(s); A,E,H=REST['arm'+k],REST['fore'+k],REST['hand'+k]; D=ADIR[s]
        u=cap(p,A,E,.0290,.0222)
        f=np.minimum(cap(p,E,E+D*.075,.0222,.0236),cap(p,E+D*.075,H,.0236,.0166)); d=np.minimum(d,smin(smin(u,f,.004),hand(p,s),.014))
    return d
def sleeves(p): # manches longues (gardiens, civils)
    d=np.full(p.shape[:-1],9.)
    for s in SG:
        k=side(s); A,E,H=REST['arm'+k],REST['fore'+k],REST['hand'+k]; D=ADIR[s]
        u=smin(cap(p,A+D*.02,E,.045,.040),cap(p,E,H-D*.012,.040,.031),.02); t,_=armco(p,s); u=u-.0022*np.sin(t*95)*sst(.10,.16,t)*sst(.39,.33,t); d=np.minimum(d,u)
    return d
def legs(p):
    d=np.full(p.shape[:-1],9.)
    for s in SG:
        k=side(s); T,K,F=REST['thigh'+k],REST['shin'+k],REST['foot'+k]
        t=smin(cap(p,T,K+V(0,.02,0),.062,.0405),ell(p,T+V(0,-.16,.010),V(.052,.15,.056)),.03)
        c=smin(cap(p,K,F,.0375,.0255),ell(p,K+V(0,-.105,-.014),V(.0365,.108,.042)),.03); kn=ell(p,K+V(0,.006,.016),V(.030,.038,.030)); d=np.minimum(d,smin(smin(t,c,.03),kn,.02))
    return d
def socks(p):
    d=legs(p)-.0060; y=p[...,1]; return smin(d,np.maximum(legs(p)-.0110,np.abs(y-.376)-.016),.004)
def shoes(p):
    d=np.full(p.shape[:-1],9.)
    for s in SG:
        q=p-V(s*.087,0,0); q=q.copy(); q[...,0]*=s; q[...,0]-=.010*sst(.02,.16,q[...,2])
        b=cap(q,V(0,.050,-.040),V(0,.047,.060),.040,.0395); b=smin(b,ell(q,V(-.002,.040,.118),V(.046,.034,.066)),.035); b=smin(b,cap(q,V(-.002,.085,-.030),V(-.004,.125,-.022),.040,.038),.03)
        b=np.maximum(b,.020-q[...,1]); b=smax(b,q[...,1]-(.124-.098*sst(-.02,.09,q[...,2])*.9),.012)
        sole=np.maximum(ell(q,V(.0,.016,.045),V(.051,.030,.128)),np.abs(q[...,1]-.017)-.008); sole=np.minimum(sole,np.maximum(ell(q,V(.0,.016,-.030),V(.045,.03,.052)),np.abs(q[...,1]-.017)-.008)); b=smin(b,sole-.001,.004)
        for sx,sz in ((-.026,.125),(.026,.120),(-.030,.075),(.030,.070),(-.022,-.030),(.022,-.030)):
            r=ln((q-V(sx,.004,sz))[...,[0,2]])-.0085; b=np.minimum(b,np.maximum(r+(.010-q[...,1])*.15,np.abs(q[...,1]-.006)-.007))
        d=np.minimum(d,b)
    return d
# ---------- tête : v = 0 au menton, 1 au sommet
CH,HH=1.335,.288
hW=spl([0,.012,.03,.06,.11,.17,.24,.32,.42,.52,.62,.72,.81,.89,.95,.985,1],[.004,.018,.030,.0425,.0585,.0730,.0850,.0940,.1000,.1040,.1065,.1055,.0985,.0830,.0600,.0350,.0])
hF=spl([0,.012,.03,.06,.11,.17,.24,.32,.42,.52,.62,.72,.81,.89,.95,.985,1],[.0720,.0800,.0840,.0855,.0860,.0878,.0905,.0915,.0925,.0950,.0955,.0915,.0815,.0640,.0410,.0170,-.014])
hB=spl([0,.012,.03,.06,.11,.17,.24,.32,.42,.52,.62,.72,.81,.89,.95,.985,1],[.0560,.0400,.0240,.0050,-.0230,-.0560,-.0860,-.1050,-.1190,-.1270,-.1300,-.1270,-.1160,-.0960,-.0700,-.0440,-.014])
def hC(v): b,f=hB(v),hF(v); return b+(f-b)*(.36+.14*sst(.2,.6,v))
def head_pt(ph,v,nose=1.): # ph=0 face, tourne vers +x
    a,f,b,c=hW(v),hF(v),hB(v),hC(v); s,k=np.sin(ph),np.cos(ph); n=np.where(k>0,2.0+.55*sst(.0,.35,v)*sst(1.,.7,v),2.05)
    r=1/np.maximum((np.abs(s)**n+np.abs(k)**n)**(1/n),1e-9); x=a*s*r; z=c+np.where(k>0,f-c,c-b)*k*r
    if nose:
        fr=k>0; pr=sst(.335,.215,v)*sst(.172,.205,v); z=z+fr*nose*(.0155*pr*np.exp(-(x/.0085)**2))
        z=z-fr*nose*.0045*np.exp(-((np.abs(x)-.046)/.022)**2-((v-.33)/.075)**2)+fr*nose*.0030*np.exp(-(x/.022)**2-((v-.115)/.045)**2)-fr*nose*.0022*np.exp(-(x/.02)**2-((v-.062)/.018)**2)
    return np.stack([x,CH+v*HH,z],-1)
def head_mesh(nc,nr):
    u=np.linspace(-1,1,nc,endpoint=False); ph=np.pi*(np.sign(u)*(np.abs(u)*.55+.45*np.abs(u)**2.4)) # serré sur le visage
    w=np.linspace(0,1,nr); vv=np.unique(np.concatenate([w**1.15*(1-.0)])); 
    if nr>30: vv=np.unique(np.round(np.concatenate([vv,[.172,.182,.192,.202,.212,.225,.245]]),4))
    g=np.stack([head_pt(ph,np.full(nc,x)) for x in vv]); R=len(vv)
    e=1e-3; N=[] # normales de la tête sans le nez : ombre propre, dessinée
    for x in vv:
        x1=np.clip(x,.006,.994); du=head_pt(ph+e,np.full(nc,x1),.0)-head_pt(ph-e,np.full(nc,x1),.0); dv=head_pt(ph,np.full(nc,x1+e),.0)-head_pt(ph,np.full(nc,x1-e),.0); n=np.cross(dv,du); n=-n/np.maximum(ln(n)[:,None],1e-9); N.append(n)
    N=np.stack(N); c=V(0,CH+.5*HH,-.01); fl=((g-c)*N).sum(-1)<0; N[fl]*=-1
    v=g.reshape(-1,3); N=N.reshape(-1,3); t=[]
    for i in range(R-1):
        for j in range(nc):
            a,b=i*nc+j,i*nc+(j+1)%nc; t+=[[a,b,a+nc],[b,b+nc,a+nc]]
    return fixw(v,np.array(t),N)
def neck_mesh(nc,nr):
    ys=np.linspace(1.195,1.392,nr); r=spl([1.195,1.225,1.250,1.285,1.33,1.392],[.074,.062,.0465,.0385,.0385,.043])(ys); cz=spl([1.195,1.25,1.33,1.392],[-.014,-.015,-.013,-.018])(ys)
    a=np.linspace(0,2*np.pi,nc,endpoint=False); v=np.stack([np.stack([r[i]*np.sin(a)*1.04,np.full(nc,ys[i]),cz[i]+r[i]*np.cos(a)],-1) for i in range(nr)]).reshape(-1,3)
    N=np.tile(np.stack([np.sin(a),0*a,np.cos(a)],-1),(nr,1)); t=[]
    for i in range(nr-1):
        for j in range(nc): p,q=i*nc+j,i*nc+(j+1)%nc; t+=[[p,q,p+nc],[q,q+nc,p+nc]]
    return fixw(v,np.array(t),N)
def ears(p):
    d=np.full(p.shape[:-1],9.); q=p.copy(); q[...,0]=np.abs(q[...,0]); c=V(.1015,1.430,-.020); q=q-c; th=.42; x=q[...,0]*math.cos(th)-q[...,2]*-math.sin(th)*-1; z=q[...,2]*math.cos(th)-q[...,0]*math.sin(th)*-1*-1
    w=np.stack([q[...,0]*math.cos(th)+q[...,2]*math.sin(th),q[...,1]+q[...,2]*-.18,-q[...,0]*math.sin(th)+q[...,2]*math.cos(th)],-1)
    e=ell(w,V(.004,.003,0),V(.0095,.0305,.0195)); e=smin(e,ell(w,V(.002,-.020,.004),V(.008,.013,.011)),.008); e=smax(e,-ell(w,V(.0135,.005,.001),V(.0075,.0200,.0110)),.004); return e
def fixw(v,t,N): a,b,c=v[t[:,0]],v[t[:,1]],v[t[:,2]]; f=(np.cross(b-a,c-a)*(N[t[:,0]]+N[t[:,1]]+N[t[:,2]])).sum(-1)<0; t=t.copy(); t[f]=t[f][:,[0,2,1]]; return v,t,N
def cat(M):
    v=[];t=[];N=[];A=[];k=0
    for m in M: v.append(m[0]); t.append(np.asarray(m[1])+k); N.append(m[2]); A.append(m[3] if len(m)>3 else np.full(len(m[0]),-1.)); k+=len(m[0])
    return np.concatenate(v),np.concatenate(t),np.concatenate(N),np.concatenate(A)
def grad(f,v,e=.0012):
    g=np.zeros_like(v)
    for i in range(3): o=np.zeros(3); o[i]=e; g[:,i]=f(v+o)-f(v-o)
    return g/np.maximum(ln(g)[:,None],1e-9)
def mc(f,box,vx,tris):
    lo,hi=np.array(box[0]),np.array(box[1]); n=np.ceil((hi-lo)/vx).astype(int)+1; ax=[lo[i]+np.arange(n[i])*vx for i in range(3)]; G=np.stack(np.meshgrid(*ax,indexing='ij'),-1); d=np.concatenate([f(G[i:i+16]) for i in range(0,n[0],16)])
    v,t,_,_=marching_cubes(d,0,spacing=(vx,)*3); v=v+lo; out=[]
    for k in tris:
        vv,tt=fs.simplify(v.astype('f4'),t.astype('i4'),target_count=k,agg=3) if len(t)>k else (v,t); vv=vv.astype(float)
        for _ in range(3): vv-=np.clip(f(vv),-.004,.004)[:,None]*grad(f,vv)*.8
        out.append((vv,tt))
    return out
NE={'jersey':.007,'coat':.007,'shorts':.008,'sleeves':.005,'socks':.004,'legs':.006,'arms':.0035}; EPS=.0012
def clip(v,t,cuts,f,th=.0065,deep=.045):
    """Coupe le maillage là où s(v)>0 et referme chaque coupe par un revers intérieur sombre. cuts : [(s, direction vers l'intérieur)]"""
    A=np.full(len(v),-1.); extra=[]
    for s_,inn in cuts:
        s=s_(v); near=np.abs(s)<4e-4; s=np.where(near,-1e-6,s); V2=list(v); A2=list(A); T=[]; E={}; B=[]
        def mid(a,b):
            k=(min(a,b),max(a,b))
            if k not in E: u=s[a]/(s[a]-s[b]); E[k]=len(V2); V2.append(v[a]+(v[b]-v[a])*u); A2.append(-1.)
            return E[k]
        for tri in t:
            o=[x for x in tri]; k=[s[x]>0 for x in o]; n=sum(k)
            if n==0: T.append(o)
            elif n<3:
                P=[]; c=[]
                for i in range(3):
                    a,b=o[i],o[(i+1)%3]
                    if s[a]<=0: P.append(a)
                    if (s[a]>0)!=(s[b]>0): m=mid(a,b); P.append(m); c.append((m,s[a]<=0))
                for i in range(1,len(P)-1): T.append([P[0],P[i],P[i+1]])
                if len(c)==2: x,y=c; B.append((x[0],y[0]) if x[1] else (y[0],x[0]))
        v=np.array(V2); A=np.array(A2); t=np.array(T); N=grad(f,v,EPS); 
        if B:
            ids=sorted({x for b in B for x in b}); mp={x:i for i,x in enumerate(ids)}; q=v[ids]; n=N[ids]; d=inn(q); a=q-n*th; b=a+d*deep; m=len(ids)
            rv=np.concatenate([q,a,a,b]); rn=np.concatenate([n,-n,-n,-n]); ra=np.concatenate([np.full(m,-1.),np.full(m,.05),np.full(2*m,.02)]); rt=[]
            for x,y in B: i,j=mp[x],mp[y]; rt+=[[i,j,j+m],[i,j+m,i+m],[i+2*m,j+2*m,j+3*m],[i+2*m,j+3*m,i+3*m]]
            rv,rt,rn=fixw(rv,np.array(rt),rn); extra.append((rv,rt,rn,ra))
    used=np.unique(t); mp=np.full(len(v),-1); mp[used]=np.arange(len(used)); v=v[used]; t=mp[t]; return cat([fixw(v,t,grad(f,v,EPS))+(A[used],)]+extra)
def up(q): return np.tile(V(0,1.,0),(len(q),1))
def dn(q): return np.tile(V(0,-1.,0),(len(q),1))
def armcut(T0,T1=None,sgn=1,R=.13):
    def s(v):
        o=np.full(len(v),-1.)
        for k in SG: t,r=armco(v,k); m=(v[:,0]*k>0); o=np.where(m,np.minimum((t-T0)*sgn,R-r),o)
        return o
    return s
def armin(sg=-1):
    def d(q): return np.where(q[:,:1]>0,ADIR[1][None],ADIR[-1][None])*sg
    return d
def neckhole(v): # encolure en V doux
    z=v[:,2]+.014; r=np.sqrt((v[:,0]*1.0)**2+z**2); fr=sst(.0,.05,z); return np.where(v[:,1]>1.16,np.minimum(.0535+.010*fr-r-np.clip(1.232-v[:,1]-.050*fr,0,1)*1.6,1),-1.)
def collar_polo(A,K):
    """Col polo : pied de col + rabat à deux pointes devant."""
    c=V(0,1.262,-.014); v=[];N=[];g=[]; gap=.16
    ph=np.linspace(gap,2*np.pi-gap,A); prof=np.linspace(0,1,K)
    for a in ph:
        d=V(math.sin(a),0,math.cos(a)); fr=.5+.5*math.cos(a); tip=math.exp(-((min(a,2*np.pi-a)-gap-.22)/.30)**2); base=.0055-.021*fr; L=.030+.026*tip; row=[]; nr=[]
        for t in prof:
            if t<.35: u=t/.35; r=.0475+.004*u; y=base+.001+.020*u; n=d*-1.
            elif t<.5: u=(t-.35)/.15; r=.0515+.0065*u; y=base+.021+.0025*math.sin(u*math.pi); n=V(0,1,0)+d*(u*2-1)*.6
            else: u=(t-.5)/.5; r=.060+(.029+.014*tip)*u**.85; y=base+.023-L*.94*u-.002*u*(1-fr); n=d*.86+V(0,.5,0)
            row.append(c+d*r*V(1.03,1,1)+V(0,y,0)); nr.append(n/ln(n))
        v.append(row); N.append(nr)
    v=np.array(v); N=np.array(N); t=[]
    for i in range(A-1):
        for j in range(K-1): a,b=i*K+j,(i+1)*K+j; t+=[[a,b,a+1],[b,b+1,a+1]]
    v=v.reshape(-1,3); N=N.reshape(-1,3); v,t,N=fixw(v,np.array(t),N)
    # dessous du rabat (contour et ombre)
    v2=v-N*.0035; t2=t[:,[0,2,1]]; n0=len(v); ed=[]
    def E(i,j): return i*K+j
    for i in range(A-1): ed+=[[E(i,K-1),E(i+1,K-1),E(i,K-1)+n0],[E(i+1,K-1),E(i+1,K-1)+n0,E(i,K-1)+n0]]
    for i in (0,A-1):
        for j in range(K-1): ed+=[[E(i,j),E(i,j+1),E(i,j)+n0],[E(i,j+1),E(i,j+1)+n0,E(i,j)+n0]]
    ed=np.array(ed); vv=np.concatenate([v,v2]); nn=np.concatenate([N,-N]); av=vv.mean(0); q=vv[ed]; fn=np.cross(q[:,1]-q[:,0],q[:,2]-q[:,0]); oc=q.mean(1)-V(0,1.262,-.014); f=(fn*oc).sum(-1)<0; ed[f]=ed[f][:,[0,2,1]]
    return vv,np.concatenate([t,t2+n0,ed]),nn,np.concatenate([np.full(n0,-1.),np.full(n0,.05)])
def ring(A,K): # col rond côtelé
    c=V(0,1.250,-.010); n=V(0,.93,.36); n/=ln(n); ex=V(1.,0,0); ez=np.cross(ex,n); v=[];N=[];t=[]
    for i in range(A):
        a=i/A*2*math.pi; d=ex*math.sin(a)*1.02+ez*math.cos(a)
        for j in range(K):
            b=j/K*2*math.pi; v.append(c+d*(.0585+.0065*math.cos(b))+n*(.0125*math.sin(b))); q=d*math.cos(b)*2+n*math.sin(b); N.append(q/ln(q)); t+=[[i*K+j,((i+1)%A)*K+j,i*K+(j+1)%K],[i*K+(j+1)%K,((i+1)%A)*K+j,((i+1)%A)*K+(j+1)%K]]
    return fixw(np.array(v),np.array(t),np.array(N))
def coat_solid(p):
    d=jersey_solid(p,.013,coat=True); hood=ell(p,V(0,1.262,-.070),V(.098,.052,.056)); hood=smax(hood,-ell(p,V(0,1.300,-.040),V(.066,.060,.060)),.012); fr=np.maximum(np.abs(p[...,0])-.015,-p[...,2]); return smin(smin(d,np.maximum(d-.0045,fr),.003),hood,.012)
# ---------- os supplémentaires : doigts et pouces
XB=[]
for s in SG:
    k=side(s); H=REST['hand'+k]; D,U,Z=ADIR[s],AUP[s],V(0,0,1.)
    REST['fingA'+k]=H+D*.066*HS; REST['fingB'+k]=H+(D*.094+U*-.003)*HS; REST['thumb'+k]=H+(D*.022-U*.004+Z*.026)*HS; XB+=[('fingA'+k,'hand'+k),('fingB'+k,'fingA'+k),('thumb'+k,'hand'+k)]
NAMES=[b[0] for b in BONES]+[x[0] for x in XB]; IDX={n:i for i,n in enumerate(NAMES)}
CLOTH=('jersey','coat','sleeves')
def weights(part,v):
    n=len(v); W=np.zeros((n,len(NAMES))); x,y,z=v.T; S=np.where(x>=0,1,-1)
    if part=='head': W[:,IDX['head']]=1; return W
    if part=='neck': h=sst(1.275,1.345,y); c=sst(1.262,1.222,y); W[:,IDX['head']]=h; W[:,IDX['chest']]=(1-h)*c; W[:,IDX['neck']]=(1-h)*(1-c); return W
    if part in('collar','collarR'): W[:,IDX['chest']]=.75; W[:,IDX['neck']]=.25; return W
    if part in('jersey','coat'):
        c=sst(.97,1.07,y); hp=sst(.965,.885,y); W[:,IDX['chest']]=c; W[:,IDX['hips']]=hp; W[:,IDX['spine']]=np.clip(1-c-hp,0,1)
        th=sst(.88,.60 if part=='coat' else .76,y)*(.75 if part=='coat' else .42)*(.55+.45*sst(-.04,.06,z)); l=sst(-.05,.05,x)
        for nm,w in(('thighL',l),('thighR',1-l)): W[:,IDX[nm]]+=W[:,IDX['hips']]*th*w
        W[:,IDX['hips']]*=1-th
    if part in CLOTH+('arms',):
        for s in SG:
            k=side(s); m=S==s; H=REST['arm'+k]; t,r=armco(v,s); solo=part in('arms','sleeves')
            a=np.where(m,sst(-.050,.045,t)*(1 if solo else sst(.128,.072,r)),0); sh=np.where(m,1-a if solo else sst(.02,.105,np.abs(x))*sst(1.08,1.20,y)*.65*(1-a),0)
            if not solo: W*=(1-(a+sh))[:,None]
            fo=sst(-.035,.035,t-L_ARM); hd=sst(-.020,.016,t-L_ARM-L_FORE)*(0 if part=='sleeves' else 1); D=ADIR[s]
            W[:,IDX['sh'+k]]+=sh; W[:,IDX['arm'+k]]+=a*(1-fo); W[:,IDX['fore'+k]]+=a*fo*(1-hd)
            q=(v-REST['hand'+k])/HS; qx,qz=q@D,q[:,2]; th=sst(.024,.034,qz)*sst(.018,.032,qx)*sst(.062,.054,qx-(qz-.045)*.9)*sst(.034,.040,qz+np.clip(.050-qx,0,1)*.5)
            fa=sst(.058,.074,qx)*(1-th); fb=sst(.088,.102,qx)*(1-th); W[:,IDX['hand'+k]]+=a*hd*(1-th)*(1-fa); W[:,IDX['thumb'+k]]+=a*hd*th; W[:,IDX['fingA'+k]]+=a*hd*fa*(1-fb); W[:,IDX['fingB'+k]]+=a*hd*fa*fb
    if part in('shorts','legs','socks','shoes'):
        l=sst(-.030,.030,x) if part=='shorts' else (x>0)*1.; upw=sst(.90,.745,y) if part=='shorts' else np.ones(n); W[:,IDX['hips']]=1-upw
        kn=sst(.50,.41,y); an=sst(.118,.070,y)
        if part=='shoes': kn=np.ones(n); an=sst(.135,.095,y)
        if part=='shorts': kn=kn*.25
        to=sst(.075,.125,z)*(part=='shoes')
        for k,w in(('L',l),('R',1-l)): W[:,IDX['thigh'+k]]+=upw*w*(1-kn); W[:,IDX['shin'+k]]+=upw*w*kn*(1-an); W[:,IDX['foot'+k]]+=upw*w*kn*an*(1-to); W[:,IDX['toe'+k]]+=upw*w*kn*an*to
    return W
FAT={'head':0,'neck':.35,'collar':.35,'collarR':.35,'jersey':1,'coat':1,'sleeves':.7,'shorts':1,'arms':.45,'legs':.7,'socks':.55,'shoes':0}
def box(*a): return (a[:3],a[3:])
def make(nm):
    res=[]
    if nm in('head','neck','collar','collarR'):
        for L in(0,1):
            if nm=='head': h=head_mesh(*((64,40) if L==0 else (28,18))); e=mc(ears,box(-.135,1.375,-.065,.135,1.485,.02),.0030 if L==0 else .0045,[760 if L==0 else 160])[0]; e=e+(grad(ears,e[0]),); res.append(cat([h,fixw(*e)]))
            elif nm=='neck': res.append(cat([neck_mesh(*((24,12) if L==0 else (12,6)))]))
            elif nm=='collar': res.append(cat([collar_polo(*((34,9) if L==0 else (18,6)))]))
            else: res.append(cat([ring(*((28,8) if L==0 else (14,5)))]))
        return res
    J=jersey_solid; hem=lambda v:(.792+.006*np.cos(v[:,0]*10)-v[:,1])
    P={ 'jersey':(J,box(-.30,.70,-.15,.30,1.30,.15),.0050,(3000,1000),[(hem,up),(armcut(.150),armin()),(neckhole,dn)]),
        'coat':(coat_solid,box(-.46,.50,-.19,.46,1.36,.17),.0060,(3400,1200),[(lambda v:.585-v[:,1],up),(armcut(.385),armin()),(lambda v:np.where(v[:,1]>1.16,.056+.012*sst(0,.05,v[:,2]+.014)-np.sqrt(v[:,0]**2+(v[:,2]+.014)**2)-np.clip(1.20-v[:,1],0,1)*1.6,-1.),dn)]),
        'sleeves':(sleeves,box(-.47,.85,-.08,.47,1.28,.08),.0050,(1500,520),[(armcut(.395),armin()),(armcut(.055,sgn=-1),armin(1))]),
        'shorts':(shorts_solid,box(-.23,.40,-.15,.23,.96,.15),.0055,(1800,600),[(lambda v:.505-.10*(np.abs(v[:,0])-.09)*0-.012*np.cos((v[:,2])*14)+.012-v[:,1],up),(lambda v:v[:,1]-.875,dn)]),
        'arms':(arms,box(-.58,.78,-.09,.58,1.27,.09),.0037,(3400,820),[]), 'legs':(legs,box(-.17,.33,-.10,.17,.80,.10),.0055,(1000,380),[]),
        'socks':(socks,box(-.15,.03,-.10,.15,.42,.09),.0045,(1200,380),[(lambda v:v[:,1]-.392,dn),(lambda v:.062-v[:,1],up)]), 'shoes':(shoes,box(-.17,-.006,-.10,.17,.145,.20),.0040,(2200,560),[]) }
    f,b,vx,tr,cuts=P[nm]; global EPS; EPS=NE.get(nm,.0012)
    for v,t in mc(f,b,vx,tr):
        o=clip(v,t,cuts,f) if cuts else fixw(v,t,grad(f,v,EPS))+(np.full(len(v),-1.),); res.append(o)
    return res
ORDER=['head','neck','jersey','collar','collarR','sleeves','shorts','arms','legs','socks','shoes','coat']
def headsdf(q): # approximation pour l'occlusion
    v=np.clip((q[...,1]-CH)/HH,0,1); a,f,b,c=hW(v)+1e-3,hF(v),hB(v),hC(v); z=q[...,2]-c; bz=np.where(z>0,f-c,c-b)+1e-3; k=np.sqrt((q[...,0]/a)**2+(z/bz)**2); d=(k-1)*np.minimum(a,bz); dy=np.maximum(np.maximum(CH-q[...,1],q[...,1]-CH-HH),0); return np.maximum(d,dy)
def one(nm):
    out=[]; body=lambda q: np.minimum.reduce([jersey_solid(q)+.003,shorts_solid(q)+.003,headsdf(q),legs(q),arms(q),shoes(q)]); g=body if nm!='coat' else (lambda q:np.minimum(coat_solid(q),headsdf(q)))
    for v,t,N,A in make(nm):
        ao=np.zeros(len(v))
        for h in(.012,.030,.060): ao+=np.clip(g(v+N*(h+.003))/h,0,1)
        ao=np.clip(ao/3,.09,1); 
        if nm in('collar','collarR'): ao[:]=1
        if nm=='head': ao[:]=1
        ao=np.where(A>=0,A,ao); W=weights(nm,v); o=np.argsort(-W,1)[:,:4]; w=np.take_along_axis(W,o,1); w/=np.maximum(w.sum(1,keepdims=True),1e-9); out.append((v,N,t,ao,o,w))
    return nm,out
if __name__=='__main__':
    import concurrent.futures as cf
    bones=[[b[0],b[1],*(REST[b[0]] if b[1]<0 else REST[b[0]]-REST[BONES[b[1]][0]])] for b in BONES]+[[a,IDX[p],*(REST[a]-REST[p])] for a,p in XB]
    meta={'bones':[[b[0],b[1],*[round(float(c),5) for c in b[2:]]] for b in bones],'parts':{}}; blob=bytearray()
    with cf.ProcessPoolExecutor(4) as ex: R=dict(ex.map(one,ORDER))
    for nm in ORDER:
        L=[]
        for v,N,t,ao,o,w in R[nm]:
            while len(blob)%4: blob+=b'\0'
            off=len(blob); q=np.round(w*255).astype(int); q[:,0]+=255-q.sum(1)
            blob+=np.round(v*16000).astype('<i2').tobytes(); blob+=np.round(np.clip(N,-1,1)*127).astype('i1').tobytes(); blob+=np.round(ao*255).astype('u1').tobytes(); blob+=o.astype('u1').tobytes(); blob+=q.astype('u1').tobytes()
            while len(blob)%2: blob+=b'\0'
            io=len(blob); blob+=t.astype('<u2').tobytes(); L.append([off,len(v),io,len(t)*3])
        meta['parts'][nm]={'fat':FAT[nm],'lod':L}; print(nm,[(l[1],l[3]//3) for l in L])
    open(OUT+'/body.bin','wb').write(blob); json.dump(meta,open(OUT+'/body.json','w'),separators=(',',':')); print(len(blob)//1024,'Ko')
