"""Second-engine list: only portraits that need it, with rewritten prompts for the misses."""
import json,os,sys
sys.path.insert(0,'tools')
from angles import A
st={x['n']:x for x in A}
if not os.path.exists('jobs/t2i_full.json'): os.rename('jobs/t2i.json','jobs/t2i_full.json')
J={x['id']:x for x in json.load(open('jobs/t2i_full.json'))}
E="Full body shown, dark fantasy creature design, strange, silent and frightening, strong readable silhouette."
new={
'04-drowned-ink-2-new':"The subject is an enormous beast shaped like a mountain ridge, lying asleep on its belly in the mist and seen from the side: a long humped back covered in black pine trees that grow as its bristles, wet cliff flanks that swell with breath, four heavy folded stone paws in the black water, its head hidden under one paw. Warm mist pours out from its ribs. A tiny ferry boat passes in front.",
'07-leadlight-1-new':"The subject is a monstrous walking creature made of stained glass: a huge round rose window for a body, brightly lit from inside, with a ring of long glass teeth around an open hole at its centre, striding on eight long jointed bright-edged lead and glass legs through a ruined nave, throwing pools of ruby and green light across the floor. The whole creature glows and is clearly visible.",
'07-leadlight-2-new':"The subject is two very tall narrow robed figures built entirely from glowing stained glass panes in ruby, bottle green and bone white, joined side by side inside one shared leaded cloak. In place of heads they have empty pointed arch window frames with stars shining through. Panes come loose and drift away from their hems. Both figures glow brightly from inside and are clearly visible.",
'08-marginalia-2-new':"The subject is a gigantic ornate illuminated capital letter S that is alive: its thick curling gold and blue vine body is a scaly serpent with a toothed mouth at every curl, swallowing castles, bells and a rider in full armour, its leafy tail running down the whole margin of the page.",
'10-threadbare-2-new':"The subject is a tall hunched scarecrow king with no face and no skin, a giant rag figure stitched together out of a hundred old coats, shawls and children's sleeves, dozens of empty sleeves hanging from its body, a crown of long rusted needles pushed into a blank sackcloth head, a great darned hole in its chest crossed with thick stitches, huge patched mittens dragging threads across the ground.",
'12-bog-clay-2-new':"The subject is a very tall narrow clay figure in a heavy black wool coat buttoned to the chin and a wide black bonnet. Under the bonnet there is no face, only one deep thumb-pressed hollow. Below the coat there are no legs, only a great spreading heap of glossy writhing clay eels. It holds out a wicker basket of pale eggs."}
order=['04-drowned-ink-2-new','07-leadlight-1-new','07-leadlight-2-new','08-marginalia-2-new','10-threadbare-2-new','12-bog-clay-2-new','01-hollow-dark-2-new','06-wrong-saints-2-new']
order+=[k for n in (16,19,25,17,18,20,15) for k in J if k.startswith(f'{n:02d}-')]
out=[]
for k in order:
    x=dict(J[k])
    if k in new: x['prompt']=f"{st[int(k[:2])]['style']}. {new[k]} {E}"; x['seed']+=500
    out.append(x)
json.dump(out,open('jobs/t2i.json','w')); print(len(out))
