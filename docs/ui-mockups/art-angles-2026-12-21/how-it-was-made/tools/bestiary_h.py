"""The Removed on their broken shelves"""
import sys; sys.path.insert(0,'tools')
from battle import *
Z={'apology':(4.6,0,.45),'ladder':(5.0,1,.12),'veil':(4.4,2,.55),'weight':(4.2,0,.3),'harp':(4.4,1,0),'chapelb':(4.8,2,.22),'ashwing':(4.6,0,0),'hcairn':(4.4,1,.4),'mourning':(5.0,0,.3),'cradle':(4.0,1,.2),'guest':(4.9,2,0),'burden':(5.2,0,.18),'bellnecks':(4.4,1,.16),'moontick':(4.7,2,.2),'emptyknight':(4.2,0,.18),'midwife':(4.8,1,0),'wave':(4.7,2,.2)}
BG=['veil','apology','weight','ladder','chapelb','ashwing'] if len(sys.argv)<2 else ['burden','moontick','mourning','guest','cradle','midwife']; H6=['wanderer','ashwidow','curse','reader','smith','venom']
LAY=[((6.6,3.2),((3.5,5.5),(5.5,6.5),(8.5,5.5)),-9),((4.6,3.1),((3.5,6.5),(6.5,5.5),(8.5,6.5)),-22),((7.6,3.1),((3.5,4.5),(4.5,6.5),(7.5,6.5)),14)]
def one(n):
    h,l,pl=Z[n]; mp,hs,az=LAY[l]; C,R=12,9; i=list(Z).index(n); trio=[H6[(i+k)%6] for k in range(3)]; bg=[b for b in BG if b!=n and ex(b)][i%3:i%3+2]
    mk=dict(HK); 
    if pl: mk.update(peel=[[1,pl],[90,pl]],bare=f'fig/{stain3(n,trio)}.png')
    fig_=[f(n,*mp,h,**mk)]+[f(a+('-chip' if (k+i)%3==0 else '-back'),x,y,1.5) for k,(a,(x,y)) in enumerate(zip(trio,hs))]+[f(bg[0],-1.6,-2.2,5.4,**HK),f(bg[1],14.0,-3.0,5.8,**HK)]
    occ={(int(x),int(y)) for x,y in hs}; mx,my=int(mp[0]),int(mp[1]); red=[[x,y] for x in range(mx-1,mx+2) for y in (my+1,my+2) if (x,y) not in occ]; sx,sy=map(int,hs[1]); blue=[[x,y] for x in range(C) for y in range(R) if 0<abs(x-sx)+abs(y-sy)<=2 and (x,y) not in occ and [x,y] not in red and not(abs(x-mx)<=1 and y<=my)]
    render('bh_'+n,**{**W,**HC,'seed':i*7+3,'cols':C,'rows':R,'res':[1600,900],'engine':'EEVEE','samples':48,'glow':1.1,'figures':fig_,'hl':[dict(tiles=blue,color='blue',**{'from':2,'to':90}),dict(tiles=red,color='red',**{'from':2,'to':90})],'camera':[[1,az,24,22,[0,.1,1.7]],[90,az,24,22,[0,.1,1.7]]],'video':False,'frame_no':30})
if __name__=='__main__': list(T(3).map(one,sys.argv[1:] or list(Z)))
