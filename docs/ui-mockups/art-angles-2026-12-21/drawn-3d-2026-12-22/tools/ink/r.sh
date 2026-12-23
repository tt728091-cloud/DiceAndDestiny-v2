#!/bin/zsh
# rebuild the light Regent: r.sh [geo]. Three drawings of the same model: near, middle, far
cd ${0:A:h}; [ "$1" = geo ] && { ./py tools/light_r.py | tail -2 ; [ ${pipestatus[1]} = 0 ] || exit 1; }
./py tools/export_r.py | tail -1 & for q in "4096 1" "1024 1.9" "512 3.3" "256 5.6"; do { ./py tools/ink_r.py ${=q} | tail -1; ./py tools/compose_r.py ${q%% *} | tail -1; } & done; wait
