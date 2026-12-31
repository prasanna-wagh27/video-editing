"""Marathwada sets, real metres: Deccan farmland, a gated dam that can be full, spilling or dry, cracked reservoir bed, two reservoirs cut open with the pipe between them.
Dam axis along x, reservoir on +y, river bed level z = 0, crest road z = 24."""
import sys, os; ME_ = os.path.dirname(os.path.abspath(__file__)); sys.path.append(os.path.abspath(ME_+'/../../atal-setu/blender'))
from under import *
STEEL = '#8fa3ad'
def vor(n, scale, vec, feature='F1', rnd=1.0):
    v = n.add('TexVoronoi', voronoi_dimensions='2D', feature=feature); v.inputs['Scale'].default_value = scale; v.inputs['Randomness'].default_value = rnd; n.set(v.inputs['Vector'], vec); return v
# ------------------------------------------------------------------ ground
def farm(green=.25, sc=1.0, bare=.35, season=1.0):
    """patchwork of small Deccan fields: ploughed black soil, stubble, a few green plots, hedges on the bunds, murum on high ground"""
    def f():
        n = N('farm'); o = n.coord('Object', (1, 1.55, 1), (0,0,.35)); wob = n.noise(.012/sc, 3, .5, n.coord('Object'), 'Color'); q = n.add('VectorMath', operation='MULTIPLY_ADD'); n.set(q.inputs[0], wob); q.inputs[1].default_value = (26*sc,)*3; n.set(q.inputs[2], o); o = q.outputs[0]
        c = vor(n, 1/(82*sc), o, 'F1', .72); e = vor(n, 1/(82*sc), o, 'DISTANCE_TO_EDGE', .72); s = n.add('SeparateColor'); n.l.new(c.outputs['Color'], s.inputs[0]); a, b, d = s.outputs[0], s.outputs[1], s.outputs[2]
        soil, _, hs = scan(n, 'farm_soil', 9*sc, '#8d7f70', .9, None, .5, 1.05); dry, _, hd = scan(n, 'sparse_grass', 15*sc, '#d3c39e', .95, None, .50, 1.45); grn, _, hg = scan(n, 'leafy_grass', 8*sc, '#9fb884', .9, None, .80, .92, False); mur, _, _ = scan(n, 'dirt_aerial_02', 44*sc, '#c4a384', .8, None, .65, 1.1)
        sx = n.add('SeparateXYZ'); n.l.new(n.coord('Object'), sx.inputs[0]); th = n.math('MULTIPLY', a, 9.0); rw = n.math('ADD', n.math('MULTIPLY', sx.outputs[0], n.math('COSINE', th)), n.math('MULTIPLY', sx.outputs[1], n.math('SINE', th))); fd = n.math('EXPONENT', n.math('DIVIDE', n.add('CameraData').outputs['View Distance'], -110.0)); rw = n.math('MULTIPLY', n.math('ADD', n.math('SINE', n.math('ADD', n.math('MULTIPLY', rw, 6.28/1.5), n.math('MULTIPLY', n.noise(1.2, 4, .6, n.coord('Object')), 1.6))), 1.0), n.math('MULTIPLY', fd, .5))
        grn = n.mix(n.math('MULTIPLY', rw, .75), grn, srgb('#5d4c38')); soil = n.mix(n.math('MULTIPLY', rw, .45), soil, srgb('#2f261f')); k = n.mix(n.math('GREATER_THAN', a, .46), soil, dry); k = n.mix(n.math('GREATER_THAN', b, 1-green), k, grn); tone = n.math('ADD', .72, n.math('MULTIPLY', d, .55)); t = n.add('VectorMath', operation='SCALE'); n.set(t.inputs[0], k); n.set(t.inputs['Scale'], tone); k = t.outputs[0]
        k = n.mix(n.math('MULTIPLY', n.ramp(n.noise(.0052/sc, 6, .66, n.coord('Object')), .50, .62), bare*2, True), k, mur); w = n.noise(.05/sc, 4, .6, n.coord('Object')); ed = n.ramp(n.math('ADD', e.outputs['Distance'], n.math('MULTIPLY', w, .03)), .022, .036); k = n.mix(ed, n.mix(n.ramp(w, .40, .62), srgb('#6d5b3d'), srgb('#47512a')), k)
        n.p(Base_Color=k, Roughness=.95, Specular_IOR_Level=.2); n.bump(n.math('ADD', hs, hg), .55, .25*sc); return n.m
    return pmat(('farm', green, sc, bare), f)
def drybed(sc=1.0, wet=0.0, ring=True):
    """reservoir floor after the water has gone: cracked grey mud, pale rings where the water stood"""
    def f():
        n = N('bed'); g = n.add('NewGeometry'); s = n.add('SeparateXYZ'); n.l.new(g.outputs['Position'], s.inputs[0]); a, _, ha = scan(n, 'mud_cracked_dry_riverbed_002', 5.5*sc, '#cbbda6', .9, None, .55, 1.15); b, _, hb = scan(n, 'dry_mud_field_001', 16*sc, '#c2ad8f', .9, None, .6, 1.25); c, _, _ = scan(n, 'dirt_aerial_02', 60*sc, '#c8a685', .8, None, .7, 1.1, False); w = n.noise(.02/sc, 6, .66, n.coord('Object')); k = n.mix(n.ramp(w, .40, .60), a, b); k = n.mix(n.math('MULTIPLY', n.ramp(n.noise(.006/sc, 5, .6, n.coord('Object')), .5, .66), .7), k, c)
        o = n.coord('Object'); e1 = vor(n, 1/(1.5*sc), o, 'DISTANCE_TO_EDGE'); e2 = vor(n, 1/(7.0*sc), o, 'DISTANCE_TO_EDGE'); cd = n.math('EXPONENT', n.math('DIVIDE', n.add('CameraData').outputs['View Distance'], -170.0*sc)); cr = n.math('MULTIPLY', n.math('SUBTRACT', 1.0, n.ramp(e1.outputs['Distance'], .02, .055)), cd); cr2 = n.math('MULTIPLY', n.math('SUBTRACT', 1.0, n.ramp(e2.outputs['Distance'], .008, .02)), .8); cr = n.math('MAXIMUM', cr, cr2); k = n.mix(n.math('MULTIPLY', cr, .85), k, srgb('#3a2f25'))
        if ring: r = n.math('SINE', n.math('ADD', n.math('MULTIPLY', s.outputs[2], 5.2), n.math('MULTIPLY', w, 4.0))); k = n.mix(n.math('MULTIPLY', n.ramp(r, .55, .95), .28), k, srgb('#e6dac2'))
        low = n.ramp(n.math('ADD', s.outputs[2], n.math('MULTIPLY', w, 2.4)), 3.0+wet, 5.6+wet); k = n.mix(low, n.mix(.62, k, srgb('#2f2820')), k); n.p(Base_Color=k, Roughness=n.math('ADD', .45, n.math('MULTIPLY', low, .5)), Specular_IOR_Level=.3); h = n.math('SUBTRACT', n.math('MULTIPLY', ha, .5), n.math('MULTIPLY', cr, 1.0)); n.bump(h, .8, .16*sc); return n.m
    return pmat(('bed', sc, wet, ring), f)
def land(fn, m, R=700, step=6, far=9000, fstep=90, c=(0,0), key=None):
    """height field fn(x, y): fine patch near c, coarse sheet to the horizon"""
    a = np.arange(-R, R+step/2, step); X, Y = np.meshgrid(a+c[0], a+c[1]); Z = fn(X, Y).astype(np.float32); gridm('ln', X, Y, Z, m)
    if far: a = np.arange(-far, far+fstep/2, fstep); X, Y = np.meshgrid(a+c[0], a+c[1]); Z = fn(X, Y)-.25; k = ~((np.abs(X[:-1,:-1]+fstep/2-c[0]) < R-fstep*.55)&(np.abs(Y[:-1,:-1]+fstep/2-c[1]) < R-fstep*.55)); gridm('lf', X, Y, Z, m, k)
def bushes(fn, n, R, c=(0,0), seed=5, s=(.25,.75), avoid=None, name='bsh', a='#4a5426', b='#8a8a48', clump=.0):
    """acacia and neem scattered over the land; more of them along field edges"""
    r = np.random.default_rng(seed); x, y = r.uniform(-R, R, n)+c[0], r.uniform(-R, R, n)+c[1]; k = nz(x, y, 210, 4, seed) > clump+r.uniform(-.35, .35, n)
    if avoid is not None: k &= ~avoid(x, y)
    x, y = x[k], y[k]; forest(np.stack([x, y, fn(x, y)-.2], 1), r.uniform(*s, len(x))**1.0, name, seed=seed, a=a, b=b, leaves=1100)
def mesas(y0=5200, seed=5, H=150, col='#b9a176', y_=12000, x0=0):
    """flat-topped Balaghat hills on the horizon, in front of +y"""
    a, b = np.arange(-y_, y_+1, 70.0), np.arange(0, 5200, 50.0); X, Y = np.meshgrid(a, b); q = nz(X, Y, 2400, 5, seed)+.12*np.clip(Y/2600, 0, 1); t = np.clip((q-.02)/.12, 0, 1); Z = -6+H*(.55*t*t*(3-2*t)+.45*np.clip((q-.26)/.08, 0, 1))+nz(X, Y, 330, 5, seed+1)*13
    m = pmat(('mesa', col), lambda: (lambda n: (lambda c, d, g: (lambda s: (n.l.new(g.outputs['Normal'], s.inputs[0]), n.p(Base_Color=n.mix(n.ramp(s.outputs[2], .90, .985), c[0], d[0]), Roughness=.95), n.m)[-1])(n.add('SeparateXYZ')))(scan(n, 'cliff_side', 90, '#9a7a5c', .8, None, .7, .9), scan(n, 'forrest_ground_01', 130, col, .92, None, .7, 1.0), n.add('NewGeometry')))(N('mesa'))); gridm('ms', X+x0, Y+y0, Z, m)
def lake(t, rect, z, chop=.42, c='#1f4a50', c2='#5d6f58', mud=.35, rough=.06): return sea(t, c, c2, chop, rough, rect, z, mud)
# ------------------------------------------------------------------ moving white water
def white(t, v=9.0, foam=.62, seed=0, along=1, tint='#7fa39a', fade=None):
    """aerated water rushing along local -y (along=1) or down z (2): streaks travel with the flow"""
    n = N('white'); tc = n.add('TexCoord'); m = n.add('Mapping'); n.l.new(tc.outputs['Object'], m.inputs[0]); sc = (.9,.16,.16); m.inputs['Scale'].default_value = sc
    for tt in (t[0]-1, t[1]+1): q = v*(tt-t[0]); m.inputs['Location'].default_value = (seed*3.1, q*sc[1] if along == 1 else 0, q*sc[2]*(1 if along == 2 else .55)); m.inputs['Location'].keyframe_insert('default_value', frame=F(tt))
    lin(n); a = n.noise(1.0, 7, .68, m.outputs[0]); b = n.noise(3.6, 5, .7, m.outputs[0]); k = n.ramp(n.math('ADD', n.math('MULTIPLY', a, .7), n.math('MULTIPLY', b, .3)), .62-.42*foam, .80-.42*foam)
    if fade: s = n.add('SeparateXYZ'); n.l.new(n.coord('Object'), s.inputs[0]); q = n.math('ADD', n.math('DIVIDE', n.math('SUBTRACT', s.outputs[1], fade[0]), fade[1]-fade[0], True), 0.0); th = n.math('ADD', n.math('MULTIPLY', a, .65), n.math('MULTIPLY', b, .35)); ex = n.math('DIVIDE', n.math('SUBTRACT', n.math('ABSOLUTE', n.math('SUBTRACT', s.outputs[0], (fade[2]+fade[3])/2)), (fade[3]-fade[2])/2-22), 22.0, True); al = n.ramp(n.math('SUBTRACT', n.math('ADD', th, n.math('MULTIPLY', n.math('SUBTRACT', q, .5), .75)), n.math('MULTIPLY', ex, .55)), .42, .60); n.p(Alpha=al)
    n.p(Base_Color=n.mix(k, srgb(tint), srgb('#f2f6f5')), Roughness=n.math('ADD', .18, n.math('MULTIPLY', k, .5)), Specular_IOR_Level=.4, Subsurface_Weight=0.0); n.bump(n.math('ADD', a, n.math('MULTIPLY', b, .5)), .9, .5); return n.m
def mist(P, t, s=(6, 14), op=.22, col='#f4f8f8', seed=2, rise=1.6, em=0.0):
    """slow spray cards that live through the whole shot"""
    q = np.random.default_rng(seed); png = os.path.join(TEX, 'puff.png')
    m = pmat(('mist', op, col, em), lambda: (lambda n: (lambda T: (n.p(Base_Color=srgb(col), Roughness=1, Specular_IOR_Level=0, Emission_Color=srgb(col), Emission_Strength=em, Alpha=n.math('MULTIPLY', T.outputs[1], op)), n.m)[-1])(n.tex(png, n.coord('UV'))))(N('mist')))
    for p in P:
        me = D().meshes.new('pf'); me.from_pydata([(-.5,-.5,0),(.5,-.5,0),(.5,.5,0),(-.5,.5,0)], [], [(0,1,2,3)]); me.uv_layers.new().data.foreach_set('uv', [0,0,1,0,1,1,0,1]); me.materials.append(m); o = link(D().objects.new('pf', me)); o['uvok'] = 1; o['face'] = 1; o.visible_shadow = o.visible_diffuse = o.visible_glossy = False; z = q.uniform(*s); d = q.normal(0, .6, 2); L = t[1]-t[0]
        for u in (-.1, 1.1): o.location = (p[0]+d[0]*u*L, p[1]+d[1]*u*L, p[2]+rise*u*L*q.uniform(.7, 1.2)); o.scale = (z*(1+.35*u),)*3; o.keyframe_insert('location', frame=F(t[0]+u*L)); o.keyframe_insert('scale', frame=F(t[0]+u*L))
        linear(o)
# ------------------------------------------------------------------ the dam
CR, FRL, TOP, BP = 12.0, 19.2, 24.0, 15.0
def ogee():
    y = np.linspace(0, -20.5, 14); return [(4.5,-6),(4.5,9.5),(3.2,11.4),(1.6,11.95)]+[(q, CR-.0285*abs(q)**2.0) for q in y]+[(-24,.55),(-28,1.0),(-30,1.0),(-30,-6)]
def spillz(y): return np.where(y > -20.5, CR-.0285*np.minimum(np.abs(np.minimum(y, 0)), 20.5)**2, np.interp(-y, [20.5,24,28,30], [0,.55,1.0,1.0]))
def gate_build(col):
    def f():
        e = empty('gt', (0,0,0)); m = steel_mat(col, .35); R = 8.8; an = np.linspace(-.41, .47, 12); o = [(R*math.cos(a), R*math.sin(a)) for a in an]; i = [((R-.16)*math.cos(a), (R-.16)*math.sin(a)) for a in an]; Z = (0,0,PI/2)
        prism('sk', o+i[::-1], -5.92, 5.92, m, e, 0, (0,0,0), Z); [prism('rb', [((R-.16)*math.cos(a), (R-.16)*math.sin(a)), ((R-.75)*math.cos(a), (R-.75)*math.sin(a)), ((R-.75)*math.cos(a+.018), (R-.75)*math.sin(a+.018)), ((R-.16)*math.cos(a+.018), (R-.16)*math.sin(a+.018))], -5.9, 5.9, m, e, 0, (0,0,0), Z) for a in np.linspace(-.38, .44, 7)]
        for x in np.arange(-5.2, 5.3, 1.3): prism('vb', [((R-.16)*math.cos(a), (R-.16)*math.sin(a)) for a in an]+[((R-.5)*math.cos(a), (R-.5)*math.sin(a)) for a in an[::-1]], x-.05, x+.05, m, e, 0, (0,0,0), Z)
        for x in (-4.6, 4.6): [cyl('am', (x*1.12,0,0), (x,(R-.7)*math.cos(a),(R-.7)*math.sin(a)), .28, m, e, 10, 0) for a in (-.26, .06, .33)]; cyl('tr', (x*1.12-.6,0,0), (x*1.12+.6,0,0), .55, m, e, 16, .05)
        return e
    return f
def bay_build():
    e = empty('by', (0,0,0)); Z = (0,0,PI/2); c = concrete('#b9b2a2', 6, 1.15, 2.4); c2 = concrete('#a7a090', 6, 1.0, 2.4); prism('og', ogee(), -7.5, 7.5, c, e, 0, (0,0,0), Z, angle=40)
    prism('pr', [(6.2,-6),(6.2,TOP-.2),(-13,TOP-.2),(-13,15),(-15,12.5),(-23,3.2),(-23,-6)], -1.5, 1.5, c2, e, .12, (7.5,0,0), Z); cyl('ns', (7.5,6.2,-6), (7.5,6.2,TOP-.2), 1.5, c2, e, 20, 0)
    box('dk', (15.02,8.4,.9), (0,1.2,TOP+.25), c, e, .04); box('rd', (15.02,6.6,.06), (0,1.2,TOP+.73), road_mat(), e, 0); [box('kb', (15.02,.35,.35), (0,1.2+s*3.9,TOP+.86), c, e, .03) for s in (-1,1)]
    g = simple('#c7cbc9', .45, .6, name='rail'); [cyl('rl', (-7.5,1.2+s*3.9,TOP+1.0+h), (7.5,1.2+s*3.9,TOP+1.0+h), .045, g, e, 6, 0) for s in (-1,1) for h in (.45,.95)]; [cyl('rp', (x,1.2+s*3.9,TOP+.9), (x,1.2+s*3.9,TOP+2.0), .05, g, e, 6, 0) for s in (-1,1) for x in np.arange(-7, 7.6, 2.0)]
    for y in (-5.0, -8.8): box('cl', (.9,.9,8.2), (7.5,y,TOP+3.9), c, e, .05); box('bm', (15.02,.7,1.1), (0,y,TOP+8.0), c, e, .04)
    box('hp', (15.02,5.4,.35), (0,-6.9,TOP+8.7), c, e, .03); hm = simple('#b8842b', .5, .3, name='hoist', bump=.1); dk = simple('#3d4348', .5, .6, name='hdk'); box('hb', (2.2,1.5,1.3), (0,-6.9,TOP+9.5), hm, e, .08); [cyl('hd', (s*3.4,-6.9,TOP+9.5), (s*5.0,-6.9,TOP+9.5), .62, dk, e, 18, .03) for s in (-1,1)]; cyl('hs', (-5.2,-6.9,TOP+9.5), (5.2,-6.9,TOP+9.5), .12, dk, e, 8, 0)
    [cyl('hr', (-7.5,y,TOP+9.9), (7.5,y,TOP+9.9), .04, g, e, 6, 0) for y in (-4.3,-9.5)]; [cyl('hc', (s*4.6,-6.9,TOP+8.6), (s*4.6,-1.0,17.2), .035, dk, e, 6, 0) for s in (-1,1)]; return e
def bankmat():
    def f():
        n = N('bank'); s = n.add('SeparateXYZ'); n.l.new(n.add('NewGeometry').outputs['Normal'], s.inputs[0]); a, _, ha = scan(n, 'rock_wall_02', 7, '#b3a08a', .8, None, .5, 1.25); b, _, hb = scan(n, 'sparse_grass', 9, '#c9bd98', .95, None, .5, 1.3); g, _, _ = scan(n, 'leafy_grass', 7, '#9da565', .9, None, .8, .95, False); b = n.mix(n.ramp(n.noise(.03, 5, .65, n.coord('Object')), .45, .62), b, g); c, _, _ = scan(n, 'red_laterite_soil_stones', 5, '#c8a385', .8, None, .7, 1.2, False)
        k = n.mix(n.math('GREATER_THAN', s.outputs[1], .1), b, a); k = n.mix(n.math('GREATER_THAN', s.outputs[2], .985), k, c); n.p(Base_Color=k, Roughness=.95); n.bump(n.math('ADD', ha, hb), .8, .25); return n.m
    return pmat(('bank',), f)
def dam_h(SW, L=620, seed=3):
    """ground around the dam: river channel below, wide shallow valley above"""
    def f(x, y):
        a = np.maximum(0, np.abs(x)-SW/2-22); side = 25.5*np.clip(a/L, 0, 1.4)**.85; n1 = nz(x, y, 260, 5, seed); n2 = nz(x, y, 40, 4, seed+1); w = np.clip((y+34)/20, 0, 1); near = np.clip(np.abs(y)/70, 0, 1)
        dn = np.interp(a, [0, 30, 70], [-1.2, 1.5, 5.0])+side*.80+n1*4*near+n2*.5*near+np.clip(-y/2500, 0, 1)*0; up = 1.8+side*.92+np.clip(y/2300, 0, 1.6)*13+n1*5.5*near+n2*.7*near; ch = np.interp(-y, [0, 200, 500, 2500], [1, 1, .55, .35]); a2 = np.maximum(0, np.abs(x+60*np.sin(y/420)*np.clip(-y/300, 0, 1))-(SW/2+6)*ch); riv = np.interp(a2+nz(x, y, 18, 4, 9)*5*(a2 > 0), [0, 9, 45, 160], [-2.6, 3.4, 5.6, 7.5])
        dn = np.where(y < -40, np.maximum(np.minimum(dn, riv+side*.8+4*n1*np.clip(a2/60, 0, 1)), np.where(a2 < 14, riv, -9)), dn); return dn*(1-w)+up*w
    return f
def dam(t, n=11, lvl=FRL, opened=(), lift=.24, dry=False, L=620, gate=STEEL, trees=True, green=.3, R=760, seed=3, fine=4, river=.4, lite=False):
    """lvl = water level (a number, or [(t, z)]); opened = indices of gates that spill"""
    SW = n*BP; H = dam_h(SW, L, seed); C0 = [(i-(n-1)/2)*BP for i in range(n)]
    for i, x in enumerate(C0):
        clone(('bay',), bay_build, (x,0,0)); g = clone(('gate', gate), gate_build(gate), (x,-8.0,15.5))
        if i in opened: g.rotation_euler = (lift*(.8+.4*((i*7) % 5)/5), 0, 0); nappe(x, t, i)
    c = concrete('#aaa392', 6, 1.05, 2.4); Z = (0,0,PI/2)
    for s in (-1, 1): prism('ab', [(9,-8),(9,TOP+.7),(-7,TOP+.7),(-26,2),(-26,-8)], -13, 13, c, None, .15, (s*(SW/2+14.5),0,0), Z); prism('ww', [(-24,-8),(-24,9),(-62,4),(-62,-8)], -.6, .6, c, None, .05, (s*(SW/2+2.0),0,0), Z)
    bm = bankmat(); r0 = SW/2+16
    for s in (-1, 1):
        X = np.linspace(r0, r0+L+80, 60); P_ = [(66,-3),(64,0),(4.6,TOP),(3.9,TOP+.6),(-3.9,TOP+.6),(-4.6,TOP),(-64,-2)]; V = [(s*x, y, z) for x in X for y, z in P_]; k = len(P_); Fc = [(i*k+j, i*k+j+1, (i+1)*k+j+1, (i+1)*k+j) for i in range(59) for j in range(k-1)]; mesh('bk', V, Fc+[tuple(range(k))], bm, None, True, angle=20); box('br', (L+80,5.6,.08), (s*(r0+L/2+40),0,TOP+.64), road_mat(), None, 0); st = [(s*x, q*3.4, TOP+.6) for x in np.arange(r0+4, r0+L, 6) for q in (-1,1)]; merged('pst', *CUBE, TRS(st, np.tile([.28,.28,.9], (len(st), 1))), simple('#e8e4d8', .7, name='gst'))
        [pole(empty('lp', (0,0,TOP+.6)), s*x, -3.2, -1, 8.0) for x in np.arange(r0+20, r0+300, 40)]
    f_ = farm(green); bed = drybed(1.0, 0.0)
    a = np.arange(-R, R+1, fine); X, Y = np.meshgrid(a, a); Zg = H(X, Y).astype(np.float32); up = Y[:-1,:-1] >= 0; gridm('gd', X, Y, Zg, f_, ~up); gridm('gu', X, Y, Zg, bed, up)
    a = np.arange(-9000, 9001, 90.0); X, Y = np.meshgrid(a, a); Z_ = H(X, Y)-.3; inn = (np.abs(X[:-1,:-1]+45) < R-50)&(np.abs(Y[:-1,:-1]+45) < R-50); hi = Z_[:-1,:-1] > (FRL if True else 0)-1.0; up = Y[:-1,:-1] >= -46; gridm('gf', X, Y, Z_, f_, ~inn&(~up|hi)); gridm('gb', X, Y, Z_, bed, ~inn&up&~hi)
    if lvl is not None:
        w = lake(t, (-9000,9000,1.0,9000), 0.0); ks = [(t[0], lvl)] if np.isscalar(lvl) else lvl; keys(w, 'location', [(q, (0,0,z)) for q, z in ks])
    if river is not None: lake(t, (-1500,1500,-6000,-29), river, .5 if opened else .15, '#3a5148', '#6f7560', .7)
    if dry: lake(t, (-3000,3000,30,2600), 2.6, .06, '#4a4a3a', '#77705a', .9)
    if opened:
        xs = [C0[i] for i in opened]; x0, x1 = min(xs)-9, max(xs)+9; o = mesh('bl', *plate(x0-14, x1+14, -170, -27, 40, 60, lambda x, y: .95+(.55+nz(x, y, 5, 4, 5)*.9)*np.interp(-y, [27, 40, 90, 170], [1, 1, .25, .1])), white(t, 7, .40, fade=(-165, -45, x0-14, x1+14), tint='#6d938c'), None); q = np.random.default_rng(8); mist([(q.uniform(x0, x1), q.uniform(-46, -26), q.uniform(1, 6)) for _ in range(int(3.2*len(xs))+6)], t, (9, 20), .20)
    if trees: bushes(H, 5200, 1700, (0,-900), 5, (.35, .95), lambda x, y: (y > -75)|(H(x, y) < 3.2), clump=.05); bushes(H, 1500, 1700, (0,1500), 6, (.3, .8), lambda x, y: (y < 90)|(H(x, y) < FRL+1.2), 'bs2')
    return H, C0
def plate(x0, x1, y0, y1, nx, ny, fn):
    X, Y = np.meshgrid(np.linspace(x0, x1, nx+1), np.linspace(y0, y1, ny+1)); Z = fn(X, Y); V = np.stack([X, Y, Z], -1).reshape(-1, 3).tolist(); i = lambda a, b: a*(nx+1)+b; return V, [(i(a,b), i(a,b+1), i(a+1,b+1), i(a+1,b)) for a in range(ny) for b in range(nx)]
def nappe(x, t, seed=0):
    """sheet that shoots out under a lifted radial gate and runs down the ogee"""
    y = np.concatenate([np.linspace(1.6, -20, 26), np.linspace(-21, -31, 8)]); th = np.interp(-y, [-1.6, 1, 6, 20, 31], [2.5, 1.9, 1.35, 1.1, 1.6]); X, Y = np.meshgrid(np.linspace(-5.95, 5.95, 13), y); Z = spillz(Y)+th[:, None]+nz(X+seed*37, Y, 2.6, 4, 4)*np.interp(-y, [0, 3, 12, 31], [.02, .1, .38, .6])[:, None]; nx = 12; V = np.stack([X, Y, Z], -1).reshape(-1, 3).tolist(); i = lambda a, b: a*(nx+1)+b; mesh('np', V, [(i(a,b), i(a+1,b), i(a+1,b+1), i(a,b+1)) for a in range(len(y)-1) for b in range(nx)], white(t, 13, .66, seed), None, loc=(x,0,0))
# ------------------------------------------------------------------ cracked mud as real plates
def cracked(c=(0,0), R=9.0, cell=.55, fn=None, seed=2, hole=None):
    """polygon plates with gaps and lifted rims; fn = ground height"""
    from scipy.spatial import Voronoi
    q = np.random.default_rng(seed); n = int((2*R/cell)**2); P = q.uniform(-R, R, (n, 2))
    from scipy.spatial import cKDTree
    for _ in range(2): d, i = cKDTree(P).query(P, k=2); v = P-P[i[:, 1]]; P = P+v*np.clip((cell*.62-d[:, 1])/np.maximum(d[:, 1], 1e-6), 0, .8)[:, None]*.5
    vo = Voronoi(P); V, Fc = [], []
    for k, r in enumerate(vo.point_region):
        g = vo.regions[r]
        if not g or -1 in g: continue
        w = vo.vertices[g]
        if np.abs(w).max() > R: continue
        ce = w.mean(0)
        if hole and np.hypot(*(ce+np.array(c)-hole[:2])) < hole[2]: continue
        L = []                                    # rough outline
        for a, b in zip(w, np.roll(w, -1, 0)): L += [a, (a+b)/2+q.normal(0, .035*cell, 2)]
        w = np.array(L); m = len(w); d = np.linalg.norm(w-ce, axis=1, keepdims=True); rim = ce+(w-ce)*(1-(.030+.02*q.random())/np.maximum(d, .08)); inn = ce+(rim-ce)*.72; tl = q.normal(0, .018, 2); z = (fn(ce[0]+c[0], ce[1]+c[1]) if fn else 0)+q.normal(0, .012); up = cell*.055*q.uniform(.5, 1.5); H_ = lambda p, e: z+e+((p-ce)@tl); b = len(V)
        V += [(*p, H_(p, up)-.012) for p in rim]+[(*p, H_(p, up*.25)) for p in inn]+[(*(ce+(p-ce)*1.0), H_(p, up)-.05-cell*.35) for p in rim]+[(*ce, H_(ce, 0))]
        for j in range(m): e = (j+1) % m; Fc += [(b+j, b+e, b+m+e, b+m+j), (b+2*m+j, b+2*m+e, b+e, b+j)]; Fc.append((b+m+j, b+m+e, b+3*m))
    def f():
        n = N('plt'); a, r, h = scan(n, 'mud_cracked_dry_03', 3.1, '#cdbda4', .75, None, .5, 1.25); b2, _, _ = scan(n, 'dry_mud_field_001', 4.0, '#c4b094', .8, None, .55, 1.35); i = n.add('NewGeometry').outputs['Random Per Island']; k = n.mix(.55, a, b2); s = n.add('VectorMath', operation='SCALE'); n.set(s.inputs[0], k); n.set(s.inputs['Scale'], n.math('ADD', .78, n.math('MULTIPLY', i, .42))); n.p(Base_Color=s.outputs[0], Roughness=.95, Specular_IOR_Level=.2); n.bump(n.math('ADD', h, n.math('MULTIPLY', n.noise(30, 5, .7, n.coord('Object')), .4)), .5, .02); return n.m
    o = mesh('crk', V, Fc, pmat(('plt',), f), None, True, angle=30, loc=(*c, 0)); a = np.arange(-R, R+.6, .5); X, Y = np.meshgrid(a+c[0], a+c[1]); gridm('crb', X, Y, (fn(X, Y) if fn else X*0)-.05-cell*.3, simple('#2a211a', .95, name='crkb')); return o
# ------------------------------------------------------------------ pipes
def pipeskin(c='#1e5a86', band=True):
    """fusion-bonded blue coat: scuffs, chalky dust, handling marks"""
    def f():
        n = N('pskin'); o = n.coord('Object'); w = n.noise(1.6, 6, .68, o); s = n.noise(9, 5, .72, n.coord('Object', (.18, 1, 1))); c0 = n.mix(n.math('MULTIPLY', w, .5), srgb(c), srgb('#2f78a6')); up = n.add('SeparateXYZ'); n.l.new(n.add('NewGeometry').outputs['Normal'], up.inputs[0]); dst = n.math('MULTIPLY', n.math('MAXIMUM', up.outputs[2], 0.0), n.ramp(w, .35, .7)); c0 = n.mix(n.math('MULTIPLY', dst, .42), c0, srgb('#a48a6c')); sc = n.ramp(s, .66, .74); c0 = n.mix(n.math('MULTIPLY', sc, .7), c0, srgb('#8fa1a8')); n.p(Base_Color=c0, Roughness=n.math('ADD', .30, n.math('MULTIPLY', w, .30)), Coat_Weight=.35, Coat_Roughness=.15); n.bump(n.math('ADD', w, n.math('MULTIPLY', s, .5)), .18, .012); return n.m
    return pmat(('pskin', c), f)
def lining(): return pmat(('lining',), lambda: (lambda n: (lambda c: (n.p(Base_Color=c[0], Roughness=.8), n.bump(c[2], .3, .02), n.m)[-1])(scan(n, 'brushed_concrete', 3, '#c2beb4', 1, None, .2, 1.6)))(N('linin')))
def pipe_build(L=6.0, R=.6, c='#1e5a86'):
    """ductile iron pipe, spigot at x = 0, socket at x = L"""
    def f():
        e = empty('pp', (0,0,0)); Z = (0,0,-PI/2); t = R*.055+.012; b = R*1.17+.02; q = min(.42, R*.55); revolve('o', [(R-t,0),(R,.02),(R,L-q*1.5),(b*.985,L-q),(b,L-q*.9),(b,L-.05),(b*.97,L),(R*1.035,L)], pipeskin(c), e, 48, rot=Z, angle=40); revolve('i', [(R*1.035,L),(R*1.035,L-q*.8),(R-t,L-q*.95),(R-t,0)], lining(), e, 48, rot=Z, angle=40); revolve('bn', [(R*1.002,L*.10),(R*1.004,L*.10),(R*1.004,L*.10+.10),(R*1.002,L*.10+.10)], simple('#e9e7df', .5, name='pbn'), e, 48, rot=Z); return e
    return f
def pipe(loc=(0,0,0), rot=0, L=6.0, R=.6, c='#1e5a86', parent=None): return clone(('pipe', L, R, c), pipe_build(L, R, c), loc, rot, parent)
def cutpipe(x0, x1, R, t, y=0, z=0, v=6.0, lev=1.0, parent=None, a0=PI*.12, a1=PI*.88, step=6.0, rev=None, water_=True):
    """pipe along x with its front (-y) half cut away; clear water runs inside. rev = time when the flow turns round"""
    e = empty('cp', (0,y,z), parent); th = R*.09; n = 40; A = np.linspace(-PI/2+PI*.02, PI*1.5-PI*.02, 60); keep = [a for a in np.linspace(-a0, PI+a0, n)]
    def shell_(r0, r1, xa, xb, m, nm):       # open towards -y
        V, Fc = [], []; B = np.linspace(PI/2-PI*.60, PI/2+PI*.60, n)       # angles measured from +z over +y
        B = np.linspace(-PI*.08, PI*1.08, n)
        for x in (xa, xb):
            for r in (r0, r1): V += [(x, r*math.sin(b), r*math.cos(b)) for b in B]
        q = lambda i, j, k: (i*2+j)*n+k
        for k in range(n-1): Fc += [(q(0,1,k), q(1,1,k), q(1,1,k+1), q(0,1,k+1)), (q(0,0,k+1), q(1,0,k+1), q(1,0,k), q(0,0,k))]
        for k in (0, n-1): Fc.append((q(0,0,k), q(1,0,k), q(1,1,k), q(0,1,k)))
        for i in (0, 1): Fc += [(q(i,0,k), q(i,1,k), q(i,1,k+1), q(i,0,k+1)) for k in range(n-1)]
        return mesh(nm, V, Fc, m, e, True, angle=40)
    shell_(R*.91, R, x0, x1, pipeskin(), 'cs'); shell_(R*.87, R*.91, x0, x1, lining(), 'cl')
    for x in np.arange(x0+step, x1-.1, step): shell_(R, R*1.13, x-R*.45, x+R*.05, pipeskin('#184a70'), 'cb')
    if water_:
        nm = N('pwat'); tc = nm.add('TexCoord'); mp = nm.add('Mapping'); nm.l.new(tc.outputs['Object'], mp.inputs[0]); s_ = (.55/R, 2.6/R, 2.6/R); mp.inputs['Scale'].default_value = s_
        ks = [(t[0]-1, v), (t[1]+1, 0)] if rev is None else None; p = 0
        for a, b in (((t[0]-1, 0), (t[1]+1, -v*(t[1]-t[0]+2))),) if rev is None else (((t[0]-1, 0), (rev, -v*(rev-t[0]+1))), ((rev+.25, -v*(rev-t[0]+1)), (t[1]+1, -v*(rev-t[0]+1)+v*(t[1]+.75-rev)))):
            for tt, d in (a, b): mp.inputs['Location'].default_value = (d*s_[0], 0, 0); mp.inputs['Location'].keyframe_insert('default_value', frame=F(tt))
        lin(nm); a = nm.noise(1.0, 6, .62, mp.outputs[0]); b = nm.noise(4.0, 4, .6, mp.outputs[0]); k = nm.math('MULTIPLY', nm.ramp(nm.math('ADD', nm.math('MULTIPLY', a, .6), nm.math('MULTIPLY', b, .4)), .44, .74), .75); nm.p(Base_Color=nm.mix(k, srgb('#0a4f78'), srgb('#4fb6dc')), Roughness=.08, Coat_Weight=.6, Specular_IOR_Level=.6, Emission_Color=nm.mix(k, srgb('#0a62a0'), srgb('#5cc6ea')), Emission_Strength=.30); nm.bump(nm.math('ADD', a, nm.math('MULTIPLY', b, .4)), .45, R*.12); r = R*.868; B = np.linspace(-.02*PI, 1.02*PI, 36); V = [(x, r*math.sin(b_), min(r*math.cos(b_), r*(2*lev-1))) for x in (x0, x1) for b_ in B]; m = 36; mesh('cw', V, [(k, m+k, m+(k+1) % m, (k+1) % m) for k in range(m)], quiet(nm.m), e, True, angle=40)
    return e
def chevrons(path, t0, t1, n=8, v=8.0, s=1.0, col=SKY, face='y', es=2.6, rev=None):
    """glowing arrowheads that travel along a polyline; flat towards -y (face y) or lying (face z)"""
    P = np.asarray(path, float); d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]); L = d[-1]; at = lambda q: np.array([np.interp(q, d, P[:, i]) for i in range(3)]); m = glow(col, es)
    S = [(-.5,-.55),(-.05,0),(-.5,.55),(-.12,.55),(.38,0),(-.12,-.55)]
    for i in range(n):
        o = prism('chv', [(x*s, z*s) for x, z in S], -.05*s, .05*s, m, None, 0); last = None; o.rotation_mode = 'XYZ'; o.visible_shadow = False
        for f in range(0, int((t1-t0)*30)+4, 3):
            t = t0+f/30; q = v*(t-t0) if rev is None or t < rev else v*(2*rev-t0-t); u = (q+i*L/n) % L; a, b = at(max(0, u-.2)), at(min(L, u+.2)); g = b-a; sg = 1 if rev is None or t < rev else -1; g = g*sg; ed = min(1, min(u, L-u)/(L*.08)); wrap = last is not None and abs(u-last) > L*.5; last = u; o.location = at(u); o.scale = (max(1e-3, ed),)*3; o.rotation_euler = (0, -math.atan2(g[2], g[0]), 0) if face == 'y' else (PI/2*0-PI/2, 0, math.atan2(g[1], g[0])) if False else ((0, -math.atan2(g[2], g[0]), 0) if face == 'y' else (-PI/2, 0, math.atan2(g[1], g[0])))
            for k in ('location', 'scale', 'rotation_euler'): o.keyframe_insert(k, frame=F(t))
        for fc in fcurves(o):
            for k in fc.keyframe_points: k.interpolation = 'CONSTANT' if rev and 'rotation' in fc.data_path else 'LINEAR'
