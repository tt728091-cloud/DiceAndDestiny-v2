from fig import *; import glob, time; t0=time.time()
v,t=load(W+'body0.npz'); BJ['floor']=v[:,2].min()
el=np.mean([load(RW+'hb_body_male_realistic.eye.L.npz')[0].mean(0)-A(-2.264357,0,0)],0); print('eye',el); np.save(W+'eyes.npy',trunk(np.array([el,el*M])))
import fast_simplification as fs
a,b=fs.simplify(v.astype(np.float32),t.astype(np.int32),target_count=260000,agg=3); v,t=np.asarray(a,float),np.asarray(b,np.int64); print(len(v),len(t))
# fold the hands away into the wrists: they are rebuilt from the bones
d=BJ['W']-BJ['E']; 
for m in(1,-1):
    P=v*A(m,1,1); k=((P-BJ['E'])@d)/(d@d); s=(k>.965)&(P[:,0]>.30)&(P[:,2]>.6); ax=BJ['E']+k[:,None]*d; r=P-ax; kk=.965+.03*(1-np.exp(-(k-.965)/.03)); f=np.where(s,np.minimum(1,.024/np.maximum(np.linalg.norm(r,axis=1),1e-6)),1); P2=BJ['E']+kk[:,None]*d+r*f[:,None]; v=np.where(s[:,None],P2*A(m,1,1),v)
vf=v.copy()
def pose_body(p):
    Q=[];
    ax=np.abs(p[:,0]); z=p[:,2]; wa=ss(-.045,.05,ax-.160-(1.30-z)*.25)*(z>.6)*(1-ss(1.39,1.45,z+(.15-ax)*.4)); hl=.77+ax*1.35; wl=ss(-.075,.075,hl-z)*(1-wa)
    out=np.zeros_like(p); wt=1-wa-wl; out+=trunk(p)*wt[:,None]
    for sd in 'LR':
        m=1 if sd=='L' else -1; L=limb(BJ,sd); s=(p[:,0]*m>0) if m==1 else (p[:,0]*m>=0); P=p[s]; P1=P*A(m,1,1)
        d=BJ['W']-BJ['E']; k=((P1-BJ['E'])@d)/(d@d); f=ss(-.16,.16,k)[:,None]; q=L['arm'](P,1.42)*(1-f)+L['fore'](P,1.40)*f
        d=BJ['N']-BJ['K']; k=((P1-BJ['K'])@d)/(d@d); f=ss(-.15,.15,k)[:,None]; g=ss(.93,1.07,k)[:,None]; th=L['thigh'](P,1.42); sh=L['shin'](P,1.45); ft=L['foot'](P,1.82); r=(th*(1-f)+sh*f)*(1-g)+ft*g
        out[s]+=q*wa[s][:,None]+r*wl[s][:,None]
    return out,wa,wl
q,wa,wl=pose_body(jaw_open(v))
# delta mush: settle the bends, then put the anatomy back
La=lap(len(v),t); 
def tb(p,T_):
    n=vnorm(p,t); e=p[T_]-p; e=e-n*(e*n).sum(1)[:,None]; e/=np.maximum(np.linalg.norm(e,axis=1),1e-12)[:,None]; return np.stack([n,e,np.cross(n,e)],2)
first=np.zeros(len(v),int); first[t[:,0]]=t[:,1]; first[t[:,1]]=t[:,2]; first[t[:,2]]=t[:,0]
hd=ss(1.42,1.48,v[:,2])[:,None]; s0=smooth(v,La,40); d=np.einsum('nji,nj->ni',tb(s0,first),v-s0); s1=smooth(q,La,40); q2=s1+np.einsum('nij,nj->ni',tb(s1,first),d*A(2.1,1.5,1.5)*(1-.5*hd)+0*d)
# how much flesh is missing, place by place
z=v[:,2]; tr_=1-wa-wl; rib=ss(1.02,1.12,z)*(1-ss(1.33,1.40,z)); belly=ss(.90,.98,z)*(1-ss(1.08,1.16,z)); foot_=1-ss(.07,.15,z); wr=wa*(1-ss(.90,1.0,z)); front=ss(.02,-.06,v[:,1])
er=tr_*(.012+.030*rib+.020*belly+.022*belly*front)+wa*.011*(1-.8*wr)+wl*(.012*(1-foot_)); er*=(1-.75*hd[:,0]); er=smooth(er,La,20)
q2=q2-vnorm(smooth(q2,La,6),t)*er[:,None]
np.savez(W+'body1.npz',v=q2,t=t,rest=v,wa=wa,wl=wl); print('body',time.time()-t0)
sheet([view(q2,t,y,8,2.6,(0,-.15,1.15),ao=True) for y in (90,65,20,200)],R+'/shot/s1.png')
