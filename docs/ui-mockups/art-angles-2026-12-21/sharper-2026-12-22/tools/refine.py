"""refine.py model front-picture yaw pitch tag "what it is" : photograph the model, redraw sharply, paint back. step=shoot|paint"""
import sys,subprocess,re,json,os
S=os.getcwd(); step=sys.argv[1]
if step=='shoot':
    jobs=[]
    for a in sys.argv[2:]:
        m,pic,yaw,pit,what=a.split('|'); tag=f"{m}_{int(float(yaw))}_{int(float(pit))}"
        t=subprocess.run(['/Applications/Blender.app/Contents/MacOS/Blender','-b','-P','tools/viewrender.py','--',f'{S}/t3d/out/{m}.glb',f'{S}/ref/{tag}.png',yaw,pit],capture_output=True,text=True).stdout; c=re.search(r'CAM (.*)',t).group(1).split(); json.dump(dict(cam=','.join(c),model=m),open(f'ref/{tag}.json','w'))
        side='from behind, back of the figure to the camera' if abs(float(yaw))>120 else 'from the front and above'
        jobs.append(dict(id=tag+'_r',w=1536,h=1536,seed=5,refs=[f'{S}/ref/{tag}.png',f'{S}/{pic}'],prompt=f"The first image is a rough 3D render of a miniature seen {side}: {what}. The second image shows the finished miniature sculpture from the front. Redraw the first image as the finished sculpture. Keep exactly the same camera angle, outline, pose, size and position in the frame as the first image, every edge in the same place. Use the materials, colours and level of detail of the second image: crisp carved folds, leather grain, worn edges, fine paint strokes, tiny scratches. Even soft light, no hard shadows. Razor sharp from front to back. Plain light grey background, no base, no text.")); print(tag)
    json.dump(jobs,open('jobs/refine.json','w'))
if step=='paint':
    from PIL import Image
    for a in sys.argv[2:]:
        tag,out,*opt=a.split('|'); m=json.load(open(f'ref/{tag}.json')); n='r-'+tag
        subprocess.run(['venv/bin/python','tools/prep.py',f'{n}=ref/{tag}_r.png'],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL); 
        if 'nokey' not in opt: subprocess.run(['venv/bin/python','tools/key.py',f'{n}=ref/{tag}_r.png'],stdout=subprocess.DEVNULL)
        im=Image.open(f'fig/{n}.png').convert('RGBA'); bg=Image.new('RGBA',im.size,(0,0,0,255)); bg.alpha_composite(im); bg.convert('RGB').save(f'ref/{tag}_k.png')
        src=opt[0] if opt and opt[0].endswith('.glb') else f"t3d/out/{m['model']}.glb"
        t=subprocess.run(['venv/bin/python','tools/paint3d.py',src,f'ref/{tag}_k.png',f't3d/out/{out}.glb','4096','cam='+m['cam']]+[o for o in opt if o=='over'],capture_output=True,text=True); print('\n'.join([l for l in (t.stdout+t.stderr).splitlines() if re.search(r'given|agree|painted|Error|line \d+,',l)]))
