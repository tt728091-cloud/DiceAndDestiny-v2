"""Cracks and tones of the stone, lifted off the drawing and laid flat (seen from straight above). -> work/slab.npz, work/slab_lines.png"""
import sys; sys.path.insert(0,'tools'); from cam import *; import cv2; from PIL import Image,ImageDraw
im=np.asarray(Image.open('../art/01-hollow-dark-1-new.png').convert('RGB')).astype(np.float32); g=im.mean(2); H,W=g.shape
RIM=[(77.5,1072.8),(91.5,1083),(109,1095.5),(133.5,1100.8),(168.5,1104),(205,1109.5),(211,1114.8),(249,1121.8),(298,1121.8),(326,1127),(375,1123.5),(420.5,1128.8),(427.5,1135.8),(465,1136),(501.5,1133.5),(530,1131),(562.8,1129.5),(571.5,1133.7),(620,1133.5),(666,1132),(697.5,1126),(736,1117),(778,1117),(815,1114),(855,1110),(858.5,1103),(893.5,1099.8),(900.5,1091),(925,1078),(942.5,1063),(934,1052),(918,1043.8),(885,1034),(848,1028),(800,1022),(735,1018.5),(676.5,1017.5),(610,1015.8),(564.5,1015.8),(491,1012.5),(430,1013),(360,1016),(290,1020),(225,1025),(170,1033),(120,1043),(85,1056)]
BOT=[(77.5,1080),(91,1096),(104,1112),(140,1124),(168,1134),(207,1153),(240,1156),(270,1162),(319,1167),(340,1170),(372,1172),(420,1176),(445,1180),(470,1177),(501.5,1173),(540,1174),(568,1173),(600,1177),(631,1180),(645,1175),(700,1168),(740,1160),(778,1154),(820,1152),(837.5,1150),(870,1141),(900.5,1129.5),(918,1112),(932,1094.5),(941,1074)]
rim=ground(np.array(RIM,float))[:,[0,2]]
# occluders in the drawing
occ=Image.new('L',(W,H),0); d=ImageDraw.Draw(occ); P=lambda *p:d.polygon(p,fill=255)
P((60,1000),(60,1066),(120,1078),(190,1086),(240,1092),(300,1098),(345,1094),(372,1070),(415,1050),(470,1056),(522,1054),(520,1030),(470,1005),(470,990),(60,990)); P((410,1036),(446,1036),(446,1108),(410,1108)); P((512,900),(546,900),(552,1112),(512,1112)); P((575,1062),(575,1036),(640,1010),(690,960),(740,960),(742,1040),(680,1050),(620,1064)); P((742,1090),(742,1070),(790,1030),(790,950),(862,950),(862,1010),(840,1080),(830,1094),(760,1094))
occ=np.asarray(occ)>0
# dark ridge lines
Q=3; G=cv2.resize(g,(W*Q,H*Q),interpolation=cv2.INTER_CUBIC); R=np.zeros_like(G)
for s in (1.6,2.6,4.):
    b=cv2.GaussianBlur(G,(0,0),s); xx=cv2.Sobel(b,cv2.CV_32F,2,0); yy=cv2.Sobel(b,cv2.CV_32F,0,2); xy=cv2.Sobel(b,cv2.CV_32F,1,1); R=np.maximum(R,((xx+yy)/2+np.sqrt((xx-yy)**2/4+xy**2))*s*s)
# lay flat: texture 2048 = 2.1 units
N=2048; U=2.1; xx,zz=np.meshgrid((np.arange(N)+.5)/N*U-U/2,(np.arange(N)+.5)/N*U-U/2); uv,dep=proj(np.stack([xx,0*xx,zz],-1)); u,v=uv[...,0].astype(np.float32),uv[...,1].astype(np.float32)
flat=cv2.remap(im,u,v,cv2.INTER_CUBIC); ro=cv2.remap(occ.astype(np.float32),u,v,cv2.INTER_LINEAR); rr=cv2.remap(R,u*Q+1,v*Q+1,cv2.INTER_LINEAR)
ins=Image.new('L',(N,N),0); ImageDraw.Draw(ins).polygon([tuple(p) for p in ((rim+U/2)/U*N)],fill=255); ins=np.asarray(ins)>0
np.savez('work/slab.npz',rim=rim,bot=np.array(BOT,float),flat=np.clip(flat,0,255).astype(np.uint8),occ=ro>.3,ins=ins,ridge=rr,U=U,rimuv=np.array(RIM,float))
a=np.clip(flat,0,255).astype(np.uint8).copy(); a[~ins]=0; a[(ro>.3)&ins]=[60,0,60]; Image.fromarray(np.hstack([a[::2,::2],np.repeat((np.clip(rr/np.percentile(rr[ins],99),0,1)*255).astype(np.uint8)[::2,::2,None],3,2)])).save('shot/slab.png')
