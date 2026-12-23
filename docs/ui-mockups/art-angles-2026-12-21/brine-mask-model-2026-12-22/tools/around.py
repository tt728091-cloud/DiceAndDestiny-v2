import sys; sys.path.insert(0,'tools'); from ras import *; from PIL import Image
d=np.load(sys.argv[1]); v=d['v'].astype(float); f=d['f']; Image.fromarray(np.vstack([np.hstack([look(v,f,a,b,700,600) for a,b in ((0,2),(-45,5),(-90,5),(-135,5))]),np.hstack([look(v,f,a,b,700,600) for a,b in ((180,5),(135,5),(90,5),(45,5))])])).save(sys.argv[2])
