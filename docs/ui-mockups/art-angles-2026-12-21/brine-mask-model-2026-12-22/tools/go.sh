#!/bin/zsh
# rebuild: m mask, b body, p parts, t drawing on it; then pictures and the measure
export S=${0:A:h}; cd $S/tw; P=$S/ink/py
[[ $1 == *m* ]] && $P bm/mask.py | head -1; [[ $1 == *b* ]] && $P bm/body.py 19000 | tail -1; [[ $1 == *p* ]] && $P bm/parts.py | tail -2; [[ $1 == *t* ]] && { $P bm/bake.py | grep -E "charts|body|done|rror"; $P bm/pics.py; }
$P bm/export.py $2 || exit; cd $S/gd6; ./g.sh import; ./g.sh shot=front & ./g.sh shot=c1 col=1 & ./g.sh shot=around size=960x960 cols=4 "cam=45,4,9,.02,1.02,0;90,4,9,.02,1.02,0;135,4,9,.02,1.02,0;180,4,9,.02,1.02,0;225,4,9,.02,1.02,0;270,4,9,.02,1.02,0;315,4,9,.02,1.02,0;25,40,9,.02,1.0,0" & wait; cd $S/tw; $P bm/cmp.py
