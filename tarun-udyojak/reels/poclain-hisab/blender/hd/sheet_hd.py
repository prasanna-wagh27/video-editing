"""quick view of EXR stills: python3 sheet_hd.py <out.jpg> <cols> <tile_w> <exr...> (AgX-like view, subtitles from OV=<overlay dir> if set)"""
import sys, os, json, re, numpy as np, OpenImageIO as oiio; from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from grade_hd import grade
out, c, tw = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); T = []
for f in sys.argv[4:]:
    if not os.path.exists(f): T.append(Image.new('RGB', (tw, tw*16//9), (60,0,0))); continue
    a = oiio.ImageBuf(f).get_pixels(oiio.FLOAT)[:,:,:3]; im = Image.fromarray((grade(a, os.path.basename(f)[:3])*255+.5).astype('uint8')).resize((tw, tw*16//9), Image.LANCZOS); T.append(im)
h = tw*16//9; s = Image.new('RGB', (tw*c, h*-(-len(T)//c)))
for i, (t, f) in enumerate(zip(T, sys.argv[4:])): ImageDraw.Draw(t).text((5,5), os.path.basename(f)[:-4], fill=(255,40,40)); s.paste(t, (i%c*tw, i//c*h))
s.save(out, quality=90)
