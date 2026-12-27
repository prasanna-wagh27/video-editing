"""33 shots of the prasanna-bus reel. usage: python3 scenes.py <shot> still <out.png> <sec,sec..> [w h spp] | python3 scenes.py <shot> render <outdir> [w h spp] [f0 f1 [step]]
Times are absolute voiceover seconds. Shots in FAST are rendered at every frame, the rest at every 2nd (grade.py rebuilds the in-betweens)."""
import sys, os, json, time; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sets import *
CUTS = {k: tuple(v) for k, v in json.load(open(HERE+'/shots.json'))['cuts'].items()}; FAST = {'s01', 's02', 's03', 's04', 's05', 's08', 's12', 's15', 's20', 's21', 's23', 's24', 's25', 's26', 's28', 's33'}; T0 = 0
OWN, DR1, DR2, CLN = 'sachin', 'v08', 'kaka2', 'v10'
def F(t): return (t-T0)*30+1
def fill(*_, **__): pass
def linear(o): J.linear(o)
def pop(o, t, d=.2, s=1.0): J.popin(o, F(t), d*30, s)
def drop(o, t, h=.5, d=.20):
    """fall from h above the current place, landing at time t"""
    x, y, z = o.location; f = F(t); s0 = tuple(o.scale)
    for q in range(6): u = q/5; o.location = (x, y, z+h*(1-u*u)); o.keyframe_insert('location', frame=f-d*30*(1-u))
    J.linear(o)
    for ff, v in ((f-d*30-1, 0), (f-d*30, 1)): o.scale = tuple(a*v for a in s0); o.keyframe_insert('scale', frame=ff)
def slide(o, keys):
    """keys [(t, loc)] eased"""
    key(o, 'location', [(F(t), p) for t, p in keys])
def gone(o, t, d=.12):
    s0 = tuple(o.scale)
    for f, v in ((F(t), 1), (F(t+d), .001)): o.scale = tuple(a*v for a in s0); o.keyframe_insert('scale', frame=f)
def studio(wall=None, seed=3, warm='#fff1dc', k=1.0, w=2.6, d=1.9, sun=3.6):
    """bright terrace table with a sunny garden behind it"""
    r = np.random.default_rng(seed); sky(**{**SUNNY, 'az': 236}); plane('gr', -120, 120, -20, 160, -.90, GRASS()); plane('pv', -9, 9, -8, 3.2, -.80, textured('paving-color.jpg', 'paving-normal.jpg', .6, .8, '#d8cdb8', .7, 'FLAT', .8)); kb = empty('kb', (0,0,-.86)); table(w, d, '#e2b784')
    for i in range(16): env.tree(('bush1','bush2')[i % 2], (-6+i*.8+r.uniform(-.2,.2), 4.4+r.uniform(-.2,.3), -.9), r.uniform(1.0,1.5))
    for i in range(16): env.tree(('neem1','mango1','neem2','mango2')[(i+seed) % 4], (-15+i*2.0+r.uniform(-.6,.6), 10+(i % 3)*3+r.uniform(-.8,.8), -.9), r.uniform(5,8))
    flowers(-5, 5, 3.4, 4.1, 90, seed); [o.location.__setitem__(2, o.location.z-.85) for o in D().objects if o.name.startswith('fl')]; light('AREA', (-1.2,-1.6,1.6), 16*k, warm, 1.2, (0,0,.1))
def tag(s, loc, col=NAVY, size=.05, rot=(PI/2-.35,0,0), t=None, parent=None, fg='#ffffff'):
    """small standing name plate"""
    e = empty('tag', loc, parent); label(s, size, (0,0,size*.9), rot, fg, e, bg=col, pad=(.42,.12)); 
    if t is not None: pop(e, t)
    return e
def flyout(x, y, z, n, t0, t1, to, seed=0, s=1.0):
    """loose notes leaving a place one after another"""
    r = np.random.default_rng(seed)
    for i in range(n):
        o = note_sheet(None, r.uniform(.15,.5)); o.scale = (s,)*3; t = t0+(t1-t0)*i/max(1, n-1); e = (to[0]+r.uniform(-.15,.15), to[1]+r.uniform(-.15,.15), to[2]+r.uniform(-.1,.15)); J.fly(o, ((x,y,z), ((x+e[0])/2+r.uniform(-.1,.1), (y+e[1])/2, max(z,e[2])+r.uniform(.1,.3)), e), F(t), F(t+.75), (r.uniform(.5,2),r.uniform(.5,2),r.uniform(-1,1)))
from env import note_sheet, stack, bundle
# ------------------------------------------------------------------ hook
def s01(a, b):   # bus charges at a road-level camera and sweeps past
    sky(**ROAD); highway(-110, 70); e, h = bus((-17.5,2.5,0), 0, .6, .45); fill(e, 13, 5, 4, 300); roll(e, h, F(a), F(b)+2, 18.5/36); lamps((-20,14))
    camera([(F(a), (9.6,5.6,.50), (-11,2.75,2.5)), (F(a)+20, (9.9,5.8,.55), (-2.5,2.9,2.4)), (F(b)+1, (10.8,6.2,.75), (5.4,3.0,2.2))], 34)
def s02(a, b):   # tracking the name along the side
    sky(**ROAD); highway(-70, 110); v = .85; e, h = bus((0,2.5,0), 0, .6, .45); fill(e, 0, 11, 4.2, 520); roll(e, h, F(a), F(b)+2, v); lamps((14,48)); n = F(b)-F(a)
    camera([(F(a), (3.4,10.9,1.25), (1.5,3.6,1.75)), (F(b), (v*n-.6,10.6,1.55), (v*n+.3,3.6,1.85))], 25); linear(C.scene.camera)
def s03(a, b):   # crane up behind it: long open road
    sky(**ROAD); highway(-70, 190); v = .60; e, h = bus((0,2.5,0), 0, .6, .45); fill(e, 9, 10.5, 4.5, 560); roll(e, h, F(a), F(b)+2, v); lamps((14,48)); n = F(b)-F(a)
    camera([(F(a), (13.2,9.0,1.3), (3.0,2.8,2.0)), (F(a)+n*.5, (v*n*.5+11.5,9.8,3.0), (v*n*.5+1.2,2.4,1.9)), (F(b), (v*n+10.8,10.2,5.2), (v*n+.3,2.2,1.5))], 31)
def s04(a, b):   # cabin: five open, empty berths
    cabin({(1,'R',0),(1,'R',1),(2,'R',0),(2,'R',1),(3,'R',0)}, cold=4.5); camera([(F(a), (-.20,.15,1.36), (.62,3.1,1.02)), (F(b), (-.20,1.75,1.30), (.66,4.3,1.0))], 19)
def s05(a, b):   # notes leave the owner's wallet for the bus
    studio('#7f8794'); e, h = toy((.16,.36,0), PI+.35, .060); w = wallet((-.10,-.22,0), .12, 1.35); bs = [bundle((0,0,0), 0, None, .9) for i in range(1)]; [D().objects.remove(q) for q in bs]
    for i in range(5): o = note_sheet(None, .05); o.parent = w; o.rotation_euler = (PI/2+(i-2)*.03,0,(i-2)*.03); o.location = (.004*(i-2),(i-2)*.005,.100+.006*i); gone(o, 7.2+i*.42, .06)
    flyout(-.10,-.22,.20, 7, 7.18, 8.9, (.16,.33,.16), 2); tag('मालकाचा खिसा', (-.10,-.40,0), '#5a2f1a', .042, t=7.18)
    camera([(F(a), (-.34,-1.20,.60), (0,.02,.11)), (F(b), (-.12,-1.04,.50), (.02,.02,.12))], 33, 5.6, 1.2)
def s06(a, b):
    studio('#8b8794', 5); e, h = toy((0,.10,0), 0, .066); key(e, 'rotation_euler', [(F(a), (0,0,PI+.95)), (F(b)+4, (0,0,PI+.35))]); calc((.34,-.22,0), -.25, '0'); card(J.paper('हिशोब', [('गल्ला','?'),('खर्च','?'),('कर्ज','?'),('नफा','?')]), .27, .36, (-.26,-.20,.003), (0,0,.16), rough=.8); cyl('pen', (-.10,-.30,.008), (-.05,-.12,.008), .0055, simple('#143f9c', .25, coat=1, name='penb'), None, 14, .002)
    camera([(F(a), (.12,-1.32,.80), (0,-.02,.08)), (F(b), (-.04,-1.12,.62), (0,.0,.10))], 32, 5.6, 1.25)
# ------------------------------------------------------------------ the deal
def s07(a, b):   # delivery: new bus, garland, owner
    sky(**SUNNY); yard(); e, h = bus((.8,2.9,0), PI, .25, .25); G_ = lambda W_, z0, sag: [(.8-front(y, z0-sag*(1-(y/W_)**2))-.05, 2.9-y, z0-sag*(1-(y/W_)**2)) for y in np.linspace(-W_, W_, 25)]; J.garland(G_(.98, 3.06, .20), None, .05); J.garland(G_(.70, 1.06, .16), None, .05)
    q, k, _ = P(OWN, 'm_claphands_01', (-7.35,-1.35,0), -.42, F(a), 10); look(k, -.42, -.05, -.1); light('AREA', (-9.5,-5,3.4), 260, '#ffe9cf', 2.4, (-6,1,1.4))
    camera([(F(a), (-11.6,-7.6,1.2), (-4.2,1.6,2.0)), (F(b), (-9.9,-5.7,1.45), (-5.4,1.2,1.72))], 30, 8, 5.4)
def s08(a, b):   # 16 lakh own + 64 lakh loan
    studio('#8b8794', 4); e, h = toy((0,.50,0), PI+.0, .078); S1 = stack((-.32,-.05,0), 4, (1,1)); S2 = stack((.18,-.03,0), 16, (2,2)); [drop(o, 16.25+i*.16, .35, .16) for i, o in enumerate(S1)]; [drop(o, 18.0+i*.075, .35, .16) for i, o in enumerate(S2)]
    tag('स्वतःचे १६ लाख', (-.32,-.22,0), '#1f6b4a', .042, t=16.6); tag('बँकेचं कर्ज ६४ लाख', (.18,-.24,0), '#a8281f', .042, t=18.5)
    camera([(F(a), (-.34,-1.40,.72), (-.10,.04,.12)), (F(18.0), (-.14,-1.44,.66), (-.07,.06,.13)), (F(b), (.02,-1.40,.60), (-.06,.06,.13))], 31, 5.6, 1.4)
def s09(a, b):   # 450 km
    studio('#8b8794', 6); f = routemap(); e, h = toy((0,0,.008), 0, .026, .8, .6); K = 26
    for i in range(K+1): u = i/K; uu = .10+.80*(u*u*(3-2*u)); x, y, r = f(uu); e.location = (x,y,.008); e.rotation_euler = (0,0,r); t = F(a+.05+(b-a-.1)*u); e.keyframe_insert('location', frame=t); e.keyframe_insert('rotation_euler', frame=t); [(setattr(w, 'rotation_euler', (0,uu*90,0)), w.keyframe_insert('rotation_euler', frame=t)) for w in h]
    linear(e); [linear(w) for w in h]; pin((*f(0)[:2],.006), 'सुरुवात', '#1f6b4a'); pin((*f(1)[:2],.006), '४५० किमी'); camera([(F(a), (-.35,-1.55,.95), (.0,-.18,0)), (F(b), (.18,-1.22,1.20), (0,.10,0))], 30, 5.6, 1.6)
def s10(a, b):   # 28 trips
    studio('#8b8794', 5); e, at = month()
    for i in range(28): k = tick(at(i), e, .55); pop(k, 22.62+i*.036, .12, 1.0)
    t, h = toy((.44,.30,0), PI/2+.25, .040); camera([(F(a), (-.12,-.98,1.12), (0,-.02,0)), (F(b), (.05,-.86,1.00), (0,.0,0))], 33, 5.6, 1.35)
ORDER = [0,1,2,3,4,5,6,7,8,9,10,11,12,13,14,15,16,17,18,19,20,21,22,23,24,25,26,27,28,29,30,31,32,33,34,35]; EMP = (3, 10, 17, 20, 25, 31); OFF = (6, 13, 22, 28, 34)
def s11(a, b):   # 30 of 36 fill up
    studio('#8b8794', 7, k=1.1); B = berths(); fill = [i for i in ORDER if i not in EMP]
    for n, i in enumerate(fill): pop(B[i][1], 24.05+n*.042, .16)
    for i in EMP: B[i][1].scale = (.001,)*3
    camera([(F(a), (.10,-1.30,1.26), (0,-.06,0)), (F(b), (0,-1.02,1.55), (0,-.02,0))], 31, 6, 1.8)
def s12(a, b):   # 1000 x 30 x 28 = 8.4 lakh
    studio('#8b8794', 8); tk = [card(ticket(), .30, .135, (-.17+.012*i,-.30+.010*i,.004+.0016*i), (0,0,.10-.03*i), rough=.7) for i in range(6)]; [drop(o, 26.35+i*.06, .3, .14) for i, o in enumerate(tk)]
    J.T0 = T0; J.board((0,.40,.27), .70, .44, (math.radians(78),0,0), [(.045,'₹१,००० × ३० प्रवासी','#f4f2ea',27.1,'CENTER'),(-.035,'× २८ ट्रिप','#f4f2ea',28.3,'CENTER'),(-.130,'= ८,४०,०००','#8fe39a',29.52,'CENTER')], 'महिन्याची कमाई', .050)
    S = stack((.15,.02,0), 17, (2,3)); [drop(o, 28.35+i*.10, .35, .16) for i, o in enumerate(S)]; camera([(F(a), (-.30,-1.12,.78), (-.10,-.02,.10)), (F(28.4), (-.06,-1.24,.70), (0,.04,.14)), (F(b), (.04,-1.22,.66), (.0,.05,.15))], 32, 5.6, 1.3)
def ticket():
    p = os.path.join(UI, 'ticket.png')
    if not os.path.exists(p):
        W, H = 1500, 675; im = Image.new('RGB', (W, H), '#fdfaf0'); d = ImageDraw.Draw(im); d.rectangle([0,0,W,150], fill=NAVY); d.text((60,78), NAME, font=ImageFont.truetype(POP(), 78), fill='#ffffff', anchor='lm'); d.text((W-60,78), 'AC SLEEPER', font=ImageFont.truetype(POP('Bold'), 46), fill='#ffb43a', anchor='rm'); d.rectangle([0,150,W,164], fill=ORG)
        for i, (l, v) in enumerate((('प्रवासी','१'),('बर्थ','खालचा ४'),('अंतर','४५० किमी'))): d.text((70,250+i*110), l, font=Ft(56,500), fill='#6b675d', anchor='lm'); d.text((330,250+i*110), v, font=Ft(62,700), fill='#16181a', anchor='lm')
        [d.line([1000,y,1000,y+16], fill='#b9b3a0', width=5) for y in range(180, H, 32)]; d.text((1250,330), 'भाडे', font=Ft(58,500), fill='#6b675d', anchor='mm'); d.text((1250,450), '₹१,०००', font=Ft(120,700), fill='#a8281f', anchor='mm'); im.save(p)
    return p
def s13(a, b):   # cash box: takings, not profit
    studio('#8f8a80', 9, k=1.05); g = galla(); g.location = (0,.02,0); r = np.random.default_rng(4)
    for i, x in enumerate((-.277,-.092,.092,.277)): [bundle((x+r.normal(0,.002),.10+r.normal(0,.004),.060+k*.0228), PI/2+r.normal(0,.03), g) for k in range(4-(i%2))]
    [box('rs', (.72,h_,z_), (0,y_,z_/2+.02), WOOD('#5c3820', 2.6, .45), g, 0) for h_, y_, z_ in ((.28,.09,.036),(.17,-.14,.050))]; CO = simple('#e0b24a', .42, .55, name='coin'); CS = simple('#c9ccd0', .42, .55, name='coin2')
    for i in range(190): x, y = r.uniform(-.34,.34), r.uniform(-.21,-.075); revolve('co', [(.001,0),(.0125,0),(.0125,.0022),(.001,.0022)], CO, g, 18, (x,y,.072+.0022*(i//40)+r.uniform(0,.004)), (r.uniform(-.25,.25),r.uniform(-.25,.25),0), axis='Z')
    tag('गल्ला', (-.17,-.34,0), '#1f6b4a', .058, t=32.2); n = tag('नफा', (.17,-.34,0), '#8a8a86', .058, t=32.95); x = cross((.17,-.372,.058), None, 1.5); x.rotation_euler = (PI/2-.35,0,0); J.popin(x, F(33.38), 5, 1.0)
    camera([(F(a), (.22,-.92,.98), (.02,-.02,.03)), (F(b), (-.04,-.92,.84), (0,-.07,.04))], 32, 5.6, 1.25)
# ------------------------------------------------------------------ costs
def s14(a, b):   # diesel
    sky(**SUNNY); plane('ap', -40, 40, -30, 9, 0, CONC('#8d8a84')); plane('gr', -160, 160, -120, 200, -.03, GRASS()); e, h = bus((1.2,3.1,0), PI, .5, .2); Wt = simple('#f1efe8', .5, name='tw')
    box('can', (15,9,.6), (0,1.6,5.3), Wt, None, .04); box('cf', (15.1,.10,.62), (0,-2.95,5.3), simple('#d2271e', .4, coat=.4, name='pr2'), None, .02); [box('cl', (3,.4,.03), (x,0,4.985), emis('#fff2d8', 9), None, 0) for x in (-4,0,4)]; [box('co', (.4,.4,5.2), (x,-.2,2.5), Wt, None, .03) for x in (-5.6,4.4)]
    box('isl', (2.6,1.1,.20), (-1.0,-.35,.10), simple('#d9d4c6', .8, name='kerb'), None, .04); p, tx = env.pump((-1.0,-.35,.20), 0, ('0','0.0'), '98'); tube('ho', [(-.52,-.45,1.40),(-.10,-.55,1.15),(.05,-.2,.62),(.25,.8,.75),(.42,1.72,.98)], .022, simple('#101113', .6, name='hose'), None, 4); env.nozzle(empty('nz', (.42,1.70,1.0), None, (0,0,PI/2)))
    env.tree('neem1', (-13,16,0), 8); env.tree('mango1', (10,18,0), 9); K = int((b-a)*30)+3; R0, R1 = 0, 350000
    def upd(sc, *_):
        u = min(1, max(0, (sc.frame_current-F(34.0))/(F(36.6)-F(34.0)))); u = u*u*(3-2*u); n = int(R1*u); tx[0].data.body = f'{n//100000},{n//1000%100:02d},{n%1000:03d}' if n > 99999 else f'{n:,}'; tx[1].data.body = f'{R1*u/98:.0f}'
    bpy.app.handlers.frame_change_pre.append(upd); tx[0].scale = (.80,1,1); light('AREA', (-3.4,-5.0,3.2), 130, '#ffe9cf', 1.8, (-1,0,1.4)); camera([(F(a), (-3.4,-5.2,1.35), (-.4,.8,1.95)), (F(b), (-1.75,-2.85,1.75), (-.85,.0,1.80))], 30, 5.6, 4.6)
def s15(a, b):   # toll
    sky(**ROAD); highway(-90, 80); bm = toll(); e, h = bus((-15.5,2.45,0), 0, .6, .9); f0, f1 = F(a), F(b)
    for f, x in ((f0,-15.5),(F(38.2),-7.6),(F(38.9),-6.6),(F(39.6),-4.6),(f1+2,6.2)): e.location[0] = x; e.keyframe_insert('location', frame=f); [(setattr(w, 'rotation_euler', (0,x/WR,0)), w.keyframe_insert('rotation_euler', frame=f)) for w in h]
    key(bm, 'rotation_euler', [(f0, (0,0,0)), (F(38.7), (0,0,0)), (F(39.5), (-1.35,0,0))]); light('AREA', (9,7,4), 420, '#ffe9cf', 2.5, (0,2,2)); camera([(f0, (12.5,5.0,1.5), (0,1.9,3.0)), (f1, (14.2,5.9,1.9), (4.0,2.0,2.6))], 30)
def s16(a, b):   # crew
    sky(**SUNNY); yard(); bus((1.6,3.0,0), PI, .2, 0); R = ((DR1,'m_idle_neutral_03',(-1.45,.35,0),-.16,20),(DR2,'m_gestic_listen_accept_01',(-.55,.15,0),.02,12),(CLN,'m_idle_neutral_01',(.38,.35,0),.20,40))
    for w, c, l, r, o in R: q, k, _ = P(w, c, l, r, F(a), o); look(k, r, .02, 0)
    light('AREA', (-3.4,-4.6,3), 170, '#ffe9cf', 2.2, (-.5,.4,1.2)); camera([(F(a), (.6,-4.9,1.42), (-.45,.4,1.42)), (F(b), (-.55,-4.15,1.45), (-.54,.4,1.40))], 32, 5, 4.6)
def s17(a, b):   # workshop
    sky(sun=False, **DAY); plane('fl', -14, 14, -9, 8, 0, CONC('#8b867b')); box('bw', (26,.1,7), (0,5.6,3.4), corr('#8fa3ad', 14, rust=.3), None, 0); e, h = bus((1.0,2.6,0), PI, 0, 0, tail=0, bake_=True); X = 1.0-AX[0]; w = [q for q in h if abs(q.location.x-AX[0]) < .1 and q.location.y > 0][0]; [setattr(c, 'hide_render', True) for c in w.children_recursive]
    y0 = 2.6-1.10; cyl('dr', (X,y0+.02,WR), (X,y0-.10,WR), .21, simple('#6d4a36', .6, .7, name='drm'), None, 36, .01); [cyl('st', (X+.13*math.cos(t),y0-.10,WR+.13*math.sin(t)), (X+.13*math.cos(t),y0-.16,WR+.13*math.sin(t)), .012, STEEL(), None, 8, 0) for t in np.linspace(0, 2*PI, 9)[:-1]]; prism('jk', [(-.16,0),(.16,0),(.06,.36),(-.06,.36)], -.10, .10, simple('#c4281c', .3, coat=.6, name='tbr'), None, .01, loc=(X+.95,1.75,0))
    for i in range(3): t = big_tyre((-4.35,1.10,.15+i*.29), (PI/2,0,i*.4)); 
    t = big_tyre((X,.62,WR)); key(t, 'location', [(F(a), (X-1.7,.62,WR)), (F(b), (X-.55,.62,WR))]); key(t, 'rotation_euler', [(F(a), (0,-2.2,0)), (F(b), (0,0,0))]); toolbox((X+.30,.05,0), .3); ac = empty('ac', (X+1.25,1.05,0), None, (0,0,-.12)); box('a', (1.25,.62,.42), (0,0,.25), simple('#eceae2', .35, coat=.5, name='acb'), ac, .05, seg=3); [cyl('f', (x,-.312,.25), (x,-.325,.25), .16, BLK(), ac, 30, 0) for x in (-.32,.32)]; [cyl('f2', (x,-.326,.25), (x,-.334,.25), .035, STEEL(), ac, 16, 0) for x in (-.32,.32)]; label('AC', .09, (0,-.316,.40), (PI/2,0,0), NAVY, ac, fn=POP('Bold'))
    q, k, _ = P(CLN, 'm_gestic_thoughtful_01', (X+1.35,1.05,0), -.55, F(a), 30) if False else (0,0,0); light('AREA', (-4,-4,4.2), 330, '#fff0dc', 2.4, (X,1,.7)); light('AREA', (2.5,-3,4), 200, '#dfeaff', 2.4, (X,1,.7)); camera([(F(a), (X-1.4,-4.2,1.35), (X-.1,1.2,1.10)), (F(b), (X-.2,-3.6,1.15), (X+.25,1.2,.95))], 28, 5.6, 4.4)
def s18(a, b):   # RTO tax + insurance
    studio('#8b8794', 6); A = card(J.paper('आरटीओ टॅक्स', [('वाहन','एसी स्लीपर बस'),('बर्थ','३६'),('प्रकार','प्रवासी वाहतूक')]), .36, .48, (-.21,.02,.004), (0,0,.08), rough=.8); B = card(J.paper('इन्शुरन्स', [('वाहन','एसी स्लीपर बस'),('किंमत','₹८० लाख'),('मुदत','१ वर्ष')]), .36, .48, (.20,-.01,.006), (0,0,-.07), rough=.8)
    for o, t, s in ((A,47.62,-1),(B,48.45,1)):
        L = tuple(o.location)
        for q in range(6): u = q/5; o.location = (L[0]+s*.8*(1-u)**2,L[1],L[2]+.03*(1-u)); o.keyframe_insert('location', frame=F(t)+8*u)
        linear(o)
    m = label('भरले', .070, (.06,-.15,.0012), (0,0,.2), '#1d7a3c', A, border='#1d7a3c', bg='#f6f2e6', rough=.85, pad=(.4,.10)); J.popin(m, F(48.4), 2); m = label('भरले', .070, (.06,-.15,.0012), (0,0,.2), '#1d7a3c', B, border='#1d7a3c', bg='#f6f2e6', rough=.85, pad=(.4,.10)); J.popin(m, F(49.3), 2); toy((0,.48,0), PI+.15, .062); camera([(F(a), (.08,-1.12,1.10), (0,.06,.02)), (F(b), (-.02,-1.04,1.02), (0,.06,.02))], 31, 5.6, 1.3)
def s19(a, b):   # bank
    J.bank((0,2.2,0)); sky(**SUNNY); plane('pv', -40, 40, -12, 4.0, 0, textured('paving-color.jpg', 'paving-normal.jpg', .42, .7, '#b9aa94', .7, 'FLAT', 1.0)); plane('gr', -160, 160, -120, 200, -.03, GRASS()); n = int((b-a)*30)+4; walk(OWN, 'm_walk_neutral_01', (.35,-4.0,0), PI, F(a), n, 6)
    env.tree('neem1', (-9.5,5,0), 8); env.tree('mango1', (9.5,5.5,0), 8); light('AREA', (-4,-6,4), 260, '#ffe9cf', 2.6, (0,-1,1.6)); camera([(F(a), (-1.5,-8.6,1.35), (.1,1.2,2.45)), (F(b), (-.7,-6.7,1.5), (.15,1.6,2.35))], 29, 8, 6)
def s20(a, b):   # the instalment lands
    studio('#8b8794', 5); e = empty('emi', (0,.36,0), None, (0,0,0)); box('bk', (.62,.012,.60), (0,.012,.31), simple('#a8281f', .6, name='embk'), e, .006, rot=(-.16,0,0)); c = card(emi(), .56, .52, (0,.0025,.30), (PI/2-.16,0,0), e, rough=.8); S = stack((-.0,-.10,0), 14, (3,1)); [drop(o, 53.35+i*.10, .4, .16) for i, o in enumerate(S)]
    tag('बँकेचा हप्ता ₹१,४०,०००', (0,-.27,0), '#a8281f', .046, t=54.2); camera([(F(a), (-.28,-1.22,.62), (0,.06,.18)), (F(b), (.06,-1.10,.52), (0,.04,.17))], 32, 5.6, 1.25)
def emi():
    p = os.path.join(UI, 'emi.png')
    if not os.path.exists(p):
        W, H = 1400, 1300; im = Image.new('RGB', (W, H), '#f8f5ea'); d = ImageDraw.Draw(im); d.rectangle([0,0,W,210], fill='#a8281f'); d.text((W/2,115), 'हप्त्याची तारीख', font=Ft(120,700), fill='#ffffff', anchor='mm')
        for i in range(28): x, y = 145+(i%7)*185, 345+(i//7)*235; d.text((x,y), dv(i+1), font=Ft(104,600), fill='#4b4a45' if i != 4 else '#a8281f', anchor='mm')
        x, y = 145+4*185, 345; [d.ellipse([x-92-k,y-88-k,x+92+k,y+88+k], outline='#d3281e') for k in range(12)]; im.save(p)
    return p
def s21(a, b):   # every cost takes its share, 70k stays
    studio('#8b8794', 8, w=3.0); toy((0,.62,0), PI, .070); U = [('डिझेल',7,56.0,(-.31,.20)),('टोल + कमिशन',2,56.7,(-.31,-.08)),('पगार',1,57.4,(-.31,-.34)),('मेंटेनन्स',1,58.05,(.31,-.34)),('टॅक्स + इन्शुरन्स',1,58.7,(.31,-.08)),('हप्ता',3,59.35,(.31,.20))]
    n = sum(u[1] for u in U)+1; S = stack((0,-.02,0), n, (1,2)); top = n-1
    for nm, k, t, (x, y) in U:
        for i in range(k):
            o = S[top]; top -= 1; L = tuple(o.location); q = i % 2; dst = (x, y+.02, i*.0228); o.keyframe_insert('location', frame=F(t+i*.04)); f0 = F(t+i*.04)
            for j in range(1, 7): u = j/6; v = u*u*(3-2*u); o.location = (L[0]+(dst[0]-L[0])*v, L[1]+(dst[1]-L[1])*v, L[2]+(dst[2]-L[2])*v+.16*math.sin(PI*v)); o.keyframe_insert('location', frame=f0+13*u)
        g = tag(nm, (x,y-.060,0), '#a8281f', .034, t=t+.35)
    camera([(F(a), (.22,-1.42,1.00), (0,.02,.08)), (F(b), (-.05,-1.30,1.18), (0,-.02,.03))], 31, 6, 1.6)
def s22(a, b):   # what is left: 70k
    studio('#7f8794', 4, k=.85); S = stack((0,-.10,0), 1, (1,1), .12, None, 1.5); drop(S[0], 62.1, .30, .18); e, h = toy((.02,.46,0), PI+.25, .088); calc((-.25,-.04,0), .22, '70,000'); tag('हातात ₹७०,०००', (.02,-.28,0), '#1f6b4a', .048, t=62.5); cup((.29,-.02,0), None, 1.4)
    camera([(F(a), (.42,-1.35,.62), (0,.10,.12)), (F(b), (.05,-1.00,.46), (.0,.02,.10))], 32, 5, 1.15)
def s23(a, b):   # twist: night fly-by from the front
    sky(**ROAD); highway(-60, 130); v = .75; e, h = bus((0,2.5,0), 0, .6, .45); roll(e, h, F(a), F(b)+2, v); lamps((14,48)); n = F(b)-F(a); camera([(F(a), (17.5,1.6,2.7), (4,2.5,2.1)), (F(b), (v*n+10.6,3.6,1.5), (v*n+4,2.5,2.0))], 32)
# ------------------------------------------------------------------ twist
def s24(a, b):   # five passengers fewer
    studio('#6f7686', 7, k=.95, warm='#ffdcb8'); B = berths(); 
    for i in EMP: B[i][1].scale = (.001,)*3
    for n, i in enumerate(OFF):
        t = 66.2+n*.26; _, p, r = B[i]; z = p.location[2]; key(p, 'location', [(F(t), (0,-.014,z)), (F(t+.42), (0,-.014,z+.30))]); gone(p, t+.22, .20); pop(r, t+.06, .2)
    camera([(F(a), (0,-1.02,1.55), (0,-.02,0)), (F(b), (-.06,-1.14,1.36), (0,-.03,.02))], 31, 6, 1.8)
def s25(a, b):   # 70k evaporates
    studio('#6f7686', 4, k=.8, warm='#ffdcb8'); e, h = toy((.02,.46,0), PI+.25, .088, .35, .1); calc((-.25,-.04,0), .22, '0'); tag('₹७०,०००', (.02,-.28,0), '#1f6b4a', .048); o = bundle((0,-.10,0), .12, None, 1.5); gone(o, 69.55, .25); flyout(0,-.10,.04, 14, 68.2, 69.6, (.22,.25,.80), 5, 1.2); cr = cross((.02,-.312,.048), None, 1.5); cr.rotation_euler = (PI/2-.35,0,0); J.popin(cr, F(69.8), 5, 1.0)
    camera([(F(a), (.05,-1.02,.48), (0,.02,.11)), (F(b), (-.22,-1.14,.60), (0,.04,.12))], 32, 5, 1.15)
def s26(a, b):   # paying from the pocket, at night
    sky(**SUNNY); yard(); bus((2.0,3.4,0), PI, .5, 0); q, k, _ = P(OWN, 'm_gestic_listen_sad_01', (-1.35,.2,0), -.05, F(a), 30); look(k, -.05, .16, .05)
    light('AREA', (-3.6,-3.6,3.2), 90, '#fff1dc', 1.6, (-1.3,.3,1.3)); r = np.random.default_rng(3)
    for i in range(9): o = note_sheet(None, r.uniform(.2,.5)); o.scale = (1.5,)*3; t = 71.1+i*.27; J.fly(o, ((-1.12,-.02,1.02), (-.75+r.uniform(-.1,.2),-.45,1.45), (.7+r.uniform(-.4,.4),1.2,2.2+r.uniform(-.4,.4))), F(t), F(t+1.0), (1.5,r.uniform(.5,2),r.uniform(-1,1)))
    camera([(F(a), (-.2,-4.3,1.45), (-.75,.4,1.52)), (F(b), (-.75,-3.3,1.45), (-.95,.4,1.42))], 32, 4.5, 3.9)
# ------------------------------------------------------------------ five years on
def s27(a, b):   # loan closed
    studio('#8f8a80', 9, k=1.1); Y = [card(year(i), .175, .193, (-.38+i*.19,.36,.17), (PI/2-.20,0,0), rough=.8) for i in range(5)]; [box('ys', (.18,.10,.02), (-.38+i*.19,.38,.058), WOOD('#8a5a34', 4, .4), None, .004) for i in range(5)]
    for i in range(5): k = tick((-.325+i*.19,.330,.115), None, .75, rot=(PI/2-.20,0,0)); J.popin(k, F(74.55+i*.16), 6)
    c = card(J.paper('कर्ज खाते', [('कर्ज','₹६४ लाख'),('मुदत','५ वर्षे'),('बाकी','₹०')]), .36, .48, (-.09,-.10,.004), (0,0,.04), rough=.8); m = label('कर्ज पूर्ण', .078, (.02,-.14,.0012), (0,0,.18), '#1d7a3c', c, border='#1d7a3c', bg='#f6f2e6', rough=.85, pad=(.4,.10)); J.popin(m, F(75.62), 3)
    w = toolbox((.27,-.12,0), .2); w.scale = (.42,)*3; pop(w, 76.4, .2, .42); tag('मेंटेनन्स वाढला', (.31,-.27,0), ORG, .030, t=76.75); camera([(F(a), (-.10,-1.28,.94), (0,.10,.07)), (F(b), (.06,-1.22,.86), (.01,.05,.06))], 31, 5.6, 1.35)
def year(i):
    p = os.path.join(UI, f'year{i}.png')
    if not os.path.exists(p): im = Image.new('RGB', (800, 880), '#f8f5ea'); d = ImageDraw.Draw(im); d.rectangle([0,0,800,230], fill=NAVY); d.text((400,125), 'वर्ष', font=Ft(140,700), fill='#ffffff', anchor='mm'); d.text((400,540), dv(i+1), font=Ft(420,700), fill='#1c1d20', anchor='mm'); im.save(p)
    return p
def s28(a, b):   # 1.5 - 2 lakh a month
    studio('#a08f78', 10, '#ffdca6', 1.15, sun=4.4); toy((.04,.46,0), PI+.2, .088, .9, .4); S = stack((-.02,-.08,0), 18, (3,1)); [drop(o, 79.5+i*.075, .4, .16) for i, o in enumerate(S)]; tag('महिन्याला ₹१.५ ते २ लाख', (0,-.27,0), '#1f6b4a', .044, t=80.6)
    camera([(F(a), (-.40,-1.30,.70), (0,.10,.12)), (F(b), (.10,-1.08,.52), (0,.06,.13))], 32, 5.6, 1.25)
def s29(a, b):   # it is not the bus
    sky(**SUNNY); yard(); bus((0,2.6,0), PI, 1, .8); pass
    camera([(F(a), (-12.4,-4.2,1.2), (-3.0,2.4,2.0)), (F(83.8), (-10.6,-6.6,1.6), (-2.7,2.2,2.0)), (F(b), (-7.6,-8.8,2.0), (-1.9,2.0,1.95))], 27)
def s30(a, b):   # it is the empty berths
    cabin({(i,s,l) for i in range(6) for s in 'LR' for l in (0,1)}-{(0,'R',1),(2,'R',0),(3,'L',1),(5,'L',0)}, cold=3.5); camera([(F(a), (-.05,2.6,1.25), (.0,8.5,1.02)), (F(b), (-.02,.2,1.38), (.0,6.5,1.05))], 20)
def s31(a, b):
    studio('#8b8794', 5); card(J.paper('अंदाजे हिशोब', [('कमाई','₹८.४० लाख'),('खर्च + हप्ता','₹७.७० लाख'),('उरले','₹७० हजार'),('५ प्रवासी कमी','– ₹५६ हजार')]), .42, .56, (-.10,-.02,.003), (0,0,.06), rough=.8); calc((.27,-.10,0), -.22, '70,000'); toy((.08,.50,0), PI+.2, .060); cyl('pen', (.10,-.32,.008), (.17,-.14,.008), .0055, simple('#143f9c', .25, coat=1, name='penb'), None, 14, .002)
    camera([(F(a), (.10,-1.06,1.00), (0,.03,.02)), (F(b), (.0,-.94,.88), (0,.03,.02))], 33, 5.6, 1.3)
def s32(a, b):   # over to you
    sky(**SUNNY); yard(); bus((1.3,3.0,0), PI, .5, .6); q, k, _ = P(OWN, 'm_gestic_shrug_02', (-2.6,-.55,0), -.18, F(a), 6); look(k, -.18, .0, .05); light('AREA', (-5.4,-4.8,3), 190, '#ffe3bd', 2.2, (-2.6,-.4,1.3)); camera([(F(a), (-4.6,-5.6,1.42), (-2.15,.6,1.68)), (F(b), (-3.5,-4.2,1.48), (-2.3,.6,1.52))], 31, 5.6, 4.6)
def s33(a, b):   # end card plate: it drives off down the sunny highway
    sky(**{**ROAD, 'az': 130}); highway(-50, 200); v = .42; e, h = bus((-2,2.5,0), 0, .6, .45); roll(e, h, F(a), F(b)+2, v); lamps((14,48)); n = F(b)-F(a); camera([(F(a), (-13.0,4.6,2.1), (6,2.7,2.6)), (F(b), (v*n*.55-13,5.4,3.0), (v*n*.55+8,2.7,3.6))], 32)
# ------------------------------------------------------------------ driver
def make(name):
    global T0
    a, b = CUTS[name]; T0 = a; J.T0 = a; reset(); bpy.app.handlers.frame_change_pre.clear(); setup(); globals()[name](a, b); return a, b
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
        s.frame_step = int(W[2]) if len(W) > 2 else (1 if name in FAST else 2); s.frame_start = int(W[0]) if W else 1; s.frame_end = int(W[1]) if W else int(math.ceil((b-a)*30))+1
        s.render.use_overwrite = False; s.render.use_placeholder = False; os.makedirs(out, exist_ok=True); s.render.filepath = f'{out}/{name}_'; last = [time.time()]
        def post(*_): print(f'  f{s.frame_current} {time.time()-last[0]:.1f}s', flush=True); last[0] = time.time()
        bpy.app.handlers.render_write.append(post); bpy.ops.render.render(animation=True); print(name, 'DONE %.0fs' % (time.time()-t0), flush=True)
