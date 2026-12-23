#!/bin/zsh
# rebuild every page and sheet, then copy to the durable folder
S=${0:A:h:h}; D=/Users/daddymere/games/Dice-and-Destiny-v2/docs/ui-mockups/art-angles-2026-12-21; cd $S; P=venv/bin/python
mkdir -p $D/angles $D/godot-proof
$P tools/boards.py | tail -1; rsync -a out/boards/ $D/angles/
for t in yours packpage anglepage slider pick rules; do echo "== $t"; $P tools/$t.py $D 2>&1 | tail -2; done
$P web/pack.py --page 2>&1 | tail -1
rsync -a --exclude '*.avi' --exclude 'shot_*' --exclude '.godot' gd/ $D/godot-proof/
$P - <<'PY'
import glob,os
from PIL import Image
D='/Users/daddymere/games/Dice-and-Destiny-v2/docs/ui-mockups/art-angles-2026-12-21/overnight/'
for d in ('mine','salt','paint','states'):
    os.makedirs(D+d,exist_ok=True)
    for p in glob.glob(f'cand/{d}/*.png'):
        if '.tmp' in p: continue
        g=D+d+'/'+os.path.basename(p)[:-4]+'.jpg'
        if not os.path.exists(g) or os.path.getmtime(g)<os.path.getmtime(p): Image.open(p).convert('RGB').save(g,quality=92)
PY
zsh tools/sync.sh; $P tools/gallery.py $D
