s=open('tools/score.py').read()
if 'your-bosses-in-godot' not in s:
    s=s.replace("    elif n=='the-repainter': ev=REP\n","    elif n=='the-repainter': ev=REP\n    elif n=='your-bosses-in-godot': ev=GBOSS(float(subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',f],capture_output=True,text=True).stdout))\n    elif n=='wax-fight-in-godot': ev=GWAX\n")
    s=s.replace("if __name__=='__main__':","""GBOSS=lambda d: [(0,'drone',dict(dur=d,a=.16,root=27)),(0,'wind',dict(dur=d,a=.16)),*[(i*3.5,'boom',dict(a=.8,d=.9,f0=62,f1=30)) for i in range(int(d/3.5))],*[(i*7+.3,'bow',dict(dur=6,f=[73.4,65.4,55,82.4][i%4],a=.14)) for i in range(int(d/7))]]
GWAX=[(0,'drone',dict(dur=12.5,a=.14)),(0,'wind',dict(dur=12.5,a=.15)),*HIT(1.55),*HIT(4.95),*HIT(9.55)]
if __name__=='__main__':""",1)
    open('tools/score.py','w').write(s)
