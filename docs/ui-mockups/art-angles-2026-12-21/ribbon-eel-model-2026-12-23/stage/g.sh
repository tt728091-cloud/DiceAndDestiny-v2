#!/bin/zsh
# g.sh import | g.sh shot=.. cam=.. ; T=film g.sh .. for the film. Stops by itself if a script does not load.
cd ${0:A:h}; export HOME=${GDHOME:-/Users/daddymere/games/drawing-to-3d-tools/gdhome}
mkdir -p shot film; touch shot/.gdignore film/.gdignore   # test pictures are not part of the project
# the import now and then hangs in a loop: 40 s, then once more
[ "$1" = import ] && { for k in 1 2 3; do g=$(mktemp); /opt/homebrew/bin/godot --headless --path . --import > $g 2>&1 & p=$!; n=0; while kill -0 $p 2>/dev/null && [ $n -lt 200 ]; do sleep .2; n=$((n+1)); done; if kill -0 $p 2>/dev/null; then kill -9 $p; echo "import hung, again"; else break; fi; done; grep -iE "error|warn" $g | grep -v -i "certificate" | head -20; exit; }
g=$(mktemp); /opt/homebrew/bin/godot --path . --position 3000,3000 res://${T:-stage}.tscn -- "$@" > $g 2>&1 & p=$!
while kill -0 $p 2>/dev/null; do sleep .3; grep -qE "Parse Error|SCRIPT ERROR" $g && { sleep .5; kill $p 2>/dev/null; break; }; done
grep -vE "^Godot|^Metal|^Vulkan|^OpenGL|^\s*$|certificate" $g | head -30; rm -f $g
