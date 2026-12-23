#!/bin/zsh
# rebuild the giant: a.sh [geo] ; near drawing alone with  a.sh ink
cd ${0:A:h}; [ "$1" = geo ] && { ./py tools/apo_light.py | tail -1; ./py tools/apo_mid.py | tail -1; }
./py tools/apo_export.py & for q in "4096 1" "1024 1.9" "512 3.3" "256 5.6"; do ./py tools/apo_ink.py ${=q} | tail -1 & done; wait
