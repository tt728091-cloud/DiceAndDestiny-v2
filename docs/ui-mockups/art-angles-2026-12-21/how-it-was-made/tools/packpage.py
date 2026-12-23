"""packpage.py [D] : each boss with its own minions; switch between side-on and overview. web/packs.html and D/your-battles.html"""
import sys,os,io,base64,json; sys.path.insert(0,'tools')
from PIL import Image
from packlist import Z2
D=sys.argv[1] if len(sys.argv)>1 else None
NM=lambda k:' '.join(w.capitalize() for w in k.replace('m-','').replace('f-','').replace('_','-').split('-'))
F={'mregent':'Drowned Regent','mdiver':'Bell Diver','mbrine':'Brine Mask','mribbon':'Ribbon Eel'}
def name(k): return F.get(k) or NM(k)
ks=[k for k in Z2 if os.path.exists(f'bl/pk_{k}_top.png') and os.path.exists(f'bl/pk_{k}_eye.png')]
def uri(p,w,q): im=Image.open(p).convert('RGB').resize((w,round(w*9/16)),Image.LANCZOS); b=io.BytesIO(); im.save(b,'WEBP',quality=q,method=6); return 'data:image/webp;base64,'+base64.b64encode(b.getvalue()).decode()
def data(small):
    o=[]
    for k in ks:
        m=[]; [m.append(name(q[0])) for q in Z2[k][4] if name(q[0]) not in m]
        o.append(dict(n=Z2[k][0].replace('The ',''),m=m,**{v:(uri(f'bl/pk_{k}_{v}.png',1120,66) if small else f'overnight/scenes/pack-{k}-{v}.jpg') for v in ('eye','top')},t=uri(f'bl/pk_{k}_eye.png',150,55)))
    return o
css='''.pa{--p:var(--foreground,#e8dfcc);--m:var(--muted-foreground,#a59c8e);--l:var(--border,#3a332c);--red:#b3303c;color:var(--p);font:15px/1.45 var(--font-sans,-apple-system,"Helvetica Neue",sans-serif)}
.pa .st{position:relative;aspect-ratio:16/9;border-radius:6px;overflow:hidden;background:#0b0a0b}.pa .st img{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;transition:opacity .35s;opacity:0}.pa .st img.on{opacity:1}
.pa .r{display:flex;justify-content:space-between;align-items:flex-end;gap:14px;margin:12px 0 14px;flex-wrap:wrap}.pa h2{font:400 28px/1.15 Baskerville,"Palatino Linotype",Georgia,serif;margin:0}.pa .r p{margin:2px 0 0;color:var(--m)}
.pa .sw{display:flex;border:1px solid var(--l);border-radius:8px;overflow:hidden}.pa .sw button{border:0;background:none;color:var(--p);font:inherit;padding:8px 16px;cursor:pointer}.pa .sw button[aria-pressed=true]{background:var(--p);color:var(--background,#0b0a0b)}
.pa .li{display:grid;grid-template-columns:repeat(auto-fill,minmax(min(30%,118px),1fr));gap:8px}.pa .li button{border:0;padding:0;background:none;color:var(--m);font:inherit;font-size:12.5px;line-height:1.25;text-align:left;cursor:pointer;min-width:0}.pa .li img{display:block;width:100%;aspect-ratio:16/9;object-fit:cover;border-radius:4px;margin-bottom:4px;outline:2px solid transparent;outline-offset:1px}.pa .li button[aria-pressed=true]{color:var(--p)}.pa .li button[aria-pressed=true] img{outline-color:var(--red)}
.pa button:focus-visible{outline:2px solid var(--red);outline-offset:2px}@media(prefers-reduced-motion:reduce){.pa .st img{transition:none}}'''
def page(small):
    d=data(small)
    b=f'''<style>{css}</style><div class=pa>{"" if small else '<h1 style="font:400 52px/1.1 Baskerville,Georgia,serif;margin:0 0 14px">Your battles, carved</h1>'}<div class=st><img id=a class=on alt=""><img id=b alt=""></div><div class=r><div><h2 id=n></h2><p id=m></p></div><div class=sw role=group aria-label=Camera><button data-v=eye aria-pressed=false>Side-on</button><button data-v=top aria-pressed=true>Overview</button></div></div><div class=li id=l></div></div>
<script>(()=>{{const X={json.dumps(d)};const $=i=>document.getElementById(i);let k=0,v='top',f=0;const im=[$('a'),$('b')],sw=[...document.querySelectorAll('.pa .sw button')];
function show(){{const n=im[1-f],src=X[k][v];n.onload=()=>{{n.classList.add('on');im[f].classList.remove('on');f=1-f;n.onload=null}};n.src=src;n.alt=X[k].n+', '+(v=='top'?'overview':'side-on');$('n').textContent=X[k].n;$('m').textContent='with '+X[k].m.join(', ');sw.forEach(b=>b.setAttribute('aria-pressed',b.dataset.v==v));[...$('l').children].forEach((b,i)=>b.setAttribute('aria-pressed',i==k))}}
X.forEach((x,i)=>{{const b=document.createElement('button');b.innerHTML='<img alt="" src="'+x.t+'">'+x.n;b.onclick=()=>{{k=i;show()}};$('l').append(b)}});sw.forEach(b=>b.onclick=()=>{{v=b.dataset.v;show()}});show()}})()</script>'''
    return '<!doctype html><html lang=en><head><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1"><title>Your battles, carved</title>'+('' if small else '<style>:root{color-scheme:dark}body{margin:0 auto;padding:44px clamp(16px,4vw,48px) 60px;max-width:1300px;background:#0b0a0b}</style>')+f'</head><body>{b}</body></html>'
h=page(True); open('web/packs.html','w').write(h); print(len(ks),'battles',round(len(h)/1e6,2),'MB')
if D: open(f'{D}/your-battles.html','w').write(page(False)); print('page')
