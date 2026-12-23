import sys,importlib; sys.path.insert(0,'tools')
from stage import *
A=importlib.import_module(sys.argv[1]).A
from concurrent.futures import ThreadPoolExecutor as T
list(T(3).map(lambda i: render('st_'+i,**cfg(A[i])),[k for k in A if any(k.startswith(z) for z in sys.argv[2:])]))
