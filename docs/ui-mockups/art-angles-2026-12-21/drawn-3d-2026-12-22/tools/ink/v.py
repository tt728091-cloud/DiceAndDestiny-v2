import sys; from k import *
n=sys.argv[1]; d=np.load(W+n+'.npz'); v,t=d['v'].astype(float),d['t'].astype(np.int64)
L=[tuple(float(x) for x in a.split(',')) for a in sys.argv[3:]]  # yaw,pit,size,x,y,z
sheet([view(v,t,*a[:3],look=a[3:6],ao=True) for a in L],R+'/shot/'+sys.argv[2]+'.png')
