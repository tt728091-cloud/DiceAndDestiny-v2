p='gd/salt.gd'; s=open(p).read()
s=s.replace("lerpf(lerpf(9.6, 17.4, k), 10.4, k2)","lerpf(lerpf(8.9, 15.3, k), 9.4, k2)").replace("lerpf(lerpf(1.75, 0.75, k), 1.5, k2)","lerpf(lerpf(1.7, 0.85, k), 1.6, k2)")
open(p,'w').write(s)
p='web/pack.py'; s=open(p).read()
if "mregent=" not in s:
    s=s.replace("def fd(k):","""FN.update(mregent=('The Drowned Regent',3.7,0x1f4a4a),mdiver=('Bell Diver',2.6,0x2f5a4a),mbrine=('Brine Mask',2.2,0x8a7a58),mribbon=('Ribbon Eel',2.7,0x24484a))
sys.path.insert(0,'tools')
from packlist import Z2
_bh={v[3][0]:(v[0].replace('The ','',0),v[3][1]) for v in Z2.values()}
import glob
for _p in sorted(glob.glob('fig/m-*.png')):
    _k=os.path.basename(_p)[:-4]
    if _k.endswith(('_d','_w','_bare','_w_d')) or _k in FN or _k in('m-drowned-regent','m-bell-diver','m-brine-mask','m-ribbon-eel'): continue
    if _k in _bh: FN[_k]=(_bh[_k][0],round(_bh[_k][1]*.85,1),0x3a2a22)
    elif full:
        _h=[q[1] for v in Z2.values() for q in v[4] if q[0]==_k]; FN[_k]=(' '.join(w.capitalize() for w in _k[2:].replace('f-','').replace('_','-').split('-')),round((_h[0] if _h else 2.2),1),0x3a2a22)
def fd(k):""",1)
    s=s.replace("if os.path.exists(f'fig/{n}_bare.png'): r['b']=uri(Image.open(f'fig/{n}_bare.png')","from hexmap import bareof\n    _b=f'fig/{bareof(n)}.png' if n.startswith('m-') else f'fig/{n}_bare.png'\n    if os.path.exists(_b): r['b']=uri(Image.open(_b)",1)
    s=s.replace("else ['reef',","else ['mregent','reef',",1)
    a=s.index("figs=[foe('reef',5.5,2.5),dict(n='thimble'"); b=s.index("]),",a)
    s=s[:a]+"figs=[foe('mregent',5.5,2.5),dict(n='mdiver',x=2.6,y=2.4,h=2.3),dict(n='mbrine',x=8.4,y=3.2,h=1.95),dict(n='mbrine',x=1.0,y=4.0,h=1.6),dict(n='mribbon',x=9.2,y=1.4,h=2.3),hero('wanderer',3.5,5.5),dict(n=bk('ashwidow'),x=7.5,y=5.5,h=1.7)"+s[b:]
    s=s.replace("sys.path.insert(0,'tools')\nfrom packlist","sys.path.insert(0,'tools')\nfrom packlist",1)
if "sys.path.insert(0,'tools')" in s and s.index("sys.path.insert(0,'tools')")>s.index("def fig("): s=s.replace("S=os.getcwd();","S=os.getcwd(); sys.path.insert(0,'tools');",1)
open(p,'w').write(s)
