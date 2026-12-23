#!/bin/zsh
# bakeall.sh size set...: three passes each, three runs at a time
cd ${0:A:h:h}; sz=$1; shift; for s in $@; do for p in color orm normal; do echo "$s $sz $p"; done; done | xargs -P 3 -L 1 sh -c 'zsh tools/bl.sh bake.py -- "$0" "$1" "$2" 2>&1 | grep -E "BAKE|Error" '
