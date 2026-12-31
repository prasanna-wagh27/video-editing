"""force-align script.txt on audio/vo_raw.mp3 (local Whisper) -> audio/raw_words.json [[word, start, end]...]. run from anywhere"""
import json, os, re, sys, subprocess
import numpy as np
H = os.path.dirname(os.path.abspath(__file__)); R = H+'/../..'; sys.path.insert(0, R+'/scripts')
import align_whisper as A
from timing import W, B, SAY
A.MODEL = R+'/.cache/whisper-small-ct2'; os.environ['ALIGN_BAND'] = '7'
f = H+'/audio/vo_raw.mp3'
x = np.frombuffer(subprocess.check_output(['ffmpeg', '-v', 'error', '-i', f, '-ac', '1', '-ar', '16000', '-f', 's16le', '-']), np.int16).astype(np.float32)/32768
say = lambda t: SAY.get(t.strip("',.-"), t)
A.syl = lambda w: max(1, len(re.findall(r'[अ-औक-हॲऑ]', w))-w.count('्'))
words = [say(w['t']) for w in W]; lines = []
for i, w in enumerate(W):
    if i == 0 or W[i-1]['b'] != w['b']: lines.append([])
    lines[-1].append(i)
segs = A.pauses(f, x, -36, .16)
m = A.WhisperModel(A.MODEL, device='cpu', compute_type='int8', cpu_threads=4); tok = A.Tokenizer(m.hf_tokenizer, True, task='transcribe', language='mr')
# windows of ~14 s cut at pauses; free transcription tells which script words each window holds, then the exact text is forced onto it
wins, a0 = [], segs[0][0]
for i, (a, b) in enumerate(segs):
    if b-a0 > 14 or i == len(segs)-1: wins.append((a0, b)); a0 = segs[i+1][0] if i+1 < len(segs) else 0
heard, hw = [], []
for k, (a, b) in enumerate(wins):
    sg, _ = m.transcribe(x[int((a-.1)*16000) if a > .1 else 0:int((b+.1)*16000)], language='mr', beam_size=2, condition_on_previous_text=False, without_timestamps=True)
    t = ' '.join(s.text for s in sg); print(f'[{a:.1f}-{b:.1f}]', t)
    for w in t.split(): heard.append(w); hw.append(k)
flat = [(i, p) for i, w in enumerate(words) for p in w.split()]
M = A.match([p for _, p in flat], heard); own = [None]*len(W)
for (i, _), j in zip(flat, M):
    if j is not None and own[i] is None: own[i] = hw[j]
# clean split per window boundary: the index that agrees best with the matches
cut = [0]
for k in range(1, len(wins)):
    cut.append(max(range(cut[-1], len(W)+1), key=lambda c: sum(o is not None and ((o < k) == (i < c)) for i, o in enumerate(own))+(.5 if c and W[c-1]['t'][-1] in ",.'" else .4 if c < len(W) and W[c-1]['b'] != W[c]['b'] else 0)))
cut[6] = next(i for i, q in enumerate(W) if q['t'] == 'सरासरी')   # window 6 opens with this word (heard)
cut[7] = next(i for i, q in enumerate(W) if q['t'] == 'त्यामुळे')   # and window 7 with this one
cut.append(len(W)); T = [None]*len(W); E = [None]*len(W)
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
for i in range(1, len(T)):   # a word squeezed to nothing takes its share of the word before it
    if E[i]-T[i] < .13 and T[i]-T[i-1] > .35: p, q = A.syl(words[i-1]), A.syl(words[i]); T[i] = T[i-1]+(E[i]-T[i-1])*p/(p+q); E[i-1] = min(E[i-1], T[i])
json.dump([[w['t'], round(a, 3), round(e, 3)] for w, a, e in zip(W, T, E)], open(H+'/audio/raw_words.json', 'w'), ensure_ascii=False)
for ln in lines: print(' '.join(f"{W[i]['t']}@{T[i]:.2f}" for i in ln))
