"""add(prio,engine,name,out,jobs): queue a batch atomically."""
import json,os
from pathlib import Path
S=Path(__file__).resolve().parent.parent
def add(prio,eng,name,out,jobs):
    p=S/f'q/{prio:02d}-{eng}-{name}.json'; t=p.with_suffix('.tmp'); json.dump(dict(out=out,jobs=jobs),open(t,'w'),indent=1); os.rename(t,p); print(p.name,len(jobs))
