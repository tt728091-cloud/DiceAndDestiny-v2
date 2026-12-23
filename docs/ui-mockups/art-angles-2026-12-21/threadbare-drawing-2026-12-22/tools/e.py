import os,json,numpy as np,cv2; from PIL import Image; D=os.environ['O']+'/rot/'
I=Image.open(D+'d/u1.png').convert('L'); C=dict(leg=(470,640,950,1120),sleeve=(60,740,540,1220),footl=(160,960,640,1440),head=(420,90,900,570),jaw=(540,340,860,660),kneer=(640,920,1120,1400)); json.dump(C,open(D+'crops.json','w'))
for k,b in C.items():
    c=I.crop(b)
    if k=='leg':   # take my paper-like stencil away first, leave a soft light stub that says where the leg goes
        a=np.asarray(c).copy(); m=np.zeros_like(a); p=np.array([(630,855),(690,850),(700,985),(735,1090),(655,1095),(650,985)])-np.array([470,640]); cv2.fillPoly(m,[p],255); a=np.where(m>0,12,a).astype(np.uint8)
        t=np.zeros(a.shape,np.float32); q=np.array([(656,840),(662,930),(664,985),(680,1045)])-np.array([470,640])
        for (x0,y0),(x1,y1),w in zip(q[:-1],q[1:],(24,15,12)): cv2.line(t,(int(x0),int(y0)),(int(x1),int(y1)),1.,w,cv2.LINE_AA)
        cv2.circle(t,(int(q[2][0]),int(q[2][1])),10,1.,-1,cv2.LINE_AA); cv2.fillPoly(t,[(np.array([(672,1040),(692,1036),(706,1072),(674,1080)])-np.array([470,640])).astype(np.int32)],.45,cv2.LINE_AA)
        g=np.random.default_rng(1).normal(0,1,a.shape).astype(np.float32); g=cv2.GaussianBlur(g,(0,0),1.1); g=165+g*150; sh=cv2.GaussianBlur(t,(0,0),4); a=np.where(t>.02,a*(1-t)+t*np.clip(g*np.clip(sh*1.4-.2,0,1),0,255),a).clip(0,255).astype(np.uint8); c=Image.fromarray(a)
    c.resize((1024,1024),Image.LANCZOS).convert('RGB').save(D+f'e/in_{k}.png')
S=" Finished pen drawing, fine white crosshatching on absolute empty black, chalk white and old bone, deep black shadows. Black and white only. Dark fantasy horror. Pure black background, no text. Keep everything else in this picture in exactly the same place and size."
P=dict(
leg="A bony hand presses a fresh furry deer hide against bare ribs. From the lower end of the hide hangs the deer's own real thin foreleg, limp: short soft fur, a knobbly knee joint, a slender shin and a small dark cloven hoof with two pointed toes. Draw the leg as a real natural deer leg with fur and shading. Behind it hang rags of black rotten skin.",
sleeve="On the left the monster's bent bony elbow. Below the elbow the old rotten fur skin has slipped off the arm and hangs down empty and flat like a pulled-down torn sleeve: a hollow limp tube of old hide, open and ragged at its lower end, full of holes, with a row of broken stitches and loose threads. It has no bones in it. The bare thin forearm of sinew and bone goes to the right. Beside it a bony knee.",
footl="A long bony monster foot, stripped to sinew and bone, standing flat with four long thin toes spread out, each toe ending in one black claw, and a thin ankle above it. Clean clear anatomy. Black rotten strips of old skin peel off the shin and ankle and hang by threads.",
head="The cut-off face skin of a gentle young deer is stretched like a mask over a monster's own head and laced on around the edge with thick crude thread stitches. The skin is a little too small: it is pulled tight, it wrinkles, and at its edge raw dark sinew shows. Pale round eyes that do not belong to the deer stare out at us through the eye holes. Under the soft deer muzzle there is no beard: there the monster's own wide lower jaw sticks out, a thin bare lipless jaw with a long row of human-like teeth.",
jaw="The soft muzzle of a dead deer's face, worn as a mask. Directly under it, instead of a beard, sticks out the wearer's own bare lipless lower jaw with a long row of flat human-like teeth, raw sinew running from the jaw down into a stringy neck. Thick crude stitches lace the edge of the deer skin.",
kneer="A bent monster leg of thin sinew and bone. The old skin on it is rotten: black, wet, full of holes, split along its crude thread stitches and peeling off knee and thigh in long hanging strips that hang by their threads, baring the white knee bone and shin bone underneath. A long bony foot with four long thin clawed toes.")
N=dict(leg=4,sleeve=3,footl=3,head=4,jaw=3,kneer=3)
json.dump([dict(id=f'{k}-{s}',w=1024,h=1024,seed=s,refs=[D+f'e/in_{k}.png'],prompt=P[k]+S) for k in P for s in range(1,N[k]+1)],open(D+'e.json','w'))
