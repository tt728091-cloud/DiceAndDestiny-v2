"""how close is the front picture to the drawing"""
from k import *; a=np.asarray(Image.open('art/drawing.png').convert('L')).astype(np.float32); p='gd/shot/%s.png'%(sys.argv[1] if len(sys.argv)>1 else 'front'); b=np.asarray(Image.open(p).convert('L')).astype(np.float32); B=lambda x,s:cv2.GaussianBlur(x,(0,0),s); m0=np.load('art/m.npy')>.5; ys,xs=np.where(m0); m=np.zeros_like(m0); m[max(ys.min()-20,0):ys.max()+20,max(xs.min()-20,0):xs.max()+20]=True; cc=lambda x,y,s,m:float(np.corrcoef(B(x,s)[m],B(y,s)[m])[0,1])
fig=lambda x:(cv2.morphologyEx((B(x,2.)>20).astype(np.uint8),cv2.MORPH_CLOSE,np.ones((9,9)))>0)&m; A,Bb=fig(a),fig(b); o=dict(fine=cc(a,b,.8,m),broad=cc(a,b,6,m),outline=float((A&Bb).sum()/(A|Bb).sum())); print('fine %.3f  broad %.3f  outline %.3f  light %.1f / %.1f'%(o['fine'],o['broad'],o['outline'],a[m].mean(),b[m].mean()))
y0,y1,x0,x1=ys.min(),ys.max(),xs.min(),xs.max(); w=[]
for i in range(4):
    for j in range(4):
        q=np.zeros_like(m); q[y0+(y1-y0)*i//4:y0+(y1-y0)*(i+1)//4,x0+(x1-x0)*j//4:x0+(x1-x0)*(j+1)//4]=True
        if (m0&q).sum()>9000: w.append((round(cc(a,b,.8,q),3),i,j))
w.sort(); print('weakest squares',w[:4]); o['parts']=w[0][0]; json.dump(o,open('work/match.json','w')); d=np.abs(B(a,2)-B(b,2)); Image.fromarray(np.dstack([d*3,B(b,.8)*.4,B(b,.8)*.4]).clip(0,255).astype(np.uint8)).save('shot/diff.png')
