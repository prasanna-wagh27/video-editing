"""finished clips with their subtitles: 3 moments of each. usage: clipsheet.py <work_dir> <out.jpg> s01 s02 ..."""
import sys, json, os, subprocess; from PIL import Image
W, out, L = sys.argv[1], sys.argv[2], sys.argv[3:]; C = json.load(open(os.path.dirname(os.path.abspath(__file__))+'/shots.json'))['cuts']; T = []
for s in L:
    a, b = [round(t*30) for t in C[s][:2]]; n = b-a
    for u in (.08, .5, .93):
        k = int(n*u); r = subprocess.run(['ffmpeg','-v','error','-i',f'{W}/clips/{s}.mp4','-vf',f'select=eq(n\\,{k})','-frames:v','1','-f','image2pipe','-c:v','png','-'], capture_output=True).stdout
        import io; im = Image.open(io.BytesIO(r)).convert('RGBA'); p = [q for q in (f'{W}/ov/f_{a+k:05d}.png',) if os.path.exists(q)]
        if p: im.alpha_composite(Image.open(p[0]).convert('RGBA').resize(im.size))
        T.append(im.convert('RGB').resize((270, 480)))
c = 9; sh = Image.new('RGB', (270*c, 480*-(-len(T)//c))); [sh.paste(t, (i % c*270, i//c*480)) for i, t in enumerate(T)]; sh.save(out, quality=88)
