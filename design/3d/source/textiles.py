"""Original seeded micro-surface maps, no photographic input."""
import numpy as np
from PIL import Image,ImageFilter
from pathlib import Path
out=Path(__file__).parent
rng=np.random.default_rng(945)
N=384
y,x=np.indices((N,N)); n=rng.random((N,N)); g=rng.normal(size=(N,N))
def m(a):return np.array(Image.fromarray(np.uint8(np.clip(a,0,1)*255)).filter(ImageFilter.GaussianBlur(2))).astype(float)/255
def make(id,h,tone,amount):
 h=(h-h.min())/(h.max()-h.min()); d1=(np.roll(h,1,1)-np.roll(h,-1,1))*amount; d2=(np.roll(h,-1,0)-np.roll(h,1,0))*amount
 v=np.dstack((d1,d2,np.ones_like(h)));v/=np.linalg.norm(v,axis=2,keepdims=True)
 Image.fromarray(np.uint8((v*.5+.5)*255)).save(out/(id+'-normal.png'),optimize=True)
 Image.fromarray(np.uint8(np.clip(tone[None,None,:]*(.89+.18*h[:,:,None]),0,255))).save(out/(id+'-color.jpg'),quality=92)
make('leather',m(n)+g*.075-np.maximum(0,(np.sin(x*.31+np.sin(y*.2))*np.cos(y*.28+np.sin(x*.11)))-.75)*.6,np.array([102,56,38]),2.8)
warp=np.sin(x*2*np.pi/6+np.sin(y*.19)*.38);weft=np.sin(y*2*np.pi/5+np.sin(x*.24)*.43)
make('linen',(.3*warp+.3*weft+warp*weft*.25)+g*.28+m(n)*.85,np.array([207,195,169]),1.25)
make('olive',np.sin(y*2*np.pi/6+.22*np.sin(x*.25))*.65+g*.2,np.array([125,122,93]),1.3)
