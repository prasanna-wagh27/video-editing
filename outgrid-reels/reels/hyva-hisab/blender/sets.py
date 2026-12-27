"""Sets and props of the hyva-hisab reel. Every surface of the truck, roads, quarry, building site, table and ledger comes from pbr.py (maps generated in code)."""
import sys, os, importlib.util
_h = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, _h)
from hyva import *; import hyva as HV, pbr, env
def _mod(n, p): s = importlib.util.spec_from_file_location(n, os.path.join(_h, p)); m = importlib.util.module_from_spec(s); sys.modules[n] = m; s.loader.exec_module(m); return m
J = _mod('jscenes', '../../jcb-hisab/blender/scenes.py'); BK = _mod('bksets', '../../bhau-kamavar/blender/sets.py'); BB = BK.BB; HERE = _h; PB = pbr.P; man_ = BK.P; walk, look = BK.walk, BK.look; garland, fly, popin = J.garland, J.fly, J.popin
STEEL = lambda: simple('#c3c6ca', .22, 1.0, name='steelb'); BRS = lambda: simple('#c99a45', .28, 1.0, name='brs'); WD = lambda c='#a9713f', c2='#5f3a1e': PB('wood', c, c2, coat=.12)
# ------------------------------------------------------------------ ground
def ground_mat(wet=0.0, tint=1.0):
    def grass(n, c, r):
        o = n.coord('Object'); a = n.add('Attribute', attribute_name='grass').outputs[2]; g = n.mix(n.noise(2.2, 6, .7, o), srgb('#56652a'), srgb('#a39a55')); g = n.mix(n.math('MULTIPLY', n.noise(30, 3, .7, o), .55), g, srgb('#3b431d')); c = n.mix(n.math('MULTIPLY', n.ramp(n.noise(.10, 5, .6, o), .35, .7), .38), c, srgb('#7a4d33')); c = n.mix(a, c, g)
        t = n.add('Attribute', attribute_name='track').outputs[2]; c = n.mix(n.math('MULTIPLY', t, .40), c, srgb('#c09a78' if not wet else '#4a3426'))
        if wet: c = n.mix(.52*wet, c, srgb('#33231a'))
        return c, r
    def water(n):
        a = n.add('Attribute', attribute_name='puddle').outputs[2]; p = n.math('MULTIPLY', a, wet, True); nm = n.b.inputs['Normal'].links[0].from_socket; r = n.b.inputs['Roughness'].links[0].from_socket; g = n.add('NewGeometry'); mx = n.add('Mix', data_type='VECTOR'); n.set(mx.inputs[0], p); n.set(mx.inputs[4], nm); n.set(mx.inputs[5], g.outputs['Normal']); n.p(Normal=mx.outputs[1], Roughness=n.math('MULTIPLY', n.math('SUBTRACT', 1.0, p), n.math('MULTIPLY', r, .62), True))
    grass.__name__ = 'grass%.2f' % wet; return PB('soil', extra=grass, post=water if wet else None, spec=.3)
env.soil_mat = lambda *a, **k: PB('soil')
def land(road=False, wet=0.0, clear=11, track=None, seed=0, rough=1.0, far=True, c=(0,0), poles=True, trees=20, tufts=260, rocks=90, hills=True, haze='#d9bfa6', base='#66713f', avoid=None):
    """terrain; road=True leaves a graded strip for the highway along x. track = y offsets (heading +x) or None. returns height function"""
    def h(X, Y):
        d = np.hypot(X-c[0], Y-c[1]); z = (env.fbm(X, Y, 8, 4, seed)-.5)*.5*np.clip((d-6)/18, .06, 1)*rough+(env.fbm(X, Y, .9, 4, seed+3)-.5)*.07*rough
        if road: k = np.clip((np.abs(Y)-4.0)/5, 0, 1); z = z*k-.05-.22*np.clip((np.abs(Y)-4.6)/1.6, 0, 1)*np.clip((8.5-np.abs(Y))/1.6, 0, 1)
        if track is not None:
            for y0 in track: z = z-.045*np.exp(-((Y-y0-.10*np.sin(X*.22))/.22)**2)*(1+.18*np.sin(X*2*PI/.25))
        return z
    m = ground_mat(wet)
    for nm, s0, st in (('gf', 15, .125), ('gc', 85, .7)):
        f = (lambda X, Y: np.where((np.abs(X-c[0]) < 14.3) & (np.abs(Y-c[1]) < 14.3), h(X, Y)-1.0, h(X, Y))) if nm == 'gc' else h; o = env.grid(nm, c[0]-s0, c[0]+s0, c[1]-s0, c[1]+s0, st, f, m); n = len(o.data.vertices); co = np.empty(n*3, np.float32); o.data.vertices.foreach_get('co', co); co = co.reshape(-1, 3); x, y, z = co.T; e = (env.fbm(x, y, 3, 4, 2)-.5)
        g = np.clip((np.abs(y)-5.6+e*3)/1.6, 0, 1) if road else np.clip((np.hypot(x-c[0], y-c[1])+e*14-clear)/3, 0, 1); t = sum(np.exp(-((y-y0-.10*np.sin(x*.22))/.26)**2) for y0 in track) if track is not None else np.zeros_like(x); pu = np.clip((env.fbm(x, y, 2.6, 3, 9)-.50)*14, 0, 1)*(1-g)+np.clip(t, 0, 1)*.8
        for nm2, v in (('grass', g*(1-np.clip(t, 0, 1))), ('track', np.clip(t, 0, 1)), ('puddle', np.clip(pu, 0, 1))): a = o.data.attributes.new(nm2, 'FLOAT', 'POINT'); a.data.foreach_set('value', v.astype(np.float32))
    if hills: mesh('gx', [(-1500,-1500,-1.2),(1500,-1500,-1.2),(1500,1500,-1.2),(-1500,1500,-1.2)], [(0,1,2,3)], simple('#7f7a48', .95, name='farland'), smooth=False); env.hills(haze=haze, base=base, k0=.42)
    av = avoid or (lambda p: False); lo = 9 if road else 24
    if trees: env.treeline(lo+3, 58, trees, avoid=av); env.treeline(-58, -lo-22, trees//2, avoid=av)
    r0 = 5.3 if road else clear*.75; ins = (lambda p: abs(p[1]) < r0 or av(p)) if road else (lambda p: math.hypot(p[0]-c[0], p[1]-c[1]) < r0 or av(p))
    if tufts: env.tufts(tufts, (c[0]-20,c[0]+20,c[1]-16,c[1]+22), h, avoid=ins)
    if rocks:
        q = np.random.default_rng(seed+5); st = stones()
        for i in range(rocks):
            p = (c[0]+q.uniform(-13, 13), c[1]+q.uniform(-12, 13))
            if (abs(p[1]) < 4.2 if road else math.hypot(p[0]-c[0], p[1]-c[1]) < 3) or av(p) or (not road and p[1] < c[1]-1 and abs(p[0]) < 3.2): continue
            o = link(D().objects.new('rk', st[i % len(st)])); o.location = (*p, float(h(np.array([p[0]]), np.array([p[1]]))[0])+.01); o.rotation_euler = q.uniform(0, 6, 3); o.scale = (float(q.uniform(.025, .08)),)*3
    if poles: env.poles([(-46,13),(-18,14.5),(12,15.5),(44,17)])
    return h
def highway(x0=-70, x1=90, w=7.2):
    env.grid('road', x0, x1, -w/2, w/2, .4, lambda X, Y: .02+.03*(1-(2*Y/w)**2)+.004*(env.fbm(X, Y, 1.3, 3, 4)-.5), PB('asphalt')); W = PB('concrete', '#e9e6dc', seed=103); Y_ = PB('concrete', '#e0b030', seed=104)
    for i in range(int((x1-x0)/9)): box('dl', (3.0,.13,.006), (x0+i*9,0,.055), W, None, 0)
    for s in (1, -1): box('el', (x1-x0,.12,.006), ((x0+x1)/2,s*(w/2-.22),.031), Y_ if s < 0 else W, None, 0)
def kmstone(txt, loc, rot=0, s=1.0, top='#e9b51c', size=.150):
    """Indian highway kilometre stone: round-headed slab, coloured cap, painted lettering"""
    e = empty('km', loc, None, (0,0,rot)); e.scale = (s,)*3; w, z1 = .30, .62; a = np.linspace(0, PI, 17); pts = [(w,-.2)]+[(w*math.cos(t), z1+w*math.sin(t)) for t in a]+[(-w,-.2)]; cp = [(w,z1-.03)]+[(w*math.cos(t), z1+w*math.sin(t)) for t in a]+[(-w,z1-.03)]
    prism('ks', pts, -.11, .11, PB('concrete', '#ece7da', seed=105), e, .018, seg=3); prism('kc', [(x*1.012, z) for x, z in cp], -.1125, .1125, PB('paint', top, wear=.35, seed=14), e, .018, seg=3); box('kb', (.86,.46,.16), (0,0,.0), PB('concrete'), e, .03)
    for i, t in enumerate(txt.split('\n')): label(t, size*(1.0 if i else .82) if '\n' in txt else size, (0,-.1125,.44-i*.20 if '\n' in txt else .33), (PI/2,0,0), '#151515', e, 'Anek-700.ttf', rough=.8)
    return e
# ------------------------------------------------------------------ quarry and building site
def pilep(loc, r, h, seed=1, m=None, loose=60):
    o = env.pile(loc, r, h, seed, m or PB('gravel')); q = np.random.default_rng(seed); st = stones()
    for i in range(loose): a, d = q.uniform(0, 6.28), r*(1-q.uniform(0, 1)**1.5*.55)*1.02; z = max(0, h*(1-d/r))*.96; s = link(D().objects.new('ps', st[i % len(st)])); s.location = (loc[0]+d*math.cos(a), loc[1]+d*math.sin(a), loc[2]+z+.02); s.rotation_euler = q.uniform(0, 6, 3); s.scale = (float(q.uniform(.03, .10)),)*3
    return o
def beam(a, b, w=.16, m=None, parent=None):
    a, b = Vector(a), Vector(b); L = (b-a).length; e = empty('bm', a, parent, (b-a).to_track_quat('Z', 'Y').to_euler()); m = m or PB('paint', '#4d6f86', wear=.8, seed=15, dust=.5)
    for y in (-w/2, w/2): box('f', (w,.014,L), (0,y,L/2), m, e, .003)
    box('w', (.012,w,L), (0,0,L/2), m, e, 0); return e
def conveyor(a, b, w=.8):
    a, b = Vector(a), Vector(b); L = (b-a).length; e = empty('cv', a, None, (b-a).to_track_quat('X', 'Z').to_euler()); m = PB('paint', '#c98a1e', wear=.9, seed=16, dust=.6)
    for s in (1, -1):
        for z in (0,-.45): box('ch', (L,.07,.09), (L/2,s*w*.6,z), m, e, .006)
        n = int(L/.9)
        for i in range(n): cyl('vz', (i*.9,s*w*.6,-.45), (i*.9+.9*(i % 2),s*w*.6,0), .022, m, e, 8, 0); cyl('vy', (i*.9+.45,-w*.55,.03), (i*.9+.45,w*.55,.03), .045, PB('steel'), e, 12, 0) if s > 0 else None
    shell('bl', [(-w*.5,.17),(-w*.25,.08),(w*.25,.08),(w*.5,.17)], 0, L, .02, PB('rubber', dust=.6, top=9), e, 0, rot=(0,0,-PI/2), loc=(0,0,0)); return e
def bin_(loc, dust=.6):
    """overhead aggregate bin: four braced legs, tapered hopper, chute with gate. mouth is at z=4.05 above loc"""
    e = empty('bin', loc); m = PB('paint', '#4d6f86', wear=.8, seed=15, dust=dust); w = 1.75
    for x in (-w, w):
        for y in (-w*1.15, w*1.15): beam((x,y,0), (x,y,6.1), .20, m, e)
    for y in (-w*1.15, w*1.15): beam((-w,y,6.0), (w,y,6.0), .18, m, e)
    for x in (-w, w): beam((x,-w*1.15,6.0), (x,w*1.15,6.0), .18, m, e); beam((x,-w*1.15,4.4), (x,w*1.15,4.4), .14, m, e)
    h = PB('steel', '#9a978f', rust=.6, seed=17, metal=.5, dust=.4, top=9); a, b, z0, z1, z2 = .42, 1.95, 4.35, 6.1, 7.5
    for q in range(4):
        r_ = q*PI/2; R = Matrix.Rotation(r_, 3, 'Z'); f = [R @ Vector(p) for p in ((-a,-a,z0),(a,-a,z0),(b,-b,z1),(-b,-b,z1))]; g = [R @ Vector(p) for p in ((-b,-b,z1),(b,-b,z1),(b,-b,z2),(-b,-b,z2))]; [mesh('hp', p, [(0,1,2,3)], h, e, False) for p in (f, g)]
        for x in (-1.3,0,1.3): p = R @ Vector((x,-b-.05,(z1+z2)/2)); box('hr', (.10,.10,z2-z1), p, m, e, .01, rot=(0,0,r_))
    box('gt', (.95,.95,.18), (0,0,4.28), m, e, .02); box('ct', (.72,.72,.30), (0,0,4.14), PB('rubber', dust=.5, top=9), e, .02); label('खडी क्रशर', .52, (0,-2.02,6.82), (PI/2,0,0), '#ffffff', e, bg='#1f4d8c', border='#e9e6dc', pad=(.4,.12), rad=.08); return e
def rockface(tint):
    """blasted rock: horizontal beds, vertical weathering stains and coarse relief, in world space (seen from 25 m and more)"""
    def f():
        n = N('rockf'); o = n.coord('Object'); mp = n.add('Mapping'); n.set(mp.inputs['Vector'], o); mp.inputs['Scale'].default_value = (.10,.10,1.1); st = n.noise(1.0, 6, .62, mp.outputs[0]); mv = n.add('Mapping'); n.set(mv.inputs['Vector'], o); mv.inputs['Scale'].default_value = (.9,.9,.07); dr = n.noise(1.0, 5, .6, mv.outputs[0]); g = n.noise(3.2, 8, .68, o)
        c = n.mix(n.ramp(st, .36, .64), srgb('#6f675d'), srgb(tint)); c = n.mix(n.math('MULTIPLY', n.ramp(dr, .50, .68), .55), c, srgb('#8a6a4c')); c = n.mix(n.math('MULTIPLY', n.ramp(g, .52, .70), .45), c, srgb('#4f4a43')); n.p(Base_Color=c, Roughness=.95, Specular_IOR_Level=.2); n.bump(n.math('ADD', n.math('MULTIPLY', st, .8), g), .9, .35); return n.m
    return mat(('rockf', tint), f)
def quarry(tint='#9a948b', y=22):
    """benched rock face"""
    def hf(X, Y): u = np.clip((Y-y+env.fbm(X, Y, 6, 4, 2)*5)/9, 0, 1); s = np.floor(u*3)/3+sm(u*3 % 1, .0, .28)/3; return s*11*(.75+.5*env.fbm(X, Y, 14, 3, 5))+(env.fbm(X, Y, 1.4, 5, 7)-.5)*1.1*np.clip(u*4, 0, 1)-.6*(u <= 0)
    env.grid('face', -45, 45, y-6, y+24, .35, hf, rockface(tint), True)
def frame(loc, rot=0, nx=3, ny=2, fl=3, bx=3.6, by=4.2, hz=3.1):
    """RC frame under construction: columns, beams, slabs, starter bars, brick infill, props"""
    e = empty('rc', loc, None, (0,0,rot)); c = PB('concrete'); br = BB.brick(); rb = simple('#7a4326', .8, .4, name='rebar'); q = np.random.default_rng(4)
    for k in range(fl+1):
        for i in range(nx+1):
            for j in range(ny+1):
                if k < fl: box('co', (.34,.34,hz), (i*bx,j*by,k*hz+hz/2), c, e, .008)
                else: [cyl('rb', (i*bx+a,j*by+b,fl*hz), (i*bx+a*1.5+q.normal(0,.03),j*by+b*1.5,fl*hz+q.uniform(.9,1.2)), .012, rb, e, 6, 0) for a in (-.11,.11) for b in (-.11,.11)]
        if k: box('sl', (nx*bx+1.2,ny*by+1.2,.16), (nx*bx/2,ny*by/2,k*hz), c, e, .01); [box('be', (nx*bx,.28,.34), (nx*bx/2,j*by,k*hz-.24), c, e, .008) for j in range(ny+1)]
    for i, k in ((0,0),(1,1),(2,0),(2,1)): h_ = hz-.42 if (i+k) % 2 == 0 else 1.5; box('bk', (bx-.36,.12,h_), (i*bx+bx/2,0,k*hz+.08+h_/2), br, e, 0)
    for i in range(9): x = .8+i*1.15; cyl('pr', (x,-1.0,0), (x,-1.0,fl*hz+.8), .024, PB('steel'), e, 10, 0)
    for z in (1.6,3.3,5.0,6.7,8.4): cyl('ph', (.3,-1.0,z), (10.6,-1.0,z), .024, PB('steel'), e, 10, 0)
    for z in (3.3,6.7): box('pk', (9.6,.75,.05), (5.3,-.65,z+.05), PB('wood', '#9c8158', '#6b5233'), e, .006)
    return e
# ------------------------------------------------------------------ table top
def desk(truck=True, sun=(17, 232), haze='#d9bfa6', tw=1.8, td=1.2, dust=.35, sunk=4.8, clouds=.5, lampk=16, load='gravel', tpos=(5.2,10.5), trot=-2.35, **sk):
    """old timber table outdoors, the truck parked behind it out of focus"""
    g = PB('soil'); mesh('g', [(-60,-60,-.80),(60,-60,-.80),(60,60,-.80),(-60,60,-.80)], [(0,1,2,3)], ground_mat(0), smooth=False); empty('bg', (0,0,-.8)); env.hills(haze=haze, base='#66713f')
    for p, h in (((-7,19,-.8),7),((-12,26,-.8),9),((11,25,-.8),8),((17,33,-.8),10),((1,37,-.8),9)): env.tree('mango1' if h % 2 else 'neem1', p, h)
    r = None
    if truck: r = build(dust=dust, load=load); r['root'].location = (*tpos,-.8); r['root'].rotation_euler[2] = trot
    m = WD(); e = empty('table', (0,0,0))
    for i in range(6): box('pl', (tw,td/6-.004,.035), (.013*(-1)**i,-td/2+td/12+i*td/6,-.0175), m, e, .004)
    for x in (-tw/2+.07, tw/2-.07):
        for y in (-td/2+.07, td/2-.07): box('leg', (.07,.07,.75), (x,y,-.41), m, e, .006)
    box('ap', (tw-.1,.022,.11), (0,-td/2+.05,-.09), m, e, .003); sky(*sun, .10, dust=2.0, clouds=clouds, sun_strength=sunk, **sk); light('AREA', (-1.1,-1.3,1.5), lampk, '#ffe6c4', 1.0, (0,.1,.1)); return r
def plate(s, loc, col='#1f4d8c', size=.052, parent=None, rot=0, t=None, fg='#ffffff'):
    e = empty('plt', loc, parent, (-.18,0,rot)); w = size*len(s)*.52+.06; o = label(s, size, (0,-.0085,size*.75), (PI/2,0,0), fg, e, 'Anek-700.ttf'); w = max(v.co.x for v in o.data.vertices)*2-size*.35; box('p', (w,.016,size*1.5), (0,0,size*.75), PB('paint', col, wear=.1, seed=18, coat=.3), e, .006, seg=3); return e
def ledger(rows, title='हिशोब', loc=(0,.02,0), rot=0, w=.50, h=.70, size=.036, y0=.165, dy=.082, rule=None):
    """cloth-bound account book lying open at one page. rows = [(left, right, colour, t_left, t_right)], times None = already written"""
    e = empty('led', loc, None, (0,0,rot)); cl = PB('cloth', '#9c1f1a'); pp = PB('paper'); n = 24
    box('cov', (w*2+.07,h+.05,.010), (-w/2,0,.005), cl, e, .004); box('sp', (.045,h+.05,.020), (-w/2,0,.008), cl, e, .006)
    for s, x0 in ((1, -w/2), (-1, -w/2)):   # page blocks with the swell near the spine
        v, f = [], []
        for i in range(n+1): u = i/n; z = .012+.030*(1-math.exp(-u*9))*(1-.35*u); v += [(x0+s*u*w,-h/2,z),(x0+s*u*w,h/2,z),(x0+s*u*w,-h/2,.010),(x0+s*u*w,h/2,.010)]
        for i in range(n): b = i*4; f += [(b,b+4,b+5,b+1),(b+2,b+6,b+4,b),(b+1,b+5,b+7,b+3)]
        f.append((n*4,n*4+2,n*4+3,n*4+1)); mesh('pg', v, f, pp, e, True, angle=60)
    Z = lambda x: .0128+.030*(1-math.exp(-((x+w/2)/w)*9))*(1-.35*(x+w/2)/w); tl = -math.atan(.35*.030/w)*-1; t = empty('txt', (0,0,Z(0)), e, (0,tl,0)); ln = simple('#a9bfd0', .9, name='rul'); rd = simple('#cf7b73', .9, name='rul2')
    for i in range(int(h/.041)-2): box('ln', (w*.80,.0011,.0003), (.035,h/2-.115-i*.041,.0008), ln, t, 0)
    for x in (-w*.33, w*.12): box('lv', (.0013,h*.94,.0003), (x,0,.0009), rd, t, 0)
    if title: label(title, .046, (.03,h/2-.062,.0014), (0,0,0), '#8e1b16', t, 'Anek-700.ttf', rough=.95)
    for i, (l, r_, c, ta, tb) in enumerate(rows):
        y = y0-i*dy; a = label(l, size, (-w*.31,y,.0016), (0,0,0), c, t, 'Anek-600.ttf', 'LEFT', rough=.95); b = label(r_, size*1.08, (w*.44,y,.0016), (0,0,0), c, t, 'Anek-700.ttf', 'RIGHT', rough=.95) if r_ else None
        for o, tt in ((a, ta), (b, tb)):
            if tt is not None and o: popin(o, J.F(tt), 6)
    if rule: y, tt = rule; o = box('rl', (w*.78,.0032,.0005), (.03,y,.0016), simple('#33302a', .9, name='ink'), t, 0); (popin(o, J.F(tt), 6) if tt is not None else None)
    p = empty('pn', (w*.62,-.10,.012), e, (0,0,1.3)); cyl('pb', (-.09,0,0), (.05,0,0), .0062, simple('#143f9c', .25, coat=1), p, 18, .001); cyl('pt', (.05,0,0), (.074,0,0), .0055, simple('#d5a33a', .25, 1), p, 18, 0, .001); box('pc', (.045,.003,.003), (-.06,.0066,0), STEEL(), p, .001); return e, t
def month(cells, cols=6, title='महिना', loc=(0,.12,.0), w=.62, h=.70, marks=(), col='#1f8a4c', size=.052, tilt=.20, dim=None, fn=None):
    """spiral desk calendar. cells = list of strings; marks = [(index, time or None[, colour])] -> a painted tick block fills that day"""
    e = empty('cal', loc, None, (PI/2-tilt,0,0)); c = PB('paper', '#f5f0e2'); rows = math.ceil(len(cells)/cols); box('bk', (w+.03,h+.05,.014), (0,h/2,-.010), WD('#7a4a2a', '#432412'), e, .005); box('pg', (w,h,.006), (0,h/2,0), c, e, .002); box('hd', (w,.115,.0075), (0,h-.0575,.0005), PB('paint', '#a4231b', wear=.05, seed=19), e, .002); label(title, .068, (0,h-.062,.0050), (0,0,0), '#ffffff', e, 'Anek-700.ttf')
    for i in range(15): tube('sp', [(-w/2+.03+i*(w-.06)/14, h-.012, .004), (-w/2+.03+i*(w-.06)/14, h+.012, .016), (-w/2+.03+i*(w-.06)/14, h+.030, .0), (-w/2+.03+i*(w-.06)/14, h+.012, -.016)], .0028, STEEL(), e, 2)
    box('ft', (.30,.03,.30), (0,.13,-.13), WD('#7a4a2a', '#432412'), e, .004) if False else None
    cw, ch = (w-.05)/cols, (h-.115-.035)/rows; P0 = lambda i: (-w/2+.025+cw*(i % cols+.5), h-.115-.015-ch*(i//cols+.5)); out = []; gm = simple('#cfc7b2', .9, name='calg')
    for i in range(cols+1): box('v', (.0016,ch*rows,.0004), (-w/2+.025+cw*i,h-.13-ch*rows/2,.0034), gm, e, 0)
    for i in range(rows+1): box('hz', (cw*cols,.0016,.0004), (0,h-.13-ch*i,.0034), gm, e, 0)
    mk = {m[0]: m for m in marks}
    for i, s in enumerate(cells):
        x, y = P0(i); label(s, size, (x,y,.0040), (0,0,0), '#2b2a27' if not (dim and i >= dim) else '#b9b09c', e, 'Anek-700.ttf', rough=.9)
        if i in mk:
            t = mk[i][1]; cc = mk[i][2] if len(mk[i]) > 2 else col; g = empty('mk', (x,y,.0048), e); box('mb', (cw*.90,ch*.86,.0060), (0,0,.003), PB('paint', cc, wear=.05, seed=20, coat=.4), g, .003); label(s, size, (0,0,.0064), (0,0,0), '#ffffff', g, 'Anek-700.ttf'); out.append(g)
            if t is not None: popin(g, J.F(t), 5)
    return e, out
DEV = lambda n: str(n).translate(str.maketrans('0123456789', '०१२३४५६७८९'))
def link_mesh(s=1.0):
    k = ('chain', s)
    if k not in MESHC or MESHC[k].name not in D().meshes:
        a = np.linspace(0, 2*PI, 21)[:-1]; o = tube('lk', [(.062*s*math.copysign(abs(math.cos(t))**.8, math.cos(t)), .036*s*math.sin(t), 0) for t in a], .0125*s, PB('steel', '#a7a9ac', rust=.25, seed=21, metal=.85), None, 4, True, True); C.view_layer.update(); me = D().meshes.new_from_object(o.evaluated_get(C.evaluated_depsgraph_get())); D().objects.remove(o, do_unlink=True); me.polygons.foreach_set('use_smooth', [True]*len(me.polygons)); MESHC[k] = me
    return MESHC[k]
def chain(pts, parent=None, s=1.6):
    """links along a polyline, every other one turned by 90 degrees; returns the link objects in order"""
    P_ = [Vector(p) for p in pts]; L = [0]
    for i in range(1, len(P_)): L.append(L[-1]+(P_[i]-P_[i-1]).length)
    st = .099*s; out = []
    for i in range(int(L[-1]/st)+1):
        q = min(L[-1]-1e-4, i*st); j = next(k for k in range(1, len(L)) if L[k] >= q); t = (q-L[j-1])/(L[j]-L[j-1]); d = (P_[j]-P_[j-1]).normalized(); o = link(D().objects.new('lk', link_mesh(s)), parent); o.location = P_[j-1].lerp(P_[j], t); m = d.to_track_quat('X', 'Z').to_matrix(); o.rotation_euler = (m @ Matrix.Rotation(PI/2*(i % 2)+.5, 3, 'X')).to_euler(); out.append(o)
    return out
def padlock(parent, loc, s=1.0, txt='हप्ता'):
    e = empty('lock', loc, parent); e.scale = (s,)*3; b = PB('paint', '#c9962e', wear=.25, seed=22, metal=.7, coat=.3); g = empty('lb', (0,0,0), e, (0,0,PI/2)); box('b', (.34,.13,.30), (0,0,-.15), b, g, .035, seg=4); box('b2', (.28,.136,.24), (0,0,-.15), PB('steel', '#8b8d90', rust=.1, seed=23, metal=.8), g, .02, seg=3); tube('sh', [(-.10,0,-.01),(-.10,0,.11),(-.06,0,.18),(0,0,.20),(.06,0,.18),(.10,0,.11),(.10,0,-.01)], .024, STEEL(), g, 5); label(txt, .105, (0,-.070,-.15), (PI/2,0,0), '#8e1b16', g, 'Anek-700.ttf', bg='#f3e9cf', pad=(.25,.05)); return e
def puff_at(cam, births, s=(.25, 1.5), op=.34, col='#c9a889', life=40, rise=.9, drift=(0,0), n0=0, seed=2):
    """soft dust sprites; births = [(frame, (x,y,z))]"""
    q = np.random.default_rng(seed)
    for i, (b, p) in enumerate(births):
        ma = N('dp%d' % (i+n0)); t = ma.tex(J.smoke_tex(), ma.coord('UV')); v = ma.add('Value'); ma.p(Base_Color=srgb(col), Roughness=1, Specular_IOR_Level=0, Alpha=ma.math('MULTIPLY', t.outputs[1], v.outputs[0])); o = mesh('dp', [(-1,-1,0),(1,-1,0),(1,1,0),(-1,1,0)], [(0,1,2,3)], ma.m, None, False, uv=[(0,0),(1,0),(1,1),(0,1)]); c = o.constraints.new('COPY_ROTATION'); c.target = cam; o.visible_shadow = False; dx = q.normal(0, .35, 3)
        for k in range(6):
            t_ = k/5; o.location = Vector(p)+Vector((drift[0]*t_+dx[0]*t_, drift[1]*t_+dx[1]*t_, rise*t_**.7*(1+dx[2]*.4))); z = s[0]+(s[1]-s[0])*t_**.6; o.scale = (z*(1 if i % 2 else -1), z, z); o.keyframe_insert('location', frame=b+life*t_); o.keyframe_insert('scale', frame=b+life*t_); v.outputs[0].default_value = op*(min(1, t_*5+.05)*(1-t_)**1.2); v.outputs[0].keyframe_insert('default_value', frame=b+life*t_)
        for ff, hh in ((b-90, True), (b, False), (b+life, True)): o.hide_render = hh; o.keyframe_insert('hide_render', frame=ff)
        linear(o)
def dress(r, big=True):
    """marigold strings on a new truck"""
    K = r['cab']; f = lambda z: 4.90-(z-1.90)*.24
    garland(J.catenary((5.06,-1.10,2.70), (5.06,1.10,2.70), .42, 22), K, .062); garland(J.catenary((5.02,-.86,1.76), (5.02,.86,1.76), .34, 18), K, .055)
    for s in (1, -1): garland([(5.05,s*1.12,2.70),(5.03,s*1.13,1.95)], K, .062); garland([(5.13,s*1.17,1.02),(5.14,s*1.17,.55)], K, .05)
    label('श्री', .26, (4.950,0,1.835), (PI/2,0,PI/2), '#b3170f', K, rough=.8) if False else None
def driver(r, clip='m_sit_chair_idle_neutral_01', who='w02', off=0, start=1):
    e, k, o = man_(who, clip, (0,0,0), 0, start, off); e.parent = r['body']; e.location = (4.02,-.58,1.06); e.rotation_euler = (0,0,PI/2); l = light('AREA', (4.50,-.30,2.66), 9, '#fff1dc', .5, (4.0,-.58,2.0), r['body']); l.visible_camera = l.visible_glossy = l.visible_transmission = False; return e, k
def pour(r, objs, t0, t1, th, deg=46, seed=0, pile=(1.7, 1.25), bedz=(.18, 1.0), spread=1.0, vy=.25, rest=True, floor=None):
    """loose items slide down the tipping body, leave over the tail and land on a growing heap (all in truck space). th(frame) -> tilt in degrees; pile = radius, height behind the tail"""
    q = np.random.default_rng(seed); n = len(objs); hx, hz = HINGE[0], HINGE[2]; W = lambda x, z, a: (hx+x*math.cos(a)-z*math.sin(a), hz+x*math.sin(a)+z*math.cos(a)); cx = hx-1.15
    for i, o in enumerate(objs):
        u = (i+q.uniform(0, 1))/n; xl = .32+4.03*u; yl = q.uniform(-1, 1)*1.0*spread; zl = q.uniform(*bedz); rel = t0+(t1-t0)*u**.9*.86; g0 = q.uniform(-3, 3, 3); o.parent = r['root']; f = rel; s = 0.0; v = 0.0; dt = 1/30; K = []; a = math.radians(th(f)); K += [(ff, W(xl, zl, math.radians(th(ff)))) for ff in np.arange(rel-2*math.ceil((rel-t0+44)/2), rel-1, 2.0)]; fr = f   # ride with the body (it starts to tilt before t0) until release
        for k in range(200):   # slide inside the body
            a = math.radians(th(fr)); p = W(xl-s, zl*max(.35, 1-s*.3), a)
            if k % 2 == 0: K.append((fr, p))
            if xl-s <= -.05: break
            v += max(.9, 9.8*(math.sin(a)-.42*math.cos(a)))*dt*1.25; s += v*dt; fr += 1
        vx, vz = -v*math.cos(a), -v*math.sin(a); x, z = p; k = 0
        while True:   # free fall on to the heap
            fr += 1; k += 1; x += vx*dt; vz -= 9.8*dt; z += vz*dt; y = yl+vy*(yl)*k*dt; g = min(1.0, .25+.85*u); d = math.hypot((x-cx)/1.0, y*1.05); hgt = max(0, pile[1]*g*(1-d/(pile[0]*(.55+.45*g))))
            if z <= hgt+.03 or k > 80: z = max(hgt, 0)+.03; K.append((fr, (x, z))); break
            if k % 2 == 0: K.append((fr, (x, z)))
        L = q.uniform(.0, .28); K.append((fr+7, (x-L if x < cx else x+L*.3, max(.03, z-L*.6)))); m = len(K); s0 = tuple(o.scale)
        for j, (ff, (px, pz)) in enumerate(K): w = max(0, (ff-rel)/max(1, K[-1][0]-rel)); o.location = (px, yl*(1+.3*(j == m-1)), pz); o.rotation_euler = [c*w*2.2+c for c in g0]; o.keyframe_insert('location', frame=ff); o.keyframe_insert('rotation_euler', frame=ff)
        linear(o)
