"""words.json -> blender/shots.json (cuts, exposure) and captions.json (short phrases). Cuts are given as line:word anchors, so a new voice re-times everything."""
import json, os
H = os.path.dirname(os.path.abspath(__file__)); WD = json.load(open(H+'/public/words.json')); VOE = WD[-1][2]; END = round((VOE+3.35)*30)/30   # end card runs after the voice
L = {}
for w, a, e, l in WD: L.setdefault(l+1, []).append((w, a, e))
def tm(l, p, k=0): return [a for w, a, e in L[l] if w.strip("'").startswith(p)][k]
def end(l): return L[l][-1][2]
C = [('s01', 0), ('s02', tm(1,'असं')-.12), ('s03', tm(2,'पण')-.1), ('s04', tm(2,'तिथे')-.1), ('s05', tm(3,'तिथे')-.15), ('s06', tm(3,'वाहती')-.12), ('s07', tm(3,'आणि')-.05), ('s08', tm(4,'मुंबईचं')-.2), ('s09', tm(4,'तिथे')-.12), ('s10', tm(5,'म्हणून')-.15), ('s11', tm(5,'पण')-.12), ('s12', tm(6,'मधोमध')-.15), ('s13', tm(7,'धावपट्टीच्या')-.15), ('s14', tm(8,'आणि')-.12),
     ('s15', tm(9,'आधी')-.2), ('s16', tm(9,'तिला')-.1), ('s17', tm(10,'मग')-.15), ('s18', tm(10,'तो')-.08), ('s19', tm(11,'पण')-.15), ('s20', tm(12,'या')-.15), ('s21', tm(13,'ताशी')-.1), ('s22', tm(13,'उतरताच')-.08), ('s23', tm(14,'कारण')-.12), ('s24', tm(14,'वर')-.1), ('s25', tm(15,'म्हणून')-.15), ('s26', tm(16,'आधी')-.15), ('s27', tm(16,'आणि')-.1), ('s28', tm(17,'ओला')-.15), ('s29', tm(17,'चिखलातलं')-.05), ('s30', tm(18,'काही')-.15), ('s31', tm(18,'आणि')-.1),
     ('s32', tm(19,'जो')-.15), ('s33', tm(19,'तोच')-.12), ('s34', tm(20,'इंजिनिअरिंगमध्ये')-.15), ('s35', tm(20,'अडथळा')-.12), ('s36', tm(21,'डिसेंबर')-.12), ('s37', tm(22,'आता')-.15), ('s38', tm(22,'पुढच्या')-.12), ('s39', tm(22,'की')-.1), ('s40', tm(23,'तुमचं')-.15)]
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
