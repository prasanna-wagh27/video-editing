"""22 shots of the olakhiche-kaam reel. usage: python3 scenes.py <shot> still <out.png> <sec,sec..> [w h spp] | python3 scenes.py <shot> render <outdir> [w h spp] [f0 f1 [step]]
Times are absolute voiceover seconds. Every 2nd frame is rendered (grade.py rebuilds the in-betweens) except the windows listed in render_all.sh."""
import sys, os, json, time; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from props import *
CUTS = {k: tuple(v) for k, v in json.load(open(HERE+'/shots.json'))['cuts'].items()}; CUTS['photo'] = (0, 1)
T0 = 0
def F(t): return (t-T0)*30+1
P = people.person; CON_, CLI, FR = 'v14', 'v07', 'sachin'   # contractor, client, friend
def pop(o, t, d=.2, s=1.0): J.popin(o, F(t), d*30, s)
def drop(o, t, h=.5, d=.20):
    """fall from h above the current place, landing at time t"""
    x, y, z = o.location; f = F(t); s0 = tuple(o.scale)
    for q in range(6): u = q/5; o.location = (x, y, z+h*(1-u*u)); o.keyframe_insert('location', frame=f-d*30*(1-u))
    J.linear(o)
    for ff, v in ((f-d*30-1, 0), (f-d*30, 1)): o.scale = tuple(a*v for a in s0); o.keyframe_insert('scale', frame=ff)
def slide(o, t, frm, d=.35):
    """ease in from offset frm, resting at time t"""
    L = Vector(o.location); f = F(t)
    for q in range(8): u = q/7; o.location = L+Vector(frm)*(1-u)**2.2; o.keyframe_insert('location', frame=f-d*30*(1-u))
    J.linear(o)
def key_(loc, e=110, col='#ffe6c8', s=2.2, tgt=(0,0,1.2)): return light('AREA', loc, e, col, s, tgt)
DAY = dict(elev=30, az=222, strength=.10, dust=1.6, clouds=.55, sun_strength=4.6)
EVE = dict(elev=9, az=236, strength=.12, dust=2.2, clouds=.6, sun_strength=3.4, ccol='#ffcfa8')
DULL = dict(elev=36, az=215, strength=.095, dust=4, clouds=.9, sun_strength=1.5, sun_size=20, sat=.5, ccol='#cfd4d8')
def duo(a, ca, cb, x=.44, y=0, ra=.95, rb=-.95, oa=10, ob=20):
    """contractor left, client right"""
    return P(CON_, ca, (-x,y,0), ra, F(a), oa), P(CLI, cb, (x,y,0), rb, F(a), ob)
def tabletop(stage, w=1.7, d=1.05, dy=2.6, sk=DAY, **k):
    r = behind(plot, stage, dy=dy, props=False, trees=True, **k); table(w, d); sky(**sk); key_((-1.2,-1.5,1.5), 20, '#ffe6c4', 1.0, (0,0,.1)); return r
def s01(a, b):
    plot('none'); sky(**DAY); duo(a, 'm_gestic_talk_relaxed_01', 'm_gestic_listen_accept_01', .46, 0, .75, -.80, 30, 10); P(FR, 'm_gestic_listen_relaxed_01', (.05,.85,0), 0, F(a), 12)
    key_((-2.4,-4.0,2.8), 95); camera([(F(a), (.55,-4.15,1.42), (.02,0,1.32)), (F(b), (.12,-3.25,1.50), (.0,0,1.40))], 32, 4, 3.6)
def s02(a, b):
    tabletop('half'); B = env.stack((0,-.04,0), 6, (2,1), 0, None, 1.5); r = np.random.default_rng(2)
    for i, o in enumerate(B[5:0:-2]):   # half of the 6 x 50,000 bundles is pulled off the table
        f = F(4.54)+i*6; J.fly(o, [tuple(o.location), (o.location.x+.15,-.25,.42), (1.35+.1*i,-.55,.38)], f, f+16, (.4,.9,1.1), False)
        for ff, v in ((f+15, o.scale[0]), (f+16, .001)): o.scale = (v,)*3; o.keyframe_insert('scale', frame=ff)
    chai((-.42,.18,0)); camera([(F(a), (-.42,-1.05,.42), (0,-.03,.06)), (F(4.4), (-.12,-1.02,.36), (.02,-.04,.06)), (F(b), (.10,-.98,.33), (0,-.05,.05))], 34, 5.6, empty('fo', (0,-.10,.05)))
def s03(a, b):
    plot('none'); sky(**DAY); A, B = duo(a, 'm_gestic_listen_accept_01', 'm_gestic_talk_relaxed_01', .92, -.1, .75, -.75); P(FR, 'm_gestic_presentation_right_01', (0,.25,0), .05, F(a), 8)
    key_((-2.6,-5.2,3), 130); camera([(F(a), (-1.1,-5.6,1.45), (.02,.2,1.42)), (F(b), (.3,-4.6,1.50), (.02,.2,1.40))], 31, 5.6, 5.0)
def s04(a, b):
    tabletop('none', dy=2.4); wbox((0,-.02,0), 'ॲडव्हान्स', F(10.98)); chai((.36,.14,0)); chai((-.38,.10,0))
    for who, c, x, rt, o in ((CON_,'m_gestic_shrug_01',-.62,.7,2),(CLI,'m_gestic_laugh_low',.62,-.7,14)): P(who, c, (x,1.7,-.78), rt, F(a), o)
    camera([(F(a), (.40,-1.02,.40), (0,.05,.17)), (F(10.7), (.22,-1.0,.44), (0,.03,.15)), (F(b), (-.04,-.72,.66), (0,.0,.07))], 34, 4.5, empty('fo', (0,-.10,.10)))
def s05(a, b):
    tabletop('none', dy=2.4); clip('list', (0,.02,0), .06, .46); p = pen((.33,-.14,.006), 1.2); chai((-.40,.22,0))
    for q in range(9): u = q/8; p.location = (.33+.16*u*u,-.14-.30*u*u,.006); p.rotation_euler = (9*u*u,0,1.2-.3*u); p.keyframe_insert('location', frame=F(14.05)+q*2.2); p.keyframe_insert('rotation_euler', frame=F(14.05)+q*2.2)
    camera([(F(a), (-.16,-.76,.86), (.0,.08,.0)), (F(b), (.10,-.86,.78), (.01,-.02,.0))], 36, 5.6, empty('fo', (0,0,0)))
def crew(a): 
    P('operator', 'm_gestic_talk_right_01', (1.0,2.55,0), 2.4, F(a), 10); P('operator', 'm_idle_neutral_03', (2.5,2.6,0), 2.9, F(a), 40)
def s06(a, b):
    R = plot('half'); sky(**DAY); mixer((3.0,.9,0), .4); barrow((-1.55,.55,0), .5); crew(a); P(CON_, 'm_gestic_presentation_left_01', (-.35,0,0), .25, F(a), 6)
    for i, e in enumerate(R['a'][:3]): drop(e, 15.25+i*.34, .45, .2)
    key_((-2.8,-5.0,3), 130); camera([(F(a), (-1.4,-5.4,1.6), (.30,1,1.42)), (F(b), (-.4,-4.7,1.55), (.38,1,1.42))], 30, 5.6, 6.4)
def s07(a, b):
    plot('half'); sky(**DAY); scaffold(.2, 3.6, 2.8, 2.6); P(CLI, 'm_gestic_talk_right_01', (.42,0,0), -.55, F(a), 12); P(CON_, 'm_gestic_listen_accept_01', (-.46,.1,0), .75, F(a), 10); P('operator', 'm_idle_neutral_03', (2.1,2.0,0), -.4, F(a), 40)
    key_((-2.6,-4.6,2.8), 110); camera([(F(a), (.70,-4.7,1.50), (.10,.3,1.42)), (F(b), (.05,-3.6,1.52), (.02,.2,1.38))], 32, 5, 4.6)
def s08(a, b):
    plot('one', props=False); sky(**DAY); C_ = compound(1.6); t_ = tank((-3.6,7.4,3.45)); P(CLI, 'm_gestic_talk_excited_01', (-1.05,-2.5,0), .55, F(a), 24); bricks((3.4,.2,0), 5, 3, 5, .2)
    for i, e in enumerate(C_): drop(e, 21.50+i*.10, 1.1, .2)
    drop(t_, 22.62, 1.3, .22); w = box('bal', (3.9,.10,.75), (1.9,3.05,3.55), brick('#9a5138', sc=.9), None, .006); drop(w, 22.85, 1.2, .2)
    key_((-3.4,-6.6,3), 150, tgt=(-1,-2.5,1.2)); camera([(F(a), (1.0,-7.5,1.70), (-.05,1,2.05)), (F(b), (.6,-8.0,1.90), (.0,1,2.15))], 30, 7, 8.5)
def s09(a, b):
    R = plot('grow'); sky(**DAY); compound(1.6); tank((-3.6,7.4,3.45)); P(CON_, 'm_gestic_thoughtful_01', (-.95,-2.4,0), 2.7, F(a), 20); mixer((3.6,-.1,0), .4)
    for i, e in enumerate(R['b']): drop(e, 23.72+i*.21, 1.0, .2)
    camera([(F(a), (1.1,-8.2,1.3), (.35,1,2.2)), (F(b), (.4,-9.7,1.9), (.30,1,2.75))], 30, 8, 9.5)
def s10(a, b):
    tabletop('done', dy=2.4); c = clip('bill', (0,.03,0), -.05, .48); slide(c, 26.35, (.1,-1.5,0), .55); p = pen((.36,-.02,.006), 1.3); chai((-.42,.20,0))
    camera([(F(a), (.20,-.98,.74), (.0,.06,.0)), (F(b), (.03,-.80,.74), (.0,-.02,.0))], 36, 5.6, empty('fo', (0,0,0)))
def s11(a, b):
    plot('done', props=False); sky(**DAY); t = table(1.35, .75); t.location = (.05,-.85,.80); P(CLI, 'm_gestic_presentation_right_01', (.30,-.12,0), -.12, F(a), 14); P(CON_, 'm_gestic_listen_sad_01', (-.70,.05,0), .45, F(a), 20)
    c = clip('bill', (-.36,-.90,.80), .08, .26); B = env.stack((.24,-.95,.80), 3, (3,1), .0, None, 1.25)
    for i, o in enumerate(B): drop(o, 29.10+i*.17, .45, .18)
    key_((-2.2,-4.2,2.8), 95); camera([(F(a), (.55,-3.75,1.62), (-.08,0,1.36)), (F(28.8), (.30,-3.5,1.62), (-.08,-.1,1.32)), (F(b), (.12,-3.1,1.72), (-.02,-.45,1.16))], 32, 4.5, empty('fo', (.0,-.5,1.1)))
def s12(a, b):
    plot('done', props=False); sky(**DAY); duo(a, 'm_gestic_listen_sad_01', 'm_gestic_talk_excited_01', .50, 0, 1.0, -1.0, 20, 50); key_((-2.4,-4.4,2.8), 95); camera([(F(a), (-.75,-4.3,1.48), (0,0,1.40)), (F(b), (-.45,-3.9,1.48), (0,0,1.40))], 32, 4, 4.1)
def s13(a, b):
    plot('done', props=False); sky(**DAY); P(CLI, 'm_gestic_talk_right_01', (.10,0,0), -.12, F(a), 40); P(CON_, 'm_idle_neutral_01', (-.40,-1.15,0), PI-.25, F(a), 12)
    key_((1.9,-3.0,2.6), 70, tgt=(0,0,1.4)); camera([(F(a), (.16,-2.95,1.62), (.02,0,1.46)), (F(b), (.10,-2.55,1.62), (.05,0,1.49))], 33, 2.8, empty('fo', (.10,-.1,1.6)))
def phone_(es=1.0, w=.36, fn='chat_bg.png'):
    e = empty('ph', (0,0,w*2.06/2+.012), None, (-.07,0,0)); h = w*2.06; box('b', (w,.026,h), (0,0,0), simple('#1b1d21', .25, .8, name='phb'), e, .030, seg=4); box('g', (w*.965,.004,h*.982), (0,-.0125,0), simple('#050607', .12, name='phg', spec=.3), e, .002); scr(fn, w*.925, h*.955, (0,-.0152,0), e, es); return e
def s14(a, b):
    tabletop('done', dy=2.4, sk=DULL); e = phone_(fn='search.png'); box('st', (.22,.10,.03), (0,.025,.014), BLK(), None, .008); camera([(F(a), (.22,-1.12,.44), (0,0,.385)), (F(b), (.04,-.90,.44), (0,0,.40))], 34, 4, 1.0)
def s15(a, b):
    plot('done', props=False); sky(**DULL); P(CON_, 'm_gestic_listen_sad_01', (0,0,0), .12, F(a), 40); P(CLI, 'm_idle_neutral_03', (1.15,2.0,0), 2.75, F(a), 20)
    key_((-1.8,-3.0,2.5), 60, '#e8eef4', 1.8, (0,0,1.4)); camera([(F(a), (.50,-2.75,1.55), (.04,0,1.46)), (F(b), (.22,-2.05,1.58), (.03,0,1.51))], 35, 2.8, 2.5)
def s16(a, b):
    plot('done', trees=True); sky(**EVE); h = helmet((0,-.05,.02), (0,0,.5)); trowel((-.22,-.22,.03), -.5); trowel((.25,.12,.03), .9)
    for f, z, r in ((F(38.50),.62,-.7),(F(38.72),.02,-.25),(F(38.80),.09,.18),(F(38.90),.02,.10),(F(39.0),.035,-.06),(F(39.1),.02,0)): h.location = (0,-.05,z); h.rotation_euler = (r,r*.6,.5); h.keyframe_insert('location', frame=f); h.keyframe_insert('rotation_euler', frame=f)
    env.clods(None, 26, (.6,.45,.0), (.008,.03), None, .01); key_((-1.0,-1.6,1.3), 16, '#ffd9b0', .9, (0,0,.1)); camera([(F(a), (.30,-1.40,.42), (0,0,.16)), (F(b), (.10,-1.22,.36), (0,0,.13))], 34, 4, 1.3)
def s17(a, b):
    tabletop('done', dy=2.4, sk=EVE); e = cage((0,0,0), '₹१,५०,०००', F(39.68), F(39.95)); [env.bundle((((i % 2)-.5)*.004,.012-.0*i,.031+i*.0355), .04*((i*5) % 3-1), e, 1.55) for i in range(3)]
    camera([(F(a), (-.34,-1.02,.46), (0,0,.19)), (F(b), (-.12,-.86,.40), (0,0,.18))], 34, 4.5, empty('fo', (0,-.10,.18)))
def photo(a, b):
    plot('none', props=False); sky(**DAY); A = P(CON_, 'm_gestic_laugh_low', (-.27,0,0), .22, F(a), 20); B = P(FR, 'm_gestic_laugh_low', (.27,.02,0), -.22, F(a), 60); key_((-1.8,-3.4,2.5), 70); camera([(F(a), (0,-2.35,1.55), (0,0,1.42)), (F(b), (0,-2.35,1.55), (0,0,1.42))], 36, 4, 2.3)
def s18(a, b):
    tabletop('done', dy=2.4, sk=DULL); e = empty('fr', (0,.02,.0), None, (-.14,0,.05)); W, H = .36, .44; m = WOOD('#8a5226', 4, .3); f = empty('fi', (0,0,H/2+.03), e, (PI/2,0,0)); box('bk', (W+.05,H+.05,.012), (0,0,-.012), m, f, .003)
    for a_ in ((W+.07,.04,.03,0,H/2+.013),(W+.07,.04,.03,0,-H/2-.013),(.04,H+.066,.03,W/2+.013,0),(.04,H+.066,.03,-W/2-.013,0)): box('b', a_[:3], (a_[3],a_[4],.004), m, f, .007)
    card(UI+'/photo.png', W, H, (0,0,-.002), (0,0,0), f, rough=.35); k = card(crack(), W, H, (0,0,.010), (0,0,0), f, alpha=True, rough=.1); f0 = F(42.0)
    for ff, hid in ((F(a), True), (f0-1, True), (f0, False)): k.hide_render = hid; k.keyframe_insert('hide_render', frame=ff)
    for ff, r in ((F(41.55),-.14),(F(41.85),.34),(f0,-.16),(f0+3,-.05),(f0+6,-.14)): e.rotation_euler = (r,0,.05); e.keyframe_insert('rotation_euler', frame=ff)
    chai((-.38,.16,0)); camera([(F(a), (.30,-1.10,.44), (0,0,.25)), (F(b), (.04,-.88,.36), (0,0,.255))], 34, 4, empty('fo', (0,0,.25)))
def s19(a, b):
    env.ground(tint='#cfae86', site=60, flat=.35, tracks=False, green=0, center=(0,0)); env.hills(haze='#d9c9b6', base='#66713f'); env.house((-1.6,6.6,0), 0, '#8fb3a6', 7, 5, 3.2, '#8a4a2a', 'slab'); env.tree('mango1', (5.0,8.0,0), 7); env.tree('neem1', (-7.4,9.5,0), 7); bricks((3.0,2.6,0)); sky(**{**DAY, 'elev': 24})
    A = P(CON_, 'm_gestic_talk_relaxed_01', (-.46,0,0), .85, F(a), 30); B = P('v08', 'm_gestic_listen_relaxed_01', (.46,0,0), -.85, F(a), 15); key_((-2.4,-4.2,2.8), 100)
    camera([(F(a), (-.7,-4.6,1.46), (0,0,1.42)), (F(b), (-.15,-3.9,1.50), (0,0,1.42))], 32, 4, 4.1)
def s20(a, b):
    tabletop('half', dy=2.4); w = .36; e = phone_(1.0, w); box('st', (.22,.10,.03), (0,.025,.014), BLK(), None, .008); S = w*.925/720; H = w*2.06*.955; sz = json.load(open(UI+'/sizes.json')); y = 240
    for n, t, side in (('msg1',46.58,1),('msg2',47.40,1),('msg3',48.84,-1)):
        k = 1.22; pw, ph = sz[n][0]*k, sz[n][1]*k; x = (720-26-pw/2 if side > 0 else 26+pw/2); o = scr(n+'.png', pw*S, ph*S, ((x-360)*S,-.0162,H/2-(y+ph/2)*S), e); o.visible_shadow = False; pop(o, t, .2); y += ph+26
    for i, o in enumerate(env.stack((.30,-.12,0), 2, (1,1), .30, None, 1.45)): drop(o, 49.45+i*.16, .4, .18)
    pen((-.30,-.16,.006), .5); camera([(F(a), (-.30,-1.34,.50), (.03,0,.35)), (F(47.2), (-.06,-1.02,.47), (0,0,.42)), (F(48.9), (.0,-.99,.45), (0,0,.40)), (F(b), (.14,-1.16,.47), (.05,0,.355))], 34, 5, empty('fo', (0,-.03,.38)))
def s21(a, b):
    tabletop('done', dy=2.4); bu = bubble('तोंडी शब्द'); bu.location = (0,.02,.34); f1 = F(51.60); pop(bu, 50.62, .22)
    for q in range(7): u = q/6; bu.location = (.10*u,.02,.34-.42*u*u); bu.rotation_euler = (0,.9*u,0); bu.keyframe_insert('location', frame=f1+9*u); bu.keyframe_insert('rotation_euler', frame=f1+9*u)
    J.linear(bu); [(setattr(bu, 'scale', (v,)*3), bu.keyframe_insert('scale', frame=ff)) for ff, v in ((f1+4,1),(f1+9,.001))]
    c = clip('deal', (0,.02,0), .0, .46); slide(c, 52.15, (-.2,-1.0,0), .42); st = empty('st', (.02,-.12,.5)); revolve('sb', [(.001,0),(.060,0),(.060,.020),(.024,.034),(.016,.08),(.030,.108),(.025,.13),(.001,.136)], WOOD('#b5702f', 6, .35), st, 40, axis='Z')
    key(st, 'location', [(F(a), (.55,-.5,.5)), (F(52.25), (.55,-.5,.5)), (F(52.62), (.02,-.055,.18)), (F(52.77), (.02,-.055,.012)), (F(52.90), (.02,-.055,.012)), (F(53.2), (.10,-.25,.24)), (F(53.5), (.5,-.6,.45))]); mk = label('पक्का\nव्यवहार', .044, (.02,-.055,.0124), (0,0,.16), '#1d6b3a', None, 'Anek-700.ttf', border='#1d6b3a', bg='#f6f2e6', rough=.8, pad=(.4,.12)); J.popin(mk, F(52.80), 2)
    camera([(F(a), (.12,-1.12,.46), (0,0,.27)), (F(51.5), (.02,-1.05,.46), (0,0,.27)), (F(52.2), (.0,-.86,.76), (0,.02,.02)), (F(b), (-.02,-.80,.74), (0,0,.0))], 35, 5.6, empty('fo', (0,-.02,.06)))
def s22(a, b):
    plot('done', props=False); sky(**EVE); duo(a, 'm_gestic_listen_accept_01', 'm_gestic_talk_relaxed_01', .50, -.4, .70, -.75, 6, 40); P(FR, 'm_claphands_01', (.02,.55,0), 0, F(a), 12)
    key_((-2.6,-5.0,3), 130, '#ffe0bd', 2.4, (0,-.3,1.2)); camera([(F(a), (-.5,-4.9,1.42), (0,0,1.62)), (F(b), (.15,-6.3,1.70), (.05,0,2.05))], 31, 5.6, 5.2)
# ------------------------------------------------------------------ driver
def make(name):
    global T0
    a, b = CUTS[name]; T0 = a; J.T0 = a; reset(); bpy.app.handlers.frame_change_pre.clear(); setup()
    c = C.scene.cycles; c.use_light_tree = False; c.transparent_max_bounces = 8; c.max_bounces = 3; c.glossy_bounces = 1; c.use_adaptive_sampling = False   # 12% faster, same noise
    globals()[name](a, b); return a, b
if __name__ == '__main__':
    name, mode, out = sys.argv[1:4]; t0 = time.time(); a, b = make(name); s = C.scene; print(name, 'built %.1fs' % (time.time()-t0), len(bpy.data.objects), 'objs', flush=True)
    if mode == 'still':
        w, h, n = [int(x) for x in sys.argv[5:8]] if len(sys.argv) > 7 else (360, 640, 12); s.render.resolution_x, s.render.resolution_y, s.cycles.samples = w, h, n
        for i, t in enumerate(float(x) for x in sys.argv[4].split(',')): t1 = time.time(); s.frame_set(int(round(F(t)))); s.render.filepath = out.replace('.png', f'_{i}.png'); bpy.ops.render.render(write_still=True); print(f'  {t} {time.time()-t1:.1f}s', flush=True)
    else:
        w, h, n = [int(x) for x in sys.argv[4:7]] if len(sys.argv) > 6 else (720, 1280, 8); s.render.resolution_x, s.render.resolution_y, s.cycles.samples = w, h, n; vl = s.view_layers[0]; vl.use_pass_vector = True; vl.use_pass_z = True; im = s.render.image_settings
        try: im.media_type = 'MULTI_LAYER_IMAGE'
        except Exception: pass
        im.file_format = 'OPEN_EXR_MULTILAYER'; im.color_depth = '16'; im.exr_codec = 'ZIP'; W = sys.argv[7:]
        s.frame_step = int(W[2]) if len(W) > 2 else 2; s.frame_start = int(W[0]) if W else 1; s.frame_end = int(W[1]) if W else int(math.ceil((b-a)*30))+1
        s.render.use_overwrite = False; s.render.use_placeholder = False; os.makedirs(out, exist_ok=True); s.render.filepath = f'{out}/{name}_'; last = [time.time()]
        def post(*_): print(f'  f{s.frame_current} {time.time()-last[0]:.1f}s', flush=True); last[0] = time.time()
        bpy.app.handlers.render_write.append(post); bpy.ops.render.render(animation=True); print(name, 'DONE %.0fs' % (time.time()-t0), flush=True)
