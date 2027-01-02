"""final check of a finished reel: python3 kit/check.py reels/<name> <sheet-prefix>
Prints PASS/FAIL for size, length, sound level, decode, cover and caption; writes sheets with one frame per subtitle
(look at every one: subtitle on a 3D sign? wrong side of the road? smears?)."""
import json, os, re, subprocess as sp, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
from PIL import Image
R = sys.argv[1].rstrip('/'); P = sys.argv[2]; n = os.path.basename(R); V = f'{R}/out/{n}.mp4'; bad = 0
def ok(name, good, note=''):
    global bad; bad += not good; print('PASS' if good else 'FAIL', name, note)
run = lambda *a: sp.run(a, capture_output=True, text=True)
ok('video exists', os.path.exists(V), V)
if bad: sys.exit(1)
i = json.loads(run('ffprobe', '-v', 'error', '-show_streams', '-show_format', '-of', 'json', V).stdout); v = next(s for s in i['streams'] if s['codec_type'] == 'video')
dur = float(i['format']['duration']); want = json.load(open(R+'/blender/shots.json'))['dur']; mb = os.path.getsize(V)/1e6
ok('1080x1920 30 fps', (v['width'], v['height'], v['r_frame_rate']) == (1080, 1920, '30/1')); ok('length', abs(dur-want) < .1, f'{dur:.2f} s, planned {want:.2f}'); ok('under 100 MB (GitHub limit)', mb < 99, f'{mb:.0f} MB')
X = ThreadPoolExecutor(4); dec = X.submit(run, 'ffmpeg', '-v', 'error', '-i', V, '-f', 'null', '-')      # full decode runs beside the rest
d = run('ffmpeg', '-hide_banner', '-nostats', '-i', V, '-vn', '-af', 'ebur128=peak=true', '-f', 'null', '-').stderr
I = float(re.findall(r'I:\s+(-?[\d.]+) LUFS', d)[-1]); pk = float(re.findall(r'Peak:\s+(-?[\d.]+)', d)[-1]); ok('loudness -14 LUFS', abs(I+14) < 1, f'{I} LUFS'); ok('peak', pk <= -1, f'{pk} dBFS')
c = f'{R}/out/{n}_cover.jpg'; ok('cover 1080x1920', os.path.exists(c) and Image.open(c).size == (1080, 1920))
t = open(R+'/caption.txt').read() if os.path.exists(R+'/caption.txt') else ''; body = re.sub(r'#\S+', '', t).strip(); h = len(re.findall(r'#\S+', t)); L = [l for l in body.split('\n') if l.strip()]
ok('caption short', 0 < len(L) <= 4 and len(body) <= 260 and 3 <= h <= 5, f'{len(L)} lines, {len(body)} characters, {h} hashtags')
C = json.load(open(R+'/captions.json')); T = [(c['a']+c.get('b', c.get('e')))/2 if isinstance(c, dict) else (c[0]+c[1])/2 for c in C]
with tempfile.TemporaryDirectory() as q:
    def grab(k): f = f'{q}/{k}.png'; run('ffmpeg', '-v', 'error', '-threads', '1', '-ss', f'{T[k]:.3f}', '-i', V, '-frames:v', '1', '-vf', 'scale=300:-1', f); return Image.open(f).convert('RGB')
    F = list(X.map(grab, range(len(T))))
    for s in range(0, len(F), 24):
        g = F[s:s+24]; S = Image.new('RGB', (8*304, ((len(g)-1)//8+1)*537)); [S.paste(m, (j % 8*304, j//8*537)) for j, m in enumerate(g)]; o = f'{P}{s//24+1}.jpg'; S.save(o, quality=88); print('look at', o)
r = dec.result(); ok('decodes cleanly', r.returncode == 0 and not r.stderr.strip()); sys.exit(bad > 0)
