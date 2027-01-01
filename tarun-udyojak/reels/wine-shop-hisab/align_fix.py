"""second pass: window starts corrected by hand from what was heard (audio/align.log); aligns windows again and updates public/words.json"""
import json, os, re, sys, subprocess
import numpy as np
H = os.path.dirname(os.path.abspath(__file__)); R = H+'/../..'; sys.path.insert(0, R+'/scripts')
import align_whisper as A
from timing import W
A.MODEL = R+'/.cache/whisper-small-ct2'; os.environ['ALIGN_BAND'] = '7'; f = H+'/audio/vo.mp3'
x = np.frombuffer(subprocess.check_output(['ffmpeg', '-v', 'error', '-i', f, '-ac', '1', '-ar', '16000', '-f', 's16le', '-']), np.int16).astype(np.float32)/32768
A.syl = lambda w: max(1, len(re.findall(r'[अ-औक-हॲऑ]', w))-w.count('्'))
V = json.load(open(H+'/public/words.json')); segs = A.pauses(f, x, -26, .07); wins, a0 = [], segs[0][0]
for i, (a, b) in enumerate(segs):
    if b-a0 > 9 or i == len(segs)-1: wins.append((a0, b)); a0 = segs[i+1][0] if i+1 < len(segs) else 0
t = [w['t'] for w in W]; d4 = next(i for i, w in enumerate(W) if w['s'] == 'd4')
S = {3: next(i for i, w in enumerate(W) if w['s'] == 'c6'), 4: d4, 5: 122, 6: 145, 7: 171, 8: 196, 9: 220, 10: 248, 11: 267, 12: 294}
m = A.WhisperModel(A.MODEL, device='cpu', compute_type='int8', cpu_threads=4); tok = A.Tokenizer(m.hf_tokenizer, True, task='transcribe', language='mr'); T = [v[1] for v in V]
for k in (3, 4, 5, 6, 8, 9, 10, 11):
    a, b = wins[k]; ix = list(range(S[k], S[k+1])); st, nll = A.align_group(m, tok, x, a, b, [t[i] for i in ix], {}); print(f'win {k} {a:.1f}-{b:.1f} nll/word {nll/len(ix):.2f}: '+' '.join(f'{t[i]}@{s:.2f}' for i, s in zip(ix, st)), flush=True)
    for i, s in zip(ix, st): T[i] = s
for i in range(1, len(T)): T[i] = max(T[i], T[i-1]+.06)
E = []
for i in range(len(T)):
    n = T[i+1] if i+1 < len(T) else len(x)/16000
    for a, b in segs:
        if a-.15 < T[i] < a: T[i] = a
    E.append(min([n]+[b for a, b in segs if T[i]+.05 < b < n]))
json.dump([[w, round(a, 3), round(e, 3)] for w, a, e in zip(t, T, E)], open(H+'/public/words.json', 'w'), ensure_ascii=False)
