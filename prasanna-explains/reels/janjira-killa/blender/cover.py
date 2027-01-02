"""still for the cover: the gate almost hidden between its two bastions, a boat looking for it. usage: python3 cover.py <out.png> [w h spp]"""
import scenes as Q; from scenes import *; import grade_r as GR, cv2
def cover(a, b):
    day((52,186)); sea((a, b), 'full', waves=(-10,-130,240,.75)); coast(); fort(); boat((-13,Y0-35,.1), 1.05, a, b, 0, True, seed=3); air()
    cam([(a, (-42,Y0-74,15), (-1,Y0-4,15.5)), (b, (-42,Y0-74,15), (-1,Y0-4,15.5))], 30, None)
if __name__ == '__main__':
    out = os.path.abspath(sys.argv[1]); W, H, n = [int(x) for x in sys.argv[2:5]] if len(sys.argv) > 4 else (1080, 1920, 20); CUTS['cover'] = (0, 3); make('cover', cover); s = C.scene; s.frame_set(40); s.render.resolution_x, s.render.resolution_y, s.cycles.samples = W, H, n; im = s.render.image_settings; im.file_format = 'OPEN_EXR'; im.color_mode = 'RGB'; im.color_depth = '16'; s.render.filepath = out[:-4]+'.exr'; bpy.ops.render.render(write_still=True); GR.G.EXPO['cover'] = .30; cv2.imwrite(out, cv2.resize(GR.finish(GR.rd(out[:-4]+'.exr'), 'cover', 0), (W, H), interpolation=cv2.INTER_AREA)[..., ::-1]); os.remove(out[:-4]+'.exr')
