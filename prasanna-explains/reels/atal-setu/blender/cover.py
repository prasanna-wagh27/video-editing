"""reel cover background: bridge above, sea and mud cut open, piles down to black rock. python3 cover.py <out.png> [w h spp]"""
import scenes as Q, sys, os; from scenes import *
def cover(a, b):
    day(k=1.35, sun=(36,205), e=6.4); strata((a, b), md=30); S, P_ = bay(-125, 5); [setattr(pile_group(-36.5, .3, 1.15), 'location', (x,0,0)) for x in np.arange(-125, 126, 50)]; flow_cars(26, a, b, (-60, 60), 20, seed=11); boat((-21,-1,0) if 0 else (-24,26,0), .2, a, b, 3, 1.3, 1); HZ(); fly([(a, (-17,-84,25), (1,0,-13.5)), (b, (-17,-84,25), (1,0,-13.5))], 27)
if __name__ == '__main__':
    out = os.path.abspath(sys.argv[1]); w, h, n = [int(x) for x in sys.argv[2:5]] if len(sys.argv) > 4 else (1080, 1920, 32); Q.CUTS['cover'] = (0, 3); Q.cover = cover; Q.make('cover'); s = C.scene; s.frame_set(30); s.view_settings.exposure = .3
    s.render.resolution_x, s.render.resolution_y, s.cycles.samples = w, h, n; s.render.image_settings.file_format = 'PNG'; s.render.filepath = out; bpy.ops.render.render(write_still=True); print('ok', out)
