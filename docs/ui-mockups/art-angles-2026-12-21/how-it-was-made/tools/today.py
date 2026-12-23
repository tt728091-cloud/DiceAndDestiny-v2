"""the same fight today and tonight"""
import sys,os; sys.path.insert(0,'tools')
from battle import *
from twoways import W
from PIL import Image,ImageDraw
C=BD('t19-greystone','b20-moor',rim_col=(.75,.3,.28))
def sc(k):
    if k=='flat': figs=[f('m-f-venom',2.7,3.7,2.2),f('m-f-blade_warden',7.0,3.3,3.35),prop('p26-standing-stones',9.6,1.0,1.8),prop('milestone',.3,1.0,1.4)]; cam=[0,7,17.6,[.15,-.2,.95]]; hl=[]
    else:
        figs=[f('m-f-venom',3.5,4.5,2.0),f('m-f-blade_warden',6.6,2.6,3.5),f('m-shroud-grub',5.0,1.4,1.3),f('m-webshoe-toad',8.4,4.6,1.4),prop('p26-standing-stones',1.0,1.3,1.8),prop('milestone',9.3,1.2,1.4)]; cam=[-6,29,23.5,[.1,-.9,.55]]
        blue=[[x,y] for x in range(10) for y in range(7) if 0<abs(x-3)+abs(y-4)<=2 and [x,y]!=[4,4] and [x,y]!=[5,4]]; hl=[dict(tiles=blue,color='blue'),dict(tiles=[[4,4],[5,4],[6,4]],color='red')]
    return {**W,**C,'bd_h':14,'bd_w':31,'ambient':(.002,.002,.003),'seed':77,'cols':10,'rows':7,'res':[1920,1080],'engine':'EEVEE','samples':64,'glow':1.1,'floor_rough':.8,'figures':figs,'hl':[{**h,'from':2,'to':90} for h in hl],'camera':[[1,*cam],[90,*cam]],'video':False,'frame_no':30}
def board():
    from plate import F,G
    im=Image.new('RGB',(2400,1530),(11,10,11)); d=ImageDraw.Draw(im); w,h=1156,650
    for i,(a,t) in enumerate((('out/today_flat_hud.jpg','Today, side-on'),('out/today_grid_hud.jpg','Today, on the grid'),('out/final/screen-today-flat.jpg','Tonight, side-on'),('out/final/screen-today-over.jpg','Tonight, on the grid'))):
        x=36+(i%2)*(w+16); y=24+(i//2)*(h+92); im.paste(Image.open(a).convert('RGB').resize((w,h),Image.LANCZOS),(x,y)); d.text((x+2,y+h+10),t,font=F(38),fill=(236,228,210))
    im.save('out/final/today-and-tonight.jpg',quality=90)
if __name__=='__main__':
    for k in ('flat','over'): render('td_'+k,**sc(k))
    import screens as s
    s.SC={'today-flat':('bl/td_flat.png','Blade Warden',(15,15,0),'Venom',(12,12,15),'k03 k02 k04 k01 k05','Round 1 &middot; Offense','sword sword sword shield star',(1090,235,8,'Grave Cut'),1,0,False),'today-over':('bl/td_over.png','Blade Warden',(15,15,0),'Venom',(12,12,15),'k03 k02 k04 k01 k05','Round 1 &middot; Offense','sword sword sword shield star',(1290,190,8,'Grave Cut'),1,0,True)}
    need=sorted({c for v in s.SC.values() for c in v[5].split()}); cp=dict(zip(need,s.cardpng(need)))
    for k,(bg,foe,fh,he,hh,cs,ph,di,it,gl,li,co) in s.SC.items(): s.shot(s.page(bg,foe,fh,he,hh,[cp[c] for c in cs.split()],ph,di,it,gl,li,co,None),f'out/final/screen-{k}.jpg')
    board()
