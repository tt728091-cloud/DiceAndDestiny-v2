import sys; sys.path.insert(0,__file__.rsplit('/',1)[0])
from sdf import *; import json, time
from skimage.measure import marching_cubes
from numba import njit, prange
T0=time.time(); say=lambda *a:print('HARD %.1f'%(time.time()-T0),*a,flush=True); f32=np.float32
@njit(parallel=True)
def poly(X,Y,P):
    """signed distance to a closed polygon (negative inside)"""
    o=np.empty(X.shape,np.float32); n=len(P)
    for a in prange(X.shape[0]):
        for b in range(X.shape[1]):
            x=X[a,b];y=Y[a,b];d=1e9;s=1.
            j=n-1
            for i in range(n):
                ex=P[j,0]-P[i,0];ey=P[j,1]-P[i,1];wx=x-P[i,0];wy=y-P[i,1]; h=max(0.,min(1.,(wx*ex+wy*ey)/(ex*ex+ey*ey+1e-20))); bx=wx-ex*h;by=wy-ey*h; d=min(d,bx*bx+by*by)
                c1=y>=P[i,1];c2=y<P[j,1];c3=ex*wy>ey*wx
                if (c1 and c2 and c3) or (not c1 and not c2 and not c3): s=-s
                j=i
            o[a,b]=s*d**.5
    return o
def slab(d2,rho,off,th,b):
    """plate: outline d2, centred on off, thickness th, bevel b"""
    u=d2[...,None]+b; w=np.abs(rho-off[...,None])-th[...,None]/2+b
    return np.minimum(np.maximum(u,w),0)+np.sqrt(np.maximum(u,0)**2+np.maximum(w,0)**2)-b
def nz(S,H,f,o=4,s=0,ridge=False,wrap=None):
    P=np.stack([S.ravel(),H.ravel(),np.zeros(S.size)],1).astype(np.float64) if wrap is None else np.stack([np.cos(S/wrap).ravel()*wrap,np.sin(S/wrap).ravel()*wrap,H.ravel()],1).astype(np.float64)
    return fbm(P,F(f),o,s,.5,ridge).reshape(S.shape)
def crown():
    ax,ay=.168,.222; th=np.linspace(-np.pi,np.pi,20001); arc=np.r_[0,np.cumsum(np.hypot(np.diff(ax*np.sin(th)),np.diff(ay*np.cos(th))))]; Sx=arc[-1]
    vx=.0009; ns=int(Sx/vx); s=np.linspace(0,Sx,ns+1); h=np.arange(-.012,.405,vx); ang=np.interp(s,arc,th); at=lambda deg:np.interp(np.radians(deg),th,arc)
    S,H=np.meshgrid(s,h,indexing='ij'); rho=np.arange(-.016,.030,.0009); W=Sx/(2*np.pi)
    dent=nz(S,H,7,3,1,wrap=W)*.010+nz(S,H,30,3,2,wrap=W)*.0022; chip=nz(S,H,60,4,3,wrap=W); chip2=nz(S,H,230,3,4,wrap=W)
    pits=worley(np.stack([S.ravel(),H.ravel(),S.ravel()*0],1).astype(np.float64),F(330,330,1),5)[:,0].reshape(S.shape); pit=np.clip(.42-pits,0,1)*np.clip(nz(S,H,18,3,6,wrap=W)+.25,0,1)*.0040
    cw=worley(np.stack([S.ravel(),H.ravel(),S.ravel()*0],1).astype(np.float64)+np.c_[nz(S,H,38,3,7).ravel()*.020,nz(S,H,38,3,8).ravel()*.020,0*S.ravel()],F(17,13,1),9); ce=(cw[:,1]-cw[:,0]).reshape(S.shape); cm=smooth(nz(S,H,6,2,10,wrap=W),-.02,.22)
    out=np.full(S.shape+(len(rho),),.02,f32); r_=rho.astype(f32)
    def plate(deg,pts,off,th0,brk=None,seed=0,motif=None):
        nonlocal out
        c=at(deg); P=np.array(pts,float); P[:,0]+=c
        # smooth outline
        from scipy.interpolate import splprep,splev
        for shift in ((0,) if abs(deg)<120 else (0,-np.sign(deg)*Sx)):
            Q=P+[shift,0]; d2=poly(S.astype(np.float64),H.astype(np.float64),Q)+chip*.0045+chip2*.0009
            if brk is not None: d2=np.maximum(d2,(H-brk-nz(S,H,26,4,seed+20)*.075-(S-c-shift)*.35)*.8)
            m=d2<.03
            if not m.any(): continue
            rim=smooth(d2,-.0125,-.0105)*.0026; gro=np.exp(-((d2+.0175)/.0014)**2)*.0024
            face=rim-gro
            if motif is not None: face=face+motif(S-c-shift,H,d2)*smooth(-d2,.019,.023)
            face=face-pit-smooth(.05-ce,0,.03)*cm*.0012
            cut=smooth(.032-ce,0,.02)*cm; d3=np.where(cm>.35,np.maximum(d2,(.012-ce)*.045),d2)
            t=th0+face; o=np.maximum(0,0)+off+dent+face/2
            i0,i1=np.where(m.any(1))[0][[0,-1]]; j0,j1=np.where(m.any(0))[0][[0,-1]]; sl=(slice(i0,i1+1),slice(j0,j1+1))
            out[sl]=np.minimum(out[sl],slab(d3[sl].astype(f32),r_,o[sl].astype(f32),t[sl].astype(f32),f32(.0011)))
    def scales(x,y,d):
        r=.0135; row=np.floor(y/(r*.95)); u=x/r+(row%2)*.5; fx=(u-np.floor(u)-.5)*r; fy=y-row*r*.95; q=np.hypot(fx,fy-r*.95); return np.exp(-((q-.0125)/.0011)**2)*-.0019+smooth(q,.004,.0125)*.0010
    def sun(x,y,d):
        y=y-.150; q=np.hypot(x,y*.62); a=np.arctan2(x,y*.62); e=np.abs(np.abs(x)-(.030-(y/.047)**2*.030)); lid=np.exp(-((np.abs(y)-.024*np.cos(np.clip(x/.040,-1,1)*np.pi/2)**1.2)/.0016)**2)*(np.abs(x)<.040)
        ray=smooth(np.cos(a*18),.55,.85)*smooth(q,.044,.047)*smooth(-q,-.110,-.070); return lid*.0032+np.exp(-((np.hypot(x,y)-.0125)/.0016)**2)*.003+smooth(.006-np.hypot(x,y),0,.002)*.0035-ray*.0022
    # tall drowned-mitre front, blade sides swept like ship ribs, broken back
    plate(0,[(-.088,.0),(-.094,.07),(-.090,.13),(-.098,.165),(-.066,.215),(-.050,.290),(-.022,.345),(.002,.385),(.024,.350),(.046,.285),(.070,.222),(.097,.160),(.090,.12),(.094,.07),(.088,.0)],.0105,.0075,motif=sun)
    for q in(-1,1):
        sg=lambda L:[(x*q,y) for x,y in(L if q>0 else L[::-1])]
        plate(58*q,sg([(-.092,0),(-.080,.08),(-.030,.135),(.012,.205),(.040,.290),(.064,.352),(.078,.300),(.084,.215),(.090,.13),(.094,.06),(.092,0)]),.0030,.0068,seed=3+q,motif=scales)
        plate(112*q,sg([(-.095,0),(-.090,.07),(-.055,.105),(-.015,.150),(.030,.235),(.052,.255),(.066,.19),(.080,.11),(.092,.06),(.092,0)]),.0085,.0065,brk=.135 if q>0 else None,seed=8+q,motif=scales)
        plate(29*q,sg([(-.013,0),(-.012,.10),(-.008,.19),(-.001,.262),(.007,.19),(.012,.10),(.013,0)]),-.0045,.0070,seed=12+q)
        plate(86*q,sg([(-.012,0),(-.011,.09),(-.006,.16),(.001,.212),(.007,.15),(.011,.09),(.012,0)]),-.0045,.0070,brk=.12 if q<0 else None,seed=14+q)
    plate(180,[(-.100,0),(-.098,.07),(-.060,.12),(-.030,.200),(0,.245),(.030,.20),(.060,.12),(.098,.07),(.100,0)],.0020,.0068,brk=.150,seed=17,motif=scales)
    say('plates')
    # band: two beads, a row of teeth-like notches, big rivets
    bh=.058; d2=np.maximum(-(H+.004),H-bh)+chip*.0016; u=(S/Sx*66)%1-.5; tooth=smooth(.30-np.abs(u),0,.10)*smooth(.017-np.abs(H-.027),0,.004)
    face=np.exp(-((H-.003)/.0042)**4)*.0042+np.exp(-((H-(bh-.006))/.0042)**4)*.0042-tooth*.0030-pit
    out=np.minimum(out,slab(d2.astype(f32),r_,(.0165+dent+face/2).astype(f32),(.0085+face).astype(f32),f32(.0011)))
    for k in range(22):
        c=Sx*(k+.5)/22; 
        if k in(4,13): continue
        for hh,rr in((.027,.0082),):
            q=np.sqrt((S-c)**2+(H-hh)**2)[...,None]; out=np.minimum(out,np.sqrt(q**2+((r_-.0205)*1.25)**2).astype(f32)-f32(rr))
    say('band',out.shape)
    v,t,_,_=marching_cubes(out,0.); v=v.astype(float); si=v[:,0]*(Sx/ns); hh=h[0]+v[:,1]*vx; rr=rho[0]+v[:,2]*.0009; a=np.interp(si,arc,th)
    fl=np.clip(hh,0,1); rr=rr+.34*fl-.36*fl**2-.55*np.clip(fl-.22,0,1)**2
    nx,ny=np.sin(a)/ax,-np.cos(a)/ay; L=np.hypot(nx,ny); p=np.c_[ax*np.sin(a)+nx/L*rr,-ay*np.cos(a)+ny/L*rr,hh]
    # weld the seam at the back
    key=np.round(p/1e-5).astype(np.int64); _,i,inv=np.unique(key,axis=0,return_index=True,return_inverse=True); p=p[i]; t=inv.reshape(-1)[t]; t=t[(t[:,0]!=t[:,1])&(t[:,1]!=t[:,2])&(t[:,0]!=t[:,2])]
    p,t=fixdir(p.astype(f32),t.astype(np.int32)); return p,t
def bowl():
    vx=.0012; g=np.arange(-.285,.285,vx); z=np.arange(-.03,.172,vx); X,Y,Z=np.meshgrid(g,g,z,indexing='ij'); a=np.arctan2(Y,X); r=np.hypot(X,Y)
    Pt=np.stack([X.ravel(),Y.ravel(),Z.ravel()],1); dent=worley(np.stack([a.ravel()*.23,Z.ravel()*1.,r.ravel()],1).astype(np.float64),F(34),3)[:,0].reshape(X.shape); low=fbm(Pt.astype(np.float64),F(6),2,4).reshape(X.shape)
    pr=np.array([(0,-.002),(.072,-.002),(.078,-.018),(.094,-.018),(.100,.004),(.150,.030),(.205,.076),(.238,.122),(.246,.140),(.262,.146),(.264,.156),(.250,.160),(.236,.154),(.226,.126),(.196,.084),(.144,.042),(.090,.020),(0,.014)],float)
    from scipy.interpolate import splprep,splev
    rg=np.arange(0,.42,.0006); zg=np.arange(-.04,.18,.0006); A,B=np.meshgrid(rg,zg,indexing='ij'); d=poly(A,B,pr)
    from scipy.ndimage import map_coordinates
    r2=r+low*.012+(dent-.45)*.0045*smooth(-np.abs(Z-.070),-.062,-.045); D=map_coordinates(d,[(r2/.0006).ravel(),((Z+low*.006+.04)/.0006).ravel()],order=1,mode='nearest').reshape(X.shape).astype(f32)
    # engraved wave band, bites out of the rim, one long crack
    w=np.exp(-((Z-.110-.0055*np.sin(a*22)-.003*np.sin(a*44+1))/.0014)**2)+np.exp(-((Z-.092)/.0013)**2)+np.exp(-((Z-.128)/.0013)**2); D+= (w*.0022*(r>.19)).astype(f32)
    for ca,cz,cr in((2.1,.168,.026),(4.6,.17,.034),(.55,.172,.020),(5.45,.166,.016)):
        q=np.sqrt(((np.angle(np.exp(1j*(a-ca))))*.25)**2+(Z-cz)**2); D=np.maximum(D,(cr*(1+.0)+fbm(Pt.astype(np.float64),F(60),3,int(ca*10)).reshape(X.shape)*.022-q).astype(f32))
    ck=np.abs(np.angle(np.exp(1j*(a-4.6-.10*np.sin(Z*70)-.05*np.sin(Z*190)))))*r; D=np.maximum(D,np.where((Z>.055)&(r>.12),(.0011+.010*np.clip(Z-.09,0,1)-ck),-1).astype(f32))
    D+=(np.clip(fbm(Pt.astype(np.float64),F(300),2,9),0,1).reshape(X.shape)*.0009).astype(f32)
    v,t,_,_=marching_cubes(D,0.); v=v*vx+[g[0],g[0],z[0]]; return fixdir(v.astype(f32),t.astype(np.int32))
def barnacle(seed):
    vx=.018; g=np.arange(-1.25,1.25,vx); z=np.arange(-.25,1.15,vx); X,Y,Z=np.meshgrid(g,g,z,indexing='ij'); a=np.arctan2(Y,X); r=np.hypot(X,Y); k=6; ph=seed*1.7
    u=((a+ph)/(2*np.pi)*k)%1; groove=np.exp(-((u-.5)/.045)**2)*.13; rib=np.cos((u-.5)*np.pi*10)*.03; prof=1.0-.60*np.clip(Z/.85,0,1.2)**.75+rib-groove
    d=(r-prof)*.75; d=np.maximum(d,Z-(.80+.10*np.cos(k*(a+ph))+.05*np.sin(3*a))); d=np.maximum(d,-(r-(.16+.32*np.clip(Z/.85,0,1.3)))*.8+0*Z) if 1 else d
    d=np.where(Z<.30,np.minimum(d,np.maximum((r-prof)*.75,Z-.30)),d); d=np.minimum(d,np.maximum(np.abs(X*np.cos(ph)+Y*np.sin(ph))-.05,np.maximum(r-.30,Z-.52))); d=np.maximum(d,-Z-.2)
    v,t,_,_=marching_cubes(d.astype(f32),0.); return fixdir((v*vx+[g[0],g[0],z[0]]).astype(f32),t.astype(np.int32))
what=sys.argv[sys.argv.index('--')+1:] or ['crown','bowl','barn']
if 'crown' in what:
    v,t=crown(); np.savez(R+'/work/crown.npz',v=v,t=t); say('crown',len(v))
if 'bowl' in what:
    v,t=bowl(); np.savez(R+'/work/bowl.npz',v=v,t=t); say('bowl',len(v))
if 'barn' in what:
    for i in range(3): v,t=barnacle(i); np.savez(R+f'/work/barn{i}.npz',v=v,t=t)
    say('barnacle',len(v))
