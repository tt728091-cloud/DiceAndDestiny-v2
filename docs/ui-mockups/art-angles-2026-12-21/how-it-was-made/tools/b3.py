import sys; sys.path.insert(0,'tools')
from q import add
from b1 import SR,TA
from scene import scene
from pathlib import Path
S=Path('.').resolve()
Z=' Full body, frightening, silent, strong silhouette.'
C=[('d01-mourning-pillar',"a towering swaying pillar made of dozens of hooded robed mourners stacked and fused on each other's shoulders, all bent the same way, long sleeves hanging down its whole height."),
('d02-the-cradle',"a giant wooden cradle walking on eight thin spider legs, rocking itself, something large wrapped tightly in white cloth lying inside, one long bony arm hanging over the edge."),
('d03-the-long-guest',"an impossibly tall thin figure in a black funeral coat and wide hat folded into a sitting position on a tiny chair at a tiny table, its knees higher than its hat, long fingers wrapped around a teacup, the hat hiding any face."),
('d04-the-burden',"a colossal bent giant wrapped in rags hauling a whole ruined village tied on its back with ropes, crooked roofs and a steeple piled high above it, its head hanging hidden by hair."),
('d05-stitch-whale',"the enormous skeleton of a whale floating just above the stone, its ribs sewn shut with dull crimson cord, torn sailcloth stretched over its spine, long threads trailing down to the ground."),
('d06-bell-necks',"a wide robed body with seven long pale necks growing out of its collar, each neck ending in a cracked iron bell instead of a head, all hanging at different heights."),
('d07-widow-kite',"a vast ragged kite creature of stretched white shroud and thin bones floating high above, with long trailing tails, tethered by one crimson thread to the hand of the tiny human below."),
('d08-unravelled-horse',"a gigantic white horse whose back half is unravelling into long loose threads and bare bone, its front half perfect, its mane pooling on the stone, its eyes covered with a tied cloth."),
('d09-the-moon-tick',"a huge cracked white moon with eight thin jointed legs and no face, settled on the stone like a feeding insect, deep craters, a long needle-thin mouth reaching down toward the tiny human."),
('d10-empty-knight',"a gigantic empty suit of ancient armour kneeling with its helmet missing, a waterfall of long white hair pouring out of the open neck and over the edge of the stone, a broken sword as a crutch."),
('d11-the-wave',"an enormous breaking wave made entirely of matted white hair and reaching pale arms, curling over the tiny human, frozen at the instant before it falls."),
('d12-the-midwife',"a tall stooped crane-like bird in a black hooded cloak, its long white beak wrapped in bandages, carrying a row of white cloth bundles hanging from its outstretched wing bones.")]
add(11,'klein','hollow-2','cand/hollow',[dict(id=i,w=1024,h=1280,seed=2100+n,prompt=SR+d+Z,refs=[TA]) for n,(i,d) in enumerate(C)])
R2="Create a completely new picture in exactly the same art style as image 1: soft heavy charcoal and fine pencil hatching, chalk white and old bone emerging from deep black shadow, textured paper, soft vignette, a round broken shelf of cracked stone floating in black nothing, and one tiny dark human silhouette for scale. The subject is the monster from image 2, redesigned as "
E2=[('e01-blade-warden','blade_warden',"a skeletal swordsman as tall as a tower in torn burial cloth, antlers growing down around him like roots, one arm a huge jagged pale blade dragging on the stone."),
('e02-silk-regent','silk_regent',"a vast mantis-like queen wrapped in layers of torn white web that trail off the edge of the stone, thin folded arms, a veil hiding her head."),
('e03-drowned-oracle','drowned_oracle',"an enormous pale jellyfish-headed priest hanging in the air, a cracked bone helm, long black robes dissolving into hundreds of fine threads that touch the stone."),
('e04-reliquary-crab','reliquary_crab',"an immense white crab standing firmly on the stone with a ruined bone chapel growing out of its shell, every window black and empty, one crimson cord knotted round its larger claw. No lamps and no lights."),
('e05-bellback','bellback_pilgrim',"a gigantic hunched pilgrim beast on long arms, a mountain of cracked bells fused into its back, its head hidden beneath a hood."),
('e06-glass-centipede','glass_centipede',"a colossal pale centipede coiled in a tall spiral around a broken pillar, hundreds of thin human-like arms instead of legs, no eyes."),
('e07-thorn-seamstress','thorn_seamstress',"a towering seamstress of bare thorn branches in a ragged gown, her long needle fingers sewing the edge of the stone shelf back together with crimson thread."),
('e08-cinder-colossus','cinder_colossus',"a mountainous burnt-out stone giant sitting slumped with cold ash pouring from its open chest, tiny against its own shadow.")]
add(12,'klein','hollow-redo','cand/hollow',[dict(id=i,w=1024,h=1280,seed=2200+n,prompt=R2+d+Z,refs=[TA,str(S/f'refs/{r}.png')]) for n,(i,r,d) in enumerate(E2)])
HS="soft heavy charcoal and fine pencil hatching, chalk white and old bone emerging from deep black shadow, textured paper, a single accent of dull dried crimson, exactly like the drawing in image 2"
H=dict(hero=None,style=HS); V="nothing at all, only endless black void with the broken stone edges falling away"
F='cand/fav/'
add(13,'klein','hollow-grid-1','cand/scenes',[
 scene('v01-apology',2301,'tactical',['art/01-hollow-dark-1-new.png'],"pale cracked flagstones, each square a separate slab","broken white pillars",V,**H),
 scene('v02-apology-low',2302,'low',['art/01-hollow-dark-1-new.png'],"pale cracked flagstones, each square a separate slab","broken white pillars",V,**H),
 scene('v03-ladder-mother',2303,'tactical',[F+'h1b-ladder-mother.png'],"worn white stone slabs with thin black cracks","collapsed white ladders and rubble",V,**H),
 scene('v04-carrion-harp',2304,'tactical',[F+'h7-carrion-harp.png'],"pale stone slabs scattered with black feathers","broken harp frames of bone",V,**H),
 scene('v05-ashwing',2305,'tactical',[F+'h8-ashwing.png'],"pale slabs under a thin layer of white ash","shrouded standing stones",V,**H),
 scene('v06-apology-ui',2306,'tactical_ui',['art/01-hollow-dark-1-new.png'],"pale cracked flagstones, each square a separate slab","broken white pillars",V,ui=True,**H),
 scene('v07-cage-hound',2307,'iso',[F+'h5b-cage-hound.png'],"pale cracked flagstones, each square a separate slab","broken white pillars",V,**H),
 scene('v08-weight-boss',2308,'boss',[F+'h6b-the-weight.png'],"pale cracked flagstones with long scratch marks, each square a separate slab","broken white pillars and antlers",V,**H)])
