"""extra CC0 Poly Haven scans for this reel, into kit/ph. Run once per machine, after kit/fetch_ph.py"""
import sys, os, concurrent.futures as c; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))+'/../../../kit')
from fetch_ph import *
with c.ThreadPoolExecutor(10) as e:
    J = [e.submit(tex, k) for k in 'square_concrete_pavers concrete_pavement rectangular_facade_tiles_02 box_profile_metal_sheet plywood rusty_painted_metal granite_tile worn_asphalt damaged_plaster white_rough_plaster interlocking_concrete_pavers metal_plate gravelly_sand concrete_panels rough_plaster_03 rusty_metal_sheet clean_asphalt metal_grate_rusty'.split()]+[e.submit(model, k) for k in 'exterior_aircon_unit hand_truck combination_wrench adjustable_wrench metal_toolbox flood_lights power_box_01 cement_bag island_tree_02 island_tree_01 concrete_road_barrier ladder_sectioned_01 ratchet_wrench industrial_pastic_container portable_generator shrub_03 cross_pein_hammer garden_gloves_01'.split()]+[e.submit(sky, k) for k in 'kloofendal_43d_clear_puresky qwantani_afternoon_puresky industrial_sunset_puresky qwantani_mid_morning_puresky'.split()]
    for j in J:
        try: j.result()
        except Exception as x: print('fail', x)
print('ok')
