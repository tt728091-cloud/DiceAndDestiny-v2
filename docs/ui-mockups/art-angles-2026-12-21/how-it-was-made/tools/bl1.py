import json,subprocess,sys,os
S=os.getcwd()
f=lambda n,x,y,h,**k: dict(cut=f'cut/{n}.png',dep=f'depth/{n}.png',pos=[x,y],height=h,**k)
cfg=dict(root=S,out='bl/test1.png',res=[1280,720],samples=48,figures=[f('k1-cairn-blood',7,3.6,2.9),f('k4-pipjaw',2.5,3.9,1.2,)],blue=[[1,3],[2,3],[3,3],[2,2],[2,4],[3,4],[1,4]],red=[[5,3],[5,2],[5,4]])
json.dump(cfg,open('bl/test1.json','w')); subprocess.run(['/Applications/Blender.app/Contents/MacOS/Blender','-b','-P','tools/bl_scene.py','--','bl/test1.json'])
