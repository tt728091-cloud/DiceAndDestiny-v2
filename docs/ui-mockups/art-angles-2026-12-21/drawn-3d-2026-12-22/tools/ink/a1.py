from k import *; import glob
v,t=load(RW+'hb_body_male_realistic.npz'); v=v-A(-2.264357,0,0); print(v.min(0),v.max(0))
b=join([load(p) for p in glob.glob(RW+'sk_*.npz')]); print(b[0].min(0),b[0].max(0))
sheet([view(v,t,0,0,1.8,(0,0,.86)),view(v,t,90,0,1.8,(0,0,.86)),view(*b,0,0,1.8,(0,0,.86)),view(*b,90,0,1.8,(0,0,.86))],R+'/shot/a1.png')
