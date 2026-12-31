"""Prasanna Explains 3D kit: dusk sky, floating signs, PBR materials, airliner, city, terminal, morphing terrain, drain rig, water drops.
Everything is code. Units are metres for objects; the 'site' landscape is a compressed model (1 unit = about 7.5 m).
Rules of the look: every edge bevelled, every surface PBR, depth of field in every shot, Anek Devanagari for all text."""
import sys, os, re, math, hashlib
KIT = os.path.dirname(os.path.abspath(__file__)); TU = os.path.abspath(KIT+'/../../tarun-udyojak/reels')
for p in (TU+'/jcb-hisab/blender', TU+'/hyva-hisab/blender'): sys.path.insert(0, p)
import lib
from lib import *
import env, pbr, hyva, jcb
from pbr import P, uvbox
PI = math.pi; FD = KIT+'/fonts'; TX = KIT+'/tex'; os.makedirs(TX, exist_ok=True); T0 = [0.0]
BLACK, WHITE, AMBER, SKY, RED, GREEN = '#0b0d12', '#ffffff', '#ffb21a', '#5cc8ff', '#ff4a3d', '#3ddc7a'
def F(t): return (t-T0[0])*30+1
def pmat(k, fn): return mat(('pe',)+k, fn)
def quiet(m):
    """glowing surface that is seen but not sampled as a lamp: no extra noise"""
    m.cycles.emission_sampling = 'NONE'; return m
def glow(c, s=2.0): return quiet(emis(c, s))
ss = lambda x, a, b: (lambda t: t*t*(3-2*t))(np.clip((x-a)/(b-a), 0, 1))
# ------------------------------------------------------------------ keys
def keys(o, path, ks, lin=False, idx=None):
    for t, v in ks:
        if idx is None: setattr(o, path, v); o.keyframe_insert(path, frame=F(t))
        else: q = getattr(o, path); q[idx] = v; o.keyframe_insert(path, index=idx, frame=F(t))
    if lin: linear(o)
def pop(o, t, d=.34, s=None):
    b = np.array(o.scale if s is None else (s,)*3, float)
    for tt, v in ((t-.034, 0), (t, .02), (t+d*.45, 1.12), (t+d*.75, .97), (t+d, 1)): o.scale = tuple(b*v+1e-5); o.keyframe_insert('scale', frame=F(tt))
def gone(o, t, d=.18):
    b = np.array(o.scale, float)
    for tt, v in ((t, 1), (t+d, 0)): o.scale = tuple(b*v+1e-5); o.keyframe_insert('scale', frame=F(tt))
def vis(o, ks):
    for q in [o]+list(o.children_recursive):
        for t, h in ks: q.hide_render = not h; q.keyframe_insert('hide_render', frame=F(t))
def cam(ks, lens=35, f=2.8, focus=None):
    """ks = [(sec, pos, target)]; focus = a point, or [(sec, distance)], default the target"""
    o = camera([(F(k[0]), *k[1:]) for k in ks], lens, f, 1.0)
    fk = [(k[0], (Vector(k[1])-Vector(k[2])).length) for k in ks] if focus is None else focus if hasattr(focus[0], '__len__') else [(k[0], (Vector(k[1])-Vector(focus)).length) for k in ks]
    for t, d in fk: o.data.dof.focus_distance = d; o.data.dof.keyframe_insert('focus_distance', frame=F(t))
    return o
# ------------------------------------------------------------------ sky and light
SKIES = dict(dusk=('#ffb27a', '#e08a86', '#6a6fae', '#27407f', 1.0), gold=('#ffd9a0', '#f2b98c', '#8fa9cf', '#3f6fae', 1.25), day=('#e9f2f7', '#bfdcef', '#79b1de', '#2f74bd', 1.35), storm=('#aeb9c2', '#8896a3', '#5f6e7d', '#3b4856', .95), night=('#e88a5e', '#7a5a86', '#2c3a74', '#101c46', .75))
def skyw(kind='dusk', sun=(12, 215), e=3.4, cloud=.5, k=1.0, fill=1.0):
    """painted sky (gradient, sun glow, clouds) baked to one image + a matching sun lamp. sun = (elevation, azimuth from +y clockwise)"""
    p = f'{TX}/sky_{hashlib.md5(repr((kind, sun, cloud)).encode()).hexdigest()[:8]}.hdr'
    if not os.path.exists(p):
        import cv2; W, H = 2048, 1024; az = (np.arange(W)+.5)/W*2*PI-PI; el = PI/2-(np.arange(H)+.5)/H*PI; A, E = np.meshgrid(az, el); d = np.stack([np.cos(E)*np.sin(A), np.cos(E)*np.cos(A), np.sin(E)], -1); c = [np.array(srgb(x)[:3]) for x in SKIES[kind][:4]]; h = np.clip(d[..., 2], 0, 1)
        im = c[0]+(c[1]-c[0])*ss(h, 0, .10)[..., None]; im = im+(c[2]-im)*ss(h, .06, .30)[..., None]; im = im+(c[3]-im)*ss(h, .24, .75)[..., None]
        se, sa = math.radians(sun[0]), math.radians(sun[1]); s = np.array([math.cos(se)*math.sin(sa), math.cos(se)*math.cos(sa), math.sin(se)]); dt = np.clip(d@s, 0, 1); im = im+np.array(srgb('#ffc78a')[:3])*(dt**9*.35+dt**90*.8)[..., None]
        q = np.maximum(d[..., 2], 0)+.10; n = env.fbm(d[..., 0]/q*1.5, d[..., 1]/q*3.0, 1.0, 6, 3); a = ss(n, .60-.22*cloud, .80-.18*cloud)*ss(h, .015, .10)*.85*min(1, cloud*1.6); lit = (.78+.5*dt)[..., None]*np.array(srgb('#ffe3cf' if kind != 'storm' else '#c9d2da')[:3]); im = im*(1-a[..., None])+lit*a[..., None]
        im[d[..., 2] < 0] = c[0]*.35; cv2.imwrite(p+'.%d.hdr' % os.getpid(), (im*SKIES[kind][4]).astype(np.float32)[..., ::-1]); os.replace(p+'.%d.hdr' % os.getpid(), p)
    w = D().worlds.new('w'); C.scene.world = w; w.use_nodes = True; nt = w.node_tree; nt.nodes.clear(); o = nt.nodes.new('ShaderNodeOutputWorld'); bg = nt.nodes.new('ShaderNodeBackground'); en = nt.nodes.new('ShaderNodeTexEnvironment'); mp = nt.nodes.new('ShaderNodeMapping'); tc = nt.nodes.new('ShaderNodeTexCoord'); en.image = D().images.load(p)
    mp.inputs['Rotation'].default_value = (0, 0, PI/2); nt.links.new(tc.outputs['Generated'], mp.inputs[0]); nt.links.new(mp.outputs[0], en.inputs[0]); nt.links.new(en.outputs[0], bg.inputs[0]); bg.inputs[1].default_value = k; nt.links.new(bg.outputs[0], o.inputs[0]); w.cycles.sampling_method = 'MANUAL'; w.cycles.sample_map_resolution = 256
    # image azimuth: centre of the picture = +y
    l = D().lights.new('sun', 'SUN'); l.energy = e; l.angle = math.radians(1.6); l.color = srgb({'dusk': '#ffb987', 'gold': '#ffd9a8', 'day': '#fff3e0', 'storm': '#dfe7ee', 'night': '#8fa6ff'}[kind])[:3]; so = link(D().objects.new('sun', l)); se, sa = math.radians(max(sun[0], 14)), math.radians(sun[1]); so.rotation_euler = Vector((math.sin(sa)*math.cos(se), math.cos(sa)*math.cos(se), math.sin(se))).to_track_quat('Z', 'Y').to_euler(); return so
def area(loc, e, col='#ffffff', size=1.0, tgt=(0,0,0)):
    o = light('AREA', loc, e, col, size, tgt); o.visible_camera = False; o.visible_glossy = False; o.visible_transmission = False; return o
# ------------------------------------------------------------------ text and signs
def rrect(w, h, r, n=6): return [(sx*(w/2-r)+r*math.cos(a), sz*(h/2-r)+r*math.sin(a)) for sx, sz, a0 in ((1,1,0),(-1,1,PI/2),(-1,-1,PI),(1,-1,1.5*PI)) for a in np.linspace(a0, a0+PI/2, n)]
def paint(name, wh, draw, ss_=1):
    from PIL import Image, ImageDraw, ImageFont
    p = f'{TX}/{name}.png'
    if not os.path.exists(p) or os.environ.get('RETEX'): im = Image.new('RGBA', wh, (0,0,0,0)); d = ImageDraw.Draw(im); draw(d, lambda s, f='Anek-800.ttf': ImageFont.truetype(f'{FD}/{f}', int(s)), im); t = f'{p}.{os.getpid()}.png'; im.save(t); os.replace(t, p)
    return p
def pic(png, w, h, loc=(0,0,0), rot=(PI/2,0,0), parent=None, emit=0.0, rough=.5, alpha=True, name='pic'):
    """picture plane, upright and facing -y by default"""
    def f():
        n = N(name); t = n.tex(png, n.coord('UV')); n.p(Base_Color=t.outputs[0], Roughness=rough)
        if emit: n.p(Emission_Color=t.outputs[0], Emission_Strength=emit)
        if alpha: n.p(Alpha=t.outputs[1])
        return quiet(n.m)
    me = D().meshes.new(name); me.from_pydata([(-w/2,-h/2,0),(w/2,-h/2,0),(w/2,h/2,0),(-w/2,h/2,0)], [], [(0,1,2,3)]); me.uv_layers.new().data.foreach_set('uv', [0,0,1,0,1,1,0,1]); me.materials.append(pmat(('pic', png, emit, rough), f)); o = link(D().objects.new(name, me), parent); o.location = loc; o.rotation_euler = rot; o.visible_shadow = False; o['uvok'] = 1; return o
def sign(lines, w=2.0, loc=(0,0,0), yaw=0.0, edge=WHITE, parent=None, bg=BLACK, t=None, out=None, hang=False, pad=(.46,.26), pitch=0.0):
    """bevelled floating board facing -y. lines = [(text, size 0..1, colour)]"""
    from PIL import ImageFont
    px = 190; Fn = lambda s, f='Anek-800.ttf': ImageFont.truetype(f'{FD}/{f}', int(s)); L = [(x[0], x[1]*px, x[2] if len(x) > 2 else WHITE, x[3] if len(x) > 3 else 'Anek-800.ttf') for x in lines]; W = max(Fn(s, f).getlength(tx) for tx, s, _, f in L)+2*pad[0]*px; H = sum(s*1.16 for _, s, *_ in L)+2*pad[1]*px; k = w/W; h = H*k
    def dr(d, Fn, im):
        y = pad[1]*px
        for tx, s, c, f in L: d.text((W/2, y+s*.66), tx, font=Fn(s, f), fill=c, anchor='mm'); y += s*1.16
    png = paint('sg_'+hashlib.md5(repr((lines, pad)).encode()).hexdigest()[:10], (int(W), int(H)), dr); e = empty('sign', loc, parent, (pitch, 0, yaw)); r = min(h*.24, w*.12); dp = h*.16; bv = h*.03
    prism('sb', rrect(w, h, r), -dp/2, dp/2, simple(bg, .28, coat=.6, name='sgb'+bg), e, bv, seg=3, angle=30); b = h*.055; prism('se', rrect(w+2*b, h+2*b, r+b), -dp*.30, dp*.42, quiet(simple(edge, .35, emit=edge, es=.55, name='sge'+edge)), e, bv*.7, seg=3, angle=30); pic(png, w, h, (0, -dp/2-h*.004, 0), (PI/2,0,0), e, .95, .4)
    if hang: [cyl('hg', (s*w*.32,0,h/2), (s*w*.32,0,h/2+h*.28), h*.035, simple('#8a9099', .3, .9, name='sgh'), e, 12, h*.006) for s in (-1, 1)]
    if t is not None: pop(e, t, s=1)
    if out is not None: gone(e, out)
    e['h'] = h; return e
def bob(e, a, b, amp=.03, hz=.35):
    z = e.location[2]
    for t in np.arange(a, b+.2, .25): e.location[2] = z+amp*math.sin(2*PI*hz*(t-a)); e.keyframe_insert('location', index=2, frame=F(t))
# ------------------------------------------------------------------ materials
def conc(c='#a7a29a', s=1.0): return P('concrete', c, scale=s)
def water(c='#0f3f4a', c2='#1f6a70', rough=.06, sc=1.0, drift=(0, 6), bump=.35, op=1.0):
    def f():
        n = N('water'); tc = n.add('TexCoord'); mp = n.add('Mapping'); n.l.new(tc.outputs['Object'], mp.inputs[0]); mp.inputs['Scale'].default_value = (sc,)*3
        for t, v in ((drift[0]-1, (0,0,0)), (drift[1]+1, (.35*(drift[1]-drift[0]+2), .2*(drift[1]-drift[0]+2), .25*(drift[1]-drift[0]+2)))): mp.inputs['Location'].default_value = v; mp.inputs['Location'].keyframe_insert('default_value', frame=F(t))
        for fc in fcurves(n.t):
            for k in fc.keyframe_points: k.interpolation = 'LINEAR'
        a = n.noise(1.1, 4, .55, mp.outputs[0]); b = n.noise(5.5, 3, .6, mp.outputs[0]); n.p(Base_Color=n.mix(n.ramp(a, .35, .7), srgb(c), srgb(c2)), Roughness=rough, Specular_IOR_Level=.6, Coat_Weight=.3, Alpha=op); n.bump(n.math('ADD', a, n.math('MULTIPLY', b, .3)), bump, .12/sc); return n.m
    return pmat(('water', c, c2, rough, sc, drift, op), f)
def drop_mat(): return pmat(('drop',), lambda: quiet((lambda n: (n.p(Base_Color=srgb('#4fb4e6'), Roughness=.04, Coat_Weight=.8, Emission_Color=srgb('#2a9be8'), Emission_Strength=.38), n.m)[1])(N('drop'))))
def clay(c='#4b3f38', c2='#2c2622', wet=.35, sc=1.0):
    """soft marine mud: wet, smooth, faintly banded"""
    def f():
        n = N('clay'); o = n.coord('Object', sc); st = n.add('Mapping'); n.set(st.inputs['Vector'], o); st.inputs['Scale'].default_value = (.35,.35,3.0); b = n.noise(1.2, 5, .6, st.outputs[0]); g = n.noise(6, 6, .65, o); n.p(Base_Color=n.mix(n.ramp(b, .35, .68), srgb(c2), srgb(c)), Roughness=n.math('ADD', wet, n.math('MULTIPLY', n.ramp(g, .4, .7), .3)), Coat_Weight=.35, Coat_Roughness=.2); n.bump(n.math('ADD', g, n.math('MULTIPLY', b, .6)), .55, .10/sc); return n.m
    return pmat(('clay', c, c2, wet, sc), f)
def rockm(c='#9a7f66', c2='#5e4a3b', sc=1.0):
    def f():
        n = N('rockm'); o = n.coord('Object', sc); a = n.noise(.9, 6, .62, o); g = n.noise(5, 8, .7, o); r = n.add('NewGeometry').outputs['Random Per Island']; b = n.mix(n.ramp(a, .3, .7), srgb(c2), srgb(c)); n.p(Base_Color=n.mix(n.math('MULTIPLY', r, .45), b, srgb('#c9ab8a')), Roughness=.92, Specular_IOR_Level=.25); n.bump(n.math('ADD', g, n.math('MULTIPLY', a, .5)), .7, .08/sc); return n.m
    return pmat(('rockm', c, c2, sc), f)
def wall(base='#cfc6b8', lit=.42, cell=(3.0, 3.4), glass='#2b3646', warm=1.5):
    """facade with procedural windows, some of them lit"""
    def f():
        n = N('wall'); s = n.add('SeparateXYZ'); n.l.new(n.coord('Object'), s.inputs[0]); g = n.add('TexCoord'); q = n.add('SeparateXYZ'); n.l.new(g.outputs['Normal'], q.inputs[0]); side = n.math('GREATER_THAN', n.math('ABSOLUTE', q.outputs[0]), .6); top = n.math('GREATER_THAN', n.math('ABSOLUTE', q.outputs[2]), .5)
        u = n.math('ADD', n.math('MULTIPLY', s.outputs[1], side), n.math('MULTIPLY', s.outputs[0], n.math('SUBTRACT', 1.0, side))); u = n.math('ADD', n.math('DIVIDE', u, cell[0]), 200.0); v = n.math('DIVIDE', s.outputs[2], cell[1]); iu, iv, fu, fv = n.math('FLOOR', u), n.math('FLOOR', v), n.math('FRACT', u), n.math('FRACT', v)
        w = n.math('MULTIPLY', n.math('MULTIPLY', n.math('GREATER_THAN', fu, .16), n.math('LESS_THAN', fu, .84)), n.math('MULTIPLY', n.math('GREATER_THAN', fv, .26), n.math('LESS_THAN', fv, .80))); w = n.math('MULTIPLY', w, n.math('SUBTRACT', 1.0, top))
        cb = n.add('CombineXYZ'); n.set(cb.inputs[0], n.math('ADD', iu, n.math('MULTIPLY', side, 71.0))); n.set(cb.inputs[1], iv); n.set(cb.inputs[2], n.math('MULTIPLY', n.add('ObjectInfo').outputs['Random'], 90.0)); wn = n.add('TexWhiteNoise'); n.l.new(cb.outputs[0], wn.inputs['Vector']); on = n.math('MULTIPLY', w, n.math('LESS_THAN', wn.outputs[0], lit))
        n.p(Base_Color=n.mix(w, srgb(base), srgb(glass)), Roughness=n.math('SUBTRACT', .85, n.math('MULTIPLY', w, .72)), Emission_Color=n.mix(n.math('FRACT', n.math('MULTIPLY', wn.outputs[0], 7.0)), srgb('#ffc27a'), srgb('#fff0d2')), Emission_Strength=n.math('MULTIPLY', on, warm)); return quiet(n.m)
    return pmat(('wall', base, lit, cell, glass, warm), f)
# ------------------------------------------------------------------ airliner (metres, nose at x=0 pointing to -x, fuselage axis z=0)
FUS = [(0,.04,-.52),(.12,.30,-.50),(.45,.68,-.44),(1.0,1.02,-.33),(1.7,1.32,-.22),(2.6,1.60,-.12),(3.8,1.83,-.04),(5.2,1.95,0),(6.5,1.98,0),(12,1.98,0),(18,1.98,0),(24,1.98,0),(26.5,1.90,.08),(29,1.66,.30),(31.5,1.30,.60),(34,.86,.92),(36,.48,1.15),(37.2,.24,1.27),(37.6,.05,1.30)]
def _livery(d, Fn, im):
    W, H = im.size; X = lambda x: x/37.6*W; Y = lambda deg: H*(1-deg/360); NAVY = '#12336b'
    d.rectangle([0,0,W,H], fill='#f3f5f7')
    for s in (1, -1):
        y = lambda deg: Y(deg if s > 0 else 360-deg)
        d.rectangle([0, min(y(0), y(48)), W, max(y(0), y(48))], fill='#c3cad3'); d.polygon([(X(23.5), y(48)), (X(29), y(180)), (W, y(180)), (W, y(0)), (X(22.6), y(0))], fill=NAVY); d.polygon([(X(22.4), y(48)), (X(27.9), y(180)), (X(29), y(180)), (X(23.5), y(48))], fill=AMBER)
        for i in range(36):
            x = 5.9+i*.62
            if 13.7 < x < 14.2 or 15.9 < x < 16.4: continue
            yy = y(99); d.rounded_rectangle([X(x)-13, yy-13, X(x)+13, yy+13], 9, fill='#1b2430')
        for x in (4.5, 27.4): a, b = sorted((y(66), y(112))); d.rounded_rectangle([X(x)-44, a, X(x)+44, b], 16, outline='#9aa4b0', width=5)
        for p in ([(1.55,112),(2.25,108),(2.35,128),(1.75,138)], [(2.35,108),(3.0,106),(3.05,120),(2.45,127)], [(1.42,115),(1.62,141),(1.70,177),(1.30,177)]): d.polygon([(X(a), y(b)) for a, b in p], fill='#0c1118')
        from PIL import Image, ImageDraw
        T = Image.new('RGBA', (1500, 210), (0,0,0,0)); ImageDraw.Draw(T).text((750, 112), 'Prasanna Explains', font=Fn(170), fill=NAVY, anchor='mm'); T = T.resize((1500, 210)) if s > 0 else T.rotate(180); im.alpha_composite(T, (int(X(6.4)), int(y(127)-105)))
def wingm(name, secs, m, parent, n=12):
    """loft of airfoils: secs = [(leading edge xyz, chord, thickness ratio, vertical?)]"""
    u = (1-np.cos(np.linspace(0, PI, n)))/2; t = 5*(.2969*np.sqrt(u)-.126*u-.3516*u**2+.2843*u**3-.1036*u**4); V, Fc = [], []; k = 2*n-2
    for (x, y, z), c, th, vt in secs:
        for uu, tt in [(a, b) for a, b in zip(u, t)]+[(a, -b*.8) for a, b in zip(u[-2:0:-1], t[-2:0:-1])]: V.append((x+uu*c, y+(tt*c*th if vt else 0), z+(0 if vt else tt*c*th)))
    for i in range(len(secs)-1):
        for j in range(k): Fc.append((i*k+j, i*k+(j+1) % k, (i+1)*k+(j+1) % k, (i+1)*k+j))
    Fc += [tuple(range(k)), tuple(range((len(secs)-1)*k, len(secs)*k))]; return mesh(name, V, Fc, m, parent, angle=50)
def aircraft(gear=True, lights=1.0, parent=None):
    """returns dict root (origin = under the main wheels when the gear is down), fans, wheels"""
    root = empty('plane', (0,0,0), parent); g = empty('pg', (-17.6,0,3.55 if gear else 0), root); W_ = pmat(('pw',), lambda: (lambda n: (n.p(Base_Color=srgb('#eef1f4'), Roughness=n.math('ADD', .16, n.math('MULTIPLY', n.noise(1.6, 6, .65, n.coord()), .22)), Coat_Weight=.6, Coat_Roughness=.06), n.m)[1])(N('pw'))); GR = simple('#aeb6bf', .34, .2, coat=.3, name='pgr'); NV = simple('#12336b', .25, coat=.7, name='pnv'); AM = simple(AMBER, .28, coat=.6, name='pam'); CH = simple('#d5d9dd', .16, 1.0, name='pch'); DK = simple('#14161a', .5, name='pdk'); RB = simple('#101113', .85, name='prb')
    xs = [p[0] for p in FUS]; q = np.unique(np.concatenate([np.linspace(0, 6, 26)**1.0, np.linspace(6, 26, 14), np.linspace(26, 37.6, 26), [.05, .12]])); R = np.interp(q, xs, [p[1] for p in FUS]); from scipy.interpolate import PchipInterpolator as PI_; R = PI_(xs, [p[1] for p in FUS])(q); Z = PI_(xs, [p[2] for p in FUS])(q); S = 56; V, Fc, UV = [], [], []
    for x, r, z in zip(q, R, Z):
        for j in range(S): a = 2*PI*j/S; V.append((x, -r*math.sin(a), z-r*1.045*math.cos(a)))
    for i in range(len(q)-1):
        for j in range(S): Fc.append((i*S+j, i*S+(j+1) % S, (i+1)*S+(j+1) % S, (i+1)*S+j)); UV += [(q[i]/37.6, j/S), (q[i]/37.6, (j+1)/S), (q[i+1]/37.6, (j+1)/S), (q[i+1]/37.6, j/S)]
    png = paint('livery', (6144, 1536), _livery)
    def fm(): n = N('fus'); t = n.tex(png, n.coord('UV')); o = n.coord('Object'); g = n.noise(1.3, 6, .65, o); br = n.add('TexBrick'); mp = n.add('Mapping'); n.l.new(n.coord('UV'), mp.inputs[0]); mp.inputs['Scale'].default_value = (14, 9, 1); n.l.new(mp.outputs[0], br.inputs['Vector']); br.inputs['Mortar Size'].default_value = .006; br.inputs['Scale'].default_value = 1.0; n.p(Base_Color=n.mix(n.math('MULTIPLY', br.outputs['Fac'], .22), t.outputs[0], srgb('#7d8794')), Roughness=n.math('ADD', .18, n.math('MULTIPLY', g, .16)), Coat_Weight=.7, Coat_Roughness=.05); return n.m
    me = D().meshes.new('fus'); me.from_pydata(V, [], Fc); me.uv_layers.new().data.foreach_set('uv', np.array(UV, np.float32).ravel()); me.materials.append(pmat(('fus',), fm)); me.polygons.foreach_set('use_smooth', [True]*len(Fc)); me.update(); o = link(D().objects.new('fus', me), g); o['uvok'] = 1
    b = revolve('fair', [(.01,-5.2),(.9,-4.6),(1.7,-3.0),(2.05,-.8),(2.05,1.0),(1.7,3.2),(.9,4.8),(.01,5.4)], GR, g, 40, (16.2,0,-.95), (0,0,-PI/2)); b.scale = (1,1,.62)
    for s in (1, -1):
        wingm('wing', [((11.6,s*1.2,-1.05),7.6,.14,0),((14.0,s*4.6,-.78),5.2,.125,0),((15.6,s*7.2,-.52),4.1,.115,0),((19.9,s*15.0,.30),1.9,.105,0),((20.6,s*16.4,.46),1.45,.10,0),((21.4,s*17.1,.90),1.05,.09,0),((22.4,s*17.5,2.0),.55,.08,0)], W_, g)
        wingm('wl', [((21.32,s*17.13,.92),1.10,.10,1),((22.5,s*17.55,2.45),.50,.10,1)], AM, g, 8); wingm('tp', [((31.6,s*.5,1.0),3.6,.10,0),((34.7,s*6.1,1.45),1.35,.09,0)], W_, g)
        for y0, L in ((5.6,3.4),(9.2,2.8),(12.6,2.1)): x0 = np.interp(y0, [4.6,7.2,15], [18.2,19.0,21.0]); f_ = revolve('fl', [(.01,-L/2),(.16,-L*.3),(.20,0),(.12,L*.35),(.01,L/2)], GR, g, 12, (x0,s*y0,-.95+y0*.07), (0,0,-PI/2))
        e = empty('eng', (11.9,s*5.75,-2.02), g); revolve('nac', [(.86,.02),(.92,-.06),(1.03,.02),(1.14,.45),(1.17,1.2),(1.10,2.3),(.93,3.2),(.88,3.24),(.84,3.1),(.86,2.0),(.84,.9),(.86,.02)], W_, e, 56, rot=(0,0,-PI/2), angle=60); revolve('lip', [(.87,.05),(.93,-.075),(1.04,.02),(1.06,.12)], CH, e, 56, rot=(0,0,-PI/2)); revolve('core', [(.62,2.6),(.60,3.6),(.44,4.3),(.40,4.32),(.38,3.4),(.001,3.3)], simple('#6b6f75', .35, .9, name='pcor'), e, 40, rot=(0,0,-PI/2)); revolve('cone', [(.36,3.4),(.22,4.4),(.01,4.9)], simple('#4a4d52', .4, .9, name='pcon'), e, 28, rot=(0,0,-PI/2))
        fan = empty('fan', (.55,0,0), e); revolve('sp', [(.001,-.42),(.10,-.30),(.20,-.08),(.24,.05)], DK, fan, 28, rot=(0,0,-PI/2)); box('spm', (.02,.05,.20), (-.18,0,.12), glow(WHITE, .5), fan, 0)
        v, fc = [], []
        for i in range(20): a = 2*PI*i/20; ca, sa = math.cos(a), math.sin(a); bs = len(v); [v.append((x, r*(ca*math.cos(t_)-sa*math.sin(t_)), r*(sa*math.cos(t_)+ca*math.sin(t_)))) for r, x, t_ in ((.2,-.08,-.10),(.2,.10,.10),(.85,.16,.10),(.85,-.02,-.05))]; fc.append((bs,bs+1,bs+2,bs+3))
        mesh('bl', v, fc, simple('#3a4048', .3, .85, name='pbl'), fan, False); revolve('duct', [(.86,.75),(.001,.76)], DK, e, 40, rot=(0,0,-PI/2)); wingm('pyl', [((12.6,s*5.75,-.95),3.9,.09,1),((14.0,s*5.75,-.45),3.4,.09,1)], GR, g, 8)
        if gear:
            x, y = 17.6, s*3.8; cyl('st', (x,y,-3.05), (x,y,-.9), .13, CH, g, 20, .02); cyl('sd', (x,y,-1.6), (x-.2,y-s*1.5,-.9), .07, GR, g, 12)
            for dy in (-.36,.36): revolve('wh', [(.25,-.16),(.48,-.20),(.56,-.14),(.585,0),(.56,.14),(.48,.20),(.25,.16),(.001,.12)], RB, g, 32, (x,y+dy,-2.965)); revolve('hb', [(.001,-.17),(.27,-.17),(.27,.17),(.001,.17)], CH, g, 24, (x,y+dy,-2.965))
        o = revolve('nl', [(.001,-.09),(.09,0),(.001,.09)], glow('#ff3030' if s < 0 else '#30ff70', 14*lights), g, 10, (20.9,s*17.0,.62))
    wingm('fin', [((28.4,0,1.5),5.9,.11,1),((30.2,0,3.0),4.7,.10,1),((34.4,0,7.7),2.1,.09,1)], NV, g); wingm('fin2', [((32.6,0,5.7),3.05,.125,1),((33.7,0,6.95),2.5,.118,1)], AM, g)
    if gear:
        cyl('ns', (5.1,0,-3.15), (5.1,0,-1.6), .10, CH, g, 16, .02)
        for dy in (-.22,.22): revolve('nw', [(.2,-.10),(.34,-.12),(.39,0),(.34,.12),(.2,.10),(.001,.08)], RB, g, 28, (5.1,dy,-3.16)); revolve('nh', [(.001,-.115),(.2,-.115),(.2,.115),(.001,.115)], CH, g, 20, (5.1,dy,-3.16))
        if lights: [revolve('ll', [(.001,-.03),(.13,0),(.001,.03)], glow('#fff4dc', 40*lights), g, 14, (4.93,dy,-2.1)) for dy in (-.17,.17)]
    if lights: [revolve('wl_', [(.001,-.05),(.16,0),(.001,.05)], glow('#fff4dc', 40*lights), g, 14, (12.2,s*2.05,-.95)) for s in (1,-1)]; revolve('bc', [(.001,-.1),(.1,0),(.001,.12)], glow('#ff2a1a', 10*lights), g, 12, (16,0,2.1))
    fans = [o for o in g.children_recursive if o.name.startswith('fan')]; bake(root); return dict(root=root, g=g, fans=fans)
def spin(r, a, b, hz=5.3):
    for f in r['fans']: keys(f, 'rotation_euler', [(a, (0,0,0)), (b, (2*PI*hz*(b-a),0,0))], True)
# ------------------------------------------------------------------ merged little meshes
def merged(name, bv, bf, Ms, m, parent=None):
    n, k = len(Ms), len(bv); hv = np.concatenate([np.asarray(bv, float), np.ones((k, 1))], 1); V = np.einsum('nij,kj->nki', np.asarray(Ms), hv)[..., :3].reshape(-1, 3); Fc = (np.asarray(bf)[None]+np.arange(n)[:, None, None]*k).reshape(-1, len(bf[0])); q = Fc.shape[1]; me = D().meshes.new(name); me.vertices.add(len(V)); me.vertices.foreach_set('co', V.astype(np.float32).ravel()); me.loops.add(Fc.size); me.loops.foreach_set('vertex_index', Fc.astype(np.int32).ravel()); me.polygons.add(len(Fc)); me.polygons.foreach_set('loop_start', np.arange(len(Fc), dtype=np.int32)*q); me.polygons.foreach_set('use_smooth', np.ones(len(Fc), bool)); me.materials.append(m); me.update(); return link(D().objects.new(name, me), parent)
def ico(sub=1, amp=0.0, seed=0, flat=(1,1,1)):
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=1); r = np.random.default_rng(seed); V = np.array([v.co for v in bm.verts]); V *= (1+amp*r.uniform(-1, 1, len(V)))[:, None]*np.array(flat); Fc = [tuple(v.index for v in f.verts) for f in bm.faces]; bm.free(); return V, Fc
def TRS(p, s, rz=None, r=None):
    p = np.asarray(p, float); n = len(p); s = np.broadcast_to(np.asarray(s, float).reshape(n if np.size(s) > 3 or np.ndim(s) else 1, -1), (n, 3)); rz = np.zeros(n) if rz is None else np.asarray(rz); M = np.zeros((n, 4, 4)); c, q = np.cos(rz), np.sin(rz); M[:, 0, 0] = c*s[:, 0]; M[:, 0, 1] = -q*s[:, 1]; M[:, 1, 0] = q*s[:, 0]; M[:, 1, 1] = c*s[:, 1]; M[:, 2, 2] = s[:, 2]; M[:, :3, 3] = p; M[:, 3, 3] = 1; return M
CUBE = ([(-.5,-.5,0),(.5,-.5,0),(.5,.5,0),(-.5,.5,0),(-.5,-.5,1),(.5,-.5,1),(.5,.5,1),(-.5,.5,1)], [(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)])
def leafm(a='#3f6a2a', b='#7a9a3e'):
    def f(): n = N('leafm'); r = n.add('NewGeometry').outputs['Random Per Island']; g = n.noise(3.5, 4, .7, n.coord()); n.p(Base_Color=n.mix(n.math('MULTIPLY', n.math('ADD', r, g), .55), srgb(a), srgb(b)), Roughness=.8, Specular_IOR_Level=.2); n.bump(g, .8, .12); return n.m
    return pmat(('leafm', a, b), f)
def boulders(pts, s, m=None, seed=1, parent=None):
    """crushed rocks merged in 5 shapes"""
    r = np.random.default_rng(seed); pts = np.asarray(pts, float); s = np.broadcast_to(np.asarray(s, float), len(pts)); O = []
    for k in range(5):
        q = np.random.default_rng(60+k); V, Fc = ico(2); N_ = q.normal(size=(9, 3)); N_ /= np.linalg.norm(N_, axis=1, keepdims=True)
        for a, d in zip(N_, q.uniform(.5, .85, 9)): t = V@a-d; V = V-np.clip(t, 0, None)[:, None]*a
        i = np.arange(len(pts)) % 5 == k
        if not i.any(): continue
        M = TRS(pts[i], np.stack([s[i]*r.uniform(.8, 1.3, i.sum()), s[i]*r.uniform(.8, 1.2, i.sum()), s[i]*r.uniform(.6, 1.0, i.sum())], 1), r.uniform(0, 6.28, i.sum())); o = merged('bld', V, Fc, M, m or rockm(), parent); o.data.set_sharp_from_angle(angle=math.radians(28)); O.append(o)
    return O
# ------------------------------------------------------------------ water drops on ballistic arcs: many small clusters
def spray(p, t0, t1, n=26, per=9, v=(0,0,1.0), sp=.35, g=9.8, life=.8, s=.03, floor=None, seed=3, m=None, spread=.05):
    """emits from p between t0 and t1; p may be a function of time"""
    r = np.random.default_rng(seed); V, Fc = ico(2)
    for i in range(n):
        t = t0+(t1-t0)*(i+r.uniform(0, .8))/n; P0 = np.array(p(t) if callable(p) else p, float); vv = np.array(v)+r.normal(0, sp, 3); o = merged('spr', V, Fc, TRS(r.normal(0, spread, (per, 3)), r.uniform(.45, 1.25, per)[:, None]*s), m or drop_mat()); K = 6
        for q in range(K+1):
            u = life*q/K; L = P0+vv*u+np.array([0, 0, -g/2])*u*u
            if floor is not None: L[2] = max(L[2], floor)
            o.location = L; o.scale = (1+u*.8,)*3 if q < K else (1e-4,)*3; o.keyframe_insert('location', frame=F(t+u)); o.keyframe_insert('scale', frame=F(t+u))
        vis(o, [(t-20, False), (t, True), (t+life+.02, False)])
def dust(p, t, r=1.0, n=7, col='#c9a98a', life=1.6, seed=2, op=.5, rise=1.0):
    """soft puffs: camera-facing cards"""
    q = np.random.default_rng(seed); png = os.path.join(TEX, 'puff.png')
    for i in range(n):
        def f():
            N_ = N('puff'); T = N_.tex(png, N_.coord('UV')); v = N_.add('Value'); v.outputs[0].default_value = 1; N_.p(Base_Color=srgb(col), Roughness=1, Specular_IOR_Level=0, Alpha=N_.math('MULTIPLY', T.outputs[1], N_.math('MULTIPLY', v.outputs[0], op))); return N_, v
        N_, v = f(); a = q.uniform(0, 6.28); d = r*q.uniform(.2, 1.0); sz = r*q.uniform(.9, 1.7); me = D().meshes.new('pf'); me.from_pydata([(-.5,-.5,0),(.5,-.5,0),(.5,.5,0),(-.5,.5,0)], [], [(0,1,2,3)]); me.uv_layers.new().data.foreach_set('uv', [0,0,1,0,1,1,0,1]); me.materials.append(N_.m); o = link(D().objects.new('pf', me)); o['uvok'] = 1; o['face'] = 1; o.visible_shadow = False; o.visible_diffuse = False; o.visible_glossy = False; t_ = t+q.uniform(0, .18)
        for u in (0, .12, .35, .7, 1.0): e = 1-(1-u)**2.2; o.location = (p[0]+math.cos(a)*d*(.3+1.6*e), p[1]+math.sin(a)*d*(.3+1.2*e), p[2]+sz*.25+rise*r*e*q.uniform(.7, 1)); o.scale = (sz*(.25+1.5*e),)*3; [o.keyframe_insert(x, frame=F(t_+u*life)) for x in ('location', 'scale')]; v.outputs[0].default_value = (0, 1, .75, .32, 0)[(0, .12, .35, .7, 1.0).index(u)]; v.outputs[0].keyframe_insert('default_value', frame=F(t_+u*life))
        vis(o, [(t-20, False), (t_, True), (t_+life, False)])
def face_cam():
    for o in D().objects:
        if o.get('face') and not o.constraints: c = o.constraints.new('COPY_ROTATION'); c.target = C.scene.camera
