"""Sets and props of the poclain-hisab reel: sunny highway site, basalt quarry, low-bed trailer, big-company site, small site, office, site desk. Real metres, camera looks +y."""
from poclain import *; import env
_h = HERE
SUNP = dict(kind='day', elev=34, az=214, power=3.5, col='#ffdcae', gain=1.0); EVEP = dict(kind='day', elev=15, az=236, power=4.2, col='#ffb877', gain=.95)
ORG, MUR, BLU, RED, GRN = '#ff6a13', '#ffc08a', '#1467d8', '#e0202a', '#12a150'
MURUM = lambda: pbr('soil', .20, .95, 1.0, 'FLAT', mul='#fbe6c0', var=.35); CONC = lambda: pbr('plaster', .30, .85, .35, mul='#e9ebea', splash=True)
P3 = lambda c, r=.4: simple(c, r, coat=.4, name='p3'+c)
def terrain(z=0, relief=1.0, clear=9, seed=0, c=(0,0), m=None, X=26, far=True, Y0=16, st=.16):
    """graded murum: flat where the work goes on, gentle relief outside, wheel ruts"""
    m = m or MURUM()
    def hf(X_, Y_): d = np.hypot((X_-c[0])*.8, Y_-c[1]); return z+(env.fbm(X_, Y_, 7, 4, seed)-.5)*1.3*relief*np.clip((d-clear)/12, 0, 1)+(env.fbm(X_, Y_, .8, 4, seed+3)-.5)*.07*relief-.02
    env.grid('gf', c[0]-X, c[0]+X, c[1]-Y0, c[1]+30, st, hf, m)
    if far: plane('gfar', -400, 400, -70, 47, z-.55, m)
    return hf
def stones(n, area, s=(.03,.14), seed=1, col='#8c6a52', avoid=None):
    r = np.random.default_rng(seed); m = pbr('soil', 1.2, .95, .8, mul=col); B = [env._rock(k, 2, .45) for k in range(4)]; M_ = []
    for k in range(4): o = mesh('rk', *B[k], m); M_.append(o.data); D().objects.remove(o)
    for i in range(n):
        p = (r.uniform(area[0],area[1]), r.uniform(area[2],area[3]))
        if avoid and avoid(p): continue
        o = link(D().objects.new('rk', M_[i % 4])); s_ = r.uniform(*s); o.location = (*p, s_*.25); o.rotation_euler = r.uniform(0,6,3); o.scale = (s_,s_*.9,s_*.7)
def barrier(loc, rot=0, w=1.5, c=ORG):
    def b(e): W = P3('#ffffff'); O = P3(c); [box('bb', (w,.035,.20), (0,0,z), W, e, .01) for z in (.55,.92)]; [mesh('bs', [(x-.12,-.0185,z-.10),(x+.02,-.0185,z-.10),(x+.14,-.0185,z+.10),(x,-.0185,z+.10)], [(0,1,2,3)], O, e, False) for z in (.55,.92) for x in np.arange(-w/2+.14, w/2-.10, .30)]; [box('bl', (.05,.42,.05), (s*(w/2-.15),0,.025), O, e, .01) for s in (-1,1)]; [box('bv', (.05,.05,1.05), (s*(w/2-.15),.03,.53), O, e, .01) for s in (-1,1)]
    return place_(('bar', w, c), b, loc, rot)
def flyover(y=15, x0=-46, x1=46, z=7.2, w=9, gap=None, crane=True):
    """viaduct under construction: piers with hammer heads, box girders, one span missing, starter bars"""
    K = CONC(); st = 11.5; n = int((x1-x0)/st); RB = simple('#8a4a26', .7, .5, name='rebar')
    for i in range(n+1):
        x = x0+i*st; prism('pr', [(-.9,-1),(.9,-1),(.9,z-2.2),(-.9,z-2.2)], y-.9, y+.9, K, None, .12, loc=(x,0,0)); prism('ph', [(-w*.10,z-2.3),(w*.10,z-2.3),(w*.42,z-.9),(w*.42,z-.25),(-w*.42,z-.25),(-w*.42,z-.9)], -1.0, 1.0, K, None, .06, loc=(x,y,0), rot=(0,0,PI/2))
        if i < n and i != gap: box('gd', (st-.10,w*.58,1.35), (x+st/2,y,z+.50), K, None, .05); box('gs', (st-.06,w,.28), (x+st/2,y,z+1.25), K, None, .03); box('gp', (st-.06,.22,.85), (x+st/2,y-w/2+.11,z+1.75), P3('#fff3d2', .6), None, .03); box('gl', (st-.06,.012,.24), (x+st/2,y-w/2-.004,z+1.72), P3((ORG,TL)[i % 2]), None, 0)
        elif i < n: [cyl('rb', (x+s*0+q,y+j,z+.7), (x+q+1.0,y+j,z+.72), .02, RB, None, 6, 0) for q in (0,) for j in np.linspace(-2,2,9) for s in (1,)]
def board(txt, loc, w=2.6, h=1.3, col='#0a5f9e', fg='#ffffff', rot=0, leg=1.1, size=None, sub=None, fgs='#ffe14a', parent=None):
    e = empty('bd', loc, parent, (0,0,rot)); box('b', (w,.06,h), (0,.035,leg+h/2), simple(col, .4, coat=.3, name='bd'+col), e, .03); [box('l', (.09,.07,leg+h*.9), (s*w*.40,.10,(leg+h*.9)/2), P3('#f6f3ea'), e, .01) for s in (-1,1)]; box('r', (w-.10,.004,h-.10), (0,.003,leg+h/2), simple(fg, .5, name='bdr'+fg), e, .0); box('r2', (w-.16,.006,h-.16), (0,.002,leg+h/2), simple(col, .4, coat=.3, name='bd'+col), e, 0)
    label(txt, size or h*.34, (0,-.0035,leg+h*(.62 if sub else .5)), (PI/2,0,0), fg, e, emit=.05); (label(sub, (size or h*.34)*.62, (0,-.0035,leg+h*.25), (PI/2,0,0), fgs, e, emit=.05) if sub else None); return e
def greenery(x=(-30,30), y=24, n=12, palms=True, seed=2):
    r = np.random.default_rng(seed)
    for i in range(n): tree(('mango1','neem1')[i % 2], (r.uniform(*x), y+r.uniform(0,14), -.4), r.uniform(6,10))
    [tree('bush1', (xx+r.uniform(-1,1), y-3+r.uniform(-1.5,1.5), -.2), r.uniform(1.2,2.2)) for xx in np.arange(x[0], x[1], 3.2)]
    if palms: [palm((xx,y-4,-.2), 7+i % 3, i, 1.25) for i, xx in enumerate((x[0]*.62, x[0]*.40, x[1]*.45, x[1]*.7))]
def hwsite(sk=None, fly=True, gap=4, signs=True, trees=True, clear=9, seed=0, rough=1.0, fy=19, heaps=True, Y0=16):
    """the highway site"""
    sky(**{**SUNP, **(sk or {})}); hf = terrain(relief=rough, clear=clear, seed=seed, Y0=Y0); sahyadri(lake=False); plane('fgr', -900, 900, 46, 900, -.7, LAWN())
    if fly: flyover(fy, gap=gap)
    if trees: greenery(y=fy+9)
    if heaps: [env.pile((x,y,-.05), r_, h, s, MURUM()) for x, y, r_, h, s in ((-12.5,9,3.6,2.0,1),(11.5,10.5,4.2,2.3,2),(16,5,2.6,1.4,3))]
    stones(130, (-14,14,-9,14), seed=seed+1, avoid=lambda p: abs(p[0]) < 2.4 and p[1] < 1)
    if signs: [cone(x, y) for x, y in ((-7.5,2.5),(-9.0,4.0),(7.6,4.4),(9.2,5.5))]; barrier((-10.5,5.6,0), .2); barrier((10.6,7.2,0), -.2, c=RED)
    return hf
def road_(y0=-4.6, y1=4.6, z=.04):
    plane('rd', -200, 200, y0, y1, z, pbr('road', .33, .92, 0, 'FLAT')); W = simple('#f7f4ea', .7, name='rdw'); [plane('rl', x, x+2.4, (y0+y1)/2-.07, (y0+y1)/2+.07, z+.006, W) for x in np.arange(-80, 80, 5)]; [plane('re', -200, 200, y-.07, y+.07, z+.006, simple('#ffc928', .7, name='rdy') if y < 0 else W) for y in (y0+.25, y1-.25)]
def hub(e, x, y, R=.52, w=.30, rim='#ffc928'):
    RB = simple('#141516', .85, name='lbt'); RM = P3(rim); revolve('ty', [(R*.55,-w/2),(R*.92,-w/2),(R,-w*.36),(R,w*.36),(R*.92,w/2),(R*.55,w/2)], RB, e, 40, (x,y,R)); revolve('rm', [(.001,-w*.22),(R*.22,-w*.30),(R*.45,-w*.18),(R*.56,-w*.48),(R*.60,-w*.5),(R*.60,w*.5),(R*.56,w*.48),(R*.45,w*.18),(R*.22,w*.30),(.001,w*.22)], RM, e, 36, (x,y,R)); [cyl('nt', (x+R*.33*math.cos(a),y-w*.30,R+R*.33*math.sin(a)), (x+R*.33*math.cos(a),y+w*.30,R+R*.33*math.sin(a)), .022, CHROME(), e, 8, 0) for a in np.linspace(0, 2*PI, 9)[:-1]]
DK_ = .98      # low-bed deck height
def lowbed(loc=(0,0,0), rot=0, cab='#e0202a', poc=True):
    """tractor (from the tipper chassis) with a low-bed semi-trailer, nose +x; the deck is x -12.4..-4.2 behind the tractor"""
    e, bd = env.tipper(loc, rot, False, .12, cab)
    for o in list(bd.children_recursive): D().objects.remove(o, do_unlink=True)
    K = P3('#1c2125', .5); Y = P3('#ffc928'); T = TEAK('#8a4f28'); L = empty('lb', (0,0,0), e)
    prism('gn', [(.9,1.18),(.9,1.42),(-3.3,1.42),(-4.6,DK_),(-12.6,DK_),(-13.4,1.12),(-13.4,.85),(-12.6,.66),(-4.4,.66),(-3.3,1.18)], -.55, .55, Y, L, .03); [box('sb', (8.6,.16,.30), (-8.6,s*1.36,DK_-.15), Y, L, .02) for s in (-1,1)]; [box('pk', (8.5,.30,.05), (-8.6,-1.1+i*.44,DK_-.02), T, L, .006) for i in range(6)]; box('gd', (.10,2.3,.75), (-3.2,0,1.75), Y, L, .02); [box('cr', (.16,2.7,.18), (x,0,DK_-.16), K, L, .02) for x in np.arange(-12.4, -4.4, 1.0)]
    [hub(L, x, s*1.02, .43, .50) for x in (-10.0,-11.0,-12.0) for s in (-1,1)]; [box('rf', (.24,.012,.08), (x,-1.445,DK_-.15), P3((RED,'#ffffff')[i % 2]), L, 0) for i, x in enumerate(np.arange(-12.6, -4.6, .5))]; [prism('rp', [(-13.4,1.05),(-14.6,2.6),(-14.75,2.52),(-13.5,.9)], s*.95-.28, s*.95+.28, Y, L, .01) for s in (-1,1)]
    r = None
    if poc: r = build((-8.4,0,DK_), PI, 0, .15, False); r['root'].parent = e; reach(r, 5.7, .62, 28)
    return e, r
def desk_(sk=None, back='poc', wood='#c98545', warm=11, tw=1.7):
    """teak site desk in the sun, the machine out of focus behind it"""
    sky(**{**SUNP, **(sk or {})}); terrain(relief=.5, clear=8, X=22); sahyadri(lake=False); plane('fgr', -900, 900, 46, 900, -.7, LAWN()); r = None
    if back == 'poc': r = build((2.6,4.6,0), -2.35, -8, .2, False); reach(r, 5.9, 2.6, -30); flyover(23, gap=4)
    elif back == 'office': flyover(23, gap=9)
    greenery(y=30, n=8); [cone(x, y) for x, y in ((-3.2,2.6),(-4.4,4.0),(5.2,2.8))]; barrier((-3.6,5.4,0), .25)
    ttable(0, 0, tw); light('AREA', (-1.0,-1.1,TZ+1.3), warm, '#fff2dc', 1.0, (0,0,TZ)); return r
TZ = .78
def ttable(x=0, y=0, wd=1.7, d=.95):
    e = empty('tbl', (x,y,TZ)); W = TEAK('#c98545'); [box('tp', (wd,d/6-.004,.045), (0,-d/2+d/12+i*d/6,-.0225), W, e, .007) for i in range(6)]; [box('tl', (.07,.07,.74), (sx*(wd/2-.10),sy*(d/2-.09),-.41), W, e, .008) for sx in (-1,1) for sy in (-1,1)]; [box('ta', (wd-.2,.025,.09), (0,sy*(d/2-.09),-.09), W, e, .004) for sy in (-1,1)]; return e
def helmet(loc, col='#ffc928', rot=0, s=1.0):
    e = empty('hm', loc, None, (0,0,rot)); e.scale = (s,)*3; M = P3(col, .25); revolve('h', [(.001,.150),(.05,.147),(.09,.130),(.120,.095),(.135,.045),(.138,.0),(.133,.0),(.130,.045),(.115,.092),(.001,.145)], M, e, 44, axis='Z').scale = (1.12,.95,1); revolve('hb', [(.134,.0),(.158,-.004),(.158,.003),(.134,.010)], M, e, 44, axis='Z').scale = (1.16,.95,1); prism('hr', [(-.13,.05),(-.08,.135),(0,.158),(.08,.135),(.13,.05),(.12,.05),(0,.140),(-.12,.05)], -.014, .014, M, e, .004); return e
def basalt(tint='#3b4048'):
    def f():
        n = N('basalt'); o = n.coord('Object'); g = n.noise(2.4, 8, .66, o); s = n.noise(14, 6, .7, o); c = n.mix(n.ramp(g, .35, .65), srgb('#23272d'), srgb(tint)); c = n.mix(n.math('MULTIPLY', n.ramp(s, .56, .72), .45), c, srgb('#7d8790')); nz = n.add('NewGeometry'); q = n.add('SeparateXYZ'); n.set(q.inputs[0], nz.outputs['Normal']); c = n.mix(n.math('MULTIPLY', n.ramp(q.outputs[2], .75, .98), .55), c, srgb('#a8825f'))
        n.p(Base_Color=c, Roughness=.62, Specular_IOR_Level=.5); n.bump(n.math('ADD', g, n.math('MULTIPLY', s, .35)), .9, .10); return n.m
    return mat(('basalt', tint), f)
def quarry(sk=None, y=11, seed=0):
    """black basalt cutting: stepped, broken face and loose blocks"""
    sky(**{**SUNP, **(sk or {})}); M = basalt(); sm = lambda t: t*t*(3-2*t)
    def hf(X, Y):
        w = env.fbm(X, Y, 5, 4, 2)*5; u = np.clip((Y-y+w)/10, 0, 1); q = u*3; s = (np.floor(q)+sm(np.clip((q % 1)/.22, 0, 1)))/3*(u > 0); blk = np.floor(env.fbm(X*1.3, Y*1.3+X*.4, 2.2, 3, 5)*7)/7
        return s*9.5*(.8+.35*env.fbm(X, Y, 14, 3, 5))+blk*1.7*np.clip(u*5, 0, 1)+(env.fbm(X, Y, .9, 5, 7)-.5)*.35*np.clip(.35+u*4, 0, 1)-.05
    env.grid('face', -34, 34, -14, y+22, .16, hf, M); sahyadri(lake=False); plane('fgr', -900, 900, y+22, 900, 3.0, LAWN()); r = np.random.default_rng(seed); B = [env._rock(k+10, 3, .55) for k in range(5)]; ME = []
    for k in range(5): o = mesh('bs', *B[k], M, angle=22); ME.append(o.data); D().objects.remove(o)
    def rock(loc, s, rot=None): o = link(D().objects.new('bs', ME[int(r.integers(5))])); o.location = loc; o.rotation_euler = r.uniform(0,6,3) if rot is None else rot; o.scale = (s,s*.85,s*.75); return o
    for i in range(110):
        p = (r.uniform(-13,13), r.uniform(-8,8.5)); s = float(r.uniform(.06,.30))*(1 if r.random() < .85 else 2.2)
        if abs(p[0]) < 3.4 and p[1] < 3: s *= .3
        rock((*p, s*.2), s)
    return hf, rock
def spray(c0, f0, f1, dirs, n=46, col='#1b1410', s=(.012,.035), sp=5.0, seed=1, g=9.8, T=.55, rough=.15):
    """jets of droplets from c0; dirs = [(x,y,z)...] unit-ish"""
    r = np.random.default_rng(seed); M = simple(col, rough, coat=1, name='sp'+col); k = ell('dr', (0,0,-9), (1,1,1), M, None, 10)
    for i in range(n):
        o = link(D().objects.new('dr', k.data)); d = Vector(dirs[i % len(dirs)])+Vector(r.normal(0,.14,3)); ph = r.uniform(0,1); v = sp*r.uniform(.65,1.1); z = r.uniform(*s); o.scale = (z,z,z*1.5)
        for f in range(int(f0)-1, int(f1)+3): t = (f-f0)/30; u = ((t/T+ph) % 1)*T; on = t >= u; p = Vector(c0)+d*v*u+Vector((0,0,-.5*g*u*u)); o.location = p if on else (0,0,-9); o.keyframe_insert('location', frame=f)
        linear(o)
def flying(c0, f0, n=40, mats=None, sp=(1,4), up=(1.5,5), s=(.02,.09), seed=2, floor=0, spread=1.0, dur=34, dirx=0):
    """a burst of chunks at frame f0 from c0, bouncing to rest"""
    r = np.random.default_rng(seed); m = mats or MURUM(); B = [env._rock(k, 2, .5) for k in range(3)]; ME = []
    for k in range(3): o = mesh('fc', *B[k], m, angle=22); ME.append(o.data); D().objects.remove(o)
    for i in range(n):
        o = link(D().objects.new('fc', ME[i % 3])); a = r.uniform(0,6.28); v = r.uniform(*sp); V = Vector((math.cos(a)*v*spread+dirx, math.sin(a)*v*spread, r.uniform(*up))); z = float(r.uniform(*s)); o.scale = (z,)*3; w = r.uniform(-9,9,3); p = Vector(c0); o.hide_render = True; o.keyframe_insert('hide_render', frame=f0-1); o.hide_render = False; o.keyframe_insert('hide_render', frame=f0)
        for f in range(0, dur):
            if f % 2 == 0 or p.z <= floor: o.location = p; o.rotation_euler = tuple(w*f/30); o.keyframe_insert('location', frame=f0+f); o.keyframe_insert('rotation_euler', frame=f0+f)
            if p.z <= floor and V.z < 0: V = Vector((V.x*.35, V.y*.35, -V.z*.25)); p.z = floor; w = w*.4
            p = p+V/30; V.z -= 9.8/30
        linear(o)
def dust(loc, f0, f1, n=8, s=.5, rise=.9, col='#cfb9a4', op=.5, spread=.8, seed=3, life=36):
    """soft tinted puffs, born over f0..f1, always facing the camera"""
    im = os.path.join(AS, 'tex', 'puff.png'); r = np.random.default_rng(seed)
    for i in range(n):
        m = N('dst%d_%d' % (seed, i)); t = m.tex(im, m.coord('UV')); v = m.add('Value'); m.p(Base_Color=srgb(col), Roughness=1, Specular_IOR_Level=0, Alpha=m.math('MULTIPLY', t.outputs[1], v.outputs[0])); o = mesh('dp', [(-1,-1,0),(1,-1,0),(1,1,0),(-1,1,0)], [(0,1,2,3)], m.m, None, False, uv=[(0,0),(1,0),(1,1),(0,1)]); o['face'] = 1; o.visible_shadow = False; FACE_.append(o); b = f0+(f1-f0)*i/max(1, n-1); d = r.normal(0, spread, 3)
        for k in range(6): u = k/5; o.location = (loc[0]+d[0]*(.3+u), loc[1]+d[1]*.5*(.3+u), loc[2]+abs(d[2])*.2+rise*u**.7); z = s*(.35+1.9*u**.6); o.scale = (z*(1 if i % 2 else -1),z,z); o.keyframe_insert('location', frame=b+life*u); o.keyframe_insert('scale', frame=b+life*u); v.outputs[0].default_value = op*min(1, u*5)*(1-u)**1.1; v.outputs[0].keyframe_insert('default_value', frame=b+life*u)
        for ff, hh in ((b-120, True), (b, False), (b+life, True)): o.hide_render = hh; o.keyframe_insert('hide_render', frame=ff)
        linear(o)
FACE_ = []
def face_cam(c):
    for o in FACE_:
        try: k = o.constraints.new('COPY_ROTATION'); k.target = c
        except ReferenceError: pass
    FACE_.clear()
def crane_(loc, h=26, jib=24, rot=0, col='#ffc928'):
    """tower crane of lattice bars"""
    e = empty('tc', loc); M = P3(col, .45); w = .8; V, F_ = [], []
    def bar(a, b, t=.09, par=e): cyl('br', a, b, t, M, par, 6, 0)
    for x in (-w,w):
        for y in (-w,w): bar((x,y,0), (x,y,h), .10)
    n = int(h/2)
    for i in range(n):
        z0, z1 = i*2, i*2+2; [bar(a, b, .05) for a, b in (((-w,-w,z0),(w,-w,z1)),((w,w,z0),(-w,w,z1)),((-w,w,z0),(-w,-w,z1)),((w,-w,z0),(w,w,z1)))]
    S = empty('tcs', (0,0,h), e, (0,0,rot)); [bar(a, b, .09, S) for a, b in (((-8,-.6,.6),(jib,-.6,.6)),((-8,.6,.6),(jib,.6,.6)),((-2,0,1.9),(jib,0,1.7)),((0,0,0),(0,0,5)),((0,0,5),(jib*.7,0,1.8)),((0,0,5),(-7.5,0,.7)))]
    for i in range(int(jib/1.5)): x = i*1.5; [bar((x,s*.6,.6), (x+.75,0,1.75), .045, S) or bar((x+.75,0,1.75), (x+1.5,s*.6,.6), .045, S) for s in (-1,1)]
    box('cwt', (2.2,1.4,1.8), (-7,0,-.2), CONC(), S, .05); box('cb', (1.4,1.2,1.7), (1.2,-1.1,-.4), P3('#ffffff'), S, .08); cyl('hk', (jib*.62,0,.4), (jib*.62,0,-7), .04, BLACK(), S, 8, 0); box('hk2', (.5,.3,.7), (jib*.62,0,-7.2), P3(RED), S, .05); bake(e); return e, S
def siteoff(loc, rot=0, txt='कॉन्ट्रॅक्टर ऑफिस', col='#1467d8', shut=True):
    """portable site cabin with door and steps"""
    e = empty('of', loc, None, (0,0,rot)); W = P3('#fdf6e6', .5); B = P3(col); box('b', (5.4,2.6,2.7), (0,1.3,1.75), W, e, .04); [box('rb', (.05,.03,2.5), (x,-.012,1.75), P3('#efe4cc', .5), e, .01) for x in np.arange(-2.5, 2.6, .28) if not (-.75 < x < .75) and not (1.05 < x < 2.35)]; box('rf', (5.7,3.0,.14), (0,1.25,3.15), B, e, .03); box('bs', (5.5,2.7,.20), (0,1.3,.32), B, e, .02); [box('ft', (.3,.3,.25), (x,y,.12), CONC(), e, .02) for x in (-2.4,0,2.4) for y in (.2,2.3)]
    box('df', (1.25,.05,2.25), (0,-.02,1.52), P3('#ffffff'), e, .01); box('dr', (1.10,.06,2.12), (0,-.035,1.47), B, e, .015); box('dh', (.05,.07,.30), (.42,-.09,1.45), CHROME(), e, .01); box('wf', (1.2,.05,1.0), (1.7,-.02,1.95), P3('#ffffff'), e, .01); box('wg', (1.08,.03,.88), (1.7,-.045,1.95), simple('#16323f', .05, coat=1, name='wgl'), e, 0); [box('st', (1.4,.30,.14), (0,-.20-.28*i,.33-.13*i), CONC(), e, .01) for i in range(3)]; box('sgn', (3.4,.06,.62), (0,-.10,3.55), P3('#ffc928'), e, .02); label(txt, .34, (0,-.135,3.55), (PI/2,0,0), INK_, e); return e
def lock(loc, s=1.0, col='#f0a818', parent=None):
    e = empty('lk', loc, parent); e.scale = (s,)*3; M = P3(col, .25); prism('b', [(-.16,-.28),(.16,-.28),(.18,-.24),(.18,-.02),(.16,.02),(-.16,.02),(-.18,-.02),(-.18,-.24)], -.07, .07, M, e, .02, seg=3); tube('sh', [(-.11,0,-.01),(-.11,0,.12),(-.07,0,.21),(0,0,.24),(.07,0,.21),(.11,0,.12),(.11,0,-.01)], .026, CHROME(), e, 5); cyl('kh', (0,-.074,-.10), (0,-.060,-.10), .032, BLACK(), e, 20, 0); box('kh2', (.022,.014,.09), (0,-.067,-.155), BLACK(), e, 0); return e
def pumpmodel(loc, rot=0, s=1.0, broke=True):
    """axial piston hydraulic pump: flange, ribbed body, ports, shaft"""
    e = empty('hp', loc, None, (0,0,rot)); e.scale = (s,)*3; M = P3('#2f7fd0', .35); S = simple('#c9ced2', .22, 1.0, name='stl'); revolve('fl', [(.001,-.20),(.15,-.20),(.15,-.165),(.001,-.165)], S, e, 40, (0,0,.15), axis='Y'); revolve('bd', [(.001,-.165),(.105,-.165),(.125,-.14),(.125,.05),(.115,.08),(.115,.14),(.095,.17),(.001,.17)], M, e, 44, (0,0,.15), axis='Y'); [revolve('rb', [(.118,y-.007),(.136,y-.007),(.136,y+.007),(.118,y+.007)], M, e, 44, (0,0,.15), axis='Y') for y in np.linspace(-.12, .04, 6)]; cyl('sh', (0,-.32,.15), (0,-.20,.15), .028, S, e, 22, .005); [cyl('sp', (.028*math.cos(a),-.31,.15+.028*math.sin(a)), (.028*math.cos(a),-.23,.15+.028*math.sin(a)), .005, S, e, 6, 0) for a in np.linspace(0,2*PI,11)[:-1]]; [cyl('blt', (.128*math.cos(a),-.215,.15+.128*math.sin(a)), (.128*math.cos(a),-.195,.15+.128*math.sin(a)), .014, BLACK(), e, 6, 0) for a in (.785,2.356,3.927,5.498)]; [cyl('pt', (sx*.10,.02,.15), (sx*.185,.02,.15), .045, S, e, 26, .006) for sx in (-1,1)]; [box('ft', (.05,.05,.04), (sx*.07,y,.02), M, e, .01) for sx in (-1,1) for y in (-.12,.08)]; return e
def paper(w, h, hd, col, loc, rot=0, rows=(), big=None, bigcol=RED, tilt=0, foot=None, parent=None, hs=None):
    """a printed bill lying flat (tilt=0) or standing (tilt=PI/2)"""
    e = empty('pp', loc, parent, (tilt,0,rot)); box('p', (w,h,.004), (0,0,0), simple('#fffdf4', .8, name='bp'), e, .001); hh = h*.17; box('ph', (w,hh,.0044), (0,h/2-hh/2,.0001), simple(col, .5, name='ph'+col), e, .001); label(hd, hs or hh*.55, (0,h/2-hh/2,.0040), (0,0,0), '#ffffff', e); y = h/2-hh-h*.10; sz = h*.075
    for l, v, c in rows: label(l, sz, (-w*.44,y,.0032), (0,0,0), '#33414c', e, align='LEFT'); label(v, sz*1.05, (w*.44,y,.0032), (0,0,0), c, e, align='RIGHT', fn='Anek-800.ttf' if False else 'Anek-700.ttf'); box('ln', (w*.90,.0015,.0003), (0,y-sz*.95,.0021), simple('#cfd6da', .8, name='pln'), e, 0); y -= sz*1.95
    if big: label(big, h*.155, (0,y-h*.05,.0032), (0,0,0), bigcol, e)
    if foot: label(foot, h*.07, (0,-h*.42,.0032), (0,0,0), col, e)
    return e
def stamp_(txt, sz, col=RED, parent=None, loc=(0,0,.006), rot=.16): e = empty('sm', loc, parent, (0,0,rot)); label(txt, sz, (0,0,0), (0,0,0), col, e, border=col, bg='#fffdf4', pad=(.5,.22), rad=.18, fn='Anek-700.ttf'); return e
def lineup(who, clip='m_idle_neutral_01'):
    for i, k in enumerate(who): people.person(k, clip, ((i-(len(who)-1)/2)*.75,0,0), 0, 1, 10); label(k, .14, ((i-(len(who)-1)/2)*.75,-.2,2.05), (PI/2,0,0), '#000000')
