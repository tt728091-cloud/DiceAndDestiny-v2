# the cloth is 9 % lighter left of the join at x=2280: carry that lightness on to the right and let it fade out slowly
import numpy as np
p='cradle/big.npy'; a=np.load(p); x=np.arange(a.shape[1],dtype=np.float32); y=np.arange(a.shape[0],dtype=np.float32)
g=np.where(x<2280,0,np.exp(-np.clip(x-2280,0,None)/420.)); r=np.clip((x-2262)/40,0,1); g=np.where(x<2302,r*np.exp(0),g)*.092
v=np.clip((1500-y)/200,0,1); np.save(p,(a*(1+v[:,None]*g[None])).clip(0,255).astype(np.float32))
