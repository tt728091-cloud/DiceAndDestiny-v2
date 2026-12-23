import sys; sys.path.insert(0,__file__.rsplit('/',1)[0])
from rg import *; import numpy as np
clear(); o=append(lambda n:n.startswith('GEO')); import json
info=json.load(open(R+'/work/skel.json')); print('skull',info['skull']['org'],'foot',info['foot_talus.L']['org'],'hand',info['hand_center.L']['org'],'hum',info['arm_humerus.L']['org'],'rad',info['arm_radius.L']['org'])
for x in o:
    if x.type!='MESH': continue
    v=np.array([p.co[:] for p in x.data.vertices]); M=np.array(x.matrix_world); v=v@M[:3,:3].T+M[:3,3]
    print('%-44s %6d'%(x.name,len(v)),v.min(0).round(2),v.max(0).round(2),[m.type for m in x.modifiers],x.parent.name if x.parent else '',len(x.data.shape_keys.key_blocks) if x.data.shape_keys else '')
