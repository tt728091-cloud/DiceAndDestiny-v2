"""The drawn grid: paper-white cracked tiles, watercolour stains, hatched sides, rough blocks. Everything drawn flat by the same pen. -> gd5/m/board_*.png"""
from pen import *; from scipy.ndimage import gaussian_filter,distance_transform_edt
OUT=os.path.dirname(R)+'/gd5/m/'; b8=lambda a:(np.clip(a,0,1)*255+.5).astype(np.uint8)
def seg_paint(shape,P,w,F):  # stamp polyline P (n,2 in px) with half width w(n): F=min(F,dist/w)
    H,W_=shape; n=len(P)
    for i in range(n-1):
        a,b=P[i],P[i+1]; ww=max(w[i],w[i+1],.4)*2.2+2; x0,x1=int(max(min(a[0],b[0])-ww,0)),int(min(max(a[0],b[0])+ww+1,W_)); y0,y1=int(max(min(a[1],b[1])-ww,0)),int(min(max(a[1],b[1])+ww+1,H))
        if x1<=x0 or y1<=y0: continue
        X,Y=np.meshgrid(np.arange(x0,x1),np.arange(y0,y1)); d=b-a; L=d@d+1e-9; t=np.clip(((X-a[0])*d[0]+(Y-a[1])*d[1])/L,0,1); r=np.hypot(X-a[0]-t*d[0],Y-a[1]-t*d[1]); ww_=w[i]+(w[i+1]-w[i])*t; F[y0:y1,x0:x1]=np.minimum(F[y0:y1,x0:x1],r/np.maximum(ww_,.25))
def cracks(N,g,n,F,scale=1.,start=None):
    for k in range(n):
        e=g.integers(4); s=g.random()*N; p=np.array([[s,0],[s,N],[0,s],[N,s]][e],float) if start is None else np.array(start(g),float); a=np.arctan2(N/2-p[1],N/2-p[0])+g.normal(0,.5); L=g.uniform(.25,1.05)*N; st=N*.022; P=[p.copy()]; q=0
        while q<L:
            a+=g.normal(0,.34); p=p+st*g.uniform(.5,1.4)*np.array([np.cos(a),np.sin(a)]); P.append(p.copy()); q+=st
            if g.random()<.10 and len(P)>3: # branch
                b=a+g.choice([-1,1])*g.uniform(.5,1.1); B=[p.copy()]; r=p.copy()
                for _ in range(int(g.integers(3,9))): b+=g.normal(0,.35); r=r+st*np.array([np.cos(b),np.sin(b)]); B.append(r.copy())
                B=np.array(B); seg_paint(F.shape,B,np.linspace(1.5,.4,len(B))*scale,F)
        P=np.array(P); w=np.linspace(2.9,.5,len(P))*scale*(.7+.6*g.random(len(P))); seg_paint(F.shape,P,w,F)
def hatch(N,seed,levels,ang,length,wd,tile=True):
    """tileable pen hatching as a tone map"""
    g=np.random.default_rng(seed); T=np.full((N,N),2.,np.float32); 
    for sp,p0,p1 in levels:
        m=int(1.25*(N/sp)*(N/length)); 
        for _ in range(m):
            c=g.random(2)*N; a=ang+g.normal(0,.05); L=length*g.uniform(.5,1.4); u=np.linspace(-.5,.5,9); d=np.array([np.cos(a),np.sin(a)]); n=np.array([-d[1],d[0]]); P=c+u[:,None]*L*d+(g.normal(0,3)*(u*2)**2)[:,None]*n; w=wd*(1-(2*u)**2)**.5+.1; p=g.uniform(p0,p1)
            for ox in((-N,0,N) if tile else (0,)):
                for oy in((-N,0,N) if tile else (0,)):
                    Q=P+[ox,oy]
                    if Q[:,0].max()<-8 or Q[:,0].min()>N+8 or Q[:,1].max()<-8 or Q[:,1].min()>N+8: continue
                    x0,x1=max(int(Q[:,0].min()-9),0),min(int(Q[:,0].max()+9),N); y0,y1=max(int(Q[:,1].min()-9),0),min(int(Q[:,1].max()+9),N)
                    if x1<=x0 or y1<=y0: continue
                    F=np.full((y1-y0,x1-x0),99.,np.float32); seg_paint(F.shape,Q-[x0,y0],w,F); T[y0:y1,x0:x1]=np.minimum(T[y0:y1,x0:x1],p+.55*F)
    return T
if __name__=='__main__':
    what=sys.argv[1]
    if what=='hatch':
        N=512; T1=hatch(N,1,[(9.,.10,.45),(7.,.40,.75)],.72,120,2.0); T2=hatch(N,2,[(8.,.50,.90)],-.55,90,1.8); Image.fromarray(np.stack([b8(T1/1.25),b8(T2/1.25),b8(T1*0)],2)).save(OUT+'hatch.png'); say('hatch')
    if what=='tiles':   # 4 x 4 different tiles in one picture
        n=4; C=512; N=n*C; ink=np.zeros((N,N),np.float32); wash=np.zeros((N,N),np.float32); T=np.full((N,N),2.,np.float32); red=np.zeros((N,N),np.float32); Y,X=np.mgrid[0:C,0:C]
        for k in range(n*n):
            g=np.random.default_rng(100+k); F=np.full((C,C),99.,np.float32); cracks(C,g,int(g.integers(2,5)),F,1.15); cr=F.copy()
            # hand ruled border, a little uneven, drawn twice
            for s in range(4):
                for r in range(2): u=np.linspace(-.02,1.02,26); off=5+g.normal(0,1.2)+np.cumsum(g.normal(0,.55,26)); P=np.stack([u*C,off],1); P=[P,np.stack([P[:,0],C-P[:,1]],1),P[:,::-1],np.stack([C-P[:,1],P[:,0]],1)][s]; seg_paint(F.shape,P,(1.7 if r==0 else .9)*(.7+.7*g.random(26)),F)
            for _ in range(int(g.integers(5,16))): p=g.random(2)*C; seg_paint(F.shape,np.array([p,p+g.normal(0,2,2)]),np.array([1.6,.8])*g.uniform(.5,1.6),F)
            dc=np.minimum(cr,60); T_=np.full((C,C),2.,np.float32)
            # short ticks leaning out of the cracks and corners
            ys,xs=np.where((cr<1)); 
            for _ in range(130): i=g.integers(len(ys)); p=np.array([xs[i],ys[i]],float); a=.9+g.normal(0,.12); L=g.uniform(9,26); G=np.linspace(0,1,5)[:,None]*L*np.array([np.cos(a),np.sin(a)])+p; F2=np.full((C,C),99.,np.float32) if False else None; seg_paint(F.shape,G,np.linspace(1.1,.3,5),F)
            y0,x0=(k//n)*C,(k%n)*C; ink[y0:y0+C,x0:x0+C]=np.clip(1.6-F*1.1,0,1)
            w=noise2(C,1.4,300+k,6); e=noise2(C,9,400+k,3); w=w*.9+e*.1; s=ss(.50,.53,w)*.55+ss(.66,.685,w)*.45; rim=np.exp(-((w-.515)/.010)**2)*.55+np.exp(-((w-.672)/.008)**2)*.5; wash[y0:y0+C,x0:x0+C]=np.clip(s*.75+rim,0,1)*(1 if g.random()<.7 else .35)
            r=noise2(C,3,500+k,4); q=ss(0,.12,(r-.45)*1.6-np.minimum(cr,60)/14.); red[y0:y0+C,x0:x0+C]=np.clip(q,0,1)
        Image.fromarray(np.stack([b8(ink),b8(wash),b8(red)],2)).save(OUT+'tiles.png'); say('tiles')
    if what=='stone':   # sides of the board and the blocks: rough cut stone, hatched downwards
        N=1024; F=np.full((N,N),99.,np.float32); g=np.random.default_rng(9); cracks(N,g,9,F,1.3); T=hatch(N,5,[(13.,.02,.4),(9.,.3,.7)],1.42,150,2.2); T2=hatch(N,6,[(11.,.45,.85)],.5,100,2.0); w=noise_t(N,2,21,6); Image.fromarray(np.stack([b8(T/1.25),b8(T2/1.25),b8(np.clip(1.6-F*1.1,0,1)),b8(w)],2)).save(OUT+'stone.png'); say('stone')

    if what=='crackle':   # the giant's slab: paving broken into pieces
        N=1024; F=np.full((N,N),99.,np.float32); g=np.random.default_rng(12); from scipy.spatial import Voronoi; r=np.sqrt(g.random(70))*N*.56; a=g.random(70)*6.283; vo=Voronoi(np.c_[N/2+np.cos(a)*r,N/2+np.sin(a)*r])
        for a,b in vo.ridge_vertices:
            if a<0 or b<0: continue
            p,q=vo.vertices[a],vo.vertices[b]; L=np.linalg.norm(q-p)
            if L>N or L<2: continue
            n=max(int(L/14),2); u=np.linspace(0,1,n+1)[:,None]; P=p+(q-p)*u+np.r_[[[0,0]],g.normal(0,3.,(n-1,2)),[[0,0]]]; seg_paint(F.shape,P,np.interp(np.linspace(0,1,n+1),[0,.5,1],[2.6,g.uniform(.8,2.),2.6])*(.7+.6*g.random(n+1)),F)
        cracks(N,g,10,F,.75); ys,xs=np.where(F<1)
        for _ in range(900): i=g.integers(len(ys)); p=A(xs[i],ys[i]); a=.9+g.normal(0,.15); L=g.uniform(8,26); seg_paint(F.shape,np.linspace(0,1,5)[:,None]*L*A(np.cos(a),np.sin(a))+p,np.linspace(1.1,.3,5),F)
        w=noise2(N,2.2,31,6); Image.fromarray(np.stack([b8(np.clip(1.6-F*1.1,0,1)),b8(ss(.52,.56,w)*.6+ss(.68,.71,w)*.4),b8(np.exp(-np.minimum(F,60)/14.)*ss(.4,.6,noise2(N,4,32,4)))],2)).save(OUT+'crackle.png'); say('crackle')
