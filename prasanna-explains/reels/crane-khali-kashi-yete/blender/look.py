"""look frames: python3 look.py <name> out.png w h spp"""
import sys, time; from place import *
def HZ(L=21000, col='#8fc0ea', s=.95, mx=.66):
    for m in D().materials:
        if m.name.startswith(('sgb','sge','sg','pic')): m['fog'] = 1
    fog(L, col, s, 80, mx)
SKYF = os.environ.get('SKY', 'kloofendal_48d_partly_cloudy_puresky')
def sunmeasure(name):
    """position, colour and strength of the sun in a photographed sky, so the lamp is that sun and not a guess"""
    def fn():
        import OpenImageIO as oiio; im = oiio.ImageBuf(PH+name+'.hdr').get_pixels(oiio.FLOAT)[..., :3].astype(np.float64); H, W = im.shape[:2]; el = (.5-(np.arange(H)+.5)/H)*PI; om = (2*PI/W)*(PI/H)*np.cos(el)[:, None, None]; ex = np.clip(im-6, 0, None)*om; y, x = np.unravel_index(ex.sum(-1).argmax(), (H, W)); return [np.array([math.degrees(el[y]), (x+.5)/W]), ex.sum((0, 1))]
    return cached(('sunm', name), fn)
def polar(name, hor='#8cc6f2', mid='#3f90dc', top='#1f62ba'):
    """the photographed sky as seen through a polarising filter: real clouds stay (cleaned to white), the grey air turns blue"""
    p = f'{PH}/{name}_pol{hashlib.md5(repr((hor, mid, top, 9)).encode()).hexdigest()[:6]}'
    if not os.path.exists(p+'.hdr'):
        import OpenImageIO as oiio; im = np.minimum(oiio.ImageBuf(PH+name+'.hdr').get_pixels(oiio.FLOAT)[..., :3], 6); H, W = im.shape[:2]; P_ = 400*W//4096+50; E_ = np.repeat(((.5-(np.arange(H)+.5)/H)*PI)[:, None], W, 1); lum = im.mean(-1).astype(np.float32); bl = lambda a, r: cv2.GaussianBlur(np.pad(a.astype(np.float32), ((0,0),(P_,P_)), 'wrap'), (0,0), r*W/4096)[:, P_:-P_]
        mx, mn = im.max(-1), im.min(-1); white = 1-(mx-mn)/np.maximum(mx, 1e-4); row = np.median(lum, 1)[:, None]; loc = lum/np.maximum(bl(lum, 90), 1e-4); cl = ss(white, .58, .86)*np.clip(.55*ss(lum/row, 1.0, 1.9)+.75*ss(loc, .98, 1.30), 0, 1)*ss(E_, .04, .16); hi = ss(E_, .45, .75); cl = np.clip(cl*(1-hi)+ss(white, .55, .80)*hi*.95, 0, 1); cl = np.maximum(cl, ss(bl(cl, 26), .16, .38)*ss(white, .40, .62)); cl = .6*cl+.4*bl(cl, 5)
        h = np.clip(np.sin(E_), 0, 1); c = [np.array(srgb(x)[:3]) for x in (hor, mid, top)]; g = c[0]+(c[1]-c[0])*ss(h, .0, .30)[..., None]; g = g+(c[2]-g)*ss(h, .18, .85)[..., None]; t_ = np.clip(.60*lum/np.maximum(bl(lum*cl, 45)/np.maximum(bl(cl, 45), 1e-3), 1e-4)**.8/np.median(lum[cl > .7])**.2, .36, 1.0); w_ = ((t_-.36)/.64)[..., None]; cw = np.array([.47, .56, .68])*(1-w_)+np.array([1.02, 1.0, .97])*w_
        o = g*(1-cl[..., None])+cw*cl[..., None]; t = p+'.%d.hdr' % os.getpid(); cv2.imwrite(t, o.astype(np.float32)[..., ::-1]); os.replace(t, p+'.hdr')
    return p+'.hdr'
def sunny(az=222, k=1.0, gain=1.35):
    """real HDRI turned so that its sun stands at compass angle az (from +y, clockwise); hard shadows from a lamp with the measured sun"""
    (el, u), E = sunmeasure(SKYF); HD['real'] = SKYF; e = float(E.max())*gain; col = '#%02x%02x%02x' % tuple(int(255*min(1, (x/E.max())**(1/2.2))) for x in E); 
    # equirect lookup: u = .5 - atan2(y, x)/2pi, so the sun direction before turning is angle a0 from +x
    a0 = 360*(.5-u); rot = a0-(90-az); hdri('real', rot=rot, k=k, sun=(el, az), e=e, col=col, ang=.53)
    nt = C.scene.world.node_tree; L = nt.links; en = next(x for x in nt.nodes if x.type == 'TEX_ENVIRONMENT'); bg = next(x for x in nt.nodes if x.type == 'BACKGROUND'); e2 = nt.nodes.new('ShaderNodeTexEnvironment'); e2.image = D().images.load(polar(SKYF)); L.new(en.inputs[0].links[0].from_socket, e2.inputs[0]); lp = nt.nodes.new('ShaderNodeLightPath'); mx = nt.nodes.new('ShaderNodeMath'); mx.operation = 'MAXIMUM'; L.new(lp.outputs['Is Camera Ray'], mx.inputs[0]); L.new(lp.outputs['Is Glossy Ray'], mx.inputs[1]); m = nt.nodes.new('ShaderNodeMix'); m.data_type = 'RGBA'; L.new(mx.outputs[0], m.inputs[0]); L.new(bg.inputs[0].links[0].from_socket, m.inputs[6]); L.new(e2.outputs[0], m.inputs[7]); L.new(m.outputs[2], bg.inputs[0])
    print('sun el %.0f energy %s rot %.0f' % (el, np.round(E, 2), rot), flush=True)
def wide():
    sunny(); tower(); garden(); R = tower_crane(); R['root'].location = (0,0,ROOF); R['slew'].rotation_euler[2] = math.radians(-35); city((0, 3)); sign([('५० मजले',1.0,WHITE)], 21, (-11,-24,ROOF+17), .55, AMBER); HZ(); cam([(0, (62,-92,232), (4,0,188))], 27, 16)
def roof():
    sunny(); tower(); garden(); R = tower_crane(); R['root'].location = (0,0,ROOF); R['slew'].rotation_euler[2] = math.radians(200); d = derrick(ang=58, boom=17, mast=6); d['root'].location = (9.5,-1.5,ROOF); d['slew'].rotation_euler[2] = 2.4; city((0, 3)); HZ(); cam([(0, (7,-25,ROOF+5.2), (2.5,2,ROOF+9.5))], 21, 11)
def climb():
    sunny();  z = 0; g = Geo(); holed(g, offset(HP, .5), [shaft()], -.24, 0, cgrey()); core_ = cgrey2(); obj(g, 'sl'); c = collar(); R = tower_crane(below=12, free=12); [o_.__setattr__('hide_render', True) for o_ in R['slew'].children_recursive]; J = [jack()[0] for _ in range(2)]; [setattr(j, 'location', (s*1.55, 0, .42)) for j, s in zip(J, (-1, 1))]; cam([(0, (3.6,-5.4,2.1), (.2,0,1.35))], 30, 5.6)
def grade_still(exr, out, shot='look'):
    """same colour code as the finished clips"""
    import OpenImageIO as oiio; os.environ.setdefault('SHOTS', os.path.dirname(os.path.abspath(__file__))+'/shots.json'); import grade; a = oiio.ImageBuf(exr).get_pixels(oiio.FLOAT)[..., :3]; h, w = a.shape[:2]; o = grade.finish(a, shot, 0); cv2.imwrite(out, cv2.resize(o, (w, h), interpolation=cv2.INTER_AREA)[..., ::-1]); os.remove(exr)
def drone():
    wide(); c = C.scene.camera; c.animation_data_clear(); [con.target.animation_data_clear() for con in c.constraints if getattr(con, 'target', None) and con.target.animation_data]
    import mathutils; q0, q1 = -56.0, -46.0
    for i in range(0, 91):
        u = i/90; a = math.radians(q0+(q1-q0)*u); r = 111-7*u; p = mathutils.Vector((math.cos(a)*r, math.sin(a)*r, 232-5*u)); t = mathutils.Vector((4, 0, 188)); [c.constraints.remove(k) for k in list(c.constraints)]; c.parent = None; c.rotation_mode = 'QUATERNION'; c.location = p; c.rotation_quaternion = (t-p).to_track_quat('-Z', 'Y'); c.keyframe_insert('location', frame=i+1); c.keyframe_insert('rotation_quaternion', frame=i+1)
if __name__ == '__main__':
    t0 = time.time(); reset(); globals()[sys.argv[1]](); setup(bounces=4); s = C.scene; s.render.resolution_x, s.render.resolution_y, s.cycles.samples = [int(x) for x in sys.argv[3:6]]; s.camera.data.clip_end = 30000; s.camera.data.clip_start = .1; s.cycles.denoising_prefilter = 'FAST'; s.frame_set(1); out = os.path.abspath(sys.argv[2]); im = s.render.image_settings; im.file_format = 'OPEN_EXR'; im.color_depth = '16'; s.render.filepath = out+'.exr'; 
    if len(sys.argv) > 6:       # look.py drone outdir w h spp first last step
        f0, f1, st = map(int, sys.argv[6:9]); os.makedirs(out, exist_ok=True)
        for f in range(f0, f1+1, st):
            o = '%s/%04d.png' % (out, f)
            if os.path.exists(o): continue
            s.frame_set(f); s.render.filepath = o+'.exr'; t1 = time.time(); bpy.ops.render.render(write_still=True); print('frame %d %.1f' % (f, time.time()-t1), flush=True); grade_still(o+'.exr', o)
        sys.exit()
    t1 = time.time(); bpy.ops.render.render(write_still=True); print('render %.1f' % (time.time()-t1)); grade_still(out+'.exr', out)
