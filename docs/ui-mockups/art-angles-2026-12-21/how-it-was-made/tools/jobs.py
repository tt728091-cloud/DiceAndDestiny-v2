"""Build job files from angles.py. portraits -> t2i; redo/flat/board -> reference edits."""
import json, sys
from pathlib import Path
S=Path(__file__).resolve().parent.parent; sys.path.insert(0,str(S/'tools'))
from angles import A
def portrait(x,c):
    return f"{x['style']}. The subject is {c[1]}. Full body shown, dark fantasy creature design, strange, silent and frightening, strong readable silhouette, plenty of empty space around it. The scene is {x['flat']}."
def redo(x):
    k,n,d=x['redo']
    return f"Redesign the creature in this image completely. New art style: {x['style']}. The creature is now {d}. Keep a hint of the original silhouette so it is still recognisable, but make it stranger and more frightening. Full body, a new composition, dark fantasy. The setting is {x['flat']}."
def flat(x):
    return f"Create a wide side-view battle scene for a flat 2D dark fantasy video game, seen from eye level with a straight horizon, using the monster from the reference image. Art style, exactly like the reference image: {x['style']}. Setting: {x['flat']}. On the far left stands {x['hero']}, seen from the side and facing right. On the right, towering many times taller than the survivor, stands the same monster from the reference image, facing left toward the survivor. The middle of the picture between them is empty open ground. The bottom of the picture is plain simple ground."
def board(x):
    return f"Repaint image 1, a tactical game board seen from high above, as finished 2.5D dark fantasy tactics game art. Keep the camera angle, the board outline and every square tile and grid line exactly where they are in image 1. Art style, taken from image 2: {x['style']}. The floor becomes {x['board']}. Replace the small white pawn with {x['hero']}, standing on that one tile. Replace the large dark egg shape with the monster from image 2, standing on the same tiles, large and looming. Around the board: {x['flat']}, fading into darkness."
def seed(x,k): return 1000*x['n']+k
def make(ver=''):
    t2i=[];ed=[]
    for x in A:
        i=f"{x['n']:02d}-{x['slug']}"
        t2i+= [dict(id=f"{i}-1-new",w=1024,h=1280,seed=seed(x,1),prompt=portrait(x,x['a'])),
               dict(id=f"{i}-2-new",w=1024,h=1280,seed=seed(x,2),prompt=portrait(x,x['b']))]
        ed+= [dict(id=f"{i}-3-redo",w=1024,h=1280,seed=seed(x,3),prompt=redo(x),refs=[str(S/f"refs/{x['redo'][0]}.png")])]
    return t2i,ed
def scenes(src):
    out=[]
    for x in A:
        i=f"{x['n']:02d}-{x['slug']}"; p=str(Path(src)/f"{i}-1-new.png")
        out+=[dict(id=f"{i}-4-flat",w=1536,h=864,seed=seed(x,4),prompt=flat(x),refs=[p]),
              dict(id=f"{i}-5-grid",w=1536,h=864,seed=seed(x,5),prompt=board(x),refs=[str(S/'refs/_board_pawns.png'),p])]
    return out
if __name__=='__main__':
    t,e=make(); (S/'jobs').mkdir(exist_ok=True)
    json.dump(t,open(S/'jobs/t2i.json','w'),indent=1); json.dump(e,open(S/'jobs/redo.json','w'),indent=1)
    json.dump(scenes(S/'art'),open(S/'jobs/scenes.json','w'),indent=1); print(len(t),len(e),50)
