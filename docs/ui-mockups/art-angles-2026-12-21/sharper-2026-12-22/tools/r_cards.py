from scenes import *; from cardcomp import comp
import sys
q=len(sys.argv)>1 and sys.argv[1]=='q'
cards=[dict(cut='c-mregent',pos=[5.4,2.1],r=1.32,h=3.4),dict(cut='c-mdiver',pos=[2.6,2.7],r=.80,h=2.1),dict(cut='c-mbrine',pos=[8.1,3.0],r=.56,h=1.7),dict(cut='c-mbrine',pos=[1.2,4.4],r=.52,h=1.5),dict(cut='c-mribbon',pos=[9.2,1.4],r=.62,h=1.8),dict(cut='c-wanderer',pos=[3.5,5.5],r=.46,h=1.7),dict(cut='c-ashwidow',pos=[6.5,5.5],r=.40,h=1.7)]
S_=dict(SEA); 
if q: S_.update(floor='cand/parts/t3-peatwood.png',frame_tex='cand/parts/t3-peatwood.png',backdrop='cand/parts/b4-shorec.png')
render('cards_bg',res=[1600,900] if q else [2560,1440],samples=24 if q else 64,camera=TOP,ghosts=[dict(pos=c['pos'],r=c['r'],h=c['h']) for c in cards],models=[dict(glb='t3d/out/bell-s.glb',pos=[.8,.9],height=1.4,disc=False),dict(glb='t3d/out/barrels-s.glb',pos=[9.3,5.3],height=1.1,disc=False)] if not q else [],**S_)
comp('cards_bg',cards,'b3/cards.png')
