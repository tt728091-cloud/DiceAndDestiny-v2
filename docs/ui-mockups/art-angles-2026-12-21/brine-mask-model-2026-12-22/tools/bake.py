"""lay the drawing on the light mesh: map, ink, colour, glow -> work/tex.npz + work/mesh.npz"""
import time; T0=time.time(); import sys; sys.path[:0]=['bm','tools']; from tiles import *; from ras import *; import xatlas,pickle; from scipy.spatial import cKDTree; from numba import njit
tick=lambda s:print(s,round(time.time()-T0,1),flush=True)
q=np.load('work/parts.npz'); v,f,kd,pt,at=q['v'],q['f'],q['kd'],q['pt'],q['at']; PK=pickle.load(open('work/parts.pkl','rb')); PN,INFO=PK['PN'],PK['INFO']; U2W=q['U2W']; body=PN.index('body'); W_,H_=4096,int(sys.argv[1]) if len(sys.argv)>1 else 3072
uv,z=proj(v); fc=v[f].mean(1); fn=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]); fn/=np.linalg.norm(fn,axis=1,keepdims=True)+1e-12
# which body triangles the drawing shows (only the hood itself can hide them)
bf=np.where((kd==0)|(kd==7))[0]; bz,bi,_=ras(uv,z,f[bf],1941,1941); seen=np.zeros(len(f),bool); seen[bf[np.unique(bi[bi>=0])]]=True; az,ai,_=ras(uv,z,f,1941,1941); seenall=np.zeros(len(f),bool); c=np.bincount(ai[ai>=0],minlength=len(f)); seenall=c>3
SC=dict(); sc=np.ones(len(f)); sc[kd==2]=.36; sc[kd==3]=.55; sc[kd==4]=.75; sc[(kd==0)&~seen]=.5; sc[(kd==3)&seenall]=.8
A=xatlas.Atlas(); G=[]
for s in np.unique(sc):
    for grp in ((0,7),(1,2,3,4),(5,),(6,)):
        m=(sc==s)&np.isin(kd,grp)
        if not m.any(): continue
        j,i=np.unique(f[m],return_inverse=True); A.add_mesh((v[j]*s).astype(np.float32),i.reshape(-1,3).astype(np.uint32)); G.append((np.where(m)[0],j))
co=xatlas.ChartOptions(); co.max_iterations=2; co.max_cost=4.; co.normal_deviation_weight=1.; po=xatlas.PackOptions(); po.padding=5; po.bilinear=True; po.resolution=W_; po.texels_per_unit=0; po.texels_per_unit=float(sys.argv[2]) if len(sys.argv)>2 else 1650.; po.resolution=0; po.max_chart_size=0; po.rotate_charts=True
A.generate(co,po); print('charts',A.chart_count,'use',round(float(A.utilization),2),A.width,A.height,'sheets',A.atlas_count); aw,ah=A.width,A.height
VM=[];UV=[];FF=[];FI=[]; n=0
for k,(fi_,j) in enumerate(G): m,i,t=A[k]; VM.append(j[m]); UV.append(t); FF.append(i.astype(np.int64)+n); FI.append(fi_); n+=len(m)
VM,UV,FF,FI=np.concatenate(VM),np.concatenate(UV),np.concatenate(FF),np.concatenate(FI); tick('map')
S_=max(aw,ah); W_=H_=0; W_,H_=aw,ah; px=UV*[aw,ah]; aw,ah=[-(-q_//8)*8 for q_ in (aw,ah)]; W_,H_=aw,ah; UV=px/[aw,ah]; _,ti,bc=ras(px,np.ones(len(px)),FF,ah,aw); m=ti>=0; yy,xx=np.where(m); t=ti[m]; w1,w2=bc[m][:,0].astype(float),bc[m][:,1].astype(float); w=np.stack([1-w1-w2,w1,w2],1); vi=VM[FF[t]]; X=np.einsum('ij,ijk->ik',w,v[vi]); AT=np.einsum('ij,ijk->ik',w,at[vi]); fi=FI[t]; K_=kd[fi]; P_=pt[fi]; D_,zt=proj(X); tick('texels %.2f M of %.2f M'%(len(t)/1e6,aw*ah/1e6))
IN1=INK.mean(2); nT=len(t); g=np.zeros(nT,np.float32); al=np.ones(nT,np.float32); cl=np.zeros((nT,3),np.float32); al2=samp(cv2.resize(MA,(3882,3882)) if MA.shape[0]!=3882 else MA,D_[:,0],D_[:,1]); alr=samp(ALPHA,D_[:,0],D_[:,1]); SH=(_mm_:=np.load('work/maskmap.npz'))['full']&~_mm_['holes']; HO=_mm_['holes']
own=lambda p:OWN[np.clip(p[:,1].astype(int),0,1940),np.clip(p[:,0].astype(int),0,1940)]
# --- layers with what stands in front taken out
def filled(ownmask,qk,qc,grow=3):
    """the drawing with everything that is not this part replaced by strokes; the join follows the ink"""
    bad=cv2.resize(nd.binary_dilation(~ownmask,iterations=grow).astype(np.float32),(3882,3882),interpolation=cv2.INTER_LINEAR); b=cv2.GaussianBlur(bad,(0,0),1.2)[...,None]; b=np.clip(b*1.6-.3,0,1); return (IN1*(1-b[...,0])+qk*b[...,0]).astype(np.float32),(COL*(1-b)+qc*b).astype(np.float32)
QC=lambda b,H,W,s,bl,ov,flip=False,clean=0.:(lambda r:(r[0][...,0],r[1]))(quilt(b,H,W,s,bl=bl,ov=ov,flip=flip,clean=clean))
q1,c1=QC([(965,235,1060,420),(1015,440,1100,560),(1100,430,1200,640),(1180,330,1290,480)],3882,1941,3,150,48,clean=1.); q1=np.hstack([q1,q1[:,::-1]]); c1=np.hstack([c1,c1[:,::-1]]); tick('cloth strokes')
qd,cd=QC([(835,455,905,565),(948,440,1003,565)],1400,1400,5,104,34); qb,cb=QC([(636,150,712,240),(655,410,712,470),(740,430,790,520)],1400,1400,6,84,28,True); tick('more strokes')
mk=NAMES.index('mask'); BL=filled((OWN==0)|((OWN>0)&(OWN<mk)&(np.arange(1941)[:,None]<905))|(OWN<0)|HO,q1,c1,1); ML=filled(OWN!=len(NAMES)-1,cv2.copyMakeBorder(qb,0,3882-1400,0,3882-1400,cv2.BORDER_REFLECT) if False else np.tile(np.block([[qb,qb[:,::-1]],[qb[::-1],qb[::-1,::-1]]]),(2,2))[:3882,:3882],np.tile(np.concatenate([np.concatenate([cb,cb[:,::-1]],1),np.concatenate([cb[::-1],cb[::-1,::-1]],1)],0),(2,2,1))[:3882,:3882],2); tick('layers')
tile=lambda im,x,y:samp(im,np.abs((x+im.shape[1]/S*40)%(im.shape[1]/S*2)-im.shape[1]/S).clip(1,im.shape[1]/S-1),np.abs((y+im.shape[0]/S*40)%(im.shape[0]/S*2)-im.shape[0]/S).clip(1,im.shape[0]/S-1))
def put(s,a,b): g[s]=a; cl[s]=b
raw=lambda p:(samp(IN1,p[:,0],p[:,1]),samp(COL,p[:,0],p[:,1]))
az_=samp(cv2.resize(np.where(ai>=0,az,99.).astype(np.float32),(3882,3882),interpolation=0),D_[:,0],D_[:,1]); first=zt<az_+.012
sh2=cv2.GaussianBlur(cv2.resize(SH.astype(np.float32),(3882,3882)),(0,0),1.); W2U=np.linalg.pinv(np.c_[U2W,[0,0,0,1]]); w2u=lambda X:(np.c_[X,np.ones(len(X))]@W2U)[:,:3]
wd=np.load('work/warp.npz'); fd=np.load('work/fit_bm-col.npz'); st=slice(None,None,23); p0,_=proj(fd['v'][st].astype(float)); p1,_=proj(wd['v'][st].astype(float)); KT=cKDTree(p0)
def mirror(X):
    """the same spot on the other side of the creature, as a place in the drawing"""
    p,z=proj(X); dd,jj=KT.query(p,k=6,workers=8); w=1/(dd+4)**2; w/=w.sum(1,keepdims=True); back=p-((p1-p0)[jj]*w[...,None]).sum(1); u=w2u(unproj(back,C[2]-z)); u[:,0]=-.036-u[:,0]; Y=np.c_[u,np.ones(len(u))]@U2W; p,z=proj(Y); dd,jj=KT.query(p,k=6,workers=8); w=1/(dd+4)**2; w/=w.sum(1,keepdims=True); return p+((p1-p0)[jj]*w[...,None]).sum(1),z,u
# --- mask front
s=K_==1; Nn=fn[fi[s]]; vd=X[s]-C; vd/=np.linalg.norm(vd,axis=1,keepdims=True); fc_=np.abs((Nn*vd).sum(1)); e=np.clip((fc_-.12)/.08,0,1)[:,None]; e=np.where(D_[s,0][:,None]>546,1,e); xq,yq=D_[s,0]*.5+zt[s]*700,D_[s,1]; put(s,samp(ML[0],D_[s,0],D_[s,1])*e[:,0]+tile(qb,xq,yq)*(1-e[:,0]),samp(ML[1],D_[s,0],D_[s,1])*e+tile(cb,xq,yq)*(1-e)); al[s]=np.minimum(np.clip(samp(sh2,D_[s,0],D_[s,1])*2.2-.35,0,1),al2[s]*1.2)
# --- inside of the mask, edges
s=K_==2; a,b=tile(qd,D_[s,0]*.8,D_[s,1]*.8),tile(cd,D_[s,0]*.8,D_[s,1]*.8); e=(first[s]&(own(D_[s])==mk)); r=raw(D_[s]); put(s,np.where(e,r[0],a),np.where(e[:,None],r[1],b)); al[s]=np.where(alr[s]>.5,1,0)
s=K_==3; a,b=np.clip(tile(qd,D_[s,0]+zt[s]*900,D_[s,1]+zt[s]*300)*1.5+62,0,235)/.8,tile(cb,D_[s,0]+zt[s]*900,D_[s,1]+zt[s]*300); e=first[s]&((own(D_[s])==mk)|(own(D_[s])==0)); r=raw(D_[s]); put(s,np.where(e,r[0],a*.8),np.where(e[:,None],r[1],b)); al[s]=np.clip(alr[s]*3-1.,0,1)
# --- far side of the mask: the near side mirrored
s=K_==4; mp,mz,_=mirror(X[s]); ok=samp(sh2,mp[:,0],mp[:,1])>.6; a,b=tile(qb,mp[:,0],mp[:,1]),tile(cb,mp[:,0],mp[:,1]); put(s,np.where(ok,samp(ML[0],mp[:,0],mp[:,1]),a),np.where(ok[:,None],samp(ML[1],mp[:,0],mp[:,1]),b)); al[s]=(alr[s]>.5); e=(first[s]&(own(D_[s])==mk)); r=raw(D_[s]); g[s]=np.where(e,r[0],g[s]); cl[s]=np.where(e[:,None],r[1],cl[s]); tick('mask')
# --- ribbons: what a bead or another ribbon hides is filled from the same ribbon just before or after
for k in [n for n in PN if n in INFO and isinstance(INFO[n],tuple) and len(INFO[n])==3 and n not in ('body',)]:
    s=np.where((K_==5)&(P_==PN.index(k)))[0]
    if not len(s): continue
    ss,L_,Q_=INFO[k]; me=NAMES.index(k); L=ss[-1]; nx=int(L)+1; ny=48; gs=np.linspace(0,L,nx); gt=np.linspace(0,1,ny); a=np.stack([np.interp(gs,ss,L_[:,q]) for q in (0,1)],1); b=np.stack([np.interp(gs,ss,Q_[:,q]) for q in (0,1)],1); pp=a[None]*(1-gt[:,None,None])+b[None]*gt[:,None,None]; o=OWN[np.clip(pp[...,1].astype(int),0,1940),np.clip(pp[...,0].astype(int),0,1940)]; rk={n:i for i,n in enumerate(NAMES)}; hid=(o>me)&(o!=me); near=np.zeros_like(hid)
    hid=nd.binary_dilation(hid,np.ones((3,5)),iterations=1); src=np.tile(np.arange(nx),(ny,1))
    for r in range(ny):
        lb,nn=nd.label(hid[r])
        for i in range(1,nn+1):
            j=np.where(lb==i)[0]; lo,hi=j[0]-1,j[-1]+1; A1=lo>=0; B1=hi<nx; d1=j-lo; d2=hi-j; u1=2*lo-j; u2=2*hi-j; okA=A1&(u1>=0); okB=B1&(u2<nx); useA=okA&(~okB|(d1<=d2)); useB=okB&~useA; src[r,j[useA]]=u1[useA]; src[r,j[useB]]=u2[useB]
    bad=hid[np.arange(ny)[:,None],src]; sm=nd.distance_transform_edt(bad,return_distances=False,return_indices=True) if bad.any() and not bad.all() else None
    if sm is not None: src=np.where(bad,src[sm[0],sm[1]],src)
    ri=np.clip(AT[s,1]*(ny-1),0,ny-1); si=np.clip(AT[s,0],0,nx-1.001); h=hid[ri.round().astype(int),si.round().astype(int)]; s2=np.where(h,src[ri.round().astype(int),si.astype(int)]+(0),si); tt=AT[s,1]; a=np.stack([np.interp(s2,ss,L_[:,q]) for q in (0,1)],1); b=np.stack([np.interp(s2,ss,Q_[:,q]) for q in (0,1)],1); p=np.where(h[:,None],a*(1-tt[:,None])+b*tt[:,None],D_[s]); g[s],cl[s]=raw(p); al[s]=samp(ALPHA,p[:,0],p[:,1])
tick('ribbons')
# --- beads and cords: the drawn front, folded round to the back
s=np.where(K_==6)[0]; naz=AT[s,0]; aa=np.abs((naz+np.pi)%(2*np.pi)-np.pi); aa=np.where(aa>np.pi/2,np.pi-aa,aa); lim=np.radians(66); wr=lambda a:(a+np.pi)%(2*np.pi)-np.pi; fr_=np.abs(wr(naz))<np.radians(80); loc=np.where(fr_,wr(naz),np.where(np.abs(wr(naz-np.radians(126)))<np.abs(wr(naz+np.radians(126))),wr(naz-np.radians(126)),wr(naz+np.radians(126)))); a2=np.abs(loc); sg=np.sign(np.sin(loc)); p=np.zeros((len(s),2))
for i,nm in enumerate(PN):
    j=np.where(P_[s]==i)[0]
    if not len(j) or nm not in INFO: continue
    I=INFO[nm]
    if len(I)==5: x,y,w_,h_,a=I; sl=AT[s[j],1]; r=np.sqrt(np.maximum(1-sl**2,0)); p[j]=np.array([x,y])+np.array([np.cos(a),np.sin(a)])*(r*w_*np.sin(a2[j])*sg[j])[:,None]*.97+np.array([np.sin(-a),np.cos(a)])*(sl*h_*.97)[:,None]
    elif len(I)==4: P0,S0,r0,l0=I; ll=AT[s[j],1]; c=np.stack([np.interp(ll,l0,P0[:,q]) for q in (0,1)],1); n_=np.stack([np.interp(ll,l0,S0[:,q]) for q in (0,1)],1); p[j]=c+n_*(r0*.9*np.sin(a2[j])*sg[j])[:,None]
g[s],cl[s]=raw(p); tick('beads')
# --- hood, heart, core
s=np.where((K_==0)|(K_==7))[0]; Nn=fn[fi[s]]; vd=X[s]-C; vd/=np.linalg.norm(vd,axis=1,keepdims=True); face=np.abs((Nn*vd).sum(1)); zb2=cv2.resize(np.where(bi>=0,bz,99.).astype(np.float32),(3882,3882),interpolation=0); zi=samp(cv2.erode(zb2,np.ones((3,3))),D_[s,0],D_[s,1]); fs_=(K_[s]==7)|(first[s]&(face>.04)); vis=(zt[s]<zi+.012+.02*(1-face))|fs_
wf=np.where(K_[s]==7,1,vis*np.clip((face-.05)/.3,0,1)+vis*1e-3); mp,mz,_=mirror(X[s]); mzi=samp(cv2.erode(zb2,np.ones((3,3))),mp[:,0],mp[:,1]); Nu=Nn@np.linalg.inv(U2W[:3]).T if False else Nn; uN=Nn@U2W[:3].T; uN/=np.linalg.norm(uN,axis=1,keepdims=True)+1e-9; uN[:,0]*=-1; mN=uN@U2W[:3]; mN/=np.linalg.norm(mN,axis=1,keepdims=True)+1e-9; mf=np.abs((mN*vd).sum(1)); md=np.abs(mz-mzi); mOK=(samp(MA,mp[:,0],mp[:,1])>.95)&(md<.5); wm=mOK*np.clip((mf-.08)/.25,0,1)*.93*np.where(md<.12,1,.6)
# the drawing's holes must not be mirrored to the back: two of them side by side read as eyes
hb=cv2.GaussianBlur(IN1[::2,::2],(0,0),5.); hl,hn=nd.label((hb<20)&(np.arange(1941)[:,None]<520)&(np.arange(1941)[None]>940)&(OWN==0)); hk=np.r_[False,np.bincount(hl.ravel())[1:]>220]; HB=cv2.GaussianBlur(nd.binary_dilation(hk[hl],iterations=9).astype(np.float32),(0,0),3.); HB=cv2.resize(HB,(3882,3882)); wm*=1-np.clip(samp(HB,mp[:,0],mp[:,1])*1.5,0,1); Image.fromarray(np.dstack([IN1[::2,::2],IN1[::2,::2],HB[::2,::2]*200]).clip(0,255).astype(np.uint8)[60:760,560:1500]).save('shot/holes.png')
u=w2u(X[s]); an=np.arctan2(u[:,0]+.018,-(u[:,2]-.02)); qx=an*330.+970; qy=(.5-u[:,1])*1700+300; wq=np.full(len(s),.42)
w=np.stack([wf,wm,wq],1)**14; w[wf>=.3]=[1,0,0]; w/=w.sum(1,keepdims=True)+1e-30; vals=[samp(BL[0],D_[s,0],D_[s,1]),samp(BL[0],mp[:,0],mp[:,1]),samp(q1,qx%1941,qy%1941)]; cols=[samp(BL[1],D_[s,0],D_[s,1]),samp(BL[1],mp[:,0],mp[:,1]),samp(c1,qx%1941,qy%1941)]
# seen through the holes of the mask: the drawing as it is
g[s]=sum(w[:,i]*vals[i] for i in range(3)); cl[s]=sum(w[:,i:i+1]*cols[i] for i in range(3)); inner=(D_[s,1]>745)|(D_[s,0]>1385); al[s]=np.where(inner,np.where(K_[s]==7,alr[s],alr[s]),np.clip((al2[s]-.35)/.4,0,1)); rg=np.random.default_rng(4); ka=((an+np.pi)/(2*np.pi)*46); kr=rg.random(48); kw=rg.random(48); ki=ka.astype(int)%46; tr=np.abs(ka%1-.5)*2; low=np.interp(D_[s,0],[640,700,760,850,950,1020,1080,1140,1200,1350],[720,760,790,800,890,890,870,830,790,840]); ragged=low-6-20*kr[ki]-34*tr**(1.2+kw[ki]*2); hidden=(w[:,0]<.5)&~first[s]; al[s]=np.where(hidden&(D_[s,1]>ragged),0,al[s]); print('body: drawn',w[:,0].mean().round(3),'mirrored',w[:,1].mean().round(3),'strokes',w[:,2].mean().round(3)); tick('hood')
# --- the bulb: the free right half of the drawn heart, folded round and round
bu=np.where((K_==0)&(P_==PN.index('bulb')))[0]; hx,hy,hw,hh=INFO['bulb']['xywh']; azb=AT[bu,0]; lt=np.clip(AT[bu,1],-1,1); nb_=fn[fi[bu]]; vb=X[bu]-C; vb/=np.linalg.norm(vb,axis=1,keepdims=True); hb_=1-first[bu]*np.clip((np.abs((nb_*vb).sum(1))-.28)/.22,0,1); hidb=hb_>.5; fo=np.abs((np.degrees(azb)+180.)%116.-58.)+6.; pb=np.stack([hx+hw*.94*np.sqrt(1-lt**2)*np.sin(np.radians(fo)),hy+hh*.90*lt],1); gb,cb_=raw(pb); hs_=~hidb; dq=cKDTree(X[bu][hs_][::7]).query(X[bu],workers=8)[0]; dq=np.clip(dq/.075,0,1); sh_=.34+.66*dq*dq*(3-2*dq); top_=np.clip((lt+1.02)/.5,0,1); sh_*=.45+.55*top_; gb=gb*sh_; g[bu]=gb*hb_+g[bu]*(1-hb_); cl[bu]=cb_*hb_[:,None]+cl[bu]*(1-hb_[:,None]); al[bu]=np.where(hidb,1,al[bu])
# --- glow: the heart (as painted green) in drawing space, thinned where the drawing is dark
cg=cv2.GaussianBlur(COL[...,1]-np.maximum(COL[...,0],COL[...,2]*.9),(0,0),4.); hz=np.zeros((1941,1941),np.float32); cv2.ellipse(hz,(872,680),(118,112),0,0,360,1,-1); hz=cv2.GaussianBlur(hz,(0,0),16); hz=cv2.resize(hz,(3882,3882)); GL=np.clip(cg/40,0,1)*hz; Image.fromarray((GL[::2,::2]*255).astype(np.uint8)).save('shot/glow.png'); gl=np.zeros(nT,np.float32); gl[s]=samp(GL,D_[s,0],D_[s,1])*w[:,0]
gl[bu]=np.where(hidb,samp(GL,pb[:,0],pb[:,1]),gl[bu])
# --- bits of cloth that hang on nothing are taken away
from scipy.sparse import coo_matrix as _coo; from scipy.sparse.csgraph import connected_components as _cc
A0=np.zeros((ah,aw),bool); A0[m]=(al>.5)&np.isin(K_,(0,7)); LB,nl=nd.label(A0,np.ones((3,3))); bm_=np.isin(kd[FI],(0,7)); fe=FF[bm_]; Ea=[];Eb=[]
key=[];lbv=[]
for a_,b_ in ((0,1),(1,2),(2,0)):
    i0,i1,i2=fe[:,a_],fe[:,b_],fe[:,3-a_-b_]; sw=VM[i0]>VM[i1]; p0=np.where(sw,i1,i0); p1=np.where(sw,i0,i1); ek=VM[p0].astype(np.int64)*len(v)+VM[p1]
    for ti_,tt_ in enumerate((.1,.3,.5,.7,.9)): q_=(px[p0]*(1-tt_)+px[p1]*tt_)*.94+px[i2]*.06; key.append(ek*5+ti_); lbv.append(LB[np.clip(q_[:,1].astype(int),0,ah-1),np.clip(q_[:,0].astype(int),0,aw-1)])
key=np.concatenate(key); lbv=np.concatenate(lbv); k_=lbv>0; key,lbv=key[k_],lbv[k_]; o=np.argsort(key,kind='stable'); key,lbv=key[o],lbv[o]; same=key[1:]==key[:-1]; nc,rt=_cc(_coo((np.ones(same.sum()),(lbv[1:][same],lbv[:-1][same])),(nl+1,)*2),directed=False)
isl=rt[LB[m]]; ok_=A0[m]; are=np.bincount(isl[ok_],1/sc[fi[ok_]]**2/1650.**2,nc); fv=np.bincount(isl[ok_],first[ok_]*1.,nc); main=np.argmax(are); keep=are>.0035; keep|=np.bincount(isl[ok_],(K_[ok_]==7)*1.,nc)>0; drop=ok_&~keep[isl]; print('cloth bits',nc,'main',are[main].round(3),'taken away',int((~keep&(are>0)).sum()),'area',are[~keep].sum().round(4)); al[drop]=0
for i in np.argsort(-are)[1:14]: h_=ok_&(isl==i); print('  bit',are[i].round(4),'kept' if keep[i] else 'gone','seen in the drawing %.2f'%(fv[i]/max(1,h_.sum())),'at',D_[h_].mean(0).round().tolist(),'depth',X[h_][:,2].mean().round(2)) if h_.any() else None
# --- write, with the edges spread outwards so no seam shows
def sheet(val,ch):
    o=np.zeros((ah,aw)+((ch,) if ch>1 else ()),np.float32); o[m]=val; return o
dist,ix=nd.distance_transform_edt(~m,return_indices=True); near=dist<9; sp_=lambda o:np.where((near if o.ndim==2 else near[...,None]),o[ix[0],ix[1]],0)
TX=sp_(sheet(g,1)); TA=sp_(sheet(al,1)); TC=sp_(sheet(cl,3)); TG=sp_(sheet(gl,1))
ink=np.dstack([TX]*3); ir=np.dstack([sp_(sheet(0*g,1))]*3) if False else None
np.savez('work/tex.npz',ink=TX.clip(0,255).astype(np.uint8),al=(TA*255).clip(0,255).astype(np.uint8),col=TC.clip(0,255).astype(np.uint8),glow=(TG*255).clip(0,255).astype(np.uint8)); vn=np.zeros_like(v); [np.add.at(vn,f[:,k],np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]])) for k in range(3)]; vn/=np.linalg.norm(vn,axis=1,keepdims=True)+1e-12
np.savez('work/mesh.npz',v=v[VM],n=vn[VM],uv=UV,f=FF,vm=VM,kd=kd[FI],pt=pt[FI],at=at[VM]); Image.fromarray(np.dstack([TX,TX,TX]).clip(0,255).astype(np.uint8)).resize((aw//3,ah//3),1).save('shot/atlas.png'); tick('done')
