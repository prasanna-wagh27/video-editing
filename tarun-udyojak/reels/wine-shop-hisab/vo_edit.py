"""audio/vo_raw.mp3 -> audio/vo.mp3: long pauses trimmed, then 1.15x at the same pitch. run: python3 vo_edit.py"""
import os, re, subprocess, tempfile, numpy as np
H = os.path.dirname(os.path.abspath(__file__)); SR = 44100; TEMPO = 1.15; S = H+'/audio/vo_raw.mp3'
x = np.frombuffer(subprocess.check_output(['ffmpeg', '-v', 'error', '-i', S, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-']), np.float32)
o = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', S, '-af', 'silencedetect=-38dB:d=0.12', '-f', 'null', '-'], capture_output=True, text=True).stderr
cuts = []
for a, b in zip([float(v) for v in re.findall(r'silence_start: ([0-9.]+)', o)], [float(v) for v in re.findall(r'silence_end: ([0-9.]+)', o)]):
    L = b-a; keep = .46 if L > .9 else .36 if L > .55 else .24 if L > .3 else L
    if L > keep and a < len(x)/SR-.4: cuts.append((a+keep*.45, b-keep*.55))
F = int(.004*SR); parts, p = [], 0.
for a, b in cuts+[(len(x)/SR, 0)]: s = x[int(p*SR):int(a*SR)].copy(); s[:F] *= np.linspace(0, 1, F); s[-F:] *= np.linspace(1, 0, F); parts.append(s); p = b
with tempfile.NamedTemporaryFile(suffix='.f32') as t:
    np.concatenate(parts).astype(np.float32).tofile(t.name); subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', t.name, '-af', f'rubberband=tempo={TEMPO}:pitchq=quality:transients=crisp:window=short,highpass=f=70,loudnorm=I=-15:TP=-1.5:LRA=7', '-ar', '48000', '-c:a', 'libmp3lame', '-b:a', '192k', H+'/audio/vo.mp3'], check=True)
print('raw %.1f s, %d pauses trimmed -> %.1f s, x%s ->' % (len(x)/SR, len(cuts), sum(map(len, parts))/SR, TEMPO), subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', H+'/audio/vo.mp3'], text=True).strip())
