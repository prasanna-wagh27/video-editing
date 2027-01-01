"""look frames: python3 look.py <name> out.png w h spp"""
import sys, time; from place import *
def HZ(L=7500, col='#b3c0cb', s=.95, mx=.86):
    for m in D().materials:
        if m.name.startswith(('sgb','sge','sg','pic')): m['fog'] = 1
    fog(L, col, s, 80, mx)
def wide():
    hdri('day', rot=150, k=1.05, sun=(36, 215), e=5.2, col='#ffe6c4'); tower(); garden(); R = tower_crane(); R['root'].location = (0,0,ROOF); R['slew'].rotation_euler[2] = math.radians(-35); city((0, 3)); sign([('५० मजले',1.0,WHITE)], 21, (-17,-22,ROOF+16), .55, AMBER); HZ(); cam([(0, (62,-92,232), (4,0,188))], 27, 16)
def roof():
    hdri('day', rot=150, k=1.05, sun=(36, 215), e=5.2, col='#ffe6c4'); tower(); garden(); R = tower_crane(); R['root'].location = (0,0,ROOF); R['slew'].rotation_euler[2] = math.radians(200); d = derrick(ang=58, boom=17, mast=6); d['root'].location = (9.5,-1.5,ROOF); d['slew'].rotation_euler[2] = 2.4; city((0, 3)); HZ(); cam([(0, (7,-25,ROOF+5.2), (2.5,2,ROOF+9.5))], 21, 11)
def climb():
    hdri('day', rot=150, k=1.05, sun=(36, 215), e=5.2, col='#ffe6c4');  z = 0; g = Geo(); holed(g, offset(HP, .5), [shaft()], -.24, 0, cgrey()); core_ = cgrey2(); obj(g, 'sl'); c = collar(); R = tower_crane(below=12, free=12); [o_.__setattr__('hide_render', True) for o_ in R['slew'].children_recursive]; J = [jack()[0] for _ in range(2)]; [setattr(j, 'location', (s*1.55, 0, .42)) for j, s in zip(J, (-1, 1))]; cam([(0, (3.6,-5.4,2.1), (.2,0,1.35))], 30, 5.6)
if __name__ == '__main__':
    t0 = time.time(); reset(); globals()[sys.argv[1]](); setup(bounces=4); s = C.scene; s.render.resolution_x, s.render.resolution_y, s.cycles.samples = [int(x) for x in sys.argv[3:6]]; s.camera.data.clip_end = 30000; s.camera.data.clip_start = .1; s.cycles.denoising_prefilter = 'FAST'; s.view_settings.exposure = .25; s.frame_set(1); print('built %.1f' % (time.time()-t0), flush=True); t1 = time.time(); s.render.filepath = os.path.abspath(sys.argv[2]); bpy.ops.render.render(write_still=True); print('render %.1f' % (time.time()-t1))
