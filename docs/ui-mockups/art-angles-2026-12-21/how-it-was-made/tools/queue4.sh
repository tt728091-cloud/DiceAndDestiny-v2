#!/bin/zsh
cd "$1"; export HF_HUB_OFFLINE=1
while pgrep -f "tools/queue3.sh" >/dev/null; do sleep 3; done
venv/bin/python tools/gen.py klein jobs/re1_k.json cand/klein > logs/re1k.log 2>&1
venv/bin/python tools/gen.py zimage jobs/re1_z.json cand/zimage > logs/re1z.log 2>&1
echo queue4 done
