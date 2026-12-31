"""linear EXR -> finished picture: gentle bloom, AgX, natural rich colour, fine sharpening.  python3 grade_hd.py <shot> <exr_dir> <out.mp4>"""
import sys, os, json, subprocess, numpy as np, cv2, OpenImageIO as oiio, PyOpenColorIO as ocio
H = os.path.dirname(os.path.abspath(__file__)); cv2.setNumThreads(2)
def _cfg():
    import importlib.util, glob; d = importlib.util.find_spec('bpy').origin
    while d != '/':
        d = os.path.dirname(d); h = glob.glob(d+'/datafiles/colormanagement/config.ocio')+glob.glob(d+'/[0-9]*/datafiles/colormanagement/config.ocio')
        if h: return h[0]
def _cpu(): cfg = ocio.Config.CreateFromFile(_cfg()); p = ocio.LegacyViewingPipeline(); p.setDisplayViewTransform(ocio.DisplayViewTransform(src='Linear Rec.709', display='sRGB', view='AgX')); p.setLooksOverrideEnabled(True); p.setLooksOverride('AgX - Base Contrast'); return p.getProcessor(cfg).getDefaultCPUProcessor()
CPU = _cpu(); TW, TH = 1080, 1920; EXPO = dict(s11=.15, s36=-.05)
R = np.random.default_rng(1); _G = {}
st = lambda e0, e1, v: (lambda t: t*t*(3-2*t))(np.clip((v-e0)/(e1-e0), 0, 1))
def grade(c, shot='', k=0, size=None, grain=.007):
    c = np.maximum(np.nan_to_num(c.astype(np.float32)), 0)*2**(.42+EXPO.get(shot, 0)); h, w = c.shape[:2]; q = w/720
    s = cv2.resize(np.clip(c-1.3, 0, 10), (w//2, h//2), interpolation=cv2.INTER_AREA); b = sum(cv2.GaussianBlur(s, (0,0), g*q)*a for g, a in ((2, .08), (8, .05), (26, .03))); c = c+cv2.resize(b, (w, h))
    l = (c@np.array([.2126,.7152,.0722], np.float32))[...,None]; c = np.maximum(l+(c-l)*1.06, 0).astype(np.float32); o = np.ascontiguousarray(c); CPU.applyRGB(o); o = np.clip(o, 0, 1)
    if size: o = cv2.resize(o, size, interpolation=cv2.INTER_LANCZOS4)
    h, w = o.shape[:2]; r = w/1080; sh = o-cv2.GaussianBlur(o, (0,0), max(.6, 1.15*r)); o = o+np.clip(sh, -.07, .07)*(.62 if size and size[0] > c.shape[1] else .35)+(o-cv2.GaussianBlur(o, (0,0), 22*r))*.08
    M = o.max(-1, keepdims=True); m = o.min(-1, keepdims=True); wm = st(.60,.90,M)*st(.10,.32,M-m)*(o[...,:1] >= o[...,2:3]+.05); hu = np.clip((o[...,1:2]-o[...,2:3])/(M-m+1e-4), 0, 1); o = M-(M-o)*(1+.34*wm); o[...,1:2] += .07*wm*np.clip(1-abs(hu-.55)/.45, 0, 1)
    if (w,h) not in _G: _G[w,h] = [cv2.GaussianBlur(R.normal(0,1,(h,w)).astype(np.float32), (0,0), .6)[...,None] for _ in range(6)]
    o = np.clip(o, 0, 1); o = o+.16*(o*o*(3-2*o)-o); o = o**.95; return np.clip(o+_G[w,h][k % 6]*grain*(1.1-o.mean(-1, keepdims=True)), 0, 1)
def read(f): i = oiio.ImageInput.open(f); s = i.spec(); x = i.read_image(0, 0, 0, 3, oiio.FLOAT).reshape(s.height, s.width, 3); i.close(); return x
if __name__ == '__main__' and sys.argv[1] == 'one': cv2.imwrite(sys.argv[3], (grade(read(sys.argv[2]), sys.argv[4] if len(sys.argv) > 4 else '', 0, (TW,TH))[...,::-1]*255+.5).astype(np.uint8), [1, 92])
elif __name__ == '__main__':
    shot, d, out = sys.argv[1:4]; a, b = json.load(open(H+'/../../shots.json' if os.path.exists(H+'/../../shots.json') else H+'/../shots.json'))['cuts'][shot]; n = round(b*30)-round(a*30)
    ff = subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{TW}x{TH}','-r','30','-i','-','-c:v','libx264','-crf','8','-preset','fast','-pix_fmt','yuv420p',out], stdin=subprocess.PIPE)
    for i in range(n): ff.stdin.write((grade(read(f'{d}/{shot}_{i+1:04d}.exr'), shot, i, (TW,TH))*255+.5).astype(np.uint8).tobytes())
    ff.stdin.close(); assert ff.wait() == 0; print(shot, n, 'frames ->', out)
