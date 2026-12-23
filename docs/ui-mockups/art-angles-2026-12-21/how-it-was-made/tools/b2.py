import sys; sys.path.insert(0,'tools')
from q import add
from favs import KN,E
from scene import scene
from pathlib import Path
S=Path('.').resolve()
P=lambda i,seed,d,refs=None: dict(id=i,w=1024,h=1280,seed=seed,prompt=d,**({'refs':[str(S/r) for r in refs]} if refs else {}))
hero=lambda d:f"{KN}. The subject is a small lone human hero, {d} Practical worn layered clothing, seen three-quarter from the front, standing in a ready pose. Full body shown, strong readable silhouette."
re=lambda d:f"Redesign the hero in this image completely as a new sculpture. New art style: {KN}. The hero is now {d} Keep the original silhouette and pose recognisable. Full body shown."
add(8,'klein','heroes','cand/carved',[
 P('p1-wanderer',1301,hero("a wiry wanderer in a tattered dried-crimson hood and patched soot-black coat, holding a short spear with a bone point and a small round bronze buckler.")),
 P('p2-knuckle-smith',1302,hero("a broad old gambler-knight in dented verdigris bronze armour over black wool, a heavy maul made from one huge carved bone die, a belt of small dice.")),
 P('p3-ash-widow',1303,hero("a grim old woman in heavy black mourning robes and an oxblood shawl, carrying a tall iron censer staff trailing grey ash, a carved bone half mask.")),
 P('p4-curse',1304,re("a masked occultist wrapped from neck to boots in soot-black bandages covered in tiny engraved script, a carved bone mask, tarnished bronze rings, bruised violet smoke curling from the hands."),['refs/curse.png']),
 P('p5-venom',1305,re("a hunched poisoner in a ragged black feathered cloak with an oxblood lining, a carved bone bird mask, verdigris glass vials strapped across the chest, a small hooked bronze knife."),['refs/venom.png'])])
F='cand/fav/'
sc=[
 scene('g01-cairn-toll-road',1401,'tactical',[F+'k1-cairn-blood.png'],"dark wet slate flagstones with thin tarnished bronze inlay between the squares","broken carved milestones wrapped in crimson cord","a ruined mountain road with gallows posts and dead grass"),
 scene('g02-warden-drowned-chapel',1402,'tactical',[F+'k6-blade-warden.png'],"flooded black marble chapel floor under a finger of still dark water, each square reflecting faintly","toppled carved stone pews and a cracked font","a drowned ruined chapel with broken pillars standing in black water"),
 scene('g03-reef-tidal-flat',1403,'tactical',[F+'k9-reef-breaker.png'],"wet black tidal sand and barnacled planks laid in squares","rib bones of a wrecked ship crusted with verdigris barnacles","a night shoreline with a shipwreck and crimson seaweed"),
 scene('g04-tusk-thorn-orchard',1404,'tactical',[F+'k7-flint-tusk.png'],"packed dark earth divided into squares by thin roots, scattered with dead red leaves","gnarled dead tree stumps wound with thorns","a black thorn orchard with bare twisted trees"),
 scene('g05-bellback-bell-yard',1405,'tactical',[F+'k8-bellback.png'],"cracked umber brick paving laid in squares","huge cracked verdigris bronze bells lying half sunk in the ground","a graveyard of giant fallen bells under a dark sky"),
 scene('g06-croupier-table',1406,'tactical',[F+'k5-croupier.png'],"a gaming table of worn oxblood leather squares stitched with bronze thread","tall stacks of old bone dice and black lacquer tokens","a vast dark gaming table edge with scattered giant cards and coins",),
 scene('g07-toad-peat-causeway',1407,'tactical',[F+'k10-toll-toad.png'],"rotten black timber boards laid in squares over peat bog, slick with moss","tarred wooden posts hung with bronze tokens","a misty black peat bog with reeds and drowned trees"),
 scene('g08-pipjaw-pack',1408,'pack',[F+'k4-pipjaw.png'],"dirty grey ash-covered cobbles laid in squares","frozen butcher's blocks and barrels","a burnt village street under falling ash",egg="Replace each of the three dark egg shapes with one hound like the monster in image 2, each standing on its own tile in a different stalking pose, turned toward the hero."),
 scene('g09-cairn-ui',1409,'tactical_ui',[F+'k1-cairn-blood.png'],"dark slate flagstones with thin bronze lines between the squares","broken carved milestones","a ruined mountain road at night",ui=True),
 scene('g10-warden-low',1410,'low',[F+'k6-blade-warden.png'],"cracked black flagstones with dried crimson moss in the joints","broken antlered statues","a ruined courtyard with tall dead trees in fog")]
add(9,'klein','carved-grid-1','cand/scenes',sc)
