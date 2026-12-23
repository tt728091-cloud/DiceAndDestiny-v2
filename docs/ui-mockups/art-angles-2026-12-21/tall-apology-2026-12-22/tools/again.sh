#!/bin/zsh
# rebuild the hair + stone, export, front + round pictures
export S=${0:A:h}; cd $S/tw; P=$S/ink/py
[[ "$1" == *p* ]] && { $P tools/props.py & }
[[ "$1" == *h* ]] && { $P tools/hair.py && $P tools/laphair.py }
wait; [[ "$1" == *p* ]] && $P tools/hands.py; $P tools/export.py; cd $S/gd6; rm -f m/{top,bits,shell,body}.res; ./g.sh import; ./g.sh shot=front & ./g.sh shot=around size=800x1000 cols=4 "cam=45,4,9,0,.95,0;90,4,9,0,.95,0;135,4,9,0,.95,0;180,4,9,0,.95,0;225,4,9,0,.95,0;270,4,9,0,.95,0;315,4,9,0,.95,0;25,40,9,0,.8,0" & wait
sips -Z 2400 shot/around.png --out shot/around_s.png >/dev/null; $P -c "
import os; from PIL import Image; S=os.environ['S']; a=Image.open(S+'/art/01-hollow-dark-1-new.png').convert('RGB'); b=Image.open(S+'/gd6/shot/front.png'); o=Image.new('RGB',(2048,1280)); o.paste(a,(0,0)); o.paste(b,(1024,0)); o.save(S+'/tw/shot/cmp.png')"
cd $S/tw; $P tools/cmp.py; cd $S/gd6; ./g.sh shot=big size=3072x3840; $P -c "
import os; from PIL import Image; S=os.environ['S']; import numpy as np
a=Image.fromarray(np.load(S+'/tw/work/art3.npy')); b=Image.open(S+'/gd6/shot/big.png'); o=Image.new('RGB',(2400,2000))
for i,(x,y) in enumerate([(200,280),(180,840)]):
    for k,im in enumerate((a,b)): o.paste(im.crop((x*3,y*3,x*3+1200,y*3+1000)),(k*1200,i*1000))
h=Image.new('RGB',(1400,1300)); [h.paste(im.crop((1290,1680,1756,2546)).resize((700,1300),1),(k*700,0)) for k,im in enumerate((a,b))]; h.save(S+'/tw/shot/hand.png')
o.save(S+'/tw/shot/z1.png')"
