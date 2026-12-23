from bk import *
t=np.load(sys.argv[1])['tex'].astype(np.float32); o=Image.new('RGB',(2400,1500))
for i,(y,p) in enumerate([(0,2.5),(45,4),(90,4),(135,4),(180,4),(225,4),(270,4),(315,4)]):
    c,_=shade(Cam(y,p,T=CC if y else (0,.9565,0),fx=4450. if y else 4050.),t); o.paste(Image.fromarray(np.clip(c,0,255).astype(np.uint8)).resize((600,750),1),((i%4)*600,i//4*750))
o.save(sys.argv[2])
