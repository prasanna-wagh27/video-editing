"""today's city, second version: instanced detailed buildings on the real footprints and everything between them"""
from bld import *
import bld, v2, scenes as Q, city
def rects_of(ext, seed=1, rise=None, cx=None, skip=None):
    """real footprints -> oriented rectangles (odd shapes become several)"""
    r = np.random.default_rng(seed); R = []; polys = []
    for P, a, h, h0 in pickle.load(open(GEO+'bld.pkl', 'rb')):
        c = P.mean(0)
        if not (ext[0] < c[0] < ext[1] and ext[2] < c[1] < ext[3]): continue
        if skip is not None and skip(*c): continue
        tall = h > 45
        if h <= 6.5: h = float(np.clip(r.normal(20, 6) if a > 160 else r.normal(11, 4), 4, 36))
        if rise is not None and h < 40 and a > 220 and rise(*c) > r.random(): h = float(r.uniform(65, 165))
        h = min(h, 220); (x, y), (w, d), an = cv2.minAreaRect(P.astype(np.float32)); an = math.radians(an); f = a/max(w*d, 1)
        if min(w, d) < 3.5: continue
        if f > .66 or max(w, d) < 22: k = math.sqrt(min(1, f*1.12)); R.append((x, y, an, w*k, d*k, h))
        else:
            n = 15.0 if a < 1500 else 30.0; ca, sa = math.cos(an), math.sin(an); ux = np.arange(-w/2+n/2, w/2, n); uy = np.arange(-d/2+n/2, d/2, n)
            for i in ux:
                for j in uy:
                    px, py = x+i*ca-j*sa, y+i*sa+j*ca
                    if cv2.pointPolygonTest(P.astype(np.float32), (float(px), float(py)), False) >= 0: R.append((px, py, an, n*1.02, n*1.02, h))
    return R
_TR = {}
def trees2(P, S, name='tr2', q=None, fine=True):
    """three kinds of crown, small leaves"""
    q = q or np.random.default_rng(2); k = q.choice(3, len(P), p=[.56, .34, .10]); L = (5200, .25) if fine else (1500, .45)
    for i, (a, b, h) in enumerate((('#143a14', '#3c7428', 9), ('#2a5a1c', '#6f9a36', 8), ('#234c1a', '#587f2c', 11))): m = k == i; m.any() and scatter(name+str(i), [tree_proto(70+10*i+j, h, L[0], L[1], True, leafmat(a, b, 20+i)) for j in range(4)], P[m], S[m])
def markings(lines, ext, S, z=3.43):
    """3 m dashes with 6 m gaps, 0.15 m wide edge lines; real quads, not texture"""
    V, n_ = [], 0; wd = dict(motorway=14, trunk=14, primary=13, secondary=11, tertiary=9)
    for k, w in wd.items():
        for P in lines[k]:
            if len(P) < 2 or not ((P[:,0] > ext[0])&(P[:,0] < ext[1])&(P[:,1] > ext[2])&(P[:,1] < ext[3])).any(): continue
            for o in ((0,) if k == 'tertiary' else (-3.5/2, 3.5/2)):
                x, y, a = along(P, 9.0, o); ca, sa = np.cos(a), np.sin(a); hw = .11; V.append(np.stack([np.stack([x+u*ca-v*sa, y+u*sa+v*ca, x*0+z], 1) for u, v in ((-1.5,-hw),(1.5,-hw),(1.5,hw),(-1.5,hw))], 1).reshape(-1, 3))
    V = np.concatenate(V); raw('lane', V, np.arange(len(V)).reshape(-1, 4), simple('#e9e7dd', .7, name='lanep'))
def today2(a, b, ext, near, cx, wd, trees=420000, seed=3, r=.7, cars=True, seac=('#04606e','#0f8a86')):
    """near = part of ext that gets the full detail"""
    Q.LG[0] = 0; city.LIT[0] = 0; city.GV2[0] = 1; wd(); S, Rd, Gr, Bt, lines = ground_today(ext, r, 'u2%d' % int(ext[0]+7*ext[2]), 3.5); q = np.random.default_rng(seed)
    R = rects_of(ext, 1, lambda x_, y_: .0 if y_ < -2400 else .035 if y_ < -1200 else .06); Ra = np.array(R); place(R, 3.35); sea((a, b), *seac, 1.5, mud=.6, rough=.10); surf(Bt, ext, w=20, S=S, k=1.1, step=7.0); tint_sea((.2, .85, 1.0), .10); markings(lines, ext, S)
    rs = 1.0; W_, H_ = int((ext[1]-ext[0])/rs), int((ext[3]-ext[2])/rs); im = np.zeros((H_, W_), np.uint8)
    for x, y, an, w, d, h in R: cv2.fillPoly(im, [np.round(np.stack([((cv2.boxPoints(((x, y), (w, d), math.degrees(an))))[:,0]-ext[0])/rs, (ext[3]-(cv2.boxPoints(((x, y), (w, d), math.degrees(an))))[:,1])/rs], 1)).astype(np.int32)], 255)
    dB = cv2.distanceTransform(255-im, cv2.DIST_L2, 5).astype(np.float32)*rs; free = lambda x, y: samp(dB, ext, x, y); inn = lambda x, y: (x > near[0])&(x < near[1])&(y > near[2])&(y < near[3])
    hl_ = lambda x, y: ridge(x, y, MAL_, 58, 210)
    # small sheds and low houses in the gaps
    n = 26000; x, y = q.uniform(near[0], near[1], n), q.uniform(near[2], near[3], n); k = (free(x, y) > 7.5)&(Rd(x, y) < 8)&(S(x, y) > 26)&(Gr(x, y) < 90)&(hl_(x, y) < 8); x, y = x[k], y[k]; cell = np.round(np.c_[x, y]/13).astype(int); _, u = np.unique(cell, axis=0, return_index=True); u = u[q.random(len(u)) < .17]; x, y = x[u], y[u]; an = np.array([Ra[np.argmin((Ra[:,0]-p)**2+(Ra[:,1]-s)**2), 2] for p, s in zip(x, y)]) if len(x) else x; M = models(); ix = q.choice([14, 14, 7], len(x)); scat3('sheds', [M[14], M[7]], np.c_[x, y, x*0+3.35], np.c_[q.uniform(.7, 1.2, len(x)), q.uniform(.7, 1.1, len(x)), q.uniform(.8, 1.1, len(x))], an, (ix == 7).astype(int))
    for X_, Y_ in zip(x, y): cv2.circle(im, (int((X_-ext[0])/rs), int((ext[3]-Y_)/rs)), 6, 255, -1)
    dB2 = cv2.distanceTransform(255-im, cv2.DIST_L2, 5).astype(np.float32)*rs; free2 = lambda x, y: samp(dB2, ext, x, y)
    # compound walls and parked cars around the real buildings
    Wp, Ws, Wa, Cp, Ca = [], [], [], [], []
    for x, y, an, w, d, h in R:
        if not inn(x, y): continue
        ca, sa = math.cos(an), math.sin(an); m = q.uniform(4.5, 7)
        for sx, sy, L in ((0, 1, w), (0, -1, w), (1, 0, d), (-1, 0, d)):
            ox, oy = sx*(w/2+m), sy*(d/2+m); px, py = x+ox*ca-oy*sa, y+ox*sa+oy*ca
            if q.random() < .55 and min(w, d) > 8: Wp.append((px, py, 4.1)); Ws.append((L+2*m-3, .22, 1.5)); Wa.append(an+(PI/2 if sx else 0))
            if q.random() < .62:
                for t in np.arange(-L/2+2, L/2-1, 2.6):
                    if q.random() < .55: o2 = 3.0; qx, qy = (sx*(w/2+o2), t) if sx else (t, sy*(d/2+o2)); Cp.append((x+qx*ca-qy*sa, y+qx*sa+qy*ca, 3.38)); Ca.append(an+(0 if sx else PI/2)+(PI if q.random() < .4 else 0)+q.normal(0, .05))
    Wp, Ws, Wa = np.array(Wp), np.array(Ws), np.array(Wa); k = (Rd(Wp[:,0], Wp[:,1]) < 8)&(free2(Wp[:,0], Wp[:,1]) > 1.5)&(S(Wp[:,0], Wp[:,1]) > 20); ub = box('ub', (1,1,1), (0,0,0), pbrm('damaged_plaster', 2.5, '#cfc4ae', 1, .4, .03, .2, 1.2), None, 0); ub.location = (0,0,-900); k.any() and scat3('cwall', [ub], Wp[k], Ws[k], Wa[k], np.zeros(k.sum(), int)); TP = traffic_protos(0.0)
    Cp, Ca = np.array(Cp), np.array(Ca); k = (Rd(Cp[:,0], Cp[:,1]) < 60)&(free2(Cp[:,0], Cp[:,1]) > 1.6)&(S(Cp[:,0], Cp[:,1]) > 20); scatter('parked', TP[:8], Cp[k], np.ones(k.sum()), R=Ca[k], idx=q.choice(8, k.sum(), p=[.24,.12,.06,.20,.06,.16,.06,.10])); print('walls, parked', len(Wp), k.sum())
    # trees: thick along roads and in compounds
    x, y = q.uniform(ext[0], ext[1], trees), q.uniform(ext[2], ext[3], trees); s = S(x, y); hl = hl_(x, y); f2 = free2(x, y); rd = Rd(x, y); g_ = Gr(x, y); p = np.where(hl > 14, .8, np.where(g_ > 128, .30, .85)); k = (s > 14)&(rd < 30)&(f2 > 2.6)&(q.random(trees) < p); sz = np.clip(.35+f2*.085, .45, 1.15)*q.uniform(.75, 1.15, trees); sz = np.where(hl > 14, q.uniform(.9, 1.5, trees), sz); P = np.c_[x, y, 3.2+hl*np.clip(s/60, 0, 1)]; trees2(P[k], sz[k], q=q); print('trees', k.sum(), flush=True)
    if cars:
        A, B_, H, dt = [], [], [], b-a
        for kc, stp in (('trunk', 15), ('primary', 15), ('secondary', 19), ('tertiary', 30)):
            for Q_ in lines[kc]:
                if len(Q_) < 2: continue
                x, y, an = along(Q_, stp, -3.4 if kc != 'tertiary' else -2.0, 5, q); v = 9*dt; A.append(np.c_[x-np.cos(an)*v/2, y-np.sin(an)*v/2, x*0+3.45]); B_.append(np.c_[x+np.cos(an)*v/2, y+np.sin(an)*v/2, x*0+3.45]); H.append(an)
        A, B_, H = map(np.concatenate, (A, B_, H)); k = (S(A[:,0], A[:,1]) > 4)&(S(B_[:,0], B_[:,1]) > 4)&inn(A[:,0], A[:,1])&(free2(A[:,0], A[:,1]) > 1.2)&(free2(B_[:,0], B_[:,1]) > 1.2); T2 = traffic_protos(0.0); movers('cars', T2, A[k], B_[k], H[k], q.choice(9, k.sum(), p=[.14,.19,.15,.13,.08,.15,.07,.07,.02]), a, b)
    return S, lines
