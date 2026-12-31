"""reel cover background: the seven islands before the walls and the reclamation. python3 cover.py <out.png> [w h spp]"""
import sys, os; from shots import *; import shots as SH
def cover(a, b):
    isl(a, b); go(a, b, (-4300,-13600,9300), (150,-2700,0), (-4300,-13600,9300), (150,-2700,0), 30, haze=IH, clip=160000)
if __name__ == '__main__':
    out = os.path.abspath(sys.argv[1]); w, h, n = [int(x) for x in sys.argv[2:5]] if len(sys.argv) > 4 else (1080, 1920, 32); SH.CUTS['cover'] = (0, 3); SH.cover = cover; SH.make('cover'); s = C.scene; s.frame_set(30); s.view_settings.exposure = .3
    s.render.resolution_x, s.render.resolution_y, s.cycles.samples = w, h, n; s.render.image_settings.file_format = 'PNG'; s.render.filepath = out; bpy.ops.render.render(write_still=True); print('ok', out)
