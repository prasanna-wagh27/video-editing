"""one caption at a time: subtitles with coloured key words; the concept name replaces the subtitle while it is on screen -> data.js"""
import json, os, sys
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H+'/..')
from timing import tm, cuts, cap, VOE
K = [(tm(20,'याला')-.1, cuts['s34'][1]-.03, [['यालाच म्हणतात', 'e am'], ['कट-अँड-फिल', '', .3], ['टेराफॉर्मिंग', 'am', 1.0]])]
HI = dict(am='उगाच धावपट्टी डोंगर ९० १० ब्लास्टिंग गेम २५० व्हर्टिकल ड्रेन्स दगडासारखी पाया २०२५ वजन', sk='नदी नदीसाठी दलदल चिखल पाण्याखाली पाणी स्पंजसारखा टॉवेल पाईप्स पाईप्समधून समुद्रापासून', rd='जमीनच नव्हती अडकलंय खचली अडथळे शक्य', gr='उडालं सुरक्षित पहिलं')
col = {w: c for c, v in HI.items() for w in v.split()}
def paint(t): return ' '.join(f'<i class={col[w.strip(",.?—")]}>{w}</i>' if w.strip(',.?—') in col else w for w in t.split())
SIGN = {'वाहती नदी', 'आणि खाडीची दलदल.', 'उलवे नदी.', 'दगडासारखी घट्ट झाली', 'आता एक खरा प्रश्न'}   # a 3D sign already says the whole phrase: no subtitle
cap = [[a, e, paint(t)] for a, e, t in cap if t not in SIGN]
open(H+'/data.js', 'w').write('const KW=%s,CAP=%s,BOX=%s,END_=%s;' % (json.dumps(K, ensure_ascii=False), json.dumps(cap, ensure_ascii=False), round(cuts['s40'][0]+.25, 2), round(VOE+.12, 2)))
