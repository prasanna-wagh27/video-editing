"""Places of the HD reel: photographed skies, scanned and displaced ground, concrete flyover, quarry, site office, office desk outdoors."""
from people_hd import *
SUNH = json.load(open(HD+'/hdri/sun.json')) if os.path.exists(HD+'/hdri/sun.json') else {}
_H = {}
def sky_hd(name='rosendal_plains_2', u0=.10, sun=(215, 38), power=4.2, size=1.1, strength=1.0, scol='#ffeccf', clip=14):
    """u0 = which part of the panorama stands in the +y direction; sun = (compass from +y clockwise... 180 = behind a camera looking +y, elevation)"""
    w = D().worlds.new('W'); C.scene.world = w; w.use_nodes = True; nt = w.node_tree; nt.nodes.clear(); o = nt.nodes.new('ShaderNodeOutputWorld'); b = nt.nodes.new('ShaderNodeBackground'); e = nt.nodes.new('ShaderNodeTexEnvironment'); e.image = D().images.load(f'{HD}/hdri/{name}.exr', check_existing=True); tc = nt.nodes.new('ShaderNodeTexCoord'); mp = nt.nodes.new('ShaderNodeMapping'); mp.inputs['Rotation'].default_value[2] = PI/2-2*PI*(u0-.5); nt.links.new(tc.outputs['Generated'], mp.inputs[0]); nt.links.new(mp.outputs[0], e.inputs[0])
    mn = nt.nodes.new('ShaderNodeVectorMath'); mn.operation = 'MINIMUM'; mn.inputs[1].default_value = (clip,)*3; nt.links.new(e.outputs[0], mn.inputs[0]); k = nt.nodes.new('ShaderNodeVectorMath'); k.operation = 'SCALE'; nt.links.new(mn.outputs[0], k.inputs[0]); base = {'rosendal_plains_2':1.55,'clarens_midday':.62,'kiara_8_sunset':1.35,'goegap_road':1.4}[name]*strength; k.inputs['Scale'].default_value = base; nt.links.new(k.outputs[0], b.inputs[0]); nt.links.new(b.outputs[0], o.inputs[0]); w.cycles.sampling_method = 'MANUAL'; w.cycles.sample_map_resolution = 1024
    if power:
        l = D().lights.new('SUNL', 'SUN'); l.energy = power; l.angle = math.radians(size); l.color = srgb(scol)[:3]; s = link(D().objects.new('SUNL', l)); az, el = map(math.radians, sun); d = Vector((math.sin(az)*math.cos(el), math.cos(az)*math.cos(el), math.sin(el))); s.rotation_euler = d.to_track_quat('Z', 'Y').to_euler()
def _tx(n, k, m, v, cs, box_=False, blend=.25):
    t = n.add('TexImage'); f = next(p for p in (f'{HD}/tex/{k}_{m}.jpg', f'{HD}/tex/{k}_{m}.png') if os.path.exists(p)); t.image = D().images.load(f, check_existing=True); n.set(t.inputs[0], v)
    if not cs: t.image.colorspace_settings.name = 'Non-Color'
    if box_: t.projection = 'BOX'; t.projection_blend = blend
    return t.outputs[0]
def pbr(k, size=2.0, tint=(1,1,1), rough=1.0, stain=.0, scol='#4b3426', disp=.01, name=None, world=False, metal=0, coat=0, dustz=0, dcol='#9a5535', sat=1.0, val=1.0):
    """scanned material projected from three sides, `size` = metres per tile, optional rain stains and dust near the ground"""
    def f():
        n = N(name or k); g = n.add('NewGeometry'); v0 = g.outputs['Position'] if world else n.coord('Object'); m = n.add('Mapping'); n.set(m.inputs[0], v0); m.inputs['Scale'].default_value = (1/size,)*3; v = m.outputs[0]; c = _tx(n, k, 'diff', v, True, True); c = n.mix(1.0, c, tuple(tint)+(1,), 'MULTIPLY')
        if sat != 1 or val != 1: h = n.add('HueSaturation'); h.inputs['Saturation'].default_value = sat; h.inputs['Value'].default_value = val; n.set(h.inputs['Color'], c); c = h.outputs[0]
        big = n.noise(.7, 6, .62, v0); c = n.mix(n.math('MULTIPLY', n.ramp(big, .35, .7), .28), c, n.mix(1.0, c, (.62,.60,.57,1), 'MULTIPLY'))
        if stain: sm_ = n.add('Mapping'); n.set(sm_.inputs[0], v0); sm_.inputs['Scale'].default_value = (3.2,3.2,.22); st = n.ramp(n.noise(1, 7, .7, sm_.outputs[0]), .50, .78); c = n.mix(n.math('MULTIPLY', st, stain), c, srgb(scol))
        if dustz: s = n.add('SeparateXYZ'); n.set(s.inputs[0], g.outputs['Position']); dz = n.math('MULTIPLY', n.ramp(n.math('ADD', s.outputs[2], n.math('MULTIPLY', big, dustz*.6)), dustz*1.3, dustz*.1), .8); c = n.mix(dz, c, srgb(dcol))
        n.p(Base_Color=c, Metallic=metal, Coat_Weight=coat); r = _tx(n, k, 'rough', v, False, True) if any(os.path.exists(f'{HD}/tex/{k}_rough.{e}') for e in ('jpg','png')) else .7; n.p(Roughness=n.math('MULTIPLY', r, rough) if rough != 1 else r)
        h = _tx(n, k, 'disp', v, False, True); b = n.add('Bump'); b.inputs['Strength'].default_value = .9; b.inputs['Distance'].default_value = disp; n.set(b.inputs['Height'], h); n.l.new(b.outputs[0], n.b.inputs['Normal']); return n.m
    return mat(('pbr', k, size, tuple(tint), rough, stain, disp, name, world, metal, coat, dustz, sat, val), f)
CONC = lambda s=0: pbr('concrete_layers' if s else 'concrete_wall_008', 2.4, (1.0,.97,.92), stain=.30, disp=.006, dustz=.9, val=1.15 if s else 1.0)
# ---------- ground
def _hm(k):
    if k not in _H: import OpenImageIO as oiio; b = oiio.ImageBuf(f'{HD}/tex/{k}_disp.png'); a = oiio.ImageBufAlgo.resize(b, roi=oiio.ROI(0,1024,0,1024)).get_pixels(oiio.FLOAT)[:,:,0]; _H[k] = (a-a.mean())/(a.std()+1e-6)
    return _H[k]
def _smp(h, u, v): n = h.shape[0]; x = np.mod(u, 1)*n; y = np.mod(1-v, 1)*n; i, j = x.astype(int) % n, y.astype(int) % n; a, b = x-np.floor(x), y-np.floor(y); i1, j1 = (i+1) % n, (j+1) % n; return (h[j,i]*(1-a)+h[j,i1]*a)*(1-b)+(h[j1,i]*(1-a)+h[j1,i1]*a)*b
def _low(x, y, s=0): return .050*np.sin(x*.33+1.3+s)*np.sin(y*.27+.4)+.028*np.sin(x*.9+y*.6+s)+.018*np.sin(x*1.7-y*1.3+2)+.011*np.sin(x*3.1+y*2.3+s)
def soil_mat(k='red_mud_stones', k2='dirt_floor', t=2.6, wet=0, name='soil', tint=(1.05,.98,.90), tint2=(.82,.56,.40), bump=.02, grass=1):
    def f():
        n = N(name); g = n.add('NewGeometry'); P0 = g.outputs['Position']; m = n.add('Mapping'); n.set(m.inputs[0], P0); m.inputs['Scale'].default_value = (1/t,)*3; m2 = n.add('Mapping'); n.set(m2.inputs[0], P0); m2.inputs['Scale'].default_value = (1/(t*1.27),)*3; m2.inputs['Rotation'].default_value[2] = 1.1
        big = n.noise(.16, 7, .62, P0); mid = n.noise(1.1, 6, .62, P0); f_ = n.ramp(n.math('ADD', n.math('MULTIPLY', big, .7), n.math('MULTIPLY', mid, .35)), .46, .62); a = n.mix(1.0, _tx(n, k, 'diff', m.outputs[0], True), tuple(tint)+(1,), 'MULTIPLY'); b = n.mix(1.0, _tx(n, k2, 'diff', m2.outputs[0], True), tuple(tint2)+(1,), 'MULTIPLY'); c = n.mix(n.math('MULTIPLY', f_, .80), a, b); c = n.mix(n.math('MULTIPLY', n.ramp(mid, .55, .8), .35), c, n.mix(1.0, c, (.60,.55,.52,1), 'MULTIPLY'))
        if grass: d = n.add('VectorMath'); d.operation = 'LENGTH'; n.set(d.inputs[0], P0); gr = n.math('MULTIPLY', n.ramp(n.math('ADD', d.outputs['Value'], n.math('MULTIPLY', big, 40)), 46, 74), .85); c = n.mix(gr, c, n.mix(n.noise(2.2, 6, .7, P0), srgb('#6d6a34'), srgb('#4a5a26')))
        n.p(Base_Color=c, Roughness=.92, Specular_IOR_Level=.25); h = n.math('ADD', _tx(n, k, 'disp', m.outputs[0], False), n.math('MULTIPLY', n.noise(55, 5, .7, P0), .35)); bp = n.add('Bump'); bp.inputs['Strength'].default_value = .85; bp.inputs['Distance'].default_value = bump; n.set(bp.inputs['Height'], h); n.l.new(bp.outputs[0], n.b.inputs['Normal'])
        if wet: at = n.add('Attribute'); at.attribute_name = 'wet'; n.p(Roughness=n.math('SUBTRACT', .92, n.math('MULTIPLY', at.outputs['Fac'], .78)), Base_Color=n.mix(n.math('MULTIPLY', at.outputs['Fac'], .65), c, n.mix(1.0, c, (.35,.32,.30,1), 'MULTIPLY')))
        return n.m
    return mat(('soilhd', name, k, k2), f)
def ground(c=(0,0), size=15, n=460, k='red_mud_stones', amp=.012, t=2.6, m=None, tracks=(), low=_low, far=170, fn=None):
    """real relief near the camera, a wide plain behind; tracks = [(x, y, heading, length)] caterpillar prints"""
    m = m or soil_mat(); xs = np.linspace(-1, 1, n); xs = np.sign(xs)*(abs(xs)*.55+abs(xs)**3*.45)*size; X, Y = np.meshgrid(xs+c[0], xs+c[1]); Z = low(X, Y)+_smp(_hm(k), X/t, Y/t)*amp
    for x0, y0, h, L in tracks:
        ca, sa = math.cos(h), math.sin(h); u = (X-x0)*ca+(Y-y0)*sa; v = -(X-x0)*sa+(Y-y0)*ca
        for s in (-1,1): w = np.clip((.36-abs(v-s*1.2))/.05, 0, 1)*np.clip((L-abs(u-L))/.2, 0, 1); Z += w*(-.035+.030*(np.mod(u, .21) < .055))+np.exp(-((abs(v-s*1.2)-.42)/.07)**2)*.022*np.clip((L-abs(u-L))/.2, 0, 1)
    if fn: Z = fn(X, Y, Z)
    ed = np.clip((size*.98-np.maximum(abs(X-c[0]), abs(Y-c[1])))/(size*.12), 0, 1); Z = Z*ed+(low(X, Y)+.004)*(1-ed); V = np.c_[X.ravel(), Y.ravel(), Z.ravel()]; i = np.arange(n*n).reshape(n, n); F_ = np.c_[i[:-1,:-1].ravel(), i[:-1,1:].ravel(), i[1:,1:].ravel(), i[1:,:-1].ravel()]
    o = gridmesh('ground', V, F_, m); o['size'] = size
    fx = np.sign(np.linspace(-1,1,220))*abs(np.linspace(-1,1,220))**1.9*far; X2, Y2 = np.meshgrid(fx+c[0], fx+c[1]); hole = np.maximum(abs(X2-c[0]), abs(Y2-c[1])) < size*.93; Z2 = low(X2, Y2)-.02*0-hole*.6; j = np.arange(220*220).reshape(220,220); gridmesh('plain', np.c_[X2.ravel(), Y2.ravel(), Z2.ravel()], np.c_[j[:-1,:-1].ravel(), j[:-1,1:].ravel(), j[1:,1:].ravel(), j[1:,:-1].ravel()], m); return o
def gridmesh(name, V, F_, m):
    me = D().meshes.new(name); me.vertices.add(len(V)); me.vertices.foreach_set('co', V.astype(np.float32).ravel()); me.loops.add(len(F_)*4); me.loops.foreach_set('vertex_index', F_.ravel()); me.polygons.add(len(F_)); me.polygons.foreach_set('loop_start', np.arange(len(F_))*4); me.polygons.foreach_set('use_smooth', np.ones(len(F_), bool)); me.update(); me.materials.append(m); return link(D().objects.new(name, me))
# ---------- props from the library (instances share one mesh)
def pre(*names):
    need = ['p_'+x for x in names if not D().meshes.get('p_'+x)]
    if need:
        with bpy.data.libraries.load(HD+'/props.blend') as (a, b): b.meshes = [x for x in a.meshes if x in need]
        for m in {m for x in need for m in D().meshes[x].materials if m and 'searsia' in m.name and ('leaves' in m.name or 'twigs' in m.name) and not m.get('fx')}:      # these scans lost their cut-out: the leaf cards are black around the leaf
            m['fx'] = 1; t = m.node_tree; b_ = next(n for n in t.nodes if n.type == 'BSDF_PRINCIPLED'); im = b_.inputs['Base Color'].links[0].from_node; r = t.nodes.new('ShaderNodeMapRange'); r.inputs[1].default_value = .010; r.inputs[2].default_value = .035; t.links.new(im.outputs[0], r.inputs[0]); t.links.new(r.outputs[0], b_.inputs['Alpha']); g = t.nodes.new('ShaderNodeMix'); g.data_type = 'RGBA'; g.blend_type = 'MULTIPLY'; g.inputs[0].default_value = 1; t.links.new(im.outputs[0], g.inputs[6]); g.inputs[7].default_value = (2.0,2.3,1.5,1); t.links.new(g.outputs[2], b_.inputs['Base Color']); b_.inputs['Subsurface Weight'].default_value = 0
def P_(name, loc=(0,0,0), rot=0, s=1, parent=None, mat_=None, tilt=(0,0)):
    pre(name); me = D().meshes['p_'+name]
    if mat_: me = me.copy(); me.materials.clear(); me.materials.append(mat_)
    o = link(D().objects.new(name, me), parent); o.location = loc; o.rotation_euler = (tilt[0], tilt[1], rot); o.scale = (s,)*3 if not isinstance(s, tuple) else s
    if name == 'tata': box('plt', (.018,.44,.25), (-3.705,-.925,.73), hd_paint('#e3b41c', .55, .5, 'plate', wear=1.2, top=9), o, .006)      # a plain dusty plate over the scanned one
    return o
def scatter(names, n, area, seed=1, s=(.8,1.3), avoid=(), z=-.01, low=_low, tilt=.05, keep=None):
    """area = (x0,x1,y0,y1); avoid = [(x,y,r)]"""
    r = np.random.default_rng(seed); k = 0; pre(*names)
    while k < n:
        x, y = r.uniform(area[0], area[1]), r.uniform(area[2], area[3]); k += 1
        if any((x-a)**2+(y-b)**2 < q*q for a, b, q in avoid) or (keep and not keep(x, y)): continue
        sc = r.uniform(*s); P_(names[r.integers(len(names))], (x, y, float(low(np.array(x), np.array(y)))+z), r.uniform(0, 6.28), sc, tilt=(r.normal(0, tilt), r.normal(0, tilt)))
STONES = ['namaqualand_rocks_02_a','namaqualand_rocks_02_b','namaqualand_rocks_02_c','namaqualand_rocks_02_d']; PEB = ['namaqualand_stones_01_a','namaqualand_stones_01_b','namaqualand_stones_01_d','rock_07']; BUSH = ['searsia_lucida_a','searsia_lucida_b','searsia_lucida_c','searsia_lucida_d','shrub_02_a','shrub_02_c']; TREES = ['searsia_burchellii_large','searsia_burchellii_medium','searsia_burchellii_small']; GRASS = ['grass_medium_01_large_a','grass_medium_01_mid_a','grass_medium_01_tall_a','grass_medium_01_tall_b','grass_medium_02_c','grass_medium_02_d','grass_medium_02_e']
# ---------- flyover under construction
def _rr(w, d, r, n=7): return [(sx*(w/2-r)+r*math.cos(a), sy*(d/2-r)+r*math.sin(a)) for sx, sy, a0 in ((1,1,0),(-1,1,PI/2),(-1,-1,PI),(1,-1,3*PI/2)) for a in np.linspace(a0, a0+PI/2, n)]
def loft(name, secs, m, parent=None, cap=True, loc=(0,0,0), rot=(0,0,0)):
    """secs = [(z, [(x,y)...])]"""
    n = len(secs[0][1]); V = [(x, y, z) for z, p in secs for x, y in p]; F_ = [(i*n+j, i*n+(j+1) % n, (i+1)*n+(j+1) % n, (i+1)*n+j) for i in range(len(secs)-1) for j in range(n)]; F_ += [tuple(range(n-1,-1,-1)), tuple(range((len(secs)-1)*n, len(secs)*n))] if cap else []; return mesh(name, V, F_, m, parent, True, .012, 2, loc, rot, angle=30)
def pier(x, y, h=8.2, w=2.0, d=1.6, cap=6.4, parent=None, done=True):
    m = CONC(1); r = _rr(w, d, .32); loft('pier', [(-.3, r), (h-1.9 if done else h*.62, r)], m, parent, loc=(x,y,0)); [loft('band', [(z, _rr(w+.012, d+.012, .32)), (z+.035, _rr(w+.012, d+.012, .32))], m, parent, loc=(x,y,0)) for z in np.arange(1.6, h-2.2 if done else h*.6, 2.0)]
    if done: loft('cap', [(h-1.9, r), (h-1.45, _rr(w+.5, d+.1, .32)), (h-.75, _rr(cap*.86, d+.25, .30)), (h-.55, _rr(cap, d+.3, .22)), (h, _rr(cap, d+.3, .22))], CONC(0), parent, loc=(x,y,0)); [box('brg', (.55,.6,.14), (x+s*cap*.30, y, h+.06), simple('#26282a', .7, name='brg'), parent, .02) for s in (-1,1)]
    else:
        R = pbr('rusty_metal_04', .6, (1.0,.62,.45), name='rebar', disp=.002); zz = h*.62; [cyl('rb', (x+px*.88, y+py*.86, zz-.2), (x+px*.88+.0, y+py*.86, zz+1.7+.25*((i*7) % 3)), .016, R, parent, 8, 0) for i, (px, py) in enumerate(_rr(w, d, .32, 5))]; [tube('st', [(x+px*.90, y+py*.88, zz+z_) for px, py in _rr(w, d, .32, 4)], .010, R, parent, 2, False, True) for z_ in (.3,.6,.9,1.2)]
def flyover_hd(y=22, x0=-60, x1=60, gap=15, off=0, h=8.2, depth=9.5, unfinished=None, parent=None):
    m, m2 = CONC(1), CONC(0); xs = np.arange(x0+off, x1, gap); [pier(x, y, h, 2.6, 1.9, 1.0+2.6, parent) if False else pier2(x, y, h, depth, parent) for x in xs]; e = unfinished if unfinished is not None else x1; z = h+.13; L = e-x0; cx = (e+x0)/2; d2 = depth/2
    prof = [(-d2,1.95),(-d2,1.65),(-d2*.62,1.35),(-d2*.46,0.05),(-d2*.44,0),(d2*.44,0),(d2*.46,.05),(d2*.62,1.35),(d2,1.65),(d2,1.95)]; V = [(x, y+a, z+b) for x in (x0, e) for a, b in prof]; n = len(prof); mesh('deck', V, [(i, (i+1) % n, n+(i+1) % n, n+i) for i in range(n)]+[tuple(range(n)), tuple(range(2*n-1, n-1, -1))], m2, parent, True, .03, 2, angle=20)
    for s in (-1,1):
        yy = y+s*(d2-.16); pb = [(-.22,0),(.22,0),(.20,.10),(.09,.38),(.075,.95),(-.075,.95),(-.09,.38),(-.20,.10)]; k = len(pb)
        for xa in np.arange(x0, e-.1, 5.0): xb = min(e, xa+4.98); mesh('para', [(x, yy+a, z+1.95+b) for x in (xa, xb) for a, b in pb], [(i, (i+1) % k, k+(i+1) % k, k+i) for i in range(k)]+[tuple(range(k)), tuple(range(2*k-1, k-1, -1))], m, parent, True, .012, 2)
    for x in np.arange(x0, e, gap/2): cyl('drain', (x, y-d2*.62, z+1.36), (x, y-d2*.62, z+.95), .06, simple('#5c5f62', .6, name='drn'), parent, 12)
def pier2(x, y, h, depth, parent):
    """round-cornered column with a hammerhead across the road"""
    m = CONC(1); r = _rr(1.7, 2.6, .5); loft('pier', [(-.3, r), (h-1.8, r)], m, parent, loc=(x,y,0)); [loft('band', [(z, _rr(1.715, 2.615, .5)), (z+.03, _rr(1.715, 2.615, .5))], m, parent, loc=(x,y,0)) for z in np.arange(1.5, h-2, 2.0)]; w = depth*.62; loft('cap', [(h-1.82, r), (h-1.35, _rr(1.8, 3.2, .45)), (h-.70, _rr(1.9, w*.9, .3)), (h-.5, _rr(1.9, w, .2)), (h, _rr(1.9, w, .2))], CONC(0), parent, loc=(x,y,0)); [box('brg', (.6,.55,.14), (x, y+s*w*.3, h+.06), simple('#26282a', .7, name='brg'), parent, .02) for s in (-1,1)]
def site(fy=20, seed=1, c=(0,0), tracks=((-7,5.5,.05,8),), avoid=(), size=15, crane=True, off=0, veg=True, unf=None, u0=.10, sun=(215,38), stones=70, **kw):
    """the highway site: sky, soil with tracks, flyover, cranes, bushes, cones"""
    sky_hd(u0=u0, sun=sun, **kw); g = ground(c, size, tracks=tracks); flyover_hd(fy, off=off, unfinished=unf)
    if crane: P_('crane', (-24, fy+34, 0), 2.2, .95); P_('crane', (30, fy+60, 0), -.7, 1.0)
    scatter(PEB, stones, (c[0]-6,c[0]+6,c[1]-6,c[1]+7), seed, (.4,1.1), avoid); scatter(STONES, stones//3, (c[0]-9,c[0]+9,c[1]-2,c[1]+13), seed+1, (.5,1.4), avoid)
    if veg: scatter(TREES, 26, (-60,60,fy+12,fy+48), seed+2, (1.0,1.9)); scatter(BUSH, 60, (-45,45,fy+5,fy+26), seed+3, (.8,1.5)); scatter(GRASS, 260, (-26,26,fy-5,fy+7), seed+4, (1.2,2.6))
    return g
