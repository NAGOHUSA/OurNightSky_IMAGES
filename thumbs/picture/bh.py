import numpy as np
from PIL import Image, ImageFilter
W,H=1280,720;Y,X=np.mgrid[0:H,0:W].astype(float);cx,cy=790,350
x=(X-cx);y=(Y-cy);a=np.radians(-9);x,y=x*np.cos(a)-y*np.sin(a),x*np.sin(a)+y*np.cos(a)
r=np.hypot(x,y);R=190
rng=np.random.default_rng(4)
I=np.zeros((H,W))
g=lambda d,s:np.exp(-(d/s)**2)
I+=1.6*g(r-R*1.04,5)                       # photon ring
arc=np.where(y<0,1,.35)*np.exp(-np.clip(r-R*1.12,0,None)/70)*(r>R*1.1)
I+=1.0*arc
rd=np.hypot(x,y*7.5)                        # front disk, seen nearly edge on
front=(rd>R*1.15)*(rd<R*4.2)*np.exp(-(rd-R*1.15)/(R*1.0))*1.5
band=.8+.2*np.sin(rd/9)+.12*np.sin(rd/3.7+1)
hole=(r<R)
back=I.copy();back[hole]=0
f=front*band
f=np.where((y<0)&hole,0,f)
f*= (y>-4)|(r>R)
D=1+.55*np.clip(-x/(R*2.5),-1,1)            # one side brighter
T=(back+f)*D
st=np.zeros((H,W));n=700;st[rng.integers(0,H,n),rng.integers(0,W,n)]=rng.random(n)**3*2.2
st=np.array(Image.fromarray(np.uint8(np.clip(st*255,0,255))).filter(ImageFilter.GaussianBlur(.8)),float)/255*2
st[r<R*1.6]=0
rgb=np.stack([T*1.35,T**1.35*.85,T**2.1*.45],-1)
im=Image.fromarray(np.uint8(np.clip(rgb,0,1)*255))
gl=np.array(im.filter(ImageFilter.GaussianBlur(26)),float)/255
o=np.clip(rgb,0,1)+gl*.7*(~((r<R*.97)&(f<.02)))[...,None]+st[...,None]*np.array([.8,.9,1])+np.array([.012,.012,.03])
Image.fromarray(np.uint8(np.clip(o,0,1)*255)).save('src/bh.png')
