"""hud2.py : the game's own battle layout in the carved style, over any picture. HTML -> Chrome -> PNG"""
import sys,os,base64,io,subprocess,glob,json,shutil; sys.path.insert(0,'tools')
import numpy as np
from PIL import Image,ImageEnhance
from scipy import ndimage as nd
from plate import fit
P='cand/parts/'; CH='/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'
def uri(im,fmt='WEBP',q=90): b=io.BytesIO(); im.save(b,fmt,quality=q); return f'data:image/{fmt.lower()};base64,'+base64.b64encode(b.getvalue()).decode()
def strip(frac,w=640,h=44,seed=3,col=(150,16,30)):
    """health = a painted strip; the lost part shows bare bone"""
    r=np.random.default_rng(seed); n=np.asarray(Image.open('fig/_noise.png')).astype(np.float32)[seed*40:seed*40+h,:w]/255 if w<=1024 else 0
    x=np.linspace(0,1,w)[None].repeat(h,0); edge=x+(n-.5)*.16; k=np.clip((frac-edge)*w/2.2+.5,0,1); k=np.maximum(k,0) if frac<.999 else np.ones_like(k); loose=(n>.965)&(x<frac-.05); k=np.where(loose,0,k)
    bone=np.asarray(ImageEnhance.Brightness(fit(Image.open(P+'t20-bonewhite.png').convert('RGB'),w,h*4)).enhance(.62)).astype(np.float32)[:h]; g=np.asarray(fit(Image.open(P+'t5-oxblood.png').convert('L'),w,h*5)).astype(np.float32)[:h]/255; g=.75+(g-g.mean())*1.1; y=np.linspace(0,1,h)[:,None]; sh=(1.28-.62*y)[...,None]; paint=np.array(col,np.float32)*g[...,None]*sh
    lip=np.clip(np.roll(k,2,1)-k,0,1)+np.clip(np.roll(k,1,0)-k,0,1); out=bone*(1-k[...,None])*(1-.5*nd.gaussian_filter(k,3)[...,None])+paint*k[...,None]; rim=np.clip(k-np.roll(k,-2,1),0,1); out+=rim[...,None]*60; return Image.fromarray(out.clip(0,255).astype(np.uint8))
ICO=dict(sword='<path d="M4 20l3-1 11-11 2-5-5 2L4 16l-1 3zM5 13l6 6M3 21l3-3"/>',shield='<path d="M12 3l8 3v6c0 5-4 8-8 9-4-1-8-4-8-9V6z"/>',star='<path d="M12 2l2 8 8 2-8 2-2 8-2-8-8-2 8-2z"/>')
def ic(k,s=22): return f'<svg class=ic width={s} height={s} viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round" stroke-linecap="round">{ICO[k]}</svg>'
AB=[('Strike','3{sword}','4{sword}','5{sword}'),('Guarded Strike','','','2{sword} 3{shield}'),('Measured Strike','','','2{sword} 2{star}'),('Magic Missile','','','Small straight'),('Fireball','','','Large straight'),('Decisive Blow','','','4{star}')]
def page(bg,foe,fh,hero,hh,cards,phase='Round 3 &middot; Offense',dice='sword sword shield sword star',intent=None,glow=0,lit=0,compact=False,grids=None):
    im=fit(Image.open(bg).convert('RGB'),1920,1080); wood=ImageEnhance.Brightness(fit(Image.open(P+'t8b-rim.png').convert('RGB'),700,700)).enhance(.62); bone=Image.blend(fit(Image.open(P+'t20-bonewhite.png').convert('RGB'),420,420),Image.new('RGB',(420,420),(226,219,203)),.5)
    fr=lambda t: ''.join(t).format(**{k:ic(k) for k in ICO})
    ab=''.join(f'<div class="ab{" on" if i==lit else ""}"><b>{a[0]}</b><span>{"".join(f"<i>{fr(q)}</i>" for q in a[1:] if q)}</span></div>' for i,a in enumerate(AB) if not compact or i==lit)
    dd=''.join(f'<div class=die>{ic(k,40)}</div>' for k in dice.split())
    cs=''; n=len(cards)
    for i,c in enumerate(cards): t=i-(n-1)/2; cs+=f'<img class=card src="{uri(Image.open(c).convert("RGBA").resize((400,560),Image.LANCZOS))}" style="transform:translateX(-50%) rotate({0 if i==glow else t*4}deg);left:calc(50% + {t*150:.0f}px);bottom:{(14 if i==glow else -128-abs(t)**2*9):.0f}px;z-index:{5 if i==glow else i}">'
    ch=lambda q: f'{q[0]} / {q[1]}'+(' painted' if len(q)>3 else '')
    fpi=f'<span>{fh[3]}</span>' if len(fh)>3 else f'<span>Deck <b>{fh[0]-4}</b></span><span>Hand <b>4</b></span><span>Discard <b>0</b></span><span>Removed <b>{fh[1]-fh[0]}</b></span>'
    it=f'<div class=intent style="left:{intent[0]}px;top:{intent[1]}px"><div class=seal>{ic("sword",34)}<b>{intent[2]}</b></div><em>{intent[3]}</em></div>' if intent else ''
    gi=lambda i,al: f'<img class=gr style="{al}" src="{uri(grids[i])}">' if grids else ''
    bar=lambda i,q,sd: (f'<div class=gn><b>{q[0]}</b> of {q[1]} squares</div>' if grids else f'''<div class=hp><img src="{uri(strip(q[0]/q[1],seed=sd,**(dict(col=(92,28,96)) if len(q)>3 else {})),'PNG')}"><b>{ch(q)}</b></div>''')
    return f'''<!doctype html><meta charset=utf-8><style>*{{box-sizing:border-box;margin:0}}body{{width:1920px;height:1080px;overflow:hidden;background:#000 url({uri(im,q=94)}) 0 0/1920px 1080px;font-family:Baskerville,serif;color:#ecdfc6;position:relative}}
.v{{position:absolute;inset:auto 0 0 0;height:360px;background:linear-gradient(#0000,#000b)}}.pl{{position:absolute;background:url({uri(wood)}) center/cover;border:2px solid #7a5a30;box-shadow:0 0 0 4px #1b120c,0 0 0 6px #4a331c,0 16px 40px #000c,inset 0 0 60px #000a;border-radius:14px}}
.ph{{left:50%;top:22px;transform:translateX(-50%);background:url({uri(bone)}) center/cover;color:#2a1c16;font-size:30px;padding:9px 34px 11px;border-radius:8px}}
.foe{{right:34px;top:34px;width:430px;padding:16px 20px 16px}}.me{{right:34px;bottom:34px;width:430px;padding:16px 20px 16px}}h3{{font-weight:400;font-size:32px;display:flex;justify-content:space-between;align-items:center;margin-bottom:10px}}.pot{{width:46px;height:46px;border-radius:50%;background:radial-gradient(circle at 36% 30%,#c5585c,#7a0f1a 46%,#4b0a11);border:4px solid #8a6636;outline:4px solid #1b120c;display:grid;place-items:center;font-size:25px;color:#fff3e0}}
.hp{{position:relative;border:3px solid #1b120c;outline:2px solid #7a5a30;border-radius:5px;height:42px;overflow:hidden}}.hp img{{width:100%;height:100%;display:block}}.hp b{{position:absolute;inset:0;display:grid;place-items:center;font-size:25px;font-weight:400;text-shadow:0 2px 3px #000,0 0 8px #000}}.gr{{display:block;margin:0 auto 4px;max-width:100%}}.gn{{text-align:center;font-size:24px}}.gn b{{font-size:30px;font-weight:400;color:#fff3e0}}.pi{{display:flex;justify-content:space-between;margin-top:12px;font:18px "Helvetica Neue",sans-serif;color:#c9b99a}}.pi b{{color:#f1e5cc;font-weight:500}}
.brd{{left:34px;bottom:34px;width:452px;padding:16px 18px 12px}}.dice{{display:flex;gap:8px;margin-bottom:14px;align-items:center}}.die{{width:58px;height:58px;border-radius:12px;background:linear-gradient(145deg,#a5202c,#5d0c16);border:1px solid #d1666655;box-shadow:0 6px 12px #000a,inset 0 2px 3px #ff9a9a44,inset 0 -5px 8px #0006;display:grid;place-items:center;color:#f4e8cf}}.rl{{margin-left:auto;background:url({uri(bone)}) center/cover;color:#2a1c16;border-radius:6px;padding:7px 10px;font-size:20px;text-align:center;line-height:1.1}}
.ab{{display:flex;justify-content:space-between;align-items:center;font-size:25px;padding:7px 10px;border-top:1px solid #6b4d2a55}}.ab b{{font-weight:400}}.ab span{{display:flex;gap:20px;color:#d8c398;font-size:22px}}.ab i{{font-style:normal;display:flex;align-items:center;gap:3px}}.ab.on{{background:linear-gradient(90deg,#7d121fcc,#7d121f55);border-radius:6px;color:#fff4de}}.ab.on span{{color:#fff4de}}.ic{{vertical-align:middle}}
.card{{position:absolute;width:222px;transform-origin:50% 130%;filter:drop-shadow(0 10px 22px #000)}}
.intent{{position:absolute;transform:translate(-50%,-50%);text-align:center}}.seal{{display:inline-flex;align-items:center;gap:8px;background:radial-gradient(circle at 35% 30%,#a3202c,#5a0a13);border:3px solid #8a6636;outline:4px solid #160e0a;border-radius:40px;padding:6px 20px 6px 14px;color:#ffeeda;box-shadow:0 8px 20px #000c}}.seal b{{font-weight:400;font-size:36px}}.intent em{{display:block;font-style:normal;font-size:23px;margin-top:10px;text-shadow:0 2px 4px #000,0 0 12px #000}}</style>
<div class=v></div><div class="pl ph">{phase}</div>{it}
<div class="pl foe"><h3>{foe}<div class=pot>{fh[2]}</div></h3>{gi(0,"")}{bar(0,fh,5)}<div class=pi>{fpi}</div></div>
<div class="pl brd"><div class=dice>{dd}<div class=rl>Roll<br>2&nbsp;/&nbsp;3</div></div>{ab}</div>{cs}
<div class="pl me"><h3>{hero}<div class=pot>{hh[2]}</div></h3>{gi(1,"")}{bar(1,hh,9)}<div class=pi><span>Deck <b>{hh[0]-n-6}</b></span><span>Hand <b>{n}</b></span><span>Discard <b>6</b></span><span>Removed <b>{hh[1]-hh[0]}</b></span></div></div>'''
def shot(html,out):
    n=os.path.basename(out)[:-4]; h=os.path.abspath(f'hud/{n}.html'); open(h,'w').write(html); pr=os.path.abspath(f'hud/prof-{n}'); png=os.path.abspath(f'hud/{n}.png')
    subprocess.run([CH,'--headless=new',f'--user-data-dir={pr}','--hide-scrollbars','--window-size=1920,1080','--force-device-scale-factor=1',f'--screenshot={png}','file://'+h],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,timeout=60); Image.open(png).convert('RGB').crop((0,0,1920,1080)).save(out,quality=92); shutil.rmtree(pr,ignore_errors=True); print(out)
def cardpng(ids):
    import cards; o=[]
    for i in ids:
        g=glob.glob(f'cand/cards/{i}-*.png'); c=[c for c in cards.CARDS if c[0]==i][0]; q=f'hud/card-{i}.png'; a=g[0] if g else sorted(glob.glob('cand/under/u1*.png'))[-1]; k,m=cards.card(a,*c[1:]); k=k.convert('RGBA'); k.putalpha(m); k.save(q); o.append(q)
    return o
if __name__=='__main__':
    c=cardpng(['k03','k02','k01','k04','k05']); os.makedirs('out/final',exist_ok=True)
    shot(page('cand/stage/a02-bishop-party.png','The Hollow Bishop',(42,60,15),'The Knuckle-Smith',(27,40,20),c,intent=(1330,560,9,'Gnash'),glow=2),'out/final/screen-bishop.jpg')
