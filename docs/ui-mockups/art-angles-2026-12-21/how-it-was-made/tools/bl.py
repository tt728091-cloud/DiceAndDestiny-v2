import json,subprocess,os,re,sys
S=os.getcwd()
f=lambda n,x,y,h,**k: dict(cut=f'fig/{n}.png',dep=f'fig/{n}_d.png',pos=[x,y],height=h,**k)
def render(name,quiet=True,**cfg):
    cfg=dict(root=S,out=f'bl/{name}.png',**cfg) if not cfg.get('video') else dict(root=S,out=f'bl/{name}',**cfg); json.dump(cfg,open(f'bl/{name}.json','w'))
    r=subprocess.run(['/Applications/Blender.app/Contents/MacOS/Blender','-b','-P','tools/bl_scene.py','--',f'bl/{name}.json'],capture_output=True,text=True); t=r.stdout+r.stderr
    e=[l for l in t.splitlines() if re.search('Error|Traceback|line \\d+',l)]; print(name,'ERR '+' | '.join(e[-4:]) if e else 'ok',re.findall('Time: (\\S+)',t)[-1:] ,flush=True)
