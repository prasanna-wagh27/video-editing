"""story props: big cash blocks, padlock and chain, rubber stamp, note counting machine, papers, night city"""
from wine import *
from wine import _B
import cars
def block(nx, ny, nz, o=(0,0,0), par=None, seed=1, dx=.158, dy=.073, dz=.0222, rz=0, upto=None):
    """nx*ny*nz bundles as a neat but hand-built block; hidden inner ones are left out. returns bundles bottom to top"""
    q = R(seed); L = []; e = empty('blk', o, par, (0,0,rz)); n = 0
    for k in range(nz):
        for j in range(ny):
            for i in range(nx):
                n += 1
                if upto and n > upto: return L
                if 0 < i < nx-1 and 0 < j < ny-1 and k < nz-1 and not upto: continue
                L.append(bun(((i-(nx-1)/2)*dx+q.normal(0,.0022), (j-(ny-1)/2)*dy+q.normal(0,.0016), k*dz), q.normal(0,.018), e))
    return L
def chain(pts, parent=None, r=.0042, ln=.030, m=None):
    """welded steel links along a path"""
    m = m or pbrm('rusty_metal_02', .25, '#a9a29a', .8, .4, .001, .5, 1.0); P_ = [Vector(p) for p in pts]; D_ = [0]
    for a, b in zip(P_, P_[1:]): D_.append(D_[-1]+(b-a).length)
    if 'lnk' not in _B:
        V, Fc = [], []; N1, N2 = 28, 10; L_, W_ = ln*.5, ln*.30
        for i in range(N1):
            t = 2*PI*i/N1; c = Vector((L_*math.copysign(abs(math.cos(t))**.7, math.cos(t)), W_*math.copysign(abs(math.sin(t))**.7, math.sin(t)), 0)); nrm = Vector((math.cos(t), math.sin(t), 0))
            for j in range(N2): u = 2*PI*j/N2; V.append(tuple(c+nrm*r*math.cos(u)+Vector((0,0,1))*r*math.sin(u)))
        Fc = [(i*N2+j, ((i+1) % N1)*N2+j, ((i+1) % N1)*N2+(j+1) % N2, i*N2+(j+1) % N2) for i in range(N1) for j in range(N2)]; me = D().meshes.new('lnk'); me.from_pydata(V, [], Fc); me.materials.append(m); me.polygons.foreach_set('use_smooth', [True]*len(Fc)); _B['lnk'] = me
    n = int(D_[-1]/(ln*.78))
    for i in range(n):
        d = D_[-1]*(i+.5)/n; k = max(j for j in range(len(D_)-1) if D_[j] <= d); a, b = P_[k], P_[k+1]; o = link(D().objects.new('lnk', _B['lnk']), parent); o.location = a.lerp(b, (d-D_[k])/(D_[k+1]-D_[k])); qz = (b-a).to_track_quat('X', 'Z').to_euler(); o.rotation_euler = qz; o.rotation_euler[0] += PI/2*(i % 2)+.25*math.sin(i*1.7)
def padlock(p, s=1.0, parent=None, rot=(0,0,0), dull=False):
    """old brass padlock, front faces -y"""
    e = empty('pad', p, parent, rot); e.scale = (s,)*3; b = pbrm('rusty_painted_metal', .10, '#c99a48', .78, 1.5, .0006, .5, .7) if dull else steel_(.34, '#a8823f', 1.4, 1.2); prism('pb', rrect(.062, .054, .010), -.013, .013, b, e, .003, seg=3); tube('sh', [(-.020,0,.022),(-.020,0,.052),(-.012,0,.068),(0,0,.073),(.012,0,.068),(.020,0,.052),(.020,0,.022)], .0052, pbrm('rusty_painted_metal', .2, '#b4b6b8', .85, 1.5, .0003, .3, .6) if dull else steel_(.2, '#c4c7ca', 1.0, .3), e); cyl('kh', (0,-.0135,-.006), (0,-.0150,-.006), .0085, steel_(.3, '#8a6c34', 1.5), e, 28, .0006); box('ks', (.0022,.0006,.009), (0,-.0152,-.007), simple('#060504', .8), e, 0)
    def dr(d, Fn, im): from PIL import ImageFont; d.text((200,60), 'SINCE 1973', font=ImageFont.truetype(LS+'LiberationSans-Bold.ttf', 52), fill=(40,26,8,230), anchor='mm')
    pic(paint('padl', (400,120), dr), .040, .012, (0,-.0134,.014), (PI/2,0,0), e, 0, .5); return e
def lockshut(txt=None, rusty=True):
    """closed shutter with a chain and lock, close up. shutter plane y = 0"""
    sunny(5.5, (34,215), 1.1, '#ffe0b8'); shutter(0, 0, 3.4, 2.6, '#5d6c70'); box('bt', (3.4,.05,.09), (0,-.02,.05), rustm(.3), None, .006); mesh('gd', [(-4,-4,0),(4,-4,0),(4,.3,0),(-4,.3,0)], [(0,1,2,3)], pbrm('concrete_pavement', 2.2, None, 1, .6, .02, .8, .9), None, False)
    for x in (-.17,.17): tube('ey', [(x-.03,-.02,1.15),(x-.03,-.065,1.15),(x+.03,-.065,1.15),(x+.03,-.02,1.15)], .007, rustm(.2)); box('pl', (.11,.008,.07), (x,-.027,1.15), rustm(.25), None, .002)
    chain([(-.17,-.068,1.15),(-.11,-.075,1.095),(-.03,-.080,1.066),(.03,-.080,1.066),(.11,-.075,1.095),(.17,-.068,1.15)]); chain([(-.17,-.072,1.14),(-.12,-.082,1.03),(-.0,-.088,.985),(.12,-.082,1.03),(.17,-.072,1.14)]); return padlock((0,-.092,.972), 1.25, None, (.06,.05,0))
def sheet(name, wh, draw, ww, hh, loc, rz=0, curl=.007): return paper(name, wh, draw, ww, hh, loc, rz, None, curl, .85)
def oldpaper(im, wh, col=(240,232,212), seed=5):
    from PIL import Image; W_, H_ = wh; r = R(seed); y, x = np.mgrid[0:H_, 0:W_]; b = np.ones((H_, W_, 3))*col; b += (env.fbm(x/240., y/240., 1.0, 6, seed)[..., None]-.5)*[30,36,48]; b -= (np.abs(y-H_/2) < 3)[..., None]*24; im.paste(Image.fromarray(np.clip(b+r.normal(0,3,(H_,W_,1)),0,255).astype(np.uint8)).convert('RGBA'))
def stamp(p, parent=None):
    """wooden-handled rubber stamp"""
    e = empty('stp', p, parent); wd = veneer('rosewood_veneer1', .25, None, .5, .9, 1.0, .3); revolve('hd', [(.001,.098),(.012,.096),(.0175,.086),(.0165,.070),(.0095,.052),(.0100,.034),(.020,.026),(.0235,.020),(.0235,.008),(.001,.008)], wd, e, 48, axis='Z'); revolve('rb', [(.001,.008),(.0225,.008),(.0225,.0),(.001,.0)], rubber(), e, 48, axis='Z'); return e
def inkpad(p, rz=0): e = empty('ip', p, None, (0,0,rz)); box('a', (.115,.075,.012), (0,0,.006), paintm('#2b3138', wear=.6, size=.2), e, .004); box('b', (.098,.058,.004), (0,0,.0135), clothm('#3a1a5c', .05), e, .002)
def counter_machine(p, a, b, parent=None):
    """note counting machine: moulded body with scuffs, rollers, notes running through, red display"""
    e = empty('ncm', p, parent); bd = pbrm('fabric_leather_01', .22, '#c9cbc6', .95, .12, .0008, .1, 1.5, .5); dk = pbrm('fabric_leather_01', .2, '#26282b', .95, .25, .001, .1, .9); st = [(-.13,0),(.13,0),(.13,.10),(.085,.215),(.02,.245),(-.03,.235),(-.055,.16),(-.125,.115)]
    for s in (-1, 1): prism('sd', st, s*.150-.011, s*.150+.011, bd, e, .007, seg=3, rot=(0,0,PI/2), loc=(0,0,0))
    box('fb', (.28,.10,.085), (0,-.06,.045), bd, e, .006, seg=3); box('bk', (.28,.05,.20), (0,.085,.11), bd, e, .008, seg=3); box('tr', (.27,.10,.006), (0,-.088,.092), dk, e, .002, rot=(.18,0,0)); box('pn', (.28,.014,.075), (0,-.022,.200), dk, e, .004, rot=(-.42,0,0)); cyl('r1', (-.137,.005,.165), (.137,.005,.165), .016, rubber(), e, 32, .001); [cyl('r2', (x,-.032,.130), (x+.03,-.032,.130), .019, rubber(), e, 32, .001) for x in (-.10,-.015,.07)]; box('hp', (.27,.085,.005), (0,.045,.232), dk, e, .002, rot=(.55,0,0)); box('hb', (.27,.005,.07), (0,.085,.285), dk, e, .002, rot=(-.2,0,0))
    for i in range(6): box('k', (.022,.006,.014), (.028+.030*(i % 3),-.034+.008*(i//3),.187+.020*(i//3)), simple(('#3a7a4a','#b8b8b0','#b8b8b0','#a33326','#b8b8b0','#b8b8b0')[i], .5), e, .002, rot=(-.42,0,0))
    ns = 9
    for i in range(ns):
        def dr(d, Fn, im, v=i*12+4): from PIL import ImageFont; d.rectangle((0,0,420,170), fill='#120303'); d.text((210,88), '%03d' % v, font=ImageFont.truetype(LS+'LiberationMono-Bold.ttf', 150), fill='#ff3b22', anchor='mm')
        c = pic(paint('nc%d' % i, (420,170), dr), .095, .038, (-.075,-.0375,.2015), (PI/2-.42,0,0), e, 1.6, .3); t0 = a+(b-a)*i/ns; t1 = a+(b-a)*(i+1)/ns; vis(c, [(a-9, i == 0), (t0, True), (t1, i == ns-1)])
    q = R(3)
    for i in range(26): n = env.note_sheet(e, .03); n.location = (q.normal(0,.0015),.052,.247+.0011*i); n.rotation_euler = (.55+q.normal(0,.01),0,q.normal(0,.01)); n.scale = (1.35,1,1)
    for i in range(16): n = env.note_sheet(e, .05); n.location = (q.normal(0,.003),-.098,.099+.0011*i); n.rotation_euler = (.18,0,q.normal(0,.02)); n.scale = (1.35,1,1)
    for k in range(int((b-a+.3)/.10)):      # notes flying into the tray
        n = env.note_sheet(e, .25); n.scale = (1.35,1,1); t = a-.2+k*.10
        for u, y, z, r in ((0,-.022,.150,-1.0),(.4,-.056,.140,-.5),(.75,-.086,.126,.0),(1,-.098,.118,.18)): n.location = (0,y,z); n.rotation_euler = (r,0,0); n.keyframe_insert('location', frame=F(t+.16*u)); n.keyframe_insert('rotation_euler', frame=F(t+.16*u))
        vis(n, [(a-9, False), (t, True), (t+.17, False)])
    tube('wr', [(.10,.11,.03),(.25,.16,.006),(.42,.10,.005),(.6,.25,.005)], .0035, simple('#141414', .6), e); return e
def envelope(p, rz=0, txt='पगार'):
    def dr(d, Fn, im): oldpaper(im, (1000,520), (196,152,98), 9); d.line((0,0,500,250,1000,0), fill='#8a6438', width=5); d.text((330,350), txt, font=Fn(150), fill='#2a2f6a', anchor='mm'); d.line((140,440,540,436), fill='#2a2f6a', width=6)
    box('ev', (.222,.113,.007), (p[0],p[1],p[2]+.0035), pbrm('plywood', .5, '#b98b58', .9, .1, .0002, .6, 1), None, .003, rot=(0,0,rz)); sheet('env_'+hashlib.md5(txt.encode()).hexdigest()[:5], (1000,520), dr, .226, .117, (p[0],p[1],p[2]+.0095), rz, .001)
    for i in range(4): n = env.note_sheet(None, .1); n.location = (p[0]+.135*math.cos(rz)+.006*i, p[1]+.135*math.sin(rz)+.004*i, p[2]+.003+.0008*i); n.rotation_euler = (0,0,rz+.1*i-.1)
def ledger(loc, rz=0, rows=(), total=None, W=.25):
    """ruled account page, handwriting in blue"""
    def dr(d, Fn, im):
        oldpaper(im, (1000,1240), (243,236,214), 7); [d.line((0,y,1000,y), fill='#9fb6cf', width=3) for y in range(190,1240,112)]; d.line((110,0,110,1240), fill='#c97a7a', width=4); d.line((640,0,640,1240), fill='#c97a7a', width=4); d.text((520,105), 'महिन्याचा खर्च', font=Fn(100), fill='#7a1a1a', anchor='mm')
        for i, (x, y) in enumerate(rows): d.text((140,262+i*168), x, font=Fn(74,'Anek-700.ttf'), fill='#1b2f7a', anchor='lm'); d.text((965,262+i*168), y, font=Fn(80), fill='#1b2f7a', anchor='rm')
        if total: d.line((130,930,970,930), fill='#1b2f7a', width=7); d.line((130,946,970,946), fill='#1b2f7a', width=4); d.text((140,1045), 'एकूण', font=Fn(92), fill='#b0201a', anchor='lm'); d.text((965,1045), total, font=Fn(104), fill='#b0201a', anchor='rm')
    box('lg', (W+.02,W*1.24+.02,.016), (loc[0],loc[1],loc[2]+.008), pbrm('brown_leather', .3, '#8a2c24', .8, .5, .002), None, .004, rot=(0,0,rz)); return sheet('ledg_'+hashlib.md5(repr((rows,total)).encode()).hexdigest()[:6], (1000,1240), dr, W, W*1.24, (loc[0],loc[1],loc[2]+.0175), rz, .004)
def fdpaper(loc, rz=0, W=.30):
    def dr(d, Fn, im):
        oldpaper(im, (1200,800), (226,236,240), 4); d.rectangle((30,30,1170,770), outline='#1d4f86', width=10); d.rectangle((30,30,1170,190), fill='#1d4f86'); d.text((600,118), 'फिक्स्ड डिपॉझिट पावती', font=Fn(92), fill='#f2f7fb', anchor='mm')
        for i, (x, y) in enumerate((('रक्कम','₹३,००,००,०००'),('व्याजदर','७% वार्षिक'),('व्याज','₹२१ लाख वर्षाला'))): d.text((90,290+i*130), x, font=Fn(66,'Anek-700.ttf'), fill='#3b4b58', anchor='lm'); d.text((430,286+i*130), y, font=Fn(86), fill='#12325a', anchor='lm'); d.line((90,345+i*130,1110,345+i*130), fill='#8fa9bd', width=3)
        d.ellipse((900,580,1060,740), outline='#5a2a7a', width=9); d.text((980,664), 'बँक', font=Fn(62), fill='#5a2a7a', anchor='mm'); d.text((90,700), 'नमुना', font=Fn(44,'Anek-700.ttf'), fill='#7d8d98', anchor='lm')
    return sheet('fd', (1200,800), dr, W, W*2/3, loc, rz, .006)
def challan(loc, rz=0, W=.25):
    def dr(d, Fn, im):
        oldpaper(im, (1000,1240), (236,240,222), 8); d.rectangle((40,40,960,1200), outline='#3d5a3a', width=8); d.text((500,140), 'लायसन्स नूतनीकरण', font=Fn(104), fill='#7a1a1a', anchor='mm'); d.text((500,240), 'वार्षिक फी', font=Fn(80), fill='#26221c', anchor='mm')
        for i, x in enumerate(('परवाना','वर्ष','मुदत')): d.text((100,370+i*120), x, font=Fn(60,'Anek-700.ttf'), fill='#5a5142', anchor='lm'); d.line((330,395+i*120,900,395+i*120), fill='#9a8d72', width=4); d.line([(350+k*12,378+i*120-10*math.sin(k*1.3+i)) for k in range(22+4*i)], fill='#1b2f7a', width=6)
        d.rectangle((90,760,910,930), fill='#d9dfc2', outline='#3d5a3a', width=6); d.text((500,850), 'दरवर्षी भरावी लागते', font=Fn(76), fill='#26221c', anchor='mm'); d.text((500,1150), 'नमुना', font=Fn(44,'Anek-700.ttf'), fill='#9a8d72', anchor='mm')
    return sheet('chal', (1000,1240), dr, W, W*1.24, loc, rz, .007)
def cup(p):
    """cutting chai: ribbed glass, milky tea, a ring on the saucer"""
    revolve('sc', [(.001,.003),(.040,.003),(.066,.012),(.068,.013),(.064,.010),(.040,.0),(.001,.0)], pbrm('marble_01', .4, '#e9e6de', .8, .1, .001, .3, 1.3, .3), None, 64, p, axis='Z'); V = [(.021+.0008*(k % 2)+.0095*t, .004+.075*t) for k, t in enumerate(np.linspace(0,1,9))]; revolve('gl', [(.001,.004)]+V, glass('#eef4f2', .25), None, 40, p, axis='Z'); t = simple('#a9683a', .2, coat=.5, name='tea'); revolve('te', [(.001,.006)]+[(r-.0018,z) for r, z in V[:7]]+[(.001,V[6][1])], t, None, 40, p, axis='Z')
def fleet(n=7, seed=2, lanes=((-1.5,0),(-5.0,PI)), a=0, b=3, v=2.2, x0=-16, gap=6.0, lamp=1.0):
    """evening traffic"""
    q = R(seed)
    for l, (y, rz) in enumerate(lanes):
        for i in range(n):
            x = x0+i*gap+q.uniform(-.8,.8)+l*2.5; d = v*(b-a)*(1 if rz == 0 else -1); real.roll(real.car(real.COL[int(q.integers(0,8))], 'suv' if q.uniform() < .5 else 'hatch', (x,y,0), rz, lamp, 'MH 00 AB 0000'), [(a,(x,y,0)),(b+.1,(x+d,y,0))])
def backrows(seed=3):
    """two rows of real houses behind the street: plaster, balconies, pipes, tanks"""
    q = R(seed); K = list('wgrpybc')
    for r_, (y, f0, f1) in enumerate(((19,3,6),(34,5,8))):
        x = -38+r_*2.5; i = 0
        while x < 38: w_ = float(q.choice([5.5,6.5,8.0])); f = int(q.integers(f0,f1)); L = {(int(q.integers(0,3)), int(q.integers(0,f))) for _ in range(5)}; L |= {(b_,a_) for a_, b_ in L}; building(x, w_, f, WALLS[K[(i*3+r_*2) % 7]](), 40+i+r_*20, y, (), L, i % 2 == 0); model_tank((x+w_*.4,y+4,3.3+3.1*f+.05)); x += w_+float(q.choice([.15,.15,1.6])); i += 1
def city(lit=.45, seed=1, near=50, n=110):
    """rows of plain apartment blocks behind the street, lit windows, water tanks"""
    q = R(seed); M_ = [pe.wall(c, lit, (3.0,3.2)) for c in ('#b9ab94','#a8a49a','#c4a48c','#8f9aa0','#bcae7c')]; roof = pbrm('concrete_wall_006', 4, None, 1, .6, .02, .8, .9)
    for i in range(n):
        s_ = 1 if i % 3 else -1; x = q.uniform(-95,95); y = near+abs(q.normal(0,1))*55+q.uniform(0,12) if s_ > 0 else -24-abs(q.normal(0,1))*45; w_, d_, h = q.uniform(8,15), q.uniform(8,13), q.choice([9.6,12.8,16,16,22.4])+.0; box('cy', (w_,d_,h), (x,y,h/2), M_[i % 5], None, .05); box('rf', (w_-.4,d_-.4,.1), (x,y,h+.02), roof, None, 0); model_tank((x+q.uniform(-2,2),y+q.uniform(-2,2),h+.05)) if i % 2 else None
    mesh('gg', [(-400,-400,-.05),(400,-400,-.05),(400,400,-.05),(-400,400,-.05)], [(0,1,2,3)], pbrm('asphalt_02', 9, '#6b665c', .9, .4), None, False)
def model_tank(p): revolve('tk', [(.001,1.45),(.25,1.45),(.30,1.35),(.62,1.25),(.66,1.15),(.66,.05),(.001,.0)], pbrm('fabric_leather_01', .8, '#17181a', 1, .3, .004, .1, 1.1), None, 20, p, axis='Z')
