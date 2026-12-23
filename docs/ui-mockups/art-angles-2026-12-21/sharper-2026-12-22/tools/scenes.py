import json,sys; sys.path.insert(0,'tools')
from s3 import render
HL=[{"tiles":[[1,5],[2,4],[2,5],[2,6],[3,3],[3,4],[3,6],[4,4],[4,5],[4,6],[5,5]],"color":"blue"},{"tiles":[[4,3],[5,3],[6,3],[5,4]],"color":"red"}]
TOP=[[1,-11.2,33,18.8,[0,.05,.95]]]; EYE=[[1,-7,11,14.6,[0,.05,1.35]]]
SEA=dict(seed=436,floor='cand/tex/wood.png',frame_tex='cand/tex/red.png',frame_tint=(1,1,1),floor_scale=.33,rim_col=(.16,.78,.66),rimlight=2100,key=9500,key_col=(1,.66,.36),fill=170,exposure=.62,look='High Contrast',backdrop='cand/tex/bd-sea.png',bd_w=32,bd_y=-5.2,bd_emit=.55,hl=HL)
