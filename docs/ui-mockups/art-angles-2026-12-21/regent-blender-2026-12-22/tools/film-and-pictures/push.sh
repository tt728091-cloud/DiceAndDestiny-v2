#!/bin/zsh
# push.sh [noimport]: copy the newest model and textures into the stage project and import only what changed
S=${0:A:h:h}; cd $S; G=gd4/r; cp regent/work/regent.glb $G/
for f in flesh gore metal orn roots cloth; do for p in color orm normal; do cmp -s regent/tex/bk_${f}_$p.png $G/${f}_$p.png || cp regent/tex/bk_${f}_$p.png $G/${f}_$p.png; done; done
for p in col:color orm:orm nrm:normal; do cmp -s regent/tex/trim_${p%%:*}.png $G/trim_${p##*:}.png || cp regent/tex/trim_${p%%:*}.png $G/trim_${p##*:}.png; done
HOME=$S/gdhome godot --headless --path $S/gd4 --import > logs/imp.log 2>&1; ch=0
for f in flesh gore metal orn roots cloth trim; do i=$G/${f}_orm.png.import; if grep -q "roughness/mode=0" $i; then sed -i '' -e "s#roughness/mode=0#roughness/mode=3#" -e "s#roughness/src_normal=\"\"#roughness/src_normal=\"res://r/${f}_normal.png\"#" $i; mkdir -p gd4/oldimp; mv gd4/.godot/imported/${f}_orm.png-*.md5 gd4/oldimp/ 2>/dev/null; ch=1; fi; done
[ $ch = 1 ] && HOME=$S/gdhome godot --headless --path $S/gd4 --import >> logs/imp.log 2>&1; grep -E "ERROR|rror:" logs/imp.log | head -4; grep -c "" $G/flesh_orm.png.import; date
