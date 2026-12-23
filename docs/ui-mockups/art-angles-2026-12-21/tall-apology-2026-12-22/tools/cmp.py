"""how close is the front picture to the drawing (tiny man left out)"""
import sys,os,cv2,numpy as np; from PIL import Image; S=os.environ['S']
a=np.asarray(Image.open(S+'/art/01-hollow-dark-1-new.png').convert('L')).astype(np.float32); b=np.asarray(Image.open(S+'/gd6/shot/%s.png'%(sys.argv[1] if len(sys.argv)>1 else 'front')).convert('L')).astype(np.float32)
m=np.zeros(a.shape,bool); m[128:1232,60:960]=True; m[1034:1114,404:452]=False; m[1185:]&=False
B=lambda x,s:cv2.GaussianBlur(x,(0,0),s)
print('same picture, 1 = identical:',{f'blur {s}':round(float(np.corrcoef(B(a,s)[m],B(b,s)[m])[0,1]),3) for s in (.8,1.5,3,6)}, 'mean light',a[m].mean().round(1),b[m].mean().round(1))
def fig(x): t=B(x,2.)>24; t=cv2.morphologyEx(t.astype(np.uint8),cv2.MORPH_CLOSE,np.ones((9,9)))>0; return t&m
A,Bb=fig(a),fig(b); print('outline overlap',round((A&Bb).sum()/(A|Bb).sum(),3),'only drawing',(A&~Bb).sum(),'only model',(Bb&~A).sum()); d=B(a,3)-B(b,3); g=lambda n,y0,y1,x0,x1:print(n,'r',np.corrcoef(B(a,1.5)[y0:y1,x0:x1].ravel(),B(b,1.5)[y0:y1,x0:x1].ravel())[0,1].round(3),'light',a[y0:y1,x0:x1].mean().round(1),b[y0:y1,x0:x1].mean().round(1))
g('head',290,560,225,460); g('hair',560,960,215,460); g('back',130,330,340,730); g('arm+ribs',330,680,470,700); g('legs',560,1000,560,860); g('stone',1000,1180,80,940)
E=np.dstack([a*0+ (A&~Bb)*200,(A&Bb)*60,(Bb&~A)*200]).astype(np.uint8); Image.fromarray(E).save('shot/diff.png')
o=Image.new('RGB',(2000,1500)); A3=Image.open('cand/orig3.png'); 
