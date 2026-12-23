"""Vérifie que chaque tête est une surface fermée (caractéristique d’Euler 2, aucun bord libre) : un nombre plus petit veut dire un trou, comme celui qu’il y avait derrière le nez.
python tools/perso/ferme.py dossier_npz"""
import numpy as np, sys, glob
r=[]
for f in sorted(glob.glob(sys.argv[1]+'/v_*.npz')):
    d=np.load(f); k=[k for k in d.files if k.startswith('t_') and k.endswith('.idx')][0]; b=k[:-4]; I=d[k].astype(int).reshape(-1,3); p=np.round(d[b+'.pos'].astype(float).reshape(-1,3),5)
    u,inv=np.unique(p,axis=0,return_inverse=True); T=inv.ravel()[I]; T=T[(T[:,0]!=T[:,1])&(T[:,1]!=T[:,2])&(T[:,0]!=T[:,2])]
    E=np.sort(np.vstack([T[:,[0,1]],T[:,[1,2]],T[:,[2,0]]]),axis=1); e,c=np.unique(E,axis=0,return_counts=True); chi=len(np.unique(T))-len(e)+len(T); r.append((f.split('v_')[1][:-4],int(chi),int((c==1).sum())))
print(' '.join('%s:%d/%d'%x for x in r))
