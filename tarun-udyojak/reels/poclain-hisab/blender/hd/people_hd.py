"""Digital humans of the HD reel: skin with pores and subsurface light, strand hair, cloth with weave; motion baked from Rocketbox clips onto the MakeHuman skeleton.
person(who, clip, loc, rot, start, offset, face={...}) -> (empty, rig, objects). Set RANGE = (first, last frame) before calling."""
from machine import *
CL = dict(np.load(HD+'/clips.npz')) if os.path.exists(HD+'/clips.npz') else None; RANGE = [1, 60]
BN = [str(x) for x in CL['bones']] if CL else []; F5 = ['thumb','index','middle','ring','pinky']
MAP = {'Pelvis':'pelvis','Spine':'spine_01','Spine1':'spine_02','Spine2':'spine_03','Neck':'neck_01','Head':'head'}
for s, t in (('L','l'),('R','r')): MAP.update({f'{s} Clavicle':f'clavicle_{t}', f'{s} UpperArm':f'upperarm_{t}', f'{s} Forearm':f'lowerarm_{t}', f'{s} Hand':f'hand_{t}', f'{s} Thigh':f'thigh_{t}', f'{s} Calf':f'calf_{t}', f'{s} Foot':f'foot_{t}', f'{s} Toe0':f'ball_{t}'}); MAP.update({f'{s} Finger{i}{j}': f'{F5[i]}_0{k+1}_{t}' for i in range(5) for k, j in enumerate(('','1','2'))})
# ---------- quaternion arrays (w,x,y,z)
def qm(a, b): aw, ax, ay, az = np.moveaxis(a, -1, 0); bw, bx, by, bz = np.moveaxis(b, -1, 0); return np.stack([aw*bw-ax*bx-ay*by-az*bz, aw*bx+ax*bw+ay*bz-az*by, aw*by-ax*bz+ay*bw+az*bx, aw*bz+ax*by-ay*bx+az*bw], -1)
def qc(a): return a*np.array([1,-1,-1,-1.])
def qr(q, v): v = np.broadcast_to(np.asarray(v, float), q.shape[:-1]+(3,)); u = q[...,1:]; t = 2*np.cross(u, v); return v+q[...,:1]*t+np.cross(u, t)
def arc(a, b): return np.array(Vector(a).rotation_difference(Vector(b))[:])
def frame(x, up): x = Vector(x).normalized(); z = (Vector(up)-x*Vector(up).dot(x)).normalized(); return Matrix((x, z.cross(x), z)).transposed()
def aa(ax, d): a = math.radians(d)/2; ax = np.array(ax, float); ax /= np.linalg.norm(ax); return np.r_[math.cos(a), math.sin(a)*ax]
# ---------- materials
TONE = dict(pal=(.66,.50,.40), con=(.60,.455,.36), opr=(.43,.30,.225), mec=(.46,.325,.24), own2=(.64,.48,.38))
def _nodes(nt):
    for x in nt.nodes:
        yield x
        if x.type == 'GROUP' and x.node_tree: yield from _nodes(x.node_tree)
def _img(m):
    return next((x.image for x in _nodes(m.node_tree) if x.type == 'TEX_IMAGE' and x.image and not any(k in x.image.filepath.lower() for k in ('norm','nrm','spec','_ao','sss'))), None) if m and m.node_tree else None
def _nrm(m): return next((x.image for x in m.node_tree.nodes if x.type == 'TEX_IMAGE' and x.image and any(k in x.image.filepath.lower() for k in ('norm','nrm'))), None) if m and m.node_tree else None
def _it(n, im, cs=True):
    t = n.add('TexImage'); t.image = im; n.set(t.inputs[0], n.coord('UV'))
    if not cs: im.colorspace_settings.name = 'Non-Color'
    return t
def rest(n, s=1): a = n.add('Attribute'); a.attribute_name = 'rest'; m = n.add('Mapping'); n.set(m.inputs[0], a.outputs[1]); m.inputs['Scale'].default_value = (s,)*3 if not isinstance(s, tuple) else s; return m.outputs[0]
def skin_mat(m0, who, meta):
    im = _img(m0); lip = 'lips' in m0.name; nail = 'nail' in m0.name
    def f():
        n = N('skin'); t = _it(n, im); c = n.mix(1.0, t.outputs[0], tuple(TONE[who])+(1,), 'MULTIPLY'); r = rest(n); big = n.noise(14, 4, .6, r); c = n.mix(n.math('MULTIPLY', n.ramp(big, .4, .75), .22), c, n.mix(1.0, c, (.80,.62,.52,1), 'MULTIPLY'))
        s = n.add('SeparateXYZ'); n.set(s.inputs[0], r); E = meta['eye']; ex = n.math('SUBTRACT', n.math('ABSOLUTE', s.outputs[0]), .034); d = n.math('SQRT', n.math('ADD', n.math('POWER', n.math('MULTIPLY', ex, .75), 2), n.math('POWER', n.math('SUBTRACT', s.outputs[2], E[2]-.006), 2))); c = n.mix(n.math('MULTIPLY', n.ramp(d, .021, .008), .42), c, n.mix(1.0, c, (.62,.50,.50,1), 'MULTIPLY'))
        jaw = n.math('MULTIPLY', n.ramp(s.outputs[2], meta['mouth'][2]+.022, meta['mouth'][2]-.004), n.math('MULTIPLY', n.ramp(s.outputs[2], meta['mouth'][2]-.075, meta['mouth'][2]-.052), n.ramp(s.outputs[1], -.055, -.075))); c = n.mix(n.math('MULTIPLY', jaw, .30), c, n.mix(1.0, c, (.55,.56,.60,1), 'MULTIPLY'))
        if lip: c = n.mix(.62, c, (.23,.075,.062,1) if who in ('pal','own2') else (.15,.055,.048,1))
        v = n.add('TexVoronoi'); v.inputs['Scale'].default_value = 900; n.set(v.inputs[0], r); po = v.outputs[0]; fine = n.noise(420, 4, .7, r); oil = n.noise(30, 3, .6, r)
        n.p(Base_Color=c, Roughness=.34 if lip else (.3 if nail else n.math('ADD', .40, n.math('MULTIPLY', oil, .20))), Specular_IOR_Level=.42, Subsurface_Weight=.16, Subsurface_Scale=.007, Coat_Weight=.10 if not lip else .25, Coat_Roughness=.30); n.b.inputs['Subsurface Radius'].default_value = (1,.35,.18); n.bump(n.math('ADD', n.math('MULTIPLY', po, .55), n.math('MULTIPLY', fine, .8)), .22, .0006); return n.m
    return mat(('skinhd', who, lip, nail), f)
def hair_mat(who, grey):
    def f():
        m = bpy.data.materials.new('hair'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); o = nt.nodes.new('ShaderNodeOutputMaterial'); h = nt.nodes.new('ShaderNodeBsdfHairPrincipled'); h.parametrization = 'COLOR'; at = nt.nodes.new('ShaderNodeAttribute'); at.attribute_name = 'rnd'; r = nt.nodes.new('ShaderNodeValToRGB'); r.color_ramp.interpolation = 'CONSTANT'; r.color_ramp.elements[0].color = (.012,.0085,.0065,1); r.color_ramp.elements[1].position = max(.0001, min(.9999, 1-grey)); r.color_ramp.elements[1].color = (.42,.40,.38,1) if grey else (.02,.014,.01,1); nt.links.new(at.outputs['Fac'], r.inputs[0]); nt.links.new(r.outputs[0], h.inputs['Color']); h.inputs['Roughness'].default_value = .32; h.inputs['Radial Roughness'].default_value = .45; nt.links.new(h.outputs[0], o.inputs[0]); return m
    return mat(('hairhd', who), f)
def cloth(m0, col, name, weave=1400, rough=.82, keep=0, dirt=0, stripes=None, denim=False, gain=1.0, dcol='#7a4a30', fold=5, cut=0):
    """keeps the folds and seams of the scanned texture, takes the colour we want, adds a woven thread and wear"""
    im, nr = _img(m0), _nrm(m0)
    def f():
        n = N(name); r = rest(n); c = srgb(col)
        if im:
            t = _it(n, im); bw = n.add('RGBToBW'); n.set(bw.inputs[0], t.outputs[0]); a = np.array(im.pixels[:]).reshape(-1,4)[::97]; a = a[a[:,3] > .5]; lum = max(.02, float(np.median(a[:,:3]@[.2126,.7152,.0722]))); k = n.math('MULTIPLY', n.math('DIVIDE', bw.outputs[0], lum), gain); k = n.math('ADD', n.math('MULTIPLY', n.math('SUBTRACT', k, 1), .75), 1); cc = n.add('CombineColor'); [n.set(cc.inputs[i], k) for i in range(3)]; c = n.mix(1.0, cc.outputs[0], c, 'MULTIPLY')
            if keep: c = n.mix(keep, c, t.outputs[0])
        w = [n.add('TexWave') for _ in range(2)]
        for i, x in enumerate(w): x.bands_direction = 'XZ'[i]; x.inputs['Scale'].default_value = weave/6; n.set(x.inputs[0], r)
        th = n.math('ADD', w[0].outputs[1], w[1].outputs[1]); mid = n.noise(9, 5, .62, r); fine = n.noise(260, 3, .7, r); c = n.mix(n.math('MULTIPLY', n.ramp(mid, .42, .72), .25), c, n.mix(1.0, c, (.74,.74,.76,1), 'MULTIPLY')); c = n.mix(n.math('MULTIPLY', fine, .05), c, (1,1,1,1))
        if stripes: s = n.add('SeparateXYZ'); n.set(s.inputs[0], r); u = n.math('PINGPONG', n.math('MULTIPLY', s.outputs[0], 1), stripes[1]/2); c = n.mix(n.ramp(u, .0011, .0008), c, srgb(stripes[0]))
        if dirt: g = n.noise(5, 7, .7, r); fd = n.math('MULTIPLY', n.ramp(g, .50, .72), dirt); s = n.add('SeparateXYZ'); n.set(s.inputs[0], r); fd = n.math('ADD', fd, n.math('MULTIPLY', n.ramp(s.outputs[2], .05, .55), dirt*.0), True); c = n.mix(fd, c, srgb(dcol))
        n.p(Base_Color=c, Roughness=rough, Specular_IOR_Level=.22, Sheen_Weight=.025, Sheen_Roughness=.45); 
        if nr: n.p(Normal=n.nmap(_it(n, nr, False).outputs[0], 1.0))
        wr = n.math('MULTIPLY', n.noise(1, 2.5, .42, rest(n, (15,15,6)), 1.1), fold*4)
        b = n.add('Bump'); b.inputs['Strength'].default_value = .45; b.inputs['Distance'].default_value = .0012; n.set(b.inputs['Height'], n.math('ADD', n.math('MULTIPLY', th, .16), n.math('ADD', wr, n.math('MULTIPLY', n.noise(26, 5, .6, r), 1.6))))
        nl = next((l for l in n.b.inputs['Normal'].links), None)
        if nl: n.l.new(nl.from_socket, b.inputs['Normal'])
        n.l.new(b.outputs[0], n.b.inputs['Normal'])
        if cut: z = n.add('SeparateXYZ'); n.set(z.inputs[0], r); n.p(Alpha=n.math('GREATER_THAN', z.outputs[2], cut))      # a straight hem
        return n.m
    return mat(('clothhd', name), f)
def vest_mat(V=(.17,1.42,.86)):
    def f():
        n = N('vest'); r = rest(n); s = n.add('SeparateXYZ'); n.set(s.inputs[0], r); z = s.outputs[2]; ax = n.math('ABSOLUTE', s.outputs[0]); band = lambda v, c, w: n.math('MULTIPLY', n.math('GREATER_THAN', v, c-w), n.math('LESS_THAN', v, c+w)); tape = n.math('MAXIMUM', n.math('MAXIMUM', band(z, V[2]+.13, .027), band(z, V[2]+.29, .027)), n.math('MULTIPLY', band(ax, .105, .025), n.math('GREATER_THAN', z, V[2]+.29))); edge = n.math('MAXIMUM', band(z, V[2]+.13, .040), n.math('MAXIMUM', band(z, V[2]+.29, .040), n.math('MULTIPLY', band(ax, .105, .038), n.math('GREATER_THAN', z, V[2]+.29))))
        c = n.mix(edge, srgb('#ff5a0a'), srgb('#c9f22b')); c = n.mix(tape, c, srgb('#c9ced2')); g = n.noise(7, 6, .7, r); c = n.mix(n.math('MULTIPLY', n.ramp(g, .5, .75), .45), c, srgb('#6b4028')); n.p(Base_Color=c, Roughness=n.math('SUBTRACT', .7, n.math('MULTIPLY', tape, .35)), Metallic=n.math('MULTIPLY', tape, .5), Sheen_Weight=.2); n.bump(n.math('ADD', n.noise(18, 5, .6, r), n.math('MULTIPLY', n.noise(500, 2, .5, r), .1)), .5, .006)
        xw, zs, zl = V; y = s.outputs[1]; sh = n.math('SUBTRACT', n.math('ADD', xw-.012, n.math('MULTIPLY', n.math('POWER', n.math('ABSOLUTE', n.math('SUBTRACT', z, zs-.02), True), .5), 0)), ax); vn = n.math('SUBTRACT', ax, n.math('MULTIPLY', n.math('SUBTRACT', z, zs-.20), .36)); fr = n.math('LESS_THAN', y, -.02); neck = n.math('MULTIPLY', fr, n.math('MULTIPLY', n.math('LESS_THAN', vn, 0), n.math('GREATER_THAN', z, zs-.20))); nb = n.math('MULTIPLY', n.math('LESS_THAN', ax, .068), n.math('GREATER_THAN', z, zs+.02)); zip_ = n.math('MULTIPLY', n.math('LESS_THAN', ax, .0025), n.math('MULTIPLY', fr, n.math('LESS_THAN', z, zs-.19)))
        al = n.math('MULTIPLY', n.math('GREATER_THAN', sh, 0), n.math('MULTIPLY', n.math('GREATER_THAN', z, zl), n.math('MULTIPLY', n.math('SUBTRACT', 1, neck), n.math('SUBTRACT', 1, n.math('MAXIMUM', nb, zip_))))); n.p(Alpha=al); return n.m
    return mat('vesthd', f)
def eye_mat(m0):
    im = _img(m0)
    def f():
        n = N('eye'); t = _it(n, im); hs = n.add('SeparateColor'); hs.mode = 'HSV'; n.set(hs.inputs[0], t.outputs[0]); n.p(Base_Color=n.mix(1.0, t.outputs[0], (.80,.74,.70,1), 'MULTIPLY'), Roughness=.05, Coat_Weight=.4, Coat_Roughness=.0, Specular_IOR_Level=.4)
        return n.m
    return mat('eyehd', f)
def cornea():
    def f():
        n = N('cornea'); n.n.remove(n.b); t = n.add('BsdfTransparent'); g = n.add('BsdfGlossy'); g.inputs['Roughness'].default_value = .02; fr = n.add('Fresnel'); fr.inputs[0].default_value = 1.38; m = n.add('MixShader'); n.set(m.inputs[0], fr.outputs[0]); n.l.new(t.outputs[0], m.inputs[1]); n.l.new(g.outputs[0], m.inputs[2]); n.l.new(m.outputs[0], n.out.inputs[0]); return n.m
    return mat('corneahd', f)
DRESS = dict(
 pal={'namuhekam_male_polo_shirt': lambda m: cloth(m, '#0f8f6a', 'polo', 1500), 'punkduck_male_classic_jeans': lambda m: cloth(m, '#33507c', 'jeans', 1100, .85, .35), 'shoes04': None},
 con={'elvs_male_shirt_untucked_bd1': lambda m: cloth(m, '#a9c9e8', 'shirtc', 1900, .75, gain=1.0, stripes=('#6f97c4', .018), cut=.898), 'mindfront_male_trousers_1': lambda m: cloth(m, '#55585e', 'trouc', 1500, .7), 'mindfront_shoes_oxford_male': None},
 opr={'namuhekam_male_polo_shirt': lambda m: cloth(m, '#1f4f9e', 'oprs', 1300, .85, 0, .30), 'punkduck_male_classic_jeans': lambda m: cloth(m, '#274a7c', 'oprj', 1100, .85, .2, .40), 'shoes05': None},
 mec={'namuhekam_male_polo_shirt': lambda m: cloth(m, '#a81f24', 'mecs', 1300, .85, 0, .55, dcol='#17120f'), 'punkduck_male_classic_jeans': lambda m: cloth(m, '#3a4350', 'mecj', 1100, .85, .25, .6, dcol='#1b1613'), 'shoes02': None},
 own2={'elvs_male_shirt_untucked_bd1': lambda m: cloth(m, '#efe6d4', 'shirto', 1900, .75, cut=.940), 'mindfront_male_trousers_1': lambda m: cloth(m, '#2c2f38', 'trouo', 1500, .7), 'mindfront_shoes_oxford_male': None})
# ---------- motion
def _targets(rig):
    B = rig.data.bones; R = {b.name: np.array(b.matrix_local.to_quaternion()[:]) for b in B}; J = {b.name: np.array(b.head_local) for b in B}; T = {b.name: np.array(b.tail_local) for b in B}; return R, J, T
def bake(rig, clip, start, offset, frames, speed=1.0, sit=False, out=0, walk=False, head=None, mod=None):
    R, J, T = _targets(rig); q = CL[clip+'_q'].astype(float); p = CL[clip+'_p'].astype(float); n = len(q); k0 = CL['rest']; sj = CL['joint']; ix = {b: i for i, b in enumerate(BN)}; t = (np.asarray(frames, float)-start)*speed+offset; per = 2*(n-1); t_ = np.mod(t, n-1) if walk else np.mod(t, per); t_ = np.where(t_ > n-1, per-t_, t_); i0 = np.clip(t_.astype(int), 0, n-2); u = (t_-i0)[:,None]
    def smp(i): a, b = q[i0,i], q[i0+1,i]; b = b*np.sign((a*b).sum(-1, keepdims=True)); x = a*(1-u)+b*u; return x/np.linalg.norm(x, axis=-1, keepdims=True)
    def al(s):     # turns our rest pose into the avatar's rest pose, limb by limb
        t_n = MAP[s]; side = s[0]
        nx = {'UpperArm':'Forearm','Forearm':'Hand','Thigh':'Calf','Calf':'Foot','Clavicle':'UpperArm','Foot':'Toe0'}
        if s[2:] in nx: c = f'{side} {nx[s[2:]]}'; a, b = J[MAP[c]]-J[t_n], sj[ix[c]]-sj[ix[s]]; return arc(a, b) if s[2:] != 'Foot' else arc((a[0],a[1],0), (b[0],b[1],0))
        if s[2:] == 'Hand': ff = lambda P, f: P(f'{side} Finger2')-P(s); T_ = lambda c: J[MAP[c]]; S_ = lambda c: sj[ix[c]]; m1 = frame(T_(f'{side} Finger2')-T_(s), np.cross(T_(f'{side} Finger1')-T_(s), T_(f'{side} Finger4')-T_(s))); m2 = frame(S_(f'{side} Finger2')-S_(s), np.cross(S_(f'{side} Finger1')-S_(s), S_(f'{side} Finger4')-S_(s))); return np.array((m2@m1.transposed()).to_quaternion()[:])
        if 'Finger' in s:
            i = int(s[8]); j = s[9:]; nxt = f'{s[:9]}'+('1' if j == '' else '2'); a = (J[MAP[nxt]] if j != '2' else T[t_n])-J[t_n]; b = (sj[ix[nxt]] if j != '2' else CL['nub'][(0 if side == 'L' else 5)+i])-sj[ix[s]]; return arc(a, b)
        return np.array([1,0,0,0.])
    W = {}
    for s, b in MAP.items(): W[b] = qm(qm(qm(smp(ix[s]), qc(k0[ix[s]])[None]), al(s)[None]), R[b][None])
    if out:
        for sd, sg in (('l',1),('r',-1)):
            z = aa((0,1,0), -out*sg)[None]; pel = qm(W['pelvis'], qc(R['pelvis'])[None]); z = qm(qm(pel, z), qc(pel)); chain = [f'upperarm_{sd}', f'lowerarm_{sd}', f'hand_{sd}']+[b for b in W if b.endswith('_'+sd) and b.split('_')[0] in F5]; [W.__setitem__(b, qm(z, W[b])) for b in chain]
    if mod: mod(W, qm, aa, np.asarray(frames, float))
    if head is not None:        # (turn, nod, tilt) degrees or function of frame
        for fr, b in ((.35,'neck_01'),(1,'head')): h = np.array([head(f) if callable(head) else head for f in frames], float)*fr; W[b] = qm(np.array([qm(qm(aa((0,0,1), a), aa((1,0,0), -c)), aa((0,1,0), d)) for a, c, d in h]), W[b])
    # forward pass for ground contact
    B = rig.data.bones; pos = {}; hr = J['pelvis'][2]/sj[0][2]; root = (p[i0]*(1-u)+p[i0+1]*u); xy = (root-p[0])[:, :2]*hr if not walk else np.zeros((len(t),2)); pos['pelvis'] = np.c_[xy, root[:,2]*hr]
    for b in B:
        if b.name in ('Root','pelvis') or b.name not in W: continue
        a = b.parent.name; dq = qm(W[a], qc(R[a])[None]); pos[b.name] = pos[a]+qr(dq, (J[b.name]-J[a]))
    pts = []
    for sd in 'lr':
        for b, off in ((f'foot_{sd}', np.array([J[f'foot_{sd}'][0], J[f'foot_{sd}'][1]+.045, 0])), (f'ball_{sd}', np.array([J[f'ball_{sd}'][0], J[f'ball_{sd}'][1]-.055, 0]))): pts.append(pos[b]+qr(qm(W[b], qc(R[b])[None]), off-J[b]))
    P_ = np.stack(pts, 1); lz = P_[:,:,2].min(1); sole = rig.get('sole', 0.0)
    if not sit:
        lz = np.convolve(np.pad(lz, 2, 'edge'), np.ones(5)/5, 'valid') if len(lz) > 6 and not walk else lz; pos['pelvis'][:,2] -= lz+sole
    if walk:       # the foot on the ground never slides: the body moves instead
        st = P_[:,:,2].argmin(1); st = st//2; ank = np.stack([(P_[:,0]+P_[:,1])/2, (P_[:,2]+P_[:,3])/2], 1)[:,:,:2]; dv = np.array([ank[i,st[i]]-ank[i+1,st[i]] for i in range(len(t)-1)]+[[0,0]]); dv = np.array([np.convolve(np.pad(dv[:,k], 3, 'edge'), np.ones(7)/7, 'valid') for k in (0,1)]).T; pos['pelvis'][:, :2] += np.r_[[[0,0]], np.cumsum(dv, 0)[:-1]]*[0,1]
    ac = D().actions.new('bk'); rig.animation_data_create(); rig.animation_data.action = ac; fr = np.asarray(frames, float)
    for pb in rig.pose.bones: pb.rotation_mode = 'QUATERNION'
    def keys(path, arr):
        if not hasattr(keys, 'bag'):
            sl = ac.slots.new('OBJECT', 'rig') if not ac.slots else ac.slots[0]; ly = ac.layers.new('l') if not ac.layers else ac.layers[0]; stp = ly.strips.new(type='KEYFRAME') if not ly.strips else ly.strips[0]; keys.bag = stp.channelbag(sl, ensure=True); rig.animation_data.action_slot = sl
        for i in range(arr.shape[1]):
            fc = keys.bag.fcurves.new(path, index=i); fc.keyframe_points.add(len(fr)); fc.keyframe_points.foreach_set('co', np.c_[fr, arr[:,i]].ravel()); fc.keyframe_points.foreach_set('interpolation', [1]*len(fr)); fc.update()
    for b in B:
        if b.name not in W: continue
        par = b.parent; pw = W[par.name] if par and par.name in W else R[par.name][None] if par else np.array([[1,0,0,0.]]); loc = qm(qm(qm(qc(R[b.name])[None], R[par.name][None]) if par else qc(R[b.name])[None], qc(pw)), W[b.name]); sg = np.sign((loc[1:]*loc[:-1]).sum(-1)); sg[sg == 0] = 1; loc[1:] *= np.cumprod(sg)[:,None]; keys(f'pose.bones["{b.name}"].rotation_quaternion', loc)
        if b.name == 'pelvis': keys('pose.bones["pelvis"].location', qr(np.repeat(qc(R['pelvis'])[None], len(fr), 0), pos['pelvis']-J['pelvis']))
    return W, pos
# ---------- faces
MOOD = dict(neutral={'mouthSmileLeft':.08,'mouthSmileRight':.10}, happy={'mouthSmileLeft':.72,'mouthSmileRight':.78,'cheekSquintLeft':.5,'cheekSquintRight':.5,'eyeSquintLeft':.32,'eyeSquintRight':.32,'jawOpen':.10,'browInnerUp':.15,'browOuterUpLeft':.25,'browOuterUpRight':.25}, joy={'mouthSmileLeft':.95,'mouthSmileRight':.95,'cheekSquintLeft':.7,'cheekSquintRight':.7,'eyeSquintLeft':.4,'eyeSquintRight':.4,'jawOpen':.34,'browOuterUpLeft':.45,'browOuterUpRight':.45,'browInnerUp':.3}, sad={'mouthFrownLeft':.62,'mouthFrownRight':.62,'browInnerUp':.85,'browDownLeft':.15,'browDownRight':.15,'mouthPressLeft':.25,'mouthPressRight':.25,'eyeSquintLeft':.15,'eyeSquintRight':.15}, worry={'mouthFrownLeft':.35,'mouthFrownRight':.35,'browInnerUp':.75,'browDownLeft':.35,'browDownRight':.35,'mouthStretchLeft':.25,'mouthStretchRight':.25,'eyeWideLeft':.15,'eyeWideRight':.15}, smug={'mouthSmileLeft':.62,'mouthSmileRight':.30,'browOuterUpRight':.5,'eyeSquintLeft':.3,'eyeSquintRight':.25,'mouthDimpleLeft':.4}, think={'mouthPressLeft':.4,'mouthPressRight':.4,'mouthPucker':.15,'browDownLeft':.35,'browOuterUpRight':.5,'browInnerUp':.2}, shock={'jawOpen':.45,'eyeWideLeft':.75,'eyeWideRight':.75,'browInnerUp':.8,'browOuterUpLeft':.7,'browOuterUpRight':.7})
def face(objs, mood, frames, talk=0, gaze=(0,0), seed=1, change=None):
    """expression, blinks, small eye movements and, if talk > 0, moving lips. change = (frame, second mood)"""
    rng = np.random.default_rng(seed); fr = np.asarray(frames, float); base = MOOD[mood]; two = MOOD[change[1]] if change else base; u = np.clip((fr-change[0])/7, 0, 1) if change else np.zeros(len(fr)); u = u*u*(3-2*u); K = {k: base.get(k,0)*(1-u)+two.get(k,0)*u for k in {**base, **two}}
    bl = np.zeros(len(fr)); f = fr[0]+rng.uniform(8, 34)
    while f < fr[-1]+8: x = fr-f; bl = np.maximum(bl, np.clip(np.where(x < 0, 1+x/2.2, 1-x/4.0), 0, 1)); f += rng.uniform(55, 120)
    for s in ('Left','Right'): K['eyeBlink'+s] = np.maximum(bl*1.0, .06)
    if talk: ph = rng.uniform(0, 6, 4); w = np.clip(.5+.5*np.sin(fr*.62+ph[0])*np.sin(fr*.23+ph[1])+.25*np.sin(fr*1.05+ph[2]), 0, 1); K['jawOpen'] = K.get('jawOpen', 0)+talk*.42*w; K['mouthPucker'] = K.get('mouthPucker', 0)+talk*.35*np.clip(np.sin(fr*.37+ph[3]), 0, 1); K['mouthClose'] = talk*.10*(1-w)
    if K.get('jawOpen') is not None: K['jawOpen'] = np.broadcast_to(K['jawOpen'], fr.shape)
    gx = gaze[0]+np.cumsum(rng.normal(0,1,len(fr))*(rng.random(len(fr)) < .05))*.10; gx = np.clip(gx, -1, 1); gy = gaze[1]+0*fr; K['gazeL'] = np.clip(gx, 0, 1); K['gazeR'] = np.clip(-gx, 0, 1); K['gazeU'] = np.clip(gy, 0, 1); K['gazeD'] = np.clip(-gy, 0, 1)
    for o in objs:
        sk = o.data.shape_keys if o.type == 'MESH' else None
        if not sk: continue
        for k, v in K.items():
            kb = sk.key_blocks.get(k)
            if not kb: continue
            v = np.broadcast_to(v, fr.shape).astype(float); kb.slider_max = 1.5
            if np.ptp(v) < 1e-4: kb.value = float(v[0]); continue
            kb.value = 0; kb.keyframe_insert('value', frame=fr[0]); fc = list(fcurves(sk))[-1]; fc.keyframe_points.add(len(fr)-1); fc.keyframe_points.foreach_set('co', np.c_[fr, v].ravel()); fc.keyframe_points.foreach_set('interpolation', [1]*len(fr)); fc.update()
_CNT = [0]
def person(who, clip, loc=(0,0,0), rot=0, start=1, offset=0, mood='neutral', talk=0, gaze=(0,0), head=None, sit=False, speed=1.0, out=None, walk=False, change=None, helmet=True, mod=None):
    _CNT[0] += 1
    with bpy.data.libraries.load(f'{HD}/people/{who}.blend') as (a, b): b.objects = [x for x in a.objects]
    O = [o for o in b.objects if o]; rig = next(o for o in O if o.type == 'ARMATURE'); e = empty('P_'+who, loc, None, (0,0,rot)); keep = []
    for o in O:
        if o.type not in ('ARMATURE','MESH','CURVES'): continue
        link(o); keep.append(o)
    rig.parent = e; rig.hide_render = True; meta = json.loads(rig['meta']); sole = 0
    for o in keep:
        nm = o.name.split('.')[0]
        if o.type == 'CURVES': o.data.materials.clear(); o.data.materials.append(hair_mat(who, meta['grey'])); continue
        if o.type != 'MESH': continue
        o.data.polygons.foreach_set('use_smooth', [True]*len(o.data.polygons)); dr = DRESS[who]
        for m in o.modifiers:
            if m.type == 'SUBSURF': m.render_levels = 2; m.levels = 1
        if nm == 'body': [setattr(sl, 'material', skin_mat(sl.material, who, meta)) for sl in o.material_slots]; o.modifiers.new('ss', 'SUBSURF').render_levels = 1
        elif nm == 'eyes': o.material_slots[0].material = eye_mat(o.material_slots[0].material); o.material_slots[1].material = cornea()
        elif nm == 'vest': o.data.materials.clear(); o.data.materials.append(vest_mat(tuple(rig['vest'])))
        elif dr.get(nm): [setattr(sl, 'material', dr[nm](sl.material)) for sl in o.material_slots]
        if 'shoe' in nm: v = min(x.co.z for x in o.data.vertices); sole = min(sole, v)
    rig['sole'] = sole; fr = np.arange(RANGE[0]-2, RANGE[1]+3); W, pos = bake(rig, clip, start, offset, fr, speed, sit, dict(con=7, own2=5).get(who, 0) if out is None else out, walk, head, mod); face(keep, mood, fr, talk, gaze, _CNT[0], change); C.view_layer.update()
    if who == 'opr' and helmet: put_helmet(rig, meta); [setattr(o, 'hide_render', True) for o in keep if o.name.startswith('hair')] if False else None
    return e, rig, keep
def bonechild(o, rig, bone, M):
    """fix an object to a bone; M = its place in rest pose, in the rig's space"""
    b = rig.data.bones[bone]; o.parent = rig; o.parent_type = 'BONE'; o.parent_bone = bone; o.matrix_parent_inverse = (b.matrix_local@Matrix.Translation((0,b.length,0))).inverted(); o.matrix_basis = M; return o
def put_helmet(rig, meta):
    if not D().objects.get('hh_src'):
        pre = set(D().objects); bpy.ops.import_scene.gltf(filepath=HD+'/obj/helmet.glb'); C.view_layer.update(); ob = [o for o in D().objects if o not in pre]; V = []; F_ = []; k = 0
        for o in ob:
            if o.type == 'MESH': V += [o.matrix_world@v.co for v in o.data.vertices]; F_ += [[i+k for i in p.vertices] for p in o.data.polygons]; k = len(V)
        A_ = np.array(V)*.00098; A_ = np.c_[A_[:,1], -A_[:,0]+.006, A_[:,2]-24.12*.00098]; me = D().meshes.new('hh'); me.from_pydata(A_.tolist(), [], F_); me.polygons.foreach_set('use_smooth', [True]*len(me.polygons)); import bmesh; bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=.00004); bm.to_mesh(me); bm.free(); me.materials.append(hd_paint('#f5b90a', .30, .28, 'helmhd', wear=.8, top=99)); h = D().objects.new('hh_src', me); [D().objects.remove(o) for o in ob]
    h = link(D().objects['hh_src'].copy()); h.name = 'helmet'; E = meta['eye']; return bonechild(h, rig, 'head', Matrix.Translation((0, (meta['front']+meta['back'])/2+.004, E[2]+.006))@Matrix.Rotation(-.06, 4, 'X'))
