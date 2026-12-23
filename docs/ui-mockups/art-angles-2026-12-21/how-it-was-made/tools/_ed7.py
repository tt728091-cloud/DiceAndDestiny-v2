import json,sys; sys.path.insert(0,'tools')
from q import add
j={x['id']:x for x in json.load(open('q/done/08-klein-qa-m7z-roster.json'))['jobs']}
R=[('f-carrion_harp',2311,'A giant bird whose back is a harp with strings. ','A giant bird. It has one single head only, at the front, low down, with a long downward beak. The tall curved ivory arch above its back is only the wooden frame of a harp with strings, it has no head, no eye and no beak on it. ',None),
('f-silk_regent',2312,None,None,('grey lace and dried crimson','pale silver grey lace veils, a deep crimson red silk robe that is clearly red, and pale ivory limbs')),
('f-prism_devourer',2313,None,None,('bruised plum crystal and old dark brass','rich violet purple and plum crystal plates that are clearly purple, and old brass'))]
J=[]
for k,sd,a,b,c in R:
    x=dict(j[k]); x['id']=k+'c'; x['seed']=sd
    if a: assert a in x['prompt']; x['prompt']=x['prompt'].replace(a,b)
    if c: assert c[0] in x['prompt'],x['prompt']; x['prompt']=x['prompt'].replace(*c)
    J.append(x)
add(7,'klein','roster-fix','cand/mine',J)
