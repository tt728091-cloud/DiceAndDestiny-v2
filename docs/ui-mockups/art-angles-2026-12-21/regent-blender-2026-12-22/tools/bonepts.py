"""Dense points on the bone surfaces (about 1 mm apart), so 'distance to bone' is smooth and not dotted."""
import numpy as np
def bonepts(R,step=.0011):
    d=np.load(R+'/work/posed.npz'); g=np.random.default_rng(1); out=[]
    for k in d.files:
        if not k.endswith('|v') or k.startswith('teeth'): continue
        v=d[k].astype(np.float64); t=d[k[:-2]+'|t']; a,b,c=v[t[:,0]],v[t[:,1]],v[t[:,2]]; A=np.linalg.norm(np.cross(b-a,c-a),axis=1)/2; n=int(A.sum()/step**2)+1; i=g.choice(len(t),n,p=A/A.sum()); r=np.sqrt(g.random(n))[:,None]; s=g.random(n)[:,None]; out+= [a[i]*(1-r)+b[i]*r*(1-s)+c[i]*r*s, v]
    return np.concatenate(out)
