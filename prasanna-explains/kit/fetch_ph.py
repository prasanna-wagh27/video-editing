"""downloads the CC0 Poly Haven textures and skies used by real.py into kit/ph (about 260 MB, not in git)"""
import json, os, urllib.request as u, concurrent.futures as c
A = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'ph'); os.makedirs(A, exist_ok=True); g = lambda x: u.urlopen(u.Request(x, headers={'User-Agent': 'blender-script/1.0'}), timeout=60).read()
MODELS = 'jacaranda_tree old_military_crate'.split()
T = 'aerial_rocks_02 cliff_side rock_face_03 aerial_grass_rock dirt_aerial_02 aerial_ground_rock asphalt_04 asphalt_02 concrete_wall_006 concrete_wall_008 brushed_concrete rock_wall_02 concrete_floor_02 forrest_ground_01 rough_concrete brown_mud_03 aerial_mud_1 aerial_beach_01 rusty_metal_02 rust_coarse_01 blue_metal_plate container_side aerial_asphalt_01 coast_land_rocks_01 sparse_grass leafy_grass concrete_wall_004 hessian_230 brown_mud brown_mud_rocks_01 red_laterite_soil_stones clay_roof_tiles_02 clay_roof_tiles_03 roof_tiles_14 worn_plaster_wall rough_plaster_brick_02 denim_fabric_04 dirt_floor stone_brick_wall_001'.split()
S = 'kloofendal_48d_partly_cloudy_puresky qwantani_late_afternoon_puresky kloofendal_overcast_puresky qwantani_puresky overcast_soil_puresky citrus_orchard_puresky'.split()
def tex(k):
    f = json.loads(g('https://api.polyhaven.com/files/'+k))
    for m, s in (('Diffuse', 'diff'), ('nor_gl', 'nor'), ('Rough', 'rough'), ('Displacement', 'disp')):
        p = f'{A}/{k}_{s}.jpg'
        if m in f and '2k' in f[m] and not os.path.exists(p): open(p, 'wb').write(g(f[m]['2k']['jpg']['url']))
def sky(k):
    p = f'{A}/{k}.hdr'
    if not os.path.exists(p): open(p, 'wb').write(g(json.loads(g('https://api.polyhaven.com/files/'+k))['hdri']['2k']['hdr']['url']))
def model(k):
    r = json.loads(g('https://api.polyhaven.com/files/'+k))['gltf']['1k']['gltf']; d = f'{A}/{k}'; os.makedirs(d+'/textures', exist_ok=True)
    for q, v in [(k+'.gltf', r)]+list(r['include'].items()):
        if '..' not in q and not os.path.exists(d+'/'+q): open(d+'/'+q, 'wb').write(g(v['url']))
if __name__ == '__main__':
    with c.ThreadPoolExecutor(8) as e: list(e.map(tex, T)); list(e.map(sky, S)); list(e.map(model, MODELS))
    print('ok', len(os.listdir(A)))
