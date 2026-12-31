"""extra CC0 Poly Haven scans for this reel (into prasanna-explains/kit/ph, not in git). Run once per machine, after kit/fetch_ph.py"""
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../../kit'))
import fetch_ph as f, concurrent.futures as c
T = 'mud_cracked_dry_riverbed_002 mud_cracked_dry_03 dry_mud_field_001 gravel_floor excavated_soil_wall farm_soil wood_table_worn red_laterite_soil_stones'.split()
with c.ThreadPoolExecutor(8) as e: list(e.map(f.tex, T))
print('ok', [k for k in T if not os.path.exists(f'{f.A}/{k}_diff.jpg')])
