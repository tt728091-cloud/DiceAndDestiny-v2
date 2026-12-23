import sys; sys.path.insert(0,'tools')
from q import add,S
H="One single colossal ancient hand sculpted from chalk white cracked bone, extremely long thin bony fingers, thin tendons, black hairline cracks, charcoal shading, isolated on a plain flat black background, the long forearm coming straight down from the top edge of the picture, "
J=[dict(id='h1-hand-pinch',w=896,h=1408,seed=11,prompt=H+"the hand hanging down with thumb and two fingers pinched together at the bottom centre as if holding a tiny object, side view."),
dict(id='h2-hand-pinch',w=896,h=1408,seed=12,prompt=H+"thumb and forefinger almost touching at the bottom centre as if about to pick up a chess piece, seen from the front."),
dict(id='h3-hand-open',w=896,h=1408,seed=13,prompt=H+"the hand hanging open with spread fingers pointing down, seen from the front."),
dict(id='h4-hand-pinch',w=896,h=1408,seed=14,prompt=H+"the fingers closed gently around empty air at the bottom, like a claw picking up a small chess piece, three quarter view.")]
HO="Edit the reference photograph of a painted miniature. Keep the same figure, the same pose, the same size and the same camera. Now all of its paint is gone: the whole figure is raw chalk white bone with deep black cracks and charcoal shadows, pieces of the cloak have crumbled away so that you can see it is hollow and pitch black inside."
J+=[dict(id=f'{k}-hollow',w=1024,h=1280,seed=860+n,refs=[str(S/f'cand/facings/{k}.png')],prompt=HO) for n,k in enumerate(['wanderer-back','smith-back','reader-back'])]
add(8,'klein','qa-b-hand','cand/under',J)
