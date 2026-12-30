"""Props of the vafa-momos reel: momos (steam, tandoori, kurkure), bamboo steamer, chutneys, steam logo, box, tub, loyalty card, plan book, 80 sq ft glass counter, old cart, and the shared desk / office / street props.
Table-top props in metres; the counter is modelled at real size (3.05 m wide) and scaled where it is a miniature."""
import kit; from kit import *
from mathutils import noise as MN_
A8, HB, HS = 'Anek-800.ttf', 'Hind-Bold.ttf', 'Hind-SemiBold.ttf'
GREEN, LEAF, RED, INK = '#3f9b2f', '#2c7a24', '#7d1f5e', '#0b2a33'
def cream(): return pcoat(CREAM)
_blob_ = kit._blob
COR, BAM, MINT = '#ef5a3c', '#d9a860', '#4f9e3a'
# ------------------------------------------------------------------ food
MESH = {}
def _goo(c1, c2, name, r=.25, grain=0):
    def f(): n = N(name); v = n.coord(); a = n.noise(160, 4, .6, v); n.p(Base_Color=n.mix(n.ramp(a, .35, .65), srgb(c1), srgb(c2)), Roughness=r, Coat_Weight=.5 if r < .5 else 0, Coat_Roughness=.15); n.bump(a, .4 if grain else .2, .0012); return n.m
    return mat(('goo', name), f)
CHUT = lambda: _goo('#2f7a1c', '#5cab2c', 'chutney'); LAL = lambda: _goo('#a81c08', '#e0461a', 'lalchutney', .85, 1); BUTTER = lambda: _goo('#ffdf6a', '#ffeb9a', 'butter', .12); TAM = lambda: _goo('#4a1608', '#7a2a10', 'tamarind', .12)
def smear(m, R=.040, z=.0, parent=None, seed=1, drip=.6, h=.0045, squish=.92):
    """sauce layer with drips running over the edge"""
    r = np.random.default_rng(seed); nu = 72; lobes = np.interp(np.arange(nu), np.linspace(0, nu, 15), np.append(q := r.uniform(0, 1, 14), q[0]))**2.2; V = [(0,0,z+h)]
    for k, (f, zz) in enumerate(((.5, h), (.86, h*.9), (1.0, h*.35), (1.02, -h*.5))):
        for i in range(nu): t = 2*PI*i/nu; d = lobes[i]*drip; V.append((R*f*(1+.06*d)*math.cos(t), R*squish*f*(1+.06*d)*math.sin(t), z+zz-(.016*d if k == 3 else .003*d if k == 2 else 0)))
    Fc = [(0, 1+i, 1+(i+1) % nu) for i in range(nu)]; Fc3 = [(1+k*nu+i, 1+k*nu+(i+1) % nu, 1+(k+1)*nu+(i+1) % nu, 1+(k+1)*nu+i) for k in range(3) for i in range(nu)]; return mesh('smear', V, Fc+Fc3, m, parent, True, angle=180)
def crumbs(n, R, z, m, parent=None, seed=1, s=.0011, H=.004, rin=0):
    """loose dry chutney / garlic bits"""
    r = np.random.default_rng(seed); q = np.sqrt(r.uniform((rin/R)**2, 1, n))*R; t = r.uniform(0, 6.28, n); P = np.stack([q*np.cos(t), q*np.sin(t), z+r.uniform(0, 1, n)**2*H], 1); bv, bf = _blob_(s, s*.8, s*.7, 6, 4); nr = r.normal(size=(n, 3)); nr /= np.linalg.norm(nr, axis=1, keepdims=True); V, Fc = kit._merge(bv, bf, kit._mats(kit._basis(nr, r.uniform(0, 6.28, n), np.full(n, .3), r), P, r.uniform(.5, 1.9, n))); return kit._obj('cr', V, Fc, m, parent)
def chilli(loc=(0,0,0), parent=None, L=.075, rot=(0,0,0), bend=.18, col=None, fried=False, r=None, seed=1):
    """green chilli hanging down local -Z from the stem at the origin"""
    e = empty('chl', loc, parent, rot); r = r or L*.092; n, k = 26, 18; V = []; ax = lambda u: Vector((bend*L*(u**2)*.9, 0, -L*u)); prof = lambda u: r*(min(1, (u+.02)/.10)**.5)*(1-max(0, u-.25)/.78)**.62
    for i in range(n+1):
        u = i/n; c = ax(u)
        for j in range(k): t = 2*PI*j/k; w = 1+(.10*MN_.noise(Vector((u*7+seed, math.cos(t), math.sin(t)))) if fried else .03*math.sin(u*14)); V.append((c.x+prof(u)*w*math.cos(t), c.y+prof(u)*w*math.sin(t), c.z))
    def f():
        q = N('chlm'+str(col)+str(fried)); v = q.coord(); a = q.noise(40 if fried else 14, 4, .6, v); c1, c2 = (('#7d1f5e','#e8472a') if col == 'red' else ('#2c7d1f','#58b033')); c = q.mix(a, srgb(c1), srgb(c2)); c = q.mix(q.math('MULTIPLY', q.ramp(q.noise(60, 4, .7, v), .52, .62), .75), c, srgb('#e8d9a0')) if fried else c
        q.p(Base_Color=c, Roughness=.34 if fried else .16, Coat_Weight=.8, Coat_Roughness=.10)
        if fried: q.bump(a, .5, .002)
        return q.m
    mesh('b', V, [(i*k+j, i*k+(j+1) % k, (i+1)*k+(j+1) % k, (i+1)*k+j) for i in range(n) for j in range(k)]+[tuple(range(k))], mat(('chl', col, fried), f), e, True, angle=180)
    g = simple('#6f9a34', .5, name='stem'); revolve('cp', [(.0001,.10*r*2),(r*.9,.05*r),(r*1.06,-.5*r),(r*.9,-.35*r)], g, e, 14, axis='Z', angle=180); tube('st', [(0,0,0),(-L*.02,0,L*.06),(-L*.06,0,L*.13)], r*.24, g, e, 2); return e
# ------------------------------------------------------------------ the mark: चटक + a green chilli as the last stroke
def chil2d(d, x, y, L, w, c='#3f9b2f', hi='#7ccf4e', stem='#6f9a34'):
    """2D chilli hanging from (x, y)"""
    n = 40; ax = lambda u: (x+.20*L*u**2.0, y+L*u); hw = lambda u: w/2*(min(1, (u+.03)/.10)**.5)*(1-max(0, u-.22)/.80)**.62; l = [(ax(i/n)[0]-hw(i/n), ax(i/n)[1]) for i in range(n+1)]; r = [(ax(i/n)[0]+hw(i/n), ax(i/n)[1]) for i in range(n+1)]
    d.line([(x, y+2), (x-.05*L, y-.10*L), (x-.13*L, y-.17*L)], fill=stem, width=max(3, int(w*.26)), joint='curve'); d.polygon(l+r[::-1], fill=c); d.line([(ax(u)[0]-hw(u)*.42, ax(u)[1]) for u in np.linspace(.10, .62, 14)], fill=hi, width=max(2, int(w*.16)), joint='curve'); d.pieslice([x-w*.56, y-w*.36, x+w*.56, y+w*.50], 180, 360, fill=stem)
def tu(d, Fn, xy, s, col, anchor='mm'): d.text(xy, 'Tarun Udyojak', font=Fn(s, HB), fill=col, anchor=anchor)
def tag(parent, loc, rot=(PI/2,0,0), w=.06, col='#fff1d6', name='tuc'):
    """small printed Tarun Udyojak"""
    return decal(paint_png(name+col[1:], (900, 130), lambda d, Fn, im: tu(d, Fn, (450, 66), 118, col)), w, w*.1444, loc, rot, parent, .5)[0]
# ------------------------------------------------------------------ butter paper, stamps, packing
def _bpaper(d, Fn, im):
    W, H = im.size; d.rectangle([0, 0, W, H], fill='#f6ead0')
    for j in range(7):
        for i in range(5): x = 40+i*330+(165 if j % 2 else 0); y = 60+j*215; (logo2d(d, Fn, x, y, 100, '#c99ab8', '#d9b27c') if (i+j) % 2 == 0 else tu(d, Fn, (x+100, y+40), 40, '#d9bd8c'))
def paper(loc=(0,0,0), parent=None, s=.17, rot=0, curl=0.0, seed=1, plain=False):
    """waxed butter paper; curl 0 = lies flat with soft creases, 1 = cradle with raised corners"""
    r = np.random.default_rng(seed); n = 44; V, UV_, Fc = [], [], []; cr = [(r.uniform(0, PI), r.uniform(-.4, .4), r.uniform(.0006, .0016)*(1 if curl else .30)) for _ in range(9)]
    for j in range(n+1):
        for i in range(n+1):
            x, y = i/n*2-1, j/n*2-1; q = max(abs(x), abs(y)); z = sum(a*abs(math.sin((x*math.cos(t)+y*math.sin(t)-o)*3.1)) for t, o, a in cr)*(.35+q); z += curl*s*(.55*max(0, q-.52)**1.5*1.9+.35*max(0, abs(x)*abs(y)-.36)); z += (.0035 if curl else .0015)*MN_.noise(Vector((x*2+seed, y*2, 0)))*(q**2)*(1+4*curl); k = 1-.30*curl*max(0, q-.5); V.append((x*s/2*k, y*s/2*k, max(z, 0)+.0008))
    for j in range(n):
        for i in range(n): a = j*(n+1)+i; Fc.append((a, a+1, a+n+2, a+n+1)); UV_ += [(u/n, v/n) for u, v in ((i, j), (i+1, j), (i+1, j+1), (i, j+1))]
    p = paint_png('bpaper', (1500, 1500), _bpaper)
    def f(): q = N('bpap'); t = q.tex(p, q.coord('UV')); g = q.add('NewGeometry'); q.p(Base_Color=q.mix(g.outputs['Backfacing'], t.outputs[0], srgb('#f0e0bf')), Roughness=.38, Coat_Weight=.35, Coat_Roughness=.2); q.bump(q.noise(9, 5, .6, q.coord('UV')), .35, .003); return q.m
    me = D().meshes.new('bp'); me.from_pydata(V, [], Fc); me.uv_layers.new().data.foreach_set('uv', np.array(UV_, np.float32).ravel()); me.polygons.foreach_set('use_smooth', [True]*len(Fc)); me.materials.append(pcoat('#f6ead0', .4) if plain else mat(('bpap',), f)); o = link(D().objects.new('bp', me), parent); o.location = loc; o.rotation_euler = (0,0,rot); return o
def stamper(loc=(0,0,0), parent=None, col=RED, s=1.0):
    """rubber stamp, rubber face at z=0"""
    e = empty('stmp', loc, parent); e.scale = (s,)*3; w = walnut('#8a4a22', 6); box('r', (.078,.048,.004), (0,0,.002), simple(col, .6, name='rub'+col), e, .001); box('b', (.084,.054,.014), (0,0,.011), w, e, .003); revolve('h', [(.001,.018),(.019,.018),(.015,.026),(.009,.040),(.010,.055),(.018,.070),(.020,.082),(.015,.093),(.001,.097)], simple('#5a1444', .25, coat=.8, name='sth'), e, 40, axis='Z'); revolve('g', [(.0095,.040),(.0115,.043),(.0095,.046)], brass(), e, 40, axis='Z'); return e
def bag(loc=(0,0,0), parent=None, rot=0, s=1.0, wipe=None):
    """paper carry bag with the oil line"""
    e = empty('bag', loc, parent, (0,0,rot)); e.scale = (s,)*3; k = kraft('#d9ab72'); W, Dp, H = .20, .10, .26; V = []
    for z, f in ((0, 1), (H*.5, 1.015), (H, 1.0)):
        for x, y in ((-1,-1),(0,-1.0),(1,-1),(1,0),(1,1),(0,1.0),(-1,1),(-1,0)): V.append((x*W/2*f*(.985 if y == 0 and z > .1 else 1), y*Dp/2*f, z))
    mesh('b', V, [(i*8+j, i*8+(j+1) % 8, (i+1)*8+(j+1) % 8, (i+1)*8+j) for i in range(2) for j in range(8)]+[tuple(range(8))], k, e, False, .002); box('lp', (W-.006,Dp-.006,.002), (0,0,H-.030), simple('#5a3a1e', .9, name='bgin'), e, 0)
    for y in (-Dp/2-.001, Dp/2+.001): tube('h', [(-.040,y,H-.020),(-.038,y,H+.030),(-.020,y,H+.062),(.020,y,H+.062),(.038,y,H+.030),(.040,y,H-.020)], .0028, kraft('#b9834a'), e, 3)
    decal(paint_png('bagf', (1000,1060), _bagf), .184, .195, (0,-Dp/2*1.016-.0016,H*.49), (PI/2,0,0), e, .7, wipe=wipe, axis=1, soft=.05); return e
def mug(loc=(0,0,0), parent=None, rot=0, s=1.0, col='#f4efe4'):
    e = empty('mug', loc, parent, (0,0,rot)); e.scale = (s,)*3; m = simple(col, .18, coat=.8, name='mug'); R = .038; revolve('b', [(.001,.002),(R-.004,0),(R,.004),(R,.088),(R-.0015,.090),(R-.003,.088),(R-.003,.010),(.001,.008)], m, e, 64, axis='Z', angle=50); tube('h', [(R-.002,0,.072),(R+.022,0,.070),(R+.028,0,.045),(R+.018,0,.022),(R-.002,0,.020)], .005, m, e, 4); revolve('ch', [(.001,.078),(R-.003,.078)], simple('#a8662e', .2, coat=.6, name='chai'), e, 48, axis='Z')
    def f(d, Fn, im): d.text((400, 130), 'Tarun', font=Fn(190, A8), fill=RED, anchor='mm'); d.text((400, 320), 'Udyojak', font=Fn(190, A8), fill=INK, anchor='mm')
    decal(paint_png('mug', (800,440), f), .056, .031, (0,0,.046), (PI/2,0,0), e, .3, curve=R+.0006); return e
# ------------------------------------------------------------------ frying
def jhara(parent=None, loc=(0,0,0), rot=(0,0,0)):
    """slotted fryer spoon"""
    e = empty('jh', loc, parent, rot); S = steel(.18); revolve('p', [(.001,0),(.050,.004),(.066,.012),(.067,.015),(.049,.007),(.001,.003)], S, e, 48, axis='Z'); cyl('h', (.060,0,.014), (.30,0,.16), .006, S, e, 14); cyl('h2', (.25,0,.1296), (.40,0,.221), .011, walnut('#7a4a2b', 4), e, 18); [cyl('o', (.026*math.cos(q),.026*math.sin(q),.0015), (.026*math.cos(q),.026*math.sin(q),.0075), .006, simple('#1a1208', .8, name='hole'), e, 12) for q in np.linspace(0, 2*PI, 6, endpoint=False)]; return e
# ------------------------------------------------------------------ the 100 sq ft glass counter
def awning(parent, W, y0, z0, y1, z1, n=13):
    for i in range(n):
        x0, x1 = -W/2+W*i/n, -W/2+W*(i+1)/n; m = simple(RED, .6, name='awr') if i % 2 == 0 else pcoat(CREAM, .6); V = [(x0,y0,z0),(x1,y0,z0),(x1,(y0+y1)/2,(z0+z1)/2-.03),(x0,(y0+y1)/2,(z0+z1)/2-.03),(x1,y1,z1),(x0,y1,z1)]; mesh('aw', V, [(0,1,2,3),(3,2,4,5)], m, parent, False); c = (x0+x1)/2; r = (x1-x0)/2; q = 10; mesh('sc', [(x0,y1,z1),(x1,y1,z1)]+[(c+r*math.cos(PI*j/q), y1-.002, z1-.06-r*.75*math.sin(PI*j/q)) for j in range(q+1)], [(0,)+tuple(range(q+2, 1, -1))+(1,)], m, parent, False)
# ------------------------------------------------------------------ desk, office, street
def clock(loc=(0,0,0), parent=None, R=.10, h=(3.0, 3.5), t=(0, 1), rot=(PI/2,0,0)):
    """wall clock whose hands sweep from h[0] to h[1] o'clock"""
    e = empty('clk', loc, parent, rot); k = R/.21
    def f(d, Fn, im): c = 600; d.ellipse([4,4,1195,1195], fill=CREAM); [d.text((c+455*math.sin(i*PI/6), c-455*math.cos(i*PI/6)+8), str(i).translate(str.maketrans('0123456789','०१२३४५६७८९')), font=Fn(140, A8), fill=INK if i not in (3,4) else RED, anchor='mm') for i in range(1,13)]; [d.line([(c+585*math.sin(i*PI/30), c-585*math.cos(i*PI/30)), (c+(543 if i % 5 == 0 else 562)*math.sin(i*PI/30), c-(543 if i % 5 == 0 else 562)*math.cos(i*PI/30))], fill=INK, width=12 if i % 5 == 0 else 5) for i in range(60)]; logo_c(d, Fn, 600, 330, 120, RED); tu(d, Fn, (600,830), 62, '#0f6a6e')
    revolve('r', [(R-.004*k,.0),(R+.004*k,.030*k),(R+.022*k,.034*k),(R+.030*k,.015*k),(R+.028*k,-.03*k),(.001,-.03*k),(.001,-.002*k),(R-.004*k,-.002*k)], simple(RED, .25, coat=.8, name='clkr'), e, 96, axis='Z', angle=40); decal(paint_png('clock', (1200,1200), f), R*2, R*2, (0,0,.001*k), (0,0,0), e, .45); hh, mm = empty('hh', (0,0,.008*k), e), empty('mm', (0,0,.013*k), e); hh.scale = mm.scale = (k,)*3; m = simple(INK, .4, coat=.4, name='hand'); box('h', (.018,.112,.004), (0,.040,0), m, hh, .001); box('m', (.012,.168,.004), (0,.064,0), simple(RED, .4, coat=.4, name='handr'), mm, .001); revolve('hb', [(.001,.022*k),(.014*k,.021*k),(.016*k,.004*k)], brass(), e, 28, axis='Z')
    for q in range(13): u = q/12; s = u*u*(3-2*u); x = h[0]+(h[1]-h[0])*s; hh.rotation_euler = (0,0,-x*PI/6); mm.rotation_euler = (0,0,-x*2*PI); hh.keyframe_insert('rotation_euler', frame=F(t[0]+(t[1]-t[0])*u)); mm.keyframe_insert('rotation_euler', frame=F(t[0]+(t[1]-t[0])*u))
    return e
def laptop(loc, rot=0, parent=None, scr=None):
    e = empty('lap', loc, parent, (0,0,rot)); g = simple('#a9adb5', .32, .9, name='alu'); box('b', (.32,.22,.012), (0,0,.006), g, e, .004); [box('k', (.017,.015,.003), (-.13+i*.0217,-.025+.022*j,.0135), simple('#202228', .6, name='keys'), e, .001) for i in range(13) for j in range(4)]; box('tp', (.09,.045,.001), (0,-.075,.0124), simple('#8f939b', .3, .9, name='alu2'), e, .0005); s = empty('ls', (0,.108,.012), e, (-.25,0,0)); box('s', (.32,.008,.21), (0,0,.105), g, s, .003); box('sc', (.306,.001,.196), (0,-.0043,.107), simple('#08080a', .1, coat=1, name='lsb'), s, 0)
    def f(d, Fn, im): d.rectangle([0,0,1500,950], fill='#0a3a42'); logo_c(d, Fn, 750, 190, 420); tu(d, Fn, (750,740), 120, '#ffd23f')
    decal(scr or paint_png('lapscr', (1500,950), f), .294, .186, (0,-.0052,.107), (PI/2,0,0), s, .3, emit=.9); return e
def lanyard(loc, rot=0, parent=None):
    e = empty('ly', loc, parent, (0,0,rot))
    def f(d, Fn, im): d.rounded_rectangle([0,0,419,599], 34, fill='#f7f3ea'); d.rectangle([0,0,420,150], fill='#0f6a6e'); d.text((210,80), 'ऑफिस', font=Fn(92,A8), fill=CREAM, anchor='mm'); d.ellipse([140,190,280,330], fill='#c9b08a'); d.pieslice([100,320,320,560], 180, 360, fill=RED); tu(d, Fn, (210,520), 52, INK)
    box('c', (.056,.082,.003), (0,0,.0025), simple('#e8e8ee', .3, coat=.6, name='idc'), e, .001); decal(paint_png('idcard', (420,600), f), .054, .077, (0,0,.0045), (0,0,0), e); tube('st', [(0,.045,.004),(.03,.09,.005),(.10,.12,.004),(.13,.06,.004),(.09,.0,.004),(.12,-.06,.004)], .0028, simple(RED, .7, name='lyst'), e, 3); return e
def tower(loc, parent=None, w=.16, d=.13, h=.42, c='#3f7f86', seed=1, name=None, k=1.0):
    """office block with lit windows, bevelled slabs"""
    e = empty('twr', loc, parent); e.scale = (k,)*3; r = np.random.default_rng(seed); box('g', (w,d,h), (0,0,h/2), simple(c, .16, .25, coat=.8, name='tw'+c), e, .004); nf = int(h/.042); [box('sl', (w+.008,d+.008,.005), (0,0,.010+j*(h-.012)/nf), pcoat('#efe6d6', .6), e, .001) for j in range(nf+1)]; nw = max(3, int(w/.034)); lit = emis('#ffd48a', 1.7)
    for j in range(nf):
        for i in range(nw):
            if r.uniform() < .45: box('w', (w/nw*.62,.003,.022), (-w/2+w*(i+.5)/nw,-d/2-.001,.012+(j+.52)*(h-.012)/nf), lit, e, .0006)
    if name: box('nb', (w*.96,.010,.050), (0,-d/2+.01,h+.032), simple(INK, .4, coat=.4, name='nb'), e, .003); decal(note('tn_'+name[0], [(name[1], 150 if len(name[1]) < 9 else 118)], (900,240), font=A8), w*.92, w*.92*.2667, (0,-d/2+.0040,h+.032), (PI/2,0,0), e, .4, emit=.3)
    return e
def scooter(loc=(0,0,0), parent=None, rot=0, s=1.0, label='वाफ'):
    """toy delivery scooter driving towards +x. returns empty, wheels"""
    e = empty('sco', loc, parent, (0,0,rot)); e.scale = (s,)*3; R = simple(RED, .22, .15, coat=1.0, name='scr'); K = simple('#17181b', .5, name='rubk'); S = steel(.2); C_ = pcoat(CREAM, .35); Wh = []
    for x in (-.062, .070): w = empty('wh', (x,0,.022), e); revolve('ty', [(.013,-.007),(.019,-.008),(.022,-.004),(.022,.004),(.019,.008),(.013,.007)], K, w, 40); revolve('hb', [(.001,-.006),(.013,-.005),(.013,.005),(.001,.006)], S, w, 28); [box('sp', (.022,.0125,.003), (0,0,0), brass(), w, .0005, (0,q,0)) for q in (0, PI/2)]; Wh.append(w)
    prism('bd', [(-.092,.030),(-.088,.058),(-.060,.070),(-.020,.066),(-.006,.050),(-.004,.026),(-.030,.020),(-.050,.040),(-.074,.040)], -.018, .018, R, e, .006); box('fl', (.075,.036,.008), (.018,0,.024), R, e, .003); prism('sh', [(.046,.022),(.052,.022),(.066,.080),(.060,.084)], -.022, .022, R, e, .004); prism('fd', [(.048,.036),(.060,.050),(.080,.050),(.094,.036),(.080,.044),(.060,.044)], -.010, .010, R, e, .003); cyl('fk', (.070,0,.022), (.058,0,.100), .004, S, e, 12); cyl('hb', (.056,-.034,.104), (.056,.034,.104), .0035, S, e, 12); [cyl('gp', (.056,y*.026,.104), (.056,y*.038,.104), .0050, K, e, 12) for y in (-1,1)]; box('hd', (.018,.030,.020), (.062,0,.100), R, e, .006); o = kit._orb((.073,0,.100), .0075, '#fff0c0', 9); o.parent = e
    box('st', (.060,.030,.012), (-.036,0,.074), simple('#3a1a10', .5, coat=.2, name='seat'), e, .005); b = empty('bx', (-.080,0,.080), e); box('b', (.066,.062,.062), (0,0,.032), R, b, .005); box('bl', (.069,.065,.010), (0,0,.066), C_, b, .003)
    def f(d, Fn, im): logo_c(d, Fn, 400, 90, 330); tu(d, Fn, (400,470), 96, '#ffd98a')
    for y, q in ((-1, 0), (1, PI)): decal(paint_png('scbox', (800,600), f), .062, .0465, (0,y*.0314,.034), (PI/2,0,q), b, .4)
    return e, Wh
def smoke(loc, t, parent=None, n=5): pass
def books(loc, rot=0, parent=None, n=4):
    e = empty('bks', loc, parent, (0,0,rot)); z = 0; T = ('Tarun Udyojak','मार्केटिंग','अकाउंट्स','Tarun Udyojak')
    for i in range(n): h = (.026,.034,.022,.030)[i % 4]; c = (RED,'#0f6a6e','#e39a1d','#7a4a8a')[i % 4]; L = .21-.012*(i % 3); o = empty('bk', (0,0,z), e, (0,0,(.0,.12,-.08,.05)[i % 4])); box('p', (L-.006,.142,h-.007), (0,.002,h/2), pcoat('#f4ead2', .8), o, .001); [box('c', (L,.150,.0035), (0,0,q), simple(c, .5, coat=.2, name='bkc'+c), o, .001) for q in (.002, h-.002)]; box('sp', (L,.004,h), (0,-.075,h/2), simple(c, .5, coat=.2, name='bkc'+c), o, .0015); decal(note('spine%d' % i, [(T[i], 84, CREAM)], (900, 110)), .150, .0183, (0,-.0775,h/2), (PI/2,0,0), o); z += h
    return e
def cardbox(name, wh, fn, loc=(0,0,0), rot=(0,0,0), parent=None, w=.2, th=.006, col=CREAM, emit=0, rough=.5):
    """printed rounded slab (sign, tag, card) in local XY facing +Z"""
    e = empty('cb', loc, parent, rot); h = w*wh[1]/wh[0]; box('b', (w,h,th), (0,0,-th/2), simple(col, .45, coat=.2, name='cb'+col), e, min(.004, th*.4)); decal(paint_png(name, wh, fn), w*.985, h*.985, (0,0,.0006), (0,0,0), e, rough, emit=emit); return e

# ------------------------------------------------------------------ momos
def _dough():
    """steamed atta dough: warm cream, bran flecks, moist gloss, a little inner glow instead of costly subsurface light"""
    def f():
        n = N('dough'); v = n.coord(); a = n.noise(30, 4, .6, v); b = n.noise(420, 3, .7, v); g = n.add('NewGeometry'); pt = n.ramp(g.outputs['Pointiness'], .40, .54)
        c = n.mix(a, srgb('#f6d9a6'), srgb('#ffedc8')); c = n.mix(n.math('MULTIPLY', n.ramp(b, .62, .72), .55), c, srgb('#a8743c')); c = n.mix(n.math('MULTIPLY', n.math('SUBTRACT', 1.0, pt), .55), c, srgb('#c58a48'))
        n.p(Base_Color=c, Roughness=.32, Coat_Weight=.45, Coat_Roughness=.18, Emission_Color=srgb('#ffcf96'), Emission_Strength=.07); n.bump(a, .18, .0012); return n.m
    return mat(('dough',), f)
def _tandoor():
    def f():
        n = N('tandoor'); v = n.coord(); a = n.noise(44, 5, .65, v); b = n.noise(70, 4, .7, v); g = n.add('NewGeometry'); pt = n.ramp(g.outputs['Pointiness'], .47, .56)
        c = n.mix(n.ramp(a, .3, .7), srgb('#c23a08'), srgb('#f2761a')); ch = n.math('MULTIPLY', n.ramp(b, .50, .62), n.math('ADD', .35, n.math('MULTIPLY', pt, .75)), True); c = n.mix(ch, c, srgb('#2a0f08'))
        n.p(Base_Color=c, Roughness=.36, Coat_Weight=.45, Coat_Roughness=.2); n.bump(a, .5, .0016); return n.m
    return mat(('tandoor',), f)
def _kurk():
    def f():
        n = N('kurk'); v = n.coord(); a = n.noise(60, 6, .65, v); g = n.add('NewGeometry'); r = g.outputs['Random Per Island']; c = n.mix(n.ramp(a, .32, .68), srgb('#b8600c'), srgb('#f3ae34')); c = n.mix(n.math('MULTIPLY', r, .45), c, srgb('#ffd77a'))
        n.p(Base_Color=c, Roughness=.48, Coat_Weight=.12); n.bump(n.noise(240, 4, .7, v), .8, .0018); return n.m
    return mat(('kurk',), f)
def _mmesh(seed, crisp=False, N_=13):
    """round pleated dumpling: flat base, full belly, folds that gather and twist into the knot"""
    r = np.random.default_rng(seed); nu, nv = 180, 64
    R_ = np.array([0, .021, .0285, .0318, .0312, .0272, .0205, .0130, .0078, .0066, .0082, .0070, 0]); Z_ = np.array([0, 0, .0035, .0105, .0175, .0245, .0305, .0352, .0388, .0412, .0436, .0458, .0468]); s_ = np.concatenate([[0], np.cumsum(np.hypot(np.diff(R_), np.diff(Z_)))]); s_ /= s_[-1]; u = np.linspace(0, 1, nv+1); k = np.ones(5)/5; rr = np.interp(u, s_, R_); zz = np.interp(u, s_, Z_); rr[2:-2] = np.convolve(rr, k, 'valid'); zz[2:-2] = np.convolve(zz, k, 'valid')
    th = np.linspace(0, 2*PI, nu, endpoint=False); ph = r.uniform(0, 6); wob = .20*np.sin(th*2+ph)+.13*np.sin(th*3+ph*1.7); V = []
    for q, z in zip(rr, zz):
        h = np.clip((z-.0135)/.022, 0, 1); a = (th+wob+1.05*h**1.5)*N_/2; f = np.abs(np.sin(a)); d = 1-(.25*h**.9 if z < .0385 else .18)*(1-f)**1.7+.03*np.sin(th*2+ph)*(1-h); L = .0014*h*np.sin(a*2)
        V.append(np.stack([q*d*np.cos(th), q*d*np.sin(th), np.full(nu, z)+L*(z < .037)], 1))
    V = np.concatenate(V); i, j = np.meshgrid(np.arange(nu), np.arange(nv)); i, j = i.ravel(), j.ravel(); Fc = np.stack([j*nu+i, j*nu+(i+1) % nu, (j+1)*nu+(i+1) % nu, (j+1)*nu+i], 1)
    if not crisp: return V, Fc
    c = np.array([0, 0, .017]); d = V-c; q = np.linalg.norm(d, axis=1, keepdims=True)+1e-9; d /= q; V = V+d*(np.array([MN_.noise(Vector(p*330+seed)) for p in V])[:, None]*.0016+.0008); m = 520; ix = r.integers(nu*4, len(V)-nu*3, m); P, D_ = V[ix], d[ix]; bv, bf = _blob_(.0034, .0024, .0007, 7, 4, 60); V2, F2 = kit._merge(bv, bf, kit._mats(kit._basis(D_, r.uniform(0, 6.28, m), np.full(m, .75), r), P+D_*.0006, r.uniform(.35, 1.25, m))); return np.concatenate([V, V2]), np.concatenate([Fc, F2+len(V)])
def momo(loc=(0,0,0), parent=None, rot=0, seed=1, s=1.0, kind='steam', tilt=(0,0)):
    k = f'momo_{kind}{seed % 3}'
    if k not in MESH or MESH[k] not in [m.name for m in D().meshes]: V, Fc = _mmesh(seed % 3+1, kind == 'kurk'); o = kit._obj(k, V, Fc, dict(steam=_dough, tand=_tandoor, kurk=_kurk)[kind](), parent); MESH[k] = o.data.name
    else: o = link(D().objects.new(k, D().meshes[MESH[k]]), parent)
    o.location = loc; o.scale = (s,)*3; o.rotation_euler = (tilt[0], tilt[1], rot+seed*1.3); return o
# ------------------------------------------------------------------ bamboo steamer
def bamboo(c='#d9a55c', c2='#a8712f', ax=2):
    def f():
        n = N('bamb'); v = n.coord('Object', (90, 90, 90) if ax is None else tuple(9 if i == ax else 190 for i in range(3))); a = n.noise(1.0, 4, .6, v); b = n.noise(16, 4, .6, n.coord()); q = n.mix(n.ramp(a, .30, .70), srgb(c2), srgb(c)); q = n.mix(n.math('MULTIPLY', b, .35), q, srgb('#f0cd90')); n.p(Base_Color=q, Roughness=.44, Coat_Weight=.20, Coat_Roughness=.3); n.bump(a, .25, .0008); return n.m
    return mat(('bamb', c, ax), f)
def _weave():
    """basket weave of the lid"""
    def f():
        n = N('weave'); s = n.add('SeparateXYZ'); n.l.new(n.coord(), s.inputs[0]); k = 2*PI/.026; x, y = n.math('MULTIPLY', s.outputs[0], k), n.math('MULTIPLY', s.outputs[1], k); sx, sy = n.math('SINE', x), n.math('SINE', y); p = n.math('MULTIPLY', sx, sy); ov = n.math('GREATER_THAN', p, 0); hx, hy = n.math('ABSOLUTE', sx), n.math('ABSOLUTE', sy); h = n.math('POWER', n.math('ADD', n.math('MULTIPLY', hx, ov), n.math('MULTIPLY', hy, n.math('SUBTRACT', 1.0, ov))), .5); g = n.noise(150, 4, .6, n.coord())
        c = n.mix(ov, srgb('#c58d45'), srgb('#e6bb74')); c = n.mix(n.math('MULTIPLY', g, .4), c, srgb('#a8712f')); c = n.mix(n.math('SUBTRACT', 1.0, n.ramp(h, .10, .55)), c, srgb('#5a3614')); n.p(Base_Color=c, Roughness=.46, Coat_Weight=.15); n.bump(h, .8, .0025); return n.m
    return mat(('weave',), f)
def basket(loc=(0,0,0), parent=None, R=.105, H=.052, momos=7, kind='steam', seed=1, s=.96, plate=True):
    """one tier of the steamer; momos sit on a cream liner. returns empty, momos"""
    e = empty('bsk', loc, parent); B = bamboo(); revolve('w', [(R-.005,.004),(R,.004),(R,H),(R-.005,H),(R-.005,.004)], B, e, 72, axis='Z', angle=40)
    for z, h in ((.000, .013), (H-.014, .014)): revolve('b', [(R,z),(R+.005,z+.001),(R+.005,z+h-.001),(R,z+h)], bamboo('#c58d45', '#8a5a24'), e, 72, axis='Z', angle=40)
    for q in np.linspace(0, 2*PI, 10, endpoint=False): box('lc', (.0025,.010,.012), ((R+.0052)*math.cos(q),(R+.0052)*math.sin(q),H-.007), simple('#7a4a1c', .6, name='lace'), e, .0006, (0,0,q))
    z = .012; revolve('fl', [(.001,z),(R-.005,z)], pcoat('#f1e2c0', .7), e, 48, axis='Z'); out = []
    if momos:
        P = [(0,0)]+[(R*.635*math.cos(q),R*.635*math.sin(q)) for q in np.linspace(.3, 2*PI+.3, max(1, momos-1), endpoint=False)]; k = R/.105
        for i, (x, y) in enumerate(P[:momos]): out.append(momo((x,y,z+.0005), e, .7*i, i+seed, s*k, kind if isinstance(kind, str) else kind[i % len(kind)]))
    return e, out
def slid(loc=(0,0,0), parent=None, R=.105, rot=(0,0,0)):
    """woven domed lid"""
    e = empty('slid', loc, parent, rot); H = .030; revolve('d', [(R*q, H-.010+.026*(1-q**2.2)) for q in np.linspace(.002, .97, 12)], _weave(), e, 72, axis='Z', angle=180); revolve('di', [(R*q, H-.014+.026*(1-q**2.2)) for q in np.linspace(.002, .97, 8)], bamboo('#c08a48'), e, 48, axis='Z', angle=180); revolve('w', [(R-.005,0),(R+.003,0),(R+.004,.003),(R+.004,H-.007),(R-.002,H-.002),(R-.008,H-.006),(R-.005,0)], bamboo(), e, 72, axis='Z', angle=40); tube('h', [(-.018,0,H+.013),(-.012,0,H+.026),(.012,0,H+.026),(.018,0,H+.013)], .0032, bamboo('#c58d45', '#8a5a24', 0), e, 3); return e
# ------------------------------------------------------------------ chutneys
CH = dict(red=('#8a0f04','#d62c0c','तिखट लाल'), nut=('#8a4f1c','#cf9048','शेंगदाणा'), mint=('#2f7a1c','#79bd3c','पुदिना'))
def _wet(k): c1, c2, _ = CH[k]; return mat(('wet', k), lambda: _wetm(k, c1, c2))
def _wetm(k, c1, c2): n = N('wet'+k); v = n.coord(); a = n.noise(26, 4, .6, v); b = n.noise(260, 3, .7, v); c = n.mix(n.ramp(a, .3, .7), srgb(c1), srgb(c2)); c = n.mix(n.math('MULTIPLY', n.ramp(b, .60, .70), .6), c, srgb('#ffc04a' if k == 'red' else '#fff0c0')); n.p(Base_Color=c, Roughness=.18, Coat_Weight=.55, Coat_Roughness=.06); n.bump(a, .30, .002); return n.m
def bowl(k='red', loc=(0,0,0), parent=None, R=.05, garnish=True, col='#fff3df', fill=.74):
    e = empty('bwl', loc, parent); H = R*.62; P = [(R*.42,0),(R*.46,H*.08),(R*.80,H*.42),(R*.97,H*.90),(R,H),(R*.965,H*1.01),(R*.93,H*.92),(R*.76,H*.48),(R*.40,H*.16),(.001,H*.14)]; revolve('c', P, simple(col, .16, coat=.9, name='bowlc'+col), e, 72, axis='Z', angle=60); revolve('rm', [(R*.998,H*.96),(R*1.012,H*.99),(R*.99,H*1.02),(R*.965,H*1.01)], simple(RED, .2, coat=.9, name='bwrim'), e, 72, axis='Z', angle=180)
    z = H*fill; rs = R*.895; revolve('s', [(.001,z+.0012),(rs*.35,z+.0004),(rs*.8,z),(rs,z+.0008)], _wet(k), e, 64, axis='Z', angle=180)
    if garnish:
        if k == 'red': crumbs(60, rs*.7, z+.0006, simple('#ffcf5a', .5, name='seed'), e, 3, .0010, .0008); chilli((rs*.35,-rs*.1,z+.004), e, R*.62, (0,1.5,.6), col='red')
        if k == 'nut': V, Fc = [], []; r = np.random.default_rng(4); bv, bf = _blob_(.0062, .0042, .0036, 10, 7); m = 9; q = np.sqrt(r.uniform(0, .5, m))*rs; t = r.uniform(0, 6.28, m); V, Fc = kit._merge(bv, bf, kit._mats(kit._basis(np.tile([[0,0,1.]], (m, 1)), t*3, np.full(m, .4), r), np.stack([q*np.cos(t), q*np.sin(t), np.full(m, z+.0025)], 1), r.uniform(.7, 1.05, m)*R/.05)); kit._obj('pn', V, Fc, kit.MN(), e)
        if k == 'mint': [leaf((.010*math.cos(a),.010*math.sin(a),z+.002), e, .024*R/.05, a) for a in (.3, 2.4, 4.4)]
    e['z'] = z; return e
def leaf(loc, parent=None, L=.024, rot=0, tilt=-.35):
    n = 9; V = []; W = L*.30
    for i in range(n+1):
        u = i/n; w = W*math.sin(PI*u**.8)**.8*(1+.10*(i % 2)); z = L*.22*math.sin(PI*u); V += [(L*u,-w,z+w*.35),(L*u,0,z),(L*u,w,z+w*.35)]
    o = mesh('leaf', V, [f for i in range(n) for f in ((3*i,3*i+3,3*i+4,3*i+1),(3*i+1,3*i+4,3*i+5,3*i+2))], simple('#3f9b2f', .4, coat=.4, name='mintl'), parent, True, angle=180); o.location = loc; o.rotation_euler = (0,tilt,rot); return o
def splash(p, t0, R=.05, H=.06, m=None, seed=1, d=.62, n=11):
    """crown of sauce thrown up by a falling momo: rises, opens, falls back"""
    r = np.random.default_rng(seed); nu = 132; th = np.linspace(0, 2*PI, nu, endpoint=False); pk = np.zeros(nu)
    for i in range(n): c = 2*PI*i/n+r.uniform(-.18, .18); pk += r.uniform(.55, 1.05)*np.exp(-((((th-c+PI) % (2*PI))-PI)/.115)**2)
    V = []; lv = np.linspace(0, 1, 12)
    for u in lv: h = u*(.36+.64*pk); q = R*(.92+.34*u**1.6*(1+.25*pk)); V += [(q[i]*math.cos(a), q[i]*math.sin(a), H*h[i]) for i, a in enumerate(th)]
    nl = len(lv); o = mesh('crown', V, [(j*nu+i, j*nu+(i+1) % nu, (j+1)*nu+(i+1) % nu, (j+1)*nu+i) for j in range(nl-1) for i in range(nu)], m or _wet('red'), None, True, angle=180, loc=p); so = o.modifiers.new('s', 'SOLIDIFY'); so.thickness = R*.05; ss = o.modifiers.new('ss', 'SUBSURF'); ss.levels = ss.render_levels = 1
    for u, a, b in ((0,.55,.02),(.12,.80,.62),(.30,1.0,1.0),(.55,1.16,.80),(.80,1.26,.30),(1,1.30,.02)): o.scale = (a, a, b); o.keyframe_insert('scale', frame=F(t0+u*d))
    for tt, h in ((t0-9, True), (t0, False), (t0+d, True)): o.hide_render = h; o.keyframe_insert('hide_render', frame=F(tt))
    return o
# ------------------------------------------------------------------ the mark: वाफ, three curls of steam rising off the head line
STEAM = '#ffc04a'
WS = ((.24, .72, 0.0), (.50, 1.0, .5), (.76, .78, 1.0))     # x share of the word, height share, phase
def wisp(x, y, H, W, ph=0, n=26):
    """closed outline of one curl, rising from (x, y) towards +y"""
    c = lambda u: x+W*1.05*math.sin(2*PI*(u*1.02)+ph*PI)*(.35+.75*u); hw = lambda u: W*(.50*math.sin(PI*min(1, u*.93+.07))**.75)+W*.03; L = [(c(i/n)-hw(i/n), y+H*i/n) for i in range(n+1)]; R = [(c(i/n)+hw(i/n), y+H*i/n) for i in range(n+1)]; return L+R[::-1]
def _word(Fn, s): f = Fn(s*.74, A8); return f, f.getbbox('वाफ', anchor='ls')
def logow(d, Fn, s): b = _word(Fn, s)[1]; return b[2]-b[0]
def logo2d(d, Fn, x, y, s, col=CREAM, wc=STEAM):
    """mark with its left edge at x and the tips of the steam at y; s = overall size. returns the right edge"""
    f, b = _word(Fn, s); y0 = y+s*.36; w = b[2]-b[0]; d.text((x-b[0], y0-b[1]), 'वाफ', font=f, fill=col, anchor='ls'); [d.polygon([(px, 2*(y0-s*.035)-py) for px, py in wisp(x+w*q, y0-s*.035, s*.36*h, s*.085, p)], fill=wc) for q, h, p in WS]; return x+w
def logo_c(d, Fn, cx, y, s, col=CREAM, wc=STEAM): logo2d(d, Fn, int(cx-logow(d, Fn, s)/2), y, s, col, wc)
def _trace(a, k, ox, oy, m, ext, bev, parent):
    import cv2; cs, _ = cv2.findContours((cv2.GaussianBlur(a, (0, 0), 1.4) > 127).astype(np.uint8), cv2.RETR_CCOMP, cv2.CHAIN_APPROX_NONE); cu = D().curves.new('lg', 'CURVE'); cu.dimensions = '2D'; cu.fill_mode = 'BOTH'
    for c in cs:
        q = cv2.approxPolyDP(c, .8, True)[:, 0]
        if len(q) < 4: continue
        sp = cu.splines.new('POLY'); sp.points.add(len(q)-1); sp.use_cyclic_u = True
        for p, (x, y) in zip(sp.points, q): p.co = ((x-ox)*k, (oy-y)*k, 0, 1)
    cu.extrude = ext; cu.bevel_depth = bev; cu.bevel_resolution = 2; cu.materials.append(m); return link(D().objects.new('lg', cu), parent)
def logo3d(loc=(0,0,0), parent=None, h=.10, rot=(0,0,0), m=None, ext=None, wm=None):
    """bevelled mark in local XY facing +Z, letters centred on the origin, h = letter height. returns empty, [वा, फ], [3 curls]"""
    from PIL import Image, ImageDraw, ImageFont
    e = empty('logo', loc, parent, rot); m = m or simple(CREAM, .28, coat=.6, name='logom'); wm = wm or simple(STEAM, .22, coat=.8, name='logost', emit='#ffa51e', es=.35); ext = ext or h*.075
    f = ImageFont.truetype(f'{FD}/{A8}', 620); b = f.getbbox('वाफ', anchor='ls'); W, H = b[2]-b[0]+60, b[3]-b[1]+60; im = Image.new('L', (W, H), 0); ImageDraw.Draw(im).text((30-b[0], 30-b[1]), 'वाफ', font=f, fill=255, anchor='ls'); a = np.array(im); ys = np.where((a > 127).any(1))[0]; k = h/(ys[-1]-ys[0]+1); oy = (ys[0]+ys[-1])/2; cx = int(30-b[0]+f.getlength('वा')); L = []
    for x0, x1 in ((0, cx+1), (cx-1, W)): q = np.zeros_like(a); q[:, x0:x1] = a[:, x0:x1]; L.append(_trace(q, k, W/2, oy, m, ext, h*.012, e))
    w = (W-60)*k; S = []
    for q, hh, p in WS: x = (q-.5)*w; o = prism2([(px-x, py) for px, py in wisp(x, 0, h*.60*hh, h*.135, p)], -ext, ext, wm, e, h*.02); o.location = (x, h/2+h*.055, 0); S.append(o)
    e['w'] = w; return e, L, S
def sign(loc=(0,0,0), parent=None, w=1.5, h=.5, rot=(0,0,0), glow=0):
    e = empty('sign', loc, parent, rot); box('b', (w,h,.036), (0,0,-.018), simple(RED, .35, coat=.4, name='sgb'), e, .008)
    for a in ((w+.03,.022,.05,0,h/2),(w+.03,.022,.05,0,-h/2),(.022,h+.03,.05,w/2,0),(.022,h+.03,.05,-w/2,0)): box('fr', a[:3], (a[3],a[4],-.012), brass(), e, .004)
    g = simple(CREAM, .35, coat=.4, name='sgl', emit='#ffe6c0' if glow else None, es=glow or 1); l = logo3d((0,-h*.15,.012), e, h*.50, m=g); return e, l
# ------------------------------------------------------------------ packing
def _mbf(d, Fn, im):
    W, H = im.size; d.rectangle([0,0,W,H], fill=CREAM); d.rectangle([0,0,W,26], fill=RED); d.rectangle([0,H-26,W,H], fill=RED)
    d.text((W/2, H*.36), 'मैदा नाही,', font=Fn(H*.25, A8), fill=COR, anchor='mm'); d.text((W/2, H*.62), 'फक्त वाफ आणि चव', font=Fn(H*.175, A8), fill=INK, anchor='mm'); d.line([(W*.12,H*.765),(W*.88,H*.765)], fill=STEAM, width=9); tu(d, Fn, (W/2, H*.865), H*.10, RED)
def _mbl(d, Fn, im): W, H = im.size; d.rectangle([0,0,W,H], fill=RED); logo_c(d, Fn, W/2, int(H*.10), int(H*.72)); tu(d, Fn, (W/2, H*.90), int(H*.10), '#ffd98a')
def _mbs(d, Fn, im): W, H = im.size; d.rectangle([0,0,W,H], fill=RED); logo_c(d, Fn, W/2, int(H*.12), int(H*.66)); tu(d, Fn, (W/2, H*.87), int(H*.12), '#ffd98a')
def momobox(loc=(0,0,0), parent=None, rot=0, s=1.0, lid=0.0, food=False, wipe=None):
    """takeaway box; the line is printed on the tall front. returns empty, lid"""
    e = empty('mbox', loc, parent, (0,0,rot)); e.scale = (s,)*3; L, W, H, t = .240, .150, .150, .0025; c = pcoat(CREAM, .55); r = simple(RED, .45, coat=.25, name='mbr'); box('b', (L,W,t), (0,0,t/2), c, e, .0008)
    for a, l, m in (((L,t,H),(0,-W/2,H/2),c), ((L,t,H),(0,W/2,H/2),r), ((t,W,H),(-L/2,0,H/2),r), ((t,W,H),(L/2,0,H/2),r)): box('w', a, l, m, e, .0008)
    if wipe: box('bnd', (L*.985,.0006,.004), (0,-W/2-t/2-.0002,H*.978), r, e, 0)
    decal(paint_png('mbf', (1600,1000), _mbf), L*.985, H*.985, (0,-W/2-t/2-.0005,H/2), (PI/2,0,0), e, .45, wipe=wipe, axis=1, soft=.05); [decal(paint_png('mbs', (900,900), _mbs), H*.92, H*.92, (q*(L/2+t/2+.0005),0,H/2), (PI/2,0,q*PI/2), e, .45) for q in (-1, 1)]
    ld = empty('lid', (0,W/2,H), e, (-lid,0,0)); box('l', (L+.005,W+.005,t), (0,-W/2,t/2), r, ld, .0008); box('lf', (L+.005,t,.020), (0,-W-.0022,-.009), r, ld, .0008); decal(paint_png('mbl', (1600,1000), _mbl), L*.98, W*.98, (0,-W/2,t+.0006), (0,0,0), ld, .5); decal(paint_png('mbl', (1600,1000), _mbl), L*.98, W*.98, (0,-W/2,-.0008), (PI,0,0), ld, .5)
    if food: [momo((-.075+.075*i,-.034+.068*j,H-.050), e, .4*i, i+j, 1.1, 'steam') for i in range(3) for j in range(2)]; box('fl', (L-.008,W-.008,.002), (0,0,H-.051), pcoat('#f1e2c0', .7), e, 0)
    return e, ld
def _tubl(d, Fn, im):
    c = 500; d.ellipse([2,2,997,997], fill=COR); d.ellipse([34,34,965,965], outline=CREAM, width=12); d.text((c,295), 'ही चटणी', font=Fn(150, HB), fill=CREAM, anchor='mm'); d.text((c,500), 'जपून खा!', font=Fn(215, A8), fill='#ffffff', anchor='mm', stroke_width=0); [chil2d(d, c-22+q, 665, 105, 40, '#0b2a33', '#2a5a63', '#0b2a33') for q in (-70,0,70)]; tu(d, Fn, (c,862), 66, '#ffe2b0')
def _tubs(d, Fn, im): W, H = im.size; d.rectangle([0,0,W,H], fill=CREAM); logo_c(d, Fn, W*.25, int(H*.10), int(H*.78), RED, COR); d.text((W*.66,H*.40), 'तिखट लाल', font=Fn(H*.36, A8), fill=COR, anchor='mm'); tu(d, Fn, (W*.66,H*.76), int(H*.20), INK)
def tub(loc=(0,0,0), parent=None, rot=0, s=1.0, k='red', lid=True, wipe=None):
    """chutney tub with the warning on its lid. returns empty, lid"""
    e = empty('tub', loc, parent, (0,0,rot)); e.scale = (s,)*3; R, H = .050, .052; revolve('b', [(.001,0),(R*.86,0),(R*.88,.002),(R*.985,H-.004),(R*1.01,H-.002),(R*.98,H),(R*.95,H-.003),(R*.85,.004),(.001,.004)], simple('#fff3df', .3, coat=.5, name='tubb'), e, 72, axis='Z', angle=50); decal(paint_png('tubs', (1300,420), _tubs), .108, .035, (0,0,H*.47), (PI/2,0,0), e, .45, curve=lambda v: R*(.875+.115*(.17+.67*v))+.0010); revolve('sc', [(.001,H-.009),(R*.955,H-.009)], _wet(k), e, 48, axis='Z')
    ld = empty('tl', (0,0,H), e); 
    if lid: revolve('l', [(.001,.006),(R*.97,.006),(R*1.05,.0045),(R*1.07,.001),(R*1.07,-.006),(R*1.04,-.006),(R*1.04,0),(.001,.001)], simple(COR, .3, coat=.6, name='tubl'), ld, 72, axis='Z', angle=40); decal(paint_png('tubl', (1000,1000), _tubl), R*1.90, R*1.90, (0,0,.0068), (0,0,0), ld, .4, wipe=wipe, axis=1, soft=.05)
    return e, ld
def _bagf(d, Fn, im):
    W, H = im.size; logo_c(d, Fn, W/2, 60, 520, RED, COR); d.line([(120, 560), (W-120, 560)], fill=RED, width=8); d.text((W/2, 680), 'गव्हाचे', font=Fn(132, HB), fill=INK, anchor='mm'); d.text((W/2, 830), 'स्टीम मोमोज', font=Fn(150, A8), fill=RED, anchor='mm'); d.line([(120, 920), (W-120, 920)], fill=RED, width=8); tu(d, Fn, (W/2, 995), 84, '#0f6a6e')
def _cardf(d, Fn, im):
    W, H = im.size; d.rounded_rectangle([0,0,W-1,H-1], 60, fill=CREAM); d.rounded_rectangle([20,20,W-21,H-21], 46, outline=RED, width=9); logo_c(d, Fn, 190, 50, 230, RED, COR); d.text((W-60,120), 'लॉयल्टी कार्ड', font=Fn(118, A8), fill=INK, anchor='rm'); tu(d, Fn, (W-60,215), 62, RED, 'rm')
    for i in range(8): x, y = CARDP[i]; g = i == 7; d.ellipse([x-104,y-104,x+104,y+104], fill='#ffe3a8' if g else '#f3e2c6', outline=STEAM if g else '#c9a87a', width=8); d.text((x,y+(6 if not g else 8)), '१२३४५६७'[i] if not g else 'फ्री', font=Fn(130 if not g else 104, A8), fill='#cdb48e' if not g else COR, anchor='mm')
CARDP = [(180+i % 4*280, 420+i//4*255) for i in range(8)]
def loyalty(loc=(0,0,0), rot=(0,0,0), parent=None, w=.30): return cardbox('loyal', (1200,810), _cardf, loc, rot, parent, w, .004, CREAM, rough=.35)
def cardxy(i, w=.30): x, y = CARDP[i]; k = w*.985/1200; return ((x-600)*k, (405-y)*k)
def momo2d(d, x, y, r, c, c2):
    """flat momo stamp"""
    d.ellipse([x-r,y-r*.62,x+r,y+r*.86], fill=c); d.polygon([(x-r*.80,y-r*.18),(x-r*.10,y-r*.92),(x+r*.10,y-r*.92),(x+r*.80,y-r*.18)], fill=c); d.ellipse([x-r*.17,y-r*1.08,x+r*.17,y-r*.76], fill=c); [d.line([(x+q*r*.07,y-r*.72),(x+q*r*.30,y-r*.28),(x+q*r*.36,y+r*.10)], fill=c2, width=max(3, int(r*.07)), joint='curve') for q in (-2,-1,0,1,2)]
def mstamp(): return paint_png('mst', (260,260), lambda d, Fn, im: momo2d(d, 130, 140, 100, COR, '#fff3df'))
# ------------------------------------------------------------------ the 80 sq ft glass counter
def _menu(d, Fn, im):
    W, H = im.size; d.rounded_rectangle([0,0,W-1,H-1], 40, fill='#0a3a42'); d.rounded_rectangle([22,22,W-23,H-23], 30, outline=MARI, width=9); d.text((W/2,H*.16), 'फक्त तीनच', font=Fn(H*.18, A8), fill='#ffd23f', anchor='mm'); [d.text((W/2,H*(.365+.155*i)), t, font=Fn(H*.145, HB), fill=CREAM, anchor='mm') for i, t in enumerate(('स्टीम मोमोज','पनीर तंदुरी','कुरकुरीत'))]; tu(d, Fn, (W/2,H*.87), H*.10, '#bfe3e2')
def menuboard(loc=(0,0,0), parent=None, w=1.15, rot=(PI/2,0,0)):
    e = empty('mbd', loc, parent, rot); h = w*.66; box('b', (w,h,.030), (0,0,-.016), walnut('#6a3a1e', 1.6), e, .006); decal(paint_png('menub', (1500,1000), _menu), w*.955, h*.93, (0,0,.0008), (0,0,0), e, .5, emit=.12); return e
def pot(parent, loc, R=.125, H=.085): revolve('pt', [(.001,0),(R*.9,0),(R,.010),(R,H),(R+.012,H+.003),(R+.012,H+.008),(R-.004,H+.006),(.001,H+.004)], steel(.16), parent, 72, loc, axis='Z', angle=40); [tube('ph', [(loc[0]+q*R,loc[1]-.025,loc[2]+H*.72),(loc[0]+q*(R+.028),loc[1]-.020,loc[2]+H*.74),(loc[0]+q*(R+.028),loc[1]+.020,loc[2]+H*.74),(loc[0]+q*R,loc[1]+.025,loc[2]+H*.72)], .005, steel(.16), parent, 3) for q in (-1, 1)]
def counter(parent=None, t=(0, 3), lamps=1.0, glassy=True, food=True, hero=True):
    """real size 3.05 m wide, front towards -y. returns dict"""
    e = parent or empty('counter'); W, Dp, H = 3.05, 1.9, 2.72; wd = walnut(); br = brass(); G = dict(root=e)
    box('ct', (W,.60,1.0), (0,-.55,.50), tiles(), e, .006); box('tp', (W+.10,.72,.05), (0,-.56,1.025), walnut('#7a4a2b', 1.6), e, .010); box('kick', (W-.02,.54,.08), (0,-.56,.04), simple('#120a1a', .6, name='kick'), e, .003); box('ed', (W+.104,.014,.020), (0,-.922,1.025), br, e, .003); box('bk', (W,.05,H), (0,.95,H/2), boards(), e, 0)
    for s in (-1, 1): box('sd', (.05,Dp-.35,H), (s*W/2,.20,H/2), simple('#0f6a6e', .5, coat=.2, name='cside'), e, .006); box('post', (.07,.07,H), (s*W/2,-.84,H/2), wd, e, .008); wm_plate((s*(W/2+.028),.12,1.62), (PI/2,0,s*PI/2), e, 1.10); wm_plate((s*(W/2-.028),.15,1.50), (PI/2,0,-s*PI/2), e, .95)
    box('rf', (W+.30,2.1,.10), (0,.02,H+.05), wd, e, .012); awning(e, W+.34, -.98, H+.06, -1.62, H-.26); s_, l = sign((0,-1.02,H+.58), e, 2.25, .92, (PI/2,0,0)); G.update(sign=s_, logo=l); [cyl('sp', (x,-.96,H+.05), (x,-.96,H+.55), .02, br, e, 10) for x in (-.9,.9)]
    if glassy:
        for i in range(3): w3 = (W-.12)/3; p = box('gl', (w3-.02,.010,.52), (-W/2+.06+w3*(i+.5),-.885,1.31), glass('#e2f2ea', .16), e, .002); p.visible_shadow = False; G.setdefault('glass', []).append(p)
        G['rails'] = [box('gr', (.022,.022,.56), (-W/2+.06+(W-.12)/3*i,-.885,1.32), br, e, .003) for i in range(4)]+[box('gt', (W-.10,.022,.018), (0,-.885,1.578), br, e, .003)]
    for z, m in ((1.45, 0), (1.80, 1)):
        x0, w_ = -.93, 1.05; box('sh', (w_,.24,.035), (x0,.80,z), wd, e, .005)
        for i in range(6 if m else 4):
            x = x0-w_/2+.10+i*(w_-.20)/(5 if m else 3)
            if m == 0: [basket((x,.78,z+.018+.052*j), e, .11, .052, 0) for j in range(1+(i % 3))]
            else: revolve('jar', [(.001,0),(.055,0),(.060,.02),(.060,.13),(.045,.15),(.045,.165),(.001,.165)], simple((COR, MINT, '#c98a44', RED)[i % 4], .25, coat=.8, name='jar%d' % (i % 4)), e, 24, (x,.78,z+.018), axis='Z'); revolve('jl', [(.001,.03),(.048,.03),(.050,0)], br, e, 24, (x,.78,z+.180), axis='Z')
    G['board'] = menuboard((.60,.915,1.80), e, 1.16); G['lamps'] = [lampshade((x,-.45,2.02), e, H-2.02, lamps) for x in (-1.15,1.25)]
    if food:
        stove((.62,-.50,1.05), e, .56, t=t); pot(e, (.62,-.50,1.158), .150, .085); [basket((.62,-.50,1.250+.066*i), e, .160, .066, 7 if i == 2 else 0, seed=i) for i in range(3)]; box('tr', (.78,.36,.018), (-.55,-.60,1.06), steel(.2), e, .004)
        for q, kd in enumerate(('steam','tand','kurk')): [momo((-.86+.255*q+.10*i,-.71+.105*j,1.070), e, i, i+j+q, 1.55, kd) for i in range(2) for j in range(3)]
        G['pile'] = basket((-1.24,-.62,1.05), e, .15, .066, 7)[0]
    decal(paint_png('front', (2000,300), lambda d, Fn, im: (tu(d, Fn, (1000,150), 210, CREAM))), 1.45, .2175, (0,-.8535,.60), (PI/2,0,0), e, .4); return G
def cart(parent=None, c='#8f8a80', price=True, wheels=None):
    """tired old street cart, about 1.5 m wide. wheels: list that receives the front wheels"""
    e = parent or empty('cart'); wd = walnut('#6a5038', 1.6); bl = simple(c, .8, name='cartb'+c); box('b', (1.5,.80,.07), (0,0,.86), wd, e, .006); [box('s', (1.5,.02,.26), (0,y,.70), bl, e, .004) for y in (-.39,.39)]; [box('s', (.02,.78,.26), (x,0,.70), bl, e, .004) for x in (-.74,.74)]
    for x in (-.52,.52):
        for y in (-.43,.43):
            w = empty('cw', (x,y,.30), e); revolve('wh', [(.27,-.02),(.30,-.02),(.30,.02),(.27,.02),(.27,-.02)], simple('#5a3a26', .85, .3, name='rust'), w, 36); [cyl('sp', (0,0,0), (.27*math.cos(a), 0, .27*math.sin(a)), .010, simple('#5a3a26', .85, .3, name='rust'), w, 8) for a in np.linspace(0, 2*PI, 8, endpoint=False)]
            if wheels is not None: wheels.append(w)
    for x in (-.70,.70):
        for y in (-.36,.36): box('p', (.035,.035,1.15), (x,y,1.45), wd, e, .003)
    n = 48; V = [(-.95+1.9*i/n, y, 2.04+(.10 if y < 0 else 0)+.018*math.sin(i*1.25)) for i in range(n+1) for y in (-.62,.58)]; mesh('rf', V, [(2*i, 2*i+2, 2*i+3, 2*i+1) for i in range(n)], simple('#8a7a70', .6, .5, name='tin'), e, True); pot(e, (-.25,0,.895), .20, .14); [revolve('at', [(.19,z),(.205,z+.01),(.205,z+.10),(.19,z+.11)], simple('#8d9296', .45, .9, name='oldal'), e, 40, (-.25,0,1.04), axis='Z') for z in (0,.11)]; revolve('al', [(.001,.05),(.12,.045),(.205,0),(.20,-.005)], simple('#8d9296', .45, .9, name='oldal'), e, 40, (-.25,0,1.265), axis='Z'); [momo((.20+.14*i,-.14+.15*j,.897), e, i, i+j, 1.7) for i in range(3) for j in range(2)]
    if price: box('pb', (1.10,.02,.46), (0,-.52,1.80), pcoat('#d9ccb0', .8), e, .006); decal(paint_png('oldm', (1100,460), lambda d, Fn, im: d.text((550,238), 'मोमोज', font=Fn(270,A8), fill='#6a5c50', anchor='mm')), 1.06, .443, (0,-.5315,1.80), (PI/2,0,0), e, .6)
    return e
def plate(loc=(0,0,0), parent=None, kind='steam', n=6, s=1.0):
    e = empty('plt', loc, parent); e.scale = (s,)*3; revolve('p', [(.001,.002),(.060,.002),(.078,.008),(.088,.014),(.087,.0155),(.060,.006),(.001,.005)], simple('#fff3df', .14, coat=1, name='plt'), e, 72, axis='Z', angle=50); revolve('pr', [(.085,.0135),(.0892,.0145),(.086,.0160)], simple(RED, .2, coat=.9, name='bwrim'), e, 72, axis='Z', angle=180); m = max(1, n-1); [momo((.050*math.cos(q),.050*math.sin(q),.0055), e, q, i, .84, kind) for i, q in enumerate(np.linspace(.5, 2*PI+.5, m, endpoint=False))]; momo((0,0,.0055 if n < 7 else .034), e, 0, 2, .84, kind); return e
