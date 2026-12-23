"""tidy skin, then joints: where they are on the shape and where the drawing wants them"""
import sys,json,time; sys.path.insert(0,'tools'); from cam import *; from ras import *; import trimesh; from trimesh.ray.ray_pyembree import RayMeshIntersector as RI
T0=time.time(); d=np.load('work/body_rm.npz'); v,f=d['v'],d['f']; m=trimesh.Trimesh(v,f,process=False); v,f=np.asarray(m.vertices),np.asarray(m.faces); print('skin',len(v),len(f),round(time.time()-T0,1)); np.savez('work/body1.npz',v=v,f=f)
R=RI(m)
def hits(uv):
    r=ray(np.array(uv,float)); p,_,_=R.intersects_location([C],[r/np.linalg.norm(r)],multiple_hits=True); return np.sort((p-C)@FW)
J=dict( # name: (pixel on the shape, layer [0 near,1 far], pixel in the drawing)
 pelvis=((745,455),0,(748,452)),waist=((705,345),0,(703,345)),chest=((580,260),0,(580,258)),neck=((410,265),0,(410,262)),skull=((335,350),0,(342,350)),headend=((280,520),0,(296,528)),
 shN=((473,262),0,(484,262)),elN=((645,458),0,(655,444)),wrN=((513,532),0,(507,554)),knN_=((453,603),0,(467,599)),tipN=((450,650),0,(461,655)),
 shF=((425,335),1,(428,333)),elF=((545,480),1,(545,485)),wrF=((478,662),0,(496,692)),knF_=((507,727),0,(504,748)),tipF=((540,757),0,(524,778)),
 hipN=((773,480),0,(776,480)),kneeN=((659,727),0,(667,715)),ankN=((812,960),0,(812,935)),toeN=((777,1118),0,(793,1078)),
 hipF=((650,540),1,(652,535)),kneeF=((550,740),0,(563,742)),ankF=((660,960),0,(674,950)),toeF=((565,1078),0,(588,1052)))
out={}
for k,(a,l,b) in J.items(): h=hits(a); print(k,a,'hits',h.round(3)); out[k]=dict(m=a,o=b,layer=l,h=h.tolist())
json.dump(out,open('work/j_hits.json','w'))
