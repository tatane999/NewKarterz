"""Capture de mouvement CMU (BVH, domaine libre) -> clips compressés sur le squelette d'Estran.
Usage : python tools/mocap.py sheet <fichiers...>   planche-contact d'un BVH entier
        python tools/mocap.py build                 écrit assets/clips.json + assets/clips.bin
"""
import sys, os, json, math
import numpy as np
from scipy.spatial.transform import Rotation as R
SRC = os.environ.get('CMU', '/home/user/una-dinosauria/cmu-mocap/data')
OUT = os.path.join(os.path.dirname(__file__), '..', 'assets')
TMP = os.environ.get('SCRATCH', '/tmp')

# os du jeu : (nom, parent, joint BVH, tête dans la pose de repos [m], Y haut, face à +Z, gauche = +X)
HIP = 0.88
BONES = [ # proportions « dessin animé » : cinq têtes et demie, épaules étroites, cou fin
 ('hips',-1,'Hips',(0,HIP,0)), ('spine',0,'Spine',(0,0.955,-0.004)), ('chest',1,'Spine1',(0,1.065,-0.004)),
 ('neck',2,'Neck1',(0,1.255,-0.014)), ('head',3,'Head',(0,1.325,-0.006)),
 ('shL',2,'LeftShoulder',(0.026,1.222,-0.004)), ('armL',5,'LeftArm',(0.116,1.212,-0.008)), ('foreL',6,'LeftForeArm',None), ('handL',7,'LeftHand',None),
 ('shR',2,'RightShoulder',(-0.026,1.222,-0.004)), ('armR',9,'RightArm',(-0.116,1.212,-0.008)), ('foreR',10,'RightForeArm',None), ('handR',11,'RightHand',None),
 ('thighL',0,'LeftUpLeg',(0.074,0.84,0)), ('shinL',13,'LeftLeg',(0.080,0.455,0.006)), ('footL',14,'LeftFoot',(0.084,0.085,-0.018)), ('toeL',15,'LeftToeBase',(0.090,0.03,0.095)),
 ('thighR',0,'RightUpLeg',(-0.074,0.84,0)), ('shinR',17,'RightLeg',(-0.080,0.455,0.006)), ('footR',18,'RightFoot',(-0.084,0.085,-0.018)), ('toeR',19,'RightToeBase',(-0.090,0.03,0.095)),
]
ARM_A = math.radians(42)            # bras au repos, 42° sous l'horizontale
L_ARM, L_FORE, L_HAND = 0.222, 0.205, 0.085
def rest():
    p = {}
    for n,_,_,h in BONES:
        if h: p[n] = np.array(h, float)
    for s,sg in (('L',1),('R',-1)):
        d = np.array([sg*math.cos(ARM_A), -math.sin(ARM_A), 0.0])
        p['fore'+s] = p['arm'+s] + d*L_ARM
        p['hand'+s] = p['fore'+s] + d*L_FORE
    return p
REST = rest()

class Bvh:
    def __init__(s, path):
        t = open(path).read().split('MOTION'); s.names=[]; s.par=[]; s.off=[]; s.ch=[]
        stack=[]; end=False
        for l in t[0].splitlines():
            w = l.split()
            if not w: continue
            if w[0] in ('ROOT','JOINT'):
                s.names.append(w[1]); s.par.append(stack[-1] if stack else -1); s.off.append(None); s.ch.append([]); cur=len(s.names)-1
            elif w[0]=='End': end=True
            elif w[0]=='{': stack.append(-9 if end else len(s.names)-1)
            elif w[0]=='}':
                if stack.pop()==-9: end=False
            elif w[0]=='OFFSET' and not end: s.off[stack[-1]] = np.array([float(x) for x in w[1:4]])
            elif w[0]=='CHANNELS': s.ch[stack[-1]] = w[2:]
        m = t[1].strip().splitlines()
        s.dt = float(m[1].split(':')[1]); s.data = np.array([[float(x) for x in l.split()] for l in m[2:]])
        s.idx = {n:i for i,n in enumerate(s.names)}
    def world(s, step=1):
        d = np.vstack([s.data[:1], s.data[1::step]]); n=len(d); W=[None]*len(s.names); P=[None]*len(s.names); c=0
        for j in range(len(s.names)):
            ch = s.ch[j]; v = d[:,c:c+len(ch)]; c+=len(ch); off = np.tile(s.off[j],(n,1))
            if len(ch)==6: off = v[:,:3]; v=v[:,3:]
            r = R.from_euler('ZYX', v, degrees=True)      # ordre des canaux Z Y X (intrinsèque)
            if s.par[j]<0: W[j]=r; P[j]=off
            else: W[j]=W[s.par[j]]*r; P[j]=P[s.par[j]]+W[s.par[j]].apply(off)
        return W,P

def load(name, fps=30):
    s = int(name.split('_')[0]); b = Bvh(f'{SRC}/{s:03d}/{name}.bvh'); step = max(1, round(1/(b.dt*fps)))
    W,P = b.world(step); n = len(P[0])-1
    hip0 = P[0][0][1]; foot0 = min(P[b.idx['LeftToeBase']][0][1], P[b.idx['RightToeBase']][0][1])
    k = HIP/(hip0-foot0+0.6)                               # échelle : hauteur de bassin
    D = []
    for bn,_,jn,_ in BONES:
        w = W[b.idx[jn]]; D.append(w[1:]*w[0].inv())
    hips = P[0][1:]*k; hips[:,1] -= (foot0-0.6)*k
    return D, hips, n

def to_local(D, n):
    """rotations monde (relatives à la pose en T) -> rotations locales du squelette au repos bras baissés"""
    W=[]
    for i,(bn,p,_,_) in enumerate(BONES):
        w = D[i]
        if bn[:-1] in ('arm','fore','hand'):
            sg = 1 if bn[-1]=='L' else -1
            w = w*R.from_rotvec([0,0,-sg*ARM_A]).inv()
        W.append(w)
    L=[]
    for i,(bn,p,_,_) in enumerate(BONES): L.append(W[i] if p<0 else W[p].inv()*W[i])
    return W,L

def fk(L, hips):
    W=[];P=[]
    for i,(bn,p,_,_) in enumerate(BONES):
        if p<0: W.append(L[i]); P.append(hips)
        else: W.append(W[p]*L[i]); P.append(P[p]+W[p].apply(np.tile(REST[bn]-REST[BONES[p][0]],(len(hips),1))))
    return W,P

def draw_sheet(rows, path, cw=74, chh=118, cols=20):
    from PIL import Image, ImageDraw
    im = Image.new('RGB',(cw*cols+70, chh*len(rows)),'white'); dr=ImageDraw.Draw(im)
    for r,(label,L,hips,frames,yaw) in enumerate(rows):
        W,P = fk(L,hips); dr.text((2,r*chh+4),label,fill='black'); dr.line((0,r*chh,im.width,r*chh),fill='#ccc')
        fr = np.linspace(frames[0],frames[1]-1,cols).astype(int); c,s = math.cos(yaw),math.sin(yaw)
        head = W[4].apply(np.tile([0,0.2,0],(len(hips),1)))+P[4]
        for q,f in enumerate(fr):
            ox=70+q*cw+cw/2; oy=(r+1)*chh-12; base=P[0][f]
            def pt(v): return (ox+((v[0]-base[0])*c+(v[2]-base[2])*s)*48, oy-v[1]*48)
            for i,(bn,p,_,_) in enumerate(BONES):
                if p<0: continue
                col = '#d33' if bn.endswith('L') else ('#26c' if bn.endswith('R') else '#222')
                dr.line([pt(P[p][f]),pt(P[i][f])],fill=col,width=2)
            h=pt(head[f]); dr.ellipse((h[0]-5,h[1]-6,h[0]+5,h[1]+6),outline='#222'); dr.line([pt(P[4][f]),h],fill='#222')
            fw=pt(head[f]+W[4].apply(np.tile([0,0,.18],(len(hips),1)))[f]); dr.line([h,fw],fill='#090')
            dr.text((ox-14,oy),str(f),fill='#999')
    im.save(path)

if __name__=='__main__' and sys.argv[1]=='sheet':
    rows=[]
    for a in sys.argv[3:]:
        nm,_,rg = a.partition(':'); D,h,n = load(nm); _,L = to_local(D,n)
        f0,f1 = (map(int,rg.split('-')) if rg else (0,n)); rows.append((f'{nm}\n{n}f',L,h,(f0,min(f1,n)),math.pi/2*0.8))
    draw_sheet(rows, sys.argv[2])

# nom : (fichier, début, fin, boucle(min,max) ou None)
CLIPS = {
 'idle':('77_02',60,225,(80,150)), 'wait':('141_20',95,190,None), 'ready':('102_27',7,40,(14,30)),
 'walk':('07_01',4,79,(28,38)), 'jog':('16_35',0,41,(18,26)), 'sprint':('09_01',0,37,(17,24)),
 'kick':('11_01',84,142,None), 'kick2':('10_06',80,128,None), 'volley':('75_16',42,74,None),
 'backflip':('88_01',1,46,None), 'layout':('87_03',22,58,None), 'sideflip':('90_08',38,74,None), 'twist':('85_01',104,206,None),
 'spinjump':('75_08',56,98,None), 'roll':('127_23',0,62,None), 'flykick':('90_05',26,98,None), 'tornado':('88_06',0,42,None),
 'aerial':('87_01',26,112,None), 'feint':('102_18',0,46,None), 'spin':('102_11',0,44,None),
 'fall':('90_18',12,62,None), 'slip':('90_17',62,128,None), 'getup':('140_01',36,140,None), 'stop':('127_05',4,62,None),
 'joy':('142_09',50,132,None), 'happy':('79_69',22,182,None), 'flex':('79_94',56,178,None), 'sad':('79_71',22,112,None),
 'talk':('80_14',44,364,(120,300)), 'argue':('80_48',40,246,None), 'laugh':('79_70',20,162,None), 'wave':('141_16',0,58,None),
 'cast':('120_03',62,196,None), 'jump':('118_05',28,104,None), 'pitch':('124_01',72,136,None), 'punch':('144_20',236,340,None),
 'helico':('85_08',116,222,None), 'getback':('77_01',0,120,(60,110)),
 # match : recul et pas chassés en défense, célébrations
 'back':('143_39',14,135,(26,46)), 'side':('143_40',20,150,(22,46)), 'avion':('143_36',10,166,None), 'roue':('144_01',246,350,None), 'macarena':('143_35',160,292,None),
 'poulet':('143_34',4,160,None), 'tope':('141_22',10,46,None), 'genoux':('14_06',395,570,(24,44)), 'etire':('141_13',8,84,None),
 # habitants : métiers, attentes, démarches, gestes de conversation
 'peche':('79_34',88,158,(46,66)), 'melange':('79_13',30,142,(34,70)), 'marteau':('62_07',58,212,(26,60)), 'balai':('13_23',400,560,(24,70)), 'corde':('62_21',290,720,(40,100)),
 'mange':('79_15',34,190,(60,140)), 'ecrit':('79_31',28,118,(30,76)), 'boit':('79_38',24,124,None), 'assis':('14_30',480,612,(40,110)), 'pensif':('13_04',395,540,(50,120)),
 'vieux':('137_32',130,900,(90,150)), 'ado':('137_19',420,1200,(90,150)), 'dame':('137_23',700,1130,(90,150)), 'costaud':('137_41',60,900,(90,150)),
 'pasvieux':('142_07',60,1500,(30,56)), 'pasenfant':('142_01',60,620,(24,44)), 'pascool':('142_04',90,560,(26,44)),
 'epaules':('141_21',10,46,None), 'montre':('14_24',672,768,None), 'salut':('111_02',22,96,None), 'main_':('141_23',4,60,None), 'piano':('79_18',36,168,(30,100)),
}
def build():
    from scipy.ndimage import gaussian_filter1d
    meta={'bones':[[b[0],b[1],*[round(float(x),4) for x in (REST[b[0]] if b[1]<0 else REST[b[0]]-REST[BONES[b[1]][0]])]] for b in BONES],
          'hip':HIP,'fps':30,'clips':{}}
    blob=bytearray(); rows=[]
    for nm,(f,a,b,loop) in CLIPS.items():
        if not os.path.exists(f"{SRC}/{int(f.split('_')[0]):03d}/{f}.bvh"): print('absent',f); continue
        D,h,n = load(f); b=min(b,n); D=[d[a:b] for d in D]; h=h[a:b].copy(); n=b-a
        if nm.startswith('pas'):   # démarches filmées en rond : on garde la portion la plus droite
            w=70; g=[np.linalg.norm((h[i+w]-h[i])[[0,2]]) for i in range(0,n-w)]; i=int(np.argmax(g)); D=[d[i:i+w] for d in D]; h=h[i:i+w].copy(); n=w
        # face à +Z au départ (ou dans le sens de la course)
        if loop and nm in('walk','jog','sprint','pasvieux','pasenfant','pascool'): v=h[-1]-h[0]
        else: v=D[0][:3].apply([0,0,1]).mean(0)
        yaw=math.atan2(v[0],v[2]); Y=R.from_rotvec([0,-yaw,0]); D=[Y*d for d in D]; h=Y.apply(h-[h[0][0],0,h[0][2]])
        W,L=to_local(D,n); speed=0
        if loop:
            _,P=fk(L,h*[0,1,0]); X=np.stack(P,1); best=(1e9,0,0); lo,hi=loop
            for i in range(0,n-lo-3):
                for l in range(lo,min(hi,n-i-3)+1):
                    e=((X[i:i+3]-X[i+l:i+l+3])**2).sum()/3
                    if e<best[0]: best=(e,i,l)
            e,i,l=best; k=max(2,min(6,l//5)); dv=(h[i+l]-h[i])/(l/30); speed=float(dv[0] if nm=='side' else dv[2])
            q=[]
            for r in L:
                Q=r.as_quat()[i:i+l].copy(); T=r.as_quat()
                for t in range(k):
                    w=(t+1)/(k+1); A=Q[l-k+t]; j=i-k+t
                    Bq=T[j] if j>=0 else T[0]
                    if np.dot(A,Bq)<0: Bq=-Bq
                    Q[l-k+t]=A*(1-w)+Bq*w
                q.append(R.from_quat(Q))
            L=q; hh=h[i:i+l].copy(); drift=np.linspace(0,1,l,endpoint=False)[:,None]*(h[i+l]-h[i]); hh-=drift*[1,0,1]; hh[:,0]-=hh[:,0].mean(); hh[:,2]-=hh[:,2].mean()
            for t in range(k):
                w=(t+1)/(k+1); hh[l-k+t]=hh[l-k+t]*(1-w)+hh[0]*w
            h=hh; n=l
        _,P=fk(L,h); X=np.stack(P,1); low=np.minimum(X[:,16,1],X[:,20,1]).min() if nm!='getup' else X[:,:,1].min()+0.0
        h[:,1]-=low-0.022
        Q=np.stack([r.as_quat() for r in L],1)              # n,21,4
        for t in range(1,n):
            s=(Q[t]*Q[t-1]).sum(-1)<0; Q[t][s]*=-1
        if not loop: Q=gaussian_filter1d(Q,.6,axis=0); Q/=np.linalg.norm(Q,axis=-1,keepdims=True)
        off=len(blob); blob+=np.round(Q*32767).astype('<i2').tobytes(); blob+=np.round(h*4000).astype('<i2').tobytes()
        meta['clips'][nm]={'o':off,'n':n,'loop':bool(loop),'v':round(speed,3)}
        rows.append((f'{nm}\n{n}f {speed:.1f}',[R.from_quat(Q[:,i]) for i in range(21)],h,(0,n),math.pi/2*.75))
        print(f'{nm:9s} {n:4d} v={speed:.2f}'+(f' err={best[0]:.4f}' if loop else ''))
    os.makedirs(OUT,exist_ok=True); open(OUT+'/clips.bin','wb').write(blob); json.dump(meta,open(OUT+'/clips.json','w'),separators=(',',':'))
    print(len(blob)//1024,'Ko'); return rows
if __name__=='__main__' and sys.argv[1]=='build':
    rows=build(); draw_sheet(rows[:19],TMP+'/c1.png',chh=104); draw_sheet(rows[19:36],TMP+'/c2.png',chh=104); draw_sheet(rows[36:52],TMP+'/c3.png',chh=104); draw_sheet(rows[52:],TMP+'/c4.png',chh=104)
