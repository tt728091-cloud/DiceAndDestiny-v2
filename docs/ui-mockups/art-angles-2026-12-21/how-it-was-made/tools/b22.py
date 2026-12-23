import sys; sys.path.insert(0,'tools')
from q import add,S
from b7 import KN2,E2
T=[('f05b-the-scraper',"a very tall thin stooped creature with no face, only a smooth bone white oval, its body made of hundreds of curled flakes of peeled crimson, green and gold paint like shaggy feathers, its two long arms ending in broad flat steel paint scraper blades instead of hands."),
('f05c-the-scraper',"a huge praying mantis carved from bone white wood whose two folded forelegs are broad steel paint scraper blades, long curls of peeled crimson and verdigris paint hanging from the blades and piling up around its feet."),
('f06b-turpentine-widow',"a tall narrow waterfall of clear liquid pouring down from a floating bronze ring, shaped faintly like a long veil with nothing and nobody inside it, the black floor beneath washed to bare white in a wide pool, thin painted streaks of crimson running away from it."),
('d30b-loaded-man',"a tall crooked thin creature in a long torn umber coat whose head is one giant heavy black lacquer cube with neat round ivory pips on every side, an enormous black die, tilted so heavily to one side that its thin neck bends, long bronze-weighted fingers dragging on the ground."),
('d30c-loaded-man',"a giant black lacquer die with neat round ivory pips, as big as a wagon, balanced on the shoulders of a small crooked headless coat creature with very long arms, the die is its head, the weight pushing its knees apart."),
('f15-the-stencil',"a flat towering creature cut out of one thin sheet of rusted iron like a stencil, the shape of a stag-like beast with long legs, through its holes you see only darkness, wet crimson paint sprayed on the ground behind it in the same shape."),
('f16-ink-leech',"a huge glossy black leech made of wet ink rising like a wave, several small white carved figures stuck to its skin with their colour draining into it through thin crimson threads."),
('f17-the-easel',"a tall three-legged creature that is an old wooden painter's easel, its body a stretched torn canvas with a huge dark crimson brush stroke for a mouth, long jointed wooden arms holding knives and brushes."),
]
add(8,'klein','qa-f-takers2','cand/carved',[dict(id=i,w=1024,h=1280,seed=6500+n,prompt=f"{KN2}. The subject is {d} {E2}") for n,(i,d) in enumerate(T)])
