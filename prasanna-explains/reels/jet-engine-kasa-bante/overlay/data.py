"""one caption at a time: subtitles with coloured key words; the concept name replaces the subtitle while it is on screen -> data.js"""
import json, os, sys
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H+'/..')
from timing import tm, cuts, cap, END
K = [(tm(3,'यालाच')-.05, cuts['s12'][1]-.03, [['यालाच म्हणतात', 'e am'], ['Compressor', '', .42]]),
     (tm(5,'म्हणजेच')-.05, cuts['s18'][1]-.03, [['म्हणजेच', 'e am'], ['Combustion', '', .30], ['Chamber', 'am', .62]]),
     (tm(5,'या',1)-.05, cuts['s24'][1]-.03, [['या मागच्या चाकाला म्हणतात', 'e am'], ['Turbine', 's', 1.05]]),
     (tm(7,'यालाच')-.05, cuts['s34'][1]-.03, [['यालाच म्हणतात', 'e am'], ['Film', '', .42], ['Cooling', 'sk', .70]]),
     (tm(9,'यालाच')-.05, cuts['s45'][1]-.03, [['यालाच म्हणतात', 'e am'], ['Turbofan', '', .42], ['Engine', 'am', .85]])]
HI = dict(am='जेट इंजिन पंखा पंखे पंख्याचं चाक दांड्याने दांड्यावर टर्बाईनची महाकाय कव्हर साखळी धक्का', sk='हवा थंड हवेचं हवेतून छिद्रं कवच पोकळ', rd='आग गरम शून्य वितळतो वितळायला पंधराशे अंशांवर अफाट वजनानेच आगीतून लोण्यासारखी इंचभरही', gr='उडालं वाचतं ऐंशी टक्के नऊशे')
col = {w: c for c, v in HI.items() for w in v.split()}
def paint(t): return ' '.join(f'<i class={col[w.strip(",.?—!")]}>{w}</i>' if w.strip(',.?—!') in col else w for w in t.split())
KS = [(k[0], k[1]) for k in K]
CAP = [[a, min([e]+[k for k, _ in KS if a < k < e]), paint(t)] for a, e, t in cap if not any(k0-.1 <= a < k1 for k0, k1 in KS)]
# watermark positions change at section starts (y of the line, side); always clear of subtitle, signs and the bottom 400 px
WM = [[0, 'l'], [cuts['s08'][0], 'r'], [cuts['s13'][0], 'l'], [cuts['s19'][0], 'r'], [cuts['s25'][0], 'l'], [cuts['s29'][0], 'r'], [cuts['s35'][0], 'l'], [cuts['s39'][0], 'r'], [cuts['s43'][0], 'l'], [cuts['s44'][0], 'r'], [cuts['s46'][0], 'l']]
open(H+'/data.js', 'w').write('const KW=%s,CAP=%s,WM=%s,END_=%s;' % (json.dumps(K, ensure_ascii=False), json.dumps(CAP, ensure_ascii=False), json.dumps(WM), END))
if __name__ == '__main__': [print(*c) for c in CAP]
