"""Net cords, kelp, rope belt, frayed threads as geometry using the trim sheet."""
from sdf import *; import json
import math
def net():
    d=np.load(R+'/work/trim.npz'); mt=[m for m in json.load(open(R+'/work/trim.json')) if m['kind']=='net'][0]; nu,nv=mt['nu'],mt['nv']; P=d['v'][mt['start']:mt['start']+mt['n']].reshape(nu,nv,3).astype(float); g=np.random.default_rng(6); keep=lambda i,j:True
    n=fbm(np.stack([np.repeat(np.arange(nu),nv)/9.,np.tile(np.arange(nv),nu)/9.,np.zeros(nu*nv)],1).astype(np.float64),F(1),3,5).reshape(nu,nv); j=np.arange(nv)[None]; alive=(n+.62-np.clip((j-42)/38,0,1)*.95)>0; alive&=n>-.42
    # keep only cords that still hang together with the main net
    from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
    ea=[];eb=[]
    for s in(1,-1):
        for c in range(-nv,nu+nv,4):
            path=[(i,(i-c)*s if s>0 else c-i) for i in range(nu)]; path=[(i,q) for i,q in path if 0<=q<nv]
            for p,q in zip(path[:-1],path[1:]):
                if alive[p] and alive[q]: ea.append(p[0]*nv+p[1]); eb.append(q[0]*nv+q[1])
    _,lab=connected_components(coo_matrix((np.ones(len(ea)),(ea,eb)),shape=(nu*nv,)*2),directed=False); big=np.bincount(lab[ea]).argmax(); alive&=(lab.reshape(nu,nv)==big)
    V=[];T=[];U=[];src=[];k0=0
    for s in(1,-1):
        for c in range(-nv,nu+nv,4):
            path=[(i,(i-c)*s if s>0 else c-i) for i in range(nu)]; path=[(i,q) for i,q in path if 0<=q<nv]; run=[]
            for p in path+[None]:
                if p is not None and alive[p]: run.append(p); continue
                if len(run)>=3:
                    ii=np.array(run); C=P[ii[:,0],ii[:,1]]; C[1:-1]=C[1:-1]*.5+(C[:-2]+C[2:])*.25; kn=((ii[:,0]+ii[:,1])%4==0).astype(float); m=(len(C)-1)*2+1; x_=np.linspace(0,len(C)-1,m); C=spline(C,m); kn=np.where(np.abs(x_-np.round(x_))<.01,kn[np.round(x_).astype(int)],0.); tn=np.gradient(C,axis=0); tn/=np.maximum(np.linalg.norm(tn,axis=1),1e-9)[:,None]; a=np.cross(tn,[0,0,1.]); a/=np.maximum(np.linalg.norm(a,axis=1),1e-6)[:,None]; b=np.cross(tn,a); sg=4; th=np.arange(sg+1)/sg*2*np.pi; r=.0034*(1+.38*kn); L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(C,axis=0),axis=1))]
                    v=C[:,None]+r[:,None,None]*(np.cos(th)[None,:,None]*a[:,None]+np.sin(th)[None,:,None]*b[:,None]); u=np.stack([np.repeat(L*5,sg+1),np.tile(.5+.25*np.arange(sg+1)/sg,m)],1); i,q=np.meshgrid(np.arange(m-1),np.arange(sg),indexing='ij'); o=(i*(sg+1)+q).ravel()+k0
                    V.append(v.reshape(-1,3));U.append(u);T.append(np.concatenate([np.stack([o,o+1,o+sg+2],1),np.stack([o,o+sg+2,o+sg+1],1)])); src.append(np.repeat(C,sg+1,0)); k0+=m*(sg+1)
                run=[]
    return np.concatenate(V).astype(np.float32),np.concatenate(T),np.concatenate(U).astype(np.float32)
def kelp():
    d=np.load(R+'/work/trim.npz'); V=[];T=[];U=[];K=[];k0=0
    for b,m in enumerate([m for m in json.load(open(R+'/work/trim.json')) if m['kind']=='kelp']):
        nl,nw=m['nl'],m['nw']; P=d['v'][m['start']:m['start']+m['n']].reshape(nl,nw,3).astype(float); s_=np.arange(nl)/(nl-1)*m['L']; tn=np.gradient(P[:,2],axis=0); sd=P[:,-1]-P[:,0]; nr=np.cross(tn,sd); nr/=np.maximum(np.linalg.norm(nr,axis=1),1e-9)[:,None]; x_=np.linspace(-1,1,nw); wv=(.016*np.sin(s_*13+b*2)*np.minimum(s_*4,1))[:,None]+.0085*np.sin(s_*62+b)[:,None]*np.abs(x_)*np.sign(x_)+.006*np.sin(s_*47+b*3)[:,None]*x_**2; P=(P+nr[:,None]*np.where(wv<0,wv*.35,wv)[...,None]*(1 if (nr*(P.mean(1)-[0,-.1,0])*[1,1,0]).sum()>0 else -1)).reshape(-1,3); i,j=np.meshgrid(np.arange(nl-1),np.arange(nw-1),indexing='ij'); o=(i*nw+j).ravel()+k0; V.append(P); s=np.repeat(np.arange(nl)/(nl-1),nw); U.append(np.stack([s*m['L']*.8+b*.13,.255+.24*np.tile(np.arange(nw)/(nw-1),nl)],1)); T.append(np.concatenate([np.stack([o,o+1,o+nw+1],1),np.stack([o,o+nw+1,o+nw],1)])); K.append(np.full(len(P),b)); k0+=len(P)
    return np.concatenate(V).astype(np.float32),np.concatenate(T),np.concatenate(U).astype(np.float32),np.concatenate(K)
def rope():
    c=np.load(R+'/work/gown.npz'); v=c['v'].astype(float); s=(v[:,2]>1.352)&(v[:,2]<1.402); p=v[s]; ce=np.array([p[:,0].mean(),(p[:,1].min()+p[:,1].max())/2]); a=np.arctan2(p[:,1]-ce[1],p[:,0]-ce[0]); r=np.hypot(p[:,0]-ce[0],p[:,1]-ce[1]); th=np.linspace(0,2*np.pi,73); rr=np.array([r[np.abs(np.angle(np.exp(1j*(a-t))))<.16].max() for t in th[:-1]]); rr=np.r_[rr,rr[0]]; V=[];T=[];U=[];k0=0
    def sweep(C,rad,sg=8,closed=False):
        nonlocal k0
        m=len(C); tn=np.gradient(C,axis=0) if not closed else np.roll(C,-1,0)-np.roll(C,1,0); 
        if closed: tn[0]=tn[-1]=C[1]-C[-2]
        tn/=np.linalg.norm(tn,axis=1)[:,None]; aa=np.cross(tn,[.01,.02,1.]); aa/=np.linalg.norm(aa,axis=1)[:,None]; b=np.cross(tn,aa); t=np.arange(sg+1)/sg*2*np.pi; L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(C,axis=0),axis=1))]; R_=np.broadcast_to(rad,(m,)); V.append((C[:,None]+R_[:,None,None]*(np.cos(t)[None,:,None]*aa[:,None]+np.sin(t)[None,:,None]*b[:,None])).reshape(-1,3)); U.append(np.stack([np.repeat(L*2.4,sg+1),np.tile(.002+.246*np.arange(sg+1)/sg,m)],1)); i,q=np.meshgrid(np.arange(m-1),np.arange(sg),indexing='ij'); o=(i*(sg+1)+q).ravel()+k0; T.append(np.concatenate([np.stack([o,o+1,o+sg+2],1),np.stack([o,o+sg+2,o+sg+1],1)])); k0+=m*(sg+1)
    for dz,dr in((1.388,.012),(1.363,.014),(1.375,.028)): sweep(np.stack([ce[0]+(rr+dr)*np.cos(th),ce[1]+(rr+dr)*np.sin(th),dz+.010*np.sin(th*2+dz*90)],1),.0140,closed=True)
    f=np.array([ce[0]+.055,ce[1]-(rr[int(72*.77)]+.045),1.373]); sweep(spline([f+[-.03,0,.012],f+[0,-.012,0],f+[.02,-.004,-.025],f+[-.012,-.012,-.028],f+[-.004,-.02,.012],f+[.012,-.012,.03]],26),.0135)
    for q,L in((-.012,.52),(.026,.40)): s=np.linspace(0,1,20); sweep(np.stack([f[0]+q+.03*np.sin(s*3)*s,f[1]-.010-.045*s,f[2]-.02-L*s],1),.0125*(1-.0*s))
    return np.concatenate(V).astype(np.float32),np.concatenate(T),np.concatenate(U).astype(np.float32)
COL={'L4':.150,'R4':.128}   # the raised arms and how far along them the cape lies
def _arm(n):
    q=json.load(open(R+'/work/roots.json'))[n]; P=np.array(q['P'],float); r=np.array(q['r'],float) if isinstance(q['r'],list) else np.linspace(q['r'],.007,len(P)); r=r[:len(P)]; s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]
    return (lambda t:np.stack([np.interp(t,s,P[:,k]) for k in range(3)],-1)),(lambda t:np.interp(t,s,r))
def collar():
    """sackcloth torn open where the raised arms burst through: the cape lifts, splits into flaps and curls out along the arm.
    returns v,t,uv(m),blend(0 cape..1 arm),base point on the cape,arm index"""
    from scipy.spatial import cKDTree
    d=np.load(R+'/work/cape_hi.npz'); cv=d['v'].astype(float); q=d['q']; cn=normals(d['v'],np.concatenate([q[:,:3],q[:,[0,2,3]]])).astype(float); o=cv-[0,-.05,0]; o[:,2]=0; cn*=np.sign((cn*o).sum(1))[:,None]; uv=d['vuv'].astype(float); tr=cKDTree(cv); g=np.random.default_rng(31)
    V=[];T=[];U=[];B=[];C_=[];K=[];k0=0; NF=120; NT=15; f=np.linspace(0,2*np.pi,NF,endpoint=False)
    per=lambda fr,amp:sum(a*np.sin(f*k+p) for k,a,p in zip(fr,amp,g.uniform(0,6.28,len(fr))))
    for ai,(n,s0) in enumerate(COL.items()):
        X,rad=_arm(n); c=X(s0); ax=X(s0+.05)-X(s0-.03); ax/=np.linalg.norm(ax); e1=np.cross(ax,[0,0,1.]); e1/=np.linalg.norm(e1); e2=np.cross(e1,ax); r0=float(rad(s0)); uc=uv[tr.query(c)[1]]
        for lay in range(3):
            R0=r0*(2.35,1.95,1.65)[lay]*(1+.10*per((2,3,5),(.6,.5,.4))); D=np.cos(f)[:,None]*e1+np.sin(f)[:,None]*e2
            i=tr.query(c+D*R0[:,None],k=24)[1]; base=cv[i].mean(1); nb=cn[i].mean(1); nb/=np.linalg.norm(nb,axis=1)[:,None]
            for _ in range(3): base=base*.5+(np.roll(base,1,0)+np.roll(base,-1,0))*.25; nb=nb*.5+(np.roll(nb,1,0)+np.roll(nb,-1,0))*.25
            ln=np.clip((.085,.060,.040)[lay]*(1+.35*per((3,5,8,13),(.8,.7,.6,.4))),.018,.16)      # how far each flap runs out along the arm
            m=int(g.integers(6,9)); rp=np.sort((np.arange(m)+g.uniform(-.3,.3,m))/m*2*np.pi); dr=np.abs((f[:,None]-rp+np.pi)%(2*np.pi)-np.pi); w_=g.uniform(.05,.13,m); tear=(np.clip(1-dr/w_,0,1)).max(1)                      # rips between the flaps
            t=np.linspace(0,1,NT); W=per((9,14,23,31),(1,.9,.8,.6)); W2=per((7,17,27),(1,1,.8)); Pn=np.zeros((NF,NT,3))
            along=((base-c)@ax)
            for j,tj in enumerate(t):
                e=tj*tj*(3-2*tj); s=s0+along*(1-e)+ln*e; ce=X(s); rr=rad(s)*1.03+.006+.004*lay; 
                tight=ce+D*(rr+ (.010*np.abs(W)+.004*W2)*np.sin(np.pi*min(1,tj*1.15))+(.016*np.clip(W2,0,2)*max(0,tj-.72)/.28))[:,None]; lift=base+nb*(.004+.020*np.sin(np.pi*tj)*(1+.3*W))[:,None]
                Pn[:,j]=lift*(1-e)[...,None] + tight*e if np.ndim(e) else lift*(1-e)+tight*e
            keep=(1-tear)[:,None]*1.25+.18+.10*np.stack([np.interp((f+tj*.6)%6.2832,f,per((21,37),(1,1)),period=6.2832) for tj in t],1)-t[None]>0
            rho=(R0[:,None]*(1-.93*t[None])); uvm=uc+np.stack([rho*np.cos(f)[:,None],-rho*np.sin(f)[:,None]],-1); idx=np.arange(NF*NT).reshape(NF,NT)+k0; a=idx[:,:-1]; b=np.roll(idx,-1,0)[:,:-1]; ok=(keep[:,:-1]&keep[:,1:]&np.roll(keep,-1,0)[:,:-1]&np.roll(keep,-1,0)[:,1:])
            T.append(np.concatenate([np.stack([a[ok],b[ok]+1,b[ok]],1),np.stack([a[ok],a[ok]+1,b[ok]+1],1)])); V.append(Pn.reshape(-1,3)); U.append(uvm.reshape(-1,2)); B.append(np.tile(np.clip((t-.10)/.65,0,1),NF)); C_.append(np.repeat(base,NT,0)); K.append(np.full(NF*NT,ai)); k0+=NF*NT
    V=np.concatenate(V);T=np.concatenate(T); print('COLLAR tris',len(T)); return V,T,np.concatenate(U),np.concatenate(B),np.concatenate(C_),np.concatenate(K)
def hair():
    """wet hair in locks: strands lie over the cape, a few hang loose beside the face. returns v,t,uv,kind(0 cape,1 left,2 right),at"""
    from scipy.spatial import cKDTree
    d=np.load(R+'/work/cape_hi.npz'); cv=d['v'].astype(float); q=d['q']; cn=normals(d['v'],np.concatenate([q[:,:3],q[:,[0,2,3]]])).astype(float); o=cv-[0,-.05,0]; o[:,2]=0; cn*=np.sign((cn*o).sum(1))[:,None]; uv=d['vuv'].astype(float); circ=float(d['circ']); tr=cKDTree(uv); g=np.random.default_rng(77)
    V=[];T=[];U=[];K=[];AT=[]; k0=0; NS=17
    cr=np.load(R+'/work/posed.npz')['cranium|v']; cy=float((cr[:,1].min()+cr[:,1].max())/2)-.012
    def strand(C,N_,w,kind,at,rnd):
        nonlocal k0
        n=len(C); tn=np.gradient(C,axis=0); tn/=np.maximum(np.linalg.norm(tn,axis=1),1e-9)[:,None]; sd=np.cross(tn,N_); sd/=np.maximum(np.linalg.norm(sd,axis=1),1e-9)[:,None]; a=g.uniform(-.7,.7); nn=N_*np.cos(a)-sd*np.sin(a); sd=sd*np.cos(a)+N_*np.sin(a); s=np.linspace(0,1,n); W=(w*np.minimum(1,(1.02-s)*3.2)**.8)[:,None]
        V.append(np.stack([C-sd*W,C+sd*W],1).reshape(-1,3)); a=np.arange(n-1)*2+k0; T.append(np.concatenate([np.stack([a,a+1,a+3],1),np.stack([a,a+3,a+2],1)])); U.append(np.stack([np.repeat(s,2),np.tile([rnd,rnd+.004],n)],1)); K.append(np.full(2*n,kind)); AT.append(np.repeat(at,2,0)); k0+=2*n
    def sm(X,k):
        for _ in range(k): X[1:-1]=X[1:-1]*.4+(X[:-2]+X[2:])*.3
        return X
    # locks over the cape: thickest beside the face, thinner over the back
    u=np.r_[g.beta(1.1,3.2,95)*.5,1-g.beta(1.1,3.2,95)*.5,g.uniform(.12,.88,70)]
    for j,u0 in enumerate(u):
        L=float(np.clip(g.lognormal(-.45,.42),.22,1.25)); s=np.linspace(0,1,NS); l=.035+g.uniform(0,.03)+s*L; du=np.cumsum(g.normal(0,.0042,NS)); du-=du[0]; du+=g.normal(0,.03)*s**2; uu=np.clip(u0+du,.004,.996)
        i=tr.query(np.c_[uu*circ,l],k=6)[1]; far=np.linalg.norm(uv[i[:,0]]-np.c_[uu*circ,l],axis=1)>.045
        if far.any(): cut=int(np.argmax(far)); 
        else: cut=NS
        if cut<7: continue
        P=cv[i].mean(1); N_=cn[i].mean(1); N_/=np.linalg.norm(N_,axis=1)[:,None]; P=P+N_*.013; P=sm(P[:cut].copy(),5); N_=N_[:cut]; at=cv[i[:cut,0]]
        if cut<NS: s=np.linspace(0,1,cut)
        rnd=g.random()*.9; m=int(g.integers(11,20)); sp=g.uniform(.008,.022); sdv=np.cross(np.gradient(P,axis=0),N_); sdv/=np.maximum(np.linalg.norm(sdv,axis=1),1e-9)[:,None]
        hit=np.zeros(cut,bool)
        for n_a,s_a in COL.items():
            X_,r_=_arm(n_a); z_=np.linspace(0,.42,24); D_=np.linalg.norm(P[:,None]-X_(z_)[None],axis=2); hit|=(D_<r_(z_)*1.22+.006).any(1)
        if hit.any():
            cut=int(hit.argmax())
            if cut<7: continue
            P=P[:cut]; N_=N_[:cut]; at=at[:cut]; s=np.linspace(0,1,cut); sdv=sdv[:cut]
        for q_ in range(m):
            e=g.normal(0,1,2); prof=(.35+.65*np.sin(np.pi*np.clip(s*.8+.12,0,1)))*(1-.80*s**2); wob=np.sin(s*g.uniform(4,11)+g.uniform(0,6))*.0035*s; C=P+sdv*(e[0]*sp*prof+wob)[:,None]+N_*(np.abs(e[1])*.006*prof+.003*np.sin(s*7+q_))[:,None]; n_=max(6,int(cut*g.uniform(.62,1.0))); strand(C[:n_],N_[:n_],g.uniform(.0006,.0014),0,at[:n_],rnd+g.random()*.06)
    # loose locks from under the front of the crown, beside and across the face: thin, wavy, clumped into points
    for deg,L,off,m in((-46,.86,.0,20),(-41,.74,.004,20),(-36,.60,.006,16),(-31,.47,.008,11),(-25,.30,.010,6),(-17,.17,.012,4),(62,.92,.052,24),(54,.98,.048,26),(47,.84,.040,22),(-54,.94,.050,22),(44,.80,.0,20),(41,.68,.004,14),(35,.50,.006,5),(29,.33,.010,4),(18,.24,.012,4),(6,.13,.012,3)):
        a=math.radians(deg); dr=np.array([math.sin(a),-math.cos(a),0]); b=np.array([math.sin(a)*.170,cy-.004-math.cos(a)*.222,2.318]); s=np.linspace(0,1,NS); w1,w2,w3=g.uniform(0,6,3); rnd=g.random()*.9; sdv=np.cross([0,0,-1.],dr)
        P=b+dr*((off*np.clip(s*5,0,1)**.7 if off>.03 else off)+.030*np.clip(s*6,0,1)*np.clip(L*3,0,1)+.012*np.sin(s*6+w3)*s)[:,None]+sdv*(.020*np.sin(s*4.5+w1)*s+.006*np.sin(s*13+w2)*s)[:,None]+np.array([0,0,-1.])*(L*s)[:,None]; N_=np.tile(dr,(NS,1))
        for q_ in range(m):
            e=g.normal(0,1,2); split=g.random()<.22; prof=(.35+.65*np.sin(np.pi*np.clip(s*.85+.08,0,1)))*(1-(.35 if split else .90)*s**1.3); C=P+sdv*(e[0]*(.0085 if not split else .017)*prof+np.sin(s*g.uniform(5,14)+g.uniform(0,6))*.0032*s)[:,None]+dr*(e[1]*.0055*prof)[:,None]; n_=max(7,int(NS*g.uniform(.55,1))); strand(C[:n_],N_[:n_],g.uniform(.00045,.0010),1 if deg<0 else 2,C[:n_],rnd+g.random()*.06)
    # matted scalp inside the crown: from the whorl outwards and down to the band, stuck together in clumps
    sk=np.load(R+'/work/skin_low.npz')['v'].astype(float); c=np.array([0,cy,2.27]); h=sk[(sk[:,2]>2.285)&(np.abs(sk[:,0])<.2)]-c; hr=np.linalg.norm(h,axis=1); ht=cKDTree(h/hr[:,None]); n2=12; s=np.linspace(0,1,n2)
    for j in range(125):
        a0=g.uniform(0,2*np.pi); st=g.uniform(0,.30) if g.random()<.7 else g.uniform(.2,.7); rnd=g.random()*.9; bend=g.normal(0,.30); m=int(g.integers(9,15))
        for q_ in range(m):
            aa=a0+g.normal(0,.085)*(1-.55*s)+bend*s+.05*np.sin(s*g.uniform(4,9)+g.uniform(0,6)); th=st+g.uniform(-.04,.04)+(1.22-st)*s; dr=np.stack([np.sin(th)*np.cos(aa),np.sin(th)*np.sin(aa),np.cos(th)],1)
            di,ii=ht.query(dr,k=5); w_=1/(di+.02); r=(hr[ii]*w_).sum(1)/w_.sum(1); C=c+dr*(r+.004+np.abs(g.normal(0,.0035))+.004*np.sin(np.pi*s))[:,None]; strand(C,dr,g.uniform(.0009,.0019),3,C,rnd+g.random()*.06)
    print('HAIR strands',len(V),'tris',sum(map(len,T))); return np.concatenate(V).astype(np.float32),np.concatenate(T),np.concatenate(U).astype(np.float32),np.concatenate(K),np.concatenate(AT)
def obj(name,v,t,u,mat):
    o=to_obj(name,v,t); y=o.data.uv_layers.new(name='uv'); u=np.c_[u[:,0],1-u[:,1]]; y.data.foreach_set('uv',u[np.asarray(t).ravel()].astype(np.float32).ravel()); o.data.materials.append(mat); return o
def add(o):
    import mats,bpy; g=mats.G('trim'); im=lambda n,c:(lambda x:(setattr(x,'image',bpy.data.images.load(R+'/tex/'+n,check_existing=True)),setattr(x.image.colorspace_settings,'name','sRGB' if c else 'Non-Color'),x.outputs[0])[2])(g.n('ShaderNodeTexImage')); s=g.n('ShaderNodeSeparateColor'); g.set(s.inputs[0],im('trim_orm.png',0)); nm=g.n('ShaderNodeNormalMap'); g.set(nm.inputs[1],im('trim_nrm.png',0)); m=g.finish(im('trim_col.png',1),s.outputs[1],0.,nm.outputs[0])
    o['net']=obj('net',*net(),m); k=kelp(); o['kelp']=obj('kelp',*k[:3],m); o['rope']=obj('rope',*rope(),m)
    for n in('cape','gown'):
        d=np.load(R+f'/work/{n}_thr.npz'); o['thr_'+n]=obj('thr_'+n,d['v'],d['t'],d['uv'],m)
    print('TRIM tris',len(o['net'].data.polygons),len(o['kelp'].data.polygons),len(o['rope'].data.polygons),len(o['thr_cape'].data.polygons)+len(o['thr_gown'].data.polygons))
