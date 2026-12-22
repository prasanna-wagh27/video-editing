import sys, json, math, re
import os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from render import *
from PIL import ImageChops
FPS=30
def ease_out(p): return 1-(1-p)**3
def ease_back(p,s=1.6): p-=1; return 1+(s+1)*p**3+s*p**2
def clamp(v,a=0,b=1): return max(a,min(b,v))
LUT={}
def with_alpha(spr,a):
    if a>=0.999: return spr
    k=int(a*255)
    if k not in LUT: LUT[k]=[v*k//255 for v in range(256)]
    s=spr.copy(); s.putalpha(spr.getchannel('A').point(LUT[k])); return s
def paste(base,spr,x,y):
    x=int(round(x)); y=int(round(y)); w,h=spr.size
    sx0=max(0,-x); sy0=max(0,-y); sx1=min(w,1080-x); sy1=min(h,1920-y)
    if sx1<=sx0 or sy1<=sy0: return
    base.alpha_composite(spr,(x+sx0,y+sy0),(sx0,sy0,sx1,sy1))
def mk(fn):
    im=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(im); fn(im,d)
    sm=im.reduce(2); bb=sm.getbbox()
    if not bb: return (Image.new('RGBA',(1,1)),0,0)
    return (sm.crop(bb),bb[0],bb[1])
class El:
    def __init__(s,spr=None,t0=0,kind='pop',din=0.35,dyn=None,out=None,kout='fade',dout=0.2,bob=0,dx=0,dy=0):
        s.spr=spr; s.t0=t0; s.kind=kind; s.din=din; s.dyn=dyn; s.out=out; s.kout=kout; s.dout=dout; s.bob=bob; s.dx=dx; s.dy=dy
    def draw(s,base,t):
        if t<s.t0: return
        if s.dyn:
            r=s.dyn(t-s.t0)
            if r is None: return
            spr,x,y=r
        else: spr,x,y=s.spr
        x+=s.dx; y+=s.dy
        p=clamp((t-s.t0)/s.din); a=1; sc=1
        if s.kind=='pop': e=ease_back(p); sc=0.82+0.18*e; a=clamp(p*2.2)
        elif s.kind=='up': e=ease_out(p); y+=60*(1-e); a=p
        elif s.kind=='slideup': e=ease_out(p); y+=520*(1-e); a=clamp(p*3)
        elif s.kind=='left': e=ease_out(p); x-=200*(1-e); a=p
        elif s.kind=='fade': a=p
        if s.out is not None and t>s.out:
            q=clamp((t-s.out)/s.dout)
            if q>=1: return
            a*=1-q
            if s.kout=='right': x+=220*ease_out(q)
            elif s.kout=='up': y-=40*q
            elif s.kout=='shrink': sc*=1-0.15*q
        if s.bob: y+=math.sin(t*2.2)*s.bob
        if sc!=1:
            w,h=spr.size; nw,nh=max(1,int(w*sc)),max(1,int(h*sc))
            spr=spr.resize((nw,nh),Image.BILINEAR); x+=(w-nw)/2; y+=(h-nh)/2
        paste(base,with_alpha(spr,a),x,y)

# ---------- subtitles ----------
SUBY=1400; SUBSZ=72
def sub_states(tokens,size=SUBSZ,maxw=960):
    f=ImageFont.truetype(F+'mukta-800.ttf',size*2,layout_engine=RAQM)
    tmp=ImageDraw.Draw(Image.new('RGBA',(10,10)))
    P=14; G=4
    while True:
        ws=[tmp.textlength(t,font=f)/2 for t in tokens]
        tot=sum(w+2*P for w in ws)+G*(len(ws)-1)
        if tot<=maxw or size<=54: break
        size-=4; f=ImageFont.truetype(F+'mukta-800.ttf',size*2,layout_engine=RAQM)
    x0=(1080-tot)/2; pos=[]; x=x0
    for w in ws: pos.append(x+P); x+=w+2*P+G
    Hh=220; cy=110
    bb=tmp.textbbox((0,cy*2),' '.join(tokens),font=f,anchor='lm'); top,bot=bb[1]/2,bb[3]/2
    out={}
    for act in range(-1,len(tokens)):
        im=Image.new('RGBA',(2160,Hh*2),(0,0,0,0)); d=ImageDraw.Draw(im)
        sh=Image.new('RGBA',im.size,(0,0,0,0)); ds=ImageDraw.Draw(sh)
        if act>=0:
            gx0=pos[act]-P; gx1=pos[act]+ws[act]+P
            ds.rounded_rectangle((gx0*2,(top-9+9)*2,gx1*2,(bot+11+9)*2),20*2,fill=(31,181,81,120))
            im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(14))); d=ImageDraw.Draw(im)
            d.rounded_rectangle((gx0*2,(top-9)*2,gx1*2,(bot+11)*2),20*2,fill=GREEN)
        for i,t in enumerate(tokens):
            col=WHITE if i==act else (NAVY if (act<0 or i<act) else (11,22,38,100))
            d.text((pos[i]*2,cy*2),t,font=f,fill=col,anchor='lm')
        sm=im.reduce(2); out[act]=(sm,0,SUBY-cy)
    return out

GLUE=[('न','घेता'),('Digital','Stamp','Card'),('Google','Reviews.'),('Google','Review')]
def glue(words):
    out=[];i=0
    while i<len(words):
        for g in GLUE:
            if tuple(w['w'] for w in words[i:i+len(g)])==g and len({w['sent'] for w in words[i:i+len(g)]})==1:
                ws=words[i:i+len(g)]; out.append(dict(w=' '.join(g),s=ws[0]['s'],e=ws[-1]['e'],sent=ws[0]['sent'])); i+=len(g); break
        else: out.append(words[i]); i+=1
    return out
def chunk_words(words):
    words=glue(words)
    f=ImageFont.truetype(F+'mukta-800.ttf',SUBSZ,layout_engine=RAQM); tmp=ImageDraw.Draw(Image.new('RGBA',(10,10)))
    def wid(c): return sum(tmp.textlength(w['w'],font=f)+32 for w in c)+8*(len(c)-1)
    phrases=[];cur=[]
    for w in words:
        if cur and cur[-1]['sent']!=w['sent']: phrases.append(cur); cur=[]
        cur.append(w)
        if re.search(r'[,?.]$',w['w']): phrases.append(cur); cur=[]
    if cur: phrases.append(cur)
    # merge tiny phrases with following one in same sentence
    merged=[]
    for p in phrases:
        if merged and len(merged[-1])==1 and merged[-1][0]['sent']==p[0]['sent'] and len(merged[-1])+len(p)<=4 and wid(merged[-1]+p)<=930:
            merged[-1]=merged[-1]+p
        else: merged.append(p)
    chunks=[]
    for p in merged:
        import itertools
        n=len(p); k=max(math.ceil(n/4),math.ceil(wid(p)/930)); best=None
        while best is None and k<=n:
            for cs in itertools.combinations(range(1,n),k-1):
                cuts=(0,)+cs+(n,); parts=[p[cuts[j]:cuts[j+1]] for j in range(k)]
                if any(wid(x)>930 or len(x)>4 for x in parts): continue
                sc=max(wid(x) for x in parts)+60*sum(len(x)==1 for x in parts)
                if best is None or sc<best[0]: best=(sc,parts)
            k+=1
        parts=best[1]
        chunks+=parts
    return chunks
