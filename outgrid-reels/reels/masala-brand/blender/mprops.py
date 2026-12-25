"""Sets and props of the masala-brand reel: spice pouches, powders and whole spices, grinder / blender / packing machine, conveyor, shed,
kirana shops and market street, cheque, ledger, bedroom, tea stall, shutter unit, wooden pawns. Shares the library of the earlier Cycles reels."""
import sys, os
_MB = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.abspath(_MB+'/../../olakhiche-kaam/blender'))
import props; from props import *
import sets
HERE = _MB; UI = os.path.abspath(_MB+'/../ui'); props.UI = UI
sets.print_tex = lambda: UI+'/carton.png'   # our own print on the cartons
SS = lambda r=.28: textured('metal-color.jpg', 'metal-normal.jpg', 1.4, r, '#c9cdd0', .55, nstr=.25, name='ssteel') if False else mat(('ss', r), lambda: (lambda n: (n.p(Base_Color=n.mix(n.ramp(n.noise(5, 5, .6, n.coord('Object', (1,1,9))), .35, .7), srgb('#a9aeb2'), srgb('#c6cacd')), Roughness=r, Metallic=1.0), n.m)[1])(N('ss')))
RED, YEL, BRN, GRN = '#b01c0c', '#dc9208', '#6a3f1c', '#7f7a2c'
def uvfix(o, fn):
    """uv from vertex position (mesh() may flip faces, which reorders loops)"""
    me = o.data; L = me.uv_layers[0] if me.uv_layers else me.uv_layers.new()
    for l in me.loops: L.data[l.index].uv = fn(me.vertices[l.vertex_index].co)
    return o
# ------------------------------------------------------------------ pouches
def pouch_mesh(kind, w=.15, h=.215, th=.045):
    k = ('pouch', kind)
    if k in MESHC and MESHC[k].name in D().meshes: return MESHC[k]
    nx, ny = 14, 20; V, F_, uv, r = [], [], [], np.random.default_rng(3)
    def prof(u, v):   # half thickness: sealed at the sides and top, widest low down
        a = (1-abs(2*u-1)**3.2); b = min(1, v/.06)**.5*(1-max(0, (v-.10)/.80)**1.7) if v < .90 else 0; return max(.0008, th/2*a*max(0, b))
    for s in (-1, 1):
        for j in range(ny+1):
            for i in range(nx+1):
                u, v = i/nx, j/ny; q = prof(u, v); wr = .0016*math.sin(u*23+v*9)*math.sin(v*17+u*5)*(q > .002); V.append(((u-.5)*w*(1-.035*math.sin(v*PI)), s*(q+wr), v*h))
    n1 = (nx+1)*(ny+1)
    for s in range(2):
        for j in range(ny):
            for i in range(nx):
                a = s*n1+j*(nx+1)+i; q = (a, a+1, a+nx+2, a+nx+1); F_.append(q if s == 0 else q[::-1])
    for j in range(ny): a, b = j*(nx+1), j*(nx+1)+nx; F_ += [(a, a+nx+1, a+nx+1+n1, a+n1), (b+n1, b+nx+1+n1, b+nx+1, b)]
    for i in range(nx): F_ += [(i+1, i, i+n1, i+1+n1), (ny*(nx+1)+i, ny*(nx+1)+i+1, ny*(nx+1)+i+1+n1, ny*(nx+1)+i+n1)]
    me = D().meshes.new('pouch'); me.from_pydata(V, [], F_); L = me.uv_layers.new()
    for l in me.loops:
        x, y, z = V[l.vertex_index]; i = l.vertex_index % n1 % (nx+1); u = i/nx; L.data[l.index].uv = (u if y < 0 else 1-u, z/h)
    me.polygons.foreach_set('use_smooth', [True]*len(me.polygons)); n = N('pouch'+kind); t = n.tex(f'{UI}/pouch_{kind}.png', n.coord('UV')); n.p(Base_Color=t.outputs[0], Roughness=.34, Coat_Weight=.35, Coat_Roughness=.18); n.bump(n.noise(16, 3, .5, n.coord('Object')), .22, .010); me.materials.append(n.m); me.update(); MESHC[k] = me; return me
def pouch(kind, loc=(0,0,0), rot=0, parent=None, s=1.0, tilt=0):
    o = link(D().objects.new('pouch', pouch_mesh(kind)), parent); o.location = loc; o.rotation_euler = (tilt,0,rot); o.scale = (s,)*3; return o
KIND = ('red','yel','brn')
def pouch_row(x0, x1, y, z, step=.165, rows=1, parent=None, s=1.0, seed=0, rot=0, kinds=KIND, block=1):
    r = np.random.default_rng(seed); out = []; n = int((x1-x0)/(step*s))+1
    for j in range(rows):
        for i in range(n): out.append(pouch(kinds[(i//block) % len(kinds)], (x0+i*step*s,y+j*.055*s,z), rot+r.normal(0, .05), parent, s, -.03))
    return out
# ------------------------------------------------------------------ powders and whole spices
def powder(col):
    def f():
        n = N('pwd'+col); v = n.coord('Object'); c = srgb(col); n1 = n.noise(35, 6, .75, v); n2 = n.noise(420, 3, .7, v); d = tuple(q*.45 for q in c[:3])+(1,); l = tuple(min(1, q*1.45+.01) for q in c[:3])+(1,)
        n.p(Base_Color=n.mix(n.math('MULTIPLY', n.ramp(n2, .3, .7), .6), n.mix(n1, d, c), l), Roughness=.97, Specular_IOR_Level=.1); n.bump(n.math('ADD', n.math('MULTIPLY', n1, .7), n.math('MULTIPLY', n2, .35)), .8, .010); return n.m
    return mat(('pwd', col), f)
def heap(loc, r, h, col, parent=None, seed=0, sharp=1.25, fit=False):
    """loose powder cone, base at loc; fit=True keeps the outer edge an exact circle of radius r (for bowls)"""
    na, nr = 64, 22; rg = np.random.default_rng(seed); ph = rg.uniform(0, 6, 6); V, F_ = [(0,0,h)], []
    for j in range(1, nr+1):
        t = j/nr
        for i in range(na):
            a = 2*PI*i/na; k = 1+.05*math.sin(2*a+ph[0])+.035*math.sin(5*a+ph[1])+.02*math.sin(9*a+ph[2]); k = 1+(k-1)*(1-t**3) if fit else k; z = h*(math.sqrt((1-t)**2*sharp**2*.64+.012)-.11*(1-0*t))/(math.sqrt(sharp**2*.64+.012)-.11); q = noise.noise(Vector((math.cos(a)*t*4+seed, math.sin(a)*t*4, 0)))*h*.05
            V.append((r*t*k*math.cos(a), r*t*k*math.sin(a), max(0, z+q*(t < .97)*(t > .1))))
    for i in range(na): F_.append((0, 1+i, 1+(i+1) % na))
    for j in range(nr-1):
        for i in range(na): a, b = 1+j*na, 1+(j+1)*na; F_.append((a+i, b+i, b+(i+1) % na, a+(i+1) % na))
    return mesh('heap', V, F_, powder(col), parent, True, loc=loc, angle=80)
def bowl(loc, r=.10, m=None, parent=None, h=None):
    h = h or r*.55; m = m or BRASS(); return revolve('bowl', [(.001,.004),(r*.45,.004),(r*.75,h*.30),(r*.95,h*.75),(r,h),(r*1.03,h),(r*1.03,h*.96),(r*.80,h*.26),(r*.50,0),(.001,0)], m, parent, 48, loc, axis='Z', angle=60)
def bowl_of(loc, r, col, seed=0, parent=None, m=None, k=1.0):
    e = empty('bo', loc, parent); bowl((0,0,0), r, m, e); heap((0,0,r*.36), r*.917, r*.70*k, col, e, seed, fit=True); return e
def chilli_mesh(j=0):
    k = ('chl', j)
    if k in MESHC and MESHC[k].name in D().meshes: return MESHC[k]
    r = np.random.default_rng(j+3); e = empty('ch'); n, m = 18, 10; V, F_ = [], []; bend = r.uniform(.5, 1.2)
    for i in range(n+1):
        t = i/n; R = .0085*math.sin(PI*min(1, .22+t*.80))**.7*(1-t*.55)+.0005; c = Vector((.085*t, .018*bend*math.sin(t*2.3), .004*math.sin(t*5+j)))
        for q in range(m): a = 2*PI*q/m; w = 1+.22*math.sin(3*a+t*9+j)+.10*math.sin(t*31+q); V.append((c.x, c.y+R*w*math.cos(a), c.z+R*w*math.sin(a)*.8))
    for i in range(n):
        for q in range(m): F_.append((i*m+q, i*m+(q+1) % m, (i+1)*m+(q+1) % m, (i+1)*m+q))
    def f(): n_ = N('chilli'); v = n_.coord('Object'); n_.p(Base_Color=n_.mix(n_.noise(60, 4, .6, v), srgb('#5e0a08'), srgb('#b3150e')), Roughness=.32, Coat_Weight=.3); n_.bump(n_.noise(140, 3, .6, v), .35, .003); return n_.m
    mesh('c', V, F_, mat('chm', f), e, True, angle=80); tube('s', [(.001,0,0),(-.010,.001,.001),(-.026,.006,.004)], .0019, simple('#7a7a3a', .8, name='stem'), e, 2); revolve('cp', [(.001,-.004),(.0060,.0),(.0068,.004),(.001,.004)], simple('#7a7a3a', .8, name='stem'), e, 12, (.0,0,0), (0,0,PI/2))
    C.view_layer.update(); bake(e); o = e.children[0]; MESHC[k] = o.data; D().objects.remove(o); D().objects.remove(e); return MESHC[k]
def chillies(c, n, spread, seed=0, s=1.0, z=.009, pile=.0):
    r = np.random.default_rng(seed); out = []
    for i in range(n): o = link(D().objects.new('chl', chilli_mesh(i % 4))); a, q = r.uniform(0, 2*PI), math.sqrt(r.uniform())*spread; o.location = (c[0]+q*math.cos(a), c[1]+q*math.sin(a), c[2]+z*s+pile*(1-q/spread)*r.uniform(.2, 1)); o.rotation_euler = (r.uniform(-.3,.3)+r.integers(2)*PI, r.uniform(-.25,.25)*(pile > 0), r.uniform(0, 2*PI)); o.scale = (s*r.uniform(.85,1.15),)*3; out.append(o)
    return out
def cinnamon(loc, rot=0, L=.12, r=.009):
    m = mat('cin', lambda: (lambda n: (n.p(Base_Color=n.mix(n.noise(9, 6, .7, n.coord('Object', (1,8,8))), srgb('#5a2c12'), srgb('#a9683a')), Roughness=.85), n.bump(n.noise(14, 5, .7, n.coord('Object', (1,9,9))), .6, .003), n.m)[2])(N('cin'))); e = empty('cin', loc, None, (0,0,rot))
    for s in (-1, 1): P = [((r-.0011*q*.55)*math.cos(q*.55)*s+s*r*.92, (r-.0011*q*.55)*math.sin(q*.55)+r) for q in range(14)]; shell('q', P, -L/2, L/2, .0016, m, e, .0004)
    return e
def star(loc, s=.020, rot=0):
    e = empty('star', loc, None, (0,0,rot)); m = simple('#5a2a12', .6, name='stm', bump=.5); 
    for i in range(8): a = i*PI/4; o = revolve('p', [(.0002,0),(.20,.25),(.26,.5),(.14,.8),(.0002,1.0)], m, e, 10, (0,0,.004)); o.scale = (s*.9,s,s*.8); o.rotation_euler = (.18,0,a)
    revolve('c', [(.001,-.2),(.2,0),(.001,.2)], m, e, 10, (0,0,.005), axis='Z').scale = (s,)*3; return e
def seeds(c, n, spread, col='#2a1d16', r_=.0032, seed=0, asp=1.0):
    r = np.random.default_rng(seed); k = ('seed', col, asp)
    if k not in MESHC or MESHC[k].name not in D().meshes: v, f = env._rock(2, 2, .25); o = mesh('sd', np.array(v)*[asp,1,1], f, simple(col, .75, name='sd'+col, bump=.3)); MESHC[k] = o.data; D().objects.remove(o)
    for i in range(n): o = link(D().objects.new('sd', MESHC[k])); a, q = r.uniform(0, 2*PI), math.sqrt(r.uniform())*spread; o.location = (c[0]+q*math.cos(a), c[1]+q*math.sin(a), c[2]+r_*.8); o.rotation_euler = r.uniform(0, 6, 3)*(1 if asp == 1 else (0,0,1)); o.scale = (r_*r.uniform(.8,1.2),)*3
def turmeric(loc, rot=0, s=1.0):
    e = empty('tur', loc, None, (0,0,rot)); m = mat('tur', lambda: (lambda n: (n.p(Base_Color=n.mix(n.noise(30, 5, .7, n.coord('Object')), srgb('#7a4a1a'), srgb('#c98a35')), Roughness=.85), n.bump(n.noise(45, 4, .7, n.coord('Object')), .7, .004), n.m)[2])(N('tur')))
    for a, b, r_ in (((-.04,0,.012),(.04,.004,.012),.0125),((-.005,.0,.012),(.018,.034,.013),.009),((-.026,0,.012),(-.036,-.024,.011),.008)): a, b = Vector(a), Vector(b); tube('t', [a, a.lerp(b,.33)+Vector((0,.002,0)), a.lerp(b,.66)-Vector((0,.002,0)), b], r_, m, e, 4)
    e.scale = (s,)*3; return e
# ------------------------------------------------------------------ machines (front towards -y)
def panel(e, x, y, z, w=.26, h=.34, lit=True):
    box('pn', (w,.10,h), (x,y,z), simple('#d9dcdd', .45, name='pnl'), e, .012); box('ps', (w*.72,.006,h*.36), (x,y-.052,z+h*.20), emis('#58c7ff', 1.4) if lit else BLK(), e, .002)
    for i, c in enumerate(('#19a64a','#d62b1f','#e8b51a')): o = cyl('bt', (x-w*.27+i*w*.27,y-.050,z-h*.16), (x-w*.27+i*w*.27,y-.066,z-h*.16), .020, simple(c, .3, coat=.6, emit=c, es=.5 if lit else 0, name='btn'+c), e, 20, .003)
def grinder(loc=(0,0,0), rot=0, col='#2563a8', scale=1.0):
    """masala pulveriser: hopper, round grinding chamber, motor with belt guard, outlet spout. outlet mouth at local (0,-.50,.62)"""
    e = empty('grn', loc, None, (0,0,rot)); e.scale = (scale,)*3; B = simple(col, .35, .2, name='grnp'+col, coat=.4); S = SS(); K = BLK(); G = simple('#d8a020', .4, coat=.3, name='gyel')
    for x in (-.42,.42):
        for y in (-.28,.28): box('lg', (.07,.07,.62), (x,y,.31), B, e, .008); box('ft', (.14,.14,.02), (x,y,.01), B, e, .004)
    box('fr', (1.02,.70,.08), (0,0,.64), B, e, .012); box('fl', (.98,.05,.07), (0,-.28,.16), B, e, .008); box('fb', (.98,.05,.07), (0,.28,.16), B, e, .008)
    revolve('ch', [(.001,-.17),(.27,-.17),(.30,-.155),(.30,.155),(.27,.17),(.001,.17)], S, e, 56, (-.12,0,.98)); revolve('cv', [(.001,-.215),(.10,-.215),(.11,-.19),(.255,-.19),(.262,-.165),(.001,-.165)], B, e, 48, (-.12,0,.98))
    for i in range(8): a = i*PI/4; cyl('bl', (-.12+.235*math.cos(a),-.185,.98+.235*math.sin(a)), (-.12+.235*math.cos(a),-.205,.98+.235*math.sin(a)), .014, S, e, 6, .002)
    P = [(.42,.42,1.86),(.42,.42,1.80),(.11,.11,1.34),(.11,.11,1.24)]; V = []; T = .008
    for inn in (0, T):
        for a, b, z in P: V += [(x*(a-inn)-.12, y*(b-inn)*.86, z+(.0 if not inn else 0)) for x, y in ((-1,-1),(1,-1),(1,1),(-1,1))]
    F_ = []; n = len(P)
    for s in range(2):
        for j in range(n-1):
            for i in range(4): F_.append((s*n*4+j*4+i, s*n*4+j*4+(i+1) % 4, s*n*4+(j+1)*4+(i+1) % 4, s*n*4+(j+1)*4+i))
    for i in range(4): F_.append((i, (i+1) % 4, n*4+(i+1) % 4, n*4+i))
    mesh('hop', V, F_, S, e, False); box('nk', (.20,.20,.10), (-.12,0,1.27), S, e, .006)
    revolve('mo', [(.001,-.20),(.13,-.20),(.15,-.18),(.15,.16),(.12,.19),(.001,.19)], simple('#4c5357', .5, .4, name='motor'), e, 32, (.36,.04,.85)); [revolve('fn', [(.15,-.004),(.162,-.004),(.162,.004),(.15,.004)], simple('#4c5357', .5, .4, name='motor'), e, 32, (.36,-.12+i*.035+.04,.85)) for i in range(8)]
    prism('bg', [(-.24,.86),(-.24,1.10),(-.12,1.16),(.38,1.02),(.48,.92),(.48,.78),(.36,.70),(.0,.80)], .20, .29, G, e, .02)
    prism('sp', [(-.10,.98-.20),(.10,.98-.20),(.075,.60),(-.075,.60)], -.10, .10, S, e, .006, loc=(-.12,-.18,0)); box('sq', (.16,.20,.05), (-.12,-.26,.60), S, e, .006); panel(e, .40, -.32, 1.18); box('pp', (.05,.05,.40), (.40,-.27,.86), B, e, .004); label('मसाला मशीन', .075, (.0,-.357,.642), (PI/2,0,0), '#ffffff', e); return e
def mixer_(loc=(0,0,0), rot=0):
    """ribbon blender: steel trough on legs with gearbox"""
    e = empty('rb', loc, None, (0,0,rot)); S = SS(); B = simple('#2563a8', .35, .2, name='grnp#2563a8', coat=.4); P = [(-.38,1.32),(-.38,1.0)]+[(.38*math.cos(a),1.0+.38*math.sin(a)) for a in np.linspace(PI, 2*PI, 14)][1:-1]+[(.38,1.0),(.38,1.32)]
    prism('tr', [(y, z) for y, z in P], -.75, .75, S, e, .008, rot=(0,0,PI/2)); box('ld', (1.56,.84,.03), (0,0,1.335), S, e, .008); [box('hl', (.22,.03,.03), (x,-.44,1.35), BLK(), e, .008) for x in (-.4,.4)]
    for x in (-.62,.62):
        for y in (-.32,.32): cyl('l', (x,y,0), (x*.96,y*.85,.80), .035, S, e, 16); cyl('f', (x,y,0), (x,y,.02), .06, BLK(), e, 16)
    box('gb', (.34,.36,.36), (.95,0,1.0), B, e, .03); revolve('mo', [(.001,0),(.13,0),(.14,.02),(.14,.32),(.001,.34)], simple('#4c5357', .5, .4, name='motor'), e, 28, (.95,0,1.17), axis='Z'); box('st', (.30,.34,.82), (.95,0,.41), B, e, .01); cyl('ou', (0,-.10,.66), (0,-.16,.45), .08, S, e, 24); panel(e, -.45, -.47, 1.02, .22, .28); return e
def packer(loc=(0,0,0), rot=0, film='red'):
    """vertical form-fill-seal machine; pouch chute exits at local (0,-.62,.52)"""
    e = empty('pk', loc, None, (0,0,rot)); S = SS(); K = BLK(); W = simple('#e4e7e8', .4, coat=.2, name='pkw')
    for x in (-.48,.48):
        for y in (-.40,.40): box('up', (.07,.07,1.72), (x,y,.86), S, e, .006)
    box('bs', (1.02,.86,.46), (0,0,.30), W, e, .015); box('tp', (1.04,.88,.05), (0,0,1.74), S, e, .008); box('bk', (.96,.04,1.2), (0,.40,1.13), W, e, .004); box('gl', (.90,.012,.66), (0,-.42,1.34), glass('#d8e6ea', .22), e, 0); box('gf', (.94,.03,.04), (0,-.42,1.0), S, e, .004)
    revolve('hp', [(.38,2.42),(.40,2.42),(.40,2.30),(.10,1.94),(.10,1.74),(.085,1.74),(.085,1.95),(.38,2.31)], S, e, 48, axis='Z', angle=50); heap((0,0,2.26), .355, .16, {'red': RED, 'yel': YEL, 'brn': BRN}[film], e); cyl('ft', (0,-.04,1.02), (0,-.04,1.74), .075, S, e, 32); revolve('cl', [(.075,1.52),(.15,1.62),(.155,1.62),(.082,1.51)], S, e, 40, (0,-.04,0), axis='Z')
    n = N('film'+film); t = n.tex(f'{UI}/pouch_{film}.png', n.coord('UV')); n.p(Base_Color=t.outputs[0], Roughness=.3, Coat_Weight=.4); q = [(-.13,0,0),(.13,0,0),(.13,0,.37),(-.13,0,.37)]; uvfix(mesh('fs', q, [(0,1,2,3)], n.m, e, False, loc=(0,-.128,1.06)), lambda c: (c.x/.26+.5, c.z/.37)); revolve('fr', [(.03,-.20),(.13,-.20),(.13,.20),(.03,.20)], simple({'red': '#b8221a', 'yel': '#e0a010', 'brn': '#6e3a18'}[film], .3, coat=.4, name='rol'+film), e, 40, (.0,.56,1.36), (0,0,PI/2))
    for z in (1.02,): box('jw', (.44,.07,.07), (0,-.17,z), S, e, .006); box('jw2', (.44,.05,.07), (0,.05,z), S, e, .006)
    mesh('sl', [(-.17,-.10,.80),(.17,-.10,.80),(.17,-.62,.50),(-.17,-.62,.50)], [(0,1,2,3)], S, e, False).modifiers.new('s', 'SOLIDIFY').thickness = .008
    for s in (-1, 1): mesh('sw', [(s*.17,-.10,.80),(s*.17,-.62,.50),(s*.17,-.62,.60),(s*.17,-.10,.90)], [(0,1,2,3)], S, e, False).modifiers.new('s', 'SOLIDIFY').thickness = .006
    panel(e, .70, -.34, 1.38, .30, .42); box('pa', (.22,.05,.05), (.56,-.30,1.38), S, e, .004)
    for i, c in enumerate(('#19c04a','#f0b010','#d62b1f')): cyl('tw', (.44,.36,1.78+i*.09), (.44,.36,1.86+i*.09), .032, simple(c, .3, emit=c, es=2.5 if i == 0 else .1, name='twr'+c), e, 20, .003)
    return e
def conveyor(loc, L=3.0, rot=0, w=.42, z=.72):
    """belt along local x, belt top at z"""
    e = empty('cv', loc, None, (0,0,rot)); S = SS(); box('bt', (L,w,.02), (0,0,z-.01), simple('#24513f', .7, name='belt'), e, 0)
    for s in (-1, 1): box('rl', (L+.06,.035,.12), (0,s*(w/2+.02),z-.04), S, e, .006); revolve('dr', [(.001,-w/2),(.06,-w/2),(.06,w/2),(.001,w/2)], BLK(), e, 24, (s*L/2,0,z-.06))
    for i in range(int(L//1.1)+1):
        x = -L/2+.25+i*(L-.5)/max(1, int(L//1.1)); [box('lg', (.05,.05,z-.08), (x,s*(w/2),(z-.08)/2), S, e, .005) for s in (-1, 1)]; box('cb', (.04,w,.04), (x,0,.25), S, e, .004)
    return e
def ride(objs, dx, f0, f1):
    """constant-speed travel"""
    for o in objs:
        for f, u in ((f0, 0), (f1, 1)): o.location.x += dx*u; o.keyframe_insert('location', frame=f)
        linear(o)
# ------------------------------------------------------------------ industrial shed
def shed(w=9.0, d=7.0, h=4.4, sign=None, wall='#c2c8ca', dado='#7fa3b8', lights=True, floor='#b9b3a8', day=1.0, e_=40):
    """workshop interior open towards -y; back wall at y=d/2"""
    y1 = d/2; plane('fl', -w, w, -9, y1, 0, textured('stone-color.jpg', None, .28, .5, floor, .75, 'FLAT', vary=.3)); W = corr(wall, 5, rust=.12); box('bw', (w+.4,.12,h), (0,y1,h/2), W, None, 0); box('bd', (w+.4,.2,1.2), (0,y1-.02,.6), PLAS(dado), None, .005)
    for s in (-1, 1): box('sw', (.12,d+6,h), (s*w/2,-3,h/2), corr(wall, 5, axis='Y', rust=.12), None, 0); box('sd', (.2,d+6,1.2), (s*w/2,-3,.6), PLAS(dado), None, .005)
    box('rf', (w+.6,d+6,.08), (0,-3,h+.04), corr('#8f979a', 5), None, 0)
    for x in np.linspace(-w*.36, w*.36, 4): box('wn', (1.25,.05,.75), (x,y1-.07,h-.75), emis('#dfeefa', 1.7*day), None, 0); [box('wf', (.05,.08,.80), (x+q,y1-.10,h-.75), simple('#4b555b', .5, .3, name='wfr'), None, .003) for q in (-.63,0,.63)]
    for y in (-1.6,.6,2.4): box('tr', (w,.10,.14), (0,y,h-.22), simple('#55616a', .6, .4, name='trs_'), None, .005); box('tr2', (w,.07,.08), (0,y,h-.62), simple('#55616a', .6, .4, name='trs_'), None, .005); [tube('tz', [(x,y,h-.62),(x+.45,y,h-.24),(x+.9,y,h-.62)], .02, simple('#55616a', .6, .4, name='trs_'), None, 1, False) for x in np.arange(-w/2, w/2-.5, .9)]
    if lights: [tubelight((x,y,h-.80), 1.3, 0, 9, e_) for x in (-1.7,1.7) for y in (-.6,1.5)]
    if sign: s = empty('sg', (0,y1-.14,2.55), None, (PI/2,0,0)); box('sb', (3.7,.92,.05), (0,0,0), simple('#a3190f', .45, coat=.3, name='sgr'), s, .012); box('sb2', (3.82,1.04,.03), (0,0,-.012), simple('#e8b93a', .4, name='sgy'), s, .012); label(sign, .56, (0,.02,.028), (0,0,0), '#fff3cf', s); return s
# ------------------------------------------------------------------ kirana shops
def prod_mesh(i):
    k = ('prod', i)
    if k in MESHC and MESHC[k].name in D().meshes: return MESHC[k]
    n = N('prod%d' % i); t = n.tex(f'{UI}/prod_{i}.png', n.coord('UV')); n.p(Base_Color=t.outputs[0], Roughness=.42, Coat_Weight=.2); w, d, h = .15, .08, .20; me = D().meshes.new('prod'); V = [(x*w/2,y*d/2,z*h) for z in (0,1) for x, y in ((-1,-1),(1,-1),(1,1),(-1,1))]; F_ = [(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7),(4,5,6,7)]
    me.from_pydata(V, [], F_); L = me.uv_layers.new(); U = [(0,0),(1,0),(1,1),(0,1)]
    for p in me.polygons:
        for q, l in enumerate(p.loop_indices): L.data[l].uv = U[q] if p.index in (0, 2) else (U[q][0]*.05+.02, U[q][1]*.05+.02)
    me.materials.append(n.m); MESHC[k] = me; return me
def shelf(loc, w, zs, parent=None, rot=0, seed=0, ours=None, d=.30, back=True):
    """wall shelf full of packets; ours = shelf indexes carrying our pouches"""
    e = empty('shf', loc, parent, (0,0,rot)); W = WOOD('#8f6238', 1.4, .5); r = np.random.default_rng(seed)
    if back: box('bk', (w,.02,zs[-1]+.42-zs[0]), (0,d/2,(zs[-1]+.42+zs[0])/2), WOOD('#6e4a2a', 1.2), e, 0)
    for j, z in enumerate(zs):
        box('s', (w,d,.03), (0,0,z), W, e, .004)
        if ours and j in ours: pouch_row(-w/2+.10, w/2-.08, -.07, z+.016, parent=e, seed=j, rows=2, block=3); continue
        x = -w/2+.09
        while x < w/2-.08:
            i = int(r.integers(10)); m = int(r.integers(2, 4))
            for q in range(m):
                if x > w/2-.08: break
                o = link(D().objects.new('prod', prod_mesh(i)), e); o.location = (x,-.05+r.normal(0, .006),z+.016); o.rotation_euler = (0,0,r.normal(0, .05)); o.scale = (1,1,1+.0*q); x += .158
                if r.uniform() < .5: o2 = link(D().objects.new('prod', prod_mesh(i)), e); o2.location = (o.location.x,.06,z+.016)
    for s in (-1, 1): box('sd', (.03,d,zs[-1]+.42-zs[0]), (s*w/2,0,(zs[-1]+.42+zs[0])/2), W, e, .004)
    return e
def jar(loc, col, parent=None, s=1.0):
    e = empty('jar', loc, parent); e.scale = (s,)*3; revolve('g', [(.001,.0),(.075,.0),(.082,.02),(.082,.17),(.062,.20),(.062,.215)], glass('#e8f0ee', .22), e, 28, axis='Z', angle=60); revolve('f', [(.001,.006),(.074,.006),(.076,.03),(.076,.145),(.001,.150)], simple(col, .7, name='jf'+col, bump=1), e, 24, axis='Z'); revolve('l', [(.001,.250),(.068,.250),(.070,.245),(.070,.212),(.001,.212)], simple('#c0261b', .35, coat=.3, name='jlid'), e, 28, axis='Z'); return e
def sack(loc, col, parent=None, s=1.0, seed=0):
    e = empty('sk', loc, parent); e.scale = (s,)*3; m = textured('fabric-color.jpg', 'fabric-normal.jpg', 5, .95, '#c2a878', .95); revolve('b', [(.001,.0),(.19,.0),(.23,.08),(.235,.26),(.215,.42),(.235,.47),(.24,.44),(.255,.47),(.235,.505),(.20,.47),(.195,.42)], m, e, 36, axis='Z', angle=80); heap((0,0,.42), .205, .11, col, e, seed); return e
def strips(x0, x1, y, z, parent=None, seed=0):
    """sachet strips hanging from the shop front"""
    r = np.random.default_rng(seed); ms = [simple(c, .35, coat=.3, name='sach'+c) for c in ('#c0261b','#1f6fb0','#e8b51a','#2f8f46','#7a3fa0','#e8792a')]; x = x0
    while x < x1:
        m = ms[int(r.integers(6))]; n = int(r.integers(4, 7)); e = empty('stp', (x,y,z), parent, (0,0,r.normal(0,.10)))
        for i in range(n): box('sc', (.075,.010,.092), (0,0,-.055-i*.098), m, e, .004); box('sl', (.050,.0112,.026), (0,0,-.050-i*.098), simple('#f6f1e2', .5, name='slb'), e, 0)
        x += .105
def kirana(x, w=3.7, sign='किराणा स्टोअर्स', col='#a3190f', wall='#d9c7a2', tc='#fff3cf', ours=None, seed=0, lit=1.0, front=True, sacks=True, y=0, upper=True, counter=True):
    """open-front grocery shop, facade at y, looking towards -y. returns the parent empty (counter top at z=.98, y=-.12..-.62)"""
    e = empty('kir', (x,y,0)); W = PLAS(wall); IN = PLAS('#8fb0a6' if seed % 2 else '#d8c79a')
    box('fl', (w,3.0,.10), (0,1.35,.05), STONE('#b8b1a4', .8, .4), e, .005); box('bw', (w,.12,3.3), (0,2.45,1.65), IN, e, 0)
    for s in (-1, 1): box('sd', (.26,2.7,3.4), (s*w/2,1.2,1.7), W, e, .01)
    box('cl', (w,2.7,.08), (0,1.2,3.05), simple('#d8d2c4', .9, name='ceil'), e, 0); box('lt', (w+.26,.34,.55), (0,-.02,3.20), W, e, .01)
    s = empty('sg', (0,-.26,3.22), e, (PI/2-.10,0,0)); box('sb', (w+.1,.78,.06), (0,0,0), simple(col, .4, coat=.3, name='ksg'+col), s, .01); box('sf', (w+.2,.88,.04), (0,0,-.015), simple('#e8b93a', .4, name='sgy'), s, .01); label(sign, .44, (0,.02,.033), (0,0,0), tc, s)
    zs = (.95,1.32,1.69,2.06,2.43); shelf((0,2.22,0), w-.4, zs, e, 0, seed+1, ours); [shelf((s_*(w/2-.30),1.25,0), 1.7, zs[1:], e, -s_*PI/2, seed+3+s_, None) for s_ in (-1, 1)]
    if counter:
        box('co', (w-1.15,.50,.94), (-.32,-.05,.47), simple('#2f6f8f' if seed % 2 else '#7a4a2a', .5, name='kct%d' % (seed % 2)), e, .01); box('ct', (w-1.05,.58,.04), (-.32,-.05,.96), STONE('#e6e0d2', 1.0, .22), e, .008)
        [jar((-w/2+.42+i*.19,.08,.98), c, e, .9) for i, c in enumerate(('#e8792a','#c0261b','#f0d9a0','#7a4a22','#2f8f46'))]
    if front: strips(-w/2+.30, w/2-.25, -.10, 2.86, e, seed)
    if sacks: [sack((w/2-.42+(i % 2)*.0,-.35-i*.52,0), c, e, .92, i) for i, c in enumerate(('#c9a35a','#e6dcc2'))]; sack((-w/2+.30,-.66,0), '#a8571c', e, .85, 4)
    if lit: [box('tb', (1.1,.05,.04), (0,.55,2.96), emis('#f2f7ff', 8*lit), e, 0)]; l = light('AREA', (0,.75,2.9), 95*lit, '#fff2dc', 1.8, (0,1.0,0), e)
    if upper: box('up', (w+.26,2.8,2.6), (0,1.35,4.75), W, e, .01); [(box('uw', (.95,.06,1.2), (q,-.06,4.95), simple('#22303f', .12, coat=1), e, 0), box('us', (1.15,.26,.07), (q,-.14,4.28), W, e, .01), [box('uf', (.06,.09,1.25), (q+d,-.08,4.95), simple('#7a4a2a', .6, name='wfb'), e, .005) for d in (-.48,0,.48)]) for q in (-w*.25, w*.25)]
    return e
def market(lit=1.0, ours=None, n=3, strings=False, seeds_=(0,1,2)):
    """row of three shops with a paved lane in front"""
    plane('pv', -40, 40, -14, 3, 0, textured('paving-color.jpg', 'paving-normal.jpg', .42, .75, '#b9a990', .8, 'FLAT', 1.0)); S = [('जनरल स्टोअर्स','#1f5fae','#cdb98f','#ffffff'),('किराणा स्टोअर्स','#a3190f','#d9c7a2','#fff3cf'),('मसाले व धान्य','#1d6b3a','#c9a58a','#fff3cf')]
    out = [kirana((i-1)*4.05, 3.7, *S[i][:1], S[i][1], S[i][2], S[i][3], ours if i == 1 else None, seeds_[i], lit) for i in range(3)]
    for s in (-1, 1): box('nb', (7,3,6.6), (s*9.7,1.4,3.3), PLAS('#bfae96' if s < 0 else '#c4b39a'), None, .02); box('ns', (4.6,.06,2.6), (s*8.9,-.12,1.35), corr('#7f8f98', 6, axis='Z'), None, 0); [box('nw', (1,.06,1.2), (s*(7.6+q*2.2),-.12,4.8), simple('#22303f', .12, coat=1), None, 0) for q in range(3)]
    if strings: bulbs((-6.2,-.9,4.0), (0,-.9,4.15), 14, .30, True); bulbs((0,-.9,4.15), (6.2,-.9,4.0), 14, .30, True)
    return out
# ------------------------------------------------------------------ papers and small props
CW, CH = .37, .37*520/1200
def cheque(loc=(0,0,0), rot=0, parent=None): return card(UI+'/cheque.png', CW, CH, loc, (0,0,rot), parent, rough=.8)
def torn(loc=(0,0,0), rot=0):
    """the cheque as two halves; returns (whole-sheet empty, left pivot, right pivot)"""
    e = empty('tq', loc, None, (0,0,rot)); L, R = empty('tl', (0,0,0), e), empty('tr', (0,0,.0004), e); card(UI+'/cheque_l.png', CW, CH, (0,0,0), (0,0,0), L, rough=.8, alpha=True); card(UI+'/cheque_r.png', CW, CH, (0,0,0), (0,0,0), R, rough=.8, alpha=True); return e, L, R
def doc(name, loc, w=.40, rot=0, parent=None, ar=1440/1080, board_=True, col='#6b3f22'):
    e = empty('doc', loc, parent, (0,0,rot)); h = w*ar
    if board_: box('bd', (w+.05,h+.07,.010), (0,.01,.005), simple(col, .5), e, .006); box('cl', (.14,.045,.02), (0,h/2+.012,.020), simple('#c9ccd0', .2, 1.0), e, .006)
    card(f'{UI}/{name}.png', w, h, (0,-.004,.0112 if board_ else 0), (0,0,0), e, rough=.75); return e
def stamper(): 
    st = empty('st'); revolve('sb', [(.001,0),(.060,0),(.060,.020),(.024,.034),(.016,.08),(.030,.108),(.025,.13),(.001,.136)], WOOD('#b5702f', 6, .35), st, 40, axis='Z'); return st
def ledger(loc=(0,0,0), rot=0):
    e = empty('lg', loc, None, (0,0,rot)); w, h = .56, .392; box('cv', (w+.03,h+.03,.008), (0,0,.004), simple('#7a1f1c', .55, name='lcv'), e, .003); V, F_, U = [], [], []; n = 24
    for i in range(n+1): u = i/n; z = .012+.016*(math.sin(PI*min(1, abs(2*u-1)*1.0))**.7)*(1-.35*abs(2*u-1))+.001; z = .0155+.018*math.exp(-((abs(2*u-1)-.18)/.30)**2)*(abs(2*u-1) > .02); V += [((u-.5)*w,-h/2,z),((u-.5)*w,h/2,z)]
    for i in range(n): F_.append((2*i,2*i+2,2*i+3,2*i+1)); U += [(i/n,0),((i+1)/n,0),((i+1)/n,1),(i/n,1)]
    nn = N('ledger'); t = nn.tex(UI+'/ledger.png', nn.coord('UV')); nn.p(Base_Color=t.outputs[0], Roughness=.85); uvfix(mesh('pg', V, F_, nn.m, e, True, angle=80), lambda c: (c.x/w+.5, c.y/h+.5)); box('pe', (w-.01,h-.01,.010), (0,0,.008), simple('#e6dcc0', .9, name='lpe'), e, 0); return e
def tote(loc=(0,0,0), rot=0, w=.46, d=.24, h=.34, parent=None, col='#e2c79a', full=True, handles=.20):
    """open canvas bag"""
    e = empty('tote', loc, parent, (0,0,rot)); m = mat(('totec', col), lambda: (lambda n_: (n_.p(Base_Color=n_.mix(n_.noise(70, 4, .6, n_.coord('Object')), srgb(col), tuple(q*.72 for q in srgb(col)[:3])+(1,)), Roughness=.95), n_.bump(n_.noise(220, 3, .6, n_.coord('Object')), .5, .002), n_.m)[2])(N('totec'))); P = []; n = 48
    for j in range(9):
        t = j/8; k = 1-.10*math.sin(PI*t)*.0+.05*math.sin(PI*t)
        for i in range(n): a = 2*PI*i/n; c, s = math.cos(a), math.sin(a); q = (abs(c)**5+abs(s)**5)**(-1/5); P.append((w/2*q*c*k+.006*math.sin(a*5+j), d/2*q*s*k+.005*math.sin(a*7+j*1.7), h*t+.008*math.sin(a*4)*(j == 8)))
    F_ = [tuple(range(n))[::-1]]+[(j*n+i, j*n+(i+1) % n, (j+1)*n+(i+1) % n, (j+1)*n+i) for j in range(8) for i in range(n)]; mesh('b', P, F_, m, e, True, angle=70).modifiers.new('s', 'SOLIDIFY').thickness = .006
    W = simple('#8a2f1f', .8, name='webb')
    if handles: [tube('h', [(-.11,s*(d/2+.004),h*.45),(-.11,s*(d/2+.006),h),(-.07,s*d*.22,h+handles),(.07,s*d*.22,h+handles),(.11,s*(d/2+.006),h),(.11,s*(d/2+.004),h*.45)], .009, W, e, 2) for s in (-1, 1)]
    if full:
        r = np.random.default_rng(2)
        for j in range(2):
            for i in range(3): pouch(KIND[(i+j) % 3], (-w*.30+i*w*.30,(j-.5)*.085,h-.115+r.uniform(0,.02)), r.normal(0,.12), e, .95, r.normal(0,.05))
    return e
def pawn(loc, col='#c98a4a', s=1.0, parent=None):
    """turned wooden figure standing for a customer"""
    e = empty('pw', loc, parent); e.scale = (s,)*3; m = WOOD(col, 6, .35) if col.startswith('#c9') else simple(col, .35, coat=.5, name='pwn'+col); revolve('p', [(.001,0),(.046,0),(.050,.008),(.046,.018),(.034,.030),(.026,.060),(.021,.092),(.030,.098),(.030,.104),(.018,.108)]+[(.030*math.sin(a),.134-.030*math.cos(a)) for a in np.linspace(.62, PI-.02, 12)], m, e, 40, axis='Z', angle=50); return e
def mini_factory(loc=(0,0,0)):
    e = empty('mf', loc); W = simple('#d9d3c4', .6, name='mfw'); B = simple('#a3482f', .7, name='mfb', bump=.4); R = simple('#4b6b80', .4, .3, name='mfr'); G = emis('#ffd28a', 1.6); box('bs', (.52,.34,.022), (0,0,.011), WOOD('#7a4a2a', 3), e, .005); box('b', (.40,.22,.13), (0,.02,.087), W, e, .004); box('bd', (.404,.224,.035), (0,.02,.040), B, e, .003)
    for i in range(3): x = -.20+i*.1333; prism('sw', [(x,.152),(x+.1333,.152),(x+.1333,.212)], -.090, .130, R, e, .003)
    cyl('ch', (.155,.09,.15), (.155,.09,.36), .022, B, e, 24, .003, .017); revolve('cr', [(.017,.335),(.021,.335),(.021,.35),(.017,.35)], W, e, 24, (.155,.09,0), axis='Z'); box('dr', (.085,.006,.085), (.10,-.092,.066), simple('#33434d', .5, name='mfd'), e, .002)
    for x in (-.15,-.08,-.01): box('w', (.045,.006,.045), (x,-.092,.095), G, e, 0)
    label('फॅक्टरी', .050, (-.06,-.0955,.142), (PI/2,0,0), '#ffffff', e, bg='#1f4d8c', pad=(.35,.10), rad=.1); return e
# ------------------------------------------------------------------ night sets
def clock(loc, r=.17, hhmm=(2,47), f0=0, f1=90):
    e = empty('clk', loc, None, (PI/2,0,0)); revolve('c', [(.001,0),(r,0),(r,.030),(r*.93,.034),(r*.92,.018),(.001,.018)], simple('#5a3a24', .4, name='clr'), e, 48, axis='Z', angle=50); revolve('fc', [(.001,.0185),(r*.92,.0185)], simple('#f4efe0', .6, name='clf'), e, 48, axis='Z')
    for i in range(12): a = i*PI/6; box('t', (.006 if i % 3 else .011,r*.13,.002), (r*.78*math.sin(a),r*.78*math.cos(a),.0200), BLK(), e, 0, rot=(0,0,-a))
    h, m = hhmm
    for L, w, a, c, z in ((r*.48,.013,(h+m/60)*PI/6,'#17181a',.022),(r*.72,.009,m*PI/30,'#17181a',.024)): p = empty('hd', (0,0,z), e, (0,0,-a)); box('h', (w,L,.002), (0,L/2-.015,0), simple(c, .4, name='clh'), p, 0)
    p = empty('sc', (0,0,.027), e); box('s', (.004,r*.82,.0015), (0,r*.30,0), simple('#c0261b', .4, name='cls'), p, 0)
    for k in range(int((f1-f0)/30)+3):
        for df, q in ((0,k-1),(2,k)): p.rotation_euler = (0,0,-(q+34)*PI/30); p.keyframe_insert('rotation_euler', frame=f0+k*30-15+df)
    linear(p); return e
def bedroom():
    plane('fl', -4, 4, -6, 2.2, 0, STONE('#8d8578', .7, .35)); W = PLAS('#93a7ad'); box('bw1', (2.45,.12,3.2), (-2.95,2.0,1.6), W, None, 0); box('cl', (9,6,.1), (0,-.9,3.02), PLAS('#b9c2c4'), None, 0)
    wx, ww, z0, z1 = -1.15, 1.15, 1.05, 2.35   # window hole
    box('b2', (6,.12,3.2), (wx+ww/2+3,2.0,1.6), W, None, 0); box('b3', (ww,.12,z0), (wx,2.0,z0/2), W, None, 0); box('b4', (ww,.12,3.2-z1), (wx,2.0,(3.2+z1)/2), W, None, 0)
    fr = simple('#e9e3d4', .5, name='wfr2'); [box('f', a, b, fr, None, .005) for a, b in (((ww+.1,.16,.07),(wx,1.98,z0)),((ww+.1,.16,.07),(wx,1.98,z1)),((.07,.16,z1-z0),(wx-ww/2,1.98,(z0+z1)/2)),((.07,.16,z1-z0),(wx+ww/2,1.98,(z0+z1)/2)),((.05,.10,z1-z0),(wx,1.98,(z0+z1)/2)))]; [cyl('g', (wx-ww/2+q*ww/7,2.02,z0), (wx-ww/2+q*ww/7,2.02,z1), .009, BLK(), None, 8, 0) for q in range(1, 7)]
    C_ = textured('fabric-color.jpg', 'fabric-normal.jpg', 3, .95, '#7a5a8c', .9)
    for s in (-1, 1): P = [(wx+s*(ww/2+.02+q*.028), 1.88+.035*math.sin(q*1.35)) for q in range(14)]; v = [(x,y,z) for x, y in P for z in (.55,2.62)]; mesh('cu', v, [(2*i,2*i+2,2*i+3,2*i+1) for i in range(13)], C_, None, True, angle=80).modifiers.new('s','SOLIDIFY').thickness = .01
    cyl('cr', (wx-1.1,1.88,2.63), (wx+1.1,1.88,2.63), .014, BRASS(), None, 12); B = WOOD('#6e3f22', 1.4, .4); SH = textured('fabric-color.jpg', 'fabric-normal.jpg', 4, .95, '#c9d2da', .9); BL = textured('fabric-color.jpg', 'fabric-normal.jpg', 3, .95, '#8a3a30', .95)
    box('bf', (2.1,1.55,.24), (.42,.72,.20), B, None, .02); box('mt', (2.04,1.48,.20), (.42,.72,.36), SH, None, .06, seg=4); box('hb', (.08,1.6,1.05), (1.52,.72,.55), B, None, .02); box('pl', (.42,.62,.14), (1.20,.78,.53), SH, None, .06, seg=4); box('bk', (.95,1.52,.05), (-.02,.74,.475), BL, None, .02, seg=3); box('bk2', (.30,1.54,.09), (.42,.74,.49), BL, None, .04, seg=4)
def teastall(x=1.1, y=.9):
    """roadside chai cart at night"""
    e = empty('tea', (x,y,0)); B = simple('#2a7a72', .5, name='cart', coat=.2); box('b', (1.7,.75,.80), (0,0,.52), B, e, .015); box('t', (1.8,.85,.04), (0,0,.94), SS(), e, .006); label('चहा', .30, (0,-.381,.55), (PI/2,0,0), '#ffd84a', e)
    for s in (-1, 1): revolve('wh', [(.05,-.03),(.27,-.03),(.29,0),(.27,.03),(.05,.03)], BLK(), e, 28, (s*.55,-.42,.29)); [box('po', (.05,.05,1.25), (s*.84,q,1.55), WOOD('#7a4a2a', 3), e, .004) for q in (-.36,.36)]
    box('rf', (2.1,1.25,.05), (0,-.05,2.20), corr('#b8443a', 7, rust=.2), e, 0, rot=(.10,0,0)); S = SS(); revolve('kt', [(.001,0),(.12,0),(.14,.05),(.12,.14),(.05,.19),(.001,.20)], S, e, 32, (-.35,.05,1.02), axis='Z'); tube('ks', [(-.24,.05,1.10),(-.14,.05,1.14),(-.10,.05,1.22)], .016, S, e); tube('kh', [(-.45,.05,1.16),(-.35,.05,1.32),(-.25,.05,1.16)], .010, BLK(), e); box('sv', (.36,.36,.06), (-.35,.05,.99), BLK(), e, .01); revolve('fl', [(.02,0),(.075,.0),(.055,.028),(.02,.02)], emis('#4a90ff', 6), e, 20, (-.35,.05,1.0), axis='Z')
    for i in range(8): p = (x+.12+(i % 4)*.10, y-.12+(i//4)*.13, .96); chai(p)
    for i, c in enumerate(('#e8792a','#c9a35a','#7a4a22')): jar((.18+i*.20,.28,.96), c, e, .85)
    return e
def unit(sign='माझा मसाला', fill=0, lit=.6, col='#a3190f', tc='#fff3cf'):
    """rolling-shutter unit; returns the shutter object (parked up, slides down by 3.05-z)"""
    gala(1.0, fill, lit); s = empty('sg2', (0,-.09,3.78), None, (PI/2,0,0)); box('sb', (3.45,.84,.05), (0,0,0), simple(col, .45, coat=.3, name='sgr'), s, .012); box('sb2', (3.55,.94,.03), (0,0,-.012), simple('#e8b93a', .4, name='sgy'), s, .012); label(sign, .50, (0,.02,.028), (0,0,0), tc, s)
    sh = empty('shut', (0,.12,0)); box('sh', (3.45,.05,3.05), (0,0,1.55), corr('#93999c', 7, axis='Z', rust=.5), sh, 0); box('shb', (3.45,.07,.08), (0,0,.04), STEEL(), sh, .005); return sh
# ------------------------------------------------------------------ factory yard
def works(sign='मसाला फॅक्टरी', midc=True, own=False, y=4.0, sx=-3.6, sz=1.0):
    """industrial building seen from the yard: brick plinth, tin walls, saw-tooth roof, open roller door with machines inside"""
    W = corr('#b9c3c6' if not own else '#c9b68e', 5, rust=.3); plane('yd', -60, 60, -30, 30, 0, textured('stone-color.jpg', 'stone-normal.jpg', .22, .85, '#a89c8a', .8, 'FLAT', .6)); dx = 2.0
    for x0, x1 in ((-8.5,dx-1.9),(dx+1.9,8.5)): box('fb', (x1-x0,.3,1.3), ((x0+x1)/2,y,.65), brick(), None, .01); box('fw', (x1-x0,.2,3.7), ((x0+x1)/2,y+.02,3.15), W, None, 0)
    box('ft', (3.8,.2,1.5), (dx,y+.02,4.25), W, None, 0); box('dd', (3.8,.10,.5), (dx,y-.12,3.35), corr('#5f7f95', 7, axis='Z', rust=.4), None, 0); [box('df', (.16,.24,3.6), (dx+q,y-.10,1.8), simple('#d8a020', .6), None, .01) for q in (-1.95,1.95)]
    if not own:
        for i in range(5): x = -8.5+i*3.4; prism('sw', [(x,5.0),(x+3.4,5.0),(x+3.4,6.5)], y, y+9, W, None, .01)
        cyl('chm', (-5.6,y+4.5,0), (-5.6,y+4.5,9.6), .50, PLAS('#9a5f48'), None, 28, .02, .38)
    else: prism('rf', [(-8.8,5.0),(8.8,5.0),(0,6.6)], y-.4, y+9, corr('#7f8f98', 5), None, .01)
    box('in', (4.6,.1,4), (dx,y+4.2,2), PLAS('#a9bcc6'), None, 0); [box('is', (.1,4.2,4), (dx+q,y+2.1,2), PLAS('#a9bcc6'), None, 0) for q in (-2.3,2.3)]; box('ic', (4.8,4.4,.06), (dx,y+2.2,3.95), PLAS('#7d8f98'), None, 0); tubelight((dx,y+1.2,3.4), 1.4, 0, 9, 90); tubelight((dx,y+2.8,3.4), 1.4, 0, 9, 90)
    for x in (-6.6,-4.4,-2.2): box('wn', (1.4,.08,1.0), (x,y-.10,2.25), simple('#22303f', .1, coat=1), None, .004); [box('wf', (.05,.10,1.0), (x+q,y-.12,2.25), simple('#d8d5cc', .5), None, 0) for q in (-.7,-.23,.23,.7)]
    s = empty('fs', (sx,y-.14,3.75), None, (PI/2,0,0)); s.scale = (sz,)*3; c = '#1f4d8c' if not own else '#a3190f'; box('sb', (4.9,1.05,.06), (0,0,0), simple(c, .5, coat=.2, name='fsg'+c), s, .01); label(sign, .58, (0,.03,.035), (0,0,0), '#ffffff', s)
    if midc: m = empty('mc', (-2.55,.9,0)); [box('mp', (.08,.08,2.2), (q,0,1.1), simple('#5c666c', .5, .5), m, .005) for q in (-.8,.8)]; box('mb', (2.0,.06,.85), (0,-.03,2.2), simple('#1d6b3a', .5, name='mcb'), m, .01); label('एमआयडीसी', .42, (0,-.063,2.21), (PI/2,0,0), '#ffffff', m)
def machines(x=2.0, y=5.6): grinder((x-1.1,y+.5,0), .1); packer((x+.95,y+.7,0), -.1)
