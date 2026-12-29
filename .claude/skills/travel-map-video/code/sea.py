"""sea masks (1 = sea) at image resolution: B from OSM coastline flood fill, A/W from Natural Earth land"""
import json,sys,math,numpy as np,shapefile
from PIL import Image,ImageDraw
from scipy.ndimage import label,binary_dilation
from patch import P,mx,my
Image.MAX_IMAGE_PIXELS=None
for n in sys.argv[1:]:
    l0,a0,l1,a1,_,_=P[n]; W,H=Image.open(f'patch/{n}_img.png').size
    X=lambda lo:(mx(lo)-mx(l0))/(mx(l1)-mx(l0))*W; Y=lambda la:(my(max(-85,min(85,la)))-my(a1))/(my(a0)-my(a1))*H
    if n=='B':
        im=Image.new('L',(W,H),0); d=ImageDraw.Draw(im)
        for w in json.load(open('coast/overpass.kumi.systems.json'))['elements']: d.line([(X(p['lon']),Y(p['lat'])) for p in w['geometry']],fill=1,width=2)
        b=np.asarray(im)>0; lab,_=label(~b); s=lab==lab[H//2,5]
        s=binary_dilation(s,iterations=2)
    else:
        im=Image.new('L',(W,H),1); d=ImageDraw.Draw(im)
        for s in shapefile.Reader('coast/ne_10m_land').iterShapes():
            ps=list(s.parts)+[len(s.points)]
            for a,b in zip(ps,ps[1:]):
                q=s.points[a:b]
                if max(p[0] for p in q)<l0 or min(p[0] for p in q)>l1 or max(p[1] for p in q)<a0 or min(p[1] for p in q)>a1: continue
                ar=sum(q[i][0]*q[i-1][1]-q[i-1][0]*q[i][1] for i in range(len(q)))
                d.polygon([(X(x),Y(y)) for x,y in q],fill=0 if ar<=0 or True else 1)
        s=np.asarray(im)>0
    Image.fromarray((s*255).astype(np.uint8)).save(f'patch/{n}_sea.png'); print(n,s.mean())
