import sys; from PIL import Image
ks=sys.argv[1:]; c=Image.new('RGB',(1640,464*len(ks)))
for i,k in enumerate(ks):
  for j,v in enumerate(('eye','top')): c.paste(Image.open(f'bl/pk_{k}_{v}.png').convert('RGB').resize((816,459)),(j*822,i*464))
c.save('tmp_cast.jpg',quality=88)
