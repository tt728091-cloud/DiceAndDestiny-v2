import json,glob,re,os,numpy as np
from PIL import Image,ImageDraw
from scipy import ndimage as nd
S=os.getcwd()
# blackwood: the wolf from its own flat battle
a=Image.open('art/03-blackwood-4-flat.png').convert('RGB'); g=np.asarray(a.convert('L')); m=Image.new('L',a.size,0); ImageDraw.Draw(m).polygon([(880,160),(960,70),(1040,60),(1200,110),(1330,260),(1360,560),(1330,770),(980,770),(1000,560),(960,330)],fill=255)
al=(nd.binary_closing(g<140,iterations=5)&(np.asarray(m)>0)); lab,k=nd.label(al); sz=nd.sum(al,lab,range(1,k+1)); al=nd.binary_fill_holes(lab==1+int(np.argmax(sz)))
c=Image.fromarray(np.dstack([np.asarray(a),(al*255).astype(np.uint8)])); c=c.crop(c.getchannel('A').getbbox()); H,W=864,1536; s=.6*H/c.height; c=c.resize((round(c.width*s),round(c.height*s)),Image.LANCZOS)
b=Image.open('refs/_board_plain.png').convert('RGB'); d=ImageDraw.Draw(b); cx,by=round(W*479/764),round(H*262/430); d.ellipse([cx-c.width*.42,by-H*.035,cx+c.width*.42,by+H*.03],fill=(70,62,54)); b.paste(c,(cx-c.width//2,by-c.height+4),c); px,py=round(W*260/764),round(H*225/430); d.ellipse([px-W*.016,py-H*.05,px+W*.016,py+H*.05],fill=(230,226,216)); d.ellipse([px-W*.012,py-H*.095,px+W*.004,py-H*.06],fill=(230,226,216)); b.save('refs/grid/03-blackwood.png')
def new(j):
    i=j['id'][:-7]; p=j['prompt']; style=re.search(r'Art style, taken from image 2: (.*?) The floor becomes',p,re.S).group(1); rest=p[p.index('The floor becomes'):]; rest=re.sub(r' Replace the large dark egg shape with.*?looming\.',' The big monster stands on the board, solid and heavy, with one soft shadow under it.',rest)
    j=dict(j); j['refs']=[f'{S}/refs/grid/{i}.png',f'{S}/art/{i}-1-new.png']; j['seed']+=7
    j['prompt']=f'Image 1 is a rough paste-up of a tactical game board seen from high above. Repaint it as one finished picture of 2.5D dark fantasy tactics game art. Keep the camera angle, the board outline, every square tile and grid line, and the big monster exactly as they are in image 1: the same monster, the same shape, the same size, the same place. Art style, taken from image 2: {style} {rest}'
    return j
redo=[]
for f in sorted(glob.glob('q/08-klein-qa-mz-angle-scenes-*.json')):
    q=json.load(open(f))
    if f.endswith('-1.json'): redo=[new(j) for j in q['jobs'] if j['id'].endswith('5-grid')]; continue
    q['jobs']=[new(j) if j['id'].endswith('5-grid') else j for j in q['jobs']]; json.dump(q,open(f,'w'))
json.dump(dict(out='cand/grid',jobs=redo),open('q/08-klein-qa-mz0-grid-redo.json','w')); print(len(redo)); print(redo[0]['prompt'])
