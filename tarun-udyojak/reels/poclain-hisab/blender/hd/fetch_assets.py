"""Download the scanned models, textures and skies of the HD version into blender/hd/assets (not in git). usage: python3 fetch_assets.py
Poly Haven = CC0. Objaverse objects = CC-BY, credited in ../../CREDITS.md. MakeHuman packs: see prep_people_hd.py."""
import json, os, subprocess, gzip, sys
from concurrent.futures import ThreadPoolExecutor
A = os.path.dirname(os.path.abspath(__file__))+'/assets'
def dl(u, f):
    if os.path.exists(f) and os.path.getsize(f): return
    os.makedirs(os.path.dirname(f), exist_ok=True); r = subprocess.run(['curl', '-sfL', '--retry', '3', '-m', '400', '-A', 'asset-fetch/1.0', '-o', f+'.part', u]); os.replace(f+'.part', f) if r.returncode == 0 else print('FAILED', u)
def info(k):
    f = f'{A}/ph/{k}.json'; dl('https://api.polyhaven.com/files/'+k, f); return json.load(open(f))
HDRI = dict(rosendal_plains_2='8k', clarens_midday='8k', kiara_8_sunset='4k', goegap_road='4k')
TEX = dict(red_mud_stones='4k', red_laterite_soil_stones='2k', muddy_tracks='4k', dirt_floor='2k', dark_rock='4k', rock_ground='2k', quarry_wall='2k', concrete_wall_008='2k', concrete_layers='2k', wood_table_worn='4k', weathered_planks='2k', asphalt_02='2k', box_profile_metal_sheet='2k', corrugated_iron='2k', excavated_soil_wall='2k', rusty_metal_04='2k', metal_plate_02='2k', denim_fabric='2k', leather_red_02='2k', dry_ground_rocks='2k', red_brick_03='2k')
MODEL = 'namaqualand_boulder_02 namaqualand_boulder_03 namaqualand_boulder_05 rock_09 rock_07 namaqualand_rocks_01 namaqualand_stones_01 stone_01 barrel_03 Barrel_01 Barrel_02 concrete_road_barrier concrete_road_barrier_02 metal_jerrycan metal_toolbox pipe_wrench combination_wrench adjustable_wrench shrub_01 shrub_02 shrub_03 shrub_04 searsia_lucida searsia_burchellii jacaranda_tree island_tree_01 island_tree_02 island_tree_03 tree_small_02 grass_medium_01 grass_medium_02 modular_electricity_poles old_tyre small_oil_can_01 plastic_monobloc_chair_01 cement_bag wooden_crate_02 clipboard binder_notebook rusted_spade_01 oil_tin plastic_thermos'.split()
OBJ = dict(excavator='ef66e8b2650a44b6bc91edd2c0327a34', tata='be4e08a6', padlock='91827ac5', crane='0f8befc2', cones='e03b1d2d', site='128363dc', helmet='01d38bfe', dirtpile='c86a4e9d')
def hdri(k): dl(info(k)['hdri'][HDRI[k]]['exr']['url'], f'{A}/hdri/{k}.exr')
def tex(k):
    j = info(k); r = TEX[k]
    for m, n in (('Diffuse','diff'),('nor_gl','nor'),('Rough','rough'),('Displacement','disp'),('AO','ao')):
        if m in j: q = j[m].get(r) or j[m]['2k']; e = 'jpg' if 'jpg' in q and m != 'Displacement' else 'png'; dl(q[e]['url'], f'{A}/tex/{k}_{n}.{e}')
def model(k):
    j = info(k)
    if 'gltf' not in j: print('no model', k); return
    q = j['gltf'].get('2k', j['gltf'].get('1k'))['gltf']; d = f'{A}/models/{k}'; [dl(v['url'], f'{d}/{p}') for p, v in q['include'].items()]; dl(q['url'], f'{d}/{k}.gltf')
def objs():
    f = A+'/obj/paths.json.gz'; dl('https://huggingface.co/datasets/allenai/objaverse/resolve/main/object-paths.json.gz', f); P = json.load(gzip.open(f))
    for n, u in OBJ.items(): dl('https://huggingface.co/datasets/allenai/objaverse/resolve/main/'+next(P[k] for k in P if k.startswith(u)), f'{A}/obj/{n}.glb')
if __name__ == '__main__':
    with ThreadPoolExecutor(10) as ex: [r.result() for r in [ex.submit(hdri, k) for k in HDRI]+[ex.submit(tex, k) for k in TEX]+[ex.submit(model, k) for k in MODEL]+[ex.submit(objs)]]
