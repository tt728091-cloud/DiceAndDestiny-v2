#!/bin/zsh
# t3r.sh <checkpoint> <out> <args> : re-export a finished model without running the AI again
S=/private/tmp/claude-501/-Users-daddymere-games-Dice-and-Destiny-v2/51090cb8-5e12-4430-ab54-460a0ad351be/scratchpad
cd $S/t3d/trellis2mlx; c=$1; o=$2; shift 2
HOME=$S/t3d/home PYTHONPATH=. HF_HUB_OFFLINE=1 .venv/bin/python generate.py --resume ../ck/$c --no-rembg --output ../out/$o.glb --seed 42 "$@" > ../../logs/t3_$o.log 2>&1
