"""The drawing's own camera. World: x right, y up, z towards the viewer, 0 = middle of the stone top. 450 drawing pixels = 1."""
import numpy as np
PIT=np.radians(2.5); D=9.; FX=4050.; CX,CY=512.,640.; h=.9565; c,s=np.cos(PIT),np.sin(PIT); T=np.array([0,h,0.]); C=T+D*np.array([0,s,c]); FW=np.array([0,-s,-c]); UPV=np.array([0,c,-s])
def proj(X):
    q=np.asarray(X,float)-C; d=q@FW; return np.stack([CX+FX*q[...,0]/d,CY-FX*(q@UPV)/d],-1),d
def ray(uv): uv=np.asarray(uv,float); r=FW+np.stack([(uv[...,0]-CX)/FX],-1)*np.array([1,0,0.])-((uv[...,1]-CY)/FX)[...,None]*UPV; return r   # depth 1 along FW
def unproj(uv,d): return C+ray(uv)*np.asarray(d)[...,None]
def ground(uv,y=0.): r=ray(uv); return C+r*((y-C[1])/r[...,1])[...,None]
class Cam:
    """any other camera round the creature; yaw 0 pitch 2.5 = the drawing's own"""
    def __init__(s,yaw,pitch=2.5,T=(0,.9565,0),D=9.,fx=4050.,cx=512.,cy=640.):
        y,p=np.radians(yaw),np.radians(pitch); s.T=np.array(T,float); b=np.array([np.sin(y)*np.cos(p),np.sin(p),np.cos(y)*np.cos(p)]); s.C=s.T+D*b; s.F=-b; s.R=np.array([np.cos(y),0,-np.sin(y)]); s.U=np.cross(s.R,s.F); s.fx,s.cx,s.cy=fx,cx,cy
    def proj(s,X): q=np.asarray(X,float)-s.C; d=q@s.F; return np.stack([s.cx+s.fx*(q@s.R)/d,s.cy-s.fx*(q@s.U)/d],-1),d
if __name__=='__main__':
    print('cam',C,'fov',np.degrees(2*np.arctan(640/FX))); print(proj(np.zeros(3)))
    for n,p in dict(left=(78,1066),right=(943,1063),front=(501,1135),back=(564,1016),neartoe=(790,1085),nearheel=(840,1010),fartoe=(590,1055),farheel=(715,1032),cane=(533,1108),man=(428,1106)).items(): print(n,ground(p).round(3))
