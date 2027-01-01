"""wine shop for this reel, real size in metres: bottles (glass, liquid, worn labels), veneer shelves, granite counter, chillers, licence frame, Rs 500 money.
Every surface is a photo scan or has its own wear: dust on shoulders, fingerprints, scuffed labels, chipped edges, damp plaster, condensation. Brand names are invented."""
from props2 import *
from props2 import _B
from world import _M
LS = '/usr/share/fonts/truetype/liberation/'; FR = '/usr/share/fonts/truetype/freefont/'; HERO = [False]
def note500():
    """plain Rs 500 note: no portrait, no emblem, not a copy of real money"""
    def dr(d, Fn, im):
        from PIL import Image
        W, H = 1024, 460; y, x = np.mgrid[0:H, 0:W]; r = R(3); g = np.sin((x+38*np.sin(y/21))/4.6)*5+np.sin((y+22*np.sin(x/33))/5.2)*3; b = np.stack([184+12*np.sin(x/95), 186+9*np.sin(y/60+x/180), 170+9*np.sin(x/70-y/80)], -1)+g[..., None]+r.normal(0, 4, (H, W, 1)); b -= 26*(np.minimum(np.minimum(x, W-x), np.minimum(y, H-y)) < 9)[..., None]; im.paste(Image.fromarray(np.clip(b, 0, 255).astype(np.uint8)).convert('RGBA'))
        d.rectangle((20,20,W-21,H-21), outline='#59604f', width=4); d.rectangle((32,32,W-33,H-33), outline='#7f8673', width=2)
        for k in range(30): d.ellipse((400-k*7,230-k*7,400+k*7,230+k*7), outline='#7c846f', width=1)
        for k in range(36): a = k*PI/18; d.line((400+95*math.cos(a),230+95*math.sin(a),400+205*math.cos(a+.25),230+205*math.sin(a+.25)), fill='#868e78', width=1)
        d.ellipse((310,140,490,320), fill='#98a08a', outline='#4d5545', width=4); d.text((400,240), '₹', font=Fn(130), fill='#3c4436', anchor='mm'); d.text((790,345), '₹५००', font=Fn(118), fill='#33573f', anchor='mm'); d.text((140,100), '५००', font=Fn(76), fill='#454d3d', anchor='mm'); d.text((885,98), '500', font=Fn(70), fill='#454d3d', anchor='mm'); d.rectangle((604,34,620,H-35), fill='#3f7a5b'); [d.rectangle((604,y_,620,y_+12), fill='#9fb8a4') for y_ in range(44,H-40,44)]; d.text((140,385), 'नमुना', font=Fn(40), fill='#626a58', anchor='mm')
    return paint('note500', (1024,460), dr)
env.note_tex = note500
def notem():
    """used paper money: folds, grime at the edges, every note a little different"""
    def f():
        n = N('nt5'); uv = n.coord('UV'); t = n.tex(note500(), uv); oi = n.add('ObjectInfo'); x = n.add('SeparateXYZ'); n.l.new(uv, x.inputs[0]); ed = lambda q: n.math('MINIMUM', q, n.math('SUBTRACT', 1, q)); e = n.math('MINIMUM', n.math('MULTIPLY', ed(x.outputs[0]), 2.2), ed(x.outputs[1])); g = n.noise(5, 7, .72); gr = n.math('MULTIPLY', n.ramp(n.math('ADD', e, n.math('MULTIPLY', g, .25)), .12, .34, (1,1,1,1), (0,0,0,1)), .55); fo = n.ramp(n.math('ABSOLUTE', n.math('SUBTRACT', x.outputs[0], .5)), .0, .012, (1,1,1,1), (0,0,0,1)); c = n.mix(gr, t.outputs[0], srgb('#6f6248')); c = n.mix(n.math('MULTIPLY', fo, .35), c, srgb('#e6e2d2')); c = n.mix(n.math('MULTIPLY', n.ramp(g, .5, .75), .28), c, srgb('#8a7a58')); n.p(Base_Color=c, Roughness=.82, Specular_IOR_Level=.25); n.bump(n.math('ADD', n.noise(40, 5, .7), n.math('MULTIPLY', fo, -.8)), .35, .0009); return n.m
    return pmat(('note5',), f)
def edgem():
    def f(): n = N('ned'); a = n.noise(1, 3, .7, n.coord('Object', (30,30,2600))); b = n.noise(1, 4, .6, n.coord('Object', (55,55,260))); c = n.mix(n.ramp(a, .38, .62), srgb('#8d8a76'), srgb('#dcd8c6')); c = n.mix(n.math('MULTIPLY', n.ramp(b, .48, .7), .55), c, srgb('#6a5f47')); n.p(Base_Color=c, Roughness=.95, Specular_IOR_Level=.1); return n.m
    return pmat(('noteedge',), f)
def bandm():
    def dr(d, Fn, im): d.rectangle((0,0,400,1000), fill='#e9dfc4'); [d.line((x,0,x,1000), fill='#9a3a30', width=7) for x in (34,366)]; d.text((200,330), '₹५००', font=Fn(112), fill='#3a4a8a', anchor='mm'); d.text((200,470), 'x १००', font=Fn(92), fill='#3a4a8a', anchor='mm'); d.ellipse((110,590,290,770), outline='#5a2a7a', width=9); d.line((90,860,310,820), fill='#1b2f7a', width=7)
    def f(): n = N('bnd'); t = n.tex(paint('band', (400,1000), dr), n.coord('UV')); g = n.noise(60, 6, .7); n.p(Base_Color=n.mix(n.math('MULTIPLY', n.ramp(g, .5, .75), .4), t.outputs[0], srgb('#8a7654')), Roughness=.8); n.bump(g, .3, .0006); return n.m
    return pmat(('band',), f)
def bundle_mesh5(k=0, th=.0215):
    key_ = ('bun5', k)
    if key_ in _B: return _B[key_]
    q = R(50+k); L, W = .150, .066; n, nx = 34, 10; V, Fc, U, mi = [], [], [], []; ph = q.uniform(0,6.28); lift = [q.uniform(.0, .0035) for _ in range(4)]; sq = lambda u: 1-.13*math.exp(-((u-.5)/.10)**2)      # the band squeezes the middle
    for i in range(n):
        dx, dy, rz = q.normal(0,.0009), q.normal(0,.0008), q.normal(0,.006); top = i == n-1; f0 = i/n; f1 = (i+.86)/n; b = len(V)
        for j in range(nx+1):
            u = j/nx
            for s_, sy in ((0,-1),(1,1)):
                x, y = (u-.5)*L*(1+.002*math.sin(i*2.3)), sy*W/2; c = lift[(j > nx/2)*2+s_]*abs(2*u-1)**3*(f0**2); w_ = .0005*math.sin(u*9+ph)*f0
                for f_ in (f0, f1): V.append((x*math.cos(rz)-y*math.sin(rz)+dx, x*math.sin(rz)+y*math.cos(rz)+dy, th*f_*sq(u)+c+w_))
        g = lambda j, s_, t: b+j*4+s_*2+t
        for j in range(nx):
            Fc.append((g(j,0,0),g(j+1,0,0),g(j+1,0,1),g(j,0,1))); Fc.append((g(j+1,1,0),g(j,1,0),g(j,1,1),g(j+1,1,1))); mi += [1,1]; U += [(0,0)]*8
            if top or i % 11 == 0: Fc.append((g(j,0,1),g(j+1,0,1),g(j+1,1,1),g(j,1,1))); mi.append(0); U += [(j/nx,0),((j+1)/nx,0),((j+1)/nx,1),(j/nx,1)]
        for j, o_ in ((0,1),(nx,0)): z = (g(j,1,0),g(j,0,0),g(j,0,1),g(j,1,1)); Fc.append(z if o_ else z[::-1]); mi.append(1); U += [(0,0)]*4
    b = len(V); gp = .0007; hw = .0155; zt = th*sq(.5)+gp+.0004; pr = [(-W/2-gp,-gp),(-W/2-gp,zt*.5),(-W/2-gp+.0004,zt-.0006),(-W/2+.002,zt),(W/2-.002,zt),(W/2+gp-.0004,zt-.0006),(W/2+gp,zt*.5),(W/2+gp,-gp)]; vv = [0,.12,.24,.26,.74,.76,.88,1]; sk = q.normal(0,.0012)
    for y, z in pr: V += [(-hw+sk*y*20,y,z),(hw+sk*y*20,y,z)]
    for j in range(len(pr)-1): Fc.append((b+2*j,b+2*j+1,b+2*j+3,b+2*j+2)); mi.append(2); U += [(0,vv[j]),(1,vv[j]),(1,vv[j+1]),(0,vv[j+1])]
    me = D().meshes.new('bun5'); me.from_pydata(V, [], Fc); me.uv_layers.new().data.foreach_set('uv', np.array(U, np.float32).ravel())
    for m in (notem(), edgem(), bandm()): me.materials.append(m)
    me.polygons.foreach_set('material_index', mi); me.update(); _B[key_] = me; return me
_bn = [0]
def bun(p, rot=0.0, par=None, th=1.0):
    """one bundle = 100 notes of Rs 500 = Rs 50,000"""
    _bn[0] += 1; o = link(D().objects.new('bundle', bundle_mesh5(_bn[0]*7 % 5)), par); o.location = p; o.rotation_euler = (0,0,rot+(PI if _bn[0] % 3 == 0 else 0)); o.scale = (1,1,th); o['uvok'] = 1; return o
import props2; props2.bun = bun       # piles() uses it too
# ------------------------------------------------------------------ bottles
LAB = {  # name: (paper, ink, accent, brand, kind, style)
 'deccan': ('#efe6cf','#1d1a17','#a8802c','OLD DECCAN','Cask Aged Whisky'), 'konkan': ('#14213a','#e9d9a8','#c9a24a','ROYAL KONKAN','Blended Whisky'), 'rum': ('#2b120c','#f0cf86','#c8552a','GHAT 99','Matured Dark Rum'),
 'vodka': ('#e9eef2','#1a3c66','#8fa9bf','NEELKANTH','Triple Distilled Vodka'), 'wine': ('#f3eee0','#3a1018','#8a2434','SAHYA HILLS','Cabernet · Nashik'), 'gin': ('#dfe8d8','#1f4a34','#a98a3c','MONSOON','Small Batch Gin'),
 'beer': ('#c98a1a','#fff3d0','#7a1414','SHIVNERI','Premium Strong Beer'), 'brandy': ('#5a1620','#f2dca6','#c49a3e','PESHWA RESERVE','Fine Brandy'), 'black': ('#121212','#e8e2d4','#a31d1d','KALA PATTHAR','Peated Single Malt')}
def labtex(k):
    def dr(d, Fn, im):
        from PIL import ImageFont
        pc, ic, ac, br, kd = LAB[k]; W, H = 900, 1000; f = lambda s, n='LiberationSerif-Bold.ttf': ImageFont.truetype(LS+n, int(s)); d.rectangle((0,0,W,H), fill=pc); [d.line((0,y,W,y), fill=tuple(int(v*255*.97) for v in np.array([int(pc[i:i+2],16)/255 for i in (1,3,5)])), width=1) for y in range(0,H,7)]
        d.rectangle((26,26,W-27,H-27), outline=ac, width=9); d.rectangle((44,44,W-45,H-45), outline=ac, width=3); cx, cy = W/2, 235
        for i in range(48): a = i*PI/24; r0, r1 = 92, 128+10*(i % 2); d.line((cx+r0*math.cos(a),cy+r0*math.sin(a),cx+r1*math.cos(a),cy+r1*math.sin(a)), fill=ac, width=5)
        d.ellipse((cx-90,cy-90,cx+90,cy+90), outline=ac, width=7); d.polygon([(cx-66,cy+40),(cx-20,cy-36),(cx+4,cy+2),(cx+26,cy-22),(cx+66,cy+40)], fill=ic); d.text((cx,118-40), 'ESTD  1974', font=f(34), fill=ic, anchor='mm')
        wd = br.split(); s = min(150, 760/max(ImageFont.truetype(LS+'LiberationSerif-Bold.ttf', 100).getlength(x)/100 for x in wd)); y = 470 if len(wd) > 1 else 530
        for x in wd: d.text((cx,y), x, font=f(s), fill=ic, anchor='mm'); y += s*.98
        y = 690; d.line((150,y,W-150,y), fill=ac, width=6); d.text((cx,y+52), kd, font=f(56, 'LiberationSerif-Italic.ttf'), fill=ic, anchor='mm'); d.text((cx,y+125), 'BOTTLED IN SMALL LOTS  ·  BATCH 27', font=f(27, 'LiberationSans-Regular.ttf'), fill=ic, anchor='mm'); d.rectangle((70,H-150,W-71,H-72), outline=ic, width=3); d.text((cx,H-112), 'मद्यपान आरोग्यास हानिकारक आहे', font=Fn(40, 'Anek-700.ttf'), fill=ic, anchor='mm')
    return paint('lab_'+k, (900,1000), dr)
def labelm(k):
    """printed paper: scuffed edges, handling dirt, slight emboss"""
    def f():
        n = N('lab'); uv = n.coord('UV'); t = n.tex(labtex(k), uv); s = n.add('SeparateXYZ'); n.l.new(uv, s.inputs[0]); oi = n.add('ObjectInfo'); sh = n.add('VectorMath'); n.l.new(n.coord('UV', 1), sh.inputs[0]); cb = n.add('CombineXYZ'); n.set(cb.inputs[2], n.math('MULTIPLY', oi.outputs['Random'], 40)); n.l.new(cb.outputs[0], sh.inputs[1]); v = sh.outputs[0]
        ed = lambda q: n.math('MINIMUM', q, n.math('SUBTRACT', 1, q)); e = n.math('MINIMUM', ed(s.outputs[0]), ed(s.outputs[1])); w = n.ramp(n.math('ADD', n.math('MULTIPLY', e, 5), n.math('MULTIPLY', n.noise(9, 7, .75, v), 1.0)), .52, .58, (1,1,1,1), (0,0,0,1)); sc = n.ramp(n.noise(26, 6, .8, v), .68, .74); w = n.math('MAXIMUM', w, n.math('MULTIPLY', sc, .7)); g = n.ramp(n.noise(3, 6, .7, v), .45, .8)
        c = n.mix(n.math('MULTIPLY', g, .30), t.outputs[0], srgb('#6b5a40')); c = n.mix(w, c, srgb('#cfc4ae')); n.p(Base_Color=c, Roughness=n.mix(w, (.42,)*3+(1,), (.9,)*3+(1,)), Specular_IOR_Level=.45); n.bump(n.math('ADD', n.math('MULTIPLY', n.math('SUBTRACT', 1, w), .6), n.math('MULTIPLY', n.noise(60, 3, .6, v), .35)), .30, .0006); return n.m
    return pmat(('labm', k), f)
# section: (roundness exponent, x half, y half) scale; profile (r, z) in metres; label z0, z1, half angle; liquid level
SH = dict(
 round=([(.001,.004),(.030,.0),(.0365,.004),(.0385,.012),(.0385,.172),(.0360,.190),(.0270,.210),(.0165,.225),(.0140,.240),(.0137,.272),(.0155,.274),(.0155,.281),(.0137,.283),(.0137,.292)], 2.0, 1.0, (.045,.140,1.15), .205, .262),
 square=([(.001,.004),(.034,.0),(.0385,.004),(.0400,.012),(.0400,.165),(.0375,.182),(.0270,.196),(.0155,.206),(.0138,.222),(.0136,.252),(.0155,.254),(.0155,.261),(.0136,.263),(.0136,.272)], 5.0, .88, (.040,.140,.80), .182, .240),
 flat=([(.001,.004),(.040,.0),(.0455,.004),(.0470,.012),(.0490,.150),(.0450,.172),(.0300,.188),(.0160,.198),(.0140,.212),(.0138,.240),(.0156,.242),(.0156,.249),(.0138,.251),(.0138,.260)], 3.2, .62, (.040,.135,.70), .172, .228),
 wine=([(.001,.022),(.020,.010),(.032,.0),(.0365,.004),(.0378,.014),(.0378,.190),(.0350,.212),(.0240,.232),(.0155,.248),(.0140,.265),(.0138,.300),(.0152,.302),(.0152,.309),(.0138,.311)], 2.0, 1.0, (.055,.150,1.30), .232, .252),
 beer=([(.001,.006),(.030,.0),(.0365,.004),(.0380,.012),(.0380,.150),(.0355,.172),(.0250,.205),(.0165,.235),(.0140,.262),(.0134,.276),(.0150,.279),(.0150,.285),(.0134,.287),(.0134,.290)], 2.0, 1.0, (.045,.125,1.40), .222, .281))
CATS = dict(deccan=('square','#7d4a14','#1a1512'), konkan=('round','#8a5a1c','#b08a3a'), rum=('flat','#35150a','#151515'), vodka=('round','#dfe9ee','#9fb4c6'), wine=('wine','#0f2414','#4a0d18'), gin=('square','#cfe4da','#1f4a34'), beer=('beer','#5a300c','#b8902c'), brandy=('flat','#6e3510','#6a1420'), black=('round','#74400f','#0e0e0e'))
def sect(a, e, fl): c, s = math.cos(a), math.sin(a); k = (abs(c)**e+abs(s)**e)**(-1/e); return k*c, k*s*fl
def lathe(prof, e, fl, seg, neck, ex=0.0):
    """profile to mesh; the section goes back to a circle at the neck"""
    V, Fc = [], []; rm = max(r for r, _ in prof)
    for r, z in prof:
        t = min(1, max(0, (r-.017)/(rm*.72-.017))); ee = 2+(e-2)*t; ff = 1+(fl-1)*t
        for i in range(seg): x, y = sect(2*PI*i/seg, ee, ff); V.append((x*(r+ex), y*(r+ex), z))
    n = len(prof); Fc = [(j*seg+i, j*seg+(i+1) % seg, (j+1)*seg+(i+1) % seg, (j+1)*seg+i) for j in range(n-1) for i in range(seg)]; return V, Fc
def smoothprof(p, k=4):
    P = np.array(p); t = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]); q = np.sort(np.concatenate([t]+[t[:-1]+(t[1:]-t[:-1])*j/k for j in range(1, k)])); r = np.interp(q, t, P[:, 0]); z = np.interp(q, t, P[:, 1]); rr, zz = r.copy(), z.copy()
    for _ in range(3): rr[2:-2] = (rr[1:-3]+2*rr[2:-2]+rr[3:-1])/4; zz[2:-2] = (zz[1:-3]+2*zz[2:-2]+zz[3:-1])/4
    return list(zip(rr, zz))
def wearn(n):
    """dust on the shoulders, finger smears; different on every bottle"""
    oi = n.add('ObjectInfo'); o = n.add('TexCoord'); ad = n.add('VectorMath'); n.l.new(o.outputs['Object'], ad.inputs[0]); cb = n.add('CombineXYZ'); n.set(cb.inputs[0], n.math('MULTIPLY', oi.outputs['Random'], 9)); n.l.new(cb.outputs[0], ad.inputs[1]); v = ad.outputs[0]
    g = n.add('NewGeometry'); s = n.add('SeparateXYZ'); n.l.new(g.outputs['Normal'], s.inputs[0]); up = n.math('MAXIMUM', s.outputs[2], 0); d = n.math('MULTIPLY', n.math('ADD', n.math('MULTIPLY', up, .9), .10), n.ramp(n.noise(70, 7, .75, v), .38, .72)); sm = n.ramp(n.noise(38, 5, .65, v), .50, .70); return d, sm, v
def glassm(c, hero=False):
    def f():
        n = N('btl'); d, sm, v = wearn(n); clear = sum(srgb(c)[:3]) > 1.5; s = n.add('SeparateXYZ'); o = n.add('TexCoord'); n.l.new(o.outputs['Object'], s.inputs[0]); lw = n.add('LayerWeight'); lw.inputs[0].default_value = .35; fc = lw.outputs['Facing']
        if hero:      # real refraction; shadows pass light through
            n.p(Base_Color=srgb('#f4faf7' if clear else '#fff6e6'), Roughness=n.math('ADD', .015, n.math('MULTIPLY', sm, .10)), Transmission_Weight=1.0, IOR=1.48); n.bump(n.noise(22, 2, .5, v), .05, .002); dif = n.add('BsdfDiffuse'); dif.inputs[0].default_value = srgb('#a79a86'); m0 = n.add('MixShader'); n.set(m0.inputs[0], n.math('MULTIPLY', d, .30)); n.l.new(n.b.outputs[0], m0.inputs[1]); n.l.new(dif.outputs[0], m0.inputs[2]); lp = n.add('LightPath'); tr = n.add('BsdfTransparent'); tr.inputs[0].default_value = (.85,.85,.82,1); m = n.add('MixShader'); n.l.new(lp.outputs['Is Shadow Ray'], m.inputs[0]); n.l.new(m0.outputs[0], m.inputs[1]); n.l.new(tr.outputs[0], m.inputs[2]); n.l.new(m.outputs[0], n.out.inputs[0]); return n.m
        col = np.array(srgb(c)[:3]); thin = tuple(np.minimum(1, col**(.9 if clear else .42)))+(1,); thick = tuple(col*(.55 if clear else .30))+(1,); n.n.remove(n.b); lv = n.ramp(s.outputs[2], .205, .209, (0,0,0,1), (1,1,1,1))
        t1 = n.mix(n.ramp(fc, .25, .92), thin, thick); empt = tuple(np.minimum(1, np.array(thin[:3])**.35))+(1,); t1 = n.mix(n.math('MULTIPLY', lv, .8), t1, empt); tr = n.add('BsdfTransparent'); n.set(tr.inputs[0], t1)
        bd = n.add('BsdfDiffuse'); n.set(bd.inputs[0], n.mix(fc, tuple(np.minimum(1, col*1.4))+(1,), thick)); body = n.add('MixShader'); body.inputs[0].default_value = .10 if clear else .30; n.l.new(tr.outputs[0], body.inputs[1]); n.l.new(bd.outputs[0], body.inputs[2])
        ds = n.add('BsdfDiffuse'); ds.inputs[0].default_value = srgb('#a89a84'); m0 = n.add('MixShader'); n.set(m0.inputs[0], n.math('MULTIPLY', d, .34)); n.l.new(body.outputs[0], m0.inputs[1]); n.l.new(ds.outputs[0], m0.inputs[2])
        bp = n.add('Bump'); bp.inputs['Strength'].default_value = .10; bp.inputs['Distance'].default_value = .002; n.set(bp.inputs['Height'], n.noise(26, 2, .5, v)); gl = n.add('BsdfGlossy'); n.set(gl.inputs['Roughness'], n.math('ADD', .04, n.math('MULTIPLY', sm, .20))); n.l.new(bp.outputs[0], gl.inputs['Normal']); fr = n.add('Fresnel'); fr.inputs[0].default_value = 1.52; n.l.new(bp.outputs[0], fr.inputs['Normal']); m = n.add('MixShader'); n.set(m.inputs[0], n.math('ADD', fr.outputs[0], .02)); n.l.new(m0.outputs[0], m.inputs[1]); n.l.new(gl.outputs[0], m.inputs[2]); n.l.new(m.outputs[0], n.out.inputs[0])
        return quiet(n.m)
    return pmat(('btl', c, hero), f)
def liquidm(c):
    def f():
        n = N('liq'); clear = sum(srgb(c)[:3]) > 1.5; n.n.remove(n.b); rf = n.add('BsdfRefraction'); rf.inputs['IOR'].default_value = 1.18; rf.inputs['Roughness'].default_value = 0; lw = n.add('LayerWeight'); lw.inputs[0].default_value = .5; a = np.array(srgb(c)[:3]); hi = tuple(np.minimum(1, a**.26*1.05))+(1,); lo = tuple(np.minimum(1, a**(.5 if clear else .55)))+(1,); col = n.mix(lw.outputs['Facing'], lo, hi); n.set(rf.inputs[0], col); gl = n.add('BsdfGlossy'); gl.inputs['Roughness'].default_value = .02; fr = n.add('Fresnel'); m = n.add('MixShader'); n.l.new(fr.outputs[0], m.inputs[0]); n.l.new(rf.outputs[0], m.inputs[1]); n.l.new(gl.outputs[0], m.inputs[2])
        lp = n.add('LightPath'); tr = n.add('BsdfTransparent'); tr.inputs[0].default_value = hi; m2 = n.add('MixShader'); n.l.new(lp.outputs['Is Shadow Ray'], m2.inputs[0]); n.l.new(m.outputs[0], m2.inputs[1]); n.l.new(tr.outputs[0], m2.inputs[2]); n.l.new(m2.outputs[0], n.out.inputs[0]); return n.m
    return pmat(('liq', c), f)
def capm(c):
    """foil or screw cap: knurled, scratched aluminium under coloured lacquer"""
    def f():
        n = N('cap'); d, sm, v = wearn(n); sc = n.ramp(n.noise(160, 5, .8, v), .60, .68); cc = n.mix(sc, srgb(c), srgb('#c9c9c6')); cc = n.mix(n.math('MULTIPLY', d, .5), cc, srgb('#8f8371')); n.p(Base_Color=cc, Metallic=.75, Roughness=n.math('ADD', .28, n.math('MULTIPLY', d, .4))); g = n.add('TexCoord'); s = n.add('SeparateXYZ'); n.l.new(g.outputs['Object'], s.inputs[0]); an = n.math('ARCTAN2', s.outputs[1], s.outputs[0]); n.bump(n.math('SINE', n.math('MULTIPLY', an, 60)), .25, .0006); return n.m
    return pmat(('cap', c), f)
def bottle_mesh(k, hero=False):
    key_ = ('bm', k, hero)
    if key_ in _B: return _B[key_]
    sh, gc, cc = CATS[k]; prof, e, fl, (l0, l1, ha), lv, cap0 = SH[sh]; seg = 72 if hero else 32; P = smoothprof(prof, 5 if hero else 2); V, Fc = lathe(P, e, fl, seg, 0); mi = [0]*len(Fc); uv = [(0,0)]*(4*len(Fc))
    def addp(V2, F2, m, U=None): b = len(V); V.extend(V2); Fc.extend([tuple(i+b for i in f) for f in F2]); mi.extend([m]*len(F2)); uv.extend(U or [(0,0)]*sum(len(f) for f in F2))
    if hero:      # liquid, just inside the glass
        L = [(max(.0005, r-.0022), z+(.004 if r < .03 else 0)) for r, z in P if z <= lv]; L[0] = (.0005, L[0][1]+.002); rl = float(np.interp(lv, [z for _, z in P[len(P)//4:]], [r for r, _ in P[len(P)//4:]]))-.0022; L += [(rl, lv), (.0005, lv-.0006)]; addp(*lathe(L, e, fl, seg, 0), 3)
    top = prof[-1][1]; rr = .0158; addp(*lathe([(rr-.0006,cap0),(rr,cap0+.0012),(rr,top+.0035),(rr-.0012,top+.0052),(.0004,top+.0056)], 2, 1, seg, 0), 1)
    nx, nz = (40, 10) if hero else (14, 2); A = lambda a: a-PI/2
    def patch(z0, z1, ha_, ex, m, u0=0, flip=0):
        VV, FF, UU = [], [], []
        for j in range(nz+1):
            z = z0+(z1-z0)*j/nz; r = float(np.interp(z, [q[1] for q in P[4:]], [q[0] for q in P[4:]]))
            for i in range(nx+1): a = A(-ha_+2*ha_*i/nx)+flip*PI; x, y = sect(a, e if r > .03 else 2, fl if r > .03 else 1); VV.append((x*(r+ex), y*(r+ex), z))
        for j in range(nz):
            for i in range(nx): FF.append((j*(nx+1)+i,j*(nx+1)+i+1,(j+1)*(nx+1)+i+1,(j+1)*(nx+1)+i)); UU += [(i/nx,j/nz),((i+1)/nx,j/nz),((i+1)/nx,(j+1)/nz),(i/nx,(j+1)/nz)]
        addp(VV, FF, m, UU)
    patch(l0, l1, ha, .0005, 2); me = D().meshes.new('btl_'+k); me.from_pydata(V, [], Fc); me.uv_layers.new().data.foreach_set('uv', np.array(uv, np.float32).ravel())
    for m in (glassm('#f2f6f4' if hero and sum(srgb(gc)[:3]) > 1.5 else gc, hero), capm(cc), labelm(k))+((liquidm(gc),) if hero else ()): me.materials.append(m)
    me.polygons.foreach_set('material_index', mi); me.polygons.foreach_set('use_smooth', [True]*len(Fc)); me.update(); _B[key_] = me; return me
def bottle(k, loc, rz=0.0, parent=None, hero=False, s=1.0): o = link(D().objects.new('bt', bottle_mesh(k, hero)), parent); o.location = loc; o.rotation_euler = (0,0,rz); o.scale = (s,)*3; o['uvok'] = 1; return o
def row(x0, x1, y, z, kinds, parent=None, seed=0, deep=2, gap=.04):
    """a shelf as the staff left it: turned labels, a missing bottle, rows not quite straight"""
    q = R(seed); x = x0; i = 0
    while x < x1-.04:
        k = kinds[int(i//q.integers(4,7)) % len(kinds)]; wd = {'flat':.104,'square':.088}.get(CATS[k][0], .083)
        for j in range(deep):
            if q.uniform() > (.035 if j else .05): bottle(k, (x+wd/2+q.normal(0,.0025), y+j*.092+q.normal(0,.004), z), q.normal(0,.13), parent)
        x += wd+q.uniform(.002,.010); i += 1
# ------------------------------------------------------------------ shop materials
def veneer(name='walnut_veneer', size=1.1, tint=None, tf=.5, val=1.0, wear=.5, rough=.34):
    """polished veneer board: real grain, hand grease, worn and water-marked towards the floor, small knocks"""
    def f():
        n = N('vn'); c, r, h = scan(n, name, size, tint, tf, None, .68, val, False); a = n.noise(3.1, 7, .7); b = n.noise(45, 6, .75); s = n.add('SeparateXYZ'); g = n.add('NewGeometry'); n.l.new(g.outputs['Position'], s.inputs[0]); low = n.ramp(n.math('ADD', s.outputs[2], n.math('MULTIPLY', a, .5)), .35, .75, (1,1,1,1), (0,0,0,1)); k = n.math('MULTIPLY', n.ramp(b, .63, .70), wear); c = n.mix(k, c, srgb('#c7a67c')); c = n.mix(n.math('MULTIPLY', n.ramp(a, .46, .76), .35), c, srgb('#1d140d')); c = n.mix(n.math('MULTIPLY', low, .5*wear), c, srgb('#4b4036')); n.p(Base_Color=c, Roughness=n.math('ADD', rough, n.math('MULTIPLY', n.ramp(n.noise(11, 6, .7), .4, .75), .26)), Coat_Weight=.35, Coat_Roughness=.16); n.bump(n.math('SUBTRACT', h, n.math('MULTIPLY', k, .8)), .28, .0025); return n.m
    return pmat(('vn', name, size, tint, tf, val, wear, rough), f)
def granite(): 
    def f(): n = N('gr'); c, r, h = scan(n, 'granite_tile', .9, '#5b5a5e', .75, None, .5, .62, False); sp = n.ramp(n.noise(190, 4, .8), .60, .66); c = n.mix(n.math('MULTIPLY', sp, .6), c, srgb('#b9b2a8')); sm = n.ramp(n.noise(4.5, 7, .72), .42, .75); ring = n.noise(17, 5, .7); c = n.mix(n.math('MULTIPLY', sm, .18), c, srgb('#84796b')); n.p(Base_Color=c, Roughness=n.math('ADD', .10, n.math('ADD', n.math('MULTIPLY', sm, .26), n.math('MULTIPLY', n.ramp(ring, .55, .7), .10))), Specular_IOR_Level=.6, Coat_Weight=.3, Coat_Roughness=.05); n.bump(h, .05, .002); return n.m
    return pmat(('granite',), f)
def brass(rough=.26): return steel_(rough, '#b98f45', .8, .3)
def cartonm(): return pbrm('plywood', .8, '#b98b5a', .9, .2, .002, .7, .95)
def chip_edge(x0, x1, y, z, h, m, parent, seed=1):
    """stone front edge with real chips"""
    q = R(seed); n = int((x1-x0)/.006); d = np.zeros(n+1); dz = np.zeros(n+1)
    for _ in range(int((x1-x0)*6)): c, w, a = q.integers(0,n), q.uniform(1.0,4.5), q.uniform(.002,.009); g = np.exp(-((np.arange(n+1)-c)/w)**2)*a; d += g*q.uniform(.5,1); dz += g
    xs = np.linspace(x0, x1, n+1); V = []; 
    for i, x in enumerate(xs): V += [(x,y+.05,z),(x,y+.003+d[i],z),(x,y,z-.003-dz[i]),(x,y,z-h+.002),(x,y+.05,z-h)]
    return mesh('ce', V, [(5*i+j,5*i+5+j,5*i+6+j,5*i+1+j) for i in range(n) for j in range(4)], m, parent, True, angle=25)
# ------------------------------------------------------------------ licence, papers
def licence(loc, rot=(PI/2,0,0), parent=None, W=.30, frame=True, rs=1.0):
    def dr(d, Fn, im):
        from PIL import Image; W_, H_ = 1100, 1500; r = R(5); b = np.ones((H_, W_, 3))*[238,226,196]; y, x = np.mgrid[0:H_, 0:W_]; b += (env.fbm(x/260., y/260., 1.0, 6, 3)[..., None]-.5)*[46,54,70]; b -= (np.abs(y-H_/2) < 3)[..., None]*30; b -= (np.abs(x-W_/2) < 2)[..., None]*22; rr = np.hypot(x-860, y-1130); b -= (np.exp(-((rr-118)/7)**2)*26)[..., None]*[.6,.9,1.4]; im.paste(Image.fromarray(np.clip(b+r.normal(0,3,(H_,W_,1)),0,255).astype(np.uint8)).convert('RGBA'))
        g = '#3d5a3a'; d.rectangle((40,40,W_-41,H_-41), outline=g, width=14); d.rectangle((66,66,W_-67,H_-67), outline=g, width=4); [d.arc((40+k*9,40+k*9,200-k*4,200-k*4), 0, 360, fill=g, width=3) for k in range(6)]
        I = '#26221c'
        for yy, t, s, c in ((170,'वाईन शॉप',118,'#7a1a1a'),(300,'लायसन्स',150,'#7a1a1a'),(410,'किरकोळ विक्री परवाना',62,I)): d.text((W_/2,yy), t, font=Fn(s), fill=c, anchor='mm')
        for i, (a, b_) in enumerate((('परवाना क्र.','०४७ / १९७३'),('दुकान','मेन रोड, गाळा क्र. ३'),('हस्तांतरण','मंजुरीने'),('नूतनीकरण','दरवर्षी'))): yy = 540+i*105; d.text((120,yy), a, font=Fn(50,'Anek-700.ttf'), fill='#5a5142', anchor='lm'); d.text((420,yy-4), b_, font=Fn(58), fill='#1b2f7a', anchor='lm'); d.line((410,yy+36,W_-120,yy+36), fill='#9a8d72', width=3)
        for i in range(5): d.line((120,985+i*34,W_-120-(i % 3)*90,985+i*34), fill='#8d816a', width=5)
        st = Image.new('RGBA', (420,420), (0,0,0,0)); from PIL import ImageDraw; q = ImageDraw.Draw(st); [q.ellipse((k,k,419-k,419-k), outline=(96,28,120,205), width=w_) for k, w_ in ((10,11),(44,5))]; q.text((210,185), 'मंजूर', font=Fn(104), fill=(96,28,120,215), anchor='mm'); q.text((210,275), '१९७३', font=Fn(66), fill=(96,28,120,200), anchor='mm'); al = np.array(st); al[..., 3] = (al[..., 3]*np.clip(.45+1.5*env.fbm(*np.meshgrid(np.arange(420)/40., np.arange(420)/40.), 1.0, 5, 2), 0, 1)).astype(np.uint8); st = Image.fromarray(al).rotate(14, resample=3); im.alpha_composite(st, (170,1080)); [d.line([(720+t*7,1290-28*math.sin(t*.55)*math.exp(-t*.02)+t*.4) for t in range(36)], fill='#1b2f7a', width=6)]; d.text((840,1370), 'अधिकृत सही', font=Fn(44,'Anek-700.ttf'), fill=I, anchor='mm'); d.text((W_/2,1440-24), 'नमुना', font=Fn(36,'Anek-700.ttf'), fill='#9a8d72', anchor='mm')
    e = empty('lic', loc, parent, rot); H = W*1500/1100; o = paper('licence', (1100,1500), dr, W, H, (0,0,.004), 0, e, .0015 if frame else .010, .8)
    if frame:
        m = veneer('rosewood_veneer1', .5, None, .5, .95, .9, .3); t = .026*rs
        for s, l in (((W+2*t,t,.022),(0,H/2+t/2,.006)),((W+2*t,t,.022),(0,-H/2-t/2,.006)),((t,H,.022),(-W/2-t/2,0,.006)),((t,H,.022),(W/2+t/2,0,.006))): box('lf', s, l, m, e, .004, seg=3)
        for s, l in (((W,.003,.006),(0,H/2-.0015,.012)),((W,.003,.006),(0,-H/2+.0015,.012)),((.003,H,.006),(-W/2+.0015,0,.012)),((.003,H,.006),(W/2-.0015,0,.012))): box('lb', s, l, brass(), e, .001)
        def gl():
            n = N('pg'); n.n.remove(n.b); t_ = n.add('BsdfTransparent'); g = n.add('BsdfGlossy'); sm = n.ramp(n.noise(8, 7, .75), .48, .74); n.set(g.inputs['Roughness'], n.math('ADD', .03, n.math('MULTIPLY', sm, .3))); df = n.add('BsdfDiffuse'); df.inputs[0].default_value = srgb('#b5aa98'); a = n.add('MixShader'); fr = n.add('Fresnel'); n.set(a.inputs[0], fr.outputs[0]); n.l.new(t_.outputs[0], a.inputs[1]); n.l.new(g.outputs[0], a.inputs[2]); b = n.add('MixShader'); n.set(b.inputs[0], n.math('MULTIPLY', sm, .10)); n.l.new(a.outputs[0], b.inputs[1]); n.l.new(df.outputs[0], b.inputs[2]); n.l.new(b.outputs[0], n.out.inputs[0]); return n.m
        g = mesh('pg', [(-W/2,-H/2,.0125),(W/2,-H/2,.0125),(W/2,H/2,.0125),(-W/2,H/2,.0125)], [(0,1,2,3)], pmat(('pgl',), gl), e, False); g.visible_shadow = False
    return e
# ------------------------------------------------------------------ chiller
def chiller(loc, parent=None, w=.66, h=2.0, d=.66, n=2, seed=0, on=True, stock=True, wet=1.0):
    """upright beer chiller: steel body, lit inside, glass doors with sweat and finger marks"""
    e = empty('chl', loc, parent); T = w*n; bd = steel_(.32, '#aeb2b6', .8, .5); dk = paintm('#17191c', wear=.35, size=.5, rough=.35); dk = pbrm('fabric_leather_01', .5, '#2b2d31', .9, .25, .002); white = simple('#dfe6ea', .4)
    for s, l, m in (((T+.06,d,.16),(0,d/2,.08),dk),((T+.06,d,.22),(0,d/2,h-.11),dk),((.03,d,h),(-T/2-.015,d/2,h/2),bd),((.03,d,h),(T/2+.015,d/2,h/2),bd),((T,.03,h),(0,d-.015,h/2),white)): box('cb', s, l, m, e, .006)
    for i in range(14): box('vn', (T*.86,.004,.005), (0,-.003,.03+.008*i), simple('#050506', .6), e, 0)
    zs = np.linspace(.20, h-.62, 5)
    for i in range(n):
        x = -T/2+w*(i+.5); [box('wl', (.012,.012,h-.42), (x+s*(w/2-.03),.06,h/2-.03), quiet(emis('#e9f4ff', 9 if on else 0)), e, .003) for s in (-1,1)]
        for j, z in enumerate(zs):
            [cyl('wr', (x-w/2+.03,.09+.055*k,z-.004), (x+w/2-.03,.09+.055*k,z-.004), .0028, steel_(.25), e, 6, 0) for k in range(9)]; stock and row(x-w/2+.045, x+w/2-.03, .135, z, (['beer'],['beer','gin'],['beer'],['wine','beer'],['beer'])[(j+i) % 5], e, seed*31+i*7+j, 3)
        fr = steel_(.3, '#8d9196', .9, .6); z0, z1 = .17, h-.23
        for s, l in (((w-.008,.035,.045),(x,-.018,z0+.022)),((w-.008,.035,.045),(x,-.018,z1-.022)),((.045,.035,z1-z0),(x-w/2+.026,-.018,(z0+z1)/2)),((.045,.035,z1-z0),(x+w/2-.026,-.018,(z0+z1)/2))): box('fr', s, l, fr, e, .005)
        hx = x+(w/2-.055)*(1 if i % 2 == 0 else -1); tube('hd', [(hx,-.036,.85),(hx,-.075,.88),(hx,-.075,1.32),(hx,-.036,1.35)], .010, steel_(.2, dents=.1), e)
        def gl():
            n_ = N('cg'); n_.n.remove(n_.b); o = n_.coord('Object'); s = n_.add('SeparateXYZ'); n_.l.new(o, s.inputs[0]); fogm = n_.math('MULTIPLY', n_.ramp(n_.math('ADD', n_.noise(3.2, 7, .72), n_.math('MULTIPLY', s.outputs[2], -.13)), .36, .62), .34*wet); vo = n_.add('TexVoronoi'); vo.inputs['Scale'].default_value = 120; drp = n_.ramp(vo.outputs['Distance'], .16, .24, (1,1,1,1), (0,0,0,1)); run = n_.ramp(n_.noise(1, 5, .6, n_.coord('Object', (46,46,1.1))), .62, .67); tr = n_.add('BsdfTransparent'); df = n_.add('BsdfDiffuse'); df.inputs[0].default_value = srgb('#dfe9ee'); tl = n_.add('BsdfTranslucent'); tl.inputs[0].default_value = srgb('#dfe9ee'); ad = n_.add('MixShader'); n_.l.new(df.outputs[0], ad.inputs[1]); n_.l.new(tl.outputs[0], ad.inputs[2]); gs = n_.add('BsdfGlossy'); n_.set(gs.inputs['Roughness'], n_.math('ADD', .03, n_.math('MULTIPLY', n_.ramp(n_.noise(14, 6, .7), .5, .7), .25))); k = n_.math('MULTIPLY', n_.math('MULTIPLY', drp, .5), n_.ramp(n_.noise(5, 4), .45, .6)); m = n_.add('MixShader'); n_.set(m.inputs[0], n_.math('MULTIPLY', n_.math('MAXIMUM', fogm, n_.math('MULTIPLY', k, wet)), n_.math('SUBTRACT', 1, n_.math('MULTIPLY', run, .85)))); n_.l.new(tr.outputs[0], m.inputs[1]); n_.l.new(ad.outputs[0], m.inputs[2]); fr_ = n_.add('Fresnel'); m2 = n_.add('MixShader'); n_.l.new(fr_.outputs[0], m2.inputs[0]); n_.l.new(m.outputs[0], m2.inputs[1]); n_.l.new(gs.outputs[0], m2.inputs[2]); n_.l.new(m2.outputs[0], n_.out.inputs[0]); return n_.m
        g = mesh('cgl', [(x-w/2+.045,-.02,z0+.04),(x+w/2-.045,-.02,z0+.04),(x+w/2-.045,-.02,z1-.04),(x-w/2+.045,-.02,z1-.04)], [(0,1,2,3)], pmat(('cgl', wet), gl), e, False); g.visible_shadow = False
        l = light('AREA', (0,0,0), 9 if on else 0, '#e4f1ff', .5); l.parent = e; l.location = (x,.05,h-.30); l.rotation_euler = (.25,0,0); l.visible_camera = False; l.visible_glossy = False
    def dr(D_, Fn, im): D_.rectangle((0,0,1400,230), fill='#0e3a66'); D_.text((700,122), 'थंडगार', font=Fn(150), fill='#e8f5ff', anchor='mm')
    o = poster('chl_t', (1400,230), dr, T*.9, .15, (0,-.006,h-.11), parent=e, dirt=.35, emit=.9 if on else 0); return e
# ------------------------------------------------------------------ shop
KR = (['konkan','deccan','black'],['brandy','rum','deccan'],['vodka','gin','vodka'],['wine','wine','brandy'],['rum','konkan','black'],['deccan','gin','konkan'])
def shelves(x0, x1, y, zs, parent=None, seed=0, stock=1.0, led=True, deep=2, lit=10):
    """wall unit: veneer carcass, glass-fronted nothing, LED strip under each shelf, one strip flickers out"""
    m = veneer(); n = max(1, round((x1-x0)/.86)); bw = (x1-x0)/n; H0, H1 = zs[0], zs[-1]+.40; box('bk', (x1-x0,.018,H1-H0+.03), ((x0+x1)/2,y+.30,(H0+H1)/2), veneer('walnut_veneer', 1.3, None, .5, .8, .2), parent, 0)
    for i in range(n+1): box('up', (.024,.30,H1-H0+.03), (x0+bw*i,y+.15,(H0+H1)/2), m, parent, .002)
    box('tp', (x1-x0+.06,.34,.03), ((x0+x1)/2,y+.14,H1+.02), m, parent, .003); q = R(seed)
    for j, z in enumerate(zs):
        box('sh', (x1-x0,.30,.022), ((x0+x1)/2,y+.15,z-.011), m, parent, .002); box('br', (x1-x0,.004,.026), ((x0+x1)/2,y-.003,z-.010), brass(.3), parent, .001)
        for i in range(n):
            xa, xb = x0+bw*i+.02, x0+bw*(i+1)-.02
            if led and not (i == n-1 and j == len(zs)-1): box('ld', (xb-xa,.008,.005), ((xa+xb)/2,y+.27,z+.372), quiet(emis('#ffd9a2', 7)), parent, .001)
            if q.uniform() < stock: row(xa, xb-(.16 if q.uniform() < .18 else 0), y+.075, z, KR[(i+2*j+seed) % 6], parent, seed*97+i*11+j, deep)
        if lit: l = light('AREA', (0,0,0), lit, '#ffd2a0', .25); l.data.shape = 'RECTANGLE'; l.data.size = x1-x0; l.data.size_y = .10; l.parent = parent; l.location = ((x0+x1)/2,y+.02,z+.36); l.rotation_euler = (-.35,0,0); l.visible_camera = False; l.visible_glossy = False
def crate(p, rz=0, parent=None, s=1.0, n=1): [model('plastic_crate_0%d' % (1+(i % 3)), None, (p[0]+.008*i,p[1],p[2]+.262*s*i), rz+.05*i, s, parent) for i in range(n)]
def carton(p, rz=0, parent=None, txt='GHAT 99', s=(.38,.28,.33)):
    """12-bottle carton: real cardboard scan plus stencil print and tape"""
    e = empty('crt', p, parent, (0,0,rz)); box('cb', s, (0,0,s[2]/2), pbrm('plywood', .55, '#b07f4c', .95, .25, .002, .55, 1.0), e, .005); box('tp', (s[0]+.001,.05,.0012), (0,0,s[2]), simple('#a88452', .25, coat=.5), e, 0); box('tp2', (.0012,.05,.09), (-s[0]/2,0,s[2]-.045), simple('#a88452', .25, coat=.5), e, 0)
    def dr(d, Fn, im): from PIL import ImageFont; f = lambda q: ImageFont.truetype(LS+'LiberationSans-Bold.ttf', q); c = (52,28,16,225); d.text((500,170), txt, font=f(int(min(170, 90000/max(1, f(100).getlength(txt))))), fill=c, anchor='mm'); d.text((500,330), '12 x 750 ml   GLASS', font=f(74), fill=c, anchor='mm'); d.rectangle((30,40,970,420), outline=c, width=10)
    pic(paint('ct_'+txt.replace(' ', ''), (1000,460), dr), s[0]*.72, s[0]*.33, (0,-s[2]*0-s[1]/2-.0008,s[2]*.5), (PI/2,0,0), e, 0, .9); return e
def counter(x0, x1, y, parent=None, h=.98, d=.58, front=True):
    """teak veneer front, steel kick plate dented by shoes, granite top with a chipped edge"""
    L = x1-x0; c = (x0+x1)/2; vm = veneer('teak_veneer', 1.2, '#b98a60', .3, .82, .9)
    if front:
        n = max(2, round(L/.62))
        for i in range(n): box('cp', (L/n-.008,.022,h-.16), (x0+L*(i+.5)/n,y+.011,(h-.16)/2+.12), vm, parent, .003)
        box('cs', (L,d-.06,h-.06), (c,y+d/2+.02,(h-.06)/2), simple('#0d0b09', .9), parent, 0); box('kp', (L,.006,.13), (c,y-.002,.065), steel_(.34, '#b9bbbd', 1.0, 1.0), parent, .002); [cyl('sc', (x0+L*(i+.5)/n,y-.008,.10), (x0+L*(i+.5)/n,y-.004,.10), .006, steel_(.3), parent, 12, .001) for i in range(n)]
    box('gt', (L+.04,d+.0,.036), (c,y+d/2+.02,h-.018), granite(), parent, .002); chip_edge(x0-.02, x1+.02, y-.035, h+.0002, .037, granite(), parent, 3)
def calc(p, rz=0, parent=None):
    e = empty('cal', p, parent, (0,0,rz)); b = paintm('#2a2c30', wear=.15, size=.2, rough=.5); box('b', (.105,.150,.022), (0,0,.011), b, e, .006, seg=3)
    def dr(d, Fn, im): d.rectangle((0,0,800,220), fill='#9aa68c'); d.text((770,120), '300000', font=__import__('PIL.ImageFont', fromlist=['x']).truetype(LS+'LiberationMono-Bold.ttf', 170), fill='#1c221a', anchor='rm')
    pic(paint('lcd', (800,220), dr), .085, .024, (0,.052,.0226), (0,0,0), e, .15, .2); [box('k', (.016,.012,.006), (-.037+.0185*c,.022-.0185*r,.0235), simple(('#d9d6cc','#d9d6cc','#d9d6cc','#55585c','#b8562a')[c], .5), e, .003) for r in range(5) for c in range(5)]; return e
def scanner_mat(p, parent=None): box('mt', (.34,.24,.004), p, pbrm('fabric_leather_01', .3, '#2a2422', .8, .4, .002), parent, .002)
def winesign(w, h, loc, parent=None, lit=1.0):
    """backlit flex box: faded print, dust on the top edge, one dead tube"""
    def dr(d, Fn, im):
        W_, H_ = 2600, int(2600*h/w); d.rectangle((0,0,W_,H_), fill='#6e0f1d'); d.rectangle((0,int(H_*.80),W_,H_), fill='#c99a33'); d.text((W_*.5,H_*.43), 'तरुण वाईन शॉप', font=Fn(H_*.56), fill='#fff1cf', anchor='mm'); d.text((W_*.5,H_*.915), 'किरकोळ विक्री  ·  मेन रोड', font=Fn(H_*.135), fill='#3a0a10', anchor='mm')
    png = paint('winesign', (2600, int(2600*h/w)), dr)
    def f():
        n = N('ws'); t = n.tex(png, n.coord('UV')); o = n.coord('Object'); s = n.add('SeparateXYZ'); n.l.new(o, s.inputs[0]); g = n.noise(1.4, 7, .72); st = n.noise(1, 5, .65, n.coord('Object', (5,5,.4))); c = n.mix(n.math('MULTIPLY', n.ramp(st, .5, .75), .45), t.outputs[0], srgb('#4a4036')); tb = n.math('ADD', .55, n.math('MULTIPLY', n.math('ABSOLUTE', n.math('SINE', n.math('MULTIPLY', s.outputs[0], 4.2))), .6)); dead = n.ramp(s.outputs[0], .70, .78, (1,1,1,1), (.30,.30,.30,1)); n.p(Base_Color=c, Roughness=.45, Emission_Color=c, Emission_Strength=n.math('MULTIPLY', n.math('MULTIPLY', tb, dead), 1.6*lit)); n.bump(n.noise(2.2, 4, .55), .3, .04); return quiet(n.m)
    e = empty('wsg', loc, parent); me = D().meshes.new('ws'); me.from_pydata([(-w/2,0,-h/2),(w/2,0,-h/2),(w/2,0,h/2),(-w/2,0,h/2)], [], [(0,1,2,3)]); me.uv_layers.new().data.foreach_set('uv', [0,0,1,0,1,1,0,1]); me.materials.append(pmat(('wsign', lit), f)); o = link(D().objects.new('ws', me), e); o['uvok'] = 1
    al = steel_(.38, '#8a8c8e', .9, .8)
    for s, l in (((w+.07,.20,.035),(0,.09,h/2+.017)),((w+.07,.20,.035),(0,.09,-h/2-.017)),((.035,.20,h),(-w/2-.017,.09,0)),((.035,.20,h),(w/2+.017,.09,0)),((w,.02,h),(0,.17,0))): box('wf', s, l, al, e, .004)
    return e
def wineshop(o=(0,5.2,0), W=5.2, lit=True, stock=1.0, count=True, name=True, deep=2, chill=True, shut=False):
    """the whole shop behind the street line. local: x across, y inwards, floor at .15"""
    e = empty('wshop', o); D_ = 3.3; z0 = .15; H = 3.3; wl = plaster('painted_plaster_wall', 2.6, '#e2d3b4', .9, 1.05, .30)
    box('fl', (W,D_,.06), (0,D_/2,z0-.03), pbrm('granite_tile_02', 1.3, None, 1, .2, .002, .8, .9), e, 0); mesh('bw', [(-W/2,D_,0),(W/2,D_,0),(W/2,D_,H),(-W/2,D_,H)], [(0,1,2,3)], wl, e, False); [mesh('sw', [(s*W/2,0,0),(s*W/2,D_,0),(s*W/2,D_,H),(s*W/2,0,H)], [(0,1,2,3)], wl, e, False) for s in (-1,1)]; box('ce', (W,D_,.05), (0,D_/2,2.98), plaster('painted_plaster_wall', 3, '#ece8de', .9, 1.2, .25), e, 0)
    [box('pl', (.30,.34,H), (s*(W/2+.08),.02,H/2), pbrm('granite_tile_04', 1.1, '#8a6a58', .5, .2, .003, .7, .8), e, .008) for s in (-1,1)]
    if name: winesign(W-.1, .70, (0,-.20,H-.47), e, 1 if lit else 0)
    if shut: shutter(0, .06, W-.15, 2.55, '#54646e', e); return e
    hs = [1.02+z0+.40*i for i in range(5)][:4]; shelves(-W/2+.06, W/2-(1.46 if chill else .06), D_-.34, hs, e, 1, stock, lit, deep, 9 if lit else 0)
    for i in range(6): x = -W/2+.06+(W-1.52)*(i+.5)/6; box('dr', ((W-1.52)/6-.008,.022,.86), (x,D_-.36,z0+.45), veneer('walnut_veneer', 1.1, None, .5, .9, .8), e, .003); tube('dh', [(x+.20,-.014+D_-.36,z0+.60),(x+.20,-.04+D_-.36,z0+.62),(x+.20,-.04+D_-.36,z0+.74),(x+.20,-.014+D_-.36,z0+.76)], .005, brass(), e)
    if chill: chiller((W/2-.72,D_-.72,z0), e, .64, 2.05, .66, 2, 3, lit, stock > 0)
    side = empty('sd', (-W/2+.03,1.0,0), e, (0,0,PI/2)); shelves(.0, 1.85, -.0-.33, hs, side, 4, stock, lit, deep, 7 if lit else 0) if 0 else None
    if count: c = empty('ct', (0,0,z0), e); counter(-W/2+.18, W/2-.95, .42, c)
    for x in (-1.3,.9): box('tb', (1.15,.05,.04), (x,1.6,2.92), quiet(emis('#fff0d8', 20 if lit else 0)), e, .01)
    if lit: a = light('AREA', (0,0,0), 62, '#ffe6c4', 2.4); a.parent = e; a.location = (-.2,1.5,2.88); a.rotation_euler = (0,0,0); a.visible_camera = a.visible_glossy = False
    return e
def street2(mood='eve', wet=.45, **kw):
    """bazaar street with the wine shop in the middle plot"""
    lit = mood != 'sun'; ground(wet); L = {(0,0),(1,1),(0,2),(0,1)} if lit else (); B = building
    b = B(-2.75, 5.5, 3, WALLS['c'](), 5, ground=(), lit=L, balcony=True) ; [D().objects.remove(o, do_unlink=True) for o in list(b.children_recursive) if o.name.startswith('bk')]; wineshop((0,5.2,0), 5.2, lit=lit, **kw)
    B(2.85, 5.4, 2, WALLS['y'](), 2, ground=(('open','किराणा भंडार','#0f4f8a','#ffe9a8','सर्व प्रकारचे मसाले'),('#5c6b4a','स्टेशनरी','#e9e2d0','#1c3f77','')), lit=L); B(-8.3, 5.5, 2, WALLS['b'](), 3, ground=(('#4d7d8c','श्री मेडिकल','#f3f3ee','#c01c1c','२४ तास सेवा'),('open','चहा · नाश्ता','#f0c22c','#7a1414','')), lit=L, balcony=True)
    for i, (x, w_, f, c) in enumerate(((8.3,6,3,'w'),(14.4,5,2,'g'),(19.4,7,3,'r'),(-14.4,6,3,'p'),(-20.4,6,2,'y'),(-26.4,6,3,'g'))): B(x, w_, f, WALLS[c](), 10+i, ground=(('#7a6a55','हॉटेल','#a01818','#fff0c0',''),('open' if i % 2 else '#54646e','ज्वेलर्स','#1b3f2a','#ffe08a','')), lit=L)
    for x in (-5.4, 7.2, 20): epole(x, 2.75)
    for a, b_ in ((-20,-5.4),(-5.4,7.2),(7.2,20)): wires(a, b_, 2.75, 6.7, 7, int(abs(a)*3) % 50)
    model('utility_box_01', None, (5.9,4.4,.14), 0); crate((-2.15,4.55,.14), .2, None, 1.0, 3); carton((2.35,4.75,.14), .15); carton((2.30,4.78,.47), -.1, None, 'OLD DECCAN'); model('metal_trash_can', 'metal_trash_can_rust', (3.1,3.3,.14), 0, 1); model('trashbag', None, (3.5,3.2,.14), .4)
    if mood == 'eve': eve(); area((0,3.4,2.5), 30, '#ffcf96', 2.4, (0,2.0,0)); area((-3.5,1.0,5.2), 30, '#ffb066', .5, (-1,5,3)); area((4.5,1.0,5.2), 30, '#ffb066', .5, (2,5,3)); area((-4,-3,3), 20, '#7fa4ff', 1.5, (0,5,1))
    if mood == 'sun': sunny()
    if mood == 'rain': storm()
def eve(k=.24): hdri('dusk1', 60, k, (8,250), .0)
def sunny(e=8.5, sun=(30,222), k=1.25, col='#ffcf98'): return hdri('gold', 150, k, sun, e, col, .6)
def storm(k=.24): hdri('storm', 40, k, (50,200), 0)
# ------------------------------------------------------------------ inside, at the counter
CT = (0, 0, .98)           # top of the counter in the inside set
def inside(stock=1.0, lit=True, key=6, back=True, chill=True, deep=2):
    """counter seen from the customer's side, shelves 1.9 m behind it"""
    wl = plaster('painted_plaster_wall', 2.6, '#d9c8a6', .9, 1.0, .45); mesh('bw', [(-3,2.6,0),(3,2.6,0),(3,2.6,3.1),(-3,2.6,3.1)], [(0,1,2,3)], wl, None, False); mesh('fl', [(-3,-2,0),(3,-2,0),(3,2.6,0),(-3,2.6,0)], [(0,1,2,3)], pbrm('granite_tile_02', 1.3, None, 1, .2, .002, .8, .9), None, False)
    w_ = D().worlds.new('w'); C.scene.world = w_; w_.use_nodes = True; bg = next(x for x in w_.node_tree.nodes if x.type == 'BACKGROUND'); bg.inputs[0].default_value = srgb('#4a4038'); bg.inputs[1].default_value = .10 if lit else .05
    mesh('ce', [(-3,-.9,2.95),(3,-.9,2.95),(3,2.6,2.95),(-3,2.6,2.95)], [(0,1,2,3)], plaster('painted_plaster_wall', 3, '#e6dcc6', .9, 1.1, .5), None, False); [box('tb', (1.15,.05,.035), (x,1.25,2.92), quiet(emis('#ffe9c8', 16 if lit else 0)), None, .01) for x in (-.9,.75)]; area((-.1,1.25,2.85), 26 if lit else 2, '#ffe2b8', 1.6, (0,1.6,0))
    if back: shelves(-1.75, .95 if chill else 1.75, 2.24, [.80,1.20,1.60,2.00,2.40], None, 2, stock, lit, deep, 8 if lit else 0)
    if chill: chiller((1.60,1.90,0), None, .62, 2.05, .66, 2, 5, lit, stock > 0)
    counter(-1.6, 1.6, -.29)
    area((-.9,-.9,2.3), key*3.2, '#ffe0b8', .55, CT); area((.9,.7,2.2), key*1.5, '#cfe0ff', .8, CT); area((.1,-1.6,1.5), key*.6, '#fff0de', 1.2, CT)

# ------------------------------------------------------------------ things lying on the counter
def billbook(p, rz=0, parent=None):
    def dr(d, Fn, im):
        d.rectangle((0,0,1000,1400), fill='#f1e6c8'); d.text((500,110), 'तरुण वाईन शॉप', font=Fn(104), fill='#8a1420', anchor='mm'); d.text((500,200), 'रोख पावती', font=Fn(60,'Anek-700.ttf'), fill='#8a1420', anchor='mm'); [d.line((60,y,940,y), fill='#8fa6c4', width=3) for y in range(290,1330,80)]; [d.line((x,270,x,1330), fill='#c46a6a', width=3) for x in (150,640,780)]; q = R(4)
        for i in range(8): y = 345+i*80; d.line([(175+k*9,y-14+q.normal(0,9)) for k in range(int(q.integers(22,46)))], fill='#1b2f7a', width=5); d.line([(800+k*11,y-14+q.normal(0,8)) for k in range(9)], fill='#1b2f7a', width=5)
    e = empty('bb', p, parent, (0,0,rz)); q = R(2)
    for i in range(9): box('pg', (.148+q.normal(0,.0006),.208+q.normal(0,.0006),.0011), (q.normal(0,.0007),q.normal(0,.0007),.0016+.0013*i), simple(('#eadfc2','#f0cfd0','#e9dfc4')[i % 3], .9), e, .0003)
    paper('billb', (1000,1400), dr, .148, .208, (0,0,.0135), 0, e, .006, .85); box('bt', (.149,.022,.014), (0,.094,.0072), pbrm('fabric_leather_01', .2, '#6a1420', .9, .4, .001), e, .002); return e
def pen(p, rz=0, parent=None, c='#1b3f8f'): e = empty('pen', p, parent, (0,0,rz)); cyl('pb', (0,-.06,.005), (0,.045,.005), .0045, simple(c, .25, coat=.6), e, 16, .0006); cyl('pt', (0,-.072,.005), (0,-.06,.005), .0012, steel_(.2), e, 12, 0, .0042); cyl('pc', (0,.045,.005), (0,.07,.005), .0049, simple(c, .25, coat=.6), e, 16, .001); box('cl', (.003,.034,.0012), (0,.052,.0108), steel_(.2), e, .0004); return e
def bell(p, parent=None): revolve('bell', [(.001,.040),(.012,.039),(.028,.030),(.036,.016),(.038,.009),(.036,.009)], brass(.18), parent, 64, p, axis='Z'); revolve('bb', [(.001,0),(.041,0),(.043,.004),(.041,.008),(.001,.008)], simple('#15130f', .4), parent, 64, p, axis='Z'); cyl('bn', (p[0],p[1],p[2]+.039), (p[0],p[1],p[2]+.048), .004, steel_(.2), parent, 16, .001)
def wrings(o, parent=None, n=5, seed=3):
    """dried glass rings on the stone"""
    def f(): n_ = N('ring'); n_.n.remove(n_.b); t = n_.add('BsdfTransparent'); d = n_.add('BsdfDiffuse'); d.inputs[0].default_value = srgb('#8d8474'); m = n_.add('MixShader'); n_.set(m.inputs[0], n_.math('MULTIPLY', n_.ramp(n_.noise(70, 5, .7), .40, .62), .42)); n_.l.new(t.outputs[0], m.inputs[1]); n_.l.new(d.outputs[0], m.inputs[2]); n_.l.new(m.outputs[0], n_.out.inputs[0]); return n_.m
    q = R(seed)
    for i in range(n): x, y = o[0]+q.uniform(-.55,.55), o[1]+q.uniform(-.14,.06); r = q.uniform(.030,.040); z = revolve('rg', [(r,0),(r+q.uniform(.0015,.003),0)], pmat(('ring',), f), parent, 64, (x,y,o[2]+.0006+.0001*i), axis='Z'); z.visible_shadow = False
def coins(p, n=9, parent=None, seed=1):
    q = R(seed)
    for i in range(n): r = q.choice([.0125,.0135,.0115]); revolve('cn', [(.0002,.0014),(r*.86,.0014),(r*.9,.0018),(r,.0016),(r,.0002),(.0002,.0002)], steel_(.3, ('#b9bab8','#b8954e')[i % 2], 1.0, .6), parent, 40, (p[0]+q.normal(0,.035), p[1]+q.normal(0,.022), p[2]+.0004), (0,0,0), 'Z')
def desk(c, parent=None):
    """usual mess by the till"""
    billbook(at((-.52,-.13,0), c), .22, parent); pen(at((-.40,-.16,0), c), -.6, parent); calc(at((.50,-.15,0), c), -.25, parent); bell(at((.70,-.06,0), c), parent); coins(at((.36,-.20,0), c), 7, parent); wrings(at((0,-.08,0), c), parent); bottle('konkan', at((-.74,.02,0), c), .3, parent, True); bottle('gin', at((-.66,.10,0), c), -.2, parent, True)
