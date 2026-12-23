#!/bin/zsh
# viewercheck.sh <hand-over folder> <log> : pause the picture makers for a moment, press every key of the viewer, go on
P=($(pgrep -f "tools/gen.py" ; pgrep -f "trellis2mlx/.venv\|generate.py --image")); [ ${#P} -gt 0 ] && kill -STOP $P; trap '[ ${#P} -gt 0 ] && kill -CONT $P' EXIT; sleep 2
cd $1; ./look-at-it.command -- check > $2 2>&1 & p=$!; for i in {1..60}; do sleep .5; kill -0 $p 2>/dev/null || break; done; kill $p 2>/dev/null; grep -E "^check|memory|ERROR" $2
