"""one function per shot. scenes.py <shot> still out.png '%.1,%.9' [w h spp] | render outdir w h spp [f0 f1 step]"""
import time
from fort import *
import fort as FT
os.environ['SHOTS'] = HR+'/shots.json'
FAST = {'s03','s07','s09','s16','s18','s26','s30','s33','s35'}     # every frame rendered: flag, spray, blast, falling cannon, fast flights past palms
# --- SCENES ---  (camera distances in real metres; Y0 = front wall line, about y = -79)
FR = 1/30
def top3(a, b): return [(-150,-205,0), (150,-170,0), (30,-250,0)]
def s01(a, b):   # chased on the open sea
    day((44,140)); sea((a, b), 'none', waves=(0,40,240,1.25)); coast(1900); ship('big', (13,88,0), -1.72, a, b, 6, 1.0, 1); ship('large', (-25,120,0), -1.45, a, b, 6, 1.0, 2); ship('mid', (-3,185,0), -1.6, a, b, 6, 1.1, 4); boat((-2.5,14,.1), -1.50, a, b, 4.2, seed=1); air(); cam([(a, (3.4,-10,2.8), (-1.5,30,8.5)), (b, (2.6,-14,2.6), (-1,30,9))], 24, None)
def s02(a, b):   # a bare rock in the middle of the sea
    day(); sea((a, b), 'rock'); coast(1700); rock(); boat((-34,-104,0), .95, a, b, 6, seed=2); air(); cam([(a, (-105,-270,92), (0,-10,4)), (b, (-52,-165,44), (0,-8,7))], 27, None)
def s03(a, b):   # flag on the rock
    day(); sea((a, b), 'rock'); coast(1700); rock(); z = float(rock_h(np.array([-6.]), np.array([-20.]))[0])-1.0; f = flag((-6,-20,z), 11, None, L=6.5); POPS.append(w('झाला')); keys(f, 'location', [(a, (-6,-20,z+9)), (a+.28, (-6,-20,z-.5)), (a+.38, (-6,-20,z))]); air(); cam([(a, (-15,-58,z-.5), (-4.5,-20,z+4.2)), (b, (-12,-50,z-1), (-4.5,-20,z+4.8))], 30, None)
def s04(a, b):   # boats reach the rock
    day(); sea((a, b), 'rock', waves=(-10,-140,240,.9)); coast(1700); rock()
    for i, (x, y, q) in enumerate(((-24,-150,1.25),(3,-180,1.5),(-34,-182,1.25),(20,-146,1.75),(-13,-199,1.4),(-2,-130,1.5))): boat((x,y,.05), q, a, b, 6.5, True, ('#8a3b2a','#a5623a','#6d4a30')[i % 3], ('#f3e6ca','#e8b98a','#f6f0e0')[i % 3], i)
    air(); cam([(a, (-20,-236,10), (-4,-80,7)), (b, (-16,-214,8), (-4,-80,9))], 27, None)
def rise(o, ks): keys(o, 'location', [(t, (0,0,z)) for t, z in ks])
def s05(a, b):   # the wall comes up out of the water, all round
    day(); sea((a, b), 'ring'); coast(); rock(); g = ring(None, False, False); rise(g, [(a, -15.5), (a+.35, -15.0), (b, -4.5)]); air(); cam([(a, (-175,-245,128), (0,-4,2)), (b, (-140,-225,104), (0,-4,2))], 27, None)
def s06(a, b):   # forty feet
    day((44,200)); sea((a, b), 'ring', waves=(-10,-100,240,.7)); coast(); rock(); g = ring(None, False, False); t = w('चाळीस'); rise(g, [(a-.1, -9.5), (t+.55, -.3), (t+.75, 0)]); boat((4.6,Y0-10,.1), 2.9, a, b, .9, False, seed=3); c = (-7,Y0-31,3.0)
    for z0, z1 in ((.3,12.2),): o = cyl('ms', (0,0,0), (0,0,1), .10, glow(AMBER, 2.6)); o.location = (-3.6,Y0-2.4,z0); [(setattr(o, 'scale', (1,1,max(1e-3, v*(z1-z0)))), o.keyframe_insert('scale', frame=F(tt))) for tt, v in ((t-.05, 0), (t+.55, 1))]; POPS.extend([t, t+.3]); e1 = box('m1', (1.6,.14,.16), (-3.6,Y0-2.4,z0), glow(AMBER, 2.6), None, 0); e2 = box('m2', (1.6,.14,.16), (-3.6,Y0-2.4,z1), glow(AMBER, 2.6), None, 0); vis(e1, [(a-9, False), (t, True)]); vis(e2, [(a-9, False), (t+.5, True)])
    tg([('४० फूट',1.0,AMBER)], 7.2, (1.5,Y0-3.4,8.4), c, AMBER, t+.25); air(); cam([(a, (-9,Y0-34,2.6), (-.5,Y0,6.5)), (b, (-5,Y0-28,3.4), (-.5,Y0,7.0))], 27, None)
def s07(a, b):   # no ledge at the water line
    day((44,190)); sea((a, b), 'ring', waves=(-10,-100,240,1.0)); ring(None, False, False); coast()
    for i, t in enumerate((a-.25, a+.45, a+1.05, a+1.6)): x = -22+i*9.5; p = P(x); splash((p[0],p[1]-1.5,.2), t, 3.2, 3.6, 600, i+1, (1,0), (0,-1.2))
    air(); p = P(-52); cam([(a, (-44,Y0-7.5,2.4), (-6,Y0-1.2,2.8)), (b, (-38,Y0-7.0,2.2), (0,Y0-1.2,3.2))], 30, None)
def s08(a, b):   # ships all round
    day(); sea((a, b), 'ring'); coast(); fort(('ring',), None); interior()
    for i in range(6): ship(('big','large','mid')[i % 3], (0,0,0), 0, a, b, 7, 1.25, i, path=circle(140+8*(i % 2), 112+8*(i % 2), i*PI/3+.3, .055, a))
    t = w('हल्ला'); [muzzle((x,y,5), (-x,-y,6), t+.12*i, 2.0, 5) for i, (x, y) in enumerate(((-88,-90),(30,-112),(-140,12)))]; air(); cam([(a, (-205,-232,150), (0,-8,0)), (b, (-120,-278,146), (0,-8,0))], 25, None)
def s09(a, b):   # a round tower pushes out of the wall
    day((44,190)); sea((a, b), 'full', waves=(20,-110,240,.7)); coast(); o = fort(('ring','int')); i = 2; s_, r, p = BS[i]; n = nrm(s_); c = bcen(i); e = bastion(i); t = w('भिंतीतून')+.05; keys(e, 'location', [(t, (c[0]-n[0]*13.5,c[1]-n[1]*13.5,0)), (t+.75, (c[0]+n[0]*.35,c[1]+n[1]*.35,0)), (t+.92, (c[0],c[1],0))]); [bastion(k) for k in (0,1,18)]
    q = np.array([n[1], -n[0]]); splash((c[0]+n[0]*7.5,c[1]+n[1]*7.5,.2), t+.45, 6, 4.0, 900, 4, (q[0],q[1]), (n[0]*3,n[1]*3)); air(); cam([(a, (c[0]-27,c[1]-34,8.5), (c[0]-1,c[1]+2,6.4)), (b, (c[0]-22,c[1]-31,7.6), (c[0]-1,c[1]+2,6.4))], 27, None)
def s10(a, b):   # nineteen of them
    day(); sea((a, b), 'full'); coast(); fort(('ring','int','gate')); t = a+.12
    for i, k in enumerate([0,1]+list(range(2,19))): e = bastion(k); c = bcen(k); q = t+i*.058; keys(e, 'location', [(q, (c[0],c[1],-15.6)), (q+.22, (c[0],c[1],.9)), (q+.32, (c[0],c[1],0))])
    c = (-150,-240,150); tg([('१९',1.5,AMBER),('गोल टॉवर्स',.62,WHITE)], 58, (4,52,62), c, AMBER, w('एकोणीस')+.02); air(); cam([(a, (-162,-250,158), (0,-4,8)), (b, (-138,-236,146), (0,-4,8))], 25, None)
def s11(a, b):   # every angle
    day((46,160)); sea((a, b), 'full'); coast(1500, 1); i = 1; s_, r, p = BS[i]; c = bcen(i); fort(('ring','bast')); A0 = -PI/2; G = []
    for k, an in enumerate((A0-.85, A0, A0+.85)): gun((c[0]+4.5*math.cos(an),c[1]+4.5*math.sin(an),10.18), an, None, 1.5); G.append(an)
    ship('big', (c[0]-58,c[1]-150,0), .35, a, b, 4, 1.0, 1); ship('large', (c[0]+12,c[1]-205,0), 2.9, a, b, 4, 1.0, 2); ship('mid', (c[0]+78,c[1]-135,0), 2.5, a, b, 4, 1.0, 3)
    for k, (an, t) in enumerate(zip(G, (w('प्रत्येक')+.1, w('अँगलने')+.1, w('तोफ')+.05))): muzzle((c[0]+6.7*math.cos(an),c[1]+6.7*math.sin(an),11.5), (math.cos(an),math.sin(an),.05), t, .62, 6)
    air(); cam([(a, (c[0]-1.2,c[1]+10.0,15.8), (c[0],c[1]-12,9.3)), (b, (c[0]+.8,c[1]+8.4,15.2), (c[0],c[1]-14,9.5))], 22, None)
def s12(a, b):   # the word
    day((46,200)); sea((a, b), 'full', waves=(20,-110,240,.7)); coast(); fort(('ring','bast','int')); i = 2; c = bcen(i); k = (c[0]-10,c[1]-29,4); tg([('बुरूज',1.0,AMBER)], 8.4, (c[0]-.5,c[1]-2,16.9), k, AMBER, w('बुरूज')-.06); air(); cam([(a, (c[0]-13,c[1]-31,2.6), (c[0]-.5,c[1],7.6)), (b, (c[0]-8,c[1]-28,3.4), (c[0]-.5,c[1],8.2))], 25, None)
def s13(a, b):   # closed on every side
    day((52,214)); sea((a, b), 'full'); coast(); fort(('ring','bast','int')); k = (-60,-210,190); tg([('आत कसं जायचं?',1.0,WHITE)], 112, (0,70,62), k, RED, w('करणार')-.05); air(); cam([(a, (-84,-190,186), (0,0,0)), (b, (-44,-206,168), (0,4,0))], 24, None)
def flatgate(a, b, door=True, waves=.8): day((44,196)); sea((a, b), 'ring', waves=(0,-110,240,waves)); coast(); g = ring(None, False, True); return gate(None, False, door)
def s14(a, b):   # a door in a plain wall
    flatgate(a, b); k = (-4,Y0-32,4.5); tg([('दरवाजा',1.0,WHITE)], 6.6, (0,Y0-2.6,15.4), k, RED, w('दरवाजा')-.04); air(); cam([(a, (-6,Y0-36,3.4), (0,Y0,7.0)), (b, (-4,Y0-31,3.8), (0,Y0,7.0))], 26, None)
def s15(a, b):   # shot from far away
    flatgate(a, b); ship('big', (5,-166,0), 2.2, a, b, 1.5, 1.0, 1); t = w('तोफेचा')+.05; muzzle((.5,-158,5), (0,1,.07), t, 1.5, 9); ball((.5,-155,5), (0,Y0-3,4.8), t, t+1.0, 4.5, .85); air(); cam([(a, (-15,-222,11), (4.5,-150,10)), (t, (-14,-218,10.5), (4,-140,9.5)), (b, (-12,-203,10.5), (6,-100,8))], 26, None)
def s16(a, b):   # the door breaks
    g, d = flatgate(a, b); t = w('फोडून')-.10; vis(d, [(a-9, True), (t, False)]); V, Fc = ico(3, .3, 2); o = mesh('fb', V, Fc, glow('#ff9a35', 18), None, True); o.location = (0,Y0-2.6,4.2); o.visible_shadow = False
    for tt, v in ((t-.04, 0), (t, 1.2), (t+.08, 2.6), (t+.20, 0)): o.scale = (v+1e-4,)*3; o.keyframe_insert('scale', frame=F(tt))
    planks((0,Y0-1.4,4.2), t); puffs((0,Y0-2.6,4.0), t, 2.1, 16, '#d9cdb8', 2.4, 5, .8, (0,-7,1.5), .9); puffs((0,Y0-2.4,4.0), t+.02, 1.6, 6, '#8d8272', 2.2, 8, .7, (0,-4,2), 1.1); boulders([(x, Y0-3-abs(x)*.4, 3+.5*i) for i, x in enumerate((-1.5,1.2))], .25, stone(False, 1.0, False)) if 0 else None; air(); cam([(a, (-3.5,Y0-29,3.9), (0,Y0,5.6)), (b, (-3.2,Y0-26.5,3.9), (0,Y0,5.6))], 26, None)
def s17(a, b):   # hidden between two bastions
    day((56,190)); sea((a, b), 'full'); coast(); fort(); m = w('बुरुजांच्या'); q = w('असा'); cA, cB = bcen(0), bcen(1); k = (-14,Y0-62,42)
    tg([('बुरूज',1.0,WHITE)], 9.0, (cA[0]-1,cA[1]-1,16.2), k, AMBER, m-.1, q-.12); tg([('बुरूज',1.0,WHITE)], 9.0, (cB[0]+1,cB[1]-1,16.2), k, AMBER, m+.12, q-.06); tg([('दरवाजा',1.0,GREEN)], 7.0, (0,Y0-7.2,9.2), (0,Y0-40,24), GREEN, q-.02); air(); cam([(a, (-66,Y0-98,58), (0,Y0+4,5)), (m, (-20,Y0-62,40), (0,Y0-4,7)), (b, (-5,Y0-44,27), (0,Y0-4,7.5))], 27, None)
def s18(a, b):   # from a boat: nothing, nothing, there it is
    day((48,180)); sea((a, b), 'full', waves=(-10,-130,240,.75)); coast(); fort(); t = w('फूट')+.1; k = (-10,Y0-36,5); tg([('४० फूट',1.0,AMBER)], 6.4, (0,Y0-3.2,16.7), k, AMBER, t, w('दिसतच')-.1); air()
    cam([(a, (-72,Y0-50,4.6), (0,Y0-9,6.2)), (t, (-34,Y0-44,4.4), (0,Y0-7,6.0)), (b, (-5,Y0-31,4.2), (0,Y0-4,5.6))], 27, None)
def s19(a, b):   # from far away: one plain wall
    day((44,214)); sea((a, b), 'full', waves=(-215,-215,300,.9)); coast(); fort(); ship('big', (-178,-196,0), .1, a, b, 2.2, 1.0, 2); air(3600); cam([(a, (-268,-262,11), (6,-30,13)), (b, (-262,-250,10), (8,-30,13))], 40, None)
def s20(a, b):
    day((46,200)); sea((a, b), 'full'); coast(); fort(); air(); cam([(a, (40,Y0-58,26), (-2,Y0+2,6)), (b, (26,Y0-60,24), (-2,Y0+2,6))], 28, None)
def s21(a, b):   # the gunner has no target
    day((58,200)); sea((a, b), 'full'); fort(); sp = (-70,-188); ship('big', (*sp,0), .05, a, b, 0, 1.0, 2); cA = bcen(0); d = Vector((cA[0]-sp[0], cA[1]-sp[1])).normalized(); hit = (cA[0]-d.x*8.9, cA[1]-d.y*8.9, 6.5); t = w('शत्रू')-.1; sight((sp[0],sp[1]+3,6), hit, a+.25, RED, .5); k = (-60,-190,140)
    for i in (0, 1): ball((sp[0]+i*5,sp[1]+4,6), hit, t+.28*i, t+.28*i+.55, 3, .9); puffs(hit, t+.28*i+.55, 2.2, 8, '#d8c9ae', 1.4, 3+i, .8, (-d.x*5,-d.y*5,2), .8)
    tg([('दार कुठे?',1.0,WHITE)], 34, (-62,-136,26), k, RED, w('मारणार')-.08); air(); cam([(a, (-76,-232,118), (-30,-118,0)), (b, (-66,-224,108), (-29,-116,0))], 25, None)
def s22(a, b):
    day(); sea((a, b), 'full'); coast(); fort(); [ship(k, (x,y,0), q, a, b, 1.2, 1.1, i) for i, (k, x, y, q) in enumerate((('big',-58,-140,.3),('large',-18,-172,2.9),('mid',34,-146,2.6)))]; air(); cam([(a, (-60,-268,44), (-4,-60,6)), (b, (-44,-262,42), (-4,-60,6))], 25, None)
def s23(a, b):   # waiting at anchor
    day((44,190)); sea((a, b), 'full', waves=(-10,-170,240,.8)); coast(); fort(); ship('big', (4,-160,0), 2.7, a, b, 0, 1.0, 2); air(); cam([(a, (-24,-232,8), (1,-150,13)), (b, (-20,-226,8), (1,-150,13))], 26, None)
def s24(a, b):   # the water runs out
    day((62,170)); sea((a, b), 'full'); fort(('ring','bast')); coast(1600); p = (-34,Y0+.0); s0 = -33; q = P(s0); n = nrm(s0); m = (q[0]-n[0]*1.5, q[1]-n[1]*1.5); st = stone(False, 1.5, False, 1.8); box('pd', (1.5,.9,.95), (m[0],m[1],10.45), st, None, .05); matka((m[0],m[1],10.925), a+.15, b-.25, None, 1.15); [matka((m[0]+x,m[1]+y,10.02), a-9, a-8, None, 1.0) for x, y in ((-1.15,-.1),(1.2,.05))]
    ship('big', (q[0]-34,-176,0), .2, a, b, 1, 1.0, 1); ship('large', (q[0]+26,-215,0), 2.9, a, b, 1, 1.0, 3); air(); cam([(a, (m[0]+.35,m[1]+2.0,13.55), (m[0]-.03,m[1]-.62,11.1)), (b, (m[0]+.15,m[1]+1.6,13.45), (m[0]-.03,m[1]-.5,11.1))], 27, 11, (m[0],m[1],11.35))
def s25(a, b):   # salt water everywhere
    day(); sea((a, b), 'full', 1.1); coast(2100); fort(); [ship(k, (x,y,0), q, a, b, 2, 1.2, i) for i, (k, x, y, q) in enumerate((('big',-110,-170,.5),('large',100,-120,2.4)))]; k = (-215,-470,200); tg([('खारं पाणी',1.0,SKY)], 84, (-38,-222,24), k, SKY, w('खारा')-.06); air(); cam([(a, (-150,-330,140), (0,-30,0)), (b, (-220,-480,205), (0,-50,0))], 27, None)
def s26(a, b):   # over the wall: sweet water
    day((52,160)); sea((a, b), 'full'); coast(); fort(); x, y, r = TK[0]; t = w('गोड्या'); k = (x-4,y-44,30); tg([('गोडं पाणी',1.0,WHITE)], 17, (x,y+3,14.5), k, GREEN, t-.05); air(); cam([(a, (x-10,y-108,8), (x,y-40,10)), (a+(b-a)*.45, (x-6,y-66,22), (x,y-10,9)), (b, (x-2,y-46,29), (x,y,8.5))], 26, None)
def s27(a, b):   # both of them
    day((54,200)); sea((a, b), 'full'); coast(); fort(); k = (-40,-128,106)
    for i, (x, y, r) in enumerate(TK): tg([(('तलाव १','तलाव २')[i],1.0,WHITE)], 25, (x,y+1,20), k, GREEN, w(('दोन','मोठे')[i])+.02+.12*i)
    air(); cam([(a, (-52,-140,104), (-4,-4,6)), (b, (-38,-130,98), (-4,-3,6))], 24, None)
def s28(a, b):   # straight down
    day((54,214)); sea((a, b), 'full'); fort(); air(); cam([(a, (0,-16,255), (0,-4,0)), (b, (-4,-30,345), (0,-4,0))], 26, None)
def s29(a, b):   # trapped
    day(); sea((a, b), 'full'); coast(); fort(); [ship(('big','large','mid')[i % 3], (r_*math.cos(q)*1.2,r_*math.sin(q),0), q+PI+.5, a, b, 3, 1.15, i) for i, (q, r_) in enumerate((x, 128+6*(j % 2)) for j, x in enumerate(np.arange(8)*PI/4+.2))]; air(); cam([(a, (-185,-205,74), (0,-10,6)), (b, (-130,-236,68), (0,-10,6))], 26, None)
BP = P(SB); BN = nrm(SB); BX = np.array([-BN[1], BN[0]])          # back door: place, outward normal, along the wall
def bk(u, v, z): q = BP+BX*u+BN*v; return (float(q[0]), float(q[1]), z)
def s30(a, b):   # round to the back
    day((40,30), rot=330); sea((a, b), 'full'); coast(1700, -1); fort(); air(); cam([(a, (196,-66,62), (20,10,4)), (a+(b-a)*.5, (136,128,40), (10,40,5)), (b, bk(-16,44,13), bk(0,0,4.5))], 27, None)
def s30b(a, b):   # the small door
    day((44,24), rot=330); sea((a, b), 'full', waves=(0,110,240,.6)); o = fort(); h = o['hinge']; t = w('गुप्त')-.1; keys(h, 'rotation_euler', [(a, (0,0,0)), (t, (0,0,0)), (t+.75, (0,0,-1.75))]); coast(1700, -1); air(); cam([(a, bk(-5,16,3.6), bk(0,0,3.9)), (b, bk(-3.6,12.5,3.4), bk(0,0,3.7))], 27, None)
def s31(a, b):   # a dark night, a small boat
    hdri('eve', 250, .16, (42,20), 2.6, '#9db8ff', .6); sea((a, b), 'full', waves=(0,110,240,.55), cols=('#06375c','#0c5378','#1b7f98')); o = fort(('ring','bast','back','int')); o['hinge'].rotation_euler[2] = -1.75; coast(1700, -1); q = bk(.0,2.2,4.3); area(q, 90, '#ff9a3c', .5, bk(0,-3,2)); box('lt', (.25,.25,.4), q, glow('#ffb050', 30), None, .03); yaw = math.atan2(BN[1], BN[0])+.35; p = bk(-3.6,9.5,.05); boat(p, yaw, a, b, 3.0, False, seed=2, lamp=True, c='#8a5230'); l = area((p[0],p[1],3), 1, '#ffad52', .3); D().objects.remove(l); air(5000, '#1b3a66', .7); cam([(a, bk(-9,27,4.6), bk(1,4,5.0)), (b, bk(-8,31,4.6), bk(1,6,5.0))], 25, None)
def s32(a, b):   # the word
    day((44,24), rot=330); sea((a, b), 'full', waves=(0,110,240,.6)); o = fort(); o['hinge'].rotation_euler[2] = -1.75; coast(1700, -1); k = bk(-6,19,4); tg([('चोर दरवाजा',1.0,AMBER)], 6.6, bk(0,3.0,7.4), k, AMBER, w('चोर')-.05); air(); cam([(a, bk(-7,21,4.4), bk(0,0,4.9)), (b, bk(-4.5,18,4.0), bk(0,0,5.0))], 27, None)
def s33(a, b):   # one big gun
    day((48,150)); sea((a, b), 'full'); coast(1500, 1); fort(('ring','bast')); i = 1; c = bcen(i); e = bigcannon((c[0]-2.0,c[1]+.6,10.02), -PI/2+.72, 7.4); z = e.location[2]; t = w('एक')-.1; p = tuple(e.location); keys(e, 'location', [(t, (p[0],p[1],z+14)), (t+.30, (p[0],p[1],z)), (t+.38, (p[0],p[1],z+.22)), (t+.46, (p[0],p[1],z))]); vis(e, [(a-9, False), (t, True)]); puffs((c[0]-.4,c[1]-1.0,10.2), t+.30, 1.5, 9, '#d9c7a6', 1.3, 4, .6, (0,0,.4), .3); ship('big', (c[0]+60,c[1]-170,0), 2.7, a, b, 3, 1.0, 1)
    k = (c[0]-7.6,c[1]-1.8,12.6); tg([('तोफ',1.0,AMBER)], 2.6, (c[0]+2.6,c[1]+1.8,13.9), k, AMBER, w('तोफ')-.05); air(); cam([(a, (c[0]-8.6,c[1]-.6,12.9), (c[0]+.6,c[1]-1.3,11.4)), (b, (c[0]-7.2,c[1]-2.6,12.3), (c[0]+.6,c[1]-1.2,11.4))], 21, None)
def s34(a, b):   # tiger and elephants
    day((50,160)); sea((a, b), 'full'); fort(('ring','bast','gate')); coast(); y = Y0-2.4; area((-3.6,y-4.0,12.5), 420, '#ffe2b8', .6, (0,y,8.7)); air(); cam([(a, (-1.2,y-9.0,6.4), (0,y,7.9)), (b, (-.5,y-4.3,8.0), (0,y,8.72))], 30, None)
def s35(a, b):   # waves on the steps
    day((50,178)); sea((a, b), 'full', waves=(0,-125,240,1.25)); fort(('ring','bast','gate')); coast(); y = Y0-5.6
    for i, (t, hh, x) in enumerate(((a+.05,2.6,.4),(a+.95,3.4,-.5),(w('आदळणाऱ्या')+.15,5.2,.2),(w('लाटा')-.02,4.4,-.3))): splash((x,y-.3*(i % 2),.1), t, 2.6, hh, 2600, i+11, (1,0), (0,1.1), .026, 1.6); splash((x*2+3.2*(-1)**i,y-4.5,.1), t+.12, 1.4, hh*.7, 1000, i+31, (.3,1), (-.5*(-1)**i,-.4), .024, 1.4)
    air(); cam([(a, (-2.6,Y0-21,3.3), (.2,Y0-3,3.9)), (b, (-1.4,Y0-17.5,3.5), (.2,Y0-3,4.2))], 25, None)
def s36(a, b): day((44,206)); sea((a, b), 'full'); coast(); fort(); air(); cam([(a, (-52,Y0-74,20), (-4,Y0+30,8)), (b, (-66,Y0-92,32), (-3,Y0+40,8))], 26, None)
def s37(a, b):   # the finished fort
    day((44,206)); sea((a, b), 'full'); coast(); fort(); k = (-120,-235,92); tg([('मुरुड-जंजिरा',1.0,AMBER)], 78, (0,30,50), k, AMBER, w('मुरुड')-.06); boat((-64,-150,0), .7, a, b, 4, seed=1, s=1.3); boat((58,-168,0), 2.2, a, b, 4, seed=2, s=1.3, sc_='#e8b98a'); air(); cam([(a, (-66,Y0-92,32), (-3,Y0+40,8)), (a+2.2, (-100,-212,74), (0,-6,16)), (b, (-84,-226,80), (0,-6,16))], 26, None)
# --- DRIVER ---
def make(name, fn=None):
    reset(); FT._PR.clear(); FT._SH.clear(); FT.SPL.clear(); bpy.app.handlers.frame_change_pre.clear(); a, b = CUTS.get(name, (0, 2)); T0[0] = a; pe.T0[0] = a; NOW[0] = name; (fn or globals()[name])(a, b); splash_go(b); setup(bounces=4); s = C.scene; c = s.cycles
    if s.get('fc'): face_cam()
    c.denoising_prefilter = 'FAST'; c.denoising_quality = 'BALANCED'; c.adaptive_min_samples = 3; c.diffuse_bounces = 1; c.glossy_bounces = 1; c.max_bounces = 3; c.use_light_tree = False; c.sample_clamp_indirect = 1.5; c.sample_clamp_direct = 8; c.blur_glossy = 1.0; c.transparent_max_bounces = 120 if s.get('fc') else 24; s.frame_start = 1; s.camera.data.clip_end = 12000; s.camera.data.clip_start = .1; s.render.threads_mode = 'FIXED'; s.render.threads = int(os.environ.get('THREADS', 4)); return a, b
if __name__ == '__main__':
    name, mode, out = sys.argv[1:4]; t0 = time.time(); a, b = make(name); s = C.scene; print(name, 'built %.1fs' % (time.time()-t0), len(bpy.data.objects), 'objs', flush=True)
    if mode == 'still':
        import grade_r as GR, cv2; w_, h_, n = [int(x) for x in sys.argv[5:8]] if len(sys.argv) > 7 else (360, 640, 8); s.render.resolution_x, s.render.resolution_y, s.cycles.samples = w_, h_, n; im = s.render.image_settings; im.file_format = 'OPEN_EXR'; im.color_mode = 'RGB'; im.color_depth = '16'
        for i, x in enumerate(sys.argv[4].split(',')): t = a+(b-a)*float(x[1:]); t1 = time.time(); s.frame_set(int(round(F(t)))); p = out.replace('.png', f'_{i}'); s.render.filepath = p+'.exr'; bpy.ops.render.render(write_still=True); q = GR.finish(GR.rd(p+'.exr'), name, 10); cv2.imwrite(p+'.png', cv2.resize(q, (w_, h_), interpolation=cv2.INTER_AREA)[..., ::-1]); os.environ.get('KEEP') or os.remove(p+'.exr'); print(f'  {name} {t:.2f} {time.time()-t1:.1f}s', flush=True)
    else:
        w_, h_, n = [int(x) for x in sys.argv[4:7]]; s.render.resolution_x, s.render.resolution_y, s.cycles.samples = w_, h_, n; vl = s.view_layers[0]; vl.use_pass_vector = True; vl.use_pass_z = True; vl.pass_alpha_threshold = 0; im = s.render.image_settings
        try: im.media_type = 'MULTI_LAYER_IMAGE'
        except Exception: pass
        im.file_format = 'OPEN_EXR_MULTILAYER'; im.color_depth = '16'; im.exr_codec = 'DWAA' if name in FAST else 'ZIP'; W = sys.argv[7:]; s.frame_step = int(W[2]) if len(W) > 2 else (1 if name in FAST else 2); s.frame_start = int(W[0]) if W else 1; s.frame_end = int(W[1]) if W else int(math.ceil((b-a)*30))+2; s.render.use_persistent_data = True
        s.render.use_overwrite = False; s.render.use_placeholder = False; os.makedirs(out, exist_ok=True); s.render.filepath = f'{out}/{name}_'; last = [time.time()]
        def post(*_): print(f'  f{s.frame_current} {time.time()-last[0]:.1f}s', flush=True); last[0] = time.time()
        bpy.app.handlers.render_write.append(post); bpy.ops.render.render(animation=True)
        if name not in FAST and not W:      # real in-between frames while a sign pops in
            for f in sorted({q for t in POPS for q in range(int(F(t))-1, int(F(t+.40))+2) if q % 2 == 0 and 1 < q < s.frame_end}):
                p = f'{out}/{name}_{f:04d}.exr'
                if not os.path.exists(p): s.frame_set(f); s.render.filepath = p; bpy.ops.render.render(write_still=True)
        print(name, 'DONE %.0fs' % (time.time()-t0), flush=True)
