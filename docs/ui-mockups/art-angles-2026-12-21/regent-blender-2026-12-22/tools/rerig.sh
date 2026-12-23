#!/bin/zsh
# rerig.sh : bones+weights, all movement clips in parallel, then the game file
R=${0:A:h:h}; cd $R
zsh tools/bl.sh assemble.py > work/log_as.txt 2>&1 &
for n in ${=MO:-idle walk attack hit rise death}; do work/env/bin/python tools/motion.py $n > work/log_$n.txt 2>&1 & done; wait
tail -1 work/log_as.txt; tail -qn2 work/log_{idle,walk,attack,hit,rise,death}.txt; zsh tools/bl.sh anim.py -- --noimg | tail -3; ls -la work/regent.glb
