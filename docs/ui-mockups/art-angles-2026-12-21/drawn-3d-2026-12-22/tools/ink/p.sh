#!/bin/zsh
# rebuild the pilgrim: p.sh [geo]
cd ${0:A:h}; [ "$1" = geo ] && { ./py tools/pil_light.py | tail -1; ./py tools/pil_mid.py | tail -1; }
./py tools/pil_export.py & for q in "4096 1" "1024 1.9" "512 3.3" "256 5.6"; do ./py tools/pil_ink.py ${=q} | tail -1 & done; wait
