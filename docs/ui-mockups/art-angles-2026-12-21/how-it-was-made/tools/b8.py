import sys; sys.path.insert(0,'tools')
from q import add
from b7 import KN2
from pathlib import Path
S=Path('.').resolve()
H="Full body shown, realistic human proportions, a living person and not a monster, boots on, practical worn layered clothing, seen three-quarter from the front in a ready stance, strong readable silhouette."
P=lambda i,seed,d,refs=None: dict(id=i,w=1024,h=1280,seed=seed,prompt=d,**({'refs':[str(S/r) for r in refs]} if refs else {}))
add(8,'klein','zz-heroes-2','cand/carved',[
 P('p1-wanderer',1311,f"{KN2}. The subject is a small lone human wanderer with a weathered bearded face half in shadow under a tattered dried-crimson hood, patched soot-black coat, short spear, small round bronze buckler. {H}"),
 P('p2-knuckle-smith',1312,f"{KN2}. The subject is a broad old human gambler-knight with a grey braided beard and a scarred bare head, dented verdigris bronze armour over black wool, resting both hands on a heavy maul whose head is one huge ivory die, a belt of small dice. {H}"),
 P('p3-ash-widow',1313,f"{KN2}. The subject is a grim old human woman with a lined face and grey hair under a black mourning veil, heavy black robes and an oxblood shawl, holding one tall iron staff with a smoking bronze censer bowl on top. {H}"),
 P('p5-venom',1315,f"Redesign the hero in this image completely as a new sculpture. New art style: {KN2}. The hero is now a lean hunched human poisoner in a ragged black feathered cloak with an oxblood lining, a black leather plague mask with a long beak pushed up on his forehead, verdigris glass vials strapped across his chest, a small hooked bronze knife in one hand and a green vial in the other. No lantern. Keep the original silhouette recognisable. {H}",['refs/venom.png']),
 P('p6-lamplighter-orphan',1316,f"{KN2}. The subject is a young adult human scout, slim, short cropped hair, soot-smeared face, oversized dark umber coat with crimson patches, a coil of rope and a long hooked bronze pole over one shoulder. No lamp. {H}"),
 P('p7-bone-reader',1317,f"{KN2}. The subject is a tall human fortune-teller in layered soot-black and oxblood robes, a cloth blindfold over the eyes, strings of small ivory dice hanging from both sleeves, one hand open with three dice floating above it. {H}")])
