"""words.json -> blender/shots.json (cuts, exposure, look) and captions.json (short phrases). Cuts are given as line:word anchors."""
import json, os
H = os.path.dirname(os.path.abspath(__file__)); WD = json.load(open(H+'/public/words.json')); VOE = WD[-1][2]; END = round((VOE+1.9)*30)/30
L = {}
for w, a, e, l in WD: L.setdefault(l+1, []).append((w, a, e))
def tm(l, p, k=0): return [a for w, a, e in L[l] if w.strip("'").startswith(p)][k]
def end(l): return L[l][-1][2]
C = [('s01', 0.0), ('s02', tm(1,'पण')-.10), ('s03', tm(2,'आधी')-.08),
     ('s04', tm(3,'बांधकाम')-.10), ('s05', tm(3,'लिफ्टच्या')-.12), ('s06', tm(3,'तिने')-.10), ('s07', tm(3,'की')-.10), ('s08', tm(3,'अख्ख्या')-.10), ('s09', tm(3,'नव्या')-.35), ('s10', tm(3,'आणि')-.10),
     ('s11', tm(4,'बिल्डिंग')-.10), ('s12', tm(4,'पण')-.10),
     ('s13', tm(5,'ज्या')-.10), ('s14', tm(5,'तिथून')-.10), ('s15', tm(5,'रस्त्यावरून')-.10), ('s16', tm(5,'आणि')-.10),
     ('s17', tm(6,'मग')-.10), ('s18', tm(6,'शेवटचं')-.10), ('s19', tm(6,'खालून')-.10), ('s20', tm(6,'कामगार')-.10),
     ('s21', tm(7,'आता')-.10), ('s22', tm(7,'खोलून')-.10), ('s23', tm(7,'काही')-.10),
     ('s24', tm(8,'पण')-.10), ('s25', tm(8,'म्हणून')-.10), ('s26', tm(8,'जी')-.10),
     ('s27', tm(9,'आणि')-.10), ('s28', tm(9,'की')-.10), ('s29', tm(9,'तुकडे')-.10), ('s30', tm(9,'आणि',1)-.10), ('s31', tm(9,'खाली')-.10),
     ('s32', tm(10,'पुढच्या')-.10), ('s33', tm(10,'तेव्हा')-.10),
     ('s34', tm(11,'तुमच्या')-.10), ('s35', tm(11,'कमेंटमध्ये')-.10)]
EXPO = {'s%02d' % i: .25 for i in range(1, 36)}; EXPO.update(json.load(open(H+'/blender/expo.json')) if os.path.exists(H+'/blender/expo.json') else {}); EXPO['look'] = .25
cuts = {n: [round(round(t*30)/30, 4), round(round((C[i+1][1] if i+1 < len(C) else END)*30)/30, 4)] for i, (n, t) in enumerate(C)}
cap, cur = [], []
def flush():
    global cur
    if cur: cap.append([round(cur[0][1], 2), round(cur[-1][2], 2), ' '.join(w for w, _, _ in cur).replace("'", '').rstrip('—,')]); cur = []
for l in L:
    for i, x in enumerate(L[l]):
        if cur and len(' '.join(w for w, _, _ in cur)+' '+x[0]) > 30: flush()
        cur.append(x)
        if x[0][-1] in ',.?—' or (i+1 < len(L[l]) and L[l][i+1][1]-x[2] > .16 and len(cur) > 1): flush()
    flush()
m = []
for c in cap:   # no orphan words
    if m and (len(c[2].split()) == 1 or len(m[-1][2].split()) == 1) and len(m[-1][2]+c[2]) < 38 and c[0]-m[-1][1] < .35 and m[-1][2][-1] not in '.?': m[-1] = [m[-1][0], c[1], m[-1][2]+' '+c[2]]
    else: m.append(c)
cap = m
for i in range(len(cap)-1): cap[i][1] = round(min(cap[i+1][0], cap[i][1]+.45), 2)
json.dump(dict(cuts=cuts, expo=EXPO, rain=[], vig=.04, look='AgX - High Contrast', sat=1.10, pre=1.32, dur=END), open(H+'/blender/shots.json', 'w')); json.dump(cap, open(H+'/captions.json', 'w'), ensure_ascii=False, indent=0)
if __name__ == '__main__':
    for n, (a, b) in cuts.items(): print(n, a, b, round(b-a, 2), end=' | ')
    print(len(cap)); [print(*c) for c in cap]
