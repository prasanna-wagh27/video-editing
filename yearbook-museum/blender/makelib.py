"""one light .blend of plants (first LODs, merged per plant) so scenes load in a second: YB=.. python3 makelib.py"""
from kit import *
reset(); keep = []
for k, pick in (('fir_tree_01', '_c_'), ('island_tree_01', ''), ('island_tree_02', ''), ('shrub_01', ''), ('shrub_02', ''), ('shrub_03', ''), ('shrub_04', ''), ('fern_02', ''), ('grass_medium_01', ''), ('grass_medium_02', ''), ('rock_moss_set_01', ''), ('namaqualand_boulder_02', ''), ('namaqualand_boulder_04', ''), ('periwinkle_plant', '')):
    e, new = model(k)
    for o in new:
        if o.type == 'MESH' and pick in o.name: 
            m = o.matrix_world.copy(); o.parent = None; o.matrix_world = m; bpy.context.view_layer.update(); o.data.transform(Matrix.Diagonal((*o.scale, 1)) @ Matrix.Identity(4)) if False else None
            o.location = (0,0,0); keep.append(o); print(o.name, len(o.data.polygons), [round(x, 2) for x in o.dimensions], flush=True)
        else: D.objects.remove(o)
D.libraries.write(f'{PH}/plants.blend', set(keep), path_remap='ABSOLUTE', compress=False)
