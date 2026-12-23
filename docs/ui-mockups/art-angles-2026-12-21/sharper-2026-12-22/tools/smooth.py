"""smooth.py in.glb out.glb : joins the shading across seams so curved surfaces stop looking faceted (shape and paint untouched)"""
import sys,json,struct,numpy as np
from scipy import sparse as sp
b=bytearray(open(sys.argv[1],'rb').read()); n=struct.unpack('<I',b[12:16])[0]; J=json.loads(b[20:20+n]); base=28+n
def acc(i):
    a=J['accessors'][i]; v=J['bufferViews'][a['bufferView']]; k={'SCALAR':1,'VEC2':2,'VEC3':3}[a['type']]; d={5125:np.uint32,5126:np.float32,5123:np.uint16}[a['componentType']]; o=base+v.get('byteOffset',0)+a.get('byteOffset',0); return np.frombuffer(b,d,a['count']*k,o).reshape(-1,k),o
P=J['meshes'][0]['primitives'][0]; V,_=acc(P['attributes']['POSITION']); F=acc(P['indices'])[0].reshape(-1,3).astype(np.int64); print('attributes',list(P['attributes']),V.shape,F.shape)
N0,off=acc(P['attributes']['NORMAL'])
key=np.round(V.astype(np.float64)*2e5).astype(np.int64); _,g=np.unique(key,axis=0,return_inverse=True); g=g.ravel(); W=F.copy()
X=V.astype(np.float64); fn=np.cross(X[F[:,1]]-X[F[:,0]],X[F[:,2]]-X[F[:,0]])          # area weighted
fu=fn/(np.linalg.norm(fn,axis=1,keepdims=True)+1e-20)
# a face corner takes every face around the same point that bends less than ~70 degrees from its own
c_v=F.ravel(); c_f=np.repeat(np.arange(len(F)),3); G=sp.csr_matrix((np.ones(len(c_v),np.float32),(g[c_v],c_f)),shape=(g.max()+1,len(F)))
nv=np.zeros((len(V),3)); [np.add.at(nv[:,k],c_v,fn[c_f,k]) for k in range(3)]; nv/=np.linalg.norm(nv,axis=1,keepdims=True)+1e-20
out=nv.copy()
for it in range(2):
    # pairs (vertex, face at the same point)
    M=sp.csr_matrix((np.ones(len(V),np.float32),(np.arange(len(V)),g)),shape=(len(V),g.max()+1))@G; M=M.tocoo(); keep=(out[M.row]*fu[M.col]).sum(1)>.30; r,c=M.row[keep],M.col[keep]; s=np.zeros((len(V),3)); [np.add.at(s[:,k],r,fn[c,k]) for k in range(3)]; l=np.linalg.norm(s,axis=1,keepdims=True); out=np.where(l>1e-18,s/(l+1e-20),out)
flip=np.sign((out*N0).sum(1).mean()) or 1; out=(out*flip).astype(np.float32); print('mean change',float(np.degrees(np.arccos(np.clip((out*N0).sum(1),-1,1))).mean()),'deg'); b[off:off+out.nbytes]=out.tobytes(); open(sys.argv[2],'wb').write(b); print('ok')
