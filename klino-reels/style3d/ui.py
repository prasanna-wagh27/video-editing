"""2D overlay kit for the car format: top chips, step chips, big counters, word-box subtitles,
floating chips over 3D objects, phone screens, the stamp card, end cards.
Sprites are drawn at 2x and reduced; each returns (RGBA image, x, y) in 1080x1920 coordinates.
"""
import math, os, sys, random, functools
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'style'))
import render as K

GREEN = (31, 181, 81); GREEN_D = (18, 120, 58); NAVY = (11, 22, 38); WHITE = (255, 255, 255)
AMBER = (255, 183, 77); RED = (229, 72, 77); GOLD = (251, 188, 4); DARK = (18, 20, 24)
RAQM = ImageFont.Layout.RAQM
@functools.lru_cache(None)
def MUK(w, s): return ImageFont.truetype(K.F+f'mukta-{w}.ttf', int(s*2), layout_engine=RAQM)
@functools.lru_cache(None)
def INT(st, s): return ImageFont.truetype(K._inter(st), int(s*2), layout_engine=RAQM)
def font_for(txt, w, s):
    """Mukta for Devanagari or mixed text, Inter for pure Latin/digits."""
    if any('\u0900' <= ch <= '\u097f' for ch in txt): return MUK({'Bold': '700', 'Black': '800', 'SemiBold': '600', 'Medium': '500'}.get(w, w), s)
    return INT(w, s)

def ease_out(p): return 1-(1-p)**3
def ease_io(p): return p*p*(3-2*p)
def ease_back(p, s=1.7): p -= 1; return 1+(s+1)*p**3+s*p**2
def clamp(v, a=0.0, b=1.0): return max(a, min(b, v))
def lerp(a, b, p): return a+(b-a)*p

def sprite(w, h, fn, pad=60):
    """Draw with fn(img, draw, ox, oy) in 2x coords where (ox,oy) is the 1x origin offset, return reduced sprite."""
    im = Image.new('RGBA', ((w+2*pad)*2, (h+2*pad)*2), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    fn(im, d, pad*2, pad*2)
    sm = im.reduce(2); bb = sm.getbbox()
    if not bb: return Image.new('RGBA', (1, 1)), 0, 0
    return sm.crop(bb), bb[0]-pad, bb[1]-pad

def soft_shadow(im, box, r, blur=18, alpha=110, off=(0, 10)):
    L = Image.new('RGBA', im.size, (0, 0, 0, 0)); ImageDraw.Draw(L).rounded_rectangle(
        (box[0]+off[0]*2, box[1]+off[1]*2, box[2]+off[0]*2, box[3]+off[1]*2), r, fill=(0, 0, 0, alpha))
    im.alpha_composite(L.filter(ImageFilter.GaussianBlur(blur*2)))

def tl(d, t, f): return d.textlength(t, font=f)

# ---------- placement ----------
def place(base, spr, x, y, a=1.0, sc=1.0):
    img, ox, oy = spr
    if a <= 0.004: return
    if sc != 1.0:
        w, h = img.size; nw, nh = max(1, int(w*sc)), max(1, int(h*sc))
        img = img.resize((nw, nh), Image.BILINEAR); x += ox+(w-nw)/2; y += oy+(h-nh)/2
    else: x += ox; y += oy
    if a < 0.999:
        img = img.copy(); img.putalpha(img.getchannel('A').point(lambda v: int(v*a)))
    x, y = int(round(x)), int(round(y)); w, h = img.size
    sx0, sy0 = max(0, -x), max(0, -y); sx1, sy1 = min(w, base.width-x), min(h, base.height-y)
    if sx1 > sx0 and sy1 > sy0: base.alpha_composite(img, (x+sx0, y+sy0), (sx0, sy0, sx1, sy1))

def anim(t, t0, t1=None, din=0.35, dout=0.22, kind='pop'):
    """Returns (alpha, scale, dy) for an element shown from t0 to t1."""
    if t < t0: return 0, 1, 0
    p = clamp((t-t0)/din); a = clamp(p*2.2); sc = 1; dy = 0
    if kind == 'pop': sc = 0.7+0.3*ease_back(p)
    elif kind == 'up': dy = 50*(1-ease_out(p)); a = ease_out(p)
    elif kind == 'drop': dy = -40*(1-ease_out(p)); a = ease_out(p)
    elif kind == 'fade': a = p
    if t1 is not None and t > t1:
        q = clamp((t-t1)/dout); a *= 1-q; sc *= 1-0.08*q
    return a, sc, dy

# ---------- chips ----------
@functools.lru_cache(None)
def top_chip(label, num=None, style='dark'):
    """Dark pill near the top (y 196-280) like the reference's 'BEFORE IT BREAKS' / '1 A QR CODE AT THE COUNTER'."""
    f = font_for(label, 'SemiBold', 40); fn = INT('Bold', 34); Y0, Y1 = 196, 280; cy = (Y0+Y1)/2
    def fn_(im, d, ox, oy):
        w = tl(d, label, f)/2; nw = 70 if num else 0; cw = w+nw+72; x0 = 540-cw/2
        bg = {'dark': (20, 22, 26, 235), 'green': GREEN+(255,), 'amber': AMBER+(255,)}[style]
        fg = WHITE if style != 'amber' else NAVY
        soft_shadow(im, ((ox//2+x0)*2, (oy//2+Y0)*2, (ox//2+x0+cw)*2, (oy//2+Y1)*2), 84, 10, 80, (0, 6))
        d.rounded_rectangle((ox+x0*2, oy+Y0*2, ox+(x0+cw)*2, oy+Y1*2), 84, fill=bg)
        if num:
            d.ellipse((ox+(x0+13)*2, oy+(Y0+12)*2, ox+(x0+73)*2, oy+(Y1-12)*2), fill=GREEN if style != 'green' else WHITE)
            d.text((ox+(x0+43)*2, oy+(cy+1)*2), str(num), font=fn, fill=WHITE if style != 'green' else GREEN_D, anchor='mm')
        d.text((ox+(x0+nw+36)*2, oy+(cy+2)*2), label, font=f, fill=fg, anchor='lm')
    return sprite(1080, 400, fn_, pad=0)

@functools.lru_cache(None)
def chip_at(label, style='yellow', size=30, check=False, cross=False):
    """Small pill centred at (0,0); place() at the target point."""
    size = size*1.35
    f = font_for(label, 'Bold', size)
    bgc, fg = {'yellow': ((255, 208, 64), NAVY), 'dark': ((20, 22, 26), WHITE), 'green': (GREEN, WHITE),
               'amber': (AMBER, NAVY), 'white': (WHITE, NAVY), 'red': (RED, WHITE), 'grey': ((120, 126, 134), WHITE)}[style]
    hgt = size*1.9
    def fn_(im, d, ox, oy):
        w = tl(d, label, f)/2; ic = (size*1.1) if (check or cross) else 0; cw = w+ic+size*1.6
        x0, y0 = -cw/2, -hgt/2
        soft_shadow(im, (ox+x0*2, oy+y0*2, ox+(x0+cw)*2, oy+(y0+hgt)*2), int(hgt), 8, 80, (0, 5))
        d.rounded_rectangle((ox+x0*2, oy+y0*2, ox+(x0+cw)*2, oy+(y0+hgt)*2), int(hgt), fill=bgc)
        tx = x0+size*0.8
        if check or cross:
            cx, cy, r = tx+size*0.42, 0, size*0.42
            if check:
                d.line([(ox+(cx-r*0.55)*2, oy+(cy+0.02*r)*2), (ox+(cx-r*0.1)*2, oy+(cy+r*0.45)*2), (ox+(cx+r*0.65)*2, oy+(cy-r*0.5)*2)], fill=fg, width=int(size*0.22*2), joint='curve')
            else:
                for s1 in (-1, 1): d.line([(ox+(cx-r*0.55)*2, oy+(cy-s1*r*0.55)*2), (ox+(cx+r*0.55)*2, oy+(cy+s1*r*0.55)*2)], fill=fg, width=int(size*0.2*2))
            tx += ic
        d.text((ox+tx*2, oy+2), label, font=f, fill=fg, anchor='lm')
    return sprite(900, 200, lambda im, d, ox, oy: fn_(im, d, ox+900, oy+200), pad=0)[0:1] + \
        tuple(v-k for v, k in zip(sprite(900, 200, lambda im, d, ox, oy: fn_(im, d, ox+900, oy+200), pad=0)[1:], (450, 100)))

@functools.lru_cache(None)
def big_number(txt, size=200):
    f = INT('Black', size)
    while ImageDraw.Draw(Image.new('L', (4, 4))).textlength(txt, font=f)/2 > 900: size -= 10; f = INT('Black', size)
    def fn_(im, d, ox, oy):
        sh = Image.new('RGBA', im.size, (0, 0, 0, 0)); ds = ImageDraw.Draw(sh)
        ds.text((ox+0, oy+8*2), txt, font=f, fill=(0, 0, 0, 150), anchor='ms'); im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(14)))
        d.text((ox, oy), txt, font=f, fill=WHITE, anchor='ms', stroke_width=4, stroke_fill=(20, 22, 26))
    return sprite(1080, 400, lambda im, d, ox, oy: fn_(im, d, ox+1080, oy+600), pad=0)[0:1] + \
        tuple(v-k for v, k in zip(sprite(1080, 400, lambda im, d, ox, oy: fn_(im, d, ox+1080, oy+600), pad=0)[1:], (540, 300)))

def counter(base, t, t0, value_txt, label, y=430, style='green', t1=None, bump=None):
    """Big number with a label chip under it (reference: '73 DRIVERS WHO COME BACK')."""
    a, sc, dy = anim(t, t0, t1, kind='drop')
    if a <= 0: return
    b = 1.0
    if bump is not None and t >= bump: b = 1+0.12*math.exp(-(t-bump)*9)*math.sin((t-bump)*30+1.2)
    place(base, big_number(value_txt), 540, y+dy, a, sc*b)
    place(base, chip_at(label, style, 28), 540, y+58+dy, a, sc)

# ---------- subtitles (reference: white words, active word in a coloured box) ----------
SUBY = 1416
@functools.lru_cache(None)
def sub_layout(tokens, size=66):
    f = MUK('800', size); tmp = ImageDraw.Draw(Image.new('RGBA', (8, 8)))
    P, G = 12, 10
    while True:
        ws = [tl(tmp, t, f)/2 for t in tokens]; tot = sum(ws)+G*(len(ws)-1)+2*P
        if tot <= 960 or size <= 50: break
        size -= 4; f = MUK('800', size)
    return f, ws, size
@functools.lru_cache(None)
def sub_sprite(tokens, act):
    f, ws, size = sub_layout(tokens); G = 10; P = 12
    tot = sum(ws)+G*(len(ws)-1); x0 = 540-tot/2
    def fn_(im, d, ox, oy):
        pos = []; x = x0
        for w in ws: pos.append(x); x += w+G
        bb = d.textbbox((0, 0), 'कॅफे Klino', font=f, anchor='lm'); top, bot = bb[1]/2, bb[3]/2
        # dark soft shadow under the whole line for legibility on any 3D background
        sh = Image.new('RGBA', im.size, (0, 0, 0, 0)); ds = ImageDraw.Draw(sh)
        for i, tk in enumerate(tokens): ds.text((ox+pos[i]*2, oy+4), tk, font=f, fill=(0, 0, 0, 235), anchor='lm', stroke_width=6, stroke_fill=(0, 0, 0, 235))
        blurred = sh.filter(ImageFilter.GaussianBlur(12)); im.alpha_composite(blurred); im.alpha_composite(blurred)
        if act >= 0:
            gx0, gx1 = pos[act]-P, pos[act]+ws[act]+P
            d.rounded_rectangle((ox+gx0*2, oy+(top-6)*2, ox+gx1*2, oy+(bot+8)*2), 18, fill=GREEN)
        for i, tk in enumerate(tokens):
            c = WHITE if (act < 0 or i <= act) else (255, 255, 255, 150)
            d.text((ox+pos[i]*2, oy), tk, font=f, fill=c, anchor='lm', stroke_width=3 if i != act else 0, stroke_fill=(10, 12, 16, 150))
    spr = sprite(1080, 200, lambda im, d, ox, oy: fn_(im, d, ox, oy+200), pad=0)
    return spr[0], spr[1], spr[2]-100

# ---------- phone ----------
PW, PH = 470, 940
def phone_frame(d, im, ox, oy, w=PW, h=PH):
    soft_shadow(im, (ox, oy, ox+w*2, oy+h*2), 130, 30, 140, (0, 24))
    d.rounded_rectangle((ox, oy, ox+w*2, oy+h*2), 130, fill=(16, 17, 20))
    d.rounded_rectangle((ox+5, oy+5, ox+w*2-5, oy+h*2-5), 126, outline=(80, 84, 92), width=5)
def phone_mask(w=PW, h=PH, inset=16):
    m = Image.new('L', ((w-2*inset)*2, (h-2*inset)*2), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, m.width-1, m.height-1), 104, fill=255); return m
def phone(screen_fn, key):
    """screen_fn(img, draw) draws the screen at 2x size ((PW-32)*2 x (PH-32)*2)."""
    return _phone(key, screen_fn)
_PCACHE = {}
def _phone(key, screen_fn):
    if key in _PCACHE: return _PCACHE[key]
    sw, sh = (PW-32)*2, (PH-32)*2
    scr = Image.new('RGBA', (sw, sh), (245, 247, 246, 255)); screen_fn(scr, ImageDraw.Draw(scr))
    def fn_(im, d, ox, oy):
        phone_frame(d, im, ox, oy)
        m = phone_mask(); s2 = scr.copy(); s2.putalpha(m); im.alpha_composite(s2, (ox+32, oy+32))
        d.rounded_rectangle((ox+PW-70, oy+52, ox+PW+70, oy+52+60), 30, fill=(16, 17, 20))
    spr = sprite(PW, PH, fn_, pad=60)
    _PCACHE[key] = spr; return spr

def scr_scan(img, d, found=0.0):
    W2, H2 = img.size
    d.rectangle((0, 0, W2, H2), fill=(28, 30, 34))
    # blurred counter view
    d.rectangle((0, H2*0.62, W2, H2), fill=(120, 96, 70))
    q = Image.new('RGBA', (K.S*500, K.S*500), (0, 0, 0, 0)); K.qr(ImageDraw.Draw(q), 20, 20, 460, seed=11)
    q = q.resize((460, 460), Image.LANCZOS); img.alpha_composite(q, (W2//2-230, int(H2*0.36)-230))
    c = GREEN if found > 0 else WHITE; s = 300; cx, cy = W2//2, int(H2*0.36); L = 70
    for sx in (-1, 1):
        for sy in (-1, 1):
            d.line([(cx+sx*s, cy+sy*(s-L)), (cx+sx*s, cy+sy*s), (cx+sx*(s-L), cy+sy*s)], fill=c, width=14, joint='curve')
    f = MUK('700', 30); d.text((W2//2, 150), 'QR स्कॅन करा', font=f, fill=WHITE, anchor='mm')
    if found > 0:
        Y = int(H2*0.66); d.rounded_rectangle((90, Y, W2-90, Y+160), 50, fill=WHITE)
        d.ellipse((130, Y+30, 230, Y+130), fill=GREEN)
        d.line([(155, Y+80), (175, Y+102), (208, Y+58)], fill=WHITE, width=12, joint='curve')
        d.text((260, Y+60), 'Klino स्टॅम्प कार्ड', font=MUK('800', 26), fill=NAVY, anchor='lm')
        d.text((260, Y+108), 'App शिवाय उघडलं', font=MUK('600', 22), fill=(90, 100, 110), anchor='lm')

def cup_icon(d, cx, cy, r, col, w=8):
    d.rounded_rectangle((cx-r*0.55, cy-r*0.45, cx+r*0.4, cy+r*0.55), int(r*0.18), outline=col, width=w)
    d.arc((cx+r*0.18, cy-r*0.25, cx+r*0.72, cy+r*0.3), -90, 90, fill=col, width=w)
    for k in (-0.3, 0.05):
        d.line([(cx+r*k, cy-r*0.62), (cx+r*k+r*0.08, cy-r*0.85)], fill=col, width=max(2, w-2))

def gift_icon(d, cx, cy, r, col, w=8):
    d.rectangle((cx-r*0.55, cy-r*0.15, cx+r*0.55, cy+r*0.6), outline=col, width=w)
    d.rectangle((cx-r*0.65, cy-r*0.4, cx+r*0.65, cy-r*0.15), outline=col, width=w)
    d.line([(cx, cy-r*0.4), (cx, cy+r*0.6)], fill=col, width=w)
    d.ellipse((cx-r*0.45, cy-r*0.75, cx, cy-r*0.4), outline=col, width=w); d.ellipse((cx, cy-r*0.75, cx+r*0.45, cy-r*0.4), outline=col, width=w)

def stamp_card_img(n, glow_gift=0.0, scale=2, w=900, h=540):
    """Klino stamp card (2x5 slots, 10th = free coffee). Returns RGBA at w*scale."""
    W2, H2 = w*scale, h*scale; s = scale
    im = Image.new('RGBA', (W2, H2), (0, 0, 0, 0))
    y = np.linspace(0, 1, H2)[:, None]; x = np.linspace(0, 1, W2)[None, :]
    g = np.clip(0.55*x+0.45*y, 0, 1)[..., None]
    arr = (np.array([44, 196, 96])*(1-g)+np.array([14, 110, 56])*g)
    a = Image.fromarray(np.concatenate([arr, np.full((H2, W2, 1), 255)], 2).astype('u1'), 'RGBA')
    m = Image.new('L', (W2, H2), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, W2-1, H2-1), 40*s, fill=255); a.putalpha(m)
    im.alpha_composite(a); d = ImageDraw.Draw(im, 'RGBA')
    d.text((46*s, 62*s), 'कॅफे', font=ImageFont.truetype(K.F+'mukta-800.ttf', 54*s, layout_engine=RAQM), fill=WHITE, anchor='lm')
    d.text((48*s, 112*s), 'DIGITAL STAMP CARD', font=ImageFont.truetype(K._inter('SemiBold'), 20*s), fill=(210, 255, 225), anchor='lm')
    d.text((W2-46*s, 62*s), f'{n}/10', font=ImageFont.truetype(K._inter('Bold'), 40*s), fill=WHITE, anchor='rm')
    d.text((W2-46*s, 108*s), 'स्टॅम्प', font=ImageFont.truetype(K.F+'mukta-600.ttf', 24*s, layout_engine=RAQM), fill=(210, 255, 225), anchor='rm')
    r = 62*s; gx = [(130+i*160)*s for i in range(5)]; gy = [255*s, 420*s]
    for j in range(2):
        for i in range(5):
            k = j*5+i; cx, cy = gx[i], gy[j]
            if k == 9:
                fill = (255, 208, 64) if glow_gift > 0 or n >= 10 else (255, 255, 255, 40)
                if glow_gift > 0:
                    gl = Image.new('RGBA', im.size, (0, 0, 0, 0)); ImageDraw.Draw(gl).ellipse((cx-r*1.5, cy-r*1.5, cx+r*1.5, cy+r*1.5), fill=(255, 220, 90, int(150*glow_gift)))
                    im.alpha_composite(gl.filter(ImageFilter.GaussianBlur(20*s))); d = ImageDraw.Draw(im, 'RGBA')
                d.ellipse((cx-r, cy-r, cx+r, cy+r), fill=fill, outline=(255, 220, 110), width=4*s)
                gift_icon(d, cx, cy+4*s, r*0.72, NAVY if (glow_gift > 0 or n >= 10) else (255, 230, 150), 5*s)
                d.text((cx, cy+r+22*s), 'फ्री कॉफी', font=ImageFont.truetype(K.F+'mukta-700.ttf', 20*s, layout_engine=RAQM), fill=(255, 230, 150), anchor='mm')
            elif k < n:
                d.ellipse((cx-r, cy-r, cx+r, cy+r), fill=WHITE)
                cup_icon(d, cx, cy+4*s, r*0.7, GREEN_D, 5*s)
            else:
                d.ellipse((cx-r, cy-r, cx+r, cy+r), outline=(255, 255, 255, 120), width=4*s)
                cup_icon(d, cx, cy+4*s, r*0.7, (255, 255, 255, 110), 4*s)
    return im

@functools.lru_cache(None)
def stamp_card(n, glow=0, w=900):
    """glow is quantised 0..5 for caching."""
    im = stamp_card_img(n, glow/5, 2, w, int(w*0.6))
    def fn_(big, d, ox, oy):
        soft_shadow(big, (ox, oy, ox+im.width, oy+im.height), 80, 30, 150, (0, 30))
        big.alpha_composite(im, (ox, oy))
    spr = sprite(w, int(w*0.6), fn_, pad=80)
    return spr

def scr_card(img, d, n=1):
    W2, H2 = img.size
    d.rectangle((0, 0, W2, H2), fill=(244, 246, 245))
    d.text((W2//2, 150), 'कॅफे', font=MUK('800', 34), fill=NAVY, anchor='mm')
    d.text((W2//2, 208), 'तुमचं स्टॅम्प कार्ड', font=MUK('600', 22), fill=(90, 100, 110), anchor='mm')
    c = stamp_card_img(n, 0, 1, 840, 530); img.alpha_composite(c, ((W2-c.width)//2, 290))
    d.rounded_rectangle((70, 860, W2-70, 1010), 40, fill=WHITE)
    d.text((110, 905), 'पुढची ऑफर', font=MUK('700', 22), fill=(90, 100, 110), anchor='lm')
    d.text((110, 960), '१०वी कॉफी फ्री', font=MUK('800', 28), fill=NAVY, anchor='lm')
    d.rounded_rectangle((70, 1050, W2-70, 1180), 40, fill=(232, 248, 238))
    d.text((W2//2, 1115), 'App डाऊनलोड नको', font=MUK('700', 24), fill=GREEN_D, anchor='mm')
    lg = Image.open(K.LOGO).convert('RGBA').resize((110, 110), Image.LANCZOS)
    mm = Image.new('L', (110, 110), 0); ImageDraw.Draw(mm).ellipse((0, 0, 109, 109), fill=255); lg.putalpha(mm)
    img.alpha_composite(lg, (W2//2-55, H2-260)); d.text((W2//2, H2-120), 'Powered by Klino', font=INT('Medium', 16), fill=(120, 128, 136), anchor='mm')

REVIEW = ['कॉफी', 'अप्रतिम', 'होती,', 'वातावरण', 'छान', 'आणि', 'सर्व्हिस', 'खूप', 'जलद.', 'नक्की', 'परत', 'येणार!']
def scr_review(img, d, taps=0, words=0, posted=0):
    W2, H2 = img.size
    d.rectangle((0, 0, W2, H2), fill=(244, 246, 245))
    d.text((W2//2, 160), 'तुम्हाला काय आवडलं?', font=MUK('800', 30), fill=NAVY, anchor='mm')
    sx = W2//2-5*44
    for k in range(5): star(d, sx+k*88, 250, 34, GOLD)
    opts = ['कॉफी', 'वातावरण', 'सर्व्हिस', 'किंमत']
    pos = [(80, 330), (W2//2+10, 330), (80, 440), (W2//2+10, 440)]
    for i, (o, (x, y)) in enumerate(zip(opts, pos)):
        on = i < taps and i < 3
        d.rounded_rectangle((x, y, x+W2//2-90, y+86), 43, fill=GREEN if on else WHITE, outline=GREEN if on else (210, 216, 220), width=4)
        d.text((x+(W2//2-90)//2, y+43), ('✓ ' if False else '')+o, font=MUK('700', 24), fill=WHITE if on else NAVY, anchor='mm')
    # AI review box
    d.rounded_rectangle((60, 580, W2-60, 1060), 40, fill=WHITE, outline=(210, 216, 220), width=3)
    d.rounded_rectangle((90, 610, 300, 670), 30, fill=(232, 248, 238))
    d.text((195, 640), 'AI रिव्ह्यू', font=MUK('700', 20), fill=GREEN_D, anchor='mm')
    f = MUK('600', 26); x, y = 100, 720; maxx = W2-100
    for w_ in REVIEW[:words]:
        ww = tl(d, w_+' ', f)
        if x+ww > maxx: x = 100; y += 70
        d.text((x, y), w_, font=f, fill=NAVY, anchor='lm'); x += ww
    if 0 < words < len(REVIEW): d.rectangle((x, y-26, x+5, y+26), fill=GREEN)
    # post button
    bc = GREEN_D if posted else GREEN
    d.rounded_rectangle((60, 1110, W2-60, 1240), 65, fill=bc)
    d.text((W2//2, 1175), 'Google वर पोस्ट झालं' if posted else 'Google वर पोस्ट करा', font=MUK('800', 26), fill=WHITE, anchor='mm')
    d.text((W2//2, 1300), 'कस्टमर स्वतः पोस्ट करतो', font=MUK('600', 20), fill=(110, 118, 126), anchor='mm')

def star(d, cx, cy, r, col, ri=0.45):
    pts = []
    for k in range(10):
        a = -math.pi/2+k*math.pi/5; rr = r if k % 2 == 0 else r*ri
        pts.append((cx+math.cos(a)*rr, cy+math.sin(a)*rr))
    d.polygon(pts, fill=col)

@functools.lru_cache(None)
def star_sprite(r=46, col=GOLD):
    def fn_(im, d, ox, oy):
        sh = Image.new('RGBA', im.size, (0, 0, 0, 0)); star(ImageDraw.Draw(sh), ox, oy+8, r*2, (0, 0, 0, 120))
        im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(8))); star(d, ox, oy, r*2, col); star(d, ox, oy, r*2*0.72, (255, 214, 80))
    spr = sprite(200, 200, lambda im, d, ox, oy: fn_(im, d, ox+200, oy+200), pad=0)
    return spr[0], spr[1]-100, spr[2]-100

@functools.lru_cache(None)
def bubble(label, tail='down'):
    f = font_for(label, 'Bold', 34)
    def fn_(im, d, ox, oy):
        w = tl(d, label, f)/2+60; h = 84; x0, y0 = -w/2, -h-24
        soft_shadow(im, (ox+x0*2, oy+y0*2, ox+(x0+w)*2, oy+(y0+h)*2), 60, 10, 80, (0, 6))
        d.rounded_rectangle((ox+x0*2, oy+y0*2, ox+(x0+w)*2, oy+(y0+h)*2), 60, fill=WHITE)
        d.polygon([(ox-18*2, oy+(y0+h-2)*2), (ox+14*2, oy+(y0+h-2)*2), (ox-6*2, oy)], fill=WHITE)
        d.text((ox, oy+(y0+h/2)*2), label, font=f, fill=NAVY, anchor='mm')
    spr = sprite(800, 300, lambda im, d, ox, oy: fn_(im, d, ox+800, oy+300), pad=0)
    return spr[0], spr[1]-400, spr[2]-150

@functools.lru_cache(None)
def review_card(state):
    """Google review summary card. state 0 = no new reviews."""
    w, h = 640, 250
    def fn_(im, d, ox, oy):
        soft_shadow(im, (ox, oy, ox+w*2, oy+h*2), 60, 24, 120, (0, 16))
        d.rounded_rectangle((ox, oy, ox+w*2, oy+h*2), 60, fill=WHITE)
        gf = INT('Bold', 34); x = ox+50
        for ch, c in zip('Google', [(66, 133, 244), (234, 67, 53), (251, 188, 5), (66, 133, 244), (52, 168, 83), (234, 67, 53)]):
            d.text((x, oy+76), ch, font=gf, fill=c, anchor='lm'); x += tl(d, ch, gf)
        d.text((x+16, oy+76), 'Reviews', font=INT('Medium', 34), fill=(90, 100, 110), anchor='lm')
        for k in range(5): star(d, ox+90+k*96, oy+230, 40, (214, 218, 222))
        d.text((ox+w*2-50, oy+230), 'नवीन: 0', font=MUK('800', 40), fill=NAVY, anchor='rm')
        d.text((ox+50, oy+380), 'आज 40 कस्टमर्स, रिव्ह्यू एकही नाही', font=MUK('600', 28), fill=(110, 118, 126), anchor='lm')
    return sprite(w, h, fn_, pad=60)

@functools.lru_cache(None)
def rows_card(n_shown):
    w, h = 640, 300
    rows = ['फेक रिव्ह्यूज', 'स्पॅम']
    def fn_(im, d, ox, oy):
        soft_shadow(im, (ox, oy, ox+w*2, oy+h*2), 60, 24, 120, (0, 16))
        d.rounded_rectangle((ox, oy, ox+w*2, oy+h*2), 60, fill=WHITE)
        for i, r_ in enumerate(rows[:n_shown]):
            y = oy+(80+i*140)*2
            d.text((ox+70*2, y), r_, font=MUK('800', 48), fill=NAVY, anchor='lm')
            cx = ox+(w-90)*2; d.ellipse((cx-56, y-56, cx+56, y+56), fill=RED)
            for s1 in (-1, 1): d.line([(cx-24, y-s1*24), (cx+24, y+s1*24)], fill=WHITE, width=14)
            if i == 0: d.line([(ox+60, oy+150*2), (ox+(w-30)*2, oy+150*2)], fill=(232, 234, 236), width=4)
    return sprite(w, h, fn_, pad=60)

@functools.lru_cache(None)
def shield(r=150):
    def fn_(im, d, ox, oy):
        pts = [(0, -1.1), (0.92, -0.72), (0.84, 0.25), (0, 1.12), (-0.84, 0.25), (-0.92, -0.72)]
        P = [(ox+x*r*2, oy+y*r*2) for x, y in pts]
        sh = Image.new('RGBA', im.size, (0, 0, 0, 0)); ImageDraw.Draw(sh).polygon([(x, y+24) for x, y in P], fill=(0, 0, 0, 120))
        im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(22))); d.polygon(P, fill=GREEN)
        d.polygon([(ox+x*r*2*0.8, oy+y*r*2*0.8) for x, y in pts], fill=(44, 200, 100))
        d.line([(ox-r*0.75, oy+r*0.05), (ox-r*0.15, oy+r*0.62), (ox+r*0.85, oy-r*0.6)], fill=WHITE, width=int(r*0.34), joint='curve')
    spr = sprite(500, 500, lambda im, d, ox, oy: fn_(im, d, ox+500, oy+500), pad=0)
    return spr[0], spr[1]-250, spr[2]-250

@functools.lru_cache(None)
def comment_pill(word='KLINO', dark=False):
    """White pill 'Comment [KLINO]' like the reference's 'Comment CARD'."""
    f1 = INT('SemiBold', 44); f2 = INT('Bold', 40)
    def fn_(im, d, ox, oy):
        w1 = tl(d, 'Comment', f1)/2; w2 = tl(d, word, f2)/2; cw = w1+w2+40+36+24; ch = 96; x0 = -cw/2; y0 = -ch/2
        soft_shadow(im, (ox+x0*2, oy+y0*2, ox+(x0+cw)*2, oy+(y0+ch)*2), 96, 14, 120, (0, 10))
        d.rounded_rectangle((ox+x0*2, oy+y0*2, ox+(x0+cw)*2, oy+(y0+ch)*2), 96, fill=DARK if dark else WHITE)
        d.text((ox+(x0+36)*2, oy), 'Comment', font=f1, fill=WHITE if dark else NAVY, anchor='lm')
        bx = x0+36+w1+16; d.rounded_rectangle((ox+bx*2, oy-34*2, ox+(bx+w2+36)*2, oy+34*2), 68, fill=GREEN)
        d.text((ox+(bx+18)*2, oy+2), word, font=f2, fill=WHITE, anchor='lm')
    spr = sprite(900, 300, lambda im, d, ox, oy: fn_(im, d, ox+900, oy+300), pad=0)
    return spr[0], spr[1]-450, spr[2]-150

@functools.lru_cache(None)
def text_spr(txt, w='600', size=34, col=(255, 255, 255), italic=False):
    f = MUK(w, size) if any('\u0900' <= c <= '\u097f' for c in txt) else INT({'500': 'Medium', '600': 'SemiBold', '700': 'Bold', '800': 'Black'}[w], size)
    def fn_(im, d, ox, oy): d.text((ox, oy), txt, font=f, fill=col, anchor='mm')
    spr = sprite(1080, 200, lambda im, d, ox, oy: fn_(im, d, ox+1080, oy+200), pad=0)
    return spr[0], spr[1]-540, spr[2]-100

@functools.lru_cache(None)
def logo_spr(size=150):
    lg = Image.open(K.LOGO).convert('RGBA').resize((size, size), Image.LANCZOS)
    m = Image.new('L', (size, size), 0); ImageDraw.Draw(m).ellipse((0, 0, size-1, size-1), fill=255); lg.putalpha(m)
    return lg, -size//2, -size//2

@functools.lru_cache(None)
def watermark():
    """Small Klino lockup for the top-left corner: logo + wordmark on a soft white pill."""
    lg = Image.open(K.LOGO).convert('RGBA').resize((96, 96), Image.LANCZOS)
    m = Image.new('L', (96, 96), 0); ImageDraw.Draw(m).ellipse((0, 0, 95, 95), fill=255); lg.putalpha(m)
    f = INT('Bold', 30)
    def fn_(im, d, ox, oy):
        w = tl(d, 'Klino', f)/2; cw = 48+10+w+26; x0, y0, h = 44, 78, 64
        soft_shadow(im, (ox+x0*2, oy+y0*2, ox+(x0+cw)*2, oy+(y0+h)*2), 64, 10, 70, (0, 5))
        d.rounded_rectangle((ox+x0*2, oy+y0*2, ox+(x0+cw)*2, oy+(y0+h)*2), 64, fill=(255, 255, 255, 235))
        im.alpha_composite(lg, (ox+(x0+8)*2, oy+(y0+8)*2))
        d.text((ox+(x0+8+48+12)*2, oy+(y0+h/2+1)*2), 'Klino', font=f, fill=NAVY, anchor='lm')
    return sprite(400, 200, fn_, pad=0)
