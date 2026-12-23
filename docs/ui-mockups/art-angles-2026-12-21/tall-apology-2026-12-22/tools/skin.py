"""one closed skin round any messy shape: skin.py in out voxel offset"""
import sys,time; sys.path.insert(0,'tools'); from ras import *; from scipy import ndimage as nd; from scipy.spatial import cKDTree; from skimage.measure import marching_cubes; from scipy.sparse import coo_matrix,diags; from scipy.sparse.csgraph import connected_components
T0=time.time(); i,o,h,off=sys.argv[1],sys.argv[2],float(sys.argv[3]),float(sys.argv[4]); d=np.load(i); v,f=d['v'].astype(float),d['f'].astype(np.int64)
a=np.linalg.norm(np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]),axis=1)/2; n=int(a.sum()/(h*h)*9); rng=np.random.default_rng(0); q=rng.choice(len(f),n,p=a/a.sum()); b=rng.dirichlet((1,1,1),n); X=np.r_[v,(v[f[q]]*b[...,None]).sum(1)]
lo=X.min(0)-8*h; N=np.ceil((X.max(0)+8*h-lo)/h).astype(int); occ=np.zeros(N,bool); k=((X-lo)/h+.5).astype(int); occ[k[:,0],k[:,1],k[:,2]]=True; print('grid',N,len(X),round(time.time()-T0,1))
near=nd.binary_dilation(occ,iterations=3); p=np.argwhere(near); D=np.full(N,4*h,np.float32); dd,_=cKDTree(X).query(p*h+lo,workers=8,distance_upper_bound=4*h); D[p[:,0],p[:,1],p[:,2]]=np.minimum(dd,4*h); print('distance',round(time.time()-T0,1))
# a point is inside when nearly every direction from it runs into skin (small holes cannot fool this)
from numba import njit,prange
Q=3; o3=nd.binary_dilation(occ,iterations=1); pad=[(0,(-n)%Q) for n in N]; o3=np.pad(o3,pad); o3=o3.reshape(o3.shape[0]//Q,Q,o3.shape[1]//Q,Q,o3.shape[2]//Q,Q).any(axis=(1,3,5))
@njit(parallel=True,cache=True)
def blocked(o):
    X,Y,Z=o.shape; c=np.zeros(o.shape,np.uint8)
    for x in prange(X):
        for y in range(Y):
            for z in range(Z):
                k=0
                for a in range(-1,2):
                    for b in range(-1,2):
                        for d in range(-1,2):
                            if a==0 and b==0 and d==0: continue
                            i,j,l=x+a,y+b,z+d
                            while 0<=i<X and 0<=j<Y and 0<=l<Z:
                                if o[i,j,l]: k+=1; break
                                i+=a; j+=b; l+=d
                c[x,y,z]=k
    return c
bl=blocked(o3); IN=nd.median_filter((bl>=24).astype(np.uint8),3)>0; l,_=nd.label(IN); sz=np.bincount(l.ravel()); sz[0]=0; IN=sz[l]>200; print('inside blocks',IN.sum(),np.sort(sz)[::-1][:5],round(time.time()-T0,1))
IN=nd.zoom(IN.astype(np.float32),Q,order=1)[:N[0],:N[1],:N[2]]>.5
free=(D>off)&~IN; l,_=nd.label(free); out=l==l[0,0,0]; l,_=nd.label(nd.binary_erosion(out,iterations=1)); 
ins=nd.distance_transform_edt(~out).astype(np.float32)*h; near_=out|(ins<=1.8*h); F=np.where(out,np.minimum(D-off,3*h),np.where(ins<=1.8*h,-np.maximum(np.minimum(off-D,h),.15*h)*(D<off)-(D>=off)*ins,-np.minimum(ins,3*h))); F=nd.gaussian_filter(F.astype(np.float32),.7); print('solid share',(~out).mean().round(4))
V,T,_,_=marching_cubes(F,0.); V=V*h+lo; nc,l=connected_components(coo_matrix((np.ones(len(T)*2),(np.r_[T[:,0],T[:,1]],np.r_[T[:,1],T[:,2]])),(len(V),len(V))),directed=False); c=np.bincount(l); m=l==c.argmax(); print('pieces',np.sort(c)[::-1][:5]); T=T[m[T[:,0]]]; u,j=np.unique(T,return_inverse=True); V=V[u]; T=j.reshape(-1,3)
if (V[T[:,0]]*np.cross(V[T[:,1]],V[T[:,2]])).sum()<0: T=T[:,::-1]
fn=np.cross(V[T[:,1]]-V[T[:,0]],V[T[:,2]]-V[T[:,0]]); vn=np.zeros_like(V); [np.add.at(vn,T[:,q],fn) for q in range(3)]; vn/=np.linalg.norm(vn,axis=1,keepdims=True)+1e-12
e=np.r_[T[:,[0,1]],T[:,[1,2]],T[:,[2,0]]]; M=coo_matrix((np.ones(len(e)*2),(np.r_[e[:,0],e[:,1]],np.r_[e[:,1],e[:,0]])),(len(V),len(V))).tocsr(); M.data[:]=1; M=diags(1/np.asarray(M.sum(1)).ravel())@M
for _ in range(3): vn=M@vn
vn/=np.linalg.norm(vn,axis=1,keepdims=True)+1e-12; V=V-vn*off
for _ in range(2): V=V+.45*(M@V-V); V=V-.47*(M@V-V)
np.savez(o,v=V.astype(np.float32),f=T.astype(np.int32)); print('skin',V.shape,T.shape,round(time.time()-T0,1))
