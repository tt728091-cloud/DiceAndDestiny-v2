"""depth.py : front and back depth of the body on a coarse grid of the drawing (front/back), to place bones"""
from k import *
b=np.load('work/body.npz'); v=b['v']; uv,_=proj(v); st=int(sys.argv[1]) if len(sys.argv)>1 else 120; X=range(int(uv[:,0].min())//st*st,int(uv[:,0].max())+1,st); print('  y\\x '+' '.join('%9d'%(x+st//2) for x in X))
for y in range(int(uv[:,1].min())//st*st,int(uv[:,1].max())+1,st):
    r=[]
    for x in X: q=v[(uv[:,0]>=x)&(uv[:,0]<x+st)&(uv[:,1]>=y)&(uv[:,1]<y+st),2]; r.append('         ' if len(q)<4 else '%4.2f/%4.2f'%(q.max(),q.min()) if q.min()>=0 else '%4.2f/%4.1f'%(q.max(),q.min()))
    print('%5d '%(y+st//2)+' '.join('%9s'%q for q in r))
