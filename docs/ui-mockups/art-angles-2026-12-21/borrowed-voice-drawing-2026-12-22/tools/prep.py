"""my own drawing: working copy, outline, close-ups and their orders"""
import os,json,numpy as np,cv2,scipy.ndimage as nd; from PIL import Image; O=os.environ['O']; D=O+'/bw/'; Y=160
a=np.asarray(Image.open(O+'/bv/h/v2.png').convert('L')).astype(np.float32)[Y:]/255; h,w=a.shape; xs=np.arange(w)[None]; a=np.clip((a-.03)/.97,0,1); a*=np.interp(xs,[985,1110,1470],[1,.84,.72])
al=(cv2.GaussianBlur(a,(0,0),2.2)>.045).astype(np.uint8); al=cv2.morphologyEx(al,cv2.MORPH_CLOSE,np.ones((13,13),np.uint8)); l,n=nd.label(al); s=np.bincount(l.ravel()); s[0]=0; al=np.isin(l,np.where(s>900)[0]); al=nd.binary_fill_holes(al)
# the two gaps you must see through: between the man's coat and the big figure, under the bent arm
al=al.astype(np.float32); al=cv2.GaussianBlur(cv2.dilate(al,np.ones((5,5))),(0,0),1.2); P=20; a,al=[cv2.copyMakeBorder(q,P,P,P,P,cv2.BORDER_CONSTANT,value=0) for q in (a,al)]; K=3; W,H=a.shape[1]*K,a.shape[0]*K
G=cv2.resize(a,(W,H),interpolation=cv2.INTER_CUBIC).clip(0,1); M=cv2.resize(al,(W,H),interpolation=cv2.INTER_LINEAR).clip(0,1); np.save(D+'M.npy',M.astype(np.float16)); Image.fromarray((G*255).astype(np.uint8)).save(D+'grey.png')
B=lambda x,y,n=467:[int((x+P)*K),int((y-Y+P)*K),int((x+P)*K)+n*3,int((y-Y+P)*K)+n*3]
T=dict(manhead=B(40,162),manlow=B(110,520),elbow=B(120,749),bone=B(400,749),sleeve=B(560,560),head=B(620,270),coata=B(900,280),coatr=B(1065,480),coatm=B(880,600),feet=B(700,749),coatb=B(1062,749),face=B(690,440,310),hand=B(170,370,280))
json.dump(T,open(D+'tiles.json','w')); c=np.zeros((H,W),np.uint8)
for k,(x0,y0,x1,y1) in T.items(): Image.fromarray(cv2.resize((G[y0:y1,x0:x1]*255).astype(np.uint8),(1024,1024),interpolation=cv2.INTER_AREA)).convert('RGB').save(D+f'in/{k}.png'); c[y0+60:y1-60,x0+60:x1-60]=1
print(W,H,'not well covered',int(((M>.3)&(c==0)).sum()),{k:v for k,v in T.items() if v[2]>W or v[3]>H})
A="Redraw this picture as a finished pen drawing. Fine ink crosshatching on textured cold-press paper, chalk white and old bone lines against absolute empty black. Keep every shape in exactly the same place and size. Add nothing, remove nothing. Shaded with thousands of very fine white pen strokes that follow the form, deep black shadows between them. No dots, no stippling. No colour, no letters. Pure black background. "
S=dict(manhead="It shows the upper half of an empty old traveller: a ragged hood, a sagging hollow face with a beard, black empty holes for eyes, a slack open mouth, a raised waving hand in a torn sleeve, and a skeletal hand reaching up inside his open coat. Sorrowful.",
manlow="It shows the lower half of a ragged empty long coat hanging open with buttons and torn threads, nothing inside it except one long thin bare bone running straight down through the middle.",
elbow="It shows the torn hem of a coat and one long thin bare bone that comes down out of it to a small knobbly joint, where it meets a second long thin bone rising to the right. Everything else is empty black.",
bone="It shows one long thin bare bone rising to the right to a torn bandaged sleeve with hanging threads, and the ragged trouser hems and a bare bony foot on the right. Everything else is empty black.",
sleeve="It shows a crouching figure's arm in a torn threadbare sleeve ending in rags and holding a bare bone, two bony knees in ragged trousers, and a thin forearm above.",
head="It shows a very tall smooth pale bald head with fine wrinkles, two small wet human eyes looking at us, an ear, a coat collar, and a bony hand pressed flat over the mouth. The skull is smooth chalk white, shaded only at its edges.",
coata="It shows a sagging heap of old empty wool coats piled on a hunched back: heavy folds, a button, frayed hems, a collar. Woven cloth.",
coatr="It shows the side of a heap of old empty wool coats: long hanging folds, a button, frayed torn hems. Woven cloth in deep grey.",
coatm="It shows old empty wool coats hanging down in long folds, a wide empty sleeve with a frayed cuff, a button, and ragged trousers over a bony knee on the left. Woven cloth.",
feet="It shows two bare bony feet with long claws, ragged torn trouser hems with hanging threads above them, and the hem of a heavy cloth on the right. Everything else is empty black.",
coatb="It shows the bottom of heavy old wool cloth hanging in long folds and spreading on the ground with frayed torn hems. Woven cloth in deep grey.",
face="It shows two small wet human eyes, tired and patient, looking straight at us from a pale wrinkled bald face, and one bony hand with long fingers pressed flat over the nose and mouth so that the mouth cannot be seen.",
hand="It shows a hollow sagging old face with a beard, black empty holes for eyes and a slack open mouth inside a ragged hood, and a skeletal hand below it reaching up from inside the open coat.")
json.dump([dict(id=k+'-a',w=1024,h=1024,seed=71,refs=[D+f'in/{k}.png'],prompt=A+S[k]) for k in ['face','manhead','head','hand','elbow','manlow','sleeve','coatm','coata','bone','feet','coatr','coatb']],open(D+'j1.json','w'))
o=np.hstack([G,M]); Image.fromarray((cv2.resize(o,(1800,int(1800*H/W/2)),interpolation=cv2.INTER_AREA)*255).astype(np.uint8)).save(D+'n.png')
