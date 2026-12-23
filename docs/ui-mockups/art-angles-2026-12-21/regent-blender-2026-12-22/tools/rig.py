"""The skeleton and who moves with what. Pure numpy so the animation step can share it."""
import numpy as np, json, os, math
from scipy.spatial import cKDTree
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); W=R+'/work/'; A=lambda *a:np.array(a,float)
J=json.load(open(W+'joints.json')); SP=json.load(open(W+'roots.json')); CH=json.load(open(W+'chains.json')); TM=json.load(open(W+'trim.json'))
B={}      # name -> dict(h,t,p)  in order
STR={}    # strands: name -> dict(bones, pts, anchor, kind)
def bone(n,h,t,p): B[n]=dict(h=A(*h),t=A(*t),p=p)
s=[A(*x) for x in J['spine']]; hd=A(*J['head']); jw=A(*J['jaw']); S,E,Wr=[A(*x) for x in J['arm'][1:]]; Hj,Kn,An=[A(*x) for x in J['leg']]; M=A(-1,1,1); BOWL=A(0,-.60,1.265); MOUTH=A(*J['mouth'])
bone('root',(0,0,0),(0,0,.2),None); bone('hips',s[0],s[1],'root'); bone('spine',s[1],s[2],'hips'); bone('chest',s[2],s[4],'spine'); bone('neck',s[4],s[5],'chest'); bone('neck2',s[5],hd,'neck'); bone('head',hd,hd+A(0,-.03,.30),'neck2'); bone('jaw',jw,jw+A(0,-.16,-.16),'head'); bone('orb',MOUTH,MOUTH+A(0,-.08,0),'head'); bone('bowl',BOWL,BOWL+A(0,0,.14),'root')
for sd,m in(('L',A(1,1,1)),('R',M)):
    bone('clav.'+sd,A(.03,.0,1.86)*m,S*m,'chest'); bone('arm.'+sd,S*m,E*m,'clav.'+sd); bone('fore.'+sd,E*m,Wr*m,'arm.'+sd); k=A(*J['fingers']['middle'][1]); bone('hand.'+sd,Wr*m,k*m,'fore.'+sd)
    for f,p in J['fingers'].items():
        p=[A(*x)*m for x in p]; pr='hand.'+sd
        for i in range(1,len(p)-1): n='%s%d.%s'%(f,i,sd); bone(n,p[i],p[i+1],pr); pr=n
    bone('thigh.'+sd,Hj*m,Kn*m,'hips'); bone('shin.'+sd,Kn*m,An*m,'thigh.'+sd); bone('foot.'+sd,An*m,(An+A(.02,-.22,-.09))*m,'shin.'+sd)
def strand(name,pts,anchor,kind):
    pr=anchor; bs=[]
    for i in range(len(pts)-1): n='%s.%d'%(name,i); bone(n,pts[i],pts[i+1],pr); pr=n; bs.append(n)
    STR[name]=dict(bones=bs,pts=np.array(pts,float),anchor=anchor,kind=kind)
for k,v in SP.items():
    P=[A(*x) for x in v['P']][::2]; strand('t'+k,P,'chest' if k in('L1','L4','R1','R4') else 'hips','root')
# robes: columns of bones down the cloth
CL={}
def cloth(n,cols,l0,l1,step,anchor,closed):
    d=np.load(W+n+'_hi.npz'); v=d['v'].astype(float); q=d['vuv']; circ=float(d['circ']); u=q[:,0]/circ; l=q[:,1]; tr=cKDTree(np.c_[u*circ,l]); cs=[]
    for c in range(cols):
        uc=(c+.5)/cols; pts=[];L=[]
        for x in np.arange(l0,l1,step):
            idx=tr.query_ball_point([uc*circ,x],.055)
            if len(idx)<8: break
            pts.append(v[idx].mean(0)); L.append(x)
        if len(pts)<2: pts=[v[tr.query([uc*circ,l0])[1]],v[tr.query([uc*circ,l0])[1]]+A(0,0,-.15)]; L=[l0,l0+.15]
        else:
            d_=pts[-1]-pts[-2]; pts.append(pts[-1]+d_*.6); L.append(L[-1]+step*.6)
        an=anchor(pts[0]); strand('%s%d'%(n,c),pts,an,n); cs.append((uc,L))
    CL[n]=dict(cs=cs,tr=cKDTree(v),u=u,l=l,closed=closed,l0=l0)
cloth('cape',11,.52,1.95,.25,lambda p:'clav.L' if p[0]>.16 else 'clav.R' if p[0]<-.16 else 'chest',False); cloth('gown',10,.16,1.3,.27,lambda p:'hips',True)
for c in CH:
    n=max(2,min(4,int(round(c['n']*c['pit']/.10)))); p,e=A(*c['p']),A(*c['end']); par=c['parent']
    if par.startswith('root.'): _,t,i=par.split('.'); par='t%s.%d'%(t,min(int(i)//2,len(STR['t'+t]['bones'])-1))
    par={'crown':'head'}.get(par,par); tail=A(0,0,-.16); strand('c_'+c['name'],[p+(e-p)*x for x in np.linspace(0,1,n+1)]+[e+tail],par,'chain')
T=np.load(W+'trim.npz')['v'].astype(float); KB=[]
import sys; sys.path.insert(0,R+'/tools')
def nearest_strand_bone(p,names):
    best=(9,None)
    for n in names:
        P=STR[n]['pts']
        for i in range(len(P)-1):
            d=P[i+1]-P[i]; t=np.clip((p-P[i])@d/(d@d),0,1); r=np.linalg.norm(p-P[i]-d*t)
            if r<best[0]: best=(r,STR[n]['bones'][i])
    return best[1]
for b,m in enumerate([m for m in TM if m['kind']=='kelp']):
    P=T[m['start']:m['start']+m['n']].reshape(m['nl'],m['nw'],3).mean(1); par='head' if b<7 else (nearest_strand_bone(P[0],[k for k in STR if STR[k]['kind']=='root']) if b<13 else 'bowl'); i=np.linspace(0,len(P)-1,5).astype(int); strand('k%d'%b,P[i],par,'kelp'); KB.append(par)
NAMES=list(B); IX={n:i for i,n in enumerate(NAMES)}
# ---- weights -------------------------------------------------------------------------------------------------
_d=np.load(W+'posed.npz'); _P={k[:-2]:_d[k].astype(float) for k in _d.files if k.endswith('|v')}
def owner(k):
    b,_,sd=k.rpartition('.'); 
    if k in('cranium','teethU'): return 'head'
    if k in('jaw','teethL'): return 'jaw'
    if k in('hip','sacral','coccygeal'): return 'hips'
    if k=='ripcage': return 'chest'
    if k.startswith('spine'):
        z=_P[k].mean(0); c=np.array([s[0],s[1],s[2],s[4],s[5],hd]); return ['hips','spine','chest','neck','neck2'][int(np.clip(np.searchsorted(c[:,2],z[2])-1,0,4))]
    if b.startswith(('clav','shoulder')): return 'clav.'+sd
    if b=='arm_humerus': return 'arm.'+sd
    if b in('arm_radius','arm_ulna'): return 'fore.'+sd
    if b=='hand_center' or b.startswith('metacarpal'): return 'hand.'+sd
    if b=='leg_femur': return 'thigh.'+sd
    if b.startswith('leg'): return 'shin.'+sd
    p=b.split('.'); 
    if len(p)==2 and p[1] in('index','middle','ring','little','thumb'): return '%s%d.%s'%(p[1],{'proximal':1,'middle':2,'distal':3 if p[1]!='thumb' else 2}[p[0]],sd)
    return 'foot.'+sd
_G={}
for k in _P: _G.setdefault(owner(k),[]).append(_P[k][::2])
_T={k:cKDTree(np.concatenate(v)) for k,v in _G.items()}
def top4(I,Wt):
    o=np.argsort(-Wt,1)[:,:4]; w=np.take_along_axis(Wt,o,1); w=np.where(w<.01,0,w); w/=w.sum(1)[:,None]; return I[o] if I.ndim==1 else np.take_along_axis(I,o,1),w
def w_body(v,sig=.011,hard=False):
    v=np.asarray(v,float)
    ks=list(_T); D=np.stack([_T[k].query(v,workers=-1)[0] for k in ks],1); d0=D.min(1)[:,None]; w=np.exp(-(D-d0)/(sig if not hard else 1e-4)); 
    # hands stay crisp, trunk bends softly
    return top4(np.array([IX[k] for k in ks]),w/w.sum(1)[:,None])
def w_strand(v,names,soft=.30,base=None):
    """follow the nearest strand, blending across its joints; base = bone for the root end"""
    n=len(v); best=np.full(n,1e9); I=np.zeros((n,3),int); Wt=np.zeros((n,3))
    for s_ in names:
        P=STR[s_]['pts']; bs=[IX[b] for b in STR[s_]['bones']]; pa=IX[STR[s_]['anchor']] if base is None else base
        for i in range(len(P)-1):
            d=P[i+1]-P[i]; t=np.clip(((v-P[i])@d)/(d@d),0,1); r=np.linalg.norm(v-P[i]-t[:,None]*d,axis=1); m=r<best; best=np.where(m,r,best); a=np.clip(.5-t/(2*soft),0,.5); b=np.clip((t-1)/(2*soft)+.5,0,.5); pr=bs[i-1] if i else pa; nx=bs[i+1] if i+1<len(bs) else bs[i]
            I[m]=[pr,bs[i],nx]; Wt[m]=np.stack([a,1-a-b,b],1)[m]
    return np.pad(I,((0,0),(0,1))),np.pad(Wt,((0,0),(0,1)))
def w_cloth(n,v):
    C=CL[n]; i=C['tr'].query(v,workers=-1)[1]; u,l=C['u'][i],C['l'][i]; cs=C['cs']; k=len(cs); x=u*k-.5; c0=np.floor(x).astype(int); f=x-c0; f=f*f*(3-2*f); m=len(v); Wt=np.zeros((m,len(NAMES)),np.float32); r=np.arange(m)
    for c,wc in((c0,1-f),(c0+1,f)):
        c=c%k if C['closed'] else np.clip(c,0,k-1)
        for j in range(k):
            s_=c==j
            if not s_.any(): continue
            L=np.array(cs[j][1]); bs=[IX[b] for b in STR['%s%d'%(n,j)]['bones']]; pa=IX[STR['%s%d'%(n,j)]['anchor']]; y=np.interp(l[s_],L,np.arange(len(L))); y=np.where(l[s_]<L[0],-(L[0]-l[s_])/.12,y); q=r[s_]; ch=[pa]+bs  # y in bone units
            t=np.clip(y+.5,0,len(bs)-1e-3) ; j0=np.floor(t).astype(int); g=t-j0; g=g*g*(3-2*g); a=np.array(ch)[np.clip(j0,0,len(bs))]; b=np.array(ch)[np.clip(j0+1,0,len(bs))]; np.add.at(Wt,(q,a),wc[s_]*(1-g)); np.add.at(Wt,(q,b),wc[s_]*g)
    if n=='cape':  # the hood belongs to the head, the shoulders to the chest and collar bones
        h=np.clip((.40-l)/.26,0,1); h=h*h*(3-2*h); Wt*=(1-h)[:,None]; Wt[:,IX['head']]+=h*np.clip((.33-l)/.18,0,1); Wt[:,IX['neck']]+=h*(1-np.clip((.33-l)/.18,0,1))
    return top4(np.tile(np.arange(len(NAMES)),(m,1)),Wt)
def rigid(n,b): I=np.zeros((n,4),int); I[:,0]=IX[b]; w=np.zeros((n,4)); w[:,0]=1; return I,w
if __name__=='__main__':
    from collections import Counter; print('BONES',len(B),Counter(v['kind'] for v in STR.values())); print({k:(len(v['bones']),v['anchor']) for k,v in STR.items()})
