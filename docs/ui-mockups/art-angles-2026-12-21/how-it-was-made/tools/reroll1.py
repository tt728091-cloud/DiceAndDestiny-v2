import json,sys
sys.path.insert(0,'tools')
from angles import A
st={x['n']:x for x in A}
def j(n,suffix,seed,p,refs=None):
    x=st[n]; d=dict(id=f"{n:02d}-{x['slug']}-3-redo{suffix}",w=1024,h=1280,seed=seed,prompt=p)
    if refs: d['refs']=refs
    return d
z=[j(1,'b',101,f"{st[1]['style']}. The subject is a skeletal swordsman three metres tall and impossibly thin, standing alone in black void. His huge antlers grow downward from his skull, over his shoulders, all the way to the ground where they spread and take hold like tree roots. His ribcage is open and empty. His right forearm has no hand, it becomes one enormous jagged pale sword blade that drags on the stone. A tattered dried-crimson cloth hangs from his hips. Full body, bright pale figure, strange and silent and frightening, dark fantasy creature design."),
 j(5,'b',105,"A photograph of a real Paleolithic cave painting on rough bulging limestone. Painted in flat charcoal black and red ochre with soft blown pigment edges: a monstrous boar seen in profile, very simplified and ancient in drawing style, with eight running legs smeared as if moving, long white curved tusks scratched into the stone, a row of sharp black flint shards physically stuck in the rock as its bristles, many thin red spears in its side. Red hand stencils around it. Raking firelight from the side, real cracks and mineral stains in the rock. Ominous, sacred, prehistoric horror."),
 j(12,'b',112,f"{st[12]['style']}. The subject is an enormous fat clay leech lying on its belly in a miniature peat bog, a long heavy ringed worm body tapering to a tail, no face and no eyes, its raised front end is only one round wet mouth ringed with circles of thorns, a crown of hollow reeds and twigs pushed into its back, tiny hooked wire limbs, glistening wet peat skin covered in thumbprints. Full body side view, unsettling, dark fantasy.")]
k=[j(8,'b',208,f"Redesign the creature in this image completely. New art style: {st[8]['style']}. The creature is now a bottle-green dragon-headed centipede of enormous length, with rows of small pale hands for legs, coiled tightly around a small painted castle tower and biting its own tail. Empty green hills, no people. A gold and red chequered pattern sky and an ivy border.",[f"refs/glass_centipede.png"])]
json.dump(z,open('jobs/re1_z.json','w')); json.dump(k,open('jobs/re1_k.json','w'))
