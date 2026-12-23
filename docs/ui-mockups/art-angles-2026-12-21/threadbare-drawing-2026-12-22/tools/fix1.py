"""hand corrections on the joined drawing (coordinates of a 1400-px-wide picture), then four spots cut out for a redraw"""
import os,json,numpy as np,cv2; from PIL import Image; O=os.environ['O']; D=O+'/rt/'
a=np.asarray(Image.open(D+'final.png').convert('L')).astype(np.float32); H,W=a.shape; k=W/1400; BK=7.
P=lambda p:(np.array(p,float)*k).round().astype(np.int32)
def poly(p,s=1.2): m=np.zeros((H,W),np.float32); cv2.fillPoly(m,[P(p)],1.,cv2.LINE_AA); return cv2.GaussianBlur(m,(0,0),s)
def black(p,s=1.2): global a; m=poly(p,s); a=a*(1-m)+BK*m
def line(p,v,w): cv2.polylines(a,[P(p)],False,float(v),w,cv2.LINE_AA)
# round pupils, a small light in them
for (x,y,r) in ((653.5,320,4.3),): 
    cv2.circle(a,tuple(P((x+1,y))),int(8.2*k),232.,-1,cv2.LINE_AA)
    for t in np.linspace(0,2*np.pi,40,endpoint=False)+np.random.default_rng(4).normal(0,.07,40): c,s_=np.cos(t),np.sin(t); cv2.line(a,tuple(P((x+1+c*5.6,y+s_*5.6))),tuple(P((x+1+c*8,y+s_*8))),95.,1,cv2.LINE_AA)
    cv2.circle(a,tuple(P((x,y))),int(r*k),BK,-1,cv2.LINE_AA); cv2.circle(a,tuple(P((x-1.4,y-1.6))),int(1.1*k),240.,-1,cv2.LINE_AA)
# the supply thread, unbroken from the hand to behind the thigh
rng=np.random.default_rng(2)
q=np.array([(766,905),(765.5,920),(764.5,940),(765.5,960),(769,985),(771,1005),(776,1035),(778.6,1050)],float); t=np.linspace(0,1,40); u=np.linspace(0,1,len(q)); r=np.c_[np.interp(t,u,q[:,0]),np.interp(t,u,q[:,1])]+rng.normal(0,.25,(40,2)); r=cv2.GaussianBlur(r.astype(np.float32),(1,5),1); line(r,BK,9); line(r,215,4)
# specks: over the fist, by the elbow, extra claw
black([(1076,322),(1092,324),(1092,337),(1078,334)]); black([(1098,322),(1114,324),(1110,338),(1098,336)]); black([(1122,1392),(1158,1404),(1156,1416),(1126,1402)]); m=poly([(206,838),(218,838),(218,848),(206,848)],1.5); a=a*(1-m)+np.roll(a,(int(3*k),int(19*k)),(0,1))*m
# stitches that stood out of the arm like spikes
black([(829,640),(850,643),(868,648),(886,664),(897,686),(914,678),(894,640),(862,620),(840,622)],1.2)
m=poly([(832,648),(862,652),(890,680),(900,712),(884,738),(850,735),(815,715),(815,680)],10); a=a*(1-.28*m)
line([(834,649),(818,672),(813,698),(820,716)],BK,8)
for x,y,dx,dy in ((829,656,7,4),(821,667,8,3),(816,680,8,1),(814,693,8,-1),(817,707,8,-3)): line([(x-dx,y-dy),(x+dx,y+dy)],BK,11); line([(x-dx*.9,y-dy*.9),(x+dx*.9,y+dy*.9)],210,5)
# blocky seam below the scale patch: thin split and thin ticks
src=np.roll(a,(int(22*k),int(-14*k)),(0,1)); m=poly([(262,694),(300,706),(318,714),(314,724),(290,728),(262,708)],4); src=np.roll(a,(int(-26*k),int(14*k)),(0,1)); a=a*(1-m)+src*m
line([(262,692),(276,704),(292,711),(312,712)],BK,7)
for x,y in ((266,696),(275,703),(285,708),(295,711),(305,712)): line([(x+2,y-8),(x-3,y+8)],BK,9); line([(x+2,y-7),(x-3,y+7)],215,4)
# claw for the toe beside the spool, copied from its neighbour
c=a[int(1366*k):int(1416*k),int(544*k):int(574*k)].copy(); h,w=c.shape; R=cv2.getRotationMatrix2D((w/2,0),52,.82); R[:,2]+=P((611-544-0,0))*0; big=np.zeros_like(a); 
R[0,2]+=605*k-w/2+6*k; R[1,2]+=1339*k; big=cv2.warpAffine(c,R,(W,H),flags=cv2.INTER_CUBIC,borderValue=BK).clip(BK,255); sp=poly([(596,1364),(640,1352),(700,1330),(760,1300),(780,1440),(580,1440)],1); a=np.maximum(a,big*(1-sp))
# rotten strips darker; the break in the right foot closed with a piece of the same foot
m=poly([(160,868),(255,868),(255,1220),(150,1220)],14); a=a*(1-.33*m)
src=np.roll(a,(int(-6*k),int(44*k)),(0,1)); m=poly([(962,1342),(990,1338),(1032,1345),(1036,1362),(1022,1376),(985,1372),(965,1362)],7); a=np.maximum(a,src*m)
a=np.clip(a,BK,255); Image.fromarray(a.astype(np.uint8)).save(D+'fix1.png')
C=dict(arm=(752,560,270),scale=(205,560,220),toe=(500,1260,215),foot=(880,1235,290)); J=[]; o=json.load(open(D+'orders.json'))
S=dict(arm="It shows a thin bent arm of raw sinew. On the upper arm a patch of smooth pale skin is sewn on with crude thick thread stitches; along the forearm runs a long seam of thread stitches. One taut thin thread crosses the upper left corner. A pointed bony elbow.",
scale="It shows an upper arm: a patch of dark lizard scales sewn into shaggy white fur and smooth skin with small crude thread stitches.",
toe="It shows a bony toe with a curved black claw at its end on the left, a second toe with a curved claw, and next to them a spool of thread wound on an old bone. Thin threads hang from above. Everything else is empty black.",
foot="It shows one long bony foot stripped to sinew and bone. Its long thin toes run unbroken to the right and end in curved black claws. Everything else is empty black.")
for n,(x,y,w) in C.items():
    b=[int(v*k) for v in (x,y,x+w,y+w)]; b[3]=min(b[3],H); b[2]=b[0]+(b[3]-b[1]); C[n]=b; Image.fromarray(cv2.resize(a[b[1]:b[3],b[0]:b[2]],(1024,1024),interpolation=cv2.INTER_AREA).clip(0,255).astype(np.uint8)).convert('RGB').save(D+f'p/in_{n}.png'); J+=[dict(id=f'{n}-{s}',w=1024,h=1024,seed=s,refs=[D+f'p/in_{n}.png'],prompt=o['A']+S[n]) for s in (1,2)]
json.dump(C,open(D+'pboxes.json','w')); json.dump(J,open(D+'j2.json','w'))
