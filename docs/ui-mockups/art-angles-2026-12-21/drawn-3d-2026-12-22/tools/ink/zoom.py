from k import *
a=np.asarray(Image.open(os.path.dirname(R)+'/gd5/m/regent_ink.png')); N=a.shape[0]; D=np.load(W+'regent_tex.npz'); m=D['m']; tr=D['tr']; tp=D['tp']; im=np.full((N,N,3),np.nan,np.float32); im[m]=tp; dx=np.linalg.norm(im[:,1:]-im[:,:-1],axis=2); rg=np.full((N,N),-1); rg[m]=tr
for r in(0,6,8,12): q=dx[(rg[:,1:]==r)&(rg[:,:-1]==r)]; print(r,'mm per texel',np.nanmedian(q)*1000)
h=np.array([[(rg[y:y+400,x:x+400]==0).mean() for x in range(0,N-400,100)] for y in range(0,N-400,100)]); y,x=np.unravel_index(h.argmax(),h.shape); y*=100;x*=100; print(x,y,h.max())
c=a[y:y+400,x:x+400]; T=c[...,0]/255*1.25; out=[np.clip((T-.5)*4+.5,0,1),(T>.7).astype(float)]
Image.fromarray((np.concatenate(out,1)*255).astype(np.uint8)).resize((2000,1000),Image.NEAREST).save(R+'/shot/z.png')
