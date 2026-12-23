import numpy as np, trimesh
f=np.load('work/flesh.npz'); c=f['eye'].astype(float)+[0,.0205,-.003]; s=trimesh.creation.icosphere(5,1.); V=[];T=[];G=[]
for sg,gz in((1,(.10,-1,-.16)),(-1,(-.05,-1,.1))):
    d=np.array(gz)/np.linalg.norm(gz); a=s.vertices@d; r=.0240*(1+.045*np.exp(-((1-a)/.10)**2)); T.append(s.faces+len(s.vertices)*len(V)); V.append(s.vertices*r[:,None]+c*[sg,1,1]); G.append(a)
np.savez('work/eyes.npz',v=np.concatenate(V).astype(np.float32),t=np.concatenate(T).astype(np.int32),gaze=np.concatenate(G).astype(np.float32)); print('eyes',c)
