#!/bin/zsh
# t3.sh <input name> <out name> <args...>
S=/private/tmp/claude-501/-Users-daddymere-games-Dice-and-Destiny-v2/51090cb8-5e12-4430-ab54-460a0ad351be/scratchpad
cd $S/t3d/trellis2mlx; i=$1; o=$2; shift 2
HOME=$S/t3d/home PYTHONPATH=. HF_HUB_OFFLINE=1 .venv/bin/python generate.py --image ../in/$i.png --no-rembg --output ../out/$o.glb --seed 42 "$@" --save-checkpoints ../ck/$o > ../../logs/t3_$o.log 2>&1
