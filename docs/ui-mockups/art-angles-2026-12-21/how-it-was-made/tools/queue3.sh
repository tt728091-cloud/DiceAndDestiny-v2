#!/bin/zsh
cd "$1"; export HF_HUB_OFFLINE=1
while pgrep -f "tools/queue2.sh" >/dev/null; do sleep 3; done
venv/bin/python tools/gen.py klein jobs/t2i.json cand/klein > logs/t2i_klein.log 2>&1
venv/bin/python tools/gen.py zimage jobs/t2i.json cand/zimage > logs/t2i_z.log 2>&1
echo queue3 done
