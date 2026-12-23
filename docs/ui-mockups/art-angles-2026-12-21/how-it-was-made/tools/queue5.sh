#!/bin/zsh
cd "$1"; export HF_HUB_OFFLINE=1
while pgrep -f "tools/queue[34].sh" >/dev/null; do sleep 3; done
venv/bin/python tools/gen.py zimage jobs/re2.json cand/zimage > logs/re2z.log 2>&1
venv/bin/python tools/gen.py klein jobs/re2.json cand/klein > logs/re2k.log 2>&1
echo queue5 done
