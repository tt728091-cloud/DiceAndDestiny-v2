import sys; sys.path.insert(0,'tools')
from stage import *; import st2
ks=[k for k in st2.A if 'hollow' in k]
list(T(3).map(lambda i: render('st_'+i,**cfg(st2.A[i])),ks)); add(7,'klein','t-hollow-dark','cand/stage',[job(i,st2.A[i],5150+n) for n,i in enumerate(ks)])
