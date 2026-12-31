"""second light library: photo-scanned rocks, cliffs, pier, cakes, trees, flowers -> ph/scans.blend"""
from kit import *
import sys
reset(); keep = []
for k in 'namaqualand_boulder_02 namaqualand_boulder_03 namaqualand_boulder_04 namaqualand_boulder_05 namaqualand_boulder_06 namaqualand_boulders_01 namaqualand_rocks_01 namaqualand_cliff_01 namaqualand_cliff_02 mountainside rock_face_01 rock_face_02 rock_moss_set_02 sand_rocks_small_01 modular_wooden_pier strawberry_chocolate_cake carrot_cake round_wooden_table_01 carved_wooden_plate brass_diya_lantern wooden_lantern_01 flower_empodium flower_ursinia celandine_01 dandelion_01 dead_tree_trunk tree_small_02 pine_sapling_medium'.split():
    try: e, new = model(k)
    except Exception as x: print('FAIL', k, x); continue
    bpy.context.view_layer.update(); j = 0
    for o in new:
        if o.type == 'MESH':
            m = o.matrix_world.copy(); o.parent = None; o.data.transform(m); o.matrix_world = Matrix.Identity(4); b = np.array([v[:] for v in o.bound_box]); c = (b.min(0)+b.max(0))/2; o.data.transform(Matrix.Translation((-c[0], -c[1], -b[:, 2].min()))); o.name = f'{k}__{j}'; j += 1; keep.append(o); print(o.name, len(o.data.polygons), [round(float(x), 2) for x in b.max(0)-b.min(0)], [m.name for m in o.data.materials][:3], flush=True)
        else: D.objects.remove(o)
D.libraries.write(f'{PH}/scans.blend', set(keep), path_remap='ABSOLUTE', compress=False)
