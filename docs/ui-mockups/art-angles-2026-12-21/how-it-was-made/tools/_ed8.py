p='tools/battle.py'; s=open(p).read()
if "'regent':" not in s:
    s=s.replace("'warlord':lambda:","'regent':lambda: build(BD('t3-peatwood','b4-shorec',rim_col=(.2,.8,.65)),'mregent',3.5,(5.5,2.5),[('wanderer',3.5,4.5),('smith',5.5,5.5),('ashwidow',7.5,4.5)],mfl=(.02,.07,.07),hitcol=(.4,1,.8),fp=.9,extra=(f('mbrine',8.7,2.3,1.8),f('mbrine',1.2,3.4,1.55),f('mdiver',2.4,1.6,2.1)),props=[('bell',9.3,.9,1.3)]),\n'warlord':lambda:",1); open(p,'w').write(s)
p='tools/score.py'; s=open(p).read()
if 'GSALT' not in s:
    s=s.replace("    elif n=='the-repainter': ev=REP","    elif n=='salt-marches-in-godot': ev=GSALT\n    elif n=='the-repainter': ev=REP")
    i=s.index("GTIDE=["); s=s[:i]+"GSALT=[(0,'drone',dict(dur=21,a=.16,root=28)),(0,'wind',dict(dur=21,a=.2)),(.5,'bow',dict(dur=5,f=73.4,a=.18)),(6.5,'dice',dict(a=.7,dur=1.8)),*HIT(8.64),*HIT(10.04),(12.0,'creak',dict(dur=.6,a=.7,f=48)),(12.7,'boom',dict(a=1.6,d=1.2,f0=60,f1=24)),(12.75,'shards',dict(a=.6,n=80,dur=2.0)),*HIT(14.74),*HIT(15.94),(16.6,'bow',dict(dur=4.4,f=65.4,a=.2))]\n"+s[i:]
    open(p,'w').write(s)
