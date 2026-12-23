#!/bin/zsh
# new body -> collision shape -> robes (side by side) -> net and kelp -> ornaments
cd ${0:A:h:h}; zsh tools/bl.sh collider.py 2>&1 | grep -E "COLL|rror"; (zsh tools/bl.sh cloth.py -- cape .0085 80 > work/c1.log 2>&1 && zsh tools/bl.sh clothmesh.py -- cape 34000 2>&1 | grep -E "^CM|rror") & (zsh tools/bl.sh cloth.py -- gown .0080 80 > work/c2.log 2>&1 && zsh tools/bl.sh clothmesh.py -- gown 18000 2>&1 | grep -E "^CM|rror") & wait
date; zsh tools/bl.sh trim.py -- 75 > work/t.log 2>&1; zsh tools/bl.sh place.py 2>&1 | grep -E "PLACE|none|rror"; date
