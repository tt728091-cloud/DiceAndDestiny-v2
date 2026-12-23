"""Skin stretched over the bones: gaunt body + bones -> one solid (runs in Blender)."""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from sdf import *; import time; T0=time.time(); W=R+'/work/'; X=.0042
b=np.load(W+'body1.npz'); bv,bt=b['v'].astype(np.float32),b['t'].astype(np.int32); bn=np.load(W+'bones.npz'); K=[k[:-2] for k in bn.files if k.endswith('|v')]; g=lambda f:[(bn[k+'|v'],bn[k+'|t']) for k in K if f(k)]
hand=lambda k:k.startswith(('hand','metacarpal')) or k.rsplit('.',1)[0] in [a+'.'+f for a in('proximal','middle','distal') for f in('index','middle','ring','little','thumb')]
body=offset(bv,bt,.0012,X); body=opening(*body,.0075,X); body=close(*body,.016,.0,X); print('body',len(body[1]),time.time()-T0,flush=True)
np.savez(W+'sk_a.npz',v=body[0],t=body[1])
bones=union(g(lambda k:not hand(k) and k not in('cranium','jaw')),X); bones=offset(*bones,.0055,X)
head=offset(*union(g(lambda k:k in('cranium','jaw')),.003),.0035,.003)
hands=close(*union(g(hand),.003),.024,.0075,.003); print('hands',len(hands[1]),flush=True)
np.savez(W+'sk_b.npz',**{a+c:x for a,m in(('body',body),('bones',bones),('head',head),('hands',hands)) for c,x in zip('vt',m)}); print('done',time.time()-T0)
