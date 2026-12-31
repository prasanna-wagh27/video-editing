"""the places: a concrete helipad on a Sahyadri plateau next to a deep valley (terrain shapes from the Missing Link reel). World origin = centre of the pad, +x to the plateau, the valley lies at -x"""
from heli import *
from valley import vh
X0, Y0 = 590.0, 30.0; V_ = 3; Z0 = 168.0
def H(x, y):
    x, y = np.asarray(x, float), np.asarray(y, float); r = np.hypot(x, y); h = vh(x+X0, y+Y0, False)-Z0; k = ss(r, 34, 120); return h*k+(1-k)*(nz(x, y, 40, 4, 3)*.35*ss(r, 11, 30)-.06)
def land(trees=1.0, season='#9bab62', gr=30, near=True, seed=2, far=True):
    m = terrain_mat(season=season, gr=gr); a = np.arange(-420, 421, 3.0); X, Y = np.meshgrid(a, a); Z, = cached(('padA', V_, X0, Y0, Z0), lambda: [H(X, Y).astype(np.float32)]); r_ = np.hypot((X[:-1,:-1]+X[1:,1:])/2, (Y[:-1,:-1]+Y[1:,1:])/2) < 60; gridm('ter', X, Y, Z, m, ~r_); gridm('ter0', X, Y, Z, terrain_mat(season='#c4d27e', gr=3.4), r_)
    q = 14.0; a = np.arange(-2604, 2605, q); X2, Y2 = np.meshgrid(a, a); Z2, = cached(('padB', V_, X0, Y0, Z0), lambda: [H(X2, Y2).astype(np.float32)]); cx = (X2[:-1,:-1]+X2[1:,1:])/2; cy = (Y2[:-1,:-1]+Y2[1:,1:])/2; gridm('ter2', X2, Y2, Z2-2.0, m, ~((np.abs(cx) < 406)&(np.abs(cy) < 406)))
    if trees:
        def pts():
            r = np.random.default_rng(seed); n = 260000; x, y = r.uniform(-1500, 1100, n), r.uniform(-1300, 1300, n); h = H(x, y); e = 3.0; sl = np.hypot(H(x+e, y)-H(x-e, y), H(x, y+e)-H(x, y-e))/(2*e); rr = np.hypot(x, y); ok = (sl < 1.0)&(r.uniform(-.12, .42, n) < nz(x, y, 130, 4, 21)+.50)&(rr > 48)&((rr > 95)|(r.uniform(0, 1, n) < .35)); return np.stack([x, y, h-.4], 1)[ok].astype(np.float32), (r.uniform(.5, 1.0, ok.sum())*np.where(r.uniform(0, 1, ok.sum()) < .06, 1.35, 1)).astype(np.float32)
        P, S = cached(('padT', seed, V_, X0, Y0, Z0), pts)
        if trees < 1: k = np.random.default_rng(1).uniform(0, 1, len(P)) < trees; P, S = P[k], S[k]
        forest(P, S, 'for', leaves=700)
def blades_(c, r, n=60000, h=(.06, .22), seed=4, hole=9.6):
    """grass blades around point c, off the pad"""
    q = np.random.default_rng(seed); t, d = q.uniform(0, 2*PI, n), r*np.sqrt(q.uniform(0, 1, n)); x, y = c[0]+d*np.cos(t), c[1]+d*np.sin(t); k = (np.maximum(np.abs(x), np.abs(y)) > hole)&(nz(x, y, 3, 3, 7) > -.30+q.uniform(-.2, .2, n)); x, y = x[k], y[k]; z = H(x, y)-.02; m = len(x); a = q.uniform(0, 2*PI, m); H_ = q.uniform(*h, m); w = .008+.008*q.uniform(0, 1, m); b = q.normal(0, .35, (2, m))*H_; ca, sa = np.cos(a)*w, np.sin(a)*w
    V = np.stack([np.stack([x-ca, y-sa, z], 1), np.stack([x+ca, y+sa, z], 1), np.stack([x+ca*.7+b[0]*.4, y+sa*.7+b[1]*.4, z+H_*.6], 1), np.stack([x-ca*.7+b[0]*.4, y-sa*.7+b[1]*.4, z+H_*.6], 1), np.stack([x+b[0], y+b[1], z+H_], 1)], 1).reshape(-1, 3); i = (np.arange(m)*5).tolist(); Fq = [(j, j+1, j+2, j+3) for j in i]+[(j+3, j+2, j+4) for j in i]
    def gm(): N_ = N('blade'); o = N_.coord('Object'); N_.p(Base_Color=N_.mix(N_.ramp(N_.noise(1.7, 4, .7, o), .35, .65), srgb('#6d8a35'), srgb('#b3b158')), Roughness=.6, Specular_IOR_Level=.25); return N_.m
    return mesh('turf', V.tolist(), Fq, pmat(('blade',), gm), None, True)
def pad():
    c = concrete('#c6c4bd', 5, 1.15, 0, .8); box('pad', (18, 18, .5), (0,0,-.25), c, None, .05)
    for u in (-3, 3): box('jt', (.03,17.9,.01), (u,0,.0), simple('#5c5a55', .9), None, 0); box('jt', (17.9,.03,.01), (0,u,.0), simple('#5c5a55', .9), None, 0)
    w, y = line('#efede6'), line('#e8b024'); P = lambda n, r0, r1, z, m: mesh(n, [(r*math.cos(2*PI*i/96), r*math.sin(2*PI*i/96), z) for i in range(96) for r in (r0, r1)], [(2*i, 2*i+1, (2*i+3) % 192, (2*i+2) % 192) for i in range(96)], m, None, False); P('rg', 6.6, 7.0, .012, y); q = lambda x0, x1, y0, y1, m, z=.013: mesh('ln', [(x0,y0,z),(x1,y0,z),(x1,y1,z),(x0,y1,z)], [(0,1,2,3)], m, None, False)
    q(-2.0, 2.0, 1.1, 1.75, w); q(-2.0, 2.0, -1.75, -1.1, w); q(-.32, .32, -1.1, 1.1, w)
    for s in (1, -1): q(-8.7, 8.7, s*8.45-.1, s*8.45+.1, w); q(s*8.45-.1, s*8.45+.1, -8.7, 8.7, w)
    for i in range(16): a = i*PI/8+PI/16; k = 8.75/max(abs(math.cos(a)), abs(math.sin(a))); revolve('pl', [(.001,.09),(.05,.075),(.075,.02),(.09,0)], glow('#5dff9a', 1.6), None, 14, (k*math.cos(a), k*math.sin(a), 0), axis='Z')
def sock(p=(-13, 11, 0), yaw=.5):
    e = empty('sock', p, None, (0,0,yaw)); cyl('sp', (0,0,-.5), (0,0,4.6), .05, simple('#e7e7e4', .4, .3), e, 14)
    for i in range(5): revolve('sw', [(.36-.045*i, .62*i), (.36-.045*(i+1), .62*(i+1))], simple(('#e2521f', '#f1efe9')[i % 2], .8, name='sockm%d' % (i % 2)), e, 24, (.1,0,4.45), (0,PI/2+.16,0), 'Z')
def hut(p=(24, 22, 0), yaw=-2.3):
    """small ground office with a tin roof"""
    e = empty('hut', p, None, (0,0,yaw)); w = concrete('#e4dccb', 4, 1.3); box('hw', (6,4,2.9), (0,0,1.45), w, e, .04); prism('hr', [(-3.6,2.9),(3.6,2.9),(3.6,3.05),(0,4.1),(-3.6,3.05)], -2.6, 2.6, pmat(('tin',), lambda: (lambda n: (n.p(Base_Color=srgb('#a5442f'), Roughness=.45, Metallic=.2), n.bump(n.add('TexWave').outputs[0], .4, .03), n.m)[2])(N('tin'))), e, .02); box('hd', (1,.08,2.1), (-1.4,-2.02,1.05), simple('#38506b', .45, name='hdoor'), e, .02); [box('hwn', (1.1,.06,1.0), (x,-2.02,1.65), simple('#101820', .08, coat=.6, name='hglass'), e, .02) for x in (.5, 2.0)]
def pads(near=True, trees=1.0, grass=None, props=True, **k):
    land(trees, **k); pad()
    if props: sock(); hut()
    if grass: blades_(*grass)
