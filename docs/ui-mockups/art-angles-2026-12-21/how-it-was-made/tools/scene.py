"""2.5D scene prompts painted over a board guide. Refs: guide, monster art..., hero art."""
from pathlib import Path
S=Path(__file__).resolve().parent.parent
KNS="hand-carved painted miniatures photographed on a tabletop, every surface covered in fine incised scrimshaw engraving, dark fantasy palette of soot black, oily umber, dried crimson and tarnished verdigris bronze, aged bone only as an accent, low warm side light, deep shadows, shallow focus"
def scene(i,seed,guide,mons,floor,cover,env,hero='cand/carved/p1-wanderer.png',style=KNS,ui=False,egg=None,extra='',w=1536,h=864):
    n=len(mons); refs=[str(S/f'refs/g_{guide}.png')]+[str(S/m) for m in mons]+([str(S/hero)] if hero else [])
    hi=n+2
    if egg is None: egg="Replace the large dark egg shape with the monster from image 2, standing on the same tiles, huge and looming, turned toward the hero."
    p=(f"Repaint image 1, a tactical game board seen from above, as finished 2.5D dark fantasy tactics game art. Keep the camera angle, the board outline and every square tile and grid line exactly where they are in image 1. "
       f"Art style, taken from image 2: {style}. The floor becomes {floor}, with every square still clearly readable. The grey blocks become {cover}. "
       +(f"Replace the small white pawn with the small hero from image {hi}, standing on that one tile. " if hero else "Replace the small white pawn with one tiny lone human survivor holding a spear, standing on that one tile. ")
       +egg+(" Keep the blue tiles glowing cold pale blue and the red tiles glowing dull ember red, exactly where they are." if ui else "")+f" {extra} The hero and the monster are strongly lit by one warm spotlight from the left with a cool rim light behind, so both stand out clearly from the darker floor. Around the board: {env}, fading into darkness.")
    return dict(id=i,w=w,h=h,seed=seed,prompt=p,refs=refs)
