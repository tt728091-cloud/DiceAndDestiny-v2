import sys; sys.path.insert(0,'tools'); from ras import *; from PIL import Image
d=np.load(sys.argv[1]); k=d.files; v=d[[x for x in k if x[0]=='v'][0]].astype(float); f=d[[x for x in k if x[0]=='f'][0]]
A=[tuple(map(float,a.split(','))) for a in sys.argv[3:]] or [(0,0),(90,0),(180,0),(270,0),(0,90)]
Image.fromarray(np.hstack([look(v,f,*a) for a in A])).save(sys.argv[2])
