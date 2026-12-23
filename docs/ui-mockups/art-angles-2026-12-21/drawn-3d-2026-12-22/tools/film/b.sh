#!/bin/zsh
# b.sh <forward_plus|mobile|gl_compatibility> [args]
cd ${0:A:h}; export HOME=${0:A:h}/../gdhome; m=$1; shift
/opt/homebrew/bin/godot --path . --rendering-method $m --position 20,40 res://bench.tscn -- "$@" 2>&1 | grep -E "BENCH|rror" | head -5
