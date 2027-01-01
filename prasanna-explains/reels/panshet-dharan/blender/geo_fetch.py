"""real terrain (AWS terrain tiles, public) and Sentinel-2 cloudless 2016 colour (EOX, CC BY 4.0) -> kit/ph/geo_*.npz|jpg (not in git)"""
import urllib.request as u, io, math, os, sys, numpy as np, concurrent.futures as c
from PIL import Image
A = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../../kit/ph'); H = {'User-Agent': 'blender-script/1.0'}
def get(x):
    for k in range(4):
        try: return Image.open(io.BytesIO(u.urlopen(u.Request(x, headers=H), timeout=30).read())).convert('RGB')
        except Exception as e: er = e
    raise er
def tile(lon, lat, z): n = 2**z; return (lon+180)/360*n, (1-math.asinh(math.tan(math.radians(lat)))/math.pi)/2*n
def mosaic(url, z, lon0, lat0, lon1, lat1):
    x0, y0 = tile(lon0, lat1, z); x1, y1 = tile(lon1, lat0, z); X = range(int(x0), int(x1)+1); Y = range(int(y0), int(y1)+1); im = Image.new('RGB', (len(X)*256, len(Y)*256)); J = [(x, y) for x in X for y in Y]
    with c.ThreadPoolExecutor(12) as e:
        for (x, y), t in zip(J, e.map(lambda q: get(url.format(z=z, x=q[0], y=q[1])), J)): im.paste(t, ((x-X[0])*256, (y-Y[0])*256))
    return im.crop((round((x0-X[0])*256), round((y0-Y[0])*256), round((x1-X[0])*256), round((y1-Y[0])*256)))
S = dict(pan=(73.545, 18.335, 73.675, 18.455, 14, 14), kha=(73.70, 18.39, 73.83, 18.50, 14, 14), wide=(73.48, 18.28, 73.95, 18.60, 13, 13))
def one(k):
    lo, la, lo1, la1, zd, zs = S[k]; d = np.asarray(mosaic('https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{z}/{x}/{y}.png', zd, lo, la, lo1, la1)).astype(np.float32); h = d[..., 0]*256+d[..., 1]+d[..., 2]/256-32768; np.savez_compressed(f'{A}/geo_{k}.npz', h=h.astype(np.float32), box=np.array([lo, la, lo1, la1]))
    s = mosaic('https://tiles.maps.eox.at/wmts/1.0.0/s2cloudless_3857/default/g/{z}/{y}/{x}.jpg', zs, lo, la, lo1, la1); s.save(f'{A}/geo_{k}.jpg', quality=93); print(k, h.shape, h.min(), h.max(), s.size)
if __name__ == '__main__': [one(k) for k in (sys.argv[1:] or S)]
