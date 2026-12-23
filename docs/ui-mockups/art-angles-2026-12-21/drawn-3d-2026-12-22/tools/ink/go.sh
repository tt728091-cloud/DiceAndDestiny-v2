#!/bin/zsh
cd ${0:A:h}; ./py tools/sculpt.py && ./py tools/bones.py && tools/bl.sh skin.py && tools/bl.sh skin2.py && ./py tools/v.py skin s2 90,8,2.6,0,-.15,1.15 40,8,2.6,0,-.15,1.15 -40,8,2.6,0,-.15,1.15 200,8,2.6,0,-.15,1.15 && ./py tools/v.py skin s3 90,8,1.1,0,-.1,1.75 90,8,.9,0,.1,.35 30,-50,.7,0,-.65,1.75 20,20,.9,0,.1,.35
