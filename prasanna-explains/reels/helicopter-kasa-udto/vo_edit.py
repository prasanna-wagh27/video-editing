"""audio/raw_words.json (times on the raw take) -> public/words.json (times on the final voice audio/vo.mp3 = raw take, pauses trimmed, x1.10) and public/vo.wav"""
import json, os, re, subprocess as sp
H = os.path.dirname(os.path.abspath(__file__)); f = H+'/audio/vo_raw.mp3'; dur = lambda p: float(sp.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', p]))
e = sp.run(['ffmpeg', '-hide_banner', '-nostats', '-i', f, '-af', 'silencedetect=-38dB:d=0.12', '-f', 'null', '-'], capture_output=True, text=True).stderr
S = [float(v) for v in re.findall(r'silence_start: ([-0-9.]+)', e)]; E = [float(v) for v in re.findall(r'silence_end: ([0-9.]+)', e)]; n = dur(f); cuts = []
for a, b in zip(S, E):
    a = max(a, 0)
    if a < .05: cuts.append((0, max(0, b-.05))); continue
    if b > n-.05: cuts.append((a+.25, n)) if b-a > .25 else None; continue
    keep = .20 if b-a > .40 else .11
    if b-a > keep: cuts.append((a+keep*.45, b-keep*.55))
sp.run(['ffmpeg', '-v', 'error', '-y', '-i', H+'/audio/vo.mp3', '-ar', '48000', '-ac', '1', '-c:a', 'pcm_s16le', H+'/public/vo.wav'], check=True)
d = dur(H+'/public/vo.wav'); y = n-sum(b-a for a, b in cuts); k = d/y; m = lambda t: (t-sum(min(max(t-a, 0), b-a) for a, b in cuts))*k
W = [[w, round(m(a), 3), round(m(z), 3), l] for w, a, z, l in json.load(open(H+'/audio/raw_words.json'))]; json.dump(W, open(H+'/public/words.json', 'w'), ensure_ascii=False)
print(f'raw {n:.2f} s, trimmed {y:.2f} s, final {d:.2f} s, tempo {1/k:.3f}; pace', round(sum(len(q[0]) for q in W)/(W[-1][2]-W[0][1]), 2), 'characters/s')
