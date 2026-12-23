#!/bin/zsh
# repaint, export, first pictures
export S=${0:A:h}; cd $S/tw; $S/ink/py tools/paint.py || exit; [ "$1" = e ] && { $S/ink/py tools/export.py | tail -1; }; cd $S/gd6; [ "$1" = e ] && ./g.sh import
./g.sh shot=c0 col=1 | grep -E "ERROR|^E" & ./g.sh shot=c00 col=0 & ./g.sh shot=c1 col=1 size=800x1000 cols=4 "cam=45,5,9,0,.95,0;90,5,9,0,.95,0;135,5,9,0,.95,0;180,5,9,0,.95,0;225,5,9,0,.95,0;270,5,9,0,.95,0;315,5,9,0,.95,0;25,40,9,0,.8,0" & wait
