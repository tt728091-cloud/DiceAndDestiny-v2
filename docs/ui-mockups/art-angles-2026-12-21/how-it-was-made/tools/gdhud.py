"""HUD layers for the Godot proof: transparent 1920x1080 PNGs from the same HTML, plus the hp strip rectangles"""
import sys,os,json,re,subprocess,shutil; sys.path.insert(0,'tools')
from hud2 import *
from PIL import Image
def snap(html,n):
    h=os.path.abspath(f'hud/L-{n}.html'); open(h,'w').write(html); pr=os.path.abspath(f'hud/profL-{n}'); png=os.path.abspath(f'hud/L-{n}.png')
    subprocess.run([CH,'--headless=new',f'--user-data-dir={pr}','--hide-scrollbars','--window-size=1920,1080','--force-device-scale-factor=1','--default-background-color=00000000',f'--screenshot={png}','file://'+h],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,timeout=60); shutil.rmtree(pr,ignore_errors=True); return Image.open(png).convert('RGBA').crop((0,0,1920,1080))
base=page('bl/tw_cairn_flatH.png','Cairnknuckle',(52,70,20),'The Knuckle-Smith',(31,40,25),[], 'PHASE','sword sword sword shield star',(960,400,11,'Bone Cleaver'),0,9)
base=re.sub(r'background:#000 url\([^)]*\) 0 0/1920px 1080px','background:transparent',base,1)
HIDE=lambda *k: '<style>'+''.join(f'{q}{{visibility:hidden!important}}' for q in k)+'</style>'
MAG='<style>.hp img,.hp b{visibility:hidden!important}.hp{background:#f0f!important}</style>'
J={}
def bbox(im): return im.getchannel('A').point(lambda v:255 if v>8 else 0).getbbox()
def layer(n,html,mag=False):
    im=snap(html,n)
    if mag:
        a=np.asarray(im); m=(a[...,0]>240)&(a[...,1]<20)&(a[...,2]>240); ys,xs=np.where(m); J[n+'_hp']=[int(xs.min()),int(ys.min()),int(xs.max()-xs.min()+1),int(ys.max()-ys.min()+1)]
    b=bbox(im); im.crop(b).save(f'gd/a/hud_{n}.png'); J[n]=[b[0],b[1],b[2]-b[0],b[3]-b[1]]; print(n,J[n])
V='.v,.ph,.intent,'
al='.v','.ph','.intent','.foe','.brd','.me'
only=lambda k: HIDE(*[q for q in al if q!=k])
nov='<style>.pi b,.pot{color:transparent!important;text-shadow:none!important}.die{visibility:hidden!important}</style>'
layer('foe',base+only('.foe')+MAG+nov,True); layer('me',base+only('.me')+MAG+nov,True); layer('brd',base+only('.brd')+nov)
layer('ph',base+only('.ph')+'<style>.ph{color:transparent!important;width:470px}</style>'); layer('intent',base+only('.intent')+'<style>.seal b,.intent em{color:transparent!important;text-shadow:none!important}</style>')
# one die per symbol, taken from the tray; ability-row highlight; compact tray
for i,k in enumerate(('sword','shield','star')):
    p=page('bl/tw_cairn_flatH.png','x',(1,2,3),'y',(1,2,3),[],'P',k); p=re.sub(r'background:#000 url\([^)]*\) 0 0/1920px 1080px','background:transparent',p,1); layer('die_'+k,p+HIDE('.v','.ph','.foe','.me','.brd')+'<style>.die{visibility:visible!important}</style>')
c=page('bl/tw_cairn_flatH.png','x',(1,2,3),'y',(1,2,3),[],'P','sword',compact=True,lit=0); c=re.sub(r'background:#000 url\([^)]*\) 0 0/1920px 1080px','background:transparent',c,1); layer('brdc',c+only('.brd')+nov)
# lit row (Strike) alone
l=page('bl/tw_cairn_flatH.png','x',(1,2,3),'y',(1,2,3),[],'P','sword',lit=0); l=re.sub(r'background:#000 url\([^)]*\) 0 0/1920px 1080px','background:transparent',l,1); layer('row',l+HIDE('.v','.ph','.foe','.me','.brd')+'<style>.ab.on{visibility:visible!important}</style>')
for i,q in enumerate(cardpng('k02 k01 k03 k04 k07'.split())): Image.open(q).convert('RGBA').resize((480,672),Image.LANCZOS).save(f'gd/a/card{i}.png')
Image.open('cand/parts/t20-bonewhite.png').convert('RGB').resize((640,640)).crop((0,100,640,164)).point(lambda v:int(v*.62)).save('gd/a/strip_bare.png'); strip(1.0,640,64,seed=5).save('gd/a/strip_paint.png')
# dice symbols as white-on-black atlas: sword | shield | star
svg=''.join(f'<svg x="{i*256}" width="256" height="256" viewBox="-3 -3 30 30" fill="none" stroke="#fff" stroke-width="2.1" stroke-linejoin="round" stroke-linecap="round">{ICO[k]}</svg>' for i,k in enumerate(('sword','shield','star')))
open('hud/atlas.html','w').write(f'<body style="margin:0;background:#000"><svg width=768 height=256>{svg}</svg>'); subprocess.run([CH,'--headless=new',f'--user-data-dir={os.path.abspath("hud/profA")}','--hide-scrollbars','--window-size=768,256','--force-device-scale-factor=1',f'--screenshot={os.path.abspath("gd/a/symbols.png")}','file://'+os.path.abspath('hud/atlas.html')],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,timeout=60); shutil.rmtree('hud/profA',ignore_errors=True)
Image.open('gd/a/symbols.png').convert('L').crop((0,0,768,256)).save('gd/a/symbols.png'); json.dump(J,open('gd/a/hud.json','w')); print(J)
