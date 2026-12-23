"""fig/<n>free.*: the repainted piece whose 'bare' picture is its own old painting, so hitting it brings its colours back"""
import sys, glob, os, shutil, subprocess
src=dict(cairn='fav/k1',tusk='fav/k7',reef='fav/k9',warden='fav/k6',toad='fav/k10',bellback='fav/k8',stag='carved/c01',rook='carved/d29',longcase='carved/d05',bear='carved/d24',oven='carved/d04',loom='carved/d01',king='carved/f07',heron='carved/d02',domino='carved/n02')
for n,c in src.items():
    if not os.path.exists(f'fig/{n}over.png'): continue
    for s in ('','_d'): shutil.copy(f'fig/{n}over{s}.png',f'fig/{n}free{s}.png')
subprocess.run(['venv/bin/python','tools/barefigs.py']+[f'{n}free={glob.glob(f"cand/{c}-*.png")[0]}' for n,c in src.items() if os.path.exists(f'fig/{n}over.png')],stdout=subprocess.DEVNULL)
print([n for n in src if os.path.exists(f'fig/{n}free_bare.png')])
