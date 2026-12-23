"""Real human anatomy (Blender Studio base mesh, CC0) bent into the Regent's stretched pose, then starved. -> work/flesh.npz"""
import numpy as np, json, os, time
from scipy.spatial import cKDTree
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); W=R+'/work/'; V=lambda *a:np.array(a,float); T0=time.time(); J=json.load(open(W+'joints.json'))
unit=lambda a:a/np.linalg.norm(a); st=lambda x,a,b:(lambda u:u*u*(3-2*u))(np.clip((x-a)/(b-a),0,1))
def frame(d,p): x=unit(d); y=unit(p-x*(p@x)); return np.stack([x,y,np.cross(x,y)],1)
def rot(ax,deg): ax=unit(V(*ax)); a=np.radians(deg); K=np.array([[0,-ax[2],ax[1]],[ax[2],0,-ax[0]],[-ax[1],ax[0],0]]); return np.eye(3)+np.sin(a)*K+(1-np.cos(a))*K@K
d=np.load(W+'hb_body_male_realistic.npz'); v=d['v'].astype(float); v[:,0]+=2.2645; t=d['t']; f=v[t]; n=np.cross(f[:,1]-f[:,0],f[:,2]-f[:,0]); vn=np.zeros_like(v)
for k in range(3): np.add.at(vn,t[:,k],n)
vn/=np.linalg.norm(vn,axis=1)[:,None]; right=v[:,0]<0; p=v.copy(); p[:,0]=abs(p[:,0]); N=vn.copy(); N[right,0]*=-1; x,y,z=p.T
def seg(a0,b0,p0,a1,b1,p1,s,s2=None): L=np.linalg.norm(b1-a1)/np.linalg.norm(b0-a0); M=frame(b1-a1,p1)@np.diag([L,s,s2 or s])@frame(b0-a0,p0).T; return lambda q:a1+(q-a0)@M.T
S1,E1,W1=[V(*q) for q in J['arm'][1:]]; H1,K1,A1=[V(*q) for q in J['leg']]
S0,E0,W0=V(.178,.004,1.365),V(.290,.012,1.105),V(.374,-.060,.888); H0,K0,A0=V(.095,-.010,.86),V(.137,.008,.465),V(.172,.057,.10)
bend=lambda a,b,c:-(unit(a-b)+unit(c-b))  # points out of the joint
arm=seg(S0,E0,-bend(S0,E0,W0),S1,E1,-bend(S1,E1,W1),1.30); fore=seg(E0,W0,-bend(S0,E0,W0),E1,W1,-bend(S1,E1,W1),1.26); thigh=seg(H0,K0,V(0,-1,0),H1,K1,V(.12,-1,0),1.25); shin=seg(K0,A0,V(0,-1,0),K1,A1,V(.12,-1,0),1.25)
# torso by height
z0=[.70,.775,.86,1.02,1.14,1.27,1.365,1.42,1.50]; z1=[.97,1.04,1.126,1.30,1.47,1.66,1.812,1.885,1.96]; f0=[-.128,-.128,-.128,-.135,-.140,-.122,-.073,-.078,-.08]; b0=[.087,.087,.097,.065,.075,.092,.080,.05,.03]; f1=[-.120,-.120,-.125,-.140,-.192,-.214,-.120,-.050,-.06]; b1=[.11,.11,.115,.105,.120,.146,.155,.152,.10]; sx=[1.03,1.03,1.05,.98,1.16,1.18,1.44,1.35,1.3]
from scipy.interpolate import PchipInterpolator as PI
g=lambda a:PI(z0,a)(np.clip(z,z0[0],z0[-1])); F0,B0,F1,B1=g(f0),g(b0),g(f1),g(b1); torso=np.stack([x*g(sx),F1+(y-F0)*(B1-F1)/(B0-F0),g(z1)+(z-np.clip(z,z0[0],z0[-1]))],1)
# head through the skull's own transform
DZ=.0790; hj=V(*J['head']); o0=V(*json.load(open(W+'skel.json'))['skull']['org']); hs=1.98; pit=rot((1,0,0),-6); Hd=lambda q:hj+((q-o0)*hs)@pit.T; tm=V(0,-.056,1.628); jr=rot((1,0,0),40); jawT=lambda q:tm+V(0,-.004,-.010)+((q-tm)*V(1.,1.06,1.18))@jr.T; sk=p+V(0,.000,DZ); head=Hd(sk); jaw=Hd(jawT(sk))
C1=V(0,.060,1.90); H1c=Hd(V(0,-.02,1.605)); N0=V(0,.0,1.415); N1=V(0,-.02,1.525); neck=seg(N0,N1,V(0,-1,0),C1,H1c,V(0,-1,.4),1.20)(p)
# weights
xs=np.interp(z,[0,.85,1.0,1.1,1.2,1.27,1.42,2],[.27,.27,.22,.192,.180,.176,.150,.150]); 
from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
for cutz in np.arange(1.262,1.0,-.006):  # highest level where the arm hangs free of the body
    lowz=(z<cutz)&(z>.60); te=t[lowz[t].all(1)]; _,lab=connected_components(coo_matrix((np.ones(len(te)*2,np.int8),(np.r_[te[:,0],te[:,1]],np.r_[te[:,1],te[:,2]])),shape=(len(p),)*2),directed=False); armc=np.isin(lab,np.unique(lab[lowz&(x>.36)&(z>.75)]))&lowz
    if not (armc&(x<.10)).any(): break
print('arm free below',round(cutz,3)); lowz=z<cutz
wa=np.where(lowz,armc.astype(float),st(x-xs,-.022,.050)); ua=unit(E0-S0); ub=unit(W0-E0); m=unit(ua+ub); wf=st((p-E0)@m,-.045,.050); wh=st((p-W0)@ub,-.012,.012)
wl=st(-(z-.875),0,.085)*np.where(x>.16,1,1)*(1-wa); wk=st(-(z-K0[2]),-.040,.040); wft=st(-(z-A0[2]-.012),-.01,.012)
pl=1.452+(y+.13)*.30; whd=st(z-pl,-.016,.022)*(1-wa); wn=st(z-(1.405+np.clip(-y,-.05,.1)*.1),-.030,.045)*(1-wa)
seam=1.5025
from scipy.sparse import csr_matrix; from scipy.sparse.csgraph import dijkstra
reg=np.where((x<.046)&(z>1.462)&(z<1.548)&(y<-.085))[0]; mp=np.full(len(p),-1); mp[reg]=np.arange(len(reg)); ed=np.r_[t[:,[0,1]],t[:,[1,2]],t[:,[2,0]]]; ed=mp[ed]; ed=ed[(ed>=0).all(1)]; ln=np.linalg.norm(v[reg[ed[:,0]]]-v[reg[ed[:,1]]],axis=1); G=csr_matrix((ln,(ed[:,0],ed[:,1])),shape=(len(reg),)*2)
front=(x[reg]<.022)&(y[reg]<-.143)&(N[reg][:,1]<-.55); dU=dijkstra(G,directed=False,indices=np.where(front&(z[reg]>seam+.0042)&(z[reg]<seam+.012))[0],min_only=True); dL=dijkstra(G,directed=False,indices=np.where(front&(z[reg]<seam-.0042)&(z[reg]>seam-.012))[0],min_only=True); q=z-seam; q[reg]=np.where((abs(z[reg]-seam)<.004)|(y[reg]>-.146+3*np.maximum(0,x[reg]-.012)),np.clip((dL-dU)*.5,-.03,.03),q[reg])
line=1.5022+np.clip(y+.140,0,.1)*.52; h=.0007+.017*st(x,.024,.046); qq=np.where(x<.024,q,(z-line)*st(x,.024,.034)+q*(1-st(x,.024,.034))); E_=np.sqrt(np.clip(1-(x/.0275)**2,0,1)); E_=1-(1-E_)*np.exp(-(np.clip(abs(q)-.001,0,1)/.017)**2)*st(-y,.10,.125); wj=(.5+(st(-qq,-h,h)-.5)*E_)*whd; wj*=1-st(y,-.058,-.030)
hd_=head*(1-(wj/np.maximum(whd,1e-6)))[:,None]+jaw*(wj/np.maximum(whd,1e-6))[:,None]
A_=arm(p)*(1-wf)[:,None]+fore(p)*wf[:,None]; A_=A_*(1-wh)[:,None]+W1*wh[:,None]; L_=thigh(p)*(1-wk)[:,None]+shin(p)*wk[:,None]; L_=L_*(1-wft)[:,None]+A1*wft[:,None]
o=torso*(1-wn)[:,None]+neck*wn[:,None]; o=o*(1-whd)[:,None]+hd_*whd[:,None]; o=o*(1-wa)[:,None]+A_*wa[:,None]; lm=st(x,0,.03); o=o*(1-wl*(.5+.5*lm))[:,None]+L_*(wl*(.5+.5*lm))[:,None]
# lips shrink back from the teeth, eyes sink
up=Hd(sk+V(0,0,.01))-Hd(sk); up/=np.linalg.norm(up,axis=1)[:,None]; lip=np.exp(-(q/.0065)**2)*np.exp(-(x/.026)**4)*st(-y,.125,.140); o+=up*(lip*np.where(wj>.5,-.020,.018))[:,None]; o[:,1]+=lip*.016; o[:,0]*=1+lip*.10
ey=np.exp(-((x-.033)**2+(z-1.574)**2)/.019**2)*st(-y,.09,.11); o[:,1]+=.024*ey; o[:,2]-=.004*ey
ck=np.exp(-((y+.098)**2/.026**2+(z-1.522)**2/.020**2))*st(x,.030,.045); o[:,0]-=.020*ck  # sunken cheeks
tp=np.exp(-((y+.085)**2+(z-1.600)**2)/.022**2)*st(x,.035,.055); o[:,0]-=.012*tp
np.savez(W+'flesh_raw.npz',v=o)
# starve: pull towards the skin that clings to the bone
th=np.load(W+'meat.npz')['v'][::4].astype(float); tr=cKDTree(th); pp=o.copy(); dd,i=tr.query(pp,workers=-1); D=th[i]-pp
k=.48+0*wa; k=np.maximum(k,.62*np.exp(-((z-1.04)/.06)**2)*(1-wa)*(1-wl)); k=k*(1-whd)+.42*whd; k=np.where(wh+wft>.5,0,k); D*=k[:,None]
ct=cKDTree(p); sub=np.arange(0,len(p),1); nb_=ct.query(p,k=20,workers=-1)[1]; same=(right[nb_]==right[:,None])|(x[:,None]<.01); jj=(abs(wj[nb_]-wj[:,None])<.5); ok=(same&jj)[...,None]
for _ in range(3): D=(D[nb_]*ok).sum(1)/ok.sum(1)
o+=D; o[right,0]*=-1; ec=Hd(V(.033,-.122,1.574)+V(0,.0,DZ)); np.savez(W+'flesh.npz',v=o.astype(np.float32),t=t,head=whd,arm=wa,leg=wl,jaw=wj,src=p.astype(np.float32),eye=ec+V(0,.012,0)); print('flesh %.0fs'%(time.time()-T0),o.min(0).round(2),o.max(0).round(2),'eye',ec.round(3))
