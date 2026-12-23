import sys; sys.path.insert(0,'tools')
from bl_set import *
from concurrent.futures import ThreadPoolExecutor as T
c={**W,**SC['shore'],'res':[1280,720]}
jobs=[('ev1',{**c,'engine':'EEVEE','samples':24}),('ev2',{**c,'engine':'EEVEE','samples':24,'video':True,'camera':[[1,-16,30,17,[0,0,.7]],[8,16,30,17,[0,0,.7]]]})]
list(T(2).map(lambda j: render(j[0],**j[1]),jobs))
