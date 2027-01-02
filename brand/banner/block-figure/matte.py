import numpy as np
from PIL import Image
for n,(a,b) in {'p0':(0,1),'p1':(2,3)}.items():
    K,Wt=[np.asarray(Image.open(f'out/{i:04d}.png').convert('RGB')).astype(float)/255 for i in(a,b)]
    rng=(Wt[5,5]-K[5,5]).mean();al=np.clip(1-(Wt-K).mean(2)/rng,0,1);al[al<.03]=0
    c=np.where(al[...,None]>0,(K-K[5,5]*(1-al[...,None]))/np.maximum(al[...,None],.01),0)
    im=Image.fromarray((np.dstack([np.clip(c,0,1),al])*255).astype('uint8'));print(n,rng,im.getbbox());im=im.crop(im.getbbox());im.save(n+'.png')
    bg=Image.new('RGB',im.size,'#5a3a66');bg.paste(im,(0,0),im);bg.save(n+'v.png')
a,b=Image.open('p0v.png'),Image.open('p1v.png');s=Image.new('RGB',(a.width+b.width,max(a.height,b.height)));s.paste(a,(0,0));s.paste(b,(a.width,0));s.thumbnail((1100,1000));s.save('pv.png')
