import sys,json,subprocess; sys.path.insert(0,'tools')
from turn import c
c={**c,'video':False,'out':'bl/dbg.png','frame_no':int(sys.argv[1]),'res':[960,540],'samples':12,'root':__import__('os').getcwd()}; json.dump(c,open('bl/dbg.json','w'))
print([l for l in subprocess.run(['/Applications/Blender.app/Contents/MacOS/Blender','-b','-P','tools/bl_scene.py','--','bl/dbg.json'],capture_output=True,text=True,stdin=subprocess.DEVNULL).stdout.splitlines() if 'DICE' in l or 'Error' in l])
