#!/bin/zsh
# close.sh : the close-up set, in parallel (names or all)
S=${0:A:h:h}; cd $S; typeset -A C; C=(hair 40,2,2.4,2.2,.5,-1.5,24 gown 10,2,2.6,.9,.5,-1.5,24 cape -70,6,3.2,1.8,.5,-1.5,24 hand -20,14,1.7,1.55,.5,-.4,24 foot 20,14,2.2,.25,.5,-1.0,24 back 160,8,6.2,1.6,.5,-1.0,24 face 12,0,2.0,2.62,.5,-1.2,24 full -10,6,8.4,1.5,.5,-1.0,24 bell -25,12,4.6,.4,-4.4,-2.6,26 barrel 20,12,5.4,.5,4.0,-2.6,26 wreck 0,6,20,4.5,.5,-14,40)
for n in ${@:-${(k)C}}; do zsh tools/g4.sh c$n battle shot=c_$n at=${AT:-1} cam=${C[$n]} size=2560x1440 ${=X} | grep -v shot & done; wait
