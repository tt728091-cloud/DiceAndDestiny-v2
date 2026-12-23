"""Hand-built texture sheets: embroidered royal pattern for the cape, and a trim sheet (rope, kelp, net cord, threads)."""
import numpy as np, sys, os
from PIL import Image
from numba import njit, prange
from scipy.ndimage import gaussian_filter, map_coordinates
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); rng=np.random.default_rng(1)
def noise(h,w,fy,fx,oct=4,s=0,gain=.5):
    g=np.random.default_rng(s); o=np.zeros((h,w),np.float32); a=1;t=0
    for k in range(oct):
        ny,nx=max(2,int(fy*2**k)),max(2,int(fx*2**k)); L=g.standard_normal((ny,nx)).astype(np.float32); y=np.arange(h)*ny/h; x=np.arange(w)*nx/w; o+=a*map_coordinates(L,np.meshgrid(y,x,indexing='ij'),order=3,mode='grid-wrap'); t+=a; a*=gain
    return o/t
sm=lambda x,a,b:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def save(n,a): Image.fromarray((np.clip(a,0,1)*255+.5).astype(np.uint8)).save(R+'/tex/'+n)
def nrm(h,k):  # OpenGL normal, v up
    gy,gx=np.gradient(h); n=np.stack([-gx*k,gy*k,np.ones_like(h)],-1); return n/np.linalg.norm(n,axis=-1,keepdims=True)*.5+.5
def pattern():
    """cape cloth space in metres: x = around (3.45 m), y = down (2.02 m). R=gold embroidery, G=woven damask, B=height of stitching"""
    W,H=4096,2400; SX,SY=3.4558,2.02; x=(np.arange(W)+.5)/W*SX; y=(np.arange(H)+.5)/H*SY; X,Y=np.meshgrid(x,y); wob=noise(H,W,14,24,3,2)*.004; X=X+wob; Y=Y+noise(H,W,14,24,3,3)*.004
    e=np.minimum(X,SX-X) # distance from the open front edges
    ln=lambda d,w:np.exp(-(d/w)**2)
    # border: two cords, a running wave, drowned eyes in between
    u=Y/.150; k=np.floor(u); fu=(u-k-.5)*.150; q=e-.060
    b=ln(e-.014,.0032)+ln(e-.021,.0022)+ln(e-.100,.0032)+ln(e-.107,.0022)
    eye=ln(np.abs(q)-.0225*np.cos(np.clip(fu/.052,-1,1)*np.pi/2)**1.15,.0022)*(np.abs(fu)<.052)+ln(np.hypot(q,fu)-.0125,.0022)+(np.hypot(q,fu)<.0055)
    lash=ln(np.abs(np.sin(np.arctan2(q,fu)*7))*np.hypot(q,fu)-.0,.0025)*(np.hypot(q*1.15,fu*.62)>.030)*(np.hypot(q*1.15,fu*.62)<.040)
    wave=ln(q-.030*np.sin(Y/.150*2*np.pi),.0020)*0; tri=ln(e-(.114+.018*np.abs(((Y/.030)%1)*2-1)),.0020)
    gold=np.clip(b+eye+lash+tri,0,1)*(e<.140)
    # damask: ogee lattice with barbed tentacle motifs, only visible in the sheen
    a=.23; bb=.31; U=X/a; V=Y/bb; s=np.round(V); 
    blot=noise(512,512,9,9,3,77,.55)
    def mot(ox,oy):
        dx=np.abs((U-ox)-np.round(U-ox))*a; dy=((V-oy)-np.round(V-oy))*bb; f=map_coordinates(blot,[(dy/bb+.5)*511,dx/a*2*400],order=1); env=1-np.clip((dx/(a*.5))**1.7+(np.abs(dy)/(bb*.5))**2.2,0,2)
        k=f*1.25+env*.95-.42+.35*np.exp(-(dx/.008)**2)*(np.abs(dy)<.125); return sm(k,.0,.07)*(env>.02)*(1-.8*np.exp(-((k-.42)/.05)**2))
    dm=np.maximum(mot(0,0),mot(.5,.5)); dm=gaussian_filter(dm.astype(np.float32),.8)
    st=.5+.5*np.sin((X*.7+Y)*2*np.pi/.0022)  # stitches
    save('cape_pattern.png',np.stack([gold,dm*(e>.130),gold*(.55+.45*st)],-1))
def trim():
    N=2048; H=np.zeros((N,N),np.float32); C=np.zeros((N,N,3),np.float32); Rg=np.zeros((N,N),np.float32); q=N//4; x=(np.arange(N)+.5)/N; v=(np.arange(q)+.5)/q
    def cord(y0,h,turns,col,dirt,strands,seed,k):
        X,V=np.meshgrid(x,(np.arange(h)+.5)/h); p=(X*turns*strands+V*strands/2*1.0); f=np.abs(((p)%1)-.5)*2; r=np.sqrt(np.clip(1-f**2,0,1)); fib=noise(h,N,30,260,2,seed)*.5+np.sin((X*turns*strands*9+V*40)*2*np.pi)*.12; hh=r+fib*.16; H[y0:y0+h]=hh*k
        t=sm(hh,.35,1.05)[...,None]; n=noise(h,N,3,16,4,seed+1)[...,None]; c=np.array(col)*(.30+.95*t)*(1+.35*n); g=sm(n[...,0],.15,.8)[...,None]*.6; C[y0:y0+h]=c*(1-g)+np.array(dirt)*g*(.4+.8*t); Rg[y0:y0+h]=.78-.25*g[...,0]
    cord(0,q,14,(.20,.155,.095),(.045,.07,.035),3,10,7.)
    # kelp: leathery blade, thick midrib, blisters, eaten edge colour
    X,V=np.meshgrid(x,v); c=np.abs(V-.5)*2; n=noise(q,N,6,20,5,21); rib=np.exp(-(c/.085)**2); vein=np.abs(np.sin((X*34+c*2.2)*np.pi+n*1.2)); bl=noise(q,N,26,100,2,22); hh=rib*1.2+(1-vein)**3*.35+sm(bl,.5,1.1)*.7+n*.25; H[q:2*q]=hh*9
    c0=np.array((.050,.060,.018)); c1=np.array((.125,.085,.022)); m=sm(n+c*.5,-.2,1.1)[...,None]; col=c0*(1-m)+c1*m; col=col*(1-.45*rib[...,None])+np.array((.20,.17,.07))*sm(bl,.7,1.2)[...,None]*.5; col*=(1-.6*sm(c,.86,1.)[...,None]); C[q:2*q]=col; Rg[q:2*q]=.30+.18*sm(n,-.5,1)
    cord(2*q,q,22,(.115,.105,.075),(.030,.045,.028),3,30,6.)
    cord(3*q,q,30,(.060,.072,.055),(.10,.075,.045),2,40,4.)
    save('trim_col.png',np.clip(C,0,1)**(1/2.2)); save('trim_nrm.png',nrm(H,.9)); save('trim_orm.png',np.stack([np.clip(.55+.45*sm(H,0,8),0,1),Rg,0*Rg],-1))
pattern(); trim(); print('cards ok')
