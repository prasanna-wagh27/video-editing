"""Real geography -> geo/*.npz. Metres, origin 18.975 N 72.825 E, x east, y north.
OSM (ODbL, via OpenFreeMap) = buildings, roads, water, parks. Islands = outline of the 1843 Murphy map, public domain (outline drawing on Wikimedia Commons)."""
import sys, pickle, numpy as np, cv2, math
S = sys.argv[1]; LA, LO = 18.975, 72.825; KX, KY = 111320*math.cos(math.radians(LA)), 110650.0
m = lambda lat, lon: ((lon-LO)*KX, (lat-LA)*KY)
d = pickle.load(open(S+'/vt.pkl','rb')); X0, X1, Y0, Y1 = -6000, 8200, -10200, 10200; R = 2.0      # raster, 2 m a pixel
W, H = int((X1-X0)/R), int((Y1-Y0)/R); px = lambda P: np.stack([(P[:,0]-X0)/R, (Y1-P[:,1])/R], 1)
def arr(r): a = np.array(r); return np.stack([(a[:,0]-LO)*KX, (a[:,1]-LA)*KY], 1)
def fill(L, img, v=255):
    for rings, pr, t in L:
        if 'Poly' in t: cv2.fillPoly(img, [np.round(px(arr(r))*16).astype(np.int32) for r in rings if len(r) > 2], v, cv2.LINE_AA, 4)
water = np.zeros((H, W), np.uint8); fill([f for f in d['water'] if f[1].get('class') in ('ocean','river','lake','dock','bay',None)], water)
green = np.zeros((H, W), np.uint8); fill([f for f in d['landcover'] if f[1].get('class') in ('grass','wood','wetland')], green)
sand = np.zeros((H, W), np.uint8); fill([f for f in d['landcover'] if f[1].get('class') == 'sand'], sand)
wd = dict(motorway=18, trunk=20, primary=17, secondary=13, tertiary=10, minor=6.5, service=3.5, rail=7); road = np.zeros((H, W), np.uint8); lines = {k: [] for k in wd}
for rings, pr, t in d['transportation']:
    k = pr.get('class')
    if k in wd and 'Line' in t:
        P = arr(rings[0]); lines[k].append(P.astype(np.float32)); cv2.polylines(road, [np.round(px(P)*16).astype(np.int32)], False, 255, max(1, int(round(wd[k]/R))), cv2.LINE_AA, 4)
np.savez_compressed('geo/ground.npz', water=water, green=green, sand=sand, road=road, ext=(X0, X1, Y0, Y1)); pickle.dump(lines, open('geo/lines.pkl','wb'))
occ = np.zeros((H, W), np.uint8); B = []; L = []
for rings, pr, t in d['building']:
    P = arr(rings[0])[:-1]
    if len(P) < 3: continue
    a = .5*float(np.sum(P[:,0]*np.roll(P[:,1],-1)-P[:,1]*np.roll(P[:,0],-1)))
    if abs(a) < 25: continue
    L.append((abs(a), P if a > 0 else P[::-1], pr.get('render_height', 5), pr.get('render_min_height', 0)))
for a, P, h, h0 in sorted(L, key=lambda q: -q[0]):
    c = px(P.mean(0)[None])[0].astype(int)
    if not (0 <= c[0] < W and 0 <= c[1] < H) or occ[c[1], c[0]]: continue
    cv2.fillPoly(occ, [np.round(px(P)).astype(np.int32)], 1); B.append((P.astype(np.float32), float(a), float(h), float(h0)))
pickle.dump(B, open('geo/bld.pkl','wb')); hh = np.array([b[2] for b in B]); print('buildings', len(B), 'with height', (hh > 6).sum(), 'max', hh.max())
# ---- islands
im = cv2.imread(S+'/ref/blank.png').astype(int); g = 2210/1300
C = [((135,990),(18.9405,72.7935)),((97,228),(19.0418,72.8178)),((125,345),(19.0245,72.8160)),((425,1258),(18.8955,72.8075)),((600,1003),(18.9270,72.8365)),((155,705),(18.9760,72.8045)),((580,105),(19.0475,72.8690)),((640,440),(19.0007,72.8597)),((460,120),(19.0497,72.8590)),((365,170),(19.0423,72.8385)),((195,585),(18.9850,72.8125)),((240,840),(18.9560,72.8130)),((620,712),(18.9665,72.8490))]
A = np.array([[a*g, b*g, 1] for (a, b), _ in C]); T = np.array([m(*q) for _, q in C]); M, *_ = np.linalg.lstsq(A, T, rcond=None); print('residual m', np.round(np.hypot(*(A@M-T).T)).astype(int))
from scipy.interpolate import RBFInterpolator
f = RBFInterpolator(A[:, :2]/1000, T-A@M, smoothing=.05, kernel='thin_plate_spline'); inv_res = 20.0
land = ((im[..., 2] > 225)&(im[..., 0] < 225)&(im[..., 1] > 180)); isl = land.astype(np.uint8)*255; cv2.rectangle(isl, (0,0), (1279,14), 0, -1)
ct, _ = cv2.findContours(isl, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE); r2 = 5.0; W2, H2 = int((X1-X0)/r2), int((Y1-Y0+3000)/r2); out = np.zeros((H2, W2), np.uint8)
for c in ct:
    if len(c) < 30: continue
    p = c[:, 0, :].astype(float); w = np.c_[p, np.ones(len(p))]@M+f(p/1000); q = np.stack([(w[:,0]-X0)/r2, (Y1+3000-w[:,1])/r2], 1); cv2.fillPoly(out, [np.round(q).astype(np.int32)], 255)
np.savez_compressed('geo/islands.npz', land=out, ext=(X0, X1, Y0, Y1+3000), r=r2)
# check: islands over today's satellite
sat = cv2.imread(S+'/sat15.png'); h, w = sat.shape[:2]; (sx0, sy0), (sx1, sy1) = m(18.885, 72.77), m(19.065, 72.90)
u, v = np.meshgrid(np.linspace(sx0, sx1, w), np.linspace(sy1, sy0, h)); q = cv2.remap(out, ((u-X0)/r2).astype(np.float32), ((Y1+3000-v)/r2).astype(np.float32), 0)
ov = sat.copy(); ov[q > 0] = (ov[q > 0]*.5+np.array([0,220,255])*.5).astype(np.uint8); a = cv2.resize(ov, None, fx=.33, fy=.33)
wt = cv2.remap(water, ((u-X0)/R).astype(np.float32), ((Y1-v)/R).astype(np.float32), 0); rd = cv2.remap(road, ((u-X0)/R).astype(np.float32), ((Y1-v)/R).astype(np.float32), 1); oc = cv2.remap(occ, ((u-X0)/R).astype(np.float32), ((Y1-v)/R).astype(np.float32), 0)
b = np.full_like(sat, 200); b[wt > 0] = (160,120,60); b[oc > 0] = (60,60,200); b[rd > 90] = 40; cv2.imwrite(S+'/geo.jpg', np.hstack([a, cv2.resize(b, (a.shape[1], a.shape[0]), interpolation=cv2.INTER_AREA)]))
