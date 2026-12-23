#!/bin/zsh
# g4.sh name args... : run the Regent stage once, small window, log per name
S=${0:A:h:h}; n=$1; shift; HOME=$S/gdhome godot --path $S/gd4 --resolution 640x360 ${=GX} -- "$@" > $S/logs/g_$n.log 2>&1; grep -E "ERROR|shot |sheet |bench|filmed" $S/logs/g_$n.log | sort | uniq -c | head -8
