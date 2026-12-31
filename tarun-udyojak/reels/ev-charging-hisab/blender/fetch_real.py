"""CC0 photo-scanned models, textures and skies (Poly Haven) for this reel -> prasanna-explains/kit/ph (not in git). run once"""
import sys, os, json, concurrent.futures as c
K = os.path.abspath(os.path.dirname(os.path.abspath(__file__))+'/../../../../prasanna-explains/kit'); sys.path.insert(0, K); import fetch_ph as f
M = 'exterior_aircon_unit modular_electricity_poles modular_electric_cables rollershutter_door rollershutter_window_01 rollershutter_window_02 street_lamp_02 small_lpg_tank propane_tank brass_pot_01 brass_pot_02 pot_enamel_01 lightbulb_01 plastic_crate_01 plastic_crate_02 plastic_crate_03 plastic_monobloc_chair_01 yellow_onion cement_bag metal_trash_can trashbag utility_box_01 power_box_01 plastic_jerrycan metal_stool_01 wall_clock modular_pipes_plastic_01 plastic_container cardboard_box_01 classic_laptop metal_office_desk steel_frame_shelves_01 water_manhole_cover food_lime_01 potted_plant_04 planter_pot_clay wooden_crate_01 hanging_industrial_lamp'.split()
T = 'worn_asphalt asphalt_02 painted_plaster_wall blue_plaster_weathered yellow_plaster damaged_plaster peeling_painted_wall worn_plaster_wall painted_metal_shutter rusted_shutter concrete_pavement concrete_pavement_02 pavement_04 corrugated_iron rusty_painted_metal green_metal_rust terry_cloth denim_fabric wood_table_worn painted_concrete metal_plate red_plaster_weathered grey_plaster_02 cobblestone_pavement large_floor_tiles_02'.split()
S = 'belfast_sunset_puresky industrial_sunset_puresky qwantani_dusk_1_puresky qwantani_dusk_2_puresky evening_road_01_puresky qwantani_sunset_puresky'.split()
def t(x):
    fn, k = x
    for i in range(3):
        try: fn(k); return
        except Exception as e: err = e
    print('FAILED', k, err)
if __name__ == '__main__':
    with c.ThreadPoolExecutor(12) as e: list(e.map(t, [(f.model, k) for k in M]+[(f.tex, k) for k in T]+[(f.sky, k) for k in S]))
    print('ok')
