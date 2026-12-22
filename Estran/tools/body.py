"""Corps des joueurs d'Estran : modelés en champs de distance (SDF), maillés, allégés, puis pesés sur le squelette.
Sortie : assets/body.json + body.bin (2 niveaux de détail). Les normales viennent du gradient du champ : ombrage parfaitement lisse."""
import sys, os, json, math
import numpy as np
from skimage.measure import marching_cubes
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
def interp(y,ys,vs): # spline douce
    from scipy.interpolate import PchipInterpolator
    o=np.argsort(ys); f=PchipInterpolator(np.array(ys)[o],np.array(vs)[o]); return f(np.clip(y,min(ys),max(ys)))
SG=(1,-1)
def side(s): return 'L' if s>0 else 'R'
ADIR={s:V(s*math.cos(ARM_A),-math.sin(ARM_A),0) for s in SG}; AUP={s:V(s*math.sin(ARM_A),math.cos(ARM_A),0) for s in SG}

# ---------- vêtements
def torso(p,ys,ax,bz,cz,n=2.4):
    y=p[...,1]; a=interp(y,ys,ax); b=interp(y,ys,bz); c=interp(y,ys,cz)
    q=(np.abs(p[...,0]/a)**n+np.abs((p[...,2]-c)/b)**n)**(1/n); return (q-1)*np.minimum(a,b)*.9
def jersey_solid(p,grow=0.,hem=.79,coat=False):
    ys=[.55,.70,.79,.90,1.00,1.10,1.20,1.27,1.32,1.36]
    ax=[.176,.164,.153,.136,.122,.127,.138,.128,.085,.052]; bz=[.144,.130,.119,.102,.091,.095,.098,.086,.066,.052]
    cz=[0,0,0,0,0,.002,.002,-.004,-.010,-.012]
    d=torso(p,ys,ax,bz,cz)-grow
    for s in SG:
        A=REST['arm'+side(s)]; D=ADIR[s]
        ln_=.36 if coat else .150
        sl=cap(p,A-D*.02,A+D*ln_,.060+grow,(.046 if coat else .073)+grow)
        d=smin(d,sl,.055)
    # plis : tension sous les bras, tissu qui tombe à la taille
    x,y,z=p[...,0],p[...,1],p[...,2]
    f=np.sin((y*1.0+np.abs(x)*.75)*62+z*9)*.0024*sst(1.16,1.02,y)*sst(.80,.88,y)*sst(.03,.10,np.abs(x))
    f+=np.sin(x*46+np.sin(y*30)*.6)*.0030*sst(.92,.80,y)
    return d-f
def jersey(p):
    d=jersey_solid(p); y=p[...,1]
    d=np.maximum(d,.79+.008*np.cos(p[...,0]*9)-y)                         # ourlet
    inner=jersey_solid(p)+.013
    d=np.maximum(d,-np.maximum(inner,y-.85))                               # creux sous l'ourlet
    for s in SG:
        A=REST['arm'+side(s)]; D=ADIR[s]; t=(p-A)@D
        r=ln(p-A-t[...,None]*D); on=np.where((t>.02)&(r<.12),t-.150,-1.)
        d=np.maximum(d,on); hole=np.maximum(cap(p,A+D*.10,A+D*.22,.052,.060),.118-t); d=np.maximum(d,-hole)
    # encolure
    neck=cap(p,V(0,1.28,-.012),V(0,1.42,.02),.056,.070); return np.maximum(d,-neck)
def collar(p):
    a=V(0,1.328,-.010); n=V(0,.94,.34); n/=ln(n); h=(p-a)@n; r=ln(p-a-h[...,None]*n); q=np.stack([r-.058-h*.25,h],-1); e=np.abs(q)-V(.0055,.012); return ln(np.maximum(e,0))+np.minimum(e.max(-1),0)-.0055
def shorts_solid(p,g=0.):
    d=torso(p,[.60,.74,.80,.86,.92],[.148,.142,.124,.104,.098],[.108,.104,.088,.072,.066],[0,-.004,-.004,-.003,0])-g; d=np.maximum(d,.70-p[...,1])
    for s in SG:
        leg=cap(p,V(s*.078,.80,-.002),V(s*.108,.52,.004),.076+g,.099+g); d=smin(d,leg,.03)
    x,y=np.abs(p[...,0]),p[...,1]; f=np.sin(np.arctan2(p[...,2],x-.1)*6+y*14)*.003*sst(.72,.56,y); return d-f
def shorts(p):
    d=shorts_solid(p); y=p[...,1]; d=np.maximum(d,np.maximum(.555-.02*(np.abs(p[...,0])-.1)/.1-y,y-.88))
    d=np.maximum(d,-np.maximum(shorts_solid(p)+.012,y-.61)); return np.maximum(d,-(np.abs(p[...,0])-.004)-(y-.735)*.6+np.minimum(0,0*y))
# ---------- peau
def hand(p,s,g=0.):
    H=REST['hand'+side(s)]; D=ADIR[s]; U=AUP[s]; Z=V(0,0,1.)
    q=np.stack([(p-H)@D,(p-H)@U,(p-H)@Z],-1)           # x: vers les doigts, y: dos de la main, z: côté pouce
    e=np.array([.034,.0135,.031]); palm=ell(q,V(.036,-.001,0),e*1.02)
    palm=smin(palm,cap(q,V(.018,0,.010),V(.066,.001,.021),.0135,.0115),.012); palm=smin(palm,cap(q,V(.018,0,-.010),V(.062,.001,-.021),.0135,.011),.012)
    d=palm
    for i,(z,l,r) in enumerate(((.0225,.054,.0088),(.0075,.061,.0092),(-.0075,.057,.0088),(-.0215,.046,.0078))):
        a=V(.066-.003*abs(i-1),.001,z); m=a+V(l*.52,-.004,z*.10); b=m+V(l*.46,-.012,z*.02)
        d=smin(d,smin(cap(q,a,m,r,r*.96),cap(q,m,b,r*.96,r*.80),.004),.005)
    a=V(.020,-.004,.024); m=V(.044,-.010,.046); b=V(.066,-.013,.054); d=smin(d,smin(cap(q,a,m,.0125,.0100),cap(q,m,b,.0100,.0084),.005),.010)
    return d-g
def arms(p):
    d=np.full(p.shape[:-1],9.)
    for s in SG:
        k=side(s); A,E,H=REST['arm'+k],REST['fore'+k],REST['hand'+k]; D=ADIR[s]
        u=cap(p,A,E,.0395,.0325); u=smin(u,ell(p,A+D*.11+V(0,.004,.010),V(.055,.036,.034)),.03)
        f=smin(cap(p,E,H,.0320,.0220),ell(p,E+D*.055+V(0,0,.004),V(.064,.0325,.0315)),.03)
        a=smin(u,f,.022); a=smin(a,hand(p,s),.016); d=np.minimum(d,a)
    return d
def legs(p):
    d=np.full(p.shape[:-1],9.)
    for s in SG:
        k=side(s); T,K,F=REST['thigh'+k],REST['shin'+k],REST['foot'+k]
        t=smin(cap(p,T,K+V(0,.02,0),.074,.047),ell(p,T+V(0,-.16,.014),V(.060,.15,.064)),.03)
        c=smin(cap(p,K,F,.044,.031),ell(p,K+V(0,-.115,-.018),V(.043,.115,.049)),.03); kn=ell(p,K+V(0,.006,.022),V(.034,.042,.034))
        d=np.minimum(d,smin(smin(t,c,.03),kn,.02))
    return d
def socks(p):
    d=legs(p)-.0065; y=p[...,1]; band=np.maximum(legs(p)-.0105,np.abs(y-.372)-.017); d=smin(d,band,.004)
    return np.maximum(np.maximum(d,y-.386),.06-y)
def shoes(p):
    d=np.full(p.shape[:-1],9.)
    for s in SG:
        q=p-V(s*.101,0,0); q=q.copy(); q[...,0]*=s; q[...,0]-= .010*sst(.02,.16,q[...,2])*1.0
        b=cap(q,V(0,.050,-.040),V(0,.047,.060),.041,.040); b=smin(b,ell(q,V(-.002,.040,.118),V(.047,.034,.066)),.035)
        b=smin(b,cap(q,V(-.002,.085,-.030),V(-.004,.125,-.022),.043,.043),.03)
        b=np.maximum(b,.020-q[...,1]); b=smax(b,q[...,1]-(.128-.10*sst(-.02,.09,q[...,2])*.9),.012)
        sole=np.maximum(ell(q,V(.0,.016,.045),V(.052,.030,.128)),np.abs(q[...,1]-.017)-.008)
        sole=np.minimum(sole,np.maximum(ell(q,V(.0,.016,-.030),V(.046,.03,.052)),np.abs(q[...,1]-.017)-.008)); b=smin(b,sole-.001,.004)
        for sx,sz in ((-.026,.125),(.026,.120),(-.030,.075),(.030,.070),(-.022,-.030),(.022,-.030)):
            c=V(sx,.004,sz); r=ln((q-c)[...,[0,2]])-.0085; b=np.minimum(b,np.maximum(r+(.010-q[...,1])*.15,np.abs(q[...,1]-.006)-.007))
        d=np.minimum(d,b)
    return d
# ---------- tête
def head(p):
    x,y,z=np.abs(p[...,0]),p[...,1],p[...,2]; q=np.stack([x,y,z],-1)
    d=ell(p,V(0,1.527,-.010),V(.100,.112,.114))
    jaw=ell(p,V(0,1.472,.022),V(.080,.078,.082)); d=smin(d,jaw,.05)
    d=smin(d,cap(q,V(0,1.402,.066),V(.045,1.440,.020),.0145,.028),.040)         # mâchoire en pointe
    d=smin(d,ell(q,V(.040,1.462,.066),V(.032,.030,.030)),.03)                   # joues
    d=smax(d,z-(.104-.9*(x*x)/.1),.022)                                        # visage plus plat (dessin animé)
    d=smax(d,-ell(q,V(.043,1.487,.122),V(.030,.022,.022)),.018)                 # creux des yeux
    d=smin(d,cap(p,V(0,1.480,.092),V(0,1.459,.1065),.0045,.0062),.012)          # nez
    d=smin(d,ell(p,V(0,1.427,.0905),V(.020,.0075,.010)),.012)                   # lèvres
    neck=cap(p,V(0,1.27,-.022),V(0,1.44,-.012),.049,.043); d=smin(d,neck,.020)
    # oreilles
    e=ell(q,V(.102,1.474,-.012),V(.014,.031,.022)); e=smax(e,-ell(q,V(.114,1.477,-.004),V(.010,.021,.0125)),.006); return smin(d,e,.008)
def coat(p):
    d=jersey_solid(p,.012,coat=True); y=p[...,1]; d=np.maximum(d,.56-y); d=np.maximum(d,-np.maximum(jersey_solid(p,0,coat=True),y-.64))
    for s in SG:
        A=REST['arm'+side(s)]; D=ADIR[s]; t=(p-A)@D; r=ln(p-A-t[...,None]*D); d=np.maximum(d,np.where((t>.05)&(r<.12),t-.375,-1.)); d=np.maximum(d,-np.maximum(cap(p,A+D*.33,A+D*.5,.040,.046),.345-t))
    d=np.maximum(d,-cap(p,V(0,1.31,-.010),V(0,1.45,.03),.056,.075))
    hood=np.maximum(np.abs(ell(p,V(0,1.335,-.075),V(.118,.070,.070)))-.012,-(p[...,2]+.0-(p[...,1]-1.33)*.9)*-1-.01)
    fr=np.maximum(np.abs(p[...,0])-.016,np.maximum(np.abs(y-.93)-.36,-p[...,2])); placket=np.maximum(jersey_solid(p,.018,coat=True),fr); d=np.minimum(d,np.maximum(placket,-np.maximum(jersey_solid(p,0,coat=True),y-3)))
    return smin(d,hood,.012)
PARTS={ # nom : (sdf, boîte, voxel, triangles HD, triangles BD)
 'head':(head,((-.135,1.27,-.14),(.135,1.66,.135)),.0042,2600,900),
 'jersey':(jersey,((-.33,.76,-.15),(.33,1.39,.15)),.0052,3000,1000),
 'collar':(collar,((-.09,1.27,-.10),(.09,1.40,.09)),.0036,420,150),
 'shorts':(shorts,((-.23,.50,-.15),(.23,.97,.15)),.0055,1700,560),
 'arms':(arms,((-.62,.82,-.09),(.62,1.34,.09)),.0040,3400,800),
 'legs':(legs,((-.20,.35,-.12),(.20,.74,.12)),.0055,1000,380),
 'socks':(socks,((-.17,.05,-.11),(.17,.40,.10)),.0045,1100,360),
 'shoes':(shoes,((-.18,-.006,-.10),(.18,.145,.20)),.0040,2200,560),
 'coat':(coat,((-.50,.52,-.20),(.50,1.45,.20)),.0062,3000,1100),
}
def grad(f,v,e=.0012):
    g=np.zeros_like(v)
    for i in range(3): o=np.zeros(3); o[i]=e; g[:,i]=f(v+o)-f(v-o)
    return g/np.maximum(ln(g)[:,None],1e-9)
def mesh(f,box,vx,tris):
    lo,hi=np.array(box[0]),np.array(box[1]); n=np.ceil((hi-lo)/vx).astype(int)+1; ax=[lo[i]+np.arange(n[i])*vx for i in range(3)]
    G=np.stack(np.meshgrid(*ax,indexing='ij'),-1); d=np.concatenate([f(G[i:i+16]) for i in range(0,n[0],16)])
    v,t,_,_=marching_cubes(d,0,spacing=(vx,)*3); v=v+lo; out=[]
    for k in tris:
        vv,tt=fs.simplify(v.astype('f4'),t.astype('i4'),target_count=k,agg=3) if len(t)>k else (v,t); vv=vv.astype(float)
        for _ in range(3): vv-=np.clip(f(vv),-.004,.004)[:,None]*grad(f,vv)*.8
        out.append((vv,tt))
    return out
def ring(A,K): # col : anneau propre, incliné vers l'avant
    c=V(0,1.330,-.008); n=V(0,.95,.30); n/=ln(n); ex=V(1.,0,0); ez=np.cross(ex,n); v=[];N=[];t=[]
    for i in range(A):
        a=i/A*2*math.pi; d=ex*math.sin(a)*1.02+ez*math.cos(a)
        for j in range(K):
            b=j/K*2*math.pi; v.append(c+d*(.0605+.0075*math.cos(b))+n*(.0165*math.sin(b))); q=d*math.cos(b)*2+n*math.sin(b); N.append(q/ln(q))
            t+=[[i*K+j,((i+1)%A)*K+j,i*K+(j+1)%K],[i*K+(j+1)%K,((i+1)%A)*K+j,((i+1)%A)*K+(j+1)%K]]
    v,N,t=np.array(v),np.array(N),np.array(t); a,b,cc=v[t[:,0]],v[t[:,1]],v[t[:,2]]; f=(np.cross(b-a,cc-a)*N[t[:,0]]).sum(-1)<0; t[f]=t[f][:,[0,2,1]]; return v,t,N
# ---------- os supplémentaires : doigts et pouces
XB=[]
for s in SG:
    k=side(s); H=REST['hand'+k]; D,U,Z=ADIR[s],AUP[s],V(0,0,1.)
    REST['fingA'+k]=H+D*.066; REST['fingB'+k]=H+D*.094+U*-.003; REST['thumb'+k]=H+D*.022-U*.004+Z*.026
    XB+=[('fingA'+k,'hand'+k),('fingB'+k,'fingA'+k),('thumb'+k,'hand'+k)]
NAMES=[b[0] for b in BONES]+[x[0] for x in XB]; IDX={n:i for i,n in enumerate(NAMES)}
def weights(part,v):
    n=len(v); W=np.zeros((n,len(NAMES))); x,y,z=v.T; S=np.where(x>=0,1,-1)
    if part in('head',):
        h=sst(1.395,1.440,y+np.clip(z,-1,.05)*.55); c=sst(1.335,1.285,y); W[:,IDX['head']]=h; W[:,IDX['chest']]=(1-h)*c; W[:,IDX['neck']]=(1-h)*(1-c); return W
    if part=='collar': W[:,IDX['chest']]=.6; W[:,IDX['neck']]=.4; return W
    if part in('jersey','coat'):
        c=sst(1.02,1.12,y); hp=sst(.99,.90,y); W[:,IDX['chest']]=c; W[:,IDX['hips']]=hp; W[:,IDX['spine']]=np.clip(1-c-hp,0,1)
        th=sst(.90,.62 if part=='coat' else .74,y)*(.75 if part=='coat' else .5)*(.55+.45*sst(-.04,.06,z)); l=sst(-.05,.05,x)
        for nm,w in(('thighL',l),('thighR',1-l)): W[:,IDX[nm]]+=W[:,IDX['hips']]*th*w
        W[:,IDX['hips']]*=1-th
    if part in('jersey','coat','arms'):
        A=np.zeros(n); 
        for s in SG:
            k=side(s); H=REST['arm'+k]; D=ADIR[s]; m=S==s; t=(v-H)@D; r=ln(v-H-t[:,None]*D)
            a=sst(-.055,.050,t)*(1 if part=='arms' else sst(.150,.080,r)); a=np.where(m,a,0)
            sh=np.where(m,sst(.02,.13,np.abs(x))*sst(1.12,1.25,y)*.65,0)*(1-a)
            if part=='arms': sh=np.where(m,1-a,0)
            W*= (1-(a+sh))[:,None] if part!='arms' else 1
            fo=sst(-.035,.035,t-L_ARM); hd=sst(-.022,.018,t-L_ARM-L_FORE)
            W[:,IDX['sh'+k]]+=sh; W[:,IDX['arm'+k]]+=a*(1-fo); W[:,IDX['fore'+k]]+=a*fo*(1-hd)
            q=v-REST['hand'+k]; qx,qz=q@D,z; th=sst(.024,.034,qz)*sst(.018,.032,qx)*sst(.062,.054,qx-(qz-.045)*.9)*sst(.034,.040,qz+np.clip(.050-qx,0,1)*.5)
            fa=sst(.058,.074,qx)*(1-th); fb=sst(.088,.102,qx)*(1-th); W[:,IDX['hand'+k]]+=a*hd*(1-th)*(1-fa); W[:,IDX['thumb'+k]]+=a*hd*th
            W[:,IDX['fingA'+k]]+=a*hd*fa*(1-fb); W[:,IDX['fingB'+k]]+=a*hd*fa*fb
    if part in('shorts','legs','socks','shoes'):
        l=sst(-.035,.035,x) if part=='shorts' else (x>0)*1.
        up=sst(.905,.745,y) if part=='shorts' else np.ones(n); W[:,IDX['hips']]=1-up
        kn=sst(.50,.41,y); an=sst(.118,.070,y); 
        if part=='shoes': kn=np.ones(n); an=sst(.135,.095,y); 
        to=sst(.075,.125,z)*(part=='shoes')
        for k,w in(('L',l),('R',1-l)):
            W[:,IDX['thigh'+k]]+=up*w*(1-kn); W[:,IDX['shin'+k]]+=up*w*kn*(1-an); W[:,IDX['foot'+k]]+=up*w*kn*an*(1-to); W[:,IDX['toe'+k]]+=up*w*kn*an*to
    return W
FAT={'head':0,'collar':.55,'jersey':1,'coat':1,'shorts':.9,'arms':.45,'legs':.7,'socks':.55,'shoes':0}
if __name__=='__main__':
    import concurrent.futures as cf
    AOF=lambda q: np.minimum.reduce([jersey_solid(q)+.004,shorts_solid(q)+.004,head(q),legs(q),arms(q),shoes(q)])
    def one(nm):
        f,box,vx,hi,lo=PARTS[nm]; res=[]
        if nm=='collar': meshes=[ring(28,8),ring(14,5)]
        else: meshes=[(v,t,grad(f,v)) for v,t in mesh(f,box,vx,(hi,lo))]
        for v,t,N in meshes:
            ao=np.zeros(len(v)); g=AOF if nm!='coat' else (lambda q:np.minimum(coat(q),head(q)))
            for h in(.012,.028,.055): ao+=np.clip(g(v+N*(h+.003))/h,0,1)
            ao=np.clip(ao/3,0,1); W=weights(nm,v); o=np.argsort(-W,1)[:,:4]; w=np.take_along_axis(W,o,1); w/=w.sum(1,keepdims=True)
            res.append((v,N,t,ao,o,w))
        return nm,res
    names=[b[0] for b in BONES]; bones=[[b[0],b[1],*(REST[b[0]] if b[1]<0 else REST[b[0]]-REST[BONES[b[1]][0]])] for b in BONES]+[[a,IDX[p],*(REST[a]-REST[p])] for a,p in XB]
    meta={'bones':[[b[0],b[1],*[round(float(c),5) for c in b[2:]]] for b in bones],'parts':{}}; blob=bytearray()
    with cf.ProcessPoolExecutor(4) as ex: R=dict(ex.map(one,PARTS))
    for nm in PARTS:
        L=[]
        for v,N,t,ao,o,w in R[nm]:
            while len(blob)%4: blob+=b'\0'
            off=len(blob); q=np.round(w*255).astype(int); q[:,0]+=255-q.sum(1)
            blob+=np.round(v*16000).astype('<i2').tobytes(); blob+=np.round(N*127).astype('i1').tobytes(); blob+=np.round(ao*255).astype('u1').tobytes()
            blob+=o.astype('u1').tobytes(); blob+=q.astype('u1').tobytes()
            while len(blob)%2: blob+=b'\0'
            io=len(blob); blob+=t.astype('<u2').tobytes(); L.append([off,len(v),io,len(t)*3])
        meta['parts'][nm]={'fat':FAT[nm],'lod':L}; print(nm,[(l[1],l[3]//3) for l in L])
    open(OUT+'/body.bin','wb').write(blob); json.dump(meta,open(OUT+'/body.json','w'),separators=(',',':')); print(len(blob)//1024,'Ko')
