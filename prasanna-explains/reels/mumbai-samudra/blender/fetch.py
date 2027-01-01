"""extra CC0 Poly Haven scans for this reel, into kit/ph. Run once per machine, after kit/fetch_ph.py"""
import sys, os, concurrent.futures as c; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))+'/../../../kit')
from fetch_ph import *
with c.ThreadPoolExecutor(10) as e:
    J = [e.submit(tex, k) for k in 'mud_cracked_dry_03 coast_sand_rocks_02 seaworn_stone_tiles medieval_blocks_05 grassy_cobblestone brown_mud_leaves_01 coast_sand_01 rock_boulder_cracked damaged_plaster grey_plaster_02 red_laterite_soil_stones plastered_wall_04 painted_plaster_wall worn_plaster_wall'.split()]+[e.submit(model, k) for k in 'dutch_ship_large_01 ship_pinnace namaqualand_boulder_02 namaqualand_boulder_03 namaqualand_boulder_05 island_tree_02 shrub_03 grass_medium_01 rock_07 rock_09 namaqualand_boulder_04 namaqualand_boulder_06 boulder_01 stone_01 moon_rock_03 moon_rock_05 moon_rock_07 trashbag'.split()]+[e.submit(sky, k) for k in 'industrial_sunset_puresky evening_road_01_puresky'.split()]
    for j in J:
        try: j.result()
        except Exception as x: print('fail', x)
