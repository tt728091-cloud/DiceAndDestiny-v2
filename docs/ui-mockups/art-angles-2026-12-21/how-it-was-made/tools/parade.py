"""parade.py clips|probe|join : slow push toward every monster -> out/video/face-to-face.mp4"""
import sys,os,subprocess,glob; sys.path.insert(0,'tools')
from eye import *
N=60
ORDER=[('cairn','Cairnknuckle'),('preacher','The Rules-Preacher'),('oven','The Oven Saint'),('reef','Reef Breaker'),('missing','The Missing Piece'),('belltree','The Bell Tree'),('domino','Domino Serpent'),('king','The Unfinished King'),('marbletoad','Marble Toad'),('longcase','Longcase'),('ambush','Four on the road'),('warden','Blade Warden'),('thetable','Out of the box'),('heron','Gallows Heron'),('rook',"The Rook’s Tower"),('collector','The Collector'),('hand','The Hand'),('mourning','The Mourning Pillar'),('guest','The Long Guest'),('midwife','The Midwife'),('burden','The Burden'),('moontick','The Moon Tick')]
def cfg(n,i,**x):
    c=Z[n](); _,az,el,d,l=c['camera'][0]; s=1 if i%2 else -1; deep=c.get('cols')==12
    a0,a1=(az-3.5*s,az+2.5*s); d0,d1=(d*1.06,d*.93) if not deep else (d*1.04,d*.94)
    c['camera']=[[1,a0,el+1.2,d0,l],[N,a1,el,d1,[l[0],l[1],l[2]+.05]]]; figs=[dict(f_) for f_ in c['figures']]
    k=next(j for j,f_ in enumerate(figs) if f_['cut'].endswith('hand-open.png')) if n=='hand' else 0; z=(figs[k].get('anim') or [[1,[0,0,0]]])[0][1][2]
    if n=='hand': figs[k]['anim']=[[1,[0,0,z+1.0]],[N,[0,0,z-.35]]]
    else:
        figs[k]['anim']=[[1,[0,0,z],[-.8,0,-1.2]],[N//2,[0,-.05,z],[1.8,0,.6]],[N,[0,.03,z],[-.6,0,1.4]]]
        if n in('ambush','thetable'):
            for j in(1,2,3): 
                if j<len(figs) and not figs[j].get('sink'): figs[j]['anim']=[[1,[0,0,0],[1.2,0,1]],[N//2,[0,-.04,0],[-.8,0,-1]],[N,[0,0,0],[1.5,0,.4]]]
    c.update(figures=figs,res=[1280,720],samples=32,video=True,range=[1,N],hl=[]); c.pop('frame_no',None); c.update(x); return c
if __name__=='__main__':
    m=sys.argv[1]
    if m=='probe': list(T(3).map(lambda a: render(f'parp_{a[1][0]}',**cfg(a[1][0],a[0],step=29,res=[480,270],samples=12)),enumerate(ORDER)))
    if m=='clips': list(T(2).map(lambda a: None if len(glob.glob(f'bl/par_{a[1][0]}/f_*.png'))>=N else render(f'par_{a[1][0]}',**cfg(a[1][0],a[0])),enumerate(ORDER)))
    if m in('join','clips'):
        import cv2,numpy as np; from trailer import caption
        o='out/video/face-to-face.mp4'; p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','bgr24','-s','1280x720','-r','24','-i','-','-c:v','libx264','-crf','17','-preset','slow','-pix_fmt','yuv420p','-movflags','+faststart',o],stdin=subprocess.PIPE)
        have=[(n,t) for n,t in ORDER if len(glob.glob(f'bl/par_{n}/f_*.png'))>=N-1]
        for i,(n,t) in enumerate(have):
            F=sorted(glob.glob(f'bl/par_{n}/f_*.png'))
            for j,x in enumerate(F):
                a=cv2.imread(x).astype(np.float32); a=(np.clip(a/255,0,1)**.86*1.05).clip(0,1)*255
                k=min(1,j/7,(len(F)-1-j)/5)
                if i==0: a*=min(1,j/14)
                if i==len(have)-1: a*=min(1,(len(F)-1-j)/16)
                if n=='mourning' or n=='hand': a*=min(1,(j if n=='mourning' else len(F)-1-j)/9)
                caption(a,t,max(0,k)); p.stdin.write(a.clip(0,255).astype(np.uint8).tobytes())
        p.stdin.close(); p.wait(); print(o,len(have),'scenes')
