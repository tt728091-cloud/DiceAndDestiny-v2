"""restcheck.py [creature ...] : how far the rest move (idle) turns a bone away from the drawn pose. Rest must look like the drawing: above 12 degrees it says so"""
import numpy as np,glob,os,sys
L=sys.argv[1:] or sorted(d.split('/')[-3] for d in glob.glob('/Users/daddymere/games/drawing-to-3d-tools/creatures/*/work/moves.npz'))
for c in L:
    d=f'/Users/daddymere/games/drawing-to-3d-tools/creatures/{c}/work/'
    try: m=np.load(d+'moves.npz'); r=np.load(d+'rig.npz'); R=m['idle_R']; P=m['idle_P']
    except Exception as e: print(c,'?',e); continue
    a=np.degrees(np.arccos(np.clip((np.trace(R,axis1=2,axis2=3)-1)/2,-1,1))).min(0); s=np.linalg.norm(P-r['head'],axis=2).min(0); n=list(r['names']); w=np.bincount(r['I'][:,0],minlength=len(n)); q=[(round(float(a[i])),n[i],int(w[i])) for i in np.argsort(-a) if a[i]>12 and w[i]>40]
    print('%-18s least turn of any bone while resting: %3d degrees%s'%(c,a[w>40].max(),('   NOT AS DRAWN: '+', '.join(f'{x[1]} {x[0]}' for x in q[:10])) if q else ''))
