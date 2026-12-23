import sys; sys.path.insert(0,'tools')
from stage import *
# same fight, five cameras: for the 2.5D camera decision
M=dict(mon=('reef',5.6,2.6,3.0),heroes=[('wanderer',3.5,4.5),('ashwidow',7.5,5.5)],props=[('bell',1.2,1.4,1.4),('dice-stack',9.0,1.6,1.5)],floor='t3-peatwood',env='a drowned harbour at night, broken ship masts, wet black rocks with green moss, dark sea foam lapping at the table edge, sickly green sky')
A={f'k{i}-cam-{c}':dict(M,cam=c,**x) for i,(c,x) in enumerate([('low',{}),('tac',{}),('high',{}),('iso',{}),('low',dict(pitch=9,yaw=0,far=-3,look=(0,0,1.35)))],1)}
A['k5-cam-side']=A.pop('k5-cam-low')
if __name__=='__main__': run(A,8,'s-cameras',seed=5200)
