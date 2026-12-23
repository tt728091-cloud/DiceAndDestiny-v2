"""gallery.html : one local page with everything, relative links, no server needed. run from D"""
import os,sys,glob,html,json
D=sys.argv[1]; os.chdir(D)
def imgs(*pats): return [f for p in pats for f in sorted(glob.glob(p))]
nice=lambda f: ' '.join(w for w in os.path.basename(f).rsplit('.',1)[0].replace('_','-').split('-') if not (len(w)<=4 and any(c.isdigit() for c in w))).strip().capitalize() or os.path.basename(f)
SEC=[('Watch first','v',imgs('overnight/clips-with-sound/trailer*.mp4'),'The whole idea in two and a half minutes.'),
('Your own bosses','v',imgs('overnight/clips-with-sound/your-*.mp4','overnight/clips-with-sound/wax-*.mp4','overnight/clips-with-sound/battle-drowned*.mp4'),'The cast already in the game.'),
('Your whole cast','w',imgs('overnight/final/your-whole*.jpg','overnight/final/your-bosses*.jpg','overnight/final/your-fighters*.jpg','overnight/final/your-minions*.jpg','overnight/final/screen-boss*.jpg'),'All 23 fighters, and the bosses with their own minions.'),
('Running live in Godot','v',imgs('overnight/clips-with-sound/*godot*.mp4'),'Filmed from the small Godot project in the godot-proof folder. HOW-TO-RUN.txt says how to open it yourself.'),
('Posters','p',imgs('overnight/key/*.jpg','overnight/final/above-and-below*.jpg'),''),
('Sheets','w',imgs('overnight/final/*.jpg'),'Everything grouped and named.'),
('Whole fights','v',imgs('overnight/clips-with-sound/battle*.mp4'),''),
('The world works like this','v',imgs('overnight/clips-with-sound/explore*.mp4','overnight/clips-with-sound/taken*.mp4','overnight/clips-with-sound/into*.mp4','overnight/clips-with-sound/back*.mp4','overnight/clips-with-sound/flat*.mp4','overnight/clips-with-sound/the-sum*.mp4','overnight/clips-with-sound/above*.mp4'),''),
('Single turns','v',imgs('overnight/clips-with-sound/turn*.mp4'),''),
('Face to face','w',imgs('overnight/scenes/*.jpg','overnight/face/*.jpg'),'The camera put down on the board, at the height of the pieces.'),
('The Repainter and his people','p',imgs('overnight/necro/*.jpg'),'The necromancer paints the lost pieces black and sends them back.'),
('Your own fighters and minions, carved','p',imgs('overnight/mine/*.jpg','overnight/states/*.jpg'),'Your existing drawings, each turned into a piece in one step.'),
('The Salt Marches','w',imgs('overnight/salt/*.jpg'),'Every site and event of the region in the game today.'),
('Every creature on its board','w',imgs('overnight/fields/*.jpg'),'Straight from the 3D scene, no touch-up.'),
('Places','w',imgs('overnight/regions/*.jpg'),''),
('Painted battle scenes','w',imgs('overnight/stage/*.jpg'),'The 3D scene, painted over once more.'),
('Creatures and heroes','p',imgs('overnight/carved/*.jpg'),''),
('Your favourites, more of them','p',imgs('overnight/fav/*.jpg'),''),
('The Hollow Dark','w',imgs('overnight/hollow/*.jpg','overnight/under/[vwuxg]*.jpg'),''),
('Card pictures','p',imgs('overnight/cards/*.jpg'),''),
('The game pieces','w',imgs('overnight/kit/*.jpg'),''),
('The 25 angles','w',imgs('angles/*.jpg'),'Three to five pictures each, with a flat battle and a grid battle.')]
o=['''<!doctype html><meta charset=utf-8><meta name=viewport content="width=device-width"><title>Dice and Destiny: art night</title><style>
:root{color-scheme:dark}body{margin:0;background:#0b0a0b;color:#e8dfcc;font:16px/1.5 -apple-system,"Helvetica Neue",sans-serif}header{padding:48px 32px 12px;max-width:1500px;margin:auto}h1,h2{font-family:Baskerville,Georgia,serif;font-weight:400;margin:0}h1{font-size:56px}h2{font-size:34px;margin:0 0 4px}nav{position:sticky;top:0;background:#0b0a0bee;padding:12px 32px;display:flex;gap:18px;flex-wrap:wrap;z-index:2;border-bottom:1px solid #2a2422}nav a{color:#c9bda6;text-decoration:none;font-size:14px}nav a:hover{color:#fff}section{max-width:1500px;margin:auto;padding:36px 32px}p{color:#a2978a;margin:0 0 14px;max-width:70ch}.g{display:grid;gap:14px}.p{grid-template-columns:repeat(auto-fill,minmax(210px,1fr))}.w{grid-template-columns:repeat(auto-fill,minmax(420px,1fr))}.v{grid-template-columns:repeat(auto-fill,minmax(520px,1fr))}figure{margin:0}figure img,video{width:100%;display:block;border:1px solid #2a2422;background:#000;cursor:zoom-in}video{cursor:auto}figcaption{font-size:14px;color:#c9bda6;padding:6px 2px 0}dialog{border:0;padding:0;background:#000d;max-width:100vw;max-height:100vh;width:100vw;height:100vh}dialog img{width:100%;height:100%;object-fit:contain}.big{display:inline-block;margin:8px 0;padding:12px 20px;background:#6a1218;color:#fff;text-decoration:none;border-radius:6px}</style>''']
o.append('<header><h1>Dice and Destiny: art night</h1><p>Every picture and clip from the night of 21 to 22 December. Click a picture to see it large; use the arrow keys to move.</p><a class=big href="overnight/carved-board.html">Play the carved board</a> <a class=big href="your-battles.html">Your bosses, both cameras</a> <a class=big href="your-creatures.html">Your creatures, carved</a> <a class=big href="creatures.html">New creatures</a> <a class=big href="paint-is-health.html">Paint is health</a> <a class=big href="angles.html">The 25 angles</a> <a class=big href="art-rules.html">The art rules</a></header>')
SEC=[s for s in SEC if s[2]]; sid=lambda t: ''.join(c for c in t.lower() if c.isalnum())
o.append('<nav>'+''.join(f'<a href="#{sid(t)}">{t} ({len(f)})</a>' for t,_,f,_ in SEC)+'</nav>')
for t,k,f,n in SEC:
    o.append(f'<section id="{sid(t)}"><h2>{t}</h2>'+(f'<p>{n}</p>' if n else '')+f'<div class="g {k}">')
    for x in f:
        e=html.escape(x); c=html.escape(nice(x)); o.append(f'<figure><video src="{e}" controls preload="metadata" playsinline></video><figcaption>{c}</figcaption></figure>' if k=='v' else f'<figure><img loading="lazy" src="{e}" alt="{c}"><figcaption>{c}</figcaption></figure>')
    o.append('</div></section>')
o.append('''<dialog id=d><img id=b alt=""></dialog><script>const I=[...document.querySelectorAll('figure img')],d=document.getElementById('d'),b=document.getElementById('b');let n=0;const show=i=>{n=(i+I.length)%I.length;b.src=I[n].src;d.open||d.showModal()};I.forEach((e,i)=>e.onclick=()=>show(i));d.onclick=()=>d.close();addEventListener('keydown',e=>{if(!d.open)return;if(e.key=='ArrowRight')show(n+1);if(e.key=='ArrowLeft')show(n-1)})</script>''')
open('gallery.html','w').write('\n'.join(o)); print('gallery',sum(len(s[2]) for s in SEC),'items', [(s[0],len(s[2])) for s in SEC])
