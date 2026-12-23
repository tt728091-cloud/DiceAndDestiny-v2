"""cut out every overpainted piece (fig/<n>over.png) and give it the matching no-paint picture (fig/<n>over_bare.png)"""
import sys, os, glob, subprocess
sys.path.insert(0, 'tools')
from hexmap import bareof
PY = 'venv/bin/python'
# where each creature's drawn no-paint picture lives
import re
hollow = {os.path.basename(p)[:-len('-hollow.png')]: p for p in glob.glob('cand/paint/*-hollow.png')}
names = [os.path.basename(p)[2:-len('-over.png')] for p in sorted(glob.glob('cand/necro/v-*-over.png'))]
new = [n for n in names if n not in ('cairn',) and not os.path.exists(f'fig/{n}over.png')]
if new:
    subprocess.run([PY, 'tools/prep.py'] + [f'{n}over=cand/necro/v-{n}-over.png' for n in new])
for n in names:
    if n in hollow and not os.path.exists(f'fig/{n}over_bare.png'):
        subprocess.run([PY, 'tools/barefigs.py', f'{n}over={hollow[n]}'])
print('no drawn bare picture for:', [n for n in names if not os.path.exists(f'fig/{n}over_bare.png')])
print('bare pictures known:', sorted(hollow))
