"""join the close-up sections of one creature folder into one large drawing. join.py <folder>"""
import os,sys,json,time,numpy as np,cv2; from PIL import Image; O=os.environ['O']; D=sys.argv[1].rstrip('/')+'/'; w='x'; T0=time.time(); RIM=float(os.environ.get('RIM',60))
LIM=json.load(open(D+'limits.json')) if os.path.exists(D+'limits.json') else {}   # {"name":[[x0,y0,x1,y1],...]}: parts of a close-up not to use
M=np.load(D+'M.npy').astype(np.float32); H,W=M.shape; PICK=json.load(open(D+'pick.json')) if os.path.exists(D+'pick.json') else {}; T=[(v,PICK.get(k,k+'-a')) for k,v in json.load(open(D+'tiles.json')).items()]
bl=lambda x,s:cv2.GaussianBlur(x,(0,0),s)
bs=np.asarray(Image.open(D+'grey.png')).astype(np.float32); Q=4; ims=[];vm=[];cor=[];mk=[]
def level(x,m):   # paper black -> black
    q=np.median(x[m<.02]) if (m<.02).sum()>5000 else 8.; p=np.percentile(x[m>.9],4) if (m>.9).sum()>5000 else q; q=max(q,min(p,q+16)); return np.clip((x-q-3)*255/(252-q-3),0,255)
VAL=[None]
def register(x,m,reach):   # small shift and stretch so the drawn figure sits exactly on the source (m = the source's greys)
    k=.25; a=cv2.resize(bl(x/255,5),None,fx=k,fy=k,interpolation=cv2.INTER_AREA); b=cv2.resize(bl(m/255,5),None,fx=k,fy=k,interpolation=cv2.INTER_AREA); G=np.eye(2,3,dtype=np.float32)
    try: c,G=cv2.findTransformECC(b,a,G,cv2.MOTION_AFFINE,(3,120,1e-6),None,5)
    except cv2.error: return x,None
    G=G.copy(); G[:,2]/=k; h_,w_=x.shape; p=np.array([[0,0,1],[w_,0,1],[0,h_,1],[w_,h_,1]],float)@G.T-np.array([[0,0],[w_,0],[0,h_],[w_,h_]]); mv=abs(p).max()
    if mv>reach: return x,-mv
    ok=cv2.warpAffine(np.ones_like(x),G,(w_,h_),flags=cv2.INTER_LINEAR|cv2.WARP_INVERSE_MAP)>.999; VAL[0]=ok; return cv2.warpAffine(x,G,(w_,h_),flags=cv2.INTER_CUBIC|cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_REPLICATE).clip(0,255),mv
for (x0,y0,x1,y1),n in T:
    p=D+f'cand/{n}.png'
    if not os.path.exists(p): print('missing',n); continue
    x=np.asarray(Image.open(p).convert('L')).astype(np.float32); m=M[y0:y1,x0:x1]; x=cv2.resize(x,(x1-x0,y1-y0),interpolation=cv2.INTER_LANCZOS4).clip(0,255); x=level(x,m); VAL[0]=None; x,mv=register(x,bs[y0:y1,x0:x1],45); vm.append(np.ones(x.shape,bool) if VAL[0] is None else VAL[0].copy());
    for q0,q1,q2,q3 in LIM.get(n.split('-')[0],[]): vm[-1][max(0,q1-y0):max(0,q3-y0),max(0,q0-x0):max(0,q2-x0)]=False
    t=x>50; o=((t&(m>.3)).sum()/max(1,t.sum())); print(n,'moved',None if mv is None else round(float(mv),1),'ink on the figure',round(float(o),3)); ims.append(x); cor.append((x0,y0)); mk.append((x1-x0,y1-y0))
# neighbours get the same overall lightness: one tone curve per section, whites stay white
from scipy.optimize import least_squares
P=[]
for a in range(len(ims)):
    for b in range(a):
        X0=max(cor[a][0],cor[b][0]); Y0=max(cor[a][1],cor[b][1]); X1=min(cor[a][0]+mk[a][0],cor[b][0]+mk[b][0]); Y1=min(cor[a][1]+mk[a][1],cor[b][1]+mk[b][1])
        if X1-X0<60 or Y1-Y0<60: continue
        m=(M[Y0:Y1:3,X0:X1:3]>.5); f=lambda k:(ims[k][Y0-cor[k][1]:Y1-cor[k][1],X0-cor[k][0]:X1-cor[k][0]][::3,::3][m]/255).clip(0,1)
        if m.sum()>3000: q=np.random.default_rng(0).choice(int(m.sum()),3000); P.append((a,b,f(a)[q],f(b)[q],np.sqrt(m.sum()/2e4)))
r=least_squares(lambda g:np.r_[[c*((u**np.exp(g[a])).mean()-(v**np.exp(g[b])).mean())*10 for a,b,u,v,c in P],.25*g],np.zeros(len(ims))); print('tone curves',np.exp(r.x-r.x.mean()).round(2)); ims=[255*(i/255)**float(np.exp(g)) for i,g in zip(ims,r.x-r.x.mean())]
# seams run where the neighbours agree best
sm=[cv2.merge([cv2.resize(i,None,fx=1/Q,fy=1/Q,interpolation=cv2.INTER_AREA)]*3).astype(np.float32) for i in ims]; sc=[(a//Q,b//Q) for a,b in cor]; ms=[]
for i,(cw,ch) in zip(sm,mk):
    z=np.full(i.shape[:2],255,np.uint8); e=3; z[:e]=0; z[-e:]=0; z[:,:e]=0; z[:,-e:]=0; ms.append(z)
ms=[np.where(cv2.erode(cv2.resize(v.astype(np.uint8),(z.shape[1],z.shape[0]),interpolation=cv2.INTER_NEAREST),np.ones((5,5),np.uint8))>0,z,0).astype(np.uint8) for z,v in zip(ms,vm)]
# keep joins 60 px away from a close-up's edge wherever another close-up can cover the spot
deep=[cv2.distanceTransform(np.pad(z,1),cv2.DIST_C,3)[1:-1,1:-1]>=15 for z in ms]; cv=np.zeros((H//Q+2,W//Q+2),bool)
for q,(a,b) in zip(deep,sc): cv[b:b+q.shape[0],a:a+q.shape[1]]|=q
ms=[np.where(q|~cv[b:b+q.shape[0],a:a+q.shape[1]],z,0).astype(np.uint8) for z,q,(a,b) in zip(ms,deep,sc)]
sf=cv2.detail_GraphCutSeamFinder('COST_COLOR_GRAD',1.) if hasattr(cv2,'detail_GraphCutSeamFinder') else cv2.detail.SeamFinder_createDefault(1); out=sf.find(sm,sc,ms); ms=[(u.get() if hasattr(u,'get') else u) for u in (out if out is not None else ms)]
# pen lines change over within a few pixels, overall tone over a wide band
num=np.zeros((H,W),np.float32); den=num.copy(); nw=num.copy(); dw=num.copy()
for i,(x0,y0),z in zip(ims,cor,ms):
    z=cv2.resize(z.astype(np.float32)/255,(i.shape[1],i.shape[0]),interpolation=cv2.INTER_LINEAR); ys=slice(y0,y0+i.shape[0]); xs=slice(x0,x0+i.shape[1]); f=bl(z,4); yy,xx=np.ogrid[:z.shape[0],:z.shape[1]]; ed=np.clip(np.minimum(np.minimum(xx,z.shape[1]-1-xx),np.minimum(yy,z.shape[0]-1-yy))/80.,.0005,1).astype(np.float32); g=bl(z,24)*ed; mm=M[ys,xs]+.02; i=i.astype(np.float32); lo=bl(i*mm,22)/bl(mm,22)*np.clip(M[ys,xs]*1.1,0,1)
    num[ys,xs]+=f*(i-lo); den[ys,xs]+=f; nw[ys,xs]+=g*lo; dw[ys,xs]+=g
num=(num/np.maximum(den,1e-3)+nw/np.maximum(dw,1e-3)).clip(0,255)*np.maximum(den,1e-3)
cov=np.clip(den,0,1); R=num/np.maximum(den,1e-3)*cov+bs*(1-cov); un=(M>.3)&(cov<.5); print('figure from the whole-page drawing',round(float(un.sum()/(M>.3).sum()),3))
gap=cv2.resize((un*255).astype(np.uint8),(1000,int(1000*H/W)),interpolation=cv2.INTER_AREA); Image.fromarray(np.dstack([gap,cv2.resize(M*90,(gap.shape[1],gap.shape[0])).astype(np.uint8),gap*0])).save(D+'gap.png'); n_,l_,st_,c_=cv2.connectedComponentsWithStats(cv2.dilate(un.astype(np.uint8)[::4,::4],np.ones((9,9)))); print('gaps',[tuple(int(v*4) for v in q[:4]) for q in st_[1:] if q[4]>150])
# the source's cut-out has a faint light rim outside the dark outline; it must not become a drawn line
din=cv2.distanceTransform((M>.5).astype(np.uint8),cv2.DIST_L2,5); core=bl(cv2.dilate((bl(bs,1.5)>RIM).astype(np.uint8),np.ones((7,7),np.uint8)).astype(np.float32),2); near=np.clip((12-din)/4,0,1); R*=1-near*(1-np.clip(core*1.2,0,1))
R*=np.clip(bl(cv2.dilate(M,np.ones((15,15),np.uint8)),4)*1.15,0,1)     # nothing outside the figure
np.save(D+'big.npy',R.astype(np.float32)); Image.fromarray(cv2.resize(R,(1400,int(1400*H/W)),interpolation=cv2.INTER_AREA).clip(0,255).astype(np.uint8)).save(D+'n.png'); print(round(time.time()-T0,1),'s')
