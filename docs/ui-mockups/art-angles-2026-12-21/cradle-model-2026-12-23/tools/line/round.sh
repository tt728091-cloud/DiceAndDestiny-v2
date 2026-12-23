#!/bin/zsh
# round.sh <creature> [out] : eight sides in white and in colour -> shot/<out>.png
R=/Users/daddymere/games/drawing-to-3d-tools; cd $R/creatures/$1; o=${2:-x}; C="45,5,9,0,1,0;90,5,9,0,1,0;135,5,9,0,1,0;180,5,9,0,1,0;225,5,9,0,1,0;270,5,9,0,1,0;315,5,9,0,1,0;150,40,9,0,1,0"
gd/g.sh shot=rw "cam=$C" size=800x800 cols=4 & gd/g.sh shot=rc col=1 "cam=$C" size=800x800 cols=4 & wait; PYTHONPATH=$R/line:$PWD $R/ink/py $R/line/look.py $o rw rc
