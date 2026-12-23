"""every made-up sound in one place, and the loops and move sounds for the viewer"""
import sys,os,wave; T=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/tools/'; sys.path.insert(0,T); import sound; from sound import *
src=open(T+'regentfilm.py').read(); exec(src[src.index('def splash('):src.index('_m=sound.mix')]); _b=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/creatures/brine-mask/masksound.py'; _s=open(_b).read(); exec(_s[_s.index('def beam('):_s.index('s2=open(')])
_sp=splash
def splash(r,a=.3,dur=None,**k):
    x=_sp(r,a=a,**k)
    if dur: n=min(len(x),int(SR*dur*1.6)); x=x[:n]*np.minimum(1,(n-np.arange(n))/(n*.5))
    return x
def scratch(r,dur=.4,a=.2,f=3200):
    n=int(SR*dur); t=np.arange(n)/SR; k=np.arange(0,dur+.05,.022); m=np.abs(np.interp(t,k,r.random(len(k))))**1.6; return a*bp(r.standard_normal(n),f*.5,f*1.7,1)*m*np.sin(np.pi*np.minimum(1,t/dur))**.4
def rip(r,dur=.5,a=.4,f=1500):
    """cloth or skin tearing: many tiny snaps, faster and faster"""
    n=int(SR*dur); t=np.arange(n)/SR; x=np.zeros(n); k=0.
    while k<dur: i=int(k*SR); m=min(260,n-i); x[i:i+m]+=r.standard_normal(m)*np.exp(-np.arange(m)/60.)*(.4+.6*r.random()); k+=.004+.02*(1-k/dur)*r.random()
    return a*bp(x,f*.5,f*3,1)*np.minimum(1,(dur-t)/.05)*2.2
def twang(r,f=220.,a=.4,d=.7):
    """a tight thread plucked"""
    n=int(SR*d*2.2); t=np.arange(n)/SR; x=sum(np.sin(6.283*f*k*(1+.0009*k*k)*t+r.random()*6)*np.exp(-t*k**.8/d*2.2)/k for k in range(1,14)); return a*x*np.minimum(1,t/.002)*.7
def squelch(r,dur=.3,a=.4,f=420):
    n=int(SR*dur); t=np.arange(n)/SR; m=np.interp(t,np.linspace(0,dur,14),r.random(14)); x=bp(r.standard_normal(n),f*.5,f*2.4,2); return a*x*m**2*3*np.sin(np.pi*np.minimum(1,t/dur))**.5
def clack(r,a=.4,f=700,d=.035): return knock(r,f,d,a,.6)
def puff(r,dur=.8,a=.35): 
    n=int(SR*dur); t=np.arange(n)/SR; return a*bp(r.standard_normal(n),180,2400,1)*np.minimum(1,t/.03)*np.exp(-t/dur*3.2)*1.4
_cr,_gr=creak,growl
def creak(r,dur=.7,a=.5,f=170): return _cr(r,dur,a,f)
def growl(r,dur=.9,a=.4,**k): return _gr(r,dur=dur,a=a,**k)
s2=open(T+'sound.py').read(); exec(s2[s2.index('def mix('):s2.index('def mux(')].replace("swoosh=swoosh)","swoosh=swoosh,splash=splash,growl=growl,chime=chime,beam=beam,glow=glow,scratch=scratch,rip=rip,twang=twang,squelch=squelch,clack=clack,puff=puff)"))
def put(p,x): w=wave.open(p,'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(np.clip(x,-32000,32000).astype('<i2').tobytes()); w.close()
def get(p): w=wave.open(p); return np.frombuffer(w.readframes(w.getnframes()),'<i2').reshape(-1,2).astype(float)
if __name__=='__main__':
    sys.path.insert(0,os.getcwd()); import sfx; from concurrent.futures import ProcessPoolExecutor as PP; os.makedirs('out',exist_ok=True); mv=np.load('work/moves.npz'); LEN={k[:-2]:(len(mv[k])-1)/30 for k in mv.files if k.endswith('_R')}; more=[m for m in('cast','guard') if m in LEN and hasattr(sfx,m)]; L=16.; X=4.
    jobs=[(L+X,[(0,'drone',dict(dur=L+X,a=.14,root=getattr(sfx,'ROOT',34.6))),(0,'wind',dict(dur=L+X,a=.13))]+getattr(sfx,'air',lambda:[])(),'out/air0.wav')]+[(LEN['walk']*5,[e for i in range(5) for e in sfx.walk(i*LEN['walk'])],'out/walk0.wav')]+[(LEN[m]+1.4,getattr(sfx,m)(.02),f'gd/m/{m}.wav') for m in['attack','hurt','death']+more]+([(LEN['run']*7,[e for i in range(7) for e in sfx.run(i*LEN['run'])],'out/run0.wav')] if 'run' in LEN and hasattr(sfx,'run') else [])
    for j in jobs: mix(*j)
    a=get('out/air0.wav'); n=int(SR*L); f=int(SR*(X-1.)); o=int(SR*.6); b=a[o:o+n].copy(); k=np.linspace(0,1,f)[:,None]; b[:f]=b[:f]*np.sqrt(k)+a[o+n:o+n+f]*np.sqrt(1-k); put('gd/m/air.wav',b*.8)
    for wk,cy in (('walk',2),('run',3)):
      if not os.path.exists(f'out/{wk}0.wav'): continue
      P=LEN[wk]; a=get(f'out/{wk}0.wav'); n=int(round(SR*P)); o=int(SR*P*cy); b=a[o:o+n].copy(); f=int(SR*.05); k=np.linspace(0,1,f)[:,None]; b[-f:]=b[-f:]*(1-k)+a[o-f:o]*k; put(f'gd/m/{wk}.wav',b*.55); print('sounds made;',wk,'seam',abs(b[0]-b[-1]).max(),'usual step',np.abs(np.diff(b[:,0])).max())
