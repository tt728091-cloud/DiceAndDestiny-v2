import sys; sys.path.insert(0,'tools')
from q import add
KN2="Photograph of an exquisitely hand-carved and painted miniature sculpture, every surface covered in fine incised engraving, dark fantasy palette of soot black, oily umber, dried crimson and tarnished verdigris bronze with small inlays of aged ivory, standing on a worn black leather tabletop, low warm side light, near-black background, shallow focus"
E2="Full body shown, very strange anatomy, silent and frightening, strong unusual silhouette, no horns, no human skull."
C=[('c21-gravewright',"a walking coffin: a tall black lacquered coffin standing upright on four long jointed insect legs, its lid ajar with darkness inside, many thin carpenter's arms holding saws, chisels and nails reaching out through the gap."),
('c22-understairs',"a very long centipede whose body is a broken wooden staircase, each step a body segment, banister rails as legs with small black gloves, its front end an open drawer full of teeth, rearing up."),
('c23-mother-thimble',"a giant spider with a round oxblood velvet pincushion for a body stuck full of long bronze needles, an upside-down dented verdigris thimble where its head should be, crimson thread stretched between its thin black legs."),
('c24-sump-king',"an enormous glistening black leech rearing up like a cobra, no arms, no eyes, its round open mouth ringed with hundreds of small ivory teeth, a heavy barnacled bronze crown sunk halfway down its neck."),
('c25-nine-eel',"a writhing standing column of nine thick black eels braided around each other like rope, their open mouths facing every direction at the top, an empty tattered crimson cloak tied around the middle of the braid."),
('c26-hollow-bishop',"a smooth armless figure shaped exactly like a giant black chess bishop, one deep diagonal slit across its rounded head packed with ivory teeth, its base a skirt of crawling bronze beetles."),
('c27-bone-fiddler',"a tall gaunt cricket insect standing on its long bent hind legs, playing its own exposed ribs with a violin bow, its wings folded like a tattered tailcoat, its head a smooth oval with two long antennae curled like violin scrolls."),
('c28-bailiff',"a massive walking chest of drawers on two thick ox legs, dozens of small black drawers, some hanging open with crimson ribbons and old papers spilling out, two enormous chained arms, a bronze padlock where a head would be."),
('c29-tongue-tree',"a bare black tree walking on its roots, its branches hung with dozens of small bronze bells and long dark red ribbons, a wide toothed split opening in the middle of its trunk."),
('c30-the-tailor-moth',"a huge moth standing upright wrapped in its own wings like an engraved velvet cloak, bronze eye-spots glinting on the wings, thin black arms threading a needle, its head only a tuft of black fur with feathered antennae."),
('c31-well-dweller',"a round stone well walking on six wet black crab legs, its bucket chain and rope used like a long arm, two rows of ivory teeth around the rim, dark water spilling over the edge."),
('c32-hourglass-widow',"a tall narrow insect whose body is a cracked bronze hourglass filled with dark red sand running out onto the floor, held between two black lacquered carapaces, eight needle legs, no face."),
('c33-the-choirmaster',"a tall hunched vulture in a high crimson ruff collar and black robe, the front of its body an open row of verdigris organ pipes, holding a thin ivory baton in one folded wing."),
('c34-plough-beast',"a headless ox-like beast with a rusted iron plough blade growing out of its shoulders in place of a head, black earth and dead roots packed into its engraved hide, crimson harness straps trailing broken chains.")]
if __name__=='__main__':
    add(8,'klein','z-carved-2','cand/carved',[dict(id=i,w=1024,h=1280,seed=1500+n,prompt=f"{KN2}. The subject is {d} {E2}") for n,(i,d) in enumerate(C)])
