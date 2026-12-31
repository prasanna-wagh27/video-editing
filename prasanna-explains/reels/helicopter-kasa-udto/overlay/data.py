"""one caption at a time: subtitles with coloured key words; the concept name replaces the subtitle while it is on screen -> data.js"""
import json, os, sys
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H+'/..')
from timing import tm, cuts, cap, END
K = [(tm(3,'यालाच')-.05, cuts['s09'][1]-.03, [['यालाच म्हणतात', 'e am'], ['Tail Rotor', '', .38]]),
     (tm(5,'यालाच')-.05, cuts['s19'][1]-.03, [['यालाच म्हणतात', 'e am'], ['Collective', '', .42], ['Pitch', 'am', .75]]),
     (tm(7,'या')-.05, cuts['s28'][1]-.03, [['या जोडणीला म्हणतात', 'e am'], ['Swashplate', '', 1.0]]),
     (tm(7,'या',1)-.05, cuts['s29'][1]-.03, [['या बदलत्या कोनाला', 'e am'], ['Cyclic', '', .95], ['Pitch', 'am', 1.4]]),
     (tm(9,'यालाच')-.05, cuts['s40'][1]-.03, [['यालाच म्हणतात', 'e am'], ['Autorotation', 's', .42]])]
HI = dict(am='मोठा पंखा पंख्याचा वेग कोन जुगाड चकत्या चकती चकतीच फ्री-व्हील क्लच हेलिकॉप्टर वरची छोटा पेडलसारखा', sk='हवा हवाच वारा खालची खालून', rd='गडबड उलट्या भिंगरीसारखी जड बंद कोसळेल दगडासारखं हजार अचानक', gr='स्थिर सुरक्षित मोकळी कायम')
col = {w: c for c, v in HI.items() for w in v.split()}
def paint(t): return ' '.join(f'<i class={col[w.strip(",.?—!")]}>{w}</i>' if w.strip(',.?—!') in col else w for w in t.split())
KS = [(k[0], k[1]) for k in K]
CAP = [[a, min([e]+[k for k, _ in KS if a < k < e]), paint(t)] for a, e, t in cap if not any(k0-.1 <= a < k1 for k0, k1 in KS)]
# watermark positions change at section starts (y of the line, side); always clear of subtitle, signs and the bottom 400 px
WM = [[0, 'l'], [cuts['s07'][0], 'r'], [cuts['s12'][0], 'l'], [cuts['s20'][0], 'r'], [cuts['s26'][0], 'l'], [cuts['s31'][0], 'r'], [cuts['s36'][0], 'l'], [cuts['s41'][0], 'r'], [cuts['s46'][0], 'l']]
open(H+'/data.js', 'w').write('const KW=%s,CAP=%s,WM=%s,END_=%s;' % (json.dumps(K, ensure_ascii=False), json.dumps(CAP, ensure_ascii=False), json.dumps(WM), END))
if __name__ == '__main__': [print(*c) for c in CAP]
