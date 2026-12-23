#!/bin/zsh
# copy the night's work to the durable folder
setopt null_glob; S=${0:A:h:h}; D=/Users/daddymere/games/Dice-and-Destiny-v2/docs/ui-mockups/art-angles-2026-12-21; cd $S
mkdir -p $D/overnight/final $D/overnight/fields $D/overnight/scenes $D/how-it-was-made/{tools,web,jobs}
rsync -a out/final/ $D/overnight/final/; rsync -a out/fields/ $D/overnight/fields/; rsync -a out/scenes/ $D/overnight/scenes/; rsync -a out/sound/ $D/overnight/clips-with-sound/; rsync -a tools/ $D/how-it-was-made/tools/ --exclude __pycache__; rsync -a web/app.js web/pack.py web/live.py $D/how-it-was-made/web/; rsync -a q/done/ $D/how-it-was-made/jobs/; rsync -a fig/ $D/overnight/cutouts/; cp web/board-page.html $D/overnight/carved-board.html
for c in $(cat cull.txt); do rm -f $D/overnight/$c*.jpg; done
du -sh $D | cut -f1
