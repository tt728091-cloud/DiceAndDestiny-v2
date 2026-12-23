#!/bin/zsh
# flesh -> skin -> four views, all steps
cd ${0:A:h:h}; work/env/bin/python tools/flesh.py && TAILN=40 zsh tools/bl.sh body2.py | grep -E "BODY 2|rror|File|line" | tail -5
(TAILN=2 zsh tools/bl.sh vflesh.py -- skin face m & TAILN=2 zsh tools/bl.sh vflesh.py -- skin chest m & TAILN=2 zsh tools/bl.sh vflesh.py -- skin all,arm m & wait); ffmpeg -v error -y -i shots/F_face.png -i shots/F_chest.png -i shots/F_all.png -i shots/F_arm.png -filter_complex "[0][1]hstack[a];[2][3]hstack[b];[a][b]vstack" shots/F.png
