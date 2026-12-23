"""the game's own minions, 64 of them, in 4 batches"""
import sys; sys.path.insert(0,'tools')
from b36 import go
V='tarnished verdigris green'; CR='dried crimson'; BR='old dark brass'; PL='bruised plum'; IV='aged ivory'
T=[
# drowned oracle (salt marches)
('pearl-leech','drowned_oracle','pearl_leech',f'{V} and pearl grey',''),('silt-hound','drowned_oracle','silt_hound',f'{V} and mud brown',''),('tideglass-ray','drowned_oracle','tideglass_ray',f'deep teal and {IV}','A flying ray, it hangs from a thin black metal rod. '),('undertow-urchin','drowned_oracle','undertow_urchin',f'{V} and {IV}',''),('augur-crab','drowned_oracle','augur_crab',f'{V} and {CR}','A crab carrying a cracked bowl on its back. '),
# wax, the strange ones
('pallbearer-hand','wax_revenant','pallbearer_hand',f'dirty wax yellow brown and {CR}','A giant severed wooden hand that walks on its fingers. '),('sealmouth-acolyte','wax_revenant','sealmouth_acolyte',f'{CR} and dull brown wax','A robed figure whose head is a round wax seal. '),('pew-maggot','wax_revenant','pew_maggot',f'{IV} and {BR}',''),('wick-stitcher','wax_revenant','wick_stitcher',f'{IV} and {CR}',''),('dripjaw-toad','wax_revenant','dripjaw_toad',f'soot black with dripping {IV} wax',''),
# thorn seamstress
('briar-dolly','thorn_seamstress','briar_dolly',f'rag grey and {CR}','A stitched rag doll. '),('bobbin-snail','thorn_seamstress','bobbin_snail',f'{CR} thread and grey','A snail whose shell is a giant spool of thread. '),('pincushion-hog','thorn_seamstress','pincushion_hog',f'{CR} cloth and steel pins','A hedgehog made of a sewing pincushion full of needles. '),('shearjaw-mantis','thorn_seamstress','shearjaw_mantis',f'dark steel and {PL}',''),('thimble-beetle','thorn_seamstress','thimble_beetle',f'{BR} and {CR}','A beetle whose shell is a giant sewing thimble. '),
# root widow
('pome-husk','root_widow','pome_husk',f'{CR} fruit skin and bark brown','A rotten apple with a wide mouth walking on root legs. '),('gallows-gourd','root_widow','gallows_gourd',f'rust orange and bark brown',''),('orchard-mourner','root_widow','orchard_mourner',f'rust and soot black',''),('burr-roller','root_widow','burr_roller',f'rust orange and {CR}',''),('graft-stump','root_widow','graft_stump',f'bark brown and {CR}',''),
]
T2=[
# spore cantor
('lichen-shepherd','spore_cantor','lichen_shepherd',f'{PL}, dusty pink and moss',''),('inkcap-drudge','spore_cantor','inkcap_drudge',f'ink black, {PL} and dusty pink','A walking mushroom dripping ink. '),('morel-listener','spore_cantor','morel_listener',f'{PL} and dusty pink',''),('mycelial-mason','spore_cantor','mycelial_mason',f'{IV} and {PL}',''),
# rime
('frostbell-polyp','rime_burrower','frostbell_polyp','cold slate blue and pewter','A jellyfish shaped like a church bell. '),('icicle-stilt','rime_burrower','icicle_stilt','cold slate blue and pewter',''),('shard-quill','rime_burrower','shard_quill','cold slate blue and pewter',''),('snowblind-loper','rime_burrower','snowblind_loper','cold slate grey and pewter',''),
# reef
('kelp-snatcher','reef_breaker','kelp_snatcher',f'{CR} and slate blue',''),('mussel-maw','reef_breaker','mussel_maw',f'blue black shell and {PL}','A giant upright mussel shell full of teeth. '),('barnacle-hopper','reef_breaker','barnacle_hopper',f'{V} and rust',''),
# reliquary
('urnback-snail','reliquary_crab','urnback_snail',f'{BR} and {V}','A snail whose shell is a cracked burial urn. '),('votive-scorpion','reliquary_crab','votive_scorpion',f'{BR} and {CR}',''),('tileback-pangolin','reliquary_crab','tileback_pangolin',f'{CR} roof tiles and umber','A pangolin whose scales are roof tiles. '),
# silk
('veil-mite','silk_regent','veil_mite',f'{CR} and grey silk',''),('webshoe-toad','silk_regent','webshoe_toad',f'grey silk and {CR}',''),('lacewing-mourner','silk_regent','lacewing_mourner',f'{PL} and torn grey lace','A flying insect, it hangs from a thin black metal rod. '),('ravine-hookbird','silk_regent','ravine_hookbird',f'soot black and {PL}',''),
# sluice
('drainbell-jelly','sluice_horror','drainbell_jelly',f'{V} and {BR}','A jellyfish shaped like a bell, it hangs from a thin black metal rod. '),('limejaw-frog','sluice_horror','limejaw_frog',f'{V} and umber',''),('chain-tuft','sluice_horror','chain_tuft',f'black iron and {CR}','A worm made of heavy chain links. '),
]
T3=[
# bellback
('rattlejaw-vagrant','bellback_pilgrim','rattlejaw_vagrant',f'{CR} rags and {BR}',''),('tollwing-crow','bellback_pilgrim','tollwing_crow',f'soot black and {CR}',''),('rusthorn-snail','bellback_pilgrim','rusthorn_snail',f'rust and {BR}',''),('mourning-kite','bellback_pilgrim','mourning_kite',f'{CR} and soot black','A flying creature like a torn paper kite, it hangs from a thin black metal rod. '),
# carrion
('sinew-walker','carrion_harp','sinew_walker',f'{IV} and {CR}','Three long legs with no body. '),('mute-cantor','carrion_harp','mute_cantor',f'soot black and {BR}',''),('bell-vulture','carrion_harp','bell_vulture',f'soot black, {CR} and {BR}',''),
# cinder
('kiln-crab','cinder_colossus','kiln_crab',f'burnt orange clay and soot','A crab whose shell is a cracked clay cooking pot. '),('shard-stilt','cinder_colossus','shard_stilt',f'burnt orange clay and {IV}','A broken clay pot on three tall thin legs. '),('cinder-sack','cinder_colossus','cinder_sack',f'burnt umber sackcloth and {BR}',''),('tongs-widow','cinder_colossus','tongs_widow',f'black iron and burnt orange','A spider with blacksmith tongs for arms. '),
# ashwing
('funeral-puff','ashwing_matriarch','funeral_puff',f'{CR} and {IV}','A walking funeral flower with a wide open mouth. '),('shroud-mantis','ashwing_matriarch','shroud_mantis',f'grey cloth and {CR}',''),('cocoon-porter','ashwing_matriarch','cocoon_porter',f'{IV} and {CR}',''),('vellum-hound','ashwing_matriarch','vellum_hound',f'soot black and {CR}',''),
# mire, glass, prism, dune, ember, flint
('willow-knuckle','mire_crown','willow_knuckle','moss green and bark brown',''),('sedge-raker','mire_crown','sedge_raker','moss green and bark brown',''),('shardhand-homunculus','glass_centipede','shardhand_homunculus',f'bottle green glass and {BR}',''),('retort-tick','glass_centipede','retort_tick',f'bottle green glass and {BR}','A tick whose body is a round glass flask. '),('gravelback-hare','prism_devourer','gravelback_hare',f'slate and {PL}',''),('hollow-puff','dune_sieve','hollow_puff',f'sand brown and {CR}',''),('moonspine-jerboa','dune_sieve','moonspine_jerboa',f'slate grey and {CR}',''),('glass-lancet','ember_gullet','glass_lancet',f'black glass and ember red',''),('vent-siphon','ember_gullet','vent_siphon',f'burnt umber and ember red',''),('splinter-owl','flint_tusk','splinter_owl',f'black flint and {CR}',''),('knuckle-ram','flint_tusk','knuckle_ram',f'black flint and {CR}',''),
]
if __name__=='__main__':
    import os; R='/Users/daddymere/games/Dice-and-Destiny-v2/dice-and-destiny-client/assets/battle/minions'
    bad=[(b,f) for t in (T,T2,T3) for _,b,f,_,_ in t if not os.path.exists(f'{R}/{b}/{f}.png')]
    print(len(T),len(T2),len(T3),'missing',bad)
    if 'go' in sys.argv and not bad: go(8,'qa-m8-mine-1',T,1600); go(8,'qa-n0-mine-2',T2,1640); go(8,'qa-n1-mine-3',T3,1680)
