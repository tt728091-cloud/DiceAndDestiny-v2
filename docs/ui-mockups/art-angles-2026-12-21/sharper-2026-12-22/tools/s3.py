import json,subprocess,os,re
S=os.getcwd()
def render(name,**cfg):
    cfg=dict(root=S,out=f'b3/{name}'+('' if cfg.get('video') else '.png'),**cfg); os.makedirs('b3',exist_ok=True); json.dump(cfg,open(f'b3/{name}.json','w'))
    r=subprocess.run(['/Applications/Blender.app/Contents/MacOS/Blender','-b','-P','tools/scene3d.py','--',f'b3/{name}.json'],capture_output=True,text=True); t=r.stdout+r.stderr
    e=[l for l in t.splitlines() if re.search(r'Error|Traceback|line \d+',l)]; print(name,'ERR '+' | '.join(e[-5:]) if e else 'ok',re.findall(r'Time: (\S+)',t)[-1:],flush=True)
