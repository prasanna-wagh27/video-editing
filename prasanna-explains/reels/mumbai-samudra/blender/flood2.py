"""flooded street, second version: grimy plaster, hand-painted signboards, wires, rooms behind the windows, muddy water with debris, rain rings and wakes"""
from bld import *
import bld, v2, scenes as Q
from city import traffic_protos, lamp_post, phm
def leaf2(a, b, k):
    def f(): n = N('leaf2'); r = n.add('ObjectInfo').outputs['Random']; q = n.add('NewGeometry').outputs['Random Per Island']; c = n.mix(n.math('ADD', n.math('MULTIPLY', r, .5), n.math('MULTIPLY', q, .5)), srgb(a), srgb(b)); c = n.mix(n.math('GREATER_THAN', q, .965), c, srgb('#8a7a34')); n.p(Base_Color=c, Roughness=.42, Specular_IOR_Level=.4, Transmission_Weight=0.0); return n.m
    return pmat(('leaf2', a, b, k), f)
def tree_nat(seed=0, H=9.0, leaves=15000, ls=.13, m=None):
    """uneven crown from many leaf clumps on real branches, no solid core"""
    r = np.random.default_rng(seed); nb = int(r.integers(5, 8)); tips, segs = [], []; z0 = H*r.uniform(.26, .36); lean = r.normal(0, .05, 2)*H; top = np.array([lean[0], lean[1], z0]); segs.append((np.zeros(3)-[0,0,1], top, H*.028, H*.021))
    for i in range(nb):
        a = i*6.283/nb+r.uniform(-.4, .4); e1 = top+np.array([math.cos(a)*H*r.uniform(.12, .24), math.sin(a)*H*r.uniform(.12, .24), H*r.uniform(.14, .30)]); segs.append((top, e1, H*.014, H*.009))
        for j in range(int(r.integers(3, 6))): a2 = a+r.uniform(-.9, .9); e2 = e1+np.array([math.cos(a2)*H*r.uniform(.06, .22), math.sin(a2)*H*r.uniform(.06, .22), H*r.uniform(-.02, .24)]); segs.append((e1, e2, H*.008, H*.003)); tips.append(e2)
    T = np.array(tips); w = r.uniform(.5, 1.4, len(T)); ix = r.choice(len(T), leaves, p=w/w.sum()); u = r.normal(size=(leaves, 3)); u /= np.linalg.norm(u, axis=1, keepdims=True); rad = H*r.uniform(.075, .135, len(T)); sub = r.normal(0, 1, (len(T), 7, 3))*.55; c = T[ix]+(sub[ix, r.integers(0, 7, leaves)])*rad[ix, None]*np.array([1.2, 1.2, .7]); p = c+u*(rad[ix]*.55*r.random(leaves)**.45)[:, None]*np.array([1.2, 1.2, .75])
    nrm = u*.5+r.normal(0, .6, (leaves, 3))+[0, 0, .5]; nrm /= np.linalg.norm(nrm, axis=1, keepdims=True); t = np.cross(nrm, r.normal(size=(leaves, 3))); t /= np.linalg.norm(t, axis=1, keepdims=True)+1e-9; b = np.cross(nrm, t); s = ls*r.uniform(.6, 1.3, (leaves, 1)); V = np.stack([p-t*s, p-b*s*.45, p+t*s, p+b*s*.45], 1).reshape(-1, 3); Fa = np.arange(len(V)).reshape(-1, 4); BV, BF = [], []
    for A, B_, r0, r1 in segs:
        d = B_-A; d = d/np.linalg.norm(d); x = np.cross(d, [.3, .9, .1]); x /= np.linalg.norm(x); y = np.cross(d, x); k = len(BV); BV += [tuple(P_+(x*math.cos(q*PI/3)+y*math.sin(q*PI/3))*R_) for P_, R_ in ((A, r0), (B_, r1)) for q in range(6)]; BF += [(k+q, k+(q+1) % 6, k+6+(q+1) % 6, k+6+q) for q in range(6)]
    o = raw('tnat', np.concatenate([V, np.array(BV)]), np.concatenate([Fa, np.array(BF)+len(V)]), None, None, None); me = o.data; me.materials.clear(); me.materials.append(m or leafmat('#1d4a16', '#5a8a30', 31)); me.materials.append(simple('#4a3c2e', .9, name='bark2', bump=.3)); me.polygons.foreach_set('material_index', np.r_[np.zeros(len(Fa)), np.ones(len(BF))].astype(np.int32)); me.update(); o['uvok'] = 1; o.location = (0,0,-900); return o
WORDS = [('किराणा स्टोअर्स','#b3221f','#ffe9a8'),('चहा • नाश्ता','#f1c232','#8a1414'),('मेडिकल','#f4f4ee','#0c7a3d'),('स्टेशनरी • झेरॉक्स','#1c4f9c','#ffffff'),('कापड दुकान','#7a1f5c','#ffe7c0'),('भांडी घर','#e8e0cc','#7a2b12'),('मोबाईल दुरुस्ती','#12324a','#7fe0ff'),('सलून','#f3efe2','#b3221f'),('हार्डवेअर • रंग','#c65a16','#fff4d6'),('मिठाई','#8a1538','#ffd35a')]
def board(i, w, h):
    """hand-painted shop board, rain-stained; general words only, no brand"""
    from PIL import ImageFilter, Image
    tx, bg, fg = WORDS[i % 10]
    def dr(d, Fn, im):
        W, H = im.size; d.rectangle((0,0,W,H), fill=bg); d.rectangle((8,8,W-9,H-9), outline=fg, width=5); s = H*.56; f = Fn(s, 'Anek-700.ttf' if os.path.exists(FD+'/Anek-700.ttf') else 'Anek-800.ttf')
        while f.getlength(tx) > W*.88: s *= .94; f = Fn(s, 'Anek-800.ttf')
        d.text((W/2, H*.53), tx, font=f, fill=fg, anchor='mm'); r = np.random.default_rng(i); a = np.array(im).astype(float); g = cv2.GaussianBlur(r.random((H, W)).astype(np.float32), (0,0), 2); g = cv2.resize(g[:max(6, H//24)], (W, H), interpolation=cv2.INTER_CUBIC); g = (g-g.min())/(np.ptp(g)+1e-6); k = (.55+.45*g)[..., None]; yy = np.linspace(1, .78, H)[:, None, None]; a[..., :3] *= k*yy; im.paste(Image.fromarray(a.clip(0, 255).astype(np.uint8)))
    return pic(paint('shopb%d_%d' % (i % 10, int(w*10)), (int(w*150), int(h*150)), dr), w, h, rough=.3, alpha=False, name='shopb')
VEH = []
def water_z(X, Y, t, t0, rings):
    """wakes and rain rings on the flood water (metres)"""
    Z = .022*np.sin(.9*X+.5*Y+1.3*t)*np.sin(.23*Y-.8*t+.3*X)+.012*np.sin(2.1*Y-1.9*t+.7*X); Fo = np.zeros_like(Z)
    for (px, py, vy, hw, L) in VEH:
        sg_ = 1 if vy > 0 else -1; s = (py+vy*(t-t0)+sg_*L/2-Y)*sg_; d = np.abs(X-px); k = min(1.6, .5+abs(vy)*.32); m = (s > -1.4)&(s < 16)&(d < 8)
        if not m.any(): continue
        s_, d_ = s[m], d[m]; arm = d_-hw-.34*np.clip(s_, 0, 99); w = .20+.02*np.clip(s_, 0, 99); z = .085*k*np.exp(-(arm/w)**2)*np.exp(-np.clip(s_, 0, 99)/6)*(s_ > -.1); z += .05*k*np.exp(-((arm+2.4*w)/w)**2)*np.exp(-np.clip(s_, 0, 99)/5)*(s_ > .6); z += .07*k*np.exp(-((s_+.12)/.30)**2)*(d_ < hw+.25); b = s_-L; z += .045*k*np.cos(3.4*b+5*t)*np.exp(-np.clip(b, 0, 99)/4)*(b > 0)*np.exp(-(d_/(hw+.3*np.clip(b, 0, 99)+.1))**4); Z[m] += z; Fo[m] = np.maximum(Fo[m], np.clip(z/(.075*k)-.35, 0, 1)*np.exp(-np.clip(s_, 0, 99)/7))
    x0, y0, st = X[0, 0], Y[0, 0], X[0, 1]-X[0, 0]; H_, W_ = X.shape
    for (rx, ry, rt) in rings:
        u = (t-rt) % .9; r = .05+u*.75; i, j = int((ry-y0)/st), int((rx-x0)/st); q = int(.9/st); a, b_, c, d = max(0, i-q), min(H_, i+q), max(0, j-q), min(W_, j+q)
        if a >= b_ or c >= d: continue
        D_ = np.hypot(X[a:b_, c:d]-rx, Y[a:b_, c:d]-ry); Z[a:b_, c:d] += .014*(1-u/.9)*np.cos((D_-r)*24)*np.exp(-((D_-r)/.09)**2)
    return Z, Fo
def street2(a, b, lvl=.62, bus=True, storm=None):
    bld.WET[0] = 1; storm(1.25, .9); q = np.random.default_rng(8); R, n = [], 0; VEH.clear()
    for s in (-1, 1):
        y = -30
        while y < 330: d = q.uniform(13, 21); w = q.uniform(12, 16); R.append((s*(12.5+w/2), y+d/2, 0, d-.5, w, float(q.choice([13,16.25,19.5,22.75])))); n += 1; y += d+q.choice([.4,.4,3.0])
    near = [building(300+i, W, 13, fl, 3.15, 3.0, st, True, 0, True, .10) for i, (W, fl, st) in enumerate([(15,4,'balc'),(17,5,'flat'),(19,4,'gallery'),(16,6,'balc'),(20,5,'deco'),(14,4,'flat'),(18,6,'gallery'),(16,5,'balc')])]; dm = np.array([(15,4),(17,5),(19,4),(16,6),(20,5),(14,4),(18,6),(16,5)], float); P, S3, A, I = [], [], [], []
    for i, (x, y, _, w, d, h) in enumerate(R): k = (i*3+(x > 0)) % 8; P.append((x, y, 0)); S3.append((w/dm[k,0], d/13, np.clip(h/(3.9+dm[k,1]*3.15), .85, 1.2))); A.append(PI/2 if x < 0 else -PI/2); I.append(k)
    scat3('fbl', near, np.array(P), np.array(S3), np.array(A), np.array(I)); place([(s*q.uniform(36, 90), q.uniform(-20, 330), 0, 16, 16, float(q.choice([22.75,29.25,42,55]))) for s in (-1, 1) for i in range(24)], 0, 5, True, .06, 'fbl2')
    box('gr', (260,420,.1), (0,150,-.05), asphaltm(5, .8), None, 0); [box('fp', (4.4,420,.25), (s*10.4,150,.12), pbrm('concrete_pavement', 3, '#8f8878'), None, .02) for s in (-1, 1)]
    i = 0
    for s in (-1, 1):
        for y in np.arange(-24, 90, 5.4): w = q.uniform(3.0, 4.6); o = board(int(q.integers(0, 10)) if i > 9 else i, 4.2, .95); o.location = (s*10.86, y, 3.62+q.uniform(-.1, .15)); o.rotation_euler = (PI/2+.06, 0, PI/2 if s < 0 else -PI/2); o.scale = (w/4.2, 1, 1); box('bf', (.10,w+.12,1.05), (s*10.95,y,o.location.z), simple('#3a3430', .6, .4, name='bdf'), None, .01); i += 1
        for y in np.arange(-16, 90, 14.5): o = board(int(q.integers(0, 10)), 1.9, .8); z = q.uniform(5.2, 7.4); o.location = (s*9.9, y-.06, z); o.rotation_euler = (PI/2, 0, 0); box('bh', (1.95,.07,.85), (s*9.9,y,z), simple('#3a3430', .6, .4, name='bdf'), None, .01)
        for y in np.arange(-20, 90, 7.7): tarp_ = simple(['#2a5f9e','#7d3a2c','#8a8468','#3b6b52'][int(q.integers(0, 4))], .45, name='taw', bump=.3); box('aw2', (1.7,3.4,.05), (s*10.4,y+2,2.9), tarp_, None, .01, rot=(q.normal(0, .03),s*.26,0))
    # water
    m = sea_nodes(N('floodw'), (a, b), '#4c4030', '#6e5d44', .20, .05, .8); nt = m.node_tree; bs = next(x for x in nt.nodes if x.type == 'BSDF_PRINCIPLED'); at = nt.nodes.new('ShaderNodeAttribute'); at.attribute_name = 'fo'; ns = nt.nodes.new('ShaderNodeTexNoise'); ns.inputs['Scale'].default_value = 5.5; ns.inputs['Detail'].default_value = 8; tc = nt.nodes.new('ShaderNodeTexCoord'); nt.links.new(tc.outputs['Object'], ns.inputs['Vector']); scum = nt.nodes.new('ShaderNodeTexNoise'); scum.inputs['Scale'].default_value = .55; scum.inputs['Detail'].default_value = 9; scum.inputs['Roughness'].default_value = .72; nt.links.new(tc.outputs['Object'], scum.inputs['Vector'])
    def mt(op, x, y): k = nt.nodes.new('ShaderNodeMath'); k.operation = op; k.use_clamp = op in ('SUBTRACT', 'ADD'); [nt.links.new(v, k.inputs[i_]) if hasattr(v, 'links') else setattr(k.inputs[i_], 'default_value', v) for i_, v in ((0, x), (1, y))]; return k.outputs[0]
    fo = mt('MULTIPLY', mt('SUBTRACT', mt('ADD', mt('MULTIPLY', at.outputs['Fac'], .75), mt('MULTIPLY', ns.outputs['Fac'], .5)), .48), 2.0); sm = mt('MULTIPLY', mt('SUBTRACT', scum.outputs['Fac'], .60), 2.4); fac = mt('MAXIMUM', fo, sm); mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; src = bs.inputs['Base Color'].links[0].from_socket; nt.links.new(fac, mx.inputs[0]); nt.links.new(src, mx.inputs[6]); mx.inputs[7].default_value = srgb('#9a8b70'); nt.links.new(mx.outputs[2], bs.inputs['Base Color'])
    st = .09; X, Y = np.meshgrid(np.arange(-12.6, 12.61, st), np.arange(-14, 52, st)); o = gridm('fwn', X, Y, X*0+lvl, m); o['uvok'] = 1; fa = o.data.attributes.new('fo', 'FLOAT', 'POINT'); [mesh('fw', c_, [(0,1,2,3)], m, None, False) for c_ in ([(-120,52,lvl),(120,52,lvl),(120,360,lvl),(-120,360,lvl)], [(-120,-60,lvl),(-12.6,-60,lvl),(-12.6,52,lvl),(-120,52,lvl)], [(12.6,-60,lvl),(120,-60,lvl),(120,52,lvl),(12.6,52,lvl)])]
    rg_ = np.random.default_rng(4); rings = [(rg_.uniform(-12, 12), rg_.uniform(-13, 34), rg_.uniform(0, .9)) for _ in range(1300)]; ed = np.clip(np.minimum((52-Y)/8, (12.6-np.abs(X))/.5), 0, 1); base = np.empty(len(o.data.vertices)*3, np.float32); o.data.vertices.foreach_get('co', base); inv = (np.round((base[1::3]+14)/st).astype(int), np.round((base[0::3]+12.6)/st).astype(int))
    def _fl(scn, *_): t = T0[0]+(scn.frame_current-1)/30; Z, Fo = water_z(X, Y, t, a, rings); v = base.copy(); v[2::3] = lvl+(Z*ed)[inv]; o.data.vertices.foreach_set('co', v); o.data.attributes['fo'].data.foreach_set('value', (Fo*ed)[inv].astype(np.float32).ravel()); o.data.update()
    H_ = bpy.app.handlers.frame_change_pre; [H_.remove(h) for h in list(H_) if h.__name__ == '_fl']; H_.append(_fl)
    TP = traffic_protos(1.0); yy = [6,15,24,34,45,56,68,80,95,110,128]; P, H, I = [], [], []
    for i, y in enumerate(yy): P.append((-2.6-(i % 2)*3.3, y, .02)); H.append(PI/2); I.append([1,2,0,5,1,4,3,2,6,1,0][i]); P.append((2.6+(i % 2)*3.3, y+5, .02)); H.append(-PI/2); I.append([2,3,1,0,2,7,1,5,2,4,1][i])
    P, H, I = np.array(P, float), np.array(H), np.array(I); dv = np.stack([H*0, np.sin(H)*1.2*(b-a), H*0], 1); movers('cars', TP, P, P+dv, H, I, a, b); VEH.extend([(p[0], p[1], 1.2*math.sin(h), .86, 4.1) for p, h in zip(P, H) if p[1] < 55])
    if bus: movers('busx', [TP[8]], np.array([(3.2,41.0,.02)]), np.array([(3.2,41-3.6*(b-a),.02)]), np.array([-PI/2]), np.array([0]), a, b); VEH.append((3.2, 41.0, -3.6, 1.3, 11.0))
    T = [tree_nat(40+i, 8.6, 17000, .125, leaf2(*(('#1c4a16','#4f8a2c'),('#2c5a1c','#7a9a3a'),('#173f16','#3f7a2a'))[i % 3], 31+i)) for i in range(5)]; y = np.arange(4, 250, 13.0); scatter('tr', T, np.r_[np.c_[y*0-9.6+q.normal(0, .3, len(y)), y+q.normal(0, 1.5, len(y)), y*0], np.c_[y*0+9.6, y+6+q.normal(0, 1.5, len(y)), y*0]], q.uniform(.72, 1.05, 2*len(y)), R=q.uniform(0, 6.28, 2*len(y)), idx=q.integers(0, 5, 2*len(y))); y = np.arange(24, 260, 30.0); scatter('lp', [lamp_post(1.0)], np.c_[y*0, y, y*0], np.ones(len(y)), R=np.zeros(len(y))+PI/2)
    box('md', (.9,420,.7), (0,150,.35), pbrm('damaged_plaster', 2.2, '#b9b09a', 1, .5, .02, .4, 1.0, rough=.35), None, .05)
    wm_ = simple('#101010', .6, name='wire'); [tube('wr', [(-12.4,y0,z0),(-4,y0+1,z0-.9),(4,y0+3,z0-1.0),(12.4,y0+5,z1)], r_, wm_, None, 2) for y0, z0, z1, r_ in [(u+q.uniform(-2, 2), q.uniform(8, 11), q.uniform(8.5, 11), q.choice([.012,.018,.03])) for u in np.repeat(np.arange(12, 130, 11), 3)]]
    for s in (-1, 1):
        for k in range(5): ys = np.arange(-20, 130, 15.0); z = 6.6+k*.16+q.uniform(-.05, .05); tube('wl', [pt for y in ys for pt in ((s*(11.9+.05*k), y, z), (s*(11.9+.05*k), y+7.5, z-.34-.05*k))], .014, wm_, None, 2)
        scatter('pole', [box('pl', (.16,.16,8.6), (0,0,-900), simple('#77726a', .7, name='pole', bump=.3), None, .03)], np.array([(s*11.9, y, 4.2) for y in np.arange(-20, 130, 15.0)]), np.ones(10))
    # things floating by, all drifting the same way
    lf = mesh('leaf1', [(-.06,0,0),(0,-.028,.006),(.06,0,0),(0,.028,.006)], [(0,1,2,3)], leafmat('#5a6a24', '#9a7a34', 44), None, False); lf.location = (0,0,-900); ct = box('ct', (.34,.24,.10), (0,0,-900), simple('#a07a4c', .8, name='card', bump=.2), None, .01); bt = tube('bt', [(-.12,0,0),(.06,0,0),(.12,0,0)], .034, simple('#bfe0dc', .12, name='btl'), None, 2); bt.location = (0,0,-900); fo_ = box('pfoam', (.22,.16,.05), (0,0,-900), simple('#e8e6de', .6, name='thermo'), None, .02); slp = box('slip', (.27,.10,.03), (0,0,-900), simple('#2456a8', .5, name='slip'), None, .03)
    def drift(nm, pr, k, sz, dz): x, y = q.uniform(-10.5, 10.5, k), q.uniform(-10, 45, k)+0; cl = q.random(k) < .6; cx, cy = q.uniform(-9, 9, 14), q.uniform(-8, 35, 14); j = q.integers(0, 14, k); x = np.where(cl, cx[j]+q.normal(0, .55, k), x); y = np.where(cl, cy[j]+q.normal(0, .9, k), y); k_ = np.abs(x) > .7; P0 = np.c_[x, y, x*0+lvl+dz][k_]; S_ = q.uniform(.7, 1.4, k_.sum())*sz; o_ = scatter(nm, pr, P0, S_, R=q.uniform(0, 6.28, k_.sum()), idx=q.integers(0, len(pr), k_.sum())); keys(o_, 'location', [(a, (0,0,0)), (b, (.10*(b-a), -.28*(b-a), 0))]); linear(o_)
    drift('dl', [lf], 1500, 1.0, .03); drift('dd', [ct, fo_, slp, bt], 46, 1.0, .03)
    try: drift('db', [phm('trashbag', .2)], 5, .8, -.12)
    except Exception as e: print('no bag', e)
    bld.WET[0] = 0
