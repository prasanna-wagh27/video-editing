"""villa photo used on the phone screens (own render, saved as ui/villa_photo.jpg)"""
from scenes import *
PS.T0 = 0; reset(); setup(864, 864, 8); day(amp=1.2); flamingo((1.6,-2.2,.02), 2.6); C.scene.render.image_settings.file_format = 'JPEG'
camera([(1,(-4.6,-12.6,3.1),(.4,3.2,2.2))], 27); C.scene.render.filepath = UI+'/villa_photo.jpg'; bpy.ops.render.render(write_still=True)
