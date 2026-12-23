import sys; sys.path.insert(0,'tools')
from q import add
from b7 import KN2,E2
T=[('n01-drawstring-maw',"a big sagging black velvet dice bag that has come alive, its gathered opening is a round puckered mouth ringed with long crooked bone teeth, it drags itself forward on its two thick crimson drawstring cords like arms, a few dice spilling out."),
('n02-domino-serpent',"a long rearing serpent whose body is a chain of old black dominoes with bone pips joined like vertebrae, one flat wide domino for a head split open into a fanged mouth."),
('n03-house-of-cards',"a tall fragile giant built from hundreds of leaning black and crimson lacquered playing cards stacked like a house of cards, long arms made of fanned cards, several cards falling from its shoulders, no writing."),
('n04-the-missing-piece',"a broken slab of thick torn crimson velvet box lining standing upright, with a deep empty black hole in it cut exactly in the shape of a hooded person, pale thin fingers reach out of the hole and grip its edges."),
('n05-rules-preacher',"a very tall thin robed preacher made entirely of folded yellowed paper pages, a crown of torn paper spikes, no face, only a long red ribbon bookmark hanging out like a tongue, paper hands raised."),
('n06-abacus-centipede',"a huge centipede whose ribs are the bronze wires of an old abacus with sliding bone and crimson beads, many thin dark wooden legs, curved up as if about to strike."),
('n07-the-spinner',"a thin dancer-like creature standing on the single sharp iron point of a spinning top, its wide black and crimson skirt is the heavy turned wood body of the top, four long blade arms held out, no face, a smooth knob for a head."),
('n08-draughts-tower',"a leaning tower of thick round black and crimson draughts pieces stacked like a spine with two heavy arms and short legs, a wide gap between two of the discs near the top is its toothed mouth."),
('n09-the-jack',"a savage six pointed iron playing jack the size of a boar rolling on its ball ended spikes, a cluster of small wet amber eyes in the centre where the arms cross, verdigris and rust."),
('n10-marble-toad',"a squat broad toad creature with a huge swollen half transparent throat sac full of glowing dark glass marbles, more marbles set along its back, crimson and verdigris skin."),
('n11-the-puppet-judge',"a jointed wooden puppet judge in a heavy black robe with a long curled horsehair wig and a huge gavel, taut crimson strings rise from its wrists and head straight up out of the picture into the dark, blank unpainted oval for a face."),
('n12-baize-shark',"a shark-like beast bursting up through torn dark green gaming table cloth, the cloth still stretched over its back and fins like skin, rows of brass table-edge studs along its spine, a wide mouth of splintered wood."),
('n13-the-lid',"a hermit crab creature carrying a big broken black lacquered game box lid as its shell, long bony painted legs, coins, counters and pawns stuck to it, eyes on stalks in the dark under the lid."),
('n14-the-cheat',"a grinning thin man-shaped creature in a patched plum tail coat with far too many sleeves and hands, extra playing cards, dice and pawns sliding out of every sleeve, its head is a folded blank card.")]
add(8,'klein','qa-j-box','cand/carved',[dict(id=i,w=1024,h=1280,seed=2600+n,prompt=f"{KN2}. The subject is {t} {E2}") for n,(i,t) in enumerate(T)])
