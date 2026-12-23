"""stills framed to leave room for the HUD: Hollow Dark side-on / overview, The Sum"""
import sys; sys.path.insert(0,'tools')
import bestiary_h as BH, boss
from battle import *
def hollow(k,mon='apology',h=4.6,trio=('wanderer','ashwidow','curse'),pl=.45,bg=('weight','veil')):
    mk=dict(HK); mk.update(peel=[[1,pl],[90,pl]],bare=f'fig/{stain3(mon,list(trio))}.png'); C,R=12,9
    if k=='flat': fig_=[f(mon,8.3,4.6,h,**mk)]+[f(a+s,x,y,1.95) for a,s,(x,y) in zip(trio,('-chip','-back','-back'),((4.5,5.4),(3.2,4.9),(1.9,5.4)))]+[f(bg[0],2.2,-1.4,5.0,**HK),f(bg[1],13.2,-1.6,5.6,**HK)]; cam=[0,7,20.2,[.1,-.6,1.85]]; hl=[]
    else:
        mp=(5.6,3.2); hs=((3.5,4.5),(5.5,6.5),(8.5,4.5)); fig_=[f(mon,*mp,h,**mk)]+[f(a+s,x,y,1.6) for a,s,(x,y) in zip(trio,('-chip','-back','-back'),hs)]+[f(bg[0],-1.0,-1.6,5.2,**HK),f(bg[1],13.0,-2.2,5.6,**HK)]; cam=[-6,27,26.5,[.1,-.5,1.6]]
        occ={(int(x),int(y)) for x,y in hs}; red=[[x,y] for x in (4,5,6) for y in (4,5)]; blue=[[x,y] for x in range(C) for y in range(R) if 0<abs(x-5)+abs(y-6)<=2 and (x,y) not in occ and [x,y] not in red and y>3]; hl=[dict(tiles=blue,color='blue',**{'from':2,'to':90}),dict(tiles=red,color='red',**{'from':2,'to':90})]
    return {**W,**HC,'seed':3,'cols':C,'rows':R,'res':[1920,1080],'engine':'EEVEE','samples':64,'glow':1.1,'figures':fig_,'hl':hl,'camera':[[1,*cam],[90,*cam]],'video':False,'frame_no':30}
def thesum():
    blue=[[x,y] for x in range(13) for y in range(10) if 0<abs(x-6)+abs(y-8)<=2 and y<10 and (x,y) not in {(5,8),(8,8)}]; red=[[x,y] for x in (2,3,9,10) for y in (6,7)]
    return boss.cfgb([-6,19,39.5,[0,-1.2,2.35]],hl=[dict(tiles=blue,color='blue',**{'from':2,'to':90}),dict(tiles=red,color='red',**{'from':2,'to':90})])
J=dict(hd_flat=lambda: hollow('flat'),hd_over=lambda: hollow('over'),sumH=thesum,ladder_over=lambda: hollow('over','ladder',5.0,('smith','reader','ashwidow'),.2,('apology','chapelb')))
if __name__=='__main__': list(T(2).map(lambda n: render('tw_'+n,**J[n]()),sys.argv[1:] or list(J)))
