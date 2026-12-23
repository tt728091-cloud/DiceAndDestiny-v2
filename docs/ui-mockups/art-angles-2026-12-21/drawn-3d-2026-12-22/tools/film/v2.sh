#!/bin/zsh
# four standard views at once
cd ${0:A:h}; ./g.sh "cam=0,8,7.4,0,1.35,0;40,8,7.4,0,1.35,0" shot=a size=1300x1300 "$@" & ./g.sh "cam=10,4,2.2,0,2.1,.2;160,14,6.4,0,1.5,0" shot=b size=1300x1300 "$@" & wait
