# satellite mosaic + terrain for Mumbai island
import sys,math,urllib.request,concurrent.futures as c,io,numpy as np
from PIL import Image
def xy(lat,lon,z): n=2**z; return (lon+180)/360*n,(1-math.asinh(math.tan(math.radians(lat)))/math.pi)/2*n
def get(u):
    for k in range(4):
        try: return urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'Mozilla/5.0'}),timeout=30).read()
        except Exception as e: err=e
    print('fail',u,err)
def mos(url,z,box,out):
    la0,la1,lo0,lo1=box; x0,y0=xy(la1,lo0,z); x1,y1=xy(la0,lo1,z); X=range(int(x0),int(x1)+1); Y=range(int(y0),int(y1)+1)
    W=Image.new('RGB',(256*len(X),256*len(Y))); J=[(x,y) for x in X for y in Y]
    with c.ThreadPoolExecutor(24) as e:
        for (x,y),b in zip(J,e.map(lambda q:get(url.format(z=z,x=q[0],y=q[1])),J)):
            if b: W.paste(Image.open(io.BytesIO(b)).convert('RGB'),((x-X[0])*256,(y-Y[0])*256))
    W=W.crop((int((x0-X[0])*256),int((y0-Y[0])*256),int((x1-X[0])*256),int((y1-Y[0])*256))); W.save(out); print(out,W.size,len(J))
