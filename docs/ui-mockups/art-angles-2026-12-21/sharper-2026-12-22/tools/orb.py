"""orb.py in.glb out.glb yfrac  : swaps the dull sphere on the figure's chest line for a glowing green glass one"""
import sys,numpy as np,trimesh
from trimesh.visual.material import PBRMaterial
a,b,yf=sys.argv[1],sys.argv[2],float(sys.argv[3])
sc=trimesh.load(a,process=False); g=[(n,m) for n,m in sc.geometry.items()]; V=np.concatenate([m.vertices for _,m in g]); lo,hi=V.min(0),V.max(0); H=hi[1]-lo[1]; print('box',lo,hi)
q0=np.array([float(sys.argv[4]) if len(sys.argv)>4 else 0.,lo[1]+yf*H]); d=np.hypot(V[:,0]-q0[0],V[:,1]-q0[1]); q=V[d<.022*H]; q=q[q[:,2]>np.percentile(q[:,2],97)-.02*H]
for _ in range(6):
    A=np.c_[2*q,np.ones(len(q))]; s,*_x=np.linalg.lstsq(A,(q**2).sum(1),rcond=None); c=s[:3]; r=np.sqrt(max(s[3]+c@c,0)); e=np.abs(np.linalg.norm(V-c,axis=1)-r); q=V[(e<.004*H)&(V[:,2]>c[2]-.2*r)]
    print('centre',c,'r/H',r/H,'points',len(q))
s=trimesh.creation.icosphere(subdivisions=5,radius=r*1.03); s.apply_translation(c)
from PIL import Image; from scipy import ndimage as nd
rng=np.random.default_rng(4); h_,w_=512,1024; yy,xx=np.mgrid[0:h_,0:w_].astype(float); N=lambda k:(lambda a:(a-a.mean())/a.std())(nd.gaussian_filter(rng.standard_normal((h_,w_)),k,mode='wrap'))
a1,b1=N(60),N(60); v=nd.map_coordinates(N(14),[(yy+a1*46)%h_,(xx+b1*70)%w_],order=1,mode='wrap'); v=1/(1+np.exp(-2.2*v)); f=nd.map_coordinates(N(3),[(yy+b1*40)%h_,(xx+a1*60)%w_],order=1,mode='wrap')*.05
t=np.clip(v+f,0,1)[...,None]; C=np.array([4,26,16])*(1-t)+np.array([38,150,84])*t+np.array([90,110,60])*np.clip(t-.8,0,1)*2; E=np.array([0,9,4])*(1-t)+np.array([10,84,42])*t**2
IM=lambda A:Image.fromarray(np.clip(A,0,255).astype(np.uint8)); n=(s.vertices-c)/np.linalg.norm(s.vertices-c,axis=1)[:,None]; uv=np.c_[np.arctan2(n[:,0],n[:,2])/(2*np.pi)+.5,np.arcsin(n[:,1])/np.pi+.5]
s.visual=trimesh.visual.TextureVisuals(uv=uv,material=PBRMaterial(name='orb',baseColorTexture=IM(C),emissiveTexture=IM(E),emissiveFactor=[1.,1.,1.],metallicFactor=0.,roughnessFactor=.05))
sc.add_geometry(s,geom_name='orb'); s.vertex_normals; [m.vertex_normals for _,m in g]; sc.export(b,include_normals=True); print('ok')
