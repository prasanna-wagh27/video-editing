"""words.json -> blender/shots.json (cuts, exposure) and captions.json (short phrases). Cuts are given as line:word anchors, so a new voice re-times everything."""
import json, os
H = os.path.dirname(os.path.abspath(__file__)); WD = json.load(open(H+'/public/words.json')); VOE = WD[-1][2]; END = round((VOE+1.5)*30)/30
L = {}
for w, a, e, l in WD: L.setdefault(l+1, []).append((w, a, e))
def tm(l, p, k=0): return [a for w, a, e in L[l] if w.strip("'").startswith(p)][k]
def end(l): return L[l][-1][2]
C = [('s01', 0.0), ('s02', tm(1,'पुन्हा')-.12), ('s03', tm(1,'सहा')-.12), ('s04', tm(1,'जमिनीखालून')-.12),
     ('s05', tm(2,'मराठवाड्याची')-.12), ('s06', tm(2,'तर')-.10), ('s07', tm(2,'कधी')-.12), ('s08', tm(2,'तर',1)-.10), ('s09', tm(2,'आणि')-.12), ('s10', tm(2,'कडक')-.12), ('s11', tm(2,'गळतीतच')-.25),
     ('s12', tm(3,'म्हणूनच')-.12), ('s13', tm(3,'मराठवाडा')-.12),
     ('s14', tm(4,'लॉजिक')-.12), ('s15', tm(4,'एका')-.12), ('s16', tm(4,'तसंच')-.12),
     ('s17', tm(5,'नोव्हेंबर')-.12), ('s18', tm(5,'याच्या')-.12), ('s19', tm(5,'सकारात्मक')-.12),
     ('s20', tm(6,'पहिल्या')-.12), ('s21', tm(6,'जवळपास')-.12), ('s22', tm(6,'३,०९५')-.12), ('s23', tm(6,'१५')-.15),
     ('s24', tm(7,'यात')-.12), ('s25', tm(7,'निम्न')-.12), ('s26', tm(7,'अशी')-.12),
     ('s27', tm(8,'यात')-.12), ('s28', tm(8,'SCADA')-.12), ('s29', tm(8,'म्हणजे')-.12), ('s30', tm(8,'खास')-.12), ('s31', tm(8,'म्हणून')-.12), ('s32', tm(8,'मजबूत')-.12),
     ('s33', tm(9,'पण')-.12), ('s34', tm(10,'पहिला')-.12), ('s35', tm(10,'पण')-.12), ('s36', tm(10,'आता')-.12), ('s37', tm(10,'२०२९')-.12),
     ('s38', tm(11,'आणि')-.12), ('s39', tm(11,'तर')-.12), ('s40', tm(11,'शिवाय')-.12), ('s41', tm(11,'प्रचंड')-.12),
     ('s42', tm(12,'म्हणूनच')-.12), ('s43', tm(12,'ते')-.10), ('s44', tm(12,'हा')-.12), ('s45', tm(12,'कृष्णा-भीमा')-.12), ('s46', tm(12,'आणि')-.12),
     ('s47', tm(13,'विखुरलेल्या')-.12), ('s48', tm(13,'इंजिनिअरिंगमध्ये')-.12),
     ('s49', tm(14,'आता')-.12), ('s50', tm(14,'की')-.12), ('s51', tm(14,'कमेंटमध्ये')-.45)]
EXPO = {'s%02d' % i: .22 for i in range(1, 52)}
cuts = {n: [round(t, 3), round(C[i+1][1] if i+1 < len(C) else END, 3)] for i, (n, t) in enumerate(C)}
# phrases: at most ~26 characters, broken at pauses and punctuation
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
json.dump(dict(cuts=cuts, expo=EXPO, rain=[], vig=.10, dur=END), open(H+'/blender/shots.json', 'w')); json.dump(cap, open(H+'/captions.json', 'w'), ensure_ascii=False, indent=0)
if __name__ == '__main__':
    for n, (a, b) in cuts.items(): print(n, a, b, round(b-a, 2))
    print(len(cap)); [print(*c) for c in cap]
