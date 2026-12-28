"""Sets and props of the bhau-kamavar reel: family home, wholesale grocery (inside + front), sacks, wall clock, attendance board, ID cards, splitting family photo, model house/shop.
Builds on the kit of reels/boring-business/blender/sets.py (which itself uses reels/jcb-hisab/blender)."""
import sys, os, importlib.util
_h = os.path.dirname(os.path.abspath(__file__)); _s = importlib.util.spec_from_file_location('bbsets', _h+'/../../boring-business/blender/sets.py'); BB = importlib.util.module_from_spec(_s); sys.modules['bbsets'] = BB; _s.loader.exec_module(BB)
from bbsets import *
from mathutils import Matrix, Quaternion, Euler
from PIL import Image, ImageDraw, ImageFont
HERE = _h; UI = os.path.join(HERE, '../ui'); LAB = os.path.join(AS, 'labels'); Ft = lambda s, w=600: ImageFont.truetype(os.path.join(AS, 'fonts', f'Anek-{w}.ttf'), s); dv = lambda q: str(q).translate(str.maketrans('0123456789', '०१२३४५६७८९'))
def _print():
    p = os.path.join(LAB, 'carton_maal.png')
    if not os.path.exists(p):
        im = Image.new('RGBA', (512, 256), (60, 34, 16, 0)); d = ImageDraw.Draw(im); c = (60, 34, 16, 215)
        for x in (60, 150): d.polygon([(x, 60), (x+36, 110), (x+13, 110), (x+13, 190), (x-13, 190), (x-13, 110), (x-36, 110)], fill=c)
        d.rectangle([20, 205, 190, 215], fill=c); d.rounded_rectangle([250, 60, 490, 205], 14, outline=c, width=7); d.text((370, 135), 'किराणा', font=Ft(66, 700), fill=c, anchor='mm'); im.save(p)
    return p
BB.print_tex = _print
P = people.person
# ------------------------------------------------------------------ people helpers
def walk(who, clip, loc, rot, start, nf, phase=0, speed=1.0):
    """avatar walking in a straight line for nf frames: the root motion of the clip goes smoothly onto the parent empty (so carried props follow)"""
    e, a, o = P(who, clip, loc, rot, 1, 0); drv = D().objects[a['drv']]; st = drv.animation_data.nla_tracks[0].strips[0]; L = st.action_frame_end-st.action_frame_start; st.repeat = 12; st.scale = 1/speed; s0 = start-phase; T = L/speed
    st.frame_start = 1; M = []; n = int(math.ceil(L))
    for k in range(n+1): q = min(k, L); f = 1+q/speed; C.scene.frame_set(int(f), subframe=f-int(f)); M.append(drv.matrix_local.copy() if k < n else None)
    e0 = 1+(L-.02)/speed; C.scene.frame_set(int(e0), subframe=e0-int(e0)); M[n] = drv.matrix_local.copy(); st.frame_start = s0
    v = M[n].translation.y-M[0].translation.y; vx = M[n].translation.x-M[0].translation.x
    for c in list(a.constraints): a.constraints.remove(c)
    a.parent = e; a.matrix_parent_inverse = Matrix(); a.rotation_mode = 'QUATERNION'; pq = None; R = Matrix.Rotation(rot, 3, 'Z')
    for f in range(int(start)-2, int(start+nf)+3):
        k = ((f-s0)/T % 1.0)*L; i = min(int(k), n-1); t = k-i; A, B_ = M[i], M[i+1]; p = A.translation.lerp(B_.translation, t); q = A.to_quaternion().slerp(B_.to_quaternion(), t); u = k/L; p.y -= M[0].translation.y+v*u; p.x -= M[0].translation.x+vx*u
        if pq and pq.dot(q) < 0: q.negate()
        pq = q.copy(); a.location = p; a.rotation_quaternion = q; a.scale = A.to_scale(); a.keyframe_insert('location', frame=f); a.keyframe_insert('rotation_quaternion', frame=f)
        e.location = Vector(loc)+R@Vector((0, v*(f-start)/T, 0)); e.keyframe_insert('location', frame=f)
    J.linear(e); J.linear(a); return e, a, o
def look(a, rot, pitch=0, yaw=0, neck=.45):
    """turn head (+ neck) on top of the clip: pitch > 0 looks down, yaw > 0 turns to the avatar's left"""
    for bn, k in (('Bip01 Head', 1-neck), ('Bip01 Neck', neck)):
        if bn not in a.pose.bones: continue
        m = Matrix.Rotation(rot, 3, 'Z')@Euler((pitch*k, 0, yaw*k)).to_matrix()@Matrix.Rotation(-rot, 3, 'Z'); t = empty('lk'); t.rotation_euler = m.to_euler(); 
        # face bones copy world rotation from the clip too, so lips/jaw/eyes must get the same turn as the head
        for b in [a.pose.bones[bn]]+(list(a.pose.bones[bn].children_recursive) if bn.endswith('Head') else []): c = b.constraints.new('COPY_ROTATION'); c.target = t; c.mix_mode = 'BEFORE'
def badge(a, col='#e08a2a'):
    """staff ID card on the chest, follows the spine"""
    b = next((n for n in ('Bip01 Spine2', 'Bip01 Spine1', 'Bip01 Spine') if n in a.pose.bones), None); C.view_layer.update(); return b
def in_hand(a, side='R'):
    e = empty('hand'); c = e.constraints.new('COPY_LOCATION'); c.target = a; c.subtarget = f'Bip01 {side} Hand'; return e
def bag(a, side='R', col='#8a4b2a', rot=0):
    """shoulder/hand bag hanging from the hand"""
    e = in_hand(a, side); e.rotation_euler = (0,0,rot); m = simple(col, .6, name='bag'+col); box('bg', (.12,.34,.24), (0,.0,-.31), m, e, .03); box('bf', (.125,.345,.02), (0,0,-.20), simple('#2b1d14', .6, name='bagd'), e, .008)
    for x in (-.035,.035): tube('bh', [(x,-.09,-.20),(x,-.06,-.07),(x,.06,-.07),(x,.09,-.20)], .008, simple('#2b1d14', .6, name='bagd'), e, 3)
    return e
def grip(e, a, rot, frame, off, size, spread=.028, back=.05, up=.11):
    """both hands pressed on the sides of a box that rides with the chest. off = box bottom centre in the avatar's own frame at `frame`; returns the carrier empty and the box position in it"""
    C.scene.frame_set(int(frame)); dg = C.evaluated_depsgraph_get(); ae = a.evaluated_get(dg); mw = ae.matrix_world; R = Matrix.Rotation(-rot, 3, 'Z')
    hd = lambda n: mw@ae.pose.bones['Bip01 '+n].head; sp = hd('Spine2'); W0 = e.evaluated_get(dg).matrix_world@Vector(off); B = R@(W0-sp)
    cr = empty('cr'); cr.rotation_euler = (0,0,rot); c = cr.constraints.new('COPY_LOCATION'); c.target = a; c.subtarget = 'Bip01 Spine2'
    def aim(b, child, tgt):
        v = b.bone.matrix_local.inverted()@child.bone.head_local; i = max(range(3), key=lambda q: abs(v[q])); c = b.constraints.new('DAMPED_TRACK'); c.target = tgt; c.track_axis = ('TRACK_' if v[i] > 0 else 'TRACK_NEGATIVE_')+'XYZ'[i]
    for sd, s in (('L', 1), ('R', -1)):
        U, F_, H = (a.pose.bones[f'Bip01 {sd} {n}'] for n in ('UpperArm', 'Forearm', 'Hand'))
        for b in [U]+list(U.children_recursive):
            for c in list(b.constraints): b.constraints.remove(c)
        S = R@(hd(f'{sd} UpperArm')-sp); l1 = (hd(f'{sd} Forearm')-hd(f'{sd} UpperArm')).length; l2 = (hd(f'{sd} Hand')-hd(f'{sd} Forearm')).length
        W = B+Vector((s*(size[0]/2+spread), back, up)); D_ = W-S; d = min(D_.length, (l1+l2)*.985); u = D_.normalized(); W = S+u*d; k = (l1*l1-l2*l2+d*d)/(2*d); h = math.sqrt(max(0, l1*l1-k*k)); p = Vector((s*.30, .55, -1)); p = (p-u*p.dot(u)).normalized()
        E = empty('el', S+u*k+p*h, cr); T = empty('wr', W, cr); G = empty('fg', W+Vector((-s*.025, -.30, .02)), cr); aim(U, F_, E); aim(F_, H, T); aim(H, next(c for c in H.children if 'Finger2' in c.name), G)
    return cr, B
def texting(e, a, start, off=70, clip='m_cell_phone_textmessage'):
    """arms and hands from the texting clip on top of whatever the body does; phone in the right hand"""
    o2, a2 = people.imp(f'{people.P}/anim/{clip}.fbx'); drv = next(o for o in o2 if o.type == 'ARMATURE'); act = next(x for x in a2 if x.name.startswith('Bip01') and 'Footsteps' not in x.name)
    for o in o2:
        if o != drv: D().objects.remove(o, do_unlink=True)
    drv.parent = e; drv.hide_render = True; ad = drv.animation_data; slot = ad.action_slot; ad.action = None
    for t in list(ad.nla_tracks): ad.nla_tracks.remove(t)
    st = ad.nla_tracks.new().strips.new('c', 1, act)
    try: st.action_slot = slot
    except Exception: pass
    st.action_frame_start = act.frame_range[0]+off; st.action_frame_end = act.frame_range[1]; st.frame_start = start; st.extrapolation = 'HOLD'
    for b in a.pose.bones:
        if ' R ' in b.name and any(k in b.name for k in ('Clavicle', 'UpperArm', 'Forearm', 'Hand', 'Finger')):
            for c in b.constraints:
                if c.type == 'COPY_ROTATION' and c.target and c.target.type == 'ARMATURE': c.target = drv
    return drv
def hold_phone(e, a, z=.93, y=-.36, screen=None):
    p = empty('ph', (0,y,z), e, (-.75,0,0)); box('b', (.078,.010,.16), (0,0,0), simple('#1b1d21', .25, .8, name='phb'), p, .006); box('s', (.070,.002,.148), (0,.0055,0), emis('#bcd6ff', 2.2), p, .001); l = light('AREA', (0,.02,0), .9, '#bcd6ff', .10, None, p); l.rotation_euler = (PI/2,0,PI); hold(a, p, (.055,.02,-.05), (-.055,.02,-.05)); return p
# ------------------------------------------------------------------ grocery stock
def jute(col='#c2a06a'):
    def f():
        n = N('jute'); v = n.coord('Object'); c = n.mix(n.ramp(n.noise(5, 5, .6, v), .35, .75), srgb(col), srgb('#a5834f')); w = n.add('TexWave', wave_type='BANDS', bands_direction='Z'); w.inputs['Scale'].default_value = 60; w.inputs['Distortion'].default_value = 1.2; n.set(w.inputs['Vector'], v); w2 = n.add('TexWave', wave_type='BANDS', bands_direction='X'); w2.inputs['Scale'].default_value = 60; w2.inputs['Distortion'].default_value = 1.2; n.set(w2.inputs['Vector'], v)
        c = n.mix(n.math('MULTIPLY', w.outputs[1], .22), c, srgb('#5f4526')); n.p(Base_Color=c, Roughness=.95, Specular_IOR_Level=.1); n.bump(n.math('ADD', w.outputs[1], w2.outputs[1]), .35, .004); return n.m
    return mat(('jute', col), f)
SK = [('साखर','#d9d4c4','#b3261e'), ('गहू','#c2a06a','#3a2a18'), ('तांदूळ','#e3ddcb','#1f5f3a'), ('डाळ','#c9a873','#7a2a12')]
def sack_mesh(k=0):
    """standing sack .50 x .30 x .80, flat enough on the front for the print"""
    key_ = ('sack', k)
    if key_ in MESHC and MESHC[key_].name in D().meshes: return MESHC[key_]
    nm, c, ink = SK[k]; r = np.random.default_rng(k+3); V, Fc = [], []; A, Z = 44, 18; ph = r.uniform(0, 6, 6)
    for j in range(Z+1):
        t = j/Z; z = .72*t; w = .25*(1-.16*max(0, .12-t)/.12*2.2)*(1+.05*math.sin(PI*t))*(1-(max(0, t-.85)/.15)**2*.05); d = .155*(1-(max(0, t-.70)/.30)**2*.62)*(1-.3*max(0, .08-t)/.08)
        for i in range(A):
            a_ = 2*PI*i/A; cx, sy = math.cos(a_), math.sin(a_); q = .42; x = w*abs(cx)**q*(1 if cx > 0 else -1); y = d*abs(sy)**(q+.25)*(1 if sy > 0 else -1); b = .007*math.sin(a_*3+ph[0]+t*5)+.006*math.sin(t*11+ph[1]+a_*2); V.append((x*(1+b*2), y*(1+b*2), z))
    for j in range(Z):
        for i in range(A): Fc.append((j*A+i, j*A+(i+1) % A, (j+1)*A+(i+1) % A, (j+1)*A+i))
    Fc += [tuple(range(A))[::-1], tuple(Z*A+i for i in range(A))]; e = empty('sk'); m = jute(c); mesh('s', V, Fc, m, e); box('top', (.45,.030,.06), (0,0,.740), m, e, .010); box('sew', (.44,.030,.006), (0,0,.728), simple('#f4efe2', .9, name='sew'), e, .001)
    p = os.path.join(LAB, f'sack_{k}.png')
    if not os.path.exists(p):
        im = Image.new('RGBA', (600, 640), (*Image.new('RGB', (1, 1), ink).getpixel((0, 0)), 0)); d = ImageDraw.Draw(im); d.ellipse([60, 40, 540, 520], outline=ink, width=14); d.text((300, 250), nm, font=Ft(150 if len(nm) < 5 else 125, 700), fill=ink, anchor='mm'); d.text((300, 380), '५० किलो', font=Ft(80, 600), fill=ink, anchor='mm'); im.save(p)
    for s in (-1, 1): card(p, .32, .34, (0,s*.166,.36), (PI/2,0,0 if s < 0 else PI), e, alpha=True, rough=.95)
    C.view_layer.update(); bake(e); o = e.children[0]; MESHC[key_] = o.data; D().objects.remove(o); D().objects.remove(e); return MESHC[key_]
def sack(loc, rot=0, k=0, parent=None, lie=False, s=1.0, tilt=0):
    """lie: on its back, print up, long side along local x"""
    o = link(D().objects.new('sack', sack_mesh(k)), parent); o.location = loc; o.scale = (s,)*3; o.rotation_euler = (tilt,0,rot)
    if lie: o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = Matrix.Rotation(rot, 3, 'Z').to_quaternion()@Matrix.Rotation(PI/2, 3, 'Y').to_quaternion()@Matrix.Rotation(PI/2, 3, 'Z').to_quaternion(); o.location = Vector(loc)+Matrix.Rotation(rot, 3, 'Z')@Vector((-.40*s,0,.135*s))
    return o
def sack_pile(x, y, n=5, k=0, rot=0, cols=2, z=0, seed=0):
    """lying sacks, alternating a little"""
    r = np.random.default_rng(seed); out = []
    for i in range(n):
        for c in range(cols): out.append(sack((x+(c-(cols-1)/2)*.80+r.normal(0,.015), y+r.normal(0,.012), z+i*.235), rot+r.normal(0,.03), k, None, True))
    return out
GOODS = ['#c0392b','#e0a030','#2f7d5b','#2d5a9a','#e8dcc0','#7a3b8c','#d9672a','#1f8a8a']
def good_mesh(kind, c):
    k = ('good', kind, c)
    if k in MESHC and MESHC[k].name in D().meshes: return MESHC[k]
    e = empty('gd'); m = simple(c, .35, coat=.3, name='gd'+c); w = simple('#f3ecdc', .5, name='gdw')
    if kind == 'tin': box('b', (.23,.23,.34), (0,0,.17), simple('#c9ccd0', .28, .85, name='tin'), e, .012); box('l', (.232,.232,.20), (0,0,.16), m, e, .010); box('l2', (.234,.234,.05), (0,0,.17), w, e, .008); cyl('cp', (.06,.05,.34), (.06,.05,.355), .025, w, e, 14)
    elif kind == 'jar': revolve('j', [(.001,0),(.075,0),(.08,.02),(.08,.17),(.06,.20),(.001,.20)], m, e, 22, axis='Z'); revolve('c', [(.001,.20),(.066,.20),(.066,.235),(.001,.235)], w, e, 22, axis='Z'); revolve('lb', [(.0805,.05),(.0815,.055),(.0815,.135),(.0805,.14)], w, e, 22, axis='Z')
    elif kind == 'pack': box('b', (.15,.07,.22), (0,0,.11), m, e, .014); box('l', (.152,.072,.07), (0,0,.12), w, e, .010)
    else: box('b', (.26,.18,.13), (0,0,.065), m, e, .006); box('l', (.262,.182,.045), (0,0,.065), w, e, .004)
    C.view_layer.update(); bake(e); o = e.children[0]; MESHC[k] = o.data; D().objects.remove(o); D().objects.remove(e); return MESHC[k]
def shelf(loc, rot=0, w=1.7, levels=5, h=2.35, d=.42, seed=0, fill=.95, col='#7a5233'):
    """wooden wall rack filled with groceries"""
    e = empty('shelf', loc, None, (0,0,rot)); m = WOOD(col, 1.4, .5); r = np.random.default_rng(seed)
    for x in (-w/2, w/2): box('u', (.04,d,h), (x,0,h/2), m, e, .004)
    box('bk', (w,.02,h), (0,d/2,h/2), WOOD('#8e6846', .9, .6), e, 0); dz = (h-.10)/levels
    for i in range(levels+1): box('s', (w,d,.03), (0,0,.08+i*dz), m, e, .004)
    for i in range(levels):
        x = -w/2+.05
        while x < w/2-.14:
            kd = ('tin','box','jar','pack','jar','pack')[int(r.integers(6))] if i else ('tin','box')[int(r.integers(2))]; W = {'tin':.25,'jar':.175,'pack':.165,'box':.275}[kd]; c = GOODS[int(r.integers(len(GOODS)))]; n = int(r.integers(1, 4))
            for q in range(n):
                if x+W > w/2-.03: break
                if r.uniform() < fill:
                    for y in (-.06,.10) if kd in ('jar','pack') else (0,):
                        o = link(D().objects.new('gd', good_mesh(kd, c)), e); o.location = (x+W/2, y-.02, .096+i*dz); o.rotation_euler = (0,0,r.normal(0,.05))
                        if kd == 'box' and dz > .30 and r.uniform() < .7: o2 = link(D().objects.new('gd', good_mesh(kd, c)), e); o2.location = (x+W/2+r.normal(0,.006), y-.02, .096+i*dz+.131)
                x += W
            x += .01
    return e
def clock(loc, rot=(0,0,0), R=.24, parent=None, t0=(9,0)):
    """wall clock facing local -y; returns (empty, set(frame, hours))"""
    e = empty('clock', loc, parent, rot); revolve('rim', [(R*.94,-.035),(R*1.0,-.045),(R*1.07,-.03),(R*1.08,.02),(R*.94,.02)], simple('#a32a1e', .25, coat=.6, name='crim'), e, 72, axis='Y'); p = os.path.join(LAB, 'clockface2.png')
    if not os.path.exists(p):
        im = Image.new('RGB', (1200, 1200), '#f7f3e8'); d = ImageDraw.Draw(im)
        for i in range(60): a = i*PI/30; r0 = 520 if i % 5 else 490; d.line([600+r0*math.sin(a), 600-r0*math.cos(a), 600+555*math.sin(a), 600-555*math.cos(a)], fill='#26282c', width=6 if i % 5 else 16)
        for i in range(1, 13): a = i*PI/6; d.text((600+405*math.sin(a), 606-405*math.cos(a)), dv(i), font=Ft(135, 700), fill='#1c1d20', anchor='mm')
        k = Image.new('L', (1200, 1200), 0); ImageDraw.Draw(k).ellipse([2, 2, 1198, 1198], fill=255); im.putalpha(k); im.save(p)
    f = card(p, R*2*.99, R*2*.99, (0,-.005,0), (PI/2,0,0), e, rough=.6, alpha=True); K = BLK()
    hh = empty('hh', (0,-.016,0), e); box('h', (R*.075,.006,R*.55), (0,0,R*.22), K, hh, .002); mh = empty('mh', (0,-.024,0), e); box('m', (R*.05,.005,R*.80), (0,0,R*.33), K, mh, .002); cyl('hub', (0,-.034,0), (0,-.01,0), R*.055, simple('#a32a1e', .3, name='chub'), e, 20)
    def st(fr, h):
        hh.rotation_euler = (0, h/12*2*PI, 0); mh.rotation_euler = (0, h*2*PI, 0)
        if fr is not None: hh.keyframe_insert('rotation_euler', frame=fr); mh.keyframe_insert('rotation_euler', frame=fr)
    st(None, t0[0]+t0[1]/60); return e, st, (hh, mh)
def round_mask_fix(*_): pass
def tick(loc, parent, s=1.0, col='#2f9e58', rot=(0,0,0)):
    e = empty('tk', loc, parent, rot); G = simple(col, .5, name='tick'+col); box('a', (.022*s,.065*s,.004), (-.030*s,-.012*s,0), G, e, .001, rot=(0,0,.70)); box('b', (.022*s,.115*s,.004), (.020*s,.010*s,.0012), G, e, .001, rot=(0,0,-.60)); return e
def cross(loc, parent, s=1.0, col='#d3322a'):
    e = empty('cx', loc, parent); G = simple(col, .5, name='cross'); [box('a', (.022*s,.12*s,.004), (0,0,.0006*q), G, e, .001, rot=(0,0,q)) for q in (PI/4,-PI/4)]; return e
def hajeri(loc, rot=(PI/2,0,0), parent=None):
    """attendance board (हजेरी): 3 rows x 6 days; returns (empty, cell(row, day) -> xyz)"""
    W, H = 1.12, 1.04; p = os.path.join(LAB, 'hajeri4.png'); PX = 1100; cx = lambda j: .36+(j+.5)*(W-.38)/5; cy = lambda i: .37+(i+.5)*.215
    if not os.path.exists(p):
        im = Image.new('RGB', (int(W*PX), int(H*PX)), '#f7f4ea'); d = ImageDraw.Draw(im); q = lambda v: int(v*PX); d.rectangle([0, 0, q(W), q(.20)], fill='#1f4d8c'); d.text((q(W/2), q(.118)), 'हजेरी', font=Ft(150, 700), fill='#ffffff', anchor='mm')
        for j, s in enumerate(('सोम','मंगळ','बुध','गुरु','शुक्र')): d.text((q(cx(j)), q(.285)), s, font=Ft(60, 600), fill='#4b4a45', anchor='mm')
        for i, s in enumerate(('स्टाफ १','स्टाफ २','भाऊ')): d.text((q(.04), q(cy(i))), s, font=Ft(88, 700), fill='#16181a' if i < 2 else '#a8281f', anchor='lm')
        for y in (.37,.585,.80,1.015): d.line([q(.02), q(y), q(W-.02), q(y)], fill='#b9b3a0', width=4)
        for j in range(6): x = .36+j*(W-.38)/5; d.line([q(x), q(.22), q(x), q(1.015)], fill='#cfc9b6', width=3)
        im.save(p)
    e = empty('haj', loc, parent, rot); card(p, W, H, (0,0,.012), (0,0,0), e, rough=.45); A = simple('#b9bdc1', .3, .9, name='alu')
    for a in ((W+.05,.035,.03,0,H/2),(W+.05,.035,.03,0,-H/2),(.035,H+.05,.03,W/2,0),(.035,H+.05,.03,-W/2,0)): box('fr', a[:3], (a[3],a[4],.006), A, e, .006)
    return e, lambda i, j: (-W/2+cx(j), H/2-cy(i), .016)
def idtex(top, name, line, col):
    import hashlib
    p = os.path.join(LAB, 'id_'+hashlib.md5(repr((top, name, line, col, 2)).encode()).hexdigest()[:10]+'.png')
    if not os.path.exists(p):
        im = Image.new('RGB', (640, 900), '#fbf9f2'); d = ImageDraw.Draw(im); d.rectangle([0, 0, 640, 190], fill=col); d.text((320, 105), top, font=Ft(84, 700), fill='#ffffff', anchor='mm'); d.rounded_rectangle([170, 240, 470, 570], 24, fill='#dfe5e8'); d.ellipse([255, 285, 385, 425], fill='#7f8d96'); d.pieslice([205, 440, 435, 700], 180, 360, fill='#7f8d96'); d.rectangle([165, 571, 475, 710], fill='#fbf9f2')
        d.text((320, 655), name, font=Ft(92, 700), fill='#16181a', anchor='mm'); d.text((320, 768), line, font=Ft(54, 500), fill='#4b4a45', anchor='mm'); d.rectangle([0, 860, 640, 900], fill=col); im.save(p)
    return p
def idcard(loc, rot=0, top='स्टाफ', name='स्टाफ १', line='रोज वेळेत', col='#1f6b4a', parent=None, s=1.0, strap=True, side=1):
    """ID card lying on a table with its lanyard"""
    e = empty('id', loc, parent, (0,0,rot)); w, h = .16*s, .225*s; box('b', (w+.006,h+.006,.004), (0,0,.002), simple('#e9eef0', .15, coat=1, name='idp'), e, .002); card(idtex(top, name, line, col), w, h, (0,0,.0046), (0,0,0), e, rough=.25); box('cl', (.026*s,.02*s,.007), (0,h/2+.006,.004), STEEL(), e, .002)
    if strap: q = side; tube('ln', [(-.004,h/2+.012,.005),(-.05*q,h/2+.10,.004),(-.01*q,h/2+.20,.004),(.10*q,h/2+.17,.006),(.11*q,h/2+.07,.004),(.004,h/2+.012,.007)], .0052, simple(col, .7, name='ln'+col), e, 6)
    return e
# ------------------------------------------------------------------ home
def frame_pic(png, w, h, loc, rot=(PI/2,0,0), parent=None, m='#5b3520'):
    e = empty('pic', loc, parent, rot); card(png, w, h, (0,0,.008), (0,0,0), e, rough=.3); F_ = WOOD(m, 3, .35)
    for a in ((w+.064,.036,.032,0,h/2+.012),(w+.064,.036,.032,0,-h/2-.012),(.035,h+.06,.028,w/2+.012,0),(.035,h+.06,.028,-w/2-.012,0)): box('fr', a[:3], (a[3],a[4],.008), F_, e, .006)
    return e
def sofa(loc, rot=0, w=1.9, col='#c4614c'):
    e = empty('sofa', loc, None, (0,0,rot)); f = textured('fabric-color.jpg', 'fabric-normal.jpg', 3.0, .9, col, .92, nstr=.6); W = WOOD('#6b4226', 2); box('b', (w,.80,.20), (0,0,.22), f, e, .04); box('bk', (w,.20,.50), (0,.33,.62), f, e, .07, rot=(-.10,0,0)); n = 3
    for i in range(n): x = (i-(n-1)/2)*(w-.30)/n; box('c', ((w-.32)/n,.62,.15), (x,-.06,.385), f, e, .05, seg=4); box('cb', ((w-.34)/n,.15,.42), (x,.21,.66), f, e, .06, rot=(-.14,0,0), seg=4)
    for s in (-1, 1): box('a', (.17,.83,.44), (s*(w/2-.06),0,.40), f, e, .06, seg=4); [box('l', (.06,.06,.12), (s*(w/2-.10),y,.06), W, e, .005) for y in (-.33,.33)]
    for s, c in ((-1,'#d9a441'),(1,'#e8dcc0')): box('pl', (.36,.12,.34), (s*(w/2-.36),.10,.62), textured('fabric-color.jpg', 'fabric-normal.jpg', 4.0, .9, c, .92, nstr=.6), e, .055, rot=(-.35,0,s*.12), seg=4)
    return e
def fan(loc, spin=None):
    e = empty('fan', loc); W = simple('#e9e2d0', .35, coat=.4, name='fan'); cyl('r', (0,0,0), (0,0,.42), .014, W, e, 10); r = empty('rt', (0,0,0), e); revolve('h', [(.001,-.05),(.09,-.045),(.11,0),(.09,.04),(.001,.05)], W, r, 28, axis='Z')
    for i in range(3): a = i*2*PI/3; b = empty('bl', (0,0,0), r, (0,0,a)); box('b', (.52,.13,.008), (.36,0,-.01), W, b, .004, rot=(.12,0,0))
    spin = spin or (1, 140); f0, f1 = spin; r.rotation_euler = (0,0,.4); r.keyframe_insert('rotation_euler', frame=f0); r.rotation_euler = (0,0,.4-(f1-f0)*.16); r.keyframe_insert('rotation_euler', frame=f1); J.linear(r)
    return e
def home(night=False, pics=True):
    """living room, open towards -y"""
    plane('fl', -4, 4, -7, 2.8, 0, textured('stone-color.jpg', 'stone-normal.jpg', .30, .28, '#cdbfa8', .8, 'FLAT', .15)); Wm = PLAS('#f0d9b4'); W2 = PLAS('#d59a74'); box('bw', (6.4,.15,3.2), (0,2.6,1.6), Wm, None, 0); box('dd', (6.4,.02,.95), (0,2.52,.475), W2, None, .003); box('ddl', (6.4,.03,.04), (0,2.52,.96), WOOD('#7a4f30', 2), None, .003); [box('sw', (.15,9.8,3.2), (s*3.05,-2.2,1.6), Wm, None, 0) for s in (-1, 1)]; [box('sd', (.02,9.8,.95), (s*2.965,-2.2,.475), W2, None, 0) for s in (-1, 1)]
    box('cl', (6.4,9.8,.1), (0,-2.2,3.25), simple('#efe6d6', .9, name='ceil'), None, 0); plane('rug', -1.5, 1.3, -1.15, 1.25, .006, textured('fabric-color.jpg', 'fabric-normal.jpg', 1.2, .95, '#b8564a', .85, 'FLAT')); plane('rug2', -1.38, 1.18, -1.03, 1.13, .009, textured('fabric-color.jpg', 'fabric-normal.jpg', 1.2, .95, '#d8c39a', .85, 'FLAT')); plane('rug3', -1.28, 1.08, -.93, 1.03, .012, textured('fabric-color.jpg', 'fabric-normal.jpg', 1.2, .95, '#c46a58', .85, 'FLAT'))
    # window with curtains, right part of the back wall
    x = 1.95; box('wg', (1.05,.03,1.25), (x,2.515,1.72), emis('#cfe4ff' if not night else '#1a2a4a', 2.4 if not night else .5), None, 0); fr = simple('#f0e8d8', .5, name='wfr')
    for a in ((1.15,.07,.06,0,2.36),(1.15,.07,.06,0,1.08),(.06,.07,1.3,-.55,1.72),(.06,.07,1.3,.55,1.72),(.04,.06,1.3,0,1.72)): box('wf', a[:3], (x+a[3],2.49,a[4]), fr, None, .005)
    cu = textured('fabric-color.jpg', 'fabric-normal.jpg', 2.0, .9, '#5fa397', .92, nstr=.5); cyl('rod', (x-.85,2.40,2.50), (x+.85,2.40,2.50), .014, BRASS(), None, 12)
    for s in (-1, 1): [cyl('cu', (x+s*(.50+i*.052),2.40+.014*(-1)**i,.95), (x+s*(.50+i*.052),2.40+.014*(-1)**i,2.48), .031, cu, None, 14, 0) for i in range(7)]
    if pics:
        g = os.path.join(UI, 'family.jpg')
        if os.path.exists(g): frame_pic(g, .62, .44, (-.55,2.50,1.95))
        p = os.path.join(LAB, 'shubh.png')
        if not os.path.exists(p): im = Image.new('RGB', (500, 500), '#a8281f'); d = ImageDraw.Draw(im); d.rectangle([24, 24, 476, 476], outline='#f2c14e', width=10); d.text((250, 175), 'शुभ', font=Ft(150, 700), fill='#ffd76a', anchor='mm'); d.text((250, 335), 'लाभ', font=Ft(150, 700), fill='#ffd76a', anchor='mm'); im.save(p)
        frame_pic(p, .30, .30, (.18,2.50,2.02), m='#b5832f')
    sofa((-.45,1.95,0)); plant((2.45,2.0,0), .95); fan((.1,.3,2.78))
    # low table and side cabinet
    e = empty('ct', (-.25,.55,0)); w = WOOD('#8a5733', 1.4, .35); box('t', (1.0,.50,.04), (0,0,.40), w, e, .008); [box('l', (.05,.05,.39), (a*.45,b*.20,.195), w, e, .004) for a in (-1, 1) for b in (-1, 1)]; box('sh', (.9,.42,.02), (0,0,.16), w, e, .003); cup((-.30,.02,.42), e, 1.2); cup((.05,.10,.42), e, 1.2); box('np', (.30,.22,.012), (.28,-.04,.427), simple('#e6e1d4', .9, name='npaper'), e, .002, rot=(0,0,.2))
    c = empty('cab', (-2.55,1.0,0), None, (0,0,PI/2)); box('b', (1.3,.42,.62), (0,0,.31), w, c, .008); box('tv', (.98,.04,.58), (0,.0,.96), simple('#0c0d0f', .12, coat=.8, name='tv'), c, .010); box('ts', (.3,.16,.02), (0,0,.63), BLK(), c, .004); [box('dr', (.40,.01,.50), (q*.42,-.213,.31), WOOD('#a06a40', 1.6, .4), c, .004) for q in (-1,0,1)]; [cyl('kn', (q*.42+.14,-.218,.33), (q*.42+.14,-.24,.33), .012, BRASS(), c, 12) for q in (-1,0,1)]
    return e
# ------------------------------------------------------------------ shop inside / front
def counter(loc, rot=0, w=1.7):
    e = empty('cnt', loc, None, (0,0,rot)); m = WOOD('#8a5733', 1.2, .35); box('b', (w,.55,.90), (0,0,.45), m, e, .008); box('t', (w+.08,.64,.045), (0,0,.922), STONE('#d9d2c4', 1.0, .2), e, .008); n = 4; [box('p', (w/n-.06,.012,.70), (-w/2+(i+.5)*w/n,-.278,.44), WOOD('#a87448', 1.6, .4), e, .006) for i in range(n)]
    K = BLK(); box('mo', (.42,.03,.28), (w*.22,.06,1.17), K, e, .008, rot=(-.12,0,PI)); box('ms', (.39,.004,.25), (w*.22,.079,1.17), emis('#a9c8e8', 1.1), e, 0, rot=(-.12,0,PI)); cyl('st', (w*.22,.05,.945), (w*.22,.05,1.05), .018, K, e, 12); box('sb', (.2,.15,.012), (w*.22,.05,.95), K, e, .004)
    box('bk', (.22,.30,.03), (-w*.12,-.05,.96), simple('#7a1f1c', .6, name='reg'), e, .004, rot=(0,0,.15)); box('cc', (.11,.15,.02), (-w*.27,-.08,.957), simple('#2b2f34', .5, name='calc'), e, .005, rot=(0,0,-.2))
    for i in range(3): o = link(D().objects.new('gd', good_mesh('jar', ('#d9672a','#e0a030','#c0392b')[i])), e); o.location = (-w/2+.12+i*.18, .12, .945)
    return e
def dukan(t=(9,0), fill=.95, sacks=True, desk=True):
    """wholesale grocery, open towards -y; returns the clock"""
    plane('fl', -5, 5, -8, 4.4, 0, textured('stone-color.jpg', None, .30, .42, '#bdb3a2', .75, 'FLAT', vary=.3)); Wm = PLAS('#a9cfc3'); box('bw', (8,.15,3.7), (0,4.3,1.85), Wm, None, 0); [box('sw', (.15,12,3.7), (s*3.3,-1.7,1.85), Wm, None, 0) for s in (-1, 1)]; box('cl', (6.8,12,.1), (0,-1.7,3.75), simple('#f1eee4', .9, name='ceil2'), None, 0); [box('bm', (6.6,.16,.18), (0,y,3.62), simple('#c4beb0', .85, name='beam'), None, .005) for y in (-2.2,.4,2.8)]
    for i, x in enumerate((-2.25,-.45,1.35)): shelf((x,4.0,0), 0, 1.72, 5, 2.45, seed=i+1, fill=fill)
    shelf((-3.0,2.3,0), PI/2, 1.7, 5, 2.45, seed=7, fill=fill); shelf((3.0,2.3,0), -PI/2, 1.7, 5, 2.45, seed=8, fill=fill); shelf((3.0,.55,0), -PI/2, 1.7, 5, 2.45, seed=9, fill=fill)
    if sacks: sack_pile(2.25, 3.25, 5, 1, 0, 1, seed=1); sack_pile(-1.9, 3.3, 3, 2, 0, 1, seed=2); [sack((-2.62+i*.0,1.05-i*.50,0), PI/2+.1*i-.05, (0,3,1)[i]) for i in range(3)]
    if desk: counter((-1.35,1.55,0), 0, 1.6)
    tubelight((-1.3,2.4,3.5), 1.2, 0, 10, 85); tubelight((1.3,2.4,3.5), 1.2, 0, 10, 85); tubelight((0,-.6,3.5), 1.2, 0, 10, 85); return clock((.45,4.20,3.02), (0,0,0), .30, None, t)
def dukan_front(open_=1.0, lit=1.0, road=True, stock=.95):
    """shop unit from outside; front at y=0"""
    gala(open_, 0, lit); sg = next(o for o in D().objects if o.name.startswith('sg') and o.type == 'EMPTY')
    for o in list(sg.children): D().objects.remove(o)
    box('sb', (3.5,.80,.05), (0,0,0), simple('#8c1f1a', .45, coat=.3, name='sgn2'), sg, .01); box('sb2', (3.40,.70,.052), (0,0,0), simple('#a8281f', .45, coat=.3, name='sgn3'), sg, .01); label('होलसेल किराणा', .40, (0,-.015,.030), (0,0,0), '#ffe9b0', sg)
    if stock:
        for i, x in enumerate((-1.6,.05,1.65)): shelf((x,5.05,.10), 0, 1.6, 5, 2.4, seed=20+i, fill=stock)
        shelf((-2.25,3.6,.10), PI/2, 1.7, 5, 2.4, seed=24, fill=stock); shelf((2.25,3.6,.10), -PI/2, 1.7, 5, 2.4, seed=25, fill=stock); shelf((-2.25,1.75,.10), PI/2, 1.7, 5, 2.4, seed=26, fill=stock); shelf((2.25,1.75,.10), -PI/2, 1.7, 5, 2.4, seed=27, fill=stock)
    if road: plane('pv', -40, 40, -4.6, .3, .004, textured('paving-color.jpg', 'paving-normal.jpg', .42, .7, '#b9aa94', .7, 'FLAT', 1.0)); box('kb', (80,.18,.14), (0,-4.66,-.05), STONE('#b5b0a6'), None, .01); plane('rd', -60, 60, -40, -4.7, -.11, textured('stone-color.jpg', 'stone-normal.jpg', .5, .8, '#56534f', .95, 'FLAT', .5)); plane('gr', -80, 80, -60, 60, -.14, PLAS('#a89a80'))
    [sack((-2.12-i*.54,-.42,0), .05*(i-1), k) for i, k in enumerate((0,1,2))]; [sack((2.12+i*.54,-.42,0), .05*(1-i), k) for i, k in enumerate((3,0))]
# ------------------------------------------------------------------ table-top
def bigtable(w=2.6, d=1.9): return table(w, d)
def bokeh_room(wall='#8b8794', cols=('#ffb347','#ffd9a0','#ff8f5a'), seed=3, n=22):
    plane('fl', -8, 8, -6, 12, -.80, STONE('#6b6459', .6, .5)); box('bw', (14,.1,7), (0,6,2.2), PLAS(wall), None, 0); r = np.random.default_rng(seed); [orb((r.uniform(-2.6,2.6), r.uniform(4.2,5.6), r.uniform(-.3,2.8)), r.uniform(.05,.10), cols[i % len(cols)], 4) for i in range(n)]
def ghar(loc, rot=0, s=1.0):
    """little model house with label"""
    e = empty('ghar', loc, None, (0,0,rot)); e.scale = (s,)*3; W = simple('#f0dcb8', .6, name='mh'); R = simple('#b5432f', .5, coat=.3, name='mr'); D_ = WOOD('#6b3f22', 6); box('b', (.30,.24,.17), (0,0,.085), W, e, .006); prism('r', [(-.19,.165),(.19,.165),(0,.285)], -.145, .145, R, e, .006); box('d', (.06,.01,.10), (0,-.122,.052), D_, e, .003); [box('w', (.05,.008,.05), (x,-.122,.10), emis('#ffd48a', 2.2), e, .002) for x in (-.09,.09)]; box('ch', (.035,.035,.08), (.09,.05,.255), R, e, .003); box('st', (.09,.04,.012), (0,-.14,.006), W, e, .003); label('घर', .055, (0,-.1475,.198), (PI/2,0,0), '#ffffff', e); return e
def dhanda(loc, rot=0, s=1.0):
    """little model shop with striped awning"""
    e = empty('dhanda', loc, None, (0,0,rot)); e.scale = (s,)*3; W = simple('#cfe0dc', .6, name='ms'); G = simple('#1f6b4a', .5, coat=.3, name='mg'); box('b', (.32,.24,.25), (0,0,.125), W, e, .006); box('f', (.34,.03,.07), (0,-.118,.225), G, e, .004); label('धंदा', .050, (0,-.1345,.225), (PI/2,0,0), '#ffffff', e); box('in', (.24,.008,.12), (0,-.121,.065), emis('#ffe2b0', 1.5), e, 0); [box('g', (.05,.03,.035+.012*(i % 2)), (-.085+i*.057,-.135,.02), simple(GOODS[i], .5, name='mgd%d' % i), e, .003) for i in range(4)]
    for i in range(6): box('aw', (.34/6,.10,.006), (-.17+(i+.5)*.34/6,-.165,.172), simple('#d3322a' if i % 2 else '#f7f1e2', .6, name='aw%d' % (i % 2)), e, .001, rot=(.42,0,0))
    return e
def bubble(loc, w=.46, h=.30, parent=None, rot=(0,0,0)):
    """thick white speech bubble facing local -y, tail at lower left"""
    e = empty('bub', loc, parent, rot); r = .10; pts = []
    for cx, cz, a0 in ((w/2-r, h/2-r, 0), (-w/2+r, h/2-r, PI/2), (-w/2+r, -h/2+r, PI)): pts += [(cx+r*math.cos(a0+t), cz+r*math.sin(a0+t)) for t in np.linspace(0, PI/2, 7)]
    pts += [(-w/2+.10,-h/2),(-w/2+.05,-h/2-.10),(-w/2+.19,-h/2)]; pts += [(w/2-r+r*math.cos(-PI/2+t), -h/2+r+r*math.sin(-PI/2+t)) for t in np.linspace(0, PI/2, 7)]
    prism('b', pts, -.022, .022, simple('#fbf8f0', .35, coat=.4, emit='#ffffff', es=.12, name='bubm'), e, .014, seg=3); return e
def padlock(parent, loc=(0,0,0), s=1.0):
    lk = empty('lk', loc, parent); lk.scale = (s,)*3; box('lb', (.052,.022,.046), (0,0,-.022), BRASS(), lk, .006); tube('ls', [(-.016,0,0),(-.016,0,.022),(0,0,.036),(.016,0,.022),(.016,0,0)], .0042, STEEL(), lk, 3); cyl('kh', (0,-.0125,-.020), (0,-.0105,-.020), .006, BLK(), lk, 12, 0); return lk
def torn_photo(png, w, h, parent, seed=4):
    """photo cut in two along a jagged line; returns (left, right) empties. local XY plane, front +z"""
    r = np.random.default_rng(seed); n = 11; Z = [(r.uniform(-.030,.030)*w/.5*(1 if 0 < i < n-1 else .5), -h/2+h*i/(n-1)) for i in range(n)]; out = []; im = bpy.data.images.load(png, check_existing=True)
    def f():
        q = N('photo'); q.p(Base_Color=q.tex(png, q.coord('UV')).outputs[0], Roughness=.28, Coat_Weight=.3); return q.m
    m = mat(('photo', png), f)
    for s in (-1, 1):
        e = empty('half', (0,0,0), parent); P_ = [(s*w/2,-h/2),(s*w/2,h/2)]+Z[::-1]; P_ = P_ if s < 0 else P_; me = bpy.data.meshes.new('hp'); fc = [tuple(range(len(P_)))]; me.from_pydata([(x,y,0) for x, y in P_], [], fc); me.update()
        if me.polygons[0].normal.z < 0: me = bpy.data.meshes.new('hp'); me.from_pydata([(x,y,0) for x, y in P_], [], [tuple(range(len(P_)))[::-1]]); me.update()
        uv = me.uv_layers.new()
        for l in me.loops: x, y = P_[l.vertex_index]; uv.data[l.index].uv = (x/w+.5, y/h+.5)
        o = link(D().objects.new('half', me), e); me.materials.append(m); tube('ed', [(x-s*-.001,y,.0008) for x, y in Z], .0016, simple('#ffffff', .8, name='tear'), e, 1, False); out.append(e)
    return out
