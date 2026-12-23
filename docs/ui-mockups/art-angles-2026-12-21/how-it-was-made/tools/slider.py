"""slider.py [D] : drag: colour -> bare -> his black. web/paint.html"""
import sys,io,base64,json,os; import numpy as np
from PIL import Image
D=sys.argv[1] if len(sys.argv)>1 else None
P=[('wax_revenant','Wax Revenant',60),('thorn_seamstress','Thorn Seamstress',55),('drowned_oracle','Drowned Oracle',50),('root_widow','Root Widow',45),('reef','Reef Breaker',50),('bellback','Bellback Pilgrim',50),('cairn','Cairnknuckle',55),('wanderer','The Wanderer',40)]
HH=640
def bb(im): return im.getchannel('A').point(lambda v:255 if v>90 else 0).getbbox()
def uri(im): b=io.BytesIO(); im.save(b,'WEBP',quality=74,method=6); return 'data:image/webp;base64,'+base64.b64encode(b.getvalue()).decode()
out=[]
for k,n,c in P:
    own=os.path.exists(f'fig/s-{k}-over.png'); A=Image.open(f'fig/m-f-{k}.png' if own else f'fig/{k}.png').convert('RGBA'); B=Image.open(f'fig/{k}_bare.png').convert('RGBA') if os.path.exists(f'fig/{k}_bare.png') else None; C=Image.open(f'fig/s-{k}-over.png' if own else f'fig/{k}over.png').convert('RGBA'); B=Image.open(f'fig/s-{k}-hollow.png').convert('RGBA') if own else B
    if B is None: B=Image.open(f'fig/{k}_w.png').convert('RGBA')
    if B.size!=A.size: B=B.resize(A.size,Image.LANCZOS)
    if C.size!=A.size: C=C.resize(A.size,Image.LANCZOS)
    a,b,q=[np.asarray(i.getchannel('A'))>90 for i in (A,B,C)]; iou=lambda x,y:(x&y).sum()/(x|y).sum(); print(k,A.size,'bare',round(iou(a,b),3),'over',round(iou(a,q),3))
    u=[f(v) for f,v in zip((min,min,max,max),zip(bb(A),bb(B),bb(C)))]; s=min(HH/(u[3]-u[1]),760/(u[2]-u[0])); sz=(round((u[2]-u[0])*s),round((u[3]-u[1])*s)); im=[i.crop(u).resize(sz,Image.LANCZOS) for i in (A,B,C)]
    t=im[0].copy(); t.thumbnail((110,110)); out.append(dict(n=n,c=c,w=sz[0],h=sz[1],i=[uri(i) for i in im],t=uri(t)))
html='''<!doctype html><html lang=en><head><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1"><title>Paint is health</title><style>
.pt{--p:var(--foreground,#e8dfcc);--m:var(--muted-foreground,#a59c8e);--l:var(--border,#3a332c);--red:#b3303c;color:var(--p);font:15px/1.45 var(--font-sans,-apple-system,"Helvetica Neue",sans-serif)}
.pt .st{background:radial-gradient(ellipse at 50% 62%,#5b5048 0,#2a2522 48%,#0d0b0b 100%);border-radius:6px;height:430px;display:flex;align-items:flex-end;justify-content:center;padding:18px 16px 20px;box-sizing:border-box}.pt canvas{max-width:100%;max-height:100%;object-fit:contain;filter:drop-shadow(0 14px 14px #0009)}
.pt .r{display:flex;justify-content:space-between;align-items:baseline;gap:12px;margin:12px 0 4px}.pt h2{font:400 26px/1.15 Baskerville,"Palatino Linotype",Georgia,serif;margin:0}.pt output{color:var(--m);text-align:right}
.pt input{width:100%;margin:8px 0 2px;accent-color:var(--red);height:28px}.pt .lb{display:grid;grid-template-columns:1fr 1fr 1fr;color:var(--m);font-size:13px}.pt .lb span:nth-child(2){text-align:center}.pt .lb span:nth-child(3){text-align:right}
.pt .li{display:grid;grid-template-columns:repeat(8,1fr);gap:8px;margin-top:14px}.pt .li button{border:1px solid var(--l);background:#1b1817;border-radius:6px;padding:6px;cursor:pointer;aspect-ratio:1;min-width:0}.pt .li img{width:100%;height:100%;object-fit:contain;display:block}.pt .li button[aria-pressed=true]{border-color:var(--red);box-shadow:0 0 0 1px var(--red)}.pt button:focus-visible,.pt input:focus-visible{outline:2px solid var(--red);outline-offset:2px}
@media(max-width:520px){.pt .li{grid-template-columns:repeat(4,1fr)}.pt .st{height:320px}}</style></head><body>'''+('<style>:root{color-scheme:dark}body{margin:0 auto;padding:44px 24px;max-width:860px;background:#0b0a0b}</style>' if False else '')+'''<div class=pt><div class=st><canvas id=c role=img aria-label="A carved piece"></canvas></div><div class=r><h2 id=n></h2><output id=o></output></div><input id=s type=range min=0 max=200 value=62 aria-label="How much paint is left"><div class=lb><span>Alive</span><span>Lost</span><span>His</span></div><div class=li id=l></div></div>
<script>(()=>{const X='''+json.dumps(out)+''';const $=i=>document.getElementById(i),cv=$('c'),g=cv.getContext('2d',{willReadFrequently:true});let cur=0,px=null,nz=null,W=0,H=0;
function rnd(s){return()=>{s=(s*16807)%2147483647;return s/2147483647}}
function noise(w,h,seed){const r=rnd(seed),o=new Float32Array(w*h);for(const [c,a] of [[95,1],[38,.75],[13,.5],[5,.28]]){const gw=Math.ceil(w/c)+2,gh=Math.ceil(h/c)+2,q=Array.from({length:gw*gh},r);for(let y=0;y<h;y++){const v=y/c,j=v|0,f=v-j,fy=f*f*(3-2*f);for(let x=0;x<w;x++){const u=x/c,i=u|0,e=u-i,fx=e*e*(3-2*e),k=j*gw+i;o[y*w+x]+=a*((q[k]*(1-fx)+q[k+1]*fx)*(1-fy)+(q[k+gw]*(1-fx)+q[k+gw+1]*fx)*fy)}}}
const s=Float32Array.from(o).sort();const rank=new Float32Array(1025);for(let i=0;i<=1024;i++)rank[i]=s[Math.min(s.length-1,(i/1024*s.length)|0)];for(let i=0;i<o.length;i++){let a=0,b=1024;while(b-a>1){const m=(a+b)>>1;rank[m]<=o[i]?a=m:b=m}o[i]=a/1024}return o}
function draw(){if(!px)return;const v=+$('s').value/100,k=v<=1?v:v-1,A=v<=1?px[0]:px[1],B=v<=1?px[1]:px[2],im=g.createImageData(W,H),d=im.data,t=k*1.02-.01;for(let i=0,p=0;i<nz.length;i++,p+=4){const n=nz[i],s=n<t?B:A,e=Math.abs(n-t)<.012&&k>.005&&k<.995?.55:1;d[p]=s[p]*e;d[p+1]=s[p+1]*e;d[p+2]=s[p+2]*e;d[p+3]=s[p+3]}g.putImageData(im,0,0);
const c=X[cur].c,left=Math.round(c*(1-Math.min(1,v)));$('o').textContent=v<1?left+' of '+c+' cards left':v<1.03?'No cards left. The Hand takes the piece.':v<1.97?'The Repainter is at work.':'His now. Set it free.'}
function pick(i){cur=i;const x=X[i];$('n').textContent=x.n;[...$('l').children].forEach((b,j)=>b.setAttribute('aria-pressed',j==i));Promise.all(x.i.map(u=>new Promise(r=>{const m=new Image;m.onload=()=>r(m);m.src=u}))).then(ms=>{if(cur!==i)return;W=x.w;H=x.h;cv.width=W;cv.height=H;px=ms.map(m=>{g.clearRect(0,0,W,H);g.drawImage(m,0,0);return g.getImageData(0,0,W,H).data});nz=noise(W,H,i*77+5);draw()})}
X.forEach((x,i)=>{const b=document.createElement('button');b.setAttribute('aria-label',x.n);b.innerHTML='<img alt="" src="'+x.t+'">';b.onclick=()=>pick(i);$('l').append(b)});$('s').oninput=draw;pick(0)})()</script></body></html>'''
open('web/paint.html','w').write(html); print(round(len(html)/1e6,2),'MB')
if D: open(f'{D}/paint-is-health.html','w').write(html.replace('<style>','<style>:root{color-scheme:dark}body{margin:0 auto;padding:44px 24px;max-width:860px;background:#0b0a0b}',1))
