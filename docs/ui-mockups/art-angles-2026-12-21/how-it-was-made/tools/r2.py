import sys,glob; sys.path.insert(0,'tools')
from q import add
from r1 import swap
g=lambda n: glob.glob(f'cand/scenes/{n}-*.png')[0]
c=lambda n: glob.glob(f'cand/carved/{n}-*.png')[0]
add(8,'klein','p-swaps','cand/r1',[
 swap('w-stairs',21,g('g12'),c('c22'),'a rearing centipede made of a broken wooden staircase with a toothed drawer for a head'),
 swap('w-thimble',22,g('g13'),c('c23'),'a giant spider with a crimson velvet pincushion body full of bronze needles and a thimble for a head'),
 swap('w-bailiff',23,g('g15'),c('c28'),'a massive walking chest of drawers with two enormous chained arms and a padlock instead of a head'),
 swap('w-belltree',24,g('g16'),c('c29'),'a walking bare black tree hung with bronze bells and dark red ribbons, with a toothed split in its trunk'),
 swap('w-hourglass',25,g('g17'),c('c32'),'a tall insect with a cracked bronze hourglass of dark red sand for a body'),
 swap('w-well',26,g('g19'),c('c31'),'a stone well walking on black crab legs with ivory teeth around its rim'),
 swap('w-bailiff-ui',27,g('g22'),c('c28'),'a massive walking chest of drawers with two enormous chained arms and a padlock instead of a head'),
 swap('w-coffin-low',28,g('g21'),c('c21'),'a walking open coffin on thin crooked legs with many small arms'),
])
