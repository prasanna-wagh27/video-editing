"""EV charging station reel, one function per shot, real size. scenes.py <shot> still out.png '%.1,%.9' [w h spp] | render outdir w h spp [f0 f1 step]"""
import sys, time, os
from props2 import *
import pe
from evprops import *
os.environ['SHOTS'] = os.path.dirname(os.path.abspath(__file__))+'/shots.json'
FAST = {'s12','s17','s24','s31','s37'}     # every frame rendered: falling, sliding or fast things
FOG = []
# ------------------------------------------------------------------ light
def day(sun=(38,248), e=11, k=1.15, col='#ffe0b8', kind='gold', rot=150, fg=('#cfd0cc',1.0)): FOG[:] = [fg]; return hdri(kind, rot, k, sun, e, col, .6)
def eve(k=.42, fg=('#5b5a74',.5)): FOG[:] = [fg]; hdri('dusk1', 60, k, (8,250), .0)
def lean(a, b, p0, p1, t, l=30, f=11, t1=None, focus=None): return cam([(a, p0, t), (b, p1, t1 or t)], l, f, focus)
# ------------------------------------------------------------------ a wooden table on the forecourt; O = middle of its top
O = (0,-8.6,.76)
def desk(o=O, key=7, bg=None, car_=(1,), w_=1.7, d_=.9, **kw):
    bg if bg else station(car_=car_, **{'landk': dict(traffic=False), **kw}); m = pbrm('wood_table_worn', 1.3, '#a98f72', .55, .5, None, .55, 1.25); n = 6
    for i in range(n): box('tp', (w_,d_/n-.003,.038), (o[0],o[1]+(i-(n-1)/2)*d_/n,o[2]-.019), m, None, .004)
    [box('lg', (.06,.06,o[2]-.04), (o[0]+sx*(w_/2-.08),o[1]+sy*(d_/2-.08),(o[2]-.04)/2), m, None, .004) for sx in (-1,1) for sy in (-1,1)]
    area(at((-.6,-.9,.9), o), key, '#fff0dc', .6, at((0,0,.05), o)); return o
def dcam(ks, l=42, f=4.5, fo=(0,-.02,.05), o=O): return camL(ks, l, f, fo, o)
def lay(n, o=O, cols=5, h=3, seed=3, **kw): return piles(n, at((0,-.02,.001), o), None, cols, seed, h, **kw)
# ------------------------------------------------------------------ hook
def s01(a, b):
    day(); land(pad=(-9,9,-19,3), t=(a,b)); P_ = coatm('#8d9498', .45, .6); W_, H_ = 7.6, 5.6; z = 3.0
    for x in (-2.6,2.6): cyl('ps', (x,4.3,0), (x,4.3,z+H_-.3), .15, P_, None, 28, .01); box('bp', (.7,.7,.04), (x,4.3,.03), P_, None, .004)
    for q in np.linspace(.2, H_-.2, 5): box('hr', (W_,.10,.10), (0,4.10,z+q), P_, None, .004)
    for x in np.linspace(-W_/2+.1, W_/2-.1, 6): box('vr', (.07,.08,H_), (x,4.02,z+H_/2), P_, None, .004)
    def dr(d, Fn, im):
        d.rectangle((0,0,2280,1680), fill='#0b5a38'); d.rectangle((0,1180,2280,1680), fill='#f6c21c'); [d.line((0,y,2280,y-420), fill='#0f6a43', width=60) for y in range(60, 1700, 190) if y < 1180]; d.rectangle((0,1160,2280,1190), fill='#ffffff')
        d.text((120,190), 'लायसन्स नाही!', font=Fn(250), fill='#ffffff', anchor='lm'); d.text((120,520), 'EV चार्जिंग', font=Fn(330), fill='#ffe14a', anchor='lm'); d.text((120,860), 'स्टेशन टाका', font=Fn(290), fill='#ffffff', anchor='lm'); d.text((1140,1330), 'फक्त ₹१० लाखांत', font=Fn(290), fill='#0b3a26', anchor='mm'); d.text((1140,1570), 'आणि बसून कमवा!', font=Fn(190), fill='#a01414', anchor='mm')
        d.polygon([(x*1.7+1560,y*1.7+330) for x, y in ((150,0),(20,250),(120,250),(70,460),(290,170),(180,170),(240,0))], fill='#2dff8a')
    poster('hord', (2280,1680), dr, W_, H_, (0,3.95,z+H_/2), dirt=.16, bend=.02); [tube('ar', [(x,3.95,z+H_),(x,3.4,z+H_+.35),(x,2.7,z+H_+.30)], .03, P_, None, 2) for x in (-2.4,0,2.4)]; [box('fl', (.42,.22,.12), (x,2.65,z+H_+.26), coatm('#2a2d30', .5), None, .01) for x in (-2.4,0,2.4)]
    lean(a, b, (-3.4,-9.4,1.6), (-2.8,-8.4,1.6), (.05,4.0,4.95), 24, 11)
def s02(a, b): day(); station(car_=(1,), t=(a,b)); lean(a, b, (-4.9,-16.2,1.65), (-3.9,-14.2,1.55), (.62,-1.0,2.0), 25, 11)
def s03(a, b):
    day(); station(car_=(1,), t=(a,b)); model('plastic_monobloc_chair_01', None, (-.35,-8.0,.0), .35); model('metal_stool_01', None, (.42,-8.25,0), .3, .80); C.view_layer.update(); z = .565
    z = max((o.matrix_world@Vector(c)).z for o in bpy.data.objects if o.name.startswith('md_metal_stool') for c in o.bound_box); [bun((.42+.012*(i % 2)-.03+(.0 if i < 6 else .02),-8.25+(-.045 if i % 2 else .045),z+.0222*(i//2)+.001), .1*(i % 3)) for i in range(8)]
    area((-1.4,-10.0,1.9), 40, '#fff0dc', .8, (0,-8.1,.6)); lean(a, b, (-1.0,-10.9,1.15), (-.75,-10.4,1.05), (.12,-8.0,.72), 32, 5, (.12,-7.6,.72), (.1,-8.1,.7))
def phonep(loc, rot, draw, name, w=.17, es=1.25):
    h = w*2.06; e = empty('ph', loc, None, rot); prism('b', rrect(w, h, .024, 10), -.0055, .0055, simple('#22252a', .28, .9, name='phb'), e, .002, seg=3); prism('g', rrect(w*.975, h*.985, .022, 10), -.001, .001, simple('#050607', .05, coat=1, name='phg'), e, .0004, (0,-.0055,0)); pic(paint(name, (1000,2060), draw), w*.935, h*.955, (0,-.0069,0), (PI/2,0,0), e, es, .12); return e
def hand_stand(o): box('st', (.10,.09,.012), at((0,.035,.006), o), simple('#2a2d31', .4), None, .004); box('st2', (.07,.010,.17), at((0,.066,.09), o), simple('#2a2d31', .4), None, .003, rot=(-.26,0,0)); box('st3', (.09,.030,.012), at((0,-.004,.018), o), simple('#2a2d31', .4), None, .003)
def s04(a, b):
    day(); desk(t=(a,b)); hand_stand(O)
    def dr(d, Fn, im):
        d.rounded_rectangle((0,0,999,2059), 90, fill='#0a4a30'); d.ellipse((140,520,860,1240), fill='#0f6a43'); d.polygon([(x*1.55+270,y*1.55+530) for x, y in ((150,0),(20,250),(120,250),(70,460),(290,170),(180,170),(240,0))], fill='#2dff8a'); d.text((500,190), 'लायसन्स नाही!', font=Fn(140), fill='#fff', anchor='mm'); d.text((500,380), '₹१० लाखांत', font=Fn(175), fill='#ffe14a', anchor='mm'); d.text((500,1370), 'EV चार्जिंग', font=Fn(170), fill='#fff', anchor='mm'); d.text((500,1550), 'स्टेशन', font=Fn(170), fill='#fff', anchor='mm'); d.rounded_rectangle((110,1690,890,1890), 100, fill='#f6c21c'); d.text((500,1795), 'बसून कमवा', font=Fn(130), fill='#1a1a1a', anchor='mm'); d.rounded_rectangle((60,60,210,120), 20, fill='#00000088'); d.text((135,92), 'जाहिरात', font=Fn(40), fill='#fff', anchor='mm')
    phonep(at((0,-.0,.195), O), (-.22,0,.0), dr, 'adph'); [bun(at((.27+.004*i,.06,.0222*i+.001), O), .2) for i in range(4)]; dcam([(a, (-.22,-.72,.30), (0,.0,.175)), (b, (.04,-.62,.26), (0,.0,.185))], 40, 4.5, (0,-.02,.19))
def s05(a, b):
    day(); o = desk(car_=(), t=(a,b)); lay(18, cols=3, h=6, dy=.082); st = simple('#a9adb1', .3, 1.0, name='chn', bump=.2)
    def chain(P_, r=.0125):
        P_ = [Vector(p) for p in P_]; L = [0]; [L.append(L[-1]+(P_[i+1]-P_[i]).length) for i in range(len(P_)-1)]; s = 0; i = 0
        while s < L[-1]:
            k = max(j for j in range(len(L)-1) if L[j] <= s); u = (s-L[k])/max(1e-6, L[k+1]-L[k]); p = P_[k].lerp(P_[k+1], u); d = (P_[k+1]-P_[k]).normalized(); e = empty('ck', p); e.rotation_mode = 'QUATERNION'; e.rotation_quaternion = d.to_track_quat('X', 'Z')@__import__('mathutils').Quaternion((1,0,0), PI/2*(i % 2)); tube('cl', [(-r*.8,-r*.62,0),(r*.8,-r*.62,0),(r*1.35,0,0),(r*.8,r*.62,0),(-r*.8,r*.62,0),(-r*1.35,0,0)], r*.27, st, e, 3, True, True); s += r*1.9; i += 1
    T_ = .0222*6+.008; F_ = -.02-.030-.012; Bk = -.02+.082*1+.045; chain([at(p, o) for p in ((0,F_,.004),(0,F_,T_),(0,Bk,T_),(0,Bk,.004))]); chain([at(p, o) for p in ((-.262,.02,.004),(-.262,.02,T_+.004),(.262,.02,T_+.004),(.262,.02,.004))])
    e = empty('lk', at((0,F_-.014,T_*.62), o)); e.scale = (1.5,)*3; br = simple('#c99a45', .28, 1.0, name='brass'); box('lb', (.052,.022,.046), (0,0,-.022), br, e, .006); tube('ls', [(-.016,0,0),(-.016,0,.022),(0,0,.036),(.016,0,.022),(.016,0,0)], .0042, steel_(.15), e, 3); cyl('kh', (0,-.0125,-.020), (0,-.0105,-.020), .006, simple('#0a0a0a', .5), e, 14, 0)
    dcam([(a, (-.42,-.95,.38), (0,.0,.10)), (b, (-.12,-.86,.30), (0,.0,.10))], 36, 5, (0,-.06,.08))
def s06(a, b):
    day(); desk(t=(a,b))
    def dr(d, Fn, im):
        d.rectangle((0,0,1000,1300), fill='#f8f4e6'); [d.line((0,y,1000,y), fill='#a9c2dc', width=3) for y in range(170,1300,92)]; d.line((130,0,130,1300), fill='#d98a8a', width=4)
        for y, t, s, c in ((250,'१ युनिटचं गणित',100,'#1b2f7a'),(440,'विक्री',105,'#1b2f7a'),(624,'− वीज',105,'#1b2f7a'),(850,'नफा?',130,'#a01414')): d.text((165,y), t, font=Fn(s), fill=c, anchor='lm')
        for y, t in ((440,'₹२०–२५'),(624,'₹९–१०')): d.text((965,y), t, font=Fn(118), fill='#1b2f7a', anchor='rm')
        d.line((165,735,965,735), fill='#1b2f7a', width=7); d.ellipse((140,765,520,945), outline='#a01414', width=8); d.text((700,850), '✓' if 0 else 'भारी!', font=Fn(130), fill='#1a7a3a', anchor='mm')
    box('nb', (.225,.292,.012), at((0,.0,.006), O), clothm('#7a2020', .2), None, .003); paper('evnb', (1000,1300), dr, .215, .28, at((0,0,.0165), O), 0, None, .001); pc = empty('pc', at((.155,-.05,.006), O), None, (0,0,.35)); cyl('p1', (0,-.075,.004), (0,.06,.004), .0045, simple('#1d3f8a', .25, coat=.8), pc, 20, .001); cyl('p2', (0,.06,.004), (0,.074,.004), .0042, steel_(.2), pc, 16, 0, .0008); [bun(at((-.24+.004*i,.10,.0222*i+.001), O), .3) for i in range(3)]
    dcam([(a, (-.10,-.40,.56), (.01,.0,.0)), (b, (.01,-.33,.50), (.01,.01,.0))], 40, 5.6, (0,.0,.01))
# ------------------------------------------------------------------ power price
def s07(a, b):
    day((30,238)); land(t=(a,b)); T_ = dp(0, 0); [(cpole(x, 0, 9.0), box('ca', (3.0,.09,.12), (x,0,8.72), galv(), None, .005, rot=(0,0,0)), [insul((x+d,0,8.76), .28, .075) for d in (-1.25,0,1.25)]) for x in (-46,46)]
    for s in (-1,1): line3(T_, [(s*46+d,0,9.03) for d in (-1.25,0,1.25)], .9)
    lean(a, b, (-4.2,-7.6,1.5), (-3.2,-7.0,1.7), (.1,0,4.9), 24, 11)
def meter(loc, rot=0, parent=None, val='००४५२.७'):
    e = empty('mt', loc, parent, (0,0,rot)); G = simple('#d9dcd8', .42, bump=.1, name='mtb'); box('b', (.17,.075,.25), (0,-.0375,0), G, e, .012, seg=3); box('t', (.17,.055,.07), (0,-.03,-.165), simple('#8f9694', .5, name='mtt'), e, .008); box('w', (.145,.006,.125), (0,-.077,.035), simple('#1a1f22', .12, coat=1, name='mtw'), e, .006)
    def dr(d, Fn, im): d.rounded_rectangle((0,0,999,359), 20, fill='#9fb59a'); d.text((480,185), val, font=Fn(250), fill='#141a14', anchor='mm'); d.text((900,300), 'kWh', font=Fn(80), fill='#141a14', anchor='mm')
    pic(paint('mlcd', (1000,360), dr), .118, .0425, (0,-.0806,.060), (PI/2,0,0), e, .55, .2)
    def d2(d, Fn, im): d.text((500,80), 'वीज मीटर', font=Fn(130), fill='#e8ecea', anchor='mm'); [d.rectangle((150+i*14,170,150+i*14+(9 if i*7 % 3 else 4),260), fill='#e8ecea') for i in range(50)]
    pic(paint('mlab', (1000,300), d2), .11, .033, (0,-.0806,.005), (PI/2,0,0), e, .2, .4); cyl('ld', (.05,-.082,-.045), (.05,-.076,-.045), .005, quiet(emis('#ff2a1a', 9)), e, 14, 0); cyl('sc', (-.05,-.062,-.165), (-.05,-.056,-.165), .008, steel_(.2), e, 14, .001); cyl('sc', (.05,-.062,-.165), (.05,-.056,-.165), .008, steel_(.2), e, 14, .001); return e
def brick_wall(tint=None): return mesh('wl', [(-6,0,-1),(6,0,-1),(6,0,6),(-6,0,6)], [(0,1,2,3)], plaster('blue_plaster_weathered', 2.4, tint, 1 if tint is None else .6, 1.15, .25), None, False)
def s08(a, b):
    FOG[:] = []; hdri('gold', 150, 1.3, (38,208), 7, '#ffcf98', .6); brick_wall(); wd = pbrm('wood_table_worn', .8, None, 1, .5); box('bd', (.42,.025,.56), (0,-.0125,1.50), wd, None, .004); meter((0,-.025,1.54))
    for x in (-.045,.045): tube('cb', [(x,-.055,1.345),(x*1.2,-.055,1.28),(x*2,-.035,1.20),(x*2,-.03,.0)], .012, simple('#141517', .5, name='cbl'), None, 4)
    cyl('cd', (.0,-.03,1.78), (0,-.03,5), .016, simple('#d8d5cc', .5), None, 20); [box('cl', (.05,.012,.02), (0,-.04,z), steel_(.3), None, .002) for z in (1.95,2.4)]
    tag(['₹९–१०', ('एका युनिटला', .55, AM)], .34, (0,-.09,1.885), AM, w('नऊ')-.05); lean(a, b, (-.42,-1.30,1.62), (-.10,-1.18,1.60), (0,-.03,1.655), 33, 4.5, None, (0,-.09,1.6))
def s09(a, b): day((34,300)); station(car_=(1,), t=(a,b)); lean(a, b, (-5.4,-4.6,1.35), (-4.6,-3.9,1.25), (.55,-1.55,1.05), 25, 8)
def s10(a, b): day(); station(car_=(1,), t=(a,b), landk=dict(traffic=False)); area((-1.9,-2.4,2.0), 26, '#fff0dc', .9, (0,0,1.2)); tag(['₹२०–२५', ('एका युनिटला', .55, AM)], .62, (-.47,-.95,1.93), AM, w('वीस')-.05, None, -.35); lean(a, b, (-1.32,-2.66,1.60), (-1.18,-2.48,1.6), (.02,0,1.42), 32, 4)
# ------------------------------------------------------------------ the first shock: cost
def mound(x, y, r, h, m, seed=1): X, Y = np.meshgrid(np.linspace(-r,r,90), np.linspace(-r,r,90)); q = np.sqrt(X**2+Y**2)/r; Z = h*np.clip(1-q, 0, 1)**.85*(1+.25*nz(X, Y, .6, 4, seed))+.05*nz(X, Y, .22, 4, seed+1)*np.clip(1.15-q, 0, 1)-.03; return gridm('md', X+x, Y+y, Z, m)
def s11(a, b):
    day(); land(pad=(-9,9,-19,7), t=(a,b)); mud = pbrm('brown_mud_03', 2.2, None, 1, .9, .04, .9, 1.05); X, Y = np.meshgrid(np.linspace(-4.2,4.2,120), np.linspace(-4.6,3.6,120)); gridm('mu', X, Y, .035+.05*nz(X, Y, 1.4, 5, 3)*1-.12*np.clip(np.maximum(np.abs(X)-3.5, np.abs(Y+.5)-3.4), 0, 1), mud); mound(2.4, 1.2, 1.7, 1.05, mud)
    wd = pbrm('wood_table_worn', 1.2, None, 1, .5); [box('fw', s, l, wd, None, .004) for s, l in (((1.75,.04,.34),(0,-.80,.20)),((1.75,.04,.34),(0,.70,.20)),((.04,1.5,.34),(-.86,-.05,.20)),((.04,1.5,.34),(.86,-.05,.20)))]; box('cc', (1.68,1.46,.16), (0,-.05,.12), concrete('#b9b5aa', 1.2, 1.0), None, .01); rs = rustm(.3)
    for x in np.linspace(-.7,.7,6): cyl('rb', (x,-.72,.27), (x,.62,.27), .009, rs, None, 10, 0)
    for y in np.linspace(-.65,.55,5): cyl('rb', (-.80,y,.287), (.80,y,.287), .009, rs, None, 10, 0)
    for x in (-.36,.36):
        for y in (-.33,.22): cyl('an', (x,y,.1), (x,y,.80), .013, rs, None, 12, 0)
    [tube('cd', [(x,.1,.1),(x,.1,.45),(x+.02,.12,.85)], .035, simple('#c2521c', .5, name='cnd'), None, 5) for x in (-.08,.08)]; [model('cement_bag', None, (-2.2+.05*i,-.2+.03*i,.05+.17*i), .2*i, 1.0) for i in range(3)]; model('cement_bag', None, (-1.95,-1.0,.05), 1.4); model('concrete_road_barrier_02', None, (2.6,-2.3,.03), .25); model('plastic_crate_02', None, (1.7,-1.6,.05), .5, 1.0)
    for x, y in ((-1.7,-2.4),(1.35,-2.75)): cyl('cn', (x,y,.06), (x,y,.66), .15, simple('#e8541a', .5, bump=.2), None, 32, .004, .028); box('cb', (.38,.38,.035), (x,y,.055), simple('#17181a', .7), None, .01); cyl('cw', (x,y,.32), (x,y,.45), .0915, simple('#eeeeea', .5), None, 32, 0, .065)
    e = empty('sp', (1.15,-.55,.05), None, (.35,.25,.3)); cyl('sh', (0,0,.32), (0,0,1.25), .017, wd, e, 14); mesh('sb', [(-.11,0,.34),(.11,0,.34),(.12,.02,.08),(0,.03,-.02),(-.12,.02,.08)], [(0,1,2,3,4)], steel_(.35), e, True, .003)
    tag(['पहिला धक्का'], 1.9, (-.15,.75,1.75), RD, w('पहिला')-.05, None, -.25); lean(a, b, (-2.5,-5.8,2.0), (-1.6,-5.1,1.85), (0,-.1,.80), 29, 6)
def s12(a, b):
    day((36,240)); land(pad=(-9,9,-19,7), t=(a,b)); box('pl', (1.15,.95,.16), (0,0,.08), concrete('#c9c7c0', 1.6, 1.15), None, .012); [cyl('ab', (sx*.36,sy*.27,.16), (sx*.36,sy*.27,.21), .012, steel_(.3), None, 6, .001) for sx in (-1,1) for sy in (-1,1)]
    c = charger((0,0,0), scr='ready', plinth=False, bakeit=True); Y_ = simple('#d8b012', .7, bump=.4, name='slg'); [tube('sl', [(sx*.40,sy*.28-.02,1.86),(sx*.04,sy*.03,2.95)], .014, Y_, c, 2, False) for sx in (-1,1) for sy in (-1,1)]; [cyl('ey', (sx*.40,sy*.28-.02,1.84), (sx*.40,sy*.28-.02,1.90), .02, steel_(.3), c, 14, .003) for sx in (-1,1) for sy in (-1,1)]
    tube('hk', [(0,0,3.16),(0,0,3.05),(.05,0,2.98),(.03,0,2.90),(-.03,0,2.90),(-.05,0,2.95)], .018, coatm('#c8321c', .4, .3), c, 4); box('hb', (.16,.12,.26), (0,0,3.28), coatm('#e0a90f', .4, .4), c, .02); cyl('wr', (0,0,3.4), (0,0,12), .010, steel_(.4), c, 12, 0)
    n = 10
    for i in range(n+1): u = i/n; s_ = 1-(1-u)**2; c.location = (0,0,.16+.62*(1-s_)); c.rotation_euler = (0,0,.10*(1-s_)*math.cos(u*4)); t = a-.05+(b-a)*.92*u; c.keyframe_insert('location', frame=F(t)); c.keyframe_insert('rotation_euler', frame=F(t))
    tag(['६० kW चार्जर'], .98, (-.10,-.65,.42), AM, w('साठ')-.02, None, -.25); lean(a, b, (-1.75,-4.0,.75), (-1.45,-3.7,.80), (.02,0,1.34), 27, 6)
def s13(a, b): o = (0,-2.7,.76); day(); station(car_=(), t=(a,b), landk=dict(traffic=False)); desk(o, bg=1); lay(30, o, cols=5, h=3); tag(['₹८–१५ लाख', ('फक्त चार्जर', .55, RD)], .52, at((0,.24,.27), o), RD, w('आठ')-.05); dcam([(a, (-.50,-1.12,.50), (0,.10,.17)), (b, (-.18,-1.10,.42), (0,.10,.18))], 32, 5.6, (0,.0,.08), o)
def s14(a, b):
    day((36,235)); land(t=(a,b), pad=(-9,9,-19,4)); dp(1.6, 6.5); G = coatm('#aab2b4', .42, .5); D_ = coatm('#2f3539', .5, .4); [box('ps', (.06,.06,1.75), (x,.12,.875), galv(), None, .004) for x in (-.36,.36)]; [box('cs', s, l, G, None, .004) for s, l in (((.90,.02,1.05),(0,.09,1.35)),((.02,.26,1.05),(-.45,-.03,1.35)),((.02,.26,1.05),(.45,-.03,1.35)),((.90,.26,.02),(0,-.03,.83)),((.98,.34,.03),(0,-.05,1.89)))]
    dr_ = empty('dor', (.46,-.16,1.35), None, (0,0,1.95-PI)); box('dd', (.90,.018,1.03), (-.45,0,0), G, dr_, .006); box('bk', (.82,.012,.97), (0,.075,1.35), simple('#c9a86a', .7, bump=.3), None, .002); meter((-.20,.066,1.60)); meter((.17,.066,1.60), val='०००००.०')
    box('mb', (.62,.07,.17), (0,.035,1.22), simple('#e8eae6', .4), None, .008); [(box('mc', (.052,.05,.12), (-.25+.062*i,-.018,1.22), simple('#f2f3f0', .35), None, .004), box('ml', (.022,.03,.036), (-.25+.062*i,-.050,1.235), simple(('#1c5fae','#c22a1c')[i % 4 == 0], .35), None, .004)) for i in range(9)]
    CB = simple('#111214', .55, name='cbl')
    for i, x in enumerate((-.24,-.08,.08,.24)): tube('cb', [(x,.02,1.13),(x,.0,.98),(x*1.05,-.02,.80),(x*1.3,-.10,.40),(x*1.8-.2,-.45,.06),(x*2.2-1.1,-.9-.1*i,.045),(-5,-1.4-.14*i,.045)], .026, CB, None, 5); cyl('gl', (x*1.05,-.02,.79), (x*1.05,-.02,.86), .042, simple('#b98f3a', .3, 1.0, name='brs'), None, 6, .004)
    [tube('wr', [(-.20+.37*j+dx,.0,1.43),(-.20+.37*j+dx,-.015,1.36),(-.12+.24*j+dx*1.5,-.015,1.32),(-.12+.24*j+dx*1.5,-.01,1.28)], .006, simple(c, .45), None, 2) for j in (0,1) for dx, c in ((-.05,'#b3201c'),(-.017,'#d8b012'),(.017,'#1c4f9a'),(.05,'#141414'))]
    tag(['+ नवीन कनेक्शन'], 1.02, (-.04,-.25,2.10), RD, w('कनेक्शन')-.05); lean(a, b, (-1.25,-2.75,1.55), (-.75,-2.55,1.50), (0,0,1.44), 27, 5.6)
def s15(a, b): day((30,238)); land(t=(a,b)); T_ = dp(0, 0); [line3(T_, [(s*46+d,0,9.03) for d in (-1.25,0,1.25)], .9) for s in (-1,1)]; tag(['+ ट्रान्सफॉर्मर'], 1.35, (-.05,-1.0,3.0), RD, a+.06, None, -.3, .25); lean(a, b, (-1.9,-4.6,1.9), (-1.75,-4.4,1.95), (0,-.2,3.72), 30, 8)
def s16(a, b): day((30,262)); station(car_=(), t=(a,b)); tag(['+ शेड'], 1.5, (-.2,-6.45,2.55), RD, w('शेडचा')-.05, None, -.35, .1); lean(a, b, (-4.7,-13.0,.75), (-4.3,-12.7,.85), (.45,-2.2,3.1), 23, 9)
def s17(a, b):
    day(); desk(t=(a,b), w_=2.0, d_=1.1); L = lay(50, cols=5, h=5, dy=.085); [drop(o, a-.35+i*.026, .30, .14) for i, o in enumerate(L)]; tag([('एकूण बजेट', .6, WHITE), ('₹१५–२५ लाख', 1.1, RD)], .56, at((0,.27,.34), O), RD, w('पंधरा')-.05); dcam([(a, (-.55,-1.10,.78), (0,.06,.12)), (b, (.05,-1.08,.62), (0,.06,.15))], 31, 5.6, (0,.0,.1))
def s18(a, b):
    day(); station(car_=(0,), t=(a,b)); m = quiet(emis('#ff3a2a', 1.6)); X0, X1, Y0, Y1 = -8.6, 8.6, -17.0, 6.0
    for x0, x1, y0, y1 in [(x, x+1.3, Y, Y+.16) for x in np.arange(X0, X1-.5, 2.17) for Y in (Y0,Y1)]+[(X, X+.16, y, y+1.3) for y in np.arange(Y0, Y1-.5, 2.17) for X in (X0,X1)]: flat(x0, x1, y0, y1, .03, m)
    tag(['जागेचा खर्च', ('वेगळा!', 1.3, RD)], 6.0, (.4,-12.0,1.5), RD, w('जागेचा')-.05, None, -.36, -.6); lean(a, b, (-11.5,-28.5,20.5), (-9.5,-28.5,19.5), (.0,-6.0,0), 30, 11)
def s19(a, b): eve(); station(lit=1.25, car_=(), scr='idle', t=(a,b)); tag(['खरा धक्का'], 2.5, (.1,-6.6,2.35), RD, w('खरा')-.02, None, -.18); lean(a, b, (-3.4,-17.6,1.5), (-2.3,-15.0,1.5), (.35,-1.0,2.0), 25, 5.6)
# ------------------------------------------------------------------ the numbers of the country
def s20(a, b):
    day(); desk(t=(a,b))
    def dr(d, Fn, im):
        d.rectangle((0,0,1400,1000), fill='#fbfaf5'); d.rectangle((0,0,1400,170), fill='#0d5e3a'); d.text((60,92), 'EV चार्जिंग रिपोर्ट', font=Fn(110), fill='#fff', anchor='lm'); d.text((60,240), 'देशातील चार्जिंग स्टेशन्स', font=Fn(64), fill='#22302a', anchor='lm'); d.line((70,860,800,860), fill='#22302a', width=5); [d.rectangle((95+i*115,860-h,95+i*115+78,860), fill='#17a35a' if i == 5 else '#8fc7a8') for i, h in enumerate((60,110,190,290,410,540))]; d.text((880,240), 'प्रत्यक्ष वापर', font=Fn(64), fill='#22302a', anchor='lm'); d.ellipse((900,330,1310,740), fill='#d9dcd6'); d.pieslice((900,330,1310,740), -90, -76, fill='#d02a1c'); d.ellipse((1000,430,1210,640), fill='#fbfaf5'); [d.rounded_rectangle((880,790+i*42,880+L_,806+i*42), 6, fill='#b9bfb8') for i, L_ in enumerate((430,390,300))]; d.text((60,940), 'Tarun Udyojak', font=Fn(46), fill='#7a857e', anchor='lm')
    for i in range(3): paper('rps%d' % i, (1400,1000), lambda d, Fn, im: d.rectangle((0,0,1400,1000), fill='#f2f0e8'), .42, .30, at((.006*i-.01,.004*i,.001+.0015*i), O), .03*(i-1)+.02, None, .0012)
    paper('evrep', (1400,1000), dr, .42, .30, at((0,0,.007), O), 0, None, .0012); G = simple('#121316', .25, coat=.8); g = empty('gl', at((.17,-.115,.012), O), None, (0,0,.5)); [tube('gr', [(s*.032+.026*math.cos(t),.021*math.sin(t),.004) for t in np.linspace(0,2*PI,17)[:-1]], .002, G, g, 3, True, True) for s in (-1,1)]; tube('gb', [(-.007,.006,.004),(0,.011,.006),(.007,.006,.004)], .0018, G, g, 2); [tube('gt', [(s*.057,.004,.004),(s*.060,.05,.003),(s*.050,.13,.002)], .0016, G, g, 2) for s in (-1,1)]
    dcam([(a, (-.12,-.48,.74), (.0,.0,.0)), (b, (.0,-.42,.68), (0,.01,.0))], 33, 6, (0,.0,.01))
def s21(a, b):
    """the country from the air at dusk: charging stations everywhere"""
    eve(1.25, ('#8f8fa8',.75)); land(pad=(-9,9,-19,7), t=(a,b), trees=True); R_ = coatm(DGRN, .4, .2); e = empty('ms', (0,0,-300)); box('r', (7,8,.5), (0,0,4), R_, e, .02); box('g', (7.3,8.3,.16), (0,0,3.75), quiet(emis('#36ff94', 16)), e, 0); box('u', (6.2,7.2,.05), (0,0,3.65), quiet(emis('#eaf6ff', 5)), e, 0); [box('p', (.25,.25,3.7), (x,2.5,1.85), galv(), e, 0) for x in (-3,3)]; [box('c', (.8,.6,1.9), (x,1.5,.95), coatm('#e9ebec'), e, .02) for x in (-1.5,1.5)]; box('b', (10,13,.10), (0,-2,.03), asphaltm(3.6, .95), e, 0); bake(e); q = R(5); P_ = [(0,-2)]
    for _ in range(4000):
        x, y = q.uniform(-420,520), q.uniform(-60,620)
        if abs(y-22) > 20 and all(math.hypot(x-u, y-v) > 34 for u, v in P_): P_.append((x,y))
        if len(P_) > 210: break
    kids = [o for o in e.children_recursive if o.type == 'MESH']
    for x, y in P_:
        z = float(np.clip((abs(y-22)-60)/500, 0, 1)*(26+nz(x, y, 260, 4, 5)*30)+np.clip((y-22-260)/600, 0, 1)*(120+nz(x, y, 420, 5, 6)*150)-.10); g = empty('mi', (x,y,max(0,z)+.1), None, (0,0,q.uniform(-.5,.5)))
        for o in kids: n = o.copy(); link(n); n.parent = g; n.matrix_parent_inverse.identity(); n.location = o.location; n.rotation_euler = o.rotation_euler
    t_ = tag(['२९,०००+', ('चार्जिंग स्टेशन्स', .5, AM)], 80, (46,150,66), AM, w('एकोणतीस')-.05, None, -.18, .0); cam([(a, (-14,-62,34), (18,60,0)), (b, (-22,-86,74), (30,90,0))], 26, 16)
def s22(a, b): day(); bigsite(car_=(), t=(a,b)); lean(a, b, (-1.6,-8.4,1.75), (.6,-8.0,1.65), (12.5,-1.9,.55), 24, 11)
def s23(a, b): day(); bigsite(t=(a,b)); tag(['प्रत्यक्ष वापर', ('फक्त १ ते ५%', 1.35, RD)], 10.6, (25,-8.3,7.0), RD, w('एक')-.05, None, -1.5, -.1); lean(a, b, (-6.4,-9.9,10.2), (-5.0,-9.9,9.4), (14.0,-7.9,.6), 23, 11)
# ------------------------------------------------------------------ where people really charge
def s24(a, b):
    day((30,262)); land(pad=(-9,9,-19,3), traffic=False, t=(a,b)); hy = 22; v = 15; X = lambda t, x0: x0-v*(t-a); K = lambda x0, y: [(t, (X(t,x0),y,.04)) for t in np.linspace(a-.3, b+.3, 24)]
    drivev(ev((0,0,0), PI, '#1d5f8a', port=0), K(20,hy+3)); roll(cars.car('#d8d3c6', 'suv', (0,0,.04), PI) if 0 else car('#d8d3c6', 'suv', (0,0,.04), PI), K(48,hy+7)); roll(car('#8f1a16', 'hatch', (0,0,.04), 0), [(a-.3, (-70,hy-7,.04)), (b+.3, (-70+17*(b-a+.6),hy-7,.04))])
    c = lambda t, dx, y, z, tx: (t, (X(t,20)+dx, y, z), (X(t,20)+tx, hy+2.75, .92)); cam([c(float(t), -7.6+1.0*u, hy+5.3-.3*u, 1.05-.05*u, -.3+.1*u) for u in np.linspace(0, 1, 20) for t in (a+(b-a)*u,)], 31, 5)
def home(lit=1.0):
    wl = plaster('painted_plaster_wall', 3.0, '#e8d6b0', .8, 1.15, .3); w2 = plaster('grey_plaster_02', 3.0, None, 1, 1.0); C_ = plaster('concrete_wall_006', 2.6, '#d8d2c4', .6, 2.0, .35)
    mesh('fl', [(-9,-12,0),(9,-12,0),(9,3,0),(-9,3,0)], [(0,1,2,3)], pbrm('concrete_pavement_02', 2.4, None, 1, .5, .01, .7, 1.0), None, False); box('w', (9,.25,6.4), (0,1.6,3.2), wl, None, .01); box('sl', (9.4,1.5,.18), (0,.95,3.2), C_, None, .01); box('sl2', (9.4,1.2,.18), (0,1.1,6.4), C_, None, .01); box('bs', (9.02,.30,.55), (0,1.58,.275), w2, None, .01); [cyl('co', (x,.35,0), (x,.35,3.1), .13, C_, None, 28, .01) for x in (-4.4,4.4)]
    window(-2.9, 1.33, 1.75, 1.5, 1.3, 1, None, True, 1); window(-2.6, 1.33, 4.9, 1.5, 1.3, 1, None, True, 1); window(1.6, 1.33, 4.9, 1.5, 1.3, 1, None, True, 1); wd = pbrm('wood_table_worn', 1.0, '#8a5a34', .6, .5); box('dr', (1.0,.08,2.1), (3.5,1.45,1.05), wd, None, .01); [box('df', s, l, simple('#e9e2d0', .5), None, .006) for s, l in (((.09,.12,2.2),(2.95,1.44,1.1)),((.09,.12,2.2),(4.05,1.44,1.1)),((1.19,.12,.09),(3.5,1.44,2.18)))]
    [(cyl('lb', (x,1.40,2.62), (x,1.32,2.62), .07, simple('#3a3d40', .4), None, 20), box('le', (.16,.10,.22), (x,1.27,2.5), quiet(emis('#ffd9a0', 9*lit)), None, .03), light('POINT', (x,1.05,2.45), 55*lit, '#ffc98a', .10)) for x in (-1.2,2.5)]
    model('potted_plant_04', None, (-4.0,.9,0), 0, 2.2); model('planter_pot_clay', None, (4.5,.6,0), 0, 1.3); model('potted_plant_04', None, (2.55,1.1,0), 1, 1.7)
def wallbox(loc=(-.2,1.46,1.25), to=None, txt=True):
    e = empty('wb', loc); prism('b', rrect(.26,.40,.06,10), -.11, 0, coatm('#f0f2f3', .3, .1), e, .014, seg=4); prism('f', rrect(.20,.30,.04,8), -.004, .004, simple('#0a0c0e', .08, coat=1), e, .002, (0,-.112,.01)); cyl('rg', (0,-.118,.06), (0,-.116,.06), .058, quiet(emis('#2dff8a', 7)), e, 48, 0); cyl('ri', (0,-.1195,.06), (0,-.1165,.06), .046, simple('#0a0c0e', .1, coat=1), e, 48, 0)
    def dr(d, Fn, im): d.polygon([(x*2,y*2) for x, y in ((55,5),(20,60),(45,60),(35,98),(82,42),(55,42),(75,5))], fill='#2dff8a')
    pic(paint('wbi', (200,200), dr), .055, .055, (0,-.1205,.06), (PI/2,0,0), e, 2, .3); tube('cd', [(0,-.03,.2),(0,-.03,1.9)], .012, simple('#e8e4da', .5), e, 3); return e
def homecar(x=.55, y=-2.5, col='#e9ebec', lamp=0.0):
    ev((x,y,0), PI/2, col, port=-1, lamp=lamp); p = PORT(-1); g = (x-p[1], y+p[0]+.055, p[2]); ccs(g, (0,0,0), None, 1.0); cable([(-.2,1.40,1.05),(-.2,1.30,.80),(-.32,1.18,.20),(-.30,.8,.04),(g[0]-.2,.35,.04),(g[0]-.05,g[1]+.36,.14),(g[0],g[1]+.29,g[2]-.33),(g[0],g[1]+.268,g[2]-.15)], .013)
def s25(a, b): eve(.34, ('#3a3f5a',.4)); home(1.6); wallbox(); homecar(); area((-2.5,-5,3.4), 60, '#8fa8ff', 2.2, (0,-1,1)); lean(a, b, (-3.5,-7.3,1.45), (-3.3,-7.0,1.42), (.35,0,1.35), 25, 4, None, (0,-.6,1))
def s26(a, b):
    FOG[:] = []; hdri('gold', 150, .10, (38,248), 0); fl = pbrm('concrete_floor_02', 3.0, '#a9aca8', .6, .3, .004, .4, 1.0, .35); cw = plaster('concrete_wall_006', 2.6, '#d6d8d4', .6, 2.0, .35); mesh('fl', [(-16,-14,0),(20,-14,0),(20,6,0),(-16,6,0)], [(0,1,2,3)], fl, None, False); box('ce', (36,20,.3), (2,-4,3.35), cw, None, 0); box('wb', (36,.2,3.4), (2,1.5,1.6), cw, None, 0); box('wr', (.2,20,3.4), (17,-4,1.6), cw, None, 0); box('wd', (36,.012,.9), (2,1.392,.45), simple('#1c6fae', .5, bump=.2), None, 0)
    for x in (-4.05,4.05,12.15): box('cl', (.5,.5,3.3), (x,-.2,1.6), cw, None, .02); [box('cy', (.515,.515,.18), (x,-.2,.35+.36*i), simple('#e0b013' if i % 2 == 0 else '#17181a', .55), None, .02) for i in range(4)]
    for x in np.arange(-2.7, 14, 2.7): flat(x-.05, x+.05, -5.2, .9, .012, wornp('#eceae2'))
    for i, x in enumerate((-1.35,1.35,6.75,9.45)): ev((x,-2.35,0), PI/2, ('#8f1a16','#e9ebec','#1d5f8a','#5d666d')[i], port=1)
    for x in (-1.35,1.35,4.95 if 0 else 6.75,9.45): wallbox((x-.35,1.38,1.35)); p = PORT(1); g = (x-p[1],-2.35+p[0]+.055,p[2]); ccs(g, (0,0,0)); cable([(x-.35,1.32,1.15),(x-.40,1.22,.5),(x-.45,.9,.05),(g[0]-.15,.5,.05),(g[0],g[1]+.30,g[2]-.35),(g[0],g[1]+.268,g[2]-.15)], .013)
    for x in (-2.7,2.7,8.1):
        for y in (-7.5,-3.0): box('tl', (1.3,.14,.06), (x,y,3.12), quiet(emis('#eef5ff', 9)), None, .01); area((x,y,3.05), 260, '#e8f1ff', 1.3, (x,y,0))
    cyl('pi', (-16,-1.2,2.95), (20,-1.2,2.95), .06, coatm('#b3201c', .4), None, 20, 0); cyl('pi', (-16,-1.5,3.0), (20,-1.5,3.0), .035, galv(), None, 16, 0); shopsign('ऑफिस पार्किंग', 2.5, .55, (.0,1.33,2.45), '#0f4f8a', '#ffffff', emit=.35); lean(a, b, (-4.0,-9.6,1.65), (-3.0,-9.4,1.60), (.75,-1.0,1.35), 24, 8)
def s27(a, b): day((40,140)); station(car_=(0,1), t=(a,b), colour=2); ev((-6.4,-9.6,.0), .55, '#5d666d') if 0 else None; tag(['दिवसाला', ('२–३ गाड्या', 1.3, RD)], 2.0, (.85,-8.6,.98), RD, w('दोन')-.05, None, .28, -.12); lean(a, b, (5.0,-14.6,3.5), (3.7,-14.0,3.1), (-.15,-2.0,1.75), 25, 9)
# ------------------------------------------------------------------ what eats the income
def s28(a, b):
    day(); desk(t=(a,b)); hand_stand(O)
    def dr(d, Fn, im):
        d.rounded_rectangle((0,0,999,2059), 90, fill='#f3f6f4'); d.rounded_rectangle((0,0,999,330), 90, fill='#0d5e3a'); d.rectangle((0,200,999,330), fill='#0d5e3a'); d.text((500,190), 'चार्जिंग App', font=Fn(130), fill='#fff', anchor='mm'); d.ellipse((350,420,650,720), outline='#17a35a', width=26); d.polygon([(x*.62+405,y*.62+430) for x, y in ((150,0),(20,250),(120,250),(70,460),(290,170),(180,170),(240,0))], fill='#17a35a'); d.text((500,830), 'चार्जिंग पूर्ण', font=Fn(110), fill='#1b2a22', anchor='mm')
        for y, t, c, bgc in ((1010,'गाडीचं बिल','#1b2a22','#ffffff'),(1250,'− App कमिशन','#ffffff','#c9281c'),(1490,'तुमच्या खात्यात','#1b2a22','#ffffff')): d.rounded_rectangle((60,y-95,940,y+95), 36, fill=bgc); d.text((110,y+6), t, font=Fn(106), fill=c, anchor='lm')
        d.rounded_rectangle((60,1720,940,1900), 60, fill='#17a35a'); d.text((500,1814), 'पुढे', font=Fn(110), fill='#fff', anchor='mm')
    phonep(at((0,0,.195), O), (-.22,0,0), dr, 'appph', es=1.1); [bun(at((-.25+.003*i,.05,.0222*i+.001), O), -.2) for i in range(3)]; dcam([(a, (.24,-.72,.30), (0,.0,.175)), (b, (.02,-.63,.26), (0,.0,.18))], 40, 4.5, (0,-.03,.17))
def s29(a, b):
    day(); station(car_=(), t=(a,b), landk=dict(traffic=False)); D_ = simple('#0b0c0e', .7); box('hol', (.60,.012,.62), (0,-.178,.70), D_, None, .004)
    for i in range(4): box('mod', (.52,.05,.115), (0,-.185,.47+.145*i), galv(), None, .004); [box('vt', (.30,.004,.010), (-.05,-.212,.445+.145*i+.016*k), simple('#14171a', .6), None, 0) for k in range(4)]; cyl('ld', (.20,-.212,.47+.145*i), (.20,-.2085,.47+.145*i), .008, quiet(emis(('#2dff8a','#ff3a1a')[i == 1], 14)), None, 14, 0)
    [tube('wr', [(.23,-.20,.47+.145*i),(.31,-.27,.44+.145*i),(.30,-.25,.34+.145*i),(.23,-.20,.33+.145*i)], .007, simple(c, .4), None, 2) for i, c in enumerate(('#b3201c','#d8b012','#1c4f9a','#141414'))]
    pn = empty('pn', (-1.02,-1.0,.36), None, (-.22,0,.25)); box('p', (.62,.02,.66), (0,0,0), coatm('#e9ebec'), pn, .006); [box('v', (.44,.006,.010), (0,-.011,-.2+.03*i), simple('#30353a', .5), pn, .002) for i in range(9)]
    tb = empty('tb', (.62,-1.0,0), None, (0,0,-.3)); m = coatm('#b3201c', .35, .5); box('t', (.46,.22,.20), (0,0,.12), m, tb, .012); tube('th', [(-.16,0,.22),(-.16,0,.30),(.16,0,.30),(.16,0,.22)], .010, steel_(.3), tb, 3, False); st = steel_(.22); [cyl('sd', (-.10+.11*i,-.23,.012), (-.02+.11*i,-.42,.012), .006, st, tb, 12, .001) for i in range(3)]; [cyl('sh', (-.14+.11*i,-.14,.018), (-.10+.11*i,-.23,.014), .016, simple(('#d8b012','#1c4f9a','#c2521c')[i], .4), tb, 14, .004) for i in range(3)]
    tag(['− मेंटेनन्स'], .74, (.0,-.62,1.36), RD, a+.05, None, -.25); lean(a, b, (-1.35,-3.5,1.35), (-1.2,-3.3,1.32), (.0,-.1,.98), 29, 5, None, (0,-.3,.9))
def s30(a, b):
    day(); desk(t=(a,b)); [bun(at((.0+.003*i,.055,.0222*i+.001), O), .06) for i in range(2)]
    def dr(d, Fn, im): d.rectangle((0,0,1000,520), fill='#d9b27a'); d.polygon([(0,0),(500,240),(1000,0)], fill='#cda468'); d.line([(0,0),(500,240),(1000,0)], fill='#a9834c', width=5); d.text((500,385), 'जागेचं भाडं', font=Fn(170), fill='#4a2a10', anchor='mm')
    paper('rentv', (1000,520), dr, .25, .13, at((0,-.065,.003), O), -.05, None, .004); br = simple('#c99a45', .28, 1.0, name='brass'); k = empty('ky', at((.17,-.03,.004), O), None, (0,0,.7)); tube('kr', [(.018*math.cos(t),.018*math.sin(t),0) for t in np.linspace(0,2*PI,13)[:-1]], .0016, steel_(.2), k, 3, True, True); [(cyl('kh', (.03,s*.012,-.001), (.03,s*.012,.0015), .012, br, k, 24, .0005), box('kb', (.036,.006,.002), (.058,s*.016,0), br, k, .0005), box('kt', (.010,.005,.002), (.068,s*.016-.005,0), br, k, .0005)) for s in (-1,1)]
    tag(['− जागेचं भाडं'], .25, at((.03,.12,.115), O), RD, a+.08); dcam([(a, (-.24,-.60,.40), (0,.0,.045)), (b, (-.10,-.56,.36), (0,.0,.05))], 41, 5, (0,-.04,.02))
def s31(a, b):
    day(); desk(t=(a,b), car_=()); L = lay(6, cols=2, h=3, dx=.17); [slide(o, a+.05+.13*i, ((-.95,.95,-.95,.95,-.95)[i],.05,0), .5) for i, o in enumerate(L[::-1][:5])]; tag(['दमछाक!'], .30, at((-.045,.16,.17), O), RD, w('दमछाक')-.05); dcam([(a, (.34,-.76,.42), (0,.02,.06)), (b, (-.04,-.66,.33), (-.05,.02,.075))], 38, 5, (0,-.02,.03))
# ------------------------------------------------------------------ who earns
def hotel(x=-13, y=1.0, W_=11, lit=()):
    building(x, W_, 1, WALLS['y'](), 2, y=y, ground=(('open','हॉटेल','#a01818','#fff0c0','शुद्ध शाकाहारी'),('open','चहा · नाश्ता','#0f4f8a','#ffe9a8','२४ तास')), lit=lit, gh=3.6); shopsign('हॉटेल · नाश्ता', W_*.86, 1.05, (x+W_/2,y-.74,3.95), '#8a1414', '#ffe9b0', emit=.12)
    for i, (tx, ty) in enumerate(((x+2.2,y-3.2),(x+5.4,y-3.0),(x+8.6,y-3.3))):
        box('tt', (1.1,.75,.03), (tx,ty,.75), steel_(.3), None, .006); [cyl('tl', (tx+sx*.45,ty+sy*.28,0), (tx+sx*.45,ty+sy*.28,.74), .018, coatm('#33383c'), None, 14) for sx in (-1,1) for sy in (-1,1)]; [model('plastic_monobloc_chair_01', None, (tx+dx,ty+dy,0), r) for dx, dy, r in ((-.95,.0,PI/2),(.95,.05,-PI/2))]
def pump(x=8, y=-2.5, h=5.0):
    P_ = coatm('#eceeee', .35, .3); OR = coatm('#d8481a', .3, .2); BL_ = coatm('#17407f', .3, .2); W_, Dp = 10, 7; [box('cl', (.42,.42,h), (x+sx*3.3,y+.4,h/2), P_, None, .03) for sx in (-1,1)]; [box('cb', (.46,.46,1.1), (x+sx*3.3,y+.4,.75), BL_, None, .03) for sx in (-1,1)]; box('rf', (W_,Dp,.30), (x,y,h+.25), P_, None, .02)
    [box('fa', s, l, OR, None, .02) for s, l in (((W_+.1,.10,.85),(x,y-Dp/2,h+.35)),((.10,Dp,.85),(x-W_/2,y,h+.35)),((.10,Dp,.85),(x+W_/2,y,h+.35)))]; [box('fb', (W_+.13,.12,.16), (x,y-Dp/2,h+z), BL_, None, .01) for z in (0.0,)]
    def dr(d, Fn, im): d.text((1000,205), 'पेट्रोल पंप', font=Fn(330), fill='#ffffff', anchor='mm')
    pic(paint('ptsign', (2000,400), dr), 4.2, .84, (x,y-Dp/2-.056,h+.42), (PI/2,0,0), None, .7, .4); [(box('ll', (1.1,.5,.03), (x+dx,y+dy,h+.09), quiet(emis('#f2f7ff', 5)), None, .01)) for dx in (-3,0,3) for dy in (-2,1.6)]; box('is', (8.6,1.3,.18), (x,y+.4,.09), concrete('#c9c7c0', 1.6, 1.1), None, .03); [box('ie', (.7,.03,.12), (x-4+.8*i,y-.26,.09), simple(('#d8b012','#1b1b1c')[i % 2], .55), None, .004) for i in range(11)]
    for i, dx in enumerate((-1.45,1.45)):
        e = empty('dp', (x+dx,y+.4,.18)); box('b', (1.05,.55,1.05), (0,0,.55), P_, e, .03); box('b2', (1.0,.50,.62), (0,0,1.40), BL_, e, .03); box('tp', (1.1,.60,.24), (0,0,1.83), OR, e, .03)
        def d2(d, Fn, im): d.rectangle((0,0,800,420), fill='#0a1210'); [d.text((760,y_), t, font=Fn(150), fill='#ff8a2a', anchor='rm') for y_, t in ((110,'००.००'),(300,'०.००'))]; d.text((40,110), '₹', font=Fn(110), fill='#cfd8d4', anchor='lm'); d.text((40,300), 'लि.', font=Fn(90), fill='#cfd8d4', anchor='lm')
        def d3(d, Fn, im): d.text((500,110), n_, font=Fn(190), fill='#fff', anchor='mm')
        n_ = ('पेट्रोल','डिझेल')[i]; pic(paint('dscr', (800,420), d2), .72, .378, (0,-.254,1.42), (PI/2,0,0), e, 1.1, .2); pic(paint('dnm%d' % i, (1000,220), d3), .8, .176, (0,-.304,1.84), (PI/2,0,0), e, .6, .4); [box('hs', (.12,.10,.20), (s*.36,-.30,.86), plastic('#1a1c1f'), e, .015) for s in (-1,1)]
        for s in (-1,1): G = plastic(('#1f8a3c','#1a1c1f')[i]); tube('ng', [(s*.36,-.37,.80),(s*.36,-.42,.95),(s*.36,-.37,1.02)], .020, G, e, 4); tube('ho', [(s*.36,-.37,.80),(s*.40,-.55,.35),(s*.52,-.50,.12),(s*.60,-.25,.35),(s*.56,-.05,1.2),(s*.53,0,1.55)], .017, simple('#0e0f11', .5, name='cbl'), e, 4)
def s32(a, b):
    day(); land(pad=(-26,26,-22,8), t=(a,b)); hotel(-13.0, .5, 9); pump(10.0, -2.0); [baymark(x) for x in (-1.35,1.35)]; charger((0,.15,0), scr='charge', out=(1,)); ev((1.35,-3.62,.012), PI/2, '#1d5f8a', port=1); p = PORT(1); plug((1.35-p[1],-3.62+p[0]+.055,p[2]+.012), 1, (0,.15,0)); shed(-3.05, 3.05, lit=.35, posts=(-2.85,2.85)); ev((-9.5,-6.8,0), .1, '#e9ebec'); ev((9.0,-4.2,0), 0, '#8f1a16'); 
    tag(['तेच कमावतायत'], 10, (-1.0,1.0,9.2), GN, w('कमावतायत')-.05, None, -.75, -.2); lean(a, b, (-25,-23,11.5), (-21.5,-23.5,10), (-1.6,-2.5,3.0), 25, 13)
def s33(a, b): day((36,232)); land(pad=(-26,26,-22,8), t=(a,b)); hotel(-5.5, .5); charger((7.4,.15,0)); ev((4.3,-4.6,0), PI/2, '#8f1a16'); tag(['हॉटेल', ('+ चार्जर', .8, GN)], 1.9, (.4,-3.5,3.0), GN, w('हॉटेल')-.05, None, -.1) if 0 else None; lean(a, b, (-5.4,-12.4,1.7), (-4.2,-11.4,1.65), (.2,-.8,2.45), 24, 9)
def s34(a, b): day(); land(pad=(-26,26,-22,8), t=(a,b)); pump(0, -1.0); ev((-2.4,-3.0,0), 0, '#e9ebec'); lean(a, b, (-5.2,-15.6,1.6), (-4.6,-14.8,1.6), (.1,-1.5,2.75), 24, 9)
def glasst(p, r=.032, h=.082):
    g = glass('#ffffff', .03); revolve('gl', [(.001,.0),(r*.78,.0),(r*.80,.004),(r,h),(r*.95,h),(r*.75,.008),(.001,.007)], g, None, 48, p, axis='Z'); revolve('te', [(.001,.0085),(r*.735,.0085),(r*.90,h*.80),(.001,h*.80)], simple('#7a421a', .2, coat=.5, name='tea'), None, 48, p, axis='Z')
def s35(a, b):
    o = (-1.4,-7.2,.76); day(); station(car_=(1,), t=(a,b), landk=dict(traffic=False)); desk(o, bg=1); glasst(at((-.09,.0,.001), o)); glasst(at((.02,.07,.001), o)); steelplate(at((.17,-.03,.001), o), .10); vm = pbrm('concrete_wall_004', .10, '#b8742a', 1, .8, .003, .9, 1.5)
    for i, (x, y, z, r) in enumerate(((-.032,-.02,.022,.030),(.034,-.026,.022,.031),(.004,.034,.022,.030),(.003,-.004,.058,.029))): V, Fc = ico(4); V = np.asarray(V, float); V = V*(1+.05*np.sin(V[:, 0]*9+i)*np.sin(V[:, 1]*8)+.025*np.sin(V[:, 2]*23+V[:, 0]*19))[:, None]*[r,r,r*.80]; mesh('vd', V.tolist(), np.asarray(Fc).tolist(), vm, None, True, loc=at((.17+x,-.03+y,.004+z), o), angle=180)
    [tube('mr', [at((.17-.07+.01*k,-.10-.012*k,.018), o), at((.17-.03+.01*k,-.115-.012*k,.022), o), at((.17+.02,-.105-.01*k,.017), o)], .0045, simple('#3f7a2a', .35, coat=.4), None, 3) for k in range(2)]; steam(at((-.09,.0,.075), o), .07, .17, (a,b), .55, 0, 3, 1); steam(at((.02,.07,.075), o), .07, .17, (a,b), .5, 0, 3, 2)
    tag(['चहा-नाश्त्याचा धंदा'], .34, at((.04,.24,.235), o), GN, w('चहा')-.05); dcam([(a, (-.30,-.74,.30), (.05,.05,.105)), (b, (-.12,-.70,.25), (.05,.05,.11))], 36, 5, (0,.0,.05), o)
def s36(a, b):
    day((22,255), 9, 1.05, '#ffcf98'); land(pad=(-4,4,-8,3), t=(a,b), near=0); charger((0,.15,0), scr='idle'); [baymark(x) for x in (-1.35,1.35)]; wd = plaster('concrete_wall_006', 1.6, None, 1, 1.05, .6); st = rustm(.3)
    P_ = [(x, 8.0) for x in np.arange(-15,16,3.0)]+[(s*15, y) for y in np.arange(-13,8,3.0) for s in (-1,1)]; [box('fp', (.11,.11,1.45), (x,y,.70), wd, None, .008) for x, y in P_]; [cyl('fw', p0, p1, .005, st, None, 6, 0) for z in (.45,.85,1.25) for p0, p1 in (((-15,8,z),(15,8,z)),((-15,-13,z),(-15,8,z)),((15,-13,z),(15,8,z)))]
    tag(['रिकामा प्लॉट'], 4.6, (.2,1.4,4.0), RD, w('रिकामा')-.05, None, -.12); lean(a, b, (-4.0,-18.0,2.3), (-3.0,-15.0,2.1), (.1,0,2.0), 27, 11)
def s37(a, b):
    FOG[:] = []; hdri('gold', 150, 1.3, (38,208), 7, '#ffcf98', .6); brick_wall('#d8cdb0'); z0 = 1.60; W_, H_ = .52, .62; T_ = np.linspace(a+.30, w('सहा')+.02, 5); st = steel_(.25)
    box('bk', (W_+.05,.018,H_+.12), (0,-.010,z0-.01), simple('#5a2a1c', .5, bump=.3), None, .006); cyl('nl', (0,0,z0+H_/2+.13), (0,-.03,z0+H_/2+.13), .005, st, None, 12); [tube('sg', [(s*.16,-.012,z0+H_/2+.04),(0,-.018,z0+H_/2+.13)], .0015, simple('#d8d0c0', .8), None, 1) for s in (-1,1)]
    for i in range(6):
        n_ = '१२३४५६'[i]
        def dr(d, Fn, im): d.rectangle((0,0,1000,1190), fill='#f7f2e4'); d.rectangle((0,0,1000,250), fill='#a51f1f'); d.text((500,135), 'वर्ष', font=Fn(200), fill='#ffe9b0', anchor='mm'); d.text((500,690), n_, font=Fn(720), fill='#23232a' if i < 4 else '#c4141c', anchor='mm'); d.text((500,1110), 'Tarun Udyojak', font=Fn(56), fill='#8a7f66', anchor='mm')
        e = empty('pg', (0,-.024-.0012*(5-i),z0+H_/2)); q = pic(paint('yr%d' % i, (1000,1190), dr), W_, H_, (0,0,-H_/2), (PI/2,0,0), e, 0, .7)
        if i < 5:
            t = float(T_[i])
            for u in np.linspace(0, 1, 9): e.rotation_euler = (-1.9*u*u if u < .6 else -1.9*.36-1.2*(u-.6), .25*u*u*(1 if i % 2 else -1), 0); e.location = (.25*u*u*(1 if i % 2 else -1), -.024-.0012*(5-i)-.35*u*u, z0+H_/2+.03*math.sin(u*PI)-3.4*max(0,u-.2)**2); [e.keyframe_insert(k, frame=F(t+.55*u)) for k in ('location','rotation_euler')]
    [cyl('rn', (-W_/2+.03+i*.04,-.02,z0+H_/2+.006), (-W_/2+.045+i*.04,-.02,z0+H_/2+.006), .013, st, None, 14, .002) for i in range(12)]; tag(['५–६ वर्षं', ('पैसे परत निघायला', .5, RD)], .50, (0,-.16,z0-.375), RD, w('पाच')-.05); lean(a, b, (-.42,-1.95,1.60), (-.12,-1.75,1.56), (0,0,1.49), 33, 5.6, None, (0,-.05,1.5))
# ------------------------------------------------------------------ the question
def s38(a, b): day((24,250), 10, 1.1, '#ffd29a'); land(t=(a,b), pad=(-9,9,-19,7)); ev((.2,-2.0,0), -PI/2-.55, '#e9ebec', lamp=1.0); lean(a, b, (-3.1,-7.5,.85), (-2.2,-7.1,.80), (.08,-2.2,.95), 31, 5)
def s39(a, b):
    day((36,20)); station(car_=(0,), t=(a,b)); X_, Y_ = 1.35, -3.62; ev((X_,Y_,.012), PI/2, '#1d5f8a', port=1); p = PORT(1); g = (X_-p[1], Y_+p[0]+.055, p[2]+.012); e = empty('gn', g); ccs((0,0,0), (0,0,0), e, 1.12); t1 = w('चार्जर')
    cable([(0,.300,-.17),(0,.33,-.30),(-.10,.42,-.55),(-.45,.75,-.62),(-.9,1.3,-.66)], .0185, e)
    for u in np.linspace(0, 1, 9): s_ = (1-u)**2; e.location = (g[0]-.05*s_, g[1]+.34*s_, g[2]+.05*s_); e.rotation_euler = (.12*s_,0,.18*s_); [e.keyframe_insert(k, frame=F(a+(t1-a)*u)) for k in ('location','rotation_euler')]
    area((-.6,.2,1.9), 22, '#fff0dc', .8, g); lean(a, b, (g[0]-1.15,g[1]+1.05,1.22), (g[0]-.95,g[1]+.90,1.12), (g[0]+.03,g[1]+.12,.71), 32, 5.6, None, g)
def s40(a, b): eve(.62, ('#6a6a86',.5)); home(1.6); wallbox(); homecar(); area((-2.5,-5.5,3.6), 90, '#ffd9b0', 2.4, (0,-1,1)); tag(['घरीच?'], 1.7, (-.75,-.2,2.35), BL, w('घरीच')-.05, None, -.2) ; cam([(a, (-4.0,-8.4,1.55), (.35,0,1.60)), (b, (-3.0,-7.4,1.45), (.35,0,1.50))], 24, 4, (0,-.6,1))
# ------------------------------------------------------------------ driver
def make(name, fn=None):
    reset(); a, b = CUTS.get(name, (0, 2)); T0[0] = a; pe.T0[0] = a; NOW[0] = name; FOG.clear(); (fn or globals()[name])(a, b); FOG and fog(1500, *FOG[0]); setup(bounces=4); s = C.scene; s.cycles.denoising_prefilter = 'FAST'; s.cycles.denoising_quality = 'BALANCED'; s.cycles.adaptive_min_samples = 3; s.cycles.diffuse_bounces = 1; s.cycles.glossy_bounces = 1; s.cycles.max_bounces = 3; s.cycles.use_light_tree = False; s.cycles.sample_clamp_indirect = .7; s.cycles.sample_clamp_direct = 6; s.cycles.blur_glossy = 1.0; s.cycles.transparent_max_bounces = 16; s.frame_start = 1; s.camera.data.shift_y = -.05; s.camera.data.clip_start = .02; s.render.threads_mode = 'FIXED'; s.render.threads = int(os.environ.get('THREADS', 4)); return a, b
if __name__ == '__main__':
    name, mode, out = sys.argv[1:4]; t0 = time.time(); a, b = make(name); s = C.scene; print(name, 'built %.1fs' % (time.time()-t0), len(bpy.data.objects), 'objs', flush=True); EX = SJ['expo'].get(name, 0)
    if mode == 'still':
        sys.argv = sys.argv[:1]+sys.argv[1:]; import grade_r as GR; import cv2; w_, h_, n = [int(x) for x in sys.argv[5:8]] if len(sys.argv) > 7 else (360, 640, 8); s.render.resolution_x, s.render.resolution_y, s.cycles.samples = w_, h_, n; im = s.render.image_settings; im.file_format = 'OPEN_EXR'; im.color_mode = 'RGB'; im.color_depth = '16'
        for i, x in enumerate(sys.argv[4].split(',')): t = a+(b-a)*float(x[1:]); t1 = time.time(); s.frame_set(int(round(F(t)))); p = out.replace('.png', f'_{i}'); s.render.filepath = p+'.exr'; bpy.ops.render.render(write_still=True); q = GR.finish(GR.rd(p+'.exr'), name, 10); cv2.imwrite(p+'.png', cv2.resize(q, (w_, h_), interpolation=cv2.INTER_AREA)[..., ::-1]); os.environ.get('KEEP') or os.remove(p+'.exr'); print(f'  {name} {t:.2f} {time.time()-t1:.1f}s', flush=True)
    else:
        w_, h_, n = [int(x) for x in sys.argv[4:7]]; s.render.resolution_x, s.render.resolution_y, s.cycles.samples = w_, h_, n; vl = s.view_layers[0]; vl.use_pass_vector = True; vl.use_pass_z = True; vl.pass_alpha_threshold = 0; im = s.render.image_settings
        try: im.media_type = 'MULTI_LAYER_IMAGE'
        except Exception: pass
        im.file_format = 'OPEN_EXR_MULTILAYER'; im.color_depth = '16'; im.exr_codec = 'DWAA' if name in FAST else 'ZIP'; W = sys.argv[7:]; s.frame_step = int(W[2]) if len(W) > 2 else (1 if name in FAST else 2); s.frame_start = int(W[0]) if W else 1; s.frame_end = int(W[1]) if W else int(math.ceil((b-a)*30))+2; s.render.use_persistent_data = True
        s.render.use_overwrite = False; s.render.use_placeholder = False; os.makedirs(out, exist_ok=True); s.render.filepath = f'{out}/{name}_'; last = [time.time()]
        def post(*_): print(f'  f{s.frame_current} {time.time()-last[0]:.1f}s', flush=True); last[0] = time.time()
        bpy.app.handlers.render_write.append(post); bpy.ops.render.render(animation=True)
        if name not in FAST and not W:      # real in-between frames while a sign pops in
            for f in sorted({q for t in POPS for q in range(int(F(t))-1, int(F(t+.40))+2) if q % 2 == 0 and 1 < q < s.frame_end}):
                p = f'{out}/{name}_{f:04d}.exr'
                if not os.path.exists(p): s.frame_set(f); s.render.filepath = p; bpy.ops.render.render(write_still=True)
        print(name, 'DONE %.0fs' % (time.time()-t0), flush=True)
