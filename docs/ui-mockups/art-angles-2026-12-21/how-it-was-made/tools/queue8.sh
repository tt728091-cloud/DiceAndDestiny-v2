#!/bin/zsh
cd "$1"; export HF_HUB_OFFLINE=1
venv/bin/python tools/gen.py klein jobs/favs.json cand/fav > logs/favs.log 2>&1; echo "favourites done"
venv/bin/python tools/gen.py klein jobs/scenes_a.json art > logs/sa.log 2>&1; echo "scenes A done"
venv/bin/python tools/gen.py klein jobs/scenes_b.json art > logs/sb.log 2>&1; echo "scenes B done"
venv/bin/python tools/gen.py klein jobs/kb.json cand/klein > logs/kb.log 2>&1
venv/bin/python tools/gen.py zimage jobs/z3.json cand/zimage > logs/z3.log 2>&1; echo "second engine done"
