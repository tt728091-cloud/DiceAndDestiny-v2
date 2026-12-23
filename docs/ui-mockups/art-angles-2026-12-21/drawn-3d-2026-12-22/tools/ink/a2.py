# section centres of the free body along limbs, to place its joints
from k import *
v,t=load(RW+'hb_body_male_realistic.npz'); v=v-A(-2.264357,0,0); np.savez(W+'body0.npz',v=v,t=t)
def cen(p,ax,r=.09,h=.01):
    ax=ax/np.linalg.norm(ax); d=v-p; s=d@ax; q=np.abs(s)<h; rr=np.linalg.norm(d-s[:,None]*ax,axis=1); m=q&(rr<r); x=v[m]; lo,hi=x.min(0),x.max(0); return (lo+hi)/2,np.linalg.norm(hi-lo)
P=dict(sh=(.18,.03,1.325),el=(.283,.035,1.13),wr=(.38,-.08,.873),hip=(.093,.02,.89),kn=(.12,.03,.434),an=(.17,.055,.10))
for a,b in (('sh','el'),('el','wr'),('hip','kn'),('kn','an')):
    p,q=A(*P[a]),A(*P[b])
    for s in np.linspace(0,1,9):
        c,w=cen(p+(q-p)*s,q-p); print(a,b,round(s,2),c.round(3),round(w,3))
