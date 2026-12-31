import sys; from world import *
w,h,n=[int(x) for x in sys.argv[2:5]]; V=sys.argv[5]; reset(); K=float(os.environ.get('K',.42))
if V=='gold': hdri('gold',150,1.25,(30,222),8.5,'#ffcf98',.6); bazaar(lit=False); thela(empty('t',(0,.9,0)),lamps=.7); cam([(0,(-3.0,-2.35,1.45),(.55,1.35,1.62))],27,2.4,(-.5,.4,1.1))
if V=='dusk': hdri('dusk1',60,K,(8,250),.0); bazaar(wet=.74); thela(empty('t',(0,.9,0)),lamps=3.0); area((-2.4,-2.4,2.4),22,'#ffcf9a',1.0,(0,.6,1.2)); cam([(0,(-2.7,-2.9,1.10),(.45,1.35,1.52))],28,2.0,(-.4,.4,1.1))
if V=='food':
    hdri('gold',150,1.1,(30,222),6.5,'#ffcf98',.6); bazaar(lit=False); e=empty('t',(0,.9,0)); thela(e,lamps=1.2); T=.90
    for o in list(D().objects):
        if o.name.startswith('poster') or o.name.startswith('th_price'): o.hide_render=True
    pl=empty('p',(.27,.66,T)); [setattr(o,'hide_render',True) for k in ('kt','bt') for o in D().objects if o.name.startswith(k) and o.parent==e and False]
    # clear the counter front for the plate
    for o in list(e.children):
        if o.name.startswith(('kt','bt')): o.hide_render=True
    steelplate((0,0,0),.135,pl); [filled((math.cos(a)*.066,math.sin(a)*.066,.0235),i,pl,i*1.3,1.0,tilt=(.12*math.sin(a),-.12*math.cos(a))) for i,a in enumerate(np.arange(6)*PI/3+.3)]
    for k,x in enumerate(('dhania','sev')): katori((-.17+.44*k,.02,0) if k==0 else (.24,.10,0),x,pl)
    area((.0,-.1,1.7),5,'#ffe6c4',.5,(.27,.66,.95)); cam([(0,(.36,.10,1.17),(.25,.72,.955))],38,3.2,(.27,.60,.93))
setup(w,h,n); s=C.scene; s.view_settings.look='AgX - Medium High Contrast'; s.view_settings.exposure=float(os.environ.get('EV',0)); s.render.filepath=os.path.abspath(sys.argv[1]); s.render.image_settings.file_format='PNG'; s.cycles.use_denoising=True; bpy.ops.render.render(write_still=True)
