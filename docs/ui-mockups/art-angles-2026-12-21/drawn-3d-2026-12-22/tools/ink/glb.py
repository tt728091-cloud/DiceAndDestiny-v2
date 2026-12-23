"""Write a light skinned model and its moves as a .glb (plain Python, no add-ons). Blender axes -> glTF (x,z,-y)."""
from k import *; import json,struct
def quat(M):
    from scipy.spatial.transform import Rotation as Q
    s=M.shape[:-2]; q=Q.from_matrix(M.reshape(-1,3,3)).as_quat().reshape(s+(4,)); f=np.ones(s); d=(q[1:]*q[:-1]).sum(-1); f[1:]=np.cumprod(np.where(d<0,-1,1),0); return q*f[...,None]
C=A([1,0,0],[0,0,1],[0,-1,0])
def write(path,surfs,bones,par,head,anims,fps):
    """surfs: name -> v,n,uv,uv2,I,W,t ; anims: name -> (R world delta [F,B,3,3], P head [F,B,3], S [F,B] or None)"""
    B=bytearray(); BV=[]; AC=[]
    def acc(a,ct,ty,tgt=None,mm=False):
        a=np.ascontiguousarray(a); 
        while len(B)%4: B.append(0)
        BV.append(dict(buffer=0,byteOffset=len(B),byteLength=a.nbytes,**({'target':tgt} if tgt else {}))); B.extend(a.tobytes()); d=dict(bufferView=len(BV)-1,componentType=ct,count=len(a),type=ty)
        if mm: d['min']=np.atleast_1d(a.min(0)).tolist(); d['max']=np.atleast_1d(a.max(0)).tolist()
        AC.append(d); return len(AC)-1
    F=np.float32; pr=[]
    for n,s in surfs.items():
        at=dict(POSITION=acc((s['v']@C.T).astype(F),5126,'VEC3',34962,True),NORMAL=acc((s['n']@C.T).astype(F),5126,'VEC3',34962),TEXCOORD_0=acc(s['uv'].astype(F),5126,'VEC2',34962),TEXCOORD_1=acc(s['uv2'].astype(F),5126,'VEC2',34962),JOINTS_0=acc(s['I'].astype(np.uint8 if len(bones)<256 else np.uint16),5121 if len(bones)<256 else 5123,'VEC4',34962)); w=s['W']/np.maximum(s['W'].sum(1,keepdims=True),1e-9); at['WEIGHTS_0']=acc(w.astype(F),5126,'VEC4',34962); big=len(s['v'])>65535; pr.append(dict(attributes=at,indices=acc(s['t'].astype(np.uint32 if big else np.uint16).ravel(),5125 if big else 5123,'SCALAR',34963),material=len(pr)))
    nb=len(bones); h=head@C.T; nodes=[]
    for i,b in enumerate(bones): nodes.append(dict(name=str(b).replace('.','_'),translation=(h[i]-(h[par[i]] if par[i]>=0 else 0)).tolist(),children=[int(j) for j in range(nb) if par[j]==i])); 
    for x in nodes:
        if not x['children']: x.pop('children')
    ib=np.tile(np.eye(4,dtype=F),(nb,1,1)); ib[:,3,:3]=-h; roots=[i for i in range(nb) if par[i]<0]; nodes.append(dict(name='Body',mesh=0,skin=0)); nodes.append(dict(name='Rig',children=roots+[nb])); AN=[]
    for n,(Rw,P,S) in anims.items():
        Fr=len(Rw); G=np.einsum('ij,fbjk,lk->fbil',C,Rw,C); p=P@C.T; t=acc((np.arange(Fr)/fps).astype(F),5126,'SCALAR',None,True); sm=[];ch=[]; pa=np.maximum(par,0); ro=(np.array(par)<0); GP=np.where(ro[None,:,None,None],np.eye(3),G[:,pa]); PP=np.where(ro[None,:,None],0.,p[:,pa]); q=quat(np.einsum('fbji,fbjk->fbik',GP,G)); l=np.einsum('fbji,fbj->fbi',GP,p-PP); rest=h-np.where(ro[:,None],0,h[pa])
        def put(b,path,a,ty):
            if np.abs(a-a[:1]).max()<1e-5: a=a[:1]; tt=acc(np.zeros(1,F),5126,'SCALAR',None,True)
            else: tt=t
            sm.append(dict(input=tt,output=acc(a.astype(F),5126,ty),interpolation='LINEAR')); ch.append(dict(sampler=len(sm)-1,target=dict(node=b,path=path)))
        for b in range(nb):
            put(b,'rotation',q[:,b],'VEC4')
            if np.abs(l[:,b]-rest[b]).max()>.0015: put(b,'translation',l[:,b],'VEC3')
            if S is not None and np.abs(S[:,b]-1).max()>1e-3: put(b,'scale',np.repeat(S[:,b,None],3,1),'VEC3')
        AN.append(dict(name=n,samplers=sm,channels=ch))
    ibm=acc(ib,5126,'MAT4'); J=dict(asset=dict(version='2.0',generator='drawn-3d'),scene=0,scenes=[dict(nodes=[nb+1])],nodes=nodes,meshes=[dict(name='Body',primitives=pr)],materials=[dict(name=n,doubleSided=n!='solid') for n in surfs],skins=[dict(joints=list(range(nb)),inverseBindMatrices=ibm)],animations=AN,accessors=AC,bufferViews=BV,buffers=[dict(byteLength=len(B))])
    j=json.dumps(J,separators=(',',':')).encode(); j+=b' '*(-len(j)%4); 
    while len(B)%4: B.append(0)
    open(path,'wb').write(struct.pack('<III',0x46546C67,2,28+len(j)+len(B))+struct.pack('<II',len(j),0x4E4F534A)+j+struct.pack('<II',len(B),0x004E4942)+bytes(B)); print(os.path.basename(path),'%.2f MB'%(os.path.getsize(path)/1e6))
def weld(v,t,uv,r,I,Wt,n):
    """corner uvs -> vertices"""
    c=t.ravel(); k=np.c_[c,np.round(uv.reshape(-1,2)*65536).astype(int)]; u,ix,inv=np.unique(k,axis=0,return_index=True,return_inverse=True); q=c[ix]; return dict(v=v[q],n=n[q],uv=uv.reshape(-1,2)[ix],uv2=np.c_[(r[q]+.5)/32,np.zeros(len(q))],I=I[q],W=Wt[q],t=inv.reshape(-1,3))
