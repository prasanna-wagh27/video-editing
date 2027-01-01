"""extra CC0 scans (Poly Haven) for this reel -> prasanna-explains/kit/ph (not in git). run once, after panipuri-hisab/blender/fetch_real.py"""
import sys, os, concurrent.futures as c
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.abspath(H+'/../../../../prasanna-explains/kit')); import fetch_ph as f
T = 'walnut_veneer rosewood_veneer1 teak_veneer wood_cabinet_worn_long plywood granite_tile granite_tile_02 granite_tile_04 marble_01 terrazzo_tiles floor_tiles_06 worn_tile_floor leather_red_02 brown_leather fabric_leather_01 black_walnut_veneer_01 interior_tiles'.split()
M = 'wine_bottles_01 wine_barrel_01 hanging_picture_frame_01 standing_picture_frame_01 desk_lamp_arm_01 binder_notebook metal_toolbox steel_frame_shelves_02 wooden_crate_02 dining_chair_02 book_encyclopedia_set_01'.split()
def t(x):
    try: x[0](x[1])
    except Exception as e: print('FAILED', x[1], e)
with c.ThreadPoolExecutor(12) as e: list(e.map(t, [(f.tex, k) for k in T]+[(f.model, k) for k in M]))
print('ok')
