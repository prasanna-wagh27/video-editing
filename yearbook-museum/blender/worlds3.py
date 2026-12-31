"""the river with the wooden bridge in Himachal, and the Golden Temple at night"""
from worlds import *
from worlds2 import dune_mat
def rapids(col='#6d8078', deep='#3d4f4b', hot=()):
    """fast shallow river: standing waves are real geometry, foam streaks run downstream (+x to -x). hot = [(x, y, radius)] white water behind rocks"""
    N = Nodes('rapids'); co = N.coord('Object'); mp = N.n('Mapping'); N.l(co, mp.inputs[0]); mp.inputs['Scale'].default_value = (.55, 1.7, 1); L = mp.inputs['Location']; L.default_value = (0, 0, 0); L.keyframe_insert('default_value', frame=1); L.default_value = (.55*1.5*20, 0, 0); L.keyframe_insert('default_value', frame=601); fcl(N.t)
    n = lambda s, d, r=.6: (lambda x: (setattr(x.inputs['Scale'], 'default_value', s), setattr(x.inputs['Detail'], 'default_value', d), setattr(x.inputs['Roughness'], 'default_value', r), N.l(mp.outputs[0], x.inputs[0]), x.outputs[0])[-1])(N.n('TexNoise'))
    a, b = n(1.1, 9, .68), n(5.0, 8, .7); at = N.n('Attribute', attribute_name='foam'); M_ = lambda op, p, q: (lambda x: ([N.l(v, x.inputs[i]) if hasattr(v, 'links') else setattr(x.inputs[i], 'default_value', v) for i, v in enumerate((p, q))], x.outputs[0])[1])(N.n('Math', operation=op))
    f = N.ramp(M_('ADD', M_('MULTIPLY', a, .75), M_('ADD', M_('MULTIPLY', b, .75), M_('MULTIPLY', at.outputs['Fac'], .30))), .84, 1.08); bp = N.n('Bump'); bp.inputs[0].default_value = .75; bp.inputs['Distance'].default_value = .16; N.l(M_('ADD', a, M_('MULTIPLY', b, .45)), bp.inputs['Height']); N.set(Base_Color=N.mix(f, N.mix(a, srgb(deep), srgb(col)), srgb('#f1f6f6')), Roughness=M_('ADD', .07, M_('MULTIPLY', f, .5)), IOR=1.33, Normal=bp.outputs[0]); return N.m
def w_river():
    T = DUR[0]; r = R_(21); world('kloofendal_48d_partly_cloudy_puresky', 1.15, .55); sun(48, 150, 5.4, '#fff3de')
    bank = lambda x: 12.5+1.5*np.sin(np.asarray(x)*.22)+.10*np.asarray(x); hh = lambda X, Y: np.clip((np.asarray(Y)-bank(X))*.22, -1.2, 1.9)+.30*fb(X, Y, 5, 4, 3)+np.clip(np.asarray(Y)-34, 0, 90)*.10; h1 = lambda x, y: float(hh(np.array([x]), np.array([y]))[0])
    land((-50, 60), (4, 120), hh, ground('ganges_river_pebbles', 'dry_riverbed_rock', 2.2, 3.0, '#e6e2da', '#ded9cf', .12, 1.0), 420)
    rocks = [(-1.7, 6.1, 1.0), (1.9, 8.6, .8), (-3.6, 9.4, .9), (4.4, 6.4, .9), (.4, 10.8, .75)]; X, Y = np.meshgrid(np.linspace(-26, 30, 700), np.linspace(-3, 17, 330)); W = .10*np.sin(X*1.9+3*fb(X, Y, 4, 3, 5))*(.4+fb(X, Y, 6, 2, 8)+.5)+.22*fb(X, Y, 1.7, 4, 9); foam = .55*np.clip(fb(X, Y, 5, 3, 14)*2.4+.1, 0, 1)
    for x, y, s in rocks: d = np.hypot((X-(x-1.5*s))/(2.0*s), (Y-y)/(.8*s)); foam += np.exp(-d**2)*.75; d2 = np.hypot((X-(x+.8*s))/(.5*s), (Y-y)/(.8*s)); W += .16*np.exp(-d2**2)-.10*np.exp(-np.hypot((X-(x-1.2*s))/(.8*s), (Y-y)/(.6*s))**2); foam += .6*np.exp(-d2**2)
    o = grid('river', X, Y, W, rapids()); at = o.data.attributes.new('foam', 'FLOAT', 'POINT'); at.data.foreach_set('value', np.clip(foam, 0, 1.3).astype(np.float32).ravel())
    pale = scans('namaqualand_boulder_0', sat=.22, val=1.75, tint='#f3f0ea'); small = scans('namaqualand_boulders_01', 'namaqualand_rocks_01', sat=.25, val=1.6, tint='#f3f0ea')
    for i, (x, y, s) in enumerate(rocks): put(pale[(i*2+2) % len(pale)], (x, y, -.62*s), (s*.85, s*.8, s*.85), (0, 0, i*1.3))
    P = [(x, y, h1(x, y)-.22) for x, y in zip(r.uniform(-22, 26, 620), 11.6+22*r.uniform(0, 1, 620)**1.5) if y > float(bank(x))-1.5]; scatter(pale, P, 5, (.28, .85), .35); P = [(x, y, h1(x, y)-.03) for x, y in zip(r.uniform(-16, 20, 2600), 11.6+14*r.uniform(0, 1, 2600)**1.3) if y > float(bank(x))-1.0]; scatter(small, P, 6, (.8, 1.9), .4)
    big = pale[2]; put(big, (2.35, -.4, -1.15), (2.0, 1.6, 1.0), (0, 0, .4))   # the flat rock we stand on
    # alder trees, pines, hills, snow peaks far away
    tr = scans('tree_small_02'); scatter(tr, [(x, y, h1(x, y)-.1) for x, y in [(-10.5, 24), (-7.6, 27), (-4.9, 25.5), (-13.5, 27), (-3.3, 31), (-9, 31), (-16, 30), (-5.5, 35), (-20, 28), (14, 48), (19, 46), (24, 50)]], 3, (1.5, 2.1), .03); scatter(plants('shrub_02'), [(x, y, h1(x, y)-.05) for x, y in zip(r.uniform(-20, 24, 60), r.uniform(25, 34, 60))], 4, (.7, 1.5))
    firs([(x, y, h1(x, y)-.2) for x, y in zip(r.uniform(-60, 60, 110), r.uniform(60, 110, 110))], (.5, .9), 4)
    import scenes as S; X, Y = np.meshgrid(np.linspace(-7000, 7000, 1100), np.linspace(500, 11000, 1000)); mo = grid('mount', X, Y, S.massif(X, Y), S.snowmat(False)); mo.scale = (1.0, .8, .66); mo.rotation_euler = (0, 0, -.10); mo.location = (2300, 200, -60)
    H = lambda X, Y: np.maximum.reduce([z*np.exp(-(((X-x)/q)**2+((Y-y)/(q*.7))**2)) for x, y, z, q in ((-210,330,120,150),(-60,420,70,130),(230,380,105,150),(420,460,170,170),(-430,430,190,190),(90,520,60,160))])+fb(X, Y, 90, 5, 6)*26-9; land((-560, 560), (95, 640), H, ground('aerial_grass_rock', 'forrest_ground_01', 40, 22, '#8f9f6e', '#7c8a5c', .02), 380); q = R_(9); XX, YY = q.uniform(-330, 330, 2600), 120+400*q.uniform(0, 1, 2600)**1.2; ZZ = H(XX, YY); firs([(x, y, z-1) for x, y, z in zip(XX, YY, ZZ) if z > 3 and abs(x) < 40+.62*y], (1.5, 2.6), 5)
    # old timber bridge
    w1, w2, w3 = wood('weathered_planks', 1.5, '#e9dfd0', 2.7, .55, axis=1), wood('weathered_planks', 1.5, '#e9dfd0', 2.5, .5, axis=0), wood('weathered_planks', 1.5, '#e9dfd0', 2.5, .5, axis=2); y0 = 13.4; dz = lambda x: 1.42+.035*x+.10*math.sin(x*.35)
    for i in range(74): x = -1.2+i*.27; box((.245, 1.7+r.uniform(-.12, .2), .055), (x, y0+r.uniform(-.05, .05), dz(x)+r.uniform(-.012, .012)), w1, .008, (r.normal(0, .012), r.normal(0, .02), r.normal(0, .03)))
    for yy in (-.62, 0, .62): curve_obj([(x, y0+yy+.03*math.sin(x), dz(x)-.17) for x in np.linspace(-1.6, 19, 24)], .135, w2)
    for s in (-1, 1):
        for i in range(15): x = -1.0+i*1.35; box((.075, .075, 1.02), (x, y0+s*.86, dz(x)+.44), w3, .01, (r.normal(0, .05), r.normal(0, .06), r.normal(0, .2))); (box((.05, .05, 1.0), (x+.25, y0+s*1.05, dz(x)+.30), w3, .008, (s*.42, .30, 0)) if i % 3 == 0 else None)
        for k in range(7): x = -1.0+k*2.7+1.35; [box((2.85, .045, .095), (x, y0+s*.91, dz(x)+h+r.normal(0, .012)), w2, .008, (0, -.035+r.normal(0, .010), 0)) for h in (.52, .90)]
    r2 = R_(4)
    for i in range(95): a = r2.uniform(0, 2*PI); z = r2.uniform(-.4, 1.05); put(pale[int(r2.integers(5))], (.2+.75*math.cos(a), y0+.95*math.sin(a), z-.05), r2.uniform(.16, .30), tuple(r2.uniform(0, 6, 3)))
    box((1.2, 1.6, 1.5), (.2, y0, .4), scan('dry_riverbed_rock', 1.5), .1)
    camk([(0, (.5, -3.2, 1.35), (.2, 13, 2.2)), (T, (.9, 2.4, 1.75), (2.2, 14, 3.1))], 25, 5.6, focus=[(0, 12), (T, 10)], e=lin, shake=.025); return dict(fog=('#b9cbe0', 60, 1500, .55))
# =============================================================== Golden Temple at night
def goldwork(glowk=.10, scale=1.0):
    """gilded copper sheets: embossed floral relief, dents and uneven polish"""
    k = ('goldwork', glowk, scale)
    from kit import _M
    if k in _M: return _M[k]
    N = Nodes('gild'); v = N.mapped(scale); vo = N.n('TexVoronoi', feature='SMOOTH_F1'); vo.inputs['Scale'].default_value = 5.5; N.l(v, vo.inputs[0]); fl = N.n('Math', operation='SINE'); q = N.n('Math', operation='MULTIPLY'); N.l(vo.outputs[0], q.inputs[0]); q.inputs[1].default_value = 34; N.l(q.outputs[0], fl.inputs[0]); n = N.noise(2.2, 7); r = N.n('MapRange'); N.l(n, r.inputs[0]); r.inputs[1].default_value, r.inputs[2].default_value, r.inputs[3].default_value, r.inputs[4].default_value = .3, .7, .22, .48; nm = N.n('NormalMap'); nm.inputs[0].default_value = .5; N.l(N.tex(f'{PH}/worn_plaster_wall_nor.jpg', N.mapped(.7), True), nm.inputs[1]); b = N.n('Bump'); b.inputs[0].default_value = .55; b.inputs['Distance'].default_value = .035; N.l(fl.outputs[0], b.inputs['Height']); N.l(nm.outputs[0], b.inputs['Normal']); col = N.mix(N.ramp(n, .35, .7), srgb('#ffd35c'), srgb('#eea52c')); N.set(Base_Color=col, Metallic=.62, Roughness=r.outputs[0], Normal=b.outputs[0], Emission_Color=col, Emission_Strength=glowk); N.m.cycles.emission_sampling = 'NONE'; _M[k] = N.m; return N.m
def arch(w, h, d, loc, m, inner, rot=0, cusps=5, lat=False):
    """pointed, cusped archway with a dark or lit inside; faces -y"""
    n = 26; top = [(-math.cos(t)*w/2*(1-.05*abs(math.sin(t*cusps))), h*.62+(h*.38)*math.sin(t)**.8*(1-.06*abs(math.sin(t*cusps)))) for t in np.linspace(0, PI, n)]; pts = [(-w/2, 0)]+top+[(w/2, 0)]; e = link(D.objects.new('arch', None)); P = [sweep('ar', [(0,0),(0,d),(.05*w+.03,d+.03),(.08*w+.05,d),(.08*w+.05,0)], [(lambda u, q, p=p: (p[0]*(1+2*u/w), -q, p[1]+(u if p[1] > h*.6 else 0))) for p in pts], m), mesh('in', [(x, -.01, z) for x, z in pts], [tuple(range(len(pts)))], inner)]+([box((.035,.03,h*.93), (x*w, -.035, h*.47), m, 0) for x in (-.25, 0, .25)]+[box((w*.98,.03,.035), (0, -.035, z*h), m, 0) for z in (.22, .44, .64)] if lat else [])
    for o in P: o.parent = e
    e.location, e.rotation_euler = loc, (0, 0, rot); return e
def lit(lo, hi, h, e=1.0):
    """lamp-lit room seen through an opening: bright near the lamp, falling into shadow"""
    N = Nodes('room'); s = N.n('SeparateXYZ'); N.l(N.coord(), s.inputs[0]); q = N.n('MapRange', interpolation_type='SMOOTHSTEP'); N.l(s.outputs[2], q.inputs[0]); q.inputs[1].default_value, q.inputs[2].default_value = h*.05, h*.85; c = N.mix(q.outputs[0], srgb(lo), srgb(hi)); N.set(Base_Color=srgb(lo), Roughness=.6, Emission_Color=c, Emission_Strength=e); N.m.cycles.emission_sampling = 'NONE'; return N.m
def dome(loc, R, m, ribs=16, sq=.86, fin=True):
    """fluted, slightly bulbous dome on a lotus ring with a finial"""
    pr = [(.92,0),(1.0,.12),(1.03,.30),(.99,.52),(.86,.74),(.64,.93),(.36,1.06),(.12,1.13),(0,1.15)]; from scipy.interpolate import PchipInterpolator; t = np.linspace(0, 1, 30); T_ = np.linspace(0, 1, len(pr)); ru, rz = PchipInterpolator(T_, [p[0] for p in pr])(t), PchipInterpolator(T_, [p[1] for p in pr])(t); n = ribs*6
    sec = [(1+.045*abs(math.sin(a*ribs/2)))*np.array([math.cos(a), math.sin(a)]) for a in np.linspace(0, 2*PI, n+1)]; o = sweep('dome', [tuple(p) for p in sec], [(lambda u, w, a=a, z=z: (u*a*R, w*a*R, z*R*sq)) for a, z in zip(ru, rz)], m); o.location = loc; x, y, z = loc
    lathe([(R*.9,-.16*R),(R*1.06,-.12*R),(R*1.12,-.03*R),(R*1.0,.03*R),(R*.9,.02*R)], loc, m, 48)
    if fin: q = R*.30; lathe([(q*1.5,0),(q*1.2,.12*q),(q*.35,.3*q),(q*.75,.75*q),(q*.7,1.05*q),(q*.2,1.4*q),(q*.4,1.7*q),(q*.14,2.0*q),(q*.05,3.2*q),(0,3.3*q)], (x, y, z+1.10*R*sq), m, 20)
def w_golden():
    T = DUR[0]; w = D.worlds.new('w'); bpy.context.scene.world = w; w.use_nodes = True; b_ = w.node_tree.nodes['Background']; b_.inputs[0].default_value = srgb('#1a1f33'); b_.inputs[1].default_value = .45; r = R_(31)
    mesh('w', [(-120,-20,0),(120,-20,0),(120,62,0),(-120,62,0)], [(0,1,2,3)], water('#10181a', '#05090b', 1.5, .30, .045, .5)); g = goldwork(.05); g2 = goldwork(.07, 1.8); mar = plain('#efe6d8', .35, real=('white_rough_plaster', 1.6, .35), ao=.3); wm = glow('#ffcf7d', 2.4); cx, cy, W = -2.4, 27, 12.6; z0 = .55; F = cy-W/2
    box((W+4.4, W+4.4, .5), (cx, cy, .28), mar, .04); box((W+4.6, W+4.6, .08), (cx, cy, .56), plain('#d9c9ae', .3, real=('white_rough_plaster', 1.2, .4)), .02)
    [lathe([(0,0),(.05,0),(.05,.55),(.085,.6),(0,.72)], (x, F-1.95, .58), mar, 8) for x in np.linspace(cx-W/2-2, cx+W/2+2, 30)]; box((W+4.1, .05, .06), (cx, F-1.95, 1.05), g, .01); box((W+4.1, .05, .05), (cx, F-1.95, .80), g, .01)
    # ground floor marble, first floor gilded
    box((W, W, 3.5), (cx, cy, z0+1.75), mar, .03); box((W+.05, W+.05, 2.5), (cx, cy, z0+3.55+1.25), g, .03)
    for z, d, h, m in ((3.42, .5, .16, g), (3.60, .22, .10, g2), (4.05, .10, .07, g2), (5.95, .16, .10, g2), (6.15, .75, .12, g), (6.28, .5, .10, g2)): box((W+d*2, W+d*2, h), (cx, cy, z0+z), m, .02)
    [box((.09, .34, .22), (x, F-.24, z0+3.28), g, .01) for x in np.linspace(cx-W/2, cx+W/2, 46)]+[box((.09, .48, .20), (x, F-.36, z0+6.02), g, .01) for x in np.linspace(cx-W/2-.3, cx+W/2+.3, 50)]
    r1, r2, r3 = lit('#5a2c08', '#ffb84e', 2.75, 1.5), lit('#2a1505', '#b8691c', 2.1, .8), lit('#3a1c05', '#ffab3c', 1.45, 1.1)
    for i, x in enumerate(np.linspace(-1, 1, 7)*W*.43): big = i == 3; arch(2.2 if big else 1.05, 2.75 if big else 2.1, .12, (cx+x, F-.01, z0+(0 if big else .35)), g if big else mar, r1 if big else r2, 0, 7, not big); (box((1.35,.05,.5), (cx+x, F-.03, z0+2.85), g, .01) if not big else None)
    for i, x in enumerate(np.linspace(-1, 1, 9)*W*.445): arch(.86, 1.45, .13, (cx+x, F-.03, z0+4.22), g2, r3, 0, 5, True); [box((.07,.10,1.75), (cx+x+s*.62, F-.06, z0+5.0), g2, .02) for s in (-1, 1)]
    box((2.9, .7, .10), (cx, F-.35, z0+4.15), g, .02); [box((.05,.05,.5), (cx+x, F-.66, z0+4.4), g2, 0) for x in np.linspace(-1.4, 1.4, 15)]; box((2.9,.07,.06), (cx, F-.66, z0+4.68), g, .01)
    # parapet of small domes, corner kiosks, pavilion and main dome
    zr = z0+6.33
    for x in np.linspace(-1, 1, 23): dome((cx+x*(W/2+.1), F-.12, zr+.30), .17, g2, 8); box((.26,.26,.3), (cx+x*(W/2+.1), F-.12, zr+.15), g, .02)
    for y in np.linspace(.08, 1, 12): [dome((cx+s*(W/2+.1), F+y*W, zr+.30), .17, g2, 8) for s in (-1, 1)]
    for sx in (-1, 1):
        for sy in (-1, 1):
            x, y = cx+sx*(W/2-.75), cy+sy*(W/2-.75); box((1.7,1.7,.3), (x, y, zr+.12), g, .02); [lathe([(0,0),(.10,0),(.08,.1),(.07,1.0),(.12,1.12),(0,1.12)], (x+a*.62, y+b*.62, zr+.27), g2, 10) for a in (-1,0,1) for b in (-1,0,1) if a or b]; box((1.95,1.95,.12), (x, y, zr+1.44), g, .03); lathe([(.85,0),(.8,.2),(.72,.26),(0,.26)], (x, y, zr+1.5), g2, 32); dome((x, y, zr+1.8), .72, g, 14); L_ = D.lights.new('p', 'POINT'); L_.energy = 40; L_.color = srgb('#ffc266')[:3]; l = link(D.objects.new('p', L_)); l.location = (x, y, zr+.8)
    box((5.6,5.6,1.5), (cx, cy, zr+.75), g, .03); [arch(.7, 1.05, .08, (cx+x, cy-2.82, zr+.2), g2, r3, 0, 5) for x in np.linspace(-2.1, 2.1, 5)]; box((6.3,6.3,.14), (cx, cy, zr+1.55), g, .03); [dome((cx+x, cy-2.95, zr+1.8), .15, g2, 8) for x in np.linspace(-2.9, 2.9, 11)]; lathe([(2.6,0),(2.55,.35),(2.35,.5),(0,.5)], (cx, cy, zr+1.6), g, 48); dome((cx, cy, zr+2.15), 2.35, g, 28, .78)
    # causeway to the right with lamps, white arcade all around, clock tower behind
    box((60, 2.6, .5), (cx+W/2+31, cy, .28), mar, .03); cz = 3.0; box((60, 3.0, .16), (cx+W/2+31, cy, cz), plain('#d8b46a', .5, real=('worn_plaster_wall', 1.5, .5)), .02)
    for i in range(24): x = cx+W/2+2+i*2.2; [box((.10,.10,2.5), (x, cy+s*1.35, 1.75), g, .01) for s in (-1, 1)]; f = mesh('lan', *ico(.17, 2), glow('#fff0cc', 16), smooth=True); f.location = (x+1.1, cy-1.5, 2.45); lathe([(0,0),(.2,.0),(.12,.14),(0,.3)], (x+1.1, cy-1.5, 2.6), g, 8)
    yb = 56; wb = plain('#dfe3ea', .6, real=('white_rough_plaster', 3, .35), ao=.5); box((190, 6, 6.6), (0, yb+3, 3.3), wb, .05); [box((190, .7, .25), (0, yb-.2, z), wb, .03) for z in (3.5, 6.7)]; [box((190,.12,.9), (0, yb-.3, 7.2), wb, .02)]
    ins, inn = glow('#ffcf7a', 1.8), glow('#cfe0ff', 1.3)
    for i in range(70): x = -78+i*2.3; arch(1.6, 2.6, .16, (x, yb-.02, .5), wb, inn if i % 7 else ins, 0, 5); arch(1.5, 2.2, .14, (x, yb-.02, 3.9), wb, ins, 0, 5)
    for x in (-46, -24, 14, 33, 52): box((4.2, 4.2, 3.2), (x, yb+1.2, 8.2), wb, .04); [arch(1.0, 1.9, .1, (x+a, yb-.92, 7.3), wb, ins, 0, 5) for a in (-1.2, 1.2)]; [dome((x+a*1.6, yb+1.2+b*1.6, 10.1), .55, wb, 10) for a in (-1,1) for b in (-1,1)]; dome((x, yb+1.2, 10.1), 1.1, wb, 14)
    box((3.6,3.6,13), (4.8, yb+6, 6.5), wb, .05); lathe([(2.5,0),(2.4,.3),(1.9,.5),(0,.5)], (4.8, yb+6, 13), wb, 32); dome((4.8, yb+6, 13.6), 2.0, plain('#c9d6f4', .4, real=('white_rough_plaster', 2, .3)), 16, 1.0); lathe([(0,0),(.9,0),(.9,.08),(0,.08)], (4.8, yb+4.15, 11.2), glow('#fff6da', 2), 40).rotation_euler = (PI/2, 0, 0)
    for x in np.linspace(-60, 66, 15): f = mesh('fl', *ico(.22, 2), glow('#fff2d0', 60), smooth=True); f.location = (x, yb-.6, 8.3)
    for x in (cx-W/2-2.3, cx+W/2+2.3): f = mesh('fl', *ico(.13, 2), glow('#ffe0a0', 70), smooth=True); f.location = (x, F-1.6, 2.6); lathe([(0,0),(.05,0),(.04,2.0),(0,2.0)], (x, F-1.6, .58), g, 8)
    dots([(r.uniform(-60, 60), yb-1.2, .75+r.uniform(0, .6)) for _ in range(260)], .09, '#ffe6bd', 2.2)
    area((cx-9, F-9, 1.2), (cx-1, cy, 5), 2100, 2.2, '#ffd99c'); area((cx+9, F-9, 1.2), (cx+1, cy, 5), 1500, 2.2, '#ffe0aa'); area((cx, F-7, 11), (cx, cy, 8), 900, 4, '#ffe6bd'); area((-34, yb-14, 3), (-34, yb, 6), 2600, 5, '#dfe8ff', 1.5); area((8, yb-12, 3), (12, yb, 7), 3600, 8, '#e2eaff', 1.5); area((42, yb-14, 3), (42, yb, 6), 2600, 5, '#dfe8ff', 1.5)
    camk([(0, (3.4, -5.5, 2.3), (-.2, 26, 4.8)), (T, (.4, 1.2, 1.7), (-1.1, 27, 5.4))], 25, 4, focus=[(0, 26), (T, 20)], e=lin, shake=.02)
