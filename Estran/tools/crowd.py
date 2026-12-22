"""Assemble le public : deux rendus du studio (fond noir, fond blanc) → atlas détouré assets/crowd.webp. usage : crowd.py noir.png blanc.png"""
import sys, os, numpy as np
from PIL import Image
b,w=[np.asarray(Image.open(p).convert('RGB')).astype('f4')/255 for p in sys.argv[1:3]]; a=np.clip(1-(w-b).mean(-1),0,1); c=np.where(a[...,None]>.02,b/np.maximum(a[...,None],.02),0)
from scipy.ndimage import distance_transform_edt
i=distance_transform_edt(a<.5,return_distances=False,return_indices=True); c=np.where(a[...,None]<.5,c[i[0],i[1]],c)
o=Image.fromarray((np.dstack([np.clip(c,0,1),a])*255).astype('u1'),'RGBA'); p=os.path.join(os.path.dirname(__file__),'../assets/crowd.webp'); o.save(p,quality=82,method=6,exact=True); print(o.size,os.path.getsize(p)//1024,'Ko')
