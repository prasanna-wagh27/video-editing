import sys, os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from render import *
OUT=sys.argv[1]

# 1 HOOK
im=bg(); d=ImageDraw.Draw(im); topbar(im,d)
d=chip(im,d,None,'कॅफे मालकांसाठी')
f=MUK('800',96); text(d,(540,440),'कॅफे चालवताय?',f,NAVY,'mm')
cup(im,540,820,0.9); d=ImageDraw.Draw(im)
counter(im,d,'+₹15–20K',"एक्स्ट्रा फायदा / महिना",1165,size=150)
subtitle(im,['मग','रोजच्या','फक्त','५','रुपयांत,'],{3,4},y=1400)
save(im,f'{OUT}/01-hook.png')

# 2 PROBLEM
im=bg(); d=ImageDraw.Draw(im); topbar(im,d)
d=chip(im,d,None,'रोजचं चित्र')
# counter card
L=Image.new('RGBA',im.size,(0,0,0,0)); dl=ImageDraw.Draw(L)
shadow(im,(110,380,970,1150),48,blur=40,alpha=40); rr(dl,(110,380,970,1150),48,fill=(255,255,255,255)); im.alpha_composite(L); d=ImageDraw.Draw(im)
text(d,(540,470),'नवीन कस्टमर्स',MUK('700',44),(70,85,95),'mm')
cols=[(120,200,160)]*7
for k in range(7):
    cx=190+k*117; returning=(k==2)
    person(d,cx,640,GREEN if returning else (205,214,210),0.95,255 if returning else 230)
# exit arrows
for k in range(7):
    if k==2: continue
    cx=190+k*117
    d.line([(cx*S,730*S),(cx*S,800*S)],fill=(11,22,38,60),width=4*S)
    d.polygon([((cx-12)*S,792*S),((cx+12)*S,792*S),(cx*S,812*S)],fill=(11,22,38,60))
rr(d,(190+2*117-46,705,190+2*117+46,745),20,fill=GREEN)
text(d,(190+2*117,725),'परत',MUK('700',28),WHITE,'mm')
text(d,(540,900),'पुन्हा किती येतात?',MUK('800',64),NAVY,'mm')
fl=MUK('700',40); w=tw(d,'खूप कमी',fl)/S+56
rr(d,(540-w/2,970,540+w/2,1040),35,fill=AMBER); text(d,(540,1005),'खूप कमी',fl,NAVY,'mm')
text(d,(540,1095),'बिल दिलं, कॉफी प्यायली, निघून गेले',MUK('600',34),(90,100,110),'mm')
subtitle(im,['किती','लोक','पुन्हा','येतात?'],{2,3},y=1400)
save(im,f'{OUT}/02-problem.png')

# 3 QR + STAMP CARD
im=bg(); d=ImageDraw.Draw(im); topbar(im,d)
d=chip(im,d,'1','काऊंटरवर QR स्कॅन')
px,py,pw,ph=330,380,470,900
d=phone(im,px,py,pw,ph)
# screen content
sx0=px+40; sx1=px+pw-40
text(d,(sx0,py+120),'तुमचा कॅफे',MUK('800',38),NAVY)
text(d,(sx0,py+182),'Digital Stamp Card',ID('SemiBold',22),(90,100,110))
# card
rr(d,(sx0,py+215,sx1,py+560),30,fill=GREEN)
L=Image.new('RGBA',im.size,(0,0,0,0)); dl=ImageDraw.Draw(L)
dl.ellipse(((sx1-150)*S,(py+175)*S,(sx1+70)*S,(py+395)*S),fill=(255,255,255,28)); M=Image.new('L',im.size,0); ImageDraw.Draw(M).rounded_rectangle([v*S for v in (sx0,py+215,sx1,py+560)],30*S,fill=255); L.putalpha(Image.fromarray(np.minimum(np.array(L.getchannel('A')),np.array(M)))); im.alpha_composite(L); d=ImageDraw.Draw(im)
text(d,(sx0+28,py+260),'5 / 8 स्टॅम्प',MUK('800',34),WHITE)
cw=(sx1-sx0-56); r=30
for i in range(8):
    cx=sx0+28+r+(i%4)*((cw-2*r)/3); cy=py+360+(i//4)*95
    if i<5:
        d.ellipse(((cx-r)*S,(cy-r)*S,(cx+r)*S,(cy+r)*S),fill=WHITE)
        d.line([((cx-12)*S,cy*S),((cx-3)*S,(cy+10)*S),((cx+14)*S,(cy-10)*S)],fill=GREEN,width=7*S,joint='curve')
    else:
        d.ellipse(((cx-r)*S,(cy-r)*S,(cx+r)*S,(cy+r)*S),outline=(255,255,255,170),width=4*S)
text(d,(sx0+28,py+520),'8 वी कॉफी तुमच्याकडून फ्री ☕'.replace(' ☕',''),MUK('700',26),(230,255,238))
# progress & button
rr(d,(sx0,py+600,sx1,py+690),24,fill=(232,246,237))
text(d,(sx0+24,py+632),'पुढची ऑफर',MUK('600',26),(70,90,80)); text(d,(sx0+24,py+668),'फक्त 3 व्हिजिट दूर',MUK('800',30),GREEN_D)
rr(d,(sx0,py+720,sx1,py+800),40,fill=NAVY); text(d,(px+pw/2,py+760),'App ची गरज नाही',MUK('700',30),WHITE,'mm')
# QR standee left
shadow(im,(90,800,330,1140),30,blur=30,alpha=70)
d=ImageDraw.Draw(im); rr(d,(90,800,330,1140),30,fill=(250,251,250))
rr(d,(90,800,330,860),30,fill=GREEN); d.rectangle((90*S,830*S,330*S,860*S),fill=GREEN)
text(d,(210,832),'स्कॅन करा',MUK('800',30),WHITE,'mm')
qr(d,120,885,180)
text(d,(210,1112),'klino.in',ID('Bold',20),(90,100,110),'mm')
# scan beam
L=Image.new('RGBA',im.size,(0,0,0,0)); dl=ImageDraw.Draw(L)
dl.polygon([(330*S,900*S),(px*S,700*S),(px*S,1000*S),(330*S,1060*S)],fill=(31,181,81,40)); im.alpha_composite(L.filter(ImageFilter.GaussianBlur(8*S)))
subtitle(im,['Digital Stamp Card','सुरू','होतं'],{0},y=1400,size=66,maxw=980)
save(im,f'{OUT}/03-qr-stamp-card.png')

# 4 PRICE + CTA
im=bg(); d=ImageDraw.Draw(im); topbar(im,d)
d=chip(im,d,None,'किंमत')
counter(im,d,'₹1,500',"वर्षाला",600,size=230)
text(d,(540,790),'म्हणजे दिवसाचे फक्त ₹5',MUK('800',56),GREEN_D,'mm')
# comment box CTA
shadow(im,(120,900,960,1040),48,blur=30,alpha=55)
d=ImageDraw.Draw(im); rr(d,(120,900,960,1040),48,fill=WHITE)
logo_badge(im,146,926,88); d=ImageDraw.Draw(im)
text(d,(260,936),'तुमची कमेंट',MUK('600',26),(120,130,140))
text(d,(260,1000),'Klino',ID('Bold',44),NAVY,'lm')
d.ellipse((860*S,930*S,940*S,1010*S),fill=GREEN)
d.polygon([(884*S,952*S),(922*S,970*S),(884*S,988*S),(892*S,970*S)],fill=WHITE)
text(d,(540,1100),'आम्ही सगळी माहिती DM करतो',MUK('700',38),(70,85,95),'mm')
subtitle(im,['आत्ताच','“Klino”','कमेंट','करा'],{1},y=1400)
save(im,f'{OUT}/04-price-cta.png')
print('done')
