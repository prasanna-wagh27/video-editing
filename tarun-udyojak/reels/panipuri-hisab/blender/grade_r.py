"""grade for this reel: same pipeline as jcb-hisab/blender/grade.py, with a richer and more contrasty finish. usage as there"""
import os, sys, cv2, numpy as np
H = os.path.dirname(os.path.abspath(__file__)); os.environ.setdefault('SHOTS', H+'/shots.json'); sys.path.insert(0, H+'/../../jcb-hisab/blender')
import grade as G, OpenImageIO as oiio
_rain = G.rain; LEAD = {'s28': 36}
G.rain = lambda im, f, amt: _rain(im, f, amt*min(1, max(0, (f-LEAD.get('cur', 0))/12)))
_f = G.finish
def rd(p):
    i = oiio.ImageInput.open(p); s = i.spec(); a = i.read_image(0, 0, 0, 3, oiio.FLOAT).reshape(s.height, s.width, 3); i.close(); return a
def finish(c, shot, f):
    LEAD['cur'] = LEAD.get(shot, 0) if shot != 'cur' else 0
    o = _f(c, shot, f).astype(np.float32)/255; l = (o*[.3,.6,.1]).sum(-1, keepdims=True).astype(np.float32); o = l+(o-l)*1.15                       # colour
    k = .42; o = np.clip(o, 0, 1); o = o*(1-k)+k*(o*o*(3-2*o)); o = o*np.array([1.012, 1.0, .985], np.float32); return (np.clip(o, 0, 1)*255+.5).astype(np.uint8)
G.finish = finish
if __name__ == '__main__': G.main()
