"""everything into two light files: apology.glb (body, hair body, hairs, skeleton, moves) and stone.glb (stone, cane, threads)"""
import time; T0=time.time(); sys_=__import__('sys'); sys_.path.insert(0,'tools'); from rig import *; import os; from scipy.spatial import cKDTree
S=os.environ['S']; sys_.path.insert(0,S+'/ink/tools'); os.environ.setdefault('PYTHONPATH',''); 
src=open(S+'/ink/tools/glb.py').read().replace('from k import *; import json,struct','import json,struct,os,numpy as np\nA=lambda *r:np.array(r,float)'); G={}; exec(compile(src,'glb','exec'),G); write=G['write']; Ci=G['C']  # C maps (x,y,z)->(x,z,-y); feed it the inverse
inv=lambda v:np.asarray(v,float)@Ci   # v@C.T later gives v back
def top4(W): I=np.argsort(-W,1)[:,:4]; return I,np.take_along_axis(W,I,1)
WB=np.zeros((len(V),len(BN))); WB[:,1:20]=W; I,w=top4(WB); pj,_=proj(V); hn=W[:,[NM.index('wrN'),NM.index('knN_')]].sum(1)>.4; hf_=W[:,[NM.index('wrF'),NM.index('knF_')]].sum(1)>.3; q_=(GV==2)&(pj[:,1]>610); zc_=np.interp(pj[:,1],[600,660,684,742,790],[.236,.344,.408,.524,.53]); hz_=np.interp(pj[:,1],[610,640,672,684,696],[.09,.06,.036,.02,.012]); V=V.copy(); V[q_,2]=zc_[q_]+hz_[q_]*np.tanh((V[q_,2]-zc_[q_])/hz_[q_]); uc_=np.interp(pj[:,1],[662,693,720,757,784],[489.5,496,504,507,520]); hu_=np.interp(pj[:,1],[682,696],[16,7.]); q2_=q_&(pj[:,1]>682); V[q2_,0]+=(uc_[q2_]+np.clip(pj[q2_,0]-uc_[q2_],-hu_[q2_],hu_[q2_])-pj[q2_,0])/450; far_=q_&(pj[:,1]>694); near_=hn&(pj[:,1]>571)&(GV==1); Fk=F[~((near_[F].sum(1)>=2)|(far_[F].sum(1)>=2))]; print('hand faces replaced',len(F)-len(Fk)); kk=np.unique(np.round(V,5),axis=0,return_inverse=True)[1].ravel(); nk=kk.max()+1; Vk=np.zeros((nk,3)); Vk[kk]=V; e_=np.unique(np.sort(np.concatenate([kk[F][:,[0,1]],kk[F][:,[1,2]],kk[F][:,[2,0]]]),1),axis=0); import scipy.sparse as sp; Ak=sp.coo_matrix((np.ones(2*len(e_)),(np.r_[e_[:,0],e_[:,1]],np.r_[e_[:,1],e_[:,0]])),(nk,nk)).tocsr(); Ak=sp.diags(1/np.maximum(np.asarray(Ak.sum(1)).ravel(),1))@Ak; Vs=Vk.copy()
for _ in range(6): Vs=.4*Vs+.6*(Ak@Vs)
spur=(np.linalg.norm(Vs-Vk,axis=1)>.0125); spur=(Ak@spur.astype(float)>0)|spur; sv=spur[kk]&np.isin(GV,(3,4))&(V[:,1]>.17)&(V[:,1]<1.0); print('spurs smoothed',sv.sum()); V=np.where(sv[:,None],C+(V-C)*((Vs[kk][:,2]-C[2])/(V[:,2]-C[2]))[:,None],V); body=dict(v=inv(V),n=inv(VN),uv=UV,uv2=np.zeros((len(V),2)),I=I,W=w,t=Fk)
HD=np.load('work/hands.npz'); Wq=np.zeros((len(HD['v']),len(BN))); s_=HD['w'][:,0]==1; q_=HD['w'][:,1]
for on_,a_,b_ in ((s_,'wrN','knN_'),(~s_,'wrF','knF_')): Wq[on_,ix[a_]]=1-q_[on_]; Wq[on_,ix[b_]]=q_[on_]
I,w=top4(Wq); hands=dict(v=inv(HD['v']),n=inv(HD['n']),uv=HD['uv'],uv2=np.stack([HD['m'],0*HD['m']],1),I=I,W=w,t=HD['f'])
sh=np.load('work/shell.npz'); X=sh['v'].astype(float); Wh=hairw(X); tr=cKDTree(V); d,j=tr.query(X); k=np.clip((X[:,1]-1.36)/.12,0,1)[:,None]; Wh=Wh*(1-k)+WB[j]*k; I,w=top4(Wh); shell=dict(v=inv(X),n=inv(sh['n']),uv=sh['uv'],uv2=np.zeros((len(X),2)),I=I,W=w,t=sh['f'])
H=np.load('work/hair.npz'); st=H['st']; hp=H['p'].astype(float); VV=[];NN=[];U1=[];U2=[];WW=[];TT=[];nv=0; npt=0
def simp(p,w,tol):
    keep=np.zeros(len(p),bool); keep[[0,-1]]=True; stk=[(0,len(p)-1)]
    while stk:
        a,b=stk.pop()
        if b-a<2: continue
        ab=p[b]-p[a]; L=np.linalg.norm(ab)+1e-9; q=p[a+1:b]-p[a]; h=np.linalg.norm(q-(q@ab)[:,None]*ab/L**2,axis=1); i=h.argmax()
        if h[i]>tol: i+=a+1; keep[i]=True; stk+=[(a,i),(i,b)]
    return np.where(keep)[0]
def add_strand(p,w,b,Wt,tol,sk=None):
    global nv,npt
    sk=np.zeros(len(p)) if sk is None else sk
    s=simp(p,w,tol); 
    if len(s)<2: return
    p2=p[s]; t=np.gradient(p2,axis=0); t/=np.linalg.norm(t,axis=1,keepdims=True)+1e-9; n=len(s); npt+=n; e=np.linspace(0,1,n); VV.append(np.repeat(p2,2,0)); NN.append(np.repeat(t,2,0)); U1.append(np.stack([np.tile([-1.,1.],n),np.repeat(sk[s],2)],1)); tp=np.minimum(1,np.minimum(e,1-e)*7+.35); U2.append(np.stack([np.repeat(w[s]*tp,2),np.repeat(b[s]/255,2)],1)); WW.append(np.repeat(Wt[s],2,0)); a=nv+2*np.arange(n-1); TT.append(np.stack([np.stack([a,a+1,a+2],1),np.stack([a+1,a+3,a+2],1)],1).reshape(-1,3)); nv+=2*n
SOAK=np.load('work/soak.npy'); rs=np.random.default_rng(8); us,zs=proj(X); zb_,fi_,_=ras(us,zs,sh['f'].astype(np.int64),1280,1024); SHM=nd.binary_erosion(fi_>=0,iterations=3).astype(float); dd,jj=tr.query(hp); Wc=hairw(hp); n0=int(H['n0'])
for i in range(len(st)-1):
    s=slice(st[i],st[i+1]); p=hp[s]; kd=H['kind'][i]; 
    if kd in (1,3): k=np.clip((p[:,1]-1.25)/.15,0,1)[:,None]*1.; k=np.where((p[:,0]>-.12)[:,None],1.,k); Wt=WB[jj[s]]*k+Wc[s]*(1-k)
    else: k=np.clip((p[:,1]-1.36)/.12,0,1)[:,None]; Wt=Wc[s]*(1-k)+WB[jj[s]]*k
    w_=np.clip(H['w'][s].astype(float),.5,2.1); b_=H['br'][s].astype(float)
    if i<n0 and kd!=1:   # the drawing on the hair body already shows the locks: only hairs that hang free of it become ribbons, plus a few thin ones for depth
        u_,_=proj(p); free=SHM[np.clip(u_[:,1].astype(int),0,1279),np.clip(u_[:,0].astype(int),0,1023)]<.5
        if free.mean()<.25 and not (H['w'][s].mean()<1.7 and rs.random()<.3): continue
    if i<n0 and kd==1 and (H['w'][s].mean()>2.6 or rs.random()<.5): continue
    if i<n0 and kd==2 and proj(p)[0][:,1].mean()>1056: continue
    ln_=np.linalg.norm(np.diff(p,axis=0),axis=1).sum()
    if ln_<.045 or (kd==2 and (ln_>.5 or (ln_>.16 and np.linalg.norm(p[-1]-p[0])/ln_>.93))): continue
    add_strand(p,w_/450.,b_,Wt,.0005 if i<n0 else .0013,SOAK[s])
hair=lambda:dict(v=inv(np.concatenate(VV)),n=inv(np.concatenate(NN)),uv=np.concatenate(U1),uv2=np.concatenate(U2),t=np.concatenate(TT),**dict(zip('IW',top4(np.concatenate(WW))))); h=hair(); print('hair points',npt,'triangles',len(h['t']))
AN=bake(); write(S+'/gd6/m/apology.glb',dict(body=body,shell=shell,hair=h,hands=hands),BN,PI,inv(HB),{k:(np.einsum('ji,fbjk,kl->fbil',Ci,a,Ci),b@Ci,None) for k,(a,b,_) in AN.items()},30)
# ---- stone
Q=np.load('work/props.npz'); one=lambda v,uv,f,d=None:dict(v=inv(v),n=inv(np.tile([0,1.,0],(len(v),1))),uv=uv,uv2=np.stack([np.ones(len(v)) if d is None else d,np.zeros(len(v))],1),I=np.zeros((len(v),4),int),W=np.tile([1.,0,0,0],(len(v),1)),t=f)
VV,NN,U1,U2,WW,TT,nv,npt=[],[],[],[],[],[],0,0; rng=np.random.default_rng(1)
def thread(uvs,z,wd,b): 
    p=np.array(uvs,float); L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))]; s=np.linspace(0,L[-1],max(6,int(L[-1]/9))); from scipy.interpolate import PchipInterpolator as PI_; q=np.stack([PI_(L,p[:,k])(s) for k in (0,1)],1); r=ray(q); zz=np.interp(s,[0,L[-1]],z); X=C+r*((zz-C[2])/r[:,2])[:,None]; W1=np.zeros((len(X),len(BN))); W1[:,0]=1; add_strand(X,np.full(len(X),wd*.85/450.),np.full(len(X),-b*.62),W1,.0008)
for u,z,wd,b in [([(533,590),(541,612),(543,640),(542,682)],[.55,.56],1.1,120),([(536,594),(540,630),(536,668)],[.55,.55],.7,80),([(489,762),(487,800),(494,850),(506,895),(514,935)],[.47,.55],1.4,120),([(492,772),(497,815),(504,860),(513,925)],[.47,.56],1.2,120),([(497,778),(498,810),(500,850),(511,905)],[.48,.55],.8,95),([(505,785),(503,815),(505,850)],[.48,.52],.6,70),([(275,1160),(274,1180),(275,1204)],[.80,.80],1.5,130),([(262,1160),(262,1176)],[.80,.80],1.,60),([(339,1168),(341,1190),(340,1228)],[.86,.86],1.7,140),([(334,1168),(334,1186)],[.86,.86],1.,60),([(845,1148),(846,1166),(845,1186)],[.72,.72],1.4,120)]: thread(u,z,wd,b)
# the same drips on the side nobody drew
for a in np.radians([95,128,160,205,232,262]): 
    r0=.80; x,z=r0*np.sin(a),r0*np.cos(a); n=8; l=rng.uniform(.05,.13); X=np.stack([np.full(n,x)+rng.normal(0,.0012,n),-.085-np.linspace(0,l,n),np.full(n,z)],1); W1=np.zeros((n,len(BN))); W1[:,0]=1; add_strand(X,np.full(n,1.3/450),np.full(n,-65.),W1,.0005)
th=hair(); th['I'][:]=0; write(S+'/gd6/m/stone.glb',dict(top=one(Q['top_v'],Q['top_uv'],Q['top_f']),bits=one(Q['skirt_v'],Q['skirt_uv'],Q['skirt_f'],Q['skirt_d']),thread=th,cane=one(Q['rod_v'],Q['rod_uv'],Q['rod_f'],np.tile([-1.,1.],45)*16/450)),['root'],[-1],np.zeros((1,3)),{},30); print('triangles',dict(body=len(Fk),hands=len(HD['f']),shell=len(sh['f']),hair=len(h['t']),stone=len(Q['top_f'])+len(Q['skirt_f']),cane=len(Q['rod_f'])),round(time.time()-T0,1))
b2=np.load('work/b2.npz')['tex']; s2=np.load('work/sh2.npz'); Image.fromarray(b2).save(S+'/gd6/m/body.png',compress_level=1); Image.fromarray(np.dstack([s2['tex'],s2['al']])).save(S+'/gd6/m/shell.png',compress_level=1)
import shutil; shutil.copy('work/stone.png',S+'/gd6/m/top.png'); shutil.copy('work/bits.png',S+'/gd6/m/bits.png')
