"""frames of finished clips with their subtitles: clipsheet.py <work> <ov> <out.jpg> <cols> <n per shot> shots..."""
import sys, json, os, cv2; from PIL import Image, ImageDraw
H = os.path.dirname(os.path.abspath(__file__)); C = json.load(open(H+'/blender/shots.json'))['cuts']; wk, ov, out, k, n = sys.argv[1:6]; k, n = int(k), int(n); T = []
for s in sys.argv[6:]:
    c = cv2.VideoCapture(f'{wk}/clips/{s}.mp4'); N = int(c.get(7)); f0 = round(C[s][0]*30)
    for i in range(n):
        f = min(N-1, int(N*(i+.5)/n)); c.set(1, f); im = Image.fromarray(c.read()[1][..., ::-1]).convert('RGBA'); im.alpha_composite(Image.open(f'{ov}/f_{f0+f:05d}.png').convert('RGBA')); im = im.convert('RGB').resize((270, 480), Image.LANCZOS); ImageDraw.Draw(im).text((4, 2), f'{s} {f}/{N}', fill='#fff'); T.append(im)
o = Image.new('RGB', (270*k, 480*-(-len(T)//k))); [o.paste(t, (i % k*270, i//k*480)) for i, t in enumerate(T)]; o.save(out, quality=90)
