"""anglepage.py [D] : the 25 angles on one page. web/angles.html (chat) and D/angles.html"""
import sys,os,io,base64,html; sys.path.insert(0,'tools')
from PIL import Image
from plate import fit
from angles import A
D=sys.argv[1] if len(sys.argv)>1 else None
# what it is, where it works best, honest note
V={1:('Bare ink giants in total black.','Both','One of your two favourites. It became the place lost pieces go.'),
2:('A page from an impossible animal book.','Flat','Lovely for a creature journal. Too pale and busy for a grid.'),
3:('Bold woodcut, almost no grey.','Flat','Strongest shapes of all 25, and cheap to draw. Little room for colour or status marks.'),
4:('Wet ink bleeding into mist.','Flat','Beautiful emptiness. A grid fights with the mist.'),
5:('Cave paintings that move.','Flat','Very unusual. Better as a story style than a whole game.'),
6:('Cracked saints on gold.','Flat','Striking on cards. Gold backgrounds make every scene look the same.'),
7:('Stained glass creatures that light the room.','Both','A board of lit glass is the prettiest floor of the 25. The creatures get lost in their own black.'),
8:('Medieval page doodles, played straight.','Both','The funniest of the 25. Not scary enough on its own.'),
9:('Holy treasure that walks.','Both','Rich and strange. Great for relics and item art.'),
10:('Tapestry and loose thread.','Both','The stitched board was a surprise: it reads better than the flat battle.'),
11:('Tiny painted models.','2.5D','Works on a grid straight away. Many miniature games already look like this.'),
12:('Stop-motion puppets in clay and moss.','2.5D','Warm and horrible at once. Lighter in mood than your game.'),
13:('Carved, engraved game pieces.','2.5D','Your other favourite. With your colours painted on, this is the one I built out.'),
14:('Paper shadow theatre.','Both','Cheap and moody. Monsters lose their detail.'),
15:('Museum wax figures.','Flat','Unsettling, but stiff. Good for one location.'),
16:('Horror in full daylight.','Both','Nobody else looks like this. The opposite of the dark mood you asked for.'),
17:('The floor of a sea with no water.','Both','A natural fit for your Salt Marches.'),
18:('Pretty flowers with teeth.','Both','A whole region of the world. Busy at small sizes.'),
19:('A country made of a carcass.','Both','Strong places. Leans towards the bone look you wanted less of.'),
20:('Huge plain shapes in fog.','2.5D','The clearest boards of all. Little character up close.'),
21:('Black and gold fortune cards.','Both','One of the clearest dark boards, and ready-made card art.'),
22:('A rotten theatre.','Both','The stage is the board and the audience sits in front of it. A strong runner-up.'),
23:('Old photographs of things that should not be.','Flat','The scariest of the 25. Hard to animate.'),
24:('Night-time woodblock monsters.','Both','Beautiful, but the look belongs to another tradition than your world.'),
25:('Portraits of a dreadful family.','Both','Superb for shopkeepers, villains and dialogue. The marble floor makes a natural board.')}
FAMSUB={}
def uri(p,w,h,q): b=io.BytesIO(); fit(Image.open(p).convert('RGB'),w,h,.45).save(b,'WEBP',quality=q,method=6); return 'data:image/webp;base64,'+base64.b64encode(b.getvalue()).decode()
def src(i,s,small,w,h,q):
    p=f'art/{i}-{s}.png'
    if not os.path.exists(p): return None
    if small: return uri(p,w,h,q)
    os.makedirs(f'{D}/angles/pictures',exist_ok=True); o=f'{D}/angles/pictures/{i}-{s}.jpg'
    if not os.path.exists(o) or os.path.getmtime(o)<os.path.getmtime(p): Image.open(p).convert('RGB').save(o,quality=90)
    return f'angles/pictures/{i}-{s}.jpg'
css='''.an{--p:var(--foreground,#e8dfcc);--m:var(--muted-foreground,#a59c8e);--l:var(--border,#3a332c);--red:#b3303c;color:var(--p);font:15px/1.45 var(--font-sans,-apple-system,"Helvetica Neue",sans-serif)}
.an .top{display:flex;gap:8px;flex-wrap:wrap;margin:0 0 6px}.an .top button{border:1px solid var(--l);background:none;color:var(--p);border-radius:20px;font:inherit;font-size:14px;padding:5px 14px;cursor:pointer}.an .top button[aria-pressed=true]{background:var(--p);color:var(--background,#0b0a0b);border-color:var(--p)}
.an section{padding:26px 0 0}.an h2{font:400 28px/1.15 Baskerville,"Palatino Linotype",Georgia,serif;margin:0;text-wrap:balance}.an .n{color:var(--m)}.an .v{margin:3px 0 12px;max-width:68ch}.an .v b{font-weight:600}.an .v span{color:var(--m)}
.an .w,.an .t{display:grid;gap:10px}.an .w{grid-template-columns:1fr 1fr;margin-bottom:10px}.an .t{grid-template-columns:repeat(3,1fr)}.an figure{margin:0}.an img{display:block;width:100%;border-radius:5px;background:#0b0a0b}.an .w img{aspect-ratio:16/9;object-fit:cover}.an .t img{aspect-ratio:4/5;object-fit:cover}.an figcaption{font-size:13px;color:var(--m);margin-top:4px}
.an .th{display:grid;grid-template-columns:repeat(5,1fr);gap:8px;margin-top:12px}.an .th button{padding:0;border:0;background:none;color:var(--m);font:inherit;font-size:12.5px;line-height:1.25;text-align:left;cursor:pointer;min-width:0}.an .th button[hidden],.an section[hidden]{display:none}.an .th img{aspect-ratio:16/9;object-fit:cover;margin-bottom:4px;box-sizing:border-box}.an .th button[aria-pressed=true]{color:var(--p)}.an .th button[aria-pressed=true] img{outline:2px solid var(--red);outline-offset:1px}@media(max-width:520px){.an .th{grid-template-columns:repeat(3,1fr)}}
.an button:focus-visible{outline:2px solid var(--red);outline-offset:2px}@media(max-width:430px){.an .w{grid-template-columns:1fr}.an .t{gap:6px}}'''
def page(small):
    o=[f'<style>{css}</style><div class=an>']
    if not small: o.append('<h1 style="font:400 52px/1.1 Baskerville,Georgia,serif;margin:0 0 14px">25 angles</h1>')
    o.append('<div class=top role=group aria-label="Show">'+''.join(f'<button aria-pressed={"true" if k=="all" else "false"} data-f="{k}">{t}</button>' for k,t in (('all','All 25'),('Flat','Best flat'),('2.5D','Best in 2.5D'),('Both','Works both ways')))+'</div>')
    if small: o.append('<div class=th role=group aria-label="The 25 angles"></div>')
    for x in A:
        i=f"{x['n']:02d}-{x['slug']}"; idea,fit_,note=V[x['n']]; e=html.escape; lz='' if small else ' loading=lazy'
        o.append(f'<section data-k="{fit_}"><h2><span class=n>{x["n"]}.</span> {e(x["name"])}</h2><p class=v>{e(idea)} <b>{ {"Flat":"Best flat.","2.5D":"Best in 2.5D.","Both":"Works both ways."}[fit_]}</b> <span>{e(note)}</span></p>')
        w=[(s,l,src(i,s,small,520,292,60)) for s,l in (('4-flat','Flat battle'),('5-grid','2.5D grid battle'))]; w=[q for q in w if q[2]]
        if w: o.append('<div class=w>'+''.join(f'<figure><img src="{u}" alt="{e(x["name"])}, {l}"{lz}><figcaption>{l}</figcaption></figure>' for s,l,u in w)+'</div>')
        t=[(l,src(i,s,small,330,412,60)) for s,l in (('1-new',x['a'][0]),('2-new',x['b'][0]),('3-redo',x['redo'][1]+' (yours, redone)'))]
        o.append('<div class=t>'+''.join(f'<figure><img src="{u}" alt="{e(l)}"{lz}><figcaption>{e(l)}</figcaption></figure>' for l,u in t if u)+'</div></section>')
    if not small:
        o.append('''</div><script>document.querySelectorAll('.an .top button').forEach((b,_,a)=>b.onclick=()=>{a.forEach(q=>q.setAttribute('aria-pressed',q===b));document.querySelectorAll('.an section').forEach(s=>s.hidden=b.dataset.f!=='all'&&s.dataset.k!==b.dataset.f)})</script>''')
    else: o.append('''</div><script>(()=>{const q=(s,e=document)=>[...e.querySelectorAll(s)],S=q('.an section'),T=q('.an .th')[0],F=q('.an .top button');const show=i=>{S.forEach((s,k)=>s.hidden=k!==i);q('button',T).forEach((b,k)=>b.setAttribute('aria-pressed',k===i))};S.forEach((s,i)=>{const b=document.createElement('button'),m=new Image,l=document.createElement('span');m.src=q('.w img',s).pop().src;m.alt='';l.textContent=q('h2',s)[0].textContent;b.append(m,l);b.onclick=()=>show(i);T.append(b)});F.forEach(b=>b.onclick=()=>{F.forEach(z=>z.setAttribute('aria-pressed',z===b));const B=q('button',T);let f=-1;S.forEach((s,k)=>{const on=b.dataset.f==='all'||s.dataset.k===b.dataset.f;B[k].hidden=!on;if(on&&f<0)f=k});show(f)});show(12)})()</script>''')
    return '<!doctype html><html lang=en><head><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1"><title>25 angles</title>'+('' if small else '<style>:root{color-scheme:dark}body{margin:0 auto;padding:44px clamp(16px,4vw,48px) 60px;max-width:1300px;background:#0b0a0b}</style>')+'</head><body>'+'\n'.join(o)+'</body></html>'
h=page(True); open('web/angles.html','w').write(h); print('chat',round(len(h)/1e6,2),'MB')
if D: open(f'{D}/angles.html','w').write(page(False)); print('page')
