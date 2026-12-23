"""both hands rebuilt from their drawn outlines, finger by finger -> work/hands.npz and their picture into work/bits.png"""
from bk import *; from skimage.measure import marching_cubes; import fast_simplification as fs,trimesh
art=np.load('work/art3.npy').astype(np.float32); J=B['J']; Jn=list(B['Jn']); BI=np.asarray(Image.open('work/bits.png')).copy().astype(np.float32)
NEAR=[(484,556),(470,562),(455,570),(446,578),(443,592),(437,604),(430,614),(426.5,620),(427,640),(429,655),(433,662),(435.3,660),(436,640),(437,628),(441,618),(447,609),(451.5,602),(454,604),(453,612),(451,622),(448,632),(445.5,640),(447,647),(452,654),(460,663),(461.8,656),(459,648),(457.5,640),(459,628),(463,618),(468.5,610),(469.8,611),(469,620),(467,632),(464.3,642),(468,648),(473,654),(478.5,653),(478,649),(475,643),(474,632),(477,622),(483,613),(484,616),(483.5,625),(480.5,637),(480.5,642),(484,645.5),(488,645),(489,638),(490,625),(498,617),(505,605),(511,595),(515.5,580),(518,573),(526,561),(528,555)]
THUMB=[(450,573),(440,577),(433,587),(426.5,599),(426,603.5),(428,604.5),(433,598),(441,591),(449,584),(456,577)]
FAR=[(480,662),(479.5,693),(480.5,709),(482,727),(481.7,738),(484.5,750.5),(490.5,759.5),(494,769.5),(499.5,772.5),(503,773.5),(505,777),(509.5,782),(517,785),(524,784),(528,781),(527,775),(527.8,768),(529.4,765),(525,757),(526,750.5),(528.3,743),(527,740.5),(524,739),(523,731),(524,729.5),(527.5,726),(526.7,720.5),(520,707),(513,696),(506.7,688),(501.7,681.7),(499.5,662)]
u,z=proj(HV); g=np.zeros(len(HV),int); from scipy.spatial import cKDTree; _,j=cKDTree(V).query(HV); g=GV[j]; wn=W[j]; out={}
def plane(sel): A=np.c_[u[sel],np.ones(sel.sum())]; return np.linalg.lstsq(A,HV[sel][:,2],rcond=None)[0]
nh=(g==1)&(u[:,1]>552)&(u[:,1]<620)&(u[:,0]<530); pn=plane(nh); fh=(g==2)&(u[:,1]>655)&(u[:,1]<700)&(u[:,0]<520); fs2=(g==2)&(wn[:,NM.index('elF')]+wn[:,NM.index('wrF')]>.5); rows=np.arange(600,735,6); zr=[]
for r_ in rows: q_=fs2&(abs(u[:,1]-r_)<4)&(u[:,0]>470)&(u[:,0]<560); zr.append((np.percentile(HV[q_][:,2],5)+np.percentile(HV[q_][:,2],95))/2 if q_.sum()>20 else np.nan); print(r_,q_.sum(),np.round(zr[-1],3),np.round(np.ptp(HV[q_][:,2]) if q_.sum() else 0,3),u[q_][:,0].min().round() if q_.sum() else '',u[q_][:,0].max().round() if q_.sum() else '')
zf=zr[int(np.argmin(abs(rows-660)))]; print('near slope',pn.round(4),'mid z',HV[nh][:,2].mean().round(3),'far wrist z',zf.round(3),'thick',np.ptp(HV[fh][:,2]).round(3))
ss=lambda x,a,b:(lambda s:s*s*(3-2*s))(np.clip((x-a)/(b-a),0,1))
def lump(polys,box,R,zc,top,n,Q=2):
    x0,y0,x1,y1=box; w,h=(x1-x0)*Q,(y1-y0)*Q; mk=np.zeros((h,w),bool)
    for p in polys: im=Image.new('L',(w*2,h*2)); ImageDraw.Draw(im).polygon([((a-x0)*Q*2,(b-y0)*Q*2) for a,b in p],fill=255); mk|=np.asarray(im.resize((w,h),1))>127
    dt=nd.distance_transform_edt(mk)/Q; t=np.minimum(dt/R,1); vv=(y0+(np.arange(h)+.5)/Q)[:,None]; hh=R*np.sqrt(1-(1-t)**2)*(.45+.55*ss(vv,*top)); kz=np.arange(-int(R*Q)-3,int(R*Q)+4)/Q; F_=np.where(mk[...,None],hh[...,None]-abs(kz)[None,None],-nd.distance_transform_edt(~mk)[...,None]/Q-.3); F_=np.pad(F_,((2,2),(2,2),(0,0)),constant_values=-2.); a,f,_,_=marching_cubes(nd.gaussian_filter(F_,.8),0.); m=trimesh.Trimesh(a,f); m.merge_vertices(); a,f=np.array(m.vertices,np.float32),np.array(m.faces,np.int32)
    for _ in range(3):
        if len(f)<n*1.1: break
        a,f=fs.simplify(a,f,target_reduction=1-n/len(f),agg=6)
    pu,pv,pk=x0+(a[:,1]-2+.5)/Q,y0+(a[:,0]-2+.5)/Q,np.interp(a[:,2],np.arange(len(kz)),kz)/450.; zt=zc(pu,pv)+pk; r=ray(np.stack([pu,pv],1)); X=C+r*((zt-C[2])/r[:,2])[:,None]; q=trimesh.Trimesh(X,f,process=False)
    if q.volume<0: f=f[:,::-1]
    dg=nd.gaussian_filter(dt,1.2); gy_,gx_=np.gradient(dg); ii=np.clip(((pv-y0)*Q).astype(int),0,h-1),np.clip(((pu-x0)*Q).astype(int),0,w-1); gv=np.stack([gx_[ii],gy_[ii]],1); gv/=np.linalg.norm(gv,axis=1,keepdims=True)+1e-6; N_=smooth_n(X,f); eye=(C-X)/np.linalg.norm(C-X,axis=1,keepdims=True); s_=np.clip(nd.maximum_filter(hh,5)[ii]-pk*450-1.,0,None)*.9*(1-ss((N_*eye).sum(1),.3,.65)); return X,f,smooth_n(X,f),np.stack([pu,pv],1)+gv*((7 if R<10 else 2.5)*np.tanh(s_/(7 if R<10 else 2.5)))[:,None]+np.stack([-gv[:,1],gv[:,0]],1)*((9 if R<10 else 16)*np.tanh(s_*1.5/(9 if R<10 else 16)))[:,None],mk
near=lump([NEAR,THUMB],(420,553,532,666),7.5,lambda a,b:pn[0]*a+pn[1]*np.minimum(b,612)+pn[2]-6e-5*np.maximum(b-606,0)**1.5+.008*ss(a,470,430),(556,578),3600)
far=lump([FAR],(474,660,534,790),16.,lambda a,b:np.interp(b,[600,660,684,742,790],[.236,.344,.408,.524,.53]),(662,684),3000)
VV=[];FF=[];NN=[];UU=[];WW=[];MM=[];n=0
for k,(X,f,nn,uv,mk),box,sc,at,bone in (('near',near,(420,553,532,666),2.2,(200,262),1),('far',far,(474,660,534,790),1.9,(1000,262),2)):
    x0,y0,x1,y1=box; pic=art[y0*3:y1*3,x0*3:x1*3]; mk=cv2.resize(mk.astype(np.uint8),(pic.shape[1],pic.shape[0]),interpolation=cv2.INTER_LINEAR)>0; iv=nd.distance_transform_edt(~nd.binary_erosion(mk,iterations=2),return_distances=False,return_indices=True); pic=pic[iv[0],iv[1]]; pic=cv2.resize(pic,None,fx=sc,fy=sc,interpolation=cv2.INTER_CUBIC); hh,ww=pic.shape[:2]; assert at[1]+hh<=1024,(hh,); BI[at[1]:at[1]+hh,at[0]:at[0]+ww,:3]=np.clip(pic,0,255); BI[at[1]:at[1]+hh,at[0]:at[0]+ww,3]=255
    w=np.zeros((len(X),2)); 
    VV.append(X); FF.append(f+n); NN.append(nn); UU.append(np.stack([(at[0]+(uv[:,0]-x0)*3*sc)/4096,(at[1]+(uv[:,1]-y0)*3*sc)/1024],1)); q=ss(uv[:,1],588,614) if bone==1 else ss(uv[:,1],700,730); WW.append(np.stack([np.full(len(X),bone),q],1)); MM.append(ss(uv[:,1],576,596) if bone==1 else ss(uv[:,1],690,706)); n+=len(X); print(k,len(f),'triangles')
Image.fromarray(np.clip(BI,0,255).astype(np.uint8)).save('work/bits.png'); np.savez('work/hands.npz',v=np.concatenate(VV),f=np.concatenate(FF),n=np.concatenate(NN),uv=np.concatenate(UU),w=np.concatenate(WW),m=np.concatenate(MM))
