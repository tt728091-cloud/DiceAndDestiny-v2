"""Overnight worker: runs q/NN-engine-name.json batches in name order; new files are picked up between batches.
Each finished PNG is also saved as a JPG in the project mock-ups folder (scratch is wiped on a restart)."""
import json,subprocess,sys,time,os,glob,datetime as dt
from pathlib import Path
S=Path(__file__).resolve().parent.parent; D=Path(sys.argv[1]); end=time.time()+float(sys.argv[2])*60; os.chdir(S)
stop=dt.datetime(2026,12,22,7,20)
def log(m): print(dt.datetime.now().strftime('%H:%M:%S'),m,flush=True)
def durable(out,ids):
    from PIL import Image
    d=D/'overnight'/Path(out).name; d.mkdir(parents=True,exist_ok=True)
    for i in ids:
        f=S/out/f'{i}.png'; g=d/f'{i}.jpg'
        if f.exists() and (not g.exists() or g.stat().st_mtime<f.stat().st_mtime): Image.open(f).convert('RGB').save(g,quality=93)
idle=False
while time.time()<end and dt.datetime.now()<stop:
    if subprocess.run(['pgrep','-f','tools/gen.py'],capture_output=True).stdout: time.sleep(3); continue
    b=sorted(glob.glob('q/*.json'))
    if not b:
        if not idle: log('IDLE'); idle=True
        time.sleep(4); continue
    idle=False; f=b[0]; _,eng,name=Path(f).stem.split('-',2); j=json.load(open(f)); out=j['out']; jobs=j['jobs']
    json.dump(jobs,open(f'jobs/_{name}.json','w')); t=time.time()
    with open(f'logs/{name}.log','w') as l: subprocess.run(['venv/bin/python','tools/gen.py',eng,f'jobs/_{name}.json',out],stdout=l,stderr=l,env={**os.environ,'HF_HUB_OFFLINE':'1'})
    ids=[x['id'] for x in jobs]; ok=sum((S/out/f'{i}.png').exists() for i in ids); durable(out,ids)
    os.rename(f,f'q/done/{Path(f).name}'); log(f'DONE {name} {ok}/{len(ids)} in {(time.time()-t)/60:.1f} min; left {len(glob.glob("q/*.json"))}')
log('SHIFT OVER')
