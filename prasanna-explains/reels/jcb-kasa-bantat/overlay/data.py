"""one caption at a time: subtitles with coloured key words; the concept name replaces the subtitle while it is on screen -> data.js"""
import json, os, sys
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H+'/..')
from timing import tm, cuts, cap, END
Q = 'यालाच म्हणतात'
K = [(tm(3,'यालाच')-.05, cuts['s11'][1]-.03, [[Q, 'e am'], ['Hydraulic', 'am', .75], ['Cylinders', '', 1.25]]),
     (tm(7,'यांना')-.05, cuts['s24'][1]-.03, [['यांना म्हणतात', 'e am'], ['Stabilizer', 'am', .72], ['Legs', '', 1.35]]),
     (tm(7,'हा',1)-.05, cuts['s27'][1]-.03, [['हा झाला', 'e am'], ['Front Loader', 'am', .40]]),
     (tm(9,'यालाच')-.05, cuts['s32'][1]-.03, [[Q, 'e am'], ['Swing', 'am', .75], ['Mechanism', '', 1.12]]),
     (tm(10,'यालाच')-.05, cuts['s37'][1]-.03, [[Q, 'e am'], ['Hydraulic', '', .78], ['Control Valve', 'am', 1.35]]),
     (tm(11,'याला')-.05, cuts['s39'][1]-.03, [['याला म्हणतात', 'e am'], ['Backhoe', 'am', .70], ['Loader', '', 1.15]])]
HI = dict(am='JCB दहा फूट फावडं ताकद पंप रॉड सांधे सिलेंडर सिलेंडर्स boom dipper bucket खांद्या कोपर मनगटासारखे एकशे ऐंशी डिग्रीत खुर्चीच स्विचबोर्ड कंपनी मोठी', sk='तेल', rd='तुटतील टोचू नाही खेचला हवेत उचलले कुठे परत खड्ड्यात', gr='तयार भक्कम हायड्रॉलिक पाय खिळलं ट्रकमध्ये बिजागरी')
col = {w: c for c, v in HI.items() for w in v.split()}
def paint(t): return ' '.join(f'<i class={col[w.strip(",.?—!")]}>{w}</i>' if w.strip(',.?—!') in col else w for w in t.split())
KS = [(k[0], k[1]) for k in K]
CAP = [[a, min([e]+[k for k, _ in KS if a < k < e]), paint(t)] for a, e, t in cap if not any(k0-.1 <= a < k1 for k0, k1 in KS)]
# watermark positions change at section starts (y of the line, side); always clear of subtitle, signs and the bottom 400 px
WM = [[0,'l']]+[[cuts[s][0], 'rl'[i%2]] for i, s in enumerate(('s04','s08','s12','s14','s19','s22','s25','s28','s30','s33','s35','s38'))]
open(H+'/data.js', 'w').write('const KW=%s,CAP=%s,WM=%s,END_=%s;' % (json.dumps(K, ensure_ascii=False), json.dumps(CAP, ensure_ascii=False), json.dumps(WM), END))
if __name__ == '__main__': [print(*c) for c in CAP]
