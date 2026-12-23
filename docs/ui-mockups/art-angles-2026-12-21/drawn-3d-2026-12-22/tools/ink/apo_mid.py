"""What the pen must know about the giant's real sculpt. -> work/apo_mid.npz"""
from pen import *; import fast_simplification as fs; LG=np.load(W+'apo_light.npz'); H=np.load(W+'apo_hi.npz'); v,t=H['v'].astype(float),H['t'].astype(int); OUT=[]
def lines(v,t,it):
    L=lap(len(v),t); r=[]; x=v.copy(); n=vnorm(v,t); prev=v
    for k in it: x=smooth(x,L,k,.6); d=((x-prev)*n).sum(1); prev=x; r.append(d/(np.std(d)+1e-9))
    return np.stack(r,1)
c=lines(v,t,(3,24)); a,b=fs.simplify(v.astype(np.float32),t.astype(np.int32),target_count=170000,agg=3); a,b=np.asarray(a,float),np.asarray(b,int); j=cKDTree(v).query(a)[1]; OUT.append(dict(v=a,t=b,n=vnorm(a,b),r=np.full(len(a),0),pr=H['flow'][j].astype(float),hv=v,hc=c)); say('skin',len(a))
T=LG['t'][:int(LG['nsolid'])]; m=LG['r'][T[:,0]]==3; q=trimesh.Trimesh(LG['v'],T[m],process=False); 
for _ in range(2): q=q.subdivide()
q.merge_vertices(); a,b=np.array(q.vertices),np.array(q.faces); ax=A(.06,.025,1.168); ax/=np.linalg.norm(ax); C0=A(.065,-.425,0); r=a-C0; r-=ax*(r@ax)[:,None]; pr=np.cross(ax,r); pr/=np.maximum(np.linalg.norm(pr,axis=1),1e-9)[:,None]; c=lines(a,b,(1,3)); OUT.append(dict(v=a,t=b,n=vnorm(a,b),r=np.full(len(a),3),pr=pr,hv=a,hc=c)); say('cane',len(a))
circ,lm=float(LG['circ']),float(LG['lm']); st=.008; x,z=np.arange(-.02,circ+.02,st),np.arange(-.02,lm+.02,st); X,Z=np.meshgrid(x,z,indexing='ij'); v=np.c_[X.ravel(),np.zeros(X.size),-Z.ravel()]; i=np.arange(X.size).reshape(X.shape); p,q_,r_,s=i[:-1,:-1].ravel(),i[1:,:-1].ravel(),i[1:,1:].ravel(),i[:-1,1:].ravel(); t=np.r_[np.c_[p,q_,r_],np.c_[p,r_,s]]; w=.10*np.sin(X*9+np.sin(Z*4+X*5)*1.3)+.07*np.sin(X*23+Z*6); f=np.sin(X*2*np.pi/circ*13+Z*2.7)+.6*np.sin(X*2*np.pi/circ*29+Z*3); pr=np.c_[w.ravel(),np.zeros(X.size),-np.ones(X.size)]; OUT.append(dict(v=v,t=t,n=np.tile(A(0,-1,0),(len(v),1)),r=np.full(len(v),13),pr=pr/np.linalg.norm(pr,axis=1)[:,None],hv=v,hc=np.c_[0*f.ravel(),-f.ravel()*.9*np.clip(Z.ravel()/.25,0.2,1)]))
o={}; o['v'],o['t']=join([(x['v'],x['t']) for x in OUT]); [o.__setitem__(k,np.concatenate([x[k] for x in OUT])) for k in('n','r','pr')]; o['hv']=np.concatenate([x['hv'] for x in OUT]).astype(np.float32); o['hc']=np.concatenate([x['hc'] for x in OUT]).astype(np.float32); o['hr']=np.concatenate([np.full(len(x['hv']),x['r'][0]) for x in OUT]).astype(np.int8); np.savez(W+'apo_mid.npz',**o); say('mid',len(o['v']))
