"""Folds, boots, wrappings, belt, spear, cloak and skirt of the pilgrim, in full detail. -> work/pil_hi.npz"""
from pil_rig import *; from pen import vnoise,say; from scipy.spatial import cKDTree; import fast_simplification as fs
D=np.load(W+'pil_a.npz'); B1=np.load(W+'body1.npz'); v,t=D['cv'].astype(float),D['ct'].astype(int); L=lap(len(v),t); rest=B1['rest'].astype(float); _,j=cKDTree(rest).query(v,k=4); wa=B1['wa'][j].mean(1); wl=B1['wl'][j].mean(1)
hd=ss(1.42,1.47,v[:,2])*(wa<.4); s=v.copy(); sm=v.copy()
for i in range(420): sm=sm+(L@sm-sm)*.6
ft=ss(.16,.05,v[:,2]); s=sm*(1-hd)[:,None]+v*hd[:,None]; n=vnorm(s,t)
z=s[:,2]; k=np.zeros(len(v)); f=np.zeros(len(v)); up=np.zeros(len(v))
for sd in 'LR': a=armw(s,sd); q=s[:,0]*(1 if sd=='L' else -1)>0; k[q]=a[0][q]; up[q]=a[2][q]
arm=wa>.5; P32=lambda x:np.ascontiguousarray(x,np.float64); N=lambda fx,fy,fz,sd:vnoise(P32(s*A(fx,fy,fz)),1.,sd); rg=lambda x:1-2*np.abs(x)
n1=rg(N(7,7,20,3))*.6+rg(N(12,12,38,4))*.4; n2=rg(N(20,20,7,5))*.6+rg(N(40,40,13,6))*.4; w1=N(9,9,9,7)
r=np.full(len(v),1); r[(~arm)&(z<.90)]=4; bootz=.375+.012*np.sin(np.arctan2(s[:,1]-.02,np.abs(s[:,0])-.15)*2); r[(~arm)&(z<bootz)]=5; r[arm&(k>.30)]=2; r[hd>.5]=2
th=np.zeros(len(v)); 
tun=.016+.010*n2+.006*n1; th=np.where(r==1,tun,th); sl=.016+.011*n1*ss(1.2,.0,np.abs(k)*2.2)+.007*n2+.012*ss(.02,.24,k); th=np.where((r==1)&arm,sl,th)
tr=.014+.012*n1*np.maximum(ss(.16,.0,np.abs(z-.45)),.35)+.016*ss(.52,.40,z)+.005*n2; th=np.where(r==4,tr,th)
bo=.013+.006*rg(N(9,9,30,9))*ss(.10,.17,z)*ss(.34,.26,z)+.010*ss(.325,.335,z); th=np.where(r==5,bo,th)
# wrappings: bands wound round and round
wr=lambda c:np.abs(((c)%1)-.5)*2
an=np.arctan2(s[:,1]+.03,s[:,0]); band=(k*9.+np.arctan2(s[:,1]+.03,np.abs(s[:,0])-.33)/(2*np.pi)*1.); th=np.where(arm&(r==2),.0055+.0045*(1-wr(band)**5)+.0012*n2,th)
bh=(z-1.45)*34+np.sin(an*2+1)*.6+np.sin(an*3)*.35+w1*.5; th=np.where(hd>.5,.008+.006*(1-wr(bh)**4)+.002*n1,th)
for it in range(3): th=th*.5+(L@th)*.5
out=s+n*th[:,None]; sole=(r==5)&(out[:,2]<.022); out[:,2]=np.where(out[:,2]<.0,np.maximum(out[:,2],0.),out[:,2])
g=np.zeros(len(v)); g[r==1]=np.clip((1.40-z[r==1])/.5,0,1); g[(r==1)&arm]=np.clip((up[(r==1)&arm]+.2)/1.6,0,1); g[r==4]=np.clip((.9-z[r==4])/.55,0,1); g[r==5]=np.clip((.38-z[r==5])/.38,0,1); g[r==2]=np.where(hd[r==2]>.5,np.clip((z[r==2]-1.42)/.14,0,1),np.clip((k[r==2]-.25)/.75,0,1))
keep=~((hd>.5)&(z>1.546-.004*np.exp(-(s[:,0]/.018)**2)*(s[:,1]<-.05))); tk=keep[t].all(1); 
def cut(P,t): u,i=np.unique(t,return_inverse=True); return [p[u] for p in P]+[i.reshape(-1,3)]
pos=pose(out,np.where(hd>.5,0,wa)); cl=cut([pos,out,r,g,wa,wl],t[tk]); say('cloth',len(cl[0]))
# the face under the hood
rh=rest; m=(rh[:,2]>1.50)[B1['t']].all(1); fc=cut([rh,rh,np.zeros(len(rh),int),np.full(len(rh),.1),np.zeros(len(rh)),np.zeros(len(rh))],B1['t'][m]); 
PT=[dict(v=cl[0],rest=cl[1],r=cl[2],g=cl[3],wa=cl[4],wl=cl[5],t=cl[6],k='body'),dict(v=fc[0],rest=fc[1],r=fc[2],g=fc[3],wa=fc[4],wl=fc[5],t=fc[6],k='face')]
for sd in 'LR':
    hv=handp(sd,D['hv'].astype(float)); ht=D['ht'].astype(int); ht=ht if sd=='L' else ht[:,::-1]; y=D['hv'][:,1]; rr=np.where(y>.030+.004*np.sin(D['hv'][:,2]*300),2,0); PT.append(dict(v=hv,rest=hv,r=rr,g=np.where(rr==2,.95,np.clip((.05-y)/.10,.2,1)),wa=np.ones(len(hv)),wl=np.zeros(len(hv)),t=ht,k='hand.'+sd))
def tube(P_,rad,m=20):
    P_=np.asarray(P_,float); rad=np.broadcast_to(rad,(len(P_),)) if np.ndim(rad)<2 else rad; T=np.gradient(P_,axis=0); T/=np.linalg.norm(T,axis=1)[:,None]; X_=np.zeros_like(P_); a=A(1,0,0) if abs(T[0,0])<.9 else A(0,1,0); X_[0]=unit(a-T[0]*(a@T[0]))
    for i in range(1,len(P_)): X_[i]=unit(X_[i-1]-T[i]*(X_[i-1]@T[i]))
    Y_=np.cross(T,X_); a=np.arange(m)*2*np.pi/m; R_=rad if np.ndim(rad)==2 else np.repeat(np.asarray(rad)[:,None],m,1); V=(P_[:,None]+R_[...,None]*(np.cos(a)[None,:,None]*X_[:,None]+np.sin(a)[None,:,None]*Y_[:,None])).reshape(-1,3); i=np.arange(len(P_)-1)[:,None]*m; j=np.arange(m)[None]; q=np.stack([i+j,i+(j+1)%m,i+m+(j+1)%m,i+m+j],-1).reshape(-1,4); tt=np.concatenate([q[:,:3],q[:,[0,2,3]]]); c0=len(V); V=np.concatenate([V,P_[:1],P_[-1:]]); jj=np.arange(m); tt=np.concatenate([tt,np.stack([np.full(m,c0),(jj+1)%m,jj],1),np.stack([np.full(m,c0+1),(len(P_)-1)*m+jj,(len(P_)-1)*m+(jj+1)%m],1)]); return V,tt
def add(vt,r,g,k): V,tt=vt; PT.append(dict(v=V,rest=V,r=np.full(len(V),r),g=np.broadcast_to(g,(len(V),)).copy(),wa=np.zeros(len(V)),wl=np.zeros(len(V)),t=tt,k=k))
# spear
u=np.linspace(0,1,120); C=SPB+SPD*(u*1.80)[:,None]+np.c_[.0035*np.sin(u*9),.003*np.sin(u*7+1),0*u]*ss(0,.1,u)[:,None]*ss(1,.9,u)[:,None]; C-= (.0035*np.sin(9*.59)*A(1,0,0)+.003*np.sin(7*.59+1)*A(0,1,0))*(ss(0,.1,u)*ss(1,.9,u))[:,None]; kn=np.random.default_rng(1).random(9); rd=.0125+.0008*np.sin(u*23)+sum(.0028*np.exp(-((u-x)/.007)**2) for x in kn); x=tube(C,rd,16); add(x,3,np.clip(x[0][:,2]/1.8,0,1),'spear')
bz=np.linspace(0,1,60); ang=np.arange(24)*2*np.pi/24; W_=np.interp(bz,[0,.12,.16,.22,.36,.55,.8,1],[.019,.017,.020,.034,.050,.043,.022,.0006]); T_=np.interp(bz,[0,.12,.2,.4,.8,1],[.019,.017,.014,.0125,.0075,.0006]); ca,sa=np.cos(ang),np.sin(ang); Rr=1/(np.abs(ca)[None]/W_[:,None]+np.abs(sa)[None]/T_[:,None]); Rr[bz<.17]=.018; Cb=SPB+A(0,0,1.755)+A(0,0,.365)*bz[:,None]; x=tube(Cb,Rr,24); add(x,9,np.clip((x[0][:,2]-1.76)/.36,0,1),'spear')
for i in range(7): c=SPB+A(0,0,1.690+i*.0105); a=np.linspace(0,2*np.pi,25); x=tube(c+np.c_[np.cos(a)*.0165,np.sin(a)*.0165,.002*np.sin(a)],.0056,8); add(x,2,.6,'spear')
for i in range(9): c=SPB+A(0,0,.98+i*.021); a=np.linspace(0,2*np.pi,25); x=tube(c+np.c_[np.cos(a)*.0135,np.sin(a)*.0135,.007*np.cos(a)],.0036,6); add(x,2,.2,'spear')
# outline of the clothed hips for belt and skirt
Q=cl[0]; mb=cl[4]<.5; Qb=Q[mb&(Q[:,2]<1.45)&(Q[:,2]>.40)]
def hull(z,n=90,dz=.02,w=14): p=Qb[np.abs(Qb[:,2]-z)<dz][:,:2]; a=np.arange(n)*2*np.pi/n; d=np.c_[np.sin(a),-np.cos(a)]; c=A(0,cy(max(z,.9))); S_=((p-c)@d.T).max(0); return np.min([S_[(np.arange(n)+k)%n]/np.cos(2*np.pi*k/n) for k in range(-w,w+1)],0),c
rb,cb=hull(1.0); a=np.arange(91)*2*np.pi/90; rb2=np.r_[rb,rb[0]]; ring=lambda dr,z:np.c_[cb[0]+np.sin(a)*(rb2+dr),cb[1]-np.cos(a)*(rb2+dr),np.full(91,z)]
def strap(z0,h,dr,th=.006,tilt=0.):   # flat band round the body
    V=[];
    for i in range(90): p=ring(0,z0)[i]; o=A(np.sin(a[i]),-np.cos(a[i]),0); zt=tilt*np.sin(a[i]); V+=[p+o*(dr-th)+A(0,0,-h+zt),p+o*(dr+th)+A(0,0,-h+zt),p+o*(dr+th*1.25)+A(0,0,zt),p+o*(dr+th)+A(0,0,h+zt),p+o*(dr-th)+A(0,0,h+zt)]
    i=np.arange(90)[:,None]*5; i2=(np.arange(90)[:,None]+1)%90*5; j=np.arange(5)[None]; j2=(j+1)%5; q=np.stack([i+j,i+j2,i2+j2,i2+j],-1).reshape(-1,4); return np.array(V),np.concatenate([q[:,:3],q[:,[0,2,3]]])
def fixo(vt): m=trimesh.Trimesh(*vt,process=False); return (vt[0],vt[1] if m.volume>0 else vt[1][:,::-1])
add(fixo(strap(1.005,.022,.022)),6,.3,'hips'); add(fixo(strap(.965,.012,.026,.005,.022)),6,.8,'hips')
def rbox(c,h,Rm,e=.55,n_=26,bul=.0): # rounded box
    a1=np.linspace(-np.pi/2,np.pi/2,n_); a2=np.arange(2*n_)*np.pi/n_; f=lambda x,p:np.sign(x)*np.abs(x)**p; V=np.array([[f(np.cos(x),e)*f(np.cos(y),e),f(np.cos(x),e)*f(np.sin(y),e),f(np.sin(x),e)] for x in a1 for y in a2])*h; i=np.arange(n_-1)[:,None]*2*n_; j=np.arange(2*n_)[None]; q=np.stack([i+j,i+(j+1)%(2*n_),i+2*n_+(j+1)%(2*n_),i+2*n_+j],-1).reshape(-1,4); return V@Rm.T+c,np.concatenate([q[:,:3],q[:,[0,2,3]]])
def at(an,z,dr): i=an/(2*np.pi)*90; r_=np.interp(i%90,np.arange(91),rb2); return A(np.sin(an)*(r_+dr),cb[1]-np.cos(an)*(r_+dr),z),np.stack([A(np.cos(an),np.sin(an),0),A(np.sin(an),-np.cos(an),0),A(0,0,1)],1)
p,F=at(.62,.925,.045); add(fixo(rbox(p,A(.050,.028,.050),F)),6,.45,'hips'); p2,F=at(.62,.950,.052); add(fixo(rbox(p2,A(.053,.026,.030),F,.45)),6,.15,'hips'); p,F=at(-.55,.935,.040); add(fixo(rbox(p,A(.034,.022,.040),F,.6)),6,.6,'hips'); p,F=at(0,1.005,.032); add(fixo(rbox(p,A(.026,.006,.026),F,.4)),9,.5,'hips')
# knife, left hip toward the back
p,F=at(1.75,.90,.040); ax=unit(A(0,.35,-1)); k_=np.linspace(0,1,30); x=tube(p-ax*.04+ax*.26*k_[:,None],np.interp(k_,[0,.05,.85,1],[.016,.019,.013,.003]),14); add(x,6,.9,'hips'); x=tube(p-ax*.15+ax*.105*k_[:,None],.0105+.0022*np.sin(k_*40),12); add(x,3,.3,'hips'); x=tube(p-ax*.052+A(np.linspace(-.03,.03,8),0*np.arange(8.),0*np.arange(8.)).T,.006,8); add(x,9,.4,'hips')
bd=np.random.default_rng(3); hz=HR['L'][:,2]; a0,b0=HC['L']+hz*.040,HC['L']-hz*.044; low=(a0+b0)/2+A(.012,0,-.30); pth=np.concatenate([np.linspace(b0,a0,8)[:-1],[a0+(low-a0)*x+hz*(.018*np.sin(np.pi*x))+A(0,0,-.012*np.sin(np.pi*x)) for x in np.linspace(0,1,16)[:-1]],[low+(b0-low)*x-hz*(.018*np.sin(np.pi*x)) for x in np.linspace(0,1,16)]]); sl_=np.r_[0,np.cumsum(np.linalg.norm(np.diff(pth,axis=0),axis=1))]; nb_=46
for i in range(nb_): c=A(*[np.interp(sl_[-1]*i/nb_,sl_,pth[:,k_]) for k_ in range(3)]); r_=.0082+.0012*bd.random(); add(fixo(rbox(c,A(r_,r_,r_),np.eye(3),1.,10)),3,.9,'beads')
c=low+A(0,0,-.030); add(fixo(rbox(c,A(.013,.006,.024),np.eye(3),.5,14)),9,.7,'beads'); x=tube(c+A(0,0,-.02)+np.outer(np.linspace(0,1,12),A(0,0,-.075)),np.interp(np.linspace(0,1,12),[0,.12,.3,1],[.004,.009,.0075,.012]),12); add(x,14,np.linspace(0,1,len(x[0])),'beads')
say('solids',sum(len(p['v']) for p in PT))
# --- cloth: cloak with hood (u round the body, 0 = straight behind, l from the crown down)
NU,NL=240,220; U=np.linspace(0,1,NU+1); LL=np.linspace(0,1,NL+1); 
K_=np.array([# l     z    front  side  back   yc
 [0.000,1.752,.0,.0,.0,-.030],[.030,1.742,.055,.045,.050,-.030],[.075,1.705,.128,.085,.098,-.032],[.130,1.640,.168,.112,.124,-.034],[.190,1.570,.166,.122,.128,-.034],[.245,1.500,.150,.118,.122,-.030],[.290,1.440,.146,.130,.124,-.020],[.330,1.398,.155,.170,.138,-.008],[.365,1.365,.168,.212,.150,.004],[.410,1.310,.186,.240,.160,.012],[.500,1.180,.208,.268,.180,.015],[.620,1.000,.226,.290,.212,.018],[.760,.780,.240,.300,.262,.020],[.880,.590,.250,.310,.300,.022],[1.0,.400,.262,.318,.330,.024]])
from scipy.interpolate import PchipInterpolator as PI
kf=[PI(K_[:,0],K_[:,i]) for i in range(1,6)]; Ug,Lg=np.meshgrid(U,LL,indexing='ij'); an=(Ug-.5)*2*np.pi   # an 0 = front
c2=np.cos(an); f_,s_,b_=kf[1](Lg),kf[2](Lg),kf[3](Lg); e=2.2; xr=s_; yr=np.where(c2>0,f_,b_); R0=1/np.maximum((np.abs(np.sin(an))/np.maximum(xr,1e-4))**e+(np.abs(c2)/np.maximum(yr,1e-4))**e,1e-9)**(1/e); R0=np.where(Lg<=1e-6,0,R0)
drop=ss(.36,1.0,Lg); gn=np.random.default_rng(5); ph=gn.uniform(0,6.28,8)
fold=.55*np.sin(an*9+1.3*np.sin(an*2+ph[0])+Lg*1.2)+.33*np.sin(an*15+ph[1]+1.5*np.sin(an*3+ph[2])+Lg*2)+.22*np.sin(an*27+ph[3]+Lg*3); fold=np.sign(fold)*np.abs(fold)**.8
hoodf=np.exp(-((Lg-.29)/.055)**2)*(.55*np.sin(Lg*190+1.6*np.sin(an*1.+ph[4])+1.1*np.sin(an*2+ph[5]))+.4*np.sin(Lg*120+2.1*np.cos(an+ph[6])))+ss(.05,.12,Lg)*ss(.25,.18,Lg)*.45*np.sin(an*7+ph[7]+Lg*14+1.2*np.sin(an*2))
sh_=np.exp(-((Lg-.41)/.07)**2)*.35*np.sin(an*11+Lg*22+ph[2])
rel=.024*drop**.8*fold+.0085*hoodf+.010*sh_
def cloak(rel_): r_=R0+rel_; return np.stack([np.sin(an)*r_,kf[4](Lg)-c2*r_,kf[0](Lg)+0*r_],-1)
base=cloak(rel*0); X_=cloak(rel)
# keep it outside the body
bt=np.concatenate([p['v'] for p in PT if p['k'] in('body','face','hand.L') ]); bn=np.concatenate([vnorm(p['v'],p['t']) for p in PT if p['k'] in('body','face','hand.L')]); kt=cKDTree(bt)
def push(X_,gap,it=6):
    S_=X_.shape
    for q in range(it):
        x=X_.reshape(-1,3); d,i=kt.query(x,k=5,workers=-1); h=np.einsum('nk,nk->n',(x[:,None]-bt[i]).mean(1),bn[i].mean(1)); m=(h<gap)&(d[:,0]<.10); nn=bn[i].mean(1); nn/=np.maximum(np.linalg.norm(nn,axis=1),1e-6)[:,None]; dl=np.zeros(len(x)); dl[m]=(gap-h[m]); mv=(nn*dl[:,None]).reshape(S_); mv[0]=mv[-1]=(mv[0]+mv[-1])/2
        X_=X_+mv; 
        if q<it-1:
            for _ in range(8): Y=np.pad(mv*0+X_-X0,((1,1),(1,1),(0,0)),'edge'); Y[0]=Y[-3]; Y[-1]=Y[2]; df=X_-X0; X_=X0+np.maximum(0,1)*(df*.4+(Y[:-2,1:-1]+Y[2:,1:-1]+Y[1:-1,:-2]+Y[1:-1,2:])*.15)
    return X_
arm_=(cl[4]>.5); kk=np.zeros(len(cl[0]))
for sd in 'LR': q=cl[1][:,0]*(1 if sd=='L' else -1)>0; kk[q]=armw(cl[1],sd)[0][q]
bv=cl[0][(~arm_|(kk<.13))&(cl[0][:,2]>.55)&(cl[0][:,2]<1.40)]; ga=48; zb=np.linspace(.55,1.40,64); gr=np.zeros((ga,64)); ia=(np.round((np.arctan2(bv[:,0],-(bv[:,1]-.012))/(2*np.pi)+.5)*ga).astype(int))%ga; iz=np.clip(((bv[:,2]-.55)/.85*63).round().astype(int),0,63); np.maximum.at(gr,(ia,iz),np.hypot(bv[:,0],bv[:,1]-.012))
from scipy.ndimage import maximum_filter,gaussian_filter as gf,map_coordinates as mc
gr=maximum_filter(gr,(3,5),mode=('wrap','nearest'))
for i in range(62,-1,-1): gr[:,i]=np.maximum(gr[:,i],gr[:,i+1]*(.997 if zb[i]>.95 else .985))   # hangs from the elbow
gr=gf(gr,(1.1,2.0),mode=('wrap','nearest')); Rb=mc(gr,[Ug*ga,np.clip((kf[0](Lg)-.55)/.85*63,0,63)],order=1,mode='grid-wrap')+.012; w_=ss(1.385,1.33,kf[0](Lg)); need=np.maximum(Rb-R0,0)*w_; R1=R0+gf(need,(3,4),mode=('wrap','nearest')); R1=np.maximum(R1,R0+need*.98)
def cloak(rel_): r_=R1+rel_; return np.stack([np.sin(an)*r_,kf[4](Lg)-c2*r_,kf[0](Lg)+0*r_],-1)
base=cloak(rel*0); X_=cloak(np.maximum(rel,-.006))
X0=base; base=push(base,.014); X0=X_; X_=push(X_,.010); X_[-1]=X_[0]; base[-1]=base[0]; X_[:,0]=X_[:,0].mean(0); base[:,0]=base[:,0].mean(0); say('cloak',X_.reshape(-1,3).min(0).round(2),X_.reshape(-1,3).max(0).round(2))
# skirt
sz=np.linspace(1.010,.50,130); RR=[];CC=[]
for z_ in sz: r_,c=hull(max(z_,.60)); RR.append(r_); CC.append(c)
RR=np.array(RR); CC=np.array(CC)
for i in range(1,len(sz)): RR[i]=np.maximum(RR[i],RR[i-1])
RR=RR+.012+np.linspace(0,.045,len(sz))[:,None]; Us=np.linspace(0,1,241); as_=Us*2*np.pi; rr=np.stack([np.interp(Us*90,np.arange(91),np.r_[RR[i],RR[i][:1]]) for i in range(len(sz))],1); A2,Ls=np.meshgrid(as_,np.linspace(0,1,len(sz)),indexing='ij'); fs_=(.6*np.sin(A2*11+1.2*np.sin(A2*2)+Ls*1.5)+.35*np.sin(A2*19+Ls*3+1)+.2*np.sin(A2*31)); rels=.017*Ls**.7*fs_; sk=lambda q:np.stack([np.sin(A2)*(rr+q),CC[:,1][None]-np.cos(A2)*(rr+q),np.broadcast_to(sz,A2.shape)],-1); SB,SX=sk(0*rels),sk(rels)
np.savez(W+'pil_hi.npz',parts=np.array([str(p['k']) for p in PT]),**{'%d|%s'%(i,k):p[k] for i,p in enumerate(PT) for k in('v','rest','r','g','wa','wl','t')},CX=X_,CB=base,Crel=rel,SX=SX,SB=SB,Srel=rels); say('saved')
def gridt(nu,nl): i=np.arange((nu+1)*(nl+1)).reshape(nu+1,nl+1); a,b,c,e=i[:-1,:-1].ravel(),i[1:,:-1].ravel(),i[1:,1:].ravel(),i[:-1,1:].ravel(); return np.r_[np.c_[a,c,b],np.c_[a,e,c]]
if __name__=='__main__':
    PL=np.array([[.9,.75,.6],[.55,.6,.75],[.85,.82,.7],[.5,.35,.2],[.45,.42,.38],[.4,.28,.18],[.55,.33,.18],[0,0,0],[0,0,0],[.7,.75,.8],[0,0,0],[0,0,0],[.3,.33,.42],[.6,.45,.35],[.8,.2,.2]]); V,T=join([(p['v'],p['t']) for p in PT]); c=np.concatenate([PL[p['r']] for p in PT]); a=[view(V,T,y,6,2.25,(0,0,1.05),620,900,col=c,ao=True) for y in(25,-60,180)]
    ga=(np.abs((Ug-.5)*360)<62)&(Lg<.2); gt=gridt(NU,NL); cm=((np.abs((Ug.ravel()-.5)*360)<np.interp(Lg.ravel(),[0,.10,.11,.24,.27,.50,.52,1],[0,0,45,45,0,0,80,100]))); gt=gt[~cm[gt].all(1)]; V2,T2=join([(V,T),(X_.reshape(-1,3),gt),(SX.reshape(-1,3),gridt(240,129))]); c2_=np.r_[c,np.tile(PL[12],(X_.size//3,1)),np.tile(PL[13],(SX.size//3,1))]; a+=[view(V2,T2,y,6,2.25,(0,0,1.05),620,900,col=c2_,ao=True) for y in(25,-60,180)]
    sheet(a[:3]+a[3:],R+'/shot/pa.png'); say('look')
