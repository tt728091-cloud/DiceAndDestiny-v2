"""yours.py [D] : every one of the game's own creatures, carved. web/yours.html (chat) and D/your-creatures.html (page). Click = the drawing in the game today."""
import sys,os,io,re,base64,html,glob; sys.path.insert(0,'tools')
import numpy as np
from PIL import Image
D=sys.argv[1] if len(sys.argv)>1 else None
G='/Users/daddymere/games/Dice-and-Destiny-v2/dice-and-destiny-client/assets/battle/minions'
NM=lambda k:' '.join(w.capitalize() for w in k.replace('_','-').split('-'))
have={os.path.basename(p)[:-4] for p in glob.glob('cand/mine/*.png') if '.tmp' not in p}
first={'mbrine':'brine-mask','mdiver':'bell-diver','mregent':'drowned-regent','mribbon':'ribbon-eel'}
fam=[]
for b in sorted(os.listdir(G)):
    if not os.path.isdir(f'{G}/{b}'): continue
    ks=[f'f-{b}'] if f'f-{b}' in have else []
    for m in sorted(os.listdir(f'{G}/{b}')):
        if not m.endswith('.png'): continue
        s=m[:-4].replace('_','-')
        for c in (s,f'{s}-{b.split("_")[0]}'):
            if c in have and c not in ks: ks.append(c); break
    if ks: fam.append((NM(b),ks))
used={k for _,v in fam for k in v}; rest=sorted(have-used)
salt=[k for k in ('drowned-regent','bell-diver','brine-mask','ribbon-eel') if k in rest]; lone=[k for k in rest if k not in salt]
fam=[('The Drowned',salt)]+[('Your fighters',[k for k in lone if k.startswith('f-')]),*fam]
big=[f for f in fam if len(f[1])>1 or f[0].startswith(('The Salt','Your'))]; one=[k for f in fam if f not in big for k in f[1]]; fam=[(a,b+one) if a=='Your fighters' else (a,b) for a,b in big]
left=[k for k in lone if not k.startswith('f-')]
if left: fam.append(('Others',left))
fam=[f for f in fam if f[1]]
def ref(k): 
    p=f'refs/mine/{k[2:] if k.startswith("f-") else k}.png'; return p if os.path.exists(p) else None
def crop(p,k,r,w,h):
    a=Image.open(p).convert('RGB'); q=np.asarray(a)
    f=f'fig/m-{k}.png'
    if not r and os.path.exists(f): bb=Image.open(f).getchannel('A').point(lambda v:255 if v>90 else 0).getbbox(); fw,fh=Image.open(f).size; bb=[bb[0]*a.width/fw,bb[1]*a.height/fh,bb[2]*a.width/fw,bb[3]*a.height/fh]
    elif r: m=np.abs(q.astype(int)-np.array([74,68,62])).sum(2)>30; ys=np.where(m.any(1))[0]; xs=np.where(m.any(0))[0]; bb=[xs[0],ys[0],xs[-1],ys[-1]]
    else: bb=[0,0,a.width,a.height]
    pad=.06*max(bb[2]-bb[0],bb[3]-bb[1]); s=min(w/(bb[2]-bb[0]+2*pad),h/(bb[3]-bb[1]+2*pad)); cx=(bb[0]+bb[2])/2; cy=(bb[1]+bb[3])/2
    if not r: s=max(s,w/a.width,h/a.height); cx=min(max(cx,w/2/s),a.width-w/2/s); cy=min(max(cy,h/2/s),a.height-h/2/s)
    ix=np.clip(np.arange(round(cx-w/2/s),round(cx-w/2/s)+round(w/s)),0,a.width-1); iy=np.clip(np.arange(round(cy-h/2/s),round(cy-h/2/s)+round(h/s)),0,a.height-1)
    return Image.fromarray(q[iy][:,ix]).resize((w,h),Image.LANCZOS)
def uri(im,q,lift):
    if lift: im=im.point([round(255*min(1,(i/255)**.82*1.08)) for i in range(256)]*3)
    b=io.BytesIO(); im.save(b,'WEBP',quality=q,method=6); return 'data:image/webp;base64,'+base64.b64encode(b.getvalue()).decode()
css=re.search(r"css='''(.*?)'''",open('tools/pick.py').read(),re.S).group(1)
js=re.search(r"(<div class=bar>.*?</script>)",open('tools/pick.py').read(),re.S).group(1)
def page(small,W,H,q):
    c=css.replace('%MIN','150' if small else '250').replace('aspect-ratio:16/9','aspect-ratio:1/1').replace('position:sticky;bottom:0;','' if small else 'position:sticky;bottom:0;')+'.c{position:relative}.t{margin:6px 0 0;gap:6px}.t b{font-size:17px;line-height:1.15}.k{padding:3px 10px;font-size:12px}.im img{object-position:50% 50%!important}'
    o=[f'<style>{c}</style><div class=pk>']
    if not small: o.append('<h1 style="font:400 52px/1.1 Baskerville,Georgia,serif;margin:0 0 6px">Your creatures, carved</h1>')
    o.append('<p style="color:var(--m);max-width:65ch;margin:0">These are the creatures already in the game, turned into carved, painted pieces. Click a picture to see the drawing it came from. Press Keep on the ones you like; your list is at the bottom.</p>')
    FS=fam
    if small:
        fs=sorted(k for k in have if k.startswith('f-')); FS=[('Fighters',fs)]+[(f,[k for k in ks if not k.startswith('f-')]) for f,ks in fam if f not in('Your fighters',)]; FS=[q for q in FS if q[1]]
        o.append('<style>.pk .tabs{display:flex;flex-wrap:wrap;gap:8px;margin-top:14px}.pk .tabs button{border:1px solid var(--l);background:none;color:var(--p);border-radius:20px;font:inherit;font-size:14px;padding:4px 12px;cursor:pointer}.pk .tabs span{color:var(--m)}.pk .tabs button[aria-pressed=true]{background:var(--p);color:var(--background,#0b0a0b);border-color:var(--p)}.pk .tabs button[aria-pressed=true] span{color:inherit}.pk section[hidden]{display:none}.pk h2{margin-top:22px}</style><div class=tabs role=group aria-label="Groups">'+''.join(f'<button aria-pressed={"true" if i==0 else "false"}>{f} <span>{len(k)}</span></button>' for i,(f,k) in enumerate(FS))+'</div>')
    for i_,(f,ks) in enumerate(FS):
        if small: o.append('<section'+(' hidden' if i_ else '')+'>'); f=f if i_==0 else f'{f}: the minions'
        o.append(f'<h2 style="margin-bottom:12px">{f}</h2><div class=g>')
        for k in ks:
            n=NM(k[2:] if k.startswith('f-') else k); a=uri(crop(f'cand/mine/{k}.png',k,False,W,H),q,True); r=ref(k); b=uri(crop(r,k,True,W,H),q,False) if r else None
            o.append(f'<div class=c><button class=im aria-pressed=false aria-label="{n}: switch picture"><img src="{a}" alt="{n}">'+(f'<img class=b src="{b}" alt="{n}, today">' if b else '')+f'</button><div class=t><b>{n}</b><button class=k aria-pressed=false data-n="{n}">Keep</button></div></div>')
        o.append('</div></section>' if small else '</div>')
    if small: o.append("""<script>addEventListener('DOMContentLoaded',()=>{const B=[...document.querySelectorAll('.pk .tabs button')],S=[...document.querySelectorAll('.pk section')];B.forEach((b,i)=>b.onclick=()=>{B.forEach((z,k)=>z.setAttribute('aria-pressed',k===i));S.forEach((s,k)=>s.hidden=k!==i)})})</script>""")
    o.append(js); 
    return '<!doctype html><html lang=en><head><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1"><title>Your creatures, carved</title>'+('' if small else '<style>:root{color-scheme:dark}body{margin:0 auto;padding:44px clamp(16px,4vw,48px) 60px;max-width:1500px;background:#0b0a0b}</style>')+'</head><body>'+'\n'.join(o)+'</body></html>'
n=sum(len(v) for _,v in fam); s=page(True,320,320,62 if n<90 else 54); open('web/yours.html','w').write(s); print(n,'creatures; chat',round(len(s)/1e6,2),'MB')
if D: open(f'{D}/your-creatures.html','w').write(page(False,600,600,78)); print('page')
