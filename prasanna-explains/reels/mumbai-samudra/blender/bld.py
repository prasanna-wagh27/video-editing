"""14 Mumbai building models from real geometry (metres): recessed windows, balconies, railings, AC units, drain pipes, tanks, shopfronts. Instanced over the real footprints."""
from scenes import *
SGN = ['#c6282c','#1e6fb8','#e0a019','#1d8a55','#7b2f86','#d9622b','#f0efe8','#0f3c78']
def wallm(kind=0):
    wt = WET[0]
    def f():
        n = N('bwall'); M = n.math;  r = n.add('ObjectInfo').outputs['Random']; o = n.coord('Object'); R = n.add('ValToRGB'); R.color_ramp.interpolation = 'CONSTANT'; P = (['#f0e4c8','#e6bf85','#d3dcda','#d88f66','#f1ece0','#9fc0c6','#e8ab72','#e0cfa8','#c9b296','#8fb4c4','#efd88e','#c97f63'],['#ece8dc','#c3d0da','#c29a72','#e6d3b0','#8fabba','#f0ebde','#cdb594','#dab98a'],['#f3e6c8','#ecd9b4','#f5ecd8','#e9cfa6','#f0dcc0'])[kind] if not wt else ['#d98a96','#6fb0bd','#e6a052','#d8cfa0','#c9655a','#8fb39a','#e0c26a','#a9a3c4','#d9b59a','#7fa3c8']; e = R.color_ramp.elements
        while len(e) < len(P): e.new(.5)
        for i, c in enumerate(P): e[i].position = i/len(P); e[i].color = srgb(c)
        n.l.new(r, R.inputs[0]); pl, _, h = scan(n, 'damaged_plaster' if kind == 0 else 'concrete_wall_006', 5.5, None, 1, n.coord('Object', 1/5.5), .15, 1.5); c = n.mix(.55, pl, R.outputs[0], 'MULTIPLY'); c = n.mix(.74, c, R.outputs[0])
        sv = n.add('CombineXYZ'); st = n.ramp(n.noise(1.0, 5, .7, n.coord('Object', (.9,.9,.05))), .50, .74); c = n.mix(M('MULTIPLY', st, .55), c, srgb('#5d564b')); big = n.ramp(n.noise(.12, 5, .6, o), .42, .7); c = n.mix(M('MULTIPLY', big, .30), c, srgb('#77705f')); sp = n.add('SeparateXYZ'); n.l.new(o, sp.inputs[0]); low = M('SUBTRACT', 1.0, n.rg(sp.outputs[2], .2, 2.6)); c = n.mix(M('MULTIPLY', low, .45), c, srgb('#4c463c')); 
        if wt:
            st2 = n.ramp(n.noise(1.0, 6, .75, n.coord('Object', (1.7,1.7,.07))), .42, .68); c = n.mix(M('MULTIPLY', st2, .72), c, srgb('#33322c')); al = n.ramp(n.noise(.5, 6, .7, o), .52, .70); c = n.mix(M('MULTIPLY', al, .40), c, srgb('#3d4430')); tide = M('SUBTRACT', 1.0, n.rg(M('ADD', sp.outputs[2], M('MULTIPLY', n.noise(.8, 4), .8)), 1.5, 2.4)); c = n.mix(M('MULTIPLY', tide, .7), c, srgb('#3a3024')); c = n.mix(.22, c, srgb('#3c3a36'))
        n.p(Base_Color=c, Roughness=.86 if not wt else M('ADD', .28, M('MULTIPLY', n.rg(n.noise(.7, 5, .6, o), .3, .7), .42)), Specular_IOR_Level=.3 if not wt else .5); n.bump(h, .25, .04); return n.m
    return pmat(('bwall', kind, wt), f)
def glassm(lit=0.0):
    """windows seen from outside: dark room, curtain or open shutter, cell by cell"""
    def f():
        n = N('bglass'); M = n.math; r = n.add('ObjectInfo').outputs['Random']; ck = n.add('VectorMath'); ck.operation = 'FLOOR'; sc = n.coord('Object', (1/1.55,1/1.55,1/3.2)); n.l.new(sc, ck.inputs[0]); wn = n.add('TexWhiteNoise'); wn.noise_dimensions = '4D'; n.l.new(ck.outputs[0], wn.inputs['Vector']); n.l.new(r, wn.inputs['W']); v = wn.outputs['Value']; v2 = M('FRACT', M('MULTIPLY', v, 17.3)); cur = M('GREATER_THAN', v, .58); cc = n.mix(v2, srgb('#c9b892'), srgb('#8fa3a6')); fold = n.noise(1.0, 2, .5, n.coord('Object', (9,9,.2))); cc = n.mix(M('MULTIPLY', fold, .5), cc, srgb('#5c5346')); c = n.mix(M('MULTIPLY', cur, .75), n.mix(v2, srgb('#131a1e'), srgb('#2c3a40')), cc); L_ = M('MULTIPLY', M('LESS_THAN', v2, lit), 1.0)
        ge = n.add('NewGeometry'); dt = n.add('VectorMath'); dt.operation = 'DOT_PRODUCT'; n.l.new(ge.outputs['Incoming'], dt.inputs[0]); n.l.new(ge.outputs['Normal'], dt.inputs[1]); k_ = M('DIVIDE', -2.6, M('MAXIMUM', M('ABSOLUTE', dt.outputs['Value']), .15)); sc2 = n.add('VectorMath'); sc2.operation = 'SCALE'; n.l.new(ge.outputs['Incoming'], sc2.inputs[0]); n.l.new(k_, sc2.inputs['Scale']); ps = n.add('VectorMath'); ps.operation = 'ADD'; n.l.new(ge.outputs['Position'], ps.inputs[0]); n.l.new(sc2.outputs[0], ps.inputs[1]); vr = n.add('TexVoronoi'); vr.distance = 'CHEBYCHEV'; vr.inputs['Scale'].default_value = .75; n.l.new(ps.outputs[0], vr.inputs['Vector']); room = n.mix(n.ramp(vr.outputs['Distance'], .35, .55), n.mix(.80, vr.outputs['Color'], srgb('#4a3d30')), srgb('#0e1214')); c = n.mix(M('MULTIPLY', M('SUBTRACT', 1.0, cur), .45), c, room)
        fd = n.rg(n.add('CameraData').outputs['View Distance'], 500, 2200); c = n.mix(M('MULTIPLY', fd, .65), c, srgb('#5c646a')); L_ = M('MULTIPLY', L_, M('SUBTRACT', 1.0, M('MULTIPLY', fd, .88)))
        n.p(Base_Color=c, Roughness=M('ADD', .10, M('MULTIPLY', cur, .25)), Specular_IOR_Level=.6, Emission_Color=n.mix(v, srgb('#ff9a3c'), srgb('#ffe3a6')), Emission_Strength=M('MULTIPLY', L_, 2.2)); return quiet(n.m)
    return pmat(('bglass', lit), f)
def signm():
    def f():
        n = N('bsign'); q = n.add('NewGeometry').outputs['Random Per Island']; R = n.add('ValToRGB'); R.color_ramp.interpolation = 'CONSTANT'; e = R.color_ramp.elements
        while len(e) < len(SGN): e.new(.5)
        for i, c in enumerate(SGN): e[i].position = i/len(SGN); e[i].color = srgb(c)
        n.l.new(q, R.inputs[0]); t = n.ramp(n.noise(1.0, 2, .5, n.coord('Object', (5,5,2.4))), .52, .56); n.p(Base_Color=n.mix(n.math('MULTIPLY', t, .55), R.outputs[0], srgb('#f3efe2')), Roughness=.5); return n.m
    return pmat(('bsign',), f)
def mats(kind=0, lit=0.0): return [wallm(kind), simple('#cfc8b8', .8, name='btrim', bump=.1), glassm(lit), simple('#3a3d40', .5, .4, name='brail'), simple('#dad9d3', .5, name='bac'), simple('#15171a', .45, name='btank'), simple('#3c2d20', .7, name='bshop', emit='#ffcf90', es=.18+lit), signm(), roofflat(), simple('#1f62b0', .6, name='btarp', bump=.2), simple('#8a8f92', .5, .3, name='bpipe'), simple('#b9c6bb', .3, name='bsolar')]
def roofflat():
    def f():
        n = N('broof'); c, r_, h = scan(n, 'concrete_floor_02', 9, '#c9c2b2', 1, None, .5, 1.25); r = n.add('ObjectInfo').outputs['Random']; r2 = n.math('FRACT', n.math('MULTIPLY', r, 13.7)); R = n.add('ValToRGB'); R.color_ramp.interpolation = 'CONSTANT'; e = R.color_ramp.elements; P = ['#d9cdb8','#c98a66','#e8dcc4','#b7a48c','#d6a07a','#cfd2cc','#dcc7a0']
        while len(e) < len(P): e.new(.5)
        for i, c_ in enumerate(P): e[i].position = i/len(P); e[i].color = srgb(c_)
        n.l.new(r2, R.inputs[0]); c = n.mix(.6, c, R.outputs[0]); c = n.mix(n.math('MULTIPLY', n.ramp(n.noise(.25, 5, .7), .42, .68), .55), c, srgb('#5d5348')); n.p(Base_Color=c, Roughness=.9); return n.m
    return pmat(('broof',), f)
WALL, TRIM, GLASS, RAIL, AC, TANK, SHOP, SIGN, ROOF, TARP, PIPE, SOLAR = range(12)
CUBE = np.array([(-1,-1,-1),(1,-1,-1),(1,1,-1),(-1,1,-1),(-1,-1,1),(1,-1,1),(1,1,1),(-1,1,1)])*.5; CF = np.array([(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)])
class B:
    def __init__(s): s.c, s.s, s.m = [], [], []
    def add(s, x0, x1, y0, y1, z0, z1, m): s.c.append(((x0+x1)/2, (y0+y1)/2, (z0+z1)/2)); s.s.append((abs(x1-x0), abs(y1-y0), abs(z1-z0))); s.m.append(m)
    def side(s, W, D, k):
        """local frame of a facade: u along the wall, o outwards"""
        def put(u0, u1, o0, o1, z0, z1, m):
            if k == 0: s.add(u0-W/2, u1-W/2, -D/2-o1, -D/2-o0, z0, z1, m)
            elif k == 1: s.add(W/2+o0, W/2+o1, u0-D/2, u1-D/2, z0, z1, m)
            elif k == 2: s.add(W/2-u1, W/2-u0, D/2+o0, D/2+o1, z0, z1, m)
            else: s.add(-W/2-o1, -W/2-o0, D/2-u1, D/2-u0, z0, z1, m)
        return put
    def mesh(s, name, kind, lit=0.0, extra=()):
        c, z, m = np.array(s.c), np.array(s.s), np.array(s.m); V = (CUBE[None]*z[:, None]+c[:, None]).reshape(-1, 3); F4 = (CF[None]+np.arange(len(c))[:, None, None]*8).reshape(-1, 4); o = raw(name, V, F4, None, None, None); me = o.data; me.materials.clear(); [me.materials.append(x) for x in mats(kind, lit)]; me.polygons.foreach_set('material_index', np.repeat(m, 6).astype(np.int32)); me.update(); o['uvok'] = 1; o.location = (0,0,-900); return o
def building(seed, W, D, fl, fh=3.15, bay=3.1, style='flat', shop=True, kind=0, fine=True, lit=0.0):
    """style: flat (chajja over windows), balc (balconies every second bay), gallery (chawl, open corridor), deco (long bands), glass (office), tower (stacked balconies, corner fins)"""
    q = np.random.default_rng(seed); b = B(); g0 = 3.9 if shop else 0.0; H = g0+fl*fh; b.add(-W/2+.34, W/2-.34, -D/2+.34, D/2-.34, 0, H, GLASS)
    for k in range(4):
        L = W if k % 2 == 0 else D; p = b.side(W, D, k); nb = max(2, int(round(L/bay))); bw = L/nb; main = k in (0, 2); bal = [(style in ('balc', 'tower') and (i+k) % (2 if style == 'balc' else 3) != 1 and nb > 2 and i not in ((0, nb-1) if style == 'balc' and not main else ())) for i in range(nb)]
        pier = .95 if style != 'glass' else .25
        for i in range(nb+1): x = i*bw; p(max(0, x-pier/2), min(L, x+pier/2), -.34, .0, g0, H, WALL); style == 'tower' and i % 3 == 0 and p(max(0, x-.18), min(L, x+.18), 0, .55, g0, H+1.2, TRIM)
        for f in range(fl+1): z = g0+f*fh; p(0, L, -.34, 0 if f < fl else .02, z-.34 if f else z-.1, min(z+(.90 if style != 'glass' else .55), H+1.05), WALL); p(-.02, L+.02, 0, .07 if style != 'deco' else .55, z-.20, z-.02, TRIM)
        p(0, L, -.20, .03, H+.9, H+1.1, TRIM)
        for f in range(fl):
            z = g0+f*fh
            if style == 'gallery' and main: p(0, L, 0, 1.5, z-.16, z, TRIM); p(0, L, 1.42, 1.48, z+.95, z+1.03, RAIL); p(0, L, 1.42, 1.46, z+.06, z+.14, RAIL); [p(x, x+.05, 1.42, 1.46, z, z+1.0, RAIL) for x in np.arange(.1, L, .42 if fine else 1.0)]; [p(i*bw-.11, i*bw+.11, 1.3, 1.5, z, z+fh, TRIM) for i in range(nb+1)]
            for i in range(nb):
                u0, u1 = i*bw+pier/2, (i+1)*bw-pier/2; um = (u0+u1)/2; r = q.random(6)
                if style == 'glass': p(um-.03, um+.03, -.30, -.02, z+.55, z+fh-.34, RAIL); continue
                fine and p(um-.035, um+.035, -.30, -.20, z+.9, z+fh-.34, TRIM); fine and p(u0, u1, -.30, -.20, z+1.95, z+2.02, TRIM)
                if bal[i] and not (style == 'gallery'):
                    d = 1.25 if style == 'balc' else 1.5; p(i*bw+.12, (i+1)*bw-.12, 0, d, z-.16, z, TRIM); enc = r[0] < .22
                    if enc: p(i*bw+.14, (i+1)*bw-.14, .0, d-.03, z, z+.95, WALL); p(i*bw+.16, (i+1)*bw-.16, .05, d-.08, z+.95, z+fh-.2, GLASS)
                    else:
                        p(i*bw+.14, (i+1)*bw-.14, d-.07, d-.02, z+.98, z+1.05, RAIL); r[1] < .4 and p(i*bw+.14, (i+1)*bw-.14, d-.07, d-.03, z+.05, z+.85, WALL if r[2] < .6 else TARP if r[2] > .94 else TRIM)
                        if r[1] >= .4: [p(x, x+.035, d-.06, d-.03, z, z+1.0, RAIL) for x in np.arange(i*bw+.16, (i+1)*bw-.14, .16 if fine else .5)]
                        [p(x, x+.04, .05, d-.04, z+.05, z+1.02, RAIL) for x in (i*bw+.14, (i+1)*bw-.18)]; r[3] < .25 and p(u0+.1, u0+.1+r[4]*.9+.3, d-.03, d+.02, z+.25, z+.95, SIGN)
                elif r[0] < .75: p(u0-.15, u1+.15, 0, .55, z+fh-.42, z+fh-.34, TRIM)
                if r[2] < .30: x = u0+r[3]*max(.05, u1-u0-.9); p(x, x+.82, .04, .40, z+.20, z+.78, AC); fine and p(x+.16, x+.64, .40, .415, z+.27, z+.72, RAIL)
                if fine and .30 <= r[2] < .50 and not bal[i]: [p(x, x+.03, .02, .05, z+.9, z+fh-.34, RAIL) for x in np.arange(u0, u1, .22)]
        for x in q.choice(nb+1, min(3, nb+1), replace=False): x = np.clip(x*bw+.35, .1, L-.15); p(x, x+.11, .0, .12, .2, H, PIPE)
        if shop:
            for i in range(nb): x0, x1 = i*bw+.12, (i+1)*bw-.12; p(i*bw-.14, i*bw+.14, -.34, .02, 0, g0, WALL); r = q.random(4); p(x0, x1, -.33 if r[0] < .6 else -.06, -.30 if r[0] < .6 else -.03, 0, 2.9, SHOP if r[0] < .6 else PIPE); p(x0, x1, .0, .16, 2.95, 3.68, SIGN); r[1] < .6 and p(x0, x1, .1, 1.5, 2.78, 2.86, SIGN if r[2] < .5 else TARP)
    b.add(-W/2+.2, W/2-.2, -D/2+.2, D/2-.2, H-.12, H+.06, ROOF); sx, sy = q.uniform(-.25, .25)*W, q.uniform(-.2, .2)*D; w_ = min(4.2, W*.4); b.add(sx-w_/2, sx+w_/2, sy-1.8, sy+1.8, H, H+2.8, WALL); b.add(sx-w_/2-.15, sx+w_/2+.15, sy-1.95, sy+1.95, H+2.8, H+2.95, TRIM); b.add(sx-.45, sx+.45, sy-1.84, sy-1.78, H, H+2.1, RAIL)
    for _ in range(int(q.integers(3, 7))):
        x, y = q.uniform(-.38, .38)*W, q.uniform(-.36, .36)*D; t = q.random(); z = H+.05
        if t < .45: b.add(x-.65, x+.65, y-.65, y+.65, z+.45, z+1.9, TANK); [b.add(x+i-.06, x+i+.06, y+j-.06, y+j+.06, z, z+.45, TRIM) for i in (-.5, .5) for j in (-.5, .5)]
        elif t < .62: b.add(x-1.5, x+1.5, y-1.1, y+1.1, z+.5, z+1.9, TRIM)
        elif t < .78: b.add(x-1.9, x+1.9, y-.9, y+.9, z+.7, z+.78, SOLAR)
        elif t < .9: b.add(x-1.9, x+1.9, y-1.5, y+1.5, z+2.2, z+2.28, TARP); [b.add(x+i, x+i+.07, y+j, y+j+.07, z, z+2.2, PIPE) for i in (-1.8, 1.7) for j in (-1.4, 1.3)]
        else: b.add(x-.02, x+.03, y-.02, y+.03, z, z+4.5, PIPE)
    return b.mesh('bm%d' % seed, kind, lit)
SPEC = [ # W, D, floors, style, shop, kind
 (14,11,4,'balc',True,0),(18,12,5,'flat',True,0),(24,11,4,'gallery',True,0),(13,13,7,'balc',False,0),(20,13,7,'deco',True,0),(17,14,9,'flat',False,0),(26,13,7,'balc',True,0),(11,9,2,'flat',True,0),
 (20,16,14,'balc',False,0),(18,18,18,'tower',False,1),(22,18,24,'tower',False,1),(24,20,34,'tower',False,1),(30,18,12,'glass',False,1),(24,22,28,'glass',False,1),(9,7,1,'flat',False,0),(34,14,6,'flat',False,0)]
_MD = {}; WET = [0]
def models(fine=True, lit=0.0, only=None):
    k = (fine, lit)
    if k not in _MD: _MD[k] = [building(100+i, W, D, fl, 3.15 if st != 'glass' else 3.7, 3.1 if st != 'glass' else 2.2, st, sh, kd, fine, lit) for i, (W, D, fl, st, sh, kd) in enumerate(SPEC)]
    return _MD[k]
DIM = np.array([(W, D, (3.9 if sh else 0)+fl*(3.15 if st != 'glass' else 3.7)) for W, D, fl, st, sh, kd in SPEC])
def scat3(name, protos, P, S3, R, idx):
    """instances with their own width, depth and height"""
    o = scatter(name, protos, P, np.ones(len(P)), R=R, idx=idx); a = o.data.attributes.new('s3', 'FLOAT_VECTOR', 'POINT'); a.data.foreach_set('vector', np.asarray(S3, np.float32).ravel()); g = o.modifiers['g'].node_group; ip = next(x for x in g.nodes if x.type == 'INSTANCE_ON_POINTS'); q = g.nodes.new('GeometryNodeInputNamedAttribute'); q.data_type = 'FLOAT_VECTOR'; q.inputs[0].default_value = 's3'; [g.links.remove(l) for l in list(ip.inputs['Scale'].links)]; g.links.new(q.outputs[0], ip.inputs['Scale']); return o
def place(rects, z0, seed=3, fine=True, lit=0.0, name='bldg'):
    """rects = [(x, y, angle, w, d, h)]: best model for each, slightly stretched to the real size"""
    r = np.random.default_rng(seed); R_ = np.array(rects, float); P, S, A, I = [], [], [], []
    for x, y, a, w, d, h in R_:
        if d > w: w, d, a = d, w, a+PI/2
        nc = max(1, int(round(w/30))) if w > 44 else 1; w_ = w/nc
        for c in range(nc): o = (c-(nc-1)/2)*w_; sc = np.abs(np.log(w_/DIM[:,0]))+np.abs(np.log(d/DIM[:,1]))+1.1*np.abs(np.log(h/DIM[:,2]))+r.uniform(0, .55, len(DIM)); i = int(np.argmin(sc)); P.append((x+o*math.cos(a), y+o*math.sin(a), z0)); S.append((w_/DIM[i,0], d/DIM[i,1], np.clip(h/DIM[i,2], .72, 1.9 if DIM[i,2] > 60 else 1.35))); A.append(a+PI*(r.random() < .5)); I.append(i)
    M = models(fine, lit); scat3(name, M, np.array(P), np.array(S), np.array(A), np.array(I)); print('models placed', len(P), 'kinds', len(set(I)), flush=True); return np.array(P), np.array(S), np.array(A), np.array(I)
if __name__ == '__main__':
    reset(); T0[0] = 0; pe.T0[0] = 0; world('kloofendal_48d_partly_cloudy_puresky', rot=250, k=.85, sat=1.3, sun=(34, 235), e=7.5, col='#fff0d8'); M = models(); print([len(o.data.polygons) for o in M]); x = 0
    row = 0
    for i, o in enumerate(M): o.location = (x+DIM[i,0]/2, row*55, 0); x += DIM[i,0]+9; (i == 7) and (row := 1) and (x := 0)
    box('g', (900,900,.1), (0,0,-.05), simple('#9a958a', .9, name='g'), None, 0); cam([(0, (62,-118,34), (80,20,18))], 30, 16); setup(bounces=4); s = C.scene; s.render.resolution_x, s.render.resolution_y, s.cycles.samples = 1280, 800, 8; s.view_settings.exposure = .12; s.frame_set(1); s.render.filepath = sys.argv[1]; bpy.ops.render.render(write_still=True)
