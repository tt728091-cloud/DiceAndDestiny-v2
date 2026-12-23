"""views.py guide : pictures of the sides the drawing never shows (drawn part where known, clay elsewhere) and orders for the pen redraw -> work/view/*.png, work/v1.json
views.py tiles : the redrawn whole views cut into four larger pieces and ordered again, finer -> work/v2.json"""
from k import *; mode=sys.argv[1] if len(sys.argv)>1 else ''; os.makedirs('work/view',exist_ok=True); os.makedirs('work/pen',exist_ok=True); VW=getattr(cfg,'VIEWS',{'back':(180,6),'left':(-90,6),'right':(90,6),'top':(200,60)}); H=1280
HEAD='Redraw this picture as a finished pen drawing. Fine ink crosshatching on textured cold-press paper, chalk white and old bone lines against absolute empty black. Keep every shape in exactly the same place and size. Add nothing, remove nothing. Shaded with thousands of very fine white pen strokes that follow the form, deep black shadows between them. No dots, no stippling. No colour, no letters. Pure black background. '
# a close-up must never be told what the whole creature is: it would draw the whole creature again inside the piece
PART=HEAD+'This is an enlarged detail cut out of the middle of a much larger drawing. The shapes run off the edges of the picture; leave them cut off. Do not complete them, do not draw any whole figure, no head, no face, nothing new. Only trace what is there with finer pen lines.'
b=np.load('work/viewbody.npz' if os.path.exists('work/viewbody.npz') and mode!='guide' else 'work/body.npz'); v,f=b['v'],b['f']; c0=(v.min(0)+v.max(0))/2
def cams():
    o={}
    for n,(y,p) in VW.items(): cam=Cam(y,p,H,c0,1.); q,_=cam(v); s=1.06*max(np.abs(q-H/2).max()*2/H,1e-6); o[n]=Cam(y,p,H,c0,s)
    return o
if __name__=='__main__' and mode=='guide':
    q=np.load('work/warp.npz'); from scipy.spatial import cKDTree; col=q['col']; _,j=cKDTree(q['v']@TURN.T).query(v,workers=12); vc=col[j]@np.array([.3,.6,.1]); fr=np.asarray(Image.open('art/drawing.png').convert('L')).astype(np.float32); m=np.load('art/m.npy'); pr,zr=proj(v); zf,ff,_=ras(pr,zr,f,Q,Q); zf=cv2.erode(zf,np.ones((3,3))); vn=vnorm(v,f); vs=vn.copy(); Ag=graph(f,len(v)); vs=vs+Ag@vs*.6; vs/=np.linalg.norm(vs,axis=1,keepdims=True)+1e-9; mu=fr[m>.5].mean(); J=[]
    for n,cam in cams().items():
        a,fi,bc,z_=clay(v,f,cam,l=(-.35,.65,.65)); w=np.dstack([1-bc.sum(2),bc]); X=np.einsum('hwk,hwkc->hwc',w,v[f[fi]]); lum=np.einsum('hwk,hwk->hw',w,vc[f[fi]]); nn=np.einsum('hwk,hwkc->hwc',w,vs[f[fi]]); nn/=np.linalg.norm(nn,axis=2,keepdims=True)+1e-9; nc=nn@cam.R.T; nc=nc*np.where(nc[...,2:]<0,-1,1); lv=np.array([-.35,.65,.65]); lv/=np.linalg.norm(lv); a=np.where(fi>=0,.18+.82*np.clip(nc@lv,0,1),0); g=a**1.25*(.25+.75*np.clip(lum/max(np.quantile(vc,.9),.05),0,1.1)**.8)*250; ok=fi>=0
        ze=np.where(ok,z_,z_[ok].max()+.3); e=np.clip((cv2.GaussianBlur(ze,(0,0),9)-ze)*6,-1,0); g=g*(1+.8*e)   # darker in the folds
        uv,z=proj(X); see=ok&(z<samp(zf,uv[...,0],uv[...,1]).reshape(z.shape)+.015); fc=np.clip((nn@RW[:,2]-.15)/.3,0,1); wf=np.where(see,fc,0); d=samp(cv2.GaussianBlur(fr,(0,0),1.),uv[...,0],uv[...,1]).reshape(z.shape); o=np.where(ok,g*(1-wf)+d*wf,0); o=cv2.GaussianBlur(o.astype(np.float32),(0,0),.7); Image.fromarray(o.clip(0,255).astype(np.uint8)).convert('RGB').save(f'work/view/{n}.png'); Image.fromarray((wf*255).astype(np.uint8)).save(f'work/view/{n}_w.png')
        J.append(dict(id=n,w=H,h=H,seed=71,refs=[os.path.abspath(f'work/view/{n}.png')],prompt=HEAD+getattr(cfg,'SAY',{}).get(n,getattr(cfg,'SAY',{}).get('all',''))))
    json.dump(J,open('work/v1.json','w')); Image.fromarray(np.hstack([np.asarray(Image.open(f'work/view/{n}.png').resize((640,640))) for n in VW])).save('shot/guides.png'); tick('guides')
if __name__=='__main__' and mode=='tiles':
    J=[]; B=2048; t=1184
    for n in VW:
        p=f'work/pen/{n}.png'
        if not os.path.exists(p): continue
        g=np.asarray(Image.open(f'work/view/{n}.png').convert('L').resize((B,B),Image.LANCZOS)).astype(float); i=np.asarray(Image.open(p).convert('L').resize((B,B),Image.LANCZOS)).astype(float); ok=cv2.dilate((g>6).astype(np.uint8),np.ones((9,9)))>0; i=np.where(ok,i,0); i=Image.fromarray(i.clip(0,255).astype(np.uint8)).convert('RGB')
        for k,(x,y) in enumerate(((0,0),(B-t,0),(0,B-t),(B-t,B-t))):
            q=i.crop((x,y,x+t,y+t))
            if (np.asarray(q.convert('L'))>30).mean()<.03: continue
            q.resize((1280,1280),Image.LANCZOS).save(f'work/view/{n}_{k}.png'); J.append(dict(id=f'{n}_{k}',w=1280,h=1280,seed=71,refs=[os.path.abspath(f'work/view/{n}_{k}.png')],prompt=PART+getattr(cfg,'PARTSAY','')))
    json.dump(J,open('work/v2.json','w')); print(len(J),'pieces')
