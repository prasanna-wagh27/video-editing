"""the place: a small airfield on a Sahyadri plateau. Engine stand at the origin on a concrete apron, runway along x at y = 62, valley at -x"""
from heli import *
from valley import vh
X0, Y0, Z0, V_ = 590.0, 30.0, 168.0, 5; RY = 62.0
def _r(x, y): return np.hypot(np.asarray(x, float)/3.0, np.asarray(y, float)-26)
def H(x, y):
    x, y = np.asarray(x, float), np.asarray(y, float); k = ss(_r(x, y), 84, 230); return vh(x+X0, y+Y0, False)*k-Z0*k+(1-k)*(nz(x, y, 40, 4, 3)*.25*ss(_r(x, y), 70, 90)-.10)
def land(trees=1.0, seed=2):
    m = terrain_mat(season='#9bab62', gr=30); a = np.arange(-420, 421, 3.0); X, Y = np.meshgrid(a, a); Z, = cached(('fdA', V_), lambda: [H(X, Y).astype(np.float32)]); cx, cy = (X[:-1,:-1]+X[1:,1:])/2, (Y[:-1,:-1]+Y[1:,1:])/2; r_ = _r(cx, cy) < 90; gridm('ter', X, Y, Z, m, ~r_); gridm('ter0', X, Y, Z, terrain_mat(season='#c4d27e', gr=3.4), r_)
    a = np.arange(-2604, 2605, 14.0); X2, Y2 = np.meshgrid(a, a); Z2, = cached(('fdB', V_), lambda: [H(X2, Y2).astype(np.float32)]); cx = (X2[:-1,:-1]+X2[1:,1:])/2; cy = (Y2[:-1,:-1]+Y2[1:,1:])/2; gridm('ter2', X2, Y2, Z2-2.0, m, ~((np.abs(cx) < 406)&(np.abs(cy) < 406)))
    if trees:
        def pts():
            r = np.random.default_rng(seed); n = 260000; x, y = r.uniform(-1500, 1100, n), r.uniform(-1300, 1300, n); h = H(x, y); e = 3.0; sl = np.hypot(H(x+e, y)-H(x-e, y), H(x, y+e)-H(x, y-e))/(2*e); rr = _r(x, y); ok = (sl < 1.0)&(r.uniform(-.12, .42, n) < nz(x, y, 130, 4, 21)+.50)&(rr > 88)&((rr > 130)|(r.uniform(0, 1, n) < .5)); return np.stack([x, y, h-.4], 1)[ok].astype(np.float32), (r.uniform(.5, 1.0, ok.sum())*np.where(r.uniform(0, 1, ok.sum()) < .06, 1.35, 1)).astype(np.float32)
        P, S = cached(('fdT', seed, V_), pts)
        if trees < 1: k = np.random.default_rng(1).uniform(0, 1, len(P)) < trees; P, S = P[k], S[k]
        forest(P, S, 'for', leaves=700)
def rect(x0, x1, y0, y1, m, z=.013): return mesh('ln', [(x0,y0,z),(x1,y0,z),(x1,y1,z),(x0,y1,z)], [(0,1,2,3)], m, None, False)
def field(trees=1.0, runway=True):
    land(trees); c = concrete('#c6c4bd', 5, 1.15, 0, .8); box('apr', (110, 62, .5), (12,6,-.25), c, None, .05); d = simple('#5c5a55', .9); [rect(x-.015, x+.015, -25, 37, d, .003) for x in range(-40, 66, 6)]; [rect(-43, 67, y-.015, y+.015, d, .003) for y in range(-22, 36, 6)]
    y, w = line('#e8b024'), line('#efede6'); rect(-43, 67, 18.9, 19.1, y); rect(-3.0, 3.6, -2.55, -2.47, y); rect(-3.0, 3.6, 2.47, 2.55, y); rect(-3.0, -2.92, -2.55, 2.55, y); rect(3.52, 3.6, -2.55, 2.55, y)
    if runway:
        box('rw', (500, 40, .5), (20,RY,-.27), asphaltm(5, .75), None, 0); box('tx', (26, 16, .5), (30,40,-.265), asphaltm(5, .8), None, 0); [rect(x, x+18, RY-.35, RY+.35, w, 0.0) for x in range(-180, 240, 34)]; [rect(-228, 268, RY+s*18.5-.3, RY+s*18.5+.3, w, 0.0) for s in (1, -1)]; [rect(-222, -196, RY+s*(2+i*3.4), RY+s*(3.7+i*3.4), w, 0.0) for s in (1, -1) for i in range(4)]
        for x in range(-220, 268, 24):
            for s in (1, -1): revolve('rl', [(.001,.30),(.09,.26),(.11,.05),(.13,0)], glow('#fff1c8', 1.5), None, 12, (x,RY+s*20.4,0), axis='Z')
def hangar(p=(46, 22, 0), yaw=-.5):
    """tin hangar at the edge of the apron"""
    e = empty('hgr', p, None, (0,0,yaw)); tin = pmat(('tinh',), lambda: (lambda n: (n.p(Base_Color=n.mix(n.ramp(n.noise(.6, 5, .7, n.coord()), .4, .7), srgb('#a9b7c2'), srgb('#8794a0')), Roughness=.45, Metallic=.3), n.bump(n.add('TexWave').outputs[0], .3, .03), n.m)[2])(N('tinh'))); prism('hg', [(12*math.cos(q), 9.5*math.sin(q)**.8) for q in np.linspace(0, PI, 28)], -13, 13, tin, e, .02); box('hd', (17,.2,6.6), (0,-13.05,3.3), simple('#39434d', .5, name='hdr'), e, .03); [box('hdl', (.12,.1,6.6), (x,-13.2,3.3), simple('#5b6772', .5, name='hdl'), e, 0) for x in (-4.2, 0, 4.2)]
