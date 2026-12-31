"""Clean, join and normalise the downloaded models into assets/props.blend: base centre at the origin, real size, +x forward."""
import bpy, numpy as np, os, math
from mathutils import Matrix, Vector
A = os.path.dirname(os.path.abspath(__file__))+'/assets'; bpy.ops.wm.read_factory_settings(use_empty=True); KEEP = []
def imp(p): pre = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=p); bpy.context.view_layer.update(); return [o for o in bpy.data.objects if o not in pre]
def join(O, name, M=None, base=True):
    O = [o for o in O if o.type == 'MESH']; bpy.ops.object.select_all(action='DESELECT')
    for o in O:
        W = o.matrix_world.copy(); o.parent = None; o.data = o.data.copy(); o.data.transform(W); o.matrix_world = Matrix(); o.select_set(True)
        for u in o.data.uv_layers: u.name = 'UVMap'; break
    bpy.context.view_layer.objects.active = O[0]
    if len(O) > 1: bpy.ops.object.join()
    o = O[0]; 
    if M is not None: o.data.transform(M)
    v = np.empty(len(o.data.vertices)*3); o.data.vertices.foreach_get('co', v); v = v.reshape(-1,3); lo, hi = v.min(0), v.max(0)
    if base: o.data.transform(Matrix.Translation((-(lo[0]+hi[0])/2, -(lo[1]+hi[1])/2, -lo[2])))
    o.name = 'p_'+name; o.data.name = 'p_'+name; KEEP.append(o); print(name, len(o.data.polygons), (hi-lo).round(3)); return o
def clear():
    for o in list(bpy.data.objects):
        if o not in KEEP: bpy.data.objects.remove(o)
def yaw(O):       # long axis onto x
    P = np.concatenate([np.array([(o.matrix_world@x.co)[:2] for x in o.data.vertices]) for o in O if o.type == 'MESH']); P -= P.mean(0); w, V = np.linalg.eigh(P.T@P); a = V[:,1]; return Matrix.Rotation(-math.atan2(a[1], a[0]), 4, 'Z')
G = lambda n: f'{A}/obj/{n}.glb'
O = imp(G('cones')); by = lambda s: [o for o in O if o.name.startswith(s)]
for s, n in (('Traffic_Cone_3_1.001','cone'),('Traffic_Cone_3_2.001','cone2'),('Bollard_1.001','bollard'),('Vertical_Panel_1.001','vpanel')): join(by(s), n)
clear(); O = imp(G('site')); b = [o for o in O if 'Barrier_003' in o.name]; join(b, 'barricade', Matrix.Scale(.30, 4)@yaw(b)); clear()
O = imp(G('tata')); Y = yaw(O); join(O, 'tata', Matrix.Scale(.093, 4)@Y); clear()
O = imp(G('padlock')); join([o for o in O if o.name in ('Object_3','Object_4','Object_5','Object_6','Object_8')], 'lockraw', Matrix.Scale(.01, 4), False); clear()
O = imp(G('dirtpile')); join(O, 'dirt', Matrix.Scale(1.9, 4)); clear(); O = imp(G('crane')); join(O, 'crane', Matrix.Scale(1.0, 4)); clear()
sp = {'searsia_burchellii':1,'searsia_lucida':1,'shrub_02':1,'shrub_03':1,'grass_medium_01':1,'grass_medium_02':1,'namaqualand_rocks_01':1,'namaqualand_stones_01':1}
for d in 'namaqualand_boulder_02 namaqualand_boulder_03 namaqualand_boulder_05 namaqualand_rocks_01 namaqualand_stones_01 rock_07 stone_01 barrel_03 Barrel_01 Barrel_02 concrete_road_barrier concrete_road_barrier_02 metal_jerrycan metal_toolbox pipe_wrench combination_wrench adjustable_wrench shrub_02 shrub_03 shrub_04 searsia_lucida searsia_burchellii grass_medium_01 grass_medium_02 old_tyre small_oil_can_01 plastic_monobloc_chair_01 cement_bag wooden_crate_02 clipboard oil_tin plastic_thermos rusted_spade_01'.split():
    O = imp(f'{A}/models/{d}/{d}.gltf')
    if d in sp: [join([o], o.name.replace('_LOD0','')) for o in [o for o in O if o.type == 'MESH']]
    else: join(O, d)
    clear()
for m in bpy.data.materials: m.use_fake_user = False
bpy.data.orphans_purge(do_recursive=True); print(len(bpy.data.images)); bpy.ops.file.pack_all(); bpy.ops.wm.save_as_mainfile(filepath=A+'/props.blend', compress=False)
