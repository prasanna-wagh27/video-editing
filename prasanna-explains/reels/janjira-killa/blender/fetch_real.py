"""CC0 scans (Poly Haven) for the Janjira reel -> prasanna-explains/kit/ph (not in git). run once per machine"""
import sys, os, json, concurrent.futures as c
K = os.path.abspath(os.path.dirname(os.path.abspath(__file__))+'/../../../kit'); sys.path.insert(0, K); import fetch_ph as f
M = 'dutch_ship_large_01 dutch_ship_medium ship_pinnace cannon_01 coast_rocks_01 coast_rocks_05 coast_land_rocks_02 boulder_01 namaqualand_boulder_02 namaqualand_boulder_05 island_tree_02 wine_barrel_01'.split()
T = 'coral_fort_wall_01 coral_fort_wall_02 kyrenia_castle_wall seaworn_sandstone_brick old_stone_wall medieval_blocks_05 rock_wall_10 defense_wall_02 medieval_wood wood_table_worn cobblestone_floor_001 red_laterite_soil_stones'.split()
S = 'kloofendal_43d_clear_puresky qwantani_noon_puresky kloppenheim_02_puresky'.split()
def t(x):
    fn, k = x; err = None
    for i in range(3):
        try: fn(k); return
        except Exception as e: err = e
    print('FAILED', fn.__name__, k, err)
if __name__ == '__main__':
    with c.ThreadPoolExecutor(8) as e: list(e.map(t, [(f.model, k) for k in M]+[(f.tex, k) for k in T]+[(f.sky, k) for k in S]))
    print('ok')
