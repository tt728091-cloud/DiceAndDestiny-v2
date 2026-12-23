"""pick.py : creature review page. web/pick.html (chat, small inline pictures) and D/creatures.html (files on disk)"""
import sys,os,re,io,base64,json,html; sys.path.insert(0,'tools')
from PIL import Image,ImageOps
from plate import fit
from lore import L,BOX,DEEP,BLACK,SMALLS
D=sys.argv[1] if len(sys.argv)>1 else None
src=open('tools/final.py').read(); V=dict(C='cand/carved/',U='cand/under/',K='cand/fav/',T='cand/stage/',R='cand/r1/',V='cand/hollow/')
POR={n.replace("'","’"):V[v]+p for v,p,n in re.findall(r"\(([CUKTRV])\+'([^']+)',(?:'|\")([^'\"]*(?:'s [^'\"]*)?)(?:'|\")",src)}
ALIAS={'repainterking':'cand/necro/b02-the-repainter-throne.png','repainter':'cand/necro/b01c-the-repainter.png','blackbrush':'cand/necro/b03-the-black-brush.png','warlordking':'cand/necro/b05-the-warlord-king-piece.png','warlordrider':'cand/necro/b06-the-warlord-rider.png','warlordhollow':'cand/necro/b07-the-warlord-hollow.png','stripper':'cand/necro/b10-lieutenant-stripper.png','blackhounds':'cand/necro/b12-black-hounds.png','dicemites':'cand/carved/m02-dice-mites.png','keyrats':'cand/carved/m04-key-rats.png','bellticks':'cand/carved/m06-bell-ticks.png','ribbonsnakes':'cand/carved/m07-ribbon-snakes.png','hingecrows':'cand/carved/m08-hinge-crows.png','glovespiders':'cand/carved/m09-glove-spiders.png','buttonlice':'cand/carved/m12-button-lice.png','pawnlings':'cand/carved/m13-pawnlings.png','wasps':'cand/carved/m14-splinter-wasps.png','combcrabs':'cand/carved/m15-comb-crabs.png','cranes':'cand/carved/m11-scissor-cranes.png','hcairn':'cand/fav/h10-cairnknuckle.png','thesum':'bl/boss_sum.png','rook':'cand/carved/d29-the-rooks-tower.png',**{k:v for k,v in {'worm':'cand/carved/f10-worm-in-the-wood.png','scale':'cand/carved/d20-the-scale-judge.png','barrel':'cand/carved/d25-tithe-barrel.png','ram':'cand/carved/c12-ash-ram.png','ferry':'cand/carved/d03-ferrymans-due.png'}.items() if v}}
FAM=[('The Repainted','The necromancer paints lost pieces in his own wet black. This yellow is his alone.'),('Paint-Takers','They want your colour.'),('Cheats','Pieces and dice from the game itself, gone wrong.'),('The Box','Things that live in the game box.'),('Small Things','One piece is a whole pack.'),('Left-Behind','Things people owned, that kept going after the people were gone.'),('Road','What walks between the towns.'),('Old Beasts','Your own fighters, carved and painted.'),('Hollow Dark','Bare giants. The colour on them is the damage you did.')]
def field(k):
    for p in (f'out/fields/{k}.jpg',f'bl/bs_{k}.png',f'bl/bh_{k}.png',{'thesum':'bl/tw_sumH.png','bridge':'cand/carved/d28-the-kneeling-bridge.png'}.get(k,'')):
        if p and os.path.exists(p): return p
def por(k,n):
    p=ALIAS.get(k) or POR.get(n) or POR.get(n.replace('’',"'"))
    return p if p and os.path.exists(p) else None
from bestiary import Z as BZ
CX={0:.51,1:.37,2:.64}
def tight(k,p,w,h,q=68):
    im=Image.open(p).convert('RGB'); c=CX[BZ[k][3]] if k in BZ else .5; H=round(im.height*.92); W=round(H*w/h); x=min(max(0,round(im.width*c-W/2)),im.width-W); b=io.BytesIO(); im.crop((x,0,x+W,H)).resize((w,h),Image.LANCZOS).save(b,'WEBP',quality=q,method=6); return 'data:image/webp;base64,'+base64.b64encode(b.getvalue()).decode()
def uri(p,w,h,q=70,cy=.4): b=io.BytesIO(); fit(Image.open(p).convert('RGB'),w,h,cy).point([round(255*min(1,(i/255)**.8*1.08)) for i in range(256)]*3).save(b,'WEBP',quality=q,method=6); return 'data:image/webp;base64,'+base64.b64encode(b.getvalue()).decode()
ALL={k:(v[0],{'The Hollow Dark':'Hollow Dark'}.get(v[1],v[1]),*v[2:]) for k,v in {**BLACK,**L,**BOX,**SMALLS,**DEEP}.items()}; IT={k:(v,field(k),por(k,v[0])) for k,v in ALL.items() if field(k)}
def page(small):
    css='''.pk{--p:var(--foreground,#e8dfcc);--m:var(--muted-foreground,#a59c8e);--l:var(--border,#3a332c);--red:#b3303c;color:var(--p);font:15px/1.45 var(--font-sans,-apple-system,"Helvetica Neue",sans-serif)}.pk h2{font:400 30px/1.15 Baskerville,"Palatino Linotype",Georgia,serif;margin:34px 0 2px;text-wrap:balance}.pk h2+p{margin:0 0 14px;color:var(--m)}.g{display:grid;grid-template-columns:repeat(auto-fill,minmax(min(100%,%MINpx),1fr));gap:18px 14px}.c{min-width:0;display:flex;flex-direction:column}
.im{position:relative;display:block;width:100%;padding:0;border:0;background:#0b0a0b;cursor:pointer;border-radius:6px;overflow:hidden;aspect-ratio:16/9}.im img{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;transition:opacity .18s}.im .b{opacity:0}.im[aria-pressed=true] .b{opacity:1}.im:focus-visible,.k:focus-visible,.bar button:focus-visible{outline:2px solid var(--red);outline-offset:2px}
.t{display:flex;justify-content:space-between;align-items:center;gap:10px;margin:8px 0 2px}.t b{font:400 21px/1.15 Baskerville,Georgia,serif}.k{flex:none;border:1px solid var(--l);background:none;color:var(--p);border-radius:20px;font:inherit;font-size:13px;padding:4px 13px;cursor:pointer}.k:hover{border-color:var(--red)}.k[aria-pressed=true]{background:var(--red);border-color:var(--red);color:#fff}.c p{margin:0;font-size:14px}.c p+p{color:var(--m);margin-top:3px}
.bar{position:sticky;bottom:0;z-index:3;margin-top:24px;padding:12px 14px;border:1px solid var(--l);border-radius:8px;background:var(--popover,#171412);display:flex;gap:12px;align-items:center;flex-wrap:wrap}.bar output{flex:1 1 260px;min-width:0;font-size:14px;user-select:all;overflow-wrap:anywhere}.bar button{border:0;border-radius:6px;background:var(--red);color:#fff;font:inherit;padding:8px 14px;cursor:pointer}@media(prefers-reduced-motion:reduce){.im img{transition:none}}'''.replace('%MIN','165' if small else '340').replace('aspect-ratio:16/9','aspect-ratio:'+('4/5' if small else '16/9')).replace('position:sticky;bottom:0;','' if small else 'position:sticky;bottom:0;')
    if small: css+='.pk .tabs{display:flex;flex-wrap:wrap;gap:8px;margin-top:14px}.pk .tabs button{border:1px solid var(--l);background:none;color:var(--p);border-radius:20px;font:inherit;font-size:14px;padding:5px 13px;cursor:pointer}.pk .tabs span{color:var(--m)}.pk .tabs button[aria-pressed=true]{background:var(--p);color:var(--background,#0b0a0b);border-color:var(--p)}.pk .tabs button[aria-pressed=true] span{color:inherit}.pk section[hidden]{display:none}.pk h2{margin-top:22px}'+'.c{position:relative}.k{position:absolute;top:8px;right:8px;background:#0b0a0bcc;color:#efe6d3;border-color:#6d5f4e;z-index:1}.t{margin:7px 0 2px}'
    o=[f'<style>{css}</style><div class=pk>']
    if small: o.append('<p style="margin:0;color:var(--m)">Click a picture to see the piece standing on its board. Press Keep on the ones you like; your list is at the bottom, ready to paste back to me.</p>')
    if not small: o.append('<h1 style="font:400 52px/1.1 Baskerville,Georgia,serif;margin:0 0 6px">The creatures</h1><p style="color:var(--m);max-width:65ch;margin:0">Click a picture to switch between the piece on its board and the painting it came from. Press Keep on the ones you like, then copy the list into our chat.</p>')
    NM={'Left-Behind':'The Left-Behind','Cheats':'The Cheats','Paint-Takers':'The Paint-Takers','Road':'Things of the Road','Old Beasts':'The Old Beasts','Hollow Dark':'The Hollow Dark'}
    if small: FF=[f for f,_ in FAM if any(v[1]==f for v,_,_ in IT.values())]; o.append('<div class=tabs role=group aria-label="Families">'+''.join(f'<button aria-pressed={"true" if i==0 else "false"} data-i={i}>{NM.get(f,f)} <span>{sum(v[1]==f for v,_,_ in IT.values())}</span></button>' for i,f in enumerate(FF))+'</div>')
    first=True
    for f,sub in FAM:
        ks=[k for k,(v,_,_) in IT.items() if v[1]==f]
        if not ks: continue
        if small: o.append('<section'+('' if first else ' hidden')+'>'); first=False
        o.append(f'<h2>{ {"Left-Behind":"The Left-Behind","Cheats":"The Cheats","Paint-Takers":"The Paint-Takers","Road":"Things of the Road","Old Beasts":"The Old Beasts","Hollow Dark":"The Hollow Dark"}.get(f,f)}</h2><p>{sub}</p><div class=g>')
        for k in ks:
            v,fi,po=IT[k]; e=html.escape
            if small: t=tight(k,fi,340,425); a,b=(uri(po,340,425,68,.35),t) if po and po!=fi else (t,None)
            else: a=f'overnight/{fi[4:]}' if fi.startswith('out/') else rel(fi); b=rel(po) if po and po!=fi else None
            o.append(f'<div class=c><button class=im aria-pressed=false aria-label="{e(v[0])}: switch picture"><img src="{a}" alt="{e(v[0])}" {"" if small else "loading=lazy"}>'+(f'<img class=b src="{b}" alt="" loading=lazy style="object-position:50% 25%">' if b else '')+f'</button><div class=t><b>{e(v[0])}</b><button class=k aria-pressed=false data-n="{e(v[0])}">Keep</button></div><p>{e(v[2])}</p><p>{e(v[3])}</p></div>')
        o.append('</div></section>' if small else '</div>')
    if small: o.append('''<script>addEventListener('DOMContentLoaded',()=>{const B=[...document.querySelectorAll('.pk .tabs button')],S=[...document.querySelectorAll('.pk section')];B.forEach((b,i)=>b.onclick=()=>{B.forEach((z,k)=>z.setAttribute('aria-pressed',k===i));S.forEach((s,k)=>s.hidden=k!==i)})})</script>''')
    o.append('''<div class=bar><output id=out>Press Keep on the ones you like and the list builds here.</output><button id=cp>Copy list</button></div></div><script>(()=>{const S=new Set;const o=document.getElementById('out'),c=document.getElementById('cp');let t='';const up=()=>{t=S.size?'Keep: '+[...S].join(', '):'';o.textContent=t||'Press Keep on the ones you like and the list builds here.'};document.querySelectorAll('.k').forEach(b=>b.onclick=()=>{const n=b.dataset.n,on=!S.has(n);on?S.add(n):S.delete(n);b.setAttribute('aria-pressed',on);b.textContent=on?'Kept':'Keep';up()});document.querySelectorAll('.im').forEach(b=>b.onclick=()=>b.querySelector('.b')&&b.setAttribute('aria-pressed',b.getAttribute('aria-pressed')!=='true'));c.onclick=async()=>{if(!t)return;try{await navigator.clipboard.writeText(t);c.textContent='Copied'}catch{const r=document.createRange();r.selectNodeContents(o);const s=getSelection();s.removeAllRanges();s.addRange(r);c.textContent='Selected, press Cmd+C'}setTimeout(()=>c.textContent='Copy list',2500)}})()</script>''')
    body='\n'.join(o)
    return '<!doctype html><html lang=en><head><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1"><title>The creatures</title>'+('' if small else '<style>:root{color-scheme:dark}body{margin:0 auto;padding:44px clamp(16px,4vw,48px);max-width:1560px;background:#0b0a0b}</style>')+f'</head><body>{body}</body></html>'
def rel(p):
    q=p.replace('cand/','overnight/'); q=q[:-4]+'.jpg'
    if D and os.path.exists(f'{D}/{q}'): return q
    q='overnight/fields/x-'+os.path.basename(p)[:-4]+'.jpg'
    if D: os.makedirs(f'{D}/overnight/fields',exist_ok=True); im=Image.open(p).convert('RGB'); im.thumbnail((1920,1920)); im.save(f'{D}/{q}',quality=90)
    return q
print(len(IT),'creatures; no portrait:',[k for k,v in IT.items() if not v[2]])
h=page(True); open('web/pick.html','w').write(h); print('chat',round(len(h)/1e6,2),'MB')
if D: open(f'{D}/creatures.html','w').write(page(False)); print('page',D+'/creatures.html')
