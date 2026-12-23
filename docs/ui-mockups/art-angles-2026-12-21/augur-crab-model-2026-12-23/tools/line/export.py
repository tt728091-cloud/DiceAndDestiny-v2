"""mesh + bones + moves -> gd/m/body.glb"""
from k import *; R_=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); src=open(R_+'/ink/tools/glb.py').read().replace('from k import *; import json,struct','import json,struct,os,numpy as np\nA=lambda *r:np.array(r,float)').replace("np.repeat(S[:,b,None],3,1)","S[:,b]"); G={}; exec(compile(src,'glb','exec'),G); Ci=G['C']; inv=lambda x:np.asarray(x,float)@Ci
b=np.load('work/body.npz'); a=np.load('work/atlas.npz'); v,f=b['v'],a['f']; vm=a['vm']; dp=np.load('work/drop.npy') if os.path.exists('work/drop.npy') and 'static' not in sys.argv else None; n=vnorm(b['v'],b['f'])[vm]; UV=a['uv']; own=None
if dp is not None and len(dp)==len(b['f']):
    hd=np.load('work/hold.npy') if os.path.exists('work/hold.npy') else np.full(len(dp),-1); k_=hd[a['fi']]; sc=k_>=0; fs=f[sc]; f=f[~dp[a['fi']]]
    if sc.any(): own=np.repeat(k_[sc],3); q=fs.ravel(); f=np.r_[f,len(vm)+np.arange(len(q)).reshape(-1,3)]; vm=np.r_[vm,vm[q]]; n=np.r_[n,n[q]]; UV=np.r_[UV,UV[q]]
if os.path.exists('work/rig.npz') and 'static' not in sys.argv:
    r=np.load('work/rig.npz',allow_pickle=True); wv=vm.copy()
    if own is not None: wv[len(vm)-len(own):]=own
    I,W=r['I'][wv],r['W'][wv]; BN,PA,HB=list(r['names']),list(r['par']),r['head']; q=np.load('work/moves.npz'); AN={k:(np.einsum('ji,fbjk,kl->fbil',Ci,q[k+'_R'],Ci),q[k+'_P']@Ci,q[k+'_S']) for k in ('idle','walk','attack','hurt','death') if k+'_R' in q}
else: I=np.zeros((len(vm),4),int); W=np.tile([1.,0,0,0],(len(vm),1)); BN,PA,HB,AN=['root'],[-1],np.zeros((1,3)),{}
os.makedirs('gd/m',exist_ok=True); G['write']('gd/m/body.glb',dict(skin=dict(v=inv(v[vm]),n=inv(n),uv=UV,uv2=np.zeros((len(vm),2)),I=I,W=W,t=f)),BN,PA,inv(HB),AN,30); print('triangles',len(f),'points',len(vm),'bones',len(BN))
print('') if 0 else None
if not os.path.exists('work/info.json') or 'static' in sys.argv: json.dump(dict(tx=T[0],ty=T[1],tz=T[2],tilt=TILT,name=cfg.NAME),open('gd/m/info.json','w'))
else: open('gd/m/info.json','w').write(open('work/info.json').read())
import shutil; Image.open('art/drawing.png').convert('RGB').save('gd/m/drawing.png')
