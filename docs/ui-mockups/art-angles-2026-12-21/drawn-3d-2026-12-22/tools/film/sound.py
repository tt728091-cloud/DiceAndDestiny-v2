"""Synthesised sound: mix(dur, events) -> wav; mux(video, events, out)"""
import numpy as np,subprocess,sys,os,wave
from scipy import signal as sg
SR=44100
def env(n,a,d): t=np.arange(n)/SR; return np.minimum(1,t/max(a,1e-4))*np.exp(-t/d)
def bp(x,lo,hi,o=2): return sg.sosfilt(sg.butter(o,[lo,min(hi,SR/2-200)],'band',fs=SR,output='sos'),x)
def lp(x,f,o=2): return sg.sosfilt(sg.butter(o,f,'low',fs=SR,output='sos'),x)
def knock(r,f,d=.06,a=1,click=.4):
    n=int(SR*min(1.2,d*8)); t=np.arange(n)/SR; x=sum(g*np.sin(6.283*f*k*t+r.random()*6)*np.exp(-t/(d/(.6+.4*k))) for k,g in ((1,1),(2.71,.5),(4.9,.28),(7.3,.12)))
    return a*(x*.5+click*bp(r.standard_normal(n),900,6000)*np.exp(-t/.006))
def boom(r,a=1,f0=95,f1=31,d=.7):
    n=int(SR*2.4); t=np.arange(n)/SR; f=f1+(f0-f1)*np.exp(-t/.07); x=np.sin(6.283*np.cumsum(f)/SR)*np.exp(-t/d); return a*(np.tanh(x*1.8)+.35*lp(r.standard_normal(n),420)*np.exp(-t/.12)*2.5)
def creak(r,dur,a=.5,f=170):
    n=int(SR*dur); rate=22+26*np.interp(np.arange(n)/n,np.linspace(0,1,7),r.random(7)); ph=np.cumsum(rate)/SR; p=np.zeros(n); i=np.where(np.diff(np.floor(ph))>0)[0]; p[i]=.6+.4*r.random(len(i)); x=sum(sg.sosfilt(sg.butter(2,[ff*.93,ff*1.07],'band',fs=SR,output='sos'),p) for ff in (f,f*2.3,f*3.9,f*6.1)); t=np.linspace(0,1,n); return a*18*x*np.sin(np.pi*t)**.6
def wind(r,dur,a=.12,lo=120,hi=700):
    n=int(SR*dur); x=bp(r.standard_normal(n),lo,hi,1); m=np.interp(np.arange(n)/SR,np.arange(0,dur+2,1.3),.4+.6*r.random(len(np.arange(0,dur+2,1.3)))); return a*x*m
def drone(r,dur,a=.3,root=36.7):
    n=int(SR*dur); t=np.arange(n)/SR; x=0
    for k,g in ((1,1),(1.5,.45),(2,.5),(2.997,.18),(4.01,.1)): x=x+g*np.sin(6.283*root*k*t+.7*np.sin(.31*k*t)+r.random()*6)*(1+.35*np.sin(6.283*(.05+.03*k)*t+k))
    return a*np.tanh(x*.6)
def bow(r,dur,f,a=.12):
    n=int(SR*dur); t=np.arange(n)/SR; v=1+.0035*np.sin(6.283*4.7*t)+.003*np.interp(t,np.arange(0,dur+1,.4),r.standard_normal(len(np.arange(0,dur+1,.4)))); ph=6.283*np.cumsum(f*v)/SR; x=sum(np.sin(k*ph+k)/k**1.25 for k in range(1,9)); x=lp(x+.25*bp(r.standard_normal(n),f*2,f*7,1),1900); e=np.sin(np.pi*np.minimum(1,t/dur))**1.2; return a*x*e
def bell(r,f,a=.4,d=2.6):
    n=int(SR*5); t=np.arange(n)/SR; return a*sum(g*np.sin(6.283*f*k*t)*np.exp(-t/(d/k**.6)) for k,g in ((.5,.5),(1,1),(1.19,.55),(1.5,.3),(2.0,.45),(2.74,.25),(4.07,.15)))
def shards(r,a=.35,n=34,dur=.9):
    L=int(SR*(dur+.4)); x=np.zeros(L)
    for _ in range(n): i=int(SR*dur*r.random()**1.7); k=knock(r,2400+4200*r.random(),.006+.012*r.random(),.25+.75*r.random(),.2); x[i:i+len(k)]+=k[:L-i]
    return a*x
def dice(r,a=.5,dur=2.2,n=5):
    L=int(SR*(dur+.6)); x=np.zeros(L)
    for d in range(n):
        t=.05+.1*d; gap=.26+.1*r.random(); g=1
        while t<dur-.1 and gap>.022: 
            k=knock(r,720+900*r.random(),.02+.02*r.random(),g*(.6+.4*r.random()),.6); i=int(t*SR); k=k[:L-i]; x[i:i+len(k)]+=k; t+=gap; gap*=.74+.1*r.random(); g*=.8
    return a*x
def swoosh(r,dur=.35,a=.35,lo=300,hi=2400):
    n=int(SR*dur); return a*bp(r.standard_normal(n),lo,hi,1)*np.sin(np.pi*np.linspace(0,1,n))**2
def mix(dur,ev,out,seed=3,wet=.34):
    r=np.random.default_rng(seed); N=int(SR*dur); L=np.zeros(N+SR*4); R_=np.zeros(N+SR*4)
    F=dict(knock=knock,boom=boom,creak=creak,wind=wind,drone=drone,bow=bow,bell=bell,shards=shards,dice=dice,swoosh=swoosh)
    for e in ev:
        t,k=e[0],e[1]; kw=dict(e[2]) if len(e)>2 else {}; pan=kw.pop('pan',0); x=F[k](r,**kw); i=int(t*SR)
        if i>=N or i<0: continue
        x=x[:len(L)-i]; L[i:i+len(x)]+=x*(1-max(0,pan)*.7); R_[i:i+len(x)]+=x*(1+min(0,pan)*.7)
    n=int(SR*2.8); t=np.arange(n)/SR; o=[]
    for ch in (L,R_): ir=lp(r.standard_normal(n),3800)*np.exp(-t/.75); ir/=np.sqrt((ir**2).sum()); o.append((ch*(1-wet*.4)+wet*sg.fftconvolve(ch,ir)[:len(ch)])[:N])
    X=np.stack(o,1); X=np.tanh(X*.9/max(.4,np.percentile(np.abs(X),99.95))); fi=int(SR*.35); X[:fi]*=np.linspace(0,1,fi)[:,None]; X[-fi*2:]*=np.linspace(1,0,fi*2)[:,None]
    w=wave.open(out,'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((X*30000).astype('<i2').tobytes()); w.close()
def mux(vid,ev,out,dur=None):
    dur=dur or float(subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',vid],capture_output=True,text=True).stdout); a=out[:-4]+'.wav'; mix(dur,ev,a); subprocess.run(['ffmpeg','-y','-loglevel','error','-i',vid,'-i',a,'-c:v','copy','-c:a','aac','-b:a','160k','-shortest','-movflags','+faststart',out],check=True); os.remove(a); print(out,round(dur,1),'s')
fr=lambda f: f/24
def turn(hops=2,hollow=False,flake=True):
    e=[(0,'drone',dict(dur=15,a=.13 if not hollow else .17,root=36.7 if not hollow else 27.5)),(0,'wind',dict(dur=15,a=.2 if hollow else .13)),(.4,'bow',dict(dur=5,f=110 if not hollow else 82.4,a=.07)),(1.0,'creak',dict(dur=1.4,a=.25,f=120))]
    for i in range(hops): e+=[(fr(84+15*i),'swoosh',dict(dur=.25,a=.12)),(fr(94+15*i),'knock',dict(f=210,d=.05,a=.8)),(fr(94+15*i)+.004,'knock',dict(f=95,d=.09,a=.7))]
    e+=[(fr(118),'dice',dict(a=.75,dur=2.3)),(fr(197),'swoosh',dict(dur=.4,a=.4)),(fr(206),'boom',dict(a=.8,d=.35)),(fr(206),'knock',dict(f=330,d=.09,a=1.1)),(fr(207),'shards',dict(a=.3,n=22)),(fr(218),'knock',dict(f=200,d=.05,a=.5)),
        (fr(238),'creak',dict(dur=1.2,a=.9,f=90)),(fr(240),'bow',dict(dur=1.3,f=233 if not hollow else 155.6,a=.12)),(fr(264),'swoosh',dict(dur=.3,a=.5,lo=120,hi=1200)),(fr(268),'boom',dict(a=1.5,d=.9)),(fr(268),'knock',dict(f=140,d=.12,a=1.3)),(fr(269),'shards',dict(a=.6 if flake else .25,n=60,dur=1.3)),(fr(284),'knock',dict(f=190,d=.05,a=.5)),(fr(300),'bell',dict(f=98 if not hollow else 73.4,a=.3))]
    return e
if __name__=='__main__': mux(sys.argv[1],turn(hollow='hollow' in sys.argv[1] or 'weight' in sys.argv[1]),sys.argv[2])
