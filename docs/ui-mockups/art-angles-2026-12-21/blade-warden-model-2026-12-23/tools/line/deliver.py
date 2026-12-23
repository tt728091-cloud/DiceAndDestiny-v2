"""deliver.py : pictures, film, viewer and README of one creature into docs/.../<name>-model-<day>/ ; the text comes from about.md in the creature's folder"""
from k import *; import shutil,subprocess
A='/Users/daddymere/games/Dice-and-Destiny-v2/docs/ui-mockups/art-angles-2026-12-21/'; key=os.path.basename(os.getcwd()); L=os.path.dirname(os.path.abspath(__file__)); O=A+f'{key}-model-2026-12-23/'; os.makedirs(O,exist_ok=True)
for q in ('stage','tools'): shutil.rmtree(O+q,ignore_errors=True)
shutil.copytree('gd',O+'stage',ignore=lambda d,n:[x for x in n if x in('.godot','film','.home','.DS_Store') or (os.path.basename(d)=='shot' and True) or x.startswith(('skin.png','skin_c.png','film.json'))]); shutil.copy('gd/m/film.json',O+'stage/m/'); open(O+'stage/.gitignore','w').write('.godot/\n.home/\n'); s=O+'stage/project.godot'
os.makedirs(O+'tools',exist_ok=True); [shutil.copy(q,O+'tools/') for q in ('cfg.py','moves.py','mask.py','sfx.py','about.md') if os.path.exists(q)]; os.makedirs(O+'tools/line',exist_ok=True); [shutil.copy(L+'/'+q,O+'tools/line/') for q in os.listdir(L) if q.endswith(('.py','.sh'))]
if os.path.exists('out/film.mp4'): shutil.copy('out/film.mp4',O+key+'.mp4')
open(O+'look-at-it.command','w').write('''#!/bin/zsh
cd "${0:A:h}/stage" || exit 1
G=$(command -v godot || echo /Applications/Godot.app/Contents/MacOS/Godot); export HOME="$PWD/.home"; mkdir -p "$HOME"
[ -d .godot/imported ] || { echo "First start: preparing the model, please wait..."; "$G" --headless --path "$PWD" --import >/dev/null 2>&1; }
exec "$G" --path "$PWD" --resolution 1920x1080 "$@"
'''); os.chmod(O+'look-at-it.command',0o755)
m=json.load(open('work/match.json')); i=json.load(open('work/stats.json')) if os.path.exists('work/stats.json') else {}; mv=np.load('work/moves.npz'); LEN={k[:-2]:(len(mv[k])-1)/30 for k in mv.files if k.endswith('_R')}; b=np.load('work/body.npz'); g=os.path.getsize('gd/m/body.glb')/1e6; from struct import unpack; J=open('gd/m/body.glb','rb').read(20); n=unpack('<I',J[12:16])[0]; J=json.loads(open('gd/m/body.glb','rb').read()[20:20+n]); tri=sum(J['accessors'][p['indices']]['count']//3 for q in J['meshes'] for p in q['primitives']); bones=len(J['skins'][0]['joints'])
im=Image.open('gd/m/skin.png').size; ic=Image.open('gd/m/skin_c.png').size; mem=(im[0]*im[1]+ic[0]*ic[1])*4/3/1e6; dur=subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',O+key+'.mp4'],capture_output=True,text=True).stdout.strip(); mbf=os.path.getsize(O+key+'.mp4')/1e6 if dur else 0
t=open('about.md').read(); t=t.replace('{NAME}',cfg.NAME); [t:=t.replace('{%s}'%k,'%.1f s'%v) for k,v in LEN.items()]
off=json.load(open('work/coloff.json'))['most'] if os.path.exists('work/coloff.json') else None
t+=f'''
## Numbers
- Match with the drawing from the front, colour off (1 = identical): {m['fine']:.3f} fine detail, {m['broad']:.3f} broad, outline overlap {m['outline']:.3f}, weakest of the 16 squares {m['parts']:.3f}. Measured by `tools/line/cmp.py`.
- Weight: {tri:,} triangles, {bones} bones, {g:.1f} MB model file, pictures {mem:.0f} MB in memory at full size, {mem/4:.0f} MB at half size (`tex=_half`).
- Film: {float(dur or 0):.0f} s, {mbf:.0f} MB.

## In this folder
- `{key}.mp4` the film; `01`-`05` pictures; `look-at-it.command` opens the viewer (its own small Godot project in `stage/`, not the game).
- Keys: 1 rest, 2 walk, 3 attack, 4 take damage, 5 die{', 6 run, 7 cast, 8 on guard' if 'run' in LEN else ''}, C colour on / off, Left / Right how much colour, S half and half, M sound, D the drawing beside it, F front, Space spin, drag to turn, scroll to zoom.
- `tools/` are the scripts; they need their working folder, `~/games/drawing-to-3d-tools/creatures/{key}`.
- Not wired into the game. Not tested on weaker computers.
'''
open(O+'README.md','w').write(t); print(O); print(t[-1500:])
