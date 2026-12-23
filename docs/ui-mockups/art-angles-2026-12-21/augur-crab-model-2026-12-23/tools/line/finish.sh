#!/bin/zsh
# finish.sh <creature> : pack pictures, sounds, film, picture sheets, hand-over folder, viewer test, contact sheet of the film. Run it in the background; log in creatures/<creature>/out/finish.log
R=/Users/daddymere/games/drawing-to-3d-tools; c=$1; O=/Users/daddymere/games/Dice-and-Destiny-v2/docs/ui-mockups/art-angles-2026-12-21/$c-model-2026-12-23; cd $R/creatures/$c; mkdir -p out; T=$SECONDS
{ gd/g.sh import; $R/line/go.sh $c mk sfx film; export PYTHONPATH=$R/line:$PWD; $R/ink/py $R/line/sheets.py shoot && O=$O $R/ink/py $R/line/sheets.py make $O; O=$O $R/ink/py $R/line/deliver.py; $R/line/viewercheck.sh $O $R/creatures/$c/out/viewer.log
[ -s out/film.mp4 ] && [ $(ls gd/m/*.wav 2>/dev/null | wc -l) -ge 5 ] || echo "!!! FILM OR SOUNDS MISSING"
ffmpeg -y -loglevel error -i out/film.mp4 -vf "fps=1/2.9,scale=480:-1,tile=5x5" -frames:v 1 shot/film.png; ffmpeg -i out/film.mp4 -af volumedetect -f null - 2>&1 | grep -E "mean_volume|max_volume"; ls -la $O; echo "finished $c $((SECONDS-T)) s" } > out/finish.log 2>&1
