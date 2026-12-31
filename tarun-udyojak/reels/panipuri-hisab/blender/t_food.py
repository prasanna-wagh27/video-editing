import sys; from world import *
w,h,n=[int(x) for x in sys.argv[2:5]]; reset(); hdri('gold',150,1.0,(24,125),4.6,'#ffd9ae')
box('tb',(2.4,1.6,.03),(0,.3,-.016),steel_(.24),None,.004); e=steelplate((0,0,0),.135)
for i in range(6): a=i*PI/3+.3; filled((math.cos(a)*.066,math.sin(a)*.066,.0235),i,None,i*1.3,1.0,tilt=(.12*math.sin(a),-.12*math.cos(a)))
heap((.02,.42,0),150,(.30,.18),1); model('brass_pot_01',None,(-.34,.36,0),.3,1.0); model('yellow_onion',None,(.30,.10,0),.5); model('yellow_onion',None,(.36,.17,0),2.5)
for k,p in ((0,(.22,-.02)),(3,(-.2,-.03))): puri((p[0],p[1],.021),(.3,.2,k),k)
area((-.5,-.5,.8),5,'#fff1dc',.5,(0,0,0)); cam([(0,(.10,-.50,.30),(0,.02,.03))],50,4.0,(0,-.06,.04))
setup(w,h,n); s=C.scene; s.render.filepath=os.path.abspath(sys.argv[1]); s.render.image_settings.file_format='PNG'; s.cycles.use_denoising=True; bpy.ops.render.render(write_still=True)
