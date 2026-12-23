"""A whole fight in cuts. battle.py name still<f>|probe|N"""
import sys,os; sys.path.insert(0,'tools')
from fight import *
from hexmap import white,bareof
def build(cfg,mon,mh,mp,hs,hitcol=(1,.35,.4),mkw=None,lift=1.4,mfl=(.12,.11,.12),dcol=(.012,.012,.014),props=(),ld=1.35,ride=False,hh=1.78,extra=(),fp=1.,free=False):
    """hs: three (hero,x,y). mp monster pos"""
    C,R=10,7; mkw=mkw or {}; mx,my=mp; W2=lambda x,y:(x-C/2,R/2-y); top=min(mh*.86,3.2)
    A,B,D=hs; HIT={A[0]:[112],D[0]:[262],B[0]:[336]}; HURT=190; TAKE=372
    fig_=[]; fl=[]; fsh=[]
    m=[[1,[0,0,0]],[40,[0,0,0],[1.5,0,0]],[108,[0,0,0],[0,0,0]]]
    pk=[[1,0]]; sh=[.3,.62,1.0]
    for i,(h,x,y) in enumerate((A,D,B)):
        F0=HIT[h][0]; fx,fy=x,y; ux,uy=mx-fx,my+.55-fy; L=(ux*ux+uy*uy)**.5; ux/=L; uy/=L; r=max(0,L-.8)
        m+=[[F0-1,[0,0,0],[0,0,0]],[F0+3,[ux*.16,-abs(uy)*.2,0],[8+3*i,3*ux,0]],[F0+18,[0,0,0],[0,0,0]]]; pk+=[[F0,pk[-1][1]],[F0+3,sh[i]]]
        fl+=[dict(pos=[mx,my+.5],f=F0,dir=[-ux*.5,-.8],h=min(2.6,mh*.7),n=40+22*i,color=mfl),dict(pos=[mx,my+.5],f=F0,dir=[-ux*.5,-.8],h=min(2.6,mh*.7),n=16+14*i,**(dict(color=(.42,.28,.03)) if free else {}))]
        fsh.append(dict(pos=[mx-ux*.6,my+.9],f=F0,z=1.3,color=(1,.3,.1),power=(800+250*i)*fp))
    bx,by=B[1],B[2]; dx,dy=bx-mx,by-my
    m+=[[156,[0,0,0],[0,0,0]],[178,[0,-.2,.3*lift],[15,0,0]],[186,[0,-.2,.35*lift],[17,0,0]],[HURT,[dx*.32,.75,0],[-16,-dx*3,0]],[202,[dx*.3,.7,0],[-12,-dx*2,0]],[228,[0,0,0],[0,0,0]]]
    lt=[[TAKE+76,[0,0,0],[0,0,0]],[TAKE+84,[0,0,.05],[0,3,0]],[TAKE+118,[.05,0,1.4],[0,-4,0]],[TAKE+160,[-.1,.1,4.6],[0,4,0]],[TAKE+204,[-.2,.2,9.5],[0,0,0]]]
    if free: lt=[[TAKE,[0,0,0],[0,0,0]],[TAKE+10,[.04,0,0],[0,3,0]],[TAKE+16,[-.04,0,0],[0,-3,0]],[TAKE+22,[.03,0,0],[0,2,0]],[TAKE+30,[0,0,0],[0,0,0]],[TAKE+48,[0,0,0],[0,0,0]],[TAKE+62,[0,-.1,0],[13,0,0]],[TAKE+92,[0,-.1,0],[13,0,0]],[TAKE+106,[0,0,0],[0,0,0]]]+[[TAKE+110+k*16+d,[ (k+d/16)*.75,(k+d/16)*.42,.28*(1 if d==8 else 0)],[-3 if d==8 else 0,4 if d==8 else 0,0]] for k in range(5) for d in (0,8)]+[[TAKE+204,[4.2,2.4,0],[0,0,0]]]
    m+=lt; m=sorted(m,key=lambda q:q[0]); mk={**dict(peel=pk,bare=f'fig/{stain3(mon,[A[0],B[0],D[0]]) if ride else white(mon)}.png'),**mkw}; fig_.append(f(mon,mx,my,mh,anim=m,**mk))
    HM=dict(disc=False,thick=.12,emit=.45); ho=[[1,[0,0,14]],[TAKE,[0,0,11]],[TAKE+50,[.05,0,top+1.1],[0,4,0]],[TAKE+66,[0,0,top+.1],[0,0,0]],[TAKE+72,[0,0,top-.1],[0,0,0]]]; hp=[[1,[0,0,top-.1]]]+[[a[0],[a[1][0],a[1][1],a[1][2]+top-.1],a[2]] for a in lt]
    fig_+=[] if free else [f('hand-open',mx,my+.35,7.4,anim=ho,vis=[[1,True],[TAKE+72,False]],**HM),f('hand-pinch',mx,my+.35,7.4,anim=hp,vis=[[1,False],[TAKE+72,True]],**HM)]
    for h,x,y in (A,B,D):
        F0=HIT[h][0]; ux,uy=mx-x,my+.55-y; L=(ux*ux+uy*uy)**.5; ux/=L; uy/=L; r=max(0,min(2.6,L-.8)); an=[[1,[0,0,0]]]
        if h==A[0]: an=[[1,[-2,1,0]]]+[[k,[p[0]-2,1+p[1],p[2]],*q] for k,p,*q in hop(18,(0,0),(1,0))]+[[k,[p[0]-2,1+p[1],p[2]],*q] for k,p,*q in hop(34,(1,0),(2,-1))]
        if h==B[0]: an+=[[HURT-1,[0,0,0],[0,0,0]],[HURT+4,[dx*.18,.5,.16],[18,6,0]],[HURT+16,[dx*.15,.42,0],[0,0,0]],[232,[dx*.15,.42,0],[0,0,0]],[250,[0,0,0],[0,0,0]]]
        an+=[[F0-14,[0,0,0],[0,0,0]],[F0-9,[-ux*.25,-uy*.2,0],[10,0,0]],[F0-3,[ux*r*.85,uy*r*.85,.6],[-12,0,0]],[F0,[ux*r,uy*r,.15],[-16,0,0]],[F0+10,[ux*r*.3,uy*r*.3,.3],[6,0,0]],[F0+15,[0,0,0],[0,0,0]]]
        if ride:
            # they grab hold of the giant and are carried up with it
            gx,gy={0:(mx-1.0,my+.35),1:(mx+.15,my+.5),2:(mx+1.0,my+.3)}[[A[0],B[0],D[0]].index(h)]; gz=[.9,.35,1.25][[A[0],B[0],D[0]].index(h)]; j=TAKE+4+8*[A[0],B[0],D[0]].index(h)
            an+=[[j,[0,0,0],[0,0,0]],[j+8,[(gx-x)*.5,(gy-y)*.5,gz+.7],[-10,0,0]],[j+16,[gx-x,gy-y,gz],[-4,0,0]]]+[[q[0],[gx-x+q[1][0],gy-y+q[1][1],gz+q[1][2]],q[2]] for q in lt]
        an=sorted(an,key=lambda q:q[0]); lo,hi=F0-9,F0+9; ch=h==B[0]; ps,pc=h+'-strike',h+'-strike-chip'; ps2=pc if ch and ex(pc) else ps
        base_=[[1,True]]+([[HURT+1,False]] if ch else [[lo,False],[hi,True]]); fig_.append(f(h+'-back',x,y,hh,anim=an,vis=base_))
        if ch: fig_.append(f(h+'-chip',x,y,hh,anim=an,vis=[[1,False],[HURT+1,True],[lo,False],[hi,True]])); fl+=[dict(pos=[bx,by],f=HURT,dir=[dx*.3,-.9],h=1.6,n=46,color=HCOL[h]),dict(pos=[bx,by],f=HURT,dir=[dx*.3,-.9],h=1.6,n=26)]
        fig_.append(f(ps2,x,y,hh,anim=an,vis=[[1,False],[lo,True],[hi,False]]))
    fig_+=[prop(*q) for q in props]+[f(*q[:4],**({} if q[0][0]=='m' else HK)) for q in extra]; fsh.append(dict(pos=[bx+.1,by-.5],f=HURT,z=.8,color=hitcol,power=1500,len=14))
    M=W2(mx,my); a_=W2(A[1],A[2]); b_=W2(bx,by); d_=W2(D[1],D[2]); U=max(0,mh-2.9)
    cam=[[1,-22,22,19+U*2,[0,0,1.0+U*.4]],[70,-8,26,14+U*2,[0,-.3,1.1+U*.4]],
      [71,-34,15,12+U*2.6,[(M[0]+a_[0])/2,(M[1]+a_[1])/2,ld+U*.35]],[111,-30,14,10.8+U*2.6,[(M[0]+a_[0])/2,(M[1]+a_[1])/2,ld+U*.35]],[114,-30.6,13.4,10.6+U*2.6,[(M[0]+a_[0])/2+.05,(M[1]+a_[1])/2,ld+U*.35-.08]],[150,-27,14,11+U*2.6,[(M[0]+a_[0])/2,(M[1]+a_[1])/2,ld+U*.35]],
      [151,10,24,13+U*2.2,[(M[0]+b_[0])/2,(M[1]+b_[1])/2,ld-.2+U*.3]],[HURT-1,8,22,12.4+U*2.2,[(M[0]+b_[0])/2,(M[1]+b_[1])/2,ld-.2+U*.3]],[HURT+2,7.4,21.4,12.1+U*2.2,[(M[0]+b_[0])/2+.07,(M[1]+b_[1])/2,ld-.32+U*.3]],[HURT+5,8.4,22.4,12.5+U*2.2,[(M[0]+b_[0])/2-.05,(M[1]+b_[1])/2,ld-.12+U*.3]],[230,6,22,12.4+U*2.2,[(M[0]+b_[0])/2,(M[1]+b_[1])/2,ld-.2+U*.3]],
      [231,36,15,12+U*2.6,[(M[0]+d_[0])/2,(M[1]+d_[1])/2,ld+U*.35]],[261,31,14,11+U*2.6,[(M[0]+d_[0])/2,(M[1]+d_[1])/2,ld+U*.35]],[300,28,14.5,11.2+U*2.6,[(M[0]+d_[0])/2,(M[1]+d_[1])/2,ld+U*.35]],
      [301,-3,19,13+U*2.4,[(M[0]+b_[0])/2,(M[1]+b_[1])/2,ld+U*.3]],[335,-2,17,11.6+U*2.4,[(M[0]+b_[0])/2,(M[1]+b_[1])/2,ld+U*.3]],[339,-1.5,16.4,11.3+U*2.4,[(M[0]+b_[0])/2,(M[1]+b_[1])/2+.05,ld-.08+U*.3]],[TAKE,0,17,13+U*2.2,[0,-.2,ld+.2+U*.3]],
      [TAKE+50,2,14,16+U*2.2,[0,0,2.2+U*.4]],[TAKE+118,4,13,16.5+U*2.2,[0,0,2.5+U*.4]],[TAKE+204,8,22,19+U*1.6,[0,0,1.2]]]
    red=[[x,y] for x in range(int(bx)-1,int(bx)+2) for y in range(int(by)-1,int(by)+1) if 0<=x<C and 0<=y<R]; sx,sy=int(A[1]-2),int(A[2]+1); blue=[[x,y] for x in range(C) for y in range(R) if 0<abs(x-sx)+abs(y-sy)<=3 and abs(x-mx)>1.6 or (abs(x-sx)+abs(y-sy) in(1,2,3) and y>my+1.5)]
    blue=[q for q in blue if 0<=q[0]<C and 0<=q[1]<R and tuple(q) not in {(int(B[1]),int(B[2])),(int(D[1]),int(D[2]))}|{(int(p[1]),int(p[2])) for p in props}]
    return {**W,**({} if ride else dict(bd_h=14,bd_w=31)),**cfg,'ambient':(.002,.002,.003),'seed':77,'cols':C,'rows':R,'res':[1280,720],'engine':'EEVEE','samples':32,'video':True,'glow':1.1,'floor_rough':cfg.get('floor_rough',.8),'figures':fig_,'flakes':fl,'flash':fsh,'hl':[dict(tiles=blue,color='blue',**{'from':8,'to':50}),dict(tiles=red,color='red',**{'from':158,'to':194})],'camera':cam}
def stain3(n,hs):
    """the giant, painted in the colours of everybody who struck it"""
    import numpy as np; from PIL import Image; from scipy import ndimage as nd
    ims=[np.asarray(Image.open(f'fig/{stain(n,h)}.png').convert('RGBA')).astype(np.float32) for h in hs]; H,W=ims[0].shape[:2]; r=np.random.default_rng(4); z=np.stack([nd.zoom(r.random((9,8)),(H/9,W/8),order=1)[:H,:W]+.35*nd.zoom(r.random((40,34)),(H/40,W/34),order=1)[:H,:W] for _ in hs]); z=z[:,:H,:W]; k=z.argmax(0); o=np.take_along_axis(np.stack(ims),k[None,...,None],0)[0]; g=o[...,:3].mean(2,keepdims=True); o[...,:3]=(g+(o[...,:3]-g)*.72)*.92; m=f'{n}_{"-".join(hs)}_stain'; Image.fromarray(o.astype(np.uint8)).save(f'fig/{m}.png'); return m
LEN=576
B={
'cairn':lambda: build(BD('t19-greystone','b20-moor',rim_col=(.75,.3,.28)),'cairn',3.3,(5.5,2.5),[('smith',3.5,4.5),('wanderer',5.5,5.5),('curse',7.5,4.5)],mfl=(.10,.10,.11),lift=.9,ld=1.62,hitcol=(1,.4,.3),props=[('p26-standing-stones',1.0,1.4,1.8),('p24-gate',9.2,1.2,1.9)]),
'hollow':lambda: build({**HC,'broken':.35},'apology',4.3,(5.5,2.5),[('ashwidow',3.5,4.5),('wanderer',5.5,5.5),('curse',7.5,4.5)],extra=[('veil',.6,.2,3.8),('weight',10.4,.0,4.2)],mkw=dict(HK),mfl=(.3,.28,.24),hitcol=(1,1,1),ride=True,lift=.6,hh=1.6),
'king':lambda: build(BD('t2-marble','b15-cathedral',floor2=P+'t4-slate.png' if os.path.exists(P+'t4-slate.png') else P+'t5-oxblood.png',rim_col=(.5,.5,.9)),'king',3.6,(5.5,2.6),[('venom',3.5,4.5),('reader',5.5,5.5),('ashwidow',7.5,4.5)],mfl=(.12,.12,.13),fp=.22,props=[('p14-pawn',1.0,1.4,1.6),('p14-pawn',9.2,1.4,1.4)]),
'rook':lambda: build(BD('t2-marble','b15-cathedral',floor2=P+'t5-oxblood.png',rim_col=(.8,.3,.4)),'rook',3.7,(5.5,2.6),[('smith',3.5,4.5),('wanderer',5.5,5.5),('ashwidow',7.5,4.5)],props=[('p14-pawn',1.0,1.4,1.6),('p22-statue',9.3,1.2,2.2)]),
'oven':lambda: build(BD('t15-ironplate','b19-foundry',rim_col=(.9,.35,.15)),'oven',3.0,(5.5,2.6),[('reader',3.5,4.5),('venom',5.5,5.5),('smith',7.5,4.5)],mfl=(.10,.08,.07),hitcol=(1,.35,.08),props=[('p23-barrels',1.0,1.4,1.2),('p23-barrels',9.1,1.6,1.0)]),
'regent':lambda: build(BD('t3-peatwood','b4-shorec',rim_col=(.2,.8,.65)),'mregent',3.5,(5.5,2.5),[('wanderer',3.5,4.5),('smith',5.5,5.5),('ashwidow',7.5,4.5)],mfl=(.02,.07,.07),hitcol=(.4,1,.8),fp=.9,extra=(('mbrine',8.7,2.3,1.8),('mbrine',1.2,3.4,1.55),('mdiver',2.4,1.6,2.1)),props=[('bell',9.3,.9,1.3)]),
'warlord':lambda: build(BKK(),'warlordhollow',3.8,(5.5,2.5),[('smith',3.5,4.5),('ashwidow',5.5,5.5),('wanderer',7.5,4.5)],mfl=(.012,.012,.013),dcol=(.35,.32,.28),hitcol=(1,.8,.2),fp=.7,props=[('p27-paintpot',1.0,1.4,1.2),('p28-brushes',9.2,1.3,2.1)],extra=()),
'reefover':lambda: build(BKK(),'reefover',3.1,(5.0,2.6),[('reader',3.0,4.5),('smith',5.0,5.5),('ashwidow',7.0,4.5)],free=True,mkw=dict(bare='fig/reefover_orig.png'),mfl=(.012,.012,.013),dcol=(.35,.32,.28),hitcol=(1,.8,.2),fp=.7,props=[('p27-paintpot',1.0,1.4,1.2)]),
}
if __name__=='__main__':
    n,a=sys.argv[1:3]; c=B[n]()
    if a.startswith('still'): fr=int(a[5:]); render(f'bt_{n}_{fr}',**{**c,'video':False,'frame_no':fr})
    else:
        k=int(a); cuts=[1+LEN*i//k for i in range(k+1)]; list(T(k).map(lambda i: render(f'btv_{n}_{i}',**{**c,'range':[cuts[i],cuts[i+1]-1]}),range(k)))
