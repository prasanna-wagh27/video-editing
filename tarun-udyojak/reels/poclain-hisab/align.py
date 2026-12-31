"""force-align script.txt on public/vo.mp3 (local Whisper) -> audio/raw_words.json [[word, start, end]...]. run from anywhere"""
import json, os, re, sys, subprocess
import numpy as np
H = os.path.dirname(os.path.abspath(__file__)); R = H+'/../..'; sys.path.insert(0, R+'/scripts')
import align_whisper as A
from timing import W, B, SAY
A.MODEL = next(p for p in (R+'/.cache/whisper-small-ct2', R+'/../outgrid-reels/.cache/whisper-small-ct2') if os.path.exists(p)); os.environ['ALIGN_BAND'] = '7'
f = H+'/public/vo.mp3'
x = np.frombuffer(subprocess.check_output(['ffmpeg', '-v', 'error', '-i', f, '-ac', '1', '-ar', '16000', '-f', 's16le', '-']), np.int16).astype(np.float32)/32768
say = lambda t: SAY.get(t.strip("',.-!?"), t)
A.syl = lambda w: max(1, len(re.findall(r'[अ-औक-हॲऑ]', w))-w.count('्'))
words = [say(w['t']) for w in W]; lines = []
for i, w in enumerate(W):
    if i == 0 or W[i-1]['b'] != w['b']: lines.append([])
    lines[-1].append(i)
# this take is already paced (no silences): speech runs between short dips of the loudness
q = np.sqrt(np.convolve(x**2, np.ones(800)/800, 'same'))[::160]; q = q/np.percentile(q, 90) < .09; gaps, i = [], 0
while i < len(q):
    j = i
    while j < len(q) and q[j]: j += 1
    if j-i >= 7: gaps.append((i/100, j/100))
    i = j+1
segs = [(a, b) for a, b in zip([0.]+[g[1] for g in gaps], [g[0] for g in gaps]+[len(x)/16000]) if b-a > .05]
m = A.WhisperModel(A.MODEL, device='cpu', compute_type='int8', cpu_threads=4); tok = A.Tokenizer(m.hf_tokenizer, True, task='transcribe', language='mr')
# sentence spans: (end of span in seconds, last word), read off the pauses of this take and checked by transcription
SP = [(1.88,'लावली,'),(4.31,'मिळतं'),(5.79,'समोरच्याचं!'),(8.87,'घेतली.'),(11.49,'केली'),(13.11,'तयार!'),(16.2,'केले,'),(19.23,'होते.'),(21.3,'झाला.'),(23.24,'आला'),(24.95,'नाही,'),(28.95,'हवा,'),(30.52,'जाणार.'),(31.52,'बदलली,'),(34.58,'लागले.'),(37.92,'गेला.'),(40.42,'ठेवलं.'),(41.82,'बंद'),(44.43,'गेला.'),(46.07,'उघडली,'),(48.29,'होतं...'),(50.78,'होते,'),(55.36,'नव्हते.'),(57.70,'आहेत'),(60.54,'असते,'),(63.28,'नाही.'),(70.59,'आहे'),(len(x)/16000,'सांगा.')]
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
