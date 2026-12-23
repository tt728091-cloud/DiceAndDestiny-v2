"""mask.py : the bone mask as one closed, mirrored shell, with a dark head inside. Run after `settle`, before `atlas`.
The shape maker had left a slit from the eye to the chin and no far cheek. The outline, the ridge and the slope of the eyes are traced from the drawing; one level, mirrored form fits all of them."""
import sys; sys.path.insert(0,'/Users/daddymere/games/drawing-to-3d-tools/line'); from k import *; import shutil; from scipy.optimize import least_squares
RXMIN=float(os.environ.get("RX",".765")); PWMAX=float(os.environ.get("PW","1.5")); SRC='work/body-before-mask.npz'
if not os.path.exists(SRC): shutil.copy('work/body.npz',SRC)
B=dict(np.load(SRC,allow_pickle=True)); v,f=B['v'].astype(float),B['f']; PN=list(B['names'])
# traced in the drawing (2048 px): near edge, far edge, ridge, all from the tip down to the chin
NE=np.array([(1034,249),(1020,267),(1010,281),(1000,295),(989,311),(979,328),(974,345),(973,362),(976,380),(984,396),(1000,417),(1015,437),(1032,462)],float)
FE=np.array([(1034,249),(1041.5,256),(1048.5,264),(1054.7,272),(1060.7,280),(1066.4,288),(1071.3,296),(1075.4,304),(1079,312),(1081.3,320),(1082.8,328),(1083.8,336),(1084.3,344),(1084.3,352),(1083.9,360),(1083,368),(1081.2,376),(1078.3,384),(1074.2,392),(1069.5,400),(1064.2,408),(1059.3,416),(1054.3,424),(1048.9,432),(1044,440),(1039.4,448),(1035.6,456),(1032,462)],float)
RI=np.array([(1034,249),(1045,270),(1053,292),(1058,318),(1059,345),(1057,372),(1053,396),(1045,424),(1032,462)],float)
def curve(P): from scipy.interpolate import PchipInterpolator as PI; return PI(P[:,1],P[:,0],extrapolate=True)
xN,xF,xR=curve(NE),curve(FE),curve(RI)
# how deep in the picture the old mask sat, at the ridge below the brow
p,z=proj(v); zb,fi,_=ras(p,z,f,Q,Q); q_=zb[330:350,1050:1066]; dep=float(np.quantile(q_[q_<1e8],.2)); S=dep/FX; print('ridge depth',round(dep,3),'one px =',round(S,5))
def frame(ax,rx,ry): r=np.array([rx,ry,-np.sqrt(max(1e-3,1-rx*rx-ry*ry))]); a=np.array([ax,1,0]); a[2]=-(a@r)/r[2]; a/=np.linalg.norm(a); return r,a,np.cross(r,a)   # sideways, up, out of the face; in the drawing's own camera frame
t=np.linspace(0,1,41); D0=dep/S; EYE=np.array([(1012,361),(1040,389),(1027,358),(1024,382)],float),np.array([(1082,367),(1064,389),(1075,369),(1073,389)],float)   # corners and lids of the near eye, and of the far one
def place(a,n,H): dz=D0+(a[2]*.55*H+n[2]*38); return np.array([(1032-CX)/FX*dz,(CY-462)/FX*dz,-dz])   # chin, in px units
def im(x,z,r,a,n,H,O,tt=None): X=O+np.outer(t*H if tt is None else tt,a)+np.outer(x,r)+np.outer(z,n); return CX-FX*X[:,0]/X[:,2],CY+FX*X[:,1]/X[:,2]
def split(q): w=np.r_[0,q[:39],0]; e=np.r_[0,q[39:78],0]; d=np.r_[0,q[78:117],0]; return w,e,d
def err(q,say=False):
    w,e,d=split(q); r,a,n=frame(q[117],q[119],q[120]); H=q[118]*200; O=place(a,n,H); g=(r,a,n,H,O); x1,y1=im(-w,e,*g); x2,y2=im(w,e,*g); x3,y3=im(0*w,d,*g); sm=lambda u,k:np.diff(u,2)*k; c=lambda y:np.clip(y,249,462)
    ex,et=q[122:126]*30,q[126:130]*90; we,ee,de=[np.interp(et/H,t,k) for k in (w,e,d)]; ez=ee+(de-ee)*(1-np.clip(ex/we,0,1)**q[121]); m1=np.stack(im(-ex,ez,*g,tt=et),1)-EYE[0]; m2=np.stack(im(ex,ez,*g,tt=et),1)-EYE[1]
    if say: print('eyes off by',np.abs(m1).max().round(1),np.abs(m2).max().round(1),'curve %.2f'%q[121]); print((m2).round(1).tolist())
    return np.r_[x1-xN(c(y1)),x2-xF(c(y2)),(x3-xR(c(y3)))*.7,x3[-1]-1034,y3[-1]-249,sm(w,1.),sm(e,1.6),sm(d,1.6),m1.ravel()*1.2,m2.ravel()*1.2,(q[121]-PWMAX)*.1,(q[119]-.765)*4,(q[120]+.153)*4]
s=np.sin(np.pi*t[1:-1]); L0=np.r_[-300*np.ones(117),-.6,.7,RXMIN,-.6,1.0,.1*np.ones(8)]; U0=np.r_[300*np.ones(117),.6,1.6,.97,.4,PWMAX,3*np.ones(8)]; q=least_squares(err,np.r_[70*s,-6*s,42*s,.014,1.07,.765,-.153,1.1,1.3,.4,1.,.95,1.05,.75,1.1,.85],bounds=(L0,U0)).x; w,e,d=split(q); r,a,n=frame(q[117],q[119],q[120]); H=q[118]*200; PW=q[121]; O=place(a,n,H)*S; E_=err(q,1)[:125]; print('off the traced lines: at most %.1f px, on average %.2f'%(np.abs(E_).max(),np.abs(E_).mean()),'height',round(H)); print('half width',w[::5].round(),'edge',e[::5].round(),'ridge',d[::5].round()); print('looks',n.round(2),'up',a.round(2),'sideways',r.round(2)); TT=t*H
def world(x,tt,z): X=O+(np.outer(tt,a)+np.outer(x,r)+np.outer(z,n))*S; return (X+CC)@RW.T
# --- shell: rows from chin to tip, columns from the near edge over the ridge to the far edge
NS=6; ss=np.linspace(-1,1,2*NS+1); prof=1-np.abs(ss)**PW; rows=np.r_[0,.03,np.linspace(.08,.92,13),.97,1]; Wd,Ed,Dd=[np.interp(rows,t,q) for q in (w,e,d)]; TH=5.5
V=[];F=[];K_=[]; m_=len(ss)
def grid(fx,flip,kind):
    base=sum(len(q) for q in V); V.append(np.concatenate([world(*fx(i)) for i in range(len(rows))])); G=[]
    for i in range(len(rows)-1):
        for j in range(m_-1): A,B_,C_,D_=[base+i*m_+j,base+i*m_+j+1,base+(i+1)*m_+j+1,base+(i+1)*m_+j]; G+=[(A,B_,C_),(A,C_,D_)]
    G=np.array(G); F.append(G[:,::-1] if flip else G); K_.append(np.full(len(G),kind)); return base
cap=lambda i:np.clip(min(rows[i],1-rows[i])/.10,0,1)   # everything closes to a point at tip and chin
o=grid(lambda i:(ss*Wd[i],np.full(m_,rows[i]*H),Ed[i]+(Dd[i]-Ed[i])*prof),False,0)
i_=grid(lambda i:(ss*(Wd[i]-3*cap(i)),np.full(m_,rows[i]*H),Ed[i]+(Dd[i]-Ed[i])*prof-TH*cap(i)),True,1)
rim=[]
for j,fl in ((0,False),(m_-1,True)):
    for i in range(len(rows)-1): q=[(o+i*m_+j,o+(i+1)*m_+j,i_+(i+1)*m_+j),(o+i*m_+j,i_+(i+1)*m_+j,i_+i*m_+j)]; rim+=[x[::-1] if fl else x for x in q]
F.append(np.array(rim)); K_.append(np.full(len(rim),2))
# --- the head in the dark behind it: a round shape that fills the mask and reaches back into the hood
def back(i):
    u=rows[i]; h=.08+.86*u; k=lambda x:np.clip(x,0,1)**2*(3-2*np.clip(x,0,1)); g=k(u/.62)*np.sqrt(np.clip((1-u)/.22,0,1)); x=ss*np.interp(h,t,w)*.84; dz=2+70*g*np.sqrt(np.clip(1-ss**2,0,1)); w_=np.interp(h,t,w); x=np.maximum(x,np.minimum(-w_*.93+(-r[2]/n[2])*dz*1.04,w_*.8)); return x,np.full(m_,h*H),np.interp(h,t,e)-dz   # never past the near edge as the drawing sees it: hood and antler are drawn there
def fore(i): h=.08+.86*rows[i]; x=ss*np.interp(h,t,w)*.84; x[0]=back(i)[0][0]; x[-1]=back(i)[0][-1]; tt=np.full(m_,h*H); ei_,di_=np.interp(h,t,e),np.interp(h,t,d); return x,tt,ei_-2+(di_-ei_)*prof*.55
grid(back,True,3); grid(fore,False,3)
V=np.concatenate(V); F=np.concatenate(F); K_=np.concatenate(K_); a2=np.linalg.norm(np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]),axis=1); F,K_=F[a2>1e-9],K_[a2>1e-9]
# --- the old mask goes: whatever lies in front of the new one's back, inside its outline
c=(v@RW-CC-O)/S; X_,T_,Z_=c@r,c@a,c@n; u=np.clip(T_/H,0,1); wi,ei=np.interp(u,t,w),np.interp(u,t,e); di=np.interp(u,t,d)
inn=(T_>-14)&(T_<H+8)&(np.abs(X_)<wi+5)&(Z_>ei-26)&(Z_<di+45); gone=inn[f].sum(1)>=2
low=(T_>-45)&(T_<112)&(np.abs(X_)<112)&(Z_>-64)&(Z_<90); gone|=low[f].sum(1)>=2      # what hung below the antlers behind the old mask
top=(T_>150)&(T_<H+30)&(np.abs(X_)<wi+22)&(Z_>-24)&(Z_<90); gone|=top[f].any(1)        # splinters of the old rim round the tip
k_=np.zeros(len(v),bool); k_[f[~gone].ravel()]=True; k_&=low; v=v+(((np.maximum(T_,114)-T_)*k_)[:,None]*a*S)@RW.T; print('teeth cut straight',int(k_.sum()))
lf,af=pieces(v,f[~gone]); la=np.zeros(len(f)); la[~gone]=af[lf[f[~gone][:,0]]]; hd=(np.abs(X_)<130)&(T_>-70)&(T_<H+60)&(Z_>-150)&(Z_<90); isb=np.array([PN[k]=='body' for k in B['pt']]); gone|=(la<.004)&hd[f].all(1)&isb   # crumbs left floating
print('old mask faces taken out',int(gone.sum()))
f=f[~gone]; kd,pt=B['kd'][~gone],B['pt'][~gone]; N0=len(v); v2=np.r_[v,V]; PN+=['mask']
sl=np.r_[B['sl'],np.ones(len(V))] if 'sl' in B else None; un=np.full((len(V),3),np.nan); f2=np.r_[f,F+N0]; kd2=np.r_[kd,np.zeros(len(F),int)]; pt2=np.r_[pt,np.full(len(F),len(PN)-1)]; part=np.r_[np.full(len(f),-1),K_]
j,ii=np.unique(f2,return_inverse=True); out=dict(v=v2[j],f=ii.reshape(-1,3),u=np.r_[B['u'],un][j],kd=kd2,pt=pt2,names=np.array(PN),part=part)
if sl is not None: out['sl']=sl[j]
np.savez('work/body.npz',**out); np.savez('work/maskframe.npz',O=O,S=S,r=r,a=a,n=n,H=H,t=t,w=w,e=e,d=d,PW=PW); print('triangles',len(f2),'of which mask and head',len(F))
