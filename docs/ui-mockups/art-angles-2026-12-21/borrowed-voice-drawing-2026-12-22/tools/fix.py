import json,os,numpy as np,cv2; from PIL import Image; D=os.environ['O']+'/bw/'; s=4728/1400
G=np.asarray(Image.open(D+'grey.png')).astype(np.float32); T=json.load(open(D+'tiles.json'))
def poly(P,soft): w=np.zeros(G.shape,np.float32); cv2.fillPoly(w,[(np.array(P)*s).astype(np.int32)],1); return cv2.GaussianBlur(w,(0,0),soft)
w=poly([(1008,622),(1046,628),(1060,690),(1078,700),(1086,770),(1066,850),(1046,872),(1018,836),(1002,740)],9); G*=1-.86*w
# long folds where the blurred patch was: borrowed from the clean cloth to the right
w=poly([(1074,640),(1092,640),(1100,700),(1102,800),(1092,850),(1070,850),(1066,700)],12); G*=1-.7*w
Image.fromarray(G.clip(0,255).astype(np.uint8)).save(D+'grey.png'); J=json.load(open(D+'j1.json')); out=[]
for k in ('coatm','coatb'):
    x0,y0,x1,y1=T[k]; Image.fromarray(cv2.resize(G[y0:y1,x0:x1].clip(0,255).astype(np.uint8),(1024,1024),interpolation=cv2.INTER_AREA)).convert('RGB').save(D+f'in/{k}3.png'); j=next(q for q in J if q['id']==k+'-a'); out.append(dict(j,id=k+'-c',seed=71,refs=[D+f'in/{k}3.png'],prompt=j['prompt']+' The cloth hangs in long straight folds with deep black gaps between them. No arm, no skin, no holes in the cloth.'))
json.dump(out,open(D+'j3.json','w')); json.dump(dict(coatm='coatm-c',coatb='coatb-c',feet='feet-a'),open(D+'pick.json','w'))
