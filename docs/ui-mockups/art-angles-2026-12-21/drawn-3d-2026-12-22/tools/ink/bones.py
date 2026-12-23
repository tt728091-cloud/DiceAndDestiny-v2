"""Free skeleton bent into the same pose; hands rebuilt around the cane."""
from fig import *; import json, glob
J0=json.load(open(RW+'skel.json')); org=lambda k:np.array(J0[k]['org']); me=lambda k:load(RW+'sk_'+k+'.npz'); O={}
sz=PchipInterpolator(A(.45,.85,.922,1.10,1.28,1.423,1.50,1.60,1.757),A(.42,.83,.90,1.06,1.215,1.335,1.40,1.50,1.665))
def tr(p,dy=.008): return trunk(np.c_[p[:,0],p[:,1]+dy,sz(p[:,2])])
mir=lambda k:k[:-1]+'R'
CT,CB=A(.125,-.40,1.168),A(.065,-.425,0.)
def rot(ax,deg):
    ax=unit(ax); a=np.radians(deg); K=A([0,-ax[2],ax[1]],[ax[2],0,-ax[0]],[-ax[1],ax[0],0]); return np.eye(3)+np.sin(a)*K+(1-np.cos(a))*K@K
HAND=dict(L=dict(X=A(-.16,-.62,-.72),P=A(-.15,.62,-.66),curl=dict(index=(12,24,14),middle=(14,28,18),ring=(20,34,22),little=(26,38,26),thumb=(0,12,14)),splay=dict(index=10,middle=2,ring=-7,little=-17),th=(.62,.30,.72)),
          R=dict(X=A(.20,-.62,-.70),P=A(.90,-.02,.26),curl=dict(index=(44,58,34),middle=(48,60,36),ring=(50,62,38),little=(52,64,40),thumb=(0,16,22)),splay=dict(index=7,middle=2,ring=-4,little=-10),th=(.55,.75,.30)))
JT=dict(T); FJ={}
def skull(O):
    v,t=load(RW+'sk_skull.npz'); from scipy.sparse.csgraph import connected_components
    import trimesh; m=trimesh.Trimesh(v,t,process=True); v,t=np.array(m.vertices),np.array(m.faces); n=len(v); L=lap(n,t); c,l=connected_components(L); z=np.array([v[l==i][:,2].mean() for i in range(c)])
    low=np.isin(l,[i for i in range(c) if i==1 or (i>1 and z[i]<=1.589)]); print('skull parts',c,low.sum(),n); tm=A(0,-.056,1.628); q=(v-tm)@rot((1,0,0),24).T+tm+A(0,-.002,-.006); v[low]=q[low]
    c0=A(0,-.05,1.65); v=c0+(v-c0)*.93; f=low[t[:,0]]
    for k,s in(('cranium',~f),('jaw',f)): u,i=np.unique(t[s],return_inverse=True); O[k]=(tr(v[u]),i.reshape(-1,3))
    O.pop('skull',None)
def main():
    for p in glob.glob(RW+'sk_*.npz'):
        k=os.path.basename(p)[3:-4]; v,t=load(p)
        if k.startswith(('spine','ripcage','sacral','coccygeal','hip')): O[k]=(tr(v),t)
    skull(O)
    for sd in 'LR':
        m=A(1,1,1) if sd=='L' else M; Lb=limb(SJ,sd)
        def add(k,f): v,t=me(k+'.L'); O[k+'.'+sd]=(f(v*m),t if sd=='L' else t[:,::-1])
        for k,f,r in(('arm_humerus','arm',1.55),('arm_radius','fore',1.45),('arm_ulna','fore',1.45),('leg_femur','thigh',1.45),('leg_tibula','shin',1.45),('leg_fibula','shin',1.45)): add(k,lambda p:Lb[f](p,r))
        v,t=me('leg_patella.L'); c=v.mean(0); a=Lb['thigh']((c*m)[None],1.45)*.5+Lb['shin']((c*m)[None],1.45)*.5; O['leg_patella.'+sd]=(a+(Lb['shin'](v*m,1.75)-Lb['shin']((c*m)[None],1.75)),t if sd=='L' else t[:,::-1])
        # shoulder girdle slides with the arm
        for k in('shoulder_scapula','clavicle'):
            v,t=me(k+'.L'); s0=tr(SJ['S'][None])[0]; d=T['S.'+sd]*m-s0; w=ss(.0,.17,v[:,0])[:,None] if k=='clavicle' else .85*np.ones((len(v),1)); O[k+'.'+sd]=((tr(v)+d*w)*m,t if sd=='L' else t[:,::-1])
        # hand
        H=HAND[sd]; X=unit(H['X']); P=H['P']-X*(H['P']@X); P=unit(P); hs=2.05; W0=SJ['W']; mc=org('proximal.middle.L'); X0=unit(mc-W0); 
        P0=unit(np.cross(org('proximal.index.L')-org('proximal.little.L'),X0)); P0=P0 if P0[0]<0 else -P0; Y0_=np.cross(X0,P0); F0=np.stack([X0,P0,Y0_],1); G=np.stack([X,P,np.cross(X,P)*(1 if sd=='L' else -1)],1)
        h=lambda p:T['W.'+sd]+((p-W0)@F0)*hs@G.T; fl=(lambda t:t) if sd=='L' else (lambda t:t[:,::-1])
        v,t=me('hand_center.L'); O['hand_center.'+sd]=(h(v),fl(t)); FJ[sd]={}
        side=G[:,2]*(1 if (G[:,2]@(h(org('proximal.index.L')[None])[0]-h(org('proximal.little.L')[None])[0]))>0 else -1)  # towards the index finger
        for f in('index','middle','ring','little','thumb'):
            ks=['metacarpal.'+f,'proximal.'+f]+([] if f=='thumb' else ['middle.'+f])+['distal.'+f]; ps=[org(k+'.L') for k in ks]; v,_=me(ks[-1]+'.L'); ps.append(v[np.argmax((v-ps[-1])@unit(ps[-1]-ps[-2]))])
            if f=='thumb': p0=h(ps[0][None])[0]; a,b,c=H['th']; d=unit(X*a+P*b+side*c); q=[p0,p0+d*np.linalg.norm(ps[1]-ps[0])*hs*1.05]; ax=np.cross(d,unit(X*.6+P*.8-side*.3)); cur=H['curl'][f][1:]
            else: q=[h(ps[0][None])[0],h(ps[1][None])[0]]; d=unit(X+side*np.tan(np.radians(H['splay'][f]))); ax=np.cross(d,P); cur=H['curl'][f]
            lx=1.12
            for i,c in enumerate(cur): d=rot(ax,c)@d; q.append(q[-1]+d*np.linalg.norm(ps[i+2]-ps[i+1])*hs*lx)
            for i,k in enumerate(ks):
                v,t=me(k+'.L'); po=P0 if f!='thumb' else unit(np.cross(ps[1]-ps[0],A(0,0,1))); pn=P if f!='thumb' else unit(np.cross(q[1]-q[0],side))
                g=seg(v,ps[i],ps[i+1],po,q[i],q[i+1],pn,hs*(.92 if i==0 else .98)); O[k+'.'+sd]=(g,t)
            FJ[sd][f]=np.array(q)
    np.savez(W+'bones.npz',**{k+'|v':v.astype(np.float32) for k,(v,t) in O.items()},**{k+'|t':t.astype(np.int32) for k,(v,t) in O.items()})
    json.dump(dict(T={k:v.tolist() for k,v in T.items()},F={s:{f:q.tolist() for f,q in d.items()} for s,d in FJ.items()},CT=CT.tolist(),CB=CB.tolist()),open(W+'joints.json','w'))
if __name__=='__main__':
    main(); b=join([O[k] for k in O]); d=np.load(W+'body1.npz'); bv,bt=d['v'],d['t']
    import trimesh as tm; c=tm.creation.cylinder(.028,segment=[CB,CT]); cv=(np.array(c.vertices),np.array(c.faces))
    al=join([b,cv]); mix=join([(bv,bt),b,cv]); col=np.r_[np.ones((len(bv),3))*.55,np.tile(A(.95,.8,.4),(len(b[0])+len(cv[0]),1))]
    sheet([view(*al,90,8,2.6,(0,-.15,1.15)),view(*al,30,8,2.6,(0,-.15,1.15)),view(*mix,90,8,2.6,(0,-.15,1.15),col=col),view(*mix,200,8,2.6,(0,-.15,1.15),col=col)],R+'/shot/b1.png')
    sheet([view(*al,y,p,.62,(0,-.42,1.0),700,700) for y,p in((90,8),(30,8),(-40,8),(180,0))],R+'/shot/b2.png')
