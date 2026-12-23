import glob,json,numpy as np,sys; sys.path.insert(0,'tools')
from PIL import Image
from scipy.cluster.vq import kmeans2
def lab(c):
    c=np.asarray(c,float)/255; c=np.where(c>.04045,((c+.055)/1.055)**2.4,c/12.92); m=np.array([[.4122214708,.5363325363,.0514459929],[.2119034982,.6806995451,.1073969566],[.0883024619,.2817188376,.6299787005]]); l=np.cbrt(c@m.T); return l@np.array([[.2104542553,.7936177850,-.0040720468],[1.9779984951,-2.4285922050,.4505937099],[.0259040371,.0782717662*10-.0000000002,-.8086757660]]).T
def rgb(L):
    M=np.array([[1,.3963377774,.2158037573],[1,-.1055613458,-.0638541728],[1,-.0894841775,-1.2914855480]]); c=(L@M.T)**3; c=c@np.array([[4.0767416621,-3.3077115913,.2309699292],[-1.2684380046,2.6097574011,-.3413193965],[-.0041960863,-.7034186147,1.7076147010]]).T; c=np.clip(c,0,1); return np.where(c>.0031308,1.055*c**(1/2.4)-.055,c*12.92)*255
def pal(px,k=7,seed=3):
    L=lab(px); L=L[(L[:,0]>.12)]; sc=np.array([1,2.2,2.2]); c,l=kmeans2(L*sc,k,seed=seed,minit='++'); n=np.bincount(l,minlength=k); o=np.argsort(c[:,0]); return ['#%02x%02x%02x'%tuple(int(round(v)) for v in rgb(c[i][None]/sc)[0]) for i in o if n[i]>0]
import os
F=[f for f in glob.glob('fig/*.png') if os.path.exists(f[:-4]+'_bare.png') and not f.endswith('_bare.png') and 'strike' not in f]
px=[]
for f in F: a=np.asarray(Image.open(f).convert('RGBA').resize((90,110))).reshape(-1,4); px.append(a[a[:,3]>220][:,:3])
print(len(F),'pieces',pal(np.concatenate(px),10))
P=np.concatenate(px); L=lab(P); C=np.hypot(L[:,1],L[:,2]); h=np.degrees(np.arctan2(L[:,2],L[:,1]))%360
hx=lambda m:'#%02x%02x%02x'%tuple(int(round(v)) for v in rgb(np.median(L[m],0)[None])[0])
for n,m in (('crimson',(C>.11)&((h<35)|(h>345))),('verdigris',(C>.03)&(h>120)&(h<210)),('brass',(C>.07)&(h>60)&(h<95)&(L[:,0]>.5)),('violet',(C>.03)&(h>270)&(h<335))): print(n,round(m.mean()*100,1),'%',hx(m) if m.sum()>50 else '-')
import collections
for t,l in {'harbour':['bs_reef','bs_ferry','bs_shark'],'orchard':['bs_warden','bs_skep','bs_licker'],'moor':['bs_cairn','bs_stag','bs_bellback'],'archive':['bs_domino','bs_collector','bs_bailiff'],'cathedral':['bs_preacher','bs_rook','bs_choir'],'forest':['bs_belltree','bs_tusk','bs_moth'],'foundry':['bs_oven','bs_gluehorse','bs_barrel'],'swamp':['bs_toad','bs_heron','bs_marbletoad'],'hall':['bs_drawstring','bs_heap','bs_croupier'],'ice':['bs_mirror'],'dunes':['bs_hourglass','bs_vulture','bs_map']}.items():
    q=np.concatenate([np.asarray(Image.open(f'bl/{x}.png').convert('RGB').resize((160,90))).reshape(-1,3) for x in l if os.path.exists(f'bl/{x}.png')]); print(t,pal(q,5))
