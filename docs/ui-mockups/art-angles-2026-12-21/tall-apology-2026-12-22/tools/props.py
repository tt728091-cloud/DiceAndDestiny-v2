"""stone, spine cane, tiny man, threads - shapes and pictures all taken from the drawing -> work/props.npz, work/stone.png (2048 top), work/bits.png (2048x1024: skirt strip, cane, man)"""
import time; T0=time.time(); from bk import *; from skimage.measure import marching_cubes; import fast_simplification as fs
art=np.load('work/art3.npy').astype(np.float32); D_=np.load('work/slab.npz'); rim=D_['rim']; U=2.1; n=2048; BOT=D_['bot']; out={}
# ---- stone top
xx,zz=np.meshgrid((np.arange(n)+.5)/n*U-U/2,(np.arange(n)+.5)/n*U-U/2); uv,_=proj(np.stack([xx,0*xx,zz],-1)); flat=samp(art,uv*3); ins=D_['ins']
occ=Image.new('L',(1024,1280)); d=ImageDraw.Draw(occ); d.polygon([(225,1000),(212,1035),(200,1056),(250,1066),(330,1062),(372,1052),(415,1040),(470,1040),(522,1036),(520,1000)],fill=255); d.rectangle((408,1034,449,1113),fill=255); d.polygon([(514,900),(545,900),(545,1085),(546,1098),(518,1098),(518,1085)],fill=255); d.polygon([(575,1062),(575,1036),(640,1010),(690,960),(740,960),(742,1040),(680,1050),(620,1064)],fill=255); d.polygon([(745,1090),(745,1070),(790,1030),(790,950),(862,950),(862,1010),(840,1080),(830,1094),(760,1094)],fill=255)
oc=samp(cv2.GaussianBlur((np.asarray(occ)>0).astype(np.float32),(0,0),1.2),uv); kn=ins&(oc<.05); sst=lambda x,a,b:(lambda s:s*s*(3-2*s))(np.clip((x-a)/(b-a),0,1))
q=nd.distance_transform_edt(kn)/n*U; w0=sst(q,.0,.03)*np.maximum(sst(zz,-.32,-.08),(xx<-.55)*sst(zz,-.5,-.35))
r180=flat[::-1,::-1]; k180=kn[::-1,::-1]&ins; k180&=zz<.15; w180=sst(nd.distance_transform_edt(k180)/n*U,0,.03)*sst(-zz,-.1,.15)
mx=flat[:,::-1]; kmx=kn[:,::-1]&ins; wmx=sst(nd.distance_transform_edt(kmx)/n*U,0,.03)*sst(zz,-.1,.15)
SH=int(.115/U*n); sl=np.roll(flat,SH,1); ks=np.roll(kn,SH,1)&ins; ws=sst(nd.distance_transform_edt(ks)/n*U,0,.02)*sst(zz,-.2,.0); sl2=np.roll(flat,-SH,1); ks2=np.roll(kn,-SH,1)&ins; ws2=sst(nd.distance_transform_edt(ks2)/n*U,0,.02)*sst(zz,-.2,.0)
# turned copies for what is still missing
TR=[]
for q_,ax_ in ((180,-zz),(150,-zz),(210,-zz),(125,-zz),(235,-zz),(90,xx),(270,-xx),(60,xx),(300,-xx)):
    M_=cv2.getRotationMatrix2D((n/2-.5,n/2-.5),q_,1.09); fr=cv2.warpAffine(flat,M_,(n,n),flags=cv2.INTER_LINEAR); kr=(cv2.warpAffine((kn&(zz>-.15)).astype(np.uint8),M_,(n,n))>0)&ins; TR.append((fr,sst(nd.distance_transform_edt(kr)/n*U,0,.03)))
rem=np.ones((n,n)); ac=np.zeros((n,n,3)); tt=0
for im,w in ((flat,w0),(sl2,ws2),(sl,ws),*TR,(r180,w180),(mx,wmx)): a=np.minimum(w,1)*rem; ac+=im*a[...,None]; tt=tt+a; rem=rem*(1-np.minimum(w,1))
top=ac/np.maximum(tt,1e-4)[...,None]; ho=(tt<.2)&ins; print('stone still empty',ho.sum()/ins.sum()); iv=nd.distance_transform_edt(tt<.2,return_distances=False,return_indices=True); top=top[iv[0],iv[1]]
# broad light of the drawing: pale in front, dark behind and under the creature
sh=lambda x,z,rx,rz:np.exp(-(((xx-x)/rx)**2+((zz-z)/rz)**2)); lum=.62+.38*sst(zz,-.35,.35); lum*=1-.55*sh(.30,-.17,.20,.12)-.55*sh(.60,.12,.16,.22)-.35*sh(.45,-.05,.45,.25); lum*=1-.6*sh(-.39,.24,.26,.22); lum=np.where(w0>.5,1,lum); lum=cv2.GaussianBlur(lum.astype(np.float32),(0,0),14); lum=lum*(1-w0)+w0; top=top*lum[...,None]; iv=nd.distance_transform_edt(~ins,return_distances=False,return_indices=True); top=top[iv[0],iv[1]]; Image.fromarray(np.clip(top,0,255).astype(np.uint8)).save('work/stone.png')
ang=np.arctan2(rim[:,0],rim[:,1]); o=np.argsort(ang); R0=rim[o]; A0=ang[o]; m=96; an=np.linspace(-np.pi,np.pi,m,endpoint=False); rr=np.interp(an,np.r_[A0[-1]-2*np.pi,A0,A0[0]+2*np.pi],np.hypot(*np.r_[R0[-1:],R0,R0[:1]].T)); ring=np.stack([rr*np.sin(an),0*an,rr*np.cos(an)],1)
rows=np.array([0,.25,.55,.85]); tv=[np.array([0,0,0.])[None]]+[ring*[r,1,r] for r in rows[1:]]+[ring]; tv=np.concatenate(tv); tf=[(0,1+i,1+(i+1)%m) for i in range(m)]
for k in range(3): tf+=[t for i in range(m) for a,b in [(1+k*m+i,1+k*m+(i+1)%m)] for t in ((a,a+m,b),(b,a+m,b+m))]
out['top_v']=tv; out['top_f']=np.array(tf); out['top_uv']=(tv[:,[0,2]]+U/2)/U
# ---- skirt: unrolled strip; front from the drawing, the rest folded from it
pr,dz=proj(ring); frontb=np.interp(pr[:,0],BOT[:,0],BOT[:,1]); dep=lambda i:(np.maximum(frontb[i]-pr[i,1],14)/FX*dz[i]); ok=np.cos(an)>.2; L=np.radians(66); fold=lambda a:np.where(abs(a)<=L,a,np.where(abs(a)<=np.pi-L,np.sign(a)*(np.pi*0+2*L-abs(a)),a-np.sign(a)*np.pi)); fold2=lambda a:np.clip(fold(np.where((abs(a)>L)&(abs(a)<=np.pi-L),np.sign(a)*(L+(abs(a)-L)*.9),a)),-L,L)
Wd,Hh=4096,256; pa=(np.arange(Wd)+.5)/Wd*2*np.pi-np.pi; fa=fold2(pa); rx=np.interp(fa,an,ring[:,0]); rz=np.interp(fa,an,ring[:,2]); p0,_=proj(np.stack([rx,0*rx,rz],1)); bv=np.interp(p0[:,0],BOT[:,0],BOT[:,1]); tq=(np.arange(Hh)+.5)/Hh; su=np.repeat(p0[None,:,0],Hh,0); sv=p0[None,:,1]-1.5+(bv-p0[:,1]+3)[None]*tq[:,None]; strip=samp(art,np.stack([su,sv],-1)*3)
dh=np.interp(an,pa,(bv-p0[:,1])/450.); inn=.985-.03*np.random.default_rng(2).random(m); bt=ring*[1,0,1]*inn[:,None]+np.array([0,-1,0])*dh[:,None]; hub=np.array([[0,-.16,0.]]); mid=bt*[.6,1,.6]-np.array([0,.035,0]); m1=m+1; I=np.r_[np.arange(m),0]; s_uv=lambda t:np.stack([np.arange(m1)/m+.0,np.full(m1,t)],1)
kv=np.concatenate([ring[I],bt[I],mid[I],hub]); kuv=np.concatenate([s_uv(.004),s_uv(.24),s_uv(.10),[[.5,.02]]]); kuv[:,1]=np.r_[np.full(m1,.004),np.full(m1,.246),np.full(m1,.1),.02]; kd=np.r_[np.ones(m1),np.ones(m1)*.92,np.ones(m1)*.22,.10]; kf=[]
for i in range(m): kf+=[(i,m1+i,i+1),(i+1,m1+i,m1+i+1),(m1+i,2*m1+i,m1+i+1),(m1+i+1,2*m1+i,2*m1+i+1),(2*m1+i,3*m1,2*m1+i+1)]
out['skirt_v'],out['skirt_f'],out['skirt_uv'],out['skirt_d']=kv,np.array(kf),kuv,kd
# ---- cane
v0,v1=583,1109; vs=np.arange(v0,v1,1/3.); g=art.mean(2); cx=np.interp(vs,[583,735,800,900,1000,1108],[521,524,525.5,527.5,530,533]); lh=[];rh=[]
for v,c in zip(vs,cx):
    row=g[int(v*3),int((c-16)*3):int((c+16)*3)]; on=np.where(row>46)[0]/3-16; on=on[(abs(on)<15.5)]; lh.append(-on.min() if len(on) else 5); rh.append(on.max() if len(on) else 5)
lh,rh=np.array(lh),np.array(rh); per=lambda a:np.where((vs<795),np.interp(800+(vs-800)%180,vs,a),a); lh,rh=per(lh),per(rh); lh=np.where(vs>1006,np.interp(vs,[1006,1035,1090,1109],[8.5,8.5,8,13]),lh); rh=np.where(vs>1006,np.interp(vs,[1006,1035,1090,1109],[9,8.5,9,15]),rh); K=176; vk=np.linspace(v0,v1-.6,K); wl=lambda a,f:np.array([f(a[(vs>=x-1.6)&(vs<=x+1.6)]) for x in vk]); lk=np.clip(wl(lh,np.median),4.5,14.5)+1.6; rk=np.clip(wl(rh,np.median),4.5,14.5)+1.6; ck=np.interp(vk,vs,cx)
gb=ground(np.array([533.,1106.])); zc=np.interp(vk,[583,1108],[.53,gb[2]]); print('cane foot',gb.round(3)); dk=D-0; cv=[];cuv=[]; ps=np.arange(8)*np.pi/4; roll=lambda a,k:np.roll(a,k)
for i in range(K):
    c3=unproj(np.array([ck[i],vk[i]]),1.); r=ray(np.array([ck[i],vk[i]])); t=(zc[i]-C[2])/r[2]; c3=C+r*t; s=t/FX; ii=(i+4)%K; hx=[(rk[i] if np.cos(a)>=0 else lk[i])*np.cos(a) for a in ps]; hz=[(rk[ii] if np.sin(a)>=0 else lk[ii])*np.sin(a)*.92 for a in ps]
    for j,a in enumerate(ps): cv.append(c3+np.array([hx[j]*s,0,hz[j]*s]))
cv=np.array(cv); cf=[]; 
for i in range(K-1):
    for j in range(8): a,b=i*8+j,i*8+(j+1)%8; cf+=[(a,b,a+8),(b,b+8,a+8)]
cf+=[(0,j+1,j) for j in range(1,7)]
# picture of the cane straightened: 160 wide, rows = K*? ; behind the hand borrowed from below
ch,cw=1536,128; vv=np.linspace(v0,v1-.6,ch); uu=np.linspace(-16,16,cw); src=np.where((vv>740)&(vv<782),vv+108,vv); cpic=samp(art,np.stack([np.repeat((np.interp(src,vs,cx))[:,None]+0,cw,1)+uu[None],np.repeat(src[:,None],cw,1)],-1)*3)
# front quarter and side quarter use the same picture (u across the face); corners split so every face gets a full view
fv=[];fu=[];ff=[]
for q_ in range(4):
    base=len(fv)
    for i in range(K):
        for e in range(3):
            j=(q_*2+1+e)%8; p=cv[i*8+j]; c3=cv[i*8:i*8+8].mean(0); fv.append(p); ax=[0,1,0,1][q_]; half=[-1,0,1][e]; sg=[-1,1,1,-1][q_]; w=(rk if half*sg>0 else lk)[i]*(.75 if e!=1 else 0); fu.append((half*sg*w,(i+.5)/K))
    for i in range(K-1):
        for e in range(2): a=base+i*3+e; ff+=[(a,a+1,a+3),(a+1,a+4,a+3)]
fv,fu,ff=np.array(fv),np.array(fu,float),np.array(ff); nn=fnorm(fv,ff); mid_=fv[ff].mean(1); axis=np.array([np.interp(mid_[:,1],cv.reshape(K,8,3).mean(1)[::-1,1],cv.reshape(K,8,3).mean(1)[::-1,k]) for k in range(3)]).T
if ((mid_-axis)*nn).sum()<0: ff=ff[:,::-1]
# outer silhouette corners need the full width in the front picture
out['cane_v'],out['cane_f'],out['cane_xy']=fv,ff,fu
# ---- one picture for the small things: 2048 x 1024
bits=np.zeros((1024,4096,4),np.float32); bits[...,3]=255; bits[:256,:,:3]=strip; cb=cv2.resize(cpic,(128,768),interpolation=cv2.INTER_AREA); bits[256:1024,0:128,:3]=cb; lm=cv2.GaussianBlur(cb.mean(2).astype(np.float32),(0,0),1.0); uu_=(np.arange(128)+.5)/128*32-16; vv_=v0+(np.arange(768)+.5)/768*(v1-v0); al=np.clip((lm-26)/14+.5,0,1); al=np.maximum(al,np.clip((6.5-abs(uu_))/1.5,0,1)[None]); lr=np.interp(vv_,vk,lk)[:,None]; rr_=np.interp(vv_,vk,rk)[:,None]; al=np.where((uu_[None]>-lr-.6)&(uu_[None]<rr_+.6),al,0); al=np.where(((vv_>740)&(vv_<782))[:,None],((uu_>-7)&(uu_<.5))[None]*1.,al); al=np.where(((vv_>690)&(vv_<800))[:,None],al*((uu_>-12)&(uu_<9.5))[None],al); al=np.where((vv_<606)[:,None],al*((uu_>-6)&(uu_<6.5))[None],al); al=np.where((vv_>1006)[:,None],np.clip((np.interp(vv_,[1006,1090,1109],[9.2,9.,15.])[:,None]+np.random.default_rng(3).normal(0,1.2,(768,1))-abs(uu_)[None])/1.2+.5,0,1),al); bits[256:1024,0:128,3]=al*255; ks_=np.linspace(0,K-1,45).round().astype(int); ax_=cv.reshape(K,8,3).mean(1)[ks_]; bv_=np.repeat(ax_,2,0); buv=np.stack([np.tile([0.,128/4096],45),np.repeat((256+(ks_+.5)/K*768)/1024,2)],1); i_=2*np.arange(44); out['rod_v'],out['rod_uv'],out['rod_f']=bv_,buv,np.stack([np.stack([i_,i_+1,i_+2],1),np.stack([i_+1,i_+3,i_+2],1)],1).reshape(-1,3); out['cane_uv']=np.stack([(64+fu[:,0]/16*64)/4096,(256+fu[:,1]*768)/1024],1); Image.fromarray(np.clip(bits,0,255).astype(np.uint8)).save('work/bits.png'); np.savez('work/props.npz',**out); print({k:len(out[k]) for k in out if k.endswith('_f')},round(time.time()-T0,1))
