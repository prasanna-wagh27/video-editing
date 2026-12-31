"""Hero props of the HD reel: desk, note bundles, solid 3D numbers, printed papers, boards, phone, pump, book, office cabin, low-bed, dust."""
from sets_hd import *
from sets_hd import _rr, _hm, _smp, _low
TZ = .78; UIH = _H_ = HD+'/../ui'; GRN_, RED_, GLD_, TEA_ = '#0a7a45', '#c4161f', '#e29a12', '#0a6d75'
def ui(n): return f'{HD}/../ui/{n}.png'
def enamel(col, rough=.22, metal=0, name='enm', wear=.25): return hd_paint(col, .06, rough, name+col, wear=wear, top=99)
def metalgold(): 
    def f(): n = N('gold3'); m = n.noise(9, 5, .6); n.p(Base_Color=n.mix(m, srgb('#ffb52a'), srgb('#e08a10')), Metallic=1.0, Roughness=n.math('ADD', .18, n.math('MULTIPLY', m, .12))); n.bump(n.noise(160, 3), .05, .001); return n.m
    return mat('gold3', f)
def brass(): 
    def f(): n = N('brass'); m = n.noise(14, 6, .7); n.p(Base_Color=n.mix(m, srgb('#d9a540'), srgb('#8f6420')), Metallic=1.0, Roughness=n.math('ADD', .20, n.math('MULTIPLY', m, .22))); n.bump(n.noise(220, 3, .6, n.coord('Object', (1,1,30))), .15, .001); return n.m
    return mat('brasshd', f)
def pmat(name, rough=.75, spec=.3, alpha=False, wear=.0, coat=0, sss=0):
    """printed picture: paper fibre, slight stains; alpha=True for stamps and stickers"""
    def f():
        n = N('pr_'+name); t = n.add('TexImage'); t.image = D().images.load(ui(name), check_existing=True); t.interpolation = 'Cubic'; n.set(t.inputs[0], n.coord('UV')); c = t.outputs[0]; v = n.coord('Object')
        if wear: g = n.noise(6, 7, .7, v); c = n.mix(n.math('MULTIPLY', n.ramp(g, .52, .78), wear), c, srgb('#8a6a4c'))
        n.p(Base_Color=c, Roughness=rough, Specular_IOR_Level=spec, Coat_Weight=coat, Coat_Roughness=.08); n.bump(n.math('ADD', n.noise(420, 3, .6, v), n.math('MULTIPLY', n.noise(9, 3, .5, v), 1.5)), .12, .001)
        if alpha: ink = n.noise(38, 6, .8, v); n.p(Alpha=n.math('MULTIPLY', t.outputs[1], n.ramp(ink, .30, .42) if alpha == 2 else 1.0))
        return n.m
    return mat(('prt', name, rough, alpha, wear, coat), f)
def sheet(name, w, h=None, loc=(0,0,0), rot=(0,0,0), parent=None, curl=.0, seed=0, m=None, n=28, th=.0006, **k):
    """a real sheet with thickness, wave and lifted corners"""
    from PIL import Image
    if h is None: W, H = Image.open(ui(name)).size; h = w*H/W
    u, v = np.meshgrid(np.linspace(0,1,n), np.linspace(0,1,n)); X, Y = (u-.5)*w, (v-.5)*h; r = np.random.default_rng(seed); a, b, c = r.uniform(0,6,3); Z = curl*(.10*np.sin(u*5+a)*np.sin(v*4+b)+.55*np.clip(u*1.0+v*.6-1.05,0,1)**2+.35*np.clip((1-u)+(1-v)*.5-1.1,0,1)**2)*w; i = np.arange(n*n).reshape(n,n); F_ = np.c_[i[:-1,:-1].ravel(), i[:-1,1:].ravel(), i[1:,1:].ravel(), i[1:,:-1].ravel()]; o = gridmesh('sh_'+name, np.c_[X.ravel(), Y.ravel(), Z.ravel()], F_, m or pmat(name, **k)); uv = o.data.uv_layers.new(name='UVMap'); q = F_.ravel(); uv.data.foreach_set('uv', np.c_[u.ravel()[q], v.ravel()[q]].ravel()); o.parent = parent; o.location = loc; o.rotation_euler = rot
    if th: s = o.modifiers.new('s', 'SOLIDIFY'); s.thickness = th; s.offset = -1; o.data.materials.append(simple('#efe8d6', .85, name='pback', bump=.2)); s.material_offset = 1; s.material_offset_rim = 1
    return o
# ---------- solid letters: shaped by HarfBuzz, merged outlines, extruded and bevelled
_G = {}
def outline(txt, wght=800):
    if (txt, wght) in _G: return _G[txt, wght]
    import uharfbuzz as hb, pathops; from fontTools.ttLib import TTFont; from fontTools.varLib.instancer import instantiateVariableFont
    f = f'{HD}/Anek-{wght}.ttf'
    if not os.path.exists(f): t = TTFont(f'{HD}/../ui/AnekDevanagari.ttf'); ax = {a.axisTag: a.defaultValue for a in t['fvar'].axes}; ax['wght'] = wght; instantiateVariableFont(t, ax).save(f)
    t = TTFont(f); gs = t.getGlyphSet(); go = t.getGlyphOrder(); blob = hb.Blob.from_file_path(f); fo = hb.Font(hb.Face(blob)); bf = hb.Buffer(); bf.add_str(txt); bf.guess_segment_properties(); hb.shape(fo, bf); up = t['head'].unitsPerEm; P = pathops.Path(); x = 0
    from fontTools.pens.transformPen import TransformPen
    for i, p in zip(bf.glyph_infos, bf.glyph_positions): gs[go[i.codepoint]].draw(TransformPen(P.getPen(glyphSet=gs), (1,0,0,1,x+p.x_offset,p.y_offset))); x += p.x_advance
    P.simplify(fix_winding=True); P.convertConicsToQuads(); out = []; cur = []
    for op, pts in P.segments:
        if op == 'moveTo': cur = [('M', pts[0])]
        elif op == 'lineTo': cur.append(('L', pts[0]))
        elif op == 'qCurveTo':
            ps = list(pts); last = cur[-1][1] if cur[-1][0] != 'C' else cur[-1][3]
            for k in range(len(ps)-1): q = ps[k]; e = ps[k+1] if k == len(ps)-2 else ((ps[k][0]+ps[k+1][0])/2, (ps[k][1]+ps[k+1][1])/2); cur.append(('C', (last[0]+2/3*(q[0]-last[0]), last[1]+2/3*(q[1]-last[1])), (e[0]+2/3*(q[0]-e[0]), e[1]+2/3*(q[1]-e[1])), e)); last = e
        elif op == 'curveTo': cur.append(('C', *pts))
        elif op in ('closePath','endPath'): out.append(cur)
    _G[txt, wght] = (out, x/up, up); return _G[txt, wght]
def text3d(txt, size, m, loc=(0,0,0), rot=(PI/2,0,0), parent=None, depth=.10, bevel=.018, wght=800, face=None):
    """size = height of the digits; stands on its base line, front face towards -y"""
    cs, W, up = outline(txt, wght); k = size/(.62*up); cu = D().curves.new('t3', 'CURVE'); cu.dimensions = '2D'; cu.fill_mode = 'BOTH'; cu.extrude = size*depth; cu.bevel_depth = size*bevel; cu.bevel_resolution = 4; cu.offset = -size*bevel*.6; cu.resolution_u = 10; xs = []
    for c in cs:
        pts = []
        for s in c:
            if s[0] in 'ML': pts.append([s[1], None, None]); 
            else: pts[-1][2] = s[1]; pts.append([s[3], s[2], None])
        if len(pts) > 1 and abs(pts[0][0][0]-pts[-1][0][0])+abs(pts[0][0][1]-pts[-1][0][1]) < .5: pts[0][1] = pts[-1][1]; pts.pop()
        sp = cu.splines.new('BEZIER'); sp.use_cyclic_u = True; sp.bezier_points.add(len(pts)-1); n = len(pts)
        for i, (p, h0, h1) in enumerate(pts):
            b = sp.bezier_points[i]; b.handle_left_type = b.handle_right_type = 'FREE'; P0, P1 = pts[i-1][0], pts[(i+1) % n][0]; h0 = h0 or (p[0]+(P0[0]-p[0])/3, p[1]+(P0[1]-p[1])/3); h1 = h1 or (p[0]+(P1[0]-p[0])/3, p[1]+(P1[1]-p[1])/3); b.co = (p[0]*k,p[1]*k,0); b.handle_left = (h0[0]*k,h0[1]*k,0); b.handle_right = (h1[0]*k,h1[1]*k,0); xs.append(p[0]*k)
    cx = (min(xs)+max(xs))/2
    for sp in cu.splines:
        for b in sp.bezier_points: b.handle_left.x -= cx; b.handle_right.x -= cx; b.co.x -= cx
    cu.materials.append(m); o = link(D().objects.new('t3_'+txt, cu), parent); o.location = loc; o.rotation_euler = rot; o['w'] = max(xs)-min(xs); return o
def num(txt, loc, size, col, t=None, rot=0, parent=None, sub=None, subcol='#ffffff', depth=.16, fit=.62):
    """a heavy enamelled amount standing on a steel foot; pops up at time t"""
    cs, W_, up = outline(txt); size = min(size, fit/(W_/.62+.45)); g = empty('num', loc, parent, (0,0,rot)); m = enamel('#f5a80c' if col == GLD_ else col, .18, name='num'); b = size*(.46 if sub else .12); o = text3d(txt, size, m, (0,0,b), parent=g, depth=depth); w = o['w']; ft = lofted_base('nb', w+size*.45, size*.66, b, hd_steel('#5a6066', .28, .95, .05, 'nbs', shine=1), g)
    if sub: label(sub, size*.36, (0,-size*.332,b*.47), (PI/2,0,0), subcol, g)
    if t is not None: spring(g, t)
    g['w'] = w; return g
def lofted_base(name, w, d, h, m, parent): return loft(name, [(0, _rr(w, d, d*.30)), (h*.75, _rr(w, d, d*.30)), (h, _rr(w-h*.7, d-h*.7, d*.24))], m, parent)
def spring(o, t, d=9):
    """scale pop with a soft overshoot"""
    s0 = tuple(o.scale); f = FT_(t); o.scale = (.0001,)*3; o.keyframe_insert('scale', frame=f-1)
    for k in range(0, d+7): u = k/d; v = 1-math.exp(-5.2*u)*math.cos(u*6.2); v = max(.0001, v); o.scale = tuple(a*v for a in s0); o.keyframe_insert('scale', frame=f+k)
    o.scale = s0; o.keyframe_insert('scale', frame=f+d+8); linear(o)
TT = [0]
def FT_(t): return (t-TT[0])*30+1
# ---------- money
def _note(): return pmat('note', .62, .35)
def bundle_hd(s=1.0, seed=0):
    """100 notes with a paper band: 16 loose layers, bowed a little, no perfect edges"""
    k = ('bun', seed % 4)
    if not D().meshes.get('bun%d' % (seed % 4)):
        r = np.random.default_rng(seed % 4+11); L, W_, H_ = .157, .073, .0145; n = 22; V = []; F_ = []; UV = []; MI = []; xs = np.linspace(-L/2, L/2, 15)
        for i in range(n):
            z0, z1 = H_*i/n, H_*(i+.90)/n; dx, dy = r.normal(0,.00055,2); a = r.normal(0,.004); bow = lambda x: .0011*math.cos(x/L*PI)*(i/n)+(.0014*abs(x/L*2)**3)*(i/n-.3); base = len(V)
            for x in xs:
                for y, z in ((-W_/2,z0),(W_/2,z0),(W_/2,z1),(-W_/2,z1)): V.append((x+dx-a*y, y+dy+a*x, z+bow(x)))
            for j in range(14):
                b0 = base+j*4
                for q in range(4): F_.append((b0+q, b0+4+q, b0+4+(q+1) % 4, b0+(q+1) % 4)); u0, u1 = j/14, (j+1)/14; UV += [(u0,1),(u1,1),(u1,0),(u0,0)] if q == 2 else [(u0,.0),(u1,.0),(u1,.03),(u0,.03)]; MI.append(0 if q == 2 else 1)
            F_ += [tuple(base+q for q in (0,1,2,3)), tuple(base+56+q for q in (3,2,1,0))]; UV += [(0,0)]*8; MI += [1,1]
        me = D().meshes.new('bun%d' % (seed % 4)); me.from_pydata(V, [], F_); me.materials.append(_note()); me.materials.append(simple('#d6cfe6', .85, name='nedge')); me.materials.append(simple('#f4efe0', .8, name='nband')); uv = me.uv_layers.new(name='UVMap'); uv.data.foreach_set('uv', np.array(UV).ravel()); me.polygons.foreach_set('material_index', MI)
        import bmesh; bm = bmesh.new(); bm.from_mesh(me); g = bmesh.ops.create_cube(bm, size=1); [setattr(v, 'co', Vector((v.co.x*.034+.002, v.co.y*(W_+.0016), v.co.z*(H_+.0022)+H_/2+.0005))) for v in g['verts']]; fs = {f for v in g['verts'] for f in v.link_faces}; [setattr(f, 'material_index', 2) for f in fs]; bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
    o = link(D().objects.new('bundle', D().meshes['bun%d' % (seed % 4)])); o.scale = (s,)*3; return o
BH = .0166
def money_hd(n, cols=2, x=0, y=0, s=1.7, z=TZ, seed=0, gx=.166, rows=1, gy=.080, parent=None):
    """n bundles in rows x cols heaps, bottom layer first"""
    r = np.random.default_rng(seed); B = []; k = cols*rows
    for i in range(n): c, l = i % k, i//k; o = bundle_hd(s, i*7+seed); o.parent = parent; o.location = (x+((c % cols)-(cols-1)/2)*gx*s+r.normal(0,.0016)*s, y+((c//cols)-(rows-1)/2)*gy*s+r.normal(0,.0014)*s, z+l*BH*s); o.rotation_euler = (0,0,r.normal(0,.022)+(PI if r.random() < .4 else 0)); B.append(o)
    return B
def fall(o, t, h=.5, d=.18, bounce=True):
    """drop from h, land at t with a tiny settle"""
    L = Vector(o.location); f = FT_(t); s0 = tuple(o.scale)
    for ff, v in ((f-d*30-1, .0001), (f-d*30, 1)): o.scale = tuple(a*v for a in s0); o.keyframe_insert('scale', frame=ff)
    for q in range(7): u = q/6; o.location = L+Vector((0,0,h*(1-u*u))); o.keyframe_insert('location', frame=f-d*30*(1-u))
    if bounce:
        for k, v in ((1.5,.035),(3,0),(4,.008),(5,0)): o.location = L+Vector((0,0,h*v)); o.keyframe_insert('location', frame=f+k)
    linear(o)
def throw(o, t, to, d=.38, arc_=.25, spin=.6):
    L = Vector(o.location); R = Vector(o.rotation_euler); f = FT_(t)
    for q in range(11): u = q/10; e = u*u*(3-2*u); o.location = L+Vector(to)*e+Vector((0,0,arc_*4*u*(1-u))); o.rotation_euler = R+Vector((spin*.4*e,spin*.5*e,spin*e)); o.keyframe_insert('location', frame=f+d*30*u); o.keyframe_insert('rotation_euler', frame=f+d*30*u)
    linear(o)
def loose_note(s=1.0, seed=0):
    r = np.random.default_rng(seed); o = sheet('note', .157*s, .073*s, curl=.0, m=_note(), n=14, th=.0002); me = o.data; v = np.empty(len(me.vertices)*3); me.vertices.foreach_get('co', v); v = v.reshape(-1,3); a, b = r.uniform(2,5), r.uniform(0,6); v[:,2] = (.012*np.sin(v[:,0]/(.157*s)*a+b)+.006*np.sin(v[:,1]/(.073*s)*3+b))*s; me.vertices.foreach_set('co', v.ravel().astype(np.float32)); return o
# ---------- desk in the open, site far behind
def desk_hd(machine=True, w=2.3, d=1.05, back='site', wood='wood_table_worn', dress=True, sun=(228,40), my=8.5):
    sky_hd(u0=.10, sun=sun, power=3.9, size=1.6); ground((0,3), 12, 260, stones_ := 'red_mud_stones') if False else ground((0,5), 14, 240)
    m = pbr(wood, 1.7, (1.9,1.75,1.55), rough=.85, disp=.0025, name='desk'); box('top', (w,d,.052), (0,.02,TZ-.026), m, None, .012, seg=4); [box('ap', (w-.18,.028,.10), (0,.02+s*(d/2-.07),TZ-.10), m, None, .004) for s in (-1,1)]; [box('leg', (.075,.075,TZ-.05), (sx*(w/2-.10),.02+sy*(d/2-.09),(TZ-.05)/2), m, None, .008) for sx in (-1,1) for sy in (-1,1)]
    if back == 'site':
        flyover_hd(26, off=4); scatter(TREES, 14, (-40,40,38,66), 5, (1.1,2.0)); scatter(BUSH, 26, (-26,26,29,44), 6, (.9,1.6)); scatter(STONES, 26, (-9,9,2,14), 3)
        if machine: r = build((1.7,my,0), -2.5, 0, .3, False); reach(r, 6.1, 1.9, -35); return r
def ptext(name, w, loc, rot, parent=None, **k): return sheet(name, w, None, loc, rot, parent, n=2, th=0, **k)
def stamp_hd(name, w, loc, rot, t, parent=None, ink=2):
    """a rubber stamp comes down, leaves its ink and goes"""
    p = sheet(name, w, None, loc, (0,0,rot), parent, n=2, th=0, alpha=ink, rough=.6); f = FT_(t); p.scale = (.0001,)*3; p.keyframe_insert('scale', frame=f-1); p.scale = (1,1,1); p.keyframe_insert('scale', frame=f); linear(p); [setattr(k, 'interpolation', 'CONSTANT') for fc in fcurves(p) for k in fc.keyframe_points]
    from PIL import Image; W, H = Image.open(ui(name)).size; h = w*H/W; g = empty('stp', loc, parent, (0,0,rot)); wd = pbr('wood_table_worn', .25, (1.3,.75,.5), name='stw', disp=.0008, rough=.6); loft('sb', [(.012, _rr(w*1.03, h*1.12, .012)), (.030, _rr(w*1.03, h*1.12, .012)), (.036, _rr(w*1.0, h*1.06, .010))], wd, g); loft('rub', [(.0005, _rr(w*.99, h*1.05, .008)), (.012, _rr(w*.99, h*1.05, .008))], simple('#8f1a1a', .7, name='rubr'), g); revolve('hd', [(.001,.036),(.030,.036),(.020,.055),(.016,.080),(.028,.110),(.031,.128),(.024,.146),(.001,.150)], wd, g, 40, axis='Z')
    for k, x, y, z in ((-9,.55,.12,.42),(-5,.20,.04,.17),(-1,0,0,.012),(0,0,0,0),(2,0,0,0),(5,.12,.03,.14),(10,.70,.15,.45)): g.location = Vector(loc)+Vector((x,y,z)); g.rotation_euler = (0,min(.5, z*.9),rot); g.keyframe_insert('location', frame=f+k); g.keyframe_insert('rotation_euler', frame=f+k)
    for k, v in ((-10,.0001),(-9,1),(10,1),(11,.0001)): g.scale = (v,)*3; g.keyframe_insert('scale', frame=f+k)
    for fc in fcurves(g):
        if fc.data_path == 'scale': [setattr(q, 'interpolation', 'CONSTANT') for q in fc.keyframe_points]
    return p
# ---------- standing things
def calendar_hd(names, loc, s=1.0, rot=0, flips=(), parent=None):
    """desk calendar, 0.40 x 0.46 m, on a steel easel; names = pages from the front, flips = times at which the front page turns over the rings"""
    e = empty('cal', loc, parent, (0,0,rot)); e.scale = (s,)*3; K = hd_steel('#2b3036', .35, .7, .05, 'calk'); w, h = .40, .432; T_ = -.20
    R = empty('ct', (0,0,.02), e, (T_,0,0)); box('bd', (w+.03,.010,h+.055), (0,.010,(h+.055)/2), K, R, .004); box('bk', (w+.03,.010,h+.03), (0,.19,(h+.03)/2-.01), K, empty('cb', (0,0,0), e), .004, rot=(.20,0,0)) if False else None; box('ft', (w+.05,.24,.016), (0,.075,.008), K, e, .005); box('st', (.09,.010,.34), (0,.165,.17), K, e, .003, rot=(.24,0,0)); top = h+.030
    for i in range(len(names)+2 if len(names) == 1 else len(names)+1): o = sheet(names[min(i, len(names)-1)], w, h, (0,.0035*i*.4-.0005,h/2+.012), (PI/2,0,0), R, m=pmat(names[min(i, len(names)-1)], .7), n=2, th=.0005) if i >= len(flips) else None
    for i, t in enumerate(flips):
        g = empty('fl', (0,-.004+.0016*i,top), R); o = sheet(names[i], w, h, (0,0,-h/2-.016), (PI/2,0,0), g, curl=.0, n=24, th=.0005); f = FT_(t); b = o.modifiers.new('b', 'SIMPLE_DEFORM'); b.deform_method = 'BEND'; b.deform_axis = 'X'
        for u in range(11): v = u/10; a = v*v*(3-2*v); g.rotation_euler = (-a*3.35,0,0); b.angle = 1.5*math.sin(v*PI); g.keyframe_insert('rotation_euler', frame=f+u); b.keyframe_insert('angle', frame=f+u)
        linear(g)
    for x in np.linspace(-w*.42, w*.42, 13): tube('rg', [(x+.010*0,-.010,top-.022),(x,-.020,top-.002),(x,-.004,top+.014),(x,.014,top+.004),(x,.018,top-.018)], .0022, CHROME(), R, 4)
    return e
def signboard(name, w, loc, rot=0, leg=1.2, parent=None, post='round', wear=.10):
    """road-works board: printed steel sheet, folded edge, bolts, galvanised posts"""
    from PIL import Image; W, H = Image.open(ui(name)).size; h = w*H/W; e = empty('sb', loc, parent, (0,0,rot)); Z_ = hd_steel('#8d949a', .42, .9, .35, 'galv', top=2.2); z = leg+h/2; loft('pl', [(0, _rr(w+.03, h+.03, .05)), (.018, _rr(w+.03, h+.03, .05)), (.022, _rr(w+.02, h+.02, .045))], Z_, e, loc=(0,.022,z), rot=(PI/2,0,0)); sheet(name, w, h, (0,-.0015,z), (PI/2,0,0), e, m=pmat(name, .38, .4, wear=wear, coat=.25), n=2, th=0)
    if leg: [cyl('po', (s*w*.34,.052,-.3), (s*w*.34,.052,leg+h*.93), .032, Z_, e, 28) for s in (-1,1)]; [cyl('bo', (s*w*.34,-.001,leg+q*h), (s*w*.34,-.010,leg+q*h), .014, CHROME(), e, 6, .003) for s in (-1,1) for q in (.10,.90)]
    return e
def phone_hd(loc, rot, parent=None, h=.38, name='call'):
    from PIL import Image; W, H = Image.open(ui(name)).size; w = h*W/H; e = empty('phn', loc, parent, rot); b = h*.018; loft('bd', [(-h*.020, _rr(w+b*1.2, h+b*1.2, h*.055)), (-h*.017, _rr(w+b*2, h+b*2, h*.06)), (h*.017, _rr(w+b*2, h+b*2, h*.06)), (h*.020, _rr(w+b*1.2, h+b*1.2, h*.055))], hd_steel('#30343a', .22, .9, 0, 'phf'), e, loc=(0,0,h/2), rot=(PI/2,0,0)); s = sheet(name, w*.985, h*.985, (0,-h*.0206,h/2), (PI/2,0,0), e, n=2, th=0, m=None)
    def f(): n = N('scr'); t = n.add('TexImage'); t.image = D().images.load(ui(name), check_existing=True); n.set(t.inputs[0], n.coord('UV')); n.p(Base_Color=(0.01,.01,.01,1), Emission_Color=t.outputs[0], Emission_Strength=1.25, Roughness=.06, Coat_Weight=.6, Coat_Roughness=.02); return n.m
    s.data.materials[0] = mat(('scrhd', name), f); return e
def garland_hd(pts, parent, s=.05, seed=0):
    """marigolds threaded close together"""
    if not D().meshes.get('mari'):
        r = np.random.default_rng(3); V = []; F_ = []; MI = []
        for k in range(150):
            z = 1-2*(k+.5)/150; a = k*2.39996; q = math.sqrt(1-z*z); n_ = Vector((q*math.cos(a), q*math.sin(a), z)); t1 = n_.orthogonal().normalized(); t2 = n_.cross(t1); an = r.uniform(0,6.3); u = (t1*math.cos(an)+t2*math.sin(an)); v = n_.cross(u); R_ = r.uniform(.82,1.08); c = n_*.55; b = len(V); V += [c-u*.10, c+u*.10, n_*R_+u*.20+v*.06, n_*(R_+.05)+v*.10, n_*R_-u*.20+v*.04]; F_.append((b,b+1,b+2,b+3,b+4)); MI.append(k % 2)
        me = D().meshes.new('mari'); me.from_pydata([tuple(x) for x in V], [], F_)
        for c in ('#ff9a08','#ff7a00'): me.materials.append(simple(c, .6, name='mari'+c))
        me.polygons.foreach_set('material_index', MI)
    P = [Vector(p) for p in pts]; L = [0]; [L.append(L[-1]+(b-a).length) for a, b in zip(P, P[1:])]; n = max(2, int(L[-1]/(s*1.25))); r = np.random.default_rng(seed)
    for i in range(n+1): d = L[-1]*i/n; j = min(int(np.searchsorted(L, d, 'right'))-1, len(P)-2); u = (d-L[j])/(L[j+1]-L[j]+1e-9); o = link(D().objects.new('mg', D().meshes['mari']), parent); o.location = P[j].lerp(P[j+1], u); o.scale = (s*r.uniform(.8,1.05)*.72,)*3; o.rotation_euler = r.uniform(0,6,3)
# ---------- pump, lock, container office, trailer
def castiron(col='#4e555b', name='cast'): 
    def f(): n = N(name); m = n.noise(8, 7, .7); fi = n.noise(160, 4, .7); oil = n.ramp(n.noise(3.2, 6, .6), .50, .62); n.p(Base_Color=n.mix(oil, n.mix(m, srgb(col), tuple(x*.6 for x in srgb(col)[:3])+(1,)), srgb('#0c0906')), Metallic=.55, Roughness=n.math('SUBTRACT', n.math('ADD', .50, n.math('MULTIPLY', fi, .2)), n.math('MULTIPLY', oil, .38))); n.bump(n.math('ADD', fi, n.math('MULTIPLY', m, .7)), .35, .0015); return n.m
    return mat(('cast', col), f)
def pump_hd(loc, rot=0, s=1.0, parent=None):
    """tandem piston pump: ribbed housing, mounting flange with bolts, splined shaft, ports and a torn hose"""
    e = empty('pump', loc, parent, (0,0,rot)); e.scale = (s,)*3; M = castiron(); S_ = hd_steel('#aeb4b8', .22, .95, .0, 'shaftst'); c = (0,0,.105); g = empty('pc', c, e, (0,PI/2,0)); rev = lambda p, m=M, n=72: revolve('pb', p, m, g, n, axis='Z')
    rev([(.001,-.15),(.060,-.15),(.068,-.143),(.070,-.10),(.078,-.092),(.080,-.02),(.090,-.012),(.092,.0),(.080,.010),(.080,.075),(.088,.082),(.090,.10),(.104,.105),(.106,.122),(.100,.128),(.062,.130),(.058,.150),(.001,.152)]); [cyl('rb', (math.cos(a)*.082,math.sin(a)*.082,-.09), (math.cos(a)*.082,math.sin(a)*.082,.075), .007, M, g, 14, .003) for a in np.linspace(0, 2*PI, 13)[:-1]]
    [(cyl('bh', (math.cos(a)*.088,math.sin(a)*.088,.126), (math.cos(a)*.088,math.sin(a)*.088,.140), .011, S_, g, 6, .002), cyl('ws', (math.cos(a)*.088,math.sin(a)*.088,.124), (math.cos(a)*.088,math.sin(a)*.088,.128), .015, S_, g, 24, .001)) for a in np.linspace(.3, .3+2*PI, 9)[:-1]]; cyl('sh', (0,0,.14), (0,0,.225), .021, S_, g, 40, .003); [box('sp', (.006,.004,.062), (math.cos(a)*.022,math.sin(a)*.022,.190), S_, g, .001, rot=(0,0,a)) for a in np.linspace(0, 2*PI, 15)[:-1]]
    box('pt', (.075,.095,.075), (-.03,-.055,.150), M, e, .014, seg=4); [cyl('pp', (-.03,y,.18), (-.03,y,.235), .021, S_, e, 6 if y > -.05 else 30, .003) for y in (-.030,-.080)]; tube('hs', [(-.03,-.080,.235),(-.035,-.085,.30),(-.10,-.11,.36),(-.19,-.13,.33),(-.225,-.16,.27)], .017, simple('#101113', .55, name='hsr'), e, 6); [cyl('hf', (-.03,y,.228), (-.03,y,.262), .025, S_, e, 6, .003) for y in (-.030,-.080)]; [tube('fr', [(-.222+x*.010,-.158+y*.010,.272),(-.235+x*.03,-.165+y*.03,.245)], .0016, S_, e, 2) for x, y in ((1,0),(0,1),(-1,0),(0,-1),(.7,.7))]
    box('bs', (.24,.15,.018), (0,0,.009), M, e, .005); [box('gs', (.02,.12,.05), (x,0,.035), M, e, .004) for x in (-.08,.06)]; return e
def lock_hd(loc, s=1.0, rot=(0,0,0), parent=None):
    """brass padlock, 0.10 m wide at s=1, hanging from its shackle"""
    e = empty('lk', loc, parent, rot); e.scale = (s,)*3; B = brass(); w, d, h = .062, .024, .054; loft('lb', [(-h, _rr(w-.004, d-.004, .006)), (-h+.003, _rr(w, d, .008)), (-.003, _rr(w, d, .008)), (0, _rr(w-.004, d-.004, .006))], B, e, loc=(0,0,-.030)); S_ = hd_steel('#c9ced2', .12, 1.0, 0, 'shk'); tube('sk', [(-.020,0,-.034),(-.020,0,-.008)]+[(.020*math.cos(a),0,-.006+.020*math.sin(a)) for a in np.linspace(PI,0,13)]+[(.020,0,-.008),(.020,0,-.034)], .0052, S_, e, 8); cyl('kh', (0,-.0118,-.062), (0,-.0135,-.062), .0085, S_, e, 40, .001); box('ks', (.0026,.0012,.010), (0,-.0137,-.063), simple('#050505', .8, name='khb'), e, 0); return e
def corr(name, w, h, m, parent, loc, rot=(0,0,0), pitch=.20, dep=.036):
    """box-profile steel sheet, real folds"""
    xs = []; x = -w/2
    while x < w/2-.001: xs += [(x,0),(x+pitch*.36,0),(x+pitch*.50,-dep),(x+pitch*.86,-dep)]; x += pitch
    xs = [(min(a, w/2), b) for a, b in xs]+[(w/2,0)]; n = len(xs); V = [(a,b,z) for z in (0,h) for a, b in xs]; o = mesh(name, V, [(i,i+1,n+i+1,n+i) for i in range(n-1)], m, parent, False, 0, 2, loc, rot); s = o.modifiers.new('s', 'SOLIDIFY'); s.thickness = .003; return o
def office_hd(loc, rot=0, door=True):
    """used site cabin: folded steel walls, door with closer and hasp, louvred window with bars, split AC, steps, sign"""
    e = empty('off', loc, None, (0,0,rot)); W, H, Dp = 5.4, 2.62, 2.5; Bl = hd_paint('#e9ecea', .42, .42, 'cabw', wear=.7, top=3.2); Tl = hd_paint('#0d6f86', .40, .38, 'cabt', wear=.9, top=3.0); K = hd_steel('#5d646a', .4, .8, .4, 'cabk'); z0 = .42; dx = 1.05; wx = -1.15
    def wall(x0, x1, zz0, zz1): corr('w', x1-x0, zz1-zz0, Bl, e, ((x0+x1)/2,0,z0+zz0))
    wall(-W/2, wx-.62, 0, H); wall(wx+.62, dx-.50, 0, H); wall(dx+.50, W/2, 0, H); wall(wx-.62, wx+.62, 0, .92); wall(wx-.62, wx+.62, 1.98, H); wall(dx-.50, dx+.50, 2.12, H); [corr('sd', Dp, H, Bl, e, (s*W/2,Dp/2,z0), (0,0,s*PI/2)) for s in (-1,1)]; corr('bk', W, H, Bl, e, (0,Dp,z0), (0,0,PI))
    [box('fr', (W+.12,.10,.14), (0,-.03,z), Tl, e, .012, seg=3) for z in (z0-.02, z0+H+.02)]; [box('po', (.12,.12,H+.1), (s*(W/2+.01),-.02,z0+H/2), Tl, e, .012) for s in (-1,1)]; box('rf', (W+.40,Dp+.7,.07), (0,Dp/2-.12,z0+H+.12), Tl, e, .02); box('bs', (W,Dp,.16), (0,Dp/2,z0-.10), K, e, .01); [box('sk', (.35,.35,.32), (x,y,.14), CONC(), e, .02) for x in (-2.3,0,2.3) for y in (.25,2.2)]
    box('df', (1.02,.09,2.14), (dx,.02,z0+1.06), K, e, .008); box('dr', (.90,.05,2.02), (dx,-.030,z0+1.03), Tl, e, .010); [box('dp', (.62,.012,.72), (dx,-.058,z0+.52+i*.95), Tl, e, .02, seg=4) for i in (0,1)]; tube('hn', [(dx+.34,-.06,z0+1.02),(dx+.34,-.115,z0+1.03),(dx+.34,-.115,z0+1.20),(dx+.34,-.06,z0+1.21)], .010, CHROME(), e, 5); e['door'] = dx
    box('wf', (1.24,.10,1.08), (wx,.02,z0+1.45), K, e, .008) if False else [box('wf', q, p, K, e, .006) for q, p in (((1.26,.10,.06),(wx,-.005,z0+.92)),((1.26,.10,.06),(wx,-.005,z0+1.98)),((.06,.10,1.08),(wx-.61,-.005,z0+1.45)),((.06,.10,1.08),(wx+.61,-.005,z0+1.45)),((.045,.06,1.0),(wx,.0,z0+1.45)))]; box('gl', (1.16,.008,1.0), (wx,.02,z0+1.45), hd_glass('#9db4b4', .18), e, 0); box('in', (1.3,.01,1.2), (wx,.60,z0+1.45), simple('#2c3438', .9, name='cabin_in'), e, 0); box('cur', (.5,.02,1.0), (wx-.30,.12,z0+1.45), simple('#c8b48a', .9, name='curt', bump=.4), e, .008); [cyl('gb', (wx+x,-.045,z0+.93), (wx+x,-.045,z0+1.97), .0085, K, e, 12, 0) for x in np.linspace(-.52,.52,9)]
    ac = empty('ac', (-2.15,-.16,z0+1.85), e); box('a', (.78,.28,.52), (0,0,0), hd_paint('#dfe2df', .4, .4, 'acw'), ac, .03, seg=4); revolve('fg', [(.20,0),(.215,.012),(.225,0)], K, ac, 48, (-.10,-.142,0), axis='Y'); [tube('gr', [(-.10+R*math.cos(a),-.150,R*math.sin(a)) for a in np.linspace(0,2*PI,33)], .003, K, ac, 2) for R in (.05,.09,.13,.17,.205)]; cyl('hb', (-.10,-.13,0), (-.10,-.155,0), .035, K, ac, 24)
    [box('stp', (1.2,.32,.05), (dx,-.22-.30*(1-i)+.04,.18+i*.17), hd_steel('#6a7076', .5, .7, .7, 'stepm'), e, .006) for i in (0,1)]; [box('str', (.04,.62,.05), (dx+s*.58,-.30,.20), K, e, .004, rot=(.5,0,0)) for s in (-1,1)]
    sheetw = 2.35; sg = empty('sg', (.30,-.30,z0+H+.50), e); loft('sgb', [(0, _rr(sheetw+.06, .52, .04)), (.05, _rr(sheetw+.06, .52, .04))], K, sg, loc=(0,.055,0), rot=(PI/2,0,0)); sheet('b_office', sheetw, None, (0,-.0015,0), (PI/2,0,0), sg, m=pmat('b_office', .4, .4, wear=.18, coat=.2), n=2, th=0); [box('sgl', (.05,.05,.4), (s*.9,.07,-.35), K, sg, .004) for s in (-1,1)]; return e
def lowbed_hd(loc=(0,0,0), rot=0):
    """truck cab and low-bed; +x forward; returns (empty, deck height)"""
    e = empty('lb', loc, None, (0,0,rot)); Y = hd_paint('#c4161f', .30, .35, 'lbr', wear=1.0, top=2.6); K = hd_steel('#2c2f33', .5, .7, .55, 'lbk'); zt = .92; W = 2.9
    pl = pbr('weathered_planks', 1.6, (.85,.78,.70), name='lbpl', disp=.006); [box('bm', (9.6,.20,.34), (-.6,s*1.05,zt-.24), Y, e, .02, seg=3) for s in (-1,1)]; [box('sb', (9.6,.09,.26), (-.6,s*(W/2-.04),zt-.13), Y, e, .012) for s in (-1,1)]; [box('pk', (9.5,.285,.05), (-.6,-1.27+i*.3175,zt-.005), pl, e, .006) for i in range(9)]; [box('cr', (.12,W-.2,.18), (x,0,zt-.22), K, e, .01) for x in np.arange(-5,4.3,1.1)]
    box('gn', (.55,1.6,1.05), (4.55,0,zt+.12), Y, e, .06, seg=4, taper=(.7,1)); box('gt', (2.9,1.3,.32), (5.8,0,1.42), Y, e, .05, seg=4)
    def wheel(x, y, R=.50, ww=.27):
        g = empty('wh', (x,y,R), e); T_ = simple('#17181a', .8, name='tyr', bump=.5); revolve('ty', [(R*.60,-ww/2),(R*.86,-ww/2),(R*.97,-ww*.42),(R,-ww*.30),(R,-ww*.05),(R*.975,-ww*.04),(R*.975,ww*.04),(R,ww*.05),(R,ww*.30),(R*.97,ww*.42),(R*.86,ww/2),(R*.60,ww/2)], T_, g, 64, axis='Y'); [box('tr', (.035,ww*.96,.02), (R*.995*math.cos(a),0,R*.995*math.sin(a)), T_, g, .004, rot=(0,-a+PI/2,0)) for a in np.linspace(0,2*PI,45)[:-1]]; s = -1 if y < 0 else 1; revolve('rm', [(.001,s*ww*.10),(R*.20,s*ww*.12),(R*.24,s*ww*.30),(R*.40,s*ww*.05),(R*.58,s*ww*.20),(R*.62,s*ww*.46),(R*.60,s*ww*.10)], hd_steel('#c3c6c8', .4, .8, .5, 'rimm'), g, 56, axis='Y'); [cyl('nt', (R*.30*math.cos(a),s*ww*.12,R*.30*math.sin(a)), (R*.30*math.cos(a),s*ww*.32,R*.30*math.sin(a)), .016, CHROME(), g, 6, .002) for a in np.linspace(0,2*PI,11)[:-1]]; return g
    wh = [wheel(x, s*(1.18), .42) for x in (-4.9,-3.95,-3.0) for s in (-1,1)]+[wheel(x, s*1.05) for x in (5.6,6.75,9.7) for s in (-1,1)]; e['R'] = .5
    [box('mg', (.95*3,.30,.04), (-3.95,s*1.22,zt-.03), K, e, .01) for s in (-1,1)]
    for i in range(18): [box('rt', (.26,.004,.055), (-5.1+i*.54,s*(W/2+.006),zt-.10), simple('#f2f2ee' if i % 2 else '#d01018', .35, coat=.4, name='rfl%d' % (i % 2)), e, 0) for s in (-1,1)]
    box('ch', (6.0,.9,.22), (7.7,0,.92), K, e, .02); cab = empty('cab', (9.25,0,.52), e); tata_cab(cab); [box('mf', (1.2,.30,.03), (6.2,s*1.05,1.08), K, e, .015) for s in (-1,1)]; return e, zt, wh
def tata_cab(par):
    pre('tata'); me = D().meshes['p_tata']
    if not D().meshes.get('tcab'):
        import bmesh; m2 = me.copy(); m2.name = 'tcab'; bm = bmesh.new(); bm.from_mesh(m2); v = np.array([x.co for x in bm.verts]); D_['tata'] = (v.min(0), v.max(0)); xf = CABX(); bmesh.ops.delete(bm, geom=[f for f in bm.faces if xf(f.calc_center_median())], context='FACES'); bm.to_mesh(m2); bm.free()
    o = link(D().objects.new('tcab', D().meshes['tcab']), par); return o
D_ = {}
def CABX(): return lambda c: c.x*TSGN < 2.35 or c.z < .95
TSGN = 1
# ---------- dust that behaves like dust: soft cards that turn to the camera, grow and thin out
def dustmat(col, op):
    def f():
        n = N('dst'); n.n.remove(n.b); tc = n.add('TexCoord'); oi = n.add('ObjectInfo'); g = n.add('VectorMath'); g.operation = 'LENGTH'; m = n.add('Mapping'); n.set(m.inputs[0], tc.outputs['Object']); n.l.new(oi.outputs['Random'], m.inputs['Location']); n.set(g.inputs[0], tc.outputs['Object']); no = n.noise(1.5, 6, .60, m.outputs[0]); fall_ = n.ramp(n.math('ADD', g.outputs['Value'], n.math('MULTIPLY', n.math('SUBTRACT', no, .5), .9)), .12, .98); fall_ = n.math('SUBTRACT', 1.0, fall_); a = n.math('MULTIPLY', n.math('MULTIPLY', n.math('MULTIPLY', n.math('POWER', fall_, 1.6), n.math('SUBTRACT', 1.0, n.ramp(g.outputs['Value'], .35, .97))), op), oi.outputs['Alpha']); d = n.add('BsdfDiffuse'); d.inputs[0].default_value = srgb(col); tl = n.add('BsdfTranslucent'); tl.inputs[0].default_value = srgb(col); ad = n.add('MixShader'); n.l.new(d.outputs[0], ad.inputs[1]); n.l.new(tl.outputs[0], ad.inputs[2]); t = n.add('BsdfTransparent'); mx = n.add('MixShader'); n.set(mx.inputs[0], a); n.l.new(t.outputs[0], mx.inputs[1]); n.l.new(ad.outputs[0], mx.inputs[2]); n.l.new(mx.outputs[0], n.out.inputs[0]); return n.m
    return mat(('dusthd', col, op), f)
def dust_hd(loc, f0, f1, n=16, s=.6, rise=.8, spread=.7, col='#c98f68', op=.42, life=40, seed=1, drift=(.3,0,0), pre_=0):
    r = np.random.default_rng(seed); m = dustmat(col, op)
    if not D().meshes.get('dcard'): me = D().meshes.new('dcard'); me.from_pydata([(-1,-1,0),(1,-1,0),(1,1,0),(-1,1,0)], [], [(0,1,2,3)])
    for i in range(n):
        me = D().meshes['dcard'].copy(); me.materials.append(m); o = link(D().objects.new('dust', me)); st = f0+(f1-f0)*i/max(1,n-1)-pre_*r.random(); p = Vector(loc)+Vector((r.normal(0,spread*.5),r.normal(0,spread*.5),abs(r.normal(0,.12)))); v = Vector((r.normal(0,.35)+drift[0],r.normal(0,.35)+drift[1],rise*r.uniform(.4,1.1)+drift[2])); o.visible_shadow = True; o['bb'] = 1; sz = s*r.uniform(.7,1.35)
        for q in range(7):
            u = q/6; o.location = p+v*(1-(1-u)**2)*.9; e = (.35+1.0*(1-(1-u)**2))*sz; o.scale = (e,)*3; al = max(0, min(1, u*6))*(1-u)**1.2; o.color = (1,1,1,al); [o.keyframe_insert(k, frame=st+life*u) for k in ('location','scale','color')]
        linear(o); BB.append(o)
BB = []
def aim_cards(cam_):
    for o in BB: c = o.constraints.new('COPY_ROTATION'); c.target = cam_
def debris(c0, f0, f1, n=60, kind='soil', v0=((-.5,.5),(-.5,.5),(-.5,.8)), s=(.02,.10), spread=.35, seed=2, floor=0, m=None, life=45, rate=None):
    """clods or chips thrown or poured: ballistic, tumbling, one soft bounce"""
    r = np.random.default_rng(seed); nm = ['rock_07','namaqualand_stones_01_a','namaqualand_rocks_02_d','namaqualand_stones_01_c']; sz0 = dict(rock_07=.17, namaqualand_stones_01_a=.07, namaqualand_rocks_02_d=.18, namaqualand_stones_01_c=.10); M = m or (soil_mat(name='soilclod', grass=0, t=.8) if kind == 'soil' else pbr('dark_rock', .5, (1.6,1.6,1.7), name='chip')); g = 9.8/900
    for x in nm: 
        pre(x)
        if not D().meshes.get(kind+x): q = D().meshes['p_'+x].copy(); q.name = kind+x; q.materials.clear(); q.materials.append(M)
    for i in range(n):
        x = nm[r.integers(4)]; o = link(D().objects.new('cl', D().meshes[kind+x])); st = f0+(f1-f0)*r.random(); p = Vector(c0)+Vector(r.normal(0,spread,3)*[1,1,.6]); v = Vector([r.uniform(*q) for q in v0])/30; w = r.normal(0,.25,3); sc = r.uniform(*s)*(r.random()**.6)/sz0[x]; R = r.uniform(0,6,3); o.scale = (.0001,)*3; o.keyframe_insert('scale', frame=st-1); o.scale = (sc,)*3; o.keyframe_insert('scale', frame=st); hit = None; q = p.copy(); vv = v.copy()
        for k in range(0, life+1, 2):
            o.location = q; o.rotation_euler = R; o.keyframe_insert('location', frame=st+k); o.keyframe_insert('rotation_euler', frame=st+k)
            for _ in range(2):
                vv.z -= g; q = q+vv
                if q.z < floor+sc*sz0[x]*.25: q.z = floor+sc*sz0[x]*.25; vv = Vector((vv.x*.35,vv.y*.35,abs(vv.z)*.18)); w = w*.4
            R = R+w*2
        linear(o); o.scale = (.0001,)*3 if False else o.scale
