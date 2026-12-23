"""Pose and stretch the real skeleton into the Regent. Writes work/posed.npz (piece meshes) and work/joints.json."""
import numpy as np, json, os, trimesh
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
W=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/work/'
info=json.load(open(W+'skel.json')); V=lambda *a:np.array(a,float)
org=lambda k:np.array(info[k]['org'])
def mesh(k): d=np.load(W+'sk_'+k+'.npz'); return d['v'].astype(float),d['t']
def unit(a): return a/np.linalg.norm(a)
def frame(d,p):
    x=unit(d); y=unit(p-x*(p@x)); return np.stack([x,y,np.cross(x,y)],1)
def rot(ax,deg):
    ax=unit(np.array(ax,float)); a=np.radians(deg); K=np.array([[0,-ax[2],ax[1]],[ax[2],0,-ax[0]],[-ax[1],ax[0],0]]); return np.eye(3)+np.sin(a)*K+(1-np.cos(a))*K@K
OUT={}; J={}
def put(k,v,t,flip=False): OUT[k]=(v,t[:,::-1] if flip else t)
def seg(k,a0,b0,p0,a1,b1,p1,s=1.):
    """map old segment a0-b0 (pole p0) onto a1-b1 (pole p1); s = thickness scale"""
    v,t=mesh(k); L=np.linalg.norm(b1-a1)/np.linalg.norm(b0-a0)
    M=frame(b1-a1,p1)@np.diag([L,s,s])@frame(b0-a0,p0).T
    return a1+(v-a0)@M.T,t
fwd=V(0,-1,0)
# ---------- spine: old joint chain -> new hunched curve
sp=['spine_lumbar_l5','spine_lumbar_l4.5','spine_lumbar_l4','spine_lumbar_l3.5','spine_lumbar_l3','spine_lumbar_l2.5','spine_lumbar_l2','spine_lumbar_l1.5','spine_lumbar_l1','spine_thoracic_t12','spine_thoracic_t11','spine_thoracic_10','spine_thoracic_9','spine_thoracic_8','spine_thoracic_7','spine_thoracic_6','spine_thoracic_5','spine_thoracic_4','spine_thoracic_t3','spine_thoracic_2','spine_thoracic_t1','spine_cervical_c7','spine_cervical_c6','spine_cervical_c5','spine_cervical_c4','spine_cervical_c3','spine_cervical_c2','spine_cervical_c1']
old=np.array([org(k) for k in sp]+[org('skull')]); 
ol=np.r_[0,np.cumsum(np.linalg.norm(np.diff(old,axis=0),axis=1))]; ol/=ol[-1]
from scipy.interpolate import PchipInterpolator, CubicSpline
ctl=np.array([[0,1.27],[-.015,1.40],[.02,1.56],[.075,1.74],[.075,1.90],[-.03,2.02],[-.15,2.09],[-.25,2.145]])  # (y,z)
u=np.r_[0,np.cumsum(np.linalg.norm(np.diff(ctl,axis=0),axis=1))]; u/=u[-1]; cs=CubicSpline(u,ctl)
# neck is stretched: remap parameter so cervicals take a longer share
rem=PchipInterpolator([0,ol[21],1],[0,.70,1]); q=rem(ol); new=np.c_[np.zeros(len(q)),cs(q)]
tan=cs(q,1)
for i,k in enumerate(sp):
    a0=old[i]; d0=unit(old[min(i+1,len(old)-1)]-old[max(i-1,0)]); a1=new[i]; d1=unit(V(0,*tan[i]))
    ls=np.linalg.norm(new[i+1]-new[i])/max(np.linalg.norm(old[i+1]-old[i]),1e-6); s=1.3
    M=frame(d1,fwd)@np.diag([np.clip(ls,1.1,1.75),s,s])@frame(d0,fwd).T
    v,t=mesh(k); put(k,a1+(v-a0)@M.T,t)
J['spine']=new[[0,6,12,17,21,25]].tolist(); J['neck']=new[21].tolist(); J['head']=new[-1].tolist()
# pelvis
hs=1.28; hp=V(0,0,1.27)
for k in ('hip','sacral','coccygeal'):
    v,t=mesh(k); put(k,hp+(v-old[0])*V(1.18,1.2,1.25),t)
# ribcage rides thoracic 7
i7=sp.index('spine_thoracic_7'); d0=unit(old[i7+2]-old[i7-2]); d1=unit(new[i7+2]-new[i7-2])
rs=V(1.62,1.32,1.34)  # taller, flatter, narrower than it should be
Mr=frame(d1,fwd)@np.diag(rs)@frame(d0,fwd).T; Tr=lambda v:new[i7]+(v-old[i7])@Mr.T
v,t=mesh('ripcage'); put('ripcage',Tr(v),t)
for k in ('clavicle.L','shoulder_scapula.L'):
    v,t=mesh(k); v=Tr(v); v[:,2]+=.0; put(k,v,t)
# ---------- left arm (mirrored later)
S=Tr(org('arm_humerus.L')[None])[0]+V(.012,-.01,.0); E=V(.455,.045,1.44); Wr=V(.335,-.375,1.315)
s0,e0,w0=org('arm_humerus.L'),org('arm_radius.L'),org('hand_center.L')
OUT['arm_humerus.L']=seg('arm_humerus.L',s0,e0,fwd,S,E,V(-.2,-1,0),1.3)
for k in ('arm_radius.L','arm_ulna.L'): OUT[k]=seg(k,e0,w0,fwd,E,Wr,V(-.3,0,1),1.25)
# hand frame
m0=org('proximal.middle.L'); hd0=m0-w0; th0=org('proximal.thumb.L')-w0
hs=1.75
hd=unit(V(-.42,-.86,-.30)); thp=unit(V(-.55,.2,.95))   # palm direction, thumb side up/inwards
F0=frame(hd0,th0); F1=frame(hd,thp); H=lambda p:Wr+((p-w0)@F0*V(1.12,1.,1.)*hs)@F1.T
v,t=mesh('hand_center.L'); OUT['hand_center.L']=(H(v),t)
pal=F1[:,2]; 
idx0=org('proximal.index.L')-org('proximal.little.L')
# palmar normal: fingers curl towards it. In the source the palm faces the thigh (-x for left hand)
pn=unit(F1@(F0.T@V(-1,0,0)))
J['fingers']={}
curl=dict(index=(18,42,34),middle=(24,46,34),ring=(28,46,36),little=(30,44,38),thumb=(4,20,22)); splay=dict(index=9,middle=2,ring=-6,little=-15,thumb=6)
lenx=dict(index=1.72,middle=1.72,ring=1.75,little=1.85,thumb=1.4)
for f in ('index','middle','ring','little','thumb'):
    ks=['metacarpal.'+f+'.L','proximal.'+f+'.L']+([] if f=='thumb' else ['middle.'+f+'.L'])+['distal.'+f+'.L']
    pts=[org(k) for k in ks]; v,_=mesh(ks[-1]); far=v[np.argmax((v-pts[-1])@unit(pts[-1]-pts[-2]))]; pts.append(far)
    P=[H(pts[0]),H(pts[1])]; v,t=mesh(ks[0]); OUT[ks[0]]=(H(v),t)
    if f=='thumb':
        ax0=unit(V(-.5,-.35,.9)); cp=unit(V(-.9,-.1,-.45))   # thumb lies over the rim
        d=unit(P[1]-P[0])*.4+ax0*.6; d=unit(d)
    else:
        cp=pn; d=unit(F1[:,0]); side=np.cross(d,pn); 
        sgn=1 if side@F1[:,1]>0 else -1
        d=unit(d+side*sgn*np.tan(np.radians(splay[f])))
    base=d.copy(); ax=np.cross(d,cp); ax=unit(ax); j=[P[0]]
    cur=P[1]; 
    for n,k in enumerate(ks[1:]):
        base=rot(ax,curl[f][n if f!='thumb' else n+1])@base
        L=np.linalg.norm(pts[n+2]-pts[n+1])*hs*lenx[f]; nx=cur+base*L
        pole1=np.cross(ax,base); pole0=V(-1,0,0) if f!='thumb' else unit(np.cross(pts[n+2]-pts[n+1],V(0,0,1)))
        OUT[k]=seg(k,pts[n+1],pts[n+2],pole0,cur,nx,pole1,hs*.95); j.append(cur); cur=nx
    j.append(cur); J['fingers'][f]=[x.tolist() for x in j]
J['arm']=[Tr(np.array([[0,.0,1.45]]))[0].tolist(),S.tolist(),E.tolist(),Wr.tolist()]; J['palm']=[hd.tolist(),pn.tolist()]
# ---------- left leg
h0,k0,a0=org('leg_femur.L'),org('leg_tibula.L'),org('foot_talus.L')
Hj=hp+(h0-old[0])*V(1.18,1.2,1.25); Kn=V(.155,-.06,.70); An=V(.165,.045,.125)
OUT['leg_femur.L']=seg('leg_femur.L',h0,k0,fwd,Hj,Kn,V(.12,-1,0),1.3)
for k in ('leg_tibula.L','leg_fibula.L'): OUT[k]=seg(k,k0,a0,fwd,Kn,An,V(.12,-1,0),1.25)
v,t=mesh('leg_patella.L'); OUT['leg_patella.L']=(Kn+(v-k0)*1.35,t)
fs=1.6; Rf=rot((0,0,1),8)
for k in info:
    if k.endswith('.L') and (k.startswith('foot') or k.startswith('metatarsal') or any(k.startswith(p+'.%d'%n) for p in('proximal','middle','distal') for n in range(1,6))):
        v,t=mesh(k); w=(v-a0)*V(fs*.95,fs*1.12,fs); w=w@Rf.T; w=w+An; OUT[k]=(w,t)
mz=min(OUT[k][0][:,2].min() for k in OUT if k.startswith(('foot','distal.','metatarsal')) and k.endswith('.L') and not any(f in k for f in('index','middle.L','ring','little','thumb')))
J['leg']=[Hj.tolist(),Kn.tolist(),An.tolist()]; print('foot bottom',mz)
# ---------- skull: cranium, upper teeth, jaw + lower teeth
v,t=mesh('skull'); m=trimesh.Trimesh(v,t,process=True); e=m.edges_unique; n=len(m.vertices)
c,l=connected_components(coo_matrix((np.ones(len(e)),(e[:,0],e[:,1])),shape=(n,n))); fl=l[m.faces[:,0]]
hs=1.98; pit=rot((1,0,0),-6); hj=np.array(J['head']); o0=org('skull')
Hd=lambda p:hj+((p-o0)*hs)@pit.T
tm=V(0,-.056,1.628); jr=rot((1,0,0),40); 
def jawT(p):
    q=(p-tm); f=np.clip((-q[:,1]-.0)/.09,0,1); q=q*V(1.0,1.06,1.18); return tm+V(0,-.004,-.010)+q@jr.T
for name,sel in (('cranium',lambda i,z:i==0),('teethU',lambda i,z:i>1 and z>1.589),('jaw',lambda i,z:i==1),('teethL',lambda i,z:i>1 and z<=1.589)):
    ids=[i for i in range(c) if sel(i,m.vertices[l==i][:,2].mean())]; fk=np.isin(fl,ids); tt=m.faces[fk]; us,inv=np.unique(tt,return_inverse=True); vv=np.array(m.vertices)[us]
    if name in('jaw','teethL'): vv=jawT(vv)
    OUT[name]=(Hd(vv),inv.reshape(-1,3))
J['jaw']=Hd(tm[None])[0].tolist(); mth=(OUT['teethU'][0].mean(0)+OUT['teethL'][0].mean(0))/2; J['mouth']=mth.tolist(); print('mouth',mth.round(3),'gap',(OUT['teethU'][0][:,2].min()-OUT['teethL'][0][:,2].max()).round(3))
# mirror
for k in list(OUT):
    if k.endswith('.L'): v,t=OUT[k]; OUT[k[:-2]+'.R']=(v*V(-1,1,1),t[:,::-1])
np.savez(W+'posed.npz',**{k+'|v':v.astype(np.float32) for k,(v,t) in OUT.items()},**{k+'|t':t.astype(np.int32) for k,(v,t) in OUT.items()})
json.dump(J,open(W+'joints.json','w'),indent=1); a=np.concatenate([v for v,t in OUT.values()]); print('bounds',a.min(0).round(3),a.max(0).round(3)); print({k:np.round(J[k],3).tolist() for k in('arm','head','jaw')})
