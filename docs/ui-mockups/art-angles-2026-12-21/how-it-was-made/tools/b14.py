import sys; sys.path.insert(0,'tools')
from stage import *
FIX="Edit the reference photograph of a painted miniature. Keep the same figure, the same pose, the same size, the same tabletop and the same camera. "
J=[]
for n,(k,fl) in enumerate([('wanderer','p1-wanderer'),('smith','p2-knuckle-smith'),('ashwidow','p3-ash-widow')]):
    r=[str(S/f'cand/carved/{fl}.png')]
    J+=[dict(id=f'u{n+1}a-{k}-chipped',w=1024,h=1280,seed=700+n,refs=r,prompt=FIX+"Now about a third of its paint has chipped and flaked away in ragged patches, and under the paint it is raw chalk white bone with fine black hairline cracks. The rest keeps its original dark colours."),
        dict(id=f'u{n+1}b-{k}-hollow',w=1024,h=1280,seed=710+n,refs=r,prompt=FIX+"Now nearly all of its paint is gone: the whole figure is raw chalk white bone with deep black cracks and charcoal shadows, parts of the cloak and one arm have crumbled away so that you can see it is hollow and pitch black inside. Only one small patch of dried crimson paint is left on the chest.")]
H=dict(disc=False,thick=.2,emit=.35)
sp=dict(cfg=dict(split=6,floor2=P+'t7c-hollow.png',broken=.55,frame=False,table=False,tile_h=.5,ambient=(.002,.002,.0025),floor_rough=.8))
A={
'u10-two-worlds':dict(mon=[('apology',9.6,3.2,4.4,H),('coffin',3.0,2.4,3.0)],grid=(13,8),heroes=[('wanderer',5.5,5.5,1.6),('smith',3.5,6.5,1.6),('ashwidow',7.5,6.5,1.5)],cam='tac',floor='t2-marble',look=(0,.1,1.1),**sp),
'u11-two-worlds-iso':dict(mon=[('weight',9.8,3.2,3.8,H),('bishop',3.2,2.4,3.3)],grid=(13,8),heroes=[('reader',5.5,4.5,1.6),('smith',4.5,6.5,1.6)],cam='right',floor='t5-oxblood',look=(0,.1,1.1),**sp),
}
if __name__=='__main__':
    list(T(2).map(lambda i: render('st_'+i,**cfg(A[i])),A))
    two="Finish this 3D board game scene into a breathtaking cinematic key artwork of two worlds on one board. Keep every figure, its shape, its pose, its size and its position, keep the camera angle, every square tile and the glowing blue and red square outlines exactly as they are. The left half of the board is a real richly carved and painted tabletop diorama in soot black, umber, dried crimson and verdigris bronze, with warm side light, mist and ruined scenery behind it. Towards the right the paint flakes away, the colour drains out completely and the board breaks apart into floating stone tiles, and the whole right half becomes a black and white charcoal drawing of bone white stone and deep empty black nothing. The big monster on the right is chalk white charcoal, the monster on the left is painted and carved."
    J+=[dict(id=i,w=1536,h=864,seed=720+n,refs=[str(S/f'bl/st_{i}.png')],prompt=two) for n,i in enumerate(A)]
    J.append(dict(id='u12-hand-under-board',w=1536,h=864,seed=730,refs=[str(S/'bl/st_a02-bishop-party.png')],prompt="Finish this 3D board game scene into a breathtaking cinematic photograph of a handmade dark fantasy tabletop diorama. Keep every figure, its pose, its size and its position and every square tile. The far right corner of the board has broken away, and out of the black emptiness beneath the table one colossal chalk white bony hand, as long as the whole board, has reached up and closed its fingers over the edge of the board. Everything painted is soot black, umber, dried crimson and verdigris bronze; the giant hand is colourless white charcoal and bone."))
    add(8,'klein','q-underside','cand/under',J)
