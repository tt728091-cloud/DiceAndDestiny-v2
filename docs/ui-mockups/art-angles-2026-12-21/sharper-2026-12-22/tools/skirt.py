"""skirt.py in.glb out.glb top bottom : drapes a torn cloth round the back of the hips (fractions of the height), leaving the tail through it"""
import sys,numpy as np,trimesh
from PIL import Image; from scipy import ndimage as nd
from trimesh.visual.material import PBRMaterial
a,b,yt,yb=sys.argv[1],sys.argv[2],float(sys.argv[3]),float(sys.argv[4]); sc=trimesh.load(a,process=False); V=np.concatenate([m.vertices for m in sc.geometry.values()]); lo,hi=V.min(0),V.max(0); H=hi[1]-lo[1]; Y=(V[:,1]-lo[1])/H
w=V[(Y>.40)&(Y<.47)&(np.abs(V[:,0]-(lo[0]+hi[0])/2)<.2*H)]; c=np.median(w,0); print('H',H,'pelvis',c,'box',lo,hi)
A=np.linspace(np.radians(72),np.radians(288),220); T=np.linspace(0,1,70); rng=np.random.default_rng(7)
th=np.arctan2(V[:,0]-c[0],V[:,2]-c[2])%(2*np.pi); r=np.hypot(V[:,0]-c[0],V[:,2]-c[2]); R=np.zeros((len(T),len(A)))
for i,t in enumerate(T):
    y=yt+(yb-yt)*t; s=np.abs(Y-y)<.02
    for j,an in enumerate(A):
        q=r[s&(np.abs(th-an)<.07)&(r<.27*H)]; R[i,j]=np.percentile(q,92) if len(q)>5 else np.nan
k=np.isnan(R); idx=nd.distance_transform_edt(k,return_distances=False,return_indices=True); R=R[tuple(idx)]; R=nd.median_filter(R,9); R=np.maximum.accumulate(nd.gaussian_filter(R,(5,7)),0)   # cloth never tucks back in
n=lambda s:(lambda x:(x-x.mean())/x.std())(nd.gaussian_filter1d(rng.standard_normal(len(A)),s,mode='nearest')); fold=n(5)*.010*H; rag=np.clip(1-.10*np.abs(n(4))-.05*np.abs(n(1.5)),.55,1)
P=np.zeros((len(T),len(A),3)); uv=np.zeros((len(T),len(A),2))
for i,t in enumerate(T):
    y=yt+(yb-yt)*t*rag; rr=R[i]+.014*H+fold*t*1.6+.02*H*t; P[i,:,0]=c[0]+np.sin(A)*rr; P[i,:,2]=c[2]+np.cos(A)*rr; P[i,:,1]=lo[1]+y*H; uv[i,:,0]=np.linspace(0,1,len(A)); uv[i,:,1]=1-t
I=np.arange(P.shape[0]*P.shape[1]).reshape(P.shape[:2]); f=np.concatenate([np.stack([I[:-1,:-1],I[1:,:-1],I[1:,1:]],-1).reshape(-1,3),np.stack([I[:-1,:-1],I[1:,1:],I[:-1,1:]],-1).reshape(-1,3)])
N=lambda s,h=1024,w=2048:(lambda x:(x-x.mean())/x.std())(nd.gaussian_filter(rng.standard_normal((h,w)),s,mode='wrap')); yy=np.linspace(0,1,1024)[:,None]
st=N((40,3)); k=1+.10*N(40)+.13*st+.06*N(1.2)-.35*yy**2; C=np.array([74,27,30])*k[...,None]; C=C*(1-.5*np.clip(N(18)-1.2,0,1)[...,None]); im=Image.fromarray(np.clip(C,0,255).astype(np.uint8))
m=trimesh.Trimesh(P.reshape(-1,3),f,process=False); m.visual=trimesh.visual.TextureVisuals(uv=uv.reshape(-1,2),material=PBRMaterial(name='cloth',baseColorTexture=im,metallicFactor=0.,roughnessFactor=.8,doubleSided=True)); m.vertex_normals; [g.vertex_normals for g in sc.geometry.values()]; sc.add_geometry(m,geom_name='cloth'); sc.export(b,include_normals=True); print('ok')
