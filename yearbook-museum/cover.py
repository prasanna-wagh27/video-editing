"""cover from a finished frame of the doors: cover.py <frame.png> <out.jpg>"""
import sys, os, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter
H = os.path.dirname(os.path.abspath(__file__)); im = Image.open(sys.argv[1]).convert('RGB'); a = np.asarray(im, np.float32); y = np.arange(1920)[:, None, None]
a *= 1-.62*np.clip((y-1180)/260, 0, 1); im = Image.fromarray(a.astype(np.uint8)); T = Image.new('L', im.size, 0); d = ImageDraw.Draw(T)
for t, f, s, yy in (('The Museum', 'GreatVibes', 210, 1320), ('of Us', 'GreatVibes', 210, 1500), ('OUR YEAR  ·  2026', 'Cormorant-600', 60, 1632)): d.text((540, yy), t, 255, ImageFont.truetype(f'{H}/fonts/{f}.ttf', s), anchor='mm')
sh = T.filter(ImageFilter.GaussianBlur(18)).point(lambda v: min(255, int(v*1.4))); im.paste((20, 6, 4), (0, 0), sh.point(lambda v: int(v*.8))); im.paste((255, 226, 160), (0, 0), T); im.save(sys.argv[2], quality=94); print(T.getbbox())
