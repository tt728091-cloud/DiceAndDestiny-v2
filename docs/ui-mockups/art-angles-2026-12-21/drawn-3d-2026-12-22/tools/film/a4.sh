#!/bin/zsh
# four looks at the giant:  a4.sh outname [args]
cd ${0:A:h}; o=$1; shift; for a in "s1 90,8,6.6,0,1.1,.1 40" "s2 35,8,6.6,0,1.1,.1 -20" "s3 -70,10,6.6,0,1.1,.1 -120" "s4 80,8,3.0,0,1.5,.2 40"; do b=(${=a}); ./g.sh "cam=$b[2]" name=apology slab=paper size=900x1100 tex=2048 shot=$b[1] "sun=$b[3],42" "$@" & done; wait
../ink/py -c "
from PIL import Image
a=Image.new('RGB',(3600,1100)); [a.paste(Image.open(f'shot/s{i+1}.png'),(i*900,0)) for i in range(4)]; a.save('shot/$o.png')"
