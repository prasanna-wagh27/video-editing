"""words.json -> blender/shots.json (cuts, exposure) and captions.json (short phrases). Cuts are given as line:word anchors, so a new voice re-times everything."""
import json, os
H = os.path.dirname(os.path.abspath(__file__)); WD = json.load(open(H+'/public/words.json')); VOE = WD[-1][2]; END = round((VOE+.30)*30)/30   # the last frame equals the first: the reel loops
L = {}
for w, a, e, l in WD: L.setdefault(l+1, []).append((w, a, e))
def tm(l, p, k=0): return [a for w, a, e in L[l] if w.startswith(p)][k]
Q = lambda l, p, k=0, d=.12: tm(l, p, k)-d
C = [('s01', 0), ('s02', Q(1,'झालं')), ('s03', Q(1,'आता')), ('s04', Q(2,'जसजसं')), ('s05', Q(2,'अगदी')), ('s06', Q(2,'ही')), ('s07', Q(2,'आणि')),
     ('s08', Q(3,'म्हणून')), ('s09', Q(3,'अगदी')), ('s10', Q(3,'आता')), ('s11', Q(3,'पाण्याचा')), ('s12', Q(3,'यालाच')),
     ('s13', Q(4,'भिंत')), ('s14', Q(4,'ते')), ('s15', Q(4,'आणि')), ('s16', Q(4,'जड',1)),
     ('s17', Q(5,'म्हणून')), ('s18', Q(5,'त्यात')), ('s19', Q(5,'यालाच')), ('s20', Q(5,'आणि')), ('s21', Q(5,'तर',1)), ('s22', Q(5,'म्हणजेच')),
     ('s23', Q(6,'पाया')), ('s24', Q(6,'आणि')), ('s25', Q(6,'वरून',1)), ('s26', Q(6,'खालची')),
     ('s27', Q(7,'म्हणून')), ('s28', Q(7,'जे')), ('s29', Q(7,'जास्तीचं')), ('s30', Q(7,'यालाच')),
     ('s31', Q(8,'पण')), ('s32', Q(8,'एखाद्या')), ('s33', Q(8,'यामुळे')), ('s34', Q(8,'आणि')),
     ('s35', Q(9,'म्हणून')), ('s36', Q(9,'ज्यावर')), ('s37', Q(9,'आणि',1)), ('s38', Q(9,'यालाच')),
     ('s39', Q(10,'आता')), ('s40', Q(10,'शहरांना')), ('s41', Q(10,'शेतीला')), ('s42', Q(10,'आणि')), ('s43', Q(11,'तर')), ('s44', Q(11,'तर',1))]
EXPO = dict(s23=-.15, s24=-.15, s25=-.15, s26=-.15)
cuts = {n: [round(t, 3), round(C[i+1][1] if i+1 < len(C) else END, 3)] for i, (n, t) in enumerate(C)}
# phrases: at most ~30 characters, broken at pauses and punctuation
cap, cur = [], []
def flush():
    global cur
    if cur: cap.append([round(cur[0][1], 2), round(cur[-1][2], 2), ' '.join(w for w, _, _ in cur).rstrip('—,')]); cur = []
for l in L:
    for i, x in enumerate(L[l]):
        if cur and len(' '.join(w for w, _, _ in cur)+' '+x[0]) > 30: flush()
        cur.append(x)
        if x[0][-1] in ',.?—…' or (i+1 < len(L[l]) and L[l][i+1][1]-x[2] > .16 and len(cur) > 1): flush()
    flush()
m = []
for c in cap:   # no orphan words
    if m and (len(c[2].split()) == 1 or len(m[-1][2].split()) == 1) and len(m[-1][2]+c[2]) < 38 and c[0]-m[-1][1] < .35 and m[-1][2][-1] not in '.?': m[-1] = [m[-1][0], c[1], m[-1][2]+' '+c[2]]
    else: m.append(c)
cap = m
for i in range(len(cap)-1): cap[i][1] = round(min(cap[i+1][0], cap[i][1]+.45), 2)
RAIN = dict(s23=.8, s24=.9, s25=.7, s26=.7)
json.dump(dict(cuts=cuts, expo=EXPO, rain=RAIN, vig=.10, dur=END), open(H+'/blender/shots.json', 'w')); json.dump(cap, open(H+'/captions.json', 'w'), ensure_ascii=False, indent=0)
if __name__ == '__main__':
    for n, (a, b) in cuts.items(): print(n, a, b, round(b-a, 2))
    print(len(cap)); [print(*c) for c in cap]
