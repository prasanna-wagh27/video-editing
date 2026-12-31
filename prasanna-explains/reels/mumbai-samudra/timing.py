"""words.json -> blender/shots.json (cuts, exposure, rain) and captions.json. Cuts are line:word anchors, so a new voice re-times everything."""
import json, os, re
H = os.path.dirname(os.path.abspath(__file__)); WD = json.load(open(H+'/public/words.json'))
for i in range(1, len(WD)):      # two words that the aligner gave the same start
    if WD[i][1]-WD[i-1][1] < .02 and WD[i][0] == 'या': WD[i-1][1] += .12; WD[i-1][2] = WD[i][1]+.45; WD[i][1] += .50
VOE = WD[-1][2]; END = round((VOE+.7)*30)/30; L = {}
for w, a, e, l in WD: L.setdefault(l+1, []).append((w, a, e))
def tm(l, p, k=0): return [a for w, a, e in L[l] if w.startswith(p)][k]
C = [('s01',0),('s02',tm(1,'महालक्ष्मी')),('s03',tm(1,'पण')),('s04',tm(1,'तिथे',1)),
     ('s05',tm(2,'आजची')),('s06',tm(2,'ती')),('s08',tm(3,'या')),('s09',tm(3,'ओहोटीला')),('s10',tm(3,'पण')),
     ('s11',tm(4,'सोळाशे')),('s12',tm(4,'राजाला',1)),('s13',tm(4,'म्हणून')),
     ('s14',tm(5,'पण')),('s15',tm(5,'फक्त')),('s16',tm(5,'आणि')),('s17',tm(5,'द')),('s18',tm(5,'दर')),
     ('s19',tm(6,'सतराशे')),('s20',tm(6,'खर्च')),('s21',tm(6,'पण')),('s22',tm(6,'स्वतःच्या')),('s23',tm(6,'सतराशे',1)),('s24',tm(6,'आजचा')),
     ('s25',tm(7,'या')),('s26',tm(7,'आणि')),('s27',tm(7,'पुढे')),('s28',tm(7,'अठराशे',1)),('s29',tm(7,'अठराशे',2)),
     ('s30',tm(8,'पण')),('s31',tm(8,'या')),
     ('s32',tm(9,'उत्तर')),('s33',tm(9,'इंजि')),('s34',tm(9,'आणि')),('s35',tm(9,'पुढे')),('s36',tm(9,'अठराशे')),('s37',tm(9,'आणि',1)),
     ('s38',tm(10,'पण')),('s39',tm(11,'हॉर्नबी')),('s40',tm(11,'त्यामुळे')),('s41',tm(11,'एखाद्या')),
     ('s42',tm(12,'पावसाळ्यात')),('s43',tm(12,'आणि')),('s44',tm(12,'तेव्हा')),('s45',tm(12,'अशा')),('s46',tm(12,'कारण')),('s47',tm(12,'म्हणजे')),('s48',tm(12,'त्याच',1)),
     ('s49',tm(13,'आज')),('s50',tm(13,'तिचा')),('s51',tm(14,'आणि')),('s52',tm(14,'पण'))]
C = [(n, max(0, round((t-.10)*30)/30)) for n, t in C]
RAIN = dict(s38=.7, s39=.0, s42=1.0, s43=.7, s44=.45, s45=.5, s46=.5, s48=.9, s51=1.0)
EXPO = {**{k: .20 for k in ('s01','s52','s09','s10','s12')}, **{k: .25 for k in ('s11','s13','s19','s20','s03','s40','s50')}, **{k: .30 for k in ('s05','s06','s08','s15','s16','s18','s26','s27','s28','s29','s30','s35','s36')}}
cuts = {n: [round(t, 3), round(C[i+1][1] if i+1 < len(C) else END, 3)] for i, (n, t) in enumerate(C)}
NUM = [('सोळाशे एकसष्टमध्ये','१६६१ मध्ये'),('सोळाशे अडुसष्टमध्ये','१६६८ मध्ये'),('सतराशे ब्याऐंशीमध्ये','१७८२ मध्ये'),('सतराशे चौऱ्याऐंशीमध्ये','१७८४ मध्ये'),('अठराशे तीनमध्ये','१८०३ मध्ये'),('अठराशे अडतीसमध्ये','१८३८ मध्ये'),('अठराशे पंचेचाळीसमध्ये','१८४५ मध्ये'),('अठराशे पंचेचाळीसपर्यंत','१८४५ पर्यंत'),('दोनशे चाळीस','२४० ')]
S2 = {}
for l, W in L.items():      # years as digits in the subtitle
    O, i = [], 0
    while i < len(W):
        pr = W[i][0]+' '+W[i+1][0] if i+1 < len(W) else ''; m = [b for a, b in NUM if a == pr]
        if m: O.append((m[0].strip(), W[i][1], W[i+1][2])); i += 2
        else: O.append(W[i]); i += 1
    S2[l] = O
GLUE = ('मरीन','बॅक','हॉर्नबी','नरिमन','दर','धाकटा','बॉम्बे','सायन','माहीम','द','ग्रेट','पण')
cap, cur = [], []
def flush():
    global cur
    if cur: cap.append([round(cur[0][1], 2), round(cur[-1][2], 2), ' '.join(w for w, _, _ in cur).rstrip('—,')]); cur = []
for l in S2:
    for i, x in enumerate(S2[l]):
        if cur and len(' '.join(w for w, _, _ in cur)+' '+x[0]) > 28:
            h = cur.pop() if len(cur) > 1 and cur[-1][0] in GLUE else None; flush(); cur = [h] if h else []
            if h and cur[0][0] == 'बे' and False: pass
        cur.append(x)
        if x[0][-1] in ',.?—' or (i+1 < len(S2[l]) and S2[l][i+1][1]-x[2] > .16 and len(cur) > 1): flush()
    flush()
m = []
for c in cap:      # no orphan words
    if m and (len(c[2].split()) == 1 or len(m[-1][2].split()) == 1) and len(m[-1][2]+c[2]) < 36 and c[0]-m[-1][1] < .35 and m[-1][2][-1] not in '.?': m[-1] = [m[-1][0], c[1], m[-1][2]+' '+c[2]]
    else: m.append(c)
cap = m
for i in range(len(cap)-1): cap[i][1] = round(min(cap[i+1][0], cap[i][1]+.45), 2)
if __name__ == '__main__':
    json.dump(dict(cuts=cuts, expo=EXPO, rain={k: v for k, v in RAIN.items() if v}, vig=.08, dur=END), open(H+'/blender/shots.json', 'w')); json.dump(cap, open(H+'/captions.json', 'w'), ensure_ascii=False, indent=0)
    print(' '.join(f'{n}:{b-a:.1f}' for n, (a, b) in cuts.items()), END); [print(*c) for c in cap]
