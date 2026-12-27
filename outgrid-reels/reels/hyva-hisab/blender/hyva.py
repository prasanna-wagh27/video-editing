"""10-wheel rock-body tipper ("Hyva") modelled in code, metres. +x = front, ground z=0, rear bogie centre at x=0. No maker's badge anywhere.
build() -> rig dict: root, body (sprung mass), cab, bed (tips about the rear hinge), gate, wheels [(empty, radius)], ram"""
from pbr import *
YS = lambda z: 1.22*(1-.045*np.clip((z-1.8)/1.18, 0, 1))
WHEELX = (3.55, .68, -.68); R_, W_ = .527, .275; HINGE = (-1.92, 0, 1.12); FOOT = (2.86, 0, .92); HEAD = (4.71, 0, 1.74); PI = math.pi; SL = 1.82; DRV = -.58      # right-hand drive: facing +x the right side is -y
def cut(o, *cs):
    for c in cs: m = o.modifiers.new('c', 'BOOLEAN'); m.operation = 'DIFFERENCE'; m.solver = 'EXACT'; m.object = c; c['cutter'] = 1; c.hide_render = True
def solid(o, wn=True):
    """apply modifiers, drop the cutters, re-shade with face-weighted normals"""
    if wn: m = o.modifiers.new('w', 'WEIGHTED_NORMAL'); m.keep_sharp = True
    C.view_layer.update(); dg = C.evaluated_depsgraph_get(); cs = [m.object for m in o.modifiers if m.type == 'BOOLEAN']; me = D().meshes.new_from_object(o.evaluated_get(dg)); o.modifiers.clear(); o.data = me
    for c in cs:
        if c and c.name in D().objects: D().objects.remove(c, do_unlink=True)
    return o
def taper_y(o):
    """cab sides lean in towards the roof"""
    for v in o.data.vertices: v.co.y *= YS(v.co.z)/1.22
    return o
def ribbon(name, pts, w, th, m, parent, y0=0):
    """flat bar following points in xz, width along y"""
    return shell(name, pts, y0-w/2, y0+w/2, th, m, parent, .004)
# ------------------------------------------------------------------ wheels
def wheel(name, dual, M):
    """one wheel (or a dual pair) around the origin, axle along y, outside face towards +y"""
    e = empty(name); RB, RM, ST, HB = M['rub'], M['rim'], M['bolt'], M['cast']; r0 = .262
    for c in ((-.165, .165) if dual else (0,)):
        h = W_/2; prof = [(r0, -h*.62), (r0+.012, -h*.80), (r0+.03, -h*.86), (.335, -h*.96), (.41, -h*1.02), (.462, -h*.985), (.492, -h*.90), (.503, -h*.80), (.507, 0), (.503, h*.80), (.492, h*.90), (.462, h*.985), (.41, h*1.02), (.335, h*.96), (r0+.03, h*.86), (r0+.012, h*.80), (r0, h*.62)]
        revolve(name+'t', prof, RB, e, 72, (0,c,0), angle=50)
        for s in (-1, 1):   # sidewall mouldings
            for r, d in ((.318, .010), (.445, .008)): revolve(name+'m', [(r-.007, s*h*.955), (r-.003, s*(h*.955+d)), (r+.003, s*(h*.955+d+.002)), (r+.008, s*h*.985)], RB, e, 60, (0,c,0))
        v, f = [], []; n = 44    # tread: two shoulder rows of blocks + zig-zag centre ribs
        def block(a0, a1, y0, y1, sk, lo, hi, drop=0):
            b = len(v)
            for r, k in ((lo, 1.0), (hi, .86)):
                am, ym = (a0+a1)/2, (y0+y1)/2
                for a, y in ((a0,y0),(a1,y0),(a1,y1),(a0,y1)): a2 = am+(a-am)*k+sk*(y-ym); y2 = ym+(y-ym)*(k*.5+.5); rr = r-drop*(1 if abs(y) == max(abs(y0), abs(y1)) else 0); v.append((rr*math.cos(a2), y2+c, rr*math.sin(a2)))
            f.extend([(b+4,b+5,b+6,b+7)]+[(b+i,b+(i+1)%4,b+4+(i+1)%4,b+4+i) for i in range(4)])
        for i in range(n):
            a = 2*PI*i/n; d = 2*PI/n
            for s in (1, -1): q = a+(d*.5 if s < 0 else 0); block(q, q+d*.70, *sorted((s*h*.50, s*h*1.0)), s*.10, .495, R_, .014); block(q+d*.25, q+d*1.02, *sorted((s*h*.07, s*h*.42)), -s*.42, .498, R_)
        mesh(name+'l', v, f, RB, e, True, .004, 1, angle=30)
        revolve(name+'rl', [(r0-.004, -h*.86), (r0+.018, -h*.86), (r0+.020, -h*.80), (r0-.002, -h*.74), (r0-.016, -h*.60), (r0-.030, -h*.2), (r0-.030, h*.2), (r0-.016, h*.60), (r0-.002, h*.74), (r0+.020, h*.80), (r0+.018, h*.86), (r0-.004, h*.86)], RM, e, 60, (0,c,0))
    # pressed disc with ten hand holes
    c = .165 if dual else 0; sgn = -1 if dual else 1; y0 = c+(.06 if not dual else .02); sg, rg = 120, [.090, .150, .172, .194, .216, .236]; dish = lambda r: y0+sgn*(.070*(1-sm(np.array(r), .10, .20))) ; v, f = [], []
    for i in range(sg):
        for r in rg: v.append((r*math.cos(2*PI*i/sg), float(dish(r)), r*math.sin(2*PI*i/sg)))
    for i in range(sg):
        j = (i+1) % sg
        for k in range(len(rg)-1):
            if k in (2, 3) and i % 12 in (3,4,5,6,7): continue
            f.append((i*len(rg)+k, i*len(rg)+k+1, j*len(rg)+k+1, j*len(rg)+k))
    o = mesh(name+'d', v, f, RM, e, True, angle=50); m = o.modifiers.new('s', 'SOLIDIFY'); m.thickness = .014
    f0 = float(dish(.12)); out = f0+.008
    for i in range(10): a = 2*PI*(i+.5)/10; x, z = .128*math.cos(a), .128*math.sin(a); cyl(name+'n', (x,out,z), (x,out+.026,z), .016, ST, e, 6, .002); cyl(name+'s', (x,out+.02,z), (x,out+.045,z), .008, ST, e, 10, .001)
    hb = (.09, .17) if dual else (.085, .10); revolve(name+'h', [(hb[0], y0-.10), (hb[0], out+.03), (hb[0]*.93, out+hb[1]-.02), (hb[0]*.72, out+hb[1]), (.001, out+hb[1])], HB, e, 40); revolve(name+'dr', [(.20, c-.20 if dual else -.20), (.235, c-.20 if dual else -.20), (.235, y0-.03), (.10, y0-.02)], HB, e, 48)
    for i in range(8 if dual else 0): a = 2*PI*i/8; cyl(name+'hb', (.052*math.cos(a), out+hb[1]-.004, .052*math.sin(a)), (.052*math.cos(a), out+hb[1]+.010, .052*math.sin(a)), .009, ST, e, 6, 0)
    bake(e); return e
def put_wheel(proto, name, parent, loc, side):
    e = empty(name, loc, parent); g = empty(name+'g', (0,0,0), e, (0, 0, 0 if side > 0 else PI))
    for ch in proto.children: link(D().objects.new(name+'m', ch.data), g)
    return e
# ------------------------------------------------------------------ cab: tall raked screen, bowed face, swept "smile" grille, black bumper and arch flares
def bowf(y): a = np.minimum(np.abs(y), 1.26); return .075*(a/1.2)**2+.17*np.clip((a-.72)/.52, 0, 1)**2.2
def bow(root):
    """curve everything on the front of the cab in plan view (slices wide parts first so they bend smoothly)"""
    C.view_layer.update(); dg = C.evaluated_depsgraph_get(); L = [o for o in root.children_recursive if o.type in ('MESH', 'CURVE') and not o.get('cutter')]
    for o in L:
        mw = o.matrix_world.copy(); me = D().meshes.new_from_object(o.evaluated_get(dg)); me.transform(mw); n = len(me.vertices); co = np.empty(n*3, np.float32); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3)
        if n and co[:,0].max() > 4.15:
            if np.ptp(co[:,1]) > .16:
                bm = bmesh.new(); bm.from_mesh(me)
                for y in np.linspace(-1.2, 1.2, 33): bmesh.ops.bisect_plane(bm, geom=bm.verts[:]+bm.edges[:]+bm.faces[:], plane_co=(0,float(y),0), plane_no=(0,1,0), dist=1e-5)
                bm.to_mesh(me); bm.free(); n = len(me.vertices); co = np.empty(n*3, np.float32); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3)
            co[:,0] -= bowf(co[:,1])*np.clip((co[:,0]-4.05)/.62, 0, 1); me.vertices.foreach_set('co', co.ravel())
        me.transform(mw.inverted()); me.update()
        if o.type == 'MESH': o.modifiers.clear(); o.data = me
        else: q = link(D().objects.new(o.name, me), o.parent); q.matrix_local = o.matrix_local.copy(); D().objects.remove(o, do_unlink=True)
def yz(name, pts, x0, x1, m, parent, bev=0): return prism(name, pts, -x1, -x0, m, parent, bev, rot=(0,0,PI/2))      # outline in (y, z) extruded along x
SM = [(-.99,1.640),(-.80,1.612),(-.45,1.590),(0,1.582),(.45,1.590),(.80,1.612),(.99,1.640),(.955,1.50),(.88,1.39),(.74,1.315),(.40,1.275),(0,1.265),(-.40,1.275),(-.74,1.315),(-.88,1.39),(-.955,1.50)]
PR = [(3.02,1.00),(4.84,1.00),(4.93,1.10),(4.955,1.30),(4.955,1.72),(4.915,1.90),(4.70,2.78),(4.60,2.92),(4.38,2.99),(3.18,2.99),(3.02,2.88)]
def cab_shell(B, M):
    o = taper_y(prism('cab', PR, -1.22, 1.22, M['cab'], B, .10, seg=6, angle=22)); cx, cz = 3.98, 1.98; K = M['plas']; S = lambda a, b: [(cx+(x-cx)*a, cz+(z-cz)*b) for x, z in PR]
    cs = [taper_y(prism('ci', S(.93, .94), -1.15, 1.15, K, B, .04, seg=2)), prism('cw', [(4.45,1.90),(5.2,1.90),(5.2,2.79),(4.36,2.79)], -1.09, 1.09, K, B, .06, seg=4), prism('cs', [(3.78,1.88),(4.74,1.78),(4.545,2.70),(3.78,2.72)], -1.5, 1.5, K, B, .06, seg=4), prism('cq', [(3.22,1.98),(3.56,1.95),(3.56,2.70),(3.22,2.68)], -1.5, 1.5, K, B, .05, seg=3), box('cb', (.4,1.1,.44), (3.05,0,2.34), K, B, .04), yz('cg', SM, 4.86, 5.2, K, B)]
    for s in (1, -1): cs.append(cyl('ca', (WHEELX[0],s*.60,R_), (WHEELX[0],s*1.6,R_), .74, K, B, 48, 0))
    cut(o, *cs); solid(o)
    li = taper_y(prism('lin', S(.925, .935), -1.14, 1.14, M['trim'], B, .04, seg=2)); cut(li, *[taper_y(prism('ci2', S(.90, .91), -1.115, 1.115, K, B, .04, seg=2)), prism('cw2', [(4.25,1.87),(5.2,1.87),(5.2,2.84),(4.15,2.84)], -1.11, 1.11, K, B, 0), prism('cs2', [(3.75,1.80),(4.80,1.74),(4.58,2.74),(3.75,2.76)], -1.5, 1.5, K, B, 0), prism('cq2', [(3.19,1.95),(3.59,1.92),(3.59,2.73),(3.19,2.71)], -1.5, 1.5, K, B, 0), box('cb2', (.6,1.14,.48), (3.05,0,2.34), K, B, 0), box('cf2', (1.2,3,.5), (3.55,0,1.0), K, B, 0)]); solid(li, False)
def glassp(name, q, m, parent, seal, r=.012):
    mesh(name, q, [tuple(range(len(q)))], m, parent, False); tube(name+'s', q, r, seal, parent, 2, False, True)
def cab(B, M, lights, who, vis):
    K, CH, BK, G = M['plas'], M['chrome'], M['cast'], M['glass']; cab_shell(B, M); BP = M['bump']; F_ = empty('front', (0,0,0), B); fx = lambda z: 4.915-(z-1.90)*.215/.88
    glassp('ws', [(fx(1.92)-.020,-1.07,1.92),(fx(1.92)-.020,1.07,1.92),(fx(2.77)-.020,1.03,2.77),(fx(2.77)-.020,-1.03,2.77)], G, F_, K, .018)
    for z0, z1 in ((1.90,1.965),(2.715,2.785)): mesh('frit', [(fx(z0)-.012,-1.06,z0),(fx(z0)-.012,1.06,z0),(fx(z1)-.012,1.05,z1),(fx(z1)-.012,-1.05,z1)], [(0,1,2,3)], K, F_, False)     # black band around the bonded screen
    a = np.linspace(math.radians(-14), math.radians(180), 26); ro, ri = lambda t: .90+.05*math.cos(2*t), .705; wx = WHEELX[0]
    fl = [(wx+ro(t)*math.cos(t), max(.40, R_+ro(t)*math.sin(t)*.985)) for t in a]+[(wx-.93,.62),(wx-.72,.62)]+[(wx+ri*math.cos(t), R_+ri*math.sin(t)) for t in a[::-1]]
    for s in (1, -1):
        y = lambda z, d=-.026: s*(YS(z)+d); glassp('sg', [(3.80,y(1.90),1.90),(4.715,y(1.80),1.80),(4.53,y(2.68),2.68),(3.80,y(2.70),2.70)], G, F_, K, .013); glassp('sq', [(3.24,y(2.0),2.0),(3.54,y(1.97),1.97),(3.54,y(2.68),2.68),(3.24,y(2.66),2.66)], G, F_, K, .013); box('qv', (.022,.03,.78), (4.34,y(2.27,-.02),2.27), K, F_, .004)
        L = [(3.68,1.46),(4.02,1.38),(4.33,1.18),(4.50,1.04),(4.84,1.04),(4.84,1.70),(4.61,2.75),(4.50,2.80),(3.74,2.82),(3.68,2.75)]; tube('dl', [(x, y(z, .0005), z) for x, z in L], .0055, M['gap'], F_, 1, False, True); box('dhp', (.18,.012,.08), (3.86,y(1.70,.002),1.70), M['gap'], F_, .004); tube('dh', [(3.79,y(1.70,.006),1.705),(3.81,y(1.70,.036),1.71),(3.92,y(1.70,.036),1.71),(3.94,y(1.70,.006),1.705)], .012, K, F_, 3)
        tube('gr', [(3.62,y(1.55,-.01),1.55),(3.62,y(1.55,.05),1.60),(3.62,y(2.1,.05),2.35),(3.62,y(2.3,-.01),2.40)], .013, K, F_, 3)
        mesh('ytp', [(3.06,y(1.60,.003),1.575),(4.80,y(1.60,.003),1.575),(4.80,y(1.63,.003),1.630),(3.06,y(1.63,.003),1.630)], [(0,1,2,3)], M['yel'], F_, False)
        # two stacked mirrors on a black arm
        tube('ma', [(4.66,y(2.70),2.70),(4.80,s*1.36,2.72),(4.86,s*1.45,2.62),(4.86,s*1.45,1.92),(4.82,s*1.36,1.84),(4.78,y(1.84),1.84)], .015, K, F_, 3); prism('mh', [(-.06,-.22),(.04,-.22),(.075,-.12),(.075,.14),(.04,.22),(-.06,.22)], -.125, .125, K, F_, .025, loc=(4.86,s*1.47,2.40), seg=3); box('mg', (.004,.21,.39), (4.798,s*1.47,2.40), M['mirror'], F_, .001); prism('mk', [(-.055,-.10),(.035,-.10),(.055,.06),(.03,.10),(-.055,.10)], -.115, .115, K, F_, .02, loc=(4.86,s*1.47,2.04), seg=3); box('mg2', (.004,.19,.17), (4.803,s*1.47,2.04), M['mirror'], F_, .001)
        # black corner with steps and the wide arch flare
        prism('sk', [(4.36,.40),(4.92,.40),(4.95,.60),(4.95,1.04),(4.47,1.04),(4.41,.80)], s*.98, s*1.225, BP, F_, .03, seg=3)
        for z in (.56, .80): box('stp', (.38,.16,.055), (4.64,s*1.17,z), M['gap'], F_, .012); box('stt', (.35,.16,.012), (4.64,s*1.18,z-.022), M['check'], F_, .002)
        prism('flr', fl, min(s*1.10, s*1.275), max(s*1.10, s*1.275), BP, F_, .022, seg=3, angle=50); shell('mud', [(wx+.71*math.cos(t), R_+.71*math.sin(t)) for t in np.linspace(math.radians(4), math.radians(176), 20)], s*.78, s*1.12, .014, K, F_, .003); box('flp', (.012,.36,.34), (2.72,s*1.02,.52), M['rub'], F_, .003)
        cyl('ind', (4.44,y(1.44,.02),1.42), (4.44,y(1.44,.07),1.42), .032, M['amber'], F_, 20, .008)
    # face
    mesh('gm', [(4.912,p,z) for p, z in SM], [tuple(range(len(SM)))], M['mesh'], F_, False); tube('gf', [(4.957,p,z) for p, z in SM], .011, K, F_, 3, False, True); yz('gb', [(-.93,1.500),(-.45,1.470),(0,1.462),(.45,1.470),(.93,1.500),(.93,1.522),(.45,1.492),(0,1.484),(-.45,1.492),(-.93,1.522)], 4.914, 4.948, K, F_, .003)
    up = [(-1.04,1.712),(-.6,1.685),(0,1.677),(.6,1.685),(1.04,1.712)]; yz('sil', [(p, z-.030) for p, z in up]+[(p, z+.030) for p, z in up[::-1]], 4.94, 4.964, M['slat'], F_, .006); label(vis, .150, (4.9455,0,1.782), (PI/2-.215,0,PI/2), '#1d3f66', F_, rough=.4)
    lp = [(-1.09,1.62),(-1.04,1.44),(-.93,1.31),(-.74,1.235),(-.38,1.200),(0,1.192),(.38,1.200),(.74,1.235),(.93,1.31),(1.04,1.44),(1.09,1.62)]; tube('cr1', [(4.956,p,z) for p, z in lp], .0065, M['gap'], F_, 1); tube('cr2', [(4.957,p*1.03,z-.055) for p, z in lp], .013, M['cab'], F_, 3)
    for s in (1, -1): tube('cr3', [(4.952,s*1.03,1.775),(4.93,s*1.06,1.86)], .005, M['gap'], F_, 1)
    for i in range(6): box('lou', (.022,.34-.02*i,.012), (4.944-i*.0045,-.62+.01*i,1.775+i*.019), K, F_, .003)      # air intake louvres under the screen
    bp = prism('bmp', [(4.55,.42),(5.00,.42),(5.09,.50),(5.11,.70),(5.10,.98),(5.04,1.055),(4.55,1.055)], -1.245, 1.245, BP, F_, .030, seg=4, angle=25); cs = []
    LP = lambda s: [(s*.66,.735),(s*1.17,.735),(s*1.17,.965),(s*.62,.965)]
    for s in (1, -1): cs += [yz('bc', LP(s), 4.93, 5.3, K, F_), box('bc2', (.2,.30,.10), (5.08,s*.80,.555), K, F_, .02)]
    cs += [yz('bc3', [(-.50,.70),(.50,.70),(.54,.955),(-.54,.955)], 4.98, 5.3, K, F_)]; cut(bp, *cs); solid(bp); mesh('bm', [(5.0,-.54,.69),(5.0,.54,.69),(5.0,.54,.96),(5.0,-.54,.96)], [(0,1,2,3)], M['mesh'], F_, False)
    for s in (1, -1):
        mesh('hbk', [(4.945,s*.61,.73),(4.945,s*1.18,.73),(4.945,s*1.18,.97),(4.945,s*.61,.97)], [(0,1,2,3)], M['refl'], F_, False)
        for yy, r in ((.79,.088), (.985,.088)): revolve('rf', [(.012,.0),(r*.5,.012),(r*.85,.045),(r,.10),(r*1.07,.105)], M['refl'], F_, 36, (4.955,s*yy,.852), (0,PI/2,0), axis='Z'); cyl('bl', (4.965,s*yy,.852), (5.01,s*yy,.852), .016, M['lamp'], F_, 14, .004)
        box('drl', (.02,.030,.20), (5.045,s*1.115,.85), M['amber'], F_, .006); yz('lens', LP(s), 5.086, 5.096, M['lens'], F_, .003); box('fog', (.05,.24,.07), (5.02,s*.80,.555), M['refl'], F_, .012); box('fogl', (.01,.25,.075), (5.06,s*.80,.555), M['lens'], F_, .004)
        cyl('tow', (5.04,s*.34,.47), (5.14,s*.34,.47), .022, BK, F_, 14, .004); revolve('towr', [(.03,-.012),(.052,-.012),(.052,.012),(.03,.012),(.03,-.012)], BK, F_, 24, (5.17,s*.34,.47))
        w0 = (fx(1.93)+.035, s*.34-.12, 1.93); tube('wa', [w0, (fx(2.05)+.045,s*.34+.20,2.05), (fx(2.14)+.035,s*.34+.34,2.13)], .010, K, F_, 2); tube('wb', [(fx(1.99)+.022,s*.34-.02,1.99),(fx(2.27)+.018,s*.34+.60,2.27)], .010, K, F_, 2)
        box('mk', (.09,.12,.035), (4.48,s*.74,2.985), K, F_, .012); box('mk2', (.02,.09,.022), (4.53,s*.74,2.985), M['amber'], F_, .004)
    box('np', (.012,.54,.125), (5.118,0,.615), simple('#f4c21a', .45), F_, .004); label('MH 00 AK 1010', .078, (5.126,0,.615), (PI/2,0,PI/2), '#101010', F_, rough=.5)
    # cabin interior
    T, SE = M['trim'], M['seat']; prism('dsh', [(4.32,1.25),(4.72,1.25),(4.72,1.86),(4.58,1.90),(4.42,1.82),(4.32,1.62)], -1.06, 1.06, T, F_, .03); prism('pod', [(4.34,1.78),(4.56,1.90),(4.56,2.00),(4.42,1.98),(4.32,1.86)], -.84, -.24, K, F_, .02); box('eng', (1.3,.62,.42), (3.85,0,1.30), T, F_, .06)
    for yy in (-.58, .56): box('st', (.52,.54,.16), (3.92,yy,1.54), SE, F_, .05, seg=4); box('sb', (.14,.52,.74), (3.60,yy,1.90), SE, F_, .05, rot=(0,-.14,0), seg=4); box('sh', (.10,.30,.20), (3.52,yy,2.36), SE, F_, .04, rot=(0,-.14,0), seg=4); box('sp', (.36,.36,.36), (3.92,yy,1.27), K, F_, .02)
    st = empty('stw', (4.36,DRV,1.92), F_, (0,-.62,0)); tube('sw', [(.225*math.cos(a), .225*math.sin(a), 0) for a in np.linspace(0, 2*PI, 21)[:-1]], .017, K, st, 3, True, True); cyl('swh', (0,0,-.05), (0,0,.01), .06, K, st, 24, .01)
    for a in (PI/2, PI*1.17, PI*1.83): cyl('sws', (0,0,-.01), (.215*math.cos(a), .215*math.sin(a), 0), .013, K, st, 10)
    cyl('swc', (4.38,DRV,1.89), (4.58,DRV,1.62), .035, K, F_); tube('dec', catm((4.52,-.95,2.70), (4.52,.95,2.70), .07), .015, M['deco'], F_, 2); box('idol', (.05,.10,.12), (4.62,.0,1.94), M['deco'], F_, .012); bow(F_)
    for ch in list(F_.children): m = ch.matrix_local.copy(); ch.parent = B; ch.matrix_local = m
    # air intake stack and filter behind the cab
    cyl('sn', (2.905,1.02,1.30), (2.905,1.02,2.62), .072, K, B, 24, .01); cyl('snc', (2.905,1.02,2.62), (2.905,1.02,2.80), .100, K, B, 24, .03); cyl('af', (2.905,.70,1.35), (2.905,1.14,1.35), .095, K, B, 28, .02)
def catm(a, b, sag, n=14): a, b = Vector(a), Vector(b); return [a.lerp(b, t)-Vector((0, 0, sag*4*t*(1-t))) for t in np.linspace(0, 1, n)]
# ------------------------------------------------------------------ chassis
def chassis(B, M):
    K, ST, AL, RB = M['cast'], M['steel'], M['alu'], M['rub']
    for s in (1, -1):   # C-section rails
        box('rw', (6.95,.012,.26), (1.45,s*.43,.89), K, B, .003); box('rf', (6.95,.085,.014), (1.45,s*.39,1.014), K, B, .003); box('rb', (6.95,.085,.014), (1.45,s*.39,.766), K, B, .003)
        for i in range(26): cyl('rv', (-1.85+i*.26,s*.436,.95 if i % 2 else .83), (-1.85+i*.26,s*.447,.95 if i % 2 else .83), .013, ST, B, 8, .002)
        # front leaf spring + shackles + damper
        for j in range(5): L = .78-.13*j; ribbon('lf', [(WHEELX[0]+t*L, .665-j*.018+.075*(t*L)**2*1.6) for t in np.linspace(-1, 1, 9)], .085, .014, ST, B, s*.52)
        for x in (-.76,.76): box('sh', (.07,.10,.20), (WHEELX[0]+x,s*.50,.80), K, B, .012)
        for x in (-.07,.07): tube('ub', [(WHEELX[0]+x,s*.57,.50),(WHEELX[0]+x,s*.57,.70),(WHEELX[0]+x,s*.47,.70),(WHEELX[0]+x,s*.47,.50)], .010, ST, B, 2, False)
        cyl('dm', (WHEELX[0]-.32,s*.62,.52), (WHEELX[0]-.42,s*.58,1.0), .032, K, B, 16); cyl('dm2', (WHEELX[0]-.32,s*.62,.50), (WHEELX[0]-.36,s*.60,.72), .040, ST, B, 16)
        # bogie: inverted leaf pack on a trunnion, both axles hang from it
        for j in range(7): L = .80-.085*j; ribbon('bl', [(t*L, .70+j*.020-.10*(t*L)**2) for t in np.linspace(-1, 1, 9)], .10, .018, ST, B, s*.52)
        box('tr', (.34,.12,.30), (0,s*.52,.78), K, B, .03); cyl('trp', (0,s*.44,.66), (0,s*.61,.66), .085, K, B, 28, .008)
        for x in WHEELX[1:]: tube('tq', [(x,s*.40,.38),(x*.4,s*.42,.42),(0,s*.44,.50)], .028, K, B, 3)
    for x in (-1.95,-1.2,0,1.0,2.0,2.95,4.6): box('xm', (.10,.76,.20), (x,0,.89), K, B, .012)
    # axles: dropped front beam, two drive axles with differential housings
    tube('fa', [(WHEELX[0],-.92,.527),(WHEELX[0],-.70,.50),(WHEELX[0],-.48,.45),(WHEELX[0],.48,.45),(WHEELX[0],.70,.50),(WHEELX[0],.92,.527)], .055, K, B, 4); tube('tie', [(WHEELX[0]-.22,-.86,.44),(WHEELX[0]-.22,.86,.44)], .020, ST, B, 3)
    for x in WHEELX[1:]:
        cyl('ra', (x,-.98,R_), (x,.98,R_), .085, K, B, 28, .006); revolve('df', [(.001,-.20),(.12,-.19),(.20,-.12),(.225,0),(.20,.12),(.12,.19),(.001,.20)], K, B, 32, (x,0,R_), (0,0,PI/2)); cyl('dn', (x+.18,0,R_+.02), (x+.36,0,R_+.05), .085, K, B, 24, .01)
        for s in (1, -1): cyl('bc', (x-.16,s*.62,R_+.16), (x-.16,s*.62,R_+.34), .075, K, B, 24, .012)
    cyl('ps', (1.05,0,.58), (2.45,0,.80), .050, ST, B, 24, .004); cyl('ps2', (-.30,0,.56), (.45,0,.56), .045, ST, B, 24, .004); box('gb', (.95,.48,.46), (2.95,0,.82), K, B, .07); box('en', (.9,.72,.62), (3.9,0,.86), K, B, .06)
    # tanks and boxes
    pt = [(-.31+.31*(1-math.cos(a))*0+.30*math.cos(a)*1.0, .30*math.sin(a)) for a in np.linspace(0, 2*PI, 25)[:-1]]; sq = [(math.copysign(abs(math.cos(a))**.5, math.cos(a))*.29, math.copysign(abs(math.sin(a))**.5, math.sin(a))*.30) for a in np.linspace(0, 2*PI, 33)[:-1]]
    t = prism('tank', sq, -.46, .46, AL, B, .014, loc=(2.05,-.86,.70), rot=(0,0,PI/2), seg=3)
    for x in (-.28,.28): shell('ts', [(p[0]*1.025, p[1]*1.025) for p in sq]+[(sq[0][0]*1.025, sq[0][1]*1.025)], x-.025, x+.025, .008, K, B, 0, (2.05,-.86,.70), (0,0,PI/2))
    cyl('tc', (2.30,-.92,.985), (2.30,-.92,1.045), .055, K, B, 28, .010); box('ts2', (.10,.22,.05), (2.30,-1.10,.42), K, B, .008)
    box('bat', (.62,.44,.44), (2.15,.88,.70), K, B, .025, seg=3); box('batl', (.64,.46,.05), (2.15,.88,.94), M['check'], B, .008); 
    for x in (1.42, 1.66): cyl('at', (x,.62,.60), (x,1.12,.60), .115, K, B, 32, .02)
    cyl('muf', (1.42,-.62,.62), (1.42,-1.10,.62), .13, ST, B, 32, .02); tube('ex', [(1.42,-1.06,.62),(1.42,-1.17,.60),(1.36,-1.21,.52)], .045, ST, B, 4)
    # rear mudguards, flaps, underrun bar, lamps
    for s in (1, -1):
        for x in WHEELX[1:]: shell('rm', [(x+.62*math.cos(t), R_+.62*math.sin(t)) for t in np.linspace(math.radians(38), math.radians(142), 12)], s*.66, s*1.20, .008, K, B, .002)
        box('fl', (.012,.56,.46), (-1.42,s*.93,.50), RB, B, .003); label('STOP', .10, (-1.428,s*.93,.50), (PI/2,0,-PI/2), '#e9e4d6', B, rough=.9)
        # under-run guards between the axles
        for z in (.52,.74): box('sg', (1.05 if s > 0 else .9,.03,.075), (1.70 if s > 0 else 1.66,s*1.19,z), M['alu'], B, .008) if False else None
        box('tlb', (.06,.42,.16), (-2.02,s*.88,.76), K, B, .012)
        for j, m in enumerate((M['tail'], M['amber'], M['wht'])): cyl('tl', (-2.05,s*(1.01-j*.13),.76), (-2.07,s*(1.01-j*.13),.76), .052, m, B, 24, .006)
    box('ur', (.10,2.30,.14), (-2.02,0,.56), K, B, .015)
    for i in range(12): box('urs', (.006,.19,.12), (-2.073,-1.05+i*.191,.56), M['red'] if i % 2 else M['wht'], B, .001)
    box('rp', (.010,.50,.12), (-2.05,0,.78), simple('#f4c21a', .45), B, .003); label('MH 00 AK 1010', .070, (-2.057,0,.78), (PI/2,0,-PI/2), '#101010', B)
    cyl('hz', (-1.92,-.62,1.10), (-1.92,.62,1.10), .045, ST, B, 24, .004)
    for s in (1, -1): prism('hb', [(-2.02,.78),(-1.80,.78),(-1.84,1.16),(-1.92,1.20),(-2.00,1.16)], s*.36, s*.40, K, B, .006)
# ------------------------------------------------------------------ tipping body, origin at the rear hinge
def bed(e, M, side):
    P1, IN, K = M['body'], M['inner'], M['cast']; L, F0, H = 4.52, .13, 1.40; ys = lambda z: 1.13+.07*(z-F0)/H
    for s in (1, -1): box('lb', (4.45,.09,.16), (2.18,s*.39,.0), K, e, .008)
    for i in range(12): prism('cb', [(-.035,0),(.035,0),(.035,.07),(-.035,.07)], -1.10, 1.10, P1, e, .005, loc=(.12+i*.385,0,.055))
    box('fl', (L,2.26,.012), (L/2,0,F0), IN, e, .002)
    for s in (1, -1):
        q = lambda z, d: s*(ys(z)+d); z1 = F0+H
        mesh('si', [(0,q(F0,0),F0),(L,q(F0,0),F0),(L,q(z1,0),z1),(0,q(z1,0),z1)], [(0,1,2,3)], IN, e, False); mesh('so', [(-.02,q(F0,.012),F0-.02),(L+.02,q(F0,.012),F0-.02),(L+.02,q(z1,.012),z1),(-.02,q(z1,.012),z1)], [(0,1,2,3)], P1, e, False)
        for i in range(9):   # tapered pressed ribs
            x = .10+i*.535; w, d = .075, .075; v = [(x-w,q(F0,.010),F0-.03),(x+w,q(F0,.010),F0-.03),(x+w*.55,q(F0,d+.02),F0+.02),(x-w*.55,q(F0,d+.02),F0+.02),(x-w,q(z1,.010),z1),(x+w,q(z1,.010),z1),(x+w*.55,q(z1,d*.75),z1),(x-w*.55,q(z1,d*.75),z1)]; mesh('rb', v, [(0,1,2,3),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)], P1, e, True, .008, 2)
        box('tr', (L+.10,.13,.12), (L/2,q(z1,.028),z1+.03), P1, e, .022, seg=3); box('br', (L+.06,.10,.12), (L/2,q(F0,.03),F0-.02), P1, e, .015); prism('fil', [(0,0),(.16,0),(0,.16)], 0, L, IN, e, 0, loc=(0,q(F0,-.002),F0), rot=(0,0,PI/2 if s < 0 else PI/2)) if False else None
        box('rail', (L+.06,.085,.11), (L/2,q(.50,.045),.50), P1, e, .015); box('ytp2', (L+.02,.004,.048), (L/2,q(.50,.090),.50), M['yel'], e, .0005)      # mid rail with yellow tape
        # reflective tape, side lamps, rope hooks
        for i in range(8): box('tp', (.26,.004,.045), (.36+i*.535,q(F0+.0,.083),F0-.02), M['red'] if i % 2 else M['wht'], e, .001)
        for i in range(4): cyl('sl', (.62+i*1.07,q(F0,.075),F0+.11), (.62+i*1.07,q(F0,.10),F0+.11), .022, M['amber'], e, 14, .004)
        for i in range(8): tube('rh', [(.36+i*.535,q(z1,.09),z1+.03),(.36+i*.535,q(z1,.13),z1+.0),(.36+i*.535,q(z1,.13),z1-.05)], .008, K, e, 2)
        label(side, .30, (2.24,q(1.0,.092),1.0), (PI/2+(-.05 if s < 0 else .05)*(1 if s < 0 else -1)*-1,0,0 if s < 0 else PI), '#fff6df', e, rough=.6, bg='#123f6b', border='#f2c21b', pad=(.35,.10), rad=.10)
    # headboard with canopy over the cab
    mesh('hi', [(L,-1.13,F0),(L,1.13,F0),(L+.10,1.20,F0+H+.42),(L+.10,-1.20,F0+H+.42)], [(0,1,2,3)], IN, e, False); mesh('ho', [(L+.02,-1.15,F0-.02),(L+.02,1.15,F0-.02),(L+.12,1.22,F0+H+.42),(L+.12,-1.22,F0+H+.42)], [(0,1,2,3)], P1, e, False)
    for i in range(5): y = -.92+i*.46; prism('hr', [(L+.015,F0),(L+.085,F0),(L+.185,F0+H+.40),(L+.115,F0+H+.40)], y-.045, y+.045, P1, e, .012)
    prism('can', [(L+.06,F0+H+.40),(L+.14,F0+H+.40),(L+.92,F0+H+.52),(L+.95,F0+H+.60),(L+.92,F0+H+.60),(L+.10,F0+H+.475)], -1.22, 1.22, P1, e, .010)
    for s in (1, -1): prism('cg', [(L-.35,F0+H+.06),(L+.12,F0+H+.02),(L+.90,F0+H+.54),(L+.90,F0+H+.60),(L+.10,F0+H+.47)], s*1.205, s*1.235, P1, e, .006)
    for i in range(4): prism('cr', [(L+.12,F0+H+.36),(L+.88,F0+H+.49),(L+.88,F0+H+.52),(L+.12,F0+H+.42)], -.78+i*.52-.03, -.78+i*.52+.03, P1, e, .006)
    label('जय महाराष्ट्र', .20, (L+1.468,0,F0+H+.565), (PI/2,0,PI/2), '#a4231b', e) if False else None
    for s in (1, -1): prism('hk', [(L+.06,1.55),(L+.20,1.60),(L+.20,1.84),(L+.10,1.84)], s*.11, s*.15, K, e, .006)
    # tailgate swings from the top
    g = empty('gate', (-.03,0,F0+H+.02), e); mesh('gi', [(0.005,-1.12,-H-.02),(.005,1.12,-H-.02),(.005,1.18,0),(.005,-1.18,0)], [(0,1,2,3)], IN, g, False); box('gp', (.02,2.34,H+.04), (-.010,0,-H/2-.0), P1, g, .003)
    for z in (-.04,-H/2,-H+.04): box('gh', (.075,2.30,.10), (-.05,0,z), P1, g, .016)
    for y in (-1.10,-.55,0,.55,1.10): box('gv', (.065,.10,H), (-.045,y,-H/2), P1, g, .014)
    for s in (1, -1): cyl('gq', (0,s*1.10,.02), (0,s*1.31,.02), .038, K, g, 20, .004); prism('gl', [(-.09,-.10),(.10,-.10),(.10,.10),(-.02,.10)], s*1.21, s*1.24, K, g, .006, loc=(0,0,-H+.10)); 
    [(box('gn', (.075,w,.30), (-.056,0,z), M['wht'], g, .008), label(t, sz, (-.0945,0,z), (PI/2,0,-PI/2), c, g)) for t, sz, z, w, c in (('HORN OK PLEASE', .20, -.37, 1.86, '#a4231b'), ('मेहनत करा, यश मिळेल', .17, -1.02, 1.86, '#1c3f8f'))]
    return g
# ------------------------------------------------------------------ rig
def mats(dust, wear, cabc, bodyc, lights):
    q = dict(dust=dust); w = wear
    return dict(cab=P('paint', cabc, wear=w*.6, seed=1, coat=.55, dust=dust*.85, top=2.6), body=P('paint', bodyc, wear=w, seed=5, coat=.10, **q), inner=P('steel', '#8f8d88', rust=.15+w*.6, seed=11, ang=0.0, metal=.55, dust=dust*.8, top=3.6), cast=P('cast', dust=dust, top=2.0), steel=P('steel', '#77777a', rust=.3+w*.4, seed=12, metal=.7, dust=dust, top=2.0), alu=P('steel', '#c3c5c8', rust=0.0, seed=13, metal=.9, dust=dust*.8, top=2.0),
      rub=P('rubber', dust=min(1, dust*1.05), top=1.2), rim=P('paint', '#34363a', wear=w*.8, seed=7, dust=dust*.8, top=1.3), check=P('checker', metal=.8, dust=dust*.5), mesh=P('mesh'), bump=P('paint', '#26282b', wear=w*.5, seed=8, coat=.12, dust=dust*.55, top=1.7), slat=P('paint', '#8f9499', wear=w*.2, seed=9, metal=.6, coat=.3, dust=dust*.5), yel=P('paint', '#f2b51d', wear=w*.5, seed=10),
      plas=simple('#141517', .55, name='plas', bump=.12), gap=simple('#050506', .8, name='gap'), trim=simple('#2b2d30', .8, name='trimc', bump=.2), seat=P('cloth', '#26364d', scale=.8), chrome=simple('#e8e8ea', .10, 1.0, name='chromec'), mirror=simple('#dfe6ea', .03, 1.0, name='mirr'), refl=simple('#f0f0f0', .12, 1.0, name='refl'), bolt=P('steel', '#9b9b9e', rust=.3, seed=12, metal=.85, dust=dust*.6, top=1.6), glass=glass('#9fb4b6', .17), lens=glass('#eef4f6', .22), lamp=emis('#fff1cf', 60*lights) if lights else simple('#fdf6e2', .2, name='bulb'), amber=simple('#ff7a00', .2, coat=1, emit='#ff6a00', es=.5), tail=simple('#b50d0d', .2, coat=1, emit='#ff1500', es=.4+lights), red=simple('#b3201a', .45, name='tred'), wht=simple('#ece8dc', .45, name='twht'), deco=simple('#f08a12', .7, name='deco'))
def build(dust=.55, wear=.35, cabc='#f1f2f0', bodyc='#1f5f97', lights=0.0, vis='अक्षय', side='अक्षय अर्थमूव्हर्स', load=None, detail=True):
    M = mats(dust, wear, cabc, bodyc, lights); root = empty('HYVA'); r = dict(root=root, M=M); B = r['body'] = empty('spr', (0,0,0), root); chassis(B, M); K = r['cab'] = empty('cabE', (0,0,0), B); cab(K, M, lights, None, vis)
    b = r['bed'] = empty('bed', HINGE, B); r['gate'] = bed(b, M, side)
    # four-stage front ram from chassis to headboard
    a = r['ram'] = empty('ramA', FOOT, B); t = empty('ramT', HEAD, b); c = a.constraints.new('DAMPED_TRACK'); c.target = t; c.track_axis = 'TRACK_Z'; r['ramT'] = t; r['st'] = []; box('rmb', (.18,.62,.16), FOOT, M['cast'], B, .02)
    for i, rad in enumerate((.105, .088, .072, .056)): s = empty('stg%d' % i, (0,0,0), a); r['st'].append(s); cyl('stc', (0,0,.02), (0,0,SL), rad, M['yel'] if i == 0 else M['chrome'], s, 32, .006); cyl('stk', (0,0,SL-.06), (0,0,SL+.005), rad*1.10, M['cast'], s, 32, .008)
    for g in (True,): bake(root)
    pf, pr = wheel('WF', False, M), wheel('WR', True, M); r['wheels'] = []
    for i, x in enumerate(WHEELX):
        for s in (1, -1): r['wheels'].append((put_wheel(pf if i == 0 else pr, f'W{i}{s}', root, (x, s*(1.02 if i == 0 else .925), R_), s), R_))
    for p in (pf, pr):
        for ch in list(p.children): D().objects.remove(ch, do_unlink=True)
        D().objects.remove(p)
    if load: r['load'] = heap(r, load)
    tilt(r, 0); return r
def heap(r, kind='gravel', k=1.0):
    """aggregate standing in the body: displaced surface plus real loose stones on top"""
    import env
    e = empty('load', (2.26,0,.14), r['bed']); n, m = 74, 40; X, Y = np.meshgrid(np.linspace(-2.24, 2.24, n), np.linspace(-1.15, 1.15, m)); Z = 1.05+.62*np.clip(1-((X-.1)/2.25)**2, 0, 1)**.8*np.clip(1-(Y/1.16)**2, 0, 1)**.75+(env.fbm(X, Y, .5, 4, 3)-.5)*.16; Z = np.minimum(Z, 1.30+(1.16-np.abs(Y))*.75)*k; g = P(kind)
    mesh('hp', np.stack([X, Y, Z], -1).reshape(-1, 3), [(j*n+i, j*n+i+1, j*n+n+i+1, j*n+n+i) for j in range(m-1) for i in range(n-1)], g, e, angle=180); st = stones(); q = np.random.default_rng(3)
    for i in range(420): u, v = q.integers(2, n-2), q.integers(2, m-2); o = link(D().objects.new('ls', st[i % len(st)]), e); o.location = (X[v,u]+q.normal(0,.02), Y[v,u]+q.normal(0,.02), Z[v,u]+.008); o.rotation_euler = q.uniform(0, 6, 3); o.scale = (q.uniform(.022, .062),)*3
    return e
def stones(n=7):
    k = 'stn'
    if k not in MESHC or MESHC[k][0].name not in D().meshes:
        import env; L = []
        for i in range(n):
            bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1); q = np.random.default_rng(40+i); N_ = q.normal(size=(9, 3)); N_ /= np.linalg.norm(N_, axis=1, keepdims=True); dd = q.uniform(.55, .85, 9)
            for v in bm.verts:   # crushed look: sphere clipped by random planes
                p = np.array(v.co)
                for a, d in zip(N_, dd): t = p@a-d; p = p-a*max(0, t)
                v.co = p*np.array([1.15, .95, .85])
            me = D().meshes.new('stn%d' % i); bm.to_mesh(me); bm.free(); me.materials.append(P('stone', scale=3.0)); L.append(me)
        MESHC[k] = L
    return MESHC[k]
def tilt(r, deg, f=None):
    """tip the body; the ram stages extend to follow and the tailgate hangs open"""
    a = math.radians(deg); hx, hz = HEAD[0]*math.cos(a)-HEAD[2]*math.sin(a)+HINGE[0], HEAD[0]*math.sin(a)+HEAD[2]*math.cos(a)+HINGE[2]; L = math.hypot(hx-FOOT[0], hz-FOOT[2]); L0 = math.hypot(HEAD[0]+HINGE[0]-FOOT[0], HEAD[2]+HINGE[2]-FOOT[2]); ex = max(0, L-SL); r['bed'].rotation_euler[1] = -a; r['gate'].rotation_euler[1] = min(a*1.0, 1.0)*(1 if deg > 2 else 0)+ (.25*min(1, deg/14) if deg > 2 else 0)
    if f is not None:
        for o in (r['bed'], r['gate']): o.keyframe_insert('rotation_euler', index=1, frame=f)
    for i, s in enumerate(r['st']):
        s.location[2] = ex*i/3
        if f is not None: s.keyframe_insert('location', index=2, frame=f)
def drive(r, f0, x0, f1, x1, heading=0, y=0, ease=None, bounce=.006, seed=0):
    """roll along the heading; wheels turn with the distance, sprung mass shakes a little"""
    d = Vector((math.cos(heading), math.sin(heading), 0)); nrm = Vector((-math.sin(heading), math.cos(heading), 0)); r['root'].rotation_euler[2] = heading; n = max(2, int((f1-f0)/2)+1); q = np.random.default_rng(seed)
    for i in range(n+1):
        u = i/n; f = f0+(f1-f0)*u; x = x0+(x1-x0)*(ease(u) if ease else u); r['root'].location = d*x+nrm*y; r['root'].keyframe_insert('location', frame=f)
        for w, R in r['wheels']: w.rotation_euler[1] = x/R; w.keyframe_insert('rotation_euler', index=1, frame=f)
        if bounce: r['body'].location[2] = q.normal(0, bounce); r['body'].rotation_euler = (q.normal(0, bounce*.35), q.normal(0, bounce*.25), 0); r['body'].keyframe_insert('location', index=2, frame=f); r['body'].keyframe_insert('rotation_euler', frame=f)
    for o in [r['root'], r['body']]+[w for w, _ in r['wheels']]: linear(o)
