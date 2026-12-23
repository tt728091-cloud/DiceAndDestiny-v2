"""small helpers: flat shapes from a pixel mask, depth filling"""
import numpy as np,cv2; from scipy.spatial import Delaunay,cKDTree; from scipy import ndimage as nd
def loops(m,tol=.9,step=8.):
    """outlines of a pixel mask as lists of points, evenly spaced"""
    M=cv2.GaussianBlur(cv2.copyMakeBorder((m>0).astype(np.float32),2,2,2,2,cv2.BORDER_CONSTANT),(0,0),.8); from skimage.measure import find_contours; o=[]
    for c in find_contours(M,.5):
        c=c[:,::-1]-2+.5; 
        if len(c)<8 or abs(np.sum(c[:-1,0]*c[1:,1]-c[1:,0]*c[:-1,1]))/2<30: continue
        a=cv2.approxPolyDP(c[:-1].astype(np.float32)[:,None],tol,True)[:,0]; p=[]
        for i in range(len(a)):
            q,r=a[i],a[(i+1)%len(a)]; n=max(1,int(round(np.linalg.norm(r-q)/step))); p+=[q+(r-q)*k/n for k in range(n)]
        if len(p)>=3: o.append(np.array(p,float))
    return o
def flat(m,tol=.9,step=8.,inner=18.,extra=None):
    """triangles covering a pixel mask. returns points, triangles (turned to the viewer), outline loops as index lists"""
    L=loops(m,tol,step); B=np.concatenate(L); h,w=m.shape; ys,xs=np.where(m); x0,x1,y0,y1=xs.min(),xs.max(),ys.min(),ys.max(); g=[]
    for j,y in enumerate(np.arange(y0,y1+inner,inner*.866)):
        for x in np.arange(x0+(j%2)*inner/2,x1+inner,inner): g.append((x,y))
    g=np.array(g,float); g=g if extra is None else np.r_[g,extra]; dt=nd.distance_transform_edt(m); iv=np.clip(g.astype(int),0,[w-1,h-1]); g=g[(dt[iv[:,1],iv[:,0]]>inner*.42)]; 
    if len(g): g=g[cKDTree(B).query(g)[0]>inner*.45]
    P=np.r_[B,g]; T=Delaunay(P).simplices; c=P[T].mean(1); md=cv2.dilate(m.astype(np.uint8),np.ones((3,3),np.uint8)); ok=np.zeros(len(T),bool)
    iv=np.clip(c.astype(int),0,[w-1,h-1]); ok=m[iv[:,1],iv[:,0]]>0
    for a in ((.5,.5,0),(0,.5,.5),(.5,0,.5)): e=(P[T]*np.array(a)[None,:,None]).sum(1); iv=np.clip(e.astype(int),0,[w-1,h-1]); ok&=md[iv[:,1],iv[:,0]]>0
    T=T[ok]; a_,b_=P[T[:,1]]-P[T[:,0]],P[T[:,2]]-P[T[:,0]]; s=a_[:,0]*b_[:,1]-a_[:,1]*b_[:,0]; T=T[abs(s)>.5]; s=s[abs(s)>.5]; T=np.where((s>0)[:,None],T[:,::-1],T); E={}
    for t in T:
        for a,b in ((t[0],t[1]),(t[1],t[2]),(t[2],t[0])): E[(a,b)]=E.get((a,b),0)+1
    rim=[(a,b) for a,b in E if (b,a) not in E]; return P,T,rim
def fill(z,known,it=4000,w=1.):
    """smooth surface through the known depths"""
    i=nd.distance_transform_edt(~known,return_distances=False,return_indices=True); o=z[i[0],i[1]].astype(np.float64)
    from scipy.sparse import coo_matrix,diags; from scipy.sparse.linalg import spsolve
    k=4; H,W=z.shape; hh,ww=H//k,W//k; zs=np.where(known,z,0)[:hh*k,:ww*k].reshape(hh,k,ww,k).sum((1,3)); ks=known[:hh*k,:ww*k].reshape(hh,k,ww,k).sum((1,3)); ok=ks>0; zs=zs/np.maximum(ks,1); idx=np.arange(hh*ww).reshape(hh,ww); r=np.r_[idx[:-1].ravel(),idx[:,:-1].ravel()]; c=np.r_[idx[1:].ravel(),idx[:,1:].ravel()]; A=coo_matrix((np.ones(len(r)*2),(np.r_[r,c],np.r_[c,r])),(hh*ww,)*2).tocsr(); L=diags(np.asarray(A.sum(1)).ravel())-A; B=L.T@L*w+diags(ok.ravel()*1.+1e-7); s=spsolve(B.tocsc(),zs.ravel()*ok.ravel()).reshape(hh,ww); s=cv2.resize(s.astype(np.float32),(ww*k,hh*k),interpolation=cv2.INTER_CUBIC); out=o.copy(); out[:hh*k,:ww*k]=s; return out
