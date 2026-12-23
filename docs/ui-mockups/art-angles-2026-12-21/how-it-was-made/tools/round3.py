"""Round 3: rewritten portraits/redos, chosen art, and scenes for the angles whose lead creature is final."""
import json,shutil,sys
from pathlib import Path
S=Path(__file__).resolve().parent.parent; sys.path.insert(0,str(S/'tools'))
from angles import A
import jobs
st={x['n']:x for x in A}; slug=lambda n:f"{n:02d}-{st[n]['slug']}"
E="Full body shown, dark fantasy creature design, strange, silent and frightening, strong readable silhouette, plenty of empty space around it."
def j(n,kind,seed,p): return dict(id=f"{slug(n)}-{kind}b",w=1024,h=1280,seed=seed,prompt=f"{st[n]['style']}. The subject is {p} {E}")
Z={x['id']:x for x in json.load(open(S/'jobs/t2i.json'))}   # six rewrites from pick_z.py
R=[]
for k in ('04-drowned-ink-2-new','07-leadlight-1-new','07-leadlight-2-new','08-marginalia-2-new','10-threadbare-2-new','12-bog-clay-2-new','01-hollow-dark-2-new','06-wrong-saints-2-new'):
    x=dict(Z[k]); x['id']+='b'; x['seed']+=7; R.append(x)
R+=[j(22,'1-new',22601,"an empty striped clown costume standing upright by itself with nobody inside it. Its huge white pleated ruff frames only darkness, no head. A ring of cracked white papier-mache masks on long bare sticks floats around the empty collar as if choosing which one to be. Thin puppet strings hang from its empty cuffs. Small shell-shaped candle footlights along the stage edge."),
 j(19,'1-new',19601,"a giant shepherd made of dry carcass leather and rib bones, five metres tall, its long bent neck ending in a smooth hollow bone horn instead of a head, a heavy cloak of stretched translucent hide, leaning on a crook made of a whale rib, herding a flock of small round eyeless teeth-covered animals across dunes of pale fat."),
 j(15,'2-new',15602,"a small pear tree modelled entirely in tinted wax, growing out of a faded blue velvet cushion inside a glass and rosewood cabinet. Every bare branch ends in a delicate wax hand, dozens of hands, each one cupping a golden wax pear. Its roots are long wax fingers gripping the cushion. Small brass pins and paper labels. No person."),
 j(16,'2-new',16602,"a long row of white bed sheets on a clothes line on an endless white salt flat at blazing noon. Beneath the hems stand many very long thin grey jointed legs like the legs of enormous wading birds, all belonging to one hidden animal. One sheet has been sucked inward by an inhaled breath. The blue shadow on the ground shows a huge many-legged beast."),
 j(18,'2-new',18602,"a gentle giant made of an old pear tree trained flat against a crumbling brick garden wall, tied in place with hundreds of leather straps and nails. Its whole body is bark, blossoms and pruned branches, its long branch arms are spread wide in welcome, its head is a knot of wood with one wide smiling split full of white seeds, and every ripe pear on it has a small row of teeth.")]
old=json.load(open(S/'jobs/re2.json'))+json.load(open(S/'jobs/re1_z.json'))+json.load(open(S/'jobs/re1_k.json'))
R+=old
json.dump(R,open(S/'jobs/r3.json','w'),indent=1)
# chosen art so far
K='cand/klein/'; P={}
for n in range(1,26):
    for k in ('1-new','2-new','3-redo'): P[f"{slug(n)}-{k}"]=K+f"{slug(n)}-{k}.png"
P[f"{slug(1)}-1-new"]='cand/qwen/01-hollow-dark-1-new.png'; P[f"{slug(9)}-3-redo"]=K+'09-reliquary-3-redob.png'
(S/'art').mkdir(exist_ok=True)
for k,f in P.items(): shutil.copy(S/f,S/f'art/{k}.png')
json.dump(P,open(S/'jobs/picks.json','w'),indent=1)
wait={7,15,19,22}
sc=jobs.scenes(S/'art'); a=[x for x in sc if int(x['id'][:2]) not in wait]; b=[x for x in sc if int(x['id'][:2]) in wait]
json.dump(a,open(S/'jobs/scenes_a.json','w'),indent=1); json.dump(b,open(S/'jobs/scenes_b.json','w'),indent=1)
json.dump([x for x in R if not x.get('refs')],open(S/'jobs/z3.json','w'),indent=1); print(len(R),len(a),len(b))
