"""mask pieces, ribbons, beads, cords, gap sheets + the body = one light mesh -> work/parts.npz
per triangle: kind (0 body, 1 mask front, 2 mask inside, 3 mask edge, 4 mask far side, 5 ribbon, 6 bead, 7 gap sheet), part (which one)"""
import sys; sys.path[:0]=['bm','tools']; from tiles import *; from ras import *; from scipy.interpolate import PchipInterpolator as PI
V=[];F=[];KD=[];PT=[];AT=[]; NV=0; PN=[]; INFO={}
def add(v,f,kind,part,at=None):
    global NV
    v=np.asarray(v,float); f=np.asarray(f,np.int64)
    if part not in PN: PN.append(part)
    V.append(v); F.append(f+NV); KD.append(np.full(len(f),kind)); PT.append(np.full(len(f),PN.index(part))); AT.append(np.zeros((len(v),3)) if at is None else np.asarray(at,float)); NV+=len(v)
_mm=np.load('work/maskmap.npz'); Zfull=np.load('work/zfull.npy')
# ---- mask
Zm=_mm['z'].astype(np.float32); lab=_mm['lab']; full=_mm['full']; H0=C[2]
yy,xx=np.mgrid[0:1941,0:1941].astype(np.float32); s=np.s_[30:720,480:940]
X_=unproj(np.stack([xx[s],yy[s]],-1)+.5,Zm[s]); gx=np.gradient(X_,axis=1); gy=np.gradient(X_,axis=0); N_=np.cross(gy,gx); N_/=np.linalg.norm(N_,axis=2,keepdims=True)+1e-9; N_[N_[...,2]<0]*=-1; N_=np.dstack([cv2.GaussianBlur(N_[...,k].astype(np.float32),(0,0),5) for k in range(3)]); N_/=np.linalg.norm(N_,axis=2,keepdims=True)+1e-9
at_=lambda im,p,o=(480,30):cv2.remap(im.astype(np.float32),(p[:,0]-o[0]-.5).astype(np.float32),(p[:,1]-o[1]-.5).astype(np.float32),1,borderMode=1).ravel()
ids=[i for i in np.unique(lab) if i>0]; cen={i:(np.where(lab==i)[1].mean(),np.where(lab==i)[0].mean()) for i in ids}; TH=.020; nm=0
for k,i in enumerate(sorted(ids,key=lambda i:cen[i][1])):
    m=nd.binary_dilation(lab==i,iterations=1); P,T,rim=flat(m,tol=.8,step=9.,inner=17.); z=at_(Zm[s],P); n=np.stack([at_(N_[...,q],P) for q in range(3)],1); n/=np.linalg.norm(n,axis=1,keepdims=True); f=unproj(P,z); n[:,2]=np.maximum(n[:,2],.35); b=f-n/np.linalg.norm(n,axis=1,keepdims=True)*TH; name='mask%d'%k; INFO[name]=cen[i]
    add(f,T,1,name); add(b,T[:,::-1],2,name); r=np.array(rim); q=len(r); j=np.arange(q)
    vv=np.concatenate([f[r[:,0]],f[r[:,1]],b[r[:,0]],b[r[:,1]]]); add(vv,np.r_[np.stack([j,j+2*q,j+q],1),np.stack([j+q,j+2*q,j+3*q],1)],3,name); nm+=2*len(T)+2*q
print('mask triangles',nm)
# the far side of the mask, behind the left outline: mirror of the near edge
import scipy.linalg as sl; d0=np.load('work/fit_bm-col.npz'); A_=np.c_[d0['u'][::50],np.ones(len(d0['u'][::50]))]; U2W=np.linalg.lstsq(A_,d0['v'][::50],rcond=None)[0]; print('u to world off by',np.abs(A_@U2W-d0['v'][::50]).max().round(5)); u2w=lambda u:np.c_[u,np.ones(len(u))]@U2W
CT=np.array([(545,212),(529,250),(521,285),(514,322),(515,352),(520,378),(524,402),(528,432),(533,461),(541,482),(550,502),(560,524),(571,546),(586,570),(602,593),(620,617),(639,639),(648,655)],float); t=np.linspace(0,1,len(CT)); a=CT+np.array([2.5,0]); za=at_(Zm[s],a); front=unproj(a,za-.012)
uy=np.interp(t,[0,.12,.3,.5,.7,.85,1],[.375,.35,.30,.235,.175,.13,.095]); ux=np.interp(uy,[.09,.11,.15,.2,.27,.35,.38],[-.012,-.035,-.085,-.128,-.146,-.122,-.10]); uz=np.interp(uy,[.09,.11,.15,.2,.27,.35,.38],[.212,.210,.200,.196,.186,.202,.225]); back=u2w(np.stack([ux,uy,uz],1))
back[:,1]=front[:,1]*.55+back[:,1]*.45; G=[]
for w in np.linspace(0,1,5): p=front*(1-w)+back*w; p[:,2]+=0; bow=np.sin(np.pi*w)*.012; p=p+np.array([-1,0,.0])*bow; G.append(p)
G=np.array(G); uvb,_=proj(G); lim=np.interp(uvb[...,1],CT[:,1],CT[:,0])+3.; ex=np.maximum(lim-uvb[...,0],0)/K; G[...,0]+=ex*(C[2]-G[...,2])/D; q=len(CT); T=[]
for r in range(4):
    for c in range(q-1): a0=r*q+c; T+=[(a0,a0+1,a0+q),(a0+1,a0+q+1,a0+q)]
at=np.stack([np.repeat(np.linspace(0,1,5),q),np.tile(t,5),np.zeros(5*q)],1); add(G.reshape(-1,3),T,4,'mask_far',at); add(G.reshape(-1,3)+np.array([.014,0,-.004]),np.array(T)[:,::-1],2,'mask_far')
# ---- ribbons
ZR=dict(r1=[.03,-.03,-.07,-.10,-.13,-.15,-.17,-.18,-.19,-.20,-.21,-.22,-.24,-.25,-.26],r2=[.10,.06,.03,0,-.03,-.06,-.08,-.10,-.13,-.16,-.17,-.17,-.16,-.15,-.15,-.16,-.17,-.18],s1=[.13,.12,.10,.08,.06,.05],r3=[.08,-.06,-.16,-.21,-.24,-.26,-.28,-.31,-.34,-.35,-.34,-.33,-.31,-.30,-.30,-.31,-.31,-.31],t3=[-.31,-.31,-.30,-.29,-.28,-.27,-.27,-.27,-.28,-.29,-.30],
 r4=[.12,.11,.09,.07,.05,.04,.03,.01,-.01,-.02,-.02,-.01,.0,.01,.02,.02,.01,.0,-.02,-.04,-.05,-.06,-.08,-.09],r5=[.20,.21,.23,.27,.29,.30,.32,.35,.40,.43,.47,.52,.56,.60,.63,.65,.66,.67],r5b=[.10,.11,.12,.13,.15,.18,.22,.25,.27,.29,.32,.35,.37,.38,.38,.38,.38,.37,.36,.36,.35,.35,.34,.32,.28,.25,.23,.22,.21],
 r6=[.27,.26,.25,.24,.23,.22,.21,.19],r7=[.13,.12,.10,.09,.08],r6b=[.06,.04,.03,.02,.02,.04,.06,.08,.10,.11,.12,.13,.14,.15,.17,.18,.18,.16,.14,.13,.14,.15,.17,.19],cl=[.16,.17,.18,.20,.22],cr=[.20,.21,.22,.23,.23],c1=[.12,.12,.11,.10,.10],c2=[.10,.10,.09,.08,.08],tl=[.365,.36,.36,.355],tc=[.21,.19,.17,.16],h1=[.0,-.02,-.03,-.04,-.05,-.05],h2=[-.07,-.08,-.08,-.07,-.07]); ZR['tail1']=[-.26,-.26,-.27,-.27]
RR=dict(R); RR['tail1']=TAIL['r1']; FRC={k:v[1] for k,v in REF.items()}; FRC['tail1']=np.linspace(0,1,len(TAIL['r1'])); SGN=dict(r1=1,r2=-1,r3=1,r4=-1,r5=1,r5b=-1,r6=1,r6b=-1,t3=1); nr=0; CURVE={}
for k,p in RR.items():
    p=np.array(p,float); d=p[:,2:]-p[:,:2]; d/=np.linalg.norm(d,axis=1,keepdims=True)+1e-9; g=3. if k!='tail1' else 2.; L=p[:,:2]-d*g; Q=p[:,2:]+d*g; mid=(L+Q)/2; sl_=np.r_[0,np.cumsum(np.linalg.norm(np.diff(mid,axis=0),axis=1))]; wd=np.linalg.norm(Q-L,axis=1); st=20. if sl_[-1]>250 else 14.
    # keep the traced corners exactly, add points between them
    ss=np.linspace(0,sl_[-1],max(3,int(round(sl_[-1]/st))+1)); L_=np.stack([np.interp(ss,sl_,L[:,q]) for q in (0,1)],1); Q_=np.stack([np.interp(ss,sl_,Q[:,q]) for q in (0,1)],1); z=PI(np.linspace(0,1,len(ZR[k])),ZR[k])(np.interp(ss,sl_,FRC[k])); w=np.linalg.norm(Q_-L_,axis=1); big=nd.maximum_filter1d(w,max(3,int(160/st))); big=nd.gaussian_filter1d(big,max(1,60/st)); dep=np.sqrt(np.maximum(big**2-w**2,0)); dep=np.minimum(dep,1.3*w); dep=nd.gaussian_filter1d(dep,1.2)*SGN.get(k,1)*np.cos(ss/210.+len(k)); nt=5 if w.mean()>34 else 3; ts=np.linspace(0,1,nt); vv=[];at=[]
    for i in range(len(ss)):
        for u in ts: vv.append(unproj(L_[i]*(1-u)+Q_[i]*u,z[i]+(dep[i]*(u-.5)+(.25-(u-.5)**2)*.35*w[i])/K)); at.append((ss[i],u,0))
    T=[]
    for i in range(len(ss)-1):
        for j in range(nt-1): a0=i*nt+j; T+=[(a0,a0+nt,a0+1),(a0+1,a0+nt,a0+nt+1)]
    add(vv,T,5,k,at); nr+=len(T); INFO[k]=(ss,L_,Q_); CURVE[k]=np.c_[ss,unproj((L_+Q_)/2,z)]
print('ribbon triangles',nr)
# ---- beads: turned shapes. each point remembers where in the drawing it looks
ZB=dict(r1=-.255,r2=-.18,s1=.075,r3=-.30,r5=.67,r6b=.20,pend=.27,earn=None,chin=.36,earf=None); nb=0
near=np.nanmedian(Zfull[468:484,915:931]); far=np.nanmedian(Zfull[628:648,586:600]); print('earrings z',near,far); 
def lathe(x,y,w,h,a,z,name,na=10,nh=6):
    global nb
    a=np.radians(a); ax=np.array([np.sin(-a),np.cos(a)]); si=np.array([np.cos(a),np.sin(a)]); vv=[];at=[]; th=np.linspace(-np.pi/2,np.pi/2,nh+1); n2=2*na
    for i,t_ in enumerate(th):
        for j in range(n2+1):
            az=-np.pi+2*np.pi*j/n2; r=np.cos(t_)*w; hh=np.sin(t_)*h; p=np.array([x,y])+si*r*np.sin(az)+ax*hh; vv.append(unproj(p,z+r*np.cos(az)/K)); at.append((az,np.sin(t_),0))
    T=[]
    for i in range(nh):
        for j in range(n2):
            a0=i*(n2+1)+j
            if i>0: T.append((a0,a0+n2+1,a0+1))
            if i<nh-1: T.append((a0+1,a0+n2+1,a0+n2+2))
    T=np.array(T); vv=np.array(vv); e=vv.mean(0); nn=np.cross(vv[T[:,1]]-vv[T[:,0]],vv[T[:,2]]-vv[T[:,0]]); 
    if (nn*(vv[T].mean(1)-e)).sum()<0: T=T[:,::-1]
    add(vv,T,6,name,at); nb+=len(T); INFO[name]=(x,y,w,h,a)
BZ={}
for k,v in B.items():
    for i,(x,y,w,h,a) in enumerate(v):
        z=ZB[k]
        if k=='earn': z=near if near==near else .25
        if k=='earf': z=far if far==far else .1
        if k=='r6b' and i==0: z=.215
        if k=='r1': z=-.255
        name='%s.%d'%(k,i); z=.165 if (k=='r6b' and i==0) else z; BZ[name]=(x,y,z); big=max(w,h)>12; lathe(x,y,w+1.8,h+1.8,a,z,name,9 if big else 6,7 if big else 4)
def tube(p,z,r,name,n=8):
    global nb
    p=np.array(p,float); z=np.broadcast_to(z,len(p)); t=np.gradient(p,axis=0); t/=np.linalg.norm(t,axis=1,keepdims=True); s_=np.stack([-t[:,1],t[:,0]],1); vv=[];at=[]; l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))]
    for i in range(len(p)):
        for j in range(n+1): az=-np.pi+2*np.pi*j/n; vv.append(unproj(p[i]+s_[i]*r*np.sin(az),z[i]+r*np.cos(az)/K)); at.append((az,l[i],0))
    T=[]
    for i in range(len(p)-1):
        for j in range(n): a0=i*(n+1)+j; T+=[(a0,a0+n+1,a0+1),(a0+1,a0+n+1,a0+n+2)]
    add(vv,T,6,name,at); nb+=len(T); INFO[name]=(p,s_,r,l)
zn=near if near==near else .25; zf=far if far==far else .1; zp=float(Zm[350,890])
ends=lambda a,b,n=5:np.linspace(a,b,n)
tube(ends((923,366),(923,448)),zn,5.5,'rod_near'); tube(ends((748,650),(745,738)),.36,5.5,'rod_chin'); tube(ends((592,572),(594,613)),zf,5.5,'rod_far1'); tube(ends((594,652),(596,686)),zf,5.5,'rod_far2'); tube([(881,353),(884,351.5),(901,344),(917,337),(934,330),(949,324),(953,322.5)],np.array([zp-.03,zp-.01,zp+.012,zp+.018,zp+.02,zp+.02,zp+.02]),9.5,'pin'); an=np.linspace(-.3,np.pi+.45,9); tube(np.stack([925+12*np.cos(an),346+16*np.sin(an)],1),zn+.01,4.5,'ring',6); tube([(918,316),(917,328),(916,346),(917,358)],zn+.035,3.5,'ring2',6); tube([(334,1545),(336,1555),(341,1563)],-.18,7,'neck2')
print('bead triangles',nb)
# ---- body and the sheets that close its gaps
bd=dict(np.load('work/body.npz')); bv,bf_=bd['v'],bd['f'].astype(np.int64)
# the heart: the light mesh crumpled its far side, so a smooth bulb sits just behind the drawn front and carries the drawn petals round
HX,HY,HW,HH=872,684,112,104; buv,bzz=proj(bv); b_z,b_i,_=ras(buv,bzz,bf_,1941,1941); hy,hx=np.mgrid[HY-60:HY+70:6,HX-30:HX+90:6]; zf_=float(np.median(C[2]-b_z[hy,hx][b_i[hy,hx]>=0])); RZ=HW/K*.98; HC=unproj(np.array([HX,HY],float),zf_-RZ-.004); RD=np.array([HW/K,HH/K,RZ]); print('heart front at',round(zf_,3),'middle',HC.round(3))
sees=np.zeros(len(bf_),bool); c_=np.bincount(b_i[b_i>=0],minlength=len(bf_)); sees=c_>6; cb_=bv[bf_].mean(1); rr=np.linalg.norm((cb_-HC)/RD,axis=1); flat_=c_/np.maximum(np.linalg.norm(np.cross(bv[bf_[:,1]]-bv[bf_[:,0]],bv[bf_[:,2]]-bv[bf_[:,0]]),axis=1)/2*K*K,1); gone=((rr<1.22)&~sees|(rr<1.35)&(flat_<.30)&(cb_[:,0]<HC[0]))&(cb_[:,1]<HC[1]+RD[1]*.75)&(cb_[:,2]>HC[2]-RD[2]*1.0); print('crumpled triangles taken away',gone.sum()); bd['f']=bf_[~gone]
add(bd['v'],bd['f'],0,'body',bd['u'])
na_,nh_=22,9; vv=[];at_b=[]
for i in range(nh_+1):
    t_=-np.pi/2+np.pi*i/nh_
    for j in range(na_+1): az=-np.pi+2*np.pi*j/na_; vv.append(HC+RD*[np.cos(t_)*np.sin(az)*(.66 if az<0 else 1.),-np.sin(t_),np.cos(t_)*np.cos(az)]); at_b.append((az,np.sin(t_),0))
T=[]
for i in range(nh_):
    for j in range(na_):
        a0=i*(na_+1)+j
        if i>0: T.append((a0,a0+na_+1,a0+1))
        if i<nh_-1: T.append((a0+1,a0+na_+1,a0+na_+2))
T=np.array(T); vv=np.array(vv); nn=np.cross(vv[T[:,1]]-vv[T[:,0]],vv[T[:,2]]-vv[T[:,0]]); T=T if (nn*(vv[T].mean(1)-HC)).sum()>0 else T[:,::-1]; add(vv,T,0,'bulb',at_b); INFO['bulb']=dict(xywh=(HX,HY,HW,HH)); print('bulb triangles',len(T))
v,f=np.concatenate(V),np.concatenate(F); uv,z=proj(v); zb,fi,_=ras(uv,z,f,1941,1941); a1=ALPHA[::2,::2]; al=cv2.resize(ALPHA,(1941,1941),interpolation=cv2.INTER_AREA)
kd=np.concatenate(KD); uv_y=np.arange(1941)[:,None]; bz,bi,_=ras(*proj(bd['v']),bd['f'].astype(np.int64),1941,1941); mz_=nd.binary_dilation(full,iterations=9)&~_mm['holes']; nb_=~mz_&(~nd.binary_dilation(OWN==len(NAMES)-1,iterations=9)|(uv_y<650)); need=(al>.35)&nb_&(((OWN==0)&(bi<0)&((fi<0)|(uv_y<905)))|(_mm['holes']&(bi<0))); need[765:870,690:800]&=(fi<0)[765:870,690:800]; need=nd.binary_closing(nd.binary_dilation(need,iterations=2),iterations=2); lb,n=nd.label(need); sz=np.bincount(lb.ravel()); lb[(sz[lb]<60)]=0; print('gap pixels',int((lb>0).sum()),'of body',int(((al>.35)&(OWN==0)).sum()),'patches',len(np.unique(lb))-1)
grown=nd.binary_dilation(lb>0,iterations=5)&(nd.binary_dilation(al>.2,iterations=3)); gl,n=nd.label(grown); zz=np.where(bi>=0,C[2]-bz,np.nan); ng=0
known=(bi>=0); zk=np.where(known,zz,0).astype(np.float32)
for i in range(1,n+1):
    o=nd.find_objects((gl==i).astype(np.int32))[0]; y0,y1,x0,x1=max(0,o[0].start-60),min(1941,o[0].stop+60),max(0,o[1].start-60),min(1941,o[1].stop+60); m=(gl==i)[y0:y1,x0:x1]; kn=known[y0:y1,x0:x1]&nd.binary_dilation(m,iterations=14)
    if m.sum()<90: continue
    if kn.sum()<30: zc=np.full(m.shape,.1)
    else: h=(kn.shape[0]//4*4,kn.shape[1]//4*4); zc=cv2.GaussianBlur(fill(zk[y0:y1,x0:x1],kn,w=60.).astype(np.float32),(0,0),3)
    try: P,T,_=flat(m,tol=1.2,step=12.,inner=26.)
    except Exception as e: print('skip',o,e); continue
    if not len(T): continue
    lo,hi=np.percentile(zk[y0:y1,x0:x1][kn],[30,80]) if kn.any() else (.1,.1); hi=min(hi,lo+.10); zc=cv2.GaussianBlur(zc.astype(np.float32),(0,0),9); zz_=np.clip(cv2.remap(zc.astype(np.float32),(P[:,0]-.5).astype(np.float32),(P[:,1]-.5).astype(np.float32),1,borderMode=1).ravel(),lo-.01,hi+.01); pc_=P.mean(0)+[x0,y0]; zz_=np.full(len(zz_),.05) if 745<pc_[0]<815 and 765<pc_[1]<835 else zz_; add(unproj(P+np.array([x0,y0]),zz_-.006),T,7,'body',np.zeros((len(P),3))); ng+=len(T)
print('gap triangles',ng); v,f,kd,pt,at=np.concatenate(V),np.concatenate(F),np.concatenate(KD),np.concatenate(PT),np.concatenate(AT); print('all',len(v),len(f))
import pickle; np.savez('work/parts.npz',v=v,f=f,kd=kd,pt=pt,at=at,U2W=U2W); pickle.dump(dict(PN=PN,INFO=INFO,CURVE=CURVE,BZ=BZ),open('work/parts.pkl','wb'))
uv,z=proj(v); zb,fi,_=ras(uv,z,f,1941,1941); cover=fi>=0; mm_=(al>.5); print('drawn but no surface',int((mm_&~cover).sum()),'of',int(mm_.sum())); k=np.array([[90,90,90],[230,210,170],[60,60,120],[200,120,60],[160,60,160],[80,170,190],[230,190,70],[220,70,70],[10,10,12]]); im=k[np.where(cover,kd[fi],8)]*.55+INK[::2,::2]*.45; im[mm_&~cover]=(255,0,255); Image.fromarray(im.clip(0,255).astype(np.uint8)).save('shot/parts.png')
Image.fromarray(np.vstack([np.hstack([look(v,f,yy_,5,700,700,s=330,c=np.array([.05,1.0,.1])) for yy_ in q_]) for q_ in ((0,60,120),(180,240,300))])).save('shot/around.png')
