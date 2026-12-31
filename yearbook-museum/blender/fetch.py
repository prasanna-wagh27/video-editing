"""CC0 Poly Haven textures, skies and models into <root>/ph (not in git): fetch.py <root>"""
import json, os, sys, urllib.request as u, concurrent.futures as c
R = sys.argv[1]+'/ph'; os.makedirs(R, exist_ok=True)
g = lambda x: u.urlopen(u.Request(x, headers={'User-Agent': 'blender-script/1.0'}), timeout=120).read()
api = lambda k: json.loads(g('https://api.polyhaven.com/files/'+k))
def put(p, url):
    if not os.path.exists(p): os.makedirs(os.path.dirname(p), exist_ok=True); d = g(url); open(p+'.t', 'wb').write(d); os.replace(p+'.t', p)
def tex(k):
    f = api(k)
    for m, s in (('Diffuse', 'diff'), ('nor_gl', 'nor'), ('Rough', 'rough')):
        if m in f: put(f'{R}/{k}_{s}.jpg', f[m]['2k']['jpg']['url'])
def sky(k): put(f'{R}/{k}.hdr', api(k)['hdri']['4k' if 'pure' in k else '1k']['hdr']['url'])
def model(k):
    f = api(k)['gltf']; q = f.get('1k') or f[min(f)]; q = q['gltf']; put(f'{R}/m/{k}/{k}.gltf', q['url']); [put(f'{R}/m/{k}/{p}', v['url']) for p, v in q['include'].items()]
T = 'marble_01 white_plaster_02 snow_02 snow_field_aerial velour_velvet aerial_rocks_02 rock_face_03 herringbone_parquet pine_bark palm_tree_bark forrest_ground_01 aerial_beach_01 herringbone_pavement_02 patterned_slate_tiles aerial_grass_rock coast_sand_01 brown_mud_leaves_01 red_sandstone_tiles stone_tiles_02 river_small_rocks dry_riverbed_rock ganges_river_pebbles weathered_planks wood_planks_grey old_planks_02 plastered_wall_04 worn_plaster_wall white_rough_plaster yellow_plaster painted_plaster_wall gingham_check rock_face_04 cliff_side dark_rock snow_03 grass_path_2 leaves_forest_ground wood_table_worn lacquered_cherry_wood marble_tiles aerial_ground_rock rocks_ground_04 terry_cloth plastered_wall_02'.split()
S = 'kloofendal_48d_partly_cloudy_puresky qwantani_puresky snow_field_puresky qwantani_late_afternoon_puresky church_museum qwantani_dusk_2_puresky qwantani_night_puresky qwantani_sunset_puresky kloofendal_misty_morning_puresky warm_restaurant_night comfy_cafe table_mountain_1_puresky alps_field'.split()
M = 'Chandelier_01 fir_tree_01 marble_bust_01 potted_plant_01 fancy_picture_frame_01 island_tree_01 island_tree_02 shrub_01 shrub_02 shrub_03 shrub_04 fern_02 grass_medium_01 grass_medium_02 rock_moss_set_01 namaqualand_boulder_02 namaqualand_boulder_04 street_lamp_01 periwinkle_plant large_castle_door brass_candleholders strawberry_chocolate_cake carrot_cake pine_tree_01 modular_wooden_pier namaqualand_boulder_03 namaqualand_boulder_05 namaqualand_boulder_06 namaqualand_boulders_01 namaqualand_rocks_01 namaqualand_cliff_01 namaqualand_cliff_02 mountainside coast_rocks_02 rock_face_01 rock_face_02 round_wooden_table_01 carved_wooden_plate brass_diya_lantern tree_small_02 jacaranda_tree island_tree_03 flower_empodium flower_ursinia celandine_01 dandelion_01 pine_sapling_medium dead_tree_trunk rock_moss_set_02 sand_rocks_small_01 wooden_lantern_01'.split()
def run(a):
    try: a[0](a[1]); return None
    except Exception as e: return a[1], repr(e)
with c.ThreadPoolExecutor(8) as e: print([r for r in e.map(run, [(tex, k) for k in T]+[(sky, k) for k in S]+[(model, k) for k in M]) if r])
