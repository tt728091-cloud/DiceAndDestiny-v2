#!/bin/zsh
# video queue: vq/NN-name.sh, run in order until 07:10; each script writes out/video/*.mp4
cd ${0:A:h:h}; D=/Users/daddymere/games/Dice-and-Destiny-v2/docs/ui-mockups/art-angles-2026-12-21/overnight/video; setopt null_glob; end=$((SECONDS+$1*60))
while [ $SECONDS -lt $end ] && [ $(date +%H%M) -lt 0712 ]; do f=(vq/*.sh); if [ ${#f} -eq 0 ]; then sleep 3; continue; fi; t=$SECONDS; zsh $f[1] </dev/null >> logs/video.log 2>&1; mv $f[1] vq/done/; cp -n out/video/*.mp4 $D/ 2>/dev/null; echo "$(date +%H:%M:%S) VDONE ${f[1]:t} in $((SECONDS-t))s; left $((${#f}-1))" >> logs/worker.log; done; echo "$(date +%H:%M:%S) VSHIFT over" >> logs/worker.log
