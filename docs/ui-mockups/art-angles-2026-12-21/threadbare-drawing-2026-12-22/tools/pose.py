"""stretch the chosen rough into a longer, more starved figure and rough in needle, thread and hoof"""
import os,json,numpy as np,cv2; from PIL import Image; from scipy.interpolate import RBFInterpolator; D=os.environ['O']+'/rot/'
a=np.asarray(Image.open(D+'c/H2.png').convert('L')).copy()
cv2.fillPoly(a,[np.array([(992,268),(1034,280),(1205,50),(1185,35)])],0)                     # old needle
m=np.zeros_like(a); cv2.polylines(m,[np.array([(700,499),(740,501),(800,495),(850,487),(890,470),(920,440),(950,385),(975,365)])],False,255,9); a=cv2.inpaint(a,m,5,cv2.INPAINT_TELEA)
W,H=1344,1440; k=1.12; T=lambda x,y,dx=0,dy=0:((x,y),(x+20+dx,y*k+118+dy))
P=[T(0,0,0,-60),T(1215,0,60,-60),T(0,1215),T(1215,1215,40,0),T(0,600),T(1215,600,50,-40)]
P+=[T(x,y,8,-72) for x,y in [(430,65),(760,75),(545,200),(705,330),(620,120),(650,370),(690,220)]]        # head up: longer neck
P+=[T(x,y) for x,y in [(300,290),(270,400),(560,425),(740,440),(600,560),(170,600),(400,700),(280,700),(700,760),(960,840)]]
P+=[T(x,y,dx,dy) for x,y,dx,dy in [(870,630,5,0),(830,600,5,0),(905,480,5,-52),(850,490,12,-40),(945,470,-8,-60),(985,270,25,-118),(1038,350,25,-112),(960,390,25,-104)]]     # raised forearm longer and thinner
P+=[T(x,y,dx,0) for x,y,dx in [(470,900,-38),(380,800,-12),(850,900,10),(760,920,14),(180,1130,-6),(500,1115,0),(1065,1115,30),(690,1080,0)]]                    # thinner thighs
s=np.array([p[0] for p in P],float); d=np.array([p[1] for p in P],float); f=RBFInterpolator(d,s-d,kernel='thin_plate_spline',smoothing=1)
gy,gx=np.mgrid[0:H:8,0:W:8]; q=np.c_[gx.ravel(),gy.ravel()].astype(float); v=(f(q)).reshape(*gx.shape,2).astype(np.float32); v=cv2.resize(v,(W+0,H),interpolation=cv2.INTER_LINEAR); Y,X=np.mgrid[0:H,0:W].astype(np.float32)
o=cv2.remap(a,X+v[...,0],Y+v[...,1],cv2.INTER_CUBIC,borderValue=0)
# needle (bone, tapered, with an eye), taut thread, little deer leg with hoof
c=np.array([1040.,366.]); u=np.array([.75,-.66]); u/=np.hypot(*u); n=np.array([-u[1],u[0]])
def seg(t0,t1,w0,w1,val): cv2.fillPoly(o,[np.array([c+u*t0+n*w0,c+u*t1+n*w1,c+u*t1-n*w1,c+u*t0-n*w0]).astype(np.int32)],val,cv2.LINE_AA)
seg(48,330,8,1,235); seg(-48,-150,8,9,235); cv2.circle(o,tuple((c-u*150).astype(int)),9,235,-1,cv2.LINE_AA); seg(-122,-148,3,3,0)
e=(c-u*136); cv2.line(o,tuple(e.astype(int)),(690,672),245,3,cv2.LINE_AA)
L=np.array([(640,868),(676,862),(684,940),(680,985),(692,1040),(676,1046),(660,985),(658,940)]); cv2.fillPoly(o,[L],205,cv2.LINE_AA); cv2.fillPoly(o,[np.array([(674,1040),(694,1036),(702,1078),(688,1082),(684,1062),(680,1083),(668,1078)])],60,cv2.LINE_AA); cv2.polylines(o,[np.array([(674,1040),(694,1036),(702,1078),(688,1082),(684,1062),(680,1083),(668,1078)])],True,220,2,cv2.LINE_AA)
Image.fromarray(o).convert('RGB').save(D+'base.png')
S=" Masterly fine white pen crosshatching on absolute empty black, antique engraving, chalk white and old bone, deep black shadows. Black and white only. Sombre dark fantasy horror, deeply disturbing. Pure black background, no floor, no text."
A="Redraw this picture as one finished pen drawing, same composition, same pose, same places and sizes. A starved, very long-limbed monster sits on its haunches and quietly sews a fresh hide onto its own bare ribs. It wears the cut-off face of a gentle young deer as a mask, laced around the edge to its own raw head and long stringy neck with crude thick stitches; pale round eyes look out at us. Its raised thin hand holds one big sharp bone needle with an eye, and one single taut white thread runs straight from the needle's eye down to the seam under its other hand. The fresh pale hide still has the deer's thin foreleg and small hoof dangling from it. Its limbs are thin sinew and bone, not muscular. "
B="On its other arm the old furry skin has slipped off the forearm and hangs empty and flat from the elbow like a pulled-down sleeve. The patches of hide on its body are different beasts, shaggy fur, lizard scales, bird skin, joined by thick crude stitches; those on its belly and legs are rotten black, full of holes, peeling off in strips that hang by their threads."
json.dump([dict(id=f'u{s}',w=W,h=H,seed=s,refs=[D+'base.png'],prompt=A+B+S) for s in (1,2,3,4,5)],open(D+'d.json','w'))
