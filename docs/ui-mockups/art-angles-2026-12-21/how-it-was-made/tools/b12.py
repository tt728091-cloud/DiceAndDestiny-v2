import sys; sys.path.insert(0,'tools')
from q import add,S
H=[('wanderer','p1-wanderer','a hooded traveller with a crimson hood, spear and round shield'),('smith','p2-knuckle-smith','a broad bald smith in verdigris bronze armour with a heavy hammer'),('ashwidow','p3-ash-widow','a hooded old woman in long dark robes with a tall staff'),('curse','p4-curse','a gaunt cursed fighter with ragged dark cloth'),('venom','p5-venom','a hooded poisoner in a ragged leather coat'),('reader','p7-bone-reader','a robed fortune teller in dark crimson robes')]
J=[]
for n,(k,f,d) in enumerate(H):
    J.append(dict(id=f'{k}-back',w=1024,h=1280,seed=60+n,refs=[str(S/f'cand/carved/{f}.png')],prompt=f"The same hand-carved painted miniature as in the reference image, {d}, same clothes, same colours, same engraving, same scale and same tabletop, but the miniature has been turned around: photographed from behind in a three-quarter back view, its back to the camera, facing away toward the upper right, face not visible, in a ready fighting stance leaning forward. Full figure from head to feet."))
    J.append(dict(id=f'{k}-strike',w=1024,h=1280,seed=80+n,refs=[str(S/f'cand/carved/{f}.png')],prompt=f"The same hand-carved painted miniature as in the reference image, {d}, same clothes, same colours, same engraving and same tabletop, now sculpted in a different pose: seen from behind in a three-quarter back view, lunging forward toward the upper right in the middle of a powerful attack, weapon swung out, cloth flying. Full figure from head to feet."))
add(8,'klein','t-hero-backs','cand/facings',J)
