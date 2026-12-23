import sys; sys.path.insert(0,'tools')
from q import add,S
from b15 import CAR,r
C=[
('k01-nudge',"Extreme close view: the tip of one colossal chalk white cracked bone finger gently tips a dried crimson carved die onto its next side on a black engraved table."),
('k02-try-again',"Close view: a colossal chalk white bony hand scoops five dried crimson carved dice back up off a black engraved table, one die still rolling away."),
('k03-take-stock',"Top view of a black engraved tabletop: small open pots of crimson, verdigris, ochre and umber paint, a few fine brushes and a few tiny carved wooden tools laid out in neat rows, counted and sorted."),
('k04-steady-guard',"Close view: a small carved painted hero crouches behind a big round verdigris bronze shield, flakes of crimson paint bursting off the front of the shield in every direction."),
('k05-revive',"Close view: a small carved hooded figure lies on its back on black cloth, half bare chalk white and half painted, a very fine brush lays fresh wet crimson paint over its chest."),
('k06-salve',"Close view: a tiny round bronze tin of thick dark green paint-like salve, open, with one brush stroke of it wiped across a cracked chalk white carved hand."),
('k07-peel-away',"Close view: a thin steel blade lifts one long curl of old crimson paint off a black carved armour plate, bare white bone showing underneath."),
('k08-strip',"Close view: a carved painted beast standing in a shallow bronze bowl of clear liquid, all its colours running off into the liquid in crimson and green ribbons, its legs already bare white."),
('k09-mimic',"Two identical small carved hooded crimson figures stand face to face on a black table like a mirror image, but the right one is painted slightly wrong, with smeared drips and two hoods."),
('k10-destiny',"A single large ivory die balanced perfectly on one corner on a black engraved table, casting a very long shadow shaped like a reaching hand."),
('k11-unmake',"Close view: a carved black and bronze beast figure breaking apart into neat clean separate carved pieces that float apart in the air, every joint and wooden peg visible."),
('k12-second-wind',"A small carved painted hooded figure rises to one knee on a black table while a swirl of hundreds of crimson paint flakes flies back onto its bare white shoulder."),
('k13-reclaim',"Close view: a bronze dustpan and a small brush sweep up scattered crimson and white paint flakes from black wooden tiles into a neat glowing heap."),
('k14-hide',"A small carved hooded figure standing perfectly still in a long row of bare chalk white unpainted figures, it has covered itself with white dust so that only a thread of crimson shows."),
('k15-blood-price',"Close view: a carved bronze hand squeezes a small dried crimson carved heart over a black bowl, thick crimson paint dripping slowly into the bowl that is already half full."),
('k16-shield-wall',"Low view: five small carved painted heroes side by side behind overlapping verdigris bronze shields, a huge dark shape in the mist in front of them."),
]
add(8,'klein','qa-h-cards','cand/cards',[dict(id=i,w=1152,h=896,seed=6700+n,prompt=CAR+d+" No writing, no letters, no numbers.") for n,(i,d) in enumerate(C)])
