"""one caption at a time: subtitles with coloured key words; the concept name replaces the subtitle while it is on screen -> data.js"""
import json, os, sys
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H+'/..')
from timing import tm, cuts, cap, END
K = [(tm(5,'यालाच')-.05, cuts['s16'][1]-.03, [['यालाच म्हणतात', 'e am'], ['Cable-stayed', '', .42], ['Bridge', 'am', .75]]),
     (tm(9,'यालाच')-.05, cuts['s28'][1]-.03, [['यालाच म्हणतात', 'e am'], ['Waterproofing', 'm', .42], ['Membrane', 'am', .75]]),
     (tm(11,'यालाच')-.05, cuts['s34'][1]-.03, [['यालाच म्हणतात', 'e am'], ['Jet-fan', 'am', .42], ['Longitudinal', 'm', .72], ['Ventilation', 'm', 1.0]])]
HI = dict(am='सरळ रेष शंभरच्या शंभरची शंभरवर हायवे १८२ ६५० केबल्स साठ मजली नऊ २३ चार महाकाय पंखे Missing Link पंचवीस मिनिटं बोगदा थेट', sk='तलाव गळती पाणी स्विमिंग पूल झिरपणारं पाण्याच्या थेंबही', rd='डोंगर दरडींमुळे चाळीसवर वळणं दरी लटकला घाट आग धूर अडकून धूराचा', gr='सुरक्षित वाचली आरपार इमर्जन्सी')
col = {w: c for c, v in HI.items() for w in v.split()}
def paint(t): return ' '.join(f'<i class={col[w.strip(",.?—!")]}>{w}</i>' if w.strip(',.?—!') in col else w for w in t.split())
KS = [(k[0], k[1]) for k in K]
CAP = [[a, min([e]+[k for k, _ in KS if a < k < e]), paint(t)] for a, e, t in cap if not any(k0-.1 <= a < k1 for k0, k1 in KS)]
# watermark positions change at section starts (y of the line, side); always clear of subtitle, signs and the bottom 400 px
WM = [[0, 'l'], [cuts['s08'][0], 'r'], [cuts['s13'][0], 'l'], [cuts['s20'][0], 'r'], [cuts['s26'][0], 'l'], [cuts['s32'][0], 'r'], [cuts['s37'][0], 'l']]
open(H+'/data.js', 'w').write('const KW=%s,CAP=%s,WM=%s,END_=%s;' % (json.dumps(K, ensure_ascii=False), json.dumps(CAP, ensure_ascii=False), json.dumps(WM), END))
if __name__ == '__main__': [print(*c) for c in CAP]
