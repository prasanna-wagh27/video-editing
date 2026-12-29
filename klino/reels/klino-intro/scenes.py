import sys
import os; HERE=os.path.dirname(os.path.abspath(__file__)); STYLE=os.path.join(HERE,'..','..','style')
sys.path.insert(0,STYLE)
from engine import *
from render import _inter
TJ=json.load(open(os.path.join(HERE,'timing.json')))
WORDS=TJ['words']; SENTS=TJ['sents']; END=TJ['t1']
def sw(k): return [w for w in WORDS if w['sent']==k]
def at(k,sub=None,i=None):
    ws=sw(k)
    if i is not None: return ws[i]['s']
    for w in ws:
        if sub in w['w']: return w['s']
    raise Exception((k,sub))
def ss(k): return SENTS[k][0]
YELLOW=(251,188,4); RED=(229,72,77); GREY=(120,130,140); CARD=(255,255,255)
def M(fn): return mk(fn)
def T(txt,font,col,xy,anchor='mm'): return M(lambda im,d: text(d,xy,txt,font,col,anchor))
def chipS(num,label): return M(lambda im,d: chip(im,d,num,label))
def card(box,r=44,al=45):
    def f(im,d):
        shadow(im,box,r,blur=40,alpha=al); d=ImageDraw.Draw(im); rr(d,box,r,fill=CARD)
    return M(f)
def pill(cx,cy,label,bg=GREEN,fg=WHITE,size=34,padx=28,h=62):
    def f(im,d):
        fo=MUK('700',size); w=tw(d,label,fo)/S+padx*2
        rr(d,(cx-w/2,cy-h/2,cx+w/2,cy+h/2),h/2,fill=bg); text(d,(cx,cy+1),label,fo,fg,'mm')
    return M(f)
def star_pts(cx,cy,r,ri=0.48):
    return [((cx+math.cos(-math.pi/2+i*math.pi/5)*(r if i%2==0 else r*ri))*S,(cy+math.sin(-math.pi/2+i*math.pi/5)*(r if i%2==0 else r*ri))*S) for i in range(10)]
def mini_person(cx,cy,col,sc=1.0): return M(lambda im,d: person(d,cx,cy,col,sc))
def check(d,cx,cy,r,col=GREEN,w=7):
    d.line([((cx-r*0.42)*S,cy*S),((cx-r*0.1)*S,(cy+r*0.33)*S),((cx+r*0.47)*S,(cy-r*0.33)*S)],fill=col,width=int(w*S),joint='curve')
def xmark(d,cx,cy,r,col=RED,w=7):
    for a,b in (((-1,-1),(1,1)),((-1,1),(1,-1))):
        d.line([((cx+a[0]*r*0.32)*S,(cy+a[1]*r*0.32)*S),((cx+b[0]*r*0.32)*S,(cy+b[1]*r*0.32)*S)],fill=col,width=int(w*S))
CNT_CACHE={}
def numspr(txt,size,col=NAVY):
    key=(txt,size)
    if key not in CNT_CACHE:
        f=ImageFont.truetype(_inter('Black'),size,layout_engine=RAQM)
        im=Image.new('RGBA',(1080,size+60),(0,0,0,0)); d=ImageDraw.Draw(im)
        d.text((540,size+10),txt,font=f,fill=col,anchor='ms'); bb=im.getbbox()
        CNT_CACHE[key]=(im.crop(bb),bb[0],bb[1])
    return CNT_CACHE[key]
def countup(fmt,v0,v1,dur,size,ybase,final=None):
    def fn(t):
        p=ease_out(clamp(t/dur)); v=v0+(v1-v0)*p
        txt=final if (final and t>=dur) else fmt(v)
        spr,x,y=numspr(txt,size); return (spr,x,y+ybase-(size+10))
    return fn

scenes=[]  # (start, end, [El])
def scene(t0,els): scenes.append([t0,None,els])

# A hook
els=[El(chipS(None,'कॅफे मालकांसाठी'),0,'fade',0.3),
     El(T('कॅफे चालवताय?',MUK('800',104),NAVY,(540,460)),0.0,'pop'),
     El(M(lambda im,d: cup(im,540,840,0.95)),0.25,'up',0.5,bob=5),
     El(pill(770,640,'फक्त ₹5 / दिवस',size=36,h=70),at(1,'५'),'pop')]
scene(0,els)
# B monthly gain
tB=at(1,'तुम्हाला')
def chart(prog):
    def f(im,d):
        x0,y0,x1,y1=170,420,910,820
        pts=[(0,0.12),(0.15,0.18),(0.3,0.16),(0.45,0.35),(0.6,0.42),(0.75,0.63),(0.9,0.78),(1,0.92)]
        P=[(x0+(x1-x0)*a,y1-(y1-y0)*b) for a,b in pts]
        # interpolate path up to prog
        xs=x0+(x1-x0)*prog; Q=[p for p in P if p[0]<=xs]
        if len(Q)<len(P):
            i=len(Q); a,b=P[i-1],P[i]; r=(xs-a[0])/(b[0]-a[0]); Q.append((xs,a[1]+(b[1]-a[1])*r))
        L=Image.new('RGBA',im.size,(0,0,0,0)); dl=ImageDraw.Draw(L)
        dl.polygon([(q[0]*S,q[1]*S) for q in Q]+[(Q[-1][0]*S,y1*S),(x0*S,y1*S)],fill=(31,181,81,45)); im.alpha_composite(L); d=ImageDraw.Draw(im)
        d.line([(q[0]*S,q[1]*S) for q in Q],fill=GREEN,width=10*S,joint='curve')
        ex,ey=Q[-1]; d.ellipse(((ex-16)*S,(ey-16)*S,(ex+16)*S,(ey+16)*S),fill=WHITE,outline=GREEN,width=7*S)
    return f
CH={}
def chart_dyn(t):
    k=min(12,int(clamp(t/1.6)*12)); 
    if k not in CH: CH[k]=M(chart(max(0.02,k/12)))
    return CH[k]
els=[El(chipS(None,'महिन्याचा फायदा'),tB,'fade',0.3),
     El(card((140,380,940,860)),tB,'up',0.4),
     El(None,tB+0.15,'fade',0.2,dyn=chart_dyn),
     El(None,at(1,'१५'),'fade',0.15,dyn=countup(lambda v:f'+₹{int(v)}K',0,20,0.7,190,1060,'+₹15–20K')),
     El(pill(540,1110,'एक्स्ट्रा फायदा / महिना'),at(1,'१५')+0.2,'pop')]
scene(tB,els)
# C customers come & go
tC=ss(2)-0.1; tout=at(2,'निघून')
def storefront(im,d):
    shadow(im,(170,380,910,760),40,alpha=45); d=ImageDraw.Draw(im)
    rr(d,(170,380,910,760),40,fill=CARD)
    for i in range(8):
        x=170+i*92.5; d.rectangle((x*S,380*S,(x+92.5)*S,460*S),fill=GREEN if i%2==0 else (232,246,237))
    for i in range(8):
        x=170+i*92.5+46.25; d.ellipse(((x-46.25)*S,425*S,(x+46.25)*S,500*S),fill=GREEN if i%2==0 else (232,246,237))
    d.rectangle((170*S,380*S,910*S,400*S),fill=GREEN_D)
    text(d,(540,560),'तुमचा कॅफे',MUK('800',62),NAVY,'mm')
    rr(d,(250,620,830,740),20,fill=(240,244,242))
    for i in range(3): rr(d,(275+i*185,640,415+i*185,720),14,fill=(214,236,222))
els=[El(chipS(None,'रोजचं चित्र'),tC,'fade',0.3),El(M(storefront),tC,'up',0.4)]
pt=at(2,'नवीन')
for i in range(5):
    cx=220+i*160
    els.append(El(mini_person(cx,1040,(150,170,160) if i%2 else (120,145,135),1.05),pt+i*0.14,'left',0.4,out=tout+i*0.06,kout='right',dout=0.45))
    els.append(El(M(lambda im,d,cx=cx: (rr(d,(cx-24,880,cx+24,930),12,fill=CARD,outline=(200,212,206),width=3),d.rectangle(((cx-24)*S,895*S,(cx+24)*S,907*S),fill=GREEN))),at(2,'कॉफी')+i*0.08,'pop',out=at(2,'बिल'),dout=0.15))
    els.append(El(M(lambda im,d,cx=cx: (d.ellipse(((cx-28)*S,875*S,(cx+28)*S,931*S),fill=GREEN),text(d,(cx,904),'₹',ID('Bold',32),WHITE,'mm'))),at(2,'बिल')+i*0.08,'pop',out=tout+i*0.06,kout='right',dout=0.45))
scene(tC,els)
# D problem
tD=ss(3)-0.1
def probcard(im,d):
    shadow(im,(110,380,970,1150),48,blur=40,alpha=45); d=ImageDraw.Draw(im); rr(d,(110,380,970,1150),48,fill=CARD)
    text(d,(540,470),'नवीन कस्टमर्स',MUK('700',44),(70,85,95),'mm')
els=[El(chipS(None,'रोजचं चित्र'),tD,'fade',0.01),El(M(probcard),tD,'fade',0.25)]
for k in range(7):
    cx=190+k*117; ret=(k==2)
    els.append(El(mini_person(cx,640,GREEN if ret else (205,214,210),0.95),tD+0.05+k*0.07,'pop'))
    if not ret:
        els.append(El(M(lambda im,d,cx=cx:(d.line([(cx*S,730*S),(cx*S,800*S)],fill=(11,22,38,70),width=4*S),d.polygon([((cx-12)*S,792*S),((cx+12)*S,792*S),(cx*S,812*S)],fill=(11,22,38,70)))),at(3,'पुन्हा'),'up',0.3))
els.append(El(pill(190+2*117,725,'परत',size=28,h=42,padx=18),at(3,'पुन्हा'),'pop'))
els.append(El(T('पुन्हा किती येतात?',MUK('800',64),NAVY,(540,900)),at(3,'किती'),'up'))
els.append(El(pill(540,1005,'खूप कमी',bg=AMBER,fg=NAVY,size=40,h=72),ss(4),'pop'))
els.append(El(T('बिल दिलं, कॉफी प्यायली, निघून गेले',MUK('600',34),(90,100,110),(540,1095)),ss(4)+0.2,'fade'))
scene(tD,els)
# E google review ask
tE=ss(5)-0.1
def revcard(im,d):
    shadow(im,(150,420,930,940),44,alpha=50); d=ImageDraw.Draw(im); rr(d,(150,420,930,940),44,fill=CARD)
    text(d,(210,500),'Google Reviews',ID('Bold',44),NAVY,'lm'); text(d,(210,556),'तुमचा कॅफे',MUK('600',32),GREY,'lm')
    for i in range(5): d.polygon(star_pts(270+i*135,690,52),fill=(222,228,225))
    rr(d,(210,780,870,880),24,fill=(244,246,245)); text(d,(240,830),'रिव्ह्यू लिहा…',MUK('600',34),(150,160,165),'lm')
def bubble(im,d):
    shadow(im,(560,300,950,400),40,alpha=50,blur=25); d=ImageDraw.Draw(im)
    rr(d,(560,300,950,400),50,fill=GREEN); d.polygon([(640*S,395*S),(700*S,395*S),(630*S,440*S)],fill=GREEN)
    text(d,(755,350),'हो, देतो!',MUK('800',50),WHITE,'mm')
els=[El(chipS(None,'Google रिव्ह्यू'),tE,'fade',0.3),El(M(revcard),tE,'up',0.4),
     El(M(bubble),at(5,'हो'),'pop',out=at(5,'विसरतात'),dout=0.3,bob=3),
     El(pill(540,1030,'रिव्ह्यू आलाच नाही',bg=AMBER,fg=NAVY,size=40,h=76),at(5,'विसरतात'),'pop')]
scene(tE,els)
# F Klino reveal
tF=ss(6)-0.1
def ring_dyn(t):
    if t>1.2: return None
    r=200+260*ease_out(t/1.2); a=int(150*(1-t/1.2))
    im=Image.new('RGBA',(1080,1200),(0,0,0,0)); d=ImageDraw.Draw(im)
    d.ellipse((540-r,680-r,540+r,680+r),outline=(31,181,81,a),width=10); return (im,0,0)
def biglogo(im,d):
    L=Image.new('RGBA',im.size,(0,0,0,0)); dl=ImageDraw.Draw(L); dl.ellipse((370*S,530*S,710*S,870*S),fill=(31,181,81,90)); im.alpha_composite(L.filter(ImageFilter.GaussianBlur(40*S)))
    logo_badge(im,360,500,360)
els=[El(None,tF+0.1,'fade',0.01,dyn=ring_dyn),El(M(biglogo),tF,'pop',0.5),
     El(T('Klino',ID('Bold',130),NAVY,(540,1000)),at(6,'Klino')-0.1,'up'),
     El(T('डिजिटल स्टॅम्प कार्ड + AI रिव्ह्यू',MUK('700',42),(70,85,95),(540,1100)),at(6,'Klino')+0.15,'fade')]
scene(tF,els)
# G QR on counter
tG=ss(7)-0.1
def standee(im,d,x,y,sc):
    w,h=240*sc,340*sc
    shadow(im,(x,y,x+w,y+h),30*sc,blur=30,alpha=60); d=ImageDraw.Draw(im)
    rr(d,(x,y,x+w,y+h),30*sc,fill=(252,253,252)); rr(d,(x,y,x+w,y+60*sc),30*sc,fill=GREEN); d.rectangle((x*S,(y+30*sc)*S,(x+w)*S,(y+60*sc)*S),fill=GREEN)
    text(d,(x+w/2,y+32*sc),'स्कॅन करा',MUK('800',int(30*sc)),WHITE,'mm')
    qr(d,x+30*sc,y+85*sc,180*sc); text(d,(x+w/2,y+312*sc),'klino.in',ID('Bold',int(20*sc)),(90,100,110),'mm')
def counterTop(im,d):
    shadow(im,(100,960,980,1060),24,alpha=40); d=ImageDraw.Draw(im)
    rr(d,(100,960,980,1060),24,fill=(232,224,212)); rr(d,(100,960,980,990),14,fill=(242,236,226))
els=[El(chipS('1','काऊंटरवर QR ठेवा'),tG,'fade',0.3),El(M(counterTop),tG,'up',0.4),
     El(M(lambda im,d: standee(im,d,404,470,1.4)),at(7,'QR'),'pop',0.45,bob=3),
     El(M(lambda im,d: cup(im,830,880,0.32)),tG+0.2,'pop')]
scene(tG,els)
# H scan phone
tH=ss(8)-0.1
px,py,pw,ph=360,360,460,860
def phoneS(im,d):
    d=phone(im,px,py,pw,ph); sx0=px+40; sx1=px+pw-40
    text(d,(sx0,py+120),'तुमचा कॅफे',MUK('800',38),NAVY); text(d,(sx0,py+182),'Digital Stamp Card',ID('SemiBold',22),(90,100,110))
    rr(d,(sx0,py+215,sx1,py+540),30,fill=GREEN)
    text(d,(sx0+28,py+258),'1 / 8 स्टॅम्प',MUK('800',34),WHITE)
    cw=(sx1-sx0-56); r=28
    for i in range(8):
        cx=sx0+28+r+(i%4)*((cw-2*r)/3); cy=py+355+(i//4)*92
        if i<1:
            d.ellipse(((cx-r)*S,(cy-r)*S,(cx+r)*S,(cy+r)*S),fill=WHITE); check(d,cx,cy,r)
        else: d.ellipse(((cx-r)*S,(cy-r)*S,(cx+r)*S,(cy+r)*S),outline=(255,255,255,170),width=4*S)
    text(d,(sx0+28,py+505),'स्वागत आहे! पहिला स्टॅम्प मिळाला',MUK('700',24),(230,255,238))
    rr(d,(sx0,py+580,sx1,py+670),24,fill=(232,246,237))
    text(d,(sx0+24,py+612),'पुढची ऑफर',MUK('600',26),(70,90,80)); text(d,(sx0+24,py+648),'फक्त 7 व्हिजिट दूर',MUK('800',30),GREEN_D)
    rr(d,(sx0,py+705,sx1,py+785),40,fill=NAVY); text(d,(px+pw/2,py+745),'App ची गरज नाही',MUK('700',30),WHITE,'mm')
def beam(im,d):
    L=Image.new('RGBA',im.size,(0,0,0,0)); dl=ImageDraw.Draw(L)
    dl.polygon([(300*S,800*S),(px*S,620*S),(px*S,940*S),(300*S,980*S)],fill=(31,181,81,60)); im.alpha_composite(L.filter(ImageFilter.GaussianBlur(10*S)))
els=[El(chipS('2','स्कॅन करा, App नको'),tH,'fade',0.3),
     El(M(lambda im,d: standee(im,d,70,720,1.0)),tH,'left',0.45),
     El(M(beam),at(8,'स्कॅन'),'fade',0.3),
     El(M(phoneS),at(8,'स्कॅन')+0.1,'slideup',0.6),
     El(pill(820,1180,'App नको',bg=NAVY,size=34,h=64),at(8,'App'),'pop')]
scene(tH,els)
# I stamps fill + offer + regular
tI=ss(9)-0.1; tReg=ss(10)
def bigcard(im,d):
    shadow(im,(150,380,930,820),48,alpha=60); d=ImageDraw.Draw(im); rr(d,(150,380,930,820),48,fill=GREEN)
    L=Image.new('RGBA',im.size,(0,0,0,0)); dl=ImageDraw.Draw(L); dl.ellipse((700*S,300*S,1000*S,600*S),fill=(255,255,255,30))
    M_=Image.new('L',im.size,0); ImageDraw.Draw(M_).rounded_rectangle((150*S,380*S,930*S,820*S),48*S,fill=255)
    L.putalpha(ImageChops.multiply(L.getchannel('A'),M_)); im.alpha_composite(L); d=ImageDraw.Draw(im)
    text(d,(200,450),'तुमचा कॅफे',MUK('800',48),WHITE,'lm'); text(d,(200,500),'Digital Stamp Card',ID('SemiBold',26),(220,250,230),'lm')
    for i in range(8):
        cx=250+(i%4)*193; cy=610+(i//4)*130
        d.ellipse(((cx-52)*S,(cy-52)*S,(cx+52)*S,(cy+52)*S),outline=(255,255,255,170),width=5*S)
def stamp(i):
    cx=250+(i%4)*193; cy=610+(i//4)*130
    def f(im,d):
        d.ellipse(((cx-52)*S,(cy-52)*S,(cx+52)*S,(cy+52)*S),fill=WHITE); check(d,cx,cy,52,w=11)
    return M(f)
def gift(im,d):
    shadow(im,(190,870,890,1000),36,alpha=50,blur=25); d=ImageDraw.Draw(im); rr(d,(190,870,890,1000),36,fill=CARD)
    gx,gy=270,935
    rr(d,(gx-40,gy-20,gx+40,gy+38),8,fill=GREEN); rr(d,(gx-46,gy-36,gx+46,gy-14),6,fill=GREEN_D)
    d.rectangle(((gx-7)*S,(gy-36)*S,(gx+7)*S,(gy+38)*S),fill=AMBER)
    text(d,(345,912),'ऑफर अनलॉक!',MUK('800',44),NAVY,'lm'); text(d,(345,962),'तुमच्या रेग्युलर कस्टमरसाठी खास',MUK('600',30),GREY,'lm')
s0=at(9,'व्हिजिटला'); s1=at(9,'ऑफर')
els=[El(chipS('3','प्रत्येक व्हिजिटला स्टॅम्प'),tI,'fade',0.3),El(M(bigcard),tI,'up',0.4,out=tReg,dout=0.25)]
for i in range(8): els.append(El(stamp(i),s0+(s1-s0-0.1)*i/8,'pop',0.25,out=tReg,dout=0.25))
els.append(El(M(gift),s1,'pop',out=tReg,dout=0.25))
els+= [El(mini_person(300,760,(190,200,196),1.6),at(10,'वन'),'pop'),
       El(pill(300,880,'वन-टाईम',bg=(225,230,228),fg=NAVY,size=38,h=70),at(10,'वन')+0.1,'pop'),
       El(M(lambda im,d:(d.line([(430*S,680*S),(630*S,680*S)],fill=GREEN,width=10*S),d.polygon([(630*S,655*S),(675*S,680*S),(630*S,705*S)],fill=GREEN))),at(10,'तुमचा'),'left',0.35),
       El(mini_person(780,760,GREEN,1.6),at(10,'Regular'),'pop'),
       El(pill(780,880,'Regular',bg=GREEN,size=40,h=70),at(10,'Regular')+0.1,'pop'),
       El(M(lambda im,d: d.polygon(star_pts(850,560,38),fill=YELLOW)),at(10,'बनतो'),'pop')]
scene(tI,els)
# J growth
tJ=ss(11)-0.1
def bars_dyn(t):
    hs=[0.25,0.33,0.42,0.55,0.7,0.9]; key=int(clamp(t/1.6)*16)
    if key not in CH2:
        def f(im,d):
            x0=210; bw=80; g=46; yb=800
            for i,h in enumerate(hs):
                p=ease_out(clamp(key/16*1.6*1.3-i*0.15))
                hh=max(6,330*h*p); x=x0+i*(bw+g)
                rr(d,(x,yb-hh,x+bw,yb),18,fill=GREEN if i>=3 else (200,232,210))
        CH2[key]=M(f)
    return CH2[key]
CH2={}
els=[El(chipS(None,'रिपीट कस्टमर्स = वाढ'),tJ,'fade',0.3),El(card((140,380,940,860)),tJ,'up',0.4),
     El(None,tJ+0.2,'fade',0.01,dyn=bars_dyn),
     El(T('रिपीट कस्टमर्स',MUK('700',34),GREY,(540,440)),tJ+0.2,'fade'),
     El(None,at(11,'१५'),'fade',0.15,dyn=countup(lambda v:f'+₹{int(v)}K',0,20,0.7,190,1060,'+₹15–20K')),
     El(pill(540,1110,'बिझनेस वाढ / महिना'),at(11,'१५')+0.2,'pop')]
scene(tJ,els)
# K 5 stars
tK=ss(12)-0.1; st=tK+0.25
els=[El(chipS('4','5-स्टार Google रिव्ह्यू'),tK,'fade',0.3)]
for i in range(5): els.append(El(M(lambda im,d,i=i: d.polygon(star_pts(220+i*160,620,72),fill=YELLOW)),st+i*0.11,'pop',0.35))
els+=[El(T('Google Reviews',ID('Black',96),NAVY,(540,830)),tK+0.8,'up'),
      El(T('खऱ्या कस्टमर्सकडून',MUK('700',42),GREY,(540,930)),tK+1.1,'fade')]
scene(tK,els)
# L AI review phone
tL=ss(13)-0.1; qx,qy,qw,qh=290,340,500,880
tags=['कॉफी','वातावरण','सर्व्हिस','स्वच्छता']
def tagpos(i): return (qx+40+(i%2)*215, qy+200+(i//2)*86)
def phoneL(im,d):
    d=phone(im,qx,qy,qw,qh)
    text(d,(qx+40,qy+140),'तुम्हाला काय आवडलं?',MUK('800',36),NAVY,'lm')
    for i,tg in enumerate(tags):
        x,y=tagpos(i); rr(d,(x,y,x+200,y+68),34,fill=CARD,outline=(200,212,206),width=3); text(d,(x+100,y+35),tg,MUK('700',30),NAVY,'mm')
    rr(d,(qx+40,qy+390,qx+qw-40,qy+700),26,fill=(240,248,243))
    rr(d,(qx+40,qy+730,qx+qw-40,qy+810),40,fill=NAVY); text(d,(qx+qw/2,qy+770),'Google वर पोस्ट करा',MUK('700',30),WHITE,'mm')
def tagOn(i):
    def f(im,d):
        x,y=tagpos(i); rr(d,(x,y,x+200,y+68),34,fill=GREEN); text(d,(x+100,y+35),tags[i],MUK('700',30),WHITE,'mm')
    return M(f)
REV='कॉफी अप्रतिम, वातावरण खूप छान आणि सर्व्हिस झटपट. नक्की परत येईन!'.split()
def revtext(k):
    def f(im,d):
        x0=qx+64; y=qy+420
        d.polygon([((x0+14)*S,(y-2)*S),((x0+20)*S,(y+12)*S),((x0+34)*S,(y+18)*S),((x0+20)*S,(y+24)*S),((x0+14)*S,(y+38)*S),((x0+8)*S,(y+24)*S),((x0-6)*S,(y+18)*S),((x0+8)*S,(y+12)*S)],fill=GREEN)
        text(d,(x0+46,y+19),'Klino AI',ID('Bold',26),GREEN_D,'lm')
        fo=MUK('600',32); line='';yy=y+80;maxw=qw-130
        for w in REV[:k]:
            tst=(line+' '+w).strip()
            if tw(d,tst,fo)/S>maxw: text(d,(x0,yy),line,fo,NAVY,'lm'); yy+=46; line=w
            else: line=tst
        if line: text(d,(x0,yy),line,fo,NAVY,'lm')
    return M(f)
RT={}
ta=at(13,'AI'); tb=at(13,'करतं')+0.3
def rev_dyn(t):
    k=1+int(clamp(t/max(0.5,tb-ta))*(len(REV)-1)+0.5)
    if k not in RT: RT[k]=revtext(k)
    return RT[k]
def posted(im,d):
    rr(d,(qx+40,qy+730,qx+qw-40,qy+810),40,fill=GREEN); text(d,(qx+qw/2-20,qy+770),'पोस्ट झाला',MUK('800',32),WHITE,'mm')
    check(d,qx+qw/2+95,qy+770,40,WHITE,7)
els=[El(M(phoneL),tL,'slideup',0.55)]
tt=at(13,'टॅप')
for i in range(4): els.append(El(tagOn(i),tt+i*0.16,'pop',0.25))
els+=[El(None,ta,'fade',0.2,dyn=rev_dyn),El(M(posted),at(13,'पोस्ट'),'pop',0.3)]
scene(tL,els)
# M safety
tM=ss(14)-0.1
def shield(im,d):
    cx,top,w=540,370,250; mid=top+190; bot=top+320
    pts=[(cx-w/2,top+40),(cx,top),(cx+w/2,top+40),(cx+w/2,mid)]
    for i in range(1,21):
        u=i/20; pts.append(((1-u)**2*(cx+w/2)+2*(1-u)*u*(cx+w/2)+u*u*cx,(1-u)**2*mid+2*(1-u)*u*(bot-30)+u*u*bot))
    for i in range(1,21):
        u=i/20; pts.append(((1-u)**2*cx+2*(1-u)*u*(cx-w/2)+u*u*(cx-w/2),(1-u)**2*bot+2*(1-u)*u*(bot-30)+u*u*mid))
    L=Image.new('RGBA',im.size,(0,0,0,0)); dl=ImageDraw.Draw(L); dl.polygon([(x*S,(y+20)*S) for x,y in pts],fill=(18,120,58,90)); im.alpha_composite(L.filter(ImageFilter.GaussianBlur(25*S))); d=ImageDraw.Draw(im)
    d.polygon([(x*S,y*S) for x,y in pts],fill=GREEN); check(d,cx,top+165,120,WHITE,22)
def row(y,label):
    def f(im,d):
        shadow(im,(190,y,890,y+86),30,alpha=35,blur=20); d=ImageDraw.Draw(im); rr(d,(190,y,890,y+86),30,fill=CARD)
        d.ellipse((222*S,(y+17)*S,274*S,(y+69)*S),fill=(253,230,231)); xmark(d,248,y+43,52,RED,6)
        text(d,(300,y+43),label,MUK('700',38),NAVY,'lm')
    return M(f)
els=[El(chipS(None,'सुरक्षित पद्धत'),tM,'fade',0.3),El(M(shield),tM,'pop',0.45),
     El(row(760,'फेक रिव्ह्यूज'),at(14,'फेक'),'left'),El(row(866,'स्पॅम'),at(14,'स्पॅम'),'left'),
     El(row(972,'प्रोफाइल बॅनची रिस्क'),at(15,'बॅन'),'left'),
     El(pill(540,1150,'रिस्कच नाही',size=40,h=76),at(15,'नाही'),'pop')]
scene(tM,els)
# N price
tN=ss(16)-0.1
els=[El(chipS(None,'किंमत'),tN,'fade',0.3),
     El(None,tN+0.2,'fade',0.1,dyn=countup(lambda v:f'₹{int(v):,}',0,1500,max(0.8,at(16,'१५००')+0.4-tN-0.2),230,700,'₹1,500')),
     El(pill(540,760,'वर्षाला',size=36,h=64),at(16,'१५००')+0.3,'pop'),
     El(T('म्हणजे दिवसाचे फक्त ₹5',MUK('800',60),GREEN_D,(540,900)),at(16,'म्हणजेच'),'up'),
     El(M(lambda im,d: cup(im,540,1120,0.38)),at(16,'दिवसाचे'),'pop')]
scene(tN,els)
# O CTA
tO=ss(17)-0.1; tk=at(18,'Klino')
def cbox(im,d):
    shadow(im,(120,700,960,840),48,blur=30,alpha=55); d=ImageDraw.Draw(im); rr(d,(120,700,960,840),48,fill=WHITE)
    logo_badge(im,146,726,88); d=ImageDraw.Draw(im); text(d,(260,736),'तुमची कमेंट',MUK('600',26),GREY)
def typed(k):
    def f(im,d): text(d,(260,800),'Klino'[:k],ID('Bold',44),NAVY,'lm')
    return M(f)
TY={}
def type_dyn(t):
    k=min(5,1+int(t/0.09))
    if k not in TY: TY[k]=typed(k)
    return TY[k]
def sendbtn(im,d):
    d.ellipse((860*S,730*S,940*S,810*S),fill=GREEN); d.polygon([(884*S,752*S),(922*S,770*S),(884*S,788*S),(892*S,770*S)],fill=WHITE)
def dm(im,d):
    shadow(im,(330,880,960,980),46,blur=25,alpha=45); d=ImageDraw.Draw(im); rr(d,(330,880,960,980),50,fill=GREEN)
    d.polygon([(900*S,975*S),(950*S,975*S),(955*S,1015*S)],fill=GREEN)
    text(d,(645,930),'सगळी माहिती DM मध्ये',MUK('800',42),WHITE,'mm')
def endmark(im,d):
    logo_badge(im,330,1080,100); d=ImageDraw.Draw(im); text(d,(450,1108),'Klino',ID('Bold',48),NAVY,'lm'); text(d,(452,1158),'klino.in',ID('SemiBold',32),GREEN_D,'lm')
els=[El(chipS(None,'आत्ताच सुरू करा'),tO,'fade',0.3),
     El(T('तुमच्या कॅफेसाठी',MUK('800',72),NAVY,(540,470)),tO,'up'),
     El(T('हे सुरू करायचंय?',MUK('800',72),GREEN_D,(540,565)),tO+0.25,'up'),
     El(M(cbox),ss(18)-0.15,'pop'),El(None,tk,'fade',0.01,dyn=type_dyn),
     El(M(sendbtn),ss(18)-0.15,'pop'),
     El(M(lambda im,d:(d.ellipse((852*S,722*S,948*S,818*S),outline=(31,181,81,140),width=6*S))),at(18,'कमेंट'),'pop',0.3,out=at(18,'कमेंट')+0.5,dout=0.3),
     El(M(dm),at(19,'DM')-0.2,'pop'),El(M(endmark),ss(19),'up')]
scene(tO,els)
for i in range(len(scenes)): scenes[i][1]=scenes[i+1][0] if i+1<len(scenes) else 999
