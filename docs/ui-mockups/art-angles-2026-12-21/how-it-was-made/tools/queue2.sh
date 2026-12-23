#!/bin/zsh
cd "$1"; export HF_HUB_OFFLINE=1
while pgrep -f "gen.py zimage test/t3.json|gen.py klein test/t3.json" >/dev/null; do sleep 2; done
venv/bin/python tools/gen.py qwen jobs/qtest.json cand/qwen > logs/qtest.log 2>&1
venv/bin/python tools/gen.py klein jobs/redo.json cand/klein > logs/redo.log 2>&1
echo queue2 done
