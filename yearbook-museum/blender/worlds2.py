"""Himachal snow, Ganpatipule temple, Konkan river, sunset water, giant wheel, tunnel of lights"""
from worlds import *
# =============================================================== snow mountains
def w_snow():
    import scenes as S; T = DUR[0]; S.snow(anim=True); r = R_(9); fl = mesh('flake', *ico(1, 1), plain('#ffffff', .4, 0, .7), smooth=True); D.objects.remove(fl) if False else None; fl.hide_render = True; fl.name = 'flake0'
    for i in range(340):
        d = r.uniform(1.2, 20); o = link(D.objects.new('fl', fl.data)); x, z, p, v = r.uniform(-.6, .6)*d*.8, 1.7+r.uniform(-.8, 1.3)*d*.8, r.uniform(0, 9), r.uniform(.5, .9); o.scale = (r.uniform(.006, .015),)*3; bake(o, 'location', lambda t: np.array([x+.5*t+.15*math.sin(t*1.5+p), d, z-v*t]), 6)
    z0 = S.ZAT(0, -1.5); camk([(0, (-.5, -2.2, z0+1.15), (.4, 14, z0+1.4)), (T, (.25, .8, z0+2.5), (-.5, 30, z0+7.6))], 26, 5.6, focus=[(0, 9), (T, 13)], shake=.02); return dict(fog=('#b9cdea', 2500, 16000, .45))
# =============================================================== temple by the hill
def shikhara(x, y, z, W, H_, m, g, facets=1.0, minis=True):
    """curved stepped tower: ratha plan (stepped square) that closes in towards the top"""
    q = [(1,-.32),(1,.32),(.93,.32),(.93,.56),(.84,.56),(.84,.74),(.74,.74),(.74,.84),(.56,.84),(.56,.93),(.32,.93),(.32,1)]; plan = []
    for k in range(4): a = k*PI/2; plan += [(u*math.cos(a)-v*math.sin(a), u*math.sin(a)+v*math.cos(a)) for u, v in q]
    prof = lambda t: 1-.66*t**2.3-.05*t; Z = []; n = 26
    for i in range(n): t0, t1 = i/n, (i+.82)/n; Z += [(t0, prof(t0)*1.0), (t1, prof(t1)*1.0), (t1, prof(t1)*.955), ((i+1)/n, prof((i+1)/n)*.955)]
    o = sweep('shik', plan+[plan[0]], [(lambda u, v, t=t, s=s: (x+u*W*s, y+v*W*s, z+t*H_)) for t, s in Z], m, smooth=False); top = z+H_; s = W*prof(1)
    lathe([(s*.9,0),(s*.75,.12*W),(s*.7,.2*W),(s*1.0,.27*W),(s*1.12,.38*W),(s*1.0,.5*W),(s*.6,.56*W),(0,.6*W)], (x,y,top-.03*W), m, 40); lathe([(0,.55*W),(s*.3,.56*W),(s*.52,.72*W),(s*.5,.86*W),(s*.22,.98*W),(s*.28,1.04*W),(s*.12,1.12*W),(s*.05,1.5*W),(0,1.56*W)], (x,y,top-.03*W), g, 32)
    if minis:
        for k in range(4):
            a = k*PI/2
            for h, sc, rr in ((0, .36, .84), (.30, .24, .86), (.52, .16, .84)): px, py = x+W*rr*prof(h)*math.cos(a), y+W*rr*prof(h)*math.sin(a); shikhara(px, py, z+h*H_, W*sc, H_*sc*.92, m, g, minis=False)
            for b in (-1, 1): a2 = a+PI/4; shikhara(x+W*.80*math.cos(a2)*1.05, y+W*.80*math.sin(a2)*1.05, z, W*.2, H_*.2, m, g, minis=False)
    return top
def w_temple():
    T = DUR[0]; world('kloofendal_48d_partly_cloudy_puresky', 1.15, 4.2); sun(40, 205, 5.0, '#ffeccb'); cream = plain('#f6dda6', .75, real=('worn_plaster_wall', 2.2, .75), ao=.5); red = plain('#a03a2c', .7, real=('worn_plaster_wall', 1.8, .7), ao=.5); red2 = plain('#b8543f', .7, real=('worn_plaster_wall', 1.5, .7), ao=.4); g = gold('#f0b43c', .2)
    box((90, 70, .2), (0, 15, -.1), scan('herringbone_pavement_02', 2.6, '#dba489', .9, .8, val=1.1), 0)
    # sanctum tower
    box((7.6, 7.6, 1.1), (1.2, 22, .55), red, .05); box((7.0, 7.0, 3.6), (1.2, 22, 2.6), cream, .05); [box((7.5, 7.5, .22), (1.2, 22, h), red2, .05) for h in (1.5, 3.1, 4.35)]; shikhara(1.2, 22, 4.45, 3.35, 9.6, cream, g)
    # hall with pillars and pyramid roof
    cx, cy, W, L_ = -6.6, 19, 9.6, 9.6; box((W+1.2, L_+1.2, .9), (cx, cy, .45), red, .05); box((W+.5, L_+.5, .15), (cx, cy, .97), cream, .03); box((W-3, L_-3, 3.6), (cx, cy, 2.7), plain('#4a1a16', .8), 0)
    for i in range(5):
        for j in range(5):
            if i in (0, 4) or j in (0, 4): x, y = cx+(i-2)*W/4*.96, cy+(j-2)*L_/4*.96; lathe([(0,0),(.36,0),(.36,.4),(.28,.46),(.27,1.0),(.33,1.05),(.27,1.12),(.24,2.2),(.33,2.28),(.27,2.36),(.40,2.6),(.46,2.75),(0,2.75)], (x,y,1.0), red, 8)
    for k, (w, h, z, m) in enumerate(((W+2.0,.28,3.95,red2),(W+1.5,.34,4.25,red),(W+1.9,.16,4.6,cream))): box((w, w, h), (cx, cy, z), m, .05)
    for i in range(26): t = i/25; [box((.22,.1,.34), (cx+(t-.5)*(W+1.7), cy-(W+1.75)/2, 4.85), cream, .03)]; box((.1,.22,.34), (cx+(W+1.75)/2, cy+(t-.5)*(W+1.7), 4.85), cream, .03)
    for i in range(9): w = (W+1.0)*(1-i/9.6); z = 4.75+i*.36; box((w, w, .2), (cx, cy, z+.1), cream, .06); box((w*.94, w*.94, .18), (cx, cy, z+.27), cream, .02)
    for i in range(0, 9, 2):
        w = (W+1.0)*(1-i/9.6); z = 4.75+i*.36+.2
        for sx, sy in ((0,-1),(1,0),(-1,-1),(1,-1),(1,1)): lathe([(0,.0),(.24,0),(.26,.1),(.16,.22),(.2,.3),(.05,.5),(0,.62)], (cx+sx*w/2*.96, cy+sy*w/2*.96, z), cream, 16)
    lathe([(.9,0),(1.0,.15),(.8,.35),(1.05,.6),(1.0,.8),(.5,1.0),(0,1.05)], (cx,cy,7.95), cream, 32); lathe([(0,.9),(.2,.92),(.36,1.12),(.34,1.3),(.12,1.5),(.17,1.56),(.05,1.9),(0,2.0)], (cx,cy,7.95), g, 28)
    # lamp towers, red and cream in turns
    for x, y in ((-.35, 13.4), (2.3, 14.2), (4.7, 15.2)):
        for i in range(6): s = 1.0-.085*i; box((.98*s, .98*s, .5), (x, y, .3+i*.68), cream, .03); box((1.42*s, 1.42*s, .16), (x, y, .62+i*.68), red, .03); [box((.16, .16, .12), (x+a*.62*s, y+b*.62*s, .74+i*.68), red2, .02) for a in (-1,1) for b in (-1,1)]
        dots([(x+a*.62*(1.0-.085*i), y+b*.62*(1.0-.085*i), .86+i*.68) for i in range(6) for a in (-1,1) for b in (-1,1)], .05, '#ffc45e', 14); box((.5,.5,.4), (x, y, 4.5), cream, .04); lathe([(0,0),(.16,.02),(.22,.18),(.1,.32),(0,.55)], (x, y, 4.7), g, 20)
    # flag on the tower
    top = 4.45+9.6; fl = 5.05; curve_obj([(1.2,22,top+4.2),(1.2,22,top+7.0)], .05, g); V, F = [], []
    for i in range(13):
        for j in (0, 1): V.append((1.2+i*.17, 22, top+6.9-(.12 if j == 0 else 1.5)*1+(i/12)*(-.62 if j == 0 else .62)))
    F = [(2*i, 2*i+1, 2*i+3, 2*i+2) for i in range(12)]; o = mesh('flag', V, F, plain('#ff7a1a', .7, 0, .1), smooth=True); w = o.modifiers.new('w', 'WAVE'); w.use_x, w.use_y = True, False; w.use_normal = False; w.height = .0; o.rotation_euler = (0, 0, .35); bake(o, 'rotation_euler', lambda t: np.array([0, .05*math.sin(t*5), .3+.18*math.sin(t*3.1)]), 2); o.data.transform(Matrix.Translation((-1.2, -22, 0))); o.location = (1.2, 22, 0)
    hills([(26,52,27,24),(48,60,34,28),(8,74,22,26),(-30,80,20,34)], ground('aerial_grass_rock', 'forrest_ground_01', 14, 6, '#a7bd74', '#98a868', .06), n=620, seed=6, s=(1.6, 2.6), yr=(29, 140), xr=(-70, 90)); scatter(plants('shrub_02'), [(x, 27+R_(int(x*9+900)).uniform(-1, 2), 0) for x in np.linspace(6, 34, 46)], 3, (1.2, 2.2))
    r = R_(6)   # marigold petals drift through the courtyard
    pv, pf, _ = petal(.05, .018, .4, 5, 3)
    for i in range(80): o = mesh('mg', pv, pf, plain(('#ff9a1f', '#ffc02e', '#f26a1b')[i % 3], .6), smooth=True); y = r.uniform(1, 12); x, z, p, v = r.uniform(-.6, .6)*y, r.uniform(.2, 5), r.uniform(0, 9), r.uniform(.4, .7); bake(o, 'location', lambda t: np.array([x+.3*math.sin(t*1.3+p), y, z-v*t]), 6); bake(o, 'rotation_euler', lambda t: np.array([t*2+p, p, t*1.4]), 6)
    camk([(0, (2.6, -3.6, 1.0), (-1.3, 20, 5.0)), (T, (-.2, .4, 1.9), (-1.3, 22, 8.2))], 25, 8, focus=[(0, 17), (T, 17)], e=lin, shake=.015); return dict(fog=('#cfe0ea', 60, 400, .4))
# =============================================================== Konkan river
def kayak(loc, rot):
    e = link(D.objects.new('kayak', None)); N = Nodes('hull'); s = N.n('SeparateXYZ'); N.l(N.coord('Object'), s.inputs[0]); wv = N.n('TexNoise'); wv.inputs['Scale'].default_value = 2.6; N.l(N.coord('Object'), wv.inputs[0]); f = N.n('Math', operation='MULTIPLY_ADD'); N.l(wv.outputs[0], f.inputs[0]); f.inputs[1].default_value = 1.6; N.l(s.outputs[0], f.inputs[2]); N.set(Base_Color=N.mix(N.ramp(f.outputs[0], .35, 1.15), srgb('#e8287f'), srgb('#2a9be0')), Roughness=.36, Coat_Weight=.15); nm = N.n('NormalMap'); nm.inputs[0].default_value = .5; N.l(N.tex(f'{PH}/plastered_wall_04_nor.jpg', N.mapped(1.4), True), nm.inputs[1]); N.set(Normal=nm.outputs[0]); 
    st = np.linspace(0, 1, 30); wd = lambda t: .43*max(0, math.sin(PI*(t*.94+.03)))**.55; up = lambda t: .22*abs(2*t-1)**3.2; sec = [(-1,.27),(-1.05,.22),(-.96,.05),(-.6,-.11),(0,-.15),(.6,-.11),(.96,.05),(1.05,.22),(1,.27),(.82,.265),(.70,.12),(0,.07),(-.70,.12),(-.82,.265),(-1,.27)]
    P = [sweep('hull', sec, [(lambda u, v, t=t: (-2.1+4.2*t, u*wd(t), v*(.75+.25*math.sin(PI*t))+up(t))) for t in st], N.m)]
    for x in (-.75, .95): P += [box((.07,.46,.34), (x+.2, 0, .30), plain('#22252c', .7, real=('terry_cloth', .3, .7)), .03, (0,-.28,0)), box((.5,.46,.06), (x-.12,0,.17), plain('#22252c', .7, real=('terry_cloth', .3, .7)), .03)]
    for x, tw in ((-1.0, .25), (.7, -.2)):
        c = Vector((x, 0, .34)); d = Vector((tw, 1, .10*(1 if tw > 0 else -1))).normalized(); P.append(curve_obj([c-d*1.0, c+d*1.0], .017, plain('#16181d', .4)))
        for g_ in (-1, 1): b = mesh('blade', *ico(1, 3), plain('#ffc21a', .3), smooth=True); b.location = c+d*g_*1.18; b.scale = (.095, .23, .02); b.rotation_euler = (math.radians(6*(1 if tw > 0 else -1)), .3, -tw); P.append(b)
    for o in P: o.parent = e
    e.rotation_euler = (0, 0, rot); return e
def dune_mat(): return ground('coast_sand_01', 'aerial_beach_01', 2.4, 9, '#e2bd8c', '#d8b487', .15, .5)
def w_kayak():
    T = DUR[0]; world('kloofendal_48d_partly_cloudy_puresky', 1.35, .6); sun(34, 222, 6.0, '#fff0d2'); mesh('w', [(-90,-20,0),(120,-20,0),(120,200,0),(-90,200,0)], [(0,1,2,3)], water('#4f7276', '#2b484f', 1.0, .30, .035))
    hh = lambda X, Y: np.maximum((1.5+2.3*fb(X, Y, 9, 4, 2)+1.7*np.exp(-((Y-26)/6)**2))*ease((-X-3.6+.16*(np.asarray(Y)-10)+1.8*np.sin(np.asarray(Y)*.16))/5), (2.0+2*fb(X, Y, 14, 4, 5))*ease((np.asarray(Y)-46-.25*np.abs(np.asarray(X)-8))/8))-.35; land((-60, 90), (2, 110), hh, dune_mat(), 460); h1 = lambda x, y: float(hh(np.array([x]), np.array([y]))[0]); r = R_(5)
    sh = lambda n, xr, yr, k, s, sd: scatter(plants(*k), [(x, y, h1(x, y)-.05) for x, y in zip(r.uniform(*xr, n), r.uniform(*yr, n)) if h1(x, y) > .12], sd, s, .08)
    sh(170, (-15, -3), (7, 40), ('shrub_02',), (.8, 1.7), 1); sh(60, (-26, -6), (10, 44), ('island_tree_01', 'island_tree_02'), (.7, 1.35), 2); sh(240, (-40, 60), (50, 70), ('shrub_02', 'island_tree_02'), (1.0, 2.0), 3); sh(500, (-12, -3), (6, 24), ('grass_medium_01_large', 'grass_medium_02'), (1.2, 2.4), 4); sh(16, (-50, 60), (56, 90), ('fir_tree_01_c',), (.5, .9), 5)
    pr = [palm(8.5, 1, 1.8), palm(10.5, 2, -1.2), palm(7, 3, 2.4)]; scatter(pr, [(-8.2, 14, h1(-8.2, 14)-.1), (-10.5, 19, h1(-10.5, 19)), (-7.2, 23, h1(-7.2, 23)-.1), (-12, 26, 1.2), (-9.5, 31, 1), (12, 60, 1.4), (15, 63, 1.4), (30, 66, 1.4), (-15, 21, 1.4)], 3, (.85, 1.1), .03)
    scatter(scans('namaqualand_boulder_0', sat=.6, val=1.0), [(x, y, h1(x, y)-.12) for x, y in zip(r.uniform(-8, -3.0, 34), r.uniform(7, 24, 34))], 7, (.15, .55), .2)
    k = kayak((0, 0, 0), .12); bake(k, 'location', lambda t: np.array([-1.0+.42*t, 8.6+.05*t, .06+.02*math.sin(t*2.2)])); bake(k, 'rotation_euler', lambda t: np.array([.03*math.sin(t*1.8), .012*math.sin(t*1.4), .10+.03*math.sin(t*.8)]))
    camk([(0, (-.9, 1.6, .75), (-.55, 9, 1.0)), (T, (.75, 2.7, 1.15), (.05, 11, 1.5))], 27, 4, focus=[(0, 8.3), (T, 7.0)], e=lin, shake=.03); return dict(fog=('#d5dfe6', 40, 260, .55))
# =============================================================== sunset water, the dance
def w_dance():
    T = DUR[0]; world('qwantani_sunset_puresky', 1.9, 0.4); sun(18, 232, 4.2, '#ffd2a0', 1.5); mesh('w', [(-120,-20,0),(120,-20,0),(120,26,0),(-120,26,0)], [(0,1,2,3)], water('#5b7a78', '#33504f', 1.1, .34, .03, rings=[(-.42, 5.6), (.42, 5.6)]))
    hh = lambda X, Y: np.where(np.asarray(Y) < 21, -.5+.7*ease((np.asarray(Y)-14.5)/6), .2+.05*(np.asarray(Y)-21))+.12*fb(X, Y, 5, 3, 4); land((-60, 60), (12, 40), hh, dune_mat(), 300); r = R_(7); scatter(scans('namaqualand_boulder_0', sat=.7, val=.9), [(x, 21.5+r.uniform(-2, 3), .05) for x in r.uniform(-17, 17, 40)], 2, (.25, .8), .2)
    hills([(-26,66,17,30),(16,72,24,34),(58,80,28,36),(-70,86,20,40)], ground('aerial_grass_rock', 'forrest_ground_01', 14, 6, '#9fb56c', '#98a868', .06), n=620, seed=8, s=(1.6, 2.7), yr=(28, 150)); scatter(plants('shrub_02'), [(x, 27+r.uniform(-1.4, 2), .4) for x in np.linspace(-26, 26, 110)], 4, (1.2, 2.4))
    pr = [palm(13, 4, 1.6), palm(15, 5, -1.9), palm(11, 6, 2.6)]; scatter(pr, [(5.6, 31, .5), (9.4, 33, .6), (-8.5, 32, .5), (-15, 36, 1), (17, 36, 1), (-4.8, 40, 1.5), (13, 44, 2)], 2, (.9, 1.1), .03)
    gl = glow('#ffc46a', 9); hp = heart2(34)   # floating lamps form a heart around the rings
    for i, (x, z) in enumerate(hp):
        X, Y = x*1.75, 5.75+z*2.15; o = lathe([(0,0),(.055,0),(.078,.04),(.066,.045),(.05,.02),(0,.02)], (X,Y,.01), plain('#9a5a34', .7), 14); f = mesh('f', *ico(1, 2), gl, smooth=True); f.location = (X, Y, .075); bake(f, 'scale', lambda t, i=i: np.array([.014, .014, .034+.006*math.sin(t*14+i*2)]), 2)
    for x, y in ((-.9, 4.6), (.9, 4.6), (0, 7)): L = D.lights.new('p', 'POINT'); L.energy = 5; L.color = srgb('#ffb35a')[:3]; L.shadow_soft_size = .3; l = link(D.objects.new('p', L)); l.location = (x, y, .35)
    camk([(0, (0, -1.0, 1.35), (0, 8, 1.15)), (T, (0, .6, 2.35), (0, 13, 1.75))], 25, 4, focus=[(0, 6.6), (T, 5.8)], e=lin, shake=.02); return dict(fog=('#f0b48c', 35, 260, .5))
# =============================================================== giant wheel
def w_wheel():
    T = DUR[0]; w = D.worlds.new('w'); bpy.context.scene.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = srgb('#1a1d42'); w.node_tree.nodes['Background'].inputs[1].default_value = .35; r = R_(3); box((120, 120, .1), (0, 30, -.05), scan('brown_mud_leaves_01', 3, '#6a625c', .6, .22), 0)
    H_, R1 = 10.2, 8.6; cy = 24; e = link(D.objects.new('wheel', None)); e.location = (0, cy, H_); st = plain('#cfd6e2', .35, .6); n = 14; O = []
    circ = lambda R, y, k=96: [(R*math.cos(a), y, R*math.sin(a)) for a in np.linspace(0, 2*PI, k, endpoint=False)]
    for y in (-.75, .75):
        O += [curve_obj(circ(R1, y), .07, st, True), curve_obj(circ(R1*.62, y), .05, st, True)]
        for i in range(n): a = i*2*PI/n; O.append(curve_obj([(0,y*.6,0),(R1*math.cos(a),y,R1*math.sin(a))], .045, st)); b = a+PI/n; O.append(curve_obj([(R1*.62*math.cos(a),y,R1*.62*math.sin(a)),(R1*math.cos(b),y,R1*math.sin(b)),(R1*.62*math.cos(a+2*PI/n),y,R1*.62*math.sin(a+2*PI/n))], .03, st))
    y = -.86; pt = lambda R, a: (R*math.cos(a), y, R*math.sin(a)); O.append(dots([pt(R1+.12, a) for a in np.linspace(0, 2*PI, 120, endpoint=False)], .075, '#ffd07a', 12)); O.append(dots([pt(R1*.62, a) for a in np.linspace(0, 2*PI, 72, endpoint=False)], .06, '#ff5fa2', 11))
    for i in range(n): O.append(dots([pt(q, i*2*PI/n) for q in np.linspace(1.0, R1-.4, 17)], .055, ('#5fd0ff', '#ff5fa2', '#ffd07a')[i % 3] if i < 12 else '#8affc0', 11))
    O.append(dots([pt(q, a) for q in (.35, .7) for a in np.linspace(0, 2*PI, 16)], .06, '#fff0c0', 14)); O.append(curve_obj([(0,-1.5,0),(0,1.5,0)], .3, st))
    for o in O: o.parent = e
    ph = lambda t: .30*t; bake(e, 'rotation_euler', lambda t: np.array([0, -ph(t), 0]))
    for i in range(n):
        c = link(D.objects.new('cab', None)); col = ('#e23a4e', '#2f7fe0', '#f5b521', '#2fae6a', '#b04fd8', '#ef7a2c', '#25b7c4')[i % 7]; m = plain(col, .3, 0, .22, Coat_Weight=.5); K = [lathe([(0,-1.35),(.35,-1.33),(.62,-1.15),(.70,-.85),(.66,-.80),(.55,-1.05),(0,-1.15)], (0,0,0), m, 24), lathe([(.85,-.12),(.8,-.02),(.4,.16),(0,.26),(0,.18),(.82,-.12)], (0,0,0), m, 24), dots([(.84*math.cos(a), .84*math.sin(a), -.1) for a in np.linspace(0, 2*PI, 18, endpoint=False)], .035, '#ffe2a0', 12)]+[curve_obj([(.62*math.cos(a), .62*math.sin(a), -.85), (.7*math.cos(a), .7*math.sin(a), -.08)], .02, st) for a in np.linspace(0, 2*PI, 6, endpoint=False)]
        for o in K: o.parent = c
        a0 = i*2*PI/n; bake(c, 'location', lambda t, a0=a0: np.array([R1*math.cos(a0+ph(t)), cy, H_+R1*math.sin(a0+ph(t))-.1])); bake(c, 'rotation_euler', lambda t, a0=a0: np.array([0, .06*math.sin(t*2+a0*3), 0]), 2)
    for s in (-1, 1):
        for y in (-1.3, 1.3): curve_obj([(s*4.6, cy+y*1.6, 0), (0, cy+y, H_)], .17, plain('#3f79b8', .4, .3)); 
        dots([(s*4.6*(1-t), cy-1.3*1.6*(1-t)-1.3*t-.2, H_*t) for t in np.linspace(.03, .95, 34)], .06, '#ff8a3a', 11)
    # stalls with stripes and string lights
    for i, x in enumerate((-9.5, -6.2, -3.0, 3.2, 6.4, 9.6)):
        y = 15+.8*(i % 2); A = plain(('#c8343a', '#2f6fc0', '#e2a02e')[i % 3], .85, real=('terry_cloth', .6, .8)); W_ = plain('#efe6d6', .85, real=('terry_cloth', .6, .8)); [box((.06,.06,2.3), (x+a, y+b, 1.15), W_, 0) for a in (-1.2,1.2) for b in (-.9,.9)]; box((2.4,.6,1.0), (x, y-.7, .5), A, .02); box((2.5,.1,2.2), (x, y+.9, 1.1), plain('#5a3a2a', .8), 0)
        for k in range(8): u0, u1 = x-1.4+k*.35, x-1.4+(k+1)*.35; mesh('aw', [(u0,y-1.35,2.15),(u1,y-1.35,2.15),(u1,y,2.95),(u0,y,2.95)], [(0,1,2,3)], A if k % 2 else W_)
        L = D.lights.new('p', 'POINT'); L.energy = 95; L.color = srgb('#ffc27a')[:3]; L.shadow_soft_size = .2; l = link(D.objects.new('p', L)); l.location = (x, y-.2, 1.9); dots([(x+r.uniform(-1,1), y-.7+r.uniform(-.2,.2), 1.08) for _ in range(16)], .09, ('#ff7aa8', '#ffd35e', '#7ad6ff')[i % 3], .8, sub=2)
    for a, b, h in (((-11,13),(-1.2,11),4.2), ((1.2,11),(11,13),4.2), ((-10,9),(0,7.5),4.6), ((0,7.5),(10,9),4.6)): t = np.linspace(0, 1, 30); dots(np.c_[a[0]+(b[0]-a[0])*t, a[1]+(b[1]-a[1])*t, h-1.0*4*t*(1-t)], .045, '#ffd48a', 16)
    dots([(r.uniform(-120, 120), 90+r.uniform(0, 60), r.uniform(1, 9)) for _ in range(300)], .22, '#ffbf78', 8); firs([(r.choice([-1,1])*r.uniform(12, 30), r.uniform(30, 44), 0) for _ in range(26)], (.5, .9))
    area((0, 6, 9), (0, 24, 8), 500, 5, '#a8b8ff')
    camk([(0, (-2.6, 1.0, 1.25), (-.4, 24, 6.4)), (T, (1.0, 4.4, 1.7), (.2, 24, 9.0))], 24, 4, focus=[(0, 20), (T, 18)], e=lin, shake=.02)
# =============================================================== tunnel of lights
def w_lights():
    T = DUR[0]; w = D.worlds.new('w'); bpy.context.scene.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = srgb('#1a1424'); w.node_tree.nodes['Background'].inputs[1].default_value = .4; r = R_(2); g = gold('#e8b04a', .22); L_ = 34; HW, H_ = 1.75, 3.3
    box((60, 90, .1), (0, 30, -.05), scan('marble_01', 1.6, '#4a4038', 0, .08, coat=.6), 0)
    for i in range(18): y = i*2.0; [box((.09,.09,H_), (s*HW, y, H_/2), g, .01) for s in (-1, 1)]; box((HW*2+.09,.09,.09), (0, y, H_), g, .01)
    for s in (-1, 1): [box((.07, L_, .07), (s*HW, L_/2, z), g, .01) for z in (.12, H_)]
    P = []; wire = plain('#d8cdb8', .6)
    for s in (-1, 1): P += [(s*HW, z) for z in np.linspace(.35, H_-.12, 13)]
    P += [(x, H_) for x in np.linspace(-HW+.15, HW-.15, 14)]
    pts = []
    for x, z in P:
        q = lambda y: z-(.05*math.sin((y % 2)/2*PI)); curve_obj([(x, y, q(y)) for y in np.linspace(-1, L_, 100)], .003, wire, res=1); pts += [(x+r.normal(0,.012), y+r.uniform(-.03,.03), q(y)-.02) for y in np.arange(-1, L_, .19)]
    pts = np.array(pts); m = r.uniform(0, 1, len(pts)); far = 1+np.clip(pts[:, 1], 0, 40)*.02
    for k in range(3):   # three groups twinkle in turn
        for c, a, b in (('#ffd690', 0, .82), ('#cfeaff', .82, 1.0)): q = (m >= a)&(m < b)&(r.integers(0, 3, len(m)) == k) if False else (m >= a)&(m < b)&((np.arange(len(m)) % 3) == k); o = dots(pts[q], .0125*far[q], c, 20); N = o.data.materials[0].copy(); o.data.materials[0] = N; b_ = N.node_tree.nodes['Principled BSDF'].inputs['Emission Strength']; [(setattr(b_, 'default_value', 17+9*math.sin(f/30*5+k*2.1)), b_.keyframe_insert('default_value', frame=f+1)) for f in range(0, int(T*30)+5, 3)]
    for i in range(9): area((0, 1+i*4, H_-.1), (0, 1+i*4, 0), 55, 2.6, '#ffcf8c', 3.6)
    for s in (-1, 1):   # wrapped trees outside
        for i in range(8):
            x, y = s*r.uniform(3.4, 5.5), 2+i*4+r.uniform(-1, 1); Q = []
            for b in range(16): a, up = r.uniform(0, 2*PI), r.uniform(.5, 1.1); Q += [(x+math.cos(a)*t*1.5, y+math.sin(a)*t*1.5, 1.1+t*up*2.4) for t in np.linspace(0, 1, 20)]
            Q += [(x+.07*math.cos(t*60), y+.07*math.sin(t*60), t*1.15) for t in np.linspace(0, 1, 40)]; dots(Q, .02, '#ffc960', 15)
    gh = giftheart(.85, (0, 27, 1.75)); bake(gh, 'rotation_euler', lambda t: np.array([0, 0, .5*math.sin(t*1.6)]), 2); area((0, 23, 2.2), (0, 27, 1.7), 260, 1.2, '#fff0e6')
    camk([(0, (.0, .3, 1.35), (0, 12, 1.75)), (T, (0, 14.5, 1.55), (0, 27, 1.72))], 24, 2.8, focus=[(0, 7), (T, 11)], e=lin, shake=.02)
