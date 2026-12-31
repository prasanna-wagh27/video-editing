"""check stills with subtitles on top: compose.py <3d stills dir> <fracs> <overlay dir> <out.jpg> <cols> shots..."""
import sys, json, os, glob; from PIL import Image, ImageDraw
H = os.path.dirname(os.path.abspath(__file__)); C = json.load(open(H+'/blender/shots.json'))['cuts']; d, fr, ov, out, k = sys.argv[1:6]; fr = [float(x) for x in fr.split(',')]; k = int(k)
if out == 'times': print(','.join('%.3f' % (round((C[s][0]+(C[s][1]-C[s][0])*u)*30)/30) for s in sys.argv[6:] for u in fr)); sys.exit()
L = [(s, i, u) for s in sys.argv[6:] for i, u in enumerate(fr)]; w, h = 270, 480; im = Image.new('RGB', (w*k, h*-(-len(L)//k)))
for n, (s, i, u) in enumerate(L):
    f = round((C[s][0]+(C[s][1]-C[s][0])*u)*30); b = Image.open(f'{d}/{s}_{i}.png').convert('RGBA').resize((w, h)); b.alpha_composite(Image.open(f'{ov}/f_{f:05d}.png').convert('RGBA').resize((w, h), Image.LANCZOS)); im.paste(b.convert('RGB'), (n % k*w, n//k*h)); ImageDraw.Draw(im).text((n % k*w+4, n//k*h+2), s, fill='#fff')
im.save(out, quality=90)
