#!/bin/zsh
# quick.sh sheetname samples view,view ... : renders groups at the same time, then joins them
cd ${0:A:h:h}; o=$1; s=$2; shift 2; for g in $@; do (zsh tools/bl.sh look.py -- $g $s 2>&1 | grep -E "rror" ) & done; wait
v=(${(s:,:)${(j:,:)@}}); i=(); for x in $v; do i+=(-i shots/L_$x.png); done; ffmpeg -v error -y $i -filter_complex hstack=${#v} shots/$o.png
