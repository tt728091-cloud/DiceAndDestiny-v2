import sys,glob,os; sys.path.insert(0,'tools')
import numpy as np
from PIL import Image
from plate import plate
os.makedirs('out/scenes',exist_ok=True)
for p in glob.glob('bl/eye_*.png'):
    o='out/scenes/'+os.path.basename(p)[4:-4]+'.jpg'
    if os.path.exists(o) and os.path.getmtime(o)>os.path.getmtime(p): continue
    a=np.asarray(Image.open(p).convert('RGB')).astype(np.float32)/255; a=a**.84*1.07; Image.fromarray((a.clip(0,1)*255).astype(np.uint8)).save(o,quality=93)
s=lambda n: f'out/scenes/{n}.jpg'
plate('out/final/scenes-1.jpg','Face to face',[(s(n),t) for n,t in (('cairn','Cairnknuckle'),('preacher','The Rules-Preacher'),('belltree','The Bell Tree'),('missing','The Missing Piece'),('oven','The Oven Saint'),('reef','Reef Breaker'),('king','The Unfinished King'),('collector','The Collector, and the people it kept'),('warden','Blade Warden'),('heap','The Knuckle Heap'))],2,16/9,W=2200,sub='The same pieces and boards as the overview fights, with the camera down among the heroes')
plate('out/final/scenes-2.jpg','Face to face, continued',[(s(n),t) for n,t in (('marbletoad','Marble Toad'),('domino','Domino Serpent'),('rook',"The Rook’s Tower"),('toad','Toll Toad'),('longcase','Longcase'),('tusk','Flint Tusk'),('heron','Gallows Heron'),('loom','Weeping Loom'),('thetable','Three from The Box'),('ambush','Four on the road'))],2,16/9,W=2200)
plate('out/final/scenes-3-hollow-dark.jpg','Down in The Hollow Dark',[(s(n),t) for n,t in (('guest','The Long Guest'),('midwife','The Midwife'),('moontick','The Moon Tick'),('burden','The Burden'),('mourning','The Mourning Pillar'),('hand','Up above, the Hand comes for someone'))],2,16/9,W=2200,sub='Everything that was ever removed')
plate('out/final/scenes-4-the-repainted.jpg','The Repainted',[(s(n),t) for n,t in (('army','The Repainter and what he has made'),('throne','The Repainter, enthroned'),('warlord','The Warlord, with the people he took inside him'),('rider','The Warlord rides ahead of the paint'),('hounds','The Spill and the Running Paint'),('lady','The Lady of Scrapings prepares the surface'))],2,16/9,W=2200,sub='The necromancer does not raise the dead. He paints them. Yellow belongs to him alone.')
plate('out/final/scenes-5-small-things.jpg','Small things',[(s(n),t) for n,t in (('swarm','Dice-Mites, Bell Ticks and Key Rats'),('nest','Ribbon Snakes and Hinge Crows'))],2,16/9,W=2200)
