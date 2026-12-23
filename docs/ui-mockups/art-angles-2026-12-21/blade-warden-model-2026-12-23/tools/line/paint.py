"""the drawing on the front, the pen redraws on the sides nobody drew, colours underneath -> work/tex.npz, gd/m/skin.png, skin_c.png"""
from k import *; from views import cams,VW; from scipy.spatial import cKDTree
A=np.load('work/atlas.npz'); aw,ah=A['size']; pos,nr,face,uu=A['pos'],A['nr'],A['face'],A['u']; b=np.load('work/body.npz'); v,f,kd,pt=b['v'],b['f'],b['kd'],b['pt']; nT=len(pos); sh=kd[face]==1
F=np.asarray(Image.open('art/full.png').convert('L')).astype(np.float32); S_=F.shape[0]; r=S_/Q; M=np.load('art/fullmask.npy').astype(np.float32); m2=np.load('art/m.npy'); paper=float(np.median(F[:20,:20])); F=np.clip((F-paper)*255/(255-paper),0,255); uv,z=proj(pos); tick('start')
p,zv=proj(v); kp=np.ones(len(f),bool)
if os.path.exists('work/drop.npy'): kp[np.load('work/drop.npy')&(np.load('work/hold.npy')<0)]=False # skin that is left out later
zb,fi,_=ras(p*1.,zv,f[kp],Q,Q); ze=cv2.erode(zb,np.ones((3,3))); fn=fnorm(v,f); vd=pos-C; vd/=np.linalg.norm(vd,axis=1,keepdims=True); fc=-(nr*vd).sum(1); ff=np.abs((fn[face]*vd).sum(1)); see=z<samp(ze,uv[:,0],uv[:,1])+.010+.03*(1-np.clip(ff,0,1))
if any(len(q)>1 and isinstance(q[1],dict) and q[1].get('rim_') for q in getattr(cfg,'SHELLS',{}).values()):   # the edge of a chain takes ink and colour from just inside the chain, not from what is behind it
    n_=nr@RW; k_=np.clip(1-np.abs((fn[face]@RW)[:,2])/.12,0,1)*sh; l_=np.hypot(n_[:,0],n_[:,1])+1e-6; uv=uv-np.stack([n_[:,0]/l_,-n_[:,1]/l_],1)*(6*np.minimum(k_*3,1))[:,None]
soft=cv2.GaussianBlur(F,(0,0),.45); ink=samp(soft,uv[:,0]*r,uv[:,1]*r); al=samp(cv2.GaussianBlur(M,(0,0),1.1),uv[:,0]*r,uv[:,1]*r); al=np.clip((al-.25)*2,0,1)
wf=np.where(sh,1,see*np.clip((np.maximum(fc,ff*.8)-.06)/.22,0,1)).astype(np.float32); own=np.where(wf>.02,wf,0); front=own>=.35
np.save('work/own.npy',own); stat=lambda x:(x.mean(),x.std()); mf,sf=stat(F[M>.5]); print('drawing: light %.1f spread %.1f'%(mf,sf))
HQ=np.quantile(F[M>.5],np.linspace(0,1,129)) # how many dark, middle and bright dots the drawing has
# --- the redrawn sides
vals=[];wts=[];los=[];wso=[]; W0=own.copy()
fr_t=cKDTree(pos[front][::9]); lum_f=cv2.GaussianBlur(F,(0,0),14)
v_,pos_=v,pos   # the redrawn sides are looked up where the body was when they were drawn
if os.path.exists('work/viewbody.npz') and 'sl' in b.files: v_=np.load('work/viewbody.npz')['v']; q_=b['sl'][f[face][:,0]][:,None]; pos_=np.where(q_!=1,((pos@RW-CC)/q_+CC)@RW.T,pos).astype(np.float32); print('dots moved since the sides were drawn %.3f'%(q_!=1).mean())
for n,cam in cams().items():
    P=next((q for q in (f'work/pen2/{n}.png',f'work/pen/{n}.png') if os.path.exists(q)),None)
    if P is None: print('no pen picture for',n); continue
    i=np.asarray(Image.open(P).convert('L')).astype(np.float32)
    if getattr(cfg,'REG',1) and os.path.exists(f'work/view/{n}.png'): from regis import register; i=register(i,np.asarray(Image.open(f'work/view/{n}.png').convert('L')).astype(np.float32),say=n)
    k=i.shape[0]/cam.H; q,zz=cam(v_); zq,fq,_=ras(q*2,zz,f,cam.H*2,cam.H*2); zq=cv2.erode(zq,np.ones((5,5))); a,d=cam(pos_); d1=pos_-cam.pos(); d1/=np.linalg.norm(d1,axis=1,keepdims=True); c=-(nr*d1).sum(1); cf=np.abs((fn[face]*d1).sum(1)); s=d<samp(zq,a[:,0]*2,a[:,1]*2)+.012+.03*(1-cf); w=np.where(s&~sh,np.clip((np.maximum(c,cf*.7)-.08)/.92,0,1)**3,0)*(1. if n!='top' else .8); g=samp(i,a[:,0]*k,a[:,1]*k); fig=cv2.resize((fq>=0).astype(np.uint8)[::2,::2],i.shape[::-1],interpolation=0)>0
    # same light and contrast as the drawing: match where both can be seen, otherwise overall
    mi,si=stat(i[fig]); tm=getattr(cfg,'SIDELIGHT',.94); qs=np.linspace(0,1,129); xs=np.quantile(i[fig],qs)+np.arange(129)*1e-3; g=np.interp(g,xs,HQ)*tm; vals.append(np.clip(g,0,255)); wts.append(w); fm=cv2.erode(fig.astype(np.uint8),np.ones((3,3))).astype(np.float32); sb=.018*i.shape[0]; lo=cv2.GaussianBlur(np.interp(i,xs,HQ).astype(np.float32)*tm*fm,(0,0),sb)/(cv2.GaussianBlur(fm,(0,0),sb)+.02); los.append(samp(lo,a[:,0]*k,a[:,1]*k)); wso.append(np.where(s&~sh,np.clip((np.maximum(c,cf*.7)-.05)/.95,0,1)**1.6,0)*(1. if n!='top' else .8)); print('  %-6s light %.0f spread %.0f, dots it is best for %.2f'%(n,mi,si,((w>0)&(own<.35)).mean()))
if vals:
    for n,g_,w in zip(cams(),vals,wts): q=front&(own>.7)&(w>.15); q.sum()>3000 and print('  %-6s agrees with the drawing where both see it: %.3f (%d dots)'%(n,np.corrcoef(g_[q],ink[q])[0,1],q.sum()))
    V_=np.stack(vals); W_=np.stack(wts)**3; best=W_.max(0); W_/=W_.sum(0,keepdims=True)+1e-12; LO=np.stack(los); WS=np.stack(wso); WS=np.where(WS.sum(0)>1e-4,WS/(WS.sum(0,keepdims=True)+1e-9),W_); side=np.clip(((V_-LO)*W_).sum(0)+(LO*WS).sum(0),0,255); has=best>1e-6   # lines change over quickly, the overall light slowly
else: side=np.zeros(nT,np.float32); has=np.zeros(nT,bool)
g=np.where(has,ink*np.clip(own/.35,0,1)+side*(1-np.clip(own/.35,0,1)),ink)
# --- never seen from anywhere: strokes of the nearest seen place, darker
lost=~has&(own<.02); print('dots: drawn %.2f, redrawn sides %.2f, hidden %.2f'%(front.mean(),(has&~front).mean(),lost.mean()))
if lost.any() and not getattr(cfg,'INSIDE',0): ok=np.where(~lost)[0][::3]; d,j=cKDTree(pos[ok]).query(pos[lost],workers=12); g[lost]=g[ok[j]]*.55
elif lost.any():   # INSIDE=1 in cfg.py, for a thing whose empty inside shows in a move (the Cradle's box): copies would lie there like shards, so an even dark tone instead, which hatch() turns into fine pen lines. Not for bodies: it lights up shadows that should stay black
    ok=np.where(~lost)[0][::3]; d,j=cKDTree(pos[ok]).query(pos[lost],workers=12); o2=np.where(~lost)[0][::401]; j2=cKDTree(pos[o2]).query(pos[lost],k=64,workers=12)[1]; bl=np.clip((d-.003)/.007,0,1); g[lost]=g[ok[j]]*.55*(1-bl)+np.clip(g[o2[j2]].mean(1)*.5,34,70)*bl; print('hidden places filled with an even tone %.3f'%((bl>.5).sum()/nT))
# --- smooth grey is not ink: where the redrawn sides have no strokes, hatch the same tone with pen lines
def hatch(g):
    y,x=A['y'],A['x']; o=np.zeros((ah,aw),np.float32); w=o.copy(); o[y,x]=g; w[y,x]=1; B=lambda q:cv2.GaussianBlur(q,(0,0),3.2); k=B(w)+1e-6; L=B(o)/k; sd=np.sqrt(np.maximum(B(o*o)/k-L*L,0)); L=L[y,x]; sd=sd[y,x]
    flat=np.clip((getattr(cfg,'HATCH',20.)-sd)/8,0,1)*np.clip((L-20)/15,0,1)*np.clip((.35-own)/.2,0,1); d1=np.array([.34,.88,.33]); d2=np.array([.78,-.36,.51]); u=np.where(np.abs(nr@d1)<.86,pos@d1,pos@d2); q=pos[:,1]; u=u+.0035*np.sin(q*31+pos[:,0]*17)+.002*np.sin(pos[:,0]*83+pos[:,2]*41); lam=np.where(lost&bool(getattr(cfg,'INSIDE',0)),.0062,.0098); tri=np.abs((u/lam)%1.-.5)*2; t=np.clip((L-12)/226,0,1); out=12+226*np.clip((t-tri)/.42+.5,0,1); print('hatched %.3f of the dots'%(flat>.5).mean()); return g*(1-flat)+out*flat
g=hatch(g.astype(np.float32))
if hasattr(cfg,'reink'):
    cfg.ROUGH=np.zeros((nT,3),np.float32); q=~np.isnan(uu[:,0]); cfg.ROUGH[q]=roughcolour(cfg.SHAPE,uu[q]); cfg.SHEET=(A['y'],A['x'],ah,aw); g=cfg.reink(g,pos,nr,uv,own).astype(np.float32)   # a creature's own rule for one undrawn surface (the crab's water)
# --- MATCH in cfg.py: outlines (drawing coordinates) of things of ONE material, such as a skull; their far side gets the same share of dark, middle and bright, and the same colours, as the drawn side
def inside(poly):
    m=np.zeros((Q,Q),np.uint8); cv2.fillPoly(m,[np.array(poly,np.int32)],1); m=cv2.GaussianBlur(m.astype(np.float32),(0,0),5); return samp(m,uv[:,0],uv[:,1])
SAME=[]; mt_=getattr(cfg,'MATCH',[])   # an outline, or dict(src=outline of the drawn side, to=outline for the far side, skip=(hue from, hue to, colour strength)) for a neighbour of another colour
if mt_: raw=np.zeros((nT,3),np.float32); q=~np.isnan(uu[:,0]); raw[q]=roughcolour(cfg.SHAPE,uu[q]); rh=cv2.cvtColor(raw[None],cv2.COLOR_RGB2HSV)[0]
for t in mt_:
    t=t if isinstance(t,dict) else dict(src=t); w_=inside(t.get('to',t['src'])); o_=inside(t['src'])>.5
    if 'skip' in t: a_,b_,c_=t['skip']; w_=w_*(1-1.*((rh[:,0]>a_)&(rh[:,0]<b_))*np.clip((rh[:,1]-c_*.6)/(c_*.4),0,1))
    SAME.append((w_,(w_>.5)|(o_&front),o_))
for w_,q,o_ in SAME:
    n_=q&~front&~sh; o_=o_&front&~sh; qs=np.linspace(0,1,65); k=(w_*(1-np.clip(own/.35,0,1)))[:]; to=np.quantile(g[o_],qs); fr=np.quantile(g[n_],qs)+np.arange(65)*1e-3; print('matched part: light %.0f -> %.0f'%(g[n_].mean(),to.mean())); g=np.where(q,g*(1-k)+np.interp(g,fr,to)*k,g).astype(np.float32)
# --- where the drawn front ends and a redrawn side begins, the light must not jump: near the border the side takes on the front's light (and later its colour)
def seam(val,lo_=.5,hi_=1.9,h=.012,sg=3.):
    """val: dots x channels; only redrawn dots change, by a smooth factor that is full at the border and nothing further in"""
    val=np.asarray(val,np.float32); one=val.ndim==1; val=val[:,None] if one else val; F_=front&~sh; S_=~front&~sh&~lost; o=pos.min(0)-4*sg*h; dim=(np.ceil((pos.max(0)-o)/h)+4*sg).astype(int); ix=((pos-o)/h).astype(np.int64); ix=ix[:,0]*dim[1]*dim[2]+ix[:,1]*dim[2]+ix[:,2]; n=int(np.prod(dim)); B=lambda q,w:nd.gaussian_filter(np.bincount(ix[q],w[q] if w is not None else None,n).reshape(dim).astype(np.float32),sg).ravel()
    nf,ns=B(F_,None),B(S_,None); w=np.clip(2*nf/(nf+ns+1e-3),0,1); out=val.copy(); j=ix[S_]
    for k in range(val.shape[1]): r=(B(F_,val[:,k])/(nf+1e-3)+4)/(B(S_,val[:,k])/(ns+1e-3)+4); out[S_,k]=np.clip(val[S_,k]*np.exp(np.log(np.clip(r[j],lo_,hi_))*w[j]),0,255)
    print('seam: %.2f of the redrawn dots changed, by %.2f on average'%((np.abs(out[S_,0]-val[S_,0])>4).mean(),np.abs(out[S_,0]-val[S_,0]).mean())); return out[:,0] if one else out
if getattr(cfg,'SEAM',0): g=seam(g)
# --- see-through: outside the outline nothing; little ragged ends keep the drawing's own edge
if getattr(cfg,'RIDGE',getattr(cfg,'PULLIN',0)):   # a ridge that runs along the outline is not see-through (it showed as a slit from the side)
    a0=al; al=np.where(~sh&(own<.12),np.maximum(al,np.clip(samp(cv2.GaussianBlur(cv2.dilate(M,np.ones((9,9))),(0,0),1.1),uv[:,0]*r,uv[:,1]*r)*2-.5,0,1)),al); print('see-through ridge dots made solid %.4f, still see-through on the body %.4f'%(((a0<.5)&(al>=.5)).mean(),((al<.5)&~sh).mean()))
if hasattr(cfg,'solid'): al=cfg.solid(al,pos,uv,own).astype(np.float32)   # a creature's own rule for what must not be see-through (a mask built new)
tick('ink')
# --- colour
def calm(col,own):
    """the unseen sides never get stronger or brighter colours than the same hue has in the colour picture"""
    h=cv2.cvtColor((col[None]/255).astype(np.float32),cv2.COLOR_RGB2HSV)[0]; q=(own>=.35)&(h[:,2]>.06); b_=(h[:,0]/20).astype(int)%18; Ls=np.zeros(18); Lv=np.zeros(18); gs,gv=np.quantile(h[q,1],.75),np.quantile(h[q,2],.9)
    for i in range(18):
        m=q&((b_==i)|(b_==(i+1)%18)|(b_==(i-1)%18)); k=min(1,m.sum()/4000); Ls[i]=k*(np.quantile(h[m,1],.55) if k>.05 else 0)+(1-k)*gs*.7; Lv[i]=k*(np.quantile(h[m,2],.74) if k>.05 else 0)+(1-k)*gv*.8
    f_=(h[:,0]/20-.5)%18; i0=f_.astype(int)%18; t=f_-f_.astype(int); ls=Ls[i0]*(1-t)+Ls[(i0+1)%18]*t; lv=Lv[i0]*(1-t)+Lv[(i0+1)%18]*t; w=1-np.clip(own/.35,0,1); n=h.copy(); n[:,1]=np.where(h[:,1]>ls,ls+(h[:,1]-ls)*.2,h[:,1]); n[:,2]=np.where(h[:,2]>lv,lv+(h[:,2]-lv)*.3,h[:,2]); o=cv2.cvtColor(n[None].astype(np.float32),cv2.COLOR_HSV2RGB)[0]*255; print('calmed %.2f of the unseen dots'%((n[:,1]<h[:,1]-.02)&(w>.5)).sum().__truediv__(max(1,(w>.5).sum()))); return col*(1-w[:,None])+o*w[:,None]
cp=getattr(cfg,'COLOUR','art/colour.png')
if os.path.exists(cp):
    c=np.asarray(Image.open(cp).convert('RGBA')).astype(np.float32); ca=(c[...,3]>150)&(c[...,:3].max(2)>getattr(cfg,'COLDARK',14)); ca=nd.binary_erosion(ca,iterations=2); ix=nd.distance_transform_edt(~ca,return_distances=False,return_indices=True); c=c[ix[0],ix[1],:3]; c=cv2.GaussianBlur(c,(0,0),1.6); cf_=samp(c,uv[:,0],uv[:,1]); nan=np.isnan(uu[:,0]); cs=np.zeros((nT,3),np.float32); cs[~nan]=roughcolour(cfg.SHAPE,uu[~nan])*255 if (~nan).any() else 0
    q=front&~nan; T_=cs[q][::7]; R_=cf_[q][::7]; lt=np.log(T_+6); lr=np.log(R_+6); mt,mr=lt.mean(0),lr.mean(0); st,sr=lt.std(0)+.05,lr.std(0)+.05; cs=np.exp((np.log(cs+6)-mt)/st*np.minimum(sr,st*1.3)+mr)-6; cs[nan]=cf_[nan]; w=np.clip(own/.35,0,1)[:,None]; col=np.clip(cf_*w+cs*(1-w),0,255); col=calm(col,own) if getattr(cfg,'CALM',1) else col; hook=getattr(cfg,'recolour',None); col=hook(col,pos,uv,own,c) if hook else col
    for w_,q,o_ in SAME:
        o_=o_&front&~sh; n_=q&~front&~sh; L_=col.mean(1); qs=np.linspace(0,1,33); eb=np.quantile(L_[o_],qs); bi=np.clip(np.searchsorted(eb,L_[o_])-1,0,31); tab=np.stack([np.median(col[o_][bi==i],0) if (bi==i).any() else col[o_].mean(0) for i in range(32)]); rk=np.interp(L_,np.quantile(L_[n_],qs)+np.arange(33)*1e-3,qs)*32-.5; new=np.stack([np.interp(rk,np.arange(32),tab[:,k]) for k in range(3)],1); k=(w_*(1-np.clip(own/.35,0,1))*q)[:,None]; col=col*(1-k)+new*k
else: col=np.dstack([g]*3)[0]
if os.path.exists(cp) and getattr(cfg,'SEAM',0): col=seam(col,.45,2.2)
gl=np.zeros(nT,np.float32)
if hasattr(cfg,'glow'): gl=cfg.glow(pos,uv,own,col,g,sh,pt[face]).astype(np.float32)
y,x=A['y'],A['x']; has_=np.zeros((ah,aw),bool); has_[y,x]=True; d_,ix=nd.distance_transform_edt(~has_,return_indices=True); near=d_<7
def sheet(val,ch=1): o=np.zeros((ah,aw)+((ch,) if ch>1 else ()),np.uint8); o[y,x]=np.clip(val,0,255); o=o[ix[0],ix[1]]; o[~near]=0; return o
# little unattached see-through scraps
TI=sheet(g); TA=sheet(al*255); os.makedirs('gd/m',exist_ok=True); Image.fromarray(np.dstack([TI,TI,TI,TA])).save('gd/m/skin.png',compress_level=1); TC=np.dstack([sheet(col,3),sheet(gl*255)]); hw,hh=[int(-(-q//16)*8) for q in (aw,ah)]; Image.fromarray(np.dstack([np.asarray(Image.fromarray(TC[...,k_]).resize((hw,hh),Image.BOX)) for k_ in range(4)])).save('gd/m/skin_c.png',compress_level=1); np.save('work/vtone.npy',np.bincount(f.ravel(),np.repeat(np.bincount(face,g*(al>.5),len(f))/np.maximum(np.bincount(face,minlength=len(f)),1),3),len(v))/np.maximum(np.bincount(f.ravel(),minlength=len(v)),1)/130); tick('painted')
