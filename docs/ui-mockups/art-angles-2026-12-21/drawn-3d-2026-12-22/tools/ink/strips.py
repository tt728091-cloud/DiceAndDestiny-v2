"""Hair, weed, chain and torn cloth: drawn flat, straight into the texture sheet."""
from pen import *; from scipy.ndimage import distance_transform_edt,gaussian_filter
def hair_strip(w,h,seed,n=10,bold=1.):
    """one lock: overlapping wavy strands, white with ink between. returns T1,fixed,alpha,tone"""
    g=np.random.default_rng(seed); x=np.linspace(0,1,w)[None]; y=np.arange(h)[:,None]/h; al=np.zeros((h,w),np.float32); ink=np.zeros((h,w),np.float32); T=np.full((h,w),2.,np.float32); T2=T.copy(); tone=np.zeros((h,w),np.float32); px=1/h
    c0=np.linspace(.14,.86,n)+g.normal(0,.02,n); z=g.permutation(n); a1,p1=g.uniform(.03,.06),g.uniform(0,6)
    for q in z:
        L=g.uniform(.62,1.) if q%4 else 1.; f1,f2=g.uniform(2.5,5),g.uniform(7,13); spread=1-.30*x**1.5*g.uniform(.2,1); c=.5+(c0[q]-.5)*spread+a1*np.sin(x*9+p1)*x+.055*np.sin(x*f1*2+q)*(.3+x)+.018*np.sin(x*f2+q*2)*x; hw=(g.uniform(.040,.078))*np.clip(np.minimum(1,(L-x)*4.5),0,1)**.8*(.75+.25*np.sin(x*g.uniform(5,12)+q)); d=np.abs(y-c); on=(d<hw)&(x<L); lw=np.minimum((.011+.006*np.sin(x*11+q))*bold**.75,.034)
        ed=np.clip((d-(hw-lw))/px*.7+.5,0,1)*(x<L)*(hw>px)*np.clip((hw+px-d)/px,0,1); al=np.maximum(al,np.clip((hw-d)/px+.5,0,1)*(x<L)); k=on
        ink=np.where(k,ed,ink); T=np.where(k,2.,T); tone=np.where(k,g.uniform(-.06,.10),tone); hi=c+hw*g.uniform(-.4,.2); T2=np.where(k,.56+.42*np.clip(1-np.abs(y-hi)/np.maximum(hw,1e-4),0,1)**.8,T2)
        for j in range(5 if bold<1.5 else 3 if bold<3 else 2):  # lines inside the strand, darker first at the shaded side
            o=g.uniform(-.85,.9); cc=c+hw*o; r=np.abs(y-cc); s0,s1=np.sort(g.random(2)); s1=max(s1,s0+.25); tp=np.clip(np.minimum(x-s0,s1-x)*9,0,1)**.7; ww=.0075*min(bold,2.4)*tp+1e-6; p=g.uniform(.10,.80)-.12*o; T=np.where(k&(tp>0),np.minimum(T,p+.5*r/ww),T)
    return T,ink,al,tone,T2
def kelp_strip(w,h,seed):
    g=np.random.default_rng(seed); x=np.linspace(0,1,w)[None]; y=np.arange(h)[:,None]/h; hw=.36*np.clip(np.minimum(x*8+.35,(1.0-x)*6),0,1)**.7*(1+.22*np.sin(x*41+seed)+.14*np.sin(x*83)); c=.5+.06*np.sin(x*14); d=np.abs(y-c); al=(d<hw).astype(np.float32); ink=((d>hw-.07)|(np.abs(y-c)<.028)).astype(np.float32)*al; T=np.where(np.abs(((y-c)/np.maximum(hw,.01)*3+x*36)%1-.5)<.12,.45,2.); return T.astype(np.float32),ink,al,np.zeros_like(al)
def chain_strip(w,h,n=34):
    x=np.linspace(0,n,w)[None]; y=(np.arange(h)[:,None]/h-.5)*2; T=np.full((h,w),2.,np.float32); al=np.zeros((h,w),np.float32); ink=np.zeros((h,w),np.float32); asp=1.
    for off,fl in((0,1.),(.5,.45)):
        u=((x+off)%1-.5)*2/ .78; r=np.sqrt(np.maximum(np.abs(u)-.35,0)**2/.42+(y/(.80*fl))**2) if fl==1. else np.sqrt(u**2*1.0+(y/.30)**2); on=(r<1)&((r>.52) if fl==1. else True); al=np.where(on,1,al); e=(r>.86)|((r<.64) if fl==1. else (np.abs(y)<.05)); ink=np.where(on,e,ink); T=np.where(on,np.where(y>.1,.45,2.),T)
    return T,ink.astype(np.float32),al,np.zeros_like(al)
def rags(u,l,circ,lm,seed,depth,holes,wrap=False):
    """distance inside torn cloth, in metres (negative = gone). u 0..1 round, l 0..1 down"""
    g=np.random.default_rng(seed); x=u*circ; e=np.zeros_like(u)
    k=np.r_[0,np.cumsum(g.uniform(.035,.13,200))]; k=k[k<circ+.2]; v=g.random(len(k))**1.7; v[1::2]*=.25; v=v*depth; e=np.interp(x,k,v); e+=.012*np.interp(x,np.arange(0,circ+.02,.009),g.random(int((circ+.02)/.009)+1)[:len(np.arange(0,circ+.02,.009))]); d=(1-l)*lm-e
    for _ in range(int(circ/.16)):  # long slits from the hem
        c=g.random()*circ; L=g.uniform(.10,.45)*lm; y=(1-l)*lm; w=.012*np.clip(1-y/L,0,1)**.8+1e-5; dx=np.abs(x-c-.02*np.sin(y*14+c*9)); d=np.where(y<L,np.minimum(d,dx-w),d)
    for _ in range(holes):
        c=g.random()*circ; y0=g.uniform(.22,.85)*lm; a=g.uniform(.012,.045); b=a*g.uniform(1,3.2); an=np.arctan2((l*lm-y0)/b,(x-c)/a); r=np.hypot((x-c)/a,(l*lm-y0)/b); d=np.minimum(d,(r-1-.18*np.sin(an*5+c*30)-.1*np.sin(an*11))*a)
    return d

def long_strip(w,h,seed,n=4,bold=1.):
    """a long wavy lock: a few heavy strands that swing together, some fine ones loose at the edge"""
    g=np.random.default_rng(seed); x=np.linspace(0,1,w)[None]; y=np.arange(h)[:,None]/h; al=np.zeros((h,w),np.float32); ink=np.zeros((h,w),np.float32); T2=np.full((h,w),2.,np.float32); T=np.full((h,w),2.,np.float32); tone=np.zeros((h,w),np.float32); px=1/h
    c0=np.linspace(.20,.80,n)+g.normal(0,.03,n); ph=g.uniform(0,6.28); fr=g.uniform(4.2,6.); order=np.r_[np.arange(n,n+3),g.permutation(n)]; c0=np.r_[c0,g.uniform(.12,.88,3)]
    for q in order:
        fine=q>=n; L=g.uniform(.88,1.) if q%3 else 1.; am=(.075+.03*g.random())*(.25+x**.7)*(1.35 if fine else 1); sp=1-.25*x*g.random(); c=.5+(c0[q]-.5)*sp+am*np.sin(2*np.pi*fr*x+ph+(c0[q]-.5)*1.6+.5*np.sin(x*5+q))+.02*np.sin(x*g.uniform(60,90)+q)*x; hw=(.026 if fine else g.uniform(.085,.130))*np.clip(np.minimum(1,(L-x)*5),0,1)**.8*(.8+.2*np.sin(x*g.uniform(9,17)+q)); d=np.abs(y-c); on=(d<hw)&(x<L); lw=np.minimum((.016+.008*np.sin(x*17+q))*bold**.75,.048)*(.6 if fine else 1)
        ed=np.clip((d-(hw-lw))/px*.7+.5,0,1)*(x<L)*(hw>px)*np.clip((hw+px-d)/px,0,1); al=np.maximum(al,np.clip((hw-d)/px+.5,0,1)*(x<L)); ink=np.where(on,ed,ink); T=np.where(on,2.,T); tone=np.where(on,g.uniform(-.05,.10),tone); hi=c+hw*g.uniform(-.45,.1); T2=np.where(on,.50+.44*np.clip(1-np.abs(y-hi)/np.maximum(hw,1e-4),0,1)**.8+.05*np.sin(x*40+q*3)*np.sin(x*13+q),T2)
        if fine: continue
        for j in range(9 if bold<1.5 else 4 if bold<3 else 2):
            o=g.uniform(-.8,.85); r=np.abs(y-c-hw*o); s0=g.random()*.8; s1=s0+g.uniform(.12,.45); tp=np.clip(np.minimum(x-s0,s1-x)*14,0,1)**.7; ww=.0085*min(bold,3.4)*tp+1e-6; p=g.uniform(.10,.80)-.12*o; T=np.where(on&(tp>0),np.minimum(T,p+.5*r/ww),T)
    return T,ink,al,tone,T2
