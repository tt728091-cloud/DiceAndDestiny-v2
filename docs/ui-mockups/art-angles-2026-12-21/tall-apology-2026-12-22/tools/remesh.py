import sys,os; S=os.environ['S']; sys.path.insert(0,S+'/ink/tools'); from sdf import *
a=sys.argv[-6:]; i,o,r,off,vox,_=a; r,off,vox=map(float,(r,off,vox)); d=np.load(i); v,f=d['v'].astype(np.float32),d['f'].astype(np.int32); v,f=close(v,f,r,off,vox); np.savez(o,v=v,f=f); print('remesh',len(v),len(f))
