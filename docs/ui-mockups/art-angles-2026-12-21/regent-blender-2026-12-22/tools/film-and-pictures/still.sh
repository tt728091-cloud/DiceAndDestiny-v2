#!/bin/zsh
# still.sh size name t1 t2 ... : single moments of the film, in parallel
S=${0:A:h:h}; cd $S; sz=$1; n=$2; shift 2
for t in "$@"; do ( to=$(python3 -c "print(round(($t)+1/60,4))"); GX="--fixed-fps 60" zsh tools/g4.sh st$n$t battle film=st_${n}_${t} from=$t to=$to size=$sz; mv gd4/film/st_${n}_${t}_*.jpg gd4/shot/${n}_${t}.jpg ) & done; wait
