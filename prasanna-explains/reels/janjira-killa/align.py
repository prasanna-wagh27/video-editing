"""force-align script.txt on audio/vo.mp3 (local Whisper) -> public/words.json [[word, start, end]...].
WIN = spoken span of each sentence, read from the pauses (silencedetect -34dB, 0.16 s), with the shots it covers"""
import json, os, re, sys, subprocess
import numpy as np
H = os.path.dirname(os.path.abspath(__file__)); R = H+'/../../../tarun-udyojak'; sys.path.insert(0, R+'/scripts')
import align_whisper as A
from timing import W, SAY
WIN = [(.0,4.33,'s01 s02'),(4.56,5.43,'s03'),(5.63,7.94,'s04'),(8.18,13.30,'s05 s06'),(13.51,15.34,'s07'),(15.59,18.89,'s08'),(19.10,22.78,'s09 s10'),(22.99,25.12,'s11'),(25.36,26.89,'s12'),(27.19,28.80,'s13'),(29.07,33.34,'s14 s15 s16'),(33.63,40.52,'s17 s18'),(40.74,43.31,'s19'),(43.55,44.67,'s20'),(44.90,47.40,'s21'),(47.65,49.12,'s22'),(49.36,52.21,'s23 s24'),(52.43,54.66,'s25'),(54.89,59.35,'s26 s27'),(59.57,61.32,'s28'),(61.61,64.10,'s29'),(64.41,68.97,'s30 s30b'),(69.19,71.17,'s31'),(71.38,72.99,'s32'),(73.26,75.68,'s33'),(75.86,81.72,'s34 s35'),(81.98,82.58,'s36'),(82.78,85.23,'s37')]
x = np.frombuffer(subprocess.check_output(['ffmpeg', '-v', 'error', '-i', H+'/audio/vo.mp3', '-ac', '1', '-ar', '16000', '-f', 's16le', '-']), np.int16).astype(np.float32)/32768
segs = A.pauses(H+'/audio/vo.mp3', x, -32, .07); m = A.WhisperModel(R+'/.cache/whisper-small-ct2', device='cpu', compute_type='int8', cpu_threads=4); tok = A.Tokenizer(m.hf_tokenizer, True, task='transcribe', language='mr')
T = [0]*len(W); E = [0]*len(W)
for a, b, ss in WIN:
    ix = [i for i, w in enumerate(W) if w['s'] in ss.split()]; st, nll = A.align_group(m, tok, x, a, b, [SAY.get(W[i]['t'], W[i]['t']) for i in ix], {}); st[0] = a
    for k in range(1, len(st)): st[k] = min(max(st[k], st[k-1]+.06), b-.06*(len(st)-k))
    for k, i in enumerate(ix): T[i] = st[k]; n = st[k+1] if k+1 < len(ix) else b; E[i] = min([n]+[q for p, q in segs if st[k]+.05 < q < n])
    print(f'{a:.2f}-{b:.2f} nll/word {nll/len(ix):.1f}', ' '.join(f"{W[i]['t']}@{T[i]:.2f}" for i in ix))
json.dump([[w['t'], round(a, 3), round(e, 3)] for w, a, e in zip(W, T, E)], open(H+'/public/words.json', 'w'), ensure_ascii=False)
