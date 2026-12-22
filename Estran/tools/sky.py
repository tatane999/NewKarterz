"""Nuages peints : bouffées sphériques ombrées en aplats, bords nets, base estompée. Sortie : assets/clouds.webp (2048×1024, 8 nuages)."""
import numpy as np, os
from PIL import Image, ImageFilter
OUT=os.path.join(os.path.dirname(__file__),'..','assets'); rng=np.random.default_rng(12)
def cloud(W,H,kind):
    S=2; w,h=W*S,H*S; Y,X=np.mgrid[0:h,0:w].astype('f4'); X=X/h; Y=1-Y/h; A=w/h; hz=np.full((h,w),-1.,'f4'); nx=np.zeros((h,w),'f4'); ny=np.zeros((h,w),'f4'); nz=np.zeros((h,w),'f4'); 
    P=[]; base=.16
    if kind=='cumulus':
        T=[(A*.5+rng.uniform(-.5,.5),.62,.27),(A*.5-.75,.36,.24),(A*.5+.80,.42,.25),(A*.5-1.25,.17,.20),(A*.5+1.30,.20,.20)]
        for cx,ht,wd in T:
            for i in range(int(22+ht*40)): u=rng.uniform(0,1)**.85; P.append((cx+rng.normal(0,wd*(1-u*.6)),base+.05+u*ht,rng.uniform(.075,.13)*(1.15-.4*u),rng.uniform(-.05,.09)))
        for i in range(34): P.append((A/2+rng.uniform(-1.5,1.5),base+.05+rng.uniform(0,.08),rng.uniform(.06,.11),0))
    elif kind=='tour':
        for i in range(64): u=rng.uniform(0,1)**.8; x=A/2+rng.normal(0,.24*(1-u*.5)+.03)+.10*u; P.append((x,base+.05+u*.66,rng.uniform(.075,.135)*(1.12-.35*u),rng.uniform(-.05,.09)))
        for i in range(30): P.append((A/2+rng.uniform(-.85,.85),base+.05+rng.uniform(0,.09),rng.uniform(.06,.11),0))
    else:
        for k in range(4):
            cx,cy=rng.uniform(.7,A-.7),base+.12+k*.13
            for i in range(26): t=rng.uniform(-1,1); P.append((cx+t*.6,cy+rng.normal(0,.012),.045*(1-abs(t)**1.6)+.012,0))
    Q=list(P)
    for (x,y,r,z) in P: # petites bouffées sur le pourtour
        for _ in range(5 if kind!='voile' else 0):
            a=rng.uniform(-.3,np.pi+.3); Q.append((x+np.cos(a)*r*.86,y+np.sin(a)*r*.86,r*rng.uniform(.28,.46),z+r*.35))
    for x,y,r,z in Q:
        x0,x1=max(0,int((x-r)*h)),min(w,int((x+r)*h)+2); y0,y1=max(0,int((1-y-r)*h)),min(h,int((1-y+r)*h)+2)
        if x1<=x0 or y1<=y0: continue
        dx=(X[y0:y1,x0:x1]-x)/r; dy=(Y[y0:y1,x0:x1]-y)/r; q=1-dx*dx-dy*dy; m=q>0; HH=np.where(m,z+r*np.sqrt(np.maximum(q,0)),-1); s=hz[y0:y1,x0:x1]; b=HH>s
        s[b]=HH[b]; nx[y0:y1,x0:x1][b]=dx[b]; ny[y0:y1,x0:x1][b]=dy[b]; nz[y0:y1,x0:x1][b]=np.sqrt(np.maximum(q,0))[b]
    a=(hz>-.9).astype('f4'); l=(-nx*.42+ny*.74+nz*.42); hgt=np.clip((Y-base)/.75,0,1); l=l*.62+hgt*.62-.10+.03*np.sin(X*31+Y*17)
    def st(e,s=.018): return np.clip((l-e)/s+.5,0,1)[...,None]
    c0,c1,c2,c3=[np.array(c,'f4') for c in((.60,.70,.88),(.75,.83,.95),(.90,.94,.99),(1.,1.,1.))]
    c=c0+(c1-c0)*st(.18); c=c+(c2-c)*st(.40); c=c+(c3-c)*st(.60)
    fade=np.clip((Y-base*.45)/(.20 if kind!='voile' else .1),0,1); fade=fade*fade*(3-2*fade); a=a*fade
    im=Image.fromarray((np.dstack([c,a])*255).astype('u1'),'RGBA').resize((W,H),Image.LANCZOS); return im
im=Image.new('RGBA',(2048,1024),(255,255,255,0))
for i,k in enumerate(['cumulus','tour','cumulus','voile','cumulus','tour','voile','cumulus']):
    im.paste(cloud(1024,256,k),((i%2)*1024,(i//2)*256))
px=np.array(im); px[...,:3][px[...,3]==0]=(235,241,250); Image.fromarray(px,'RGBA').save(OUT+'/clouds.webp',quality=86,alpha_quality=88,method=6); print(os.path.getsize(OUT+'/clouds.webp')//1024,'Ko')
