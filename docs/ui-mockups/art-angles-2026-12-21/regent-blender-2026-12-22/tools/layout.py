"""Which light mesh lives where in which texture. rect = x, y, size"""
SETS=dict(
 flesh=dict(skin=(0,0,1.)),
 gore=dict(meat=(0,0,.66),bones=(.662,0,.336),head=(.662,.338,.32),teeth=(0,.662,.336),claws=(.338,.662,.32),eyes=(.662,.662,.30)),
 metal=dict(crown=(0,0,.62),bowl=(.622,0,.377)),
 orn=dict(cuff=(0,0,.33),link=(.34,0,.15),wA=(.5,0,.33),wB=(0,.34,.32),wC=(.33,.34,.32),wD=(.66,.34,.33),barn0=(0,.67,.32),barn1=(.33,.67,.32),barn2=(.66,.67,.32)),
 roots=dict(roots=(0,0,1.)),
 cloth=dict(cape=None,gown=None))
EXT=dict(skin=.0035,meat=.003,eyes=.0015,bones=.003,head=.003,teeth=.0018,claws=.0015,crown=.0025,bowl=.003,cuff=.0016,link=.0012,wA=.0022,wB=.0022,wC=.0018,wD=.0020,barn0=.09,barn1=.09,barn2=.09,roots=.0055,cape=.0035,gown=.0035)
NEED=dict(flesh=('skin','meat','teeth','claws','cape','gown','crown','bowl'),gore=('skin','meat','bones','head','teeth','claws','eyes','cape','gown','crown'),metal=('crown','bowl','skin','head','cape'),orn=(),roots=('roots','skin','cape','gown'),cloth=('cape','gown','skin','roots'))
