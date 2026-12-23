#!/bin/zsh
S=${0:A:h:h}; cd $S/regent; zsh tools/bl.sh assemble.py > work/log_as.txt 2>&1; grep -E "HAIR|TOTAL|Error" work/log_as.txt; zsh tools/bl.sh anim.py -- --noimg | grep GLB; cp work/regent.glb $S/gd4/r/; cd $S; HOME=$S/gdhome godot --headless --path $S/gd4 --import > logs/imp.log 2>&1; grep -E "ERROR" logs/imp.log | head -3
