p='tools/trailer.py'; s=open(p).read()
a=s.index('SEG=['); b=s.index('\n]\n',a)+3
new='''FF=lambda i,off=.35,d=1.15,txt=None: (V('face-to-face'),i*2.5+off,i*2.5+off+d,0,0,txt,[])
SEG=[
 (X('carver'),.2,4.6,.8,.1,'They carved us.',[]),
 (X('dicehand'),0,3.7,.1,.3,'They put us on the board.',[(1.2,'dice',dict(a=.6,dur=1.8))]),
 (V('explore-paints-the-map'),1.6,10.4,.3,.2,'The world is bare until you walk it.',score.EXPL),
 *[(V('face-to-face'),t,t+1.25,0,0,None,[(t,'boom',dict(a=.7,d=.7,f0=62,f1=30))]) for t in FACES],
 (best('turn-shore'),3.4,6.4,0,0,None,T),
 (V('battle-cairnknuckle'),4.0,5.5,0,0,None,BT),
 (best('turn-bridge'),7.9,9.6,0,0,None,T),
 (V('battle-rook'),7.1,9.5,0,0,'Every wound takes your paint.',BT),
 (V('battle-oven'),OV[0],OV[1],0,0,None,BT),
 (V('battle-cairnknuckle'),13.1,15.4,0,0,None,BT),
 (best('turn-chapel'),10.0,12.6,0,0,None,T),
 (V('taken-off-the-board'),1.0,11.3,0,.6,None,score.TAKEN),
 (V('into-the-hollow-dark'),1.4,12.6,.8,.3,'You are not dead. You are only removed.',score.INTO),
 (V('battle-hollow-dark'),9.7,12.4,.1,0,'The giants have no colour left.',BT),
 (V('battle-hollow-dark'),13.0,15.6,0,0,'Give them yours.',BT),
 (V('battle-hollow-dark'),17.6,23.2,0,.4,'The Hand only lifts what is painted.',BT),
 (V('back-on-the-board'),3.4,11.4,.3,.5,None,score.BACK),
 (V('the-repainter'),.3,11.5,.6,.2,'Someone has been going through what was lost.',score.REP),
 (V('black-tide-in-godot'),8.6,14.0,.2,0,'He paints it his own colour.',score.GTIDE),
 (V('battle-set-free'),3.0,5.4,0,0,None,BT),
 (V('battle-set-free'),12.4,16.4,0,0,'You do not kill them.',BT),
 (V('battle-set-free'),18.8,23.4,0,.5,'You give them back.',BT),
 (V('the-sum'),1.9,10.4,.4,.4,'Everything you ever lost is still down there.',score.SUM),
 (X('watcher'),.2,4.9,.5,.4,'And they are still playing.',[(.3,'boom',dict(a=1.1,d=1.5,f0=60,f1=24)),(.5,'bow',dict(dur=4.4,f=55,a=.22)),(2.6,'creak',dict(dur=1.8,a=.7,f=44))]),
 (V('above-and-below'),0,11,0,0,None,score.UNDER),
]
'''
s=s[:a]+'FACES=(2.9,5.4,7.9,25.4,35.4); OV=(7.0,9.4)\n'+new+s[b:]; open(p,'w').write(s)
