"""36 shots, HD version. usage: python3 scenes_hd.py <shot> still <out.png> <mid|u0.3,u0.8|sec,..> [w h spp] | <shot> render <outdir> <w> <h> <spp> [f0 f1 [step]]"""
import sys, os, time, json; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import people_hd as PH
from props_hd import *
import props_hd as PR
from sets_hd import _rr, _hm, _smp, _low
SJ = json.load(open(HD+'/../../shots.json')); CUTS = {k: tuple(v) for k, v in SJ['cuts'].items()}; WD = SJ['words']
F = FT_
def w(s, t, end=False, n=0): r = [x for x in WD if x[3] == s and x[0].strip("',.-!?").startswith(t)][n]; return r[2 if end else 1]
PAL, CON, OPR, MEC, OWN = 'pal', 'con', 'opr', 'mec', 'own2'
def at(l, ang, R, z=0, side=0): return (l[0]+R*math.cos(ang)-side*math.sin(ang), l[1]+R*math.sin(ang)+side*math.cos(ang), z)
def cam(a, b, p0, t0, p1, t1, lens=30, f=4, foc=None, fill=1.0, hand=.0035, track=None, extra=None, mid=None):
    """crane-smooth move with a breath of hand-held life; foc = the point kept sharp (or an object)"""
    cd = D().cameras.new('cam'); cd.lens = lens; cd.sensor_fit = 'VERTICAL'; cd.sensor_height = 36; cd.clip_end = 3000; cd.clip_start = .02; o = link(D().objects.new('cam', cd)); C.scene.camera = o; prev = None; n0, n1 = int(F(a))-1, int(F(b))+2; sc = (Vector(p0)-Vector(t0)).length*hand
    for q in range(n0, n1+1):
        u = min(1, max(0, (q-F(a))/(F(b)-F(a)))); e = 1-(1-u)**2.1; e = .82*e+.18*u; nz = Vector((math.sin(q*.071)+.5*math.sin(q*.163+1), math.sin(q*.083+2)+.5*math.sin(q*.19), math.sin(q*.077+4)+.4*math.sin(q*.21+1)))*sc
        p = Vector(p0).lerp(Vector(p1), e)+nz; t = Vector(t0).lerp(Vector(t1), e)+nz*.35
        if extra: dp, dt = extra(q); p += Vector(dp); t += Vector(dt)
        qn = (t-p).to_track_quat('-Z', 'Y'); eu = qn.to_euler('XYZ', prev) if prev else qn.to_euler(); prev = eu; o.location = p; o.rotation_euler = eu; o.keyframe_insert('location', frame=q); o.keyframe_insert('rotation_euler', frame=q)
    linear(o); cd.dof.use_dof = True; cd.dof.aperture_fstop = f; cd.dof.aperture_blades = 7
    if foc is None: foc = t1
    if isinstance(foc, (tuple, list, Vector)): foc = empty('foc', foc)
    cd.dof.focus_object = foc; aim_cards(o); d = (Vector(p1)-Vector(t1)).length
    if fill: li = light('AREA', tuple(Vector(p1)+Vector((-.35*d,-.1*d,.25*d))), 2.4*fill*d*d, '#fff1df', .55*d, t1); li.visible_glossy = False; li.visible_transmission = False
    return o
def jolt(t, amp, dec=.22): return lambda q: ((0,0,amp*math.sin((q-F(t))*2.3)*math.exp(-(q-F(t))*dec)) if q >= F(t) else (0,0,0),)*2
def D_cam(a, b, p0, p1, z=.16, x=0, y=0, lens=36, f=5.6, foc=(0,-.02,.12), **k): return cam(a, b, (p0[0],p0[1],TZ+p0[2]), (x,y,TZ+z), (p1[0],p1[1],TZ+p1[2]), (x,y,TZ+z), lens, f, (foc[0],foc[1],TZ+foc[2]), **k)
def key(o, path, K):
    for f, v in K: setattr(o, path, v); o.keyframe_insert(path, frame=f)
def talk_phone(rig, hand='hand_r', loc=(0,-.035,.085), rot=(0,0,0), m=None):
    e = empty('hp'); b = rig.data.bones[hand]; e.parent = rig; e.parent_type = 'BONE'; e.parent_bone = hand; e.matrix_parent_inverse = Matrix(); e.location = loc; e.rotation_euler = rot; loft('ph', [(-.004, _rr(.066,.140,.009)), (-.003, _rr(.070,.144,.010)), (.003, _rr(.070,.144,.010)), (.004, _rr(.066,.140,.009))], simple('#15181c', .15, coat=.6, name='hph'), e); return e
HAUL = [(0,6.9,1.15,32,0),(16,5.2,1.05,-10,0),(30,4.9,2.2,-55,0),(48,5.6,4.2,-76,0)]
# ------------------------------------------------------------------ shots
def s01(a, b):   # hook: a full bucket swings over the truck and dumps
    f0 = F(a); L = (2.5,4.6,0); A0 = -2.42; site(20, off=5, tracks=((-3.4,-.6,.72,5.2),)); r = build(L, A0, 0, .32); play(r, [(f0-6,5.6,3.7,-80,14),(f0+12,6.0,4.5,-76,-22),(f0+20,6.1,4.65,-62,-26),(f0+32,6.3,4.7,55,-27),(f0+62,6.1,4.75,60,-26)]); load(r, True, f0-6); load(r, False, f0+28); A = A0-math.radians(26); c = at(L, A, 6.15, 3.5)
    t = P_('tata', (c[0]-.8,c[1]+.35,0), PI*.5+.55, 1.0); P_('dirt', (c[0],c[1],1.55), .4, .44, None, soil_mat(name='soilclod', grass=0, t=.8)); debris(c, f0+22, f0+44, 150, v0=((-.7,.7),(-.7,.7),(-1.6,-.1)), s=(.05,.26), spread=.36, floor=1.9, life=36); dust_hd((c[0],c[1],2.3), f0+27, f0+56, 22, .75, 1.0, .9, life=36); person(CON, 'm_gestic_presentation_right_01', (.62,-1.35,0), .35, f0, 10, 'smug', .4)
    cam(a, b, (2.6,-5.9,1.05), (-.75,3,2.6), (.2,-4.9,1.2), (-1.0,3,2.75), 25, 4, (-.4,2.2,3))
def s02(a, b):   # 20 bundles of ₹10,000
    desk_hd(); B = money_hd(20, 2, 0, .16, 1.75, rows=1); [fall(o, a+.08+(w('s02','लाख')-a)*i/19, .45, .14) for i, o in enumerate(B)]; num('₹२,००,०००', (0,-.14,TZ), .112, GRN_, w('s02','दोन')+.02, sub='दर महिना', fit=.66); D_cam(a, b, (-.55,-1.55,.62), (.12,-1.30,.44), .17, foc=(0,.0,.12))
def drum(loc, col, m=None): return P_('barrel_03', loc, .6, 1.0, None, hd_paint(col, .5, .4, 'drm', wear=1.3, top=1.1))
def s03(a, b):   # diesel on the other man's account
    site(20, off=2); r = build((1.55,3.4,0), .42, 6, .26); reach(r, 7.0, 1.6, 20); drum((-.95,-.55,0), '#c4161f'); drum((-1.60,-.10,0), '#005d96'); drum((-1.30,.62,0), '#005d96'); l = label('डिझेल', .135, (-.95,-.873,.66), (PI/2,0,0), '#ffffff', bg='#7d0c14'); q = Vector((1.55+.95*math.cos(.42)+1.40*math.sin(.42), 3.4+.95*math.sin(.42)-1.40*math.cos(.42), 1.9)); G_ = simple('#111214', .5, name='hosehd'); tube('hose', [(-.95,-.52,.92),(-.93,-.50,1.25),(-.55,-.1,1.05),(-.1,.55,.55),(.55,1.1,.85),(q.x-.05,q.y-.4,1.7),(q.x,q.y-.05,1.86)], .022, G_, None, 6); cyl('pm', (-.95,-.52,.90), (-.95,-.52,1.16), .045, hd_steel('#c3c6c8', .3, .9, .2, 'pmp'), None, 32); person(CON, 'm_gestic_talk_relaxed_01', (.30,-.75,0), -.05, F(a), 20, 'smug', .8)
    cam(a, b, (-1.2,-4.1,1.35), (-.35,0,1.02), (-.45,-3.35,1.38), (-.22,0,1.04), 28, 2.8, (-.2,-.6,1.2))
def s04(a, b):   # the friend watches somebody else's machine
    site(20, off=5); r = build((2.7,7.2,0), -2.75, 0, .3); play(r, [(F(a)-1,7.0,1.2,30,0),(F(a)+22,4.9,1.3,-20,0),(F(a)+50,5.2,3.4,-78,-22)]); load(r, True); person(PAL, 'm_idle_neutral_03', (-.32,-.45,0), .30, F(a), 40, 'think', gaze=(.4,.3), change=(F(w('s04','मित्राने')),'happy')); signboard('b_rate', 1.50, (.95,1.35,0), -.12, 1.25); cam(a, b, (-1.0,-3.2,1.52), (.16,0,1.50), (-.35,-2.55,1.55), (.20,0,1.50), 30, 2.8, (-.32,-.55,1.6))
def decor(r):
    S = r['swing']; g = lambda P, s=.075, k=0: garland_hd(P, S, s, k); cat = lambda p, q, d, n=14: [tuple(Vector(p).lerp(Vector(q), i/n)-Vector((0,0,d*4*(i/n)*(1-i/n)))) for i in range(n+1)]; g(cat((1.50,.34,2.02), (1.50,1.42,2.02), .30)); g(cat((1.44,1.50,1.92), (.05,1.50,1.92), .30), k=1); g(cat((-.20,1.50,.62), (-2.6,1.50,.62), .34, 20), k=2); [g([(1.52,y,2.0),(1.56,y,1.35)], .07, 3) for y in (.36,1.42)]
def confetti(c, f0, n=90, seed=1):
    r = np.random.default_rng(seed)
    for i in range(n):
        o = mesh('cf', [(-.028,-.016,0),(.028,-.016,.004),(.028,.016,0),(-.028,.016,.005)], [(0,1,2,3)], simple(('#ffb52e','#e02b2b','#0a8f98','#12a156','#ffffff','#ff6fa0')[i % 6], .35, coat=.5, name='cfh%d' % (i % 6)), None, False); st = f0+r.uniform(0,5); p = Vector(c)+Vector(r.normal(0,.5,3)); v = Vector((r.normal(0,.045),r.normal(0,.03),r.uniform(.05,.14))); R = r.uniform(0,6,3); wv = r.normal(0,.35,3); o.scale = (.0001,)*3; o.keyframe_insert('scale', frame=st-1); o.scale = (1,1,1); o.keyframe_insert('scale', frame=st)
        for k in range(0,60,3): o.location = p; o.rotation_euler = R; o.keyframe_insert('location', frame=st+k); o.keyframe_insert('rotation_euler', frame=st+k); [exec('') for _ in ()]; v = Vector((v.x*.90+.004*math.sin(k+i),v.y*.90,max(-.040,v.z-.0165))); p = p+v*3; R = R+wv
        linear(o)
def s05(a, b):   # the new machine arrives
    site(20, off=0, tracks=((2.2,4.6,.0,6),)); t = a+.30; f = F(t); r = build((1.55,4.1,0), -2.42, 0, .03, False); reach(r, 5.7, 2.4, -60); decor(r); R = r['root']; z0 = 1.6
    for k in range(-9,1): u = (k+9)/9; R.location.z = z0*(1-u*u); R.keyframe_insert('location', frame=f+k)
    for k, z in ((2,-.035),(5,.018),(8,-.008),(11,0)): R.location.z = z; R.keyframe_insert('location', frame=f+k)
    linear(R); play(r, [(f-10,5.7,2.4,-60,0),(f+2,5.7,2.25,-62,0),(f+12,5.75,2.5,-60,0),(F(b)+3,5.9,3.4,-74,3)]); dust_hd((.9,2.4,.05), f-1, f+5, 34, 1.0, .5, 2.6, life=46, op=.38); debris((.6,2.2,.05), f-1, f+2, 60, v0=((-1.6,1.6),(-1.8,.6),(1.0,2.8)), s=(.02,.07), spread=1.1, life=30); confetti((.2,.4,3.5), F(w('s05','पोकलेन')), 110); person(PAL, 'm_cheer_03', (-.92,-1.75,0), .25, F(a), 14, 'happy', change=(f,'joy')); cam(a, b, (-1.9,-6.6,.95), (.0,2,2.05), (-.75,-5.6,1.05), (.05,2,2.0), 28, 4, (-.4,.6,1.8), extra=jolt(t, .06))
SIGN = [(-.98,-.10),(-.86,.24),(-.76,.34),(-.72,.10),(-.80,-.26),(-.94,-.20),(-.70,.04),(-.50,.10),(-.46,-.10),(-.34,.10),(-.26,-.10),(-.14,.12),(-.06,-.08),(.06,.12),(.14,-.10),(.24,.30),(.30,-.02),(.40,-.12),(.52,.12),(.60,-.08),(.82,.06),(1.0,.16)]
def signature_hd(par, loc, s, t0, t1):
    """ink grows behind the nib of a fountain pen"""
    ink = simple('#10318f', .35, coat=.4, name='inkhd'); cu = tube('sig', [(x*s,y*s,0) for x, y in SIGN], .0017, ink, par, 3); cu.location = loc; c = cu.data; n = 90; c.bevel_factor_mapping_end = 'SPLINE'; e = empty('pen', loc, par); e.rotation_euler = (.62,.50,0); B_ = simple('#141a24', .12, coat=.9, name='penb'); G = metalgold(); revolve('p', [(.0004,0),(.0022,.010),(.0044,.028),(.0062,.034),(.0074,.050),(.0082,.080),(.0085,.085)], B_, e, 40, axis='Z'); revolve('nb', [(.0002,0),(.0024,.012),(.0040,.026),(.0002,.027)], G, e, 24, axis='Z'); revolve('pb', [(.0086,.085),(.0092,.088),(.0092,.094),(.0086,.097),(.0088,.150),(.0070,.200),(.0040,.212),(.0002,.214)], B_, e, 40, axis='Z'); revolve('rg', [(.0089,.086),(.0096,.088),(.0096,.093),(.0089,.095)], G, e, 40, axis='Z'); D_ = C.evaluated_depsgraph_get(); pts = [Vector((x*s,y*s,0)) for x, y in SIGN]
    from mathutils.geometry import interpolate_bezier; bp = c.splines[0].bezier_points; C.view_layer.update(); path = []
    for p, q in zip(bp, bp[1:]): path += interpolate_bezier(p.co, p.handle_right, q.handle_left, q.co, 12)[:-1]
    L = [0]; [L.append(L[-1]+(q-p).length) for p, q in zip(path, path[1:])]
    for k in range(int(F(t0))-14, int(F(t1))+16):
        u = min(1, max(0, (k-F(t0))/(F(t1)-F(t0)))); d = L[-1]*u; j = min(max(int(np.searchsorted(L, d, 'right'))-1, 0), len(path)-2); pt = path[j].lerp(path[j+1], (d-L[j])/(L[j+1]-L[j]+1e-9)); up = max(0, F(t0)-k)/14+max(0, k-F(t1))/14; e.location = Vector(loc)+pt+Vector((.10*up,-.02*up,.0015+.10*up**1.3)); e.keyframe_insert('location', frame=k); c.bevel_factor_end = max(.0001, u); c.keyframe_insert('bevel_factor_end', frame=k)
    linear(e); linear(c) if c.animation_data else None
def s06(a, b):   # the contractor signs the logbook
    desk_hd(False); g = empty('lg', (0,.0,TZ+.002), None, (0,0,.05)); g.scale = (.78,)*3; box('cv', (.92,.66,.016), (0,0,.008), pbr('leather_red_02', .5, (.75,.35,.35), name='lgc', disp=.001), g, .005); box('pg', (.89,.635,.022), (0,0,.026), simple('#efe6cf', .9, name='pgs', bump=.5), g, .003); sheet('logbook', .885, None, (0,0,.0395), (0,0,0), g, curl=.02, seed=3, n=40, wear=.15); signature_hd(g, (.200,-.225,.0415), .155, w('s06','कॉन्ट्रॅक्टरने'), w('s06','केली')+.18); P_('small_oil_can_01', (-.62,.30,TZ), .5, .8) if False else None; cam(a, b, (-.42,-1.05,TZ+.92), (-.03,.0,TZ), (.20,-.86,TZ+.62), (.09,-.10,TZ), 34, 5.6, (.1,-.16,TZ+.04))
def s07(a, b):   # the bill is ready
    desk_hd(False); g = empty('bl', (0,0,TZ+.012), None, (0,0,.05)); sheet('bill1', .70, None, (0,0,0), (0,0,0), g, curl=.05, seed=2, n=36); L = Vector(g.location)
    for k in range(11): u = k/10; g.location = L+Vector((-.5*(1-u)**2,.35*(1-u)**2,.35*(1-u)**2)); g.rotation_euler = (.5*(1-u)**2,-.4*(1-u)**2,.05+.8*(1-u)**2); g.keyframe_insert('location', frame=F(a)-4+k); g.keyframe_insert('rotation_euler', frame=F(a)-4+k)
    stamp_hd('s_ready', .30, (.16,-.245,.006), .14, w('s07','तयार')-.26, g); P_('clipboard', (-.68,.30,TZ), .4, 1.3) if False else None; cam(a, b, (-.32,-.98,TZ+.90), (0,.0,TZ), (.06,-.82,TZ+.74), (.02,-.05,TZ), 33, 5.6, (.05,-.12,TZ+.01), extra=jolt(w('s07','तयार'), .006))
def envelope_hd(e):
    m = pbr('concrete_wall_008', .7, (1.05,.72,.36), name='kraft', disp=.0006, rough=1); box('b', (.42,.030,.25), (0,0,.127), m, e, .010, rot=(-.12,0,0), seg=4); mesh('fl', [(-.206,.012,.252),(.206,.012,.252),(.16,.030,.36),(-.16,.030,.36)], [(0,1,2,3)], m, e, False); [(lambda o: (setattr(o, 'location', (-.03+.028*i,.006+.006*i,.255+.012*i)), setattr(o, 'rotation_euler', (PI/2-.10,.03*i-.03,0))))(loose_note(1.9, i)) or None for i in range(0)]; [notes_in(e, i) for i in range(4)]; ptext('l_pagar', .30, (0,-.0190,.115), (PI/2-.12,0,0), e, alpha=1, rough=.8)
def notes_in(e, i): o = loose_note(2.0, i); o.parent = e; o.location = (-.035+.022*i,.000+.004*i,.225+.012*(i % 3)); o.rotation_euler = (PI/2-.10,.05*(i-1.5),0)
def can_hd(e):
    M = hd_paint('#005d96', .12, .28, 'canb', wear=.5, top=9); loft('cb', [(0, _rr(.20,.125,.030)), (.006, _rr(.21,.135,.034)), (.230, _rr(.21,.135,.034)), (.262, _rr(.19,.115,.034)), (.275, _rr(.10,.09,.030))], M, e); cyl('nk', (-.045,0,.27), (-.045,0,.30), .026, M, e, 48, .003); revolve('cp', [(.001,.325),(.027,.325),(.030,.320),(.030,.296),(.001,.296)], enamel(RED_, .3), e, 48, (-.045,0,0), axis='Z'); [box('rb', (.0028,.0028,.022), (-.045+.0302*math.cos(t),.0302*math.sin(t),.309), enamel(RED_, .3), e, .001, rot=(0,0,t)) for t in np.linspace(0,2*PI,33)[:-1]]; tube('hd', [(.0,0,.268),(.005,0,.318),(.030,0,.332),(.075,0,.322),(.088,0,.262)], .013, M, e, 8); sheet('l_oil', .165, None, (0,-.0684,.125), (PI/2,0,0), e, n=2, th=0, alpha=1, rough=.35, coat=.3)
def bucket_hd(e):
    M = hd_paint('#e9a90c', .15, .35, 'gbk', wear=.8, top=9); revolve('b', [(.001,.002),(.098,.002),(.102,.006),(.114,.205),(.119,.208),(.119,.213),(.110,.213),(.099,.012),(.001,.012)], M, e, 72, axis='Z'); G = simple('#4a1f10', .22, coat=.5, name='grs', bump=.9); revolve('gr', [(.001,.235),(.03,.228),(.06,.206),(.085,.200),(.108,.196),(.108,.19),(.001,.19)], G, e, 64, axis='Z'); im = pmat('l_grease', .4, .4, coat=.2); n = 40; V = [(.1005*1.012*math.sin(t)*(1+.085*z/.2) if False else (.1035+.0118*z/.2)*math.sin(t), -(.1035+.0118*z/.2)*math.cos(t), z) for z in (.045,.165) for t in np.linspace(-.95,.95,n)]; idx = [(i,i+1,n+i+1,n+i) for i in range(n-1)]; P2 = [(i/(n-1), j) for j in (0,1) for i in range(n)]; o = mesh('lb', V, idx, im, e, True, uv=[P2[v] for q_ in idx for v in q_]); tube('hd', [(-.117,0,.196),(-.112,.03,.29),(0,.045,.375),(.112,.03,.29),(.117,0,.196)], .0035, CHROME(), e, 5)
def s08(a, b):   # salary, oil, grease
    desk_hd(); t1, t2 = w('s08','पगार'), w('s08','ऑईल')
    for f_, x, y, rz, s, t in ((envelope_hd,-.31,.02,.16,1.0,t1),(can_hd,.045,.06,-.10,1.2,t2),(bucket_hd,.345,-.02,.0,1.0,t2+.30)): e = empty('it', (x,y,TZ), None, (0,0,rz)); e.scale = (s,)*3; f_(e); fall(e, t, .5, .16)
    D_cam(a, b, (-.62,-1.85,.52), (.10,-1.55,.38), .165, x=.02, foc=(.02,-.05,.15), lens=30)
def s09(a, b):   # 6 of the 20 leave
    desk_hd(); B = money_hd(20, 2, 0, .16, 1.75); t = w('s09','वजा')-.16; [throw(o, t+i*.05, ((-1.4,1.4)[i % 2],-.25,.1), .40, .28) for i, o in enumerate(reversed(B[14:]))]; num('− ₹६०,०००', (0,-.14,TZ), .125, RED_, w('s09','साठ')); D_cam(a, b, (.50,-1.45,.58), (-.10,-1.25,.42), .17, foc=(0,0,.12))
def s10(a, b):   # 14 stay, on paper
    desk_hd(); sheet('bill1', .86, None, (0,-.10,TZ+.002), (0,0,.03), curl=.03, seed=4) if False else None; B = money_hd(14, 2, 0, .16, 1.75); num('₹१,४०,०००', (0,-.14,TZ), .118, GLD_, w('s10','एक')+.02, sub='महिन्याला शिल्लक'); D_cam(a, b, (.70,-1.70,.72), (-.16,-1.28,.42), .165, foc=(0,0,.12))
def s11(a, b):   # month three: the calendar turns, the light goes heavy
    site(20, off=3, sun=(248,16), u0=.60, name='clarens_midday', power=4.6, scol='#ffb978', strength=.75) ; r = build((1.9,5.2,0), -2.42, 0, .32); play(r, [(F(a)-1,6.0,3.6,-60,16),(F(b)+3,6.0,2.2,-40,0)]); t3 = w('s11','तिसऱ्या'); e = calendar_hd(['cal_m1','cal_m2','cal_m3'], (-.02,-1.55,.86), 1.75, .10, flips=(w('s11','खरा')-.02, t3-.30)); box('pl', (1.5,.55,.07), (0,-1.40,.825), pbr('weathered_planks', 1.5, (.9,.8,.7), name='plk'), None, .012, seg=3); [P_('barrel_03', (x,-1.38,-.12), .3+x, 1.0, None, hd_paint('#005d96', .22, .38, 'drmb', wear=1.0, top=.7)) for x in (-.42,.42)]; dust_hd((-1.5,1.5,.1), F(a)-30, F(b), 16, 1.2, .5, 2.5, op=.25, life=60)
    cam(a, b, (.85,-4.5,1.35), (.0,-1,1.30), (-.10,-3.45,1.42), (.0,-1,1.17), 32, 3.5, (-.02,-1.62,1.3))
def s12(a, b):   # the date comes, the phone rings
    desk_hd(); c = calendar_hd(['cal_1'], (-.27,.06,TZ), .86, .16); fall(c, w('s12','तारीख')+.10, .5, .16); t = w('s12','कॉन्ट्रॅक्टरचा')-.05; q = empty('ph', (.24,.02,TZ+.028), None, (-.13,0,-.13)); phone_hd((0,0,0), (0,0,0), q, .46); st = empty('ss', (.24,.05,TZ), None, (0,0,-.13)); loft('stn', [(0, _rr(.24,.15,.03)), (.020, _rr(.24,.15,.03)), (.028, _rr(.22,.13,.025))], pbr('wood_table_worn', .4, (1.2,.8,.55), name='stand', rough=.6), st); [spring(o, t) for o in (q,)]; t2 = w('s12','फोन')
    for f in range(int(F(t2)), int(F(b))+3): k = (f-F(t2)); v = 1 if (k//11) % 2 == 0 else .15; q.rotation_euler = (-.13,.035*math.sin(k*2.5)*v,-.13+.02*math.sin(k*2.9)*v); q.keyframe_insert('rotation_euler', frame=f)
    P_('plastic_thermos', (-.72,.36,TZ), .4, 1.0); D_cam(a, b, (-.48,-1.65,.42), (.10,-1.42,.36), .195, foc=(.05,0,.2), lens=33)
def s13(a, b):   # not passed
    sky_hd(u0=.10, sun=(222,40)); ground((0,1)); office_hd((-.05,3.1,0), .05); scatter(BUSH, 12, (-14,14,8,14), 3); scatter(STONES, 14, (-4,4,-1,2.4), 4); flyover_hd(24, off=3); P_('plastic_monobloc_chair_01', (-1.75,2.0,0), 2.6); e, rig, O = person(CON, 'm_cell_phone_talk_01', (-.52,-.35,0), .20, F(a), 30, 'neutral', .9); HP(rig)
    g = empty('es', (.62,.35,0), None, (0,0,-.16)); T_ = -.13; bd = empty('bd', (0,0,.62), g, (T_,0,0)); sheet('mainbill', .92, None, (0,-.024,.56), (PI/2,0,0), bd, curl=.012, seed=5); W_ = pbr('weathered_planks', 1.1, (1.3,1.05,.78), name='esw'); box('pk', (1.02,.028,1.20), (0,.0,.56), W_, bd, .006); [cyl('l', (s*.36,.215,1.95), (s*.50,-.01,-.02), .022, W_, g, 20) for s in (-1,1)]; cyl('l3', (0,.24,1.9), (0,.85,-.02), .022, W_, g, 20); box('lg', (1.05,.09,.035), (0,-.045,-.04), W_, bd, .006); cyl('nl', (0,-.02,1.06), (0,-.04,1.06), .012, CHROME(), bd, 20); t = w('s13','पास'); stamp_hd('s_nopass', .66, (0,-.246,.0), .16, t, empty('stg', (0,-.0262,.56), bd, (PI/2,0,0)))
    cam(a, b, (-.75,-3.6,1.45), (.08,0,1.27), (-.12,-2.95,1.42), (.08,0,1.27), 29, 3.2, (0,-.1,1.4), extra=jolt(t, .012))
def HP(rig, hand='hand_r'): return talk_phone(rig, hand)
def s14(a, b):   # both together next month
    desk_hd(False); t = w('s14','दोन्ही'); G = []
    for i, (n, x, r_) in enumerate((('bill3',-.26,.09),('bill4',.26,-.07))): g = empty('b', (x,.0,TZ+.004+.004*i)); sheet(n, .46, None, (0,0,0), (0,0,0), g, curl=.03, seed=i, n=30); key(g, 'location', [(F(t)-3,(x,.0,TZ+.004+.006*i)),(F(t)+7,(x*.42,.0+.02*i,TZ+.004+.010*i))]); key(g, 'rotation_euler', [(F(t)-3,(0,0,r_)),(F(t)+7,(0,0,r_*1.6))])
    stamp_hd('s_next', .44, (.02,-.14,TZ+.0195), .10, w('s14','एकत्र')+.05); cam(a, b, (.34,-1.02,TZ+.90), (0,.0,TZ), (-.06,-.80,TZ+.74), (0,-.03,TZ), 33, 5.6, (0,-.1,TZ+.02))
def s15(a, b):   # salary, in cash, on the first
    site(20, off=5); r = build((1.5,4.2,0), -2.3, 0, .28, False); reach(r, 6.0, 1.3, 20); person(OPR, 'm_gestic_talk_neutral_02', (.34,-.60,0), -.10, F(a), 10, 'worry', .9); box('cr', (.72,.52,.80), (-.52,-.55,.40), pbr('weathered_planks', .9, (1.15,1.0,.82), name='crt'), None, .010, seg=3); [box('cs', (.76,.56,.06), (-.52,-.55,z), pbr('weathered_planks', .7, (.9,.7,.5), name='crt2'), None, .006) for z in (.06,.78)]; c = calendar_hd(['cal_1'], (-.52,-.58,.81), 1.12, .14); fall(c, w('s15','तारखेला')-.10, .6, .16); n = money_hd(3, 1, -.52, -.68, 1.0, .81); [fall(o, w('s15','रोख')+i*.05, .4, .14) for i, o in enumerate(n)] if False else [setattr(o, 'hide_render', True) for o in n]
    cam(a, b, (.55,-3.5,1.50), (-.08,0,1.12), (-.05,-2.85,1.50), (-.07,0,1.08), 29, 3, (.25,-.7,1.5), fill=2.6)
def walker(who, loc, rot, a, b, pre_=20, **k): return person(who, 'm_walk_neutral_01', loc, rot, F(a)-pre_, 0, walk=True, **k)
def s16(a, b):   # he walks to the other site
    site(20, off=2); r = build((-2.7,4.9,0), -.55, 0, .28, False); reach(r, 6.0, 1.2, 20); signboard('b_dusri', 1.60, (.95,1.35,0), -.20, 1.62); walker(OPR, (-1.0,-1.75,0), 2.62, a, b, mood='neutral'); cam(a, b, (-1.15,-4.5,1.35), (-.05,0,1.45), (-.45,-3.9,1.45), (.15,0,1.50), 28, 3, (-.4,-.7,1.3))
def s17(a, b):   # the machine rides a low-bed
    sky_hd(u0=.10, sun=(222,36)); ground((2,-3), 14); flyover_hd(20, off=2); rd = box('road', (160,8.6,.06), (0,2.2,-.015), pbr('asphalt_02', 3.2, (.95,.93,.9), name='rd', disp=.006, world=True), None, 0); [box('ln', (3,.13,.004), (x,2.2,.017), simple('#e9e6da', .7, name='lnw', bump=.3), None, 0) for x in np.arange(-40,60,6)]; [box('le', (160,.11,.004), (0,y,.017), simple('#e9e6da', .7, name='lnw', bump=.3), None, 0) for y in (-1.8,6.2)]; e, zt, wh = lowbed_hd((0,.55,.02)); r = build((0,0,0), PI, 0, .28, False); r['root'].parent = e; r['root'].location = (-.8,0,zt+.02); r['root'].rotation_euler = (0,0,PI); reach(r, 5.6, 1.35, -95)
    f0, f1 = F(a)-1, F(b)+2; key(e, 'location', [(f0,(-2.2,.55,.02)),(f1,(6.8,.55,.02))]); linear(e); Rw = {id(q): (.42 if i < 6 else .5) for i, q in enumerate(wh)}; [(key(q, 'rotation_euler', [(f0,(0,0,0)),(f1,(0,9.0/Rw[id(q)],0))]), linear(q)) for q in wh]
    for x, y in ((-3.05,1.36),(-3.05,-1.36),(1.5,1.36),(1.5,-1.36)): tube('chn', [(x,y*.98,zt+.05),(x+.5*(1 if x < 0 else -1),y*.86,zt+.52)], .018, hd_steel('#8b8f93', .35, .95, .2, 'chain'), e, 4)
    [P_('cone', (x,-2.35,0), x, .8) for x in np.arange(-9,14,2.6)]; dust_hd((-5,.2,.1), f0-20, f1, 20, .8, .4, 1.2, op=.22, drift=(1.2,0,0)); cam(a, b, (-6.0,-6.6,1.05), (-2.8,0,1.80), (1.9,-7.4,1.35), (4.4,0,1.75), 24, 5, (4.0,-.6,2) if False else e)
def s18(a, b):   # ₹20,000 cash
    desk_hd(); B = money_hd(2, 1, 0, -.15, 2.3); [fall(o, w('s18','वीस')-.05+i*.10, .4, .13) for i, o in enumerate(B)]; num('₹२०,०००', (0,.12,TZ), .150, RED_, w('s18','वीस')+.05, sub='ट्रेलर भाडं', fit=.56); [throw(o, w('s18','मोजावे')+.12+i*.12, (1.3,-.2,.05), .40, .2) for i, o in enumerate(reversed(B))]; D_cam(a, b, (-.50,-1.45,.48), (.05,-1.20,.36), .165, foc=(0,.02,.12))
def quarry_hd(u0=.10, sun=(226,40), y=9.5, seed=2, wall=True, wet=None):
    """black basalt cutting: displaced scanned rock face in two benches, rubble, dark grit"""
    sky_hd(u0=u0, sun=sun); m = soil_mat('rock_ground', 'dry_ground_rocks', 2.2, name='grit', tint=(.62,.60,.62), tint2=(.42,.36,.33), bump=.03, grass=0); ground((0,1), 15, 420, 'rock_ground', .02, 2.2, m)
    M = pbr('dark_rock', 4.2, (2.3,2.2,2.25), name='basalt', disp=.05, dustz=1.2, dcol='#6f5a4c'); M2 = pbr('dark_rock', 1.3, (2.2,2.15,2.2), name='basalt2', disp=.02, dcol='#6f5a4c'); r = np.random.default_rng(seed); H_ = _hm('dark_rock')
    if wall:
        for j, (yy, z0, z1) in enumerate(((y,-.4,5.2),(y+3.4,4.6,10.5),(y+7.5,9.8,14.5))):
            nx, nz = 420, 90; x = np.linspace(-34,34,nx); z = np.linspace(0,1,nz); X, Zu = np.meshgrid(x, z); big = .9*np.sin(X*.35+j*2)+.55*np.sin(X*.9+j)+.35*np.sin(X*2.1+2*j)+.35*np.sin(Zu*7+X*.6); blk = _smp(H_, np.round(X/1.3+.3*np.sin(Zu*9))*.137+j*.3, np.round(Zu*(z1-z0)/.95+.3*np.sin(X*1.7))*.171)*.55; kn = np.hanning(9)[None,:]; kn = kn/kn.sum(); blk = np.apply_along_axis(lambda v: np.convolve(np.pad(v,3,'edge'), np.array([.1,.1,.2,.2,.2,.1,.1]), 'valid'), 1, blk); d = blk+_smp(H_, X/7+j*.3, Zu*(z1-z0)/7)*.20+_smp(H_, X/2.3, Zu*(z1-z0)/2.3+j*.4)*.10; Y = yy+big*.6-d-(1-Zu)*.7+abs(X)*-.10*0; Z = z0+Zu*(z1-z0)+.35*np.sin(X*.7+j)*Zu; i = np.arange(nx*nz).reshape(nz,nx); gridmesh('face', np.c_[X.ravel(), Y.ravel(), Z.ravel()], np.c_[i[:-1,:-1].ravel(), i[:-1,1:].ravel(), i[1:,1:].ravel(), i[1:,:-1].ravel()], M)
    pre('namaqualand_boulder_02','namaqualand_boulder_03','namaqualand_boulder_05'); [P_(('namaqualand_boulder_02','namaqualand_boulder_03','namaqualand_boulder_05')[k % 3], (r.uniform(-12,12), y-1.3+r.normal(0,.6), -.1), r.uniform(0,6), r.uniform(.6,1.9), None, M2) for k in range(34)]; 
    for k in range(70): P_(STONES[k % 4], (r.uniform(-6,6), r.uniform(-4,y-1.5), -.01), r.uniform(0,6), r.uniform(.5,2.2), None, M2)
    return M2
def s19(a, b):   # teeth against basalt
    M2 = quarry_hd(y=8.4); L = (2.35,3.1,0); A = -2.62; r = build(L, A, 0, .40); f0 = F(a); c = at(L, A, 5.55, .35); play(r, [(f0-6,7.0,1.75,42,0),(f0+11,6.75,1.28,34,0),(f0+38,5.7,1.18,8,0),(f0+50,5.4,1.3,-18,0),(f0+72,5.3,1.8,-42,0)]); [P_(n, (c[0]+x,c[1]+y,z), q, s, None, M2) for n, x, y, z, q, s in (('namaqualand_boulder_03',-.55,.55,-.35,.4,.62),('namaqualand_boulder_02',.35,.95,-.25,1.7,.75),('namaqualand_boulder_05',-1.3,-.2,-.1,2.2,.8),('namaqualand_boulder_05',.5,-.35,-.12,.6,.55),('namaqualand_boulder_05',-.35,-.75,-.1,4.2,.42))]
    e = Vector((c[0],c[1],.42)); sparks(e, f0+10, f0+48, 170); debris(e, f0+11, f0+50, 90, 'rock', ((-2.2,2.2),(-2.6,.8),(1.0,3.6)), (.02,.12), .28, floor=.02, life=34); dust_hd((e.x,e.y,.2), f0+8, f0+66, 30, .75, 1.1, .8, '#a9a29c', .40, 40); cam(a, b, (-3.9,-4.3,.62), (-1.35,1,1.35), (-3.0,-3.6,.72), (-1.3,1,1.30), 27, 3.2, (e.x,e.y-.2,.7), extra=jolt(a+.40, .03, .06))
def sparks(c, f0, f1, n=160, seed=4):
    r = np.random.default_rng(seed); M = simple('#ffcf70', .4, emit='#ff9a2e', es=60, name='spkhd')
    for i in range(n):
        st = f0+(f1-f0)*r.random()**1.1; v = Vector((r.normal(0,1.6),r.normal(-1.0,1.4),r.uniform(.8,4.4)))/30; p = Vector(c)+Vector(r.normal(0,.10,3)); Lf = int(r.uniform(6,15)); o = link(D().objects.new('spk', _spk(M))); s = r.uniform(.5,1.25); o.scale = (.0001,)*3; o.keyframe_insert('scale', frame=st-1)
        for k in range(Lf+1): 
            d = v.normalized(); o.rotation_euler = d.to_track_quat('X', 'Z').to_euler(); o.location = p; f_ = s*(1-k/Lf*.7); o.scale = (f_*max(.4, v.length*11),f_,f_) if k < Lf else (.0001,)*3; [o.keyframe_insert(q, frame=st+k) for q in ('location','rotation_euler','scale')]; p = p+v; v = Vector((v.x*.97,v.y*.97,v.z-9.8/900)); 
            if p.z < .03: v.z = abs(v.z)*.4
        linear(o)
def _spk(M):
    me = D().meshes.get('spkm')
    if not me: me = D().meshes.new('spkm'); a = .0035; me.from_pydata([(-.055,0,0),(.02,-a,-a),(.02,a,-a),(.02,0,a),(.03,0,0)], [], [(0,1,2),(0,2,3),(0,3,1),(4,2,1),(4,3,2),(4,1,3)]); me.materials.append(M)
    return me
def oilspray(c, f0, f1, dirs, n=240, seed=3):
    r = np.random.default_rng(seed); M = simple('#0d0805', .04, coat=1, spec=.8, name='oilhd'); me = D().meshes.get('drp')
    if not me: import bmesh; me = D().meshes.new('drp'); bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1); bm.to_mesh(me); bm.free(); me.polygons.foreach_set('use_smooth', [True]*len(me.polygons)); me.materials.append(M)
    for i in range(n):
        d = Vector(dirs[i % len(dirs)]); st = f0+(f1-f0)*r.random()**1.6; v = (d*r.uniform(2.2,5.2)+Vector(r.normal(0,.55,3)))/30; p = Vector(c)+Vector(r.normal(0,.03,3)); s = r.uniform(.006,.026)*(1 if r.random() < .85 else 1.7); o = link(D().objects.new('drop', me)); o.scale = (.0001,)*3; o.keyframe_insert('scale', frame=st-1); Lf = 30
        for k in range(0, Lf+1):
            if k % 2 == 0 or p.z < .05: o.location = p; o.rotation_euler = v.to_track_quat('X', 'Z').to_euler(); z = s; g = max(1, min(4, v.length*22)); o.scale = (z*g,z/math.sqrt(g),z/math.sqrt(g)) if p.z > .05 else (z*2.2,z*2.2,.002); [o.keyframe_insert(q, frame=st+k) for q in ('location','rotation_euler','scale')]
            if p.z <= .05: break
            p = p+v; v = Vector((v.x*.985,v.y*.985,v.z-9.8/900))
        linear(o)
def s20(a, b):   # the pump bursts
    quarry_hd(y=11); L = (.9,2.9,0); A = -.50; r = build(L, A, 0, .40, False); reach(r, 6.0, 1.3, 20); t = w('s20','पंप')-.10; f = F(t); q = Vector(at(L, A, -1.25, 1.62, -1.50)); S = r['swing']; [(setattr(S, 'location', (0,0,ZS+(.028*math.sin(k*2.6)*math.exp(-k*.10) if k else 0))), S.keyframe_insert('location', frame=f+k)) for k in range(0, 26)]; n = Vector((math.sin(A), -math.cos(A), 0)); oilspray(q, f, F(b)+6, [n*.9+Vector((0,0,.5)), n*.7+Vector((-.5,0,.85)), n*.7+Vector((.45,0,.7)), n*1.0+Vector((0,0,.12))], 420)
    dust_hd(q+Vector((0,.2,.9)), f, f+30, 26, .75, 1.7, .5, '#4a4b4e', .75, 40); dust_hd(q, f, f+5, 10, .40, .4, .4, '#e8e4dc', .5, 16); ell('pud', (q.x-.15,q.y-.95,.018), (1.0,.62,.010), simple('#0d0805', .04, coat=1, spec=.8, name='oilhd'), None, 64); cam(a, b, (-1.95,-2.9,1.45), (-.62,1,1.62), (-1.45,-2.35,1.40), (-.60,1,1.55), 28, 4, q, extra=jolt(t, .045))
def s21(a, b):   # the mechanic's bill
    desk_hd(); pump_hd((-.25,.08,TZ), .60, 1.25); ell('ol', (-.22,-.10,TZ+.001), (.24,.13,.0016), simple('#0d0805', .05, coat=1, spec=.8, name='oilhd'), None, 64); P_('combination_wrench', (-.13,-.27,TZ+.002), 1.9, 1.0); P_('pipe_wrench', (-.62,-.16,TZ+.018), .5, .9, tilt=(PI/2,0)); P_('metal_toolbox', (.86,.36,TZ), -.5, 1.0) if False else None; person(MEC, 'm_gestic_talk_neutral_02', (.16,.92,0), .06, F(a), 12, 'neutral', .8); t = w('s21','बिल')-.25; g = empty('bg', (.24,-.05,TZ+.006), None, (0,0,-.07)); sheet('repair', .46, None, (0,0,0), (0,0,0), g, curl=.03, seed=6, wear=.25)
    L = Vector(g.location)
    for k in range(13): u = k/12; e = (1-u)**2; g.location = L+Vector((.05*e,.55*e,.42*e)); g.rotation_euler = (-.9*e,.2*e,-.07+.3*e); g.keyframe_insert('location', frame=F(t)-6+k); g.keyframe_insert('rotation_euler', frame=F(t)-6+k)
    [(setattr(g, 'scale', (v,)*3), g.keyframe_insert('scale', frame=F(t)+k)) for k, v in ((-8,.0001),(-7,.0001),(-5,1))]
    linear(g); cam(a, b, (-.62,-1.55,TZ+1.02), (-.03,.14,TZ+.22), (.02,-1.45,TZ+1.0), (.0,.14,TZ+.19), 29, 5.6, (0,.05,TZ+.12))
def s22(a, b):   # five days stopped
    quarry_hd(y=11); L = (1.15,3.7,0); r = build(L, -2.35, 0, .42, False); reach(r, 5.2, 1.0, 10); [P_('barricade', p, q, 1.05) for p, q in (((-1.75,.35,0),.25),((1.95,.25,0),-.3))]; [P_('cone', p, 1, .85) for p in ((-.95,.05,0),(1.1,-.1,0))]; pk = pbr('weathered_planks', 1.6, (.9,.8,.7), name='plk'); box('pl', (2.35,.42,.06), (0,-1.35,.95), pk, None, .010, seg=3); [P_('barrel_03', (x,-1.35,0), x*3, .99, None, hd_paint('#8f2a1a', .6, .5, 'drr', wear=1.5, top=1.1)) for x in (-.80,.80)]; t0, t1 = w('s22','पाच')-.10, w('s22','दिवस')+.10
    for i in range(5): c = calendar_hd(['day%d' % (i+1)], ((i-2)*.335,-1.38,.98), .72, .04*(2-i)); fall(c, t0+(t1-t0)*i/4, .7, .14)
    t = w('s22','बंद')-.02; g = empty('bn', (0,-1.12,1.37), None, (0,0,.0)); text3d('बंद', .40, enamel(RED_, .18, name='num'), (0,0,0), parent=g, depth=.16); fall(g, t, 1.0, .16); cam(a, b, (-.65,-4.6,1.55), (.0,0,1.50), (.10,-3.95,1.50), (.0,0,1.47), 30, 3.5, (0,-1.35,1.3), extra=jolt(t, .025))
def s23(a, b):   # the rent sinks
    pit = lambda X, Y, Z: Z-np.clip(1.25-np.hypot(X*.80, Y-.15)/1.35-.12*np.sin(3*np.arctan2(Y,X)), 0, 1)**.7*.62; sky_hd(u0=.10, sun=(230,34)); ground((0,0), 9, 520, 'muddy_tracks', .011, 2.4, soil_mat('red_mud_stones', 'muddy_tracks', 2.2, name='mudg', tint=(.85,.75,.68), tint2=(.9,.75,.65), grass=0), fn=pit); e = empty('mn', (0,.05,.0), None, (.10,.16,.2))
    def wf():
        n = N('mudwater'); no = n.noise(3.0, 4, .5); n.p(Base_Color=srgb('#5d3019'), Roughness=.09, Specular_IOR_Level=.35); n.bump(n.math('ADD', no, n.math('MULTIPLY', n.noise(14, 3, .5), .3)), .10, .02); return n.m
    t = w('s23','बुडालं'); n = 200; x = np.linspace(-1.9,1.9,n); X, Y = np.meshgrid(x, x); R_ = np.hypot(X, Y-.05); i = np.arange(n*n).reshape(n,n); W_ = gridmesh('wat', np.c_[X.ravel(), Y.ravel(), np.full(n*n, -.10)], np.c_[i[:-1,:-1].ravel(), i[:-1,1:].ravel(), i[1:,1:].ravel(), i[1:,:-1].ravel()], mat('mudwater', wf)); W_.shape_key_add(name='Basis')
    for f in range(int(F(a))-2, int(F(b))+4): k_ = W_.shape_key_add(name='f%d' % f, from_mix=False); ph = (f-F(a)+20)/30; z = -.10+.030*np.sin(R_*17-ph*13)*np.exp(-R_*1.25)*np.clip((ph*2.0-R_)*3, 0, 1)*np.clip(R_*3, 0, 1); k_.data.foreach_set('co', np.c_[X.ravel(), Y.ravel(), z.ravel()].astype(np.float32).ravel()); [(setattr(k_, 'value', v), k_.keyframe_insert('value', frame=f+d)) for d, v in ((-1,0),(0,1),(1,0))]
    linear(W_.data.shape_keys); B = money_hd(12, 2, 0, 0, 2.7, 0, parent=e); tx = text3d('भाडं', .30, enamel(RED_, .18, name='num'), (0,-.02,.27), parent=e, depth=.2); key(e, 'location', [(F(a)-2,(0,.05,-.10)),(F(t)-3,(0,.05,-.16)),(F(b)+2,(.03,.05,-.46))]); key(e, 'rotation_euler', [(F(a)-2,(.05,.08,.18)),(F(b)+2,(-.20,.26,.30))])
    drops(e, F(t)-3, F(b)+2); cam(a, b, (-.62,-2.55,1.15), (0,.1,.12), (.08,-2.15,1.0), (0,.08,.06), 30, 4, (0,-.05,.12))
def drops(e, f0, f1):
    r = np.random.default_rng(8); M = simple('#6b3a20', .05, coat=1, name='mdrop'); pre('stone_01')
    for i in range(80):
        an = r.uniform(0, 2*PI); d = Vector((math.cos(an),math.sin(an)*.8,0)); st = f0+(f1-f0)*.7*r.random(); p = d*.34+Vector((0,.05,-.08)); v = (d*r.uniform(.4,1.3)+Vector((0,0,r.uniform(1.0,2.6))))/30; s = r.uniform(.006,.018); o = ell('dr', (0,0,0), (1,1,1), M, None, 10); o.scale = (.0001,)*3; o.keyframe_insert('scale', frame=st-1); o.scale = (s,s,s*1.4); o.keyframe_insert('scale', frame=st)
        for k in range(26):
            o.location = p; o.keyframe_insert('location', frame=st+k); p = p+v; v = Vector((v.x,v.y,v.z-9.8/900))
            if p.z < -.12: break
        linear(o)
def wallet_hd(loc, rot=0, s=1.0):
    e = empty('wal', loc, None, (0,0,rot)); e.scale = (s,)*3; m = pbr('leather_red_02', .22, (.55,.42,.34), name='wlt', disp=.0008, sat=.55); st = simple('#c79a5a', .7, name='stch')
    for sg in (-1,1): g = empty('wf', (0,sg*.004,0), e, (-sg*.26,0,0)); box('w', (.24,.009,.125), (0,sg*.004,.062), m, g, .004, seg=3); [box('sc', (.0052,.0012,.0014), (x,sg*.0092,z), st, g, 0) for x in np.arange(-.108,.110,.0085) for z in (.008,.117)]
    [(lambda o: (setattr(o, 'parent', e), setattr(o, 'location', (.004*(i-2),.004*(i-2),.088+.008*(i % 3))), setattr(o, 'rotation_euler', (PI/2+.03*(i-2),.03*(i-2),0)), setattr(o, 'scale', (1,1,.18))))(loose_note(1.35, i)) for i in range(5)]; return e
def s24(a, b):   # out of his own pocket
    desk_hd(); wallet_hd((0,.16,TZ+.003), .08, 2.1); r = np.random.default_rng(6); t0, t1 = a+.10, w('s24','गेला')+.2; num('− ₹१,५०,०००', (0,-.16,TZ), .118, RED_, w('s24','खर्च'))
    for i in range(26):
        o = loose_note(1.75, i); st = F(t0+(t1-t0)*i/25); p = Vector((r.uniform(-.10,.10),.18,TZ+.27)); sg = 1 if i % 2 else -1; v = Vector((sg*r.uniform(.8,2.0),r.uniform(-.9,.2),r.uniform(1.4,2.7)))/30; R = Vector((1.3,r.uniform(-.4,.4),r.uniform(-.5,.5))); wv = Vector(r.normal(0,.13,3)); o.scale = (.0001,)*3; o.keyframe_insert('scale', frame=st-1); o.scale = (1,1,1); o.keyframe_insert('scale', frame=st)
        for k in range(0,40,2): o.location = p; o.rotation_euler = R; o.keyframe_insert('location', frame=st+k); o.keyframe_insert('rotation_euler', frame=st+k); v = Vector((v.x*.95,v.y*.95,max(-.024,v.z*.95-.0048))); p = p+v*2+Vector((.006*math.sin(k*.5+i),0,0)); R = R+wv*2
        linear(o)
    D_cam(a, b, (.42,-1.68,.52), (.0,-1.42,.40), .125, foc=(0,.05,.18), lens=32)
def s25(a, b):   # the account book opens
    desk_hd(False); W, H = .56, .733; g = empty('bk', (-.02,0,TZ+.002), None, (0,0,.03)); M = pbr('leather_red_02', .5, (.80,.28,.30), name='bkcv', disp=.001); E = simple('#eee3c8', .9, name='pgs2', bump=.6); box('bc', (W+.03,H+.03,.010), (W/2,0,.005), M, g, .004); box('pb', (W,H,.036), (W/2,0,.028), E, g, .004); cyl('spn', (0,-H/2-.012,.022), (0,H/2+.012,.022), .022, M, g, 32, .003); sheet('pageR', W*.992, H*.992, (W/2,0,.0478), (0,0,0), g, curl=.012, seed=2, n=40); t = w('s25','वही')-.05
    h = empty('hg', (0,0,.050), g); box('fc', (W+.03,H+.03,.008), (W/2,0,.0045), M, h, .0035); sheet('cover', W*.985, H*.985, (W/2,0,.0092), (0,0,0), h, n=2, th=0, m=pmat('cover', .5, .4, coat=.1)); sheet('pageL', W*.985, H*.985, (W/2,0,-.0003), (PI,0,PI), h, n=2, th=0)
    for k in range(13): u = k/12; e = u*u*(3-2*u); h.rotation_euler = (0,-e*(PI-.02),0); h.keyframe_insert('rotation_euler', frame=F(t)+k); h.location = (0,0,.050-.032*e); h.keyframe_insert('location', frame=F(t)+k)
    linear(h)
    for i in range(3):
        q = empty('pf', (0,0,.0490+.0008*i), g); o = sheet('pageL', W*.99, H*.99, (W/2,0,0), (0,0,0), q, n=24, th=.0004, m=simple('#f6efdc', .85, name='blankp', bump=.3)); m_ = o.modifiers.new('b', 'SIMPLE_DEFORM'); m_.deform_method = 'BEND'; m_.deform_axis = 'Y'
        for k in range(13): u = k/12; e = u*u*(3-2*u); q.rotation_euler = (0,-e*(PI-.03-.01*i),0); m_.angle = -1.1*math.sin(u*PI); f = F(t)+3+i*3+k; q.keyframe_insert('rotation_euler', frame=f); m_.keyframe_insert('angle', frame=f)
        linear(q)
    P_('plastic_thermos', (-.80,.40,TZ), .4, 1.0); cam(a, b, (.02,-1.15,TZ+1.05), (.12,.02,TZ), (.26,-.90,TZ+.92), (.245,-.03,TZ), 32, 6, (.26,-.05,TZ+.05))
def s26(a, b):   # ₹10 lakh, only on paper
    desk_hd(); t0, t1 = a+.05, w('s26','लाखांचं')+.2; B = money_hd(100, 4, 0, .22, 1.22, rows=2); [fall(o, t0+(t1-t0)*i/99, .5, .13) for i, o in enumerate(B)]; num('₹१०,००,०००', (0,-.12,TZ), .108, GRN_, w('s26','दहा')+.05, sub='फक्त कागदावर', subcol='#ffd23f', fit=.70); D_cam(a, b, (-.72,-1.75,.66), (.10,-1.45,.50), .19, foc=(0,.02,.15), lens=33)
def s27(a, b):   # ₹4 lakh behind bars
    desk_hd(); B = money_hd(40, 4, 0, .16, 1.15, rows=2); g = empty('cg', (0,.16,TZ)); K = hd_steel('#33393f', .32, .9, .08, 'cagek'); wd, dp, ht = .47, .17, .27; [cyl('br', (x,y,0), (x,y,ht), .0075, K, g, 24, 0) for x in np.linspace(-wd,wd,12) for y in (-dp,dp)]; [cyl('br', (x,y,0), (x,y,ht), .0075, K, g, 24, 0) for x in (-wd,wd) for y in np.linspace(-dp,dp,5)[1:-1]]; [box('fr', (wd*2+.04,.028,.024), (0,y,z), K, g, .006, seg=3) for y in (-dp,dp) for z in (.012,ht)]; [box('fr', (.028,dp*2+.04,.024), (x,0,z), K, g, .006, seg=3) for x in (-wd,wd) for z in (.012,ht)]; [box('hs', (.05,.012,.05), (0,-dp-.018,z), K, g, .006) for z in (ht-.01,)]; lock_hd((0,-dp-.040,ht+.004), 2.1, parent=g); t = w('s27','लाख')+.20; fall(g, t, .8, .18); num('₹४ लाख', (0,-.36,TZ), .105, RED_, w('s27','चार')+.03); person(CON, 'm_gestic_listen_deny_01' if False else 'm_idle_neutral_03', (.60,1.10,0), -.22, F(a), 60, 'smug'); D_cam(a, b, (-.58,-1.85,.74), (.05,-1.60,.64), .09, x=.05, foc=(0,-.05,.17), lens=31, f=5, extra=jolt(t, .010))
def s28(a, b):   # salary, trailer, repair: 47 of the 60 bundles go
    desk_hd(w=2.5); X = (-.42,0,.42); I = [('पगार + ऑईल',30,TEA_,w('s28','पगार')-.05),('ट्रेलर',2,'#5b3aa6',w('s28','ट्रेलर')-.05),('रिपेअर',15,RED_,w('s28','रिपेअर')-.05)]; B = money_hd(60, 5, 0, .38, .98, rows=2); B = B[::-1]; k = 0
    for x, (n, c, col, t) in zip(X, I):
        e = empty('ty', (x,.04,TZ)); M = hd_paint(col, .08, .3, 'try'+col, wear=.7, top=9); box('b', (.39,.235,.010), (0,0,.005), M, e, .004); [box('s', (.39,.010,.075), (0,s*.115,.0375), M, e, .004, seg=3) for s in (-1,1)]; [box('s', (.010,.235,.075), (s*.190,0,.0375), M, e, .004, seg=3) for s in (-1,1)]; label(n, .052 if len(n) > 7 else .066, (0,-.1212,.036), (PI/2,0,0), '#ffffff', e); cc = 2 if c > 2 else 1; rr = 2 if c > 2 else 1
        for i in range(c):
            o = B[k]; k += 1; q = i % (cc*rr); tgt = Vector((x+((q % cc)-(cc-1)/2)*.168,.04+((q//cc)-(rr-1)/2)*.080*.98,TZ+.011+(i//(cc*rr))*BH*.98)); L = Vector(o.location); f = F(t)+i*(13/c)
            for j in range(9): u = j/8; e_ = u*u*(3-2*u); o.location = L.lerp(tgt, e_)+Vector((0,0,.20*4*u*(1-u))); o.keyframe_insert('location', frame=f+j)
            linear(o)
    num('− ₹४,७०,०००', (0,-.35,TZ), .100, RED_, w('s28','सगळं'), fit=.80); D_cam(a, b, (-.36,-2.0,1.12), (.03,-1.75,.98), .01, y=.08, foc=(0,-.05,.07), lens=28, f=6)
def s29(a, b):   # what is left
    desk_hd(my=9.5); money_hd(13, 2, -.12, .12, 1.55); num('₹१,३०,०००', (-.10,-.16,TZ), .112, RED_, w('s29','दीड')); person(PAL, 'm_gestic_listen_sad_01', (.50,.92,0), -.20, F(a), 30, 'sad', gaze=(-.2,-.5), head=(0,14,3)); D_cam(a, b, (-.20,-1.32,.40), (-.10,-1.62,.48), .21, .10, lens=30, foc=(-.05,.05,.15), f=6.3)
def s30(a, b):   # others do earn well
    site(20, off=5); r = build((1.35,3.7,0), -2.45, 0, .12); play(r, [(F(a)-1,5.6,2.4,-60,0),(F(a)+40,5.9,4.2,-76,6),(F(b)+5,5.9,4.4,-76,8)]); load(r, True); person(OWN, 'm_cheer_01', (-.62,-1.05,0), .20, F(a), 12, 'joy'); person(OPR, 'm_claphands_01', (.42,-.70,0), -.22, F(a), 10, 'happy'); q = np.random.default_rng(3); t0 = F(w('s30','चांगले')-.15)
    for i in range(34):
        o = loose_note(1.5, i); st = t0+q.uniform(0, 30); p = Vector((q.uniform(-1.7,1.7),q.uniform(-1.6,1.2),q.uniform(3.6,4.6))); wv = Vector(q.normal(0,.10,3)); R = Vector(q.uniform(0,6,3))
        for k in range(0,72,3): o.location = p+Vector((.16*math.sin(k*.13+i),.10*math.cos(k*.11+i),-.028*k)); o.rotation_euler = R+wv*k; o.keyframe_insert('location', frame=st+k); o.keyframe_insert('rotation_euler', frame=st+k)
        linear(o)
    cam(a, b, (1.15,-5.2,1.15), (-.08,1,1.78), (-.35,-4.4,1.25), (-.06,1,1.76), 29, 3.5, (-.2,-.95,1.6))
def s31(a, b):   # the big company's site from a drone
    sky_hd(u0=.10, sun=(230,42)); ground((0,2), 26, 520, tracks=((-10,3.8,.1,8),(4,2.4,-.2,7)), far=220); flyover_hd(13, off=0, unfinished=9); P_('crane', (-15,24,0), 2.4, .85); P_('crane', (17,27,0), -.9, .9); box('road', (200,6.4,.05), (0,-5.4,.0), pbr('asphalt_02', 3.2, (.95,.93,.9), name='rd', disp=.006, world=True), None, 0); [box('le', (200,.11,.004), (0,y,.027), simple('#e9e6da', .7, name='lnw', bump=.3), None, 0) for y in (-8.3,-2.5)]; [box('ln', (3,.13,.004), (x,-5.4,.027), simple('#e9e6da', .7, name='lnw', bump=.3), None, 0) for x in np.arange(-60,60,6)]; f = F(a)
    for i, (x, y, r0) in enumerate(((-6.6,4.2,-2.2),(3.4,4.9,-.85),(12.5,3.4,-2.5))): r = build((x,y,0), r0, 0, .25, False, name=i < 2); play(r, [(f-1,6.8,1.3,30,-20*i),(f+30,4.9,1.4,-40,-20*i),(f+70,5.6,3.8,-78,30)], 2); load(r, True)
    for x, y, q in ((-4,-6.9,0),(-15,-3.9,PI),(8,-3.9,PI)): t = P_('tata', (x,y,.03), q+PI, 1.0); d = 1 if q == 0 else -1; key(t, 'location', [(F(a),(x,y,.03)),(F(b),(x+d*8,y,.03))]); linear(t)
    M = soil_mat(name='soilclod', grass=0, t=.8); [P_('dirt', (x,y,-.1), q, s, None, M) for x, y, q, s in ((-12,8,1,1.3),(-1,8.6,2,1.2),(8.5,8.2,3,1.1),(19,6,4,1.2))]; [P_('cone', (x,-2.0,0), x, 1) for x in np.arange(-20,22,3.2)]; [P_('concrete_road_barrier', (x,-1.4,0), 0, 1.0) for x in np.arange(-19,-8,1.7)]; [P_('barrel_03', (x,1.0,0), x, 1, None, hd_paint('#005d96', .22, .38, 'drmb', wear=1.0, top=.7)) for x in (5.6,6.3)]; scatter(TREES, 26, (-60,60,34,70), 5, (1.2,2.2)); scatter(BUSH, 60, (-40,40,20,36), 6, (.9,1.7)); person(OPR, 'm_idle_neutral_01', (-1.0,-.6,0), .3, F(a), 4); person(CON, 'm_gestic_presentation_left_01', (-.1,-.4,0), -.3, F(a), 4, 'happy'); dust_hd((-9,0,.1), f-30, F(b), 20, 1.6, .5, 3.5, op=.25)
    signboard('b_company', 5.6, (.1,-9.6,0), 0, 1.3); cam(a, b, (-10.5,-25,13.5), (0,2,1.4), (2.6,-22.0,8.6), (.1,2,1.4), 26, 7, (.1,-6,2))
MONS = 12
def s32(a, b):   # twelve working months, paid
    site(20, off=2); r = build((3.3,6.6,0), -2.5, 0, .28); play(r, [(F(a)-1,6.9,1.2,30,0),(F(a)+28,4.8,1.4,-50,0),(F(a)+60,5.8,4.4,-76,-30),(F(b)+20,5.9,4.5,-70,-40)]); load(r, True); e = empty('yb', (0,-1.2,0)); W, H = 2.05, 2.05*1560/2000; z0 = .98; K = hd_steel('#767d83', .4, .9, .3, 'galv', top=2.6); loft('bk', [(0, _rr(W+.10,H+.10,.04)), (.05, _rr(W+.10,H+.10,.04))], K, e, loc=(0,.055,z0+H/2), rot=(PI/2,0,0)); sheet('b_year', W, H, (0,0,z0+H/2), (PI/2,0,0), e, m=pmat('b_year', .5, .35, wear=.06), n=2, th=0); [cyl('po', (s*W*.40,.09,-.2), (s*W*.40,.09,z0+H), .036, K, e, 32) for s in (-1,1)]; t0, t1 = w('s32','वर्षभर')-.10, w('s32','पेमेंट')+.25; k = W/2000; cw, gp = 456.5, 26
    for i in range(12):
        x = (-1000+50+cw/2+(i % 4)*(cw+gp))*k; z = z0+H-(50+220+34+188+(i//4)*(376+gp))*k; g = empty('mt', (x,-.012,z), e); tw, th_ = 456*k, 376*k; loft('ti', [(0, _rr(tw,th_,20*k)), (.014, _rr(tw,th_,20*k)), (.018, _rr(tw-.008,th_-.008,18*k))], enamel('#0a7f42', .3, name='til'), g, loc=(0,.009,0), rot=(PI/2,0,0)); sheet('mon%d' % (i+1), tw*.985, th_*.985, (0,-.0095,0), (PI/2,0,0), g, n=2, th=0, alpha=1, rough=.35, coat=.3); f = F(t0+(t1-t0)*i/11); s0 = 1
        for q in range(9): u = q/8; g.rotation_euler = (0,(1-u)**2*PI*.98,0); g.scale = ((.0001,)*3 if q == 0 else (1,1,1)); g.keyframe_insert('rotation_euler', frame=f-4+q); g.keyframe_insert('scale', frame=f-4+q)
        linear(g)
    cam(a, b, (-.75,-5.2,1.55), (0,-1,1.62), (.12,-4.6,1.60), (0,-1,1.63), 30, 3.5, (0,-1.22,1.8))
def house_hd(loc, rot=0):
    e = empty('hs', loc, None, (0,0,rot)); m = CONC(1); bk = pbr('red_brick_03', 1.6, (1.05,.85,.75), name='brk', disp=.008); [box('cl', (.30,.30,3.1), (x,y,1.55), m, e, .012) for x in (-2.6,0,2.6) for y in (0,3.6)]; box('sl', (6.4,4.6,.16), (0,1.8,3.18), m, e, .02); [box('cl', (.30,.30,1.3), (x,y,3.9), m, e, .012) for x in (-2.6,0,2.6) for y in (0,3.6)]; [cyl('rb', (x+a_,y+b_,4.4), (x+a_,y+b_,5.2), .010, pbr('rusty_metal_04', .6, (1,.62,.45), name='rebar', disp=.002), e, 8, 0) for x in (-2.6,0,2.6) for y in (0,3.6) for a_ in (-.1,.1) for b_ in (-.1,.1)]; box('w1', (2.3,.20,2.4), (-1.3,.05,1.2), bk, e, .004); box('w2', (2.3,.20,1.1), (1.3,.05,.55), bk, e, .004); box('w3', (.2,3.3,2.6), (-2.6,1.8,1.3), bk, e, .004); return e
def clock_hd(loc, s=1.0):
    e = empty('ck', loc); e.scale = (s,)*3; K = hd_paint('#0d6f86', .2, .3, 'ckr', wear=.6, top=9); revolve('r', [(.500,-.010),(.505,-.055),(.530,-.070),(.560,-.060),(.570,-.03),(.570,.060),(.50,.070),(.001,.070)], K, e, 120, axis='Y'); f = sheet('clock', 1.0, 1.0, (0,-.006,0), (PI/2,0,0), e, n=2, th=0, m=pmat('clock', .4, .4, alpha=1)); n = 60; h = empty('hf', (0,0,0), e); V = [(0,-.0085,0)]+[(.485*math.sin(PI*i/n),-.0085,.485*math.cos(PI*i/n)) for i in range(n+1)]
    def rf(): m_ = N('ckh'); m_.p(Base_Color=srgb('#e01c22'), Roughness=.35, Alpha=.50); return m_.m
    mesh('hf', V, [(0,i+1,i+2) for i in range(n)], mat('ckh', rf), h, False); mi = empty('mi', (0,0,0), e); hr = empty('hr', (0,0,0), e); B_ = simple('#14181c', .3, coat=.5, name='hnd'); box('m', (.026,.006,.44), (0,-.024,.17), B_, mi, .003); box('h', (.036,.006,.30), (0,-.016,.10), B_, hr, .003); cyl('c', (0,-.012,0), (0,-.034,0), .030, CHROME(), e, 40, .003); revolve('gl', [(.001,-.046),(.30,-.044),(.50,-.040)], hd_glass('#f4fafa', .02), e, 72, axis='Y'); return e, h, mi, hr
def s33(a, b):   # small site, machine half idle
    sky_hd(u0=.10, sun=(222,40)); ground((0,1), tracks=((1,4.2,.1,6),)); [house_hd(p, q) for p, q in (((-5.4,13.5,0),.2),((5.6,17,0),-.25))]; scatter(TREES, 18, (-40,40,28,52), 5, (1.1,2.0)); scatter(BUSH, 30, (-26,26,20,34), 6, (.9,1.6)); scatter(STONES, 24, (-5,5,-1,7), 3); [P_('cement_bag', (-2.9+.1*i,4.6,.18*i), .2*i, 1) for i in range(4)]; r = build((2.6,6.0,0), -2.35, 0, .38, False); reach(r, 5.2, 1.0, 10); signboard('b_small', 1.25, (-.66,.10,0), .14, 1.42); e, h, m, hr = clock_hd((.50,-.85,1.38), .80); K = hd_steel('#767d83', .4, .9, .3, 'galv', top=2.6); cyl('cp', (.50,-.76,-.1), (.50,-.76,1.1), .04, K, None, 32); t = w('s33','अर्धा')-.05; spring(h, t)
    for q in range(int(F(a))-1, int(F(b))+3): u = (q-F(a))/(F(b)-F(a)); m.rotation_euler = (0,u*PI*2.0+.4,0); hr.rotation_euler = (0,u*PI/6+.9,0); m.keyframe_insert('rotation_euler', frame=q); hr.keyframe_insert('rotation_euler', frame=q)
    cam(a, b, (-.70,-4.7,1.40), (-.02,0,1.46), (.14,-4.05,1.42), (-.02,0,1.44), 29, 3.5, (0,-.6,1.5))
def s34(a, b):   # chasing his own money
    sky_hd(u0=.10, sun=(222,40)); ground((0,1)); L = (-.45,2.0,0); office_hd(L, 0); scatter(BUSH, 12, (-14,14,8,14), 3); scatter(STONES, 14, (-4,4,-2,1.2), 4); flyover_hd(24, off=3); dx = L[0]+1.05; g = empty('nt', (dx,1.885,2.12)); sheet('b_later', .74, None, (0,0,0), (PI/2,0,0), g, m=pmat('b_later', .4, .4, wear=.12, coat=.2), n=2, th=.004); [tube('st', [(s*.30,.0,.14),(0,.01,.32)], .0022, CHROME(), g, 2) for s in (-1,1)]; fall(g, w('s34','पैसे'), .5, .16); K = hd_steel('#5d646a', .4, .8, .3, 'cabk'); box('hp', (.16,.012,.045), (dx-.40,1.95,1.42), K, None, .004); lock_hd((dx-.40,1.925,1.43), 1.7); e, rig, O = person(PAL, 'm_cell_phone_talk_01', (-.36,-.35,0), .30, F(a), 40, 'worry', .8); HP(rig); cam(a, b, (-1.05,-3.5,1.48), (.04,1,1.50), (-.42,-2.85,1.50), (.06,1,1.50), 29, 3.5, (-.25,-.1,1.6))
def s35(a, b):   # how much is it in your area?
    site(20, off=4); r = build((1.5,3.9,0), -2.38, 0, .18); play(r, [(F(a)-1,5.4,1.8,-40,8),(F(a)+34,5.7,3.9,-74,0),(F(b)+3,5.9,4.3,-76,-6)]); load(r, True); signboard('b_ask', 2.25, (-.15,-.95,0), .05, .98); P_('cone', (-1.5,-1.2,0), 1, .9); P_('cone', (1.25,-1.1,0), 2, .9); cam(a, b, (2.2,-6.4,1.35), (.05,1,1.95), (-.25,-5.5,1.15), (.05,1,1.98), 27, 4, (-.15,-1,1.4))
def dusk():      # the evening sky: orange at the horizon, deep blue above
    nt = C.scene.world.node_tree; b = next(n for n in nt.nodes if n.type == 'BACKGROUND'); src = b.inputs[0].links[0].from_socket; tc = nt.nodes.new('ShaderNodeTexCoord'); sp = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(tc.outputs['Generated'], sp.inputs[0]); r = nt.nodes.new('ShaderNodeValToRGB'); nt.links.new(sp.outputs[2], r.inputs[0]); e = r.color_ramp.elements; e[0].position = 0; e[0].color = (1,.36,.10,1); e[1].position = .75; e[1].color = (.20,.27,.62,1)
    for p, c in ((.10,(1,.45,.17,1)),(.24,(.80,.42,.34,1)),(.42,(.42,.34,.56,1))): q = e.new(p); q.color = c
    m = nt.nodes.new('ShaderNodeVectorMath'); m.operation = 'MULTIPLY'; k = nt.nodes.new('ShaderNodeVectorMath'); k.operation = 'SCALE'; k.inputs['Scale'].default_value = 1.7; nt.links.new(src, m.inputs[0]); nt.links.new(r.outputs[0], m.inputs[1]); nt.links.new(m.outputs[0], k.inputs[0]); nt.links.new(k.outputs[0], b.inputs[0])
def s36(a, b):   # yes or no? then the end card at dusk
    sky_hd('kiara_8_sunset', float(os.environ.get('U0', .62)), (32,7), 1.6, 1.4, .85, '#ffa35c', 9); dusk(); ground((0,1), tracks=((-7,5.5,.05,8),)); flyover_hd(24, off=6); P_('crane', (-20,50,0), 2.2, .95); scatter(TREES, 18, (-50,50,36,64), 5, (1.1,2.0)); scatter(BUSH, 26, (-30,30,29,42), 6, (.9,1.6)); scatter(STONES, 22, (-6,6,-3,8), 3); r = build((1.55,4.0,0), -2.38, 0, .16); reach(r, 5.9, 3.9, -72); load(r, True); HL = simple('#fff7dc', .1, coat=1, emit='#fff0c4', es=30, name='hlonhd')
    for o in r['root'].children_recursive:
        if o.type == 'MESH':
            for i, m in enumerate(o.data.materials):
                if m and m.name.startswith('pchl'): o.data.materials[i] = HL
    light('AREA', (-4.6,-5.5,4.6), 620, '#ffd9ae', 2.2, (.2,1.5,1.5)); light('AREA', (4.8,-4.0,3.6), 330, '#ffc690', 1.8, (.8,2.5,1.8)); q = Vector(at((1.55,4.0,0), -2.38, 1.3, 3.0, .9)); light('SPOT', tuple(q), 420, '#fff0c8', .1, (q.x-5,q.y-5.0,0), None, 62)
    t1, t2 = w('s36','पेमेंट')-.05, w('s36','वेळेत')-.02; pk = pbr('weathered_planks', 1.6, (.9,.8,.7), name='plk'); box('pl', (2.3,.5,.08), (0,-1.7,.80), pk, None, .012, seg=3); [P_('barrel_03', (x,-1.7,-.17), x, 1.0, None, hd_paint('#005d96', .22, .38, 'drmb', wear=1.0, top=.7)) for x in (-.78,.78)]
    for x, s, col, t in ((-.52,'हो','#0fae58',t1+.12),(.46,'नाही','#e01c22',t2+.18)): g = empty('yn', (x,-1.72,.84)); m = simple(col, .25, coat=.6, emit=col, es=.12, name='yn'+col); text3d(s, .35, m, (0,0,0), parent=g, depth=.2); spring(g, t)
    g = signboard('b_pay', 1.35, (0,-1.45,0), 0, 1.52); spring(g, t1+.02); ve = WD[-1][2]; K = [(a,(.55,-5.3,1.45),(0,0,1.50)),(ve+.12,(.10,-4.7,1.42),(0,0,1.50)),(ve+1.0,(-.2,-8.4,1.5),(.1,2,2.25)),(b,(-.35,-9.6,1.6),(.1,2,2.45))]; c = cam(a, b, K[0][1], K[0][2], K[1][1], K[1][2], 28, 4, (0,-1.7,1.4)); ip = lambda f, j: [np.interp(f, [F(k[0]) for k in K], [k[j][i] for k in K]) for i in range(3)]; c.animation_data_clear(); P0 = []
    fs = np.arange(int(F(a))-2, int(F(b))+4); A_ = np.array([ip(f,1)+ip(f,2) for f in fs]); ker = np.hanning(19); ker /= ker.sum(); A_ = np.array([np.convolve(np.pad(A_[:,i], 9, 'edge'), ker, 'valid') for i in range(6)]).T; prev = None
    for f, v in zip(fs, A_): p, t = Vector(v[:3]), Vector(v[3:]); qn = (t-p).to_track_quat('-Z','Y'); eu = qn.to_euler('XYZ', prev) if prev else qn.to_euler(); prev = eu; c.location = p; c.rotation_euler = eu; c.keyframe_insert('location', frame=f); c.keyframe_insert('rotation_euler', frame=f)
# ------------------------------------------------------------------ driver
def make(name):
    a, b = CUTS[name]; a, b = round(a*30)/30, round(b*30)/30; PR.TT[0] = a; PS_ = getattr(PSX, 'PS', None); reset(); PR.BB.clear(); bpy.app.handlers.frame_change_pre.clear(); setup(); PH.RANGE[:] = [1, round((b-a)*30)+1]; PH._CNT[0] = int(name[1:])*10; globals()[name](a, b); s = C.scene; c = s.cycles
    s.render.use_motion_blur = True; s.render.motion_blur_shutter = .45; s.render.motion_blur_position = 'CENTER'; c.max_bounces = 6; c.diffuse_bounces = 2; c.glossy_bounces = 3; c.transmission_bounces = 4; c.transparent_max_bounces = 24; c.sample_clamp_indirect = 3; c.use_light_tree = name == 's36'; c.adaptive_threshold = .03; c.filter_width = 1.35; s.render.use_persistent_data = True
    cu = s.cycles_curves; cu.shape = 'RIBBONS'; cu.subdivisions = 2; return a, b
def exr(s): im = s.render.image_settings; im.file_format = 'OPEN_EXR'; im.color_depth = '16'; im.exr_codec = 'DWAA'; im.color_mode = 'RGB'
if __name__ == '__main__':
    name, mode, out = sys.argv[1:4]; t0 = time.time(); a, b = make(name); s = C.scene; exr(s); print(name, 'built %.1fs' % (time.time()-t0), len(D().objects), 'objs', flush=True)
    if mode == 'still':
        W_, H_, n = [int(x) for x in sys.argv[5:8]] if len(sys.argv) > 7 else (360, 640, 8); s.render.resolution_x, s.render.resolution_y, s.cycles.samples = W_, H_, n; U = [.80] if sys.argv[4] == 'mid' else [float(x[1:]) if x[0] == 'u' else (float(x)-a)/(b-a) for x in sys.argv[4].split(',')]
        for i, u in enumerate(U): t1 = time.time(); k = int(round(F(a+(b-a)*u))); s.frame_set(k); s.render.filepath = out.replace('.png', f'_{i}.exr') if len(U) > 1 else out.replace('.png', '.exr'); bpy.ops.render.render(write_still=True); print(f'  {name} f{k} {time.time()-t1:.1f}s', flush=True)
    else:
        W_, H_, n = [int(x) for x in sys.argv[4:7]]; R_ = sys.argv[7:]; s.render.resolution_x, s.render.resolution_y, s.cycles.samples = W_, H_, n; s.frame_start = int(R_[0]) if R_ else 1; s.frame_end = int(R_[1]) if R_ else round(b*30)-round(a*30); s.frame_step = int(R_[2]) if len(R_) > 2 else 1; s.render.use_overwrite = False; s.render.use_placeholder = False; os.makedirs(out, exist_ok=True); s.render.filepath = f'{out}/{name}_'; last = [time.time()]
        def post(*_): print(f'  f{s.frame_current} {time.time()-last[0]:.1f}s', flush=True); last[0] = time.time()
        bpy.app.handlers.render_write.append(post); bpy.ops.render.render(animation=True); print(name, 'DONE %.0fs' % (time.time()-t0), flush=True)
