#!/bin/zsh
cd "$1"; export HF_HUB_OFFLINE=1
while pgrep -f "tools/gen.py zimage test/t3.json|tools/gen.py klein test/t3.json" >/dev/null; do sleep 2; done
venv/bin/python tools/gen.py klein jobs/redo.json cand/klein > logs/redo.log 2>&1
venv/bin/python tools/gen.py klein jobs/t2i.json cand/klein > logs/t2i_klein.log 2>&1
echo queue1 done
