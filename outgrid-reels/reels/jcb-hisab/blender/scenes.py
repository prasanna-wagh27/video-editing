"""19 shots of the jcb-hisab reel. usage: python3 scenes.py <shot> still <out.png> <sec,sec..> [w h spp] | python3 scenes.py <shot> render <outdir> [w h spp] [f0 f1]
Times are absolute voiceover seconds; every 2nd frame is rendered (interp.py rebuilds the ones in between)."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *; import lib, env, jcb, people, time
CUTS = dict(s01=(0,3.28), s02=(3.28,6.15), s03=(6.15,10.24), s04=(10.24,15.25), s05=(15.25,18.16), s06=(18.16,20.78), s07=(20.78,23.66), s08=(23.66,26.03), s09=(26.03,31.1), s10=(31.1,34.58), s11=(34.58,37.2), s12=(37.2,40.78), s13=(40.78,45.14), s14=(45.14,48.66), s15=(48.66,52.67), s16=(52.67,55.02), s17=(55.02,58.4), s18=(58.4,61.04), s19=(61.04,67.7))
T0 = 0
def F(t): return (t-T0)*30+1
PI = math.pi
SG = '#ffd9a8'
# ------------------------------------------------------------------ shared sets
def site(trench=None, wet=0, tip=True, far=True, tint='#d9b48e', haze='#d9bfa6', base='#66713f', houses=True, cane=True, k0=.40, seed=0, pl=True, grass=True):
    h = env.ground(trench=trench, wet=wet, tint=tint, seed=seed); env.hills(haze=haze, base=base, k0=k0)
    env.treeline(26, 58, 20, avoid=lambda p: 6 < p[0] < 26 and p[1] < 30); env.treeline(-60, -30, 14); env.treeline(-30, 30, 8, x=(38, 62)); env.treeline(-30, 30, 10, x=(-62, -30), avoid=lambda p: False)
    if cane: env.cane_field(9, 25, 12, 21)
    if houses: env.house((-13,17,0), .3); env.house((-23,21,0), -.2, '#7fa7a0', roof='slab')
    env.poles([(-44,8),(-12,25),(18,30),(50,33)])
    env.rocks(110, (-14,14,-12,14), h, avoid=lambda p: math.hypot(p[0], p[1]) < 3.2)
    if grass: env.tufts(300, (-22,22,-18,24), h, avoid=lambda p: math.hypot(p[0], p[1]*1.1) < 10.5)
    if pl: env.pile((-3.9,4.2,0), 2.4, 1.5)
    if tip: env.tipper((-1.0,9.2,0), .12)
    return h
def bucket_soil(r):
    m = env.soil_mat(0, 0); v, f = env._rock(3, 3, .5); o = mesh('bs', np.array(v)*[.30, .27, .30]+[.12, 0, -.12], f, m, r['bbucket']); o['s0'] = 1.0
    out = [o]
    for i, c in enumerate(env.clods(r['bbucket'], 12, (.08, .12, .1), (.04, .09), m)): c.location = (-.12-.05*(i % 3), env.rng.uniform(-.2, .2), -.12+env.rng.uniform(-.22, .22)); c['s0'] = c.scale[0]; out.append(c)
    return out
def falling(r, f, n=70, ground=.4, seed=0):
    """soil clods dropping out of the backhoe bucket after frame f"""
    s = C.scene; s.frame_set(int(f)); C.view_layer.update(); p0 = r['bbucket'].matrix_world @ Vector((.05, 0, -.2)); m = env.soil_mat(0, 0); R = np.random.default_rng(seed)
    o0 = env.clods(None, n, (0, 0, 0), (.025, .10), m)
    for o in o0:
        d = R.uniform(0, 12); p = p0+Vector(R.normal(0, [.16, .20, .06])); v = Vector(R.normal(0, [.35, .35, .1])); sc = o.scale[0]
        o.scale = (0, 0, 0); o.keyframe_insert('scale', frame=f+d-1); o.scale = (sc,)*3; o.keyframe_insert('scale', frame=f+d); rx = R.uniform(-6, 6, 3); land = R.uniform(ground*.3, ground*1.2)
        for q in range(0, 34, 2):
            t = q/30; z = max(land, p.z+v.z*t-4.9*t*t); o.location = (p.x+v.x*t, p.y+v.y*t, z); o.rotation_euler = [a*t for a in rx]; o.keyframe_insert('location', frame=f+d+q); o.keyframe_insert('rotation_euler', frame=f+d+q)
            if z <= land: break
        linear(o)
def garland(pts, parent=None, r=.045, sag=0, two=True):
    """marigold string through points"""
    a = simple('#f07c0a', .8, name='mgo', bump=.6); b = simple('#f7b90c', .8, name='mgy', bump=.6); P = [Vector(p) for p in pts]; L = [0]
    for i in range(1, len(P)): L.append(L[-1]+(P[i]-P[i-1]).length)
    n = int(L[-1]/(r*1.45)); k = ('fl', r)
    if k not in MESHC or MESHC[k][0].name not in D().meshes:
        ms = []
        for m in (a, b):
            bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=3, radius=r)
            for v in bm.verts: v.co *= 1+.22*noise.noise(v.co*(1.1/r))+.10*noise.noise(v.co*(4/r)); v.co.z *= .8
            me = D().meshes.new('fl'); bm.to_mesh(me); bm.free(); me.materials.append(m); me.polygons.foreach_set('use_smooth', [True]*len(me.polygons)); ms.append(me)
        MESHC[k] = ms
    for i in range(n+1):
        s = L[-1]*i/n; j = max(1, next((q for q in range(len(L)) if L[q] >= s-1e-6), len(L)-1)); t = (s-L[j-1])/max(1e-6, L[j]-L[j-1]); o = link(D().objects.new('fl', MESHC[k][(i//5) % 2 if two else 0]), parent); o.location = P[j-1].lerp(P[j], t); o.rotation_euler = env.rng.uniform(0, 6, 3)
def catenary(a, b, sag, n=16): a, b = Vector(a), Vector(b); return [a.lerp(b, t)-Vector((0, 0, sag*4*t*(1-t))) for t in np.linspace(0, 1, n)]
def dress(r):
    """pooja garlands on a new machine"""
    B = r['body']
    garland(catenary((2.80,-.46,1.50), (2.80,.46,1.50), .30), B, .05); garland(catenary((.90,-.70,2.62), (.90,.70,2.62), .34, 20), B, .05)
    for y in (-.70,.70): garland([(.92,y,2.62),(.93,y,2.0)], B, .05)
    garland(catenary((2.76,-.40,1.47), (.95,-.42,1.72), .04), B, .042); garland(catenary((2.76,.40,1.47), (.95,.42,1.72), .04), B, .042)
    label('卐' if False else 'श्री', .16, (2.10,0,1.605), (-.11,0,PI/2), '#b3170f', B, rough=.8)
def to_bone(o, arm, bone, f):
    """glue an object to a bone, keeping its current world placement at frame f"""
    C.scene.frame_set(int(f)); C.view_layer.update(); mw = o.matrix_world.copy(); o.parent = arm; o.parent_type = 'BONE'; o.parent_bone = bone; C.view_layer.update(); o.matrix_world = mw; C.view_layer.update()
def topi(arm, objs, yaw, f):
    """Gandhi topi sized to the avatar's head"""
    C.scene.frame_set(int(f)); C.view_layer.update(); dg = C.evaluated_depsgraph_get(); me = next(o for o in objs if o.type == 'MESH' and not o.hide_render); ev = me.evaluated_get(dg); m = ev.to_mesh(); v = np.empty(len(m.vertices)*3, np.float32); m.vertices.foreach_get('co', v); mw = np.array(me.matrix_world); v = v.reshape(-1, 3) @ mw[:3, :3].T + mw[:3, 3]; ev.to_mesh_clear()
    top = v[:, 2].max(); h = v[v[:, 2] > top-.075]; c = (h[:, :2].max(0)+h[:, :2].min(0))/2; n = 40; V, F_ = [], []
    for z, a, b, sq in ((-.072,.084,.106,1),(-.03,.084,.108,1),(.012,.066,.104,1),(.040,.026,.092,1),(.046,.004,.084,1)):
        for i in range(n): t = 2*PI*i/n; V.append((a*math.cos(t), b*math.sin(t), z+.012*math.sin(t)*-1*(z > -.05)))
    for k in range(4):
        for i in range(n): F_.append((k*n+i, k*n+(i+1) % n, k*n+n+(i+1) % n, k*n+n+i))
    F_.append(tuple(range(4*n, 5*n))); o = mesh('topi', V, F_, simple('#f6f4ec', .9, name='topi'), None, True, loc=(c[0], c[1], top), rot=(0,0,yaw), angle=60); to_bone(o, arm, 'Bip01 Head', f); return o
def fly(o, pts, f0, f1, spin=(2,3,1), hide=True, scale=None):
    """object along a quadratic path"""
    a, b, c = [Vector(p) for p in pts]; n = 10; s0 = o.scale[0]
    for i in range(n+1):
        t = i/n; u = t*t*(3-2*t); p = a*(1-u)**2+b*2*u*(1-u)+c*u*u; o.location = p; o.rotation_euler = [x*u*2 for x in spin]; f = f0+(f1-f0)*t; o.keyframe_insert('location', frame=f); o.keyframe_insert('rotation_euler', frame=f)
    linear(o)
    if hide:
        for f, s in ((f0-1, 0), (f0, s0), (f1-3, s0), (f1, .001)): o.scale = (s,)*3; o.keyframe_insert('scale', frame=f)
def popin(o, f, d=7, s=1.0):
    for ff, v in ((f-1, 0), (f, .001), (f+d*.6, 1.08*s), (f+d, s)): o.scale = (v,)*3; o.keyframe_insert('scale', frame=ff)
def bokeh_site(sun=(12, 235), jx=(1.5, 9, 0), rot=.5, dust=.5, tint=None, clouds=.4, wet=0, trees=True, exposure=None):
    """light background for table-top shots"""
    m = env.soil_mat(wet, .85); mesh('g', [(-80,-80,-.80),(80,-80,-.80),(80,80,-.80),(-80,80,-.80)], [(0,1,2,3)], m, smooth=False)
    e = empty('bg', (0,0,-.8)); env.hills(haze='#d9bfa6', base='#66713f'); 
    if trees:
        for p, h in (((-6,17,-.8),7),((-11,24,-.8),9),((9,22,-.8),8),((15,30,-.8),10),((2,34,-.8),9)): env.tree('mango1' if h % 2 else 'neem1', p, h)
    r = jcb.build(dust=dust); r['root'].location = (jx[0], jx[1], -.8+jx[2]); r['root'].rotation_euler[2] = rot; return r
def board(loc=(0,.42,.34), w=.62, h=.50, rot=(math.radians(76),0,0), lines=(), title='हिशोब', size=.052):
    """chalk slate leaning at the back of the table. lines = [(y, text, colour, t_seconds, align)]"""
    e = empty('board', loc, None, rot); wd = textured('wood-color.jpg', 'wood-normal.jpg', 2.5, .5, '#a56a38', .9); sl = mat('slate', lambda: (lambda n: (n.p(Base_Color=n.mix(n.ramp(n.noise(7, 6, .7, n.coord('Object')), .45, .8), srgb('#1f2624'), srgb('#4a5350')), Roughness=.85), n.m)[1])(N('slate')))
    box('sl', (w,h,.010), (0,0,0), sl, e, .002)
    for a in ((w+.05,.035,.026,0,h/2),(w+.05,.035,.026,0,-h/2),(.035,h+.05,.026,w/2,0),(.035,h+.05,.026,-w/2,0)): box('fr', a[:3], (a[3],a[4],0), wd, e, .006)
    if title: label(title, .044, (0,h/2-.052,.0065), (0,0,0), '#ffd27a', e, 'Anek-600.ttf', rough=.95)
    for y, s, c, t, al in lines:
        o = label(s, size, ({'LEFT': -w/2+.05, 'RIGHT': w/2-.05}.get(al, 0), y, .0066), (0,0,0), c, e, 'Anek-600.ttf', al, rough=.95)
        if t is not None: popin(o, F(t), 6)
    return e
def chalk_rule(e, y, w, t=None):
    o = box('rule', (w,.004,.001), (0,y,.0066), simple('#e8e6dc', .95), e, 0); 
    if t is not None: popin(o, F(t), 6)
    return o
def smoke_tex():
    from PIL import Image
    p = os.path.join(AS, 'tex', 'puff.png')
    if not os.path.exists(p):
        n = 384; y, x = np.mgrid[0:n, 0:n]/n*2-1; r = np.hypot(x, y)*(1+.55*(env.fbm(x*3+5, y*3+5, 1, 5, 2)-.5)); a = np.clip(1-r, 0, 1)**1.1*(.35+1.1*env.fbm(x*4, y*4, 1, 6, 7)); g = 150+100*env.fbm(x*4+.3, y*4-.4, 1, 6, 7); Image.fromarray(np.dstack([g, g, g, np.clip(a, 0, 1)*255]).astype(np.uint8), 'RGBA').save(p)
    return p
def puffs(P, cam, f0, f1, n=16, rise=1.6, drift=(-.5,.2), s=(.10,.85), op=.55, col='#4b4640', life=38):
    for i in range(n):
        ma = N('puff%d' % i); t = ma.tex(smoke_tex(), ma.coord('UV')); ma.p(Base_Color=srgb(col), Roughness=1, Specular_IOR_Level=0); v = ma.add('Value'); ma.p(Alpha=ma.math('MULTIPLY', t.outputs[1], v.outputs[0]))
        o = mesh('pf', [(-1,-1,0),(1,-1,0),(1,1,0),(-1,1,0)], [(0,1,2,3)], ma.m, None, False, uv=[(0,0),(1,0),(1,1),(0,1)]); c = o.constraints.new('COPY_ROTATION'); c.target = cam; o.visible_shadow = False
        b = f0+(f1-f0+life)*i/n-life; r0 = env.rng.uniform(0, 6); dx = env.rng.normal(0, .10, 3)
        for q in range(0, 6):
            t = q/5; o.location = Vector(P)+Vector((drift[0]*t*t+dx[0]*t, drift[1]*t*t+dx[1]*t, rise*t**.8)); k = s[0]+(s[1]-s[0])*t**.75; o.scale = (k*(1 if i % 2 else -1), k, k); o.keyframe_insert('location', frame=b+life*t); o.keyframe_insert('scale', frame=b+life*t); v.outputs[0].default_value = op*(min(1, t*6+.25)*(1-t)**1.3 if t < 1 else 0); v.outputs[0].keyframe_insert('default_value', frame=b+life*t)
        for ff, hh in ((b-60, True), (b, False), (b+life, True)): o.hide_render = hh; o.keyframe_insert('hide_render', frame=ff)
        linear(o)
def operator_seat(r, clip='m_sit_chair_idle_neutral_01'):
    e, a, o = people.person('operator', clip, (0,0,0), 0); e.parent = r['body']; e.location = (-.10,0,.955); e.rotation_euler = (0,0,PI/2); return e
# ------------------------------------------------------------------ shots
def s01(a, b):
    site(trench=(-5.7,-3.2,-.62,.62,1.05)); r = jcb.build(dust=.6); jcb.pose(r, **{k: v for k, v in jcb.DIG.items()}); parts = bucket_soil(r)
    r['root'].rotation_euler[2] = 0; mk = jcb.dig(r, F(-.55), .95, -58, parts); falling(r, mk['dump'], 90, 1.2)
    sky(11, 238, .10, dust=2.2, clouds=.55, sun_strength=5.2); operator_seat(r)
    cam = camera([(F(a), (-7.9,-4.1,.95), (-2.7,.35,1.22)), (F(b), (-7.0,-4.9,1.25), (-2.5,.7,1.45))], 31, 5.0, 5.4)
    puffs((-1.44+2.88,-.28,2.45), cam, F(a), F(b), 10, 1.3, (-.5,.3), (.08,.5), .28)
def s02(a, b):
    site(tip=False); r = jcb.build(dust=.6); r['root'].location = (.6,3.4,0); r['root'].rotation_euler[2] = -2.35
    e, arm, o = people.person('sachin', 'm_gestic_thoughtful_01', (0,0,0), 0, F(a), 26); sky(13, 228, .10, dust=2.0, clouds=.5, sun_strength=5)
    light('AREA', (-1.6,-2.6,2.4), 60, '#ffe2bd', 1.6, (0,0,1.4))
    camera([(F(a), (.42,-2.75,1.46), (.02,0,1.40)), (F(b), (.16,-1.90,1.54), (.0,0,1.50))], 40, 2.4, 2.2)
def s03(a, b):
    site(tip=False, houses=False, pl=False); env.house((-1.2,6.6,0), 0, '#e0a45f', 9, 5, 3.2, '#2a6d8f'); r = jcb.build(dust=.03, plate='NEW JCB 3DX'); r['root'].rotation_euler[2] = -PI/2+.42; r['root'].location = (.4,1.8,0); jcb.pose(r, arm=0, bucket=8); dress(r)
    e, arm, o = people.person('sachin', 'm_idle_neutral_03', (-1.28,-1.55,0), .12, F(a), 10); sky(32, 215, .10, dust=1.2, clouds=.55, sun_strength=4.6)
    garland(catenary((-3.6,4.0,3.0), (-.0,4.0,3.0), .35), None, .055); garland(catenary((0,4.0,3.0), (3.0,4.0,3.0), .35), None, .055)
    camera([(F(a), (-2.5,-6.6,1.05), (-.15,0,1.32)), (F(b), (.5,-6.3,1.45), (-.05,0,1.30))], 31, 5.6, 6.2)
def s04(a, b):
    site(trench=(-7.2,-3.0,-.7,.7,1.2), tip=False); env.tipper((-7.0,8.6,0), .35); r = jcb.build(dust=.7); jcb.pose(r, **jcb.DIG); parts = bucket_soil(r); operator_seat(r); k = .40; n = 0; t = a-.1
    while t < b: jcb.dig(r, F(t), k, -60, parts); t += 4*k
    p = env.pile((-3.6,3.6,0), 3.0, 2.3, 8); key(p, 'scale', [(F(a), (.55,.55,.30)), (F(b), (1.05,1.05,1.05))])
    so = sky(24, 180, .10, dust=1.4, clouds=.6, sun_strength=4.5)
    for i in range(13):   # two compressed days: the sun sweeps east -> west
        u = i/12*2; d = u % 1.0 if u < 2 else 1; az = math.radians(100+165*d); el = math.radians(10+45*math.sin(PI*(.04+.92*d))); v = Vector((math.sin(az)*math.cos(el), math.cos(az)*math.cos(el), math.sin(el))); so.rotation_euler = v.to_track_quat('Z', 'Y').to_euler('XYZ', so.rotation_euler); so.keyframe_insert('rotation_euler', frame=F(a+(b-a)*i/12))
    camera([(F(a), (-11.6,-7.6,5.6), (-2.3,.9,.75)), (F(b), (-8.0,-10.6,7.0), (-2.1,.9,.75))], 33)
def s05(a, b):
    site(tip=False, pl=False); r = jcb.build(dust=.05); r['root'].location = (.95,7.0,0); r['root'].rotation_euler[2] = -PI/2-.42; dress(r); jcb.pose(r, arm=0, bucket=10)
    e, arm, o = people.person('sachin', 'm_idle_neutral_01', (0,.35,0), 0, F(a), 20); 
    ring = [( .125, .36, 1.50),(.135,.27,1.44),(.125,.205,1.32),(.085,.175,1.16),(.0,.165,1.06),(-.085,.175,1.16),(-.125,.205,1.32),(-.135,.27,1.44),(-.125,.36,1.50)]; g = empty('ng'); garland(ring, g, .026); to_bone(g, arm, 'Bip01 Spine2', F(a))
    P = [('kaka','m_claphands_01',(-.70,.02,0),.62,62),('v14','m_claphands_01',(.72,.0,0),-.62,40),('v17','m_cheer_01',(-.40,1.15,0),.2,30),('v07','m_cheer_03',(.46,1.2,0),-.2,12)]
    for w, c, p, ro, off in P:
        _, ar, ob = people.person(w, c, p, ro, F(a), off)
        if w == 'v14': topi(ar, ob, ro, F(a))
    sky(16, 222, .10, dust=1.8, clouds=.5, sun_strength=5); light('AREA', (-2.5,-3.2,2.8), 90, '#ffe2bd', 2, (0,0,1.2))
    camera([(F(a), (-.55,-4.1,1.40), (0,.4,1.24)), (F(b), (.40,-3.35,1.50), (0,.4,1.32))], 35, 4, 4.1)
def s06(a, b):
    site(tip=False, houses=False); r = jcb.build(dust=.6); jcb.pose(r, **jcb.TRAVEL); operator_seat(r); sky(9, 240, .10, dust=2.4, clouds=.6, sun_strength=5.5)
    B = r['body']   # engine shake
    for f in range(int(F(a)), int(F(b))+2, 2): B.location = (env.rng.normal(0, .0022), env.rng.normal(0, .003), env.rng.normal(0, .003)); B.keyframe_insert('location', frame=f)
    cam = camera([(F(a), (4.5,-3.5,2.15), (1.25,-.15,2.30)), (F(b), (4.1,-3.0,2.45), (1.2,-.15,2.62))], 42, 3.2, 4.2); P = (1.44,-.28,2.44); puffs(P, cam, F(a), F(b), 30, 1.7, (-.7,.35), (.07,.62), .62, '#3a3733', 34)
    for i in range(16):
        o = env.note_sheet(None, .5); o.scale = (2.5,)*3; f = F(18.75)+i*3.2; q = env.rng.normal(0, 1, 3); fly(o, [P, (1.3+q[0]*.25,-.4+q[1]*.25,3.2), (.9+q[0]*.9,-1.0+q[1]*.8,3.9+q[2]*.35)], f, f+30, tuple(env.rng.uniform(-3, 3, 3)))
def s07(a, b):
    con = textured('plaster-color.jpg', 'plaster-normal.jpg', .35, .75, '#b8b2a6', .9, 'FLAT', vary=.5); mesh('fc', [(-30,-30,0),(30,-30,0),(30,30,0),(-30,30,0)], [(0,1,2,3)], con, smooth=False)
    env.hills(haze='#cdbfae'); env.treeline(24, 46, 16)
    e, tx = env.pump((-.50,.55,0), .12); box('isl', (3.2,1.1,.16), (-.5,.6,.0), simple('#e9c21a', .6), None, .03)
    label('₹९८.०० / लिटर', .085, (0,-.264,.80), (PI/2,0,0), '#123a7a', e, bg='#ffe9a8'); box('pnl', (.70,.012,.50), (0,-.262,.42), simple('#e2e0d8', .35), e, .006); box('pnl2', (.70,.012,.03), (0,-.264,.93), simple('#d2271e', .3), e, .003)
    for x in (-2.9, 3.6): cyl('cp', (x,2.2,0), (x,2.2,4.4), .16, simple('#e8e8e4', .4), None, 28)
    box('can', (9,6,.5), (.4,2.0,4.6), simple('#e8e8e4', .5), None, .03); box('cans', (9.05,6.05,.18), (.4,2.0,4.55), simple('#cf241b', .4), None, .02)
    for x in (-1.6,1.8): box('lt', (1.4,.4,.04), (x,1.0,4.33), emis('#fff4dc', 9), None, 0)
    c = env.fuel_can((.24,.16,.08), -.25); c.scale = (1.55,)*3; nz = env.nozzle(None, (.325,.14,.62), (0,.15,.2)); nz.scale = (1.35,)*3; tube('hose', [(.46,.15,.88),(.66,.22,.96),(.62,.45,.55),(.30,.62,.35),(.02,.60,.9),(-.06,.55,1.15)], .018, simple('#0d0d0e', .5), None, 4)
    r = jcb.build(dust=.6); r['root'].location = (2.6,5.2,0); r['root'].rotation_euler[2] = -2.2; sky(18, 225, .10, dust=1.6, clouds=.5, sun_strength=4.5)
    lv = box('lv', (.285,.196,.36), (0,0,0), mat('dsl', lambda: (lambda n: (n.p(Base_Color=srgb('#e0a030'), Roughness=.25, Emission_Color=srgb('#8a5a10'), Emission_Strength=.15), n.m)[1])(N('dsl'))), None, .03); lv.hide_render = True
    def upd(s, *_):
        u = max(0, min(1, (s.frame_current-F(a+.25))/(F(22.95)-F(a+.25)))); L = 5*u; tx[1].data.body = f'{L:.2f}'; tx[0].data.body = f'{L*98:.0f}'
    bpy.app.handlers.frame_change_pre.append(upd)
    camera([(F(a), (.95,-3.0,1.10), (-.02,.3,.98)), (F(b), (.42,-2.55,1.35), (-.06,.3,1.04))], 36, 4, 2.9)
def s08(a, b):
    site(tip=False, houses=False, pl=False); r = jcb.build(dust=.85); jcb.pose(r, **jcb.TRAVEL); r['root'].rotation_euler[2] = 0; sky(17, 205, .10, dust=1.8, clouds=.4, sun_strength=5)
    ST = simple('#a5a8ab', .28, 1.0, name='tool', bump=.1); RD = simple('#b8241a', .4, name='redt', coat=.3)
    # spare tyre, toolbox, spanners, grease bucket, oil can beside the wheel
    y = -2.0; sp = jcb.tyre('sp', .46, .27, .23, 18, None, (1.62,-1.78,.17), dusty('#141414', .85, .9, coat=0, top=1.6, name='rub'), dusty('#d9d6cc', .42, .6, coat=.1, name='rim'), ST, False, 1); sp.rotation_euler = (PI/2+.0,0,0)
    tb = empty('tb', (.62,-1.92,0), None, (0,0,.25)); box('tbx', (.46,.22,.16), (0,0,.09), RD, tb, .012); box('tbl', (.47,.23,.02), (0,.14,.27), RD, tb, .006, rot=(1.25,0,0)); 
    for i in range(6): cyl('sk', (-.18+i*.07,-.04,.14), (-.18+i*.07,-.04,.20), .02+.002*i, ST, tb, 14, .002)
    def spanner(p, rz, L=.30):
        e = empty('spn', p, None, (0,0,rz)); box('h', (L,.022,.008), (0,0,.004), ST, e, .003); revolve('rg', [(.014,.0),(.026,.0),(.026,.011),(.014,.011),(.014,.0)], ST, e, 20, (L/2+.018,0,0), axis='Z')
        for s in (1,-1): box('jw', (.040,.014,.009), (-L/2-.012,s*.017,.0045), ST, e, .003, rot=(0,0,s*.3))
    spanner((.10,-1.78,.03), .5); spanner((.28,-2.05,.03), 1.0, .24); spanner((.95,-2.22,.03), -.2, .26)
    gb = empty('gb', (-.42,-1.75,0)); revolve('bk', [(.001,.0),(.105,.0),(.13,.26),(.137,.262),(.137,.27),(.122,.27),(.10,.21),(.001,.21)], simple('#2459a8', .4, coat=.3), gb, 32, axis='Z'); revolve('gr', [(.001,.235),(.05,.228),(.112,.212)], simple('#c78a1c', .25), gb, 28, axis='Z'); tube('hd', [(-.132,0,.25),(-.12,0,.36),(0,0,.43),(.12,0,.36),(.132,0,.25)], .004, ST, gb, 2)
    camera([(F(a), (-1.35,-4.0,.62), (.1,-.9,.66)), (F(b), (1.15,-3.75,.86), (.42,-.9,.62))], 34, 3.5, 3.0)
def _table(lines, sun=(12, 232), title='हिशोब', jr=.5, bw=.66, bh=.52, sz=.052):
    r = bokeh_site(jx=(1.6,7.5,0), rot=-2.3); env.table(1.7, 1.05); sky(*sun, .10, dust=2.0, clouds=.5, sun_strength=4.8); e = board((0,.36,.30), bw, bh, lines=lines, title=title, size=sz); light('AREA', (-1.1,-1.3,1.5), 16, '#ffe6c4', 1.0, (0,.1,.1)); return e
def s09(a, b):
    W, Yl, R, G = '#eeece2', '#ffd27a', '#ff9d8a', '#a8f0b4'
    e = _table([(.115,'भाडं',W,a-1,'LEFT'),(.115,'₹१,२००',W,a-1,'RIGHT'),(.045,'डिझेल',W,a-1,'LEFT'),(.045,'− ₹४९०',R,a-1,'RIGHT'),(-.025,'मेंटेनन्स',W,a-1,'LEFT'),(-.025,'− ₹१००',R,a-1,'RIGHT'),(-.115,'तासाला',Yl,26.5,'LEFT'),(-.115,'₹६१०',Yl,26.95,'RIGHT'),(-.195,'× २०० तास',G,28.45,'LEFT'),(-.195,'₹१,२२,०००',G,29.2,'RIGHT')]); chalk_rule(e, -.066, .56)
    B = env.stack((-.02,-.14,0), 12, (3,1), .06, None, 1.0)
    for i, o in enumerate(B):   # bundles land one after another
        z = o.location[2]; f = F(29.1)+i*3.1; o.location[2] = z+.55; o.keyframe_insert('location', index=2, frame=f); o.location[2] = z-.002; o.keyframe_insert('location', index=2, frame=f+7); o.location[2] = z; o.keyframe_insert('location', index=2, frame=f+9); s = 1
        for ff, v in ((f-1, 0), (f, 1)): o.scale = (v,)*3; o.keyframe_insert('scale', frame=ff)
    camera([(F(a), (.16,-1.05,.42), (0,.32,.33)), (F(28.2), (.10,-1.0,.44), (0,.32,.31)), (F(29.4), (-.10,-1.22,.52), (0,.12,.19)), (F(b), (-.22,-1.20,.50), (0,.12,.18))], 40, 5.6, 1.25)
def s10(a, b):
    site(tip=False); r = jcb.build(dust=.6); r['root'].location = (.35,1.75,0); r['root'].rotation_euler[2] = PI+.12; e, arm, o = people.person('operator', 'm_gestic_listen_accept_01', (0,0,0), .05, F(a), 0); sky(14, 226, .10, dust=1.9, clouds=.5, sun_strength=5); light('AREA', (-1.6,-2.6,2.4), 55, '#ffe2bd', 1.6, (0,0,1.3))
    for i in range(6):
        o = env.bundle((0,0,0), 0, None, 1.0); f = F(33.35)+i*4; fly(o, [(-.75+.1*i,-1.6,.75), (-.3,-1.0,1.65), (.16,-.16,1.02)], f, f+20, (.5,.8,2.5))
    camera([(F(a), (-.75,-3.3,1.30), (.05,0,1.22)), (F(b), (-.28,-2.45,1.42), (.03,0,1.30))], 38, 2.8, 2.8)
def paper(title, body, w=.42, h=.56, stamp=None):
    """printed document texture"""
    from PIL import Image, ImageDraw, ImageFont
    import hashlib
    p = os.path.join(AS, 'labels', 'doc_'+hashlib.md5(repr((title, body)).encode()).hexdigest()[:10]+'.png'); os.makedirs(os.path.dirname(p), exist_ok=True); W, H = 1080, 1440; im = Image.new('RGB', (W, H), '#f6f2e6'); d = ImageDraw.Draw(im); Ft = lambda s, wt=600: ImageFont.truetype(os.path.join(AS, 'fonts', f'Anek-{wt}.ttf'), s)
    d.rectangle([40, 40, W-41, H-41], outline='#1d4f86', width=5); d.rectangle([54, 54, W-55, H-55], outline='#1d4f86', width=2); d.rectangle([54, 54, W-55, 250], fill='#1d4f86'); d.text((W/2, 155), title, font=Ft(96, 700), fill='#ffffff', anchor='mm')
    y = 330
    for l, v in body: d.text((110, y), l, font=Ft(50, 500), fill='#4b4a45', anchor='lm'); d.text((W-110, y), v, font=Ft(54, 700), fill='#16181a', anchor='rm'); d.line([110, y+48, W-110, y+48], fill='#c9c3b0', width=2); y += 108
    r = np.random.default_rng(2)
    while y < 1210: d.rounded_rectangle([110, y, 110+int(r.uniform(560, 850)), y+13], 6, fill='#cfc9b8'); y += 38
    im.save(p); return p
def s11(a, b):
    bokeh_site(jx=(2.2,8,0), rot=-2.2, trees=True); env.table(1.7, 1.2); sky(30, 236, .10, dust=1.5, clouds=.4, sun_strength=4.2)
    pt = env.textured('wood-color.jpg', None, 2, .6, '#8a5a30', .9) if False else simple('#6b3f22', .5); box('clip', (.47,.63,.010), (0,.02,.005), pt, None, .006, rot=(0,0,.10)); d = card(paper('विमा पॉलिसी', [('वाहन','JCB 3DX'),('मालक','सचिन'),('विमा + इतर खर्च','दर महिना'),('रक्कम','₹१५,०००')]), .42, .56, (0,.01,.0112), (0,0,.10), rough=.7)
    box('cl', (.14,.045,.02), (-.03,.305,.020), simple('#c9ccd0', .2, 1.0), None, .006, rot=(0,0,.10)); pn = empty('pen', (.26,-.05,.018), None, (0,0,1.15)); cyl('pb', (-.07,0,0), (.05,0,0), .0055, simple('#143f9c', .25, coat=1), pn, 16, .001); cyl('pt', (.05,0,0), (.072,0,0), .005, simple('#d5a33a', .25, 1), pn, 16, .0, .001)
    B = env.stack((-.30,-.24,0), 4, (1,1), .5)
    for i, o in enumerate(B): fly(o, [tuple(o.location), (.1,.1,.35), (.9,.75,.45)], F(35.95)+(3-i)*5, F(35.95)+(3-i)*5+22, (.2,.3,1), False)
    # round rubber stamp comes down and leaves its mark
    st = empty('st', (.09,-.13,.5)); revolve('sb', [(.001,0),(.052,0),(.052,.018),(.020,.03),(.014,.07),(.026,.095),(.022,.115),(.001,.12)], textured('wood-color.jpg', None, 6, .35, '#b5702f', .9), st, 40, axis='Z'); key(st, 'location', [(F(a), (.35,-.35,.50)), (F(35.05), (.09,-.13,.16)), (F(35.28), (.09,-.13,.013)), (F(35.42), (.09,-.13,.013)), (F(35.75), (.16,-.32,.20)), (F(36.1), (.5,-.7,.5))])
    mk = label('विमा\nभरला', .026, (.09,-.13,.0124), (0,0,.32), '#1d3fae', None, 'Anek-700.ttf', bg=None, border='#1d3fae', rough=.8); popin(mk, F(35.30), 2)
    camera([(F(a), (-.22,-.72,.78), (.0,.0,.0)), (F(b), (.10,-.66,.70), (.02,-.0,.0))], 38, 5.6, .95)
def bank(loc=(0,0,0)):
    e = empty('bank', loc); BL = simple('#0f3f9e', .35, coat=.3, name='bblue'); WT = textured('plaster-color.jpg', 'plaster-normal.jpg', .4, .75, '#ffffff', .3); GR = textured('stone-color.jpg', 'stone-normal.jpg', .5, .35, '#8d8f96', .8); AL = simple('#aeb4bb', .3, .9); IN = emis('#ffe3b0', 1.6); GL = glass('#a9c4d6', .16)
    box('bk', (12,5,7.2), (0,3.2,3.6), WT, e, .02); box('rec', (9.6,.1,3.1), (0,.68,1.95), simple('#dfe6ee', .6), e, 0); box('inn', (9.4,.05,2.9), (0,.62,1.9), IN, e, 0)
    for x in (-4.9,-2.45,2.45,4.9): box('col', (.55,.7,3.5), (x,.35,1.75), WT, e, .02); box('colb', (.62,.78,.5), (x,.35,.25), GR, e, .02)
    box('fas', (12.2,1.3,1.35), (0,.15,4.15), BL, e, .03); box('fas2', (12.3,1.36,.10), (0,.15,3.46), simple('#f2f4f7', .4), e, .01); box('led', (11.8,.03,.05), (0,-.52,3.40), emis('#cfe3ff', 6), e, 0)
    label('ग्रामीण बँक', .74, (.42,-.512,4.17), (PI/2,0,0), '#ffffff', e, emit=.9); 
    m = simple('#ffffff', .4, emit='#ffffff', es=.9); box('ic', (.95,.02,.95), (-2.05,-.51,4.17), m, e, .1); 
    for x in (-.24,0,.24): box('icc', (.09,.03,.34), (-2.05+x,-.525,4.10), BL, e, 0)
    box('icb', (.68,.03,.09), (-2.05,-.525,3.86), BL, e, 0); prism('ict', [(-.36,0),(.36,0),(0,.24)], -.54, -.515, BL, e, 0, loc=(-2.05,0,4.32))
    for x, w in ((-3.68,1.85),(3.68,1.85)):
        mesh('gw', [(x-w/2,.10,.55),(x+w/2,.10,.55),(x+w/2,.10,3.4),(x-w/2,.10,3.4)], [(0,1,2,3)], GL, e, False)
        for q in (-w/2,0,w/2): box('mul', (.06,.08,2.9), (x+q,.10,1.95), AL, e, .006)
        box('mh', (w,.08,.07), (x,.10,2.55), AL, e, .006); box('sw', (w,.35,.55), (x,.25,.28), GR, e, .01)
    for s in (1,-1):   # glass doors
        mesh('gd', [(s*.03,.12,.30),(s*1.05,.12,.30),(s*1.05,.12,2.6),(s*.03,.12,2.6)], [(0,1,2,3)], GL, e, False); box('dh', (.03,.05,.7), (s*.14,.04,1.4), AL, e, .008)
        for q in (.03,1.05): box('df', (.07,.07,2.35), (s*q,.12,1.45), AL, e, .006)
        mesh('sg', [(s*1.12,.12,.30),(s*2.1,.12,.30),(s*2.1,.12,3.4),(s*1.12,.12,3.4)], [(0,1,2,3)], GL, e, False)
    box('dt', (4.2,.09,.09), (0,.12,2.68), AL, e, .006); label('कर्ज विभाग', .17, (0,.05,2.90), (PI/2,0,0), '#ffffff', e, emit=.6, bg='#0f3f9e')
    for i in range(3): box('stp', (5.0+i*.7,.42,.12), (0,-.35-i*.36,.25-i*.10), GR, e, .012)
    box('por', (12,.9,.30), (0,.2,.15), GR, e, .01)
    sky_gl = simple('#22303f', .12, coat=1, emit='#6f8aa6', es=.16, name='uwd'); warm = simple('#caa468', .5, emit='#ffcf8c', es=.75, name='uww'); cur = simple('#b98a52', .9, emit='#ffb870', es=.30, name='uwc'); fr = simple('#e9e6df', .5, name='uwf')
    for i in range(5):   # upper-floor windows: recessed pane, frame, mullions, some lit with curtains
        x = -4.6+i*2.3; lit = i % 2 == 1; box('uw', (1.5,.04,1.1), (x,.70,5.55), warm if lit else sky_gl, e, 0)
        for q in (-.75, 0, .75): box('uv', (.06,.09,1.16), (x+q,.655,5.55), fr, e, .006)
        for q in (-.55, .22, .55): box('uh', (1.56,.09,.06), (x,.655,5.55+q), fr, e, .006)
        box('us', (1.76,.24,.07), (x,.60,4.95), GR, e, .01)
        if lit:
            for q in (-1, 1):
                for r_ in range(4): cyl('ucu', (x+q*(.66-r_*.075),.675,5.02), (x+q*(.66-r_*.075),.675,6.08), .034, cur, e, 12)
    for x in (-3.4,3.4): box('pl', (.8,.8,.7), (x,-1.7,.35), GR, e, .03); 
    return e
def s12(a, b):
    pv = textured('paving-color.jpg', 'paving-normal.jpg', .42, .7, '#b9b2a8', .7, 'FLAT', 1.0); mesh('pv', [(-40,-40,0),(40,-40,0),(40,20,0),(-40,20,0)], [(0,1,2,3)], pv, smooth=False); bank((0,0,0))
    for x in (-3.4,3.4): env.tree('bush1', (x,-1.7,.65), 1.15)
    env.hills(haze='#b9a7b5', base='#4c5440'); env.treeline(12, 30, 14, x=(-40,40)); sky(3.5, 245, .16, dust=2.5, clouds=.6, sun_strength=2.2, ccol='#ffc9a8')
    for x in (-3.6,0,3.6): light('SPOT', (x,-.9,3.35), 120, '#ffe2b5', .15, (x,-.6,0), spot=110)
    for i in range(24):
        o = env.bundle((0,0,0), 0, None, 2.3); f = F(37.45)+i*3.6; q = env.rng.normal(0, 1, 2); fly(o, [(-.75+q[0]*.18,-6.6,.75+q[1]*.1), (-.1+q[0]*.35,-3.8,2.7+q[1]*.25), (q[0]*.12,.3,1.45+q[1]*.15)], f, f+27, (.6,.8,2.2))
    camera([(F(a), (-1.5,-8.6,1.25), (0,0,2.55)), (F(b), (.35,-7.3,1.5), (0,0,2.45))], 28)
    light('AREA', (-3.5,-7.5,4.5), 260, '#ffdcb8', 3, (0,-2,1.5))
def s13(a, b):
    W, Yl, R, G = '#eeece2', '#ffd27a', '#ff9d8a', '#a8f0b4'; a0 = a-1
    e = _table([(.125,'हातात आले',W,a0,'LEFT'),(.125,'₹१,२२,०००',W,a0,'RIGHT'),(.06,'ऑपरेटर',W,a0,'LEFT'),(.06,'− ₹३०,०००',R,41.15,'RIGHT'),(-.005,'विमा, इतर',W,a0,'LEFT'),(-.005,'− ₹१५,०००',R,41.5,'RIGHT'),(-.07,'बँक हप्ता',W,a0,'LEFT'),(-.07,'− ₹५८,०००',R,41.85,'RIGHT'),(-.18,'उरले',G,43.3,'LEFT'),(-.18,'₹१९,०००',G,43.85,'RIGHT')], (9, 236), sz=.050); chalk_rule(e, -.115, .56)
    B = env.stack((.0,-.12,0), 12, (3,1), .05); order = [0,3,6,9,2,5,8,11,10,7,4]
    for i, k in enumerate(reversed(order)):
        o = B[k]; s = (-1 if k % 3 == 0 else 1); f = F(41.2)+i*4.4; fly(o, [tuple(o.location), (s*.35,-.05,.40), (s*1.35,.25,.55)], f, f+16, (.3,.5,s*1.5), False)
    camera([(F(a), (-.12,-1.22,.52), (0,.14,.20)), (F(43.0), (0,-1.10,.46), (0,.18,.20)), (F(b), (.10,-.92,.36), (0,.16,.17))], 40, 5.6, 1.15)
def wet_site(people_=False):
    h = site(wet=1.0, tip=False, tint='#b58d6c', haze='#9aa3a8', base='#3f5136', k0=.55); sky(28, 200, .115, dust=5, clouds=1.0, sun=True, sun_strength=.9, sun_size=40, ccol='#8d979f', cscale=.7, sat=.35, tint='#c4d0da'); return h
def s14(a, b):
    wet_site(); r = jcb.build(dust=.75); r['root'].rotation_euler[2] = -PI/2-.62; jcb.pose(r, arm=-1, bucket=-2, boom=66, dipper=-128, bb=-15); tp = mat('tarp', lambda: (lambda n: (n.p(Base_Color=srgb('#1f56b0'), Roughness=.28), n.bump(n.noise(3.5, 4, .6, n.coord('Object')), .8, .12), n.m)[2])(N('tarp')))
    n = 26; X, Y = np.meshgrid(np.linspace(-1.05, 1.05, n), np.linspace(-1, 1, n)); Z = 2.93+.05*env.fbm(X*3, Y*3, 1, 3, 3)-np.clip(np.abs(Y)-.78, 0, 1)*2.3-np.clip(np.abs(X)-.90, 0, 1)*2.1; v = np.stack([X-0.0, Y*np.where(np.abs(Y) > .78, .92, .98), Z], -1).reshape(-1, 3); mesh('tarp', v, [(j*n+i, j*n+i+1, j*n+n+i+1, j*n+n+i) for j in range(n-1) for i in range(n-1)], tp, r['body'], angle=80)
    camera([(F(a), (-3.6,-7.6,.85), (.05,0,1.35)), (F(b), (-1.9,-7.2,1.05), (.05,0,1.40))], 32, 5.6, 7.2)
def s15(a, b):
    wet_site(); r = jcb.build(dust=.75); r['root'].location = (.9,4.2,0); r['root'].rotation_euler[2] = -2.2
    e, arm, o = people.person('sachin', 'm_gestic_listen_sad_01', (0,0,0), .05, F(a), 20)
    light('AREA', (-1.8,-2.6,2.5), 60, '#dbe5f0', 1.8, (0,0,1.3))
    for i in range(12):
        o = env.note_sheet(None, .4); q = env.rng.normal(0, 1, 3); f = F(49.95)+i*5; z = .03; fly(o, [(.20,-.12,.98), (.42+q[0]*.12,-.45+q[1]*.1,.95), (.35+q[0]*.35,-.75+q[1]*.25,z)], f, f+24, (3.14*(i % 2), .2, q[2]), False)
        for ff, v in ((f-1, 0), (f, 1)): o.scale = (v,)*3; o.keyframe_insert('scale', frame=ff)
        o.rotation_euler = (0, 0, q[2]); o.keyframe_insert('rotation_euler', frame=f+24)
    camera([(F(a), (.45,-3.0,1.42), (.06,0,1.17)), (F(b), (.15,-2.35,1.52), (.08,-.05,1.20))], 36, 3.2, 2.7)
def s16(a, b):
    bokeh_site(jx=(1.2,6.2,0), rot=-2.35, dust=.1); env.table(1.7, 1.2); sky(20, 208, .11, dust=1.1, clouds=.45, sun_strength=5.2, ccol='#fff1de')
    d = card(paper('कर्ज खाते', [('कर्जदार','सचिन'),('वाहन','JCB 3DX'),('मासिक हप्ता','₹५८,०००'),('बाकी रक्कम','₹०')]), .42, .56, (0,.02,.004), (0,0,-.07), rough=.7)
    st = empty('st', (.0,-.10,.5)); revolve('sb', [(.001,0),(.060,0),(.060,.02),(.022,.034),(.015,.08),(.029,.105),(.025,.128),(.001,.133)], textured('wood-color.jpg', None, 6, .35, '#b5702f', .9), st, 40, axis='Z'); t = 53.3
    key(st, 'location', [(F(a), (.22,-.34,.42)), (F(t-.12), (.0,-.12,.16)), (F(t+.05), (.0,-.12,.006)), (F(t+.18), (.0,-.12,.006)), (F(t+.55), (.14,-.32,.22)), (F(t+.9), (.6,-.7,.5))])
    mk = label('कर्ज फिटलं', .058, (.0,-.12,.0052), (0,0,.20), '#12823b', None, 'Anek-700.ttf', border='#12823b', bg='#f6f2e6', rough=.8, pad=(.4,.12)); popin(mk, F(t+.06), 2)
    k = empty('key', (.30,-.20,.008), None, (0,0,.6)); BR = simple('#d8b04a', .25, 1.0); revolve('kr', [(.016,0),(.026,0),(.026,.004),(.016,.004),(.016,0)], BR, k, 24, axis='Z'); box('ks', (.055,.008,.004), (.052,0,.002), BR, k, .001); box('kt', (.014,.010,.004), (.074,.006,.002), BR, k, .001); label('JCB', .022, (-.055,.0,.0055), (0,0,0), '#111111', k, bg='#fcb000')
    garland(catenary((-.40,.36,.03),(.40,.38,.03),0), None, .022)
    camera([(F(a), (.24,-.78,.60), (0,-.02,.0)), (F(b), (-.02,-.86,.50), (0,.06,.02))], 38, 5.6, .92)
def s17(a, b):
    site(tip=False, pl=False, haze='#e6cdb0'); r = jcb.build(dust=.12, lights=.6); r['root'].rotation_euler[2] = -PI/2+.30; r['root'].location = (.12,1.2,0); operator_seat(r)
    jcb.pose(r, F(a), arm=2, bucket=2); jcb.pose(r, F(a+.2), arm=2, bucket=2); jcb.pose(r, F(56.9), arm=19, bucket=-10); jcb.pose(r, F(b), arm=20.5, bucket=-11)
    R = np.random.default_rng(6)
    for i in range(260):   # bucket full of bundles
        x = R.uniform(.22, .86); y = R.uniform(-1.0, 1.0); lim = .42*(1-((x-.42)/.60)**2)*(1-.45*abs(y)); z = -.20+R.uniform(.1, 1)*max(.02, lim); o = env.bundle((x,y,z), R.uniform(0, 6.28), r['bucket'], 1.15, (R.normal(0, .25), R.normal(0, .25)))
    e, arm, o = people.person('sachin', 'm_gestic_presentation_left_01', (-1.12,-2.0,0), .12, F(a), 8); sky(9, 140, .115, dust=1.6, clouds=.6, sun_strength=4.6, ccol='#ffe0ba'); light('AREA', (-2.2,-6.2,3.2), 130, '#ffe6c8', 3, (-.8,-1.5,1.2))
    camera([(F(a), (-1.2,-7.0,.95), (-.08,0,1.38)), (F(b), (.40,-6.5,1.35), (-.02,0,1.42))], 32, 5.6, 5.2)
def s18(a, b):
    site(tip=False, houses=False, pl=False); r = jcb.build(dust=.35, baked=True); sky(10, 60, .10, dust=2, clouds=.5, sun_strength=4.5); B = r['body']; K = simple('#0c0d0f', .35, name='cl', coat=.2); M = simple('#1a1c1f', .5)
    # instrument pod with hour meter behind the steering wheel
    p = empty('pod', (.66,0,1.82), B, (0,0,0)); prism('pb', [(-.02,-.14),(.10,-.16),(.12,.10),(.05,.15),(.0,.13)], -.27, .27, M, p, .02, seg=3); f = empty('face', (-.018,0,.0), p, (PI/2,0,-PI/2)); f.rotation_euler = (PI/2-.075,0,-PI/2)
    box('fc', (.50,.24,.008), (0,.0,0), K, f, .01); W = '#e9ecef'
    for sx, nm, ang in ((-.165,'इंधन',.9),(.165,'तापमान',.1)):
        revolve('gz', [(.058,.0),(.066,.0),(.066,.010),(.058,.010),(.058,0)], simple('#9aa0a6', .25, 1), f, 40, (sx,.012,.004), axis='Z')
        for i in range(9): t = math.radians(215-i*31); box('tk', (.012,.003,.001), (sx+.049*math.cos(t),.012+.049*math.sin(t),.0055), simple(W, .5, emit=W, es=.5), f, 0, rot=(0,0,t))
        nd = empty('nd', (sx,.012,.007), f, (0,0,ang)); box('n', (.046,.0035,.001), (.018,0,0), emis('#ff5a1a', 3), nd, 0); label(nm, .015, (sx,-.018,.0055), (0,0,0), W, f, 'Anek-600.ttf', emit=.5)
    box('lcd', (.150,.082,.003), (0,.030,.005), simple('#0a1510', .2, coat=1), f, .004); label('कामाचे तास', .016, (0,.060,.0072), (0,0,0), '#9fe8b0', f, 'Anek-600.ttf', emit=.8); tx = text('0160', .046, (0,.022,.0072), (0,0,0), emis('#7dffa0', 3), f, fn=env.SEG7, ext=.0002)
    for i, c in enumerate(('#29d36a','#ffb020','#ff4530','#3b8cff')): box('ld', (.014,.014,.004), (-.045+i*.03,-.045,.005), emis(c, 1.6 if i in (0,) else .5), f, .003)
    label('JCB', .030, (0,-.085,.0055), (0,0,0), '#fcb000', f)
    def upd(s, *_):
        u = max(0, min(1, (s.frame_current-F(59.0))/(F(60.5)-F(59.0)))); u = u*u*(3-2*u); tx.data.body = f'{round(160+40*u):04d}'
    bpy.app.handlers.frame_change_pre.append(upd); r['steer'].location = (.46,0,1.60); key(r['steer'], 'rotation_euler', [(F(a), (0,-.45,.25)), (F(b), (0,-.45,-.1))])
    light('AREA', (-.2,.35,2.55), 16, '#ffe9cf', .5, (.6,0,1.8)); light('AREA', (.1,-.5,2.3), 9, '#cfe0ff', .4, (.6,0,1.8))
    camera([(F(a), (-.36,.16,2.14), (.70,0,1.84)), (F(59.6), (-.20,.06,2.03), (.68,0,1.82)), (F(b), (-.12,.02,2.0), (.68,0,1.82))], 33, 4, .75)
def s19(a, b):
    site(tip=False, pl=True, haze='#e0b79a'); env.tipper((-6.5,6.8,0), .10); r = jcb.build(dust=.6, lights=1.0); operator_seat(r); jcb.pose(r, **jcb.TRAVEL); r['root'].rotation_euler[2] = PI*.0
    jcb.drive(r, F(a), -3.4, F(b), .4, .10, -.2); sky(7, 262, .20, dust=2.6, clouds=.7, sun_strength=5.5, ccol='#ffc49a')
    e, arm, o = people.person('sachin', 'm_wave_01', (-.35,-3.3,0), .30, F(a), 0); people.person('kaka', 'm_idle_neutral_01', (-1.15,-3.0,0), .45, F(a), 60)
    camera([(F(a), (1.3,-8.6,1.5), (-.9,0,1.45)), (F(b), (1.9,-12.0,4.9), (-.2,0,1.9))], 32)
# ------------------------------------------------------------------ driver
def make(name):
    global T0
    a, b = CUTS[name]; T0 = a; reset(); bpy.app.handlers.frame_change_pre.clear(); setup(); globals()[name](a, b); return a, b
if __name__ == '__main__':
    name, mode, out = sys.argv[1:4]; s = None; t0 = time.time(); a, b = make(name); s = C.scene; print(name, 'built %.1fs' % (time.time()-t0), len(bpy.data.objects), 'objs', flush=True)
    if mode == 'still':
        ts = [float(x) for x in sys.argv[4].split(',')]; w, h, n = [int(x) for x in sys.argv[5:8]] if len(sys.argv) > 7 else (360, 640, 12)
        s.render.resolution_x, s.render.resolution_y, s.cycles.samples = w, h, n
        for i, t in enumerate(ts): t1 = time.time(); s.frame_set(int(round(F(t)))); s.render.filepath = out.replace('.png', f'_{i}.png'); bpy.ops.render.render(write_still=True); print(f'  {t} {time.time()-t1:.1f}s', flush=True)
    else:
        w, h, n = [int(x) for x in sys.argv[4:7]] if len(sys.argv) > 6 else (720, 1280, 8)
        s.render.resolution_x, s.render.resolution_y, s.cycles.samples = w, h, n; vl = s.view_layers[0]; vl.use_pass_vector = True; vl.use_pass_z = True
        im = s.render.image_settings
        try: im.media_type = 'MULTI_LAYER_IMAGE'
        except Exception: pass
        im.file_format = 'OPEN_EXR_MULTILAYER'; im.color_depth = '16'; im.exr_codec = 'ZIP'
        s.frame_step = 2; s.frame_start = int(sys.argv[7]) if len(sys.argv) > 8 else 1; s.frame_end = int(sys.argv[8]) if len(sys.argv) > 8 else int(math.ceil((b-a)*30))+1
        s.render.use_overwrite = False; s.render.use_placeholder = False; os.makedirs(out, exist_ok=True); s.render.filepath = f'{out}/{name}_'; last = [time.time()]
        def post(*_): print(f'  f{s.frame_current} {time.time()-last[0]:.1f}s', flush=True); last[0] = time.time()
        bpy.app.handlers.render_write.append(post); bpy.ops.render.render(animation=True); print(name, 'DONE %.0fs' % (time.time()-t0), flush=True)
