#!/bin/zsh
# mkvid.sh out.mp4 dir... : joins numbered frames (any dirs) into one mp4
out=$1; shift; t=$(mktemp -d); i=0; for f in $(ls ${^@}/f_*.png | awk -F/ '{print $NF" "$0}' | sort | cut -d' ' -f2); do ln -s $PWD/$f $t/$(printf %05d $i).png; i=$((i+1)); done
ffmpeg -y -loglevel error -framerate 24 -i $t/%05d.png -c:v libx264 -crf 17 -preset slow -pix_fmt yuv420p -movflags +faststart $out; rm -r $t; ls -la $out
