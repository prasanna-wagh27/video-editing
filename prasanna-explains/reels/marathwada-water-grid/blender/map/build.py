"""map data of Marathwada: Sentinel-2 cloudless 2016 (EOX, CC BY 4.0), Terrarium elevation, district borders (DataMeet, Census 2011, CC BY 2.5 IN).
usage: build.py <dir with img.jpg dem.npz> <dir with d.shp d.dbf>  -> sat.jpg, dem.npz, ida.png, idb.png, geo.json"""
import struct, json, math, sys, os, numpy as np, cv2
from PIL import Image, ImageDraw
from scipy import ndimage as nd
A, G = sys.argv[1:3]; H = os.path.dirname(os.path.abspath(__file__))
mx = lambda lo: (lo+180)/360
def my(la): s = math.sin(math.radians(la)); return .5-math.log((1+s)/(1-s))/(4*math.pi)
z = np.load(A+'/dem.npz'); lo0, la0, lo1, la1 = z['b']; h = z['h'].astype(np.float32); im = cv2.imread(A+'/img.jpg'); IH, IW = im.shape[:2]; x0, x1, y0, y1 = mx(lo0), mx(lo1), my(la1), my(la0)
W = 526.0; K = W/(x1-x0); P = lambda la, lo: ((mx(lo)-x0)*K, (my(la)-y0)*K)        # km, y down
b = open(G+'/d.dbf', 'rb').read(); n, hl, rl = struct.unpack('<IHH', b[4:12]); N = [b[hl+i*rl+1:hl+i*rl+29].decode('latin1').strip()+'|'+b[hl+i*rl+29:hl+i*rl+53].decode('latin1').strip() for i in range(n)]   # there is an Aurangabad in Bihar too
s = open(G+'/d.shp', 'rb').read(); o = 100; S = []
while o < len(s): ln = struct.unpack('>I', s[o+4:o+8])[0]*2; S.append(s[o+8:o+8+ln]); o += 8+ln
def polys(name):
    r = S[N.index(name+'|Maharashtra')]; np_, nt = struct.unpack('<II', r[36:44]); pt = list(struct.unpack('<%dI' % np_, r[44:44+4*np_]))+[nt]; q = np.frombuffer(r[44+4*np_:44+4*np_+16*nt], '<f8').reshape(-1, 2); return [[P(la, lo) for lo, la in q[a:b_]] for a, b_ in zip(pt, pt[1:]) if b_-a > 60]
D8 = dict(chh='Aurangabad', jalna='Jalna', beed='Bid', latur='Latur', dhara='Osmanabad', nanded='Nanded', parbhani='Parbhani', hingoli='Hingoli'); MS = 1820, round(1820*IH/IW); k = MS[0]/W
def ras(names):
    m = Image.new('L', MS, 0); d = ImageDraw.Draw(m)
    for q in names: [d.polygon([(x*k, y*k) for x, y in p], fill=255) for p in polys(D8[q])]
    return m
allm = nd.binary_closing(np.asarray(ras(D8)) > 0, iterations=4)
DAMS = dict(jaya=(19.487,75.372), maja=(19.155,76.19), manj=(18.56,76.13), terna=(18.06,76.51), manar=(18.72,77.30), ujani=(18.075,75.12))
sm = cv2.GaussianBlur(cv2.resize(im, MS, interpolation=cv2.INTER_AREA), (0, 0), .8).astype(float); B_, G_, R_ = sm[..., 0], sm[..., 1], sm[..., 2]; wat = (R_ < 48)&(B_-R_ > 14)&(R_+G_+B_ < 190); lb, nl = nd.label(nd.binary_closing(wat, iterations=1)); keep = np.zeros(MS[::-1], bool); C = {}
for q, (la, lo) in DAMS.items():
    x, y = P(la, lo); r = 16*k; yy, xx = np.mgrid[0:MS[1], 0:MS[0]]; near = np.hypot(xx-x*k, yy-y*k) < (r*2.4 if q in ('jaya', 'ujani') else r); L = np.bincount(lb[near], minlength=nl+1); L[0] = 0; best = L.argsort()[::-1][:3]; m = np.isin(lb, [b for b in best if L[b] > max(12, L.max()*.12)]); keep |= m&near; c = nd.center_of_mass(m&near) if (m&near).any() else (y*k, x*k); C[q] = (c[1]/k, c[0]/k); print(q, 'given', (round(x), round(y)), 'found', [round(v) for v in C[q]], int((m&near).sum()))
Image.merge('RGB', [ras([q]) for q in ('chh', 'beed', 'latur')]).save(H+'/ida.png'); Image.merge('RGB', [ras(['dhara']), Image.fromarray((allm*255).astype(np.uint8)), Image.fromarray((nd.binary_dilation(keep)*255).astype(np.uint8)).filter(__import__('PIL.ImageFilter', fromlist=['x']).GaussianBlur(.7))]).save(H+'/idb.png')
cn, _ = cv2.findContours(allm.astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE); cn = max(cn, key=len)[:, 0]/k; edge = cv2.approxPolyDP((cn*1000).astype(np.int32), 900, True)[:, 0]/1000
CT = dict(chh=(19.876,75.343), beed=(18.989,75.756), latur=(18.408,76.560), dhara=(18.186,76.042), nanded=(19.153,77.305), parbhani=(19.268,76.770), jalna=(19.841,75.886), hingoli=(19.716,77.148), solapur=(17.660,75.906), killari=(18.05,76.58), sangli=(16.95,74.60))
json.dump(dict(W=W, H=W*IH/IW, dams=C, damsite={q: P(*v) for q, v in DAMS.items()}, city={q: P(*v) for q, v in CT.items()}, edge=edge.tolist(), dist={q: [p for p in polys(D8[q])] for q in ('chh', 'beed', 'latur', 'dhara')}), open(H+'/geo.json', 'w'))
h = nd.median_filter(np.clip(h, 0, 1700), 5); np.savez_compressed(H+'/dem.npz', h=cv2.resize(h, (1052, round(1052*IH/IW)), interpolation=cv2.INTER_AREA).astype(np.int16)); cv2.imwrite(H+'/sat.jpg', im, [1, 90])
v = np.asarray(Image.open(H+'/idb.png')); p = sm*2.2; p[v[..., 2] > 90] = (255, 190, 60); p[nd.binary_dilation(allm, iterations=2)&~allm] = (60, 255, 255); cv2.imwrite(A+'/chk.jpg', cv2.resize(np.clip(p, 0, 255).astype(np.uint8), (1200, round(1200*IH/IW))))
