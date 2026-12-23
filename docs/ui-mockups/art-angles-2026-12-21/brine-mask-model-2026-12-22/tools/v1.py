import sys; sys.path[:0]=['bm','tools']; import numpy as np; from ras import look; from PIL import Image,ImageDraw
d=np.load('work/fit_bm-col.npz'); u=d['u'].astype(float); f=d['f'].astype(np.int64); c=u[f].mean(1)
def show(sel,yaw,pit,cen,s,n=700):
    im=Image.fromarray(look(u,f[sel],yaw,pit,n,n,s=s,c=np.array(cen))); return im
head=c[:,1]>-.12
A=[show(head,0,0,(0,.17,0),1050),show(head,90,0,(0,.17,0.),1050),show(head,0,60,(0,.17,0),1050),
   show(head&(c[:,2]>.17),0,0,(0,.17,0),1050),show(head&(c[:,2]>.17),90,0,(0,.17,.0),1050),show(head&(c[:,2]<.17),0,0,(0,.17,0),1050),
   show(head&(c[:,2]>.17),180,0,(0,.17,0),1050),show(head&(c[:,0]>0),-90,0,(0,.17,0),1050),show(head&(c[:,0]<0),90,0,(0,.17,0),1050)]
o=Image.new('RGB',(2100,2100)); d_=ImageDraw.Draw(o)
for i,im in enumerate(A):
    o.paste(im,((i%3)*700,i//3*700))
for i in range(9):
    for t in range(-3,4):
        x=(i%3)*700+350+t*105; d_.line([(x,i//3*700+690),(x,i//3*700+700)],fill='yellow'); d_.text((x+2,i//3*700+676),f'{t/10}',fill='yellow',font_size=16); y=i//3*700+350-t*105; d_.line([((i%3)*700,y),((i%3)*700+10,y)],fill='yellow'); d_.text(((i%3)*700+12,y-9),f'{.17+t/10:.2f}',fill='yellow',font_size=16)
o.save('shot/v1.png')
