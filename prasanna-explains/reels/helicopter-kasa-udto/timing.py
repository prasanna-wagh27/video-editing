"""words.json -> blender/shots.json (cuts, exposure) and captions.json (short phrases). Cuts are given as line:word anchors, so a new voice re-times everything."""
import json, os
H = os.path.dirname(os.path.abspath(__file__)); WD = json.load(open(H+'/public/words.json')); VOE = WD[-1][2]; END = round((VOE+.45)*30)/30   # the last frame equals the first: the reel loops
L = {}
for w, a, e, l in WD: L.setdefault(l+1, []).append((w, a, e))
def tm(l, p, k=0): return [a for w, a, e in L[l] if w.strip("'").startswith(p)][k]
def end(l): return L[l][-1][2]
Z = [('s01', 0), ('s02', tm(1,'झालं')-.12), ('s03', tm(2,'पंखा')-.12), ('s04', tm(2,'पण')-.1), ('s05', tm(2,'म्हणून')-.12), ('s06', tm(2,'भिंगरीसारखी')-.12),
     ('s07', tm(3,'म्हणून')-.12), ('s08', tm(3,'जो')-.1), ('s09', tm(3,'यालाच')-.1), ('s10', tm(4,'आता')-.12), ('s11', tm(4,'पण')-.1), ('s12', tm(4,'पंख्याचा')-.12), ('s13', tm(4,'इतकी')-.12),
     ('s14', tm(5,'म्हणून')-.12), ('s15', tm(5,'आणि')-.1), ('s16', tm(5,'अगदी')-.12), ('s17', tm(5,'थोडा',1)-.14), ('s18', tm(5,'कोन',1)-.12), ('s19', tm(5,'यालाच')-.12),
     ('s20', tm(6,'पण')-.1), ('s21', tm(6,'पुढे')-.12), ('s22', tm(7,'इथे')-.12), ('s23', tm(7,'खालची')-.12), ('s24', tm(7,'ही')-.12), ('s25', tm(7,'प्रत्येक')-.12), ('s26', tm(7,'त्यामुळे')-.12), ('s27', tm(7,'आणि',1)-.1), ('s28', tm(7,'या')-.12), ('s29', tm(7,'आणि',2)-.1),
     ('s30', tm(8,'पण')-.12), ('s31', tm(8,'अचानक')-.12), ('s32', tm(8,'हेलिकॉप्टर')-.1), ('s33', tm(9,'नाही')-.1), ('s34', tm(9,'अगदी')-.12), ('s35', tm(9,'इंजिन',1)-.12), ('s36', tm(9,'खाली')-.12), ('s37', tm(9,'त्या')-.12), ('s38', tm(9,'आणि',1)-.1), ('s39', tm(9,'हेलिकॉप्टर')-.1), ('s40', tm(9,'यालाच')-.12),
     ('s41', tm(10,'आता')-.12), ('s42', tm(10,'हवेत')-.12), ('s43', tm(10,'हव्या')-.1), ('s44', tm(10,'आणि')-.1), ('s45', tm(11,'तर')-.12), ('s46', tm(11,'तर',1)-.12)]
C = Z
EXPO = {}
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
