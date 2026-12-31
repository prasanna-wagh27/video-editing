"""cover background: python3 cover_hd.py <out.exr> <w> <h> <spp>  then grade_hd.py one <exr> ../../cover/bg.jpg s29, then node ../../cover/shot.cjs"""
import sys, bpy; import scenes_hd as H; from scenes_hd import *
def cover(a, b):
    desk_hd(my=8.0); money_hd(13, 2, -.24, .10, 1.7); person(PAL, 'm_gestic_listen_sad_01', (.20,.95,0), -.05, F(a), 30, 'sad', gaze=(-.2,-.4), head=(0,12,3)); cam(a, b, (-.05,-1.95,1.42), (.0,.9,1.50), (-.05,-1.95,1.42), (.0,.9,1.50), 30, 6.3, (.1,.5,1.3))
H.s29 = cover; a, b = make('s29'); s = bpy.context.scene; exr(s); W_, H_, n = map(int, sys.argv[2:5]); s.render.resolution_x, s.render.resolution_y, s.cycles.samples = W_, H_, n; s.render.use_motion_blur = False; s.frame_set(round(F(a+(b-a)*.6))); s.render.filepath = sys.argv[1]; bpy.ops.render.render(write_still=True)
