"""Put the original sharp painting back on a 3D model made from it.
paint3d.py model.glb picture.png(on black, the one the model was made from) out.glb [texture size]
1 find the camera the picture was 'taken' from  2 line the two up exactly  3 write the picture into the model's own texture wherever the picture can see it"""
import sys,json,struct,io,time,numpy as np,cv2
from PIL import Image
from scipy import ndimage as nd
from scipy.optimize import minimize
Image.MAX_IMAGE_PIXELS=None
gp,pp,op=sys.argv[1:4]; TS=int(sys.argv[4]) if len(sys.argv)>4 else 4096; BACK='back' in sys.argv; HIGH='high' in sys.argv or BACK;  t0=time.time(); rng=np.random.default_rng(1)
def say(*a): print(round(time.time()-t0,1),*a,flush=True)
b=open(gp,'rb').read(); n=struct.unpack('<I',b[12:16])[0]; J=json.loads(b[20:20+n]); BIN=b[28+n:]
def view(i): v=J['bufferViews'][i]; o=v.get('byteOffset',0); return BIN[o:o+v['byteLength']]
def acc(i):
    a=J['accessors'][i]; k={'SCALAR':1,'VEC2':2,'VEC3':3}[a['type']]; d={5125:np.uint32,5126:np.float32,5123:np.uint16}[a['componentType']]; r=np.frombuffer(view(a['bufferView']),d,a['count']*k,a.get('byteOffset',0)); return r.reshape(-1,k) if k>1 else r
P=J['meshes'][0]['primitives'][0]; V=acc(P['attributes']['POSITION']).astype(np.float64); UV=acc(P['attributes']['TEXCOORD_0']).astype(np.float64); F=acc(P['indices']).reshape(-1,3).astype(np.int64)
M=J['materials'][P.get('material',0)]['pbrMetallicRoughness']; im_=lambda t: np.asarray(Image.open(io.BytesIO(view(J['images'][J['textures'][M[t]['index']]['source']]['bufferView']))).convert('RGB'))
tex=im_('baseColorTexture'); mr=im_('metallicRoughnessTexture'); pic=np.asarray(Image.open(pp).convert('RGB')); say('model',V.shape,F.shape,'texture',tex.shape,'picture',pic.shape)
mask=nd.binary_closing(pic.max(2)>14,iterations=2); mask=nd.binary_opening(mask,iterations=1)
fn=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]); ar=np.linalg.norm(fn,axis=1); fn=fn/(ar[:,None]+1e-12)
def sample(N):
    f=rng.choice(len(F),N,p=ar/ar.sum()); a,c=rng.random((2,N)); s=a+c>1; a[s],c[s]=1-a[s],1-c[s]; w=np.stack([1-a-c,a,c],1); return (V[F[f]]*w[...,None]).sum(1),(UV[F[f]]*w[...,None]).sum(1),f
def texat(uv,T): h,w=T.shape[:2]; return T[np.clip((uv[:,1]*h).astype(int),0,h-1),np.clip((uv[:,0]*w).astype(int),0,w-1)]
def proj(X,q):
    yaw,pit,inv,sc,tx,ty,roll=q; cy,sy,cp,sp,cr,sr=np.cos(yaw),np.sin(yaw),np.cos(pit),np.sin(pit),np.cos(roll),np.sin(roll)
    x=X[:,0]*cy+X[:,2]*sy; z=-X[:,0]*sy+X[:,2]*cy; y=X[:,1]*cp-z*sp; z=X[:,1]*sp+z*cp; k=sc/(1-z*inv)      # z towards the viewer
    x,y=x*k,y*k; return .5+x*cr-y*sr+tx,.5-(x*sr+y*cr)+ty,z
S0=200; X,uv,_=sample(90000); C=texat(uv,tex).astype(np.float32)/255
pm=cv2.resize(mask.astype(np.float32),(S0,S0),interpolation=cv2.INTER_AREA); pc=cv2.resize(pic.astype(np.float32)/255,(S0,S0),interpolation=cv2.INTER_AREA); pb=cv2.GaussianBlur(pc,(0,0),1.5); pd=nd.distance_transform_edt(pm<.5)
def loss(q,full=False):
    x,y,z=proj(X,q); ix,iy=(x*S0).astype(int),(y*S0).astype(int); ok=(ix>=0)&(ix<S0)&(iy>=0)&(iy<S0); o=np.argsort(z[ok]); ix,iy=ix[ok][o],iy[ok][o]
    m=np.zeros((S0,S0),np.float32); c=np.zeros((S0,S0,3),np.float32); m[iy,ix]=1; c[iy,ix]=C[ok][o]; m2=cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((3,3),np.uint8)); I=(m2*pm).sum(); U=np.maximum(m2,pm).sum(); iou=I/U
    mm=(m>0)&(pm>.5); a=c[mm]; b_=pb[mm]; a=a-a.mean(0); b_=b_-b_.mean(0); cc=(a*b_).sum()/np.sqrt((a*a).sum()*(b_*b_).sum()+1e-6); out=1-ok.mean()
    l=(1-iou)+.6*(1-cc)+out; return (l,iou,cc) if full else l
CAMARG=[a[4:] for a in sys.argv if a.startswith('cam=')]; best=[]
if CAMARG: q=np.array([float(v) for v in CAMARG[0].split(',')]+[0.]); say('camera given',[round(float(v),3) for v in loss(q,True)])
else:
    for yaw in np.radians([-50,-35,-20,-8,0,8,20,35,50])+(np.pi if BACK else 0):
        for pit in np.radians([15,28,42] if HIGH else [-5,8,22]):
            for inv in (.25,.6):
                q=np.array([yaw,pit,inv,1.,0,0,0]); x,y,z=proj(X,q); w=max(x.max()-x.min(),y.max()-y.min()); q[3]=.943/w; x,y,z=proj(X,q); q[4]=.5-(x.max()+x.min())/2; q[5]=.5-(y.max()+y.min())/2; best.append((loss(q),tuple(q)))
    best.sort(); say('coarse',[ (round(a,3),round(np.degrees(q[0])),round(np.degrees(q[1])),q[2]) for a,q in best[:4]])
    fin=[]
    for l0,q in best[:4]:
        q=np.array(q); st=np.array([.08,.08,.12,.04,.02,.02,.02]); sim=np.vstack([q]+[q+st*np.eye(7)[i] for i in range(7)]); r=minimize(loss,q,method='Nelder-Mead',options=dict(initial_simplex=sim,maxfev=420,xatol=1e-4,fatol=1e-5)); fin.append((r.fun,tuple(r.x)))
    fin.sort(); q=np.array(fin[0][1]); say('camera yaw %.1f pitch %.1f persp %.2f'%(np.degrees(q[0]),np.degrees(q[1]),q[2]),'fit (loss, overlap, colour match)',[round(float(v),3) for v in loss(q,True)])
S0=360; X,uv,fs=sample(260000); C=texat(uv,tex).astype(np.float32)/255; pm=cv2.resize(mask.astype(np.float32),(S0,S0),interpolation=cv2.INTER_AREA); pc=cv2.resize(pic.astype(np.float32)/255,(S0,S0),interpolation=cv2.INTER_AREA); pb=cv2.GaussianBlur(pc,(0,0),2)
st=np.array([.03,.03,.08,.015,.008,.008,.01])*(.15 if CAMARG else 1); sim=np.vstack([q]+[q+st*np.eye(7)[i] for i in range(7)]); q=minimize(loss,q,method='Nelder-Mead',options=dict(initial_simplex=sim,maxfev=60 if CAMARG else 260,xatol=1e-4,fatol=1e-5)).x if not CAMARG else q; say('fine camera yaw %.1f pitch %.1f persp %.2f'%(np.degrees(q[0]),np.degrees(q[1]),q[2]),[round(float(v),3) for v in loss(q,True)])
# dense picture of the model from that camera
H=pic.shape[0]; X2,uv2,f2=sample(6_000_000); x,y,z=proj(X2,q); ix,iy=(x*H).astype(int),(y*H).astype(int); ok=(ix>=0)&(ix<H)&(iy>=0)&(iy<H); o=np.argsort(z[ok]); ix,iy=ix[ok][o],iy[ok][o]; zb=np.full((H,H),-9.,np.float32); zb[iy,ix]=z[ok][o]; rc=np.zeros((H,H,3),np.uint8); vd0=np.array([-np.sin(q[0])*np.cos(q[1]),np.sin(q[1]),np.cos(q[0])*np.cos(q[1])]); sh=(.25+.75*abs(fn[f2]@vd0))[ok][o]; rc[iy,ix]=np.clip(texat(uv2[ok][o],tex)*sh[:,None],0,255)
hole=zb<-5; near=nd.grey_dilation(zb,3); fill=hole&(near>-5); idx=nd.distance_transform_edt(hole,return_distances=False,return_indices=True); rc=np.where(fill[...,None],rc[tuple(idx)],rc); zb=np.where(fill,near,zb); say('model seen from there')
def gray(a,sz): a=cv2.resize(a,(sz,sz),interpolation=cv2.INTER_AREA); l=cv2.cvtColor(a,cv2.COLOR_RGB2LAB)[...,0]; return cv2.GaussianBlur(cv2.createCLAHE(4,(6,6)).apply(l),(0,0),1.0)
mm=zb>-5; fl=np.zeros((H,H,2),np.float32); gx,gy=np.meshgrid(np.arange(H,dtype=np.float32),np.arange(H,dtype=np.float32)); bgc=np.array([90,90,90],np.uint8); rcg=np.where(mm[...,None],rc,bgc); picg=np.where(mask[...,None],pic,bgc)
for sz,sm,lim in ((256,.030,.06),(512,.016,.035),(900,.010,.02)):
    wp=cv2.remap(picg,gx+fl[...,0],gy+fl[...,1],cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE); d=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); d.setFinestScale(1); A_,B_=gray(rcg,sz),gray(wp,sz); f1=d.calc(A_,B_,None); f0=d.calc(B_,A_,None); xx,yy=np.meshgrid(np.arange(sz,dtype=np.float32),np.arange(sz,dtype=np.float32)); bk=cv2.remap(f0,xx+f1[...,0],yy+f1[...,1],cv2.INTER_LINEAR); err=np.hypot(*(f1+bk).transpose(2,0,1)); w=((err<sz*.008)&(np.hypot(*f1.transpose(2,0,1))<lim*sz)&cv2.resize(mm.astype(np.uint8),(sz,sz)).astype(bool)).astype(np.float32); s_=sz*sm
    st_=np.dstack([cv2.GaussianBlur(f1[...,i]*w,(0,0),s_)/(cv2.GaussianBlur(w,(0,0),s_)+.02) for i in range(2)]); fl=fl+cv2.resize(st_,(H,H))*(H/sz); say('line-up pass',sz,'agree %.0f%%'%(100*w.sum()/max(1,cv2.resize(mm.astype(np.uint8),(sz,sz)).sum())),'median move %.1f'%np.median(np.hypot(*fl.transpose(2,0,1))[mm]))
# texture space
fid=np.zeros((TS,TS),np.int32)-1; p=np.round(UV[F]*TS*16-8).astype(np.int32)
for i in range(len(F)): cv2.fillConvexPoly(fid,p[i],i,lineType=8,shift=4)
ty,tx=np.where(fid>=0); f=fid[ty,tx]; a,b_,c=(UV[F[f,i]]*TS-.5 for i in range(3)); pt=np.stack([tx,ty],1).astype(np.float64); v0,v1,v2=b_-a,c-a,pt-a; dn=v0[:,0]*v1[:,1]-v1[:,0]*v0[:,1]; dn=np.where(abs(dn)<1e-9,1e-9,dn); u=(v2[:,0]*v1[:,1]-v1[:,0]*v2[:,1])/dn; v=(v0[:,0]*v2[:,1]-v2[:,0]*v0[:,1])/dn; u,v=np.clip(u,0,1),np.clip(v,0,1); w3=np.stack([1-u-v,u,v],1); say('texels',len(f))
X3=(V[F[f]]*w3[...,None]).sum(1); vn=np.zeros_like(V); 
for i in range(3): np.add.at(vn,F[:,i],fn*ar[:,None])
key=np.round(V*4096).astype(np.int64); _,inv_=np.unique(key[:,0]*73856093^key[:,1]*19349663^key[:,2]*83492791,return_inverse=True); vs=np.zeros((inv_.max()+1,3)); np.add.at(vs,inv_,vn); vn=vs[inv_]; vn/=np.linalg.norm(vn,axis=1,keepdims=True)+1e-9
N3=(vn[F[f]]*w3[...,None]).sum(1); x,y,z=proj(X3,q); yaw,pit=q[0],q[1]; vd=np.array([-np.sin(yaw)*np.cos(pit),np.sin(pit),np.cos(yaw)*np.cos(pit)]); eye=vd/max(q[2],1e-3); vv=eye-X3; vv/=np.linalg.norm(vv,axis=1,keepdims=True); nv=abs((N3*vv).sum(1))
px,py=(x*H-.5).astype(np.float32),(y*H-.5).astype(np.float32); R=lambda im,X_,Y_,m=cv2.INTER_LINEAR: np.concatenate([cv2.remap(im,X_[i:i+30000].reshape(1,-1),Y_[i:i+30000].reshape(1,-1),m,borderMode=cv2.BORDER_REPLICATE)[0] for i in range(0,len(X_),30000)])
zz=R(nd.grey_dilation(zb,3).astype(np.float32),px,py,cv2.INTER_NEAREST); vis=(z>zz-.014); ff=R(fl.astype(np.float32),px,py); qx,qy=px+ff[:,0],py+ff[:,1]
ins=nd.distance_transform_edt(mask).astype(np.float32); iw=np.clip((R(ins,qx,qy)-1.5)/4,0,1); W=np.clip((nv-.22)/.28,0,1)*vis*iw; W=W*W*(3-2*W)
met=cv2.resize(mr,(TS,TS),interpolation=cv2.INTER_LINEAR)[ty,tx,2].astype(np.float32)/255
pf=pic.astype(np.float32); fil=nd.distance_transform_edt(~nd.binary_erosion(mask,iterations=2),return_distances=False,return_indices=True); pf=pf[tuple(fil)]; lo=cv2.GaussianBlur(pf,(0,0),H*.012); lum=lambda a:a@np.array([.3,.59,.11],np.float32); dl=np.clip((lum(pf)+14)/(lum(lo)+14),.35,2.2)
old=cv2.resize(tex,(TS,TS),interpolation=cv2.INTER_CUBIC)[ty,tx].astype(np.float32); col=np.clip(R(pf,qx,qy,cv2.INTER_CUBIC),0,255); det=R(dl.astype(np.float32),qx,qy,cv2.INTER_CUBIC); k=W>.7
nonm=(met<.4)
gain=np.array([np.clip(np.median(col[k&nonm][:,i])/max(6,np.median(old[k&nonm][:,i])),.8,1.7) for i in range(3)]) if (k&nonm).sum()>1000 else np.ones(3); g1=gain.mean()**.5*np.ones(3)*.5+gain**.5*.5; say('gain',np.round(gain,2)); gain=np.clip(gain.mean()**.5,.85,1.2)*np.ones(3); base=np.where(nonm[:,None],np.clip(old*gain,0,255),old) if not CAMARG else old; lb=base@np.array([.3,.59,.11],np.float32); base=lb[:,None]+(base-lb[:,None])*(1 if CAMARG else .82)
WI=np.zeros((TS,TS),np.float32); WI[ty,tx]=W; WI=cv2.GaussianBlur(WI,(0,0),2.2); W=np.minimum(WI[ty,tx],1)*(vis&(iw>0))
import os
pw=gp.replace('.glb','_w.npy'); PREV=np.load(pw).astype(np.float32)[ty,tx] if os.path.exists(pw) and CAMARG else np.zeros(len(tx),np.float32); FLIP='over' in sys.argv; W=W*(1-PREV*(0 if FLIP else .92))
SV=np.zeros((TS,TS),np.float16); SV[ty,tx]=np.maximum(PREV,W); np.save(op.replace('.glb','_w.npy'),SV)
DET=1.15; dd=np.exp(np.log(np.maximum(det,.05))*DET*W); hl=np.clip((238-col.max(1))/60,0,1); cd=np.hypot(*(col/(col.sum(1,keepdims=True)+1)-base/(base.sum(1,keepdims=True)+1))[:,:2].T); mixc=(W*(np.where(nonm,.80,.25+.5*hl) if not CAMARG else np.where(nonm,.88,.45+.35*hl)))[:,None]; MD=np.zeros((TS,TS),np.float32); MD[ty,tx]=np.clip(cd*6,0,1)*W*hl; tgt=col; o1=np.clip(base*dd[:,None],0,255); out=np.zeros((TS,TS,3),np.float32); out[ty,tx]=o1*(1-mixc)+tgt*mixc
emp=fid<0; idx=nd.distance_transform_edt(emp,return_distances=False,return_indices=True); out=out[tuple(idx)]; say('painted %.0f%% of what faces the picture'%(100*(W>.5).sum()/max(1,((nv>.3)&vis).sum())))
m2=mr.astype(np.float32); MD=cv2.resize(cv2.GaussianBlur(MD,(0,0),3),mr.shape[1::-1],interpolation=cv2.INTER_AREA); m2[...,2]*=(1 if CAMARG else .85)*(1-.75*MD); m2[...,1]=np.clip(m2[...,1],70,255)
def enc(a): s=io.BytesIO(); Image.fromarray(np.clip(a,0,255).astype(np.uint8)).save(s,'PNG',compress_level=3); return s.getvalue()
new={J['images'][J['textures'][M['baseColorTexture']['index']]['source']]['bufferView']:enc(out),J['images'][J['textures'][M['metallicRoughnessTexture']['index']]['source']]['bufferView']:enc(m2)}
B=b''
for i,v_ in enumerate(J['bufferViews']):
    d_=new.get(i,view(i)); B+=b'\0'*(-len(B)%4); v_['byteOffset']=len(B); v_['byteLength']=len(d_); B+=d_
B+=b'\0'*(-len(B)%4); J['buffers']=[{'byteLength':len(B)}]; j=json.dumps(J).encode(); j+=b' '*(-len(j)%4); open(op,'wb').write(struct.pack('<4sII',b'glTF',2,28+len(j)+len(B))+struct.pack('<II',len(j),0x4E4F534A)+j+struct.pack('<II',len(B),0x004E4942)+B); say('saved',op)
wp=cv2.remap(pic,gx+fl[...,0],gy+fl[...,1],cv2.INTER_LINEAR); Image.fromarray(np.hstack([cv2.resize(rc,(700,700)),cv2.resize(pic,(700,700)),cv2.resize((rc//2+wp//2),(700,700))])).save(op.replace('.glb','_fit.png'))
