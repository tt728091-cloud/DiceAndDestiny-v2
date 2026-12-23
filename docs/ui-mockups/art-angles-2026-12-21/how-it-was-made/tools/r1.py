import sys; sys.path.insert(0,'tools')
from q import add,S
def paint(i,seed,src,env,extra='',w=1536,h=864):
    return dict(id=i,w=w,h=h,seed=seed,refs=[str(S/src)],prompt=f"Finish this 3D board game scene into a breathtaking cinematic photograph of a handmade dark fantasy tabletop diorama. Keep every figure, its pose, its size and its position, keep the camera angle, the board outline, every square tile and the glowing blue and red square outlines exactly as they are. Add richer carved detail and natural contact shadows under each figure, dust and faint mist in the light. {extra}Build a full three-dimensional environment around and behind the board: {env}. Palette of soot black, oily umber, dried crimson and tarnished verdigris bronze, warm side light, cool rim light, deep but readable shadows.")
def swap(i,seed,src,mon,what):
    return dict(id=i,w=1536,h=864,seed=seed,refs=[str(S/src),str(S/mon)],prompt=f"Edit image 1. Remove the big red-hooded warrior figure on the right side of the board completely. In its place, on the same tiles, stands the monster from image 2: {what}, as a huge carved and painted miniature, more than twice as tall as the warrior was, looming and facing the small figurine on the left. Keep the board, the square tiles, the grid lines, the blocks, the small figurine on the left, the surroundings, the camera angle and the lighting of image 1 exactly the same.")
if __name__=='__main__':
    add(8,'klein','r-tests','cand/r1',[
     paint('p-shore',11,'keep/s_shore.png','a drowned harbour at night, broken ship masts, wet black rocks with green moss, dark sea foam lapping at the table edge, sickly green aurora sky'),
     paint('p-road',12,'keep/s_road.png','a lonely moorland road at dusk, tall dry grass, black standing stones and leaning wooden posts, low fog, a bruised red sky'),
     swap('w-coffin',13,'cand/scenes/g11-gravewright-coffin-yard.png','cand/carved/c21-gravewright.png','a walking open coffin on thin crooked legs with many small arms'),
     swap('w-bishop',14,'cand/scenes/g14-bishop-chessboard.png','cand/carved/c26-hollow-bishop.png','a giant black chess bishop whose round head is split by a crooked grin of teeth'),
    ])
