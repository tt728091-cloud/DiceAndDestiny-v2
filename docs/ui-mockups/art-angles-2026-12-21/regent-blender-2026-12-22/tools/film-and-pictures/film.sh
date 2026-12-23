#!/bin/zsh
# film.sh : the whole film at 1920x1080, 60 pictures a second, in parallel parts; then sound and encode
S=${0:A:h:h}; cd $S; mkdir -p gd4/oldfilm; find gd4/film -name '*.jpg' -exec mv {} gd4/oldfilm/ \;
for r in "0 7.5" "7.5 14.5" "14.5 21.5" "21.5 29"; do set -- ${=r}; GX="--fixed-fps 60" zsh tools/g4.sh f$1 battle film=bt from=$1 to=$2 & done
GX="--fixed-fps 60" zsh tools/g4.sh fvs vs=vs from=0 to=9 cam=0,7,10.5,1.5,0,0,22 & wait
ls gd4/film | grep -c bt_; ls gd4/film | grep -c vs_; venv/bin/python tools/regentfilm.py out/regent.mp4
