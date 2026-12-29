"""voice + ducked music + recorded beds + synthesized effects on the word/cut times -> public/mix.wav (-14 LUFS)"""
import os, sys, subprocess, numpy as np
from scipy import signal
D = os.path.dirname(os.path.abspath(__file__)); TU = D+'/../../../tarun-udyojak/reels'; sys.path.insert(0, D+'/../../scripts'); sys.path.insert(0, D)
import sfx_mix as X
from timing import tm, cuts, END, VOE
SR = 48000; N = round(END*SR); db = lambda g: 10**(g/20); rg = np.random.default_rng(5); c = lambda k: cuts['s%02d' % k][0]; e_ = lambda k: cuts['s%02d' % k][1]
def load(p, ch=2): return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-f', 'f32le', '-ac', str(ch), '-ar', str(SR), '-'], capture_output=True, check=True).stdout, np.float32).reshape(-1, ch).astype(np.float64)
rms = lambda x: np.sqrt(np.mean(x**2))+1e-9; flt = lambda x, f, k: signal.sosfiltfilt(signal.butter(2, f, k, fs=SR, output='sos'), x, axis=0); st = lambda y: np.repeat(y[:, None], 2, 1)
v = load(D+'/public/vo.wav', 1); vo = np.zeros((N, 2)); vo[:min(N, len(v))] = v[:N]; ref = rms(v[np.abs(v) > .02]); bed = np.zeros((N, 2)); hit = np.zeros((N, 2)); T = np.arange(N)/SR
def put(x, a, b, g, off=0, fi=.1, fo=.15, shape=None):
    y = x[int(off*SR):int(off*SR)+int((b-a)*SR)].copy(); n = len(y); y *= ref/rms(y)*db(g); q = np.minimum(1, np.arange(n)/(fi*SR))*np.minimum(1, (n-np.arange(n))/(fo*SR))
    if shape: q *= np.interp(np.arange(n)/n, *shape)
    i = int(a*SR); y = y[:N-i]; bed[i:i+len(y)] += y*q[:len(y), None]
noise = lambda d: rg.normal(size=int(d*SR))
def grains(d, n, f, tau=(.002, .009), amp=2):
    y = np.zeros(int(d*SR)+12000)
    for _ in range(n): m = int(rg.uniform(*tau)*SR*6); i = int(rg.uniform(0, d*SR)); y[i:i+m] += rg.normal(size=m)*np.exp(-np.arange(m)/(m/6))*rg.uniform(.15, 1)**amp
    return st(flt(y[:int(d*SR)], f, 'band'))
def jet(d): t = np.arange(int(d*SR))/SR; w = noise(d); return st(flt(w, [60, 420], 'band')*1.6+flt(w, [600, 3500], 'band')*.55+.02*np.sin(2*np.pi*(1900*t-120*t*t/d)))
rocks = lambda d: grains(d, int(70*d), [120, 2600], (.006, .035))*1.5+grains(d, int(300*d), [900, 7000], (.002, .008))*.6
water = lambda d: grains(d, int(230*d), [500, 3800], (.004, .016))+st(flt(noise(d), [400, 2400], 'band'))*.02
def drips(d, n):
    y = np.zeros(int(d*SR)+8000)
    for _ in range(n): t = np.arange(int(.07*SR))/SR; f = rg.uniform(500, 1500); i = int(rg.uniform(0, d*SR)); y[i:i+len(t)] += np.sin(2*np.pi*(f*t+f*4*t*t))*np.exp(-t/.015)*rg.uniform(.3, 1)
    return st(y[:int(d*SR)])
sea = lambda d: st(flt(noise(d), [150, 900], 'band'))*(1+.5*np.sin(np.arange(int(d*SR))/SR*2*np.pi*.35))[:, None]
eng, rain = load(TU+'/jcb-hisab/audio/engine.mp3'), load(TU+'/jcb-hisab/audio/rain.mp3'); eng, rain = np.concatenate([eng]*3), np.concatenate([rain]*3)
put(jet(2.2), 0, 2.2, -9, fi=.02, fo=1.2); put(rocks(2.0), .5, 2.5, -8, fo=.9); put(sea(e_(3)-c(3)), c(3), e_(3), -20); put(jet(e_(3)-c(3)+.2), c(3), e_(3)+.2, -13, shape=([0, 1], [.3, 1])); t = tm(2,'काही'); put(water(1.8), t, t+1.8, -10, fo=.8); put(sea(e_(7)-c(5)), c(5), e_(7), -21); put(water(e_(6)-c(6)+.2), c(6), e_(6)+.2, -13)
put(jet(e_(8)-c(8)), c(8), e_(8), -14, shape=([0, 1], [.4, 1])); put(sea(e_(13)-c(10)), c(10), e_(13), -22); put(jet(e_(12)-c(12)), c(12), e_(12), -12, shape=([0, .5, 1], [.8, 1, .3])); put(water(e_(13)-c(13)), c(13), e_(13), -15); put(rain, c(14), e_(14), -11, 3, .15, .3); put(eng, c(15), e_(15), -11, 2); put(water(2.6), tm(9,'थेट'), e_(16), -11)
b = tm(10,'ब्लास्टिंग')-.12; put(rocks(3.0), b+.1, b+2.6, -6, fo=1.4); put(rocks(3.4), tm(10,'डोंगर')-.35, e_(18)-.3, -10); put(eng, c(19), e_(20), -14, 6); put(rocks(3.0), c(20), c(20)+3, -8, fo=1); put(jet(e_(22)-c(21)), c(21), e_(22)-.8, -7, fo=.6, shape=([0, .7, 1], [.15, 1, .5])); s = c(22)+.42; put(rocks(1.6), s, s+1.6, -9, fo=.8); put(water(1.6), s+.1, s+1.7, -11, fo=.6)
put(drips(3.2, 9), c(23), e_(23), -20); s = tm(14,'वजन')-.05; put(water(e_(24)-s), s, e_(24), -7, fi=.02); put(eng, c(26), e_(27), -16, 9); a, b2 = tm(16,'त्यावर')-.1, tm(16,'टाकलं')+.2; put(rocks(b2-a), a, b2, -7); put(water(e_(28)-c(28)), c(28)+.15, e_(28), -9); put(water(e_(29)-c(29)), c(29), e_(29), -9); put(drips(2.8, 40), c(29), e_(29), -14); put(sea(e_(31)-c(31)), c(31), e_(31), -18)
put(jet(e_(32)-c(32)), c(32), e_(32), -10, shape=([0, .45, 1], [.3, 1, .3])); put(rocks(2.0), c(33), c(33)+2, -8, fo=.8); put(rocks(1.7), tm(20,'कट')-.05, tm(20,'कट')+1.6, -10); put(jet(e_(36)-c(36)+.8), c(36), e_(36)+.8, -5, fo=.9, shape=([0, .55, .85, 1], [.15, .8, 1.2, .4])); put(jet(4), c(40), c(40)+4, -14, fo=2.5, shape=([0, 1], [1, .2]))
# music: evened, ducked, dead stop before "the real game"
g0 = c(19); g1 = min(g0+1.75, c(20)); m = load(TU+'/prasanna-bus/audio/music.mp3'); q = np.zeros((N, 2)); i = int(g1*SR); q[:i] = m[:i]; r = m[int(18*SR):int(18*SR)+N-i]; q[i:i+len(r)] = r; m = q
en = np.sqrt(np.maximum(signal.sosfiltfilt(signal.butter(1, .25, 'low', fs=SR, output='sos'), (m**2).mean(1)), 1e-8)); m *= np.clip(.05/en, .3, 3)[:, None]; m *= ref/rms(m)*db(-17); sp = signal.sosfiltfilt(signal.butter(1, 2.5, 'low', fs=SR, output='sos'), np.abs(vo[:, 0])); duck = np.clip(sp/(ref*.45), 0, 1); m *= (1-.35*duck)[:, None]
m *= np.interp(T, [g0-.1, g0, g1-.03, g1+.05], [1, .03, .03, 1.15])[:, None]; m *= np.interp(T, [VOE-.1, VOE+.3], [1, 1.7])[:, None]*np.minimum(1, (N-np.arange(N))/(1.3*SR))[:, None]
C = [(c(k)-.10, 'whoosh' if k in (3,5,8,10,15,17,20,25,28,31,34,36,38,39) else 'swish', -9) for k in (5, 8, 15, 20, 28, 36)]   # only where the story moves on
def ev(n, g, *ts): C.extend((t, n, g) for t in ts)
ev('riser', -8, .0); ev('boom', -1, .62, b, b+.12, b+.36, c(22)+.42, tm(16,'प्रचंड'), c(19)); ev('boom', -4, tm(10,'डोंगर')-.3, tm(10,'कापून'), tm(10,'१०'), VOE+.12, c(35)); ev('pop_lo', -5, c(2)+.02, tm(3,'९०')+.4, c(6)+.05, tm(3,'खाडीची')-.05, tm(9,'नवा'), tm(9,'९०'), tm(11,'खरा')-.05, tm(12,'सपाट')-.1, tm(14,'ओल्या'), tm(14,'स्पंजसारखा'), tm(17,'पाणी'), tm(18,'सुरक्षित'), tm(21,'डिसेंबर'), c(37)+.15, tm(22,'पुढच्या'), tm(22,'नवी'), c(40)+.3)
q8 = tm(4,'मधोमध')+.2; ev('thud', -4, q8, q8+.08, q8+.16); ev('error', -9, tm(4,'शक्य')); ev('thud', -2, tm(4,'नवी')+.3, tm(5,'जागा')-.05); ev('pop', -3, tm(5,'तीन')-.05, tm(5,'अडथळे'), tm(5,'एकाच')); ev('ding', -9, tm(5,'जागा')+.1, tm(20,'त्याचाच')); ev('error', -8, tm(12,'काय')); ev('stamp', -2, c(22)+1.0, tm(18,'घट्ट')-.05, tm(20,'कट')-.05, tm(20,'कट')+.27); ev('stamp', 0, tm(14,'वजन')+.02)
ev('thud', -4, *[tm(15,'भन्नाट')+.32+i*.13 for i in range(7)]); ev('sparkle', -10, tm(15,'व्हर्टिकल'), tm(20,'टेराफॉर्मिंग'), tm(21,'उडालं'), VOE+.27); ev('stamp', -3, *[x+.1 for x in (tm(16,'आधी')+.02, tm(16,'हजारो')-.15, tm(16,'ड्रेन')-.12, tm(16,'पाईप्स')-.05, tm(16,'खोलवर')+.02, tm(16,'ठोकले')-.12, tm(16,'ठोकले')+.18)]); ev('tick', -8, *[c(40)+.95+i*.1 for i in range(11)]); ev('riser', -9, c(33)-.1, tm(21,'पहिलं')-1.1)
# owner: effects were too loud and disturbing. No buzzers or risers, everything soft and well under the voice and music
SOFT = dict(whoosh=-7, swish=-8, boom=-11, thud=-11, stamp=-12, pop=-9, pop_lo=-9, ding=-10, sparkle=-8, tick=-8); C = [(t, n, g+SOFT[n]) for t, n, g in C if n in SOFT]
base = ref/rms(X.whoosh())*db(-14); r3 = np.random.default_rng(3)
for t, n, g in C: i = max(0, int(t*SR)); x = X.LIB[n]()[:N-i]*base*db(g+3); p = r3.uniform(-.25, .25); hit[i:i+len(x)] += x[:, None]*[1-max(0, p), 1+min(0, p)]
bed = flt(bed, 3800, 'low')*db(-9); hit = flt(hit, 6500, 'low'); fx = bed+hit
lv = np.sqrt(np.maximum(signal.sosfiltfilt(signal.butter(1, 5, 'low', fs=SR, output='sos'), (fx**2).mean(1)), 1e-12)); lim = np.minimum(1, ref*db(-17)/lv)[:, None]; bed *= lim*(1-.45*duck)[:, None]; hit *= lim*(1-.35*duck)[:, None]   # never closer than 17 dB to the voice
mix = vo+bed+hit+m; k = lambda x, a, z: 20*np.log10(rms(x[int(a*SR):int(z*SR)])/ref)
for n, x in (('vo', vo), ('bed', bed), ('hit', hit), ('music', m)): print(n, round(20*np.log10(rms(x)/ref), 1), 'dB vs speech')
print('effects loudest 0.25 s:', sorted(((round(float(k(bed+hit, t, t+.25)), 1), float(t)) for t in np.arange(0, END-.3, .25)), reverse=True)[:5])
print('non-voice loudest 0.25 s:', sorted(((round(float(k(bed+hit+m, t, t+.25)), 1), float(t)) for t in np.arange(0, END-.3, .25)), reverse=True)[:10])
X.write(D+'/public/r.wav', mix*.5); subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', D+'/public/r.wav', '-af', 'volume=6dB,loudnorm=I=-14:TP=-1.5:LRA=7:linear=false,alimiter=limit=0.84:level=0', '-ar', '48000', D+'/public/mix.wav'], check=True); os.remove(D+'/public/r.wav')
