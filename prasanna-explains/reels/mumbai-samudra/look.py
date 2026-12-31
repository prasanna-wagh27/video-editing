"""look frame = render + chips, faint watermark and subtitle in the reel's own font. look.py in.png out.jpg wm(l|r) word|*key*|word"""
import sys, os; from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
FD = os.path.dirname(os.path.abspath(__file__))+'/../../kit/fonts/'; F = lambda s, w=700: ImageFont.truetype(f'{FD}Anek-{w}.ttf', s, layout_engine=ImageFont.Layout.RAQM)
import numpy as np
a = np.asarray(Image.open(sys.argv[1]).convert('RGB')).astype(np.float32); hi = np.clip(a-205, 0, 50)*(a.max(2, keepdims=True)-a.min(2, keepdims=True) > 28)*5.1      # glow around coloured lamps only
gl = sum(np.asarray(Image.fromarray(np.clip(hi, 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(r))).astype(np.float32)*w for r, w in ((5,.30),(18,.34),(50,.22)))*float(os.environ.get('GLOW', 1)); im = Image.fromarray(np.clip(255-(255-a)*(255-gl)/255, 0, 255).astype(np.uint8))
im = ImageEnhance.Contrast(ImageEnhance.Color(im).enhance(1.16)).enhance(1.10).filter(ImageFilter.UnsharpMask(1.6, 55, 2)).convert('RGBA'); o = Image.new('RGBA', im.size); d = ImageDraw.Draw(o)
def chip(parts, right=None, left=None, y=128, h=58, s=31, pad=26, cx=None, r=29, a=204):
    f = F(s); w = sum(f.getlength(t) for t, _ in parts)+2*pad; x = left if left is not None else im.width-right-w if right is not None else cx-w/2; d.rounded_rectangle((x, y, x+w, y+h), r, fill=(10,12,18,a)); x += pad
    for t, c in parts: d.text((x, y+h*.56), t, font=f, fill=c, anchor='lm'); x += f.getlength(t)
chip([('भूगोल','#ffb21a'),('  |  ',(255,255,255,110)),('मुंबई आणि समुद्र','#fff')], left=64); chip([('Prasanna Explains','#fff')], right=64)
d.text((64 if sys.argv[3] == 'l' else im.width-64, 1287), 'Prasanna Explains', font=F(40, 800), fill=(255,255,255,112), anchor='lm' if sys.argv[3] == 'l' else 'rm')
chip([(t.strip('*'), '#ffb21a' if t[0] == '*' else '#fff') for t in sys.argv[4].split('|')], cx=im.width/2, y=int(os.environ.get('Y', 1400)), h=87, s=58, pad=30, r=22, a=178)
im.alpha_composite(o); im.convert('RGB').save(sys.argv[2], quality=93)
