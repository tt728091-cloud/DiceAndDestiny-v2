"""sharppage.py : before/after page. web/sharper.html for the chat, D/sharper-2026-12-22/compare.html to keep"""
import os,io,base64,json,sys
from PIL import Image,ImageFilter
import numpy as np
D='/Users/daddymere/games/Dice-and-Destiny-v2/docs/ui-mockups/art-angles-2026-12-21/sharper-2026-12-22'
def uri(im,q=86):
    b=io.BytesIO(); im.convert('RGB').save(b,'WEBP',quality=q,method=6); return 'data:image/webp;base64,'+base64.b64encode(b.getvalue()).decode()
O=lambda p:Image.open(p).convert('RGB')
def crop(p,box,w,h):      # box centre x,y and width as fractions of the picture
    im=O(p); W,H=im.size; cw=box[2]*W; ch=cw*h/w; x,y=box[0]*W-cw/2,box[1]*H-ch/2; return im.resize((w,h),Image.LANCZOS,box=(max(x,0),max(y,0),min(x+cw,W),min(y+ch,H)))
old='bl/pk_salt_top.png'; new='gd3/shot_salt4k.png'
pairs=[('Drowned Regent',(.52,.235,.17),(.515,.235,.19)),('Bell Diver',(.288,.47,.15),(.292,.46,.17)),('Brine Mask',(.735,.40,.13),(.735,.40,.13)),('Scout, from behind',(.393,.765,.14),(.393,.755,.15))]
P=[dict(n=n,a=uri(crop(old,a,900,900),84),b=uri(crop(new,b,900,900),84)) for n,a,b in pairs]
def r(p,box): return uri(crop(p,box,840,840),82)
R=[('What you saw','Dark paintings pushed into raised shapes, with lens blur on top.','No',r(old,(.52,.27,.21))),
('Same pieces, 4K, no lens blur','A little crisper. The arms and bowl still look melted.','No',r('bl/s1_1_4k_nodof.png',(.52,.27,.21))),
('AI sharpening on top','Harder edges on the same melted shapes.','No',r('up/crop_out.png',(.44,.43,.42))),
('Flat pictures on a real board','Very crisp, and quick to make. The camera can never turn.','Fixed camera',r('b3/cards.png',(.515,.42,.235))),
('True 3D models, painted','Crisp from every side, and it runs live in Godot.','Winner',r(new,(.52,.27,.21)))]
names=[('mregent-768o','Drowned Regent'),('cairn-c','Cairnknuckle'),('mdiver-s','Bell Diver'),('mbrine-s','Brine Mask'),('mribbon-s','Ribbon Eel'),('widow-s','Root Widow'),('pillar-s','Mourning Pillar'),('cradle-s','The Cradle'),('ram-s','Cairn Ram'),('wanderer-s','Scout'),('ashwidow-s','Ash Widow')]
SP=[]
for k,n in names:
    fs=[f'gd3/spin/{k}_{i:02d}.png' for i in range(24)]
    if not all(map(os.path.exists,fs)): print('no turntable',k); continue
    F=[O(f) for f in fs]; m=np.max([np.asarray(f).max(2) for f in F],0)>16; ys,xs=np.where(m); W=F[0].width; c=W/2; hw=max(c-xs.min(),xs.max()-c); hh=(ys.max()-ys.min())/2; cy=(ys.max()+ys.min())/2; s=max(hw,hh)*1.05
    SP.append(dict(n=n,f=[uri(f.resize((760,760),Image.LANCZOS,box=(max(c-s,0),max(cy-s,0),min(c+s,W),min(cy+s,W))),78) for f in F]))
css='''.sh{color:var(--foreground,#e8dfcc);font:15px/1.5 var(--font-sans,-apple-system,"Helvetica Neue",sans-serif)}.sh h2{font-weight:600;font-size:19px;line-height:1.3;margin:36px 0 4px}.sh h2:first-child{margin-top:0}.sh p{margin:0 0 12px;color:var(--muted-foreground,#a59c8e);max-width:62ch}
.sh .ba{position:relative;border-radius:var(--radius,8px);overflow:hidden;touch-action:pan-y;cursor:ew-resize;background:#0b0a0b;user-select:none;-webkit-user-select:none}.sh .ba img{display:block;width:100%;height:100%;object-fit:cover;pointer-events:none}.sh .ba .o{position:absolute;inset:0;clip-path:inset(0 calc(100% - var(--x,50%)) 0 0)}.sh .ba .l{position:absolute;top:0;bottom:0;left:var(--x,50%);width:2px;margin-left:-1px;background:#fff}.sh .ba .l:after{content:"";position:absolute;top:50%;left:50%;width:34px;height:34px;margin:-17px;border-radius:50%;background:#fff;box-shadow:0 1px 6px #0009}.sh .ba .l:before{content:"";position:absolute;z-index:1;top:50%;left:50%;width:14px;height:10px;margin:-5px -7px;background:linear-gradient(#111,#111) 0 0/2px 100% no-repeat,linear-gradient(#111,#111) 100% 0/2px 100% no-repeat}
.sh .t{position:absolute;bottom:10px;padding:3px 9px;border-radius:5px;background:#000b;color:#fff;font-size:13px}.sh .ba input{position:absolute;inset:0;width:100%;height:100%;opacity:0;cursor:ew-resize;margin:0}.sh .ba:focus-within{outline:2px solid var(--ring,#6aa0ff);outline-offset:2px}
.sh .tabs{display:flex;flex-wrap:wrap;gap:6px;margin:10px 0 0}.sh .tabs button{border:1px solid var(--border,#3a332c);background:none;color:inherit;font:inherit;font-size:14px;padding:6px 12px;border-radius:var(--radius,8px);cursor:pointer}.sh .tabs button[aria-pressed=true]{background:var(--foreground,#e8dfcc);color:var(--background,#111);border-color:transparent}.sh button:focus-visible{outline:2px solid var(--ring,#6aa0ff);outline-offset:2px}
.sh .g{display:grid;grid-template-columns:repeat(6,1fr);gap:18px 12px}.sh figure{margin:0;grid-column:span 2}.sh figure:nth-child(n+4){grid-column:span 3}.sh figure img{width:100%;aspect-ratio:1;object-fit:cover;border-radius:var(--radius,8px);display:block;cursor:zoom-in}.sh figure b{display:block;font-weight:600;margin-top:8px;line-height:1.3}.sh figure span{color:var(--muted-foreground,#a59c8e);font-size:14px;line-height:1.4;display:block;margin-top:2px}.sh figure.w img{outline:2px solid var(--success,#4a9d6a);outline-offset:-2px}
.sh .sp{position:relative;border-radius:var(--radius,8px);overflow:hidden;background:#000;aspect-ratio:1;max-width:640px;margin:0 auto;cursor:grab;touch-action:pan-y;user-select:none;-webkit-user-select:none}.sh .sp:active{cursor:grabbing}.sh .sp canvas{width:100%;height:100%;display:block}.sh .sp:focus-visible{outline:2px solid var(--ring,#6aa0ff)}
@media(max-width:560px){.sh figure,.sh figure:nth-child(n+4){grid-column:span 3}.sh figure:last-child{grid-column:span 6}}'''
def page(full):
    A,B=uri(O(old),88),uri(O(new).resize((2400,1350),Image.LANCZOS),84)
    b=f'''<style>{css}</style><div class=sh>
<h2>The same battle, before and after</h2><p>Drag across. The "after" side is a live Godot scene, not a rendered still.</p>
<div class=ba id=m style="aspect-ratio:16/9"><img src="{B}" alt="After: the Drowned Regent battle with true 3D pieces"><div class=o><img src="{A}" alt="Before: the same battle, softer"></div><div class=l></div><span class=t style="left:10px">Before</span><span class=t style="right:10px">After</span><input type=range min=0 max=100 value=50 aria-label="Before and after"></div>
<h2>Up close</h2><p>The same piece from each picture. The old one was 1920 pixels wide, the new one is 4K.</p>
<div class=ba id=c style="aspect-ratio:1;max-width:640px;margin:0 auto"><img id=cb alt="After"><div class=o><img id=ca alt="Before"></div><div class=l></div><span class=t style="left:10px">Before</span><span class=t style="right:10px">After</span><input type=range min=0 max=100 value=50 aria-label="Before and after, close up"></div><div class=tabs id=ct style="justify-content:center"></div>
<h2>What I tried</h2><p>Five ways to get the same boss sharper.</p>
<div class=g>{"".join(f'<figure{" class=w" if v=="Winner" else ""}><img src="{u}" alt="{n}"><b>{i+1}. {n}</b><span>{d}</span></figure>' for i,(n,d,v,u) in enumerate(R))}</div>
<h2>Turn them around</h2><p>Drag to spin. Every piece now has a real back.</p>
<div class=sp id=s tabindex=0 role=img aria-label="Turntable. Use the arrow keys to turn."><canvas width=760 height=760></canvas></div><div class=tabs id=st style="justify-content:center"></div></div>
<script>(()=>{{const $=i=>document.getElementById(i),P={json.dumps(P)},S={json.dumps(SP)};
document.querySelectorAll('.sh .ba').forEach(e=>{{const r=e.querySelector('input'),f=()=>e.style.setProperty('--x',r.value+'%');r.oninput=f;const mv=v=>{{const b=e.getBoundingClientRect();r.value=Math.max(0,Math.min(100,(v.clientX-b.left)/b.width*100));f()}};e.addEventListener('pointerdown',v=>{{mv(v);e.setPointerCapture(v.pointerId);r.focus({{preventScroll:true}});v.preventDefault()}});e.addEventListener('pointermove',v=>{{if(v.buttons)mv(v)}});f()}});
const tabs=(el,X,go)=>X.forEach((x,i)=>{{const b=document.createElement('button');b.textContent=x.n;b.onclick=()=>{{[...el.children].forEach(c=>c.setAttribute('aria-pressed',c===b));go(i)}};b.setAttribute('aria-pressed',i==0);el.append(b)}});
const pc=i=>{{$('ca').src=P[i].a;$('cb').src=P[i].b;$('ca').alt=P[i].n+', before';$('cb').alt=P[i].n+', after'}};tabs($('ct'),P,pc);pc(0);
const cv=$('s').querySelector('canvas'),x=cv.getContext('2d');let I=[],a=0,held=false,seen=false,touched=false,k=0;const draw=()=>{{const im=I[((Math.round(a)%24)+24)%24];if(im&&im.complete)x.drawImage(im,0,0,760,760)}};
const ld=i=>{{k=i;I=S[i].f.map(u=>{{const m=new Image();m.onload=draw;m.src=u;return m}})}};tabs($('st'),S,ld);if(S.length)ld(0);
let lx=0;const s=$('s');s.onpointerdown=v=>{{held=touched=true;lx=v.clientX;s.setPointerCapture(v.pointerId)}};s.onpointermove=v=>{{if(held){{a+=(v.clientX-lx)/18;lx=v.clientX;draw()}}}};s.onpointerup=s.onpointercancel=()=>held=false;s.onkeydown=v=>{{if(v.key=='ArrowLeft'||v.key=='ArrowRight'){{touched=true;a+=v.key=='ArrowRight'?1:-1;draw();v.preventDefault()}}}};
if(!matchMedia('(prefers-reduced-motion:reduce)').matches){{new IntersectionObserver(e=>seen=e[0].isIntersecting).observe(s);setInterval(()=>{{if(seen&&!touched){{a+=1;draw()}}}},130)}}
}})()</script>'''
    return '<!doctype html><html lang=en><head><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1"><title>Sharper: before and after</title>'+('<style>:root{color-scheme:dark}body{margin:0 auto;padding:32px 20px;max-width:1100px;background:#100e0f}</style>' if full else '')+'</head><body>'+b+'</body></html>'
for full,o in ((False,'web/sharper.html'),(True,D+'/compare.html')):
    h=page(full); open(o,'w').write(h); print(o,round(len(h)/1e6,2),'MB')
