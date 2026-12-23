import sys; sys.path.insert(0,'tools')
from q import add
from favs import KN,E
from pathlib import Path
S=Path('.').resolve(); TA=str(S/'art/01-hollow-dark-1-new.png')
# Hollow Dark: carry the Tall Apology's own hand as a style reference
SR="Create a completely new picture in exactly the same art style as the reference image: soft heavy charcoal and fine pencil hatching, chalk white and old bone emerging from deep black shadow, textured paper, soft vignette, a round broken shelf of cracked stone floating in black nothing, and one tiny dark human silhouette for scale. Do not copy the creature from the reference. The new creature is "
hd=[('h1b-ladder-mother',"a gigantic gaunt thing draped in rags on its hands and knees, its spine torn upward into an impossibly tall crooked ladder of vertebrae that climbs out of the picture, tiny people climbing the rungs, long white hair hiding its head."),
('h2b-listener',"a colossal pale stag-legged beast with no face at all, its whole head is one enormous folded human ear on a long bowed neck, bending down to listen to the tiny human."),
('h3b-long-veil',"a towering bride-like shape completely hidden under a long rotten veil that pours down over the edge of the stone, dozens of thin pale hands gripping the hem from underneath."),
('h5b-cage-hound',"an impossibly tall starved hound, its ribcage an open empty iron-less birdcage of bone with a small door hanging loose, its long muzzle stitched shut with dull crimson thread, fine hair hanging from its belly to the ground."),
('h6b-the-weight',"a house-sized knot of matted white hair, antlers and driftwood with no head, dragging itself over the stone with two enormously long bony arms toward the tiny human."),
('h11-the-bowing-chapel',"a tall ruined bone chapel that is alive, bent forward on six thin insect legs, its steeple curling over like a neck, its doorway a dark empty mouth hung with threads.")]
if __name__=="__main__": add(6,'klein','hd-style','cand/fav',[dict(id=i,w=1024,h=1280,seed=950+n,prompt=SR+d+' Full body, frightening, silent, strong silhouette.',refs=[TA]) for n,(i,d) in enumerate(hd)])
C=[('c01-tithe-stag',"an emaciated giant stag with soot-black hide, its carved bone face split down the middle and hinged open like two cupboard doors with darkness inside, tarnished bronze offering bowls hanging from its antlers on crimson cords."),
('c02-gravewright',"a hunched carpenter beast with a coffin-lid shell of black lacquered wood on its back, long arms ending in carved bone chisels and saws, a leather apron, no eyes, only a wide jaw holding a row of iron nails."),
('c03-understairs',"a huge centipede-like creature assembled from broken banisters, chair legs and dark lacquered furniture, many small gloved hands along its sides, its head an open drawer full of teeth."),
('c04-mother-thimble',"a bloated seamstress insect with a dark oxblood velvet pincushion body stuck full of long bronze needles, a dented verdigris thimble for a head, six thin black arms drawing out crimson thread."),
('c05-the-sump-king',"an enormous wet black leech rearing up in a collar of barnacled verdigris bronze, a crooked crown sunk into its flesh, a round mouth ringed with carved bone teeth, two tiny useless arms holding a sceptre."),
('c06-nine-eel',"a knot of nine thick black and umber eels braided together into the rough shape of a standing man, wearing a tattered crimson cloak, a small carved bone mask loosely tied where the face should be."),
('c07-regret-rook',"a crooked stone chess tower walking on the scaly legs of a giant crow, black wings folded around the battlements, a long carved bone beak sticking out of the doorway, all its windows dark."),
('c08-the-hollow-bishop',"a tall smooth hooded figure shaped like a chess bishop, soot-black engraved lacquer, a single diagonal slit across its head opened wide and full of small bone teeth, no arms, a hem of crawling black beetles."),
('c09-cathedral-tick',"a gigantic swollen tick with an oxblood lacquered belly held in ribs of verdigris bronze tracery like a church window, eight thin hooked black legs, a tiny carved bone head."),
('c10-bone-fiddler',"a gaunt man-sized cricket-like musician with charcoal carapace and tattered tailcoat wings, sawing a long bow across its own exposed bone ribs, head tilted, long antennae curled like violin scrolls."),
('c11-the-bailiff',"a massive ox-shouldered brute in a rusted chain cloak, its torso a black chest of many small drawers, some hanging open with crimson ribbons spilling out, a bronze padlock where its face should be."),
('c12-ash-ram',"a colossal ram with a furnace-black engraved body cracked like cold coal, huge spiral carved bone horns covered in tiny script, grey ash pouring from its open jaw, crimson cord knotted through its fleece.")]
if __name__=="__main__": add(7,'klein','carved-1','cand/carved',[dict(id=i,w=1024,h=1280,seed=1100+n,prompt=f"{KN}. The subject is {d} {E}") for n,(i,d) in enumerate(C)])
