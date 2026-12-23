#!/bin/zsh
# gd.sh <seconds> args... : run the standalone Godot proof with its own home folder and a time limit
S=${0:A:h:h}; lim=$1; shift
HOME=$S/gdhome godot --path $S/gd "$@" > $S/gd/out-$$.log 2>&1 & p=$!
( sleep $lim; kill $p 2>/dev/null ) & w=$!
wait $p; pkill -P $w 2>/dev/null; kill $w 2>/dev/null; grep -v -E "^$|RID|_free_rids|finalize|leaked|cleanup|resources still|clear \(core|clear: |at: clear|Leaked|Dependency" $S/gd/out-$$.log | tail -14; rm -f $S/gd/out-$$.log
