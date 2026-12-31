"""words.json -> blender/shots.json (cuts, exposure) and captions.json (short phrases). Cuts are given as line:word anchors, so a new voice re-times everything."""
import json, os
H = os.path.dirname(os.path.abspath(__file__)); WD = json.load(open(H+'/public/words.json')); VOE = WD[-1][2]; END = round((VOE+.45)*30)/30   # the last frame equals the first: the reel loops
L = {}
for w, a, e, l in WD: L.setdefault(l+1, []).append((w, a, e))
def tm(l, p, k=0): return [a for w, a, e in L[l] if w.strip("'").startswith(p)][k]
def end(l): return L[l][-1][2]
C = [('s01', 0), ('s02', tm(1,'झालं')-.12), ('s03', tm(1,'आता')-.12),
     ('s04', tm(2,'पण')-.1), ('s05', tm(2,'साधे')-.12), ('s06', tm(2,'म्हणून')-.12), ('s07', tm(2,'पण',1)-.12), ('s08', tm(2,'ड्रिलिंगच्या')-.12), ('s09', tm(2,'म्हणून',1)-.12), ('s10', tm(2,'यालाच')-.12),
     ('s11', tm(3,'खांब')-.12), ('s12', tm(3,'तिथे')-.12), ('s13', tm(3,'म्हणजे')-.12), ('s14', tm(3,'जवळपास')-.12), ('s15', tm(3,'पण',1)-.12), ('s16', tm(3,'म्हणून')-.12), ('s17', tm(3,'भारतात')-.12),
     ('s18', tm(4,'पूल')-.12), ('s19', tm(4,'धावत्या')-.12), ('s20', tm(4,'शिवाय')-.12), ('s21', tm(4,'आणि')-.1), ('s22', tm(4,'म्हणून')-.12), ('s23', tm(4,'ज्या')-.1), ('s24', tm(4,'यालाच')-.12), ('s25', tm(4,'आणि',2)-.12),
     ('s26', tm(5,'पण')-.12), ('s27', tm(5,'आणि',1)-.1), ('s28', tm(5,'म्हणून')-.12), ('s29', tm(5,'आणि',2)-.1), ('s30', tm(5,'जेणेकरून')-.1),
     ('s31', tm(6,'आता')-.12), ('s32', tm(6,'आणि')-.1), ('s33', tm(6,'म्हणून')-.12), ('s34', tm(6,'वर')-.12), ('s35', tm(6,'यालाच')-.12),
     ('s36', tm(7,'आता')-.12), ('s37', tm(7,'तर')-.12), ('s38', tm(7,'तर',1)-.12)]
EXPO = {'s%02d' % i: .22 for i in range(1, 39)}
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
