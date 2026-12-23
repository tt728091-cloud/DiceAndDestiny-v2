NAME='The Blade Warden'
DRAW='/Users/daddymere/games/Dice-and-Destiny-v2/docs/ui-mockups/art-angles-2026-12-21/blade-warden-drawing-2026-12-23/01-blade-warden.png'
MASK='/Users/daddymere/games/drawing-to-3d-tools/drawing/blade-warden/M.npy'
COL='/Users/daddymere/games/drawing-to-3d-tools/drawing/blade-warden/source.png'
COLAT=3.0
TILT=8; GROUND=1920
SHAPE='bw-col'
import numpy as np
TRIS=34000
SAY={'all':'It shows a tall thin armoured knight seen from behind: bare branching antlers on a smooth bone helmet, thorny bone armour plates, a long torn cloak hanging in ragged strips from the shoulders to the ankles, plated legs, a huge notched greatsword held low in one hand.','left':'It shows a tall thin armoured knight seen from the side: bare branching antlers on a smooth pointed bone mask, thorny bone armour plates with curved spikes on shoulder and forearm, a long torn cloak in ragged strips, plated legs with pointed shoes.','right':'It shows a tall thin armoured knight seen from the side: bare branching antlers on a smooth pointed bone mask, thorny bone armour plates, a long torn cloak in ragged strips, plated legs with pointed shoes, a huge notched greatsword held low.','top':'It shows a tall thin armoured knight seen from above and behind: bare branching antlers on a smooth bone helmet, thorny bone shoulder plates, a long torn cloak hanging in ragged strips, a huge notched greatsword held low.'}
PINS=[(870,250,900,262),(790,205,800,232),(745,180,772,220),(664,107,690,90),(738,85,747,132),(885,215,885,195),(827,165,825,135),(832,112,826,55),(840,312,905,322),(775,300,880,318),(700,205,852,277),(735,298,840,301),
 (1080,320,1098,310),(1120,270,1105,265),(1110,220,1105,215),(1100,160,1085,150),(1095,110,1045,105),(1060,85,1005,72),(1022,66,973,51),(1130,160,1093,165),(1122,90,1078,110),(1119,40,1049,72),(1158,185,1106,200),(1171,135,1118,175),
 (1045,252,1034,253),(1070,350,1082,345),(1048,442,1030,462),(995,322,988,312),
 (777,592,808,565),(902,582,905,550),(840,664,850,608),(607,418,646,408),(658,500,676,480),(545,532,597,550),(590,578,622,570),
 (630,662,610,682),(555,780,545,770),(500,900,508,862),(500,980,520,942),(560,1035,570,985),(640,1062,632,990),(414,772,417,782),(440,870,455,865),(500,842,505,875),(472,1062,487,993),(530,1105,540,1055),(610,1095,610,1040),(640,870,625,870),(665,1150,655,1130),(700,1270,727,1225),
 (682,1312,673,1289),(740,1448,765,1400),(705,1600,715,1600),(662,1972,649,2000),(628,1870,632,1850),(1168,1345,1164,1277),(1002,1300,1012,1336),(1080,1362,1108,1430),(1130,1590,1115,1650),(1045,1722,1050,1788),(1310,1759,1316,1824),
 (1240,1612,1234,1682),(955,1745,998,1800),(922,1730,890,1790),(817,1640,772,1748),(1360,1115,1351,1132),(1860,1838,1864,1833),(1520,1370,1520,1368),(1640,1700,1640,1700),(234,1887,206,1924),(219,1776,190,1812),(228,1638,200,1665),(278,1434,264,1432),(330,1850,350,1850),(1158,716,1130,783),(1188,742,1186,836)]
PINWARP=20.
ITS=[(16,30.),(14,10.),(10,4.),(8,1.5),(6,1.),(5,1.)]
# --- the mask (mask.py): the drawn half lies on it as drawn, the half nobody drew is the same half mirrored, inside is dark
import cv2,os
_m={}
def _mask():
    """which dots belong to the mask, where they sit on it, and a clean picture of its drawn half"""
    if _m: return _m
    from k import CC,RW,CX,CY,FX,Q
    A=np.load('work/atlas.npz'); part=np.load('work/body.npz')['part'][A['face']]; q=np.where(part>=0)[0]; F_=np.load('work/maskframe.npz'); O,S,r,a,n,H,t,w,e,d,PW=[F_[k] for k in ('O','S','r','a','n','H','t','w','e','d','PW')]
    c=(A['pos'][q]@RW-CC-O)/S; x,T=c@r,c@a; W=np.maximum(np.interp(T/H,t,w),1.); s=np.clip(x/W,-1,1)
    def pic(s_,T_):   # where a place on the mask lies in the drawing
        W_,E_,D_=[np.interp(T_/H,t,k) for k in (w,e,d)]; z_=E_+(D_-E_)*(1-np.abs(s_)**PW); X=O+S*(s_*W_)[...,None]*r+S*T_[...,None]*a+S*z_[...,None]*n; return CX-FX*X[...,0]/X[...,2],CY+FX*X[...,1]/X[...,2]
    # a flat picture of the drawn half: across = from the ridge to the edge, down = from chin to tip; 3 dots for one drawing step
    k=3; nx,ny=int(w.max()*k),int(H*k); sg,Tg=np.meshgrid((np.arange(nx)+.5)/nx,(np.arange(ny)+.5)/ny*H); u,v=pic(-sg,Tg); wrp=lambda q_:np.interp(q_,[0,.23,.80,1.],[0,.23,.66,1.])   # the far eye is drawn a little longer than the near one
    from PIL import Image; I=np.asarray(Image.open('art/full.png').convert('L')).astype(np.float32); pp=float(np.median(I[:20,:20])); I=np.clip((I-pp)*255/(255-pp),0,255); R=I.shape[0]/Q; get=lambda im,u,v,k_:cv2.remap(im,(u*k_-.5).astype(np.float32),(v*k_-.5).astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    ink=get(cv2.GaussianBlur(I,(0,0),.45),u,v,R); C=np.asarray(Image.open('art/colour.png').convert('RGBA')).astype(np.float32)[...,:3]; col=get(cv2.GaussianBlur(C,(0,0),1.6),u,v,1.)
    # the antler and its clasp lie over the edge of the drawn half: what is under them is filled with the same tone in pen lines
    hid=np.zeros((Q,Q),np.uint8); cv2.fillPoly(hid,[np.array([(955,300),(975,312),(982,322),(1004,321),(1008,332),(998,353),(992,372),(987,394),(978,405),(955,405)],np.int32)],1); hid=get(cv2.GaussianBlur(hid.astype(np.float32),(0,0),1.),u,v,1.); h_=(hid>.3).astype(np.uint8); lo=cv2.GaussianBlur(ink*(1-h_),(0,0),7)/(cv2.GaussianBlur(1.-h_,(0,0),7)+1e-3); lo=cv2.inpaint(np.clip(lo,0,255).astype(np.uint8),h_,9,cv2.INPAINT_TELEA).astype(np.float32); lo=cv2.GaussianBlur(lo,(0,0),9)
    X_,Y_=sg*nx/k,Tg; tri=lambda p:np.abs(p%1.-.5)*2; l=np.clip(lo/235,0,1); wv=.45*np.sin(Y_/9.)+.25*np.sin(X_/4.+Y_/23.); g1=tri((X_*.50+Y_*.87)/2.15+wv); g2=tri((X_*.80-Y_*.60)/2.4+wv*.7); fill=16+205*np.clip((l*1.02-g1)/.75+.5,0,1)*np.clip((l*1.35-g2)/.8+.62,.35,1); b=cv2.GaussianBlur(h_.astype(np.float32),(0,0),2.); clean=ink*(1-b)+fill*b
    col=np.dstack([cv2.inpaint(np.clip(col[...,i],0,255).astype(np.uint8),h_,15,cv2.INPAINT_TELEA).astype(np.float32) for i in range(3)]); col=cv2.GaussianBlur(col,(0,0),2.)*b[...,None]+col*(1-b[...,None])
    sa=np.where(s>0,wrp(np.abs(s)),np.abs(s)).astype(np.float32); at=lambda im:cv2.remap(im,(sa*nx-.5).astype(np.float32)[:,None],(T/H*ny-.5).astype(np.float32)[:,None],cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)[:,0] if len(s)<32000 else np.concatenate([cv2.remap(im,(sa[i:i+30000]*nx-.5).astype(np.float32)[:,None],(T[i:i+30000]/H*ny-.5).astype(np.float32)[:,None],cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)[:,0] for i in range(0,len(s),30000)])
    # how light the drawn strip of the far half is, against the mirrored half (the light falls from the near side)
    uf,vf=pic(sg,Tg); far=get(cv2.GaussianBlur(I,(0,0),.45),uf,vf,R); fc_=get(cv2.GaussianBlur(C,(0,0),1.6),uf,vf,1.); B=lambda im:cv2.GaussianBlur(im,(0,0),16); eye=((B(ink)<0)|(cv2.GaussianBlur(ink,(0,0),2.5)<26)|(cv2.GaussianBlur(far,(0,0),2.5)<26)); ok=(~cv2.dilate(eye.astype(np.uint8),np.ones((9,9))).astype(bool)).astype(np.float32); ok[:, int(nx*.95):]=0; al_=get(cv2.erode(np.load('art/fullmask.npy').astype(np.float32),np.ones((7,7))),uf,vf,R); ok*=al_>.6
    gain=np.clip((B(far*ok)+3)/(B(clean*ok)+3),.35,1.25); gc=np.dstack([np.clip((B(fc_[...,i]*ok)+3)/(B(col[...,i]*ok)+3),.35,1.25) for i in range(3)])
    # shade is made of pen lines, never of flat grey: the shadow side gets more of them
    wv=.6*np.sin(Y_/21.)+.3*np.sin(X_/11.+Y_/33.); h1=tri((X_*.34+Y_*.94)/2.5+wv); h2=tri((X_*.86-Y_*.50)/3.1+wv*.6); cv=np.clip((1-gain)*1.05,0,.62); shade=(1-.93*np.clip((cv*.78-h1)/.32+.5,0,1)*(cv>.02))*(1-.85*np.clip((cv*.50-.12-h2)/.32+.5,0,1)*(cv>.25)); farink=np.clip(clean*shade,0,255)*np.clip(gain,1,1.1); farink=np.clip(farink,0,255)
    cv2.imwrite('shot/maskflat.png',np.hstack([q_[::-1] for q_ in (ink,clean,far,farink,shade*200)]).astype(np.uint8)); cv2.imwrite('shot/maskflatc.png',np.hstack([q_[::-1,:,::-1] for q_ in (col,fc_,col*gc)]).clip(0,255).astype(np.uint8))
    cb=(A['pos']@RW-CC-O)/S; xb,Tb,zb_=cb@r,cb@a,cb@n; ed=lambda v_,lo,hi,f_:np.clip((v_-lo)/f_,0,1)*np.clip((hi-v_)/f_,0,1); part_=np.load('work/body.npz')['part'][A['face']]; _m['dim']=np.where(part_<0,ed(xb,-78,78,14)*ed(Tb,-45,150,18)*ed(zb_,-175,-22,16),0).astype(np.float32)   # neck and hood right behind the mask: nobody drew them, scraps of the old face lay there bright
    # strips the drawing does see but the painter's careful test left out (next to an edge): they take the drawing's own ink and colour, or they show as hairlines from the front
    from k import proj,ras; bb=np.load('work/body.npz'); kp=np.ones(len(bb['f']),bool)
    if os.path.exists('work/drop.npy'): kp[np.load('work/drop.npy')&(np.load('work/hold.npy')<0)]=False
    pv,zv=proj(bb['v']); zz,_,_=ras(pv*2,zv,bb['f'][kp],2*Q,2*Q); uv_,za=proj(A['pos']); iy,ix=[np.clip((uv_[:,k_]*2).astype(int),0,2*Q-1) for k_ in (1,0)]; vis=za<zz[iy,ix]+.004; vis[q]&=~((part[q]==1)|((part[q]==0)&(s>.1))); g1_=lambda im,k_:cv2.remap(im,(uv_[:,0]*k_-.5).astype(np.float32)[:len(uv_)//4096*4096].reshape(-1,4096),(uv_[:,1]*k_-.5).astype(np.float32)[:len(uv_)//4096*4096].reshape(-1,4096),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE).reshape((-1,)+im.shape[2:]); n4=len(uv_)//4096*4096; vis[n4:]=False; pad=lambda x_:np.concatenate([x_,np.zeros((len(uv_)-n4,)+x_.shape[1:],np.float32)]); _m.update(vis=vis,fink=pad(g1_(cv2.GaussianBlur(I,(0,0),.45),R)),fcol=pad(g1_(cv2.GaussianBlur(C,(0,0),1.6),1.)))
    _m.update(q=q,part=part[q],s=s,T=T,H=H,ink=at(clean),far=at(farink.astype(np.float32)),col=np.stack([at(col[...,i].astype(np.float32)) for i in range(3)],1),gc=np.stack([at(gc[...,i].astype(np.float32)) for i in range(3)],1),pos=c); return _m
def reink(g,pos,nr,uv,own):
    m=_mask(); q,p,s=m['q'],m['part'],m['s']; o=own[q]; g=g.copy(); sm=lambda x,a,b:np.clip((x-a)/(b-a),0,1)
    near=g[q]*sm(o,.12,.35)+m['ink']*(1-sm(o,.12,.35)); k=sm(s,.10,.24); far=g[q]*(1-k)+m['far']*k; far=np.where(o<.12,m['far'],far)
    c=m['pos']; ln=np.abs((c@np.array([.62,.55,.56])/3.1+.12*np.sin(c[:,1]/7))%1.-.5)*2; ln2=np.abs((c@np.array([.2,.9,-.4])/3.6)%1.-.5)*2; dark=12+54*np.clip((.26-ln)/.3+.5,0,1)*np.clip(.55+.45*np.sin(c[:,1]/19+c[:,0]/13),0,1); rim=70+150*np.clip((.62-ln2)/.4+.5,0,1)*np.where(s>0,.7,1.); rim=np.where(o>=.35,g[q],rim)
    dm=m['dim']*np.clip((.35-own)/.2,0,1); g=g*(1-dm)+np.minimum(g,8+g*.22)*dm; g[q]=np.select([(p==0)&(s<=0),p==0,p==2],[near,far,rim],dark); v_=m['vis']&(own<.35); g=np.where(v_,m['fink'],g).astype(np.float32); print('hairline strips given the drawing back: %.3f of the dots'%v_.mean()); print('mask: dots',len(q),'light near %.0f far %.0f inside %.0f'%tuple(g[q][k_].mean() for k_ in ((p==0)&(s<0),(p==0)&(s>0),(p==1)|(p==3)))); return g
def solid(al,pos,uv,own): q=_mask()['q']; al=al.copy(); al[q]=np.where(own[q]<.6,1.,al[q]); return al
def _maskcol(col,own):
    m=_mask(); q,p,s=m['q'],m['part'],m['s']; o=own[q]; w=np.clip((o-.12)/.23,0,1)[:,None]; k=np.clip((s-.10)/.14,0,1)[:,None]; mc=np.clip(m['col']*m['gc'],0,255); near=col[q]*w+m['col']*(1-w); far=np.where(o[:,None]<.12,mc,col[q]*(1-k)+mc*k); bone=np.median(near[(p==0)&(s<-.2)],0); dm=(m['dim']*np.clip((.35-own)/.2,0,1))[:,None]; col=col*(1-dm)+np.minimum(col,np.array([52.,40,38]))*dm; col[q]=np.select([((p==0)&(s<=0))[:,None],(p==0)[:,None],(p==2)[:,None]],[near,far,np.where(o[:,None]>=.35,col[q],bone*np.where(s>0,.6,.9)[:,None])],np.array([30.,26,24])); return np.where((m['vis']&(own<.35))[:,None],m['fcol'],col)
def recolour(col,pos,uv,own,c):
    """the cloak keeps the deep, dried red of the picture: laid under bright pen lines the same red came out half as bright again"""
    import cv2
    h=cv2.cvtColor(np.clip(col,0,255).astype(np.uint8)[None],cv2.COLOR_RGB2HSV)[0].astype(np.float32); d=np.minimum(h[:,0],180-h[:,0]); k=(np.clip((13-d)/5,0,1)*np.clip((h[:,1]-70)/40,0,1))[:,None]; print('red cloth %.3f of the dots'%(k>.5).mean()); return _maskcol(col*(1-k)+col*np.array([.62,.60,.60])*k,own)
