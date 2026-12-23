"""Favourites series: Knucklebone with a dark fantasy palette, and more of The Hollow Dark."""
import json,sys
from pathlib import Path
S=Path(__file__).resolve().parent.parent; sys.path.insert(0,str(S/'tools'))
from angles import A
st={x['n']:x for x in A}
KN="Photograph of an exquisitely hand-carved miniature monster sculpture, every surface covered in fine incised scrimshaw engraving, painted in a dark fantasy palette of soot black, oily umber, dried crimson and tarnished verdigris bronze, with aged bone only as an accent on skull, horns, claws and blade. Worn black leather tabletop, low warm side light, near-black background, shallow focus"
HD=st[1]['style']; VOID=st[1]['flat']
E="Full body shown, strange, silent and frightening, strong readable silhouette."
J=[]
def add(i,seed,p,refs=None):
    d=dict(id=i,w=1024,h=1280,seed=seed,prompt=p)
    if refs: d['refs']=[str(S/r) for r in refs]
    J.append(d)
keep="Keep this exact creature, its pose, its carved engraved surface detail, the camera, the lighting, the leather table and the dark background. Only change its colours and materials: "
C='art/13-knucklebone-3-redo.png'
add('k1-cairn-blood',901,keep+"the body and limbs become oily soot-black hide with the engraved lines filled in dull dried crimson, the belly plates deep oxblood red, the feather mane black with dark red tips, a torn crimson cloth tied around the waist, leather straps dark brown. Only the skull mask, horns, claws and blade stay pale aged bone.",[C])
add('k2-cairn-bog',902,keep+"the body and limbs become dark moss green and peat brown scaled hide with the engraved lines filled in pale verdigris, the belly plates murky ochre, the feather mane raven black, the arm cage tarnished green bronze, the blade rusted dark iron with a bone grip, one glowing amber eye. Only the skull mask and horns stay pale aged bone.",[C])
add('k3-cairn-bruise',903,keep+"the body and limbs become bruised violet-grey hide with the engraved lines filled in tarnished gold, the belly plates dark plum, the feather mane blue-black, the arm cage blackened iron, a tattered ochre cloth at the waist. Only the skull mask, horns, claws and blade stay pale aged bone.",[C])
add('k4-pipjaw',904,"Redesign this hound, keeping its pose, camera, leather table and dark background. It now has a lean body of matted soot-black fur and raw oxblood sinew, with old bone dice strapped onto its back as armour plates by dried crimson cord, dark tarnished bronze spikes between them, a carved bone muzzle mask, dice for teeth and one sickly amber eye. Fine engraved detail, dark fantasy palette, bone only as an accent.",['art/13-knucklebone-1-new.png'])
add('k5-croupier',905,"Redesign this six-armed figure, keeping its pose, camera, leather table and dark background. Its long coat is now soot-black engraved leather with a dried crimson lining and tarnished verdigris bronze buttons, its six arms are thin and charcoal grey with black gloves, and only its smooth blank egg-shaped head and the dice it holds stay pale aged bone. Fine engraved detail, dark fantasy palette.",['art/13-knucklebone-2-new.png'])
def kredo(i,seed,ref,d): add(i,seed,f"Redesign the creature in this image completely as a new sculpture. New art style: {KN}. The creature is now {d}. Keep a hint of the original silhouette so it is still recognisable. {E}",[f'refs/{ref}.png'])
kredo('k6-blade-warden',906,'blade_warden',"a tall gaunt warden with soot-black engraved skin, a dried crimson tattered cloak, a branching bone antler helm, and one arm that is a huge jagged carved bone blade with crimson-filled engraving")
kredo('k7-flint-tusk',907,'flint_tusk',"a hulking boar with peat-brown and black engraved hide, rows of dark flint shards along its back bound in crimson cord, long curling carved bone tusks, verdigris bronze rings through its snout")
kredo('k8-bellback',908,'bellback_pilgrim',"a hunched pilgrim beast with dark umber engraved skin and an oxblood shawl, carrying a cluster of tarnished verdigris bronze bells grown into its back, a small carved bone mask for a face")
kredo('k9-reef-breaker',909,'reef_breaker',"a massive armoured crab-beast with blue-black engraved shell plates crusted in verdigris, dried crimson weed hanging from it, and enormous carved bone claws and teeth")
def knew(i,seed,d): add(i,seed,f"{KN}. The subject is {d} {E}")
knew('k10-toll-toad',910,"a squat enormous toad with wet black engraved skin and oxblood throat, its wide mouth a carved bone gate with a coin slot, tarnished bronze tokens and old dice spilling between its teeth, a tiny crooked crown of finger bones on its head.")
knew('k11-widow-of-odds',911,"a tall spider-like creature with charcoal engraved legs ending in carved bone needles, a swollen dark crimson lacquered body inlaid with verdigris bronze, and a veil of black thread strung with tiny bone dice where its head should be.")
def hnew(i,seed,d): add(i,seed,f"{HD}. The subject is {d} The scene is {VOID}. {E}")
hnew('h1-ladder-mother',921,"a gigantic gaunt creature draped in rags crawling on hands and knees, its spine torn upward into an impossibly tall crooked ladder of white vertebrae that rises off the top of the page, three tiny people climbing it, long white hair hiding its head, one crimson thread wound through the rungs.")
hnew('h2-listener',922,"a colossal pale stag-like beast on long many-jointed legs, where its head should be there is only one enormous folded white ear, tilted down toward a single tiny human standing below it, its ribs showing, its long tail a frayed crimson thread.")
hnew('h3-long-veil',923,"a towering bride with no face beneath a long white veil, the veil flowing far behind her along the ledge and held up off the ground by hundreds of tiny pale hands belonging to nobody, one crimson thread stitched along its hem.")
hnew('h4-moon-moth',924,"an enormous ancient white moth clinging to the edge of the ledge, its wings are torn hanging shrouds, its long thin arms cradle a cracked white moon with bite marks taken out of it, a tiny human stands watching beneath.")
hnew('h5-cage-hound',925,"an impossibly tall and thin white hound standing over a tiny human, its ribcage an open empty cage with a small door hanging loose, its long muzzle stitched shut with crimson thread, fine white hair hanging from its belly to the ground.")
hnew('h6-the-weight',926,"a huge rolling mass of white knotted hair and antlers as big as a house, with two long bony arms reaching out of it to drag itself across the ledge, a crimson thread trailing behind, a tiny human running ahead of it.")
def hredo(i,seed,ref,d): add(i,seed,f"Redesign the creature in this image completely. New art style: {HD}. The creature is now {d} Keep a hint of the original silhouette so it is still recognisable, but far stranger and bigger, with one tiny human standing near it for scale. The setting is {VOID}. {E}",[f'refs/{ref}.png'])
hredo('h7-carrion-harp',927,'carrion_harp',"a colossal bone-white carrion bird whose open ribcage is strung like a harp with crimson threads, hunched over on the ledge with its huge ragged wings folded like hands in prayer.")
hredo('h8-ashwing',928,'ashwing_matriarch',"a vast chalk-white moth matriarch with wings like torn burial shrouds and a long veil of fine white hair, standing upright on too many thin legs, a single dried crimson pattern bleeding through her wings.")
hredo('h9-reliquary-crab',929,'reliquary_crab',"an immense white crab carrying a ruined bone chapel on its back, all its windows dark and empty, long white candle-wax-like drips hanging from its shell, one crimson thread tied around its largest claw. No lights.")
hredo('h10-cairnknuckle',930,'cairnknuckle',"a hulking horned brute with an enormous carved white skull mask and a black feathered mane, its pale body covered in finely engraved lines, dragging a giant jagged bone cleaver, a dried crimson cloth at its waist.")
json.dump(J,open(S/'jobs/favs.json','w'),indent=1); print(len(J))
