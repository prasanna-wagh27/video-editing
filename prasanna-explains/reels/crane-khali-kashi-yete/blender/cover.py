"""cover picture: python3 cover.py [w h spp] -> ../cover/bg.jpg"""
import sys; from scenes import *
reset(); T0[0] = 0; pe.T0[0] = 0; done_tower(0, 3); R = crane_at(ROOF, -28, 34, 16); fly([(0, (52,-74,ROOF+27), (3.5,0,ROOF-3)), (3, (52,-74,ROOF+27), (3.5,0,ROOF-3))], 27); HZ()
setup(bounces=4); s = C.scene; s.render.resolution_x, s.render.resolution_y, s.cycles.samples = [int(x) for x in sys.argv[1:4]] if len(sys.argv) > 3 else (1080, 1920, 48); s.cycles.denoising_prefilter = 'FAST'; im = s.render.image_settings; im.file_format = 'OPEN_EXR'; im.color_depth = '16'; s.frame_set(20)
o = ME_+'/../cover/bg.png'; s.render.filepath = os.path.abspath(o)+'.exr'; bpy.ops.render.render(write_still=True); grade_still(os.path.abspath(o)+'.exr', o, 'look'); from PIL import Image; Image.open(o).convert('RGB').save(o.replace('.png', '.jpg'), quality=94); os.remove(o)
