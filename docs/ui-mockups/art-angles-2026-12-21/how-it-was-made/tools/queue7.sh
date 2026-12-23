#!/bin/zsh
cd "$1"; export HF_HUB_OFFLINE=1
while pgrep -f "tools/queue6.sh" >/dev/null; do sleep 3; done
venv/bin/python tools/gen.py klein jobs/kb.json cand/klein > logs/kb.log 2>&1
venv/bin/python tools/gen.py klein jobs/scenes_b.json art > logs/sb.log 2>&1; echo "scenes B done"
