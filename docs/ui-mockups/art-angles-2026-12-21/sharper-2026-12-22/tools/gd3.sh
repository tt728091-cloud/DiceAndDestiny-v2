#!/bin/zsh
S=${0:A:h:h}; lim=$1; shift
HOME=$S/gdhome godot --path $S/gd3 "$@" > $S/logs/gd3.log 2>&1 & p=$!
( sleep $lim; kill $p 2>/dev/null ) & w=$!
wait $p; pkill -P $w 2>/dev/null; kill $w 2>/dev/null; grep -v -E "^$|RID|leaked|cleanup|Leaked" $S/logs/gd3.log | tail -14
