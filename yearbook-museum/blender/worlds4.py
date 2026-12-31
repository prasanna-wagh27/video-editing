"""February: the garden of the suit photo. Stone planter, pink flower bushes, palms, white cloth on bamboo in low sun"""
from worlds import *
def stones(x0, x1, z0, z1, y, m, joint, seed=4):
    """crazy-paved wall face: rounded stones cut from a voronoi pattern"""
    from scipy.spatial import Voronoi
    r = R_(seed); nx, nz = int((x1-x0)/.46), 2; P = np.array([(x0+(i+.5+.5*(j % 2)+r.uniform(-.28, .28))*(x1-x0)/nx, z0+(j+.5+r.uniform(-.2, .2))*(z1-z0)/nz) for i in range(nx) for j in range(nz)])
    Q = np.r_[P, P*[1, -1]+[0, 2*z0], P*[1, -1]+[0, 2*z1], P*[-1, 1]+[2*x0, 0], P*[-1, 1]+[2*x1, 0]]; V_ = Voronoi(Q); box((x1-x0, .2, z1-z0), ((x0+x1)/2, y+.13, (z0+z1)/2), joint, 0)
    for i, p in enumerate(P):
        g = V_.vertices[V_.regions[V_.point_region[i]]]; c = g.mean(0); g = c+(g-c)*(1-.022/np.linalg.norm(g-c, axis=1))[:, None]; a = np.argsort(np.arctan2(*(g-c).T)); g = g[a]; n = len(g); h = r.uniform(.02, .05)
        mesh('stone', [(u, y+.04, v) for u, v in g]+[(u, y-h, v) for u, v in g], [tuple(range(n, 2*n)), *[(k, (k+1) % n, (k+1) % n+n, k+n) for k in range(n)]], m[i % len(m)], bevel=.03)
def w_garden():
    T = DUR[0]; world('kloofendal_48d_partly_cloudy_puresky', 1.0, 2.2); sun(33, 214, 5.4, '#ffe0b0', .8); r = R_(3)
    box((60, 40, .1), (0, 8, -.05), scan('herringbone_pavement_02', 2.4, '#dcc39c', .9, .85, val=1.15, sat=.42), 0)
    st = [plain(c, .85, real=('rock_face_03', .9, .9), ao=.4) for c in ('#a9b4b8', '#97a6ad', '#b4bbb9')]; jt = plain('#7f8a8c', .95); stones(-8, 8, 0, .82, 6, st, jt)
    box((16, .55, .10), (0, 6.18, .88), plain('#b9c4be', .8, real=('worn_plaster_wall', 1.2, .9), ao=.3), .02); box((16, 3.4, .2), (0, 8.0, .82), scan('brown_mud_leaves_01', 1.4, '#8a6a50', .6, .9), 0)
    # hedge: thousands of glossy leaves on rounded clumps
    H = lambda x, y: 1.0+(.62+.16*math.sin(x*2.3)+.10*math.sin(x*5.1+y*3))*math.sin(PI*min(1, max(0, (y-6.05)/2.0)))**.5
    lv = [(0,0,0),(.34,.42,.10),(0,1.1,.02),(-.34,.42,.10)]; q = R_(12)
    for col, cb, sd in (('#2f5a22', '#4f7f2e', 1), ('#44752a', '#76993c', 2), ('#264a1e', '#3b6a28', 3)):
        T_ = []
        for _ in range(9000):
            x, y = q.uniform(-8, 8), q.uniform(6.1, 7.7); z = H(x, y)-abs(q.normal(0, .13 if y > 6.4 else .22)); z = max(z, .93); d = Vector((q.normal(0, .8), -.7+q.normal(0, .6), .8+q.normal(0, .5))).normalized(); T_.append(TRS((x, y, z), q.uniform(.07, .13), np.array(d.to_track_quat('Y', 'Z').to_matrix() @ Matrix.Rotation(q.uniform(-.9, .9), 3, 'Y'))))
        many('leaf', lv, [(0, 1, 2), (0, 2, 3)], T_, leafy(col, cb), False)
    gx, gy = np.linspace(-8, 8, 200), np.linspace(6.34, 7.9, 20); mesh('hin', [(x, y, H(x, y)-.17) for y in gy for x in gx], [(b*200+a, b*200+a+1, b*200+a+201, b*200+a+200) for b in range(19) for a in range(199)], plain('#1d3316', .9), smooth=True)
    # round heads of small pink flowers on the bushes
    fl, ff = [], []
    for k in range(5):
        a = k*2*PI/5; u, v = np.array([math.cos(a), math.sin(a)]), np.array([-math.sin(a), math.cos(a)]); b = len(fl); fl += [(0, 0, 0), (*(u*.5+v*.28), .12), (*(u*1.0), .05), (*(u*.5-v*.28), .12)]; ff.append((b, b+1, b+2, b+3))
    for col, sd in (('#e8436f', 1), ('#f0708c', 2), ('#d92f52', 3)):
        q = R_(sd+20); M_ = []
        for _ in range(42):
            c = np.array([q.uniform(-7, 7), q.uniform(6.35, 7.7), 0]); c[1] = q.uniform(6.1, 7.0); c[2] = H(c[0], c[1])+q.uniform(-.03, .05)
            for _ in range(20): d = q.normal(0, 1, 3); d /= np.linalg.norm(d); d[2] = abs(d[2]); d[1] = -abs(d[1]); M_.append(TRS(c+d*.055, q.uniform(.022, .03), Vector(d).to_track_quat('Z', 'Y').to_matrix()))
        many('ixora', fl, ff, M_, plain(col, .5, 0, .04), False)
    # white cloth on bamboo
    X = np.linspace(-9, 9, 420); Z = np.linspace(.4, 6.3, 60); V = [(x, 9.6+.035*math.sin(x*6+.3*math.sin(z*.9))+.012*math.sin(x*15+z*.4)+.08*math.sin(x*1.3+z*.5), z) for z in Z for x in X]; n = len(X); N = plain('#fbfaf8', .9, 0, .10, real=('terry_cloth', .8, .22)); mesh('cloth', V, [(j*n+i, j*n+i+1, (j+1)*n+i+1, (j+1)*n+i) for j in range(len(Z)-1) for i in range(n-1)], N, smooth=True)
    bam = wood('weathered_planks', .5, '#c98f52'); tie = plain('#d9cdb4', .9)
    for x in (-6.6, -3.1, 3.0, 6.7): curve_obj([(x+.03*math.sin(z*2), 9.35, z) for z in np.linspace(0, 6.6, 12)], .055, bam)
    for z in (2.35, 4.45, 6.25): curve_obj([(x, 9.27+.02*math.sin(x), z+.05*math.sin(x*.7)) for x in np.linspace(-9, 9, 24)], .042, bam); [curve_obj([(x+.07*math.cos(a), 9.31+.09*math.sin(a), z+.05*math.sin(x*.7)+.004*a) for a in np.linspace(0, 16, 50)], .010, tie) for x in (-6.6, -3.1, 3.0, 6.7)]
    curve_obj([(3.0, 9.25, 4.4), (4.9, 9.2, .6)], .045, bam); curve_obj([(-3.1, 9.25, 4.4), (-4.9, 9.2, .6)], .045, bam)
    # string lights from pole to pole
    for a, b, z in ((-6.6, -3.1, 5.6), (-3.1, 3.0, 5.7), (3.0, 6.7, 5.6)): t = np.linspace(0, 1, 26); q = np.c_[a+(b-a)*t, np.full(26, 9.1), z-3.0*t*(1-t)]; curve_obj(q, .008, plain('#3a3a36', .7)); dots(q-[0, 0, .05], .035, '#ffdf9e', 5, sub=2)
    P = [palm(4.6, 2, .25), palm(7.4, 6, -.5), palm(6.2, 9, .6)]; [o.data.transform(Matrix.Diagonal((1.25, 1.25, 1, 1))) for o in P[:1]]
    for o, p, a, s in ((P[0], (-1.75, 7.5, .8), .4, 1.0), (P[1], (2.1, 7.4, .8), 2.0, 1.0), (P[2], (-5.4, 7.8, .8), 4.1, 1.0), (P[2], (5.8, 8.2, .8), 1.0, .95), (P[1], (-6.5, 13, 0), 3.0, 1.1), (P[2], (4.4, 14, 0), 5.0, 1.25)): put(o, p, s, (0, 0, a))
    pv, pf, _ = petal(.045, .018, .4, 5, 3)
    for i in range(70): o = mesh('pt', pv, pf, plain(('#f0708c', '#e8436f', '#f7a3b4')[i % 3], .6), smooth=True); y = r.uniform(2.6, 7); x, z, p, v = r.uniform(-.6, .6)*y, r.uniform(.2, 4.5), r.uniform(0, 9), r.uniform(.35, .6); bake(o, 'location', lambda t: np.array([x+.3*math.sin(t*1.3+p), y, z-v*t]), 6); bake(o, 'rotation_euler', lambda t: np.array([t*2+p, p, t*1.4]), 6)
    camk([(0, (.5, -.8, 1.35), (0, 8, 2.15)), (T, (-.35, 1.3, 1.6), (.1, 8, 2.6))], 25, 5.6, focus=[(0, 8), (T, 6)], e=lin, shake=.015); return dict(fog=('#e8dccb', 30, 260, .3))
