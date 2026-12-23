import os,json,numpy as np,cv2; from PIL import Image; D=os.environ['O']+'/rot/'
a=np.asarray(Image.open(D+'d/u1.png').convert('L')).astype(np.float32); C=json.load(open(D+'crops.json')); H,W=a.shape; rng=np.random.default_rng(3)
def poly(p,s=0): m=np.zeros((H,W),np.float32); cv2.fillPoly(m,[np.array(p,np.int32)],1.,cv2.LINE_AA); return cv2.GaussianBlur(m,(0,0),s) if s else m
def paste(f,b,p,s=4):
    global a; x0,y0,x1,y1=b; t=np.zeros((H,W),np.float32); t[y0:y1,x0:x1]=cv2.resize(np.asarray(Image.open(D+f).convert('L')).astype(np.float32),(x1-x0,y1-y0),interpolation=cv2.INTER_AREA); m=poly(p,s); a=a*(1-m)+t*m
def fill(p,v,s=.8): global a; m=poly(p,s); a=a*(1-m)+v*m
paste('e/leg-1.png',C['leg'],[(575,770),(700,770),(716,880),(716,980),(745,1108),(640,1108),(610,980),(585,860)])
def strokes(p,ang,v0,v1,step=5):  # rough hatching inside a shape
    global a; m=poly(p,.6); t=a.copy(); y,x=np.mgrid[0:H,0:W]; n=cv2.GaussianBlur(rng.normal(0,1,(H,W)).astype(np.float32),(0,0),3)*6; q=np.sin((x*np.sin(ang)+y*np.cos(ang)+n)*2*np.pi/step)*.5+.5; a=a*(1-m)+(v0+(v1-v0)*q)*m
# --- jaw: beard away, own slack jaw below the deer's mouth
fill([(655,452),(700,470),(742,452),(752,500),(748,560),(730,612),(700,612),(672,560),(660,510)],10,2)
strokes([(622,440),(640,470),(664,492),(700,508),(736,502),(744,520),(730,548),(700,556),(668,540),(636,510),(612,470)],.5,60,190)
fill([(640,452),(664,466),(700,476),(738,468),(740,498),(702,505),(666,490),(646,474)],4,1)
for k,(x,y) in enumerate([(652,474),(662,482),(673,488),(685,493),(698,496),(711,497),(723,496),(733,493)]): fill([(x-5,y+10),(x-4.5,y-7),(x+4.5,y-7),(x+5,y+10)],240 if k%3 else 215,.6)
# --- the second forearm away; torn strips of old skin hang from the elbow instead
k=poly([(238,900),(262,893),(300,888),(345,900),(350,980),(330,1050),(300,1060),(262,1040),(238,985)],1)   # knee stays
s0=a.copy(); fill([(150,838),(225,838),(262,850),(262,893),(238,905),(238,985),(262,1040),(300,1062),(322,1110),(345,1170),(330,1230),(200,1300),(120,1200),(130,900)],8,2); a=a*(1-k)+s0*k
for p in ([(158,832),(186,838),(190,900),(184,960),(192,1035),(176,1090),(172,1010),(160,940)],[(190,838),(222,842),(226,890),(214,960),(222,1010),(208,1060),(200,985),(196,900)],[(148,826),(162,832),(160,900),(150,950),(156,1000),(144,985),(142,900)]): strokes(p,1.45,25,165,5)
for p in ([(172,900),(182,905),(180,930),(170,925)],[(204,905),(214,912),(208,945),(202,930)],[(176,990),(184,995),(181,1025)]): fill(p,5,.8)
for p in ([(176,1088),(172,1130),(180,1180),(174,1225)],[(208,1058),(212,1100),(206,1150)],[(146,984),(140,1040),(146,1075)]): cv2.polylines(a,[np.array(p,np.int32)],False,170.,2,cv2.LINE_AA)
# --- right shin: skin split open over bone
fill([(905,1080),(925,1098),(860,1150),(800,1188),(772,1200),(768,1182),(820,1150),(866,1112)],5,1.5)
strokes([(903,1090),(914,1100),(856,1143),(800,1178),(778,1192),(776,1184),(820,1155),(864,1119)],-.6,170,245,7)
for p in ([(850,1150),(868,1144),(872,1200),(862,1250),(856,1200)],[(806,1184),(824,1176),(822,1225),(814,1262),(808,1220)]): strokes(p,1.45,20,130,5)
Image.fromarray(a.clip(0,255).astype(np.uint8)).save(D+'base2.png')
C.update(jaw=(500,300,880,680)); json.dump(C,open(D+'crops2.json','w')); I=Image.open(D+'base2.png')
for n in ('jaw','sleeve','kneer'): I.crop(C[n]).resize((1024,1024),Image.LANCZOS).convert('RGB').save(D+f'f/in_{n}.png')
S=" Finished pen drawing, fine white crosshatching on absolute empty black, chalk white and old bone, deep black shadows. Black and white only. Dark fantasy horror. Pure black background, no text. Keep every shape in exactly the same place and size."
P=dict(
jaw="The soft calm face of a dead young deer is worn as a mask by a monster, laced on with crude thick stitches. The deer's mouth is closed and quiet. Below it the monster's own bony lower jaw hangs slack and open: a bare lipless human-like jawbone with one row of worn human teeth, strings of raw sinew running from the jaw into a long stringy neck, and black darkness between the deer's chin and the teeth. No beard, no smile.",
sleeve="A monster's bent bony elbow of sinew and bone, its thin forearm going to the right. From the elbow hang three torn narrow strips of old rotten skin, flat and limp like wet rags, full of holes, with loose threads dangling from their ends. Behind them empty black. To the right a bony knee and a bent leg.",
kneer="A bent monster leg of thin sinew and bone. The rotten skin along the shin has split open and curls back with black ragged edges, baring one long smooth white shin bone. Narrow strips of black rotten skin hang from it by threads. The knee is covered in black rotten hide with holes. A long bony foot with long thin clawed toes.")
json.dump([dict(id=f'{k}-{s}',w=1024,h=1024,seed=s,refs=[D+f'f/in_{k}.png'],prompt=P[k]+S) for s in (1,2,3,4,5) for k in P if not (k!='jaw' and s>3)],open(D+'f.json','w'))
