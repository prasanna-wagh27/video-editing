import sys,os,math,io,numpy as np,requests
from concurrent.futures import ThreadPoolExecutor
from PIL import Image
Image.MAX_IMAGE_PIXELS=None
S=requests.Session(); S.mount('https://',requests.adapters.HTTPAdapter(pool_maxsize=24,max_retries=4))
def mx(lon):return (lon+180)/360
def my(lat):
    s=math.sin(math.radians(lat));return .5-math.log((1+s)/(1-s))/(4*math.pi)
def tile(kind,z,x,y):
    x%=2**z
    p=f'tiles/{kind}_{z}_{x}_{y}'
    if not os.path.exists(p):
        u={'bm':f'https://gibs.earthdata.nasa.gov/wmts/epsg3857/best/BlueMarble_NextGeneration/default/GoogleMapsCompatible_Level8/{z}/{y}/{x}.jpg','img':f'https://tiles.maps.eox.at/wmts/1.0.0/s2cloudless_3857/default/g/{z}/{y}/{x}.jpg',
           'dem':f'https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{z}/{x}/{y}.png'}[kind]
        r=S.get(u,timeout=30); r.raise_for_status(); open(p+'.t','wb').write(r.content); os.replace(p+'.t',p)
    return Image.open(p).convert('RGB')
def mosaic(kind,z,b):  # b = mercator x0,y0,x1,y1 in 0..1 ; returns exact crop
    n=2**z*256; px=[round(v*n) for v in b]
    xs=range(px[0]//256,(px[2]-1)//256+1); ys=range(px[1]//256,(px[3]-1)//256+1)
    im=Image.new('RGB',(len(xs)*256,len(ys)*256))
    with ThreadPoolExecutor(20) as ex:
        for (i,j),t in zip([(i,j) for i in range(len(xs)) for j in range(len(ys))],ex.map(lambda a:tile(kind,z,*a),[(x,y) for x in xs for y in ys])): im.paste(t,(i*256,j*256))
    ox,oy=px[0]-xs[0]*256,px[1]-ys[0]*256
    return im.crop((ox,oy,ox+px[2]-px[0],oy+px[3]-px[1]))
P={ # name: lon0,lat0,lon1,lat1, img z, dem z
 'W':(-180,-85.05,180,85.05,4,4),
 'A':(64,4.5,93,37.5,8,7),
 'B':(71.9,16.5,76.95,21.0,11,10),
 'C':(74.4,30.1,78.4,33.1,11,10),
 'D':(76.75,31.5,77.75,32.65,13,12)}
if __name__=='__main__':
    n=sys.argv[1]; l0,a0,l1,a1,zi,zd=P[n]; b=(mx(l0),my(a1),mx(l1),my(a0))
    if len(sys.argv)>2: mosaic('bm',{'W':4,'A':8,'B':8,'C':8,'D':8}[n],b).save(f'patch/{n}_bm.png'); sys.exit()
    im=mosaic('img',zi,b); im.save(f'patch/{n}_img.png',compress_level=1)
    d=np.asarray(mosaic('dem',zd,b)).astype(np.float32); h=d[...,0]*256+d[...,1]+d[...,2]/256-32768
    np.save(f'patch/{n}_dem.npy',h); print(n,im.size,h.shape,h.min(),h.max())
