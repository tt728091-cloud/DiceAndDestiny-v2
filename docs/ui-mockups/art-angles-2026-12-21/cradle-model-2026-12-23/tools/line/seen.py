"""what the front of the model shows: red = not the drawing -> shot/seen.png"""
from k import *
b=np.load('work/body.npz'); v,f,kd=b['v'],b['f'],b['kd']; keep=np.ones(len(f),bool)
if os.path.exists('work/drop.npy'): dr=np.load('work/drop.npy'); keep[dr]=False; print('dropped',len(dr) if dr.dtype!=bool else dr.sum())
F=f[keep]; p,zv=proj(v); zb,fi,bc=ras(p,zv,F,Q,Q); A=np.load('work/atlas.npz'); print(A.files); own=np.load('work/own.npy'); face=A['face']; 
from scipy.spatial import cKDTree
hit=fi>=0; tri=F[fi[hit]]; w=bc[hit]; P=v[tri[:,0]]*(1-w[:,:1]-w[:,1:])+v[tri[:,1]]*w[:,:1]+v[tri[:,2]]*w[:,1:]; d,j=cKDTree(A['pos']).query(P,workers=12); o=np.zeros((Q,Q),np.float32); o[hit]=own[j]; g=np.asarray(Image.open('art/drawing.png').convert('L')).astype(float); bad=hit&(o<.35); print('front dots not drawn: %.3f'%(bad.sum()/hit.sum())); im=np.dstack([g]*3)*.6; im[bad]=[255,40,40]; Image.fromarray(im.astype(np.uint8)).resize((1024,1024),Image.LANCZOS).save('shot/seen.png')
