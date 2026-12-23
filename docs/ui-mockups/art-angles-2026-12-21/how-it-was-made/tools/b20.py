import sys; sys.path.insert(0,'tools')
from q import add,S
from b7 import KN2,E2
CARW="In this world every living thing is a painted carved figure and unpainted things are chalk white bone. "
T=[
('f01-the-licker',"a long low chalk white hairless hound-like beast on bent bony legs, unpainted, with one enormously long wet tongue dragging on the ground, its mouth, tongue and chest stained with stolen crimson and green paint."),
('f02-varnish-mother',"a hunched mountain of dripping dark amber varnish crawling forward on thick melting arms, several small painted carved figures trapped inside the clear amber of its body like insects in resin."),
('f03-the-palette',"a giant flat round crab whose shell is an old wooden painter's palette with a thumb hole and shallow wells of wet crimson, verdigris, ochre and black paint spilling over the edge, thin jointed legs made of brush handles."),
('f04-brush-wolves',"three lean wolves carved from black wood whose manes and tails are long stiff paint brush bristles dipped in wet crimson and verdigris paint, narrow blank heads, circling together."),
('f05-the-scraper',"a very tall stooped faceless figure in a leather apron, its long arms ending in wide flat steel paint scraper blades, curls and flakes of peeled crimson and green paint hanging all over its clothes like feathers."),
('f06-turpentine-widow',"a tall thin draped figure made of clear running liquid pouring down from a veil, half transparent, where the liquid touches the floor all colour has washed away to chalk white."),
('f07-unfinished-king',"a huge seated king figure who was never finished: the left half finely carved and painted in crimson and bronze, the right half still a raw rough uncarved block of white bone with chisel marks and pencil lines."),
('f08-the-restorer',"a bent spidery repairer creature whose body is glued together from mismatched broken pieces of many different painted figures, too many arms holding a glue pot, tiny clamps and a needle, all the pieces in wrong places."),
('f09-the-gilder',"a proud heavy lion-shaped beast covered in torn peeling gold leaf, where the gold has peeled there is black rotten wood, sheets of gold leaf fluttering from it like shed skin, no face, a smooth gold blank."),
('f10-worm-in-the-wood',"a gigantic pale segmented woodworm bursting out of a cracked black carved wooden floor, round hard dark mouthparts full of splinters, sawdust pouring around it, its body bored through with round holes."),
('f11-dry-rot',"a slumped carved wooden soldier figure split open lengthwise by huge layered brown and dusty white shelf fungus growing out of its back and neck, long threads of white mould binding its limbs, head replaced by a fungus fan."),
('f12-the-counterfeit',"a badly made copy of a hooded crimson wanderer hero with a spear and a round shield, its proportions wrong, one arm twice too long, its hood smooth and empty with painted eyes put in the wrong places down its chest, paint smeared and dripping."),
('f13-glue-horse',"a tall horse-shaped mass of stringy yellow brown glue holding together broken bridles, wooden legs and hooves, long sticky strands stretching between its legs, no eyes."),
('f14-the-collector',"an immense stooped figure in a long black coat whose open coat is a cabinet of small velvet-lined compartments, in every compartment stands a tiny painted figure, long white gloved fingers choosing one, a tall featureless hat brim hiding everything above."),
]
M=[
('m01-pawnlings',"a pack of seven small black chess pawns that have grown thin insect legs and a wide toothed mouth across the middle, running together."),
('m02-dice-mites',"a swarm of small eight-legged mites whose bodies are old bone dice with black pips, climbing over each other in a little wave."),
('m03-needle-hens',"four ragged hens made of pincushions, long bronze needles for beaks and legs, crimson velvet bodies stuffed with straw."),
('m04-key-rats',"five long thin black rats with verdigris bronze keys for tails and small padlocks for heads, crouching together."),
('m05-spoon-monks',"three small robed hunched monks whose heads are big dented bronze spoons, standing in a row holding empty bowls."),
('m06-bell-ticks',"six fat round ticks whose bodies are cracked verdigris bells, thin black legs, a small clapper hanging out for a mouth."),
('m07-ribbon-snakes',"a knot of long flat snakes made of torn crimson ribbon and black lace, rising up together, bronze pins for fangs."),
('m08-hinge-crows',"a flock of five crows cut from black iron door hinges and latches, wings half open, perched on a broken plank."),
]
H=[
('p8-gravedigger',"a broad quiet gravedigger hero in a mud-stained umber greatcoat, a long black spade over one shoulder, a coil of crimson rope at the belt, wide hat brim, bronze buttons."),
('p9-ratcatcher',"a wiry small ratcatcher hero in patched verdigris leather, a tall wicker cage on the back, a hooked iron pole, many small traps hanging from the belt, a crimson scarf across the mouth."),
('p10-bell-ringer',"a tall strong bell-ringer hero wearing a broken bronze bell as a shoulder guard, thick ropes wrapped around the forearms, swinging a heavy bell clapper on a rope, crimson sash."),
('p11-the-tanner',"an old stern tanner hero in a heavy oxblood leather apron, two curved flaying knives, rolls of engraved leather strapped on the back, grey braided hair."),
('p12-stilt-walker',"a slender stilt-walker hero on tall black wooden stilts, long torn crimson and black coat reaching down past the knees, a thin bronze lance, a blank ivory half mask."),
('p13-the-mender',"a young mender hero with a satchel of tiny pigment pots and brushes, one arm bare chalk white and unpainted, holding a long fine brush like a spear, crimson wraps, bronze-rimmed spectacles."),
]
P=[dict(id=i,w=1024,h=1280,seed=6100+n,prompt=f"{KN2}. The subject is {d} {E2}") for n,(i,d) in enumerate(T)]
P+=[dict(id=i,w=1216,h=1024,seed=6200+n,prompt=f"{KN2}. The subject is {d} All of them shown whole, silent and frightening, no horns, no human skull.") for n,(i,d) in enumerate(M)]
P+=[dict(id=i,w=1024,h=1280,seed=6300+n,prompt=f"{KN2}. The subject is {d} Full body shown, heroic, worn and weary, strong clear silhouette, no horns, no skull, no lamp.") for n,(i,d) in enumerate(H)]
P+=[dict(id='w06b-pigment-seller',w=1024,h=1280,seed=6400,prompt=f"{KN2}. The subject is a bent old travelling pigment seller in a hood so deep that nothing can be seen inside it, a tall black chest of tiny drawers on the back, four long thin arms, each hand offering a small open pot of wet paint: crimson, verdigris, ochre and white. Full body shown, strange, quiet, no horns, no skull.")]
if __name__=='__main__':
    add(8,'klein','q-takers','cand/carved',P[:14]); add(8,'klein','r-packs','cand/carved',P[14:])
