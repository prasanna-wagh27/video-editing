import math,urllib.request,concurrent.futures as c,pickle,mapbox_vector_tile as M
from tiles_f import xy,get
B=(18.885,19.065,72.77,72.90); z=14; T='https://tiles.openfreemap.org/planet/20261227_080001_pt/{}/{}/{}.pbf'
x0,y0=map(int,xy(B[1],B[2],z)); x1,y1=map(int,xy(B[0],B[3],z)); J=[(x,y) for x in range(x0,x1+1) for y in range(y0,y1+1)]
import gzip
o={'building':[],'transportation':[],'water':[],'park':[],'landcover':[]}
def ll(x,y): n=2**z; return x/n*360-180, math.degrees(math.atan(math.sinh(math.pi*(1-2*y/n))))
def f(q):
    b=get(T.format(z,*q)); b=gzip.decompress(b) if b[:2]==b'\x1f\x8b' else b
    return q,M.decode(b,default_options=dict(y_coord_down=True))
with c.ThreadPoolExecutor(16) as e:
    for (x,y),d in e.map(f,J):
        for k in o:
            if k not in d: continue
            E=d[k]['extent']
            for ft in d[k]['features']:
                g=ft['geometry']; t=g['type']; C=g['coordinates']
                P=C if t=='MultiPolygon' else [C] if t=='Polygon' else C if t=='MultiLineString' else [C] if t=='LineString' else []
                for p in P:
                    R=p if 'Poly' in t else [p]
                    o[k].append(([[ll(x+a/E,y+b/E) for a,b in r] for r in R],ft['properties'],t))
pickle.dump(o,open('vt.pkl','wb')); print({k:len(v) for k,v in o.items()}); print([v[1] for v in o['building'][:3]]); import collections; print(collections.Counter(v[1].get('class') for v in o['transportation']))
