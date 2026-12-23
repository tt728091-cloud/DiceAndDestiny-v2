#!/bin/zsh
cd "$1"; export HF_HUB_OFFLINE=1
venv/bin/python tools/gen.py klein jobs/r3.json cand/klein > logs/r3k.log 2>&1; echo "rewrites done"
venv/bin/python tools/gen.py klein jobs/scenes_a.json art > logs/sa.log 2>&1; echo "scenes A done"
venv/bin/python tools/gen.py zimage jobs/z3.json cand/zimage > logs/z3.log 2>&1; echo "second engine done"
