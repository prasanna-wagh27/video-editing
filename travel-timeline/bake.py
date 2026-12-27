import sys,math,json,numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter,shift,zoom,map_coordinates
from patch import P,mx,my
Image.MAX_IMAGE_PIXELS=None
n=sys.argv[1]; l0,a0,l1,a1,zi,zd=P[n]
h=np.load(f'patch/{n}_dem.npy').astype(np.float32)
if n=='W': h=np.clip(h,-9000,8000)
im=Image.open(f'patch/{n}_img.png').convert('RGB')
bm=Image.open(f'patch/{n}_bm.png').convert('RGB').resize(im.size,Image.BICUBIC)
def match(im,bm,sig):
    # low-frequency colour from the seamless mosaic, detail from the sharp one (log domain)
    W,H=im.size; k=max(1,W//1400); sz=(W//k,H//k)
    a=np.asarray(im.resize(sz,Image.BOX)).astype(np.float32)/255+.03; r=np.asarray(bm.resize(sz,Image.BOX)).astype(np.float32)/255+.03
    q=np.stack([gaussian_filter(np.log(r[...,i]),sig)-gaussian_filter(np.log(a[...,i]),sig) for i in range(3)],-1); q=np.clip(q,-.75,.75)
    q=np.stack([np.asarray(Image.fromarray(q[...,i]).resize((W,H),Image.BICUBIC)) for i in range(3)],-1)
    c=np.asarray(im).astype(np.float32)/255+.03
    return Image.fromarray((np.clip(c*np.exp(q)-.03,0,1)*255).astype(np.uint8))
if n in 'WA': im=bm
elif n in 'BC': im=match(im,bm,5)
else: im=match(im,bm,22)
lat=(a0+a1)/2; m=40075016.7*math.cos(math.radians(lat if n!='W' else 25))/(2**zd*256)  # metres/px
EX={'W':9,'A':5,'B':2.6,'C':1.6,'D':1.45}[n]
land=np.maximum(h,0); hs=gaussian_filter(land,.7)*EX
gy,gx=np.gradient(hs,m); nz=1/np.sqrt(1+gx*gx+gy*gy)
az,al=math.radians(128),math.radians(36)
L=(math.sin(az)*math.cos(al),-math.cos(az)*math.cos(al),math.sin(al)) # x east, y down(south)
ndl=np.clip((-gx*L[0]-gy*L[1]+L[2])*nz,0,1)
# cast shadows: doubling sweep toward the sun
dx,dy=math.sin(az),-math.cos(az); S=hs.copy(); st=1.
drop=math.tan(al)*m
for i in range(8):
    S=np.maximum(S,shift(S,(-dy*st,-dx*st),order=1,mode='nearest')-drop*st); st*=2
sh=gaussian_filter(np.clip((S-hs)/(m*1.2),0,1),.8)
ao=np.zeros_like(hs)
for s in (4,12,36): ao+=np.clip((gaussian_filter(hs,s)-hs)/(s*m*.55),-.4,1)/3
light=(.50+.78*ndl/L[2]*.62*(1-.8*sh))*(1-.42*np.clip(ao,-.35,1))
W,H=im.size; k=1
c=np.asarray(im).astype(np.float32)/255
def up(a): return np.asarray(Image.fromarray(a.astype(np.float32)).resize((W,H),Image.BICUBIC))
li,shu,hu=up(light),up(sh),up(h)
c=c**1.0
lum=c@np.array([.3,.59,.11],np.float32)
snow=np.clip((lum-.72)/.2,0,1)*np.clip((hu-1800)/600,0,1)
sat={'W':1.12,'A':1.05,'B':1.05,'C':.95,'D':.86}[n]; c=lum[...,None]+(c-lum[...,None])*sat; c*=np.array([1.02,.985,1.05],np.float32) if n in 'ACD' else 1
c=np.clip((c-.04)*1.10,0,1)
c*= (li*(1-.12*snow))[...,None]
warm=np.array([1.06,1.0,.90],np.float32); cool=np.array([.80,.95,1.22],np.float32)
sw=np.clip(shu*.8+(1-np.clip(li,0,1))*.5,0,1)[...,None]
c*=warm*(1-sw)+cool*sw
# ocean from depth
d=-hu; stops=[0,40,200,1500,3500,6000]; cols=np.array([[30,112,128],[22,92,120],[14,62,98],[8,36,68],[5,24,50],[3,15,36]])/255
oc=np.stack([np.interp(d,stops,cols[:,i]) for i in range(3)],-1).astype(np.float32)
dg=gaussian_filter(np.minimum(h,0),1.0); oy,ox=np.gradient(dg,m); oc*=np.clip(1+up(np.clip((-ox*L[0]-oy*L[1])*EX*2.2,-.45,.6)),.5,1.7)[...,None]
w=np.clip((d-3)/22,0,1)[...,None]; dark=np.clip((.34-lum)/.12,0,1)[...,None]
if n in 'CD': w=w*0
if n in 'AB':
    # real coastline: solid sea outside it, untouched land inside, soft shallow-water rim
    m0=np.asarray(Image.open(f'patch/{n}_sea.png')).astype(np.float32)/255
    e=gaussian_filter(m0,.8)[...,None]; near=gaussian_filter(m0,{'A':5,'B':26}[n]); rim=np.clip((1-near)*2,0,1)[...,None]
    d2=gaussian_filter(np.maximum(d,3),{'A':2,'B':14}[n]); o2=np.stack([np.interp(d2,stops,cols[:,i]) for i in range(3)],-1).astype(np.float32)
    o2=np.where((d>150)[...,None],oc,o2)
    o2=o2*(1-rim*.45)+np.array([.25,.56,.58],np.float32)*rim*.45
    c=c*(1-e)+o2*e
else: c=c*(1-w*dark)+oc*w*dark
c=np.clip(c,0,1); c=c/(1+.12*c)*1.12
Image.fromarray((np.clip(c,0,1)*255+.5).astype(np.uint8)).save(f'www/{n}.jpg',quality=94,subsampling=0)
# mesh heights
mw={'W':1025,'A':1201,'B':1501,'C':1401,'D':1301}[n]; mh=round((mw-1)*h.shape[0]/h.shape[1])+1
hh=gaussian_filter(land,max(.3,h.shape[1]/mw*.4)); yy,xx=np.mgrid[0:mh,0:mw]
g=map_coordinates(hh,[yy*(h.shape[0]-1)/(mh-1),xx*(h.shape[1]-1)/(mw-1)],order=1).astype(np.float32)
g.tofile(f'www/{n}.bin')
json.dump(dict(b=[mx(l0),my(a1),mx(l1),my(a0)],w=mw,h=mh),open(f'www/{n}.json','w')); print(n,mw,mh,c.shape,g.max())
