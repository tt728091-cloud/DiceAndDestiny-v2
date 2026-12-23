#!/bin/zsh
# behind.sh t1 t2 ... : film moments seen from the monster's back
S=${0:A:h:h}; cd $S
for t in "$@"; do ( to=$(python3 -c "print(round(($t)+1/60,4))"); GX="--fixed-fps 60" zsh tools/g4.sh bh$t battle film=bh_${t} from=$t to=$to size=${SZ:-1280x720} yo=${YO:-200}; mv gd4/film/bh_${t}_*.jpg gd4/shot/bh_${t}.jpg ) & done; wait
