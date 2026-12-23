"""the game's own minion drawings -> carved painted pieces. b36.py prio batch name=boss/file:accent ..."""
import sys; sys.path.insert(0,'tools')
from q import add
from pathlib import Path
from PIL import Image
S=Path('.').resolve(); R=Path('/Users/daddymere/games/Dice-and-Destiny-v2/dice-and-destiny-client/assets/battle/minions')
def ref(p,k):
    a=Image.open(p).convert('RGBA'); a=a.crop(a.getchannel('A').getbbox()); s=min(820/a.width,860/a.height); a=a.resize((round(a.width*s),round(a.height*s)),Image.LANCZOS); im=Image.new('RGB',(1024,1024),(74,68,62)); im.paste(a,((1024-a.width)//2,960-a.height),a); o=S/f'refs/mine/{k}.png'; im.save(o); return str(o)
PR="Turn the creature in the reference drawing into a photograph of an exquisitely hand-carved and painted wooden miniature sculpture of exactly the same creature. Keep the same animal, the same body parts, the same silhouette, the same pose and the same direction. {x}Every surface is covered in fine incised engraving lines filled with black, thick hand painted colour with chipped worn edges, dark fantasy palette of soot black and oily umber with {c}. It stands on a small round black base on a worn black leather tabletop, low warm side light from the left, near-black background, shallow focus. Full body shown. No lamp, no lantern."
def go(prio,batch,T,seed=1500):
    J=[dict(id=k,w=1024,h=1024,seed=seed+n,refs=[ref(R/f'{b}/{f}.png',k)],prompt=PR.format(c=c,x=x)) for n,(k,b,f,c,x) in enumerate(T)]; add(prio,'klein',batch,'cand/mine',J)
if __name__=='__main__':
    go(7,'mine-test',[
     ('brine-mask','drowned_oracle','brine_mask','tarnished verdigris green and an aged ivory mask','A floating mask head with long trailing tentacles for a body. '),
     ('ribbon-eel','drowned_oracle','ribbon_eel','deep sea blue green and pale silver',''),
     ('bell-diver','drowned_oracle','bell_diver','tarnished verdigris bronze and dried crimson','A hunched walker whose head is a heavy bronze diving bell. '),
     ('drowned-regent','drowned_oracle','drowned_regent','deep teal cloth and a tarnished brass crown','A crowned jellyfish king in a torn robe. ')])
