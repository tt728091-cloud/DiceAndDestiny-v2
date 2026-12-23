import sys; sys.path.insert(0,__file__.rsplit('/',1)[0])
from rg import *; from sdf import *; import glob
clear(); d=np.load(R+'/work/hb_body_male_realistic.npz'); v=d['v'].copy(); v[:,0]+=2.2645; o=to_obj('b',v,d['t']); clay(o,(.45,.33,.27),.5); studio(1.7)
a=sys.argv[sys.argv.index('--')+1:]; cycles(900,900,24); V=dict(face=(28,2,1.0,(0,-.05,1.55)),arm=(60,10,1.6,(.25,0,1.2)),hand=(80,0,.7,(.42,-.05,.85)))
for w in a: cam(*V[w],70); shot(R+f'/shots/B_{w}.png')
