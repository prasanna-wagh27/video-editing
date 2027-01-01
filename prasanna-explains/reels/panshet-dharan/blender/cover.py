"""reel cover background: the dam breaks. python3 cover.py <out.png> [w h spp]"""
import scenes as Q, sys, os; from scenes import *
if __name__ == '__main__':
    out = os.path.abspath(sys.argv[1]); w, h, n = [int(x) for x in sys.argv[2:5]] if len(sys.argv) > 4 else (1080, 1920, 24); Q.make('cover_'); s = C.scene; s.frame_set(24)
    s.render.resolution_x, s.render.resolution_y, s.cycles.samples = w, h, n; s.render.image_settings.file_format = 'PNG'; s.render.filepath = out; bpy.ops.render.render(write_still=True); print('ok', out)
