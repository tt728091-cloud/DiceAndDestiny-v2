from k import *; L=np.load(W+'regent_light.npz'); v,t,uv,r=L['v'],L['t'],L['uv'],L['r'][L['t'][:,0]]; a=np.linalg.norm(np.cross(v[t[:,1]]-v[t[:,0]],v[t[:,2]]-v[t[:,0]]),axis=1)/2; e,f=uv[:,1]-uv[:,0],uv[:,2]-uv[:,0]; u=np.abs(e[:,0]*f[:,1]-e[:,1]*f[:,0])/2
n=['skin','meat','eyes','bone','teeth','claws','crown','bowl','roots','brass','orb','water','cape','gown','hair','kelp','chain']
for i in range(17): m=r==i; print(n[i],'area %.2f m2  sheet %.4f  mm/texel@2048 %.2f'%(a[m].sum(),u[m].sum(),1000*np.sqrt(a[m].sum()/max(u[m].sum(),1e-9))/2048))
