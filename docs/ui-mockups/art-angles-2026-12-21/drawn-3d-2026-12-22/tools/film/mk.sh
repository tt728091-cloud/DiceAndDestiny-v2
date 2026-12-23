#!/bin/zsh
cd ${0:A:h}; export HOME=${0:A:h}/../gdhome; for t in ${=2:-4096 2048}; do /opt/homebrew/bin/godot --headless --path . --script res://mk.gd -- $1 $t 2>&1 | grep -E "res://|rror" & done; wait
