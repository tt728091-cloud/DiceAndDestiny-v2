import re,json,base64,io,os,sys,numpy as np
from PIL import Image
S=os.getcwd(); lib=open('web/dl/package/build/three.module.min.js').read(); i=lib.rindex('export{'); ex=lib[i+7:lib.rindex('}')]
lib=lib[:i]+'window.THREE={'+','.join((f"{b.strip()}:{a.strip()}" if ' as ' in p else p.strip()+':'+p.strip()) for p in ex.split(',') for a,b in [p.split(' as ') if ' as ' in p else (p,p)])+'};'
def uri(im,q=86,fmt='WEBP'): b=io.BytesIO(); im.save(b,fmt,quality=q,method=4) if fmt=='WEBP' else im.save(b,fmt); return f'data:image/{fmt.lower()};base64,'+base64.b64encode(b.getvalue()).decode()
def fig(n,mx=900):
    c=Image.open(f'fig/{n}.png').convert('RGBA'); d=np.asarray(Image.open(f'fig/{n}_d.png')).astype(np.float32)/65535; bb=c.getchannel('A').point(lambda v:255 if v>60 else 0).getbbox(); bb=(max(0,bb[0]-6),max(0,bb[1]-6),min(c.width,bb[2]+6),min(c.height,bb[3]+6)); c=c.crop(bb); d=Image.fromarray((np.clip(d,0,1)*255).astype(np.uint8)).crop(bb); k=min(1,mx/max(c.size)); c=c.resize((round(c.width*k),round(c.height*k)),Image.LANCZOS); d=d.resize((c.width//2,c.height//2),Image.LANCZOS); r=dict(c=uri(c,84),d=uri(d.convert('RGB'),80))
    if os.path.exists(f'fig/{n}_bare.png'): r['b']=uri(Image.open(f'fig/{n}_bare.png').convert('RGB').crop(bb).resize(c.size,Image.LANCZOS),80)
    return r
P='cand/parts/'; tx=lambda f,w,h,q=78: uri(Image.open(P+f+'.png').convert('RGB').resize((w,h),Image.LANCZOS),q)
full='--page' in sys.argv; E=lambda n: os.path.exists(f'fig/{n}.png')
HN=dict(wanderer=('The Wanderer',0x8a1a24),smith=('Knuckle Smith',0x2f6a52),ashwidow=('Ash Widow',0x5c1c38),reader=('Bone Reader',0x6a1428),venom=('Venom',0x6a2a1c),curse=('Curse',0x4a2a66))
def hd(k):
    p={'p0':k+'-back','s0':k+'-strike'}; p={a:b for a,b in p.items() if E(b)}; return dict(key=k,name=HN[k][0],col=HN[k][1],n=p.get('p0',k),p=p)
FN=dict(reef=('Reef Crawler',3.1,0x2f7a6a),coffin=('Toll-Coffin',3.2,0x5a3a26),bishop=('The Hollow Bishop',3.3,0x2a2428),stairs=('The Understairs',3.2,0x5a3a26),rook=("The Rook's Tower",3.6,0x5a5246),heap=('The Knuckle Heap',3.1,0x9a8a68),oven=('The Oven Saint',2.9,0x5a2418),heron=('Gallows Heron',3.7,0x3a4a46),stag=('Tithe Stag',3.0,0x5a4a30),cairn=('Cairnknuckle',3.2,0x6a5636),loom=('Weeping Loom',3.1,0x6a1c24),longcase=('Longcase',3.4,0x4a2a1a),cup=('Cup-Mother',2.8,0x5a3020),sump=('Sump King',2.9,0x2f5a4a),bear=('The Quilted Bear',3.0,0x6a3a3a),door=('The Knocking Door',3.2,0x5a2018),belltree=('The Bell Tree',3.6,0x4a3a26))
def fd(k):
    p={'p0':k}
    p={a:b for a,b in p.items() if E(b)}; return dict(key=k,name=FN[k][0],h=FN[k][1],col=FN[k][2],n=k,p=p)
FO=list(FN) if full else ['reef','coffin','bishop','stairs','rook','cairn']; FO=[k for k in FO if E(k)]; HE=list(HN) if full else ['wanderer','smith','reader']
hero=lambda k,x,y,h=1.75: dict(**hd(k),x=x,y=y,h=h,role='hero')
foe=lambda k,x,y: dict(**fd(k),x=x,y=y,role='foe',big=1)
bk=lambda n: n+'-back' if E(n+'-back') else n
SC={
'harbour':dict(name='Drowned harbour',sky='#04100e',floor='peatwood',back='shore',rim='#3fcfae',rimI=2.2,hit='#6affc0',figs=[foe('reef',5.5,2.5),dict(n='thimble',x=1.5,y=1.5,h=1.9),hero('wanderer',3.5,5.5),dict(n=bk('ashwidow'),x=8.5,y=4.5,h=1.7),dict(n='bell',x=8.8,y=1.4,h=1.4,disc=False,sink=.12),dict(n='dice-stack',x=.8,y=3.4,h=1.5,disc=False,sink=.12)]),
'road':dict(name='Toll road',sky='#0a0607',floor='slate',back='road',rim='#c06a55',rimI=1.6,hit='#ff9a40',figs=[foe('coffin',5.5,2.5),hero('smith',3.5,4.5),dict(n=bk('ashwidow'),x=8.5,y=5.5,h=1.7),dict(n='milestone',x=8.6,y=1.4,h=1.4,disc=False,sink=.1),dict(n='stump',x=1.0,y=1.4,h=1.4,disc=False,sink=.1)]),
'chess':dict(name='Chapel',sky='#07090d',floor='marble',floor2='oxblood',back='chapel',rim='#8fb0e8',rimI=1.8,hit='#9ab4ff',figs=[foe('bishop',5.5,2.5),hero('reader',3.5,5.5),dict(n='choir',x=8.2,y=2.4,h=1.9),dict(n=bk('ashwidow'),x=7.5,y=5.5,h=1.7),dict(n='pillar',x=1.0,y=1.4,h=2.3,disc=False,sink=.15)]),
'hollow':dict(name='The Hollow Dark',sky='#000000',floor='hollow',broken=1,cols=12,rows=9,rough=.95,key='#ffe9cf',keyI=760,blue='#0a6fa8',red='#b3200c',rim='#9aa6b5',rimI=.7,hit='#ffffff',dist=19,look=1.1,figs=[dict(key='apology',name='The Apology',col=0x8a1420,stain=1,n='apology',p={'p0':'apology'},x=6.5,y=3.2,h=4.3,t=.2,e=.4,disc=False,role='foe',big=1),dict(n='veil',x=9.6,y=2.9,h=2.6,t=.2,e=.4,disc=False,big=1),hero('wanderer',3.5,6.5,1.5),dict(n=bk('ashwidow'),x=2.5,y=4.5,h=1.45)]),
}
heroes=[hd(k) for k in HE]; foes=[fd(k) for k in FO]; need={'hand-open','hand-pinch'}
for g in [g for s_ in SC.values() for g in s_['figs']]+heroes+foes: need|={g['n']}|set((g.get('p') or {}).values())
MX=820 if full else 640
os.makedirs('web/enc',exist_ok=True)
def cached(n):
    o=f'web/enc/{n}-{MX}.json'
    if os.path.exists(o) and os.path.getmtime(o)>max(os.path.getmtime(q) for q in (f'fig/{n}.png',f'fig/{n}_bare.png') if os.path.exists(q)): return n,json.load(open(o))
    v=fig(n,MX); json.dump(v,open(o,'w')); return n,v
from concurrent.futures import ThreadPoolExecutor
allfigs=dict(ThreadPoolExecutor(8).map(cached,sorted(need)))
DATA=dict(nz=uri(Image.open('fig/_noise.png').convert('L').convert('RGB').resize((512,512),Image.BILINEAR),92),scenes=SC,heroes=heroes,foes=foes,figs=allfigs,tex=dict(peatwood=tx('t3-peatwood',768,768),slate=tx('t1b-slate',768,768),marble=tx('t2-marble',768,768),oxblood=tx('t5-oxblood',768,768),hollow=tx('t7d-hollow',768,768),rim=tx('t8b-rim',512,512),shore=tx('b4-shorec',1280,540),road=tx('b1-roadc',1280,540),chapel=tx('b2b-chapel',1280,540)))
css='''*{box-sizing:border-box}body{margin:0;font-family:var(--font-sans,system-ui,sans-serif);color:var(--foreground,#e9e4da)}
#w{position:relative;border-radius:var(--radius,10px);overflow:hidden;background:#050505}#c{display:block;width:100%;aspect-ratio:16/10;cursor:grab;touch-action:pan-y}#c:active{cursor:grabbing}
nav{position:absolute;left:12px;top:12px;display:flex;gap:6px;flex-wrap:wrap}button{font:500 13px/1 inherit;font-family:inherit;color:#eae3d4;background:rgba(14,12,12,.72);border:1px solid rgba(234,227,212,.22);border-radius:7px;padding:9px 12px;cursor:pointer}button:hover{background:rgba(48,38,34,.85)}button[aria-pressed=true]{border-color:#c98b52;color:#ffd9ab}button:focus-visible{outline:2px solid #7fd0f5;outline-offset:2px}
nav.v{left:auto;right:12px}@media(max-width:640px){nav.v{top:56px}}#roll{position:absolute;right:12px;bottom:12px;background:#6d1214;border-color:#a8413a;padding:12px 18px;font-size:14px}#roll:hover{background:#861a1b}#pick{position:absolute;left:12px;bottom:12px;display:flex;gap:10px;flex-wrap:wrap}#pick .who{background:rgba(14,12,12,.72);border:1px solid rgba(234,227,212,.22);border-radius:7px;padding-bottom:7px}#pick span{display:flex;align-items:center;justify-content:space-between}#pick label{display:flex;flex-direction:column;gap:5px;padding:0 12px}#pick input{width:100%;margin:0;accent-color:#b5473d;height:14px;cursor:pointer}#pick small{font-size:12px;color:#cfc6b4;text-align:center}#pick b{font:500 13px/1 inherit;font-family:inherit;min-width:118px;text-align:center;color:#eae3d4}#pick button{border:0;background:none;padding:10px 11px}#say{position:absolute;left:0;right:0;bottom:104px;text-align:center;pointer-events:none;font-size:14px;color:#eae3d4;text-shadow:0 1px 4px #000}'''
html=f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Dice and Destiny: carved board</title><style>{css}{"html,body{height:100%;background:#050505}#w{border-radius:0;height:100vh}#c{aspect-ratio:auto;height:100vh}" if full else ""}</style></head><body><div id="w"><canvas id="c" aria-label="3D battle board. Drag to turn it."></canvas><nav>{"".join(f'<button data-k="{k}" aria-pressed="false">{v["name"]}</button>' for k,v in SC.items())}</nav><nav class="v"><button data-v="side" aria-pressed="false">Side-on</button><button data-v="over" aria-pressed="true">Overview</button><button data-v="high" aria-pressed="false">High</button></nav><div id="say" role="status"></div><div id="pick"><div class="who"><span><button data-s="hero" data-d="-1" aria-label="Previous hero">&#9664;</button><b id="hn">hero</b><button data-s="hero" data-d="1" aria-label="Next hero">&#9654;</button></span><label><input id="hr" type="range" min="2" max="100" value="100" aria-label="Paint left on the hero"><small id="hc"></small></label></div><div class="who"><span><button data-s="foe" data-d="-1" aria-label="Previous monster">&#9664;</button><b id="fn">monster</b><button data-s="foe" data-d="1" aria-label="Next monster">&#9654;</button></span><label><input id="fr" type="range" min="2" max="100" value="100" aria-label="Paint left on the monster"><small id="fc"></small></label></div></div><button id="roll">Roll and strike</button></div>
<script>(()=>{{{lib}}})()</script><script>const DATA={json.dumps(DATA)};{open("web/app.js").read()}</script></body></html>'''
o='web/board-page.html' if full else 'web/board.html'; open(o,'w').write(html); print(o,round(len(html)/1e6,2),'MB')
