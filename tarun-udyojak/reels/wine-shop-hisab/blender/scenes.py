"""one function per shot. scenes.py <shot> still out.png '%.1,%.9' [w h spp] | render outdir w h spp [f0 f1 step]"""
import sys, time, os
from wine import *
from wine import _B
os.environ['SHOTS'] = os.path.dirname(os.path.abspath(__file__))+'/shots.json'
FAST = set()
# ------------------------------------------------------------------ look tests
def t1(a, b): street2('eve', wet=.80); cam([(a, (-3.4,-1.2,1.35), (.05,5.2,1.95)), (b, (-2.6,-.4,1.35), (.05,5.2,1.9))], 24, 4, (0,5.0,1.6))
def t2(a, b):
    inside(key=7); c = CT; licence(at((-.02,.10,.245), c), (PI/2-.16,0,-.10)); bottle('deccan', at((.24,-.04,0), c), .15, None, True); bottle('wine', at((.335,.08,0), c), -.1, None, True); bottle('black', at((-.31,.05,0), c), .1, None, True); wrings(c); coins(at((.20,-.20,0), c), 6); pen(at((-.30,-.17,0), c), .9)
    for i in range(12): bun(at((-.16+.165*(i % 3),-.17,.0222*(i//3)), c), .05*math.sin(i*3.1))
    tag(['₹२.५ कोटी', ('फक्त लायसन्स', .55, AM)], .30, (.0,-.02,.535), AM, None, c); cam([(a, at((-.34,-1.35,.50), c), at((.02,.0,.24), c)), (b, at((-.12,-1.22,.44), c), at((.02,.0,.24), c))], 40, 4, at((0,-.0,.15), c))
def t3(a, b): inside(key=7); desk(CT); [bun(at((-.06+.165*(i % 2),-.10+.08*(i//2 % 2),.0222*(i//4)), CT), .06*math.sin(i*2.7)) for i in range(7)]; cam([(a, (-.55,-1.55,1.95), (.12,1.0,1.18)), (b, (-.25,-1.35,1.85), (.15,1.0,1.18))], 27, 5.6, (0,.2,1.05))
def t4(a, b):
    inside(key=8); c = CT; bottle('deccan', at((0,0,0), c), .12, None, True); bottle('black', at((.115,.11,0), c), .3, None, True); bottle('wine', at((-.13,.13,0), c), -.2, None, True); wrings(c); coins(at((.11,-.08,0), c), 5); bun(at((-.15,-.07,0), c), .5); bun(at((-.148,-.068,.0222), c), .38); area(at((.35,.45,.35), c), 5, '#ffd9a0', .25, at((0,0,.1), c)); cam([(a, at((-.20,-.58,.24), c), at((0,.0,.122), c)), (b, at((.02,-.52,.20), c), at((0,.0,.122), c))], 50, 4, at((0,-.04,.1), c))
def make(name, fn=None):
    reset(); a, b = CUTS.get(name, (0, 2)); T0[0] = a; pe.T0[0] = a; NOW[0] = name; (fn or globals()[name])(a, b); setup(bounces=4); s = C.scene; cy = s.cycles; cy.denoising_prefilter = 'FAST'; cy.denoising_quality = 'BALANCED'; cy.adaptive_min_samples = 3; cy.diffuse_bounces = 1; cy.glossy_bounces = 2; cy.max_bounces = 3; cy.use_light_tree = False; cy.sample_clamp_indirect = .9; cy.sample_clamp_direct = 6; cy.blur_glossy = 1.0; cy.transparent_max_bounces = 16; s.frame_start = 1; s.camera.data.shift_y = -.05; s.camera.data.clip_start = .02; s.render.threads_mode = 'FIXED'; s.render.threads = int(os.environ.get('THREADS', 4))
    if any(k[0] == 'bm' and k[2] for k in _B if isinstance(k, tuple) and len(k) > 2): cy.transmission_bounces = 10; cy.max_bounces = 10; cy.glossy_bounces = 3      # real glass on screen
    return a, b
if __name__ == '__main__':
    name, mode, out = sys.argv[1:4]; t0 = time.time(); a, b = make(name); s = C.scene; print(name, 'built %.1fs' % (time.time()-t0), len(bpy.data.objects), 'objs', flush=True); EX = SJ.get('expo', {}).get(name, 0)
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
