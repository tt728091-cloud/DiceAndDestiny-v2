#!/bin/zsh
# refilm.sh <creature> : only the film again (after a change of cameras), then the hand-over folder and the contact sheet
R=/Users/daddymere/games/drawing-to-3d-tools; c=$1; O=/Users/daddymere/games/Dice-and-Destiny-v2/docs/ui-mockups/art-angles-2026-12-21/$c-model-2026-12-23; cd $R/creatures/$c; T=$SECONDS
{ $R/line/go.sh $c film; O=$O PYTHONPATH=$R/line:$PWD $R/ink/py $R/line/deliver.py; ffmpeg -y -loglevel error -i out/film.mp4 -vf "fps=1/2.9,scale=480:-1,tile=5x5" -frames:v 1 shot/film.png; ls -la $O | grep mp4; echo "refilmed $c $((SECONDS-T)) s" } > out/refilm.log 2>&1; tail -3 out/refilm.log
