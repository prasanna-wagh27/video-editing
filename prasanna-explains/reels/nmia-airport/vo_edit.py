"""same pace as tarun-udyojak/reels/vadapav-brand (13.7 characters/s overall). audio/vo_raw.mp3 + audio/raw_words.json -> public/vo.wav (tight pauses, faster, same pitch) + public/words.json (word times on the new audio)"""
import json, os, re, subprocess
import numpy as np
H = os.path.dirname(os.path.abspath(__file__)); SR = 44100; TEMPO = float(os.environ.get('TEMPO', 1.145))
x = np.frombuffer(subprocess.check_output(['ffmpeg', '-v', 'error', '-i', H+'/audio/vo_raw.mp3', '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-']), np.float32)
W = json.load(open(H+'/audio/raw_words.json'))
out = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', H+'/audio/vo_raw.mp3', '-af', 'silencedetect=-38dB:d=0.12', '-f', 'null', '-'], capture_output=True, text=True).stderr
sil = list(zip([float(v) for v in re.findall(r'silence_start: ([0-9.]+)', out)], [float(v) for v in re.findall(r'silence_end: ([0-9.]+)', out)]))
cuts = []                                              # raw spans removed
for a, b in sil:
    if a > len(x)/SR-.4: continue
    prev = [w for w in W if w[1] < a]; stop = bool(prev) and prev[-1][0][-1] in ".?'"
    keep = .20 if stop else .11                        # before the speed-up
    if b-a > keep: cuts.append((a+keep*.45, b-keep*.55))
F = int(.004*SR); parts, p = [], 0.
for a, b in cuts+[(len(x)/SR, 0)]:
    s = x[int(p*SR):int(a*SR)].copy(); s[:F] *= np.linspace(0, 1, F); s[-F:] *= np.linspace(1, 0, F); parts.append(s); p = b
y = np.concatenate(parts); y.astype(np.float32).tofile('/tmp/vo_t.f32')
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '/tmp/vo_t.f32', '-af', f'rubberband=tempo={TEMPO}:pitchq=quality:transients=crisp:window=short,highpass=f=70,equalizer=f=3200:t=q:w=1.1:g=1.5,acompressor=threshold=-18dB:ratio=2.5:attack=6:release=90:makeup=2,loudnorm=I=-15:TP=-1.5:LRA=7', '-ar', '48000', '-c:a', 'pcm_s16le', H+'/public/vo.wav'], check=True); os.remove('/tmp/vo_t.f32')
d = float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', H+'/public/vo.wav']))
k = d/(len(y)/SR)
def m(t): return (t-sum(min(max(t-a, 0), b-a) for a, b in cuts))*k
json.dump([[w, round(m(a), 3), round(m(e), 3), l] for w, a, e, l in W], open(H+'/public/words.json', 'w'), ensure_ascii=False)
print(f'raw {len(x)/SR:.2f} s, {len(cuts)} pauses cut -> {len(y)/SR:.2f} s, x{TEMPO} -> {d:.2f} s'); N_ = [(w, m(a), m(e)) for w, a, e, l in W]; print('pace', round(sum(len(q[0]) for q in N_)/(N_[-1][2]-N_[0][1]), 2), 'characters/s')
