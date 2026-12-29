import sys, random, math
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
S=2; W,H=1080*S,1920*S
import os
_STYLE_DIR=os.path.dirname(os.path.abspath(__file__))
F=os.path.join(_STYLE_DIR,'fonts')+'/'
RAQM=ImageFont.Layout.RAQM
def mk(n,sz): return ImageFont.truetype(F+n if n.endswith('ttf') else n, int(sz*S), layout_engine=RAQM)
MUK=lambda w,s: mk(f'mukta-{w}.ttf',s)
INTER=lambda s: ImageFont.truetype('/usr/share/fonts/truetype/inter/InterDisplay-Black.ttf' if False else _inter('Black'),int(s*S),layout_engine=RAQM)
import glob
def _inter(st):
    c=[p for p in glob.glob(F+'Inter*')+glob.glob('/usr/share/fonts/**/Inter*',recursive=True) if st in os.path.basename(p) and 'Display' in p and 'Italic' not in p]
    c=[p for p in c if os.path.basename(p).split('-')[-1].split('.')[0]==st] or c
    return sorted(c,key=len)[0]
def ID(st,s): return ImageFont.truetype(_inter(st),int(s*S),layout_engine=RAQM)
GREEN=(31,181,81); GREEN_D=(18,120,58); NAVY=(11,22,38); WHITE=(255,255,255); MINT=(190,240,205); AMBER=(255,183,77)
LOGO=os.path.join(_STYLE_DIR,'brand','klino-logo.png')

def bg():
    y=np.linspace(0,1,H)[:,None]; x=np.linspace(0,1,W)[None,:]
    top=np.array([250,251,247]); bot=np.array([236,245,239])
    base=top*(1-y[...,None])+bot*y[...,None]
    base=np.broadcast_to(base,(H,W,3)).copy()
    # soft green glow center-top
    d=np.sqrt(((x-0.5)*1.0)**2+((y-0.40)*0.62)**2)
    g=np.clip(1-d/0.55,0,1)**2
    base-= g[...,None]*np.array([30,8,22])*0.5
    # vignette
    v=np.sqrt((x-0.5)**2+(y-0.5)**2); base*= (1-0.06*np.clip(v-0.3,0,1))[...,None]
    im=Image.fromarray(np.clip(base,0,255).astype('uint8')).convert('RGBA')
    # fine grain
    n=(np.random.default_rng(3).normal(0,1.6,(H,W))).astype('int16')
    a=np.array(im).astype('int16'); a[...,:3]+=n[...,None]; return Image.fromarray(np.clip(a,0,255).astype('uint8'))

def shadow(im,box,r,blur=40,alpha=140,off=(0,24)):
    L=Image.new('RGBA',im.size,(0,0,0,0)); d=ImageDraw.Draw(L)
    x0,y0,x1,y1=[v*S for v in box]; d.rounded_rectangle((x0+off[0]*S,y0+off[1]*S,x1+off[0]*S,y1+off[1]*S),r*S,fill=(0,0,0,alpha))
    im.alpha_composite(L.filter(ImageFilter.GaussianBlur(blur*S)))
def rr(d,box,r,**k): d.rounded_rectangle([v*S for v in box],r*S,**{kk:(vv*S if kk=='width' else vv) for kk,vv in k.items()})
def tw(d,t,f): b=d.textbbox((0,0),t,font=f); return b[2]-b[0]
def text(d,xy,t,f,fill,anchor='la'): d.text((xy[0]*S,xy[1]*S),t,font=f,fill=fill,anchor=anchor)

def logo_badge(im,x,y,size):
    lg=Image.open(LOGO).convert('RGBA').resize((size*S,size*S),Image.LANCZOS)
    m=Image.new('L',lg.size,0); ImageDraw.Draw(m).ellipse((2,2,lg.size[0]-2,lg.size[1]-2),fill=255)
    lg.putalpha(m); im.alpha_composite(lg,(x*S,y*S))

def topbar(im,d):
    logo_badge(im,64,120,76)
    text(d,(156,136),'Klino',ID('Bold',34),NAVY)
    text(d,(156,176),'klino.in',ID('Medium',22),(90,100,110))

def chip(im,d,num,label,y=250):
    f=MUK('700',38); w=tw(d,label,f)/S; pad=28; cw=(72 if num else 0)+w+pad*2
    x0=(1080-cw)/2; box=(x0,y,x0+cw,y+76)
    L=Image.new('RGBA',im.size,(0,0,0,0)); dl=ImageDraw.Draw(L)
    rr(dl,box,38,fill=(255,255,255,235),outline=(11,22,38,28),width=2)
    im.alpha_composite(L); d=ImageDraw.Draw(im)
    tx=x0+pad
    if num:
        d.ellipse(((x0+12)*S,(y+10)*S,(x0+68)*S,(y+66)*S),fill=GREEN)
        text(d,(x0+40,y+39),num,ID('Bold',30),WHITE,'mm'); tx=x0+84
    text(d,(tx,y+38),label,f,NAVY,'lm')
    return d

def subtitle(im,tokens,active,y=1330,size=76,maxw=920):
    f=MUK('800',size); d=ImageDraw.Draw(im); sp=size*0.30; P=24
    ws=[tw(d,t,f)/S for t in tokens]
    padl=[P if (i in active and i-1 not in active) else 0 for i in range(len(tokens))]
    padr=[P if (i in active and i+1 not in active) else 0 for i in range(len(tokens))]
    ew=[ws[i]+padl[i]+padr[i] for i in range(len(tokens))]
    lines=[[]]; cur=0
    for i,w in enumerate(ew):
        if lines[-1] and cur+sp+w>maxw: lines.append([]); cur=0
        cur+=(sp if lines[-1] else 0)+w; lines[-1].append(i)
    lh=size*1.45
    sh=Image.new('RGBA',im.size,(0,0,0,0)); ds=ImageDraw.Draw(sh)
    fg=Image.new('RGBA',im.size,(0,0,0,0)); df=ImageDraw.Draw(fg)
    first=min(active) if active else 10**9
    for li,line in enumerate(lines):
        lw=sum(ew[i] for i in line)+sp*(len(line)-1); x=(1080-lw)/2; cy=y+li*lh
        bb=df.textbbox((0,cy*S),' '.join(tokens[i] for i in line),font=f,anchor='lm')
        top,bot=bb[1]/S,bb[3]/S
        pos={}; xx=x
        for i in line: pos[i]=xx+padl[i]; xx+=ew[i]+sp
        i=0
        while i<len(line):
            t=line[i]
            if t in active:
                j=i
                while j+1<len(line) and line[j+1] in active: j+=1
                gx0=pos[t]-P; gx1=pos[line[j]]+ws[line[j]]+P
                ds.rounded_rectangle((gx0*S,(top-10+10)*S,gx1*S,(bot+12+10)*S),24*S,fill=(31,181,81,110))
                df.rounded_rectangle((gx0*S,(top-10)*S,gx1*S,(bot+12)*S),24*S,fill=GREEN)
                i=j+1
            else: i+=1
        for t in line:
            col=WHITE if t in active else (NAVY if t<first else (11,22,38,95))
            pass
            df.text((pos[t]*S,cy*S),tokens[t],font=f,fill=col,anchor='lm')
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(9*S))); im.alpha_composite(fg)

def counter(im,d,big,label,y,size=210,col=NAVY,pillcol=GREEN):
    f=ID('Black',size); text(d,(540,y),big,f,col,'ms')
    lf=MUK('700',34); w=tw(d,label,lf)/S+48
    rr(d,((540-w/2),y+44,(540+w/2),y+104),30,fill=pillcol)
    text(d,(540,y+74),label,lf,WHITE if pillcol!=AMBER else NAVY,'mm')

def save(im,name):
    out=im.convert('RGB').resize((1080,1920),Image.LANCZOS); out.save(name,optimize=True)

# ---------- illustrations ----------
def cup(im,cx,cy,sc=1.0):
    L=Image.new('RGBA',im.size,(0,0,0,0)); d=ImageDraw.Draw(L)
    s=lambda v: v*sc
    # saucer
    shadow(im,(cx-s(230),cy+s(150),cx+s(230),cy+s(210)),s(60),blur=30,alpha=60,off=(0,30))
    d.ellipse([v*S for v in (cx-s(240),cy+s(120),cx+s(240),cy+s(220))],fill=(255,255,255),outline=(214,224,218),width=int(3*S))
    d.ellipse([v*S for v in (cx-s(170),cy+s(140),cx+s(170),cy+s(196))],fill=(210,220,214))
    # handle
    d.ellipse([v*S for v in (cx+s(110),cy-s(110),cx+s(250),cy+s(50))],outline=(200,212,206),width=int(s(34)*S))
    # body
    d.rounded_rectangle([v*S for v in (cx-s(170),cy-s(170),cx+s(170),cy+s(170))],int(s(90)*S),fill=(255,255,255),outline=(214,224,218),width=int(3*S))
    d.rectangle([v*S for v in (cx-s(168),cy-s(170),cx+s(168),cy-s(60))],fill=(255,255,255))
    d.rectangle([v*S for v in (cx-s(170),cy-s(40),cx+s(170),cy+s(20))],fill=GREEN)
    d.ellipse([v*S for v in (cx-s(170),cy-s(200),cx+s(170),cy-s(140))],fill=(236,240,237))
    d.ellipse([v*S for v in (cx-s(150),cy-s(192),cx+s(150),cy-s(148))],fill=(111,64,38))
    d.ellipse([v*S for v in (cx-s(60),cy-s(180),cx+s(40),cy-s(162))],fill=(196,140,96))
    im.alpha_composite(L)
    # steam
    St=Image.new('RGBA',im.size,(0,0,0,0)); ds=ImageDraw.Draw(St)
    for k,ox in enumerate((-60,0,60)):
        pts=[((cx+s(ox)+math.sin(t/12+k)*s(18))*S,(cy-s(225)-t*s(1.9))*S) for t in range(0,60)]
        ds.line(pts,fill=(120,145,132,110),width=int(s(14)*S),joint='curve')
    im.alpha_composite(St.filter(ImageFilter.GaussianBlur(6*S)))

def person(d,cx,cy,col,sc=1.0,alpha=255):
    c=col+(alpha,)
    d.ellipse([v*S for v in (cx-28*sc,cy-118*sc,cx+28*sc,cy-62*sc)],fill=c)
    d.rounded_rectangle([v*S for v in (cx-44*sc,cy-52*sc,cx+44*sc,cy+60*sc)],int(36*sc*S),fill=c)

def qr(d,x,y,size,seed=7):
    rng=random.Random(seed); n=25; m=size/n
    d.rounded_rectangle([v*S for v in (x-14,y-14,x+size+14,y+size+14)],16*S,fill=WHITE)
    for i in range(n):
        for j in range(n):
            fp=lambda a,b:(a<7 and b<7) or (a<7 and b>=n-7) or (a>=n-7 and b<7)
            if fp(i,j): continue
            if rng.random()<0.48: d.rectangle([v*S for v in (x+i*m,y+j*m,x+(i+1)*m+0.3,y+(j+1)*m+0.3)],fill=NAVY)
    for (a,b) in ((0,0),(n-7,0),(0,n-7)):
        X,Y=x+a*m,y+b*m
        d.rounded_rectangle([v*S for v in (X,Y,X+7*m,Y+7*m)],int(1.6*m*S),fill=NAVY)
        d.rounded_rectangle([v*S for v in (X+m,Y+m,X+6*m,Y+6*m)],int(1.1*m*S),fill=WHITE)
        d.rounded_rectangle([v*S for v in (X+2*m,Y+2*m,X+5*m,Y+5*m)],int(0.8*m*S),fill=GREEN)

def phone(im,x,y,w,h):
    shadow(im,(x,y,x+w,y+h),70,blur=50,alpha=80,off=(0,40))
    d=ImageDraw.Draw(im)
    rr(d,(x,y,x+w,y+h),70,fill=(18,20,24))
    rr(d,(x+3,y+3,x+w-3,y+h-3),68,outline=(70,74,82),width=3)
    rr(d,(x+16,y+16,x+w-16,y+h-16),56,fill=(245,247,246))
    rr(d,(x+w/2-70,y+34,x+w/2+70,y+70),18,fill=(18,20,24))
    return d
