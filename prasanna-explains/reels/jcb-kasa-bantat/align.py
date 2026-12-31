"""force-align script.txt on audio/vo_raw.mp3 (local Whisper) -> public/words.json [[word, start, end, line]...]"""
import json, os, re, sys, subprocess
import numpy as np
H = os.path.dirname(os.path.abspath(__file__)); R = H+'/../..'; sys.path.insert(0, R+'/scripts')
import align_whisper as A
A.MODEL = next(p for p in (R+'/.cache/whisper-small-ct2', R+'/../outgrid-reels/.cache/whisper-small-ct2') if os.path.exists(p)); f = H+'/audio/vo_raw.mp3'
SAY = {'JCB': 'जेसीबी', 'hydraulic': 'हायड्रॉलिक', 'cylinders': 'सिलेंडर्स', 'boom': 'बूम', 'dipper': 'डिपर', 'bucket': 'बकेट', 'stabilizer': 'स्टॅबिलायझर', 'legs': 'लेग्स', 'front': 'फ्रंट', 'loader': 'लोडर', 'swing': 'स्विंग', 'mechanism': 'मेकॅनिझम', 'control': 'कंट्रोल', 'valve': 'व्हॉल्व्ह', 'backhoe': 'बॅकहो'}
A.syl = lambda w: max(1, len(re.findall(r'[अ-औक-हॲऑ]', w))-w.count('्'))
L = [l.replace('—', '— ').split() for l in open(H+'/script.txt').read().strip().split('\n')]
W = [(w, i) for i, l in enumerate(L) for w in l]; say = [SAY.get(re.sub(r"[',.?—]", '', w), w.replace('—', ',')) for w, _ in W]
x = np.frombuffer(subprocess.check_output(['ffmpeg', '-v', 'error', '-i', f, '-ac', '1', '-ar', '16000', '-f', 's16le', '-']), np.int16).astype(np.float32)/32768
segs = A.pauses(f, x, -31, .09); m = A.WhisperModel(A.MODEL, device='cpu', compute_type='int8', cpu_threads=4); tok = A.Tokenizer(m.hf_tokenizer, True, task='transcribe', language='mr')
wins, a0 = [], segs[0][0]
for i, (a, b) in enumerate(segs):
    if b-a0 > 12 or i == len(segs)-1: wins.append((a0, b)); a0 = segs[i+1][0] if i+1 < len(segs) else 0
heard, hw = [], []
for k, (a, b) in enumerate(wins):
    sg, _ = m.transcribe(x[int(max(0, a-.1)*16000):int((b+.1)*16000)], language='mr', beam_size=2, condition_on_previous_text=False, without_timestamps=True); t = ' '.join(s.text for s in sg); print(f'[{a:.1f}-{b:.1f}]', t)
    for w in t.split(): heard.append(w); hw.append(k)
flat = [(i, p) for i, w in enumerate(say) for p in w.split()]; M = A.match([p for _, p in flat], heard); own = [None]*len(W)
for (i, _), j in zip(flat, M):
    if j is not None and own[i] is None: own[i] = hw[j]
cut = [0]
for k in range(1, len(wins)): cut.append(max(range(cut[-1], len(W)+1), key=lambda c: sum(o is not None and ((o < k) == (i < c)) for i, o in enumerate(own))+(.6 if c and W[c-1][0][-1] in ",.?—" else 0)))
cut.append(len(W)); at = lambda l, p: next(i for i, (w, k) in enumerate(W) if k == l-1 and w.startswith(p)); cut[4] = at(6, 'पण'); cut[6] = at(8, 'त्याच')   # read off the transcription of this take
T = [None]*len(W)
for k, (a, b) in enumerate(wins):
    ix = list(range(cut[k], cut[k+1])); st, nll = A.align_group(m, tok, x, a, b, [say[i] for i in ix], {}); print(f'win {k} {a:.1f}-{b:.1f} nll/word {nll/len(ix):.2f}: {W[ix[0]][0]} … {W[ix[-1]][0]}')
    for i, s in zip(ix, st): T[i] = s
for i in range(1, len(T)): T[i] = max(T[i], T[i-1]+.06)
O = []
for i in range(len(T)):
    n = T[i+1] if i+1 < len(T) else len(x)/16000
    for a, b in segs:
        if a-.15 < T[i] < a: T[i] = a
    O.append([W[i][0], round(T[i], 3), round(min([n]+[b for a, b in segs if T[i]+.05 < b < n]), 3), W[i][1]])
json.dump(O, open(H+'/audio/raw_words.json', 'w'), ensure_ascii=False)
for l in range(len(L)): print(l+1, ' '.join(f'{w}@{a:.2f}' for w, a, e, k in O if k == l))
