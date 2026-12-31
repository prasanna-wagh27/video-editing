"""YB=<work root> python3 scenes.py <scene> <out.png> [w h spp]"""
import sys, time; sys.path.insert(0, __file__.rsplit('/', 1)[0])
from kit import *
import museum as M
SIDE = [(0,-1,'cake','Birthday','2026'),(0,1,'roses','Roses','2026'),(1,-1,'deodar','Himachal','2026'),(1,1,'snow','Himachal','2026'),(2,-1,'lamp','Himachal','2026'),(2,1,'temple','Ganpatipule','2026'),(3,-1,'kayak','Konkan','2026'),(3,1,'dance','Konkan','2026'),(4,-1,'wheel','Random moments','2026'),(4,1,'lights','Random moments','2026'),(5,-1,'saree','Random moments','2026'),(5,1,'wedding','Random moments','2026')]
def hall():
    L = M.hall(6, SIDE, 'hug', ('Our Year', '2026')); M.bench(2.5*M.BAY); [M.rope((s*2.75, y, 0), (s*2.75, y+1.7, 0)) for s in (-1,1) for y in (5.0, 9.6, 14.2)]
    cam((0, .4, 1.75), (0, L, 3.35), 24, 5.6, 12)
def close():
    L = M.hall(4, [(1,1,'snow','Himachal','2026'),(0,1,'roses','Roses','2026'),(2,1,'temple','Ganpatipule','2026')], None); M.rope((2.75, 5.9, 0), (2.75, 7.9, 0)); y = 1.5*M.BAY
    cam((-.55, y-1.7, 1.75), (3.95, y+.06, 2.6), 30, 2.8)
def massif(X, Y):
    def ridged(x, y, o=9, sd=20):
        a = np.zeros_like(x); amp, w = .5, 1.0
        for k in range(o): n, _, _ = vnoise(x, y, sd+k); n = (1-np.abs(2*n-1))**2*w; w = np.clip(n*1.9, 0, 1); a += amp*n; amp *= .5; x, y = 1.62*x-1.22*y+3.7, 1.22*x+1.62*y-9.1
        return a
    wx, _, _ = vnoise(X/1500, Y/1500, 71); wy, _, _ = vnoise(X/1500+9, Y/1500, 72); r = ridged((X+wx*500)/2700+5.2, (Y+wy*500)/2700+1.9)
    pk = lambda x, y, h, q: h*np.exp(-(np.hypot((X-x)/q, (Y-y)/(q*1.2)))**1.25)   # broad cones carry the ridges
    base = np.maximum.reduce([pk(-900, 6200, 3300, 1700), pk(1350, 7600, 3000, 1500), pk(-3000, 5600, 2600, 1500), pk(3300, 6400, 2700, 1500), pk(600, 9400, 2700, 2000)]); near = np.clip((Y-900)/2600, 0, 1)
    return near*(base*(.70+.52*np.minimum(r, .95))+r*420)-190
def snowmat(near):
    N = Nodes('snow'); geo = N.n('NewGeometry'); sp = N.n('SeparateXYZ'); N.l(geo.outputs['Normal'], sp.inputs[0]); nz_ = N.noise(.012, 8); big = N.n('Math', operation='ADD'); N.l(sp.outputs[2], big.inputs[0]); q = N.n('Math', operation='MULTIPLY'); N.l(nz_, q.inputs[0]); q.inputs[1].default_value = .55; N.l(q.outputs[0], big.inputs[1]); f = N.ramp(big.outputs[0], .93, 1.03)
    T3 = lambda f, L, sf='diff': N.tex(f'{PH}/{f}_{sf}.jpg', N.mapped(1/L), sf == 'nor'); rock = N.mix(N.ramp(N.noise(.006, 5), .4, .6), N.mix(.5, T3('cliff_side', 340), T3('rock_face_04', 90)), N.mix(.5, T3('rock_face_03', 300), T3('aerial_rocks_02', 70))); rock = N.mix(1.0, rock, srgb('#8b929f'), 'MULTIPLY'); sn = N.mix(N.noise(.02, 6), srgb('#f1f4fa'), srgb('#dbe4f2')) if not near else N.mix(1.0, N.mix(N.noise(.25, 6), srgb('#f6f8fc'), srgb('#dfe7f3')), N.mix(.55, (1, 1, 1, 1), N.mix(1.0, T3('snow_02', 2.6), (1.25, 1.25, 1.22, 1), 'MULTIPLY')), 'MULTIPLY'); N.set(Base_Color=sn if near else N.mix(f, rock, sn), Roughness=.62, Specular_IOR_Level=.3)
    if near: N.set(Subsurface_Weight=.25, Subsurface_Radius=(.5,.7,1.0), Subsurface_Scale=.12)
    b = N.n('Bump'); b.inputs[0].default_value = .5 if near else .6; b.inputs['Distance'].default_value = .035 if near else 5; N.l(N.noise(3.5 if near else .035, 12), b.inputs['Height']); nm = N.n('NormalMap'); nm.inputs[0].default_value = .9 if near else 1.0; N.l(T3('snow_02', 2.6, 'nor') if near else T3('cliff_side', 340, 'nor'), nm.inputs[1]); N.l(nm.outputs[0], b.inputs['Normal']); N.set(Normal=b.outputs[0]); return N.m
def snow(anim=False):
    world('kloofendal_48d_partly_cloudy_puresky', .8, math.radians(200)); sun(24, 268, 4.3, '#ffe9cc')
    a = np.linspace(-7000, 7000, 1500); b = np.linspace(500, 11000, 1300); X, Y = np.meshgrid(a, b); Z = massif(X, Y); grid('mount', X, Y, Z, snowmat(False))
    a = np.linspace(-60, 60, 900); b = np.linspace(-6, 90, 800); X, Y = np.meshgrid(a, b); n1, _, _ = vnoise(X/14+4, Y/14, 9); n2, _, _ = vnoise(X/3.2, Y/5, 5); n3, _, _ = vnoise(X/.8, Y/1.1, 6); Z = n1*3.2+n2*.75+n3*.07-1.6-np.clip(Y-24, 0, None)**1.5*.07-.06*X
    for i, k in [(i, k) for i in range(30) for k in (0, 1)]: px, py = .15+k*.75+.45*math.sin(i*.2)+(.12 if i % 2 else -.12), 1.6+i*(.62-.04*k)+.2*k; r = np.hypot((X-px)/.14, (Y-py)/.24); Z -= .17*np.exp(-r**4)-.05*np.exp(-(r-1.35)**2*8)
    grid('near', X, Y, Z, snowmat(True)); zat = lambda x, y: float(Z[np.abs(b-y).argmin(), np.abs(a-x).argmin()])
    pole = wood('weathered_planks', 1.0, '#ffffff', 1.4, axis=2); P0, P1 = Vector((-3.6, 9.5, zat(-3.6, 9.5)-.2)), Vector((4.6, 15, zat(4.6, 15)-.2)); tops = []
    for p, h in ((P0, 4.6), (P1, 4.4)): lathe([(0,0),(.05,0),(.035,h),(0,h)], p, pole, 12); tops.append(p+Vector((0,0,h-.05)))
    cols = ['#1f5fd0', '#f4f4f0', '#d3202c', '#1f9a4e', '#f3c21c']
    for j, sag in enumerate((1.1, 1.75)):
        A, B = tops[0]-Vector((0,0,j*.35)), tops[1]-Vector((0,0,j*.35)); pt = lambda t: A.lerp(B, t)-Vector((0,0,sag*4*t*(1-t))); c = D.curves.new('st', 'CURVE'); c.dimensions = '3D'; c.bevel_depth = .008; s = c.splines.new('POLY'); s.points.add(60); [setattr(s.points[i], 'co', (*pt(i/60), 1)) for i in range(61)]; c.materials.append(plain('#e8e2d0', .8)); link(D.objects.new('st', c))
        for i in range(22):
            t0, t1 = (i+.12)/22, (i+.88)/22; V, F = [], []; nn = 8
            for v in range(nn+1):
                for u in range(nn+1): q = pt(t0+(t1-t0)*u/nn); s_ = v/nn; V.append((q.x+.10*s_*math.sin(i*1.7+u*.7+v*.5), q.y-.32*s_*s_-.09*s_*math.sin(u*.9+i+v*.8), q.z-.40*s_+.07*s_*s_))
            F = [(v*(nn+1)+u, v*(nn+1)+u+1, (v+1)*(nn+1)+u+1, (v+1)*(nn+1)+u) for v in range(nn) for u in range(nn)]; mesh('flag', V, F, plain(cols[(i+j*2) % 5], .9, real=('terry_cloth', .35, .9)), smooth=True)
    globals()['ZAT'] = zat
    if anim:
        import anim as A_; rk = A_.scans('namaqualand_boulder_0', sat=.35, val=.8, tint='#c9c6c4'); q = np.random.default_rng(12)
        for i in range(46): y = 7+60*q.uniform()**1.3; x = q.choice([-1, 1])*(1.6+q.uniform(0, .55)*y); o = rk[int(q.integers(len(rk)))]; A_.put(o, (x, y, zat(x, y)-.35*q.uniform(.4, 1)*(1+y*.02)), q.uniform(.35, 1.0)*(1+y*.012)*(.45 if 'cliff' in o.name or 'face' in o.name else 1), (q.normal(0, .1), q.normal(0, .1), q.uniform(0, 6)))
        for i, o in enumerate(x for x in D.objects if x.name.startswith('flag')): wv = o.modifiers.new('w', 'WAVE'); wv.use_normal = False; wv.use_x, wv.use_y = True, True; wv.height = .035; wv.width = .30; wv.narrowness = 4; wv.speed = .012; wv.time_offset = -200
        return
    r = np.random.default_rng(3); fl = mesh('flake', *(lambda b: b)(ico(.5)), plain('#ffffff', .4, emit=.5), smooth=True); fl.hide_render = True
    for i in range(420): d = r.uniform(1.5, 22); o = link(D.objects.new('fl', fl.data)); o.location = (r.uniform(-.55, .55)*d*.75, d, 1.7+r.uniform(-.7, .95)*d*.8); o.scale = (r.uniform(.006, .016),)*3
    cam((0, -1.5, zat(0, -1.5)+1.75), (-.2, 30, 7.6), 27, 5.6, 14)
def ico(r):
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=1, radius=r); V = [tuple(v.co) for v in bm.verts]; F = [[v.index for v in f.verts] for f in bm.faces]; bm.free(); return V, F
if __name__ == '__main__':
    n, out = sys.argv[1:3]; w, h, spp = (int(x) for x in (sys.argv[3:6] or (540, 960, 32))); t = time.time(); reset(); globals()[n](); setup(w, h, spp); print('built', round(time.time()-t)); bpy.context.scene.render.filepath = out; bpy.ops.render.render(write_still=True); print('DONE', round(time.time()-t))
