"""force-align script.txt on audio/vo_raw.mp3 (local Whisper) -> audio/raw_words.json [[word, start, end]...]. run from anywhere"""
import json, os, re, sys, subprocess
import numpy as np
H = os.path.dirname(os.path.abspath(__file__)); R = H+'/../..'; sys.path.insert(0, R+'/scripts')
import align_whisper as A
from timing import W, B, SAY
A.MODEL = next(p for p in (R+'/.cache/whisper-small-ct2', R+'/../outgrid-reels/.cache/whisper-small-ct2') if os.path.exists(p)); os.environ['ALIGN_BAND'] = '7'
f = H+'/audio/vo_raw.mp3'
x = np.frombuffer(subprocess.check_output(['ffmpeg', '-v', 'error', '-i', f, '-ac', '1', '-ar', '16000', '-f', 's16le', '-']), np.int16).astype(np.float32)/32768
say = lambda t: SAY.get(t.strip("',.-!?"), t)
A.syl = lambda w: max(1, len(re.findall(r'[अ-औक-हॲऑ]', w))-w.count('्'))
words = [say(w['t']) for w in W]; lines = []
for i, w in enumerate(W):
    if i == 0 or W[i-1]['b'] != w['b']: lines.append([])
    lines[-1].append(i)
segs = A.pauses(f, x, -36, .16)
m = A.WhisperModel(A.MODEL, device='cpu', compute_type='int8', cpu_threads=4); tok = A.Tokenizer(m.hf_tokenizer, True, task='transcribe', language='mr')
# sentence spans: (end of span in seconds, last word), read off the pauses of this take and checked by transcription
SP = [(2.9,'बांधला,'),(4.7,'उरतात?'),(6.7,'बघा.'),(15.9,'बांधला.'),(24.0,'कमावतोय!'),(25.9,'असतं.'),(29.1,'असतो.'),(31.6,'सुट्ट्यांना,'),(34.5,'रात्री.'),(38.8,'हजार.'),(41.0,'होतो.'),(45.5,'₹२७,०००.'),(51.3,'₹१५,०००.'),(54.4,'हजार.'),(56.8,'भरलेला,'),(58.5,'नाहीत.'),(60.9,'₹२५,०००.'),(64.9,'₹१८,०००.'),(69.1,'₹१२,०००.'),(71.3,'हप्ता,'),(72.9,'₹६५,०००!'),(79.4,'₹१८,०००.'),(83.3,'आलं,'),(83.8,'तर?'),(87.5,'लागतात!'),(96.4,'देतो.'),(98.95,'वेगळीच.'),(len(x)/16000,'आहे.')]
wins, cut, a0 = [], [0], 0.
for b, last in SP:
    i = cut[-1]
    while W[i]['t'] != last: i += 1
    cut.append(i+1); sg = [s for s in segs if a0-.05 <= (s[0]+s[1])/2 <= b+.05]; wins.append((max(a0, sg[0][0]) if sg else a0, min(b, sg[-1][1]) if sg else b)); a0 = b
assert cut[-1] == len(W)
T = [None]*len(W); E = [None]*len(W)
for k, (a, b) in enumerate(wins):
    ix = list(range(cut[k], cut[k+1])); st, nll = A.align_group(m, tok, x, a, b, [words[i] for i in ix], {})
    print(f'win {k} {a:.1f}-{b:.1f} nll/word {nll/len(ix):.2f}: {W[ix[0]]["t"]} … {W[ix[-1]]["t"]}')
    for i, s in zip(ix, st): T[i] = s
for i in range(1, len(T)): T[i] = max(T[i], T[i-1]+.06)
# word end = next start, or the pause start before it; start snaps to speech
for i in range(len(T)):
    n = T[i+1] if i+1 < len(T) else len(x)/16000
    for a, b in segs:
        if a-.15 < T[i] < a: T[i] = a
    E[i] = min([n]+[b for a, b in segs if T[i]+.05 < b < n])
json.dump([[w['t'], round(a, 3), round(e, 3)] for w, a, e in zip(W, T, E)], open(H+'/audio/raw_words.json', 'w'), ensure_ascii=False)
for ln in lines: print(' '.join(f"{W[i]['t']}@{T[i]:.2f}" for i in ln))
