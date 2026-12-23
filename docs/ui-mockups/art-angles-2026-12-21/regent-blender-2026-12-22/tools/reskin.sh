#!/bin/zsh
# reskin.sh : new skin sculpt -> light meshes -> ornaments -> textures for skin and gore
cd ${0:A:h:h}; date; work/env/bin/python work/fixmeat.py; TAILN=40 zsh tools/bl.sh body2.py | grep -E "BODY|rror|File|line" | tail -3; date
P=work/env/bin/python
($P tools/lowcull.py skin 64000 & $P tools/lowcull.py meat 14000 & $P tools/lowcull.py head 5000 & $P tools/lowcull.py bones 5000 & zsh tools/bl.sh place.py 2>&1 | grep -E "PLACE|none|rror" & wait) | grep -vE "^\s*$"; date
zsh tools/bakeall.sh 4096 flesh gore; date
