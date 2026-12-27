import sys; from hyva import *; import env, time
v=sys.argv[1]; out=sys.argv[2]; t=time.time(); reset(); setup(720,900,24); r=build(dust=.35,load='gravel' if v!='tip' else None); print('built',round(time.time()-t,1))
g=mesh('g',[(-30,-30,0),(30,-30,0),(30,30,0),(-30,30,0)],[(0,1,2,3)],P('soil'),smooth=False); sky(30,130,.10,dust=1.6,clouds=.5,sun_strength=4.5)
if v=='tip': tilt(r,44)
V=dict(front=((10.2,-6.0,1.7),(1.9,0,1.5),42),side=((1.4,-13,1.7),(1.4,0,1.5),44),rear=((-7.6,-5.6,2.4),(.6,0,1.35),40),face=((8.4,-1.6,1.7),(4.9,0,1.6),50),wheel=((.2,-4.6,.8),(.1,-1,.7),50),tip=((-8,-8.5,2.6),(1.2,0,2.4),34),top=((7.5,-5.5,6.5),(1,0,1.6),38))
p,q,l=V[v]; camera([(1,p,q)],l); uvbox(); s=C.scene; s.render.resolution_x,s.render.resolution_y=[int(x) for x in sys.argv[3:5]] or (900,700); C.scene.camera.data.sensor_fit='HORIZONTAL'; s.render.filepath=out; s.frame_set(1); bpy.ops.render.render(write_still=True); print('done',round(time.time()-t,1), sum(len(o.data.polygons) for o in D().objects if o.type=='MESH'))
