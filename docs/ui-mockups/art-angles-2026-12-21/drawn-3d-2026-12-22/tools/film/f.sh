#!/bin/zsh
cd ${0:A:h}; export HOME=${0:A:h}/../gdhome; /opt/homebrew/bin/godot --path . --position 3000,3000 res://film.tscn -- "$@" 2>&1 | grep -E "filmed|rror|at:" | head -12
