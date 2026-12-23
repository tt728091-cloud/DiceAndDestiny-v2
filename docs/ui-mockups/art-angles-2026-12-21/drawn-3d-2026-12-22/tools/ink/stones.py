"""Light stone pieces for the drawn grid: the board plate, rough blocks, the cracked round slab. Flat faces to shade + a welded copy for the outline."""
import numpy as np,trimesh,sys
OUT='../gd5/m/'
def plate(P,top,bot,g,nb=.05,layers=3,rough=.02):
    """P (n,2) outline, counter clockwise from above; rings going down with a broken edge"""
    n=len(P); V=[]; c=P.mean(0)
    for k in range(layers+1):
        t=k/layers; off=g.normal(0,rough,n)*(0 if k==0 else 1); d=(P-c)/np.linalg.norm(P-c,axis=1)[:,None]; y=top+(bot-top)*t+(g.normal(0,nb,n) if k==layers else g.normal(0,rough*.6,n)*(k>0)); Q=P+d*off[:,None]-d*(rough*1.2*t); V.append(np.stack([Q[:,0],y,Q[:,1]],1))
    V=np.concatenate(V); F=[]
    for k in range(layers):
        for i in range(n): a,b=k*n+i,k*n+(i+1)%n; F+= [[a,a+n,b],[b,a+n,b+n]]
    m=len(V); V=np.concatenate([V,[[c[0],top,c[1]]]]); F+=[[m,i,(i+1)%n] for i in range(n)]; F=np.array(F); me=trimesh.Trimesh(V,F,process=False)
    if (me.face_normals[-1][1])<0: me.faces=me.faces[:,::-1]
    # sides must point outward
    fn=me.face_normals; fc=me.triangles_center; o=((fc-[c[0],0,c[1]])*[1,0,1]*fn).sum(1); s=np.abs(fn[:,1])<.6; bad=s&(o<0)
    if bad.sum()>s.sum()/2: f=me.faces.copy(); f[s]=f[s][:,::-1]; me=trimesh.Trimesh(V,f,process=False)
    return me
def save(n,me):
    fl=me.copy(); fl.unmerge_vertices(); s=trimesh.Scene(); s.add_geometry(trimesh.Trimesh(fl.vertices,fl.faces,vertex_normals=fl.vertex_normals,process=False),node_name='face',geom_name='face'); w=trimesh.Trimesh(me.vertices,me.faces,process=True); s.add_geometry(trimesh.Trimesh(w.vertices,w.faces,vertex_normals=w.vertex_normals,process=False),node_name='hull',geom_name='hull'); s.export(OUT+n+'.glb',include_normals=True); print(n,len(me.faces),me.bounds.round(2).tolist())
def rect(w,h,st,g,j):
    a=lambda p,q,n:[np.array(p)+(np.array(q)-p)*t for t in np.arange(n)/n]; nx,nz=max(int(w/st),1),max(int(h/st),1); P=np.array(a([-w/2,-h/2],[w/2,-h/2],nx)+a([w/2,-h/2],[w/2,h/2],nz)+a([w/2,h/2],[-w/2,h/2],nx)+a([-w/2,h/2],[-w/2,-h/2],nz)); return P+g.normal(0,j,P.shape)
g=np.random.default_rng(4); save("board",plate(rect(11,8,.2,g,.010),0,-.46,g,.028,3,.016))
for k in range(4):
    g=np.random.default_rng(20+k); h=[.95,.62,1.25,.5][k]; me=plate(rect(.84,.84,.21,g,.012),h,0,g,0,4,.013); V=me.vertices.copy()
    for _ in range(3): # knock corners off
        n=np.array([g.choice([-1,1])*g.uniform(.5,1),g.uniform(.5,1.3),g.choice([-1,1])*g.uniform(.5,1)]); n/=np.linalg.norm(n); d=(V@n).max()-g.uniform(.03,.11); q=V@n-d; V-=np.maximum(q,0)[:,None]*n
    V[:,1]=np.maximum(V[:,1],0); save('block%d'%k,trimesh.Trimesh(V,me.faces,process=False))
g=np.random.default_rng(7); a=np.linspace(0,2*np.pi,46,endpoint=False)+g.normal(0,.035,46); r=1.0+np.repeat(g.normal(0,.035,23),2)+g.normal(0,.015,46); save('slab',plate(np.stack([np.cos(a)*r,np.sin(a)*r],1),.0,-.17,g,.03,3,.018))
